# UI review: About and the shell (header, top row, footer, theme switch, state card)
- **Date and commit:** 2 Jan 2027, branch `feature/taste-frontend-shell` from `main` 7b8e5ab, not committed yet
- **Task and criteria:** `taste-profile-and-recommendations` task 4; 8.5, 11.4 (colours only), 11.7, 11.8
- **Data:** `FakeProvider`. These screens show no Movie data and no poster. The screenshots come from `vite preview` of the production build, with no backend.
## Decisions before building
- **User's one job:** find out where the movie data comes from and what the notice says.
- **Visual anchor:** the screen title in Big Shoulders. The TMDB logo is deliberately small and sits on a dark panel.
- **CTA:** none. About has no main action, so no Seat red appears. The not-found state card has one CTA, "Go to the start".
- **Type sizes:** 44 px title on a phone, 64 px on desktop, 24 px section heading, 16 px body.
- **What color means here:** accent red is for links, the wordmark and the focus ring only. Muted grey is for the supporting statements.
## First and final version
Only `first.png`, `final.png`, `about-1280-light.png` and this file are kept. The other screenshots were used during the review and deleted from the repository.

![First version](first.png) ![Final version](final.png)
| Round | Problem seen on the screenshot | Fix |
| --- | --- | --- |
| 1 | The provider block was a card with a second dark box (the logo panel) inside it: box in a box. | Removed the card fill and padding. The logo panel is the only box. Desktop still shows two columns (title left, provider right). |
| 1 | The footer About link was 13 px and easy to miss, although every screen depends on it (8.5). | Raised to the 16 px body size. The touch target stays 44 px high. |
| 2 | The intro read "the people you watch with choose a movie", which is hard to parse. | Reworded to "you and your group choose a movie faster". |
| 3 | The first keyboard screenshot showed no focus ring, because the script pressed Tab from the wrong starting point. | The script was wrong, not the app. A corrected run shows the ring on the skip link, the wordmark, the account button and the theme switch. |
## Checks
| Case (from `screen-checks.md`) | Result | Screenshot or reason |
| --- | --- | --- |
| Phone, 390 px | OK | `final.png` (About, dark); the other phone screenshots: checked on a screenshot, not kept. A script found no sideways scroll on About, Join, Sign in and the not-found page, in both themes and both sizes. |
| Desktop, 1280 px | OK | `about-1280-light.png` (kept); dark: checked on a screenshot, not kept. Two columns. The lower half is empty because the page is short. |
| Light and dark theme | OK | Both themes for every screenshot. The Like button and the Room Code board do not exist yet, so their light-theme readability is NOT CHECKED. |
| Theme starts from the device, keeps the choice | OK | A script loaded the page with a dark device, chose light, reloaded and found `data-theme="light"` with `mm_theme` set. The tests in `frontend/tests/theme.test.tsx` cover it too. |
| One CTA | OK | About has none. The not-found card has one (checked on a screenshot, not kept). |
| Loading | NOT CHECKED visually | The loading variant of the state card is covered by a component test only. No screen uses it yet. |
| Error | NOT CHECKED visually | Same: a component test only. The design-system mockup shows the intended look. |
| Keyboard focus | OK | skip link, wordmark, account button and theme switch, checked on a screenshot, not kept: a 2 px accent ring with an offset. |
| Account menu | OK | Menu open in both themes, checked on a screenshot, not kept. Only Rating history and About. |
| Fonts | OK | The browser reported the self-hosted faces as loaded, and the only host requested on About was `localhost:4173`. |
| Missing poster, broken poster, long title, Movie data unavailable | NOT APPLICABLE | No Movies on these screens. |
**Scan:** `uv run python .kiro/skills/unslop-ui/scripts/scan_ui.py frontend/src` finished with 2 hits, both kept. `StateCard.module.css`: the loading spinner animates endlessly, which `frontend-conventions.md` requires for the Loading state, and it stops under `prefers-reduced-motion`. `Wordmark.module.css`: uppercase is the wordmark in the mockups, not an eyebrow label. A third hit (vague error text) was fixed.
## Not checked
- Real phone and real browsers other than Chromium (Playwright's headless shell).
- The light-theme look of the Like button, Room Code tiles and other components that later tasks build. The contrast review found a gap, see the task report: `--color-bg` is used as the label colour on Blush and on the letter board, and in the light theme that pair is 1.60:1 and 1.05:1.
- Screen reader output.
- Whether the TMDB logo size satisfies TMDB's "less prominent" rule. It is 120 px wide and the wordmark about 160 px wide, a judgement call for the team.
**Reviewed by a team member:** Itay, 2 Jan 2027. The final screenshots are approved.
