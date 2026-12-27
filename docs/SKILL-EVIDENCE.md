# Evidence of use: task-done-check

## 2026-12-27 10:54, commit d9b85e7
`check_task.py specs`

```
spec check: FAIL
taste-profile-and-recommendations: 81 criteria, 37 tasks, 3 problems
  requirements.md has no heading '# Requirements Document'
  requirements.md has no heading '## Requirements'
  requirements.md has no heading '#### Acceptance Criteria'
  note: only optional tasks cite 11.1
  note: only optional tasks cite 12.1
  note: only optional tasks cite 12.2
  note: only optional tasks cite 12.3
  note: only optional tasks cite 12.4
  note: only optional tasks cite 12.5
  note: only optional tasks cite 12.6
movie-night-rooms: 59 criteria, 25 tasks, 3 problems
  requirements.md has no heading '# Requirements Document'
  requirements.md has no heading '## Requirements'
  requirements.md has no heading '#### Acceptance Criteria'
  note: only optional tasks cite 7.1
group-recommendations-and-voting: 55 criteria, 20 tasks, 3 problems
  requirements.md has no heading '# Requirements Document'
  requirements.md has no heading '## Requirements'
  requirements.md has no heading '#### Acceptance Criteria'
  note: only optional tasks cite 7.2
```

## 2026-12-27 10:58, commit 043d414
`check_task.py specs`

```
spec check: PASS
taste-profile-and-recommendations: 81 criteria, 37 tasks, 0 problems
  note: only optional tasks cite 11.1
  note: only optional tasks cite 12.1
  note: only optional tasks cite 12.2
  note: only optional tasks cite 12.3
  note: only optional tasks cite 12.4
  note: only optional tasks cite 12.5
  note: only optional tasks cite 12.6
movie-night-rooms: 59 criteria, 25 tasks, 0 problems
  note: only optional tasks cite 7.1
group-recommendations-and-voting: 55 criteria, 20 tasks, 0 problems
  note: only optional tasks cite 7.2
```

## 2026-12-27 10:58, commit 043d414
`check_task.py task rooms 1.1`

```
movie-night-rooms task 1.1: PARTIAL
0 passed, 0 failed, 0 missing, 2 deferred
  deferred 1.3  still open in task 3.1, 3.4
           requirement: [U] THE system SHALL give each Room exactly one Host (BR-20).
  deferred 5.1  still open in task 6
           requirement: [E] WHEN a Room has had no Activity for [24] hours THE system SHALL delete the Room, its Participants, Guest data, Session Preferences and Votes, and SHALL stop accepting its Room Code (BR-16).
```
