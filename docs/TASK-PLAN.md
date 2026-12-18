# Preliminary Task Plan

The task lists are in each spec's `tasks.md` (Kiro format). This page shows how they fit together: the waves, the dependencies between specs and the milestone each wave serves (D-54, Confirmed). Task IDs are written `<spec> N.M`, with the short spec names of `structure.md` (taste, rooms, group); inside a `tasks.md` the spec is implied.

Tasks marked `*` in a `tasks.md` are optional: postponing them does not block any required task. Every acceptance criterion of the three specs is cited by at least one task (checked with a script that expands the criterion ranges; see F-37).

## Waves

A wave starts when the tasks it depends on are done. Tasks inside a wave can run in parallel unless their `Depends on` line says otherwise, which is how Kiro's "Run all tasks" builds its dependency graph.

| Wave | Goal | Tasks | Needs | Proposed target |
| --- | --- | --- | --- | --- |
| W0 | Shared foundation: repository, containers, core modules, provider adapter, `MovieCatalog`, frontend shell and tokens | `taste` 1–4 | — | 24 Dec 2026 |
| W1 | Accounts, Rating, Onboarding, Personal Recommendations; all pure ranking functions | `taste` 5–9, `group` 2 | W0 (the ranking tasks need nothing and can start at once) | 27 Dec 2026 |
| W2 | Rooms: codes, create and join, Guests, Session Preferences, Room view, expiry | `rooms` 1–6 | W0, `taste` 5.1 (sign-in) | 30 Dec 2026 |
| W3 | Voting: candidate pool, start voting, Votes, close and tie, voting screens; Room membership on account deletion | `group` 1, 3–6, `rooms` 7 | W1 (`TasteProfileService`), W2 | 2 Jan 2027 |
| W4 | Cross-spec: account deletion, end-to-end journeys, accessibility, security and performance checks | `taste` 10–11, `rooms` 8, `group` 7 | W1–W3 | 3 Jan 2027 (beta), finished by 9 Jan 2027 |

The Beta milestone (4 Jan 2027) needs W0 to W3 and the end-to-end journeys of W4. The remaining W4 checks and the optional tasks are finished for the final submission (11 Jan 2027). The target dates are a proposal worked back from the course milestones, approved by the team on 18 Dec 2026 (D-54).

## Dependencies between specs

| Task | Depends on | Why |
| --- | --- | --- |
| `rooms` 1.1, 2, 3.2, 6 | `taste` 2.1–2.3 | Database, Actor resolution and rate limit from the shared core |
| `rooms` 4.1 | `taste` 3.2 | Inspiration Movies are verified through `MovieCatalog` |
| `group` 3 | `taste` 3.2, `rooms` 4.1 | The pool needs provider lists and the Room's Session Preferences |
| `group` 4.1 | `taste` 8.1 | Participant scores use `TasteProfileService` (D-22) |
| `group` 4.2, 6 | `rooms` 5.1, 5.2 | The `voting` section extends the Room view and its polling |
| `rooms` 7 | `group` 1 | Removing a Participant also removes their Vote |
| `taste` 10 | `rooms` 7, `group` 5 | Account deletion changes Rooms and Votes in one transaction (`seq-account-deletion.puml`) |

## Tracking
Each top-level task becomes one issue in the tracker proposed in D-51, titled with its task ID and citing its criteria, so that `docs/TRACEABILITY.md` can link Requirements to tasks and later to tests. Until the team approves D-51, the `tasks.md` checkboxes are the record of progress.
