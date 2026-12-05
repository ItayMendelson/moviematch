# Decision Log

Records project decisions, AI proposals that the team changed or rejected, and the reasons. Dates and approvers are filled in by the team; they are not invented here. Status is `Confirmed`, `Proposed` or `Open`, as defined in `.kiro/steering/product.md`.

## Decisions

| ID | Decision | Status | Notes |
| --- | --- | --- | --- |
| D-1 | Python for the backend and all recommendation and ranking logic | Confirmed | The team's strongest language |
| D-2 | Docker for running the application | Confirmed | Docker Compose, the two-container layout and the SQLite volume remain Proposed (`tech.md`) |
| D-3 | Persistent Registered User accounts, plus optional Guest participation in Rooms without an account | Confirmed | `product.md` BR-1 |
| D-4 | Rating options are Love, Like, Dislike and Skip. Skip is never negative. | Confirmed | `product.md` BR-2, BR-3 |
| D-5 | A Preferred Genre is approved as an alternative to one or two Inspiration Movies | Confirmed | `product.md` BR-6, BR-7. Genre exclusion is not approved. |
| D-6 | Ten steering files, with documented inclusion modes | Confirmed | `product`, `tech`, `structure`, `workflow`, `security-privacy`, `movie-data-api`, `testing-approach`, `diagrams`, `python-conventions`, `frontend-conventions`. The first draft had six files; the consolidation in D-7 produced the current ten. |
| D-7 | Two independently generated steering versions were compared and consolidated on the `bar` branch | Confirmed | Merged into `main` in PR #1 after human review |
| D-8 | Frontend React + TypeScript, backend FastAPI, SQLite, short polling | Proposed | Not yet approved |
| D-9 | PlantUML approved as the diagram format, with image exports | Confirmed | The `.puml` sources and the PNG exports are both in `docs/diagrams/`; the export command is in `diagrams.md` |

## Review findings and corrections

| ID | Finding | Correction |
| --- | --- | --- |
| F-1 | The original diagrams (Mermaid definitions in the AI-generated `diagrams.md`) were reviewed manually by the team. They used non-UML notation: the use case diagram was drawn as a flowchart. | Replaced by the team-reviewed UML images in `docs/diagrams/`, with corrected UML notation, deployment assumptions and domain relationships. |
| F-2 | The earlier deployment content did not separate the confirmed decision (Docker) from proposed choices. | The deployment diagram now marks Docker as confirmed, the containers, volume and SQLite as proposed, and the provider and hosting as undecided. SQLite is shown as a file on persistent storage. |
| F-3 | The earlier domain model linked Ratings through the Taste Profile, fixed a maximum Room size, and included unapproved genre exclusions. | The domain class diagram links Ratings to the User and Participants optionally to a User (Guest). It shows 0..2 Inspiration Movies and 0..1 Preferred Genre, and leaves voting limits Open. |
| F-4 | `testing-approach.md` pointed to `structure.md` for the task-management tool, which is described in `workflow.md`. | The reference now points to `workflow.md`. |
| F-5 | Testing and other steering guidance assumed that 1–2 Inspiration Movies were mandatory, so zero Inspiration Movies would be treated as invalid even with a Preferred Genre. | The guidance is updated to the approved Session Preference rule (BR-6), with explicit valid and invalid scenarios. |
| F-6 | `tech.md` claimed PostgreSQL was a drop-in replacement for SQLite. | Corrected: a later migration may need adjustments. |
| F-7 | The requirement ID format differed between `testing-approach.md` (`3.2`) and `structure.md` (`R4.2`). | Aligned to `R<number>.<criterion>`. |
| F-8 | The voting rules (BR-14, BR-15) were Proposed in `product.md` but Open in the reviewed diagrams. | Moved to Open, to be decided in Requirements. |
| F-9 | Cross-file review of the ten steering files on `main` after PR #1 found contradictions, undefined terms and unlabeled statuses. | Fixes applied on branch `steering-consistency-fixes`: (1) `product.md` lists the approved changes since the proposal (Guests D-3, four Rating values D-4, Preferred Genre D-5) and `docs/project-proposal.md` is unchanged. (2) BR-10, BR-18 and BR-19 moved from Proposed to Confirmed, "exactly one Host per Room" added as Proposed BR-20, the "Open" heading renamed, and `security-privacy.md` and `testing-approach.md` aligned. (3) `product.md` is the only list of open product decisions and `tech.md` the only list of open technical decisions; this log now links to them. Alembic, `httpx`, `mypy`, ESLint, Prettier, Vitest with Testing Library and Playwright were added to the Proposed list in `tech.md`, `uv` was removed from Open, and "at most 5 s" became the Proposed target [5 s]. (4) Requirement IDs follow Kiro's native format (`Requirement N`, criteria `N.M`); because numbers restart in each spec, citations include the spec folder name. This supersedes the format chosen in F-7. (5) Glossary: added Ranked Movie and Movie Data Provider, and "Movie Data Provider" is now the single provider name in the steering files. (6) D-6 and D-7 corrected. **Partly rejected, finding "Room Participant" vs. glossary:** generalizing Registered User, Guest and Host from Participant is standard UML actor generalization and does not conflict with the glossary. Accepted only the rename "Room Participant" to "Participant", applied in `use-case.puml`, the PNG and `diagrams.md`. **Partly rejected, finding on missing use cases:** the Host inherits Join Room from Participant through the generalization, and start/close voting is left out on purpose because BR-15 is Open. Accepted only adding "Delete account and data", applied in `use-case.puml`, the PNG and `diagrams.md`. Session Preference and Room status are handled in the domain class diagram (`PreferredGenre` and `Room.status`). The editable PlantUML sources for all three diagrams were added, and the PNGs were re-exported from them. Findings not addressed in this change (the Session Preference "or" wording, session cookies across two container origins, and the undefined-term list) stay open for a later review. |

## Open decisions
Open decisions are kept in one list per area. They are not repeated here.
- Product decisions: [`product.md`](../.kiro/steering/product.md#open-product-decisions-resolve-in-requirements-or-design)
- Technical decisions: [`tech.md`](../.kiro/steering/tech.md#open-technical-decisions)
