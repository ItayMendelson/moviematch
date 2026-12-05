---
inclusion: fileMatch
fileMatchPattern: "frontend/**/*.{ts,tsx,css}"
---

# Frontend and UI/UX Conventions

- TypeScript `strict` mode; ESLint and Prettier must pass.
- All backend calls go through `src/api/`; components never call `fetch` directly.
- Mobile-first layout; the core flows (swipe rating, room join, voting) must work on a phone-sized screen.
- Swipe interface: every swipe has an equivalent visible button (Love / Like / Dislike / Haven't watched) and keyboard support. "Haven't watched" is a neutral answer, not a failure, and the UI must say so. Show progress toward profile initialization.
- Every async screen shows loading, empty, and error states. Error messages are plain language and say what the user can do next.
- The Session Preferences screen lets a user add movies, pick genres from a list (including sub-genres like rom-com), and mark genres to exclude, in any combination. Exclusions are visually distinct from suggestions.
- Room screens show participants, their submission status (preferences submitted, voted) and their shared Session Preferences, without exposing anyone's ratings.
- When exclusions leave too few candidates, show which exclusions caused it (BR-12).
- Show the TMDB attribution wherever movie data is displayed or in the app footer.
- Keep UI text in one place (a constants/i18n module) to ease later translation.
