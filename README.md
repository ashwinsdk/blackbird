# BlackBird

BlackBird is a full-stack, local-first web scraping platform for personal, educational, and legitimate research use only.

## Legal and ethical notice

BlackBird is designed with compliance defaults:

- Obeys robots.txt by default (strict mode enabled).
- Applies polite randomized delays between requests.
- Rotates realistic user agents.
- Does not implement CAPTCHA bypass, paywall bypass, login-wall bypass, or other illegal circumvention.
- Runs entirely on local infrastructure with no telemetry.

You are responsible for complying with website terms of service, copyright law, and applicable regulations.

## Monorepo layout

- backend: FastAPI backend, crawler, CLI, encrypted SQLite persistence.
- frontend: Angular 18 UI (dashboard, new scrape, progress, results, history).
- setup_mac.sh: one-command macOS setup and launch script.

## Core capabilities

- Recursive crawling with configurable depth (1-5).
- Dynamic page scraping via Playwright with requests + BeautifulSoup fallback.
- Sitemap discovery through robots metadata.
- Multi-page aggregation with metadata, images, tables, comments, and related links.
- Optional local LLM extraction through Ollama using schema prompts.
- Export pipeline for JSON, CSV, and Markdown.
- Encrypted at-rest result payloads in SQLite using Fernet application-layer encryption.
- RAM-aware throttling when usage crosses soft limit.

## Backend quick start

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m playwright install chromium
cp .env.example .env
uvicorn blackbird.main:app --reload --port 8000
```

CLI example:

```bash
cd backend
source .venv/bin/activate
blackbird scrape https://example.com --depth 3 --schema "extract all product names, prices, reviews, specs, and related links as comprehensive JSON" --output json
```

## Frontend quick start

```bash
cd frontend
npm install
npm run start
```

## One-command macOS setup

```bash
chmod +x setup_mac.sh
./setup_mac.sh
```

## API overview

- POST /api/scrape
- GET /api/progress/{job_id}
- GET /api/scrape/{job_id}
- GET /api/history
- GET /api/history/search?q=...
- GET /api/export/{job_id}.json
- GET /api/export/{job_id}.csv
- GET /api/export/{job_id}.md

## First run under 15 minutes on macOS

1. Open Terminal in repository root.
2. Run chmod +x setup_mac.sh and then ./setup_mac.sh.
3. Wait for dependency installation and Playwright browser provisioning.
4. Open http://127.0.0.1:4200 for UI and http://127.0.0.1:8000/docs for API docs.
5. Start a scrape job from New Scrape and inspect live metrics on Progress.

## Security notes

- Data is stored only on your machine by default.
- SQLite payloads are encrypted when BLACKBIRD_ENCRYPTION_KEY is provided.
- Keep .env private and rotate keys when sharing environments.

## Recommended local models for Ollama

- qwen2.5:14b-instruct-q4_K_M
- gemma3:9b

Both are optional. BlackBird works without Ollama.

## License

MIT. See LICENSE file.
