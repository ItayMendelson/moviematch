---
inclusion: always
---
# Security, Privacy and Legal Constraints

MovieMatch stores account data and viewing preferences, which are personal data. These rules are proportionate to an academic project but mandatory for all code, specs, tests and demo material.

**MovieMatch makes no claim of legal compliance** (for example GDPR or Israeli privacy law). Documentation describes the measures taken and never states or implies a legal guarantee. Nothing here is legal advice.

## Secrets
- API keys, session secrets and passwords live only in environment variables loaded from a local `.env`. `.gitignore` excludes `.env` and `.env.*`.
- `.env.example` lists every variable with a placeholder, such as `MOVIE_API_KEY=your-key-here`.
- Never put secrets in code, steering, specs, tests, logs, screenshots, slides or committed MCP configuration.
- The Movie Data Provider's API key is used only by the backend and never sent to the browser.
- With Docker, secrets are passed to the backend container at runtime as environment variables. They are never copied into an image or a Dockerfile, and the frontend container never receives them.

## Registered Users
- Store passwords only as a slow, salted hash from an established library (argon2 or bcrypt). Never store or log a plain password.
- Keep sign-in state in an `httpOnly`, `SameSite` session cookie.
- Collect the minimum: display name, sign-in identifier (such as email), password hash, Ratings, Room activity. No birth dates, phone numbers, locations or real names unless a spec justifies it.
- At registration, tell users what is stored and why. Show a short notice before the first Rating. Do not add marketing consent, because there is no marketing.
- A Registered User can delete their account. Deletion removes their profile and Ratings.
- Ratings and Taste Profiles are visible only to their owner (BR-18). Other Participants see only Session Preferences (Inspiration Movies or Preferred Genre) and aggregated results.

## Guests
- A Guest joins with a Room Code and a display name only. No email, password or other identifying data.
- A Guest cannot rate Movies (BR-10), so a Guest has no Ratings and no Taste Profile.
- Guest identity is a temporary token tied to one Room. It gives no access to other Rooms or account features.
- Guest data (display name, Session Preference, Votes) belongs to the Room and is deleted with it (BR-16). UI text must say guest participation is temporary.

## Sessions, Guest tokens and Actor resolution (Proposed, D-33)
Implemented in `core/auth`.

| Cookie | Content | Attributes |
| --- | --- | --- |
| `mm_session` | Random 256-bit token; the database stores only its SHA-256 hash | `httpOnly`, `SameSite=Lax`, `Secure` when served over HTTPS, `Path=/` |
| `mm_guest_<ROOMCODE>` | Random 256-bit Guest token for one Room (`movie-night-rooms` design §3.3) | `httpOnly`, `SameSite=Lax`, `Path=/api` |

The Actor is resolved in this order:
1. A valid, unexpired `mm_session` gives a **Registered User**.
2. Otherwise, any valid Guest token gives a **Guest** with the set of (Room, Participant) pairs it opens.
3. Otherwise the Actor is **anonymous**.

The Guest cookie uses `Path=/api` rather than a Room path. Account endpoints can therefore recognize a Guest and answer 403 (`taste-profile-and-recommendations` 6.6, 9.3, 12.6; `movie-night-rooms` 4.8) instead of 401.

## Rooms and authorization
- The backend enforces every permission. Only Participants can read or change a Room (BR-19). Only the Host performs Host-only actions. Each Room has exactly one Host (BR-20).
- A Participant can change only their own Session Preference and Vote.
- Room Codes come from a cryptographically secure random source, stop working after the Room expires, and join attempts are rate-limited. Length and expiry are in `product.md` (BR-12, BR-16).

## Input validation and web security
- Validate every request at the API boundary: types, allowed values (the four Rating options, a Preferred Genre from the allowed list), Session Preference validity (BR-6) and lengths (display names). Reject unknown fields. Return the standard error shape from `structure.md`.
- Use parameterized queries only (through SQLAlchemy).
- Treat display names and Movie Data Provider responses as untrusted. Render names as text, never as HTML. Validate Movie Data Provider data before use.
- Configure CORS to the known frontend origin only.

## Data retention
| Data | Rule | Status |
| --- | --- | --- |
| Account and Ratings | Kept until the user deletes the account | Confirmed principle |
| Rooms (Participants, Guest data, Session Preferences, Votes) | A Room becomes read-only once the Selected Movie is chosen. All of its data is deleted when it expires after [24 hours] of inactivity. | Confirmed (BR-16) |
| Cached movie metadata | Only as long as the Movie Data Provider's terms allow | Depends on its terms |
| Logs | No passwords, tokens, cookies, API keys or personal data; use opaque IDs | Confirmed |

No third-party analytics or trackers. Fonts are self-hosted, with no third-party font CDN (D-49).

**Poster images (Proposed, D-50).** The browser loads poster images directly from the Movie Data Provider's image server, so the provider receives the visitor's IP address and the image URL. The privacy notice and the About screen state this. MovieMatch stores no images.

**Development tools.** The GitHub MCP server token is a fine-grained token limited to the team repository, kept in the environment and never committed. Issues and comments contain no personal data and no Movie Data Provider content (D-45, `workflow.md`).

## Licensing and attribution
- The project license is not chosen yet (listed in the open technical decisions in `tech.md`).
- Third-party code and assets are listed in `docs/THIRD_PARTY.md` with license and source. Do not paste code or assets of unknown license.
- AI-generated code is reviewed and owned by the team.
- Movie Data Provider attribution rules are in `movie-data-api.md`.

## Demo, test and repository data
- Use synthetic data only. No real personal data in the repository, fixtures, screenshots or slides.
- Team member names belong in the README only, not in steering, specs or test data.
