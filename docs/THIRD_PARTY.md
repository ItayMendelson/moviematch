# Third-Party Components, Data and Licenses

This file lists every third-party library, external API, data source and asset that MovieMatch uses, together with its license and attribution requirements.

Rules:
- **Status** is one of: `Proposed` (considered, not installed), `Installed` (in a committed lock file), `Removed`.
- Record a license only after checking it at the official source, and note the source URL and the date checked. Until then, write `Not verified`.
- Do not paste code or assets of unknown license into the repository (see `.kiro/steering/security-privacy.md`).

## Libraries and tools
No dependencies are installed yet. The entries below are Proposed in `.kiro/steering/tech.md`.

| Name | Purpose | Status | License | Verified (source, date) |
| --- | --- | --- | --- | --- |
| FastAPI | Backend web framework | Proposed | Not verified | — |
| Pydantic | Data validation | Proposed | Not verified | — |
| SQLAlchemy | Database access | Proposed | Not verified | — |
| React | Frontend UI library | Proposed | Not verified | — |
| TypeScript | Typed JavaScript | Proposed | Not verified | — |
| Vite | Frontend build tool | Proposed | Not verified | — |
| pytest | Backend tests | Proposed | Not verified | — |
| ruff | Python lint and format | Proposed | Not verified | — |
| Alembic | Database migrations | Proposed | Not verified | — |
| httpx | Outbound HTTP calls from the backend | Proposed | Not verified | — |
| mypy | Python static type checking | Proposed | Not verified | — |
| ESLint | Frontend linting | Proposed | Not verified | — |
| Prettier | Frontend code formatting | Proposed | Not verified | — |
| Vitest | Frontend unit and component tests | Proposed | Not verified | — |
| Testing Library | Frontend component testing helpers | Proposed | Not verified | — |
| Playwright | End-to-end browser tests | Proposed | Not verified | — |
| Docker | Containers (Confirmed tool, not a code dependency) | Confirmed | Not verified | — |

## External APIs and data sources
| Name | Purpose | Status | Terms, attribution and caching | Verified (source, date) |
| --- | --- | --- | --- | --- |
| Movie Data Provider | Movie metadata and recommendations | Open. TMDB is a candidate. | Not verified. See `.kiro/steering/movie-data-api.md`. | — |

## Assets (images, icons, fonts)
| Name | Source | Status | License | Required attribution |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

## Project documents
| Document | Owner | Redistribution |
| --- | --- | --- |
| `docs/project-proposal.md` | MovieMatch team | Team's own work |
| `docs/course-requirements.md` | Course staff (transcription of the course's final-project guidelines) | **Requires instructor confirmation.** Do not assume it may be publicly redistributed. Keep the repository private, or remove the file before any public release, until permission is confirmed. |
| `docs/diagrams/*.puml` and `docs/diagrams/*.png` | MovieMatch team | Team's own work |
