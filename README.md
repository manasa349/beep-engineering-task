# job-feed-starter — Beep engineering task

A small Python job feed with 325 fictional posts. The starter bugs are fixed, and the **Backend** track is implemented with a FastAPI search endpoint.

## Setup

```bash
python -m pip install -r requirements.txt
```

## Run tests

```bash
python -m pytest -q
```

## Start the API

Run from this repository's root directory:

```bash
uvicorn jobfeed.api:app --reload
```

Then open `http://127.0.0.1:8000/docs` for interactive API documentation.

## Search endpoint

`GET /jobs`

- `city` — optional city filter (for example, `Pune` or `Bangalore`)
- `q` — optional case-insensitive substring of the job title (for example, `analyst`)
- `fresher_only` — optional boolean, defaults to `true`

Example: `GET /jobs?city=Pune&q=analyst`

Results are JSON, duplicate-cleaned, city-normalized and sorted newest first. `GET /health` provides a basic health check.

See [ISSUE.md](ISSUE.md) for the original task and [NOTES.md](NOTES.md) for a summary of changes.
