# Third-Party Components, Data and Licenses

This file lists every third-party library, external API, data source and asset that MovieMatch uses, together with its license and attribution requirements.

Rules:
- **Status** is one of: `Proposed` (considered), `Approved` (chosen by the team, not installed yet), `Installed` (in a committed lock file), `Removed`.
- Record a license only after checking it at the official source, and note the source URL and the date checked. Until then, write `Not verified`.
- Do not paste code or assets of unknown license into the repository (see `.kiro/steering/security-privacy.md`).

## Libraries and tools
The entries below were approved by the team on 30 Dec 2026 (D-8, D-37, D-45); the frontend build and lint helpers marked D-63 were approved by a team member for task 1 on 2 Jan 2027 and wait for team confirmation (D-63, Proposed). The packages marked D-80 and D-81 were approved by a team member for `taste-profile-and-recommendations` task 4 on 2 Jan 2027 and wait for team confirmation (Proposed). `Installed` entries are in `backend/uv.lock` or `frontend/package-lock.json`, where the exact versions are.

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
| httpx | Outbound HTTP calls from the backend: `TmdbProvider` (runtime dependency, D-70) and the test client; `httpx.MockTransport` in adapter tests | Installed | BSD-3-Clause | [PyPI metadata](https://pypi.org/pypi/httpx/json), 30 Dec 2026 |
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
| Testing Library (`@testing-library/react`, `@testing-library/dom`) | Frontend component testing helpers (D-81) | Installed | MIT | npm registry (`npm view @testing-library/react@16.3.3 license`, `@testing-library/dom@10.4.2`), 2 Jan 2027 |
| Playwright (`@playwright/test`) | End-to-end browser tests, and the screenshots of the `unslop-ui` review (D-81). The browser itself is downloaded with `npx playwright install chromium` into the user's cache, not into the repository. | Installed | Apache-2.0 | npm registry (`npm view @playwright/test@1.66.1 license`), 2 Jan 2027 |
| react-router | Client-side routing, declarative mode (D-80) | Installed | MIT | npm registry (`npm view react-router@8.5.5 license engines peerDependencies`), 2 Jan 2027 |
| jsdom | DOM environment for Vitest component tests (D-81) | Installed | MIT | npm registry (`npm view jsdom@31.3.0 license engines`), 2 Jan 2027 |
| uv | Python packaging and lock file | Approved | MIT or Apache-2.0 | [PyPI metadata](https://pypi.org/pypi/uv/json), 30 Dec 2026 |
| uvicorn | Web server that runs FastAPI | Installed | BSD-3-Clause | [PyPI metadata](https://pypi.org/pypi/uvicorn/json), 30 Dec 2026 |
| Docker | Containers (Confirmed tool, not a code dependency) | Confirmed | Not verified | — |
| nginx | Frontend container: static UI and `/api` reverse proxy (D-32) | Approved | BSD-2-Clause style (2-clause license text) | [nginx.org/LICENSE](https://nginx.org/LICENSE), 5 Dec 2026 |
| Hypothesis | Property-based tests (D-37). Version 6.179.0, a backend dev dependency. Brings `sortedcontainers` 2.4.0 (Apache-2.0). | Installed | MPL-2.0 (weak copyleft, file level). Accepted by the team (D-37). Used only in tests and not distributed with the app. | [PyPI metadata](https://pypi.org/pypi/hypothesis/6.179.0/json) and [sortedcontainers](https://pypi.org/pypi/sortedcontainers/2.4.0/json), 2 Jan 2027 |
| argon2-cffi | Password hashing with argon2id (D-37). Brings `argon2-cffi-bindings` (MIT), `cffi` (MIT-0) and `pycparser` (BSD-3-Clause), checked on PyPI on 2 Jan 2027. | Installed | MIT | [PyPI metadata](https://pypi.org/pypi/argon2-cffi/json), 5 Dec 2026 |
| email-validator | Email syntax check at registration, without DNS lookups (D-37, D-65). Brings `dnspython` (ISC, installed but never used because deliverability checks are off) and `idna` (BSD-3-Clause), checked on PyPI on 2 Jan 2027. | Installed | Unlicense | [PyPI metadata](https://pypi.org/pypi/email-validator/json), 5 Dec 2026 |
| @axe-core/playwright | Accessibility checks in end-to-end tests (D-37) | Approved | MPL-2.0 (weak copyleft). Accepted by the team (D-37). Test-only. | [npm registry](https://registry.npmjs.org/@axe-core/playwright/latest), 5 Dec 2026 |
| GitHub MCP server (`github/github-mcp-server`) | Development tool: issues and pull requests for tasks, defects and traceability (D-45) | Approved | MIT | [GitHub repository metadata](https://api.github.com/repos/github/github-mcp-server), 5 Dec 2026 |

## External APIs and data sources
| Name | Purpose | Status | Terms, attribution and caching | Verified (source, date) |
| --- | --- | --- | --- | --- |
| TMDB API (Movie Data Provider) | Movie metadata, genre list, similarity and recommendation lists, poster images | Approved (D-18, D-61) | Non-commercial use with attribution. Approved logo and the notice from the API Terms §3 on the About screen. No caching longer than 6 months. No use "in connection with" ML or AI based applications, and no derivatives. The team decided how it reads both clauses (D-61). TMDB has not confirmed it, and **no compliance is claimed**. | [API Terms of Use](https://www.themoviedb.org/api-terms-of-use) (updated 20 Oct 2023), [FAQ](https://developer.themoviedb.org/docs/faq), [Rate limiting](https://developer.themoviedb.org/docs/rate-limiting), 5 Dec 2026 |

## Assets (images, icons, fonts)
| Name | Source | Status | License | Required attribution |
| --- | --- | --- | --- | --- |
| Big Shoulders (display font) | [xotypeco/big_shoulders](https://github.com/xotypeco/big_shoulders), commit `8ba99c9e347396d828b263b8b818269cb99eb27c`, files `Big-Shoulders/fonts/webfonts/BigShouldersDisplay-ExtraBold.woff2` and `-Black.woff2`, and `OFL.txt` | Installed in `frontend/public/fonts/`, self-hosted (D-49, D-83). Downloaded unmodified on 2 Jan 2027. | SIL Open Font License 1.1 (verified in the [repository license file](https://api.github.com/repos/xotypeco/big_shoulders/license), 18 Dec 2026) | OFL file shipped as `BigShoulders-OFL.txt`. SHA-256: ExtraBold `c45109c4bf595fa4eb369231ab95a0cc67c4c71ae0ba4af1b636a18b89650272`, Black `1343ffcbd04d864332b46bb3c866b5f9175dffbf31f27205c16a2877a0c13f9a`, OFL `338f9c050f19daeda1d597243faf79f3a3d437c338af58cb7047617d0ce08771` |
| Instrument Sans (body font) | [Instrument/instrument-sans](https://github.com/Instrument/instrument-sans), commit `7fa22308a3d0c94ee2b3cd537a1196b65db34a3e`, files `fonts/webfonts/InstrumentSans-Regular.woff2`, `-Medium.woff2`, `-SemiBold.woff2`, and `OFL.txt` | Installed in `frontend/public/fonts/`, self-hosted (D-49, D-83). Downloaded unmodified on 2 Jan 2027. | SIL Open Font License 1.1 (verified in the [repository license file](https://api.github.com/repos/Instrument/instrument-sans/license), 18 Dec 2026) | OFL file shipped as `InstrumentSans-OFL.txt`. SHA-256: Regular `f28af62faa9eec1e5482cf6e2a3e06bc865fa2fa6937bd56c14d2be23c9b4c46`, Medium `65d25fc111c40fd6b481d9db860af365730752228dfd8a246e79648d8a01f02a`, SemiBold `04235f235483213906d69cafb7a87ee197adaffacb081c8a7f809d00f9b353cd`, OFL `9e27a72ed30eb49a08678f6a5d6ed98ec7ba5368f541637ee0683ec9134ef966` |
| TMDB logo | [TMDB logos and attribution](https://www.themoviedb.org/about/logos-attribution), the "short" blue SVG (`blue_short`), downloaded unmodified on 2 Jan 2027 as `frontend/public/tmdb-logo.svg` (D-83). SHA-256 `8e7b30f73a4020692ccca9c88bafe5dcb6f8a62a4c6bc55cd9ba82bb2cd95f6c`, which is also the hash in TMDB's file name. It is a brand asset, not open-licensed, and is the one provider asset committed to the repository (`movie-data-api.md` rule 9 forbids provider images and data, not the logo). | Installed | TMDB's branding rules (unmodified logo, approved versions only). Not verified beyond the attribution page. | Less prominent than MovieMatch branding, with the non-endorsement notice |
| Poster images | Loaded at runtime from TMDB's image server; never stored or committed | Approved (D-50) | TMDB Content under the API Terms | Covered by the TMDB attribution |

## Project documents
| Document | Owner | Redistribution |
| --- | --- | --- |
| `docs/project-proposal.md` | MovieMatch team | Team's own work |
| `docs/course-requirements.md` | Course staff (transcription of the course's final-project guidelines) | **Requires instructor confirmation.** Do not assume it may be publicly redistributed. Keep the repository private, or remove the file before any public release, until permission is confirmed. |
| `docs/diagrams/*.puml` and `docs/diagrams/*.png` | MovieMatch team | Team's own work |
