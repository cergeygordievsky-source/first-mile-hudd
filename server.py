import os, json, secrets, hashlib, threading
from pathlib import Path
from datetime import date
from flask import Flask, request, jsonify, send_file
ROOT=Path(__file__).resolve().parent
STORE=Path(os.environ.get('DATA_DIR',str(ROOT/'storage')))
STORE.mkdir(parents=True,exist_ok=True)
FILE=STORE/'data.json'
KEY=os.environ.get('ADMIN_KEY','')
if not KEY or len(KEY)<16: raise RuntimeError('Set ADMIN_KEY to a secret of at least 16 characters')
if not FILE.exists(): FILE.write_bytes((ROOT/'data.json').read_bytes())
app=Flask(__name__,static_folder=None)
app.config['MAX_CONTENT_LENGTH']=5*1024*1024
lock=threading.Lock()
def revision(raw): return hashlib.sha256(raw).hexdigest()
@app.after_request
def headers(r):
 r.headers['Cache-Control']='no-store'; r.headers['X-Content-Type-Options']='nosniff'; r.headers['X-Robots-Tag']='noindex, nofollow'; r.headers['Referrer-Policy']='no-referrer'; r.headers['X-Frame-Options']='DENY'; return r
@app.get('/')
def home(): return send_file(ROOT/'index.html')
@app.get('/health')
def health(): return 'OK'
@app.get('/api/data')
def get_data():
 with lock: raw=FILE.read_bytes()
 r=app.response_class(raw,mimetype='application/json'); r.headers['X-Revision']=revision(raw); return r
@app.post('/api/admin')
def admin():
 return ('OK',200) if secrets.compare_digest(request.headers.get('X-Admin-Key',''),KEY) else ('Unauthorized',401)
def validate(d):
 if not isinstance(d,dict) or not all(isinstance(d.get(k),list) for k in ('recruitment','terminals','marketing')): raise ValueError()
 def strings(row,keys):
  if not isinstance(row,dict) or any(not isinstance(row.get(k),str) or len(row[k])>5000 for k in keys): raise ValueError()
 def numbers(row,keys):
  if any(type(row.get(k)) not in (int,float) or not 0<=row[k]<=1e12 for k in keys): raise ValueError()
 for r in d['terminals']: strings(r,['name','benefits','lanes','rates','manager','managerEmail','driverManager','driverEmail','recruiter','recruiterEmail'])
 names=[r['name'] for r in d['terminals']]; seen=set()
 if len(set(names))!=len(names): raise ValueError()
 for r in d['recruitment']:
  strings(r,['terminal','week']); numbers(r,['added','exited','leads','applications','processing']); date.fromisoformat(r['week']); k=(r['terminal'],r['week'])
  if k in seen or r['terminal'] not in names: raise ValueError()
  seen.add(k)
 for r in d['marketing']:
  strings(r,['platform','campaign','start','end']); numbers(r,['spend','leads','invoices']); date.fromisoformat(r['start']);
  if r['end']: date.fromisoformat(r['end'])
 d['demo']=True
@app.post('/api/data')
def put_data():
 if not secrets.compare_digest(request.headers.get('X-Admin-Key',''),KEY): return ('Unauthorized',401)
 try: d=request.get_json(); validate(d)
 except (ValueError,TypeError,KeyError,AttributeError): return ('Invalid data',400)
 with lock:
  if request.headers.get('X-Revision')!=revision(FILE.read_bytes()): return ('Data changed; reload before editing',409)
  raw=json.dumps(d,indent=2,allow_nan=False).encode(); temp=STORE/'data.tmp'; temp.write_bytes(raw); temp.replace(FILE)
 r=jsonify(ok=True); r.headers['X-Revision']=revision(raw); return r
if __name__=='__main__': app.run(host='127.0.0.1',port=int(os.getenv('PORT','8000')))
