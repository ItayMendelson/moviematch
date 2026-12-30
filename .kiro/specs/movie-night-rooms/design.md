# Design: Movie Night Rooms

Spec folder: `movie-night-rooms`. Baseline: `requirements.md` on `main` at commit `b91de7d`, with the accepted changes RC-1 to RC-10 (`docs/REQUIREMENT-CHANGE-PROPOSALS.md`). Criteria are cited as `movie-night-rooms N.M`, or `N.M` inside this file.

Status labels follow `product.md` (Confirmed, Proposed, Open). Decision IDs (D-n) refer to `docs/DECISIONS.md`. Values in [brackets] are tunable.

**Shared foundation:** defined once in steering (D-31): modules and error precedence in `structure.md`, the Movie Data Provider adapter (including the adult-content default, D-40) and `MovieCatalog` caching in `movie-data-api.md`, and Sessions, Guest tokens and Actor resolution in `security-privacy.md`. The runtime view is in `tech.md` and the UML Deployment diagram. They are not repeated here.

UML diagrams are PlantUML sources in `docs/diagrams/` (D-46). UI screens follow `.kiro/steering/frontend-conventions.md` (D-52).

---

## Overview

A Registered User creates a Room and becomes its only Host (BR-20). Registered Users and Guests join with a Room Code. Each Participant gives a Session Preference: one or two Inspiration Movies, or a Preferred Genre, never both (BR-6, D-11). Participants see each other's progress and Session Preferences, never each other's Ratings (BR-18). A Room's data is deleted after [24] hours without Activity (BR-16).

This spec owns the Room state `collecting` and the join, Session Preference and Room view endpoints. The states `voting`, `awaiting_host_choice` and `closed` belong to `group-recommendations-and-voting`.

Design goals:
- **Server-enforced permissions** through one shared guard (7.3).
- **Hard-to-guess, easy-to-read Room Codes** (7.4).
- **Rooms keep working during a provider outage** except for actions that need new movie data (6.2, 6.5).
- **Simple synchronization** by short polling (D-36).

## Architecture

The runtime view and layering are in `tech.md`, `structure.md` and the UML Deployment diagram (`docs/diagrams/deployment.puml`). This spec adds the components in "Components and Interfaces". Their dependencies:
- **Routers** call `RoomGuard` for every Room request, then `RoomService` or `SessionPreferenceService`.
- **`RoomService`** uses `RoomCodeGenerator`, `GuestIdentityService` and `ActivityTracker`.
- **`SessionPreferenceService`** uses the shared `MovieCatalog` and `ActivityTracker`.
- **`RoomMembershipService`** is called only by `AccountService` (taste spec).
- **The shared cleanup loop** calls `RoomService` to delete expired Rooms.

Only `SessionPreferenceService` (Movie verification), and the shared search and genre endpoints, reach the Movie Data Provider (6.2).

**UI.** The Room screens use the visual identity in `frontend-conventions.md` (D-52):
- **Room Code display:** the letter board, six tiles in Big Shoulders, with the code also as text and a "Copy Room Code" button. Joining is by Room Code only; there is no share link.
- **Participant list:** status shown as text labels ("Preference submitted").
- **Inspiration Movie search:** results in a poster grid with placeholders when a poster is missing (3.13). The search goes through `MovieCatalog`, and the adapter drops Movies marked as adult (3.15, D-40).
- **One CTA per screen:** "Join Room", "Start voting" (Host) or "Submit Session Preference".
- **Mockups:** [Join a Room](../../../docs/ui/join.png), [Room view](../../../docs/ui/room.png), [Session Preference](../../../docs/ui/preference.png); navigation in `frontend-conventions.md`, Screens and navigation.
- **Room lifecycle:** the UML state machine below shows the Room states that the Room, voting and expiry rules move between.

![Room states](../../../docs/diagrams/room-states.png)

Source: `docs/diagrams/room-states.puml`.

## Components and Interfaces

| Component | Responsibility | Criteria |
| --- | --- | --- |
| `RoomCodeGenerator` | 6-character codes from a cryptographically secure source over a 32-symbol alphabet; retries on collision | 1.2, 1.7, 1.8, 7.4 |
| `RoomService` | Create, join (Registered User or Guest), Room view, expiry check, Matching of codes | 1, 2, 4, 5 |
| `GuestIdentityService` | Issues Guest tokens (stores only their hash) and sets the cookie `mm_guest_<CODE>` | 2.2, 2.11, 4.6, 4.8 |
| `SessionPreferenceService` | Validates and replaces a Participant's Session Preference; verifies Inspiration Movies with the provider | 3, 6.3, 6.5 |
| `RoomGuard` | Applies precedence steps 4–8 (`structure.md`, Error precedence) for every Room endpoint, in this spec and in `group-recommendations-and-voting` | 4.4–4.6, 5.3, 7.3 |
| `ActivityTracker` | On every Activity, updates `rooms.last_activity_at` and increments `rooms.version`. Read-only views do neither. | 4.3, 5.1, 5.2 |
| `RoomMembershipService` | `handle_account_deleted(user_id)`, called by `AccountService` | 5.5 (with `taste-profile-and-recommendations` 3.4, 3.5, 3.7) |

### 3.1 Room Codes (D-41)

- **Alphabet:** Crockford Base32 symbols `0123456789ABCDEFGHJKMNPQRSTVWXYZ` (32 symbols, no I, L, O or U).
- **Generation:** 6 characters, each chosen with Python's `secrets.choice`. That gives 32⁶ = 2³⁰ codes, which is exactly 30 bits (7.4).
- **Uniqueness:** a unique index on `rooms.code`. On a collision, the generator draws again, up to [5] times (1.8). Expired Rooms are deleted, so their codes become free again.
- **Matching:** remove leading and trailing spaces, then convert to uppercase (2.12). A result that is not exactly 6 symbols from the alphabet is **malformed**. Malformed, unknown and expired codes all get the same 404 body (2.5).

### 3.2 API (all under `/api`)

| Method and path | Purpose | Actor | Criteria |
| --- | --- | --- | --- |
| `POST /api/rooms` | Create a Room; returns `code` and the Host's `participant_id` | Registered User | 1 |
| `POST /api/rooms/{code}/participants` with `{"display_name": "Gal"}` (Guests only) | Join, or return the existing participation | Registered User or visitor | 2 |
| `GET /api/rooms/{code}` | Room view, also used for polling | Participant | 4.1, 4.3 |
| `PUT /api/rooms/{code}/participants/{participant_id}/session-preference` | Submit or replace the Session Preference | that Participant | 3 |
| `GET /api/movies/search?q=` | Title search for Inspiration Movies (shared endpoint) | signed-in Actor | 3.12, 3.13, 6.1 |
| `GET /api/genres` | Allowed genre list (shared endpoint) | signed-in Actor | 3.4, 3.6, 6.1 |

**Session Preference body.** One of:
- `{"inspiration_movie_ids": [603, 27205]}`
- `{"preferred_genre_id": 35}`

The schema accepts a list of any length and both keys together, so that the service can answer with `INVALID_SESSION_PREFERENCE` as 3.2, 3.3 and 3.5 require, instead of the generic `INVALID_INPUT`.

**Room view response (polling).**

```json
{
  "code": "7KQ2MX", "state": "collecting", "version": 14,
  "host_participant_id": 1, "you": 3,
  "participants": [
    {"id": 1, "display_name": "Dana", "is_host": true, "has_preference": true,
     "preference": {"preferred_genre": {"id": 35, "name": "Comedy"}}},
    {"id": 3, "display_name": "Gal", "is_host": false, "has_preference": false, "preference": null}
  ],
  "voting": null
}
```

`voting` is defined in `group-recommendations-and-voting/design.md` (Group Recommendation, Vote counts, Selected Movie, tied Ranked Movies). The response never includes Ratings, Taste Profiles or Taste Profile status (4.2, BR-18). Inspiration Movies are returned with title, year and poster URL from `movies`, with a placeholder flag when there is no poster (3.13).

**Polling (D-36).** The client calls `GET /api/rooms/{code}` every [2] seconds while the Room screen is open. It re-renders when `version` changes. A change is therefore visible within about [2] seconds plus request time, which is under the [5] seconds in 4.3 and 7.2.

### 3.3 Join flow

The checks run in this order, which follows the shared precedence table:

1. Rate limit: more than [10] failed join attempts from one Client within 1 minute gives 429 `TOO_MANY_ATTEMPTS` (2.9). A failed attempt is any join request answered with status 400 or higher.
2. Request shape. A visitor without a Session must give a `display_name` of 1 to 40 characters, otherwise 400 `INVALID_INPUT` (2.8). A Registered User's account display name is used and any given name is ignored.
3. Matching and existence: otherwise 404 `ROOM_NOT_FOUND` (2.5).
4. **Existing participation**: a Registered User already in the Room (2.4), or a valid Guest token for this Room (2.11), gets the existing participation in every state, including `closed`.
5. `closed`: 409 `ROOM_CLOSED` (5.3, `group-recommendations-and-voting` 5.9).
6. `voting` or `awaiting_host_choice`: 409 `ROOM_NOT_ACCEPTING_PARTICIPANTS` (2.7).
7. [8] Participants already: 409 `ROOM_FULL` (2.6). This is checked inside a `BEGIN IMMEDIATE` transaction, so concurrent joins cannot exceed the limit.
8. A Guest name that equals another Participant's display name, ignoring case: 409 `NAME_TAKEN` (2.13).
9. Add the Participant. A Guest receives a new token, and the response includes the notice that guest participation is temporary and that the data is deleted with the Room (2.3).

Steps 6 and 7 are both state codes. When both apply, the design returns `ROOM_NOT_ACCEPTING_PARTICIPANTS` (D-35).

**Display names as plain text (2.10).** Display names are stored as given and rendered only as text: React escapes text by default, and the frontend never uses `dangerouslySetInnerHTML` for user content. A component test renders a Guest name that contains `<script>` and asserts that it appears as text.

### 3.4 Session Preference flow

1. Actor and Room checks: 401, then 404, then 403 `NOT_A_PARTICIPANT`.
2. `closed`: 409 `ROOM_CLOSED`.
3. `participant_id` is not the caller: 403 `FORBIDDEN` (3.11).
4. `voting` or `awaiting_host_choice`: 409 `ROOM_NOT_COLLECTING` (3.10).
5. Value rules, each failing with 400 `INVALID_SESSION_PREFERENCE`:
   - three or more Movies (3.2);
   - neither Movies nor a genre (3.3);
   - both Movies and a genre (3.5);
   - the same Movie twice (3.7);
   - a genre not on the Allowed genre list (3.6). The list is the stored `genres` table, so the last successfully loaded list is used during an outage (6.3). If no list has ever been loaded, the answer is 503 `PROVIDER_UNAVAILABLE`.
6. Inspiration Movies are **verified with a provider call on every submission** (D-42), through `MovieCatalog.get_movie` with the cache bypassed. The adapter's timeout and retry limits (`movie-data-api.md` rule 10) apply to this call as to every provider call (6.4):
   - an unknown ID gives 404 `MOVIE_NOT_FOUND` (3.8);
   - a provider failure gives 503 `PROVIDER_UNAVAILABLE`, and the earlier Session Preference stays unchanged (6.5).
7. In one transaction: replace the earlier Session Preference (3.9), upsert the Movies into `movies` so Room views need no provider (6.2), and record the Activity.

The rules are the same for Guests and Registered Users (3.14).

## Data Models

These tables are preliminary for implementation. The domain class diagram stays conceptual.

| Table | Columns | Keys and rules |
| --- | --- | --- |
| `rooms` | `id`, `code` (6, uppercase), `state` (`collecting`, `voting`, `awaiting_host_choice`, `closed`), `version` int, `created_at`, `last_activity_at`, plus the voting columns in the group design | PK `id`; unique `code` |
| `participants` | `id`, `room_id`, `user_id` null, `display_name` (1–40), `guest_token_hash` null, `is_host` bool, `joined_at` | FK `room_id` ON DELETE CASCADE; unique (`room_id`, `user_id`) where `user_id` is not null; unique `guest_token_hash`; unique (`room_id`) where `is_host`, which gives at most one Host (1.3) |
| `session_preferences` | `participant_id`, `preferred_genre_id` null, `submitted_at` | PK `participant_id`; FK ON DELETE CASCADE |
| `inspiration_movies` | `participant_id`, `position` (1 or 2), `movie_id` | PK (`participant_id`, `position`); unique (`participant_id`, `movie_id`) (3.7); FK ON DELETE CASCADE |

- **Exactly one Host.** "At most one" comes from the unique index. "At least one" comes from creating the Room and its Host Participant in one transaction. The Host is never removed while the Room exists; deleting the Host's account deletes the Room or anonymizes the Host ("Expiry and account deletion").
- **Guest data** is the `participants` row with `user_id` null, plus its Session Preference and Vote. It is deleted with the Room (5.1, BR-16). The Guest token is stored only as a SHA-256 hash.
- **Personal data:** a Guest's display name only (7.5). The Client IP used for 2.9 exists only in memory.

## Expiry and account deletion

**Expiry (5.1–5.4).**
- The shared cleanup loop runs every [10] minutes and deletes every Room whose `last_activity_at` is [24] hours old or older. Cascades remove Participants, Guest data, Session Preferences, Group Recommendations and Votes.
- Every Room request also checks the same condition first. An expired Room is deleted and answered as unknown (404 `ROOM_NOT_FOUND`, 2.5, 5.4). Deletion is therefore never visible late to users.
- Activity follows the glossary (5.2): joining, submitting or changing a Session Preference, voting, and Host actions. Reading the Room view is not Activity.

**Account deletion (5.5).** `RoomMembershipService.handle_account_deleted(user_id)` runs inside `AccountService`'s transaction:

| The user is… | Room state | Effect | Criteria |
| --- | --- | --- | --- |
| Host | `collecting`, `voting`, `awaiting_host_choice` | Delete the Room and everything in it | `taste-profile-and-recommendations` 3.5, 3.6 |
| Host | `closed` | Keep the Room until it expires. Set `user_id` to null and `display_name` to "Deleted user". | `taste-profile-and-recommendations` 3.7 |
| Not the Host | any | Delete the Participant, their Session Preference and Vote. The Room state, tied Ranked Movies and Selected Movie are not changed. | `taste-profile-and-recommendations` 3.4; `group-recommendations-and-voting` 4.12 |

Removing a Participant from a `collecting` Room can make "everyone has a valid Session Preference" true. That is the intended effect.

## Correctness Properties

### Property 1: Code format (PBT)

For any generated code: 6 characters, each from the 32-symbol alphabet.

**Validates: Requirements 1.2, 1.7, 7.4**

### Property 2: Code uniqueness

For any sequence of creations, including forced collisions in the test, no two active Rooms share a code.

**Validates: Requirements 1.8**

### Property 3: Matching (PBT)

For any existing code and any change of letter case and surrounding spaces, the lookup finds the same Room. For any malformed, unknown or expired code, the response body and status are identical.

**Validates: Requirements 2.5, 2.12, 5.4**

### Property 4: One Host (PBT over operation sequences)

For any sequence of create, join, account-deletion and state operations, every existing Room has exactly one Participant with `is_host`.

**Validates: Requirements 1.3** (also BR-20)

### Property 5: Idempotent re-join (PBT)

For any sequence of repeated joins by the same Registered User or Guest token, in any Room state, the Room has one Participant for that person.

**Validates: Requirements 2.4, 2.11**

### Property 6: Capacity

For any number of concurrent joins, a Room never has more than [8] Participants.

**Validates: Requirements 2.6** (also BR-13)

### Property 7: Session Preference validity (PBT)

For any submission, it is accepted exactly when it is either one or two distinct Movies known to the provider with no genre, or one genre on the Allowed list with no Movies.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7**

### Property 8: Replacement (PBT)

For any sequence of valid submissions while `collecting`, the stored Session Preference equals the last one.

**Validates: Requirements 3.9**

### Property 9: Guest parity (PBT)

For any submission, a Guest and a Registered User get the same outcome.

**Validates: Requirements 3.14**

### Property 10: No taste data in Room views

For any Room, the Room view schema has no field for Ratings, Taste Profiles or their status.

**Validates: Requirements 4.2** (also BR-18)

### Property 11: Token isolation

For any two Rooms A and B, a Guest token for A gives 403 `NOT_A_PARTICIPANT` on B, and 403 `GUEST_NOT_ALLOWED` on account endpoints.

**Validates: Requirements 4.6, 4.8**

### Property 12: Closed wins

For any change request on a `closed` Room, whatever else is wrong with it, the answer is 409 `ROOM_CLOSED`.

**Validates: Requirements 5.3** (also `group-recommendations-and-voting` 5.9)

### Property 13: Expiry completeness

For any Room with no Activity for [24] hours, after the next cleanup run or the next request, no row of the Room remains. Read-only views never postpone expiry.

**Validates: Requirements 5.1, 5.2**

### Property 14: No Guest names or tokens in logs

For any test run, log output contains no test Guest name or token.

**Validates: Requirements 7.5**

## Error Handling

| Situation | Response | Criteria |
| --- | --- | --- |
| Guest creates a Room | 403 `GUEST_CANNOT_CREATE_ROOM`; nothing created | 1.4 |
| No Session and no Guest token | 401 `NOT_SIGNED_IN` | 1.5, 4.5 |
| Unknown field | 400 `INVALID_INPUT` | 1.6 |
| Malformed, unknown or expired code | 404 `ROOM_NOT_FOUND`, identical body | 2.5, 5.4 |
| Room full | 409 `ROOM_FULL` | 2.6 |
| Joining during `voting` or `awaiting_host_choice` | 409 `ROOM_NOT_ACCEPTING_PARTICIPANTS` | 2.7 |
| Guest display name empty or longer than 40 characters | 400 `INVALID_INPUT` | 2.8 |
| Too many failed joins from one Client | 429 `TOO_MANY_ATTEMPTS` | 2.9 |
| Guest name already taken in the Room | 409 `NAME_TAKEN` | 2.13 |
| Invalid Session Preference | 400 `INVALID_SESSION_PREFERENCE` | 3.2, 3.3, 3.5, 3.6, 3.7 |
| Unknown Inspiration Movie | 404 `MOVIE_NOT_FOUND` | 3.8 |
| Preference change outside `collecting` (not closed) | 409 `ROOM_NOT_COLLECTING` | 3.10 |
| Another Participant's preference | 403 `FORBIDDEN` | 3.11 |
| Not a Participant, or a Guest token for another Room | 403 `NOT_A_PARTICIPANT` | 4.4, 4.6 |
| Guest on an account feature | 403 `GUEST_NOT_ALLOWED`; rating gives `GUEST_CANNOT_RATE` | 4.7, 4.8 |
| Any change to a `closed` Room | 409 `ROOM_CLOSED` | 5.3 |
| Search or genre-list loading fails at the provider | 503 `PROVIDER_UNAVAILABLE`, never an empty list | 6.1 |
| Create, join or view during an outage | Not affected; no provider call on these paths | 6.2 |
| Inspiration Movies during an outage | 503 `PROVIDER_UNAVAILABLE`; earlier Session Preference kept | 6.5 |

**Genre list caching (6.1, 6.3).** `GET /api/genres` serves the stored list while it is fresh ([24] hours) without calling the provider. When it is stale or missing, the endpoint calls the provider, and a failure gives 503 (6.1). Submissions still accept genres from the last loaded list (6.3).

## Testing Strategy

| Level | Scope | Notes |
| --- | --- | --- |
| Unit (pytest + Hypothesis) | `RoomCodeGenerator`, Matching, Session Preference validation | Properties 1, 3, 7, 9 |
| Integration (FastAPI test client, temporary SQLite, `FakeProvider`) | Every criterion of Requirements 1–6, one named test each | Properties 2, 4–6, 8, 10–13. Concurrency tests for 2.6 use parallel requests against one database file. |
| State-sequence tests (Hypothesis stateful testing) | Random sequences of create, join, submit, delete account, expire | Properties 4, 5, 13 |
| Frontend component (Vitest) | Join form, Guest notice, Session Preference picker (choosing one option clears the other, 2-Movie limit shown), Room view states | 2.3, 2.10, 3.13, `frontend-conventions.md` |
| End-to-end (Playwright, `FakeProvider`) | Journey 2: create Room, share code, Guest joins in a second browser context, both submit preferences, both see each other within [5] s | 1–4 |
| Timeliness and performance | `httpx` script: [20] polling clients for 60 s, 100 observed changes, Rooms of [8] Participants, in the reference environment (D-17) | 7.1, 7.2 |
| Security | One negative test per Host-only and Participant-only endpoint | 7.3 |
| Accessibility | axe checks on every Room screen, plus a manual keyboard pass | 7.6 |
| Logs | Log capture, with assertions on the Guest name and token | 7.5 |

## Sequence diagrams and data flows

Each diagram is shown as its PNG export, followed by its editable PlantUML source.

### 9.1 Create a Room and a Guest joins
![Sequence diagram: create a Room and a Guest joins](../../../docs/diagrams/seq-join-room.png)

Source: `docs/diagrams/seq-join-room.puml`.

#[[file:docs/diagrams/seq-join-room.puml]]

### 9.2 Submit Inspiration Movies
![Sequence diagram: submit Inspiration Movies](../../../docs/diagrams/seq-submit-inspiration.png)

Source: `docs/diagrams/seq-submit-inspiration.puml`.

#[[file:docs/diagrams/seq-submit-inspiration.puml]]

## Architectural trade-offs

| Decision | Chosen | Alternative | Why |
| --- | --- | --- | --- |
| Synchronization | Short polling every [2] s with a `version` number (D-36) | WebSockets or server-sent events | Meets the 5 s targets with ordinary HTTP. About 10 requests per second for 20 clients. No connection state to manage. |
| Guest identity | One random token per Room in cookie `mm_guest_<CODE>`, `Path=/api` (D-33) | One shared Guest cookie | A browser can be a Guest in several Rooms without tokens replacing each other. `Path=/api` lets account endpoints answer 403 instead of 401. |
| Code alphabet | Crockford Base32 symbols, no mapping of look-alike letters (D-41) | Digits only | 30 bits with 6 characters. Easy to read aloud. Mapping O to 0 is left out to keep Matching exactly as defined. |
| Inspiration Movie check | A provider call on every submission (D-42) | Accept cached Movies | 3.8 asks whether the provider knows the ID, and 6.5 expects 503 during an outage. At most two calls per submission. |
| Expiry | In-process loop plus a check on access (D-36) | cron or a scheduler container | No extra infrastructure, and an expired Room is never served. |
| Data on expiry | Hard delete | Anonymize | BR-16 and 5.1 require deletion. |

## Requirements traceability

| Requirement | Design elements | Properties | Main test levels |
| --- | --- | --- | --- |
| 1. Create a Room | `RoomService`, `RoomCodeGenerator` §3.1, `rooms`, `participants` | 1, 2, 4 | unit, integration |
| 2. Join a Room | Join flow §3.3 (including plain-text names, 2.10), `GuestIdentityService`, `core/rate_limit` | 3, 5, 6 | unit, integration, end-to-end |
| 3. Give a Session Preference | `SessionPreferenceService` §3.4, `session_preferences`, `inspiration_movies` | 7, 8, 9 | unit (PBT), integration |
| 4. Room view and privacy | Room view §3.2, `RoomGuard`, polling | 10, 11 | integration, end-to-end |
| 5. Room lifetime and deletion | "Expiry and account deletion", cleanup loop, `RoomMembershipService` | 4, 12, 13 | integration, state-sequence |
| 6. Provider failures | §3.4 step 6, "Error Handling", `MovieCatalog`, adapter rule 10 (6.4) | — | integration, adapter |
| 7. Non-functional | §3.2 polling, "Testing Strategy" | 1, 14 | performance, security, accessibility |

## Risks

Likelihood and impact are the team's estimates (Low, Medium, High). Each risk names how the design reduces it and how the team will notice it.

| Risk | Likelihood | Impact | Mitigation in this design | Early signal |
| --- | --- | --- | --- | --- |
| Polling load is too high for one backend worker (D-36, D-38) | Low | Medium | Room views read only the database and never call the provider; about 10 requests per second for [20] clients. Server-sent events are the recorded alternative ("Architectural trade-offs"). | Performance script for 7.1 and 7.2 in the reference environment |
| Concurrent joins or submissions conflict on SQLite's single writer | Low | Medium | WAL mode, short `BEGIN IMMEDIATE` transactions, no provider call inside a write transaction (Inspiration Movies are verified before the transaction in §3.4 step 7) | Concurrency test for 2.6 |
| Someone guesses a Room Code and joins a stranger's Room | Low | Medium | 30-bit codes from a secure source (§3.1), the join rate limit (2.9), identical 404 for malformed, unknown and expired codes | Rate-limit hits in the logs |
| Script injection through a Guest display name, or a stolen Guest token | Low | High | Names rendered only as text (2.10, §3.3); Guest tokens random, hashed, `httpOnly` and valid for one Room ("Data Models") | Component test with an HTML name; Property 11 (token isolation) |
| Rate-limit counters are lost on restart (D-38) | Medium | Low | Accepted for a course project with one worker | — |
| The cleanup loop does not run while the container is stopped | Low | Low | Every Room request checks expiry first, so an expired Room is never served ("Expiry and account deletion") | Property 13 (expiry completeness) |
