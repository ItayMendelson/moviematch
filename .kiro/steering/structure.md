---
inclusion: always
---
# Project Structure and Conventions

The layout is Confirmed and follows the stack in `tech.md`. Update this file in the same change that renames or moves a folder.

## Repository layout
```
moviematch/
├── .kiro/
│   ├── steering/        # persistent context (this folder)
│   ├── specs/<feature>/ # requirements.md, design.md, tasks.md per feature
│   ├── hooks/           # workflow automation
│   ├── skills/<skill>/  # SKILL.md with its scripts/, references/ and assets/
│   └── settings/        # mcp.json (no secrets)
├── backend/
│   ├── app/
│   │   ├── api/         # routers and request/response schemas
│   │   ├── services/    # business rules and use cases (rooms, voting, ratings)
│   │   ├── ranking/     # pure scoring functions, independent of the Movie Data Provider
│   │   ├── providers/   # Movie Data Provider adapter (the only code aware of it)
│   │   ├── models/      # database models
│   │   └── core/        # config, clock, errors, db, auth, rate limit
│   ├── migrations/      # Alembic environment and versions/; alembic.ini is in backend/
│   └── tests/           # unit/, integration/, fixtures/
├── frontend/
│   ├── src/             # components/, pages/, api/, hooks/, styles/tokens.css (design tokens)
│   ├── public/fonts/    # self-hosted Big Shoulders and Instrument Sans files with their OFL license files
│   └── tests/
├── docs/                # proposal, course requirements, THIRD_PARTY.md, DECISIONS.md, TRACEABILITY.md, TASK-PLAN.md
│   ├── diagrams/        # PlantUML sources (.puml) and PNG exports: use-case, deployment, domain-class, design-class, room-states, seq-*
│   └── ui/              # design system and screen mockups (PNG exports of the design canvas); reviews/<screen>/ holds the unslop-ui reviews
├── .env.example         # every environment variable with a placeholder
├── compose.yaml         # Docker Compose: backend, frontend and the SQLite volume
└── README.md
```

Docker is Confirmed (see `tech.md`). A `Dockerfile` is in `backend/` and in `frontend/`, next to the code it packages; `frontend/nginx.conf` configures nginx.

## Layering
Dependencies point one way: `api -> services -> ranking / models / providers`.
- Routers validate input and delegate. No business rules.
- Services enforce the business rules from `product.md` and cite rule IDs (for example `# BR-6`).
- Ranking receives plain data and returns scores. No network, database or Movie Data Provider access.
- The adapter in `providers/` is the only code that talks to the Movie Data Provider. Everything else uses MovieMatch's own types.

## Backend modules (D-31)
Shared by all three feature specs. Each feature's `design.md` adds its own services and refers here. In "Used by", taste = `taste-profile-and-recommendations`, rooms = `movie-night-rooms`, group = `group-recommendations-and-voting`.

| Module | Responsibility | Used by |
| --- | --- | --- |
| `core/config` | Reads settings from environment variables (`.env`): `MOVIE_API_TOKEN`, `DATABASE_URL`, `FRONTEND_ORIGIN`, `SESSION_DAYS`, `COOKIE_SECURE` (D-64) | all |
| `core/clock` | `Clock` protocol and `SystemClock`; services take the current time from it, so tests can set it | all |
| `core/errors` | `AppError(status, code, message)` and one exception handler that produces `{"error": {"code", "message"}}` | all |
| `core/db` | SQLAlchemy engine and session, SQLite in WAL mode, foreign keys on, short transactions. State changes use `BEGIN IMMEDIATE` so that writes are serialized. | all |
| `core/auth` | Resolves the **Actor** of each request (`security-privacy.md`, Actor resolution) | all |
| `core/rate_limit` | In-memory sliding-window counters (sign-in per email, join per Client) | taste, rooms |
| `providers/` | `MovieDataProvider` interface, `TmdbProvider`, `FakeProvider` (`movie-data-api.md`, Adapter interface) | all |
| `services/movie_catalog` | Caching layer over the provider; returns MovieMatch `Movie` and `Genre` types (`movie-data-api.md`, Caching) | all |
| `services/cleanup` | A background loop every [10] minutes: deletes expired Rooms (`movie-night-rooms` 5.1), refreshes or purges cached Movie data (D-28) | all |
| `ranking/` | Pure scoring functions: `taste.py`, `personal.py` (`taste-profile-and-recommendations`), `group.py` (`group-recommendations-and-voting`) | taste, group |

The UML Design Class diagram shows the main backend classes of all three specs, their public operations and their dependencies. Ranking modules depend on nothing else, and only `MovieCatalog` reaches the `MovieDataProvider` interface, which `TmdbProvider` and `FakeProvider` realize.

![MovieMatch UML Design Class diagram](../../docs/diagrams/design-class.png)

Source: `docs/diagrams/design-class.puml`.

## Naming
| Element | Convention | Example |
| --- | --- | --- |
| Python modules, functions | `snake_case` | `room_service.py` |
| Python classes | `PascalCase` | `TasteProfile` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_INSPIRATION_MOVIES = 2` |
| React components and files | `PascalCase` | `RatingCard.tsx` |
| TypeScript variables, functions | `camelCase` | `roomCode` |
| Database tables / columns | `snake_case`, plural tables, singular columns | `ratings`, `rating.value` |
| API paths | plural nouns, kebab-case | `/api/rooms/{room_code}/votes` |
| Spec folders | `kebab-case` | `.kiro/specs/movie-night-rooms/` |
| Requirement IDs | Kiro's native format in specs (`Requirement N`, acceptance criteria `N.M`); `BR-<n>` for business rules | `4.2` in `movie-night-rooms`; `BR-6` |

- Use glossary terms in names: `inspiration_movie`, `preferred_genre` and `session_preference`, not `session_pick`; `room`, not `lobby`.
- Rating values are exactly `love`, `like`, `dislike`, `skip`.
- Requirement numbers restart in every spec. Outside its own spec, cite a criterion together with the spec folder name (for example `movie-night-rooms 4.2`), in code comments, test names, `tasks.md` and the traceability summary.

## API conventions
- JSON over HTTP, all routes under `/api`. Endpoints and schemas are defined in each feature's `design.md`.
- An action that is not create, read, update or delete may use a kebab-case action path under its resource, for example `POST /api/rooms/{room_code}/voting-start` (D-43).
- Status codes: 400 invalid input, 401 not signed in, 403 not allowed, 404 not found, 409 conflicting state (for example voting in a closed Room), 429 too many attempts, 503 Movie Data Provider unavailable.
- One error shape everywhere: `{"error": {"code": "ROOM_CLOSED", "message": "Voting has ended for this room."}}`.

### Error precedence (D-35)
A request is checked in this order, and the first failing check decides the response. The specs define the codes; this order decides which one wins when several apply. `ROOM_CLOSED` beats every other state code (`group-recommendations-and-voting` 5.9).

| Step | Check | Example codes |
| --- | --- | --- |
| 0 | Rate limit (sign-in, join) | 429 `TOO_MANY_ATTEMPTS` |
| 1 | Request shape: types, required fields, unknown fields | 400 `INVALID_INPUT` |
| 2 | Signed in at all | 401 `NOT_SIGNED_IN` |
| 3 | Actor type allowed for the endpoint | 403 `GUEST_CANNOT_RATE`, `GUEST_NOT_ALLOWED`, `GUEST_CANNOT_CREATE_ROOM` |
| 4 | Room exists and is not expired | 404 `ROOM_NOT_FOUND` |
| 5 | Actor belongs to the Room | 403 `NOT_A_PARTICIPANT` |
| 6 | Room is `closed` and the request is a change | 409 `ROOM_CLOSED` |
| 7 | Role or ownership | 403 `HOST_ONLY`, `FORBIDDEN` |
| 8 | Other state conditions | 409 `ROOM_NOT_COLLECTING`, `VOTING_NOT_OPEN`, `NOTICE_NOT_ACKNOWLEDGED`, `PROFILE_NOT_INITIALIZED`, … |
| 9 | Business validation of values | 400 `INVALID_RATING`, `INVALID_SESSION_PREFERENCE`, `INVALID_VOTE_TARGET`, … |
| 10 | Checks that need the Movie Data Provider | 404 `MOVIE_NOT_FOUND`, 503 `PROVIDER_UNAVAILABLE` |

Specific "existing participation" rules (`movie-night-rooms` 2.4, 2.11) run between steps 5 and 6, as those criteria require.

## Steering vs. specs
| Steering | Feature spec |
| --- | --- |
| Glossary and rules that hold across features | EARS requirements with IDs and acceptance criteria |
| Stack, layering, naming | Endpoints, data model, UI flow for the feature |
| Security, privacy, testing policy | Concrete limits: counts, weights, timeouts |
| Movie Data Provider selection criteria | The ranking formula and weights |

If a fact applies to more than one feature, it belongs in steering. Never copy steering text into specs; refer to the file. If a spec contradicts steering, fix one of them explicitly.

## Collaboration conventions
Git, review and definition of done are in `workflow.md`. Never commit secrets, real personal data, `.env` files or local database files.
