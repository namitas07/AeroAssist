# AEROASSIST
Hackathon prototype: multilingual voice copilot for pilots (fictional Meridian Airways, A320neo). Demo data only.

## Setup (Cloud Shell)
    cd ~/aeroassist && source venv/bin/activate
    pip install -r requirements.txt
    python scripts/make_crew_env.py          # creates .env with salt + hashed crew PINs (not committed)
    python scripts/ingest_master.py          # only when the manual changes; manual lives in data/manuals/

## Run
    uvicorn app.main:app --host 0.0.0.0 --port 8080
Pages: / assistant, /alert voice alert, /ground ground desk, /ground?desk=supervisor second desk.

## Secrets
Locally from .env. In the cloud: store AEROASSIST_SALT and AEROASSIST_CREW in Secret Manager and start with
AEROASSIST_SECRET_MANAGER=1. Escalation delay: AEROASSIST_ESCALATE_SECONDS (default 60).
Auth uses Application Default Credentials. No API key.

## Old versions
Backups of earlier files are in git history: `git tag backups-snapshot` is the commit that still has them.

## Search index
`data/chroma/` is not committed. Build it with `python scripts/ingest_master.py` (needs Vertex AI credentials).
