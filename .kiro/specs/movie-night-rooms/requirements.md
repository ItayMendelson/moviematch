# Requirements Document

Feature: Movie Night Rooms

Spec folder: `movie-night-rooms`. Cite criteria as `movie-night-rooms N.M`.

## Introduction
A Registered User creates a Movie Night Room and becomes its Host. Registered Users and Guests join with a Room Code and each give a Session Preference: one or two Inspiration Movies, or a Preferred Genre. Ranking and voting are in `group-recommendations-and-voting`.

## Glossary
Shared terms (Room, Room Code, Host, Participant, Guest, Inspiration Movie, Preferred Genre, Session Preference) are defined in the glossary of `.kiro/steering/product.md`. Terms new to this spec:

| Term | Meaning |
| --- | --- |
| Room state | One of `collecting` (Participants join and give Session Preferences), `voting`, `awaiting_host_choice` or `closed`. A Room starts in `collecting`. The last three are owned by `group-recommendations-and-voting`. |
| Guest token | A random token issued to a Guest on joining, held in a cookie with `httpOnly` and `SameSite=Lax`. It is valid for that one Room until the Room expires or is deleted. |
| Activity | Joining, submitting or changing a Session Preference, voting, and Host actions. Read-only views are not activity. |
| Allowed genre list | The genres a Participant may pick as a Preferred Genre. They come from the Movie Data Provider through the adapter and are mapped to MovieMatch genre values. |
| Client | The requesting IP address, used for rate limiting. |
| Matching | A submitted Room Code matches a Room Code case-insensitively after leading and trailing spaces are removed. |

## Status labels and conventions
- Values in [brackets] are tunable numbers: the rule is decided, the number may still change in Design. Change one only through `docs/DECISIONS.md`. D-10 to D-17 there are Confirmed.
- Pattern tags and forms: `[U]` THE system SHALL; `[S]` WHILE <state> THE system SHALL; `[E]` WHEN <trigger> THE system SHALL; `[O]` WHERE <feature> THE system SHALL; `[X]` WHILE <state> WHEN <trigger> THE system SHALL; `[W]` IF <condition> THEN THE system SHALL (also WHILE <state>, IF <condition> THEN THE system SHALL).
- Error shape and status codes follow `structure.md`, and so does the order in which errors are checked (Error precedence, D-35).
- **State-code rule:** any change to a Room in state `closed` gets the response defined once in `group-recommendations-and-voting` 5.9. That rule wins over every other state code. Criteria here that name another state code cover only the states `voting` and `awaiting_host_choice`.
- Cross-feature rules live in steering and are referenced: provider timeouts and retries (`movie-data-api.md`), accessibility thresholds (`frontend-conventions.md`), test mapping and the performance reference environment (`testing-approach.md`). UI language is English only (`taste-profile-and-recommendations` 11.7).

## Boundaries and assumptions
- In scope: create, join, Session Preferences, Room view, expiry, Guest identity.
- Out of scope: leaving or removing Participants, transfer of the Host role, chat, Room history after expiry.
- Priority rule (MoSCoW): **Must** = needed to complete a core user journey in `product.md` (here journey 2: create, share the code, join, give a Session Preference), or to enforce a Confirmed privacy or access rule (BR-10, BR-18, BR-19). **Should** = required by steering or a business rule, or needed for robustness, but not on the journey path. **Could** = useful and dropped first.
- A (Confirmed, D-11): only a Registered User can create a Room, so only a Registered User can be Host (BR-20).
- A (Confirmed, D-11): a Participant gives Inspiration Movies or a Preferred Genre, never both.
- A: a Room whose Host stops acting stays in its current state until it expires after [24] hours without activity (5.1).
- A: the title, year and poster URL of an Inspiration Movie are stored with the Session Preference when it is submitted, within the Movie Data Provider's terms (checked in Design), so Room views do not need the provider.

---

## Requirements

### Requirement 1: Create a Room (Must)
**User Story:** As a Registered User, I want to create a Room, so that my group can plan a movie night.

**Use case:** Create Movie Night Room

#### Acceptance Criteria

- 1.1 [E] WHEN a signed-in Registered User creates a Room THE system SHALL create a Room in state `collecting`, make the user its only Host and a Participant, and return the Room Code.
- 1.2 [U] THE system SHALL generate every Room Code from a cryptographically secure random source.
- 1.3 [U] THE system SHALL give each Room exactly one Host (BR-20).
- 1.4 [W] IF a Guest tries to create a Room THEN THE system SHALL reject it with status 403 and code `GUEST_CANNOT_CREATE_ROOM` and SHALL NOT create a Room.
- 1.5 [W] IF a request to create a Room carries no valid Session or Guest token THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
- 1.6 [W] IF a request to create a Room includes a field that is not part of the request THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
- 1.7 [U] THE system SHALL give every Room Code exactly [6] characters (BR-12).
- 1.8 [U] THE system SHALL give every Room Code a value not used by any active Room (BR-12).

### Requirement 2: Join a Room (Must)
**User Story:** As a Registered User or Guest, I want to join with a Room Code, so that my input counts in the group's choice.

**Use case:** Join Room with Room Code

#### Acceptance Criteria

- 2.1 [E] WHEN a signed-in Registered User submits a matching Room Code for a Room in state `collecting` with fewer than [8] Participants THE system SHALL add the user as a Participant.
- 2.2 [E] WHEN a visitor with no account submits a matching Room Code and a display name of 1 to 40 characters for such a Room THE system SHALL add them as a Guest Participant and issue a Guest token.
- 2.3 [E] WHEN a Guest joins THE system SHALL tell the Guest that guest participation is temporary and that their data is deleted with the Room.
- 2.4 [E] WHEN a Registered User who is already a Participant submits the Room Code again THE system SHALL return the existing participation and SHALL NOT add a second Participant. This applies in every Room state and before the checks in 2.6 and 2.7.
- 2.5 [W] IF the Room Code is malformed, unknown or belongs to an expired Room THEN THE system SHALL respond with status 404 and code `ROOM_NOT_FOUND` with one identical response for all three cases, so that the response does not reveal whether a code ever existed.
- 2.6 [W] WHILE a Room has [8] Participants, IF another user tries to join, THEN THE system SHALL reject the request with status 409 and code `ROOM_FULL` and SHALL NOT add the user (BR-13).
- 2.7 [W] WHILE a Room is in state `voting` or `awaiting_host_choice`, IF a user who is not a Participant tries to join, THEN THE system SHALL reject the join with status 409 and code `ROOM_NOT_ACCEPTING_PARTICIPANTS`.
- 2.8 [W] IF a Guest's display name is empty or longer than 40 characters THEN THE system SHALL reject the join with status 400 and code `INVALID_INPUT`.
- 2.9 [W] IF a Client makes more than [10] failed join attempts within 1 minute THEN THE system SHALL respond to that Client's further join attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the minute has passed.
- 2.10 [U] THE system SHALL render display names as plain text, never as HTML.
- 2.11 [E] WHEN a Guest with a valid Guest token for the Room submits the Room Code again THE system SHALL return the existing participation and SHALL NOT add a second Participant. This applies in every Room state and before the checks in 2.6 and 2.7.
- 2.12 [U] THE system SHALL compare Room Codes by Matching.
- 2.13 [W] IF a Guest's display name equals, ignoring case, another Participant's display name in the Room THEN THE system SHALL reject the join with status 409 and code `NAME_TAKEN`.

### Requirement 3: Give a Session Preference (Must)
**User Story:** As a Participant, I want to say what I feel like watching now, so that the group result reflects it.

**Use case:** Submit Session Preference

#### Acceptance Criteria

- 3.1 [E] WHEN a Participant submits one or two distinct Inspiration Movies THE system SHALL accept the Session Preference (BR-6).
- 3.2 [W] IF a Participant submits three or more Inspiration Movies THEN THE system SHALL reject it with status 400 and code `INVALID_SESSION_PREFERENCE`.
- 3.3 [W] IF a Participant completes submission with neither an Inspiration Movie nor a Preferred Genre THEN THE system SHALL reject it with status 400 and code `INVALID_SESSION_PREFERENCE`.
- 3.4 [E] WHEN a Participant submits a Preferred Genre from the Allowed genre list and no Inspiration Movies THE system SHALL accept the Session Preference.
- 3.5 [W] IF a Participant submits Inspiration Movies together with a Preferred Genre THEN THE system SHALL reject it with status 400 and code `INVALID_SESSION_PREFERENCE` (D-11).
- 3.6 [W] IF the Preferred Genre is not on the Allowed genre list THEN THE system SHALL reject it with status 400 and code `INVALID_SESSION_PREFERENCE`.
- 3.7 [W] IF the same Movie is given twice as an Inspiration Movie THEN THE system SHALL reject it with status 400 and code `INVALID_SESSION_PREFERENCE`.
- 3.8 [W] IF an Inspiration Movie ID is unknown to the Movie Data Provider THEN THE system SHALL reject it with status 404 and code `MOVIE_NOT_FOUND`.
- 3.9 [X] WHILE a Room is in state `collecting` WHEN a Participant submits a new valid Session Preference THE system SHALL replace that Participant's earlier one.
- 3.10 [W] WHILE a Room is in state `voting` or `awaiting_host_choice`, IF a Participant submits or changes a Session Preference, THEN THE system SHALL reject it with status 409 and code `ROOM_NOT_COLLECTING`.
- 3.11 [W] IF a Participant tries to change another Participant's Session Preference THEN THE system SHALL respond with status 403 and code `FORBIDDEN`.
- 3.12 [E] WHEN a Participant searches for an Inspiration Movie by title THE system SHALL return matching Movies from the Movie Data Provider with title, year and poster.
- 3.13 [W] IF a Movie has no poster THEN THE system SHALL show a text placeholder with the title.
- 3.14 [U] THE system SHALL give a Guest the same Session Preference options as a Registered User (BR-6, BR-7).
- 3.15 [U] THE system SHALL NOT return in the title search a Movie marked as adult by the Movie Data Provider (BR-21).

### Requirement 4: Room view and privacy between Participants (Must)
**User Story:** As a Participant, I want to see who joined and what they chose, so that the group stays in sync.

**Use case:** Join Room with Room Code, Submit Session Preference

#### Acceptance Criteria

- 4.1 [S] WHILE a user is a Participant of a Room THE system SHALL show them the Room Code, the Host, each Participant's display name, whether each has submitted a Session Preference, and each submitted Session Preference (BR-18).
- 4.2 [U] THE system SHALL NOT show any Participant's Ratings or Taste Profile to another Participant (BR-18).
- 4.3 [E] WHEN a Participant joins or changes a Session Preference THE system SHALL make the change visible to all Participants within [5] seconds, measured as in 7.2.
- 4.4 [W] IF a user who is not a Participant of the Room asks to read or change it THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT` (BR-19).
- 4.5 [W] IF a request to read or change a Room carries neither a Session nor a Guest token THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
- 4.6 [W] IF a Guest token issued for one Room is used on another Room THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT`.
- 4.7 [W] IF a Guest tries to rate a Movie THEN THE system SHALL reject it as defined in `taste-profile-and-recommendations 6.6` (BR-10).
- 4.8 [W] IF a Guest token is used on an account feature other than rating (see 4.7) THEN THE system SHALL respond with status 403 and code `GUEST_NOT_ALLOWED`.

### Requirement 5: Room lifetime and deletion (Should)
**User Story:** As a Participant, I want the Room's data to disappear after the night, so that my information is not kept.

**Use case:** Create Movie Night Room, Join Room with Room Code

#### Acceptance Criteria

- 5.1 [E] WHEN a Room has had no Activity for [24] hours THE system SHALL delete the Room, its Participants, Guest data, Session Preferences and Votes, and SHALL stop accepting its Room Code (BR-16).
- 5.2 [U] THE system SHALL count Activity as defined in the glossary and SHALL NOT count read-only views.
- 5.3 [S] WHILE a Room is in state `closed` THE system SHALL allow reading and SHALL reject every change with the response defined in `group-recommendations-and-voting 5.9`.
- 5.4 [W] IF a Room Code of an expired Room is used THEN THE system SHALL respond as defined in 2.5.
- 5.5 [E] WHEN a Registered User's account is deleted THE system SHALL apply `taste-profile-and-recommendations 3.4`, `3.5` and `3.7` to every Room that user joined.

### Requirement 6: Movie Data Provider failures (Should)
**User Story:** As a Participant, I want the Room to keep working when movie data is unavailable, so that the group is not blocked by an outside service.

**Use case:** Submit Session Preference

#### Acceptance Criteria

- 6.1 [W] IF the Movie Data Provider is still failing after the limits in `movie-data-api.md` (integration rule 10), is rate limited (HTTP 429) or returns an unreadable response while a Participant searches Movies, or while the genre list has to be loaded from it, THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and SHALL NOT return an empty list as a result.
- 6.2 [X] WHILE the Movie Data Provider is unavailable WHEN a user creates, joins or views a Room THE system SHALL complete the request successfully with the same response as when the Movie Data Provider is available.
- 6.3 [X] WHILE the Movie Data Provider is unavailable WHEN a Participant submits a Preferred Genre THE system SHALL accept it if it is on the last successfully loaded Allowed genre list.
- 6.4 [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
- 6.5 [W] WHILE the Movie Data Provider is unavailable, IF a Participant submits Inspiration Movies, THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and keep the Participant's earlier Session Preference.

### Requirement 7: Non-functional requirements (Should)
**User Story:** As a Participant, I want Rooms to be fast, safe and usable by everyone, so that the group can decide without friction.

**Use case:** Create Movie Night Room, Join Room with Room Code, Submit Session Preference

#### Acceptance Criteria

(all performance measurements use the reference environment in `testing-approach.md`; every criterion of this spec maps to at least one automated test, as required there)

- 7.1 Performance. [U] THE system SHALL respond to 95% of Room requests in under 300 ms, with [20] concurrent users sending requests for 60 seconds across Rooms of [8] Participants.
- 7.2 Timeliness. [U] THE system SHALL make a Room change visible to every other Participant within [5] seconds for at least 95 of 100 observed changes, with [20] concurrent polling clients.
- 7.3 Security. [U] THE system SHALL enforce every Room permission on the server. For every Host-only and Participant-only endpoint, an automated negative test SHALL show that an unauthorized request is rejected.
- 7.4 Security. [U] THE system SHALL generate Room Codes with at least 30 bits of entropy ([6] characters from an alphabet of at least 32 symbols).
- 7.5 Privacy. [U] THE system SHALL collect from a Guest only a display name, and SHALL write no display name or Guest token to logs. An automated test SHALL find zero occurrences of the test Guest's name and token in log output.
- 7.6 Accessibility. [U] THE system SHALL meet the accessibility thresholds in `frontend-conventions.md` (WCAG 2.1 level AA) on every Room screen.

## Traceability to use cases
Use case names are those in `docs/diagrams/use-case.puml`. The full map, with columns for design, tasks and tests, is in `docs/TRACEABILITY.md`.

| Use case | Requirements |
| --- | --- |
| Create Movie Night Room | 1, 5, 7 |
| Join Room with Room Code | 2, 4, 5, 7 |
| Submit Session Preference | 3, 4, 6, 7 |

## Traceability to business rules
| Rule | Requirements |
| --- | --- |
| BR-1, BR-10 | 2.2, 3.14, 4.7, 4.8 |
| BR-6 | 3.1 to 3.10 |
| BR-7 | 3.14 (ranking in `group-recommendations-and-voting`) |
| BR-12 | 1.2, 1.7, 1.8, 7.4 |
| BR-13 | 2.6 |
| BR-16 | 5.1, 5.3, 5.5 |
| BR-18 | 4.1, 4.2 |
| BR-19 | 4.4, 4.6, 7.3 |
| BR-20 | 1.3, 1.4, 7.3 |
| BR-21 | 3.15 |

## Open items for Design
Genre list endpoint; Room Code alphabet; Guest token format and cookie handling across the two containers; polling interval; how Movie details are stored with a Session Preference.
