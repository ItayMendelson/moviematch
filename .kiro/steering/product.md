---
inclusion: always
---
# Product: MovieMatch – Personal and Group Movie Discovery

MovieMatch helps individuals and groups choose a movie faster. It learns each user's long-term taste through quick ratings and combines it with what each person wants to watch right now.

This is an academic Spec-Driven Development project. Its main goal is to demonstrate a disciplined SDD process, so keep the product small. When the choice is between "more features" and "simpler, well-specified, well-tested", choose the simpler option.

Persistent, cross-cutting context only. Feature behavior belongs in `.kiro/specs/`.

Decision status labels used in all steering files:
- **Confirmed**: approved by the team or stated in the approved proposal.
- **Proposed**: a working default the team has not approved. Raise it before relying on it. Values in [brackets] are proposed numbers.
- **Open**: undecided. Do not invent a value. Ask, or leave it to the feature spec.

## Agreed scope (Confirmed)
The approved proposal is the source of truth for scope. Do not add features beyond it without team approval.

#[[file:docs/project-proposal.md]]

Out of scope (do not build, do not propose): streaming playback or streaming-service integration, social networking (friends lists, feeds, comments, messaging), training custom machine-learning models.

## Target users (Confirmed)
- Individual viewers who want personal recommendations.
- Couples, families and groups of friends who need to agree on one movie.

## Glossary
Use exactly these terms in specs, code, UI text and tests.

| Term | Meaning | Do not call it |
| --- | --- | --- |
| Registered User | A person with a persistent personal account | member, customer |
| Guest | A person who joins one Room without a permanent account | anonymous user |
| Participant | A Registered User or Guest who has joined a specific Room | player, attendee |
| Host | The Participant who created the Room | admin, owner |
| Movie | A title from the external movie data provider, referenced by the provider's ID | film, item |
| Rating | A Registered User's reaction to one Movie: `love`, `like`, `dislike` or `skip` | review, score |
| Skip | The neutral Rating. The UI may label it "Haven't watched". | not interested |
| Taste Profile | A Registered User's long-term preferences, derived from their Ratings | model, persona |
| Onboarding | The first rating round that builds an initial Taste Profile | signup quiz |
| Personal Recommendation | A Movie suggested to one Registered User | suggestion |
| Movie Night Room (Room) | A temporary group session that others join with a Room Code | session, lobby, party |
| Room Code | The unique code used to join a Room | invite ID, PIN |
| Inspiration Movie | One of the 1–2 Movies a Participant picks to show what they want to watch now in this Room | favorite, session pick |
| Group Recommendation | A ranked list of candidate Movies for one Room | group suggestion |
| Vote | A Participant's choice among Group Recommendation candidates | poll answer |
| Selected Movie | The Room's final choice | winner |

## Business rules
IDs are used for traceability in specs, code comments and tests.

Confirmed:
- BR-1: Registered Users have persistent accounts. A Guest can join a Room without creating one.
- BR-2: The only Rating options are `love`, `like`, `dislike` and `skip`.
- BR-3: `skip` means "no opinion". It never lowers a Movie's score, never counts as a dislike, does not change Taste Profile weights and does not count toward profile initialization. It may only be used to avoid showing the same Movie again.
- BR-4: Registered Users build a Taste Profile through Onboarding and can keep rating at any time.
- BR-5: MovieMatch provides Personal Recommendations and Group Recommendations.
- BR-6: Each Participant selects one or two Inspiration Movies per Room, no more and no fewer.
- BR-7: Group Recommendations combine each Participant's Taste Profile (when one exists) with all Participants' Inspiration Movies. A Guest has no Taste Profile, so only their Inspiration Movies count, and their input must still affect the result. No Participant's input may be ignored.
- BR-8: Participants vote on Group Recommendations and the Room ends with one Selected Movie.
- BR-9: The ranking is MovieMatch's own lightweight mechanism. It may use candidates and similarity data from the external provider, but the scoring logic stays ours (see `movie-data-api.md`).

Proposed:
- BR-10: Ratings belong to Registered Users only. Guests do not rate Movies.
- BR-11: A Taste Profile is "initialized" after at least [10] Ratings other than `skip`.
- BR-12: A Room Code is unique among active Rooms and [6] characters long.
- BR-13: A Room holds at most [8] Participants.
- BR-14: Each Participant has exactly one active Vote per Room and may change it until voting closes.
- BR-15: Only the Host starts and closes voting. Ties are broken by Group Recommendation score, then by earliest submitted Vote.
- BR-16: A Room expires after [24 hours] of inactivity and its data is deleted (see `security-privacy.md`). A Room becomes read-only after the Selected Movie is chosen.
- BR-17: Movies a Registered User rated `dislike` are excluded from that user's Personal Recommendations.
- BR-18: Inspiration Movies are visible to the Room on purpose. Ratings and Taste Profiles are private to their owner.
- BR-19: Only Participants of a Room can see or act in it.

Proposed extension (not in the approved proposal; needs team approval before any spec uses it):
- BR-X1: A Participant may also give Genre Suggestions (at most [3]) and Genre Exclusions for the Room, for example "no horror". A genre cannot be both suggested and excluded by the same Participant.
- BR-X2: A Genre Exclusion from any Participant removes movies of that genre from the Group Recommendation (veto). Alternative to confirm: a strong score penalty instead.
- BR-X3: If exclusions leave fewer than [3] candidates, the Room is told which exclusions caused it. They are never ignored silently.
- If approved, BR-6 changes to "at least one item in total, at most 2 Inspiration Movies", and the glossary gains Genre Suggestion and Genre Exclusion.

## Open product decisions (resolve in Requirements or Design)
- Number of Movies shown in Onboarding and minimum Ratings before Personal Recommendations appear.
- Numerical weights for Love, Like and Dislike, recommendation scoring formulas, relative weight of long-term taste vs. Inspiration Movies.
- Number of recommendations shown.
- Final values for the bracketed defaults above.
- UI language (English only, or also Hebrew/RTL).

## Core user journeys
1. A Registered User rates Movies by swiping (Onboarding), then sees Personal Recommendations.
2. A Host creates a Room and shares the Room Code. Participants join (Guests with a name only) and each picks 1–2 Inspiration Movies.
3. The system produces a Group Recommendation, Participants vote, and the Selected Movie is shown to all.

## Diagrams
UML Use Case, Deployment and domain Class diagrams are in `diagrams.md`.
