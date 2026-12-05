---
inclusion: always
---

# Repository Structure and Naming

## Layout
```
moviematch/
  backend/
    app/
      api/          # FastAPI routers, request/response schemas
      services/     # business rules (onboarding, rooms, ranking, voting)
      repositories/ # database access
      providers/    # external adapters (tmdb.py, base interface)
      models/       # SQLAlchemy models
      core/         # config, logging, errors
    tests/          # unit/, integration/, mirrors app/ structure
    alembic/
  frontend/
    src/            # components/, pages/, api/, hooks/
    tests/
  docs/             # README support, THIRD_PARTY.md, diagrams sources
  .kiro/
    steering/       # persistent context (this folder)
    specs/          # one folder per feature: requirements, design, tasks
    hooks/          # workflow automation
    settings/       # mcp.json (no secrets)
  docker-compose.yml
  .env.example
  README.md
```

## Naming
- Python: `snake_case` modules, functions, variables; `PascalCase` classes; `UPPER_SNAKE` constants.
- TypeScript: `camelCase` variables/functions; `PascalCase` components and types; one component per file named after it.
- API paths: plural nouns, kebab-case, e.g. `/api/v1/rooms/{room_code}/votes`.
- Database: `snake_case` plural table names, singular column names.
- Spec folders: short kebab-case feature names (e.g. `room-voting`).
- Requirement IDs: `R<number>.<criterion>` as generated in specs; business rules use `BR-<n>` from `product.md`.

## Steering vs. specs (avoid duplication)
- Steering holds stable, cross-cutting facts: domain terms, business rules, conventions, architecture principles, diagrams.
- Specs hold feature behavior: requirements, design, tasks. Reference steering by name; do not copy it.
- If a spec contradicts steering, fix the spec or update steering explicitly. Never leave both.
