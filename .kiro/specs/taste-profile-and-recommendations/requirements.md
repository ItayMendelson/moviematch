# Requirements Document

Feature: Taste Profile and Personal Recommendations

Spec folder: `taste-profile-and-recommendations`. Cite criteria as `taste-profile-and-recommendations N.M`.

## Introduction
A Registered User creates an account, rates Movies through Onboarding and continued rating, builds a Taste Profile, and receives Personal Recommendations. Security and privacy rules are in `.kiro/steering/security-privacy.md` and are not repeated here, only made testable.

Related specs: `movie-night-rooms`, `group-recommendations-and-voting` (consume the Taste Profile).

## Glossary
Shared terms (Registered User, Guest, Rating, Skip, Taste Profile, Onboarding, Personal Recommendation) are defined in the glossary of `.kiro/steering/product.md`. Terms new to this spec:

| Term | Meaning |
| --- | --- |
| Session | A signed-in period of one Registered User, held in a session cookie. It ends at sign-out or after [7] days. |
| Initialized | A Taste Profile with at least [10] Ratings other than `skip` (BR-11). |
| Onboarding round | A batch of [20] Movies shown one at a time for rating. |
| Shown Movie | A Movie that was displayed to the user for rating, whether or not it was rated. |
| Rating history | The list of the user's own Ratings, which the user can open to change a Rating (Requirement 12). |
| Eligible Movie | A candidate Movie the user has not rated `love`, `like` or `dislike`. |

## Status labels and conventions
- Values in [brackets] are tunable numbers: the rule is decided, the number may still change in Design. Change one only through `docs/DECISIONS.md`. D-10 to D-17 there are Confirmed.
- Each criterion carries an EARS pattern tag and form: `[U]` THE system SHALL; `[S]` WHILE <state> THE system SHALL; `[E]` WHEN <trigger> THE system SHALL; `[O]` WHERE <feature> THE system SHALL; `[X]` WHILE <state> WHEN <trigger> THE system SHALL; `[W]` IF <condition> THEN THE system SHALL (also WHILE <state>, IF <condition> THEN THE system SHALL).
- "The system" means the MovieMatch backend and web UI together. Errors use the shape and the order of checks (Error precedence, D-35) from `structure.md`.
- Cross-feature rules live in steering and are referenced, not repeated: provider timeouts and retries (`movie-data-api.md`), accessibility thresholds (`frontend-conventions.md`), test mapping and the performance reference environment (`testing-approach.md`).

## Boundaries and assumptions
- In scope: accounts, sign-in, account deletion, Onboarding, Rating, Taste Profile initialization, Personal Recommendations, Rating history.
- Out of scope: password reset, email verification, social sign-in, genre exclusion, streaming, friends or sharing of Ratings.
- Priority rule (MoSCoW): **Must** = needed to complete a core user journey in `product.md` (here journey 1: sign in, rate, see Personal Recommendations), or to enforce a Confirmed privacy or access rule (BR-10, BR-18, BR-19). **Should** = required by steering or a business rule, or needed for robustness, but not on the journey path. **Could** = useful and dropped first.
- A: Onboarding candidates and recommendation candidates come from the Movie Data Provider through the adapter. How is a Design decision.
- A: A Registered User has at most one Rating per Movie. A new Rating replaces the old one.
- A (Confirmed, D-14): Personal Recommendations exclude Movies rated `love`, `like` or `dislike`, and do not exclude Movies rated `skip` (BR-3, BR-17).
- A (Confirmed, D-15): deleting an account removes the user from Rooms they joined, deletes Rooms they host unless closed, and keeps closed Rooms until expiry. Host transfer is out of scope.
- A: the UI language rule for all three specs is criterion 11.7.

---

## Requirements

### Requirement 1: Register an account (Must)
**User Story:** As a new visitor, I want to create an account, so that my Ratings are saved across visits.

**Use case:** none. Account handling is left out of the use case diagram on purpose (`diagrams.md`).

#### Acceptance Criteria

- 1.1 [E] WHEN a visitor submits a display name, an email address and a password that all pass validation THE system SHALL create a Registered User and sign them in.
- 1.2 [U] THE system SHALL accept a display name of 1 to 40 characters.
- 1.3 [U] THE system SHALL store only a salted hash of the password, created with argon2id or bcrypt, and SHALL NOT store or log the plain password (security-privacy.md).
- 1.4 [E] WHEN the registration form is shown THE system SHALL state what is stored (display name, email, password hash, Ratings, Room activity) and why.
- 1.5 [W] IF the email address is already registered THEN THE system SHALL reject the request with status 409 and code `EMAIL_TAKEN` and SHALL NOT create an account.
- 1.6 [W] IF the display name, email or password fails the rule in 1.2, 1.8 or 1.9 THEN THE system SHALL reject the request with status 400 and code `INVALID_INPUT`, identifying the failing field.
- 1.7 [W] IF the request contains a field that is not part of the registration form THEN THE system SHALL reject it with status 400 and code `INVALID_INPUT`.
- 1.8 [U] THE system SHALL accept an email address only if it is syntactically valid.
- 1.9 [U] THE system SHALL accept a password only if it has at least [8] characters.

### Requirement 2: Sign in and sign out (Must)
**User Story:** As a Registered User, I want to sign in and out, so that only I can use my account.

**Use case:** none. Account handling is left out of the use case diagram on purpose (`diagrams.md`).

#### Acceptance Criteria

- 2.1 [E] WHEN a Registered User submits a correct email and password THE system SHALL start a Session and set it in a cookie with `httpOnly` and `SameSite=Lax`.
- 2.2 [E] WHEN a signed-in user signs out THE system SHALL end the Session so the cookie no longer grants access.
- 2.3 [W] IF the email is unknown or the password is wrong THEN THE system SHALL respond with status 401 and code `INVALID_CREDENTIALS`, using the same message for both cases.
- 2.4 [W] IF a request to a Registered-User-only endpoint carries no valid Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
- 2.5 [W] IF [5] sign-in attempts for the same email fail within 10 minutes THEN THE system SHALL respond to further attempts with status 429 and code `TOO_MANY_ATTEMPTS` until the 10 minutes have passed.
- 2.6 [U] THE system SHALL end every Session at sign-out or [7] days after it started, whichever comes first.
- 2.7 [W] IF a request carries a Session that started more than [7] days ago THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.

### Requirement 3: Delete an account (Should)
**User Story:** As a Registered User, I want to delete my account, so that my data is removed.

**Use case:** none. Account handling is left out of the use case diagram on purpose (`diagrams.md`).

#### Acceptance Criteria

- 3.1 [E] WHEN a signed-in user confirms account deletion THE system SHALL delete the user's profile, Taste Profile and all Ratings and end all of their Sessions.
- 3.2 [W] IF a sign-in uses the email of a deleted account THEN THE system SHALL respond with status 401 and code `INVALID_CREDENTIALS`.
- 3.3 [W] IF deletion is requested without a deletion confirmation THEN THE system SHALL NOT delete anything and SHALL respond with status 400 and code `CONFIRMATION_REQUIRED`.
- 3.4 [E] WHEN an account is deleted THE system SHALL remove the user as a Participant from every Room they joined and do not host, in any Room state, and delete their Session Preference and Vote there, without changing that Room's state, tied Ranked Movies or Selected Movie (BR-16).
- 3.5 [E] WHEN the deleted account is the Host of a Room in state `collecting`, `voting` or `awaiting_host_choice` THE system SHALL delete that Room with its Participants, Guest data, Session Preferences and Votes (BR-20).
- 3.6 [W] IF a Room deleted under 3.5 is requested later THEN THE system SHALL respond with status 404 and code `ROOM_NOT_FOUND`.
- 3.7 [E] WHEN the deleted account is the Host of a Room in state `closed` THE system SHALL keep the Room, its Selected Movie and Group Recommendation until it expires (`movie-night-rooms` 5.1), and SHALL show the Host as "Deleted user".
- 3.8 [E] WHEN a visitor registers with the email of a deleted account THE system SHALL create a new Registered User as defined in 1.1.

### Requirement 4: Show a privacy notice before the first Rating (Should)
**User Story:** As a Registered User, I want to know how my Ratings are used, so that I can decide to continue.

**Use case:** Rate Movies

#### Acceptance Criteria

- 4.1 [S] WHILE a Registered User has not acknowledged the privacy notice THE system SHALL show the notice before accepting that user's first Rating.
- 4.2 [W] IF a Rating is submitted before the notice is acknowledged THEN THE system SHALL reject it with status 409 and code `NOTICE_NOT_ACKNOWLEDGED`.
- 4.3 [U] THE system SHALL state in the notice that Ratings are private to the user, are deleted with the account, and are never shown to other Participants.
- 4.4 [U] THE system SHALL state in the notice that poster images are loaded from the Movie Data Provider, which receives the user's IP address (D-50).

### Requirement 5: Onboarding (Must)
**User Story:** As a Registered User, I want to rate a first set of Movies by swiping, so that the system learns my taste quickly.

**Use case:** Rate Movies

#### Acceptance Criteria

- 5.1 [E] WHEN a Registered User whose Taste Profile is not initialized opens the app after sign-in THE system SHALL start Onboarding, or resume it, showing Movies one at a time with title, year, poster and genres, continuing from the Movies not yet shown to that user, in Onboarding rounds of [20] Movies.
- 5.2 [U] THE system SHALL offer, for every Movie shown for rating, the four options `love`, `like`, `dislike` and `skip`, and SHALL label `skip` "Haven't watched".
- 5.3 [U] THE system SHALL allow every rating option to be chosen with an on-screen button that is operable with the keyboard.
- 5.4 [S] WHILE Onboarding is in progress THE system SHALL display the number of Ratings other than `skip` given so far and the number needed ([10]).
- 5.5 [E] WHEN a Registered User has given [10] or more Ratings other than `skip` in Onboarding THE system SHALL offer to finish Onboarding and show Personal Recommendations.
- 5.6 [W] IF a Movie has no poster THEN THE system SHALL show a text placeholder with the title instead of an image.
- 5.7 [E] WHEN an Onboarding round has been fully shown and fewer than [10] Ratings other than `skip` exist THE system SHALL load further Movies not yet shown to this user.
- 5.8 [W] IF the Movie Data Provider cannot supply Onboarding Movies THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and show a retry option (see Requirement 10).
- 5.9 [O] WHERE the device supports touch input, THE system SHALL accept swipe gestures for rating, one direction for each of `love`, `like`, `dislike` and `skip`.
- 5.10 [U] THE system SHALL NOT show in Onboarding a Movie marked as adult by the Movie Data Provider (BR-21).

### Requirement 6: Rate a Movie, now and later (Must)
**User Story:** As a Registered User, I want to rate Movies at any time and change my mind, so that my recommendations stay current.

**Use case:** Rate Movies

#### Acceptance Criteria

- 6.1 [E] WHEN a signed-in Registered User submits a Rating of `love`, `like`, `dislike` or `skip` for a Movie THE system SHALL store it for that user and Movie.
- 6.2 [E] WHEN a Registered User submits a Rating for a Movie already rated by them THE system SHALL replace the earlier value and keep exactly one Rating for that pair.
- 6.3 [U] THE system SHALL treat `skip` as "no opinion" (BR-3): a `skip` SHALL NOT lower any Movie's score, SHALL NOT count as a `dislike` and SHALL NOT count toward initialization.
- 6.4 [S] WHILE a Movie has a Rating from a Registered User THE system SHALL NOT show that Movie to that user for rating again, unless the user opens it from the Rating history (Requirement 12) to change it.
- 6.5 [W] IF the submitted value is not one of the four allowed values THEN THE system SHALL reject it with status 400 and code `INVALID_RATING`.
- 6.6 [W] IF the Rating request is sent by a Guest THEN THE system SHALL reject it with status 403 and code `GUEST_CANNOT_RATE` (BR-10).
- 6.7 [W] IF the Rating request is sent without a Session THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
- 6.8 [W] IF the Movie ID is unknown to the Movie Data Provider THEN THE system SHALL reject the Rating with status 404 and code `MOVIE_NOT_FOUND` and SHALL NOT store it.

### Requirement 7: Taste Profile initialization (Must)
**User Story:** As a Registered User, I want the system to tell me when it knows enough about my taste, so that I know when recommendations will appear.

**Use case:** Rate Movies, Get Personal Recommendations

#### Acceptance Criteria

- 7.1 [U] THE system SHALL derive a user's Taste Profile only from that user's Ratings other than `skip` (BR-3, BR-4).
- 7.2 [E] WHEN a user's count of Ratings other than `skip` reaches [10] (BR-11) THE system SHALL mark the Taste Profile as initialized.
- 7.3 [X] WHILE a Taste Profile is initialized WHEN the user adds, changes or replaces a Rating THE system SHALL update the profile so that the next Personal Recommendation request reflects it.
- 7.4 [E] WHEN a user changes a Rating so that fewer than [10] Ratings other than `skip` remain THE system SHALL mark the Taste Profile as not initialized.
- 7.5 [U] THE system SHALL treat a Taste Profile that is not initialized as absent when other features use it (BR-7).

### Requirement 8: Personal Recommendations (Must)
**User Story:** As a Registered User, I want recommendations based on my Ratings, so that I find a movie faster.

**Use case:** Get Personal Recommendations

#### Acceptance Criteria

- 8.1 [E] WHEN a Registered User with an initialized Taste Profile requests Personal Recommendations THE system SHALL return up to [10] Eligible Movies ordered by score, highest first.
- 8.2 [U] THE system SHALL NOT include in Personal Recommendations any Movie the user rated `love`, `like` or `dislike`. BR-17 requires this for `dislike`; D-14 extends it to `love` and `like`.
- 8.3 [U] THE system SHALL return, for the same Ratings and the same candidate Movies, the same recommendations in the same order.
- 8.4 [E] WHEN Personal Recommendations are shown THE system SHALL show for each Movie the title, year, poster and genres.
- 8.5 [U] THE system SHALL show the attribution notice that the chosen Movie Data Provider requires, on the About screen, linked from every screen (movie-data-api.md).
- 8.6 [W] IF the user's Taste Profile is not initialized THEN THE system SHALL respond with status 409 and code `PROFILE_NOT_INITIALIZED` and show how many more Ratings are needed.
- 8.7 [W] IF fewer than [10] Eligible Movies exist THEN THE system SHALL return the Movies available and SHALL NOT fail.
- 8.8 [W] IF the Movie Data Provider times out, is rate limited or returns an error THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and SHALL NOT return an empty list as if it were a result.
- 8.9 [U] THE system SHALL treat a Movie the user rated `skip` as an Eligible Movie, and the `skip` SHALL NOT exclude it or lower its score (BR-3).
- 8.10 [U] THE system SHALL NOT include in Personal Recommendations a Movie marked as adult by the Movie Data Provider (BR-21).

### Requirement 9: Ratings and Taste Profile are private (Must)
**User Story:** As a Registered User, I want my Ratings to stay private, so that nobody learns my taste without my consent.

**Use case:** Rate Movies, Get Personal Recommendations

#### Acceptance Criteria

- 9.1 [U] THE system SHALL return a user's Ratings and Taste Profile only to that user (BR-18).
- 9.2 [W] IF a user requests another user's Ratings or Taste Profile THEN THE system SHALL respond with status 403 and code `FORBIDDEN`.
- 9.3 [W] IF a Guest requests any Rating or Taste Profile THEN THE system SHALL respond with status 403 and code `GUEST_NOT_ALLOWED`.
- 9.4 [U] THE system SHALL write no Rating, password, Session token or email address to logs, which use opaque IDs only. An automated test SHALL find zero occurrences of the test user's email, password and Rating values in log output.
- 9.5 [W] IF an unsigned request asks for any Rating or Taste Profile THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.

### Requirement 10: Movie Data Provider failures (Should)
**User Story:** As a user, I want a clear message when movie data is unavailable, so that I know to try again and what still works.

**Use case:** Rate Movies, Get Personal Recommendations

#### Acceptance Criteria

- 10.1 [U] THE system SHALL apply the provider timeout and retry limits in `movie-data-api.md` (integration rule 10) to every call to the Movie Data Provider.
- 10.2 [W] IF a Movie Data Provider call is still failing after the limits in 10.1, receives HTTP 429, or returns an unreadable response THEN THE system SHALL respond with status 503 and code `PROVIDER_UNAVAILABLE` and the message "Movie data is temporarily unavailable. Please try again."
- 10.3 [X] WHILE the Movie Data Provider is unavailable WHEN a user registers, signs in, signs out or deletes an account THE system SHALL complete the request successfully with the same response as when the Movie Data Provider is available.
- 10.4 [W] IF the Movie Data Provider returns a Movie without a required field THEN THE system SHALL skip that Movie and SHALL NOT fail the whole response.

### Requirement 11: Non-functional requirements (Should)
**User Story:** As a Registered User, I want the app to be fast, secure and usable by everyone, so that rating feels effortless.

**Use case:** Rate Movies, Get Personal Recommendations

#### Acceptance Criteria

(all performance measurements use the reference environment in `testing-approach.md`; every criterion of this spec maps to at least one automated test, as required there)

- 11.1 Performance. [U] THE system SHALL respond to 95% of Rating and Personal Recommendation requests in under 300 ms, with [20] concurrent users sending requests for 60 seconds and 10,000 stored Ratings.
- 11.2 Security. [U] THE system SHALL set every Session cookie with `httpOnly` and `SameSite=Lax`, and SHALL accept cross-origin requests only from the configured frontend origin.
- 11.3 Security. [U] THE system SHALL send the Movie Data Provider API key only from the backend. An automated test SHALL find the key value in no response body or header sent to the browser.
- 11.4 Accessibility. [U] THE system SHALL meet the accessibility thresholds in `frontend-conventions.md` (WCAG 2.1 level AA) on every screen of this spec.
- 11.5 Accessibility. [U] THE system SHALL give each of the four Rating options a text label, so that color is not the only difference (WCAG 2.1 success criterion 1.4.1).
- 11.6 Privacy. [U] THE system SHALL store no personal data other than display name, email, password hash, Ratings, Shown Movies and Room activity. A check of the database schema SHALL confirm it.
- 11.7 Language. [U] THE system SHALL show all user interface text in English only (D-11).
- 11.8 Usability. [U] THE system SHALL offer a dark theme and a light theme on every screen, SHALL start in the theme of the device's color-scheme setting until the user chooses one, and SHALL keep the user's choice on that device (D-55).

### Requirement 12: Rating history (Could)
**User Story:** As a Registered User, I want to see my past Ratings and change one, so that my Taste Profile stays accurate.

**Use case:** Rate Movies

#### Acceptance Criteria

- 12.1 [E] WHEN a signed-in Registered User opens the Rating history THE system SHALL list that user's Ratings, newest first, [20] per page, with title, year and Rating value.
- 12.2 [E] WHEN the user chooses a new value for a listed Movie THE system SHALL replace the earlier Rating as defined in 6.2.
- 12.3 [W] IF the user has no Ratings THEN THE system SHALL show an empty list with the message "You have not rated any Movies yet."
- 12.4 [W] IF an unsigned request asks for the Rating history THEN THE system SHALL respond with status 401 and code `NOT_SIGNED_IN`.
- 12.5 [W] IF the Movie Data Provider is unavailable and no stored details exist for a listed Movie THEN THE system SHALL list that Movie by its ID, with its Rating value and the notice "Movie details are temporarily unavailable".
- 12.6 [W] IF a Guest asks for the Rating history THEN THE system SHALL respond with status 403 and code `GUEST_NOT_ALLOWED`.

## Traceability to use cases
Use case names are those in `docs/diagrams/use-case.puml`. The full map, with columns for design, tasks and tests, is in `docs/TRACEABILITY.md`.

| Use case | Requirements |
| --- | --- |
| Rate Movies | 4, 5, 6, 7, 9, 10, 11, 12 |
| Get Personal Recommendations | 7, 8, 9, 10, 11 |
| (not in the diagram: account handling) | 1, 2, 3 |

## Traceability to business rules
| Rule | Requirements |
| --- | --- |
| BR-1 | 1, 2 |
| BR-2, BR-3 | 5.2, 6.1, 6.3, 6.5, 7.1, 8.9 |
| BR-4 | 5, 6, 7, 12 |
| BR-5 | 8 |
| BR-9 | 8.3 (scoring formula is decided in `design.md`) |
| BR-10 | 6.6, 9.3 |
| BR-11 | 5.5, 7.2, 7.4 |
| BR-16, BR-20 | 3.4, 3.5, 3.7 |
| BR-17 | 8.2 |
| BR-18 | 4.3, 9 |
| BR-21 | 5.10, 8.10 |

## Open items for Design
Scoring formula and weights for Love, Like and Dislike; how Onboarding candidates are chosen and how "shown" is stored; cache duration and storage of Movie details within the Movie Data Provider's terms.
