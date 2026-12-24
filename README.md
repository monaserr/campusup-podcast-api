# CampusUp Podcast API

A portfolio / practice backend by **Mohamed Nasser**, built as the API layer for
**CampusUp** — his university podcast concept (designed in Figma). It models the
product behind that design: podcast sections and episodes, student story
submissions reviewed by an admin, favourites, and a listen-later queue.

> This is a personal portfolio project, not a production service for a client.

![API docs](mockup.png)

## Stack

- **Python 3.12 + FastAPI** — REST API with automatic OpenAPI docs at `/docs`
- **SQLAlchemy 2.0 + SQLite** — ORM and zero-setup local database
- **Pydantic v2** — request/response validation
- **JWT auth (python-jose) + bcrypt** — bearer tokens, `member` / `admin` roles
- **pytest + TestClient** — automated tests against an in-memory test database
- **Docker / docker-compose** — optional containerised run

## Architecture

```
app/
  main.py            FastAPI app, CORS, error handlers, router wiring
  core/
    config.py        Settings from environment (.env)
    security.py      Password hashing (bcrypt) + JWT create/decode
    deps.py          get_current_user / require_admin dependencies
    errors.py        Consistent error responses: {"error": {code, message}}
  db/session.py      Engine, session factory, get_db, init_db
  models/            SQLAlchemy models (User, Section, Episode,
                     StorySubmission, Favourite, QueueItem)
  schemas/           Pydantic request/response schemas + paginated Page[T]
  services/          Business logic (auth, episodes/search, submissions, favourites)
  routers/           HTTP endpoints grouped by resource
seed.py              Idempotent demo seed (users, sections, 12 episodes)
tests/               pytest suite (auth, episodes, search, submissions, favourites)
```

List endpoints are paginated (`page`, `page_size`) and return
`{items, total, page, page_size, pages}`. Errors always return
`{"error": {"code": "...", "message": "..."}}` (validation errors add `details`).

## Endpoints

Base path: `/api/v1` (health and docs are at the root).

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | — | Health check |
| GET | `/docs` | — | Interactive OpenAPI documentation |
| POST | `/api/v1/auth/register` | — | Register (always creates a `member`) |
| POST | `/api/v1/auth/login` | — | Login, returns JWT + user |
| GET | `/api/v1/auth/me` | member | Current user |
| GET | `/api/v1/sections` | — | List sections (paginated) |
| GET | `/api/v1/sections/{id}` | — | Get a section |
| POST / PUT / DELETE | `/api/v1/sections[/{id}]` | admin | Manage sections |
| GET | `/api/v1/episodes` | — | List/search episodes: `q`, `section_id`, `section_slug`, `sort` (`newest`, `oldest`, `title`, `duration_asc`, `duration_desc`, `popular`), pagination |
| GET | `/api/v1/episodes/{id}` | — | Get an episode |
| POST / PUT / DELETE | `/api/v1/episodes[/{id}]` | admin | Manage episodes |
| POST | `/api/v1/submissions` | member | Submit a student story (starts `pending`) |
| GET | `/api/v1/submissions/mine` | member | My submissions |
| GET | `/api/v1/submissions?status=pending` | admin | Review queue |
| GET | `/api/v1/submissions/{id}` | owner/admin | Get a submission |
| POST | `/api/v1/submissions/{id}/approve` | admin | Approve (optional `review_note`) |
| POST | `/api/v1/submissions/{id}/reject` | admin | Reject (optional `review_note`) |
| GET | `/api/v1/favourites` | member | My favourites (paginated) |
| POST / DELETE | `/api/v1/favourites/{episode_id}` | member | Add / remove favourite |
| GET | `/api/v1/queue` | member | My listen-later queue, in order |
| POST / DELETE | `/api/v1/queue/{episode_id}` | member | Add / remove queue item |

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python seed.py                      # demo users + sections + 12 episodes
uvicorn app.main:app --reload       # http://127.0.0.1:8000/docs
```

Quick check:

```bash
curl http://127.0.0.1:8000/health
curl "http://127.0.0.1:8000/api/v1/episodes?q=study&sort=popular"
```

## Demo users (local demo only)

Seeded by `seed.py`. These are **demo credentials for local testing only** —
never use them anywhere real.

| Role | Email | Password |
|---|---|---|
| admin | `admin@campusup.demo` | `AdminDemo123!` |
| member | `member@campusup.demo` | `MemberDemo123!` |

## Tests

```bash
pytest            # auth, episodes, search/filter/sort,
                  # submission approval flow, favourites & queue
```

Tests run against an in-memory SQLite database via FastAPI's `TestClient`;
they do not touch your local `campusup.db`.

## Environment variables

Copy `.env.example` to `.env` to override defaults. No real secrets are committed.

| Variable | Default | Purpose |
|---|---|---|
| `APP_NAME` | `CampusUp Podcast API` | Service name in docs/health |
| `ENVIRONMENT` | `development` | Environment label |
| `DATABASE_URL` | `sqlite:///./campusup.db` | SQLAlchemy database URL |
| `SECRET_KEY` | `dev-only-change-me` | JWT signing key — **set a long random value outside local dev** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT lifetime |
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:5173` | Comma-separated allowed origins |

## Docker

```bash
docker compose up --build   # seeds demo data, serves on http://localhost:8000
```

## Notes / scope

- SQLite + `create_all` keeps local setup to zero; a production deployment
  would add migrations (e.g. Alembic) and Postgres via `DATABASE_URL`.
- Episode `audio_url` / `image_url` are plain URL fields — media hosting is
  out of scope for this practice backend.
- Self-registration can never create an admin; the seeded admin is the only
  way in, by design.

---

Powered by **MNX** — [Mohamed Nasser on LinkedIn](https://www.linkedin.com/in/mohamed-nasser-9588a533b)
