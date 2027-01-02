# UI review: Privacy notice

- **Date and commit:** 2 Jan 2027, branch `feature/taste-accounts-screens` from `main` ddb6dec, not committed yet
- **Task and criteria:** `taste-profile-and-recommendations` task 5.3; 4.1, 4.3, 4.4, 2.2 (Sign out in the account menu), 11.7, 11.8 (11.4 contrast by the token tests only; axe checks are task 11.2)
- **Data:** `FakeProvider` (`MOVIE_PROVIDER=fake`). No Movie data. A synthetic account registered in the script.

## Decisions before building
- **User's one job:** understand that Ratings stay private before the first Rating.
- **Visual anchor:** the title "Before you rate".
- **CTA:** "Continue to rating".
- **Type sizes:** 44 px title on a phone, 64 px on desktop; the two statements at 16 px in full text colour, because they are the content of the screen.
- **What color means here:** no red except the CTA. No warning icon or box: the notice informs, it does not alarm.

Closest mockup: none draws it. `docs/ui/README.md` says undrawn screens reuse the form, the state card and one CTA; the layout is the one of Sign in and Register.

## First and final version
![First version](first.png) ![Final version](final.png)

Both at 390 × 844, dark. `1280-light.png` shows the desktop layout in the light theme.

| Round | Problem seen on the screenshot | Fix |
| --- | --- | --- |
| 1 | The CTA sat in the upper half of the phone screen, right under the two statements. | The shared layout puts the action area at the bottom on phones. |
| 2 | Nothing new. Full pass over the 8 notice screenshots, including the open account menu. | — |

## Checks
| Case (from `screen-checks.md`) | Result | Screenshot or reason |
| --- | --- | --- |
| Phone, 390 px | OK | `final.png`; no sideways scroll. |
| Desktop, 1280 px | OK | `1280-light.png`. The left column holds only the title; the statements are on the right, at reading width. |
| Light and dark theme | OK | `final.png` (dark), `1280-light.png` (light). |
| One CTA | OK | "Continue to rating". |
| Loading, Error | NOT CHECKED visually | Same submit button and form message as Sign in; the network-failure and 401 cases are covered by component tests. |
| Keyboard focus | OK | Checked on the Sign in screenshots; the same button component. |
| Account menu with Sign out | OK | Rating history, About, Sign out, in the same item style (checked on a screenshot, not kept). |
| Notice text (4.3, 4.4) | OK | Both statements in full, as in `text.ts`. |
| Missing poster, broken poster, long title, Movie data unavailable | NOT APPLICABLE | No Movies on this screen. |

**Scan:** see the Sign in review.

## Not checked
- Screen reader output, a real phone, other browsers, axe checks (task 11.2).

**Reviewed by a team member:** Raz, 2 Jan 2027, in the running app. Approved.
