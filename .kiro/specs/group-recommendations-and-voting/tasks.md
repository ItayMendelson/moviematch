# Implementation Plan: Group Recommendations and Voting

## Overview

Task plan of this spec (D-54). Waves and cross-spec dependencies are in `docs/TASK-PLAN.md`. Criteria are cited as `N.M` of this spec's `requirements.md`; properties as P1–P15 of `design.md` "Correctness Properties". Tasks marked `*` are optional.

This spec builds on `movie-night-rooms` (Rooms, `RoomGuard`, Session Preferences) and on `TasteProfileService` from `taste-profile-and-recommendations`. Kiro does not load other specs automatically, so the needed context is referenced here:
#[[file:.kiro/specs/movie-night-rooms/design.md]]
#[[file:.kiro/specs/taste-profile-and-recommendations/design.md]]
#[[file:.kiro/steering/frontend-conventions.md]]

## Tasks

- [ ] 1. Add the voting data model
  - `group_recommendations`, `ranked_movies`, `votes` and the voting columns of `rooms` (`selected_movie_id`, `tied_movie_ids`, `frozen_vote_counts`) from `design.md` "Data Models", with cascades from `rooms` and `participants`
  - Wave W3. Depends on: `movie-night-rooms` 1.1
  - _Requirements: 4.1, 5.1–5.3_

- [x] 2. Implement the pure group ranking
  - [x] 2.1 Implement `ranking.group`: `session_score`, `participant_score`, `group_score`, `rank_group` with the D-21 to D-24 formulas and the Movie-ID tie order
    - Wave W1. Depends on: none (pure functions; can start in parallel with W0)
    - _Requirements: 2.2–2.11_
  - [x] 2.2 Add the verified examples of `design.md` "Worked examples" as fixed unit tests
    - Wave W1. Depends on: 2.1
    - _Requirements: 2.2–2.5_
  - [ ]* 2.3 Write property-based tests P1–P9 and the static purity check P10
    - Wave W1. Depends on: 2.1
    - _Requirements: 2.2–2.11_

- [ ] 3. Implement `CandidatePoolBuilder`
  - Per-Participant queues, round-robin in Participant-ID order, capped at [100], the Room's Inspiration Movies excluded (D-25, D-26); lists through `MovieCatalog`; property test P11
  - Wave W3. Depends on: `taste-profile-and-recommendations` 3.2, `movie-night-rooms` 4.1
  - _Requirements: 1.6, 1.7, 2.2, 2.12, 2.13, 7.1_

- [ ] 4. Implement starting voting
  - [ ] 4.1 Implement `GroupRecommendationService.start_voting` with the two-phase start of `design.md` §3.4 (warm the cache, then rank under `BEGIN IMMEDIATE`; no provider call while the lock is held), storing the Ranked Movies and moving the Room to `voting` (sequence `seq-start-voting.puml`)
    - Wave W3. Depends on: 1, 2.1, 3, `taste-profile-and-recommendations` 8.1
    - _Requirements: 1.1–1.10, 2.1_
  - [ ] 4.2 Add the `voting` section to the Room view: rank, Match score, title, year, poster, Vote counts, who voted, the caller's Vote
    - Wave W3. Depends on: 4.1, `movie-night-rooms` 5.1
    - _Requirements: 3.1–3.6, 4.10, 6.2_
  - [ ] 4.3 Write integration tests per criterion of Requirement 1, including the 503 path that leaves the Room in `collecting`
    - Wave W3. Depends on: 4.1
    - _Requirements: 1_

- [ ] 5. Implement voting, closing and the tie choice
  - [ ] 5.1 Implement `VotingService.vote` (one changeable Vote, `DUPLICATE_VOTE`, last request wins) and its endpoint
    - Wave W3. Depends on: 4.1 (a Vote needs a stored Group Recommendation), `movie-night-rooms` 2
    - _Requirements: 4.1–4.9, 4.11, 4.12_
  - [ ] 5.2 Implement `close` and `select` (unique winner closes; a tie moves to `awaiting_host_choice` with frozen counts; the Host chooses), with no provider call (sequence `seq-close-tie.puml`)
    - Wave W3. Depends on: 5.1
    - _Requirements: 5.1–5.10, 6.1_
  - [ ] 5.3 Write integration tests per criterion of Requirements 4 and 5, the stateful test P12 and tests P13–P15
    - Wave W3. Depends on: 5.1, 5.2
    - _Requirements: 4, 5, 6.1_

- [ ] 6. Build the voting screens
  - The Host's "Start voting" button in the Room view, with the messages for missing preferences and too few Participants; Group Recommendation and Vote, Tie choice (Host) and waiting message (others), Selected Movie ticket, following the Room state by polling (mockups `docs/ui/vote.png`, `tie-choice.png`, `selected.png`); "Your Vote" as text and `aria-pressed`
  - Wave W3. Depends on: 4.2, 5.2, `movie-night-rooms` 5.2
  - _Requirements: 1.1, 1.3, 1.4, 1.8, 3.1, 3.3, 3.4, 3.6, 4.10, 5.8, 7.5, 7.6_

- [ ] 7. Verify the non-functional requirements
  - [ ] 7.1 End-to-end Journey 3 in Playwright: two browsers vote, the Host closes, a tie is resolved, every Participant sees the Selected Movie within [5] s
    - Wave W4. Depends on: 6, `movie-night-rooms` 8.1
    - _Requirements: 1.8, 4, 5, 7.3_
  - [ ] 7.2 Server-side permission tests for every Host-only action
    - Wave W4. Depends on: 5.3
    - _Requirements: 7.4_
  - [ ] 7.3 axe checks on the voting screens and a keyboard pass
    - Wave W4. Depends on: 6
    - _Requirements: 7.5, 7.6_
  - [ ]* 7.4 Performance: ranking for [8] Participants and [100] candidates, and Vote and close requests under load
    - Wave W4. Depends on: 4.1, 5.2
    - _Requirements: 7.1, 7.2_

## Notes

The graph below covers only the tasks of this spec. It follows the waves (W0 to W4) and the `Depends on` lines above; a parent task is done when its subtasks are done. Dependencies on tasks of other specs are in `docs/TASK-PLAN.md` ("Dependencies between specs") and must be finished first.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["2.1"] },
    { "id": 1, "tasks": ["2.2", "2.3"] },
    { "id": 2, "tasks": ["1", "3"] },
    { "id": 3, "tasks": ["4.1"] },
    { "id": 4, "tasks": ["4.2", "4.3", "5.1"] },
    { "id": 5, "tasks": ["5.2"] },
    { "id": 6, "tasks": ["5.3", "6"] },
    { "id": 7, "tasks": ["7.1", "7.2", "7.3", "7.4"] }
  ]
}
```
