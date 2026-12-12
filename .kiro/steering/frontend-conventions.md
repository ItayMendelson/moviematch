---
inclusion: fileMatch
fileMatchPattern: "frontend/**/*.{ts,tsx,css}"
---
# Frontend and UI/UX Conventions

Status: Proposed (depends on the React + TypeScript stack in `tech.md`).

- TypeScript `strict` mode. ESLint and Prettier must pass.
- All backend calls go through `src/api/`. Components never call `fetch` directly.
- Mobile-first: swipe rating, Room join and voting work on a phone-sized screen. Every screen also works on a desktop browser.
- Swiping is never the only input. Every Rating and Vote has a visible button (Love / Like / Dislike / Haven't watched) and keyboard support. "Haven't watched" is the neutral `skip` Rating (BR-3); the UI says it is neutral. Show progress toward profile initialization (BR-11).
- Every async screen shows loading, empty and error states, including when the Movie Data Provider is unavailable. Error messages are plain language and say what the user can do next.
- Use glossary terms from `product.md` in UI text. Keep UI text in one constants/i18n module.
- Room screens show Participants, their status (Session Preference submitted, voted) and their Session Preferences, never anyone's Ratings (BR-18).
- The Session Preference screen offers one or two Inspiration Movies, or a Preferred Genre picked from a list. It shows the 2-movie limit clearly, and it blocks submission until the preference is valid (BR-6). The two cannot be combined (D-11), so choosing one clears the other.
- Show the Movie Data Provider attribution wherever movie data appears, or in the app footer (see `movie-data-api.md`).
- Accessibility target: WCAG 2.1 level AA (Proposed). Thresholds the specs refer to:
  - Text contrast at least 4.5:1 (3:1 for large text and for control borders and icons).
  - Every action is operable with the keyboard, with a visible focus indicator.
  - Color is never the only signal: each Rating option, status and current Vote also has a text label.
  - Every icon-only control has an accessible name.
- Use one small set of reusable components and one styling approach.
