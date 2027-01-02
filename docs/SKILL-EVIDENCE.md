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

## 2027-01-02 16:40, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.1`

```
taste-profile-and-recommendations task 3.1: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   10.1  backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
  passed   11.3  backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_is_sent_as_bearer_header_and_never_in_the_url, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_appears_in_no_repr_error_or_log
           requirement: Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
  passed   11.7  backend/tests/unit/test_providers_tmdb.py::test_req_11_7_every_request_asks_for_en_us
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
```
### Agent review
Adapter level only. `MovieCatalog`, the services and the endpoints come with task 3.2 and later, so every verdict below covers `TmdbProvider` and `FakeProvider`. Checks I ran: Ruff lint, Ruff format check and mypy strict pass; the backend suite has 302 passed (Taste 6 included). I also applied 12 deliberate faults to the adapter (no adult filter, no `include_adult` on search and on discover, 3 retries, language `en`, retrying HTTP 429, adult entries in the fake lists, timeout 30 s, token in the URL, 404 on a list giving an empty list, no handling of malformed JSON, keeping items without a title), and each made at least one test fail.
- 10.1: **COVERS** for the adapter. `test_req_10_1_http_5xx_is_retried_twice_then_unavailable` and the timeout test count exactly 3 requests for all seven calls. `test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds` reads the timeout that httpx sends with each request. Not verified: that `MovieCatalog` routes every call through the adapter (task 3.2).
- 10.2: **PARTLY**. The adapter raises `ProviderUnavailable` for exhausted retries, HTTP 429 and unreadable responses (malformed JSON, missing result list, missing required fields). Missing: the 503 status, the code `PROVIDER_UNAVAILABLE` and the message are produced by the services and error handler, which do not exist yet.
- 10.4: **COVERS** for the adapter. Items without an ID or title are dropped, and the rest of the page is returned. Missing year, poster and genres are allowed. Missing: the same behavior seen through a service or endpoint.
- 11.3: **PARTLY**. Tests show that the token is sent only as a bearer header to the provider, and never appears in the URL, `repr`, an error or the log. Missing: the criterion asks for a test over every response body and header sent to the browser, which needs the API (task 11.4).
- 11.7: **PARTLY**. Every call sends `language=en-US`. Missing: "all user interface text in English only" is a frontend property, and no test here checks it.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:40, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.3`

```
taste-profile-and-recommendations task 3.3: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   5.10  backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movie_details_are_not_filtered_by_get_movie
           requirement: [U] THE system SHALL NOT show in Onboarding a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   8.10  backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movie_details_are_not_filtered_by_get_movie
           requirement: [U] THE system SHALL NOT include in Personal Recommendations a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   10.1  backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
```
### Agent review
Adapter level only, as in the 3.1 review (302 passed; Ruff and mypy clean; the 12 deliberate faults were each caught).
- 5.10: **PARTLY**. The adapter and `FakeProvider` never return an adult item from `popular` (the Onboarding source), `search_movies`, `recommendations`, `similar` or `discover_by_genres`, even when the mock server ignores `include_adult=false`. Missing: the Onboarding endpoint (task 7.2) is not tested here.
- 8.10: **PARTLY**. Same adapter-level evidence for the Personal Recommendation sources. Missing: the candidate pool and `PersonalRecommendationService` (task 8.2). A direct `get_movie` lookup returns a known adult Movie unchanged (contract, D-71), so a service that adds Movies by ID could bypass the filter. `test_req_5_10_and_8_10_adult_movie_details_are_not_filtered_by_get_movie` records this behavior. It needs a team decision.
- 10.1: **COVERS** at adapter level, same tests as in the 3.1 review.
- 10.2: **PARTLY**, same reason as in the 3.1 review: the 503 response is not built yet.
- 10.4: **COVERS** at adapter level, same tests as in the 3.1 review.
- Cross-spec criteria (not part of this task's script result): `movie-night-rooms` 3.15 and `group-recommendations-and-voting` 2.12 are cited by the adapter tests for search, discover, recommendations, similar and popular. Their own tasks must still test the title-search endpoint and the candidate pool.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 16:46, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.1`

```
taste-profile-and-recommendations task 3.1: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   10.1  backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
  passed   11.3  backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_is_sent_as_bearer_header_and_never_in_the_url, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_appears_in_no_repr_error_or_log
           requirement: Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
  passed   11.7  backend/tests/unit/test_providers_tmdb.py::test_req_11_7_every_request_asks_for_en_us
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
```
### Agent review
Rerun after a review round (edge cases of `get_movie`, malformed adult flags, fake posters). Adapter level only: `MovieCatalog`, services and endpoints come with task 3.2 and later. Checks I ran: Ruff lint, Ruff format check and mypy strict pass; the backend suite has 326 passed (Taste 6 included). I reintroduced five faults (a 200 with `null` returning None, no ID match, `adult` compared with `in (None, False)`, an explicit `null` flag accepted, a poster path in the fake catalog), and each made at least one test fail.
- 10.1: **COVERS** for the adapter, unchanged: 3 requests for 5xx, timeouts and connection errors on all seven calls, and a timeout of at most 5 s on every request.
- 10.2: **PARTLY**. New: `test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id`, `test_req_10_2_details_for_a_different_movie_id_are_unreadable`, `test_req_10_2_details_with_an_unusable_id_are_unreadable` and `test_req_10_2_only_http_404_gives_none_from_get_movie` show that only a real HTTP 404 gives `None`. Missing: the 503 status, code and message come from services that do not exist yet.
- 10.4: **COVERS** for the adapter, unchanged.
- 11.3: **PARTLY**, unchanged: adapter side only. The browser-side check needs the API (task 11.4).
- 11.7: **PARTLY**, unchanged: `en-US` is sent on every request. English-only UI text is not tested here.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:46, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.3`

```
taste-profile-and-recommendations task 3.3: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   5.10  backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT show in Onboarding a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   8.10  backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT include in Personal Recommendations a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   10.1  backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
```
### Agent review
Rerun after the same review round (326 passed; Ruff and mypy clean; the five new faults were each caught).
- 5.10: **PARTLY**. The adapter and `FakeProvider` never return an adult item from `popular`, `search_movies`, `recommendations`, `similar` or `discover_by_genres`. New: `test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item` checks 12 flag values, including `0`, `0.0`, `"false"`, an explicit `null` and `True`, and the next test checks that `false` and a missing flag are kept. Missing: the Onboarding endpoint (task 7.2) is not tested here.
- 8.10: **PARTLY**, same adapter-level evidence. Missing: the candidate pool and `PersonalRecommendationService` (task 8.2).
- 10.1: **COVERS** at adapter level, unchanged.
- 10.2: **PARTLY**, same reason as in the 3.1 review.
- 10.4: **COVERS** at adapter level, unchanged.
- The test that documented unfiltered direct lookups of adult Movies no longer cites 5.10 or 8.10. It is now `test_d71_get_movie_returns_a_known_movie_even_if_tmdb_marks_it_adult` and references D-71 (Proposed), so it verifies no requirement. The earlier entries of this file name its old title. The direct lookup question stays open, and a future candidate pool must not add Movies by direct lookup without a decision.
- Cross-spec criteria: `movie-night-rooms` 3.15 and `group-recommendations-and-voting` 2.12 are cited only for the adapter lists. Their own tasks still need endpoint and candidate-pool tests.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 16:57, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.1`

```
taste-profile-and-recommendations task 3.1: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   10.1  backend/tests/integration/test_movie_catalog.py::test_no_database_write_lock_is_held_during_a_provider_call, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
  passed   11.3  backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_is_sent_as_bearer_header_and_never_in_the_url, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_appears_in_no_repr_error_or_log
           requirement: Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
  passed   11.7  backend/tests/unit/test_providers_tmdb.py::test_req_11_7_every_request_asks_for_en_us
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
```
### Agent review
Superseded by the rerun below. This run counted `test_no_database_write_lock_is_held_during_a_provider_call` as evidence for 10.1, which is about timeouts and retries, not locks. The citation was removed.
## 2027-01-02 16:57, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.2`

```
taste-profile-and-recommendations task 3.2: PASS
3 passed, 0 failed, 0 missing, 0 deferred
  passed   6.8  backend/tests/integration/test_movie_catalog.py::test_req_6_8_an_unknown_id_is_none_and_nothing_is_stored, backend/tests/integration/test_movie_catalog.py::test_req_6_8_ensure_movie_raises_the_404_movie_not_found_error, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_a_provider_404_for_stale_details_gives_none
           requirement: [W] IF the Movie ID is unknown to the Movie Data Provider THEN THE system SHALL reject the Rating with status 404 and code `MOVIE_NOT_FOUND` and SHALL NOT store it.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.3  backend/tests/integration/test_movies_api.py::test_req_10_3_startup_and_sign_in_state_need_no_provider
           requirement: [X] WHILE the Movie Data Provider is unavailable WHEN a user registers, signs in, signs out or deletes an account THE system SHALL complete the request successfully with the same response as when the Movie Data Provider is available.
```
### Agent review
Superseded by the rerun below. This run counted `test_no_database_write_lock_is_held_during_a_provider_call` as evidence for 10.1, which is about timeouts and retries, not locks. The citation was removed.
## 2027-01-02 16:57, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.3`

```
taste-profile-and-recommendations task 3.3: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   5.10  backend/tests/integration/test_movie_catalog.py::test_adult_movies_are_in_no_list_the_catalog_serves, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT show in Onboarding a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   8.10  backend/tests/integration/test_movie_catalog.py::test_adult_movies_are_in_no_list_the_catalog_serves, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT include in Personal Recommendations a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   10.1  backend/tests/integration/test_movie_catalog.py::test_no_database_write_lock_is_held_during_a_provider_call, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
```
### Agent review
Superseded by the rerun below. This run counted `test_no_database_write_lock_is_held_during_a_provider_call` as evidence for 10.1, which is about timeouts and retries, not locks. The citation was removed.
## 2027-01-02 16:57, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.1`

```
taste-profile-and-recommendations task 3.1: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   10.1  backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
  passed   11.3  backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_is_sent_as_bearer_header_and_never_in_the_url, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_appears_in_no_repr_error_or_log
           requirement: Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
  passed   11.7  backend/tests/unit/test_providers_tmdb.py::test_req_11_7_every_request_asks_for_en_us
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
```
### Agent review
Final run for task 3.2. Checks I ran: Ruff lint, Ruff format check and mypy strict pass; the backend suite has 416 passed (Taste 6 included); `alembic heads` shows the single head `0002`, and `alembic upgrade head`, `alembic check`, `downgrade 0001` and `upgrade head` ran cleanly on a temporary database. I also applied 17 deliberate faults to the catalog, the endpoints and the provider factory (boundaries, no deduplication, sorted cache order, stale fallback on bypass, storing an unknown ID, a lock held during the provider call, missing sign-in checks, a changed 503 text, an empty genre list replacing the stored one, purge boundary, retention ignored, the fake setting building TMDB, no-token building TMDB, genre order, 404 handled as unavailable, the router not installed), and each made at least one test fail.
Adapter level as before, plus the two endpoints.
- 10.1: **COVERS** at adapter level, as before. New: `test_req_10_2_a_timeout_after_the_retries_gives_503` shows 3 attempts through the whole API chain. Missing: services of later tasks that call the catalog.
- 10.2: **PARTLY**. The adapter and the catalog raise `ProviderUnavailable`, and the two endpoints answer the exact 503 body. Missing: the Onboarding, Rating and recommendation endpoints (tasks 7, 8).
- 10.4: **COVERS** at adapter level, unchanged.
- 11.3: **PARTLY**. New: `test_req_10_2_503_does_not_leak_provider_details_or_the_token` checks body and headers of the two endpoints. Missing: the scan of every response (task 11.4).
- 11.7: **PARTLY**, unchanged: `en-US` is sent on every request. English-only UI text is not tested here.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:57, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.2`

```
taste-profile-and-recommendations task 3.2: PASS
3 passed, 0 failed, 0 missing, 0 deferred
  passed   6.8  backend/tests/integration/test_movie_catalog.py::test_req_6_8_an_unknown_id_is_none_and_nothing_is_stored, backend/tests/integration/test_movie_catalog.py::test_req_6_8_ensure_movie_raises_the_404_movie_not_found_error, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_a_provider_404_for_stale_details_gives_none
           requirement: [W] IF the Movie ID is unknown to the Movie Data Provider THEN THE system SHALL reject the Rating with status 404 and code `MOVIE_NOT_FOUND` and SHALL NOT store it.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.3  backend/tests/integration/test_movies_api.py::test_req_10_3_startup_and_sign_in_state_need_no_provider
           requirement: [X] WHILE the Movie Data Provider is unavailable WHEN a user registers, signs in, signs out or deletes an account THE system SHALL complete the request successfully with the same response as when the Movie Data Provider is available.
```
### Agent review
Same checks as in the 3.1 review of this run (416 passed).
- 6.8: **PARTLY**. `test_req_6_8_an_unknown_id_is_none_and_nothing_is_stored` and `test_req_6_8_ensure_movie_raises_the_404_movie_not_found_error` show that only a provider 404 gives `None` or `MovieNotFound` (404 `MOVIE_NOT_FOUND`), that nothing is stored, and that an outage is not "unknown" (`test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found`). Missing: the Rating endpoint that rejects the Rating (task 7.1), and `movie-night-rooms` 3.8 (rooms 4.1).
- 10.2: **COVERS** for the endpoints that exist. `test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list` runs 4 failure kinds (HTTP 5xx, 429, malformed JSON, `null`) on both endpoints and compares the exact body; the catalog tests show that a failure stores nothing, is not cached, and that a stale list is not served. The other endpoints that call the catalog come with tasks 7 and 8.
- 10.3: **PARTLY**. `test_req_10_3_startup_and_sign_in_state_need_no_provider` shows that app startup and signed-in request handling make no provider call. Missing: register, sign-in, sign-out and deletion do not exist yet, so the criterion itself is not exercised. No later task cites 10.3, so it needs a named test in task 5.4 or 10.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 16:57, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.3`

```
taste-profile-and-recommendations task 3.3: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   5.10  backend/tests/integration/test_movie_catalog.py::test_adult_movies_are_in_no_list_the_catalog_serves, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT show in Onboarding a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   8.10  backend/tests/integration/test_movie_catalog.py::test_adult_movies_are_in_no_list_the_catalog_serves, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT include in Personal Recommendations a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   10.1  backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
```
### Agent review
Same checks as in the 3.1 review of this run (416 passed).
- 5.10: **PARTLY**. Adult items are absent from `popular`, the Onboarding source, at adapter and catalog level. Missing: the Onboarding endpoint (task 7.2).
- 8.10: **PARTLY**. The same holds for the lists that feed Personal Recommendations. Missing: the candidate pool and `PersonalRecommendationService` (task 8.2). D-71 (direct lookup of adult titles) stays open. `test_a_direct_lookup_is_never_added_to_a_search_or_recommendation_list` shows that the catalog keeps a looked-up adult Movie out of every cached list, and a future candidate pool must not add Movies by lookup.
- 10.1, 10.2, 10.4: as in the 3.1 and 3.2 reviews.
- Cross-spec: `movie-night-rooms` 3.15 is now tested through the API (`test_req_3_15_search_never_returns_adult_movies_from_fake_provider` and `test_req_3_15_search_drops_adult_items_even_when_the_server_returns_them`, which sends an adult item through a mocked TMDB response). `movie-night-rooms` 3.12 and 6.1 are tested for the two endpoints; 3.13 is a frontend behavior; 6.3 is tested only as `MovieCatalog.stored_genres()`, and the Preferred Genre check belongs to rooms task 4.1. `group-recommendations-and-voting` 2.12 is covered only for the catalog lists; the candidate pool is group task 3.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 17:09, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.1`

```
taste-profile-and-recommendations task 3.1: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   10.1  backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_fresh_details_are_served_during_an_outage_without_a_provider_request, backend/tests/integration/test_movie_catalog.py::test_req_10_2_stale_details_are_not_returned_when_the_refresh_fails, backend/tests/integration/test_movie_catalog.py::test_an_outage_is_not_a_404_and_keeps_the_stored_row, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
  passed   11.3  backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_is_sent_as_bearer_header_and_never_in_the_url, backend/tests/unit/test_providers_tmdb.py::test_req_11_3_token_appears_in_no_repr_error_or_log
           requirement: Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
  passed   11.7  backend/tests/unit/test_providers_tmdb.py::test_req_11_7_every_request_asks_for_en_us
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
```
### Agent review
Rerun after the second review round. Checks I ran: Ruff lint, Ruff format check and mypy strict pass; the backend suite has 424 passed (Taste 6 included); `alembic heads` shows the single head `0002`, and `upgrade head` and `alembic check` ran cleanly on a temporary database. I applied 4 more deliberate faults (stale details returned after a failed refresh, a 404 that keeps the row, a 404 that deletes every Movie row, a failed refresh that renews `fetched_at`), and each made at least one test fail. The 17 faults of the previous run still apply to the unchanged code.
Changes since the previous run: `get_movie` no longer returns stale details after a failed refresh, and a provider 404 deletes the stored row of that Movie.
- 10.1: **COVERS** at adapter level, unchanged.
- 10.2: **PARTLY**. The adapter and the catalog raise `ProviderUnavailable` for every necessary request that fails, and the two endpoints answer the exact 503 body. New: `test_req_10_2_stale_details_are_not_returned_when_the_refresh_fails` (at 30, 100 and 150 days) and `test_req_10_2_fresh_details_are_served_during_an_outage_without_a_provider_request`. Missing: the Onboarding, Rating and recommendation endpoints (tasks 7, 8).
- 10.4: **COVERS** at adapter level, unchanged.
- 11.3: **PARTLY**, unchanged: the two endpoints' error bodies and headers are checked. The full scan is task 11.4.
- 11.7: **PARTLY**, unchanged.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 17:09, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.2`

```
taste-profile-and-recommendations task 3.2: PASS
3 passed, 0 failed, 0 missing, 0 deferred
  passed   6.8  backend/tests/integration/test_movie_catalog.py::test_req_6_8_an_unknown_id_is_none_and_nothing_is_stored, backend/tests/integration/test_movie_catalog.py::test_req_6_8_ensure_movie_raises_the_404_movie_not_found_error, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_6_8_a_provider_404_for_a_cached_movie_removes_its_details, backend/tests/integration/test_movie_catalog.py::test_req_6_8_after_a_bypass_404_a_fresh_cached_row_can_no_longer_be_served, backend/tests/integration/test_movie_catalog.py::test_req_6_8_a_cached_list_with_a_removed_movie_is_fetched_again, backend/tests/integration/test_movie_catalog.py::test_a_provider_404_keeps_users_and_sessions_and_the_other_movies, backend/tests/integration/test_movie_catalog.py::test_an_outage_is_not_a_404_and_keeps_the_stored_row
           requirement: [W] IF the Movie ID is unknown to the Movie Data Provider THEN THE system SHALL reject the Rating with status 404 and code `MOVIE_NOT_FOUND` and SHALL NOT store it.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_fresh_details_are_served_during_an_outage_without_a_provider_request, backend/tests/integration/test_movie_catalog.py::test_req_10_2_stale_details_are_not_returned_when_the_refresh_fails, backend/tests/integration/test_movie_catalog.py::test_an_outage_is_not_a_404_and_keeps_the_stored_row, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.3  backend/tests/integration/test_movies_api.py::test_req_10_3_startup_and_sign_in_state_need_no_provider
           requirement: [X] WHILE the Movie Data Provider is unavailable WHEN a user registers, signs in, signs out or deletes an account THE system SHALL complete the request successfully with the same response as when the Movie Data Provider is available.
```
### Agent review
Same checks as in the 3.1 review of this run (424 passed).
- 6.8: **PARTLY**. New: `test_req_6_8_a_provider_404_for_a_cached_movie_removes_its_details` (bypass lookup and stale refresh), `test_req_6_8_after_a_bypass_404_a_fresh_cached_row_can_no_longer_be_served`, `test_req_6_8_a_cached_list_with_a_removed_movie_is_fetched_again`, `test_a_provider_404_keeps_users_and_sessions_and_the_other_movies` and `test_an_outage_is_not_a_404_and_keeps_the_stored_row`. Together with the earlier tests they show that only a definitive 404 gives `None`, that the obsolete row is then gone, and that nothing else is touched. Missing: the Rating endpoint that rejects the Rating and the absence of any Rating row (task 7.1). Ratings have no table yet, so "Ratings are preserved" is shown only for the `users` table and the other Movie rows.
- 10.2: **COVERS** for the endpoints that exist, as in the previous run, and now also for details: a failed refresh raises instead of returning stale details. The other endpoints that call the catalog come with tasks 7 and 8.
- 10.3: **PARTLY**, explicitly. `test_req_10_3_startup_and_sign_in_state_need_no_provider` shows only that app startup and Actor resolution make no provider call. Registration, sign-in and sign-out must be tested with a failing provider in Taste task 5 (5.1, 5.4), and account deletion in Taste task 10. Those tasks are not part of this change, and this criterion is not complete until they are done.
These verdicts are the agent's judgment and need a team member's review in the pull request.
## 2027-01-02 17:09, commit 85c8ea6 with uncommitted changes
`check_task.py task taste 3.3`

```
taste-profile-and-recommendations task 3.3: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   5.10  backend/tests/integration/test_movie_catalog.py::test_adult_movies_are_in_no_list_the_catalog_serves, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT show in Onboarding a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   8.10  backend/tests/integration/test_movie_catalog.py::test_adult_movies_are_in_no_list_the_catalog_serves, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list, backend/tests/unit/test_providers_fake.py::test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list, backend/tests/unit/test_providers_tmdb.py::test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it
           requirement: [U] THE system SHALL NOT include in Personal Recommendations a Movie marked as adult by the Movie Data Provider (BR-21).
  passed   10.1  backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_call_succeeds_on_the_last_allowed_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_a_retry_repeats_the_same_request, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds
           requirement: [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
  passed   10.2  backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_failing_list_call_raises_and_stores_nothing, backend/tests/integration/test_movie_catalog.py::test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_fresh_cached_list_is_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_10_2_a_stale_list_is_not_served_during_an_outage, backend/tests/integration/test_movie_catalog.py::test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found, backend/tests/integration/test_movie_catalog.py::test_req_10_2_fresh_details_are_served_during_an_outage_without_a_provider_request, backend/tests/integration/test_movie_catalog.py::test_req_10_2_stale_details_are_not_returned_when_the_refresh_fails, backend/tests/integration/test_movie_catalog.py::test_an_outage_is_not_a_404_and_keeps_the_stored_row, backend/tests/integration/test_movie_catalog.py::test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable, backend/tests/integration/test_movies_api.py::test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list, backend/tests/integration/test_movies_api.py::test_req_10_2_a_timeout_after_the_retries_gives_503, backend/tests/integration/test_movies_api.py::test_req_10_2_503_does_not_leak_provider_details_or_the_token, backend/tests/integration/test_movies_api.py::test_a_failure_is_not_cached_and_the_next_request_can_succeed, backend/tests/unit/test_providers_fake.py::test_recommendations_and_similar_for_an_unknown_id_are_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_response_without_a_result_list_is_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_malformed_json_is_unavailable_without_retry, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_empty_body_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_for_a_different_movie_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_with_an_unusable_id_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_only_http_404_gives_none_from_get_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_429_is_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_get_movie_means_unknown_id, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_http_404_on_any_other_call_is_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_other_client_errors_are_unavailable_and_not_retried, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_http_5xx_is_retried_twice_then_unavailable, backend/tests/unit/test_providers_tmdb.py::test_req_10_1_timeouts_and_connection_errors_are_retried_twice
           requirement: [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
  passed   10.4  backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_items_without_id_or_title_are_dropped, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_missing_optional_fields_are_allowed, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_list_item_is_normalized_to_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_are_normalized_and_bad_genres_are_ignored, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_details_without_optional_fields_still_give_a_movie, backend/tests/unit/test_providers_tmdb.py::test_req_10_2_details_without_required_fields_are_unreadable, backend/tests/unit/test_providers_tmdb.py::test_req_10_4_genres_without_id_or_name_are_dropped
           requirement: [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.
```
### Agent review
Same checks as in the 3.1 review of this run (424 passed). Verdicts for 5.10 and 8.10 are PARTLY as in the previous run (adapter, catalog and search API only; the Onboarding endpoint is task 7.2 and the candidate pool is task 8.2), and 10.1, 10.2 and 10.4 are as in the 3.1 and 3.2 reviews. D-71 (direct lookup of adult titles) stays open and Proposed.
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

## 2027-01-02 18:07, commit 4e0ea97 with uncommitted changes
`check_task.py task rooms 1`

```
movie-night-rooms task 1: PARTIAL
5 passed, 0 failed, 0 missing, 2 deferred
  passed   1.2  backend/tests/integration/test_room_codes.py::test_req_1_2_the_generator_draws_every_character_with_secrets_choice
           requirement: [U] THE system SHALL generate every Room Code from a cryptographically secure random source.
  deferred 1.3  still open in task 3.1, 3.4
           requirement: [U] THE system SHALL give each Room exactly one Host (BR-20).
  passed   1.7  backend/tests/integration/test_room_codes.py::test_req_1_7_every_generated_code_has_6_characters_from_the_alphabet
           requirement: [U] THE system SHALL give every Room Code exactly [6] characters (BR-12).
  passed   1.8  backend/tests/integration/test_room_codes.py::test_req_1_8_a_code_already_used_by_a_room_is_drawn_again
           requirement: [U] THE system SHALL give every Room Code a value not used by any active Room (BR-12).
  passed   2.12  backend/tests/integration/test_room_codes.py::test_req_2_12_matching_ignores_case_and_surrounding_spaces, backend/tests/integration/test_room_codes.py::test_req_2_12_a_malformed_code_gives_none, backend/tests/integration/test_room_codes.py::test_req_2_12_non_ascii_input_is_malformed, backend/tests/integration/test_room_codes.py::test_req_2_12_matching_finds_the_stored_room_in_every_spelling
           requirement: [U] THE system SHALL compare Room Codes by Matching.
  deferred 5.1  still open in task 6
           requirement: [E] WHEN a Room has had no Activity for [24] hours THE system SHALL delete the Room, its Participants, Guest data, Session Preferences and Votes, and SHALL stop accepting its Room Code (BR-16).
  passed   7.4  backend/tests/integration/test_room_codes.py::test_req_7_4_a_code_carries_at_least_30_bits
           requirement: Security. [U] THE system SHALL generate Room Codes with at least 30 bits of entropy ([6] characters from an alphabet of at least 32 symbols).
```
### Agent review
I read each citing test. I also ran 7 temporary mutations of `room_codes.py` (each restored afterwards, file hash checked, full checks run again): `secrets.choice` replaced by `random.choice`, the database lookup removed, `CODE_LENGTH` 6 to 5, an alphabet symbol replaced by `I`, and no non-ASCII check, `strip()` instead of `strip(" ")`, and one redraw fewer. Each made at least one test fail.
- 1.2: **COVERS.** A spy replaces `secrets.choice` before the generator is built and must see exactly 6 calls, each with the 32-symbol alphabet. Replacing the source with `random.choice` fails 2 tests. The test cannot show that a caller never passes its own `choice`; no caller does.
- 1.7: **COVERS.** 500 generated codes each have 6 characters, all from the alphabet. Setting the length to 5 fails 6 tests.
- 1.8: **COVERS** the generator. With two Rooms already holding the first two scripted draws, it returns the third, and all three stored codes differ. Removing the lookup fails 3 tests. The whole of "no two active Rooms" (the unique index together with `create_room`) is left to task 3.4.
- 2.12: **PARTLY.** Four tests check case, surrounding spaces, malformed and non-ASCII input ("ſ", "ß"), and a lookup of a stored Room in every spelling. Each rule fails when broken. No code calls `match_room_code` yet, so that the join and the Room view use it is left to tasks 3.2 and 3.4.
- 7.4: **COVERS.** The test computes the entropy from the real alphabet and length and requires 30 bits. It is a check of constants. Generated codes are checked against the same constants by the 1.7 test.
- 1.3 and 5.1 are deferred, so they get no verdict. Task 1.1 cites 1.3 and 5.1 in `tasks.md`, but no Room table test cites them: the one-Host index gives "at most one Host" only, and expiry is task 6.
- The schema tests (`test_room_tables.py`, `test_migration_0003.py`) cite no criterion, so the script does not count them. They cover the keys, the CHECK names, the cascades and the user-deletion failure of D-93 to D-95.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 18:24, commit 4e0ea97 with uncommitted changes
`check_task.py task taste 5.1`

```
taste-profile-and-recommendations task 5.1: PARTIAL
15 passed, 0 failed, 0 missing, 1 deferred
  passed   1.1  backend/tests/integration/test_register.py::test_req_1_1_registration_creates_the_user_and_signs_them_in
           requirement: [E] WHEN a visitor submits a display name, an email address and a password that all pass validation THE system SHALL create a Registered User and sign them in.
  passed   1.2  backend/tests/integration/test_register.py::test_req_1_2_display_name_of_1_to_40_characters_is_accepted, backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected
           requirement: [U] THE system SHALL accept a display name of 1 to 40 characters.
  passed   1.3  backend/tests/integration/test_account_secrets.py::test_req_9_4_no_secrets_in_responses_or_logs, backend/tests/integration/test_register.py::test_req_1_3_only_an_argon2id_hash_of_the_password_is_stored, backend/tests/integration/test_register.py::test_req_1_3_production_hasher_settings, backend/tests/unit/test_passwords.py::test_production_settings_hash_with_argon2id_rfc9106_low_memory
           requirement: [U] THE system SHALL store only a salted hash of the password, created with argon2id or bcrypt, and SHALL NOT store or log the plain password (security-privacy.md).
  deferred 1.4  still open in task 5.3, 5.4
           requirement: [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
  passed   1.5  backend/tests/integration/test_register.py::test_req_1_5_already_registered_email_gets_email_taken, backend/tests/integration/test_register.py::test_req_1_5_parallel_registrations_give_one_account_and_one_email_taken
           requirement: [W] IF the email address is already registered THEN THE system SHALL reject the request with status 409 and code `EMAIL_TAKEN` and SHALL NOT create an account.
  passed   1.6  backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected, backend/tests/integration/test_register.py::test_req_1_6_invalid_field_gets_invalid_input_naming_the_field, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [W] IF the display name, email or password fails the rule in 1.2, 1.8 or 1.9 THEN THE system SHALL reject the request with status 400 and code `INVALID_INPUT`, identifying the failing field.
  passed   1.7  backend/tests/integration/test_register.py::test_req_1_7_unknown_field_gets_invalid_input
           requirement: [W] IF the request contains a field that is not part of the registration form THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
  passed   1.8  backend/tests/integration/test_register.py::test_req_1_8_syntactically_valid_email_is_accepted, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [U] THE system SHALL accept an email address only if it is syntactically valid.
  passed   1.9  backend/tests/integration/test_register.py::test_req_1_9_password_needs_at_least_8_characters
           requirement: [U] THE system SHALL accept a password only if it has at least [8] characters.
  passed   2.1  backend/tests/integration/test_sign_in.py::test_req_2_1_correct_credentials_start_a_session_in_a_secure_cookie, backend/tests/integration/test_sign_in.py::test_req_2_1_email_letter_case_does_not_matter
           requirement: [E] WHEN a Registered User submits a correct email and password THE system SHALL start a Session and set it in a cookie with `httpOnly` and `SameSite=Lax`.
  passed   2.2  backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access
           requirement: [E] WHEN a signed-in user signs out THE system SHALL end the Session so the cookie no longer grants access.
  passed   2.3  backend/tests/integration/test_sign_in.py::test_req_2_3_unknown_email_and_wrong_password_get_the_same_answer
           requirement: [W] IF the email is unknown or the password is wrong THEN THE system SHALL respond with status 401 and code `INVALID_CREDENTIALS`, using the same message for both cases.
  passed   2.4  backend/tests/integration/test_auth.py::test_req_2_4_request_without_session_gets_not_signed_in, backend/tests/integration/test_auth.py::test_req_2_4_unknown_session_token_gets_not_signed_in, backend/tests/integration/test_sign_in.py::test_req_2_4_registered_user_endpoints_without_session_get_not_signed_in
           requirement: [W] IF a request to a Registered-User-only endpoint carries no valid Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   2.5  backend/tests/integration/test_sign_in.py::test_req_2_5_sixth_attempt_after_five_failures_gets_too_many_attempts, backend/tests/integration/test_sign_in.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/integration/test_sign_in.py::test_req_2_5_refused_attempts_do_not_extend_the_block, backend/tests/integration/test_sign_in.py::test_req_2_5_success_does_not_reset_earlier_failures, backend/tests/integration/test_sign_in.py::test_req_2_5_all_spellings_of_one_email_share_one_counter, backend/tests/integration/test_sign_in.py::test_req_2_5_unknown_emails_are_limited_too, backend/tests/integration/test_sign_in.py::test_req_2_5_parallel_wrong_attempts_reach_at_most_five_checks, backend/tests/integration/test_sign_in.py::test_req_2_5_an_unexpected_error_is_not_counted_as_a_failure, backend/tests/unit/test_rate_limit.py::test_req_2_5_sixth_attempt_is_blocked_after_five_failures, backend/tests/unit/test_rate_limit.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/unit/test_rate_limit.py::test_req_2_5_failures_older_than_the_window_do_not_count, backend/tests/unit/test_rate_limit.py::test_req_2_5_checking_a_blocked_key_does_not_extend_the_block, backend/tests/unit/test_rate_limit.py::test_req_2_5_try_begin_counts_the_attempt_and_refuses_the_sixth, backend/tests/unit/test_rate_limit.py::test_req_2_5_refused_try_begin_records_nothing, backend/tests/unit/test_rate_limit.py::test_req_2_5_parallel_try_begin_gives_exactly_five_tickets
           requirement: [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
  passed   2.6  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [U] THE system SHALL end every Session at sign-out or [7] days after it started, whichever comes first.
  passed   2.7  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [W] IF a request carries a Session that started more than [7] days ago THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
```

### Agent review

- 1.1: **COVERS.** Registering answers 201 with the new user, and the returned cookie opens `GET /api/me`.
- 1.2: **COVERS.** 1 and 40 characters are accepted, including after trimming spaces; an empty name, spaces only and 41 characters get 400 and create no user.
- 1.3: **COVERS.** The stored hash is argon2id and does not contain the password. One test uses the production hasher (m=65536, t=3, p=4), and the log test finds no password in DEBUG logs.
- 1.4: no verdict, because no test cites it. The registration text belongs to the screen (task 5.3). 5.4 also lists 1.4 in `tasks.md`, so 5.4 will stay PARTIAL until 5.3 is done.
- 1.5: **COVERS.** A second registration, also in other letter case or with spaces, gets 409 `EMAIL_TAKEN` with one row. Two parallel registrations give one 201 and one 409, never a 500.
- 1.6: **COVERS.** Each invalid field gets 400 `INVALID_INPUT`, and the message names that field without repeating the value.
- 1.7: **COVERS.** An unknown field gets 400 and no user is created.
- 1.8: **COVERS** for syntax: valid and invalid addresses are tested, and no DNS lookup is made (`check_deliverability=False`).
- 1.9: **COVERS.** 7 characters are rejected and 8 accepted.
- 2.1: **COVERS.** Sign-in answers 200, sets `mm_session` with `HttpOnly`, `SameSite=lax` and `Path=/`, and the cookie works.
- 2.2: **COVERS.** After sign-out, the old token gets 401 on `/api/me` and on sign-out, and its Session row is gone.
- 2.3: **COVERS.** Unknown email and wrong password give identical bodies and one argon2 verification each. Skipping the dummy verification made this test fail. Timing is checked by counting verifications, not by measuring time.
- 2.4: **COVERS** for every Registered-User-only endpoint that exists now (`/api/me`, the notice and sign-out). Later endpoints test it in their own tasks.
- 2.5: **COVERS.** Through the sign-in endpoint: the 6th attempt gets 429 without a password check; the block ends after exactly 10 minutes; 429s do not extend it; success does not reset earlier failures; all spellings of an email share one counter; 20 parallel attempts reach at most 5 checks; an unexpected error is not counted. Making `try_begin` record nothing made 12 tests fail.
- 2.6: **COVERS.** Sign-out ends the Session, and a Session ends more than 7 days after it started.
- 2.7: **COVERS.** Valid at exactly 7 days on `/api/me`, 401 one second later.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 18:24, commit 4e0ea97 with uncommitted changes
`check_task.py task taste 5.2`

```
taste-profile-and-recommendations task 5.2: PARTIAL
1 passed, 0 failed, 0 missing, 4 deferred
  passed   4.1  backend/tests/integration/test_me.py::test_req_4_1_new_user_has_not_acknowledged_the_notice, backend/tests/integration/test_me.py::test_req_4_1_acknowledging_the_notice_is_recorded
           requirement: [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
  deferred 4.2  still open in task 5.4, 7.1
           requirement: [W] IF a Rating is submitted before the notice is acknowledged THEN THE system SHALL reject it with status 409 and code `NOTICE_NOT_ACKNOWLEDGED`.
  deferred 4.3  still open in task 5.3, 5.4
           requirement: [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
  deferred 4.4  still open in task 5.3, 5.4
           requirement: [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).
  deferred 5.1  still open in task 7.2, 7.4, 11.1
           requirement: [E] WHEN a Registered User whose Taste Profile is not initialized opens the app after sign-in THE system SHALL start Onboarding, or resume it, showing Movies one at a time with title, year, poster and genres, continuing from the Movies not yet shown to that user, in Onboarding rounds of [20] Movies.
```

### Agent review

- 4.1: **PARTLY.** The backend part is covered: a new user gets `notice_acknowledged: false`, and after `POST /api/me/privacy-notice` the status is `true` and the time is stored. Missing: showing the notice (task 5.3) and accepting no Rating before it (task 7.1).
- 4.2: no verdict. Deferred to task 7.1, where `RatingService` answers 409 `NOTICE_NOT_ACKNOWLEDGED` while `notice_acknowledged_at` is null.
- 4.3, 4.4: no verdict. The notice text belongs to the screen (task 5.3).
- 5.1: no verdict. Starting Onboarding needs the initialization status, which comes with Ratings (tasks 7.2 and 7.4).

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 18:24, commit 4e0ea97 with uncommitted changes
`check_task.py task taste 5.4`

```
taste-profile-and-recommendations task 5.4: PARTIAL
16 passed, 0 failed, 0 missing, 4 deferred
  passed   1.1  backend/tests/integration/test_register.py::test_req_1_1_registration_creates_the_user_and_signs_them_in
           requirement: [E] WHEN a visitor submits a display name, an email address and a password that all pass validation THE system SHALL create a Registered User and sign them in.
  passed   1.2  backend/tests/integration/test_register.py::test_req_1_2_display_name_of_1_to_40_characters_is_accepted, backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected
           requirement: [U] THE system SHALL accept a display name of 1 to 40 characters.
  passed   1.3  backend/tests/integration/test_account_secrets.py::test_req_9_4_no_secrets_in_responses_or_logs, backend/tests/integration/test_register.py::test_req_1_3_only_an_argon2id_hash_of_the_password_is_stored, backend/tests/integration/test_register.py::test_req_1_3_production_hasher_settings, backend/tests/unit/test_passwords.py::test_production_settings_hash_with_argon2id_rfc9106_low_memory
           requirement: [U] THE system SHALL store only a salted hash of the password, created with argon2id or bcrypt, and SHALL NOT store or log the plain password (security-privacy.md).
  deferred 1.4  still open in task 5.1, 5.3
           requirement: [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
  passed   1.5  backend/tests/integration/test_register.py::test_req_1_5_already_registered_email_gets_email_taken, backend/tests/integration/test_register.py::test_req_1_5_parallel_registrations_give_one_account_and_one_email_taken
           requirement: [W] IF the email address is already registered THEN THE system SHALL reject the request with status 409 and code `EMAIL_TAKEN` and SHALL NOT create an account.
  passed   1.6  backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected, backend/tests/integration/test_register.py::test_req_1_6_invalid_field_gets_invalid_input_naming_the_field, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [W] IF the display name, email or password fails the rule in 1.2, 1.8 or 1.9 THEN THE system SHALL reject the request with status 400 and code `INVALID_INPUT`, identifying the failing field.
  passed   1.7  backend/tests/integration/test_register.py::test_req_1_7_unknown_field_gets_invalid_input
           requirement: [W] IF the request contains a field that is not part of the registration form THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
  passed   1.8  backend/tests/integration/test_register.py::test_req_1_8_syntactically_valid_email_is_accepted, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [U] THE system SHALL accept an email address only if it is syntactically valid.
  passed   1.9  backend/tests/integration/test_register.py::test_req_1_9_password_needs_at_least_8_characters
           requirement: [U] THE system SHALL accept a password only if it has at least [8] characters.
  passed   2.1  backend/tests/integration/test_sign_in.py::test_req_2_1_correct_credentials_start_a_session_in_a_secure_cookie, backend/tests/integration/test_sign_in.py::test_req_2_1_email_letter_case_does_not_matter
           requirement: [E] WHEN a Registered User submits a correct email and password THE system SHALL start a Session and set it in a cookie with `httpOnly` and `SameSite=Lax`.
  passed   2.2  backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access
           requirement: [E] WHEN a signed-in user signs out THE system SHALL end the Session so the cookie no longer grants access.
  passed   2.3  backend/tests/integration/test_sign_in.py::test_req_2_3_unknown_email_and_wrong_password_get_the_same_answer
           requirement: [W] IF the email is unknown or the password is wrong THEN THE system SHALL respond with status 401 and code `INVALID_CREDENTIALS`, using the same message for both cases.
  passed   2.4  backend/tests/integration/test_auth.py::test_req_2_4_request_without_session_gets_not_signed_in, backend/tests/integration/test_auth.py::test_req_2_4_unknown_session_token_gets_not_signed_in, backend/tests/integration/test_sign_in.py::test_req_2_4_registered_user_endpoints_without_session_get_not_signed_in
           requirement: [W] IF a request to a Registered-User-only endpoint carries no valid Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   2.5  backend/tests/integration/test_sign_in.py::test_req_2_5_sixth_attempt_after_five_failures_gets_too_many_attempts, backend/tests/integration/test_sign_in.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/integration/test_sign_in.py::test_req_2_5_refused_attempts_do_not_extend_the_block, backend/tests/integration/test_sign_in.py::test_req_2_5_success_does_not_reset_earlier_failures, backend/tests/integration/test_sign_in.py::test_req_2_5_all_spellings_of_one_email_share_one_counter, backend/tests/integration/test_sign_in.py::test_req_2_5_unknown_emails_are_limited_too, backend/tests/integration/test_sign_in.py::test_req_2_5_parallel_wrong_attempts_reach_at_most_five_checks, backend/tests/integration/test_sign_in.py::test_req_2_5_an_unexpected_error_is_not_counted_as_a_failure, backend/tests/unit/test_rate_limit.py::test_req_2_5_sixth_attempt_is_blocked_after_five_failures, backend/tests/unit/test_rate_limit.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/unit/test_rate_limit.py::test_req_2_5_failures_older_than_the_window_do_not_count, backend/tests/unit/test_rate_limit.py::test_req_2_5_checking_a_blocked_key_does_not_extend_the_block, backend/tests/unit/test_rate_limit.py::test_req_2_5_try_begin_counts_the_attempt_and_refuses_the_sixth, backend/tests/unit/test_rate_limit.py::test_req_2_5_refused_try_begin_records_nothing, backend/tests/unit/test_rate_limit.py::test_req_2_5_parallel_try_begin_gives_exactly_five_tickets
           requirement: [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
  passed   2.6  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [U] THE system SHALL end every Session at sign-out or [7] days after it started, whichever comes first.
  passed   2.7  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [W] IF a request carries a Session that started more than [7] days ago THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   4.1  backend/tests/integration/test_me.py::test_req_4_1_new_user_has_not_acknowledged_the_notice, backend/tests/integration/test_me.py::test_req_4_1_acknowledging_the_notice_is_recorded
           requirement: [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
  deferred 4.2  still open in task 5.2, 7.1
           requirement: [W] IF a Rating is submitted before the notice is acknowledged THEN THE system SHALL reject it with status 409 and code `NOTICE_NOT_ACKNOWLEDGED`.
  deferred 4.3  still open in task 5.2, 5.3
           requirement: [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
  deferred 4.4  still open in task 5.2, 5.3
           requirement: [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).
```

### Agent review

5.4 is the test task for 5.1 and 5.2, so the verdicts for 1.1 to 1.9, 2.1 to 2.7 and 4.1 to 4.4 are the ones in the 5.1 and 5.2 reviews above. The script lists 1.4, 4.3 and 4.4 as deferred to task 5.3 (screens) and 4.2 to task 7.1. No test cites them, and no citation was added to make them pass. The checks for 9.4 (no secrets in logs or response bodies), 10.3 (accounts while the provider is down) and 9.3 (a Guest on `/api/me`) are also in 5.4's tests, but these tasks do not list those criteria:

- 9.4: **PARTLY.** All account flows run with DEBUG logging, including SQLAlchemy's. The log shows the SQL and contains no email, password, hash or token, and no response body contains a password, hash or token. Removing `hide_parameters` made this test fail. Missing: Rating values (task 11.4).
- 10.3: **PARTLY.** Register, sign-in and sign-out give the same responses with a failing and a working provider, and make no provider call. Missing: account deletion (task 10).
- 9.3: **PARTLY.** A Guest gets 403 `GUEST_NOT_ALLOWED` on `/api/me` and the notice. Missing: Ratings and Taste Profile (task 8.4).

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 18:36, commit 1793954 with uncommitted changes
`check_task.py task rooms 2`

```
movie-night-rooms task 2: PARTIAL
5 passed, 0 failed, 0 missing, 2 deferred
  passed   4.4  backend/tests/integration/test_room_guard.py::test_participants_pass_and_others_are_rejected, backend/tests/integration/test_room_guard.py::test_a_participant_removed_after_the_actor_was_read_is_not_a_participant
           requirement: [W] IF a user who is not a Participant of the Room asks to read or change it THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT` (BR-19).
  passed   4.5  backend/tests/integration/test_room_guard.py::test_participants_pass_and_others_are_rejected
           requirement: [W] IF a request to read or change a Room carries neither a Session nor a Guest token THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   4.6  backend/tests/integration/test_room_guard.py::test_participants_pass_and_others_are_rejected
           requirement: [W] IF a Guest token issued for one Room is used on another Room THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT`.
  passed   4.8  backend/tests/integration/test_room_guard.py::test_a_guest_token_on_an_account_endpoint_gets_guest_not_allowed
           requirement: [W] IF a Guest token is used on an account feature other than rating (see 4.7) THEN THE system SHALL respond with status 403 and code `GUEST_NOT_ALLOWED`.
  deferred 5.2  still open in task 6
           requirement: [U] THE system SHALL count Activity as defined in the glossary and SHALL NOT count read-only views.
  passed   5.3  backend/tests/integration/test_room_guard.py::test_closed_wins_over_every_other_state_check, backend/tests/integration/test_room_guard.py::test_a_closed_room_can_still_be_read
           requirement: [S] WHILE a Room is in state `closed` THE system SHALL allow reading and SHALL reject every change with the response defined in `group-recommendations-and-voting 5.9`.
  deferred 7.3  still open in task 8.2
           requirement: Security. [U] THE system SHALL enforce every Room permission on the server. For every Host-only and Participant-only endpoint, an automated negative test SHALL show that an unauthorized request is rejected.
```

### Agent review
I read each citing test. I also broke the code on purpose in three places, and restored it after each one (the full suite passed again afterwards): (a) the `ROOM_CLOSED` check (step 6) switched off, which fails 6 tests in `test_room_guard.py`; (b) `check` made to trust the Guest pairs of the Actor instead of loading the Participant again, which fails the removed-Participant test; (c) `ActivityTracker` reading the Room back without refreshing the loaded object, which fails the "new values" test. The criteria below are checked on test-only routes, because no real Room endpoint exists yet.
- 4.4: **PARTLY.** A registered non-Participant gets 403 `NOT_A_PARTICIPANT` for a read and for a change, and a Participant removed after the Actor was read also gets it. Missing: the real Room endpoints (tasks 3 to 5), where 7.3 and task 8.2 repeat this per endpoint.
- 4.5: **PARTLY.** A request without Session or Guest cookie gets 401 `NOT_SIGNED_IN` for a read and a change, and 401 comes before the 404 of an unknown code. Missing: the real endpoints.
- 4.6: **PARTLY.** A real Guest token of Room B on Room A gives 403 `NOT_A_PARTICIPANT` for a read and a change. Missing: the real endpoints.
- 4.8: **PARTLY.** A real Guest row and cookie on a test-only account route, resolved by the real lookup, give 403 `GUEST_NOT_ALLOWED`. Missing: the real account endpoints, which come with `taste-profile-and-recommendations`.
- 5.3: **PARTLY.** Every Participant type can read a closed Room, and a change gets 409 `ROOM_CLOSED` whatever else is wrong (`HOST_ONLY`, `FORBIDDEN`, `ROOM_NOT_COLLECTING`, all three together). Switching step 6 off fails 6 tests. Missing: the real endpoints, including joining (`movie-night-rooms` 2.4 and 2.11 are answered before step 6 there).
- 5.2 and 7.3 are deferred, so they get no verdict. The tracker and guard tests (no write statements from the guard, unchanged `version` and `last_activity_at` after a read or a rejected change) prepare 5.2, but real Activity exists only in later tasks. Task 8.2 covers every real endpoint for 7.3.
- Not counted by the script, but checked: the 24-hour boundary and the identical 404 for malformed, unknown and expired codes (tests cite 5.4, which task 6 owns), the tracker's fresh `access.room`, the write lock held after the guard, and no Guest token or display name in logs or responses.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 18:41, commit 1db79f8 with uncommitted changes
`check_task.py task rooms 2`

```
movie-night-rooms task 2: PARTIAL
5 passed, 0 failed, 0 missing, 2 deferred
  passed   4.4  backend/tests/integration/test_room_guard.py::test_participants_pass_and_others_are_rejected, backend/tests/integration/test_room_guard.py::test_a_participant_removed_after_the_actor_was_read_is_not_a_participant
           requirement: [W] IF a user who is not a Participant of the Room asks to read or change it THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT` (BR-19).
  passed   4.5  backend/tests/integration/test_room_guard.py::test_participants_pass_and_others_are_rejected
           requirement: [W] IF a request to read or change a Room carries neither a Session nor a Guest token THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   4.6  backend/tests/integration/test_room_guard.py::test_participants_pass_and_others_are_rejected
           requirement: [W] IF a Guest token issued for one Room is used on another Room THEN THE system SHALL respond with status 403 and code `NOT_A_PARTICIPANT`.
  passed   4.8  backend/tests/integration/test_room_guard.py::test_a_guest_token_on_an_account_endpoint_gets_guest_not_allowed
           requirement: [W] IF a Guest token is used on an account feature other than rating (see 4.7) THEN THE system SHALL respond with status 403 and code `GUEST_NOT_ALLOWED`.
  deferred 5.2  still open in task 6
           requirement: [U] THE system SHALL count Activity as defined in the glossary and SHALL NOT count read-only views.
  passed   5.3  backend/tests/integration/test_room_guard.py::test_closed_wins_over_every_other_state_check, backend/tests/integration/test_room_guard.py::test_a_closed_room_can_still_be_read
           requirement: [S] WHILE a Room is in state `closed` THE system SHALL allow reading and SHALL reject every change with the response defined in `group-recommendations-and-voting 5.9`.
  deferred 7.3  still open in task 8.2
           requirement: Security. [U] THE system SHALL enforce every Room permission on the server. For every Host-only and Participant-only endpoint, an automated negative test SHALL show that an unauthorized request is rejected.
```

### Agent review
Run again after merging `origin/main` with the accounts API (taste 5.1, 5.2). The result is the same as the run before the merge: the same five criteria pass and 5.2 and 7.3 stay deferred. The verdicts of the earlier rooms 2 review still apply (PARTLY for 4.4, 4.5, 4.6, 4.8 and 5.3, because the real Room endpoints do not exist yet). The full suite passes with the real sign-in code (652 tests), so the Guest lookup works together with the new accounts API.
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 19:20, commit ddb6dec with uncommitted changes
`check_task.py task rooms 3.1`

```
movie-night-rooms task 3.1: PASS
5 passed, 0 failed, 0 missing, 0 deferred
  passed   1.1  backend/tests/integration/test_rooms_create.py::test_req_1_1_a_registered_user_creates_a_collecting_room_and_becomes_its_host
           requirement: [E] WHEN a signed-in Registered User creates a Room THE system SHALL create a Room in state `collecting`, make the user its only Host and a Participant, and return the Room Code.
  passed   1.3  backend/tests/integration/test_rooms_create.py::test_req_1_3_every_room_has_exactly_one_host_also_after_others_join, backend/tests/integration/test_rooms_join_properties.py::test_property_4_every_room_keeps_exactly_one_host_through_any_sequence
           requirement: [U] THE system SHALL give each Room exactly one Host (BR-20).
  passed   1.4  backend/tests/integration/test_rooms_create.py::test_req_1_4_a_guest_cannot_create_a_room
           requirement: [W] IF a Guest tries to create a Room THEN THE system SHALL reject it with status 403 and code `GUEST_CANNOT_CREATE_ROOM` and SHALL NOT create a Room.
  passed   1.5  backend/tests/integration/test_rooms_create.py::test_req_1_5_a_request_without_a_valid_session_is_not_signed_in, backend/tests/integration/test_rooms_create.py::test_req_1_5_a_user_deleted_after_the_session_was_read_gets_401_not_500
           requirement: [W] IF a request to create a Room carries no valid Session or Guest token THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   1.6  backend/tests/integration/test_rooms_create.py::test_req_1_6_an_unknown_field_gives_400_before_401_or_403, backend/tests/integration/test_rooms_create.py::test_req_1_6_a_body_that_is_not_json_gives_400_and_an_empty_object_is_allowed
           requirement: [W] IF a request to create a Room includes a field that is not part of the request THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
```
### Agent review
Each criterion was compared with its citing tests. Extra evidence: a deliberate mutation test (see the 3.2 review) and one run through nginx with Docker Compose.
- 1.1: **COVERS.** 201 with exactly `code` and `participant_id`, code format, state `collecting`, `version` 1, both timestamps equal to the clock, one Participant with `is_host`, the account name, no Guest hash.
- 1.3: **COVERS.** Two Rooms of one user and joins by a Guest and a Registered User leave exactly one Host per Room. The Hypothesis state machine (Property 4) checks one Host per Room and at most 8 Participants after every step of random create, join, re-join and state sequences. Account deletion is not part of the sequences until task 7.
- 1.4: **COVERS.** A real Guest (joined through the API, cookie kept by the client) gets 403 `GUEST_CANNOT_CREATE_ROOM`, and the number of Rooms does not change.
- 1.5: **COVERS.** No cookie, a garbage Session and Guest cookie, and an expired Session all give 401 `NOT_SIGNED_IN` and create nothing. The user-deleted-after-resolution test (overridden Actor, because a real deletion also removes the Session) shows 401, not 500; it is a D-87 addition.
- 1.6: **COVERS.** Three actor types times three bodies (an unknown field, a join field, a list) all give 400 `INVALID_INPUT` before 401 or 403 and create nothing. Broken JSON gives 400 and `{}` is accepted.
- Also checked, not counted by the script: running out of code draws gives 500 with nothing written (1.8, D-95, D-87).
These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 19:20, commit ddb6dec with uncommitted changes
`check_task.py task rooms 3.2`

```
movie-night-rooms task 3.2: PARTIAL
13 passed, 0 failed, 0 missing, 1 deferred
  passed   2.1  backend/tests/integration/test_rooms_join.py::test_req_2_1_a_registered_user_joins_with_the_account_name_and_any_given_name_is_ignored, backend/tests/integration/test_rooms_join.py::test_req_2_1_a_new_join_is_activity_and_a_rejected_join_is_not
           requirement: [E] WHEN a signed-in Registered User submits a matching Room Code for a Room in state `collecting` with fewer than [8] Participants THE system SHALL add the user as a Participant.
  passed   2.2  backend/tests/integration/test_rooms_join.py::test_req_2_2_a_visitor_with_a_name_joins_as_a_guest_and_gets_a_guest_token_cookie, backend/tests/integration/test_rooms_join.py::test_req_2_2_the_guest_cookie_is_secure_when_configured, backend/tests/integration/test_rooms_join.py::test_req_2_6_the_eighth_participant_is_accepted
           requirement: [E] WHEN a visitor with no account submits a matching Room Code and a display name of 1 to 40 characters for such a Room THE system SHALL add them as a Guest Participant and issue a Guest token.
  passed   2.3  backend/tests/integration/test_rooms_join.py::test_req_2_3_a_guest_is_told_that_participation_is_temporary
           requirement: [E] WHEN a Guest joins THE system SHALL tell the Guest that guest participation is temporary and that their data is deleted with the Room.
  passed   2.4  backend/tests/integration/test_rooms_join.py::test_req_2_4_a_registered_participant_who_joins_again_gets_the_same_participation, backend/tests/integration/test_rooms_join.py::test_req_2_4_an_existing_participation_is_answered_before_the_full_and_state_checks, backend/tests/integration/test_rooms_join.py::test_a_repeated_join_of_a_registered_host_returns_the_host_participation, backend/tests/integration/test_rooms_join_concurrency.py::test_req_2_4_parallel_joins_of_one_registered_user_add_one_participant, backend/tests/integration/test_rooms_join_properties.py::test_req_2_4_and_2_11_property_5_repeated_joins_never_add_a_second_participant
           requirement: [E] WHEN a Registered User who is already a Participant submits the Room Code again THE system SHALL return the existing participation and SHALL NOT add a second Participant. This applies in every Room state and before the checks in 2.6 and 2.7.
  passed   2.5  backend/tests/integration/test_rooms_join.py::test_req_2_5_malformed_unknown_and_expired_codes_get_one_identical_answer, backend/tests/integration/test_rooms_join_properties.py::test_req_2_5_property_3_any_code_that_is_not_a_live_room_gets_one_identical_answer
           requirement: [W] IF the Room Code is malformed, unknown or belongs to an expired Room THEN THE system SHALL respond with status 404 and code `ROOM_NOT_FOUND` with one identical response for all three cases, so that the response does not reveal whether a code ever existed.
  passed   2.6  backend/tests/integration/test_rooms_join.py::test_req_2_6_a_full_room_rejects_the_next_join_and_adds_nobody, backend/tests/integration/test_rooms_join.py::test_req_2_6_the_eighth_participant_is_accepted, backend/tests/integration/test_rooms_join_concurrency.py::test_req_2_6_parallel_joins_never_exceed_eight_participants, backend/tests/integration/test_rooms_join_concurrency.py::test_req_2_6_parallel_registered_users_and_guests_share_the_eight_seats
           requirement: [W] WHILE a Room has [8] Participants, IF another user tries to join, THEN THE system SHALL reject the request with status 409 and code `ROOM_FULL` and SHALL NOT add the user (BR-13).
  passed   2.7  backend/tests/integration/test_rooms_join.py::test_req_2_7_a_room_that_is_voting_does_not_accept_new_participants
           requirement: [W] WHILE a Room is in state `voting` or `awaiting_host_choice`, IF a user who is not a Participant tries to join, THEN THE system SHALL reject the join with status 409 and code `ROOM_NOT_ACCEPTING_PARTICIPANTS`.
  passed   2.8  backend/tests/integration/test_rooms_join.py::test_req_2_8_an_invalid_guest_name_is_rejected_before_the_room_lookup, backend/tests/integration/test_rooms_join.py::test_req_2_8_a_missing_guest_name_is_rejected, backend/tests/integration/test_rooms_join.py::test_req_2_8_names_of_one_to_forty_characters_are_accepted_and_trimmed, backend/tests/integration/test_rooms_join.py::test_req_2_8_an_unknown_field_in_the_join_body_is_rejected, backend/tests/integration/test_rooms_join.py::test_req_2_8_a_guest_of_another_room_without_a_name_gets_400_and_cannot_probe_codes
           requirement: [W] IF a Guest's display name is empty or longer than 40 characters THEN THE system SHALL reject the join with status 400 and code `INVALID_INPUT`.
  passed   2.9  backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_the_twelfth_attempt_is_blocked_after_eleven_failures, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_the_block_also_stops_a_valid_join, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_every_join_answered_with_400_or_more_counts_as_a_failure, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_successful_and_repeated_joins_do_not_count, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_a_429_does_not_extend_the_block_and_the_oldest_failure_ends_it, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_the_limit_is_per_client_address, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_the_client_is_the_connection_address_not_a_forwarded_header, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_broken_json_counts_as_a_failure_and_the_429_still_comes_first, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_failures_made_of_broken_json_and_of_unknown_fields_block_a_valid_join, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_an_unexpected_server_error_is_not_counted, backend/tests/integration/test_rooms_join_rate_limit.py::test_req_2_9_only_join_is_limited
           requirement: [W] IF a Client makes more than [10] failed join attempts within 1 minute THEN THE system SHALL respond to that Client's further join attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the minute has passed.
  deferred 2.10  still open in task 3.3, 3.4, 5.2, 8.1
           requirement: [U] THE system SHALL render display names as plain text, never as HTML.
  passed   2.11  backend/tests/integration/test_rooms_join.py::test_req_2_11_a_guest_with_a_valid_token_who_joins_again_gets_the_same_participation, backend/tests/integration/test_rooms_join.py::test_req_2_11_a_given_name_is_ignored_and_a_full_or_voting_room_still_answers, backend/tests/integration/test_rooms_join_concurrency.py::test_req_2_11_parallel_joins_with_one_guest_token_add_one_participant, backend/tests/integration/test_rooms_join_properties.py::test_req_2_4_and_2_11_property_5_repeated_joins_never_add_a_second_participant
           requirement: [E] WHEN a Guest with a valid Guest token for the Room submits the Room Code again THE system SHALL return the existing participation and SHALL NOT add a second Participant. This applies in every Room state and before the checks in 2.6 and 2.7.
  passed   2.12  backend/tests/integration/test_room_codes.py::test_req_2_12_matching_ignores_case_and_surrounding_spaces, backend/tests/integration/test_room_codes.py::test_req_2_12_a_malformed_code_gives_none, backend/tests/integration/test_room_codes.py::test_req_2_12_non_ascii_input_is_malformed, backend/tests/integration/test_room_codes.py::test_req_2_12_matching_finds_the_stored_room_in_every_spelling, backend/tests/integration/test_rooms_join.py::test_req_2_12_codes_match_in_any_case_with_spaces_around_them, backend/tests/integration/test_rooms_join_properties.py::test_req_2_12_property_3_a_code_matches_in_any_case_with_spaces_around_it
           requirement: [U] THE system SHALL compare Room Codes by Matching.
  passed   2.13  backend/tests/integration/test_rooms_join.py::test_req_2_13_a_guest_name_equal_to_another_name_ignoring_case_is_taken, backend/tests/integration/test_rooms_join.py::test_req_2_13_the_name_is_stored_as_the_guest_typed_it, backend/tests/integration/test_rooms_join.py::test_req_2_13_only_a_guest_name_can_be_taken, backend/tests/integration/test_rooms_join_concurrency.py::test_req_2_13_parallel_guests_with_the_same_name_get_one_seat
           requirement: [W] IF a Guest's display name equals, ignoring case, another Participant's display name in the Room THEN THE system SHALL reject the join with status 409 and code `NAME_TAKEN`.
  passed   7.5  backend/tests/integration/test_room_guard.py::test_no_token_or_display_name_reaches_the_logs_or_the_responses, backend/tests/integration/test_rooms_guest_privacy.py::test_req_7_5_no_guest_name_or_token_is_logged_and_only_a_hash_is_stored
           requirement: Privacy. [U] THE system SHALL collect from a Guest only a display name, and SHALL write no display name or Guest token to logs. An automated test SHALL find zero occurrences of the test Guest's name and token in log output.
```
### Agent review
Each criterion was compared with its citing tests. Three rules were broken on purpose, one at a time, and each broke tests: removing the capacity check failed 4 tests (2.6, the two parallel-join tests with real threads); disabling the existing-participation check failed at least 12 tests (2.4 and 2.11, in every Room state); making a broken body not count as a failure failed 2 tests (2.9 with broken JSON). All code was restored and the suite passed again (760 tests).
- 2.1: **COVERS.** Account name used, any given name ignored (eight bodies, including a lone surrogate and a NUL, which would have been a 500), one new row with `user_id`, Activity on a new join. The eighth seat is accepted (2.6 test).
- 2.2: **COVERS.** A trimmed name, 1 to 40 characters, a Guest row with only a hash, and a cookie with `HttpOnly`, `SameSite=lax`, `Path=/api`, `Max-Age` 30 days (and `Secure` when configured). The token is not in the body or anywhere in the database file, and the cookie opens the Room through a test route.
- 2.3: **COVERS.** The notice text is in the response and says temporary and deleted with the Room. The repeated Guest join shows it again (D-87).
- 2.4: **COVERS.** All four Room states, same `participant_id`, no second row, `version` and `last_activity_at` unchanged, and the answer comes before the full-Room and state checks. Mutation 2 confirms it.
- 2.5: **PARTLY.** Five malformed codes, an unknown code and an expired code (for a Guest and for a user) give identical status and body, and a Hypothesis property covers random malformed text. Missing: a code containing "/" is another URL path and gets the generic 404 `NOT_FOUND`, and "." and ".." are rewritten by the HTTP client. No Room Code can contain these, but the answer is not identical (D-87, point 7).
- 2.6: **COVERS.** Guest and Registered User get 409 `ROOM_FULL` for the ninth Participant, nothing is added, `version` is unchanged, and the capacity check comes before the name check. Parallel joins with real threads (3 rounds of 16, and 8 users plus 8 Guests) never exceed 8. Mutation 1 confirms it.
- 2.7: **COVERS.** `voting` and `awaiting_host_choice`, for both actor types, with a full and a non-full Room (this code wins over `ROOM_FULL`). A closed Room gives `ROOM_CLOSED` (cited as 5.3, which task 2 left open for the real endpoints).
- 2.8: **COVERS.** Fourteen invalid names, three targets each (an existing, an unknown and a malformed code), so the 400 comes before the Room lookup, and the message never repeats the name. 1 and 40 characters are accepted and names are trimmed. A Guest of another Room gets 400 for any code.
- 2.9: **COVERS.** 11 failures processed and the 12th blocked, also for a valid join; 400, 404 and 409 each count; successes and 30 repeated joins do not; the block ends 60 seconds after the oldest failure, not the last, and 429 answers are not recorded; another address is not blocked; a forged `X-Forwarded-For` does not change the key; broken JSON counts and the 429 comes first; an unexpected 500 is not counted. Mutation 3 confirms the broken-JSON part. Not tested: more than 11 simultaneous joins from one address can get a 429 (accepted in D-87).
- 2.10: deferred to task 3.3, no verdict. No test cites it here.
- 2.11: **COVERS.** A Guest with a token joins again with no body in all four states: 200, same participant, no `Set-Cookie`, nothing changed. A given name is ignored, and the answer comes before the full and `voting` checks. Eight parallel re-joins add no row.
- 2.12: **COVERS.** Besides the unit tests of task 1.2, lowercase and padded codes work on the real endpoint, and a Hypothesis property varies case and spaces.
- 2.13: **COVERS.** Case, `casefold` (Straße and STRASSE), trimming, composed and decomposed forms, the Host's name and a Registered name as the other side; a Registered User is never rejected; the name is stored as typed; six parallel Guests with one name get one seat.
- 7.5: **PARTLY.** The test captures DEBUG logs (including SQL statements) and stdout and stderr for a new join, a repeated join, four rejected joins, broken JSON and a crash whose message contains the name and token, and finds zero occurrences; it first checks that logs were captured. Missing: the uvicorn access log is not part of a test. A manual run through nginx with Docker Compose found 0 lines with the test names or the token in the backend container log.
- Not counted by the script, but checked: the second seat of a person with both a Session and a Guest token (a known limitation, D-87), a user deleted after the Actor was resolved (401), the documented `display_name` type in the OpenAPI schema, and the join rate limit per Client.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 19:44, commit ddb6dec with uncommitted changes
`check_task.py task taste 5.3 --junit C:\Users\raz43\AppData\Local\Temp\mm-vitest-junit.xml`

```
taste-profile-and-recommendations task 5.3: PARTIAL
1 passed, 0 failed, 0 missing, 3 deferred
  deferred 1.4  still open in task 5.4
           requirement: [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
  passed   4.1  backend/tests/integration/test_me.py::test_req_4_1_new_user_has_not_acknowledged_the_notice, backend/tests/integration/test_me.py::test_req_4_1_acknowledging_the_notice_is_recorded
           requirement: [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
  deferred 4.3  still open in task 5.4
           requirement: [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
  deferred 4.4  still open in task 5.4
           requirement: [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).
```

## 2027-01-02 19:44, commit ddb6dec with uncommitted changes
`check_task.py task taste 5.4 --junit C:\Users\raz43\AppData\Local\Temp\mm-vitest-junit.xml`

```
taste-profile-and-recommendations task 5.4: PARTIAL
16 passed, 0 failed, 0 missing, 4 deferred
  passed   1.1  backend/tests/integration/test_register.py::test_req_1_1_registration_creates_the_user_and_signs_them_in
           requirement: [E] WHEN a visitor submits a display name, an email address and a password that all pass validation THE system SHALL create a Registered User and sign them in.
  passed   1.2  backend/tests/integration/test_register.py::test_req_1_2_display_name_of_1_to_40_characters_is_accepted, backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected
           requirement: [U] THE system SHALL accept a display name of 1 to 40 characters.
  passed   1.3  backend/tests/integration/test_account_secrets.py::test_req_9_4_no_secrets_in_responses_or_logs, backend/tests/integration/test_register.py::test_req_1_3_only_an_argon2id_hash_of_the_password_is_stored, backend/tests/integration/test_register.py::test_req_1_3_production_hasher_settings, backend/tests/unit/test_passwords.py::test_production_settings_hash_with_argon2id_rfc9106_low_memory
           requirement: [U] THE system SHALL store only a salted hash of the password, created with argon2id or bcrypt, and SHALL NOT store or log the plain password (security-privacy.md).
  deferred 1.4  still open in task 5.3
           requirement: [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
  passed   1.5  backend/tests/integration/test_register.py::test_req_1_5_already_registered_email_gets_email_taken, backend/tests/integration/test_register.py::test_req_1_5_parallel_registrations_give_one_account_and_one_email_taken
           requirement: [W] IF the email address is already registered THEN THE system SHALL reject the request with status 409 and code `EMAIL_TAKEN` and SHALL NOT create an account.
  passed   1.6  backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected, backend/tests/integration/test_register.py::test_req_1_6_invalid_field_gets_invalid_input_naming_the_field, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [W] IF the display name, email or password fails the rule in 1.2, 1.8 or 1.9 THEN THE system SHALL reject the request with status 400 and code `INVALID_INPUT`, identifying the failing field.
  passed   1.7  backend/tests/integration/test_register.py::test_req_1_7_unknown_field_gets_invalid_input
           requirement: [W] IF the request contains a field that is not part of the registration form THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
  passed   1.8  backend/tests/integration/test_register.py::test_req_1_8_syntactically_valid_email_is_accepted, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [U] THE system SHALL accept an email address only if it is syntactically valid.
  passed   1.9  backend/tests/integration/test_register.py::test_req_1_9_password_needs_at_least_8_characters
           requirement: [U] THE system SHALL accept a password only if it has at least [8] characters.
  passed   2.1  backend/tests/integration/test_sign_in.py::test_req_2_1_correct_credentials_start_a_session_in_a_secure_cookie, backend/tests/integration/test_sign_in.py::test_req_2_1_email_letter_case_does_not_matter
           requirement: [E] WHEN a Registered User submits a correct email and password THE system SHALL start a Session and set it in a cookie with `httpOnly` and `SameSite=Lax`.
  passed   2.2  backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access
           requirement: [E] WHEN a signed-in user signs out THE system SHALL end the Session so the cookie no longer grants access.
  passed   2.3  backend/tests/integration/test_sign_in.py::test_req_2_3_unknown_email_and_wrong_password_get_the_same_answer
           requirement: [W] IF the email is unknown or the password is wrong THEN THE system SHALL respond with status 401 and code `INVALID_CREDENTIALS`, using the same message for both cases.
  passed   2.4  backend/tests/integration/test_auth.py::test_req_2_4_request_without_session_gets_not_signed_in, backend/tests/integration/test_auth.py::test_req_2_4_unknown_session_token_gets_not_signed_in, backend/tests/integration/test_sign_in.py::test_req_2_4_registered_user_endpoints_without_session_get_not_signed_in
           requirement: [W] IF a request to a Registered-User-only endpoint carries no valid Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   2.5  backend/tests/integration/test_sign_in.py::test_req_2_5_sixth_attempt_after_five_failures_gets_too_many_attempts, backend/tests/integration/test_sign_in.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/integration/test_sign_in.py::test_req_2_5_refused_attempts_do_not_extend_the_block, backend/tests/integration/test_sign_in.py::test_req_2_5_success_does_not_reset_earlier_failures, backend/tests/integration/test_sign_in.py::test_req_2_5_all_spellings_of_one_email_share_one_counter, backend/tests/integration/test_sign_in.py::test_req_2_5_unknown_emails_are_limited_too, backend/tests/integration/test_sign_in.py::test_req_2_5_parallel_wrong_attempts_reach_at_most_five_checks, backend/tests/integration/test_sign_in.py::test_req_2_5_an_unexpected_error_is_not_counted_as_a_failure, backend/tests/unit/test_rate_limit.py::test_req_2_5_sixth_attempt_is_blocked_after_five_failures, backend/tests/unit/test_rate_limit.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/unit/test_rate_limit.py::test_req_2_5_failures_older_than_the_window_do_not_count, backend/tests/unit/test_rate_limit.py::test_req_2_5_checking_a_blocked_key_does_not_extend_the_block, backend/tests/unit/test_rate_limit.py::test_req_2_5_try_begin_counts_the_attempt_and_refuses_the_sixth, backend/tests/unit/test_rate_limit.py::test_req_2_5_refused_try_begin_records_nothing, backend/tests/unit/test_rate_limit.py::test_req_2_5_parallel_try_begin_gives_exactly_five_tickets
           requirement: [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
  passed   2.6  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [U] THE system SHALL end every Session at sign-out or [7] days after it started, whichever comes first.
  passed   2.7  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [W] IF a request carries a Session that started more than [7] days ago THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   4.1  backend/tests/integration/test_me.py::test_req_4_1_new_user_has_not_acknowledged_the_notice, backend/tests/integration/test_me.py::test_req_4_1_acknowledging_the_notice_is_recorded
           requirement: [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
  deferred 4.2  still open in task 7.1
           requirement: [W] IF a Rating is submitted before the notice is acknowledged THEN THE system SHALL reject it with status 409 and code `NOTICE_NOT_ACKNOWLEDGED`.
  deferred 4.3  still open in task 5.3
           requirement: [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
  deferred 4.4  still open in task 5.3
           requirement: [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).
```

### Agent review

The two runs above (19:44) counted no frontend test. The frontend test titles cited the spec through a template variable (`${SPEC} 1.4: …`), and the script reads titles as source text, so it saw no citation. The titles were rewritten with the spec folder name written out; the tests themselves did not change. The runs below (19:45 and 19:46) are the valid ones. Both runs are kept as evidence.

## 2027-01-02 19:45, commit ddb6dec with uncommitted changes
`check_task.py task taste 5.3 --junit C:\Users\raz43\AppData\Local\Temp\mm-vitest-junit.xml`

```
taste-profile-and-recommendations task 5.3: PASS
4 passed, 0 failed, 0 missing, 0 deferred
  passed   1.4  frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.4: the form states what is stored and why
           requirement: [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
  passed   4.1  backend/tests/integration/test_me.py::test_req_4_1_new_user_has_not_acknowledged_the_notice, backend/tests/integration/test_me.py::test_req_4_1_acknowledging_the_notice_is_recorded, frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.1: a user who has not acknowledged the notice and opens %s sees the notice first, frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.1: a user who already acknowledged it and opens /privacy-notice goes to rating, frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.1: "Continue to rating" records the acknowledgement once and opens rating, frontend/tests/sign-in.test.tsx::taste-profile-and-recommendations 2.1, 4.1: signing in before the notice is acknowledged opens the notice
           requirement: [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
  passed   4.3  frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.3: the notice says Ratings are private, deleted with the account and never shown to others
           requirement: [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
  passed   4.4  frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.4: the notice says posters come from the Movie Data Provider, which receives the IP address
           requirement: [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).
```

### Agent review

- 1.4: **COVERS.** The test reads the Register text and requires each stored item (display name, email address, password hash, Ratings, Movies shown for rating, Room activity) and each purpose. It also checks that the text does not mention deletion (D-66). The text is shown before the user submits, as "when the registration form is shown" requires.
- 4.1: **COVERS** together with the backend tests of the 5.2 review. A user who has not acknowledged the notice and opens `/onboarding`, `/recommendations` or `/history` sees the notice first, and signing in before acknowledging opens it too. A user who acknowledged it is sent on from `/privacy-notice`. "Continue to rating" records it with one request. Removing either half of the notice guard made these tests fail (3 and 2 tests). The Rating block itself (4.2) is task 7.1.
- 4.3: **COVERS.** The test requires the exact sentence: Ratings are private, never shown to other Participants, and deleted with the account. The text matches the criterion. Account deletion itself comes with task 10.
- 4.4: **COVERS.** The test requires the exact sentence about posters and the IP address. Removing that sentence from the screen made this test fail.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 19:46, commit ddb6dec with uncommitted changes
`check_task.py task taste 5.4 --junit C:\Users\raz43\AppData\Local\Temp\mm-vitest-junit.xml`

```
taste-profile-and-recommendations task 5.4: PARTIAL
19 passed, 0 failed, 0 missing, 1 deferred
  passed   1.1  backend/tests/integration/test_register.py::test_req_1_1_registration_creates_the_user_and_signs_them_in, frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.1: a valid form creates the account, signs in and opens the privacy notice
           requirement: [E] WHEN a visitor submits a display name, an email address and a password that all pass validation THE system SHALL create a Registered User and sign them in.
  passed   1.2  backend/tests/integration/test_register.py::test_req_1_2_display_name_of_1_to_40_characters_is_accepted, backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected, frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.2, 1.9: an invalid value is caught before sending (name %j), frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.2, 1.9: the boundary values 40 characters and 8 characters are sent
           requirement: [U] THE system SHALL accept a display name of 1 to 40 characters.
  passed   1.3  backend/tests/integration/test_account_secrets.py::test_req_9_4_no_secrets_in_responses_or_logs, backend/tests/integration/test_register.py::test_req_1_3_only_an_argon2id_hash_of_the_password_is_stored, backend/tests/integration/test_register.py::test_req_1_3_production_hasher_settings, backend/tests/unit/test_passwords.py::test_production_settings_hash_with_argon2id_rfc9106_low_memory
           requirement: [U] THE system SHALL store only a salted hash of the password, created with argon2id or bcrypt, and SHALL NOT store or log the plain password (security-privacy.md).
  passed   1.4  frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.4: the form states what is stored and why
           requirement: [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
  passed   1.5  backend/tests/integration/test_register.py::test_req_1_5_already_registered_email_gets_email_taken, backend/tests/integration/test_register.py::test_req_1_5_parallel_registrations_give_one_account_and_one_email_taken, frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.5: EMAIL_TAKEN marks the email field, keeps the values and offers sign-in
           requirement: [W] IF the email address is already registered THEN THE system SHALL reject the request with status 409 and code `EMAIL_TAKEN` and SHALL NOT create an account.
  passed   1.6  backend/tests/integration/test_register.py::test_req_1_2_display_name_outside_1_to_40_characters_is_rejected, backend/tests/integration/test_register.py::test_req_1_6_invalid_field_gets_invalid_input_naming_the_field, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected, frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.6: INVALID_INPUT naming a field marks that field (%s), frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.6: INVALID_INPUT naming an unknown field shows the general error (D-66)
           requirement: [W] IF the display name, email or password fails the rule in 1.2, 1.8 or 1.9 THEN THE system SHALL reject the request with status 400 and code `INVALID_INPUT`, identifying the failing field.
  passed   1.7  backend/tests/integration/test_register.py::test_req_1_7_unknown_field_gets_invalid_input
           requirement: [W] IF the request contains a field that is not part of the registration form THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
  passed   1.8  backend/tests/integration/test_register.py::test_req_1_8_syntactically_valid_email_is_accepted, backend/tests/integration/test_register.py::test_req_1_8_syntactically_invalid_email_is_rejected
           requirement: [U] THE system SHALL accept an email address only if it is syntactically valid.
  passed   1.9  backend/tests/integration/test_register.py::test_req_1_9_password_needs_at_least_8_characters, frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.2, 1.9: an invalid value is caught before sending (name %j), frontend/tests/register.test.tsx::taste-profile-and-recommendations 1.2, 1.9: the boundary values 40 characters and 8 characters are sent
           requirement: [U] THE system SHALL accept a password only if it has at least [8] characters.
  passed   2.1  backend/tests/integration/test_sign_in.py::test_req_2_1_correct_credentials_start_a_session_in_a_secure_cookie, backend/tests/integration/test_sign_in.py::test_req_2_1_email_letter_case_does_not_matter, frontend/tests/sign-in.test.tsx::taste-profile-and-recommendations 2.1, 4.1: signing in before the notice is acknowledged opens the notice, frontend/tests/sign-in.test.tsx::taste-profile-and-recommendations 2.1: signing in after the notice was acknowledged opens rating
           requirement: [E] WHEN a Registered User submits a correct email and password THE system SHALL start a Session and set it in a cookie with `httpOnly` and `SameSite=Lax`.
  passed   2.2  backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access, frontend/tests/session.test.tsx::taste-profile-and-recommendations 2.2: "Sign out" ends the Session and opens sign-in, frontend/tests/session.test.tsx::taste-profile-and-recommendations 2.2: after signing out, opening an account screen leads to sign-in
           requirement: [E] WHEN a signed-in user signs out THE system SHALL end the Session so the cookie no longer grants access.
  passed   2.3  backend/tests/integration/test_sign_in.py::test_req_2_3_unknown_email_and_wrong_password_get_the_same_answer, frontend/tests/sign-in.test.tsx::taste-profile-and-recommendations 2.3: wrong credentials show one message and clear the password
           requirement: [W] IF the email is unknown or the password is wrong THEN THE system SHALL respond with status 401 and code `INVALID_CREDENTIALS`, using the same message for both cases.
  passed   2.4  backend/tests/integration/test_auth.py::test_req_2_4_request_without_session_gets_not_signed_in, backend/tests/integration/test_auth.py::test_req_2_4_unknown_session_token_gets_not_signed_in, backend/tests/integration/test_sign_in.py::test_req_2_4_registered_user_endpoints_without_session_get_not_signed_in, frontend/tests/session.test.tsx::taste-profile-and-recommendations 2.4: a signed-out visitor who opens %s goes to sign-in
           requirement: [W] IF a request to a Registered-User-only endpoint carries no valid Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   2.5  backend/tests/integration/test_sign_in.py::test_req_2_5_sixth_attempt_after_five_failures_gets_too_many_attempts, backend/tests/integration/test_sign_in.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/integration/test_sign_in.py::test_req_2_5_refused_attempts_do_not_extend_the_block, backend/tests/integration/test_sign_in.py::test_req_2_5_success_does_not_reset_earlier_failures, backend/tests/integration/test_sign_in.py::test_req_2_5_all_spellings_of_one_email_share_one_counter, backend/tests/integration/test_sign_in.py::test_req_2_5_unknown_emails_are_limited_too, backend/tests/integration/test_sign_in.py::test_req_2_5_parallel_wrong_attempts_reach_at_most_five_checks, backend/tests/integration/test_sign_in.py::test_req_2_5_an_unexpected_error_is_not_counted_as_a_failure, backend/tests/unit/test_rate_limit.py::test_req_2_5_sixth_attempt_is_blocked_after_five_failures, backend/tests/unit/test_rate_limit.py::test_req_2_5_block_ends_when_the_ten_minutes_have_passed, backend/tests/unit/test_rate_limit.py::test_req_2_5_failures_older_than_the_window_do_not_count, backend/tests/unit/test_rate_limit.py::test_req_2_5_checking_a_blocked_key_does_not_extend_the_block, backend/tests/unit/test_rate_limit.py::test_req_2_5_try_begin_counts_the_attempt_and_refuses_the_sixth, backend/tests/unit/test_rate_limit.py::test_req_2_5_refused_try_begin_records_nothing, backend/tests/unit/test_rate_limit.py::test_req_2_5_parallel_try_begin_gives_exactly_five_tickets, frontend/tests/sign-in.test.tsx::taste-profile-and-recommendations 2.5: too many attempts shows how long to wait, and the form stays usable
           requirement: [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
  passed   2.6  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [U] THE system SHALL end every Session at sign-out or [7] days after it started, whichever comes first.
  passed   2.7  backend/tests/integration/test_auth.py::test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later, backend/tests/integration/test_sign_in.py::test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in
           requirement: [W] IF a request carries a Session that started more than [7] days ago THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
  passed   4.1  backend/tests/integration/test_me.py::test_req_4_1_new_user_has_not_acknowledged_the_notice, backend/tests/integration/test_me.py::test_req_4_1_acknowledging_the_notice_is_recorded, frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.1: a user who has not acknowledged the notice and opens %s sees the notice first, frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.1: a user who already acknowledged it and opens /privacy-notice goes to rating, frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.1: "Continue to rating" records the acknowledgement once and opens rating, frontend/tests/sign-in.test.tsx::taste-profile-and-recommendations 2.1, 4.1: signing in before the notice is acknowledged opens the notice
           requirement: [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
  deferred 4.2  still open in task 7.1
           requirement: [W] IF a Rating is submitted before the notice is acknowledged THEN THE system SHALL reject it with status 409 and code `NOTICE_NOT_ACKNOWLEDGED`.
  passed   4.3  frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.3: the notice says Ratings are private, deleted with the account and never shown to others
           requirement: [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
  passed   4.4  frontend/tests/privacy-notice.test.tsx::taste-profile-and-recommendations 4.4: the notice says posters come from the Movie Data Provider, which receives the IP address
           requirement: [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).
```

### Agent review

5.4 is the test task for 5.1 to 5.3. The backend verdicts for 1.1 to 1.9, 2.1 to 2.7 and 4.1 are in the 5.1 and 5.2 reviews; the verdicts for 1.4, 4.1, 4.3 and 4.4 are in the 5.3 review above. The new frontend tests add the screen side:

- 1.1, 1.5, 1.6: **COVERS** on the screen. A valid form opens the notice signed in. `EMAIL_TAKEN` marks the email field, keeps all values and offers "Sign in instead". `INVALID_INPUT` naming a field marks and focuses that field, and an unknown name gives the general message (D-66).
- 1.2, 1.9: **COVERS** the client check, which only gives quicker feedback; the backend decides (5.1 review). Empty, spaces-only and 41-character names and 7- and 129-character passwords are caught before sending; 40 and 8 are sent.
- 2.1, 2.3, 2.5: **COVERS** on the screen. Sign-in opens the notice or rating by the notice status; wrong credentials show the one message and clear the password; 429 shows the wait text and keeps the form usable.
- 2.2: **COVERS.** "Sign out" sends one request, opens `/sign-in` and disappears from the menu; an account screen then leads to sign-in.
- 2.4: **COVERS** on the screen: a signed-out visitor on every account screen goes to sign-in.
- 4.2: no verdict. Deferred to task 7.1 (the Rating endpoint).

Not tied to a criterion but tested: a double submit sends one request (removing the guard made 4 tests fail), a Guest (403) is sent to sign-in, `/join` and `/rooms/...` never redirect, the loading and error cards, a 401 during the notice, and the autofill attributes.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 20:07, commit 626370c with uncommitted changes
`check_task.py task taste 4 --junit C:\Users\raz43\AppData\Local\Temp\mm-vitest-junit.xml`

```
taste-profile-and-recommendations task 4: PASS
4 passed, 0 failed, 0 missing, 0 deferred
  passed   8.5  frontend/tests/about.test.tsx::taste-profile-and-recommendations 8.5: About screen attribution, frontend/tests/shell.test.tsx::taste-profile-and-recommendations 8.5: has a footer link to About, frontend/tests/shell.test.tsx::taste-profile-and-recommendations 8.5: the footer link opens the About screen from another screen
           requirement: [U] THE system SHALL show the attribution notice that the chosen Movie Data Provider requires, on the About screen, linked from every screen (movie-data-api.md).
  passed   11.4  frontend/tests/contrast.test.ts::taste-profile-and-recommendations 11.4: %s contrast table, frontend/tests/contrast.test.ts::taste-profile-and-recommendations 11.4: pairs documented as failing
           requirement: Accessibility. [U] THE system SHALL meet the accessibility thresholds in `frontend-conventions.md` (WCAG 2.1 level AA) on every screen of this spec.
  passed   11.7  backend/tests/unit/test_providers_tmdb.py::test_req_11_7_every_request_asks_for_en_us
           requirement: Language. [U] THE system SHALL show all user interface text in English only (D-11).
  passed   11.8  frontend/tests/contrast.test.ts::taste-profile-and-recommendations 11.8: both themes define the documented tokens, frontend/tests/shell.test.tsx::taste-profile-and-recommendations 11.8: has the theme switch, frontend/tests/theme.test.tsx::taste-profile-and-recommendations 11.8: theme
           requirement: Usability. [U] THE system SHALL offer a dark theme and a light theme on every screen, SHALL start in the dark theme until the user chooses one, and SHALL keep the user's choice on that device (D-55, D-67).
```

### Agent review

Run after the requirement change of D-67 (the app starts dark instead of following the device's color-scheme setting). Only 11.8 changed; the verdicts for 8.5, 11.4 and 11.7 of the earlier task 4 run stand.

- 11.8: **COVERS.** Both themes exist on every screen (`contrast.test.ts` checks the tokens of both, `shell.test.tsx` the switch on every route). `theme.test.tsx` checks the new start and the kept choice: a device set to light starts dark with nothing stored, a change of the device setting changes nothing, `index.html` sets `data-theme="dark"` before any script, the switch stores the choice, light survives a reload, an invalid stored value and blocked `localStorage` give dark. A real browser with a light color scheme against Docker confirmed it: dark on the first visit, also with every script blocked, and light after choosing it and reloading.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 19:02, commit ddb6dec with uncommitted changes
`check_task.py task group 1`

```
group-recommendations-and-voting task 1: PARTIAL
0 passed, 0 failed, 0 missing, 4 deferred
  deferred 4.1  still open in task 5.1, 5.3, 7.1
           requirement: [X] WHILE the Room is in `voting` WHEN a Participant votes for a Ranked Movie and has no earlier Vote THE system SHALL record the Vote.
  deferred 5.1  still open in task 5.2, 5.3, 7.1
           requirement: [E] WHEN the Host closes voting in a `voting` Room and exactly one Ranked Movie has the highest Vote count THE system SHALL set that Movie as the Selected Movie and change the Room state to `closed`.
  deferred 5.2  still open in task 5.2, 5.3, 7.1
           requirement: [E] WHEN the Host closes voting and two or more Ranked Movies share the highest Vote count (including all Ranked Movies when no Votes were cast) THE system SHALL change the Room state to `awaiting_host_choice`, freeze the Vote counts, and show the Tied Ranked Movies to the Host.
  deferred 5.3  still open in task 5.2, 5.3, 7.1
           requirement: [X] WHILE the Room is in `awaiting_host_choice` WHEN the Host selects one of the Tied Ranked Movies THE system SHALL set it as the Selected Movie and change the Room state to `closed`.
```
### Agent review
No test cites a criterion of this spec, on purpose: task 1 adds only the schema, so 4.1, 5.1, 5.2 and 5.3 stay deferred to tasks 5.1 and 5.2, and the honest result is PARTIAL. There is no citing test, so there is no COVERS, PARTLY or DOES NOT COVER verdict to give. I ran no deliberate-breakage experiments for this entry.
What the schema tests check, and not as verdicts: one Vote row per Participant (primary key on `participant_id`), a Vote only for a Ranked Movie of its own Room (composite foreign key), the cascades from a Room and from a Participant, SQL NULL for the new `rooms` columns, and that an upgrade from 0003 and a downgrade to 0003 keep Rooms, Participants, Session Preferences and Inspiration Movies. The database does not check that a Vote's `room_id` is its Participant's Room (D-97); that is a job for `VotingService` in task 5.1.
These notes are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 20:40, commit 070a343 with uncommitted changes
`check_task.py task rooms 6`

```
movie-night-rooms task 6: PASS
4 passed, 0 failed, 0 missing, 0 deferred
  passed   5.1  backend/tests/integration/test_cleanup_lifespan.py::test_req_5_1_the_app_deletes_expired_rooms_when_it_starts, backend/tests/integration/test_room_expiry.py::test_req_5_1_room_one_second_before_24_hours_stays, backend/tests/integration/test_room_expiry.py::test_req_5_1_room_at_exactly_24_hours_is_deleted_with_every_row, backend/tests/integration/test_room_expiry.py::test_req_5_1_other_rooms_and_registered_users_are_untouched, backend/tests/integration/test_room_expiry.py::test_req_5_1_the_room_code_is_no_longer_accepted, backend/tests/integration/test_room_expiry.py::test_req_5_4_a_request_for_an_expired_room_deletes_it, backend/tests/integration/test_room_expiry.py::test_room_with_activity_just_before_the_delete_is_not_deleted, backend/tests/unit/test_cleanup_loop.py::test_the_interval_is_ten_minutes, backend/tests/unit/test_cleanup_loop.py::test_req_5_1_runs_once_at_startup_without_waiting_for_the_interval, backend/tests/unit/test_cleanup_loop.py::test_req_5_1_a_failing_step_stops_neither_the_other_step_nor_the_loop
           requirement: [E] WHEN a Room has had no Activity for [24] hours THE system SHALL delete the Room, its Participants, Guest data, Session Preferences and Votes, and SHALL stop accepting its Room Code (BR-16).
  passed   5.2  backend/tests/integration/test_room_expiry.py::test_req_5_2_reading_the_room_does_not_postpone_expiry, backend/tests/integration/test_room_expiry.py::test_req_5_2_activity_postpones_expiry, backend/tests/integration/test_room_expiry.py::test_room_with_activity_just_before_the_delete_is_not_deleted
           requirement: [U] THE system SHALL count Activity as defined in the glossary and SHALL NOT count read-only views.
  passed   5.3  backend/tests/integration/test_room_closed_property.py::test_req_5_3_a_closed_room_can_still_be_read, backend/tests/integration/test_room_closed_property.py::test_req_5_3_joining_a_closed_room_is_room_closed, backend/tests/integration/test_room_guard.py::test_closed_wins_over_every_other_state_check, backend/tests/integration/test_room_guard.py::test_a_closed_room_can_still_be_read, backend/tests/integration/test_rooms_join.py::test_req_5_3_joining_a_closed_room_is_rejected_with_room_closed
           requirement: [S] WHILE a Room is in state `closed` THE system SHALL allow reading and SHALL reject every change with the response defined in `group-recommendations-and-voting 5.9`.
  passed   5.4  backend/tests/integration/test_room_expiry.py::test_req_5_4_and_2_5_expired_unknown_and_malformed_codes_get_one_identical_answer, backend/tests/integration/test_room_expiry.py::test_req_5_4_a_request_for_an_expired_room_deletes_it, backend/tests/integration/test_room_expiry.py::test_req_5_4_a_guest_of_an_expired_room_gets_404_and_the_room_is_deleted, backend/tests/integration/test_room_expiry.py::test_req_5_4_the_answer_stays_404_when_deleting_fails, backend/tests/integration/test_room_guard.py::test_a_guest_gets_404_for_an_expired_room_and_401_after_its_deletion, backend/tests/integration/test_room_guard.py::test_a_room_expires_at_exactly_24_hours_of_inactivity, backend/tests/integration/test_room_guard.py::test_reads_do_not_postpone_expiry, backend/tests/integration/test_room_guard.py::test_a_change_postpones_expiry_by_24_hours, backend/tests/integration/test_room_guard.py::test_malformed_unknown_and_expired_codes_give_identical_answers
           requirement: [W] IF a Room Code of an expired Room is used THEN THE system SHALL respond as defined in 2.5.
```

## 2027-01-02 20:41, commit 070a343 with uncommitted changes
`check_task.py task rooms 6`

```
movie-night-rooms task 6: PASS
4 passed, 0 failed, 0 missing, 0 deferred
  passed   5.1  backend/tests/integration/test_cleanup_lifespan.py::test_req_5_1_the_app_deletes_expired_rooms_when_it_starts, backend/tests/integration/test_room_expiry.py::test_req_5_1_room_one_second_before_24_hours_stays, backend/tests/integration/test_room_expiry.py::test_req_5_1_room_at_exactly_24_hours_is_deleted_with_every_row, backend/tests/integration/test_room_expiry.py::test_req_5_1_other_rooms_and_registered_users_are_untouched, backend/tests/integration/test_room_expiry.py::test_req_5_1_the_room_code_is_no_longer_accepted, backend/tests/integration/test_room_expiry.py::test_req_5_4_a_request_for_an_expired_room_deletes_it, backend/tests/integration/test_room_expiry.py::test_room_with_activity_just_before_the_delete_is_not_deleted, backend/tests/integration/test_room_expiry.py::test_property_13_expiry_completeness, backend/tests/unit/test_cleanup_loop.py::test_the_interval_is_ten_minutes, backend/tests/unit/test_cleanup_loop.py::test_req_5_1_runs_once_at_startup_without_waiting_for_the_interval, backend/tests/unit/test_cleanup_loop.py::test_req_5_1_a_failing_step_stops_neither_the_other_step_nor_the_loop
           requirement: [E] WHEN a Room has had no Activity for [24] hours THE system SHALL delete the Room, its Participants, Guest data, Session Preferences and Votes, and SHALL stop accepting its Room Code (BR-16).
  passed   5.2  backend/tests/integration/test_room_expiry.py::test_req_5_2_reading_the_room_does_not_postpone_expiry, backend/tests/integration/test_room_expiry.py::test_req_5_2_activity_postpones_expiry, backend/tests/integration/test_room_expiry.py::test_room_with_activity_just_before_the_delete_is_not_deleted, backend/tests/integration/test_room_expiry.py::test_property_13_expiry_completeness
           requirement: [U] THE system SHALL count Activity as defined in the glossary and SHALL NOT count read-only views.
  passed   5.3  backend/tests/integration/test_room_closed_property.py::test_property_12_a_closed_room_answers_every_change_with_room_closed, backend/tests/integration/test_room_closed_property.py::test_req_5_3_a_closed_room_can_still_be_read, backend/tests/integration/test_room_closed_property.py::test_req_5_3_joining_a_closed_room_is_room_closed, backend/tests/integration/test_room_guard.py::test_closed_wins_over_every_other_state_check, backend/tests/integration/test_room_guard.py::test_a_closed_room_can_still_be_read, backend/tests/integration/test_rooms_join.py::test_req_5_3_joining_a_closed_room_is_rejected_with_room_closed
           requirement: [S] WHILE a Room is in state `closed` THE system SHALL allow reading and SHALL reject every change with the response defined in `group-recommendations-and-voting 5.9`.
  passed   5.4  backend/tests/integration/test_room_expiry.py::test_req_5_4_and_2_5_expired_unknown_and_malformed_codes_get_one_identical_answer, backend/tests/integration/test_room_expiry.py::test_req_5_4_a_request_for_an_expired_room_deletes_it, backend/tests/integration/test_room_expiry.py::test_req_5_4_a_guest_of_an_expired_room_gets_404_and_the_room_is_deleted, backend/tests/integration/test_room_expiry.py::test_req_5_4_the_answer_stays_404_when_deleting_fails, backend/tests/integration/test_room_guard.py::test_a_guest_gets_404_for_an_expired_room_and_401_after_its_deletion, backend/tests/integration/test_room_guard.py::test_a_room_expires_at_exactly_24_hours_of_inactivity, backend/tests/integration/test_room_guard.py::test_reads_do_not_postpone_expiry, backend/tests/integration/test_room_guard.py::test_a_change_postpones_expiry_by_24_hours, backend/tests/integration/test_room_guard.py::test_malformed_unknown_and_expired_codes_give_identical_answers
           requirement: [W] IF a Room Code of an expired Room is used THEN THE system SHALL respond as defined in 2.5.
```

### Agent review

The run before this one counted the same PASS but left out the two property tests: their docstrings began with "movie-night-rooms Property 12" and "Property 13", which the citation pattern does not read. The docstrings now name the criterion first; the tests did not change. Both runs are kept.

- 5.1: **COVERS.** With a fixed clock, a Room with a row in every table that belongs to it (Participants, a Guest, both kinds of Session Preference, Inspiration Movies, a Group Recommendation with Ranked Movies, Votes) stays one second before 24 hours and is gone at exactly 24 hours, with zero rows left in each table; another Room and all accounts and Sessions stay. Its code then gets 404. The loop runs at startup and keeps going when a step fails, and the app's startup run deletes an expired Room. Changing the boundary from `<=` to `<` made 6 tests fail.
- 5.2: **COVERS.** Reads through `RoomGuard` and repeated joins every 4 hours for 20 hours leave `last_activity_at` unchanged, and the Room is deleted 24 hours after creation; a new join moves the 24 hours. Property 13 checks the same for random sequences of reads and Activity. A Room that got Activity after it was seen expired is not deleted, because the DELETE repeats the condition; removing it made this test and Property 13 fail.
- 5.3: **COVERS** for what exists. Property 12 (Hypothesis, 60 examples) sends changes to a closed Room through `RoomGuard` with every mix of non-Host, Host-only, wrong Participant and a rejected state, and always gets 409 `ROOM_CLOSED`; moving the Host-only check before the closed check made it fail. Reading stays allowed, and joining is `ROOM_CLOSED`. The voting endpoints (group task 5) do not exist yet, so they are not covered here.
- 5.4: **COVERS.** Malformed, unknown, expired-and-not-deleted and already-deleted codes give the same status, body and content type on a join, a read and a change. A request for an expired Room deletes it with all its rows, a Guest sees 404 and then 401, and a failing delete still answers the same 404.

These verdicts are the agent's judgment and need a team member's review in the pull request.

## 2027-01-02 20:52, commit 8d0b7fe with uncommitted changes
`check_task.py task rooms 7`

```
movie-night-rooms task 7: FAIL
0 passed, 0 failed, 1 missing, 0 deferred
  missing  5.5  no test cites it
           requirement: [E] WHEN a Registered User's account is deleted THE system SHALL apply `taste-profile-and-recommendations 3.4`, `3.5` and `3.7` to every Room that user joined.
```

## 2027-01-02 20:52, commit 8d0b7fe with uncommitted changes
`check_task.py task rooms 7`

```
movie-night-rooms task 7: PASS
1 passed, 0 failed, 0 missing, 0 deferred
  passed   5.5  backend/tests/integration/test_room_membership.py::test_host_of_open_room_deletes_the_room, backend/tests/integration/test_room_membership.py::test_host_of_closed_room_is_anonymized, backend/tests/integration/test_room_membership.py::test_non_host_is_removed_with_preference_and_vote, backend/tests/integration/test_room_membership.py::test_host_in_one_room_and_participant_in_others, backend/tests/integration/test_room_membership.py::test_user_row_can_be_deleted_afterwards, backend/tests/integration/test_room_membership.py::test_user_in_no_room_changes_nothing, backend/tests/integration/test_room_membership.py::test_caller_rollback_restores_everything, backend/tests/integration/test_room_membership.py::test_without_open_transaction_raises
           requirement: [E] WHEN a Registered User's account is deleted THE system SHALL apply `taste-profile-and-recommendations 3.4`, `3.5` and `3.7` to every Room that user joined.
```

## 2027-01-02 20:54, commit 8d0b7fe with uncommitted changes
`check_task.py task rooms 7`

```
movie-night-rooms task 7: PASS
1 passed, 0 failed, 0 missing, 0 deferred
  passed   5.5  backend/tests/integration/test_room_membership.py::test_host_of_open_room_deletes_the_room, backend/tests/integration/test_room_membership.py::test_host_of_closed_room_is_anonymized, backend/tests/integration/test_room_membership.py::test_non_host_is_removed_with_preference_and_vote, backend/tests/integration/test_room_membership.py::test_host_in_one_room_and_participant_in_others, backend/tests/integration/test_room_membership.py::test_user_row_can_be_deleted_afterwards, backend/tests/integration/test_room_membership.py::test_user_in_no_room_changes_nothing, backend/tests/integration/test_room_membership.py::test_caller_rollback_restores_everything, backend/tests/integration/test_room_membership.py::test_without_open_transaction_raises
           requirement: [E] WHEN a Registered User's account is deleted THE system SHALL apply `taste-profile-and-recommendations 3.4`, `3.5` and `3.7` to every Room that user joined.
```
