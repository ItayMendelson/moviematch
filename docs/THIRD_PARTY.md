# Third-Party Components, Data and Licenses

This file lists every third-party library, external API, data source and asset that MovieMatch uses, together with its license and attribution requirements.

Rules:
- **Status** is one of: `Proposed` (considered), `Approved` (chosen by the team, not installed yet), `Installed` (in a committed lock file), `Removed`.
- Record a license only after checking it at the official source, and note the source URL and the date checked. Until then, write `Not verified`.
- Do not paste code or assets of unknown license into the repository (see `.kiro/steering/security-privacy.md`).

## Libraries and tools
The entries below were approved by the team on 30 Dec 2026 (D-8, D-37, D-45); the frontend build and lint helpers marked D-63 were approved by a team member for task 1 on 2 Jan 2027 and wait for team confirmation (D-63, Proposed). `Installed` entries are in `backend/uv.lock` or `frontend/package-lock.json`, where the exact versions are.

| Name | Purpose | Status | License | Verified (source, date) |
| --- | --- | --- | --- | --- |
| FastAPI | Backend web framework | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/fastapi/json), 30 Dec 2026 |
| Pydantic | Data validation | Installed (through FastAPI) | MIT | [PyPI metadata](https://pypi.org/pypi/pydantic/json), 30 Dec 2026 |
| SQLAlchemy | Database access | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/sqlalchemy/json), 30 Dec 2026 |
| React | Frontend UI library (`react`, `react-dom`) | Installed | MIT | [npm registry](https://registry.npmjs.org/react/latest), 30 Dec 2026; `react-dom` 19.3.1 in the npm registry, 2 Jan 2027 |
| TypeScript | Typed JavaScript. Pinned to `~6.0.3`, because typescript-eslint 8.79.0 requires `<6.1.0` (D-63). | Installed | Apache-2.0 | [npm registry](https://registry.npmjs.org/typescript/latest), 30 Dec 2026 |
| Vite | Frontend build tool | Installed | MIT | [npm registry](https://registry.npmjs.org/vite/latest), 30 Dec 2026 |
| pytest | Backend tests | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/pytest/json), 30 Dec 2026 |
| ruff | Python lint and format | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/ruff/json), 30 Dec 2026 |
| Alembic | Database migrations; runs in the backend container at start | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/alembic/json), 30 Dec 2026 |
| httpx | Outbound HTTP calls from the backend; for now only the FastAPI test client (dev group) | Installed | BSD-3-Clause | [PyPI metadata](https://pypi.org/pypi/httpx/json), 30 Dec 2026 |
| mypy | Python static type checking | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/mypy/json), 30 Dec 2026 |
| ESLint | Frontend linting | Installed | MIT | [npm registry](https://registry.npmjs.org/eslint/latest), 30 Dec 2026 |
| Prettier | Frontend code formatting | Installed | MIT | [npm registry](https://registry.npmjs.org/prettier/latest), 30 Dec 2026 |
| Vitest | Frontend unit and component tests | Installed | MIT | [npm registry](https://registry.npmjs.org/vitest/latest), 30 Dec 2026 |
| @vitejs/plugin-react | Lets Vite compile React (D-63) | Installed | MIT | npm registry (`npm view @vitejs/plugin-react@6.4.0 license`), 2 Jan 2027 |
| @types/react, @types/react-dom | React type definitions for TypeScript (D-63) | Installed | MIT | npm registry (`npm view`, 19.3.4 and 19.3.0), 2 Jan 2027 |
| typescript-eslint | Lets ESLint read TypeScript (D-63) | Installed | MIT | npm registry (`npm view typescript-eslint@8.79.0 license`), 2 Jan 2027 |
| @eslint/js | ESLint's recommended JavaScript rules (D-63) | Installed | MIT | npm registry (`npm view @eslint/js@10.0.1 license`), 2 Jan 2027 |
| eslint-plugin-react-hooks | Checks the rules of React hooks (D-63) | Installed | MIT | npm registry (`npm view eslint-plugin-react-hooks@7.1.1 license`), 2 Jan 2027 |
| globals | Browser global names for the ESLint config (D-63) | Installed | MIT | npm registry (`npm view globals@17.15.1 license`), 2 Jan 2027 |
| Testing Library | Frontend component testing helpers | Approved | MIT | [npm registry](https://registry.npmjs.org/@testing-library/react/latest), 30 Dec 2026 |
| Playwright | End-to-end browser tests | Approved | Apache-2.0 | [npm registry](https://registry.npmjs.org/@playwright/test/latest), 30 Dec 2026 |
| uv | Python packaging and lock file | Approved | MIT or Apache-2.0 | [PyPI metadata](https://pypi.org/pypi/uv/json), 30 Dec 2026 |
| uvicorn | Web server that runs FastAPI | Installed | BSD-3-Clause | [PyPI metadata](https://pypi.org/pypi/uvicorn/json), 30 Dec 2026 |
| Docker | Containers (Confirmed tool, not a code dependency) | Confirmed | Not verified | — |
| nginx | Frontend container: static UI and `/api` reverse proxy (D-32) | Approved | BSD-2-Clause style (2-clause license text) | [nginx.org/LICENSE](https://nginx.org/LICENSE), 5 Dec 2026 |
| Hypothesis | Property-based tests (D-37) | Approved | MPL-2.0 (weak copyleft, file level). Accepted by the team (D-37). Used only in tests and not distributed with the app. | [PyPI metadata](https://pypi.org/pypi/hypothesis/json), 5 Dec 2026 |
| argon2-cffi | Password hashing with argon2id (D-37) | Approved | MIT | [PyPI metadata](https://pypi.org/pypi/argon2-cffi/json), 5 Dec 2026 |
| email-validator | Email syntax check through Pydantic (D-37) | Approved | Unlicense | [PyPI metadata](https://pypi.org/pypi/email-validator/json), 5 Dec 2026 |
| @axe-core/playwright | Accessibility checks in end-to-end tests (D-37) | Approved | MPL-2.0 (weak copyleft). Accepted by the team (D-37). Test-only. | [npm registry](https://registry.npmjs.org/@axe-core/playwright/latest), 5 Dec 2026 |
| GitHub MCP server (`github/github-mcp-server`) | Development tool: issues and pull requests for tasks, defects and traceability (D-45) | Approved | MIT | [GitHub repository metadata](https://api.github.com/repos/github/github-mcp-server), 5 Dec 2026 |

## External APIs and data sources
| Name | Purpose | Status | Terms, attribution and caching | Verified (source, date) |
| --- | --- | --- | --- | --- |
| TMDB API (Movie Data Provider) | Movie metadata, genre list, similarity and recommendation lists, poster images | Approved (D-18, D-61) | Non-commercial use with attribution. Approved logo and the notice from the API Terms §3 on the About screen. No caching longer than 6 months. No use "in connection with" ML or AI based applications, and no derivatives. The team decided how it reads both clauses (D-61). TMDB has not confirmed it, and **no compliance is claimed**. | [API Terms of Use](https://www.themoviedb.org/api-terms-of-use) (updated 20 Oct 2023), [FAQ](https://developer.themoviedb.org/docs/faq), [Rate limiting](https://developer.themoviedb.org/docs/rate-limiting), 5 Dec 2026 |

## Assets (images, icons, fonts)
| Name | Source | Status | License | Required attribution |
| --- | --- | --- | --- | --- |
| Big Shoulders (display font) | [xotypeco/big_shoulders](https://github.com/xotypeco/big_shoulders) (also on Google Fonts) | Confirmed font choice (D-52), self-hosted (D-49) | SIL Open Font License 1.1 (verified in the [repository license file](https://api.github.com/repos/xotypeco/big_shoulders/license), 18 Dec 2026) | Ship the OFL license file next to the font files |
| Instrument Sans (body font) | [Instrument/instrument-sans](https://github.com/Instrument/instrument-sans) (also on Google Fonts) | Confirmed font choice (D-52), self-hosted (D-49) | SIL Open Font License 1.1 (verified in the [repository license file](https://api.github.com/repos/Instrument/instrument-sans/license), 18 Dec 2026) | Ship the OFL license file next to the font files |
| TMDB logo | [TMDB logos and attribution](https://www.themoviedb.org/about/logos-attribution) | Approved | TMDB's branding rules (unmodified logo, approved versions only) | Less prominent than MovieMatch branding, with the non-endorsement notice |
| Poster images | Loaded at runtime from TMDB's image server; never stored or committed | Approved (D-50) | TMDB Content under the API Terms | Covered by the TMDB attribution |

## Project documents
| Document | Owner | Redistribution |
| --- | --- | --- |
| `docs/project-proposal.md` | MovieMatch team | Team's own work |
| `docs/course-requirements.md` | Course staff (transcription of the course's final-project guidelines) | **Requires instructor confirmation.** Do not assume it may be publicly redistributed. Keep the repository private, or remove the file before any public release, until permission is confirmed. |
| `docs/diagrams/*.puml` and `docs/diagrams/*.png` | MovieMatch team | Team's own work |
