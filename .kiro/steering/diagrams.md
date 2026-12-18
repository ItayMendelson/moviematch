---
inclusion: auto
name: diagrams
description: UML diagrams for MovieMatch (use case, deployment, domain class, design class, state machine, sequence). Use when designing architecture, data models or deployment, or when diagrams need updating.
---
# MovieMatch Diagrams

These diagrams show the **main conceptual design**: the core goals, the runtime layout and the business objects. They deliberately leave out details, so that the hard-to-understand parts stand out. Feature-level detail belongs in each spec's `design.md`. Update a diagram in the same change that alters the scope, domain model or deployment. If a diagram and a steering rule disagree, fix one of them explicitly; do not leave both.

Each diagram has an editable PlantUML source next to its PNG export in `docs/diagrams/`. The sources are included below, so they are the diagrams' readable form. Change the `.puml` file, re-export with `plantuml -tpng docs/diagrams/<name>.puml`, and commit both files together. Never edit a PNG by hand.

## Diagram rules (from the course review)
- Show only the main goals and the parts that are easy to misread. Do not add a use case, class or node for every feature.
- Use case diagrams: every arrow goes from an actor to a use case ellipse, or from a use case to a passive system actor. No arrows or generalization between actors. The primary actor is at the top left. Use cases are stacked top to bottom in time order. Use case names start with a verb.
- External systems are passive actors with the `<<system>>` stereotype, on the right.
- No notes, footers or status labels inside a diagram. Status (Confirmed, Proposed, Open) is stated here, in the text.

## UML Use Case diagram
![MovieMatch UML Use Case diagram](../../docs/diagrams/use-case.png)

#[[file:docs/diagrams/use-case.puml]]

- **User** is a Registered User (glossary in `product.md`). The diagram uses the short role name.
- **Guest** joins a Room without an account, so a Guest cannot Rate Movies or Get Personal Recommendations (BR-1, BR-10).
- There is no Host actor. The User who creates a Room becomes its Host (BR-20). Only a User can create a Room, so a Guest cannot (D-11). The Host starts and closes voting (BR-15).
- A Session Preference is one or two Inspiration Movies, or a Preferred Genre (BR-6). The two cannot be combined (D-11).
- **Movie Data Provider** is passive: MovieMatch calls it for movie data and recommendation data. Which provider is used is Open (see `tech.md`).
- Arrows to the Movie Data Provider: Rate Movies and Get Personal Recommendations load Movies; Submit Session Preference searches Inspiration Movies and loads the genre list (`movie-night-rooms` 3.8, 3.12, 6.1); Vote on Group Recommendation fetches Candidate Movies when the Host starts voting (`group-recommendations-and-voting` 1.1, 1.7). Casting Votes and closing voting do not call it (`group-recommendations-and-voting` 5.10, 6.1).
- Each Requirement in the feature specs names its use case, and `docs/TRACEABILITY.md` maps use cases to Requirements.
- Registering, signing in and deleting an account are left out on purpose. They are routine, and the account rules are in `security-privacy.md`.

## UML Deployment diagram
![MovieMatch UML Deployment diagram](../../docs/diagrams/deployment.png)

#[[file:docs/diagrams/deployment.puml]]

- Docker is Confirmed. The two containers, Docker Compose, React, FastAPI, SQLite on a Docker volume, short polling and the hosting location are **Proposed** (see `tech.md`).
- The browser reaches MovieMatch only through the frontend container: nginx serves the UI and forwards `/api` to the backend, so the app has one origin (D-32, **Proposed**).
- The backend runs one worker process (D-38, **Proposed**).
- SQLite is a file on persistent storage, not a separate execution environment.
- Only the backend container calls the Movie Data Provider's API, and its credentials stay there (see `security-privacy.md`). The browser loads poster images directly from the provider's image server (D-50, **Proposed**).
- The Movie Data Provider is TMDB, preferred and subject to licensing clarification (D-18, F-22).

## UML Domain Class diagram
![MovieMatch UML Domain Class diagram](../../docs/diagrams/domain-class.png)

#[[file:docs/diagrams/domain-class.puml]]

- This is a conceptual model of the business objects in `product.md`. It is **not a final database schema**; tables and fields are defined in feature designs.
- `User` is a Registered User. A Participant with no User is a Guest, so it has no Taste Profile (BR-7, BR-10).
- A Participant's Session Preference is shown as up to two "inspiration movies" and an optional `preferredGenre`. Only valid combinations may be submitted (BR-6).
- A Taste Profile derives from non-`skip` Ratings (BR-3).
- Each Participant has at most one Vote, which can be changed, and the Host resolves ties (BR-14, BR-15). A Vote targets a Ranked Movie in the same Room.
- A Room has at most one Group Recommendation, created when voting starts. `Room.state` uses the Room states of the feature specs (`collecting`, `voting`, `awaiting_host_choice`, `closed`).
- Attributes use the class-diagram notation from the lectures, `name : Type [multiplicity]`. `RatingValue` and `RoomState` are enumerations.
- Filled diamonds are compositions ("is part of"): a Room's Participants and Group Recommendation, and a Group Recommendation's Ranked Movies, are deleted with their whole; a User's Ratings are deleted with the account (BR-16, `taste-profile-and-recommendations` 3.1).

## Diagrams of the feature designs
The feature designs add one UML Design Class diagram and PlantUML sequence diagrams for the flows that are hard to follow from text alone (D-46). Each has a `.puml` source and a PNG export in `docs/diagrams/`, follows the same rules as above, and is referenced from the design that owns it:

| Source | Content | Used in |
| --- | --- | --- |
| `docs/diagrams/design-class.puml` | Main backend classes, operations and dependencies, grouped by layer. `MovieDataProvider` carries the `<<interface>>` stereotype, and operations that change nothing are marked `{query}`, as in the class-diagram lecture. | `structure.md`, Backend modules (shared by all three designs) |
| `docs/diagrams/room-states.puml` | UML state machine of the Room lifecycle (`collecting`, `voting`, `awaiting_host_choice`, `closed`, expiry) | `movie-night-rooms/design.md` §2, used by `group-recommendations-and-voting/design.md` |
| `docs/diagrams/ui-navigation.puml` | UML state machine of the screens (each state is a screen) | `frontend-conventions.md`, Screens and navigation |
| `docs/diagrams/seq-account-deletion.puml` | Account deletion across specs | `taste-profile-and-recommendations/design.md` §9.3 |
| `docs/diagrams/seq-join-room.puml` | Create a Room, a Guest joins, polling | `movie-night-rooms/design.md` §9.1 |
| `docs/diagrams/seq-submit-inspiration.puml` | Submit Inspiration Movies, including a provider outage | `movie-night-rooms/design.md` §9.2 |
| `docs/diagrams/seq-start-voting.puml` | Start voting | `group-recommendations-and-voting/design.md` §9.1 |
| `docs/diagrams/seq-close-tie.puml` | Close voting with a tie | `group-recommendations-and-voting/design.md` §9.2 |
