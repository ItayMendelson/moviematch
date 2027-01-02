---
inclusion: auto
name: movie-data-api
description: Rules for the Movie Data Provider, the external movie data and recommendation service (TMDB, D-18). Use when selecting a Movie Data Provider, or when specifying, designing, implementing or testing anything that fetches, stores, caches or displays movie metadata, posters or Movie Data Provider recommendations, including attribution and licensing.
---

# Movie Data Provider

## Status

- **Confirmed approach:** use an existing external service for movie metadata and its existing recommendation or similarity data. Combine it with MovieMatch's own lightweight personal and group ranking (see `product.md`, BR-9).
- **Chosen (D-18, D-61):** TMDB, for this non-commercial course project. The team closed the licensing questions in `docs/DECISIONS.md` F-22 by its own decision. TMDB has not confirmed the use, so MovieMatch makes no claim that it complies with TMDB's terms.
- Do not write a Movie Data Provider's terms, limits or capabilities into specs or code as fact until they have been checked against its official documentation. Record the check: the source URL and the date checked.

## Selection criteria

Compare candidates on these criteria, and record the result and the chosen Movie Data Provider here.

| Criterion | What to check |
| --- | --- |
| Cost for academic use | Free or affordable for a non-commercial student project, and whether a key requires approval |
| Movie metadata | Title, year, genres, overview, poster images, search by title, and a genre list usable for Preferred Genre selection |
| Existing recommendations | "Similar" or "recommended" movies per title, and popular/discover lists usable for Onboarding |
| API accessibility | REST/JSON, clear documentation, simple key-based authentication, and whether usable from Python |
| Licensing and attribution | Required logos, notices and placement, and restrictions on images |
| Storage and caching | Whether metadata may be stored locally, for how long, and whether it must be refreshed |
| Rate limits and reliability | Documented request limits, error responses, uptime expectations, and the impact of an outage on the demo |

## TMDB: checked facts and rules
Checked on 5 Dec 2026 in the [API Terms of Use](https://www.themoviedb.org/api-terms-of-use) (last updated 20 Oct 2023), the [developer FAQ](https://developer.themoviedb.org/docs/faq) and [Rate Limiting](https://developer.themoviedb.org/docs/rate-limiting). This is a summary, not legal advice. The terms themselves apply.

| Topic | What the sources say | MovieMatch rule |
| --- | --- | --- |
| Use | Free for non-commercial use with attribution. Commercial use needs a written agreement. | No ads, fees or revenue. |
| Attribution | Use an approved TMDB logo, less prominent than MovieMatch's own branding. Show the notice "This [product] uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB." The FAQ asks for it in an "About" or "Credits" section. | About screen, linked from the footer, plus the README. |
| Caching | Information from TMDB must not be cached longer than 6 months. | The durations in D-28 ([24] h lists, refresh after [30] days, delete after [150] days). |
| Rate limits | About 40 requests per second; respect HTTP 429. | Rules 6, 7 and 10. |
| Availability | No SLA. | `FakeProvider` for tests and an offline demo. |
| AI and ML | No use "in connection with" ML or AI based applications. | MovieMatch has no AI model: its ranking is a fixed formula (D-61). Rule 12 below applies to development. |
| Derivatives | No "derivatives of the TMDB APIs or TMDB Content". | The team treats its own Match score as MovieMatch data, not TMDB data (D-61). It is shown separately from TMDB's details. |

## Integration rules (apply to any Movie Data Provider)

1. **One adapter.** All Movie Data Provider calls live in the adapter module (`backend/app/providers/`, see `structure.md`). No other module imports code specific to the Movie Data Provider or uses its field names.
2. **Own data types.** The adapter converts Movie Data Provider responses into MovieMatch types, such as a `Movie` with an id, title, year, genres and poster URL. Ranking and services use only these types.
3. **Store references, not catalogs.** Store the Movie Data Provider's movie ID with our Ratings, Inspiration Movies and Votes. Store a Preferred Genre as our own genre value, mapped by the adapter. Cache metadata only within its terms (D-28). Never bulk-copy the catalog. Stored IDs are references, not cached information (team decision, D-61).
4. **Key stays on the server.** The browser calls our backend, never the Movie Data Provider API directly (see `security-privacy.md`). Loading poster images from its public image server is allowed if its terms permit it.
5. **Validate responses.** Treat Movie Data Provider data as untrusted. Handle missing fields, such as a movie without a poster, without crashing.
6. **Fail gracefully.** Set timeouts on every call. On timeout, rate limiting (HTTP 429) or a Movie Data Provider error, return a clear error to the user. Keep the parts of the app that don't need new Movie Data Provider data working.
7. **Respect rate limits.** Avoid repeated calls for the same data within one request, and don't call the Movie Data Provider in loops over many movies when one list call exists.
8. **Attribution.** Show the attribution the chosen Movie Data Provider requires (logo, notice, placement), for example on an About/Credits screen. Branding must not imply that the Movie Data Provider endorses MovieMatch.
9. **Images and data in the repository.** Do not commit Movie Data Provider images, data dumps or copied responses. Test fixtures and demo data are **synthetic**: invented titles and IDs in the provider's response shape (D-39, see `testing-approach.md`).

Example of the adapter boundary:

```python
# Ranking depends on our types only, never on the Movie Data Provider's SDK or raw JSON.
def score_candidates(candidates: list[Movie], profiles: list[TasteProfile],
                     preferences: list[SessionPreference]) -> list[ScoredMovie]: ...
```

10. **Timeout and retries.** Every call has a timeout of at most [5] seconds and at most [2] retries. When they are used up, the backend answers with status 503 and code `PROVIDER_UNAVAILABLE`. Specs refer to this rule and do not repeat it.
11. **Adult content (D-40, BR-21).** Requests send the provider's adult-content filter explicitly (TMDB: `include_adult=false`), and the adapter drops items marked adult. MovieMatch does not rely on provider defaults.
12. **No provider data in AI tools (Confirmed, D-30).** Movie Data Provider data is never passed to an AI-connected MCP server, and never copied into issues, comments or prompts. Development uses `FakeProvider` data.
## Adapter interface and caching
Shared by all three feature specs (D-31). Rule numbers above still apply.

### Adapter interface

```python
class MovieDataProvider(Protocol):
    def search_movies(self, query: str, page: int = 1) -> list[Movie]: ...
    def get_movie(self, movie_id: int) -> Movie | None: ...        # None: the provider does not know the ID
    def list_genres(self) -> list[Genre]: ...
    def popular(self, page: int = 1) -> list[Movie]: ...
    def recommendations(self, movie_id: int) -> list[Movie]: ...
    def similar(self, movie_id: int) -> list[Movie]: ...
    def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]: ...   # any of the genres
```

- `Movie = (id: int, title: str, year: int | None, poster_path: str | None, genre_ids: frozenset[int])`. The **Movie ID is an integer** (D-34). TMDB IDs are integers, and the fake provider uses integers too.
- `Genre = (id: int, name: str)`.
- Every method raises `ProviderUnavailable` once the timeout and retry limits in `movie-data-api.md` rule 10 are used up, on HTTP 429, or when the response cannot be read. Services map it to 503 `PROVIDER_UNAVAILABLE`.
- List items without an ID or a title are dropped by the adapter (`taste-profile-and-recommendations` 10.4). Missing year, poster or genres are allowed.
- **Adult content (D-40).** Every TMDB request that accepts it sends `include_adult=false` explicitly, so MovieMatch does not depend on TMDB's defaults. The adapter also drops any item marked `adult: true`. This applies to search, popular, recommendations, similar and discover. The criteria are `taste-profile-and-recommendations` 5.10 and 8.10, `movie-night-rooms` 3.15 and `group-recommendations-and-voting` 2.12.

TMDB mapping (D-18). All endpoints except `get_movie` were checked in TMDB's official API reference on 5 Dec 2026. The movie-details endpoint (`GET /3/movie/{movie_id}`, [reference](https://developer.themoviedb.org/reference/movie-details)) was checked in the official reference on 2 Jan 2027 before implementation (D-71). Its `language` parameter defaults to `en-US`. It returns `adult`, `genres` as `{id, name}` objects, `poster_path`, `release_date`, `title` and `id`. `include_adult` is accepted by search and discover only; popular, recommendations, similar, movie details and the genre list have no such parameter, so the adapter's adult filter is the only protection there.

| Method | TMDB endpoint |
| --- | --- |
| `search_movies` | `GET /3/search/movie?query=…&page=…` |
| `get_movie` | `GET /3/movie/{id}` (HTTP 404 becomes `None`) |
| `list_genres` | `GET /3/genre/movie/list` |
| `popular` | `GET /3/movie/popular?page=…` |
| `recommendations` | `GET /3/movie/{id}/recommendations` (page 1) |
| `similar` | `GET /3/movie/{id}/similar` (page 1) |
| `discover_by_genres` | `GET /3/discover/movie?with_genres=a\|b&sort_by=popularity.desc&page=…` |

- Authentication is the bearer token in the `Authorization` header, read from `MOVIE_API_TOKEN` and used only in the backend container (`taste-profile-and-recommendations` 11.3).
- The language is `en-US` (`taste-profile-and-recommendations` 11.7).
- Poster URLs are built as `https://image.tmdb.org/t/p/w342{poster_path}`. TMDB documents a `/configuration` call that returns the base URL; the constant is a simplification to revisit.

`FakeProvider` serves **synthetic** Movies (invented titles and IDs) from `backend/tests/fixtures/`. It is used by all automated tests and for an offline demo (D-39).

### Caching (`MovieCatalog`)

`MovieCatalog` wraps the provider and is the only caller of it.

| Data | Storage | Fresh for | Deleted after | Status |
| --- | --- | --- | --- | --- |
| Lists (popular, recommendations, similar, discover, search) | `provider_cache` | [24] hours | [24] hours | D-28 |
| Movie details (title, year, poster path, genres) | `movies` | [30] days, then refreshed when next needed | [150] days since fetch | D-28 |
| Genre list | `genres` | [24] hours; the last successful list is kept for outages | [150] days | D-28 |

- All durations stay inside TMDB's 6-month caching limit (API Terms §1.C).
- Every list result also upserts its Movies into `movies`, so ranking needs no detail calls.
- When genres of a rated Movie are missing (for example after purging), `TasteProfileService` asks `MovieCatalog.get_movie`. If the provider is unavailable, the request fails with 503 (`taste-profile-and-recommendations` 10.2). The profile is never computed from partial data.
