---
inclusion: always
---
# Product: MovieMatch – Personal and Group Movie Discovery

MovieMatch helps individuals and groups choose a movie faster. It learns each user's long-term taste through quick ratings and combines it with what each person wants to watch right now.

This is an academic Spec-Driven Development project. Its main goal is to demonstrate a disciplined SDD process, so keep the product small. When the choice is between "more features" and "simpler, well-specified, well-tested", choose the simpler option.

Persistent, cross-cutting context only. Feature behavior belongs in `.kiro/specs/`.

Decision status labels used in all steering files:
- **Confirmed**: approved by the team or stated in the approved proposal.
- **Proposed**: a working default the team has not approved. Raise it before relying on it. Values in [brackets] are tunable numbers: the rule is decided, the number may still change in Design. Change one only through DECISIONS.md.
- **Open**: undecided. Do not invent a value. Ask, or leave it to the feature spec.

## Agreed scope (Confirmed)
The approved proposal is the source of truth for scope. Do not add features beyond it without team approval.

#[[file:docs/project-proposal.md]]

### Approved changes since the proposal (Confirmed)
`docs/project-proposal.md` is kept exactly as submitted. The team approved these changes afterwards (see `docs/DECISIONS.md`). Where the proposal text differs, these changes apply:
- **Guests (D-3, BR-1):** a Guest can join a Room without a permanent account. The proposal describes only account-based users.
- **Four Rating values (D-4, BR-2, BR-3):** `love`, `like`, `dislike` and `skip`, where Skip is neutral and never negative. The proposal does not name the rating options.
- **Preferred Genre (D-5, BR-6, BR-7):** a Participant may give a Preferred Genre as an alternative to one or two Inspiration Movies. The proposal allows only one or two movies.

Out of scope (do not build, do not propose): streaming playback or streaming-service integration, social networking (friends lists, feeds, comments, messaging), training custom machine-learning models.

## Target users (Confirmed)
- Individual viewers who want personal recommendations.
- Couples, families and groups of friends who need to agree on one movie.

## Glossary
Use exactly these terms in specs, code, UI text and tests.

| Term | Meaning | Do not call it |
| --- | --- | --- |
| Registered User | A person with a persistent personal account. Diagrams use the short role name "User". | member, customer |
| Guest | A person who joins one Room without a permanent account | anonymous user |
| Participant | A Registered User or Guest who has joined a specific Room | player, attendee |
| Host | The Participant who created the Room | admin, owner |
| Movie Data Provider | The external service that supplies movie metadata and recommendation or similarity data. Not chosen yet (see `movie-data-api.md`). | provider, movie API, data source |
| Movie | A title from the Movie Data Provider, referenced by the Movie Data Provider's ID | film, item |
| Rating | A Registered User's reaction to one Movie: `love`, `like`, `dislike` or `skip` | review, score |
| Skip | The neutral Rating. The UI may label it "Haven't watched". | not interested |
| Taste Profile | A Registered User's long-term preferences, derived from their Ratings | model, persona |
| Onboarding | The first rating round that builds an initial Taste Profile | signup quiz |
| Personal Recommendation | A Movie suggested to one Registered User | suggestion |
| Movie Night Room (Room) | A temporary group session that others join with a Room Code | session, lobby, party |
| Room Code | The unique code used to join a Room | invite ID, PIN |
| Inspiration Movie | A Movie a Participant picks to show what they want to watch now in this Room (one or two per Participant) | favorite, session pick |
| Preferred Genre | A single genre a Participant picks for this Room, as an alternative to Inspiration Movies | favorite genre, genre filter |
| Session Preference | A Participant's input for one Room: one or two Inspiration Movies, or a Preferred Genre (BR-6) | room settings |
| Ranked Movie | One entry in a Group Recommendation: a Movie with its rank and score | result, candidate |
| Group Recommendation | A ranked list of Ranked Movies for one Room | group suggestion |
| Vote | A Participant's choice among the Ranked Movies of a Group Recommendation | poll answer |
| Selected Movie | The Room's final choice | winner |

## Business rules
IDs are used for traceability in specs, code comments and tests.

Confirmed:
- BR-1: Registered Users have persistent accounts. A Guest can join a Room without creating one.
- BR-2: The only Rating options are `love`, `like`, `dislike` and `skip`.
- BR-3: `skip` means "no opinion". It never lowers a Movie's score, never counts as a dislike, does not change Taste Profile weights and does not count toward profile initialization. It may only be used to avoid showing the same Movie again.
- BR-4: Registered Users build a Taste Profile through Onboarding and can keep rating at any time.
- BR-5: MovieMatch provides Personal Recommendations and Group Recommendations.
- BR-6: Each Participant, whether a Registered User or a Guest, gives a Session Preference for each Room: one or two Inspiration Movies, **or** a Preferred Genre as an alternative. Three or more Inspiration Movies are never valid. A Participant cannot complete preference submission without a valid Session Preference. Inspiration Movies and a Preferred Genre cannot be combined: a Participant gives one or the other (D-11).
- BR-7: Group Recommendations combine each Participant's Taste Profile (when one exists) with all Participants' Session Preferences, both Inspiration Movies and Preferred Genres. A Guest has no Taste Profile, so only their Session Preference counts. It must still affect the result, including when it is a Preferred Genre. No Participant's input may be ignored.
- BR-8: Participants vote on Group Recommendations and the Room ends with one Selected Movie.
- BR-9: The ranking is MovieMatch's own lightweight mechanism. It may use candidates and similarity data from the Movie Data Provider, but the scoring logic stays ours (see `movie-data-api.md`).
- BR-10: Ratings belong to Registered Users only. Guests do not rate Movies.
- BR-11: A Taste Profile is "initialized" after at least [10] Ratings other than `skip`.
- BR-12: A Room Code is unique among active Rooms and [6] characters long.
- BR-13: A Room holds at most [8] Participants.
- BR-14: Each Participant has one Vote, which can be changed until voting is closed (D-12).
- BR-15: The Host starts and closes voting. If Ranked Movies tie for the most Votes, the Host chooses the Selected Movie among the tied Ranked Movies (D-12).
- BR-16: A Room becomes read-only once the Selected Movie is chosen. All of its data (Participants, Guest data, Session Preferences, Votes) is deleted when it expires after [24 hours] of inactivity (see `security-privacy.md`).
- BR-17: Movies a Registered User rated `dislike` are excluded from that user's Personal Recommendations.
- BR-18: Session Preferences (Inspiration Movies and Preferred Genres) are visible to the Room on purpose. Ratings and Taste Profiles are private to their owner.
- BR-19: Only Participants of a Room can see or act in it.
- BR-20: Each Room has exactly one Host, the Participant who created it.

Proposed (needs team approval and a requirement, see `docs/REQUIREMENT-CHANGE-PROPOSALS.md`):
- BR-21: Adult titles are excluded from Onboarding, search, Personal Recommendations and Group Recommendations (D-40).

Not approved: genre exclusion (for example "no horror") is not part of MovieMatch. Do not specify, design or build it.

## Open product decisions (resolve in Requirements or Design)
This is the only list of open product decisions. Open technical decisions are listed only in `tech.md`. Other files link here instead of repeating them.
- Whether adult titles are excluded (Proposed BR-21, D-40).

Decided in Design and no longer open: the rating weights (love +2, like +1, dislike −2, skip ignored), the personal and group formulas, 70% Session Preference and 30% Taste Profile, and the group fairness rule of 80% mean plus 20% minimum. See `docs/DECISIONS.md` D-19 to D-25 and the feature designs. A Room's own Inspiration Movies are never recommended to that Room (D-26). Movies disliked by a Participant are not removed from a Room's candidates (D-27).

Decided in Requirements and no longer open: Onboarding size and minimum Ratings, the combination rule and genre source, Host eligibility, the number of recommendations, the bracketed default values and the UI language (English only). See `docs/DECISIONS.md` D-11. The voting workflow and tie-breaking are in D-12 (BR-14, BR-15).
## Core user journeys
1. A Registered User rates Movies by swiping (Onboarding), then sees Personal Recommendations.
2. A Host creates a Room and shares the Room Code. Participants join (Guests with a name only), and each submits a Session Preference: one or two Inspiration Movies, or a Preferred Genre.
3. The system produces a Group Recommendation, Participants vote, and the Selected Movie is shown to all.

## Diagrams
- [UML Use Case diagram](../../docs/diagrams/use-case.png). The main goals of User and Guest, and the Movie Data Provider.
- [UML Domain Class diagram](../../docs/diagrams/domain-class.png). The conceptual business objects. It is not a database schema.
- Notes on all diagrams are in `diagrams.md`.
