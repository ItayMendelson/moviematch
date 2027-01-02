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

## 2027-01-02 15:43, commit 7b8e5ab with uncommitted changes
`check_task.py task taste 2.1`

```
taste-profile-and-recommendations task 2.1: PARTIAL
1 passed, 0 failed, 0 missing, 1 deferred
  deferred 10.2  still open in task 3.1, 3.2, 3.3
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   11.6  backend/tests/integration/test_migrations.py::test_req_11_6_schema_has_only_the_allowed_tables_and_columns
           requirement: Privacy. [U] THE system SHALL store no personal data other than display name, email, password hash, Ratings, Shown Movies and Room activity. A check of the database schema SHALL confirm it.
```

### Agent review

- 11.6: **PARTLY.** The test compares the whole migrated schema with an allow-list of tables and columns, so an extra table or column makes it fail. Today the schema has only `users` and `sessions`. The criterion covers the whole app, so every later migration (Ratings, Shown Movies, Rooms) must extend the allow-list; task 11.4 finishes it.
- 10.2: no verdict, because no test cites it. The script reports it as deferred to tasks 3.1 to 3.3, where the provider code and its 503 mapping are built.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 15:43, commit 7b8e5ab with uncommitted changes
`check_task.py task taste 2.2`

```
taste-profile-and-recommendations task 2.2: PASS
4 passed, 0 failed, 0 missing, 0 deferred
  passed   2.4  backend/tests/integration/test_auth.py::test_req_2_4_request_without_session_gets_not_signed_in, backend/tests/integration/test_auth.py::test_req_2_4_unknown_session_token_gets_not_signed_in
           requirement: [W] IF a request to a Registered-User-only endpoint carries no valid Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   2.7  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later
           requirement: [W] IF a request carries a Session that started more than [7] days ago THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   9.3  backend/tests/integration/test_auth.py::test_req_9_3_guest_on_an_account_endpoint_gets_guest_not_allowed
           requirement: [W] IF a Guest requests any Rating or Taste Profile THEN THE system SHALL respond with status 403 and code `GUEST_NOT_ALLOWED`.
  passed   11.2  backend/tests/integration/test_auth.py::test_req_11_2_session_cookie_is_httponly_and_samesite_lax, backend/tests/integration/test_cors.py::test_req_11_2_preflight_from_configured_origin_is_allowed, backend/tests/integration/test_cors.py::test_req_11_2_preflight_from_other_origin_is_refused, backend/tests/integration/test_cors.py::test_req_11_2_simple_request_from_other_origin_gets_no_cors_header, backend/tests/integration/test_cors.py::test_req_11_2_simple_request_from_configured_origin_gets_cors_header
           requirement: Security. [U] THE system SHALL set every Session cookie with `httpOnly` and `SameSite=Lax`, and SHALL accept cross-origin requests only from the configured frontend origin.
```

### Agent review

The script reports PASS because every cited test passes. The tests use endpoints that exist only in the tests, because the real endpoints come with task 5, so three of the four criteria are only partly verified.

- 2.4: **PARTLY.** A request without a Session, and one with an unknown token, get 401 `NOT_SIGNED_IN` with the full error body. Missing: no real Registered-User-only endpoint exists yet; tasks 5.1 and 5.4 check each one.
- 2.7: **COVERS.** The Session is created with a fixed clock, is still valid at exactly 7 days and gets 401 `NOT_SIGNED_IN` one second later. Removing the expiry condition from `resolve_actor` made this test fail. Task 5.4 repeats it on real endpoints.
- 9.3: **PARTLY.** A Guest Actor, supplied through a dependency override as `tasks.md` 2.2 says, gets 403 `GUEST_NOT_ALLOWED`. Missing: no Rating or Taste Profile endpoint yet (task 8.4), and the real Guest token lookup comes with `movie-night-rooms` task 2.
- 11.2: **PARTLY.** `set_session_cookie`, the only code that sets `mm_session`, produces `HttpOnly`, `SameSite=lax` and `Path=/`, and `Secure` only when configured; the CORS tests check the origin rule. Missing: sign-in does not set the cookie until task 5.1.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 15:43, commit 7b8e5ab with uncommitted changes
`check_task.py task taste 2.3`

```
taste-profile-and-recommendations task 2.3: PASS
1 passed, 0 failed, 0 missing, 0 deferred
  passed   2.5  backend/tests/unit/test_rate_limit.py::test_req_2_5_sixth_attempt_is_blocked_after_five_failures, backend/tests/unit/test_rate_limit.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/unit/test_rate_limit.py::test_req_2_5_failures_older_than_the_window_do_not_count, backend/tests/unit/test_rate_limit.py::test_req_2_5_checking_a_blocked_key_does_not_extend_the_block
           requirement: [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
```

### Agent review

- 2.5: **PARTLY.** The limiter tests check that the 6th attempt is blocked after 5 failures, that the block ends exactly 10 minutes after the oldest failure, that older failures do not count, and that checking a blocked key does not extend the block (a 429 is not a failure, D-64). Missing: the sign-in endpoint that answers 429 `TOO_MANY_ATTEMPTS` (tasks 5.1 and 5.4).

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 15:43, commit 7b8e5ab with uncommitted changes
`check_task.py task taste 2.4`

```
taste-profile-and-recommendations task 2.4: PASS
1 passed, 0 failed, 0 missing, 0 deferred
  passed   2.5  backend/tests/unit/test_rate_limit.py::test_req_2_5_sixth_attempt_is_blocked_after_five_failures, backend/tests/unit/test_rate_limit.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/unit/test_rate_limit.py::test_req_2_5_failures_older_than_the_window_do_not_count, backend/tests/unit/test_rate_limit.py::test_req_2_5_checking_a_blocked_key_does_not_extend_the_block
           requirement: [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
```

### Agent review

- 2.5: **PARTLY**, for the same reason as in the 2.3 run above: the same four limiter tests cite it. Task 2.4 also added `test_error_precedence.py`, which checks D-35 steps 1 to 3 and cites no criterion. Missing: the 429 answer of the sign-in endpoint (tasks 5.1 and 5.4).

These verdicts are the agent's judgment and need a team member's review in the pull request.
