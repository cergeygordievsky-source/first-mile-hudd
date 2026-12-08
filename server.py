import os,json,secrets,hashlib,threading,base64
from pathlib import Path
from flask import Flask,request,Response,send_file,jsonify
ROOT=Path(__file__).resolve().parent
STORE=Path(os.environ.get('DATA_DIR',str(ROOT/'storage'))); STORE.mkdir(parents=True,exist_ok=True)
FILE=STORE/'v3-data.json'; KEY=os.environ.get('ADMIN_KEY',''); VIEW=os.environ.get('VIEWER_KEY','')
lock=threading.Lock(); app=Flask(__name__,static_folder=None); app.config['MAX_CONTENT_LENGTH']=15*1024*1024
if not FILE.exists(): FILE.write_bytes((ROOT/'v3-seed.json').read_bytes())
def rev(b): return hashlib.sha256(b).hexdigest()
@app.before_request
def auth():
 if request.path=='/health': return None
 if len(VIEW)<16 or len(KEY)<16: return 'Configure VIEWER_KEY and ADMIN_KEY in Render Environment first.',503
 a=request.authorization
 if not a or a.type!='basic' or a.username!='viewer' or not secrets.compare_digest(a.password or '',VIEW): return Response('Sign in required',401,{'WWW-Authenticate':'Basic realm="First Mile", charset="UTF-8"'})
@app.after_request
def headers(r):
 r.headers['Cache-Control']='no-store'; r.headers['X-Content-Type-Options']='nosniff'; r.headers['X-Frame-Options']='DENY'; r.headers['Referrer-Policy']='no-referrer'; r.headers['X-Robots-Tag']='noindex, nofollow'; return r
@app.get('/health')
def health(): return 'OK'
@app.get('/')
def home(): return send_file(ROOT/'index.html')
@app.get('/api/data')
def get():
 with lock: b=FILE.read_bytes()
 r=Response(b,mimetype='application/json'); r.headers['X-Revision']=rev(b); return r
@app.post('/api/admin')
def admin(): return ('OK',200) if KEY and secrets.compare_digest(request.headers.get('X-Admin-Key',''),KEY) else ('Unauthorized',401)
@app.post('/api/data')
def put():
 if not KEY or not secrets.compare_digest(request.headers.get('X-Admin-Key',''),KEY): return 'Unauthorized',401
 try:
  d=request.get_json(); assert d['schema']==3 and all(isinstance(d[k],list) for k in ['terminals','recruitment','marketing','projects','updates','periods']); codes=[t['code'] for t in d['terminals']]; assert len(codes)==len(set(codes)); assert all(isinstance(t['capacity']['requirements'],dict) for t in d['terminals']); b=json.dumps(d,ensure_ascii=False,allow_nan=False).encode()
 except Exception: return 'Invalid V3 dataset',400
 with lock:
  old=FILE.read_bytes()
  if request.headers.get('X-Revision')!=rev(old): return 'Data changed; refresh first',409
  (STORE/'v3-previous.json').write_bytes(old); tmp=STORE/'v3.tmp'; tmp.write_bytes(b); tmp.replace(FILE)
 r=jsonify(ok=True); r.headers['X-Revision']=rev(b); return r
