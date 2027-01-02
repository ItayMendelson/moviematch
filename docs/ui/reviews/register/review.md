# UI review: Register

- **Date and commit:** 2 Jan 2027, branch `feature/taste-accounts-screens` from `main` ddb6dec, not committed yet
- **Task and criteria:** `taste-profile-and-recommendations` task 5.3; 1.1, 1.2, 1.4, 1.5, 1.6, 1.9, 11.7, 11.8 (11.4 contrast by the token tests only; axe checks are task 11.2)
- **Data:** `FakeProvider` (`MOVIE_PROVIDER=fake`, its own database file). The screen shows no Movie data. Synthetic `example.com` accounts.

## Decisions before building
- **User's one job:** create an account, knowing what is stored.
- **Visual anchor:** the title "Register" in Big Shoulders.
- **CTA:** "Create account".
- **Type sizes:** 44 px title on a phone, 64 px on desktop; 16 px labels (600), hints, body and the stored-data note.
- **What color means here:** Seat red on the CTA only. Accent red for errors, links and focus. Muted grey for the lead, the hints and the stored-data note, which has no box.

Closest mockup: `join.png`, with the same field, hint and CTA layout. Inputs are transparent with a border, as steering says, not filled as in the mockup (D-66).

## First and final version
![First version](first.png) ![Final version](final.png)

Both at 390 × 844, dark, after "Create account" with an empty form. `taken-1280-dark.png` shows the desktop layout with `EMAIL_TAKEN`.

| Round | Problem seen on the screenshot | Fix |
| --- | --- | --- |
| 1 | Every invalid field showed its error and, under it, its hint: "Enter a display name of 1 to 40 characters." followed by "1 to 40 characters." The rule was said twice. | While a field has an error, the error replaces the hint, and `aria-describedby` points to the error only. |
| 1 | The stored-data note sat at the same gap as the field hints, so it read like a hint of the password field. | More space above the note, so it reads as its own block. |
| 1 | The CTA sat in the middle of a short phone screen. | Same fix as Sign in: the action area takes the remaining space on phones. On this longer form the page scrolls and the CTA follows the note. |
| 2 | Nothing new. Full pass over all 16 Register screenshots (4 states, 2 sizes, 2 themes). | — |

## Checks
| Case (from `screen-checks.md`) | Result | Screenshot or reason |
| --- | --- | --- |
| Phone, 390 px | OK | `final.png`; no sideways scroll in any state. The form with errors is 1048 px high and scrolls. |
| Desktop, 1280 px | OK | `taken-1280-dark.png`: two columns; the form column is at most 480 px wide. |
| Light and dark theme | OK | Both in every state (checked on a screenshot, not kept, except the two kept images). |
| One CTA | OK | "Create account". "Sign in instead" is a text link inside the email error. |
| Loading | OK | Same submit button as Sign in (checked on the Sign in screenshots). |
| Error | OK | Empty form: each field marked, first one focused (`final.png`). `EMAIL_TAKEN`: message and "Sign in instead" under the email field, values kept (`taken-1280-dark.png`). |
| Keyboard focus | OK | The focused invalid field shows the accent ring outside its accent border (`final.png`). |
| What is stored and why (1.4) | OK | The note names every stored item and the three purposes, and says nothing is used for marketing. |
| Fonts | OK | Only `localhost:8081` requested. |
| Missing poster, broken poster, long title, Movie data unavailable | NOT APPLICABLE | No Movies on this screen. |

**Scan:** see the Sign in review; the same 29 files, 1 hit kept (the loading spinner).

## Not checked
- The unknown-field message ("MovieMatch could not accept one of the values…") and the server-error message were changed after the last screenshots; they use the same form message component. Covered by component tests only.
- Screen reader output, a real phone, other browsers, axe checks (task 11.2).

**Reviewed by a team member:** Raz, 2 Jan 2027, in the running app. Approved.
