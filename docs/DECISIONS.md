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
| F-7 | The requirement ID format differed between `testing-approach.md` (`3.2`) and `structure.md` (`R4.2`). | First aligned to `R<number>.<criterion>`. F-9 replaced that with Kiro's native format: `Requirement N`, acceptance criteria `N.M`, cited together with the spec folder name. |
| F-8 | The voting rules (BR-14, BR-15) were Proposed in `product.md` but Open in the reviewed diagrams. | Moved to Open, to be decided in Requirements. |
| F-9 | A cross-file review of the ten steering files on `main` after PR #1 (done with Kiro) found contradictions between Confirmed and Proposed rules, open items listed in four places, and a requirement ID format that differs from Kiro's. | On branch `steering-consistency-fixes`: `product.md` lists the approved changes since the proposal (D-3, D-4, D-5) and `docs/project-proposal.md` stays as submitted. BR-10, BR-18 and BR-19 moved to Confirmed, and "exactly one Host per Room" was added as Proposed BR-20. `product.md` and `tech.md` now hold the only lists of open decisions. Every proposed tool is listed in `tech.md` and `THIRD_PARTY.md`. Requirement IDs follow Kiro's native format (`Requirement N`, criteria `N.M`), cited together with the spec folder name; this supersedes F-7. |
| F-10 | The same review found inconsistent names: "Room Participant" in the use case diagram, `GenrePreference` in the class diagram, `RankedMovie` with no glossary entry, and several names for the external movie service. It also found that the diagrams existed only as PNGs, with no editable source. | The glossary gained Ranked Movie and Movie Data Provider. Diagrams use Participant and `PreferredGenre`, and `Room.status` was added. Editable PlantUML sources were added for all three diagrams, and the PNGs were re-exported from them. |
| F-11 | **AI finding partly rejected.** Kiro reported that making Registered User, Guest and Host specializations of Participant conflicts with the glossary. | Rejected: this is standard UML actor generalization. Accepted only the rename "Room Participant" to "Participant". |
| F-12 | **AI finding partly rejected.** Kiro reported missing use cases: no Join Room for the Host, no start/close voting and no account deletion. | Rejected the first two: the Host inherits Join Room from Participant through generalization, and start/close voting is left out on purpose because BR-15 is Open. Accepted "Delete account and data", which is now in the use case diagram. |
| F-13 | **Deferred.** Kiro also raised items that are feature-level, not cross-cutting: the Session Preference "or" wording, session cookies across two container origins, the Guest token, and undefined terms such as the candidate pool and Room lifecycle states. | Left out of steering on purpose, so steering holds only cross-cutting rules. They will be resolved in the feature requirements (14 Dec) and design (21 Dec). |
| F-14 | **Lecturer review of the submitted use case diagram.** It was too cluttered and covered every feature instead of the main and hard-to-understand parts. It drew arrows between actors (generalization of Registered User, Guest and Host from Participant). It used "Registered User" instead of a plain role name, and the Movie Data Provider was not shown as a passive external system. | The use case diagram was redrawn with 6 use cases in time order. The actors are User, Guest and a passive `<<system>>` Movie Data Provider on the right. Every arrow goes from an actor to a use case, or from a use case to the Movie Data Provider. There are no arrows between actors, so the Host is now the User who creates a Room (BR-20). The same rules were applied to the deployment and domain class diagrams: notes, footers and status labels were removed (status is in `diagrams.md`), and the class diagram folds Inspiration Movie and Preferred Genre into Participant's associations. The rules are recorded in `diagrams.md`. This supersedes the actor generalization kept in F-11. |

## Open decisions
Open decisions are kept in one list per area. They are not repeated here.
- Product decisions: [`product.md`](../.kiro/steering/product.md#open-product-decisions-resolve-in-requirements-or-design)
- Technical decisions: [`tech.md`](../.kiro/steering/tech.md#open-technical-decisions)
