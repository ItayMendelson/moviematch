# UI review: Sign in

- **Date and commit:** 2 Jan 2027, branch `feature/taste-accounts-screens` from `main` ddb6dec, not committed yet
- **Task and criteria:** `taste-profile-and-recommendations` task 5.3; 2.1, 2.3, 2.5, 11.7, 11.8 (11.4 contrast by the token tests only; axe checks are task 11.2)
- **Data:** `FakeProvider` (`MOVIE_PROVIDER=fake`, its own database file). The screen shows no Movie data. Screenshots from the Docker stack on port 8081 with synthetic `example.com` accounts created through the API.

## Decisions before building
- **User's one job:** get back into the account.
- **Visual anchor:** the title "Sign in" in Big Shoulders.
- **CTA:** "Sign in".
- **Type sizes:** 44 px title on a phone, 64 px on desktop; 16 px labels (600), body and messages.
- **What color means here:** Seat red on the CTA only. Accent red for the top-row link, the focus ring and errors (border, icon, text). Muted grey for the lead.

Closest mockup: `join.png` (the only drawn form). It draws the inputs filled with `--color-surface`; this screen follows steering's Interaction states, "Transparent, `--color-border` border", because steering wins over a mockup (D-66).

## First and final version
![First version](first.png) ![Final version](final.png)

Both at 390 × 844, dark. `too-many-1280-light.png` shows the desktop layout, the light theme and the 429 message.

| Round | Problem seen on the screenshot | Fix |
| --- | --- | --- |
| 1 | On a phone the CTA sat right under the fields in the middle of the screen, not in the action bar at the bottom where the thumb reaches it. | The layout fills the screen and the action area takes the remaining space, so "Sign in" sits at the bottom on phones. On desktop it stays under the form. |
| 2 | Nothing new. Full pass over all 20 Sign in screenshots (5 states, 2 sizes, 2 themes). | — |

## Checks
| Case (from `screen-checks.md`) | Result | Screenshot or reason |
| --- | --- | --- |
| Phone, 390 px | OK | `final.png`; a script found no sideways scroll in any state, size or theme. |
| Desktop, 1280 px | OK | `too-many-1280-light.png`: title and lead on the left, form on the right, like About. |
| Light and dark theme | OK | Both, in every state. Dark: `final.png`; light: `too-many-1280-light.png`; the rest checked on a screenshot, not kept. |
| One CTA | OK | "Sign in" is the only Seat red element; Register is a top-row link. |
| Loading | OK | The button keeps its label, shows the spinner and gets `aria-disabled`; nothing moves (checked on a screenshot, not kept). |
| Error | OK | Wrong password: "Email or password is incorrect." with the accent border and icon, the password field cleared and focused (checked on a screenshot, not kept). After five failures: the 429 text in `too-many-1280-light.png`. |
| Keyboard focus | OK | Tab from the email field reaches the password field and the CTA; the 2 px accent ring with offset is visible around the red button (checked on a screenshot, not kept). |
| Fonts | OK | The only host the browser requested was `localhost:8081`. |
| Missing poster, broken poster, long title, Movie data unavailable | NOT APPLICABLE | No Movies on this screen. |

**Scan:** `uv run --no-project python .kiro/skills/unslop-ui/scripts/scan_ui.py <29 changed files>` ends with "ui scan: 1 hits in 29 files". Kept: `Button.module.css`, the endless spin of the loading spinner, which the Loading state requires; it stops under `prefers-reduced-motion`. A second hit, the vague "Something went wrong. Try again.", was replaced by two messages that name the cause.

## Not checked
- Screen reader output (the alert region and focus moves are covered by component tests only).
- A real phone, and browsers other than Chromium (Playwright's headless shell).
- A browser with a real Guest cookie: the join endpoint does not exist yet (`movie-night-rooms` task 3). Component tests cover a Guest (403).
- axe checks (task 11.2).

**Reviewed by a team member:** Raz, 2 Jan 2027, in the running app. Approved.
