# Traceability

Maps every Requirement of the feature specs to its use case (`docs/diagrams/use-case.puml`) and business rules (`.kiro/steering/product.md`). The Design column points to each spec's `design.md` (sections and correctness properties P1, P2, …). The Tasks column cites each spec's `tasks.md` (preliminary plan, D-54; waves in `docs/TASK-PLAN.md`, `*` marks optional tasks). The Tests column is filled in during implementation. Criteria are cited as `<spec folder> N.M`; tests cite them the same way (`testing-approach.md`).

Sequence diagram sources are in `docs/diagrams/seq-*.puml`. The requirement changes found in design (`docs/REQUIREMENT-CHANGE-PROPOSALS.md`) were accepted on 30 Dec 2026 and are reflected here (D-62).

Keep this file in step with the specs: when a Requirement is added, removed or renumbered, update its row in the same change.

## `taste-profile-and-recommendations`

| Requirement | Priority | Use case | Business rules | Design | Tasks | Tests |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Register an account | Must | none (account handling) | BR-1 | `design.md`: AuthService, `users` (§3.1, "Data Models"); P11 | `tasks.md` 5.1, 5.3, 5.4 |  |
| 2. Sign in and sign out | Must | none (account handling) | BR-1 | `design.md`: AuthService, `sessions`, Actor resolution (`security-privacy.md`); rate limit | `tasks.md` 2.2, 2.3, 5.1, 5.4 |  |
| 3. Delete an account | Should | none (account handling) | BR-16, BR-20 | `design.md`: AccountService, RoomMembershipService (§9.3, `seq-account-deletion.puml`); P11 | `tasks.md` 10 |  |
| 4. Show a privacy notice before the first Rating | Should | Rate Movies | BR-18 | `design.md`: PrivacyNoticeService, `users.notice_acknowledged_at` | `tasks.md` 5.2–5.4 |  |
| 5. Onboarding | Must | Rate Movies | BR-2, BR-3, BR-4, BR-11, BR-21 | `design.md`: OnboardingService, `shown_movies`, adult-content rule (§3.4, `movie-data-api.md` rule 11); UI: `frontend-conventions.md` | `tasks.md` 3.3, 7.2–7.4, 11.1 |  |
| 6. Rate a Movie, now and later | Must | Rate Movies | BR-2, BR-3, BR-4, BR-10 | `design.md`: RatingService, `ratings` (§9.1); P1, P5 | `tasks.md` 7.1, 7.4 |  |
| 7. Taste Profile initialization | Must | Rate Movies, Get Personal Recommendations | BR-2, BR-3, BR-4, BR-11 | `design.md`: TasteProfileService, `ranking.taste` (§3.2); P1–P4 | `tasks.md` 6.1–6.3, 8.1, 8.4 |  |
| 8. Personal Recommendations | Must | Get Personal Recommendations | BR-2, BR-3, BR-5, BR-9, BR-17, BR-21 | `design.md`: PersonalRecommendationService, `ranking.personal` (§3.3, §9.2); P1, P2, P6–P8 | `tasks.md` 3.3, 6.1–6.3, 8.2–8.4, 11.1 |  |
| 9. Ratings and Taste Profile are private | Must | Rate Movies, Get Personal Recommendations | BR-10, BR-18 | `design.md`: Ownership checks (§3.1), Actor resolution (`security-privacy.md`); P9, P10 | `tasks.md` 2.2, 8.1, 8.4, 11.4 |  |
| 10. Movie Data Provider failures | Should | Rate Movies, Get Personal Recommendations | - | `design.md`: MovieCatalog and adapter (`movie-data-api.md`), error table ("Error Handling") | `tasks.md` 3.1–3.3 |  |
| 11. Non-functional requirements | Should | Rate Movies, Get Personal Recommendations | - | `design.md`: Architecture, testing ("Testing Strategy"); P8, P10; visual identity and contrast: `frontend-conventions.md` | `tasks.md` 1, 4, 11.1–11.4 |  |
| 12. Rating history | Could | Rate Movies | BR-4 | `design.md`: RatingService, history endpoint (§3.1, "Error Handling") | `tasks.md` 9* |  |

## `movie-night-rooms`

| Requirement | Priority | Use case | Business rules | Design | Tasks | Tests |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Create a Room | Must | Create Movie Night Room | BR-12, BR-20 | `design.md`: RoomService, RoomCodeGenerator (§3.1), `rooms`, `participants`; P1, P2, P4 | `tasks.md` 1.1–1.3, 3.1, 3.4 |  |
| 2. Join a Room | Must | Join Room with Room Code | BR-1, BR-10, BR-13 | `design.md`: Join flow (§3.3, `seq-join-room.puml`), GuestIdentityService; P3, P5, P6 | `tasks.md` 3.2–3.4 |  |
| 3. Give a Session Preference | Must | Submit Session Preference | BR-1, BR-6, BR-7, BR-10, BR-21 | `design.md`: SessionPreferenceService (§3.4, `seq-submit-inspiration.puml`); P7–P9 | `tasks.md` 4.1–4.3 |  |
| 4. Room view and privacy between Participants | Must | Join Room with Room Code, Submit Session Preference | BR-1, BR-10, BR-18, BR-19 | `design.md`: Room view and polling (§3.2), RoomGuard; P10, P11 | `tasks.md` 2, 5.1–5.3 |  |
| 5. Room lifetime and deletion | Should | Create Movie Night Room, Join Room with Room Code | BR-16 | `design.md`: Expiry and account deletion ("Expiry and account deletion"); P4, P12, P13 | `tasks.md` 6, 7 |  |
| 6. Movie Data Provider failures | Should | Submit Session Preference | - | `design.md`: §3.4 step 6, error table ("Error Handling"), MovieCatalog | `tasks.md` 4.1, 4.2 |  |
| 7. Non-functional requirements | Should | Create Movie Night Room, Join Room with Room Code, Submit Session Preference | BR-12, BR-19, BR-20 | `design.md`: Polling (§3.2), testing ("Testing Strategy"); P1, P14; visual identity and contrast: `frontend-conventions.md` | `tasks.md` 1.2, 8.1–8.4 |  |

## `group-recommendations-and-voting`

| Requirement | Priority | Use case | Business rules | Design | Tasks | Tests |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Start voting | Must | Vote on Group Recommendation | BR-5, BR-6, BR-15, BR-19, BR-20 | `design.md`: GroupRecommendationService, start of voting (§3.4, `seq-start-voting.puml`); P11, P14 | `tasks.md` 4.1, 4.3 |  |
| 2. Ranking properties | Must | Vote on Group Recommendation | BR-3, BR-5, BR-7, BR-9, BR-21 | `design.md`: `ranking.group` (§3.3), CandidatePoolBuilder with Inspiration Movies excluded (§3.2, D-26), examples ("Worked examples"); P1–P11 | `tasks.md` 2.1–2.3, 3 |  |
| 3. Show the Group Recommendation | Must | Vote on Group Recommendation | BR-18, BR-19 | `design.md`: Room view `voting` section and Match score (§3.1), `ranked_movies`; P6; UI: `frontend-conventions.md` | `tasks.md` 4.2, 6 |  |
| 4. Vote | Must | Vote on Group Recommendation | BR-8, BR-14, BR-18, BR-19 | `design.md`: VotingService (§3.5), `votes`; P12, P14 | `tasks.md` 4.2, 5.1, 5.3, 6 |  |
| 5. Close voting and choose the Selected Movie | Must | Vote on Group Recommendation | BR-8, BR-15, BR-16, BR-20 | `design.md`: VotingService (§3.5, `seq-close-tie.puml`), `rooms` voting columns ("Data Models"); P13–P15 | `tasks.md` 5.2, 5.3, 6 |  |
| 6. Movie Data Provider failures after voting started | Should | Vote on Group Recommendation | - | `design.md`: Stored recommendation and `movies` details ("Data Models"); P15 | `tasks.md` 4.2, 5.2 |  |
| 7. Non-functional requirements | Should | Vote on Group Recommendation | BR-19, BR-20 | `design.md`: "Testing Strategy"; P10; visual identity and contrast: `frontend-conventions.md` | `tasks.md` 6, 7.1–7.4 |  |
