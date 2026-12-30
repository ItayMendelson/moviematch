# Implementation Plan: Movie Night Rooms

## Overview

Task plan of this spec (D-54). Waves and cross-spec dependencies are in `docs/TASK-PLAN.md`. Criteria are cited as `N.M` of this spec's `requirements.md`; properties as P1–P14 of `design.md` "Correctness Properties". Tasks marked `*` are optional.

This spec builds on the shared foundation of `taste-profile-and-recommendations` tasks 1–4 (wave W0) and its sign-in (task 5.1). Kiro does not load other specs automatically, so the needed context is referenced here:
#[[file:.kiro/specs/movie-night-rooms/design.md]]
#[[file:.kiro/steering/security-privacy.md]]
#[[file:.kiro/steering/frontend-conventions.md]]

## Tasks

- [ ] 1. Create the Room tables and code generator
  - [ ] 1.1 Add the `rooms`, `participants`, `session_preferences` and `inspiration_movies` tables with their keys, cascades and the one-Host index (Alembic migration)
    - Wave W2. Depends on: `taste-profile-and-recommendations` 2.1
    - _Requirements: 1.3, 5.1_
  - [ ] 1.2 Implement `RoomCodeGenerator` (Crockford Base32, `secrets.choice`, retry on collision) and Matching of codes
    - Wave W2. Depends on: 1.1
    - _Requirements: 1.2, 1.7, 1.8, 2.12, 7.4_
  - [ ]* 1.3 Write property-based tests P1–P3 (format, uniqueness, Matching)
    - Wave W2. Depends on: 1.2
    - _Requirements: 1.2, 1.7, 1.8, 2.5, 2.12_

- [ ] 2. Implement `RoomGuard` and `ActivityTracker`
  - `RoomGuard` applies precedence steps 4–8 of `structure.md` for every Room endpoint; `ActivityTracker` updates `last_activity_at` and `version` on Activity only. Add the Guest token lookup to `core/auth`, completing the Actor resolution of `taste-profile-and-recommendations` 2.2
  - Wave W2. Depends on: 1.1, `taste-profile-and-recommendations` 2.2
  - _Requirements: 4.4–4.6, 4.8, 5.2, 5.3, 7.3_

- [ ] 3. Implement creating and joining Rooms
  - [ ] 3.1 Implement `RoomService.create_room` (Registered Users only, creator becomes Host)
    - Wave W2. Depends on: 1.2, 2, `taste-profile-and-recommendations` 5.1
    - _Requirements: 1.1, 1.3–1.6_
  - [ ] 3.2 Implement joining for Registered Users and Guests with `GuestIdentityService` (hashed Guest token, `mm_guest_<CODE>` cookie), idempotent re-join, capacity, name checks and the join rate limit
    - Wave W2. Depends on: 3.1, `taste-profile-and-recommendations` 2.3
    - _Requirements: 2.1–2.13, 7.5_
  - [ ] 3.3 Build the "Join a Room" screen with the Guest notice (mockup `docs/ui/join.png`) and the "Create a Room" action for Registered Users, which opens the new Room (a placeholder page until 5.2)
    - Wave W2. Depends on: 3.2, `taste-profile-and-recommendations` 4 and 5.3
    - _Requirements: 1.1, 2.2, 2.3, 2.8, 2.10_
  - [ ] 3.4 Write integration tests per criterion of Requirements 1 and 2, and tests P4–P6
    - Wave W2. Depends on: 3.1, 3.2
    - _Requirements: 1, 2_

- [ ] 4. Implement Session Preferences
  - [ ] 4.1 Implement `SessionPreferenceService`: one or two Inspiration Movies or one Preferred Genre, replacement while `collecting`, Movie verification on every submission (D-42), 503 keeps the earlier preference
    - Wave W2. Depends on: 3.2 (Host and Guest Participants), `taste-profile-and-recommendations` 3.2
    - _Requirements: 3.1–3.11, 3.14, 6.1, 6.3–6.5_
  - [ ] 4.2 Build the Session Preference screen: title search, genre list, switching clears the other option, the 2-Movie limit (mockup `docs/ui/preference.png`)
    - Wave W2. Depends on: 4.1
    - _Requirements: 3.12, 3.13, 3.15, 6.1_
  - [ ] 4.3 Write integration tests per criterion of Requirement 3, and property-based tests P7–P9
    - Wave W2. Depends on: 4.1
    - _Requirements: 3_

- [ ] 5. Implement the Room view and polling
  - [ ] 5.1 Implement `GET /api/rooms/{code}` with Participants, roles, statuses and Session Preferences, never Ratings, plus the `version` for 2-second polling (D-36)
    - Wave W2. Depends on: 3.2, 4.1
    - _Requirements: 4.1–4.3, 4.7, 6.2_
  - [ ] 5.2 Build the Room view with the letter board, status chips and "Copy Room Code" (mockup `docs/ui/room.png`); render display names as plain text
    - Wave W2. Depends on: 5.1
    - _Requirements: 4.1, 2.10, 7.6_
  - [ ] 5.3 Write integration tests per criterion of Requirement 4, and privacy tests P10 and P11
    - Wave W2. Depends on: 5.1
    - _Requirements: 4_

- [ ] 6. Implement Room expiry
  - Cleanup loop every [10] minutes plus the check on every Room request; expired codes answer like unknown ones; tests P12 and P13
  - Wave W2. Depends on: 2, `taste-profile-and-recommendations` 2.1
  - _Requirements: 5.1–5.4_

- [ ] 7. Implement `RoomMembershipService.handle_account_deleted`
  - The three cases of `design.md` "Expiry and account deletion": delete the Room of a Host while open, anonymize the Host of a `closed` Room, remove a non-Host Participant with their preference and Vote
  - Wave W3. Depends on: 1.1, `group-recommendations-and-voting` 1 (the `votes` table)
  - _Requirements: 5.5_

- [ ] 8. Verify the non-functional requirements
  - [ ] 8.1 End-to-end Journey 2 in Playwright: a User creates a Room, a Guest joins on a second browser, both submit preferences, the change shows within [5] s
    - Wave W4. Depends on: 3.3, 4.2, 5.2
    - _Requirements: 2, 3, 4.3, 7.2_
  - [ ] 8.2 Permission matrix test: every Host-only and Participant-only endpoint with every Actor type
    - Wave W4. Depends on: 5.3
    - _Requirements: 7.3_
  - [ ] 8.3 axe checks on the Room screens and a keyboard pass
    - Wave W4. Depends on: 8.1
    - _Requirements: 7.6_
  - [ ]* 8.4 Performance script for Room requests with [20] concurrent users, and the P14 polling check
    - Wave W4. Depends on: 5.1
    - _Requirements: 7.1, 7.2_

## Notes

The graph below covers only the tasks of this spec. It follows the waves (W0 to W4) and the `Depends on` lines above; a parent task is done when its subtasks are done. Dependencies on tasks of other specs are in `docs/TASK-PLAN.md` ("Dependencies between specs") and must be finished first.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "2"] },
    { "id": 2, "tasks": ["1.3", "3.1", "6"] },
    { "id": 3, "tasks": ["3.2"] },
    { "id": 4, "tasks": ["3.3", "3.4", "4.1"] },
    { "id": 5, "tasks": ["4.2", "4.3", "5.1"] },
    { "id": 6, "tasks": ["5.2", "5.3"] },
    { "id": 7, "tasks": ["7"] },
    { "id": 8, "tasks": ["8.1", "8.2", "8.4"] },
    { "id": 9, "tasks": ["8.3"] }
  ]
}
```
