# MovieMatch UI design: "Red seats, dark room"

The team chose this visual identity on 18 Dec 2026 (D-52). It replaces the navy and orange direction in D-47. The tokens, contrast check and component rules are in [`frontend-conventions.md`](../../.kiro/steering/frontend-conventions.md), which is the source of truth. Navigation between screens is described in `frontend-conventions.md`, "Screens and navigation".

The images are PNG exports (2x) of the team's design canvas. The mockups are prototypes, not pixel specifications: the poster blocks are placeholders for real poster art from the Movie Data Provider, and the Movies, names and numbers are made-up examples. `vote.png` and `tie-choice.png` show a middot between the Match score and the Vote count; build it as a gap, as `frontend-conventions.md` says.

## Design system
![Design system: palette, type, Rating buttons and components](design-system.png)

## Key screens (phone, 390 × 844)

| Screen | Image | Shows | Criteria |
| --- | --- | --- | --- |
| Onboarding | [onboarding.png](onboarding.png) | Swipe card, four labelled Rating buttons, film-strip progress "6 of 10 Ratings" | `taste-profile-and-recommendations` 5.2–5.4, 5.6, 5.9, 11.5 |
| Picked for you | [recommendations.png](recommendations.png) | Personal Recommendations as a poster grid, "Create a Movie Night Room" as the CTA, About and attribution link | `taste-profile-and-recommendations` 8.1, 8.4, 8.5 |
| Join a Room | [join.png](join.png) | Room Code and display name with their limits, the temporary-Guest notice | `movie-night-rooms` 2.2, 2.3, 2.8 |
| Room view (Host) | [room.png](room.png) | Room Code letter board, Participants with role and status, Session Preferences but no Ratings, "Start voting" | `movie-night-rooms` 4.1–4.3; `group-recommendations-and-voting` 1.1 |
| Session Preference | [preference.png](preference.png) | Inspiration Movies or Preferred Genre (switching clears the other), the 2-Movie limit | `movie-night-rooms` 3.1, 3.4, 3.5, 3.12–3.14 |
| Group Recommendation and Vote | [vote.png](vote.png) | Five Ranked Movies with rank, Match score and Vote count, the current Vote marked "Your Vote", "Close voting" | `group-recommendations-and-voting` 3.1, 4.1, 4.10, 7.6 |
| Tie choice (Host) | [tie-choice.png](tie-choice.png) | Frozen counts, the tied Ranked Movies only, "Choose this movie" | `group-recommendations-and-voting` 5.2, 5.3 |
| Room view, light theme | [room-light.png](room-light.png) | The same screen in the light theme (D-55): the letter board stays dark, links and focus use `#B81E33` | `taste-profile-and-recommendations` 11.8 |
| Selected Movie | [selected.png](selected.png) | The Selected Movie ticket, read-only Room, expiry notice | `group-recommendations-and-voting` 5.8; `movie-night-rooms` 5.1, 5.3 |

![Onboarding](onboarding.png) ![Picked for you](recommendations.png) ![Join a Room](join.png) ![Room view](room.png)

![Room view, light theme](room-light.png)

![Session Preference](preference.png) ![Group Recommendation and Vote](vote.png) ![Tie choice](tie-choice.png) ![Selected Movie](selected.png)

## Consistency checks made on the mockups (F-37)
- The example Room's Inspiration Movies (Arrival, Paddington 2, Spirited Away) do not appear among its Ranked Movies (D-26).
- The Match score is a whole number from 0 to 100 and is labelled as not a chance (D-29).
- Every Ranked Movie shows its Vote count (`group-recommendations-and-voting` 4.10).
- The swipe hint names one direction for each of the four Rating values (`taste-profile-and-recommendations` 5.9).
- No screen offers a share link: joining is by Room Code only (`movie-night-rooms` 2).

Screens not drawn (sign in, register, privacy notice, Rating history, About, account deletion) reuse the same components: a form, a state card and one CTA.
