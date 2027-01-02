# MovieMatch – Personal and Group Movie Discovery

MovieMatch helps individuals and groups choose a movie faster. It learns each user's long-term taste through quick ratings and combines it with what each person wants to watch right now.

This is an academic team project for a Spec-Driven Development course using Kiro IDE.

## Target users
Individual movie viewers, couples, families and groups of friends.

## Agreed scope
The full scope is in [docs/project-proposal.md](docs/project-proposal.md).
- Interactive onboarding: swipe-style Ratings (Love, Like, Dislike, Skip) to build a taste profile.
- Continuous taste refinement.
- Personal recommendations.
- Movie Night Rooms, joined with a room code. Registered users and guests can take part.
- Session preferences: one or two inspiration movies, or a preferred genre.
- Group recommendations and voting.
- External movie data, combined with MovieMatch's own lightweight ranking.

Out of scope: streaming services, social networking features, custom machine-learning model training.

## Current status
**Implementation towards the beta (4 Jan 2027).** The repository contains the Kiro steering documents, the requirements, design and task plan of three feature specs in `.kiro/specs/`, two Kiro Skills, UML diagrams, the UI design and project documentation. The backend and frontend scaffold and the Docker setup exist. The frontend shell (design tokens, themes, routes, About screen) is built; the features are not implemented yet.

## Technologies
| Part | Technologies |
| --- | --- |
| Backend and ranking | Python, FastAPI, SQLAlchemy, SQLite |
| Frontend | React, TypeScript, Vite |
| Running | Docker, Docker Compose, nginx |
| Movie data | TMDB (`docs/DECISIONS.md` D-18, D-61) |

This product uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB.

Details: [.kiro/steering/tech.md](.kiro/steering/tech.md).

## Project documentation
- Steering: [product](.kiro/steering/product.md), [tech](.kiro/steering/tech.md), [structure](.kiro/steering/structure.md), [workflow](.kiro/steering/workflow.md), [security and privacy](.kiro/steering/security-privacy.md), [movie data API](.kiro/steering/movie-data-api.md), [testing](.kiro/steering/testing-approach.md), [diagrams](.kiro/steering/diagrams.md), [Python conventions](.kiro/steering/python-conventions.md), [frontend conventions](.kiro/steering/frontend-conventions.md)
- UML diagrams: [Use Case](docs/diagrams/use-case.png), [Deployment](docs/diagrams/deployment.png), [Domain Class](docs/diagrams/domain-class.png), [Design Class](docs/diagrams/design-class.png), [Room states](docs/diagrams/room-states.png), plus the sequence diagrams of the feature designs. The PlantUML sources (`.puml`) are in the same folder.
- [UI design: visual identity and screen mockups](docs/ui/README.md)
- [Task plan](docs/TASK-PLAN.md) and the `tasks.md` of each spec
- [Requirements traceability](docs/TRACEABILITY.md)
- [Decision log](docs/DECISIONS.md)
- [Third-party components and licenses](docs/THIRD_PARTY.md)
- [Course requirements](docs/course-requirements.md). Redistribution permission is pending instructor confirmation; see `docs/THIRD_PARTY.md`.

## Prerequisites, installation and running
### Prerequisites
- Docker Engine with Docker Compose v2 (`docker compose`). This is all you need to run the app.
- For development and tests outside Docker: [uv](https://docs.astral.sh/uv/) (it installs Python 3.14 from `backend/.python-version`) and Node.js 24 LTS or 26+ with npm.

### Configuration
Copy the example file and fill in the values. `.env` is never committed.

```bash
cp .env.example .env          # PowerShell: Copy-Item .env.example .env
```

| Variable | Meaning |
| --- | --- |
| `MOVIE_API_TOKEN` | TMDB API read access token. Passed only to the backend container. |
| `MOVIE_PROVIDER` | `tmdb` (default) or `fake`. `fake` serves synthetic Movies and never contacts TMDB, even if a token is set. Use it only with its own database file (see "Offline demo"). |
| `DATABASE_URL` | SQLite file on the Docker volume. Keep the default. |
| `FRONTEND_PORT` | Host port of the web UI (default `8080`). |
| `FRONTEND_ORIGIN` | The only origin allowed for cross-origin requests. Must use the same port as `FRONTEND_PORT`. |
| `SESSION_DAYS` | Days until a Session ends (default `7`). |
| `COOKIE_SECURE` | `true` when the app is served over HTTPS, so the Session cookie is sent only over HTTPS (default `false`). |

### Run with Docker
```bash
docker compose up --build -d     # build and start both containers
docker compose ps                # both services should be "running"
docker compose logs -f backend   # follow the backend log
docker compose down              # stop; the database volume is kept
```

Open `http://localhost:8080` (or your `FRONTEND_PORT`). The API docs are at `/api/docs`. Only the frontend port is published: nginx forwards `/api` to the backend, so the browser sees one origin. The SQLite database lives in the Docker volume `moviematch-data`. `docker compose down -v` deletes it, with all data. The backend container applies the database migrations (`alembic upgrade head`) every time it starts; if a migration fails, the container stops and the error is in `docker compose logs backend`.

### Offline demo with synthetic Movies
Set `MOVIE_PROVIDER=fake` to run without TMDB. The app then serves invented Movies and never builds a TMDB client, even if `MOVIE_API_TOKEN` is set.

The database also stores cached Movie data (`movies`, `genres`, `provider_cache`) and the accounts. **Give the demo its own database file**, so that cached TMDB data and synthetic data never mix. Change both lines in `.env` together:

```bash
MOVIE_PROVIDER=fake
DATABASE_URL=sqlite:////data/moviematch-demo.db     # Docker; the TMDB setup keeps /data/moviematch.db
# outside Docker: DATABASE_URL=sqlite:///./moviematch-demo.db
```

- Both files live in the same Docker volume, and the migrations run on whichever file `DATABASE_URL` names.
- Do not change `MOVIE_PROVIDER` while `DATABASE_URL` still points at the other setup's file. The app does not check this. A synthetic Movie ID such as 9001 can otherwise sit next to cached TMDB details.
- Accounts and Ratings of the demo file stay in that file. To start the demo again from scratch, use a new file name.

To run the migrations outside Docker, from `backend/`, point `DATABASE_URL` at a local file, for example `sqlite:///./moviematch-dev.db`, and run `uv run alembic upgrade head`. The tests create their own temporary databases.

### Checks and tests
Backend, from `backend/`:

```bash
uv sync
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

Frontend, from `frontend/` (in PowerShell, use `npm.cmd` and `npx.cmd`):

```bash
npm ci
npm run lint
npm run typecheck
npm run format:check
npm test
npm run build
```

For local frontend development, `npm run dev` starts Vite and forwards `/api` to a backend on `localhost:8000`.

## Known issues
None recorded yet. Issues found during the beta are listed here and tracked in GitHub Issues (D-51).

## Remaining work
Every task in the [task plan](docs/TASK-PLAN.md) is open. This section is updated at the end of each wave.

## Team
Team members: to be added by the team.
