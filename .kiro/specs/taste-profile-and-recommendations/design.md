# Design: Taste Profile and Personal Recommendations

Spec folder: `taste-profile-and-recommendations`. Baseline: `requirements.md` on `main` at commit `b91de7d`. Criteria are cited as `taste-profile-and-recommendations N.M`, or `N.M` inside this file.

Status labels follow `product.md`: **Confirmed** (approved by the team), **Proposed** (a working default that needs approval), **Open** (undecided). Decision IDs (D-n) refer to `docs/DECISIONS.md`. Values in [brackets] are tunable and change only through `docs/DECISIONS.md`.

This file also holds the **shared foundation** used by all three specs (section 2.2). `movie-night-rooms/design.md` and `group-recommendations-and-voting/design.md` refer to it and do not repeat it. `tech.md` points here for the details (D-31).

UML diagrams are PlantUML sources in `docs/diagrams/` (D-9, D-46). UI screens follow the visual identity and interaction states in `.kiro/steering/frontend-conventions.md` (D-47).

---

## 1. Overview

This feature covers:
- **Accounts:** a Registered User registers, signs in and out, and can delete the account.
- **Rating:** the user acknowledges a privacy notice, rates Movies through Onboarding and afterwards, and can change Ratings from the Rating history.
- **Recommendations:** MovieMatch derives a Taste Profile from the user's Ratings and returns up to [10] Personal Recommendations.

Design goals:
- **Explainable, deterministic ranking.** Scores come from a small genre-affinity formula and the Movie Data Provider's similarity lists (BR-9). The ranking functions are pure (`tech.md` principle 4).
- **Skip is neutral everywhere.** `skip` Ratings are removed before any calculation (BR-3).
- **No dependency on a specific provider.** Ranking and services use MovieMatch types only. TMDB is the preferred Movie Data Provider (D-18), reached only through the adapter.
- **Privacy by construction.** Ratings and Taste Profiles are readable only by their owner (BR-18), and logs carry opaque IDs only.

## 2. System Architecture

### 2.1 Runtime view (working assumption)

Docker is Confirmed (D-2). The rest follows the Proposed stack in `tech.md` (D-8). The runtime layout is the UML Deployment diagram:

![MovieMatch UML Deployment diagram](../../../docs/diagrams/deployment.png)

Source: `docs/diagrams/deployment.puml`. The PNG must be re-exported from the updated source before merging (F-34).

- **Same origin (Proposed, D-32).** The frontend container (nginx) serves the UI and forwards `/api/*` to the backend over the internal Docker network. The browser therefore talks to one origin. Cookies work without cross-site settings, and CORS allows only the configured frontend origin (11.2).
- **One backend worker (Proposed, D-38).** In-memory rate-limit counters and the cleanup loop assume a single process. That is sufficient for the [20] concurrent users in the specs.
- **Posters (Proposed, D-50).** The browser loads poster images directly from the provider's image server, which `movie-data-api.md` rule 4 allows if the provider's terms permit it. MovieMatch stores no images. The privacy notice and the About screen say that poster images come from the provider, which therefore sees the visitor's IP address (`security-privacy.md`).

### 2.2 Shared foundation (used by all three specs)

Backend modules follow `structure.md`: `api -> services -> ranking / models / providers`.

| Module | Responsibility | Used by |
| --- | --- | --- |
| `core/config` | Reads settings from environment variables (`.env`), for example `MOVIE_API_TOKEN`, `DATABASE_URL`, `FRONTEND_ORIGIN`, `SESSION_DAYS` | all |
| `core/errors` | `AppError(status, code, message)` and one exception handler that produces `{"error": {"code", "message"}}` | all |
| `core/db` | SQLAlchemy engine and session, SQLite in WAL mode, foreign keys on, short transactions. State changes use `BEGIN IMMEDIATE` so that writes are serialized. | all |
| `core/auth` | Resolves the **Actor** of each request (section 4.3) | all |
| `core/rate_limit` | In-memory sliding-window counters (sign-in per email, join per Client) | taste, rooms |
| `providers/` | `MovieDataProvider` interface, `TmdbProvider`, `FakeProvider` (section 4.1) | all |
| `services/movie_catalog` | Caching layer over the provider; returns MovieMatch `Movie` and `Genre` types (section 4.2) | all |
| `services/cleanup` | A background loop every [10] minutes: deletes expired Rooms (`movie-night-rooms` 5.1), refreshes or purges cached Movie data (D-28) | rooms, all |
| `ranking/` | Pure scoring functions: `taste.py` (this spec), `personal.py` (this spec), `group.py` (`group-recommendations-and-voting`) | taste, group |

**Error precedence (Proposed, D-35).** A request is checked in this order, and the first failing check decides the response. The specs define the codes; this order decides which one wins when several apply. `ROOM_CLOSED` beats every other state code (`group-recommendations-and-voting` 5.9).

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

## 3. Components and Interfaces (this spec)

| Component | Layer | Responsibility | Criteria |
| --- | --- | --- | --- |
| `AuthService` | services | Register, sign in, sign out, session expiry, sign-in rate limit | 1, 2, 3.2, 3.8, 11.2 |
| `AccountService` | services | Account deletion with confirmation; calls `RoomMembershipService.handle_account_deleted` (`movie-night-rooms` design) inside the same transaction | 3 |
| `PrivacyNoticeService` | services | Records acknowledgement; blocks Ratings until it exists | 4 |
| `OnboardingService` | services | Delivers batches of not-yet-shown Movies, records Shown Movies, reports progress | 5 |
| `RatingService` | services | Stores and replaces Ratings, validates values and Movie IDs | 6, 12 |
| `TasteProfileService` | services | Loads non-skip Ratings with genres and calls `ranking.taste` | 7 |
| `PersonalRecommendationService` | services | Builds the candidate pool through `MovieCatalog`, calls `ranking.personal` | 8 |
| `ranking.taste` | ranking (pure) | Genre affinity and `T(c)` (section 3.2) | 7.1, 6.3 |
| `ranking.personal` | ranking (pure) | Personal score `P(c)` and ordering (section 3.3) | 8.1–8.3, 8.9 |

### 3.1 API (all under `/api`, JSON)

| Method and path | Purpose | Actor | Criteria |
| --- | --- | --- | --- |
| `POST /api/auth/register` | Create an account and sign in | visitor | 1 |
| `POST /api/auth/sign-in` | Start a Session | visitor | 2.1, 2.3, 2.5 |
| `POST /api/auth/sign-out` | End the Session | Registered User | 2.2 |
| `GET /api/me` | Own ID, display name, notice status, initialization status and counts | Registered User | 4.1, 5.1, 5.4 |
| `DELETE /api/me` with body `{"confirm": true}` | Delete the account | Registered User | 3 |
| `POST /api/me/privacy-notice` | Acknowledge the privacy notice | Registered User | 4 |
| `GET /api/onboarding/movies` | Next batch of up to [20] not-yet-shown Movies, plus progress | Registered User | 5.1, 5.4, 5.7, 5.8 |
| `PUT /api/users/{user_id}/shown-movies/{movie_id}` | Record that a Movie was displayed | owner | 5.1, 5.7 |
| `PUT /api/users/{user_id}/ratings/{movie_id}` with `{"value": "love"}` | Create or replace a Rating | owner | 6 |
| `GET /api/users/{user_id}/ratings?page=n` | Rating history, newest first, [20] per page | owner | 12 |
| `GET /api/users/{user_id}/taste-profile` | Initialization status and counts (genre affinities only for the owner) | owner | 7, 9 |
| `GET /api/users/{user_id}/recommendations` | Up to [10] Personal Recommendations | owner | 8 |
| `GET /api/movies/search?q=` | Title search (shared with `movie-night-rooms` 3.12) | any signed-in Actor | — |
| `GET /api/genres` | Allowed genre list (shared with `movie-night-rooms` 3.4) | any signed-in Actor | — |

- Paths that contain `{user_id}` return 403 `FORBIDDEN` when `user_id` is not the signed-in user (9.2). For Guests, they return 403 `GUEST_CANNOT_RATE` (6.6) or `GUEST_NOT_ALLOWED` (9.3, 12.6).
- A Rating value outside the four allowed values is accepted by the request schema as a string and rejected by `RatingService` with 400 `INVALID_RATING` (6.5), not `INVALID_INPUT`.
- Registration and deletion texts (1.4, 4.3) are fixed UI text in the frontend constants module (`frontend-conventions.md`).

### 3.2 Taste Profile (Confirmed: D-19, R-1)

Rating weights (Confirmed, D-19): `w(love) = +2`, `w(like) = +1`, `w(dislike) = −2`. `skip` Ratings are removed before the calculation, so they have no weight (BR-3, 6.3, 7.1).

For each genre g, let `R_g` be the user's non-skip Ratings of Movies that have genre g, and `n_g = |R_g|`.

```
A_g = ( Σ_{r ∈ R_g} w(r) ) / (n_g + 1)       smoothing +1; A_g lies in the open interval (−2, +2)
a_g = (A_g + 2) / 4                           genre affinity in (0, 1); 0.5 means neutral
a_g = 0.5                                     for every genre with n_g = 0
T(c) = mean of a_g over genres(c)             taste match of Movie c, in (0, 1)
T(c) = 0.5                                    if c has no genres
```

- **Initialized** means at least [10] non-skip Ratings (BR-11, 7.2). The count is recomputed on every change, so 7.3 and 7.4 hold without a stored flag.
- The Taste Profile is **computed when needed** and not stored. Ratings are the single source of truth.
- A Taste Profile that is not initialized is treated as absent by other features (7.5).

**Example (verified).** Abbreviations: SF = Sci-Fi, Act = Action, Dra = Drama, Com = Comedy, Hor = Horror. Rating numbers are in time order, oldest first.

| # | Rating | Genres | # | Rating | Genres |
| --- | --- | --- | --- | --- | --- |
| 1 | love | SF, Act | 7 | dislike | Hor |
| 2 | love | SF | 8 | dislike | Hor, Act |
| 3 | love | SF, Dra | 9 | like | SF, Act |
| 4 | like | Act | 10 | dislike | Com |
| 5 | like | Com | 11 | skip | Hor (removed) |
| 6 | like | Dra | | | |

| Genre | Σ w | n_g | A_g | a_g |
| --- | --- | --- | --- | --- |
| SF | 2 + 2 + 2 + 1 = 7 | 4 | 7 / 5 = 1.400 | 0.850 |
| Dra | 2 + 1 = 3 | 2 | 3 / 3 = 1.000 | 0.750 |
| Act | 2 + 1 − 2 + 1 = 2 | 4 | 2 / 5 = 0.400 | 0.600 |
| Com | 1 − 2 = −1 | 2 | −1 / 3 = −0.333 | 0.417 |
| Hor | −2 − 2 = −4 | 2 | −4 / 3 = −1.333 | 0.167 |

Ten non-skip Ratings exist, so the profile is initialized. The `skip` on #11 leaves Horror at 0.167; without that rule it would count toward Horror.

### 3.3 Personal Recommendations (Confirmed: D-20, R-2)

**Seeds.** The user's `love` Ratings, then `like` Ratings, at most [5] in total. Within the same value, the most recently updated come first; ties are broken by ascending Movie ID. Seeds are input data, so the result is deterministic.

**Candidate pool** (`PersonalRecommendationService`, through `MovieCatalog`):
1. For each seed s: the provider's recommendation list for s. If it is empty, the provider's similar list. The list used is `L(s)`.
2. For the user's top [2] genres with `a_g > 0.5` (highest `a_g` first, ties by ascending genre ID): the provider's genre list for that genre.
3. **No positive seeds and no genre above 0.5:** use page 1 of the provider's popular list instead. This is the only fallback source.
4. Merge duplicates. Keep only Eligible Movies: remove every Movie the user rated `love`, `like` or `dislike` (8.2, D-14 Proposed). Keep Movies rated `skip` (8.9). Remove Movies without an ID or title (10.4).

Adult titles are excluded explicitly by the adapter (§4.1), as a proposed default awaiting team approval (D-40). No other content filters are added (D-27).

**Score.**

```
S(c) = Σ_{s ∈ seeds, c ∈ L(s)} w(s)  /  Σ_{s ∈ seeds} w(s)        similarity support, in [0, 1]; S(c) = 0 when there are no seeds
P(c) = 0.6 · T(c) + 0.4 · S(c)                                     personal score, in [0, 1]
```

**Ordering.** Sort by `P` rounded to 6 decimals, highest first, then by ascending Movie ID (D-34). Return the first [10] (8.1). If fewer than [10] Eligible Movies exist, return all of them (8.7). An empty pool after step 4 returns an empty list. That is not an error, because the provider answered.

**Example A (verified).** This uses the profile from section 3.2. Seeds: #1, #2, #3 (love, w = 2 each), then the two most recent likes, #9 and #6 (w = 1 each). The seed weights total 8.

| Candidate | Genres | T | In L(s) for | S | P = 0.6·T + 0.4·S |
| --- | --- | --- | --- | --- | --- |
| X | SF, Act | (0.85 + 0.60) / 2 = 0.725 | #1, #2, #9 → 2 + 2 + 1 = 5 | 5 / 8 = 0.625 | 0.435 + 0.250 = **0.685** |
| Y | Com, Dra | (0.417 + 0.75) / 2 = 0.583 | #6 → 1 | 1 / 8 = 0.125 | 0.350 + 0.050 = **0.400** |
| Z | Hor | 0.167 | none (from a genre list) | 0 | 0.100 + 0 = **0.100** |

Order: X, Y, Z. If the user had rated X `skip`, X would still be Eligible and keep the score 0.685 (8.9, BR-3).

**Example B: no positive seeds (verified).** A user has exactly ten `dislike` Ratings, all for Horror Movies. Then `A_Hor = −20 / 11 = −1.818` and `a_Hor = 0.045`. There are no seeds and no genre above 0.5, so the popular list is the only source and `P = 0.6 · T`.
- A Comedy Movie: `T = 0.5`, so `P = 0.300`.
- A Horror-Comedy Movie: `T = (0.045 + 0.5) / 2 = 0.273`, so `P = 0.164`.

The Comedy ranks first.

### 3.4 Onboarding (5)

- The batch source is the provider's popular list, pages 1, 2, … in order. Movies already shown to or rated by the user are skipped until [20] Movies are collected. The service reads at most [10] pages per request.
- The frontend records each displayed Movie with `PUT …/shown-movies/{movie_id}`. This matches the glossary's "Shown Movie" (displayed, whether or not rated). Onboarding then resumes with Movies not yet shown (5.1, 5.7).
- When [10] non-skip Ratings exist, `GET /api/me` reports `initialized: true` and the UI offers to finish (5.5).
- The UI offers four buttons operable with the keyboard, with `skip` labelled "Haven't watched" (5.2, 5.3, 11.5). On touch devices, swipe gestures are also accepted, one direction per value (5.9), using native pointer events with no gesture library.
- **Screens.** The swipe card, poster placeholder, Rating buttons, progress display and recommendation grid use the layout, tokens and interaction states in `frontend-conventions.md` (D-47). The Rating buttons are selectable cards with text labels. "Get recommendations" is the screen's one CTA, and the contrast rules there satisfy 11.4 and 11.5.

## 4. Shared interfaces

### 4.1 `MovieDataProvider` (adapter interface, Proposed)

```python
class MovieDataProvider(Protocol):
    async def search_movies(self, query: str, page: int = 1) -> list[Movie]: ...
    async def get_movie(self, movie_id: int) -> Movie | None: ...        # None: the provider does not know the ID
    async def list_genres(self) -> list[Genre]: ...
    async def popular(self, page: int = 1) -> list[Movie]: ...
    async def recommendations(self, movie_id: int) -> list[Movie]: ...
    async def similar(self, movie_id: int) -> list[Movie]: ...
    async def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]: ...   # any of the genres
```

- `Movie = (id: int, title: str, year: int | None, poster_path: str | None, genre_ids: frozenset[int])`. The **Movie ID is an integer** (D-34). TMDB IDs are integers, and the fake provider uses integers too.
- `Genre = (id: int, name: str)`.
- Every method raises `ProviderUnavailable` once the timeout and retry limits in `movie-data-api.md` rule 10 are used up, on HTTP 429, or when the response cannot be read. Services map it to 503 `PROVIDER_UNAVAILABLE`.
- List items without an ID or a title are dropped by the adapter (10.4). Missing year, poster or genres are allowed.
- **Adult content (Proposed, D-40).** Every TMDB request that accepts it sends `include_adult=false` explicitly, so MovieMatch does not depend on TMDB's defaults. The adapter also drops any item marked `adult: true`. This applies to search, popular, recommendations, similar and discover. It is a product rule without a requirement yet; see `docs/REQUIREMENT-CHANGE-PROPOSALS.md`.

TMDB mapping (D-18). All endpoints except `get_movie` were checked in TMDB's official API reference on 5 Dec 2026. The movie-details endpoint is a widely documented part of the same API but its reference page was not opened, so check it before implementation.

| Method | TMDB endpoint |
| --- | --- |
| `search_movies` | `GET /3/search/movie?query=…&page=…` |
| `get_movie` | `GET /3/movie/{id}` (HTTP 404 becomes `None`) |
| `list_genres` | `GET /3/genre/movie/list` |
| `popular` | `GET /3/movie/popular?page=…` |
| `recommendations` | `GET /3/movie/{id}/recommendations` (page 1) |
| `similar` | `GET /3/movie/{id}/similar` (page 1) |
| `discover_by_genres` | `GET /3/discover/movie?with_genres=a\|b&sort_by=popularity.desc&page=…` |

- Authentication is the bearer token in the `Authorization` header, read from `MOVIE_API_TOKEN` and used only in the backend container (11.3).
- The language is `en-US` (11.7).
- Poster URLs are built as `https://image.tmdb.org/t/p/w342{poster_path}` (Proposed). TMDB documents a `/configuration` call that returns the base URL; the constant is a simplification to revisit.

`FakeProvider` serves **synthetic** Movies (invented titles and IDs) from `backend/tests/fixtures/`. It is used by all automated tests and for an offline demo (D-39).

### 4.2 `MovieCatalog` (shared service, Proposed)

`MovieCatalog` wraps the provider and is the only caller of it.

| Data | Storage | Fresh for | Deleted after | Status |
| --- | --- | --- | --- | --- |
| Lists (popular, recommendations, similar, discover, search) | `provider_cache` | [24] hours | [24] hours | D-28 |
| Movie details (title, year, poster path, genres) | `movies` | [30] days, then refreshed when next needed | [150] days since fetch | D-28 |
| Genre list | `genres` | [24] hours; the last successful list is kept for outages | [150] days | D-28 |

- All durations stay inside TMDB's 6-month caching limit (API Terms §1.C). D-28 is subject to the licensing clarification in F-22.
- Every list result also upserts its Movies into `movies`, so ranking needs no detail calls.
- When genres of a rated Movie are missing (for example after purging), `TasteProfileService` asks `MovieCatalog.get_movie`. If the provider is unavailable, the request fails with 503 (10.2). The profile is never computed from partial data.

### 4.3 Actor resolution (`core/auth`, Proposed: D-33)

| Cookie | Content | Attributes |
| --- | --- | --- |
| `mm_session` | Random 256-bit token; the database stores only its SHA-256 hash | `httpOnly`, `SameSite=Lax`, `Secure` when served over HTTPS, `Path=/` |
| `mm_guest_<ROOMCODE>` | Random 256-bit Guest token for one Room (`movie-night-rooms` design) | `httpOnly`, `SameSite=Lax`, `Path=/api` |

The Actor is resolved in this order:
1. A valid, unexpired `mm_session` gives a **Registered User**.
2. Otherwise, any valid Guest token gives a **Guest** with the set of (Room, Participant) pairs it opens.
3. Otherwise the Actor is **anonymous**.

The Guest cookie uses `Path=/api` rather than a Room path. Account endpoints can therefore recognize a Guest and answer 403 (6.6, 9.3, 12.6, `movie-night-rooms` 4.8) instead of 401.

## 5. Data Models

These are relational tables (SQLAlchemy, SQLite), preliminary for implementation. The domain class diagram stays conceptual (`diagrams.md`).

**Owned by this spec**

| Table | Columns | Keys and rules |
| --- | --- | --- |
| `users` | `id` int, `email` text (stored lowercase), `display_name` text (1–40), `password_hash` text (argon2id), `notice_acknowledged_at` datetime null, `created_at` | PK `id`; unique `email`. Hard delete, so the email can be registered again (3.8). |
| `sessions` | `id`, `user_id`, `token_hash`, `created_at`, `expires_at` (= created + [7] days) | unique `token_hash`; FK `user_id` → `users` ON DELETE CASCADE (3.1) |
| `ratings` | `user_id`, `movie_id` int, `value` (`love`/`like`/`dislike`/`skip`), `updated_at` | PK (`user_id`, `movie_id`), which gives one Rating per pair (6.2); FK cascade |
| `shown_movies` | `user_id`, `movie_id`, `shown_at` | PK (`user_id`, `movie_id`); FK cascade |

**Shared (owned by `MovieCatalog`)**

| Table | Columns | Keys |
| --- | --- | --- |
| `movies` | `id` int, `title`, `year` null, `poster_path` null, `genre_ids` JSON, `fetched_at` | PK `id` |
| `genres` | `id` int, `name`, `fetched_at` | PK `id` |
| `provider_cache` | `key` (method and parameters), `movie_ids` JSON in provider order, `fetched_at` | PK `key` |

Personal data stored by this spec: display name, email, password hash, Ratings, Shown Movies. Shown Movies count as part of the user's rating activity for the schema check in 11.6, which the team should confirm (F-30). No IP address, birth date or location is stored. Rate-limit counters live only in memory.

## 6. Correctness Properties

Each property is a universally quantified statement, verified with an automated test. Properties marked **PBT** use property-based tests (Hypothesis, Proposed: D-37).

1. **Skip invariance (PBT).** For any set of Ratings and any Movie c, adding, removing or changing `skip` Ratings does not change `a_g`, `T(c)`, `S(c)`, `P(c)`, the initialization status or the order of Personal Recommendations. *Validates 6.3, 7.1, 8.9.*
2. **Bounds (PBT).** For any Ratings and candidates, `0 < a_g < 1`, `0 < T(c) < 1`, `0 ≤ S(c) ≤ 1` and `0 ≤ P(c) ≤ 1`. *Validates 8.1.*
3. **Rating direction (PBT).** For any Ratings, replacing one Rating of a Movie with genre g by a higher-weight value (`dislike` → `like` → `love`) never lowers `a_g`. *Validates D-19, R-1.*
4. **Initialization (PBT).** For any Ratings, the profile is initialized exactly when the number of non-skip Ratings is at least [10]. *Validates 7.2, 7.4, BR-11.*
5. **One Rating per pair.** For any sequence of Rating submissions by one user for one Movie, exactly one Rating exists afterwards and it holds the last value. *Validates 6.1, 6.2.*
6. **Eligibility (PBT).** For any Ratings and candidates, no Personal Recommendation is a Movie the user rated `love`, `like` or `dislike`, and a candidate rated `skip` is never removed for that reason. *Validates 8.2, 8.9.*
7. **Determinism and order (PBT).** For any Ratings and candidate pool, shuffling the input order gives the same list. The list is sorted by `P` (6 decimals) descending, then Movie ID ascending, and has at most [10] entries. *Validates 8.1, 8.3, 8.7.*
8. **Purity.** `ranking.taste` and `ranking.personal` import nothing from `providers/`, `models/` or the network, clock or random modules. A static import check proves it. *Validates `tech.md` principles 3 and 4.*
9. **Privacy.** For any two different Registered Users U and V, every request by U for V's Ratings, Taste Profile, recommendations or Shown Movies returns 403 `FORBIDDEN`, and Guests get 403 `GUEST_NOT_ALLOWED`. *Validates 9.1–9.3, 9.5.*
10. **No secrets or personal data in logs.** For any test run, log output contains no test email, password, Session token, Rating value or provider token. *Validates 9.4, 11.3.*
11. **Deletion completeness.** After an account is deleted, no row references the user ID and the email can be registered again. *Validates 3.1, 3.2, 3.8.*

## 7. Error Handling

| Situation | Response | Criteria |
| --- | --- | --- |
| Validation of display name, email or password fails | 400 `INVALID_INPUT` with the failing field | 1.6 |
| Unknown field | 400 `INVALID_INPUT` | 1.7 |
| Email already registered | 409 `EMAIL_TAKEN` | 1.5 |
| Wrong email or password, or a deleted account | 401 `INVALID_CREDENTIALS`, one message for every case | 2.3, 3.2 |
| More than [5] failed sign-ins for one email in 10 minutes | 429 `TOO_MANY_ATTEMPTS` until the window passes | 2.5 |
| No Session, or a Session older than [7] days | 401 `NOT_SIGNED_IN` | 2.4, 2.7, 6.7, 9.5, 12.4 |
| Deletion without confirmation | 400 `CONFIRMATION_REQUIRED` | 3.3 |
| Rating before the notice is acknowledged | 409 `NOTICE_NOT_ACKNOWLEDGED` | 4.2 |
| Rating value not allowed | 400 `INVALID_RATING` | 6.5 |
| Rating by a Guest | 403 `GUEST_CANNOT_RATE` | 6.6 |
| Unknown Movie ID (not cached, and the provider returns 404) | 404 `MOVIE_NOT_FOUND`; nothing stored | 6.8 |
| Recommendations before initialization | 409 `PROFILE_NOT_INITIALIZED` with the number of Ratings still needed | 8.6 |
| Another user's data | 403 `FORBIDDEN`; for a Guest, 403 `GUEST_NOT_ALLOWED` | 9.2, 9.3, 12.6 |
| Provider still failing after rule 10, HTTP 429 or an unreadable response | 503 `PROVIDER_UNAVAILABLE`, message "Movie data is temporarily unavailable. Please try again." Never an empty list presented as a result. | 5.8, 8.8, 10.2 |
| Provider unavailable during register, sign-in, sign-out or deletion | Not affected; these paths never call the provider | 10.3 |
| Rating history entry without stored details while the provider is down | The Movie is listed by ID with its Rating value and "Movie details are temporarily unavailable" | 12.5 |

The frontend shows loading, empty and error states on every screen, with a retry button on 503 (5.8, `frontend-conventions.md`).

## 8. Testing Strategy

Tools are Proposed in `tech.md`. Hypothesis, `argon2-cffi`, `email-validator` and `@axe-core/playwright` are new Proposed dependencies (D-37).

| Level | Scope in this spec | How |
| --- | --- | --- |
| Unit (pytest + Hypothesis) | `ranking.taste`, `ranking.personal`, password and email rules, rate-limit window | Properties 1–4, 6–8, plus the examples in sections 3.2 and 3.3 as fixed cases |
| Integration (pytest + FastAPI test client) | All endpoints, against a temporary SQLite database with `FakeProvider` | One test per acceptance criterion, named after the criterion with the spec folder in the docstring (`testing-approach.md`) |
| Adapter | `TmdbProvider` with `httpx.MockTransport` (built into httpx, no extra dependency) | Timeouts, retries, HTTP 404, 429 and 5xx, missing fields, malformed JSON (10.1, 10.2, 10.4) |
| Frontend component (Vitest + Testing Library) | Rating buttons and labels, swipe handler, progress display, notice, error states | 5.2–5.4, 5.6, 5.9, 11.5 |
| End-to-end (Playwright, `FakeProvider`) | Journey 1: register → notice → Onboarding → Personal Recommendations | 5, 6, 8 |
| Accessibility | axe checks in Playwright on every screen of this spec, plus a manual keyboard pass. A unit test recomputes the contrast table in `frontend-conventions.md` from the token values, so a token change cannot silently break AA. | 11.4, 11.5 |
| Performance | An asynchronous `httpx` script: [20] concurrent users for 60 s, 10,000 stored Ratings, provider mocked, in the reference environment (D-17 Proposed) | 11.1 |
| Privacy and security | Log capture (Property 10); a test that the provider token appears in no response (11.3); a schema check (11.6) | 9.4, 11.3, 11.6 |

AI-generated tests are reviewed as described in `testing-approach.md`. Fixtures are synthetic, never copied TMDB data (D-39).

## 9. Sequence diagrams and data flows

Only the cross-spec flow gets a sequence diagram. The other two flows are short enough as numbered steps.

### 9.1 Rating during Onboarding (data flow)
1. The browser sends `PUT /api/users/{id}/ratings/{movie_id}` with `{"value": "like"}`.
2. `core/auth` resolves the Actor. The request is checked for the owner (9.2), a Guest (6.6) and no Session (6.7).
3. `RatingService` rejects the Rating while the privacy notice is not acknowledged, with 409 `NOTICE_NOT_ACKNOWLEDGED` (4.2). It rejects a value outside the four allowed values with 400 `INVALID_RATING` (6.5).
4. `MovieCatalog.ensure_movie` uses the cached `movies` row. If there is none, it calls `provider.get_movie`. An unknown ID gives 404 `MOVIE_NOT_FOUND` and nothing is stored (6.8).
5. The Rating is upserted for (user, Movie) (6.2). The response contains the Rating, the non-skip count and the initialization status (5.4, 7.2).

### 9.2 Personal Recommendations (data flow)
1. The browser sends `GET /api/users/{id}/recommendations`.
2. `TasteProfileService` loads the non-skip Ratings with genres and computes affinities and seeds (§3.2). A profile that is not initialized gives 409 `PROFILE_NOT_INITIALIZED` with the number of Ratings still needed (8.6).
3. `PersonalRecommendationService` gets the seed lists and genre lists, or the popular list, through `MovieCatalog`, cached for [24] hours (§3.3).
4. `ranking.personal` returns up to [10] Movie IDs with scores. The response adds title, year, poster URL and genre names (8.1, 8.4).
5. On `ProviderUnavailable`, the response is 503 `PROVIDER_UNAVAILABLE`, never a partial or empty list (8.8).

### 9.3 Account deletion (cross-spec sequence)
The flow is drawn in `docs/diagrams/seq-account-deletion.puml`. The PNG export is pending (F-34).

#[[file:docs/diagrams/seq-account-deletion.puml]]

All Room effects and the user's own deletion run in one `BEGIN IMMEDIATE` transaction. Either everything is removed or nothing is (3.1, 3.4, 3.5, 3.7).

## 10. Architectural trade-offs

| Decision | Chosen | Alternative | Why |
| --- | --- | --- | --- |
| Taste Profile storage | Computed from Ratings on each request | Stored and updated incrementally | One source of truth, so 7.3 and 7.4 cannot drift. 10,000 Ratings in total is small. |
| Taste model | Genre affinity with +1 smoothing (D-19) | Collaborative filtering or embeddings | Explainable on one slide. No ML training (out of scope). No TMDB content in an ML system (TMDB Terms §1.C). |
| Personal score | `0.6·T + 0.4·S` (D-20) | Taste only | Uses the provider's similarity data as BR-9 allows, while taste stays the main signal. |
| Sessions | Server-side table with hashed tokens (D-33) | Signed JWT | Sign-out and "end all Sessions" (2.2, 3.1) need tokens the server can revoke. |
| Origin | nginx proxy, one origin (D-32) | Browser calls the backend directly with CORS and credentials | Fewer cookie and CORS pitfalls. Costs one nginx config and a deployment diagram update. |
| Rate limiting | In memory, one worker (D-38) | Redis | No extra container. Counters reset on restart, which is acceptable for a course project. |
| Shown Movies | Recorded by the client per displayed card | Marked when a batch is delivered | Matches the glossary ("displayed") and makes resume exact. Costs one small request per card. |
| Poster images | Loaded by the browser from the provider's image server, disclosed in the privacy notice (D-50) | Proxied and cached by the backend | No image storage and no extra cache rules. The provider sees visitors' IP addresses, which the notice discloses. |
| Adult content | `include_adult=false` sent explicitly, plus dropping items marked adult (D-40) | Rely on TMDB's defaults | The rule stays visible in MovieMatch code and tests instead of depending on a provider default that may change. |

## 11. Requirements traceability

| Requirement | Design elements | Properties | Main test levels |
| --- | --- | --- | --- |
| 1. Register an account | `AuthService`, `users`, §3.1, §7 | 11 | integration |
| 2. Sign in and sign out | `AuthService`, `sessions`, `core/auth` §4.3, `core/rate_limit` | — | integration |
| 3. Delete an account | `AccountService`, §9.3, `RoomMembershipService` (`movie-night-rooms` design) | 11 | integration |
| 4. Privacy notice | `PrivacyNoticeService`, `users.notice_acknowledged_at` | — | integration, component |
| 5. Onboarding | `OnboardingService`, `shown_movies`, §3.4 | — | integration, component, end-to-end |
| 6. Rate a Movie | `RatingService`, `ratings`, §9.1 | 1, 5 | unit, integration |
| 7. Taste Profile initialization | `TasteProfileService`, `ranking.taste` §3.2 | 1–4 | unit (PBT), integration |
| 8. Personal Recommendations | `PersonalRecommendationService`, `ranking.personal` §3.3, §9.2 | 1, 2, 6, 7, 8 | unit (PBT), integration, end-to-end |
| 9. Privacy | `core/auth`, ownership checks §3.1 | 9, 10 | integration |
| 10. Provider failures | `MovieCatalog` §4.2, adapter §4.1, §7 | — | adapter, integration |
| 11. Non-functional | §2, §8 (performance, accessibility, security, language) | 8, 10 | performance, accessibility, integration |
| 12. Rating history | `RatingService`, §3.1, §7 | — | integration |
