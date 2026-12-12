---
inclusion: auto
name: movie-data-api
description: Rules for the Movie Data Provider, the external movie data and recommendation service (for example TMDB, a candidate that has not been confirmed). Use when selecting a Movie Data Provider, or when specifying, designing, implementing or testing anything that fetches, stores, caches or displays movie metadata, posters or Movie Data Provider recommendations, including attribution and licensing.
---

# Movie Data Provider

## Status

- **Confirmed approach:** use an existing external service for movie metadata and its existing recommendation or similarity data. Combine it with MovieMatch's own lightweight personal and group ranking (see `product.md`, BR-9).
- **Preferred (D-18):** TMDB, subject to licensing clarification. The open questions are in `docs/DECISIONS.md` F-22. Until TMDB answers, MovieMatch makes no claim that its use complies with TMDB's terms.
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

## TMDB: checked facts and open questions
Checked on 5 Dec 2026 in the [API Terms of Use](https://www.themoviedb.org/api-terms-of-use) (last updated 20 Oct 2023), the [developer FAQ](https://developer.themoviedb.org/docs/faq) and [Rate Limiting](https://developer.themoviedb.org/docs/rate-limiting). This is a summary, not legal advice. The terms themselves apply.

| Topic | What the sources say | MovieMatch rule |
| --- | --- | --- |
| Use | Free for non-commercial use with attribution. Commercial use needs a written agreement. | No ads, fees or revenue. |
| Attribution | Use an approved TMDB logo, less prominent than MovieMatch's own branding. Show the notice "This [product] uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB." The FAQ asks for it in an "About" or "Credits" section. | About screen, linked from the footer, plus the README. |
| Caching | Information from TMDB must not be cached longer than 6 months. | The durations in D-28 ([24] h lists, refresh after [30] days, delete after [150] days). |
| Rate limits | About 40 requests per second; respect HTTP 429. | Rules 6, 7 and 10. |
| Availability | No SLA. | `FakeProvider` for tests and an offline demo. |
| AI and ML | No use "in connection with" ML or AI based applications. | **Open question (F-22).** Rule 12 below applies meanwhile. |
| Derivatives | No "derivatives of the TMDB APIs or TMDB Content". | **Open question (F-22):** whether computed scores count. |

## Integration rules (apply to any Movie Data Provider)

1. **One adapter.** All Movie Data Provider calls live in the adapter module (`backend/app/providers/`, see `structure.md`). No other module imports code specific to the Movie Data Provider or uses its field names.
2. **Own data types.** The adapter converts Movie Data Provider responses into MovieMatch types, such as a `Movie` with an id, title, year, genres and poster URL. Ranking and services use only these types.
3. **Store references, not catalogs.** Store the Movie Data Provider's movie ID with our Ratings, Inspiration Movies and Votes. Store a Preferred Genre as our own genre value, mapped by the adapter. Cache metadata only within its terms (D-28). Never bulk-copy the catalog. Whether a stored ID alone counts as cached information is an open question (F-22).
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

10. **Timeout and retries (Proposed).** Every call has a timeout of at most [5] seconds and at most [2] retries. When they are used up, the backend answers with status 503 and code `PROVIDER_UNAVAILABLE`. Specs refer to this rule and do not repeat it.
11. **Adult content (Proposed, D-40, BR-21).** Requests send the provider's adult-content filter explicitly (TMDB: `include_adult=false`), and the adapter drops items marked adult. MovieMatch does not rely on provider defaults.
12. **No provider data in AI tools (Confirmed, D-30).** Movie Data Provider data is never passed to an AI-connected MCP server, and never copied into issues, comments or prompts. Development uses `FakeProvider` data.
## Open decisions
The open decisions about the Movie Data Provider (the licensing clarification with TMDB and its effect on D-18 and D-28) are listed only in `tech.md`, section "Open technical decisions". The questions themselves are in `docs/DECISIONS.md` F-22.
