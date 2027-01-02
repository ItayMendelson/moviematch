# Screen checks

Cases to see on a screenshot before a screen is done. In the Criteria column, taste is
`taste-profile-and-recommendations`, rooms is `movie-night-rooms` and group is
`group-recommendations-and-voting`. "Design" means that the case, or the
part of it that goes beyond the cited criteria, comes from `frontend-conventions.md` or this skill.

Mark each case `OK`, `PROBLEM` or `NOT CHECKED`, with the screenshot that shows it.

## Every screen

| Case | What must be true | Criteria |
| --- | --- | --- |
| Phone, 390 px | No sideways scroll, nothing cut off, the CTA is reachable with the thumb | Design |
| Desktop, 1280 px | The width is used on purpose, not one stretched phone column | Design |
| Light and dark theme | Both look finished; text, borders and the Like button stay readable. The app starts dark; take light screenshots with `mm_theme` set to `light` | taste 11.8, D-55, D-67 |
| One CTA | One Seat red button; everything else is secondary | Design |
| Loading | The State card, with no jump when the content arrives | Design |
| Error | Says what happened in plain words, with one next step | Design |
| Keyboard focus | The focus ring is visible on every control | taste 5.3, 11.4, rooms 7.6, group 7.5 |

## Screens that show Movies

| Case | What must be true | Criteria |
| --- | --- | --- |
| Missing poster | The title placeholder has the size of a poster, and the grid stays aligned | taste 5.6, rooms 3.13, group 3.3, Design |
| Broken poster link | The same placeholder, not the browser's broken image | Design |
| Long title | Wraps or is cut cleanly; year, score and buttons stay in place | Design |
| Movie data unavailable | An error with a retry, never an empty list | taste 5.8, 8.8, rooms 6.1 |

## By screen

| Screen | Case | What must be true | Criteria |
| --- | --- | --- | --- |
| Join a Room | Unknown Room Code | One message that does not say whether the code ever existed | rooms 2.5 |
| Join a Room | Name taken, Room full | The message names the cause; the typed values stay | rooms 2.6, 2.13, Design |
| Onboarding | First Movie, 0 of 10 | Four labeled Rating buttons visible without scrolling at 390 px | taste 5.2, 5.4, Design |
| Onboarding | 10 Ratings reached | The way to finish is the clear next step | taste 5.5, Design |
| Picked for you | Three Movies only | Looks intended, not half empty | taste 8.7, Design |
| Rating history | No Ratings | "You have not rated any Movies yet." and a way to start | taste 12.3, Design |
| Room view | Host alone in a new Room | Leads to sharing the Room Code; shows why voting cannot start yet | rooms 4.1, group 1.4, Design |
| Room view | 8 Participants, one 40-character name | The list stays readable; names never push the status away | rooms 2.2, 2.6, 4.1, Design |
| Room view | One Participant still waiting | It is clear who is missing | rooms 4.1, group 1.3, Design |
| Room view | Viewed by a non-Host | No "Start voting"; says what happens next | group 1.2, Design |
| Session Preference | Two Movies chosen | The limit is clear before a third is tried | rooms 3.2, Design |
| Session Preference | Search finds nothing | Says so and suggests another title or a Preferred Genre | Design |
| Vote | Before and after voting | "Your Vote" as text, and nothing moves when it appears | group 4.10, 7.6, Design |
| Tie choice | Seen by the Host and by others | The Host chooses; the others see who they wait for | group 5.2, 5.4, Design |
| Selected Movie | Result | The Movie is the largest thing on the screen; no actions that a closed Room rejects | group 5.8, 5.9, Design |
