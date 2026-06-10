# URL Shortener API

A small, production-style URL shortener REST API built with **FastAPI** and
**SQLAlchemy 2.0**. Shorten URLs into base62 codes (or custom aliases), follow
them through a redirect endpoint with click tracking, and read the analytics
back per link — with honest HTTP semantics throughout.

## Features

- **Shorten** any http(s) URL to a random 7-char base62 code, or bring your own
  alias (`/py`-style vanity links)
- **Redirects** with `307 Temporary Redirect` plus per-link **click analytics**
  (visit count and last-visited timestamp)
- **Expiring links** — optional `expires_in_days`; expired links answer `410 Gone`
- **Proper status codes** — `201` on create, `404` unknown code, `409` alias
  already taken, `410` expired, `422` invalid URL or alias
- **Reserved aliases** — `docs`, `api`, `health`, … cannot shadow real routes
- **Interactive docs** — OpenAPI/Swagger UI at `/docs`
- **SQLite by default**, any SQLAlchemy database URL via `DATABASE_URL`
- **Tested** — 32 pytest tests cover code generation, the API surface,
  redirects and expiry

## Quickstart

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

uvicorn app.main:app --reload
```

The API now runs on `http://localhost:8000` (interactive docs at `/docs`).

## Example session

```bash
# create a vanity link
$ curl -s -X POST localhost:8000/api/links \
    -H 'Content-Type: application/json' \
    -d '{"target_url": "https://www.python.org/downloads/", "alias": "py"}'
{"code":"py","target_url":"https://www.python.org/downloads/",
 "short_url":"http://localhost:8000/py","created_at":"2026-06-10T15:43:46.227734",
 "expires_at":null,"visits":0,"last_visited_at":null}

# follow it
$ curl -sI localhost:8000/py | head -2
HTTP/1.1 307 Temporary Redirect
location: https://www.python.org/downloads/

# read the stats back
$ curl -s localhost:8000/api/links/py
{"code":"py", ... "visits":2,"last_visited_at":"2026-06-10T15:43:46.253498"}

# or let the service pick a code
$ curl -s -X POST localhost:8000/api/links \
    -H 'Content-Type: application/json' \
    -d '{"target_url": "https://fastapi.tiangolo.com/"}'
{"code":"MrVleSN", ... "short_url":"http://localhost:8000/MrVleSN", ...}
```

## API

| Method & path              | Purpose                        | Notable responses                       |
|----------------------------|--------------------------------|-----------------------------------------|
| `POST /api/links`          | Create a short link            | `201`, `409` alias taken, `422` invalid |
| `GET /{code}`              | Redirect to the target         | `307`, `404`, `410` expired             |
| `GET /api/links/{code}`    | Stats for one link             | `200`, `404`                            |
| `GET /api/links`           | List links (`limit`/`offset`)  | `200`                                   |
| `DELETE /api/links/{code}` | Remove a link                  | `204`, `404`                            |
| `GET /health`              | Liveness probe                 | `200`                                   |

Request body for `POST /api/links`:

```jsonc
{
  "target_url": "https://example.com/some/page",
  "alias": "my-link",        // optional, [A-Za-z0-9_-]{1,32}
  "expires_in_days": 30      // optional, 1-3650
}
```

## Configuration

| Env var        | Default                     | Meaning                                 |
|----------------|-----------------------------|------------------------------------------|
| `DATABASE_URL` | `sqlite:///./data/links.db` | Any SQLAlchemy database URL              |
| `BASE_URL`     | `http://localhost:8000`     | Public base used to build `short_url`    |
| `CODE_LENGTH`  | `7`                         | Length of generated codes                |

## Docker

```bash
docker build -t url-shortener-api .
docker run --rm -p 8000:8000 url-shortener-api
```

The container keeps its SQLite file on the `/data` volume.

## Testing

```bash
pytest
```

## Project structure

```
url-shortener-api/
├── app/
│   ├── config.py        # env-driven settings
│   ├── database.py      # engine, session factory, get_db dependency
│   ├── models.py        # Link ORM model
│   ├── shortcode.py     # base62 codes + alias rules
│   ├── schemas.py       # Pydantic request/response models
│   ├── crud.py          # persistence operations
│   ├── routers/
│   │   ├── links.py     # /api/links CRUD
│   │   └── redirect.py  # GET /{code} redirect
│   └── main.py          # FastAPI wiring
└── tests/               # pytest suite (32 tests)
```

## License

MIT
