# BlackBird Backend

BlackBird is a local-first scraping backend built for personal, educational, and legitimate research use only.

## Safety and legal defaults

- Obeys robots.txt by default.
- Uses polite randomized request delays.
- Does not include CAPTCHA, paywall, or login wall circumvention.
- Stores results encrypted in SQLite with optional Fernet encryption.

## Run

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .
playwright install chromium
uvicorn blackbird.main:app --reload --port 8000
```
