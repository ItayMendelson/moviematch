---
inclusion: auto
name: movie-data-api
description: Rules for the Movie Data Provider, the external movie data and recommendation service (for example TMDB, a candidate that has not been confirmed). Use when selecting a Movie Data Provider, or when specifying, designing, implementing or testing anything that fetches, stores, caches or displays movie metadata, posters or Movie Data Provider recommendations, including attribution and licensing.
---

# Movie Data Provider

## Status

- **Confirmed approach:** use an existing external service for movie metadata and its existing recommendation or similarity data. Combine it with MovieMatch's own lightweight personal and group ranking (see `product.md`, BR-9).
- **Open:** which Movie Data Provider (listed in `tech.md`). TMDB is a **candidate**, not a confirmed Movie Data Provider.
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

TMDB working assumptions (unverified, confirm in the official terms before release): show the TMDB attribution notice in the app footer or About screen and in the README, state that the product uses the TMDB API and is not endorsed or certified by TMDB, use the logo only as TMDB's guidelines allow, keep use non-commercial, and respect rate limits.

Candidate notes (unverified, check before relying on them): TMDB's developer FAQ (https://developer.themoviedb.org/docs/faq) states free non-commercial use with attribution. Its caching limits and exact attribution wording must be confirmed in the official API terms.

## Integration rules (apply to any Movie Data Provider)

1. **One adapter.** All Movie Data Provider calls live in the adapter module (`backend/app/providers/`, see `structure.md`). No other module imports code specific to the Movie Data Provider or uses its field names.
2. **Own data types.** The adapter converts Movie Data Provider responses into MovieMatch types, such as a `Movie` with an id, title, year, genres and poster URL. Ranking and services use only these types.
3. **Store references, not catalogs.** Store the Movie Data Provider's movie ID with our Ratings, Inspiration Movies and Votes. Store a Preferred Genre as our own genre value, mapped by the adapter. Cache metadata only within its terms. Never bulk-copy the catalog.
4. **Key stays on the server.** The browser calls our backend, never the Movie Data Provider API directly (see `security-privacy.md`). Loading poster images from its public image server is allowed if its terms permit it.
5. **Validate responses.** Treat Movie Data Provider data as untrusted. Handle missing fields, such as a movie without a poster, without crashing.
6. **Fail gracefully.** Set timeouts on every call. On timeout, rate limiting (HTTP 429) or a Movie Data Provider error, return a clear error to the user. Keep the parts of the app that don't need new Movie Data Provider data working.
7. **Respect rate limits.** Avoid repeated calls for the same data within one request, and don't call the Movie Data Provider in loops over many movies when one list call exists.
8. **Attribution.** Show the attribution the chosen Movie Data Provider requires (logo, notice, placement), for example on an About/Credits screen. Branding must not imply that the Movie Data Provider endorses MovieMatch.
9. **Images and data in the repository.** Do not commit Movie Data Provider images or bulk data dumps. Test fixtures are small samples (see `testing-approach.md`).

Example of the adapter boundary:

```python
# Ranking depends on our types only, never on the Movie Data Provider's SDK or raw JSON.
def score_candidates(candidates: list[Movie], profiles: list[TasteProfile],
                     preferences: list[SessionPreference]) -> list[ScoredMovie]: ...
```

10. **Timeout and retries (Proposed).** Every call has a timeout of at most [5] seconds and at most [2] retries. When they are used up, the backend answers with status 503 and code `PROVIDER_UNAVAILABLE`. Specs refer to this rule and do not repeat it.
## Open decisions
The open decisions about the Movie Data Provider (which one, its endpoints, cache duration and the check of its terms) are listed only in `tech.md`, section "Open technical decisions".
