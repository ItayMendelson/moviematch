---
inclusion: always
---

# Business, Privacy and Legal Constraints

This is an academic project. These are engineering constraints, not legal advice or guarantees of compliance. Verify current third-party terms before release.

## TMDB (movie data source)
- Show TMDB attribution in the app (about/footer) and README, stating that the product uses the TMDB API and is not endorsed or certified by TMDB. Use the official logo only as TMDB's guidelines allow.
- Use TMDB data and images only as permitted by TMDB's current API terms. Keep API use non-commercial unless a commercial arrangement is made.
- Respect rate limits. Cache movie metadata only within what the terms allow; do not bulk-copy the catalog.
- The API key is a secret: environment variable only, never in code, logs, specs, or `mcp.json`.

## Personal data and privacy
- Collect the minimum: a display name, and an account identifier only if accounts are used. No real names, location, contacts, or payment data.
- Ratings and Taste Profiles are personal data: visible only to their owner. Other Room participants must see only aggregated or Session-Pick-level information, never another person's full ratings.
- Show a short notice explaining what is stored and why before the first rating.
- Provide a user-triggered "delete my data" action that removes the profile and ratings.
- Room data (participants, Session Preferences, votes) is deleted when the Room expires (BR-8).
- Do not log personal data or tokens. Logs use opaque IDs.
- No third-party analytics or trackers.

## Security principles
- Validate all input at the API boundary (Pydantic); reject unknown fields.
- Parameterized queries only (via SQLAlchemy); no string-built SQL.
- Passwords (if accounts exist) are hashed with a modern algorithm (argon2 or bcrypt); never stored or logged in plain text.
- Room Codes are generated with a cryptographically secure random source and rate-limit join attempts.
- Authorize every Room action server-side (Host-only actions, one Vote per Participant).
- Configure CORS to the known frontend origin only.
- Secrets live in environment variables; `.env` is git-ignored.

## Licensing and attribution
- The project license is [to be chosen by the team]. Third-party code and assets are listed in `docs/THIRD_PARTY.md` with license and source.
- AI-generated code is reviewed and owned by the team. Do not paste code or assets of unknown license.
- Test data must be synthetic or legally shareable. No real users' data in the repository.

## Accessibility
- Swipe gestures must have a button alternative (keyboard and screen-reader accessible).
- Meet WCAG 2.1 AA contrast for text and controls.
