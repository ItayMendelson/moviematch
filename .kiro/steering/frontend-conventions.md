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
- Every async screen shows loading, empty and error states, including when the movie provider is unavailable. Error messages are plain language and say what the user can do next.
- Use glossary terms from `product.md` in UI text. Keep UI text in one constants/i18n module.
- Room screens show Participants, their status (Inspiration Movies chosen, voted) and their Inspiration Movies, never anyone's Ratings (BR-18).
- Show the Inspiration Movie picker with a clear 1–2 limit (BR-6).
- Show the provider attribution wherever movie data appears, or in the app footer (see `movie-data-api.md`).
- Accessibility target: WCAG 2.1 AA contrast for text and controls (Proposed).
- Use one small set of reusable components and one styling approach.
- If the genre extension (BR-X1 to BR-X3) is approved: genres are picked from a list, exclusions look visibly different from suggestions, and the Room is told which exclusions left too few candidates.
