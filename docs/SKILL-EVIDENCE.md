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

## 2027-01-02 13:30, commit e7a7c0d with uncommitted changes
`check_task.py task taste 1`

```
taste-profile-and-recommendations task 1: PARTIAL
1 passed, 0 failed, 0 missing, 1 deferred
  passed   11.2  backend/tests/integration/test_cors.py::test_req_11_2_preflight_from_configured_origin_is_allowed, backend/tests/integration/test_cors.py::test_req_11_2_preflight_from_other_origin_is_refused, backend/tests/integration/test_cors.py::test_req_11_2_simple_request_from_other_origin_gets_no_cors_header, backend/tests/integration/test_cors.py::test_req_11_2_simple_request_from_configured_origin_gets_cors_header
           requirement: Security. [U] THE system SHALL set every Session cookie with `httpOnly` and `SameSite=Lax`, and SHALL accept cross-origin requests only from the configured frontend origin.
  deferred 11.3  still open in task 3.1, 11.4
           requirement: Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
```

### Agent review

- 11.2: **PARTLY.** The four tests in `test_cors.py` check the CORS half: a preflight from the configured origin is allowed (200 with a matching `Access-Control-Allow-Origin`), a preflight from another origin is refused (400, no header), and simple requests get the header only for the configured origin. Changing `allow_origins` to `["*"]` made the two negative tests fail, so the check is real. Missing: the Session cookie half (`httpOnly`, `SameSite=Lax`), because no Session cookie exists until tasks 2.2 and 5.1.
- 11.3: no verdict, because no test cites it. The script reports it as deferred to tasks 3.1 and 11.4. A manual check in task 1 found a marker token only in the backend container's runtime environment: not in the frontend container's environment, either image's configuration or the served files. It is not an automated test.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 15:56, commit 7b8e5ab with uncommitted changes
`check_task.py task taste 4 --junit frontend/test-results/junit.xml`

```
taste-profile-and-recommendations task 4: PARTIAL
3 passed, 0 failed, 0 missing, 1 deferred
  passed   8.5  frontend/tests/about.test.tsx::taste-profile-and-recommendations 8.5: About screen attribution, frontend/tests/shell.test.tsx::taste-profile-and-recommendations 8.5: has a footer link to About, frontend/tests/shell.test.tsx::taste-profile-and-recommendations 8.5: the footer link opens the About screen from another screen
           requirement: [U] THE system SHALL show the attribution notice that the chosen Movie Data Provider requires, on the About screen, linked from every screen (movie-data-api.md).
  passed   11.4  frontend/tests/contrast.test.ts::taste-profile-and-recommendations 11.4: %s contrast table, frontend/tests/contrast.test.ts::taste-profile-and-recommendations 11.4: pairs documented as failing
           requirement: Accessibility. [U] THE system SHALL meet the accessibility thresholds in `frontend-conventions.md` (WCAG 2.1 level AA) on every screen of this spec.
  deferred 11.7  still open in task 3.1
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
  passed   11.8  frontend/tests/contrast.test.ts::taste-profile-and-recommendations 11.8: both themes define the documented tokens, frontend/tests/shell.test.tsx::taste-profile-and-recommendations 11.8: has the theme switch, frontend/tests/theme.test.tsx::taste-profile-and-recommendations 11.8: theme
           requirement: Usability. [U] THE system SHALL offer a dark theme and a light theme on every screen, SHALL start in the theme of the device's color-scheme setting until the user chooses one, and SHALL keep the user's choice on that device (D-55).
```
### Agent review
- 8.5: **COVERS.** `about.test.tsx` checks the exact notice text, the logo with its alternative text, the logo file's SHA-256 and the poster and IP address statement. `shell.test.tsx` checks, for every route in the route table plus `/` and an unknown address, that the footer has an About link to `/about`, and that the link opens the About screen. Limits: the test cannot force a later task to build its screen inside `Screen`, so each new screen needs its own route in that table. It does not check that the logo is less prominent than the wordmark. That was judged on the screenshots only.
- 11.4: **PARTLY.** `contrast.test.ts` recomputes every pair of both contrast tables from the colors in `tokens.css` against fixed ratios, including the pairs documented as failing. It does not check WCAG on any screen: the axe checks, the keyboard pass and the text labels are still open and belong to task 11.2 of this spec. The script reports 11.4 as passed only because the test cites it. It is not finished by this task. The tables do not cover the label on Blush and on the letter board in the light theme (`--color-bg` there gives 1.60:1 and 1.05:1), so the test cannot find that problem.
- 11.7: no verdict, because no test cites it. The script reports it as deferred to task 3.1.
- 11.8: **COVERS.** `theme.test.tsx` checks that the theme follows the device setting (dark and light), follows a change of that setting until the user chooses, stores the choice under `mm_theme`, keeps it after a simulated reload although the device says otherwise, and ignores a stored value that is not a theme. `shell.test.tsx` checks that every route has the switch. `contrast.test.ts` checks that both themes define the documented token values. Limits: the reload is simulated in jsdom (the module starts again, `localStorage` stays). A real reload was checked once with a Playwright script, which is not part of the test suite. That CSS really changes with `data-theme` is checked on the screenshots only.
These verdicts are the agent's judgment and need a team member's review in the pull request.
