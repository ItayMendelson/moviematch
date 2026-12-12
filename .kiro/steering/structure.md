---
inclusion: always
---
# Project Structure and Conventions

The layout is **Proposed** and assumes the stack in `tech.md`. Update this file in the same change that renames or moves a folder.

## Repository layout
```
moviematch/
├── .kiro/
│   ├── steering/        # persistent context (this folder)
│   ├── specs/<feature>/ # requirements.md, design.md, tasks.md per feature
│   ├── hooks/           # workflow automation
│   └── settings/        # mcp.json (no secrets)
├── backend/
│   ├── app/
│   │   ├── api/         # routers and request/response schemas
│   │   ├── services/    # business rules and use cases (rooms, voting, ratings)
│   │   ├── ranking/     # pure scoring functions, independent of the Movie Data Provider
│   │   ├── providers/   # Movie Data Provider adapter (the only code aware of it)
│   │   ├── models/      # database models
│   │   └── core/        # config, logging, errors
│   └── tests/           # unit/, integration/, fixtures/
├── frontend/
│   ├── src/             # components/, pages/, api/, hooks/, styles/tokens.css (design tokens)
│   ├── public/fonts/    # self-hosted Outfit and Inter files with their OFL license files
│   └── tests/
├── docs/                # proposal, course requirements, THIRD_PARTY.md, DECISIONS.md, TRACEABILITY.md (planned)
│   └── diagrams/        # PlantUML sources (.puml) and PNG exports: use-case, deployment, domain-class, seq-* (design sequence diagrams)
├── .env.example         # planned, created with the first code
├── compose file         # planned (Docker Compose, Proposed), created with the first implementation task
└── README.md
```

Docker is Confirmed (see `tech.md`). A `Dockerfile` is planned in `backend/` and in `frontend/`, next to the code it packages. No Docker files exist yet. Do not create them outside an implementation task.

## Layering
Dependencies point one way: `api -> services -> ranking / models / providers`.
- Routers validate input and delegate. No business rules.
- Services enforce the business rules from `product.md` and cite rule IDs (for example `# BR-6`).
- Ranking receives plain data and returns scores. No network, database or Movie Data Provider access.
- The adapter in `providers/` is the only code that talks to the Movie Data Provider. Everything else uses MovieMatch's own types.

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

## API conventions (Proposed)
- JSON over HTTP, all routes under `/api`. Endpoints and schemas are defined in each feature's `design.md`.
- An action that is not create, read, update or delete may use a kebab-case action path under its resource, for example `POST /api/rooms/{room_code}/voting-start` (D-43, Proposed).
- Status codes: 400 invalid input, 401 not signed in, 403 not allowed, 404 not found, 409 conflicting state (for example voting in a closed Room), 429 too many attempts, 503 Movie Data Provider unavailable.
- One error shape everywhere: `{"error": {"code": "ROOM_CLOSED", "message": "Voting has ended for this room."}}`.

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
