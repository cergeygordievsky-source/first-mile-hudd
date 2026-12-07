FIRST MILE DASHBOARD — RENDER DEMO
Public read-only demo; anyone with the URL (or who discovers it) can view. Never enter actual company or personal data. Administrator key allows edits; not individual user authentication.
1. Extract ZIP. Upload the files at repository root to a private GitHub repository.
2. In dashboard.render.com, New > Blueprint, connect repository, apply render.yaml. Paid Starter service and 1 GB persistent disk are requested; review pricing before approval.
3. Open service's assigned onrender.com URL. Find ADMIN_KEY in Environment and keep it private. Click Admin access in the dashboard and enter key. Use Data Management to update demo records. Lock editing when finished.
4. Share only the site URL. Viewer tabs refresh every 30 seconds. Editing conflicts are rejected; reapply changes after reload. Data persists on disk through restart/redeploy. Export JSON backups regularly. Keep the same service for future code updates.
Local testing: pip install -r requirements.txt; set ADMIN_KEY to a random secret of at least 16 characters; python server.py. Open http://127.0.0.1:8000.
Production requires corporate approval, individual authentication, access controls, audit logging, security review and verified data. Single-worker design is intentional for file locking; do not increase workers or replicas. Demo data covers six weeks for five terminals; 14 profiles exist. Monthly reporting groups by week start. Pipeline conversion is illustrative. No direct integrations.
