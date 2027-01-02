# Implementation Plan: Taste Profile and Personal Recommendations

## Overview

Task plan of this spec (D-54). Waves and cross-spec dependencies are in `docs/TASK-PLAN.md`. Criteria are cited as `N.M` of this spec's `requirements.md`; properties as P1–P11 of `design.md` "Correctness Properties". Tasks marked `*` are optional and can be postponed without blocking the required plan.

This spec also owns the shared foundation (wave W0), because it is implemented first. The foundation follows steering, which Kiro does not load automatically for every task:
#[[file:.kiro/steering/structure.md]]
#[[file:.kiro/steering/movie-data-api.md]]
#[[file:.kiro/steering/security-privacy.md]]

## Tasks

- [x] 1. Scaffold the repository and containers
  - Create `backend/` (FastAPI, `uv`, ruff, mypy, pytest) and `frontend/` (React, TypeScript, Vite, ESLint, Prettier, Vitest) in the layout of `structure.md`
  - Add the two Dockerfiles, the Compose file with the SQLite volume, nginx forwarding `/api` (D-32), and `.env.example` without secrets
  - Pin the Python version (`.python-version`, backend Dockerfile) and the Node version (`frontend/package.json` `engines`, frontend Dockerfile) to releases that every dependency supports, start the containers once, and record both versions in `tech.md`
  - Replace "Pending implementation" in the README with the prerequisites, configuration and run commands, and keep them current in later tasks
  - Wave W0. Depends on: none
  - _Requirements: 11.2, 11.3_

- [x] 2. Build the shared backend core
  - [x] 2.1 Implement `core/config`, `core/errors` (one `{"error": {code, message}}` handler) and `core/db` (WAL, foreign keys, `BEGIN IMMEDIATE` helper); set up Alembic and the first migration with the `users` and `sessions` tables of `design.md` "Data Models"
    - Wave W0. Depends on: 1
    - _Requirements: 10.2, 11.6_
  - [x] 2.2 Implement Sessions and Actor resolution in `core/auth` (hashed `mm_session` tokens; Registered User, Guest and anonymous Actor types) as in `security-privacy.md`. The Guest token lookup needs the `participants` table, so `movie-night-rooms` 2 adds it; until then, tests supply a Guest Actor through a dependency override
    - Wave W0. Depends on: 2.1
    - _Requirements: 2.4, 2.7, 9.3, 11.2_
  - [x] 2.3 Implement `core/rate_limit` (in-memory sliding window behind a lock, D-38, D-59)
    - Wave W0. Depends on: 2.1
    - _Requirements: 2.5_
  - [x]* 2.4 Write unit tests for error precedence and the rate-limit window
    - Wave W0. Depends on: 2.1, 2.3
    - _Requirements: 2.5_

- [ ] 3. Build the Movie Data Provider adapter and `MovieCatalog`
  - [ ] 3.1 Define `MovieDataProvider`, implement `FakeProvider` with synthetic Movies, some of them marked as adult (D-39, D-40), and `TmdbProvider` (timeouts, retries, `include_adult=false`, `en-US`)
    - Wave W0. Depends on: 2.1
    - _Requirements: 10.1, 10.2, 10.4, 11.3, 11.7_
  - [ ] 3.2 Implement `MovieCatalog` with the `movies`, `genres` and `provider_cache` tables (Alembic migration) and the D-28 cache durations; add `GET /api/movies/search` and `GET /api/genres`
    - Wave W0. Depends on: 3.1
    - _Requirements: 6.8, 10.2, 10.3_
  - [ ] 3.3 Write adapter tests with `httpx.MockTransport` for 404, 429, 5xx, timeouts, missing fields and malformed JSON; and for adult content (D-40): every request that accepts it sends `include_adult=false`, and items marked as adult are dropped from search, popular, recommendations, similar and discover. The same tests cover `movie-night-rooms` 3.15 and `group-recommendations-and-voting` 2.12
    - Wave W0. Depends on: 3.1
    - _Requirements: 5.10, 8.10, 10.1, 10.2, 10.4_

- [x] 4. Build the frontend shell and design tokens
  - Add `styles/tokens.css` with the D-52 tokens, self-hosted Big Shoulders and Instrument Sans with their OFL files, the `src/api/` client, routing for the screens in `frontend-conventions.md`, the state card (loading, empty, error with retry) and the About screen with the attribution, linked from one shared footer that every screen uses
  - Add both themes to `tokens.css` and the theme switch (device setting first, choice kept in `localStorage`) to the header and to the top row of Sign in, Register and Join (D-82)
  - Add a unit test that recomputes both contrast tables of `frontend-conventions.md` from `tokens.css`
  - Wave W0. Depends on: 1
  - _Requirements: 8.5, 11.4, 11.7, 11.8_

- [ ] 5. Implement accounts
  - [ ] 5.1 Implement `AuthService` and the register, sign-in and sign-out endpoints (argon2id, email-validator, one message for all credential errors)
    - Wave W1. Depends on: 2.2, 2.3
    - _Requirements: 1.1–1.9, 2.1–2.7_
  - [ ] 5.2 Implement `PrivacyNoticeService` and `POST /api/me/privacy-notice`; `GET /api/me`
    - Wave W1. Depends on: 5.1
    - _Requirements: 4.1–4.4, 5.1_
  - [ ] 5.3 Build the sign-in, register and privacy-notice screens
    - Wave W1. Depends on: 4, 5.1, 5.2
    - _Requirements: 1.4, 4.1, 4.3, 4.4_
  - [ ] 5.4 Write one integration test per criterion of Requirements 1, 2 and 4
    - Wave W1. Depends on: 5.1, 5.2
    - _Requirements: 1, 2, 4_

- [x] 6. Implement the pure taste and personal ranking
  - [x] 6.1 Implement `ranking.taste` (genre affinity with smoothing, `T(c)`) and `ranking.personal` (seeds, `S(c)`, `P(c)`, ordering)
    - Wave W1. Depends on: none (pure functions; can start in parallel with W0)
    - _Requirements: 6.3, 7.1, 8.1–8.3, 8.9_
  - [x] 6.2 Add the verified examples of `design.md` §3.2 and §3.3 as fixed unit tests
    - Wave W1. Depends on: 6.1
    - _Requirements: 7.1, 8.1_
  - [ ]* 6.3 Write property-based tests for P1–P4, P6, P7 and the static purity check P8
    - Wave W1. Depends on: 6.1
    - _Requirements: 6.3, 7.1, 7.2, 8.1–8.3, 8.9_

- [ ] 7. Implement Rating and Onboarding
  - [ ] 7.1 Add the `ratings` table (Alembic migration) and implement `RatingService` and the Rating `PUT` (notice check, value check, Movie check through `MovieCatalog`, upsert)
    - Wave W1. Depends on: 3.2, 5.2
    - _Requirements: 6.1–6.8, 4.2_
  - [ ] 7.2 Implement `OnboardingService`, the `shown_movies` table (Alembic migration) and its `PUT`, and `GET /api/onboarding/movies` (popular list, at most [10] pages)
    - Wave W1. Depends on: 3.2, 7.1
    - _Requirements: 5.1, 5.4, 5.5, 5.7, 5.8, 5.10, 6.4_
  - [ ] 7.3 Build the Onboarding screen: swipe card, four Rating buttons, four swipe directions, film-strip progress (mockup `docs/ui/onboarding.png`)
    - Wave W1. Depends on: 4, 7.2
    - _Requirements: 5.2–5.6, 5.9, 11.5_
  - [ ] 7.4 Write integration tests per criterion of Requirements 5 and 6, and component tests for the Rating controls
    - Wave W1. Depends on: 7.1, 7.2, 7.3
    - _Requirements: 5, 6, 11.5_

- [ ] 8. Implement the Taste Profile and Personal Recommendations
  - [ ] 8.1 Implement `TasteProfileService` and `GET …/taste-profile` (computed on demand, owner only)
    - Wave W1. Depends on: 6.1, 7.1
    - _Requirements: 7.1–7.5, 9.1, 9.2_
  - [ ] 8.2 Implement `PersonalRecommendationService` and `GET …/recommendations` (candidate pool, popular-list fallback, 409 before initialization, 503 on provider failure)
    - Wave W1. Depends on: 3.2, 8.1
    - _Requirements: 8.1–8.10_
  - [ ] 8.3 Build the "Picked for you" screen (mockup `docs/ui/recommendations.png`)
    - Wave W1. Depends on: 4, 8.2
    - _Requirements: 8.4, 8.5, 5.6_
  - [ ] 8.4 Write integration tests per criterion of Requirements 7 and 8, and the privacy tests P9 and P10
    - Wave W1. Depends on: 8.1, 8.2
    - _Requirements: 7, 8, 9.1–9.5_

- [ ]* 9. Implement the Rating history
  - Paginated history endpoint, change a Rating from the list, empty-state text, provider-down entries; history screen
  - Wave W1. Depends on: 7.1, 4
  - _Requirements: 12.1–12.6_

- [ ] 10. Implement account deletion across specs
  - `AccountService` with confirmation, calling `RoomMembershipService.handle_account_deleted` in one transaction (sequence `seq-account-deletion.puml`); account-menu action in the UI; test P11
  - Wave W4. Depends on: 5.1, `movie-night-rooms` task 7, `group-recommendations-and-voting` task 5
  - _Requirements: 3.1–3.8_

- [ ] 11. Verify the non-functional requirements
  - [ ] 11.1 End-to-end Journey 1 in Playwright with `FakeProvider`: register, notice, Onboarding, Personal Recommendations
    - Wave W4. Depends on: 5.3, 7.3, 8.3
    - _Requirements: 5, 6, 8_
  - [ ] 11.2 axe checks on every screen of this spec and a manual keyboard pass
    - Wave W4. Depends on: 11.1
    - _Requirements: 11.4, 11.5_
  - [ ]* 11.3 Performance script: [20] concurrent users for 60 s in the reference environment
    - Wave W4. Depends on: 8.2
    - _Requirements: 11.1_
  - [ ] 11.4 Security and privacy checks: token never in a response, schema check, log capture
    - Wave W4. Depends on: 8.4
    - _Requirements: 9.4, 11.3, 11.6_

## Notes

The graph below covers only the tasks of this spec. It follows the waves (W0 to W4) and the `Depends on` lines above; a parent task is done when its subtasks are done. Dependencies on tasks of other specs are in `docs/TASK-PLAN.md` ("Dependencies between specs") and must be finished first.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1"] },
    { "id": 1, "tasks": ["2.1", "4"] },
    { "id": 2, "tasks": ["2.2", "2.3", "3.1"] },
    { "id": 3, "tasks": ["2.4", "3.2", "3.3"] },
    { "id": 4, "tasks": ["5.1", "6.1"] },
    { "id": 5, "tasks": ["5.2", "6.2", "6.3"] },
    { "id": 6, "tasks": ["5.3", "5.4", "7.1"] },
    { "id": 7, "tasks": ["7.2", "8.1", "9"] },
    { "id": 8, "tasks": ["7.3", "8.2"] },
    { "id": 9, "tasks": ["7.4", "8.3", "8.4"] },
    { "id": 10, "tasks": ["10", "11.1", "11.3", "11.4"] },
    { "id": 11, "tasks": ["11.2"] }
  ]
}
```
