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
| D-6 | Six initial steering files, with documented inclusion modes | Confirmed | Later consolidation produced the current set (D-7) |
| D-7 | Two independently generated steering versions were compared and consolidated into the `bar` branch | Confirmed | Under human review before merging into `main` |
| D-8 | Frontend React + TypeScript, backend FastAPI, SQLite, short polling | Proposed | Not yet approved |
| D-9 | PlantUML approved as the diagram format, with image exports | Confirmed | Only PNG exports are in the repository; see the open decision on diagram sources |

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

## Open decisions
- External movie data provider, and verification of its terms.
- Approval of the proposed stack (React, TypeScript, FastAPI, SQLite, short polling), Docker Compose and the container configuration.
- Whether Inspiration Movies and a Preferred Genre can be combined. Where the selectable genre list comes from.
- Host eligibility, for example whether a Guest may create a Room.
- Voting workflow, vote limits and tie-breaking (BR-14, BR-15).
- Onboarding size, rating weights, scoring formulas, taste vs. session weighting, number of recommendations, maximum Room size, and Room and Guest expiry and retention periods.
- Editable diagram sources (PlantUML) are not in the repository. The course asks for editable source formats where practical.
- Packaging tool, migrations, hosting, MCP server, Skill, CI, collaboration tools, project license, UI language.
- Redistribution permission for `docs/course-requirements.md` (instructor confirmation needed).
