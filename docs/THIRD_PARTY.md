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
| nginx | Frontend container: static UI and `/api` reverse proxy (D-32) | Proposed | BSD-2-Clause style (2-clause license text) | [nginx.org/LICENSE](https://nginx.org/LICENSE), 5 Dec 2026 |
| Hypothesis | Property-based tests (D-37) | Proposed | MPL-2.0 (weak copyleft, file level). **Flag for team review** (`tech.md` dependency policy). Used only in tests and not distributed with the app. | [PyPI metadata](https://pypi.org/pypi/hypothesis/json), 5 Dec 2026 |
| argon2-cffi | Password hashing with argon2id (D-37) | Proposed | MIT | [PyPI metadata](https://pypi.org/pypi/argon2-cffi/json), 5 Dec 2026 |
| email-validator | Email syntax check through Pydantic (D-37) | Proposed | Unlicense | [PyPI metadata](https://pypi.org/pypi/email-validator/json), 5 Dec 2026 |
| @axe-core/playwright | Accessibility checks in end-to-end tests (D-37) | Proposed | MPL-2.0 (weak copyleft). **Flag for team review.** Test-only. | [npm registry](https://registry.npmjs.org/@axe-core/playwright/latest), 5 Dec 2026 |
| GitHub MCP server (`github/github-mcp-server`) | Development tool: issues and pull requests for tasks, defects and traceability (D-45) | Proposed | MIT | [GitHub repository metadata](https://api.github.com/repos/github/github-mcp-server), 5 Dec 2026 |

## External APIs and data sources
| Name | Purpose | Status | Terms, attribution and caching | Verified (source, date) |
| --- | --- | --- | --- | --- |
| TMDB API (Movie Data Provider) | Movie metadata, genre list, similarity and recommendation lists, poster images | Preferred (D-18), subject to licensing clarification | Non-commercial use with attribution. Approved logo and the notice from the API Terms §3 on the About screen. No caching longer than 6 months. No use "in connection with" ML or AI based applications, and no derivatives. Both are open questions (F-22). **No compliance is claimed** until TMDB answers. | [API Terms of Use](https://www.themoviedb.org/api-terms-of-use) (updated 20 Oct 2023), [FAQ](https://developer.themoviedb.org/docs/faq), [Rate limiting](https://developer.themoviedb.org/docs/rate-limiting), 5 Dec 2026 |

## Assets (images, icons, fonts)
| Name | Source | Status | License | Required attribution |
| --- | --- | --- | --- | --- |
| Big Shoulders (display font) | [xotypeco/big_shoulders](https://github.com/xotypeco/big_shoulders) (also on Google Fonts) | Confirmed font choice (D-52), self-hosted (D-49, Proposed) | SIL Open Font License 1.1 (verified in the [repository license file](https://api.github.com/repos/xotypeco/big_shoulders/license), 18 Dec 2026) | Ship the OFL license file next to the font files |
| Instrument Sans (body font) | [Instrument/instrument-sans](https://github.com/Instrument/instrument-sans) (also on Google Fonts) | Confirmed font choice (D-52), self-hosted (D-49, Proposed) | SIL Open Font License 1.1 (verified in the [repository license file](https://api.github.com/repos/Instrument/instrument-sans/license), 18 Dec 2026) | Ship the OFL license file next to the font files |
| TMDB logo | [TMDB logos and attribution](https://www.themoviedb.org/about/logos-attribution) | Proposed | TMDB's branding rules (unmodified logo, approved versions only) | Less prominent than MovieMatch branding, with the non-endorsement notice |
| Poster images | Loaded at runtime from TMDB's image server; never stored or committed | Proposed (D-50) | TMDB Content under the API Terms | Covered by the TMDB attribution |

## Project documents
| Document | Owner | Redistribution |
| --- | --- | --- |
| `docs/project-proposal.md` | MovieMatch team | Team's own work |
| `docs/course-requirements.md` | Course staff (transcription of the course's final-project guidelines) | **Requires instructor confirmation.** Do not assume it may be publicly redistributed. Keep the repository private, or remove the file before any public release, until permission is confirmed. |
| `docs/diagrams/*.puml` and `docs/diagrams/*.png` | MovieMatch team | Team's own work |
