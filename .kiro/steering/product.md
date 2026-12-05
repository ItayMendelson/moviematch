---
inclusion: always
---

# Product: MovieMatch – Personal and Group Movie Discovery

MovieMatch helps individuals and groups choose a movie faster. It learns each user's long-term taste through quick ratings and combines it with what each person wants to watch right now.

This is an academic Spec-Driven Development project. Its main goal is to demonstrate a disciplined SDD process, so keep the product small. When a choice is between "more features" and "simpler, well-specified, well-tested", choose the simpler option.

Decision status labels used in all steering files:
- **Confirmed**: approved by the team.
- **Proposed**: a working default that the team has not approved. Raise it before you rely on it.
- **Open**: undecided. Do not invent a value. Ask, or leave it to the feature spec.

## Agreed scope (Confirmed)

The approved proposal is the source of truth for scope. Do not add features beyond it without team approval.

#[[file:docs/project-proposal.md]]

Explicitly out of scope: streaming services, social networking features, and custom machine-learning model training.

## Target users (Confirmed)

- **Individual viewers** who want personal recommendations.
- **Couples, families and groups of friends** who need to agree on one movie.

## Glossary

Use exactly these terms in specs, code, UI text and tests. One term per concept prevents mismatches between requirements and code.

| Term | Meaning | Do not call it |
| --- | --- | --- |
| Registered User | A person with a persistent personal account | member, customer |
| Guest | A person who joins one Movie Night Room without a permanent account | anonymous user |
| Participant | A Registered User or Guest who has joined a specific Room | player, attendee |
| Host | The Participant who created the Room | admin, owner |
| Movie | A title from the external movie data provider, referenced by the provider's ID | film, item |
| Rating | A Registered User's reaction to one Movie: Love, Like, Dislike or Skip | like, review, score |
| Taste Profile | A Registered User's long-term preferences, derived from their Ratings | model, persona |
| Onboarding | The first rating round that builds an initial Taste Profile | signup quiz |
| Personal Recommendation | A Movie suggested to one Registered User | suggestion |
| Movie Night Room (Room) | A temporary group session that others join with a Room Code | session, lobby, party |
| Room Code | The unique code used to join a Room | invite ID, PIN |
| Inspiration Movie | One of the 1–2 Movies a Participant picks to show what they want to watch now in this Room | favorite, session pick |
| Group Recommendation | A ranked list of candidate Movies for one Room | group suggestion |
| Vote | A Participant's vote on a Group Recommendation candidate | like, poll answer |
| Selected Movie | The Room's final choice | winner |

## Business rules

Confirmed:
1. **Accounts.** Registered Users have persistent accounts. A Guest can join a Room without creating a permanent account.
2. **Rating options.** The only Rating options are Love, Like, Dislike and Skip.
3. **Skip means "no opinion".** Skip is never a negative signal. It must not lower a Movie's score or count as a dislike. Skip may only be used to avoid showing the same Movie again.
4. **Taste refinement.** Registered Users build a Taste Profile through Onboarding and can keep rating Movies at any time to refine it.
5. **Recommendations.** MovieMatch provides both Personal Recommendations and Group Recommendations.
6. **Inspiration Movies.** Each Participant selects one or two Inspiration Movies per Room, no more and no fewer.
7. **Group ranking inputs.** Group Recommendations combine each Participant's long-term Taste Profile, when one exists, with all Participants' Inspiration Movies. A Guest has no Taste Profile, so only their Inspiration Movies count. A Guest's input must still affect the result.
8. **Voting.** Participants vote on Group Recommendations, and the Room ends with one Selected Movie.
9. **Ranking ownership.** The ranking is MovieMatch's own lightweight mechanism. It may use candidates and similarity data from the external provider, but the scoring logic stays ours (see `movie-data-api.md`).

Proposed:
- Ratings belong to Registered Users only. Guests do not rate Movies, because they have no Taste Profile to store them in.
- Only Participants of a Room can see or act in that Room.
- A Room becomes read-only after the Selected Movie is chosen.

## Open product decisions (resolve in Requirements or Design)

Do not hard-code values for these until a spec defines them.
- Number of Movies shown during Onboarding, and the minimum Ratings needed before Personal Recommendations appear.
- Numerical weights for Love, Like and Dislike.
- Recommendation scoring formulas.
- Relative weight of long-term taste vs. Inspiration Movies.
- Number of recommendations shown to users.
- Maximum Room size.
- Detailed voting workflow, who closes voting, and tie-breaking rules.
- Room and Guest expiry, and detailed retention periods (see `security-privacy.md`).
- UI language (English only, or also Hebrew/RTL) and the accessibility target level.

## UI/UX conventions

- **Mobile-first.** Groups usually choose a movie with phones in hand. Every screen must also work on a desktop browser.
- **Swiping is never the only input.** Every rating and voting action also has a visible button and is keyboard-accessible.
- **Explicit states.** Every data view shows a loading state, an empty state and a readable error state, including when the movie provider is unavailable.
- **Plain language.** UI text uses the glossary terms and is short. Error messages say what happened and what the user can do next.
- **Attribution.** Movie data and image attribution must be visible as the chosen provider requires (see `movie-data-api.md`).
- **Consistency over decoration.** Use one small set of reusable components and one styling approach.

## Diagrams

- UML Use Case diagram (actors: Guest, Registered User, Host, external movie data provider): **pending**. It will be created as PlantUML source with an image export under `docs/diagrams/`. Add the file reference here once the file exists.
