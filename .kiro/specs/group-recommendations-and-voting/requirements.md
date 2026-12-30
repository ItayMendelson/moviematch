# Requirements Document

Feature: Group Recommendations and Voting

Spec folder: `group-recommendations-and-voting`. Cite criteria as `group-recommendations-and-voting N.M`.

## Introduction
When every Participant has given a Session Preference, the Host starts voting. The system combines each Taste Profile (when one exists) with all Session Preferences into a Group Recommendation of Ranked Movies. Participants vote, the Host closes voting, and the Room ends with one Selected Movie.

## Glossary
Shared terms (Group Recommendation, Ranked Movie, Vote, Selected Movie, Host, Participant) are defined in the glossary of `.kiro/steering/product.md`. Terms new to this spec:

| Term | Meaning |
| --- | --- |
| Room state | `collecting` -> `voting` -> `awaiting_host_choice` (only after a tie) -> `closed`. A closed Room is read-only. `collecting` is owned by `movie-night-rooms`. |
| Candidate Movie | A Movie from the Movie Data Provider that the system may rank for a Room. |
| Score | The number MovieMatch's ranking gives a Candidate Movie. The formula is decided in Design. |
| Vote count | The number of Votes a Ranked Movie has in the Room. |
| Tied Ranked Movies | The Ranked Movies that share the highest Vote count when voting closes. When no Votes were cast, all Ranked Movies are tied. |

## Status labels and conventions
- Values in [brackets] are tunable numbers: the rule is decided, the number may still change in Design. Change one only through `docs/DECISIONS.md`. D-10 to D-17 there are Confirmed.
- Pattern tags and forms: `[U]` THE system SHALL; `[S]` WHILE <state> THE system SHALL; `[E]` WHEN <trigger> THE system SHALL; `[O]` WHERE <feature> THE system SHALL; `[X]` WHILE <state> WHEN <trigger> THE system SHALL; `[W]` IF <condition> THEN THE system SHALL (also WHILE <state>, IF <condition> THEN THE system SHALL).
- Error shape and status codes follow `structure.md`, and so does the order in which errors are checked (Error precedence, D-35).
- **State-code rule:** The response in 5.9 for a `closed` Room wins over every other state code. The other state codes in this spec and in `movie-night-rooms` cover only the non-closed states.
- Cross-feature rules live in steering and are referenced: provider timeouts and retries (`movie-data-api.md`), accessibility thresholds (`frontend-conventions.md`), test mapping and the performance reference environment (`testing-approach.md`). UI language is English only (`taste-profile-and-recommendations` 11.7).

## Boundaries and assumptions
- In scope: starting voting, ranking properties, Votes, closing voting, tie handling, the Selected Movie.
- Out of scope: the scoring formula and weights (Design, BR-9), genre exclusion (not approved), a second voting round, chat.
- Priority rule (MoSCoW): **Must** = needed to complete a core user journey in `product.md` (here journey 3: Group Recommendation, vote, Selected Movie), or to enforce a Confirmed privacy or access rule (BR-10, BR-18, BR-19). **Should** = required by steering or a business rule, or needed for robustness, but not on the journey path. **Could** = useful and dropped first.
- A (Confirmed, D-11): the Group Recommendation has [5] Ranked Movies, and voting needs at least [2] Participants.
- A (Confirmed, D-12): each Participant has one Vote, which can be changed until voting is closed. The Host starts and closes voting. On a tie the Host chooses the Selected Movie among the Tied Ranked Movies.
- A: Vote counts per Ranked Movie are visible to all Participants.
- A: a Room whose Host stops acting stays in its current state until it expires (`movie-night-rooms` 5.1).
- A: the title, year and poster URL of each Ranked Movie are stored when the Group Recommendation is generated, within the Movie Data Provider's terms (checked in Design).

---

## Requirements

### Requirement 1: Start voting (Must)
**User Story:** As the Host, I want to start voting when everyone is ready, so that the group sees one ranked list.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

- 1.1 [E] WHEN the Host starts voting in a `collecting` Room with at least [2] Participants, all of whom have a valid Session Preference THE system SHALL generate the Group Recommendation, store it, and change the Room state to `voting`.
- 1.2 [W] IF a Participant who is not the Host asks to start voting THEN THE system SHALL respond with status 403 and code `HOST_ONLY`.
- 1.3 [W] WHILE at least one Participant has no valid Session Preference, IF the Host starts voting, THEN THE system SHALL respond with status 409 and code `PREFERENCES_INCOMPLETE`, list the display names without one, and keep the Room in `collecting` (BR-6).
- 1.4 [W] WHILE a Room has fewer than [2] Participants, IF the Host starts voting, THEN THE system SHALL respond with status 409 and code `NOT_ENOUGH_PARTICIPANTS`.
- 1.5 [W] WHILE a Room is in state `voting` or `awaiting_host_choice`, IF the Host starts voting, THEN THE system SHALL respond with status 409 and code `ROOM_NOT_COLLECTING`.
- 1.6 [W] IF the Host starts voting and no Candidate Movie can be found for the combined preferences THEN THE system SHALL respond with status 409 and code `NO_CANDIDATES` and keep the Room in `collecting`.
- 1.7 [W] IF the Movie Data Provider is still failing after the limits in `movie-data-api.md` (integration rule 10), is rate limited (HTTP 429) or returns an unreadable response while candidates are fetched THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE`, keep the Room in `collecting` and allow the Host to retry.
- 1.8 [E] WHEN voting starts THE system SHALL make the new state and the Group Recommendation visible to every Participant within [5] seconds, measured as in 7.3.
- 1.9 [W] IF a user who is not a Participant asks to start voting THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT` (BR-19).
- 1.10 [E] WHEN voting starts THE system SHALL compute the Group Recommendation from the Session Preferences stored at that moment.

### Requirement 2: Ranking properties (Must)
**User Story:** As a Participant, I want the group list to reflect everyone's input, so that no one is ignored.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

- 2.1 [U] THE system SHALL compute the Group Recommendation with MovieMatch's own scoring (BR-9) and SHALL use Movie Data Provider data only as candidates and similarity data.
- 2.2 [U] THE system SHALL include in the computation every Participant's Session Preference, Inspiration Movies and Preferred Genres alike (BR-7).
- 2.3 [U] THE system SHALL include the Taste Profile of every Registered User Participant whose profile is initialized (BR-7).
- 2.4 [U] THE system SHALL let a Participant without an initialized Taste Profile, including every Guest, affect the result through the Session Preference alone.
- 2.5 [U] THE system SHALL let a Guest's Preferred Genre change the Score compared with the same Room in which that Guest's Preferred Genre is a different genre, for every Candidate Movie that has exactly one of the two genres.
- 2.6 [U] THE system SHALL NOT let a Rating of `skip` change any Movie's Score (BR-3).
- 2.7 [U] THE system SHALL return identical Ranked Movies, Scores and order for identical inputs. Equal Scores SHALL be ordered by ascending Movie ID.
- 2.8 [U] THE system SHALL return no more than [5] Ranked Movies.
- 2.9 [U] THE scoring functions SHALL be pure: they SHALL NOT access the network, the database or the clock (tech.md principle 4).
- 2.10 [U] THE system SHALL number the Ranked Movies with consecutive ranks starting at 1.
- 2.11 [U] THE system SHALL include each Movie at most once in a Group Recommendation.
- 2.12 [U] THE system SHALL NOT include among the Candidate Movies a Movie marked as adult by the Movie Data Provider (BR-21).
- 2.13 [U] THE system SHALL NOT include any of the Room's Inspiration Movies among its Candidate Movies (D-26).

### Requirement 3: Show the Group Recommendation (Must)
**User Story:** As a Participant, I want to see the ranked movies with their details, so that I can choose with confidence.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

- 3.1 [S] WHILE the Room is in `voting`, `awaiting_host_choice` or `closed` THE system SHALL show every Participant each Ranked Movie with rank, Score, title, year and poster.
- 3.2 [U] THE system SHALL NOT show a Participant's Ratings or Taste Profile in the Group Recommendation (BR-18); only aggregated results appear.
- 3.3 [W] IF a Movie has no poster THEN THE system SHALL show a text placeholder with the title.
- 3.4 [U] THE system SHALL show the attribution notice that the chosen Movie Data Provider requires on the About screen, linked from every screen.
- 3.5 [W] IF a user who is not a Participant requests the Group Recommendation THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT` (BR-19).
- 3.6 [U] THE system SHALL label the Score as a "Match score" from 0 to 100 and SHALL NOT present it as a probability (D-29).

### Requirement 4: Vote (Must)
**User Story:** As a Participant, I want to vote for one Ranked Movie, so that the group decision is fair.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

- 4.1 [X] WHILE the Room is in `voting` WHEN a Participant votes for a Ranked Movie and has no earlier Vote THE system SHALL record the Vote.
- 4.2 [X] WHILE the Room is in `voting` WHEN a Participant votes for a different Ranked Movie than their earlier Vote THE system SHALL replace the earlier Vote, so that the Participant has exactly one Vote at any time.
- 4.3 [W] IF a Participant votes again for the Ranked Movie they already voted for THEN THE system SHALL respond with status 409 and code `DUPLICATE_VOTE` and SHALL NOT change any Vote count.
- 4.4 [W] IF the Movie voted for is not a Ranked Movie of this Room THEN THE system SHALL respond with status 400 and code `INVALID_VOTE_TARGET`.
- 4.5 [W] WHILE a Room is in `collecting`, IF a Participant votes, THEN THE system SHALL reject the Vote with status 409 and code `VOTING_NOT_OPEN`.
- 4.6 [W] WHILE a Room is in `awaiting_host_choice`, IF a Participant votes, THEN THE system SHALL reject the Vote with status 409 and code `VOTING_CLOSED`.
- 4.7 [W] IF a user who is not a Participant votes THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT`.
- 4.8 [W] IF a Participant tries to cast or change another Participant's Vote THEN THE system SHALL respond with status 403 and code `FORBIDDEN`.
- 4.9 [W] IF two requests from the same Participant arrive at the same time THEN THE system SHALL keep exactly one Vote for that Participant, the one processed last.
- 4.10 [S] WHILE the Room is in `voting` THE system SHALL show each Participant the Vote count per Ranked Movie and who has voted, and SHALL update it within [5] seconds, measured as in 7.3.
- 4.11 [U] THE system SHALL treat a Guest's Vote exactly like a Registered User's Vote.
- 4.12 [E] WHEN a Participant's account is deleted while the Room is in `voting` THE system SHALL delete that Participant's Vote and recompute the Vote counts, without changing the Room state (`taste-profile-and-recommendations` 3.4).

### Requirement 5: Close voting and choose the Selected Movie (Must)
**User Story:** As the Host, I want to end voting, so that the Room ends with one movie.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

- 5.1 [E] WHEN the Host closes voting in a `voting` Room and exactly one Ranked Movie has the highest Vote count THE system SHALL set that Movie as the Selected Movie and change the Room state to `closed`.
- 5.2 [E] WHEN the Host closes voting and two or more Ranked Movies share the highest Vote count (including all Ranked Movies when no Votes were cast) THE system SHALL change the Room state to `awaiting_host_choice`, freeze the Vote counts, and show the Tied Ranked Movies to the Host.
- 5.3 [X] WHILE the Room is in `awaiting_host_choice` WHEN the Host selects one of the Tied Ranked Movies THE system SHALL set it as the Selected Movie and change the Room state to `closed`.
- 5.4 [W] IF a Participant who is not the Host closes voting or selects a Movie THEN THE system SHALL respond with status 403 and code `HOST_ONLY`.
- 5.5 [W] IF the Host selects a Movie that is not among the Tied Ranked Movies THEN THE system SHALL respond with status 400 and code `INVALID_SELECTION`.
- 5.6 [W] WHILE a Room is in `collecting` or `voting`, IF the Host selects a Movie, THEN THE system SHALL respond with status 409 and code `NO_TIE_TO_RESOLVE`.
- 5.7 [W] WHILE a Room is in `collecting` or `awaiting_host_choice`, IF the Host closes voting, THEN THE system SHALL respond with status 409 and code `VOTING_NOT_OPEN`.
- 5.8 [E] WHEN the Selected Movie is set THE system SHALL show it to every Participant within [5] seconds, measured as in 7.3.
- 5.9 [S] WHILE the Room is `closed` THE system SHALL reject every change to the Room, including joining, Session Preferences, Votes, starting or closing voting and the Selected Movie, with status 409 and code `ROOM_CLOSED` (BR-16). This code takes precedence over every other state code, including 1.5, 4.5, 4.6, 5.6, 5.7 and the state codes of `movie-night-rooms`. Re-entering the Room Code by an existing Participant is not a change and is answered by `movie-night-rooms` 2.4 and 2.11.
- 5.10 [U] THE system SHALL close voting and set the Selected Movie without calling the Movie Data Provider.

### Requirement 6: Movie Data Provider failures after voting started (Should)
**User Story:** As a Participant, I want to finish voting even if the movie service fails, so that the group is not blocked.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

- 6.1 [X] WHILE the Movie Data Provider is unavailable and the Room is in `voting` WHEN Participants vote or the Host closes voting THE system SHALL complete the request successfully with the same response as when the Movie Data Provider is available.
- 6.2 [W] IF the Movie Data Provider is unavailable when Ranked Movie details are shown and no stored details exist THEN THE system SHALL show the Movie ID and rank and a notice "Movie details are temporarily unavailable", and SHALL NOT fail the response.

### Requirement 7: Non-functional requirements (Should)
**User Story:** As a Participant, I want voting to be fast, fair and usable by everyone, so that the group reaches a decision quickly.

**Use case:** Vote on Group Recommendation

#### Acceptance Criteria

(all performance measurements use the reference environment in `testing-approach.md`; every criterion of this spec maps to at least one automated test, as required there, and 2.2 to 2.8, 2.10 and 2.11 are verified with property-based tests)

- 7.1 Performance. [U] THE system SHALL compute a Group Recommendation for a Room of [8] Participants and [100] Candidate Movies in under 1 second in at least 95 of 100 runs, excluding Movie Data Provider calls.
- 7.2 Performance. [U] THE system SHALL respond to 95% of Vote and close requests in under 300 ms, with [20] concurrent users sending requests for 60 seconds.
- 7.3 Timeliness. [U] THE system SHALL make a state change visible to every Participant within [5] seconds for at least 95 of 100 observed changes, with [20] concurrent polling clients.
- 7.4 Security. [U] THE system SHALL enforce Host-only actions and Participant-only access on the server (BR-19, BR-20). For every Host-only and Participant-only endpoint, an automated negative test SHALL show that an unauthorized request is rejected.
- 7.5 Accessibility. [U] THE system SHALL meet the accessibility thresholds in `frontend-conventions.md` (WCAG 2.1 level AA) on every screen of this spec.
- 7.6 Accessibility. [U] THE system SHALL mark the Participant's current Vote with a text label as well as color (WCAG 2.1 success criterion 1.4.1).

## Traceability to use cases
Use case names are those in `docs/diagrams/use-case.puml`. The full map, with columns for design, tasks and tests, is in `docs/TRACEABILITY.md`.

| Use case | Requirements |
| --- | --- |
| Vote on Group Recommendation | 1, 2, 3, 4, 5, 6, 7 |

## Traceability to business rules
| Rule | Requirements |
| --- | --- |
| BR-3 | 2.6 |
| BR-5 | 1, 2 |
| BR-6 | 1.3 |
| BR-7 | 2.2 to 2.5 |
| BR-8 | 4, 5 |
| BR-9 | 2.1, 2.9 |
| BR-14 | 4.1 to 4.3, 4.12 |
| BR-15 | 1.2, 5.1 to 5.7 |
| BR-16 | 5.9 |
| BR-18, BR-19 | 3.2, 3.5, 4.7 |
| BR-19 | 1.9, 7.4 |
| BR-20 | 1.2, 5.4, 7.4 |
| BR-21 | 2.12 |

## Open items for Design
Scoring formula and relative weight of Taste Profile vs Session Preference; how a Preferred Genre becomes Candidate Movies; where Ranked Movie details are stored within the Movie Data Provider's terms.
