# Task Plan

The task lists are in each spec's `tasks.md` (Kiro format). This page shows how they fit together: the waves, the dependencies between specs and the milestone each wave serves (D-54, Confirmed). Task IDs are written `<spec> N.M`, with the short spec names of `structure.md` (taste, rooms, group); inside a `tasks.md` the spec is implied.

Tasks marked `*` in a `tasks.md` are optional: postponing them does not block any required task. Every acceptance criterion of the three specs is cited by at least one task (checked with a script that expands the criterion ranges; see F-37).

## Waves

A wave starts when the tasks it depends on are done. Tasks inside a wave can run in parallel unless their `Depends on` line says otherwise, which is how Kiro's "Run all tasks" builds its dependency graph.

| Wave | Goal | Tasks | Needs | Target |
| --- | --- | --- | --- | --- |
| W0 | Shared foundation: repository, containers, core modules, provider adapter, `MovieCatalog`, frontend shell and tokens | `taste` 1–4 | — | 31 Dec 2026 |
| W1 | Accounts, Rating, Onboarding, Personal Recommendations; all pure ranking functions | `taste` 5–9, `group` 2 | W0 (the ranking tasks need nothing and can start at once) | 1 Jan 2027 |
| W2 | Rooms: codes, create and join, Guests, Session Preferences, Room view, expiry | `rooms` 1–6 | W0, `taste` 5.1 (sign-in) | 2 Jan 2027 |
| W3 | Voting: candidate pool, start voting, Votes, close and tie, voting screens; Room membership on account deletion | `group` 1, 3–6, `rooms` 7 | W1 (`TasteProfileService`), W2 | 3 Jan 2027 |
| W4 | Cross-spec: account deletion, end-to-end journeys, accessibility, security and performance checks | `taste` 10–11, `rooms` 8, `group` 7 | W1–W3 | 4 Jan 2027 (beta), fixes by 9 Jan 2027 |

The Beta milestone (4 Jan 2027) targets the whole app: every required task of W0 to W4 (D-60). Optional tasks (`*`), fixes found in the beta and final polish are finished for the final submission (11 Jan 2027). The dates replace the first ones of 18 Dec 2026 (D-54), because implementation starts on 31 Dec. A required task that is not finished on 4 Jan stays in the plan and is listed in the README under "Remaining work", with any defect under "Known issues".

Only one person at a time writes Alembic migrations, so that parallel work does not create two migration heads.

## Dependencies between specs

| Task | Depends on | Why |
| --- | --- | --- |
| `rooms` 1.1, 2, 3.2, 6 | `taste` 2.1–2.3 | Database, Actor resolution and rate limit from the shared core |
| `rooms` 3.1, 3.3 | `taste` 5.1, 5.3 | Only a signed-in Registered User creates a Room |
| `rooms` 4.1 | `taste` 3.2 | Inspiration Movies are verified through `MovieCatalog` |
| `group` 3 | `taste` 3.2, `rooms` 4.1 | The pool needs provider lists and the Room's Session Preferences |
| `group` 4.1 | `taste` 8.1 | Participant scores use `TasteProfileService` (D-22) |
| `group` 4.2, 6 | `rooms` 5.1, 5.2 | The `voting` section extends the Room view and its polling |
| `rooms` 7 | `group` 1 | Removing a Participant also removes their Vote |
| `taste` 10 | `rooms` 7, `group` 5 | Account deletion changes Rooms and Votes in one transaction (`seq-account-deletion.puml`) |

## Project work outside the specs

These items implement no requirement, so they are not in a `tasks.md`. Each one gets its own issue.

| Item | What | Target |
| --- | --- | --- |
| PW-1 | GitHub Project, milestones, and one issue per top-level task (D-51) | 31 Dec 2026 |
| PW-2 | GitHub MCP server configuration as in `workflow.md` (D-45): the token comes from the environment, and a real use is recorded for the final presentation | 31 Dec 2026 |
| PW-3 | Choose the team chat workspace and record it in `docs/DECISIONS.md` | 31 Dec 2026 |
| PW-4 | Manual check of the app against the real Movie Data Provider, by a team member (`testing-approach.md`) | 4 Jan 2027 |
| PW-5 | README for the beta: setup instructions tried on a clean clone, "Known issues" and "Remaining work" | 4 Jan 2027 |
| PW-6 | Choose the hosting and publish a link that everyone can use | 9 Jan 2027 |

## Tracking
Each top-level task becomes one issue in GitHub Issues (D-51), titled with its task ID and citing its criteria, so that `docs/TRACEABILITY.md` can link Requirements to tasks and later to tests. The `tasks.md` checkboxes stay the record of what is done.
