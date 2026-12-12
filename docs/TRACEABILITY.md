# Traceability

Maps every Requirement of the feature specs to its use case (`docs/diagrams/use-case.puml`) and business rules (`.kiro/steering/product.md`). The Design, Tasks and Tests columns are filled in during the design (21 Dec), task and implementation phases. Criteria are cited as `<spec folder> N.M`; tests cite them the same way (`testing-approach.md`).

Keep this file in step with the specs: when a Requirement is added, removed or renumbered, update its row in the same change.

## `taste-profile-and-recommendations`

| Requirement | Priority | Use case | Business rules | Design | Tasks | Tests |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Register an account | Must | none (account handling) | BR-1 |  |  |  |
| 2. Sign in and sign out | Must | none (account handling) | BR-1 |  |  |  |
| 3. Delete an account | Should | none (account handling) | BR-16, BR-20 |  |  |  |
| 4. Show a privacy notice before the first Rating | Should | Rate Movies | BR-18 |  |  |  |
| 5. Onboarding | Must | Rate Movies | BR-2, BR-3, BR-4, BR-11 |  |  |  |
| 6. Rate a Movie, now and later | Must | Rate Movies | BR-2, BR-3, BR-4, BR-10 |  |  |  |
| 7. Taste Profile initialization | Must | Rate Movies, Get Personal Recommendations | BR-2, BR-3, BR-4, BR-11 |  |  |  |
| 8. Personal Recommendations | Must | Get Personal Recommendations | BR-2, BR-3, BR-5, BR-9, BR-17 |  |  |  |
| 9. Ratings and Taste Profile are private | Must | Rate Movies, Get Personal Recommendations | BR-10, BR-18 |  |  |  |
| 10. Movie Data Provider failures | Should | Rate Movies, Get Personal Recommendations | - |  |  |  |
| 11. Non-functional requirements | Should | Rate Movies, Get Personal Recommendations | - |  |  |  |
| 12. Rating history | Could | Rate Movies | BR-4 |  |  |  |

## `movie-night-rooms`

| Requirement | Priority | Use case | Business rules | Design | Tasks | Tests |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Create a Room | Must | Create Movie Night Room | BR-12, BR-20 |  |  |  |
| 2. Join a Room | Must | Join Room with Room Code | BR-1, BR-10, BR-13 |  |  |  |
| 3. Give a Session Preference | Must | Submit Session Preference | BR-1, BR-6, BR-7, BR-10 |  |  |  |
| 4. Room view and privacy between Participants | Must | Join Room with Room Code, Submit Session Preference | BR-1, BR-10, BR-18, BR-19 |  |  |  |
| 5. Room lifetime and deletion | Should | Create Movie Night Room, Join Room with Room Code | BR-16 |  |  |  |
| 6. Movie Data Provider failures | Should | Submit Session Preference | - |  |  |  |
| 7. Non-functional requirements | Should | Create Movie Night Room, Join Room with Room Code, Submit Session Preference | BR-12, BR-19, BR-20 |  |  |  |

## `group-recommendations-and-voting`

| Requirement | Priority | Use case | Business rules | Design | Tasks | Tests |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Start voting | Must | Vote on Group Recommendation | BR-5, BR-6, BR-15, BR-19, BR-20 |  |  |  |
| 2. Ranking properties | Must | Vote on Group Recommendation | BR-3, BR-5, BR-7, BR-9 |  |  |  |
| 3. Show the Group Recommendation | Must | Vote on Group Recommendation | BR-18, BR-19 |  |  |  |
| 4. Vote | Must | Vote on Group Recommendation | BR-8, BR-14, BR-18, BR-19 |  |  |  |
| 5. Close voting and choose the Selected Movie | Must | Vote on Group Recommendation | BR-8, BR-15, BR-16, BR-20 |  |  |  |
| 6. Movie Data Provider failures after voting started | Should | Vote on Group Recommendation | - |  |  |  |
| 7. Non-functional requirements | Should | Vote on Group Recommendation | BR-19, BR-20 |  |  |  |
