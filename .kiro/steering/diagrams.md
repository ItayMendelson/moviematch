---
inclusion: auto
name: diagrams
description: UML diagrams for MovieMatch (use case, deployment, domain class). Use when designing architecture, data models or deployment, or when diagrams need updating.
---
# MovieMatch Diagrams

These diagrams show the **initial conceptual design** for the Steering milestone. The team reviewed them manually. Update them in the same change that alters the scope, domain model or deployment. If a diagram and a steering rule disagree, fix one of them explicitly; do not leave both.

Each diagram has an editable PlantUML source (`use-case.puml`, `deployment.puml`, `domain-class.puml`) next to its PNG export in `docs/diagrams/`. Change the `.puml` file, re-export with `plantuml -tpng docs/diagrams/<name>.puml`, and commit both files together. Never edit a PNG by hand.

## UML Use Case diagram
![MovieMatch UML Use Case diagram](../../docs/diagrams/use-case.png)

- **Actors:** Registered User, Guest, Host, Movie Data Provider. Registered User, Guest and Host each specialize Participant.
- A Registered User can also delete their account and data (see `security-privacy.md`).
- A Session Preference is one or two Inspiration Movies, or a Preferred Genre (BR-6). The combination rule is Open.
- Host eligibility and detailed voting controls are Open (see `product.md`).

## UML Deployment diagram
![MovieMatch UML Deployment diagram](../../docs/diagrams/deployment.png)

- Docker is Confirmed. The two-container layout, Docker Compose, the Docker volume, SQLite, short polling and the hosting location are **Proposed** (see `tech.md`).
- SQLite is a file on persistent storage, not a separate execution environment.
- Movie Data Provider credentials stay in the backend container. The Movie Data Provider itself is not chosen yet (see `tech.md`).

## UML Domain Class diagram
![MovieMatch UML Domain Class diagram](../../docs/diagrams/domain-class.png)

- This is a conceptual model of the business objects in `product.md`. It is **not a final database schema**; tables and fields are defined in feature designs.
- A Guest is a Participant with no linked User, so it has no Taste Profile (BR-7, BR-10).
- A Participant has 0..2 Inspiration Movies and 0..1 Preferred Genre. Only valid combinations may be submitted (BR-6).
- A Taste Profile derives from non-`skip` Ratings (BR-3).
- Vote limits and tie rules are Open (BR-14, BR-15). A Vote targets a Ranked Movie in the same Room.
