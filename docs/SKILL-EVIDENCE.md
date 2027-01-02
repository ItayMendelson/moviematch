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

## 2027-01-02 16:04, commit 831bcb4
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
- 8.5: **COVERS.** `about.test.tsx` checks the exact notice text, the logo with its alternative text, the logo file's SHA-256 and the poster and IP address statement. `shell.test.tsx` checks, for every route in the route table plus `/` and an unknown address, that the footer has an About link to `/about`, and that the link opens the About screen. Limits: the test cannot force a later task to build its screen inside `Screen`, so each new screen needs its own route in that table. It does not check that the logo is less prominent than the wordmark, which was judged on a screenshot.
- 11.4: **PARTLY.** `contrast.test.ts` recomputes every pair of both contrast tables from the colors in `tokens.css` against fixed ratios, including the pairs documented as failing and, since D-85, the Ink pairs and the two `--color-bg` label pairs that fail in the light theme. It does not check WCAG on any screen: the axe checks, the keyboard pass and the text labels are still open and belong to task 11.2 of this spec. The script reports 11.4 as passed only because the test cites it. One known gap stays open: the Dislike label uses `--color-text`, which in the light theme is 1.75:1 on `#3A414D`, and the tables do not list that pair.
- 11.7: no verdict, because no test cites it. The script reports it as deferred to task 3.1.
- 11.8: **COVERS.** `theme.test.tsx` checks that the theme follows the device setting (dark and light), follows a change of that setting until the user chooses, stores the choice under `mm_theme`, keeps it after a simulated reload although the device says otherwise, and ignores a stored value that is not a theme. `shell.test.tsx` checks that every route has the switch. `contrast.test.ts` checks that both themes define the documented token values. Limits: the reload is simulated in jsdom (the module starts again, `localStorage` stays). A real reload was checked once with a Playwright script that is not part of the test suite. That the CSS really changes with `data-theme` was checked on screenshots only.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 16:14, commit c6d4942 with uncommitted changes
`check_task.py task taste 6.1`

```
taste-profile-and-recommendations task 6.1: PASS
6 passed, 0 failed, 0 missing, 0 deferred
  passed   6.3  backend/tests/unit/test_ranking_personal.py::test_req_6_3_skip_and_dislike_are_never_seeds, backend/tests/unit/test_ranking_taste.py::test_req_6_3_skip_does_not_change_any_affinity, backend/tests/unit/test_ranking_taste.py::test_req_6_3_skip_is_not_a_dislike_for_a_genre, backend/tests/unit/test_ranking_taste.py::test_req_6_3_skip_does_not_count_toward_initialization
           requirement: [U] THE system SHALL treat `skip` as "no opinion" (BR-3): a `skip` SHALL NOT lower any Movie's score, SHALL NOT count as a `dislike` and SHALL NOT count toward initialization.
  passed   7.1  backend/tests/unit/test_ranking_taste.py::test_req_7_1_design_example_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_rating_weights_love_like_dislike, backend/tests/unit/test_ranking_taste.py::test_req_7_1_smoothing_keeps_affinity_strictly_inside_zero_and_one, backend/tests/unit/test_ranking_taste.py::test_req_7_1_unrated_genre_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_is_mean_of_genre_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_without_genres_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_counts_an_unrated_genre_as_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_profile_is_derived_only_from_the_given_non_skip_ratings
           requirement: [U] THE system SHALL derive a user's Taste Profile only from that user's Ratings other than `skip` (BR-3, BR-4).
  passed   8.1  backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_seeds_are_three_loves_and_two_most_recent_likes, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_similarity_support, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_zero_without_seeds, backend/tests/unit/test_ranking_personal.py::test_req_8_1_seed_with_empty_list_still_counts_in_the_total, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_one_when_every_seed_lists_the_movie, backend/tests/unit/test_ranking_personal.py::test_req_8_1_personal_score_weights_taste_06_and_similarity_04, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_scores_and_order, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_b_no_seeds_ranks_comedy_before_horror_comedy, backend/tests/unit/test_ranking_personal.py::test_req_8_1_equal_scores_are_ordered_by_ascending_movie_id, backend/tests/unit/test_ranking_personal.py::test_req_8_1_score_is_rounded_to_six_decimals, backend/tests/unit/test_ranking_personal.py::test_req_8_1_returns_at_most_ten
           requirement: [E] WHEN a Registered User with an initialized Taste Profile requests Personal Recommendations THE system SHALL return up to [10] Eligible Movies ordered by score, highest first.
  passed   8.2  backend/tests/unit/test_ranking_personal.py::test_req_8_2_rated_love_like_and_dislike_movies_are_excluded
           requirement: [U] THE system SHALL NOT include in Personal Recommendations any Movie the user rated `love`, `like` or `dislike`. BR-17 requires this for `dislike`; D-14 extends it to `love` and `like`.
  passed   8.3  backend/tests/unit/test_ranking_personal.py::test_req_8_3_seeds_love_before_like_newest_first_then_lowest_id, backend/tests/unit/test_ranking_personal.py::test_req_8_3_at_most_five_seeds, backend/tests/unit/test_ranking_personal.py::test_req_8_3_same_inputs_give_the_same_order_whatever_the_input_order, backend/tests/unit/test_ranking_personal.py::test_req_8_3_duplicate_candidates_are_merged_in_any_order, backend/tests/unit/test_ranking_personal.py::test_req_8_3_repeated_calls_return_equal_results
           requirement: [U] THE system SHALL return, for the same Ratings and the same candidate Movies, the same recommendations in the same order.
  passed   8.9  backend/tests/unit/test_ranking_personal.py::test_req_8_9_example_a_skipped_candidate_stays_eligible_with_the_same_score, backend/tests/unit/test_ranking_personal.py::test_req_8_9_skipped_movie_is_eligible_and_not_penalised, backend/tests/unit/test_ranking_personal.py::test_req_8_9_adding_skips_does_not_change_scores_or_order, backend/tests/unit/test_ranking_personal.py::test_req_8_9_a_recent_skip_does_not_displace_a_seed
           requirement: [U] THE system SHALL treat a Movie the user rated `skip` as an Eligible Movie, and the `skip` SHALL NOT exclude it or lower its score (BR-3).
```
### Agent review
The pure functions are verified; the service, API and provider parts of each criterion belong to tasks 8.1, 8.2 and 8.4. I also broke the code in six places (skip filter, smoothing, `dislike` exclusion, ID tie-break, love-first seed order, weight 0.6), and each change made at least one test fail.
- 6.3: **COVERS** for `ranking`. Affinities are equal with and without skips, a skip-only genre gives no affinity, skips do not count toward initialization, and skips are never seeds. Missing: the Rating endpoint behavior (task 7).
- 7.1: **COVERS** for `ranking.taste`. The test of the design 3.2 table checks all five genres, the weights +2/+1/-2, smoothing bounds, the neutral 0.5 and T(c) including Example B's Horror-Comedy. Missing: `TasteProfileService` loading only the user's own Ratings (task 8.1).
- 8.1: **COVERS** for `ranking.personal`. Example A (seeds, S = 5/8, 1/8, 0, P = 0.685, 0.400, 0.100, order X, Y, Z), Example B (0.300, 0.164), the limit of 10, the ID tie-break and 6-decimal rounding are checked. Missing: the candidate pool and the API response (task 8.2).
- 8.2: **COVERS** for `ranking.personal`. `love`, `like` and `dislike` candidates are removed and an unrated one is kept. Mutating the `dislike` exclusion made it fail.
- 8.3: **COVERS**. 25 seeded shuffles of Ratings and candidates give an equal result, duplicates merge in any order, and seed ties follow the rule. The purity import check (P8) is in optional task 6.3 and is not done.
- 8.9: **COVERS**. A candidate rated `skip` stays eligible with an unchanged score (design Example A variant), and extra skips change neither scores nor order.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:14, commit c6d4942 with uncommitted changes
`check_task.py task taste 6.2`

```
taste-profile-and-recommendations task 6.2: PASS
2 passed, 0 failed, 0 missing, 0 deferred
  passed   7.1  backend/tests/unit/test_ranking_taste.py::test_req_7_1_design_example_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_rating_weights_love_like_dislike, backend/tests/unit/test_ranking_taste.py::test_req_7_1_smoothing_keeps_affinity_strictly_inside_zero_and_one, backend/tests/unit/test_ranking_taste.py::test_req_7_1_unrated_genre_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_is_mean_of_genre_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_without_genres_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_counts_an_unrated_genre_as_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_profile_is_derived_only_from_the_given_non_skip_ratings
           requirement: [U] THE system SHALL derive a user's Taste Profile only from that user's Ratings other than `skip` (BR-3, BR-4).
  passed   8.1  backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_seeds_are_three_loves_and_two_most_recent_likes, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_similarity_support, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_zero_without_seeds, backend/tests/unit/test_ranking_personal.py::test_req_8_1_seed_with_empty_list_still_counts_in_the_total, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_one_when_every_seed_lists_the_movie, backend/tests/unit/test_ranking_personal.py::test_req_8_1_personal_score_weights_taste_06_and_similarity_04, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_scores_and_order, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_b_no_seeds_ranks_comedy_before_horror_comedy, backend/tests/unit/test_ranking_personal.py::test_req_8_1_equal_scores_are_ordered_by_ascending_movie_id, backend/tests/unit/test_ranking_personal.py::test_req_8_1_score_is_rounded_to_six_decimals, backend/tests/unit/test_ranking_personal.py::test_req_8_1_returns_at_most_ten
           requirement: [E] WHEN a Registered User with an initialized Taste Profile requests Personal Recommendations THE system SHALL return up to [10] Eligible Movies ordered by score, highest first.
```
### Agent review
- 7.1: **COVERS**, same tests and reasoning as in the 6.1 review. They assert the values of the design 3.2 table.
- 8.1: **COVERS**, same tests as in the 6.1 review. They assert the values of the design 3.3 Examples A and B.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:14, commit c6d4942 with uncommitted changes
`check_task.py specs`

```
spec check: PASS
taste-profile-and-recommendations: 84 criteria, 37 tasks, 0 problems
  note: only optional tasks cite 11.1
  note: only optional tasks cite 12.1
  note: only optional tasks cite 12.2
  note: only optional tasks cite 12.3
  note: only optional tasks cite 12.4
  note: only optional tasks cite 12.5
  note: only optional tasks cite 12.6
movie-night-rooms: 60 criteria, 25 tasks, 0 problems
  note: only optional tasks cite 7.1
group-recommendations-and-voting: 59 criteria, 20 tasks, 0 problems
  note: only optional tasks cite 7.2
```

## 2027-01-02 16:17, commit c6d4942 with uncommitted changes
`check_task.py task taste 6.1`

```
taste-profile-and-recommendations task 6.1: PASS
6 passed, 0 failed, 0 missing, 0 deferred
  passed   6.3  backend/tests/unit/test_ranking_personal.py::test_req_6_3_skip_and_dislike_are_never_seeds, backend/tests/unit/test_ranking_taste.py::test_req_6_3_skip_does_not_change_any_affinity, backend/tests/unit/test_ranking_taste.py::test_req_6_3_skip_is_not_a_dislike_for_a_genre, backend/tests/unit/test_ranking_taste.py::test_req_6_3_skip_does_not_count_toward_initialization
           requirement: [U] THE system SHALL treat `skip` as "no opinion" (BR-3): a `skip` SHALL NOT lower any Movie's score, SHALL NOT count as a `dislike` and SHALL NOT count toward initialization.
  passed   7.1  backend/tests/unit/test_ranking_taste.py::test_req_7_1_design_example_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_rating_weights_love_like_dislike, backend/tests/unit/test_ranking_taste.py::test_req_7_1_smoothing_keeps_affinity_strictly_inside_zero_and_one, backend/tests/unit/test_ranking_taste.py::test_req_7_1_unrated_genre_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_is_mean_of_genre_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_without_genres_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_counts_an_unrated_genre_as_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_profile_is_derived_only_from_the_given_non_skip_ratings
           requirement: [U] THE system SHALL derive a user's Taste Profile only from that user's Ratings other than `skip` (BR-3, BR-4).
  passed   8.1  backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_seeds_are_three_loves_and_two_most_recent_likes, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_similarity_support, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_zero_without_seeds, backend/tests/unit/test_ranking_personal.py::test_req_8_1_seed_with_empty_list_still_counts_in_the_total, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_one_when_every_seed_lists_the_movie, backend/tests/unit/test_ranking_personal.py::test_req_8_1_personal_score_weights_taste_06_and_similarity_04, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_scores_and_order, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_b_no_seeds_ranks_comedy_before_horror_comedy, backend/tests/unit/test_ranking_personal.py::test_req_8_1_equal_scores_are_ordered_by_ascending_movie_id, backend/tests/unit/test_ranking_personal.py::test_req_8_1_score_is_rounded_to_six_decimals, backend/tests/unit/test_ranking_personal.py::test_req_8_1_returns_at_most_ten, backend/tests/unit/test_ranking_personal.py::test_req_8_1_result_limit_cannot_be_overridden, backend/tests/unit/test_ranking_personal.py::test_req_8_1_equal_after_rounding_orders_by_id_not_by_raw_score
           requirement: [E] WHEN a Registered User with an initialized Taste Profile requests Personal Recommendations THE system SHALL return up to [10] Eligible Movies ordered by score, highest first.
  passed   8.2  backend/tests/unit/test_ranking_personal.py::test_req_8_2_rated_love_like_and_dislike_movies_are_excluded
           requirement: [U] THE system SHALL NOT include in Personal Recommendations any Movie the user rated `love`, `like` or `dislike`. BR-17 requires this for `dislike`; D-14 extends it to `love` and `like`.
  passed   8.3  backend/tests/unit/test_ranking_personal.py::test_req_8_3_seeds_love_before_like_newest_first_then_lowest_id, backend/tests/unit/test_ranking_personal.py::test_req_8_3_at_most_five_seeds, backend/tests/unit/test_ranking_personal.py::test_req_8_3_seed_limit_cannot_be_overridden, backend/tests/unit/test_ranking_personal.py::test_req_8_3_same_inputs_give_the_same_order_whatever_the_input_order, backend/tests/unit/test_ranking_personal.py::test_req_8_3_duplicate_candidates_are_merged_in_any_order, backend/tests/unit/test_ranking_personal.py::test_req_8_3_repeated_calls_return_equal_results
           requirement: [U] THE system SHALL return, for the same Ratings and the same candidate Movies, the same recommendations in the same order.
  passed   8.9  backend/tests/unit/test_ranking_personal.py::test_req_8_9_example_a_skipped_candidate_stays_eligible_with_the_same_score, backend/tests/unit/test_ranking_personal.py::test_req_8_9_skipped_movie_is_eligible_and_not_penalised, backend/tests/unit/test_ranking_personal.py::test_req_8_9_adding_skips_does_not_change_scores_or_order, backend/tests/unit/test_ranking_personal.py::test_req_8_9_a_recent_skip_does_not_displace_a_seed
           requirement: [U] THE system SHALL treat a Movie the user rated `skip` as an Eligible Movie, and the `skip` SHALL NOT exclude it or lower its score (BR-3).
```

### Agent review
Rerun after two corrections requested in review: the `max_seeds` and `limit` parameters were removed, so the limits of 5 seeds and 10 recommendations are fixed in code, and a regression test for D-34 was added. This review replaces the earlier 6.1 review where they differ: the earlier note that rounding before the tie-break was untested no longer applies.
Checks I ran: Ruff lint, Ruff format check and mypy pass; the backend suite has 109 passed. I set `SCORE_DECIMALS` to 15, and only the new regression test failed.
- 6.3: **COVERS** for `ranking`, unchanged from the earlier review.
- 7.1: **COVERS** for `ranking.taste`, unchanged from the earlier review.
- 8.1: **COVERS** for `ranking.personal`. New: `test_req_8_1_result_limit_cannot_be_overridden` checks that 39 candidates give 10 results and that `limit=` raises `TypeError`. New: `test_req_8_1_equal_after_rounding_orders_by_id_not_by_raw_score` uses 1,000 and 1,001 `like` Ratings; both raw scores round to 0.449850, so candidate 3001 comes before 3002 although its raw score is lower. Missing: the candidate pool and API response (task 8.2).
- 8.2: **COVERS** for `ranking.personal`, unchanged.
- 8.3: **COVERS**. New: `test_req_8_3_seed_limit_cannot_be_overridden` checks that 29 `love` Ratings give 5 seeds and that `max_seeds=` raises `TypeError`. The purity check (P8) stays in deferred optional task 6.3.
- 8.9: **COVERS**, unchanged.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:17, commit c6d4942 with uncommitted changes
`check_task.py task taste 6.2`

```
taste-profile-and-recommendations task 6.2: PASS
2 passed, 0 failed, 0 missing, 0 deferred
  passed   7.1  backend/tests/unit/test_ranking_taste.py::test_req_7_1_design_example_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_rating_weights_love_like_dislike, backend/tests/unit/test_ranking_taste.py::test_req_7_1_smoothing_keeps_affinity_strictly_inside_zero_and_one, backend/tests/unit/test_ranking_taste.py::test_req_7_1_unrated_genre_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_is_mean_of_genre_affinities, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_without_genres_is_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_taste_match_counts_an_unrated_genre_as_neutral, backend/tests/unit/test_ranking_taste.py::test_req_7_1_profile_is_derived_only_from_the_given_non_skip_ratings
           requirement: [U] THE system SHALL derive a user's Taste Profile only from that user's Ratings other than `skip` (BR-3, BR-4).
  passed   8.1  backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_seeds_are_three_loves_and_two_most_recent_likes, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_similarity_support, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_zero_without_seeds, backend/tests/unit/test_ranking_personal.py::test_req_8_1_seed_with_empty_list_still_counts_in_the_total, backend/tests/unit/test_ranking_personal.py::test_req_8_1_similarity_is_one_when_every_seed_lists_the_movie, backend/tests/unit/test_ranking_personal.py::test_req_8_1_personal_score_weights_taste_06_and_similarity_04, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_a_scores_and_order, backend/tests/unit/test_ranking_personal.py::test_req_8_1_example_b_no_seeds_ranks_comedy_before_horror_comedy, backend/tests/unit/test_ranking_personal.py::test_req_8_1_equal_scores_are_ordered_by_ascending_movie_id, backend/tests/unit/test_ranking_personal.py::test_req_8_1_score_is_rounded_to_six_decimals, backend/tests/unit/test_ranking_personal.py::test_req_8_1_returns_at_most_ten, backend/tests/unit/test_ranking_personal.py::test_req_8_1_result_limit_cannot_be_overridden, backend/tests/unit/test_ranking_personal.py::test_req_8_1_equal_after_rounding_orders_by_id_not_by_raw_score
           requirement: [E] WHEN a Registered User with an initialized Taste Profile requests Personal Recommendations THE system SHALL return up to [10] Eligible Movies ordered by score, highest first.
```
### Agent review
- 7.1: **COVERS**, same tests as in the 6.1 review above. They assert the values of the design 3.2 table.
- 8.1: **COVERS**, same tests as in the 6.1 review above, now including the 6-decimal tie-break regression and the fixed limit of 10.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 17:29, commit 85c8ea6 with uncommitted changes
`check_task.py task group 2`

```
group-recommendations-and-voting task 2: PASS
10 passed, 0 failed, 0 missing, 0 deferred
  passed   2.2  backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_1_participant_scores, backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_1_group_scores_and_order, backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_2_what_the_minimum_term_does, backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_3_two_inspiration_movies_count_the_better_match, backend/tests/unit/test_ranking_group.py::test_req_2_2_each_participant_changes_the_result
           requirement: [U] THE system SHALL include in the computation every Participant's Session Preference, Inspiration Movies and Preferred Genres alike (BR-7).
  passed   2.3  backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_1_participant_scores, backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_1_group_scores_and_order, backend/tests/unit/test_ranking_group.py::test_req_2_3_current_preferences_come_first, backend/tests/unit/test_ranking_group.py::test_req_2_3_best_taste_cannot_beat_a_genre_match_with_the_worst_taste, backend/tests/unit/test_ranking_group.py::test_req_2_3_initialized_taste_is_included_with_weight_0_3
           requirement: [U] THE system SHALL include the Taste Profile of every Registered User Participant whose profile is initialized (BR-7).
  passed   2.4  backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_1_participant_scores, backend/tests/unit/test_ranking_group.py::test_req_2_2_example_4_1_group_scores_and_order, backend/tests/unit/test_ranking_group.py::test_req_2_4_example_4_1_without_the_guest, backend/tests/unit/test_ranking_group.py::test_req_2_4_guest_affects_the_result_through_the_session_preference_alone, backend/tests/unit/test_ranking_group.py::test_req_2_4_no_taste_profile_means_the_session_score_alone
           requirement: [U] THE system SHALL let a Participant without an initialized Taste Profile, including every Guest, affect the result through the Session Preference alone.
  passed   2.5  backend/tests/unit/test_ranking_group.py::test_req_2_5_a_guests_preferred_genre_changes_the_score
           requirement: [U] THE system SHALL let a Guest's Preferred Genre change the Score compared with the same Room in which that Guest's Preferred Genre is a different genre, for every Candidate Movie that has exactly one of the two genres.
  passed   2.6  backend/tests/unit/test_ranking_group.py::test_req_2_6_skip_ratings_do_not_change_the_group_ranking
           requirement: [U] THE system SHALL NOT let a Rating of `skip` change any Movie's Score (BR-3).
  passed   2.7  backend/tests/unit/test_ranking_group.py::test_req_2_7_identical_inputs_give_identical_results_in_any_order, backend/tests/unit/test_ranking_group.py::test_req_2_7_equal_scores_are_ordered_by_ascending_movie_id, backend/tests/unit/test_ranking_group.py::test_req_2_7_the_order_uses_the_score_rounded_to_six_decimals
           requirement: [U] THE system SHALL return identical Ranked Movies, Scores and order for identical inputs. Equal Scores SHALL be ordered by ascending Movie ID.
  passed   2.8  backend/tests/unit/test_ranking_group.py::test_req_2_8_at_most_five_ranked_movies
           requirement: [U] THE system SHALL return no more than [5] Ranked Movies.
  passed   2.9  backend/tests/unit/test_ranking_group.py::test_req_2_9_the_module_imports_only_pure_ranking_code
           requirement: [U] THE scoring functions SHALL be pure: they SHALL NOT access the network, the database or the clock (tech.md principle 4).
  passed   2.10  backend/tests/unit/test_ranking_group.py::test_req_2_10_ranks_are_consecutive_from_one
           requirement: [U] THE system SHALL number the Ranked Movies with consecutive ranks starting at 1.
  passed   2.11  backend/tests/unit/test_ranking_group.py::test_req_2_11_each_movie_appears_once
           requirement: [U] THE system SHALL include each Movie at most once in a Group Recommendation.
```
### Agent review
I read each citing test and ran 12 temporary mutations of `group.py` (restored afterwards, file hash checked). Each mutation made at least one test fail. Counts are failed tests out of 23 in `test_ranking_group.py`: taste term removed 7, taste forced on Guests 13, session weight 0.6 instead of 0.7 5, minimum term dropped 3, no rounding of G 1, tie order reversed 2, limit + 1 2, ranks from 0 2, no merge of duplicates 1, `max` replaced by `min` over Inspiration Movies 1, Preferred Genre always matching 8, `import random` added 1.
- 2.2: **COVERS.** The example 4.1 tests check every Participant's `u` and every `G` against the design table, for Inspiration Movies (Eli) and Preferred Genres (Dana, Gal). A separate test removes each Participant in turn and requires every score to change. Example 4.2 and 4.3 check the minimum term and the maximum over two Inspiration Movies.
- 2.3: **COVERS.** Dana's `T`, `u` and the weight 0.3 are checked, also for an empty mapping (initialized, affinity 0.5). Removing the taste term or changing the 0.7 weight fails 5 to 7 tests.
- 2.4: **COVERS.** A Participant with `taste=None` gets `u = Sess` (checked for Inspiration Movies and a Preferred Genre), and the example without Gal gives A, B, C, D while with Gal it gives B, D, A, C.
- 2.5: **COVERS.** Changing Gal's genre from Drama to Comedy moves C and D by at least 0.8/3 and leaves A (neither genre) and B (both genres) unchanged.
- 2.6: **COVERS**, with a limit. The test builds the affinities with the real `genre_affinities`, with and without three skip Ratings whose genres the candidates have, and requires identical affinities and identical rankings. A second assertion shows that a different Rating changes the ranking. I reasoned that counting skip would change an affinity; I did not mutate `taste.py`, which this task may not change. `group.py` never sees a Rating, so the skip rule itself sits in `taste.non_skip`.
- 2.7: **COVERS.** 20 random shuffles of candidates and Participants give an identical result. Equal scores order by ascending ID, and a test where the scores differ only beyond 6 decimals checks that the rounded value decides.
- 2.8: **COVERS.** Eight candidates give 5, three give 3, and `limit` is respected. The constant is asserted to be 5.
- 2.9: **PARTLY.** The test reads the imports of `group.py` with `ast` and requires them to be within an allowlist, so an added `random`, `time`, `httpx` or `app.providers` import fails it. It would still pass if the code opened a file, or imported a module through `__import__`. That matches design Property 10 ("imports nothing from ...") but is weaker than "SHALL NOT access the network, the database or the clock".
- 2.10: **COVERS.** Ranks are `[1, 2, 3, 4, 5]` for six candidates and `[1, 2]` for two.
- 2.11: **COVERS.** Duplicate candidate IDs give one entry with united genres, in either input order.
- Three tests for D-90 to D-92 (invalid Session Preference, no or duplicate Participants, no candidates) cite no criterion, so the script does not count them.
These verdicts are the agent's judgment and need a team member's review in the pull request.
