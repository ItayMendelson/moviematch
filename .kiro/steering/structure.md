---
inclusion: always
---

# Project Structure and Conventions

The layout below is **Proposed**. It assumes the proposed stack in `tech.md` and must be updated if the stack changes. Keep this file consistent with the actual repository: if a folder is renamed, update this file in the same change.

## Repository layout (Proposed)

```
MovieMatch/
├── .kiro/
│   ├── steering/        # Project-wide rules (this folder)
│   └── specs/<feature>/ # requirements.md, design.md, tasks.md per feature
├── backend/
│   ├── app/
│   │   ├── api/         # HTTP routes: parse input, call services, return output
│   │   ├── services/    # Business rules and use cases (rooms, voting, ratings)
│   │   ├── ranking/     # Pure, provider-independent scoring functions
│   │   ├── providers/   # The movie data provider adapter (the only provider-aware code)
│   │   ├── models/      # Database models
│   │   └── schemas/     # Request/response data shapes
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/  # Reusable UI pieces
│   │   ├── pages/       # One file per screen
│   │   └── api/         # Functions that call the backend
│   └── tests/
├── docs/
│   └── diagrams/        # PlantUML sources (.puml) and image exports
└── README.md
```

## Architectural layering

Dependencies point in one direction only: `api → services → ranking / models / providers`.

- **Routes** contain no business rules. They validate input and delegate to services.
- **Services** enforce business rules from `product.md`.
- **Ranking** never touches the network, the database or a provider. It receives plain data and returns scores. This keeps it testable and provider-independent.
- **Providers** are the only code that talks to the external movie API. Everything else uses MovieMatch's own data types.

**Why:** a beginner team can find where each rule lives, and changing the movie provider affects one folder only.

## Naming conventions

| Element | Convention | Example |
| --- | --- | --- |
| Python modules and functions | `snake_case` | `room_service.py`, `select_inspiration_movies()` |
| Python classes | `PascalCase` | `TasteProfile` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_INSPIRATION_MOVIES = 2` |
| React components and their files | `PascalCase` | `RatingCard.tsx` |
| TypeScript variables and functions | `camelCase` | `roomCode`, `submitVote()` |
| Database tables | `snake_case`, plural | `ratings`, `rooms` |
| Spec folders | `kebab-case` | `.kiro/specs/movie-night-rooms/` |

- Use the glossary terms from `product.md` in names: `inspiration_movie`, not `session_pick`; `room`, not `lobby`.
- Rating values are named exactly `LOVE`, `LIKE`, `DISLIKE`, `SKIP`.

## API conventions (Proposed)

- JSON over HTTP, with all routes under `/api`. Resource names are plural nouns, and actions use HTTP verbs, for example `POST /api/rooms`.
- Use correct status codes: 400 for invalid input, 401 when not signed in, 403 when not allowed, 404 when not found, 409 for a conflicting state such as voting in a closed Room.
- Every error uses one shape: `{"error": {"code": "ROOM_CLOSED", "message": "Voting has ended for this room."}}`.
- The exact endpoints and database schemas are **Open** and are defined in each feature's `design.md`.

## Steering vs. specs

| Steering (`.kiro/steering/`) | Feature spec (`.kiro/specs/<feature>/`) |
| --- | --- |
| Glossary and rules that hold across features | EARS requirements with IDs and acceptance criteria |
| Stack, layering, naming | Endpoints, data model and UI flow for that feature |
| Security, privacy and testing policies | Concrete limits: counts, weights, timeouts |
| Provider-selection criteria | The ranking formula and its weights |

Rule of thumb: if a fact applies to more than one feature, it belongs in steering. Otherwise it belongs in the feature's spec. Never copy steering text into specs; refer to the steering file instead.

## Collaboration conventions (Proposed)

- **Branches:** `main` is always runnable. Work happens on short-lived branches named `feature/<spec-name>` or `fix/<short-description>`.
- **Pull requests:** at least one other team member reviews every change before it merges, including AI-generated code. The reviewer checks it against the spec.
- **Commits:** a short imperative summary. Reference the spec task or requirement ID when there is one, for example `Add inspiration movie limit (req 3.2)`.
- **Changes to steering** need team agreement, because they affect every future task.
- Never commit secrets, real personal data, `.env` files or local database files. `.gitignore` already excludes them.
- Task, bug and communication tools (for example Jira, Slack or Discord) are **Open**.
