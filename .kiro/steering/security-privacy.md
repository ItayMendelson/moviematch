---
inclusion: always
---

# Security and Privacy

MovieMatch stores account data and viewing preferences. Viewing preferences are personal data. These rules are proportionate to an academic project, but they are mandatory for all code, specs, tests and demo material.

**MovieMatch makes no claim of legal compliance** (for example GDPR or Israeli privacy law). Documentation must describe the measures taken. It must never state or imply a legal guarantee.

## Secrets

- API keys, session secrets and passwords live only in environment variables loaded from a local `.env` file. `.gitignore` excludes `.env` and `.env.*`.
- `.env.example` lists every required variable with a placeholder value, such as `MOVIE_API_KEY=your-key-here`.
- Never put secrets in code, steering, specs, tests, logs, screenshots, slides or MCP configuration committed to the repository.
- The movie provider's API key is used only by the backend and is never sent to the browser.

## Registered Users

- Store passwords only as a slow, salted hash, using an established library (bcrypt or argon2). Never store or log a plain password.
- Keep sign-in state in an `httpOnly`, `SameSite` session cookie, so browser scripts cannot read it.
- Collect only the minimum data: display name, sign-in identifier (such as email), password hash, Ratings and Room activity. Do not collect birth dates, phone numbers, locations or real names unless a spec justifies it.
- At registration, tell users what is stored and why. Consent is recorded by the act of registering. Do not add marketing consent, because there is no marketing.
- A Registered User can delete their account. Deletion removes their profile and Ratings.

## Guests

- A Guest joins with a Room Code and a display name only. They are never asked for an email, a password or other identifying data.
- Guest identity is a temporary token tied to one Room. It gives no access to any other Room or to account features.
- Guest data (display name, Inspiration Movies, Votes) belongs to the Room and is removed or anonymized when the Room's data is deleted.
- UI text must make clear that guest participation is temporary.

## Rooms and authorization

- The backend enforces every permission. Only Participants of a Room can read or change it, and only the Host can perform host-only actions.
- Room Codes must be random and hard to guess, and they must stop working after the Room expires. The code length and expiry time are **Open** and set in Requirements.
- A Participant can change only their own Inspiration Movies and Votes.

## Input validation

- Validate every request at the API boundary: types, allowed values (the four Rating options), counts (1–2 Inspiration Movies) and lengths (display names).
- Reject unknown fields, and return the standard error shape defined in `structure.md`.
- Treat display names as untrusted text, and render them as text, never as HTML.
- Treat external provider responses as untrusted too. Validate them before use (see `movie-data-api.md`).

## Data retention

| Data | Rule | Status |
| --- | --- | --- |
| Account and Ratings | Kept until the user deletes the account | Confirmed principle |
| Rooms, Inspiration Movies, Votes, Guest data | Temporary. Deleted or anonymized after the Room ends or expires. | Principle confirmed. **Periods Open.** |
| Cached movie metadata | Kept only as long as the chosen provider's terms allow | Depends on the provider |
| Logs | Never contain passwords, tokens, cookies or API keys | Confirmed |

## Demo, test and repository data

- Use synthetic users and data only. No real personal data in the repository, fixtures, screenshots or slides.
- Team member names belong in the README only, not in steering, specs or test data.
