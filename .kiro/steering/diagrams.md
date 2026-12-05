---
inclusion: auto
name: diagrams
description: UML diagrams for MovieMatch (use case, deployment, domain class). Use when designing architecture, data models, deployment, or when diagrams need updating.
---

# MovieMatch Diagrams (Mermaid)

Keep these in sync with code and specs. Update them in the same change that alters the architecture, domain model, or deployment. Mermaid has no native use-case notation, so the use case diagram uses a flowchart: stick figures are shown as actor boxes, ovals are use cases.

## UML Use Case diagram

```mermaid
flowchart LR
    User["Actor: User"]
    Host["Actor: Host"]
    TMDB["Actor: TMDB API (external)"]

    subgraph System["MovieMatch system"]
        UC1(["Rate movies by swiping (onboarding)"])
        UC2(["Refine taste profile"])
        UC3(["View personal recommendations"])
        UC4(["Join Room with Room Code"])
        UC5(["Submit Session Preferences"])
        UC5a(["Pick movies (up to 2)"])
        UC5b(["Suggest genres"])
        UC5c(["Exclude genres"])
        UC6(["View Group Ranking"])
        UC7(["Vote for a movie"])
        UC8(["Delete my data"])
        UC9(["Create Room"])
        UC10(["Start and close voting"])
        UC11(["Fetch movie data"])
    end

    User --- UC1
    User --- UC2
    User --- UC3
    User --- UC4
    User --- UC5
    User --- UC6
    User --- UC7
    User --- UC8
    Host --- UC9
    Host --- UC10
    UC5a -. extends .-> UC5
    UC5b -. extends .-> UC5
    UC5c -. extends .-> UC5
    UC9 -. includes .-> UC4
    UC1 -. includes .-> UC11
    UC3 -. includes .-> UC11
    UC6 -. includes .-> UC11
    UC11 --- TMDB
```

The Host is a User who also performs Host-only actions (a specialization of User).

## UML Deployment diagram

```mermaid
flowchart TB
    subgraph Client["Node: User device"]
        Browser["Web browser<br/>React SPA (static assets)"]
    end

    subgraph Host["Node: Docker host (dev machine or single server)"]
        subgraph Web["Container: web"]
            Static["Static file server<br/>serves SPA bundle"]
        end
        subgraph Api["Container: api"]
            FastAPI["FastAPI app (uvicorn)<br/>REST + WebSocket"]
        end
        DB[("Volume: SQLite database file")]
    end

    subgraph External["External system"]
        TMDBAPI["TMDB API (HTTPS)"]
    end

    Browser -- "HTTPS: load app" --> Static
    Browser -- "HTTPS REST /api/v1<br/>WSS room updates" --> FastAPI
    FastAPI -- "SQLAlchemy" --> DB
    FastAPI -- "HTTPS (API key from env)" --> TMDBAPI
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
        value: love|like|dislike|not_watched
        createdAt
    }
    class Movie {
        tmdbId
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
        isHost
    }
    class MoviePick {
        position: 1|2
    }
    class GenrePreference {
        genre
        kind: suggest|exclude
    }
    class Vote {
        castAt
    }
    class GroupRanking {
        scores
    }

    User "1" --> "1" TasteProfile
    TasteProfile "1" --> "*" Rating
    Rating "*" --> "1" Movie
    Room "1" --> "2..8" Participant
    Participant "*" --> "1" User
    Participant "1" --> "0..2" MoviePick
    Participant "1" --> "*" GenrePreference
    MoviePick "*" --> "1" Movie
    Room "1" --> "1" GroupRanking
    GroupRanking "1" --> "*" Movie : ranks
    Participant "1" --> "0..1" Vote
    Vote "*" --> "1" Movie
```

Participant count and ranges mirror BR-3, BR-4 and BR-6 in `product.md`. A Participant must have at least one MoviePick or GenrePreference in total (BR-4). Guest participants (without an account) are an open question; if allowed, `Participant.user` becomes optional.
