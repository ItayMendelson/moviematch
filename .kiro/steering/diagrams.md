---
inclusion: auto
name: diagrams
description: UML diagrams for MovieMatch (use case, deployment, domain class). Use when designing architecture, data models or deployment, or when diagrams need updating.
---
# MovieMatch Diagrams (Mermaid)

Keep these in sync with code and specs. Update them in the same change that alters the architecture, domain model or deployment. Mermaid has no native use-case notation, so the use case diagram is a flowchart: boxes are actors, ovals are use cases. Items marked "proposed extension" come from `product.md` BR-X1 to BR-X3 and are not yet approved.

## UML Use Case diagram
```mermaid
flowchart LR
    RU["Actor: Registered User"]
    G["Actor: Guest"]
    H["Actor: Host (a Participant)"]
    P["Actor: Movie data provider (external)"]
    subgraph System["MovieMatch system"]
        UC0(["Register / sign in"])
        UC1(["Rate movies by swiping (Onboarding)"])
        UC2(["Keep rating to refine Taste Profile"])
        UC3(["View Personal Recommendations"])
        UC4(["Join Room with Room Code"])
        UC5(["Pick 1-2 Inspiration Movies"])
        UC5x(["Suggest / exclude genres (proposed extension)"])
        UC6(["View Group Recommendation"])
        UC7(["Vote for a movie"])
        UC8(["Delete my account and data"])
        UC9(["Create Room"])
        UC10(["Start and close voting"])
        UC11(["Fetch movie data"])
    end
    RU --- UC0
    RU --- UC1
    RU --- UC2
    RU --- UC3
    RU --- UC8
    RU --- UC4
    G --- UC4
    RU --- UC5
    G --- UC5
    RU --- UC6
    G --- UC6
    RU --- UC7
    G --- UC7
    H --- UC9
    H --- UC10
    UC5x -. extends .-> UC5
    UC9 -. includes .-> UC4
    UC1 -. includes .-> UC11
    UC3 -. includes .-> UC11
    UC5 -. includes .-> UC11
    UC6 -. includes .-> UC11
    UC11 --- P
```
Only a Registered User can rate Movies and receive Personal Recommendations (BR-10). A Host is a Participant (Registered User or Guest) who also performs Host-only actions.

## UML Deployment diagram
Shows the Proposed stack from `tech.md`. Update it if the stack or hosting changes.
```mermaid
flowchart TB
    subgraph Client["Node: User device"]
        Browser["Web browser<br/>React SPA"]
    end
    subgraph DockerHost["Node: Docker host (dev machine or single server)"]
        subgraph Web["Container: web"]
            Static["Static file server<br/>serves SPA bundle"]
        end
        subgraph Api["Container: api"]
            FastAPI["FastAPI app (uvicorn)<br/>REST JSON under /api"]
        end
        DB[("Volume: SQLite database file")]
    end
    subgraph External["External system"]
        Provider["Movie data provider API (HTTPS)<br/>candidate: TMDB"]
    end
    Browser -- "HTTPS: load app" --> Static
    Browser -- "HTTPS REST /api<br/>polls Room state every few seconds" --> FastAPI
    FastAPI -- "SQLAlchemy" --> DB
    FastAPI -- "HTTPS (API key from env)" --> Provider
```

## Domain class diagram
```mermaid
classDiagram
    class User {
        id
        displayName
    }
    class TasteProfile {
        genreWeights
        ratedCount
    }
    class Rating {
        value: love|like|dislike|skip
        createdAt
    }
    class Movie {
        providerId
        title
        genres
        year
    }
    class Room {
        code
        status: open|voting|closed|expired
        expiresAt
    }
    class Participant {
        displayName
        isHost
    }
    class InspirationMovie {
        position: 1|2
    }
    class GenrePreference {
        genre
        kind: suggest|exclude
    }
    class Vote {
        castAt
    }
    class GroupRecommendation {
        scores
    }
    User "1" --> "0..1" TasteProfile
    TasteProfile "1" --> "*" Rating
    Rating "*" --> "1" Movie
    Room "1" --> "1..8" Participant
    Participant "*" --> "0..1" User : Guest if none
    Participant "1" --> "1..2" InspirationMovie
    InspirationMovie "*" --> "1" Movie
    Participant "1" --> "*" GenrePreference : proposed extension
    Room "1" --> "1" GroupRecommendation
    GroupRecommendation "1" --> "*" Movie : ranks
    Participant "1" --> "0..1" Vote
    Vote "*" --> "1" Movie
```
Multiplicities mirror BR-6, BR-13 and BR-14 in `product.md`. A Participant without a User is a Guest and has no Taste Profile (BR-7, BR-10).
