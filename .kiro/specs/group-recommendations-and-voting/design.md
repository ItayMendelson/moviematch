# Design: Group Recommendations and Voting

Spec folder: `group-recommendations-and-voting`. Baseline: `requirements.md` on `main` at commit `b91de7d`, with the accepted changes RC-1 to RC-10 (`docs/REQUIREMENT-CHANGE-PROPOSALS.md`). Criteria are cited as `group-recommendations-and-voting N.M`, or `N.M` inside this file.

Status labels follow `product.md` (Confirmed, Proposed, Open). Decision IDs (D-n) refer to `docs/DECISIONS.md`. Values in [brackets] are tunable.

**Shared foundation:** defined once in steering (D-31): modules and error precedence in `structure.md`, the Movie Data Provider adapter (including the adult-content default, D-40) and `MovieCatalog` caching in `movie-data-api.md`, and Sessions, Guest tokens and Actor resolution in `security-privacy.md`. The runtime view is in `tech.md` and the UML Deployment diagram. The cleanup loop is in `structure.md`, Backend modules. The Taste Profile formula `T(c)` is in its section 3.2. Rooms, Participants, Session Preferences, `RoomGuard` and polling are in `movie-night-rooms/design.md`.

UML diagrams are PlantUML sources in `docs/diagrams/` (D-46). UI screens follow `.kiro/steering/frontend-conventions.md` (D-52).

---

## Overview

When every Participant has a valid Session Preference, the Host starts voting:
- The system builds a candidate pool from the Movie Data Provider and ranks it with MovieMatch's own group formula (BR-9). It stores up to [5] Ranked Movies and moves the Room to `voting`.
- Participants vote, one changeable Vote each (BR-14).
- The Host closes voting. A unique winner becomes the Selected Movie. A tie moves the Room to `awaiting_host_choice`, where the Host chooses among the tied Ranked Movies (BR-15, D-12).

Design goals:
- **Every Participant counts** (BR-7), including Guests and Participants without an initialized Taste Profile.
- **Current preferences outweigh long-term taste**: 70% Session Preference, 30% Taste Profile (D-22).
- **Fairness**: 80% mean plus 20% minimum Participant score (D-23).
- **Absolute suitability**: Participant scores are used as computed, in [0, 1], with no per-Participant rescaling (D-24).
- **Deterministic, explainable, pure ranking** that does not depend on a specific provider (2.7, 2.9).

## Architecture

The runtime view is the UML Deployment diagram (`docs/diagrams/deployment.puml`) with `tech.md`; the shared modules are in `structure.md`. This spec's components depend on each other as follows:
- **Routers** call `RoomGuard` (from `movie-night-rooms`), then `GroupRecommendationService` or `VotingService`.
- **`GroupRecommendationService`** uses `CandidatePoolBuilder`, `TasteProfileService` (taste spec) and the pure `ranking.group`.
- **`CandidatePoolBuilder`** and **`TasteProfileService`** use the shared `MovieCatalog`.
- **`VotingService`** uses only the database.

Only `CandidatePoolBuilder` and `TasteProfileService` reach the provider, and only while voting is being started. Voting, closing and selecting never call it (5.10, 6.1).

**UI.** The voting screens use the visual identity in `frontend-conventions.md` (D-52):
- **Ranked Movies:** a poster grid, each card showing rank, title, year and a "Match score" badge.
- **Votes:** each Ranked Movie card is a selectable card with its Vote count (4.10). The current Vote has the accent border, `aria-pressed="true"` and the tag "Your Vote" (7.6).
- **Tie:** in `awaiting_host_choice` the Host sees only the Tied Ranked Movies with frozen counts; other Participants see "Waiting for the Host to choose" (5.2, 5.3).
- **Host action:** "Start voting", "Close voting" or "Choose this movie" is the screen's one CTA.
- **Mockups:** [Group Recommendation and Vote](../../../docs/ui/vote.png), [Tie choice](../../../docs/ui/tie-choice.png), [Selected Movie](../../../docs/ui/selected.png). The Room states are in `movie-night-rooms` design "Architecture" (`room-states.puml`).

## Components and Interfaces

| Component | Responsibility | Criteria |
| --- | --- | --- |
| `GroupRecommendationService` | Start voting: checks, building inputs, the two-phase start (§3.4), storing the result | 1, 2.1 |
| `CandidatePoolBuilder` | Builds the deterministic, fair candidate pool from provider lists (§3.2) | 1.6, 1.7, 2.2 |
| `ranking.group` | Pure functions `session_score`, `participant_score`, `group_score`, `rank_group` (§3.3) | 2.2–2.11 |
| `VotingService` | Cast or change a Vote, close voting, resolve a tie, freeze Vote counts | 4, 5 |
| `RoomGuard` (from `movie-night-rooms`) | Precedence checks, including `ROOM_CLOSED` first among state codes | 1.9, 4.7, 5.9, 7.4 |

### 3.1 API (all under `/api`)

| Method and path | Purpose | Actor | Criteria |
| --- | --- | --- | --- |
| `POST /api/rooms/{code}/voting-start` | Generate the Group Recommendation and open voting | Host | 1 |
| `PUT /api/rooms/{code}/participants/{participant_id}/vote` with `{"movie_id": 27205}` | Cast or change the caller's Vote | that Participant | 4 |
| `POST /api/rooms/{code}/voting-close` | Close voting | Host | 5.1, 5.2, 5.7 |
| `PUT /api/rooms/{code}/selected-movie` with `{"movie_id": 27205}` | Choose among the tied Ranked Movies | Host | 5.3, 5.5, 5.6 |
| `GET /api/rooms/{code}` | Room view with the `voting` section below (polling, `movie-night-rooms` §3.2) | Participant | 3, 4.10, 5.8 |

`voting-start` and `voting-close` are action paths, which `structure.md` allows for actions that are not create, read, update or delete (D-43).

`voting` section of the Room view (null while `collecting`):

```json
{
  "ranked_movies": [
    {"rank": 1, "movie_id": 27205, "title": "…", "year": 2010, "poster_url": "…",
     "match_score": 50, "vote_count": 1, "details_available": true}
  ],
  "voted_participant_ids": [1, 3],
  "your_vote_movie_id": 27205,
  "tied_movie_ids": null,
  "selected_movie_id": null
}
```

- **`match_score`** is `round_half_up(100 · G)`, a whole number from 0 to 100. The UI shows it as a "Match score" badge (`frontend-conventions.md`). It is an aggregated suitability score, **not a probability** or a percentage chance (D-29, 3.1, 3.6). No per-Participant score is ever returned (3.2, BR-18).
- **Vote visibility.** Vote counts and who has voted are visible to all. Who voted for which Movie is not (D-12, 4.10).
- **Frozen counts.** In `awaiting_host_choice` and `closed`, `vote_count` comes from the counts frozen at close (5.2).
- **Missing details.** If no stored details exist, `details_available` is false and the UI shows the Movie ID, the rank and "Movie details are temporarily unavailable" (6.2).

### 3.2 Candidate pool (Confirmed: D-25, R-6, and the exclusion of Inspiration Movies, D-26)

**Lists per Participant** (all through `MovieCatalog`, so cached for [24] hours):

| Session Preference or profile | List(s) used, in this order |
| --- | --- |
| Inspiration Movie i | `L(i)` = the provider's recommendations for i. If empty, its similar list. If that is empty too, a genre list for i's genres (`discover_by_genres(genres(i))`). If i has no genres, nothing. |
| Two Inspiration Movies i₁, i₂ | `L(i₁)` and `L(i₂)` interleaved item by item, starting with i₁ (position 1) |
| Preferred Genre g | `discover_by_genres([g])`, page 1 |
| Initialized Taste Profile with some `a_g > 0.5` | After the session lists: `discover_by_genres([g*])` for the genre with the highest `a_g` (ties: lower genre ID) |

**Pool building (deterministic and fair).**
1. Sort the Participants by `participant_id`. Each has a queue: its session lists first, then its taste list.
2. Remove every Inspiration Movie of the Room from all queues (D-26).
3. Round-robin: in each round, every Participant in order contributes the next Movie from its queue that is not yet in the pool. A Participant with an empty queue is skipped.
4. Stop as soon as the pool has [100] Movies (7.1) or all queues are empty.
5. **Adult titles** are already excluded by the adapter (2.12, D-40, `movie-data-api.md` rule 11). **No other filters** are added (D-27). Movies a Participant rated `dislike` stay in the pool; their low taste match handles them.

**Edge cases.**
- **Empty pool:** 409 `NO_CANDIDATES`, and the Room stays `collecting` (1.6).
- **One to four Movies:** all of them are ranked. There is no filler source, because 2.8 allows fewer than [5].
- **Fairness of the pool:** every Participant whose queue has enough Movies contributes at least ⌊100 / n⌋ of the pool, with n Participants.

`R_i(c)` = 1 when c appears in `L(i)` and `L(i)` is a recommendations or similar list; otherwise 0. The genre-list fallback never sets `R_i`; genre overlap covers that case.

### 3.3 Scoring (Confirmed: D-21, D-22, D-23, D-24)

Inputs are MovieMatch types only. Each Participant brings their Session Preference (Inspiration Movies with genres and `L(i)` membership, or a Preferred Genre) and, only if initialized, their Taste Profile (`taste-profile-and-recommendations` §3.2, 7.5).

**Session score** `Sess_p(c)`, in [0, 1] (D-21):

```
J(X, Y)  = |X ∩ Y| / |X ∪ Y|                  genre overlap (Jaccard); J = 0 when X ∪ Y is empty
sim_i(c) = 0.5 · R_i(c) + 0.5 · J(genres(c), genres(i))
Sess_p(c) = max over p's Inspiration Movies i of sim_i(c)      matching either Inspiration Movie is enough
Sess_p(c) = 1 if g_p ∈ genres(c) else 0                        for a Preferred Genre g_p
```

**Participant score** `u_p(c)`, in [0, 1] (D-22):

```
u_p(c) = 0.7 · Sess_p(c) + 0.3 · T_p(c)        Taste Profile initialized
u_p(c) = Sess_p(c)                              otherwise, including every Guest
```

`T_p(c)` uses the rating weights love +2, like +1, dislike −2, with `skip` removed (D-19). Scores are **not** rescaled per Participant (D-24). A Participant whose session matches nothing scores low on every candidate. That counts in the mean and in the minimum.

**Group score** `G(c)`, in [0, 1] (D-23):

```
G(c) = 0.8 · mean_p u_p(c) + 0.2 · min_p u_p(c)
```

**Ranking** (2.7, 2.8, 2.10, 2.11):
- Participants are summed in `participant_id` order, so the floating-point result is identical on every run.
- Candidates are sorted by `G` rounded to 6 decimals, descending, then by ascending Movie ID (integer, D-34).
- The first [5] are kept and get ranks 1, 2, … in order. Each Movie appears at most once because the pool has no duplicates.
- `ranked_movies.score` stores `G` rounded to 6 decimals.

Pure interface:

```python
def rank_group(candidates: list[Movie], participants: list[ParticipantInput], limit: int = 5) -> list[RankedResult]: ...
# ParticipantInput = (participant_id, inspirations: list[(Movie, frozenset[int] similarity_ids)],
#                     preferred_genre_id: int | None, taste: TasteProfile | None)
```

### 3.4 Starting voting (D-44)

Network calls should not run while SQLite's write lock is held, and the result must match the final Session Preferences.
1. **Checks** (in the order of `structure.md`, Error precedence):
   - 401 when not signed in;
   - 404 `ROOM_NOT_FOUND`;
   - 403 `NOT_A_PARTICIPANT` (1.9);
   - 409 `ROOM_CLOSED`;
   - 403 `HOST_ONLY` (1.2);
   - 409 `ROOM_NOT_COLLECTING` (1.5);
   - 409 `NOT_ENOUGH_PARTICIPANTS` (1.4);
   - 409 `PREFERENCES_INCOMPLETE` with the display names that lack one (1.3).
2. **Warm the cache, no lock.** Load Taste Profiles and fetch every provider list needed into the cache. On `ProviderUnavailable`, answer 503 `PROVIDER_UNAVAILABLE`, keep `collecting`, and let the Host retry (1.7).
3. **Rank under `BEGIN IMMEDIATE`.** Re-read the Room and its Session Preferences, and re-run the checks. Build the pool and rank. Lists come from the cache.
   - The provider is never called while the lock is held. If a Participant changed a preference after step 2 and a list is missing, roll back, release the lock and repeat from the fetch in step 2, at most [3] attempts in total.
   - If a list is still missing after the last attempt, answer 503 `PROVIDER_UNAVAILABLE`; the Room stays `collecting` and the Host may retry.
4. **Store the result.** An empty result gives 409 `NO_CANDIDATES` (1.6). Otherwise insert the Group Recommendation and Ranked Movies, set state `voting`, increment `version`, record Activity and commit. Polling shows the change within [5] seconds (1.8).

The ranking always uses the preferences read under the lock (1.10).

### 3.5 Voting and closing

**Vote** (`BEGIN IMMEDIATE`), checks in order:
1. 403 `NOT_A_PARTICIPANT` (4.7).
2. 409 `ROOM_CLOSED`.
3. 403 `FORBIDDEN` when `participant_id` is not the caller (4.8).
4. 409 `VOTING_NOT_OPEN` in `collecting` (4.5), or 409 `VOTING_CLOSED` in `awaiting_host_choice` (4.6).
5. 400 `INVALID_VOTE_TARGET` when the Movie is not a Ranked Movie of this Room (4.4).
6. 409 `DUPLICATE_VOTE` when it equals the current Vote (4.3).
7. Otherwise, upsert the one Vote row of the Participant (4.1, 4.2).

Writes are serialized, so of two simultaneous requests the one processed last is kept (4.9). Guest Votes are handled the same way (4.11). When an account is deleted while `voting`, its Vote row is deleted and counts are derived again on the next read (4.12).

**Close**, checks in order: 403 `HOST_ONLY` (5.4); 409 `VOTING_NOT_OPEN` in `collecting` or `awaiting_host_choice` (5.7). Then count the Votes per Ranked Movie:
- **One highest count:** that Movie becomes the Selected Movie and the Room becomes `closed` (5.1).
- **Two or more share the highest count**, including the case with no Votes, where all Ranked Movies tie: store `tied_movie_ids` (in rank order) and `frozen_vote_counts`, and set `awaiting_host_choice` (5.2).

**Select**, checks in order: 403 `HOST_ONLY` (5.4); 409 `NO_TIE_TO_RESOLVE` in `collecting` or `voting` (5.6); 400 `INVALID_SELECTION` for a Movie not in `tied_movie_ids` (5.5). Then set the Selected Movie and `closed` (5.3). Any later change gets 409 `ROOM_CLOSED` (5.9).

None of these call the provider (5.10, 6.1).

## Worked examples

Genres: SF = Sci-Fi, Act = Action, Dra = Drama, Com = Comedy. Dana's Taste Profile is the one in `taste-profile-and-recommendations` §3.2: `a_SF = 0.85`, `a_Dra = 0.75`, `a_Act = 0.60`, `a_Com = 0.417`.

### 4.1 A Room with three kinds of Participant

- **Dana:** Registered, initialized, Preferred Genre Comedy.
- **Eli:** Registered, not initialized, one Inspiration Movie M (SF, Act).
- **Gal:** Guest, Preferred Genre Drama.

Candidates:
- A (SF, Act), which is in `L(M)`.
- B (Com, Dra).
- C (Com).
- D (Dra, SF).

| | A | B | C | D |
| --- | --- | --- | --- | --- |
| Dana `Sess` | 0 | 1 | 1 | 0 |
| Dana `T` | 0.725 | 0.583 | 0.417 | 0.800 |
| **Dana u = 0.7·Sess + 0.3·T** | 0.2175 | 0.875 | 0.825 | 0.240 |
| Eli: R, J with M | 1, 1 | 0, 0 | 0, 0 | 0, 1/3 |
| **Eli u = Sess = 0.5·R + 0.5·J** | 1.000 | 0 | 0 | 0.167 |
| **Gal u = Sess** | 0 | 1 | 0 | 1 |
| mean | 0.4058 | 0.6250 | 0.2750 | 0.4689 |
| min | 0 | 0 | 0 | 0.1667 |
| **G = 0.8·mean + 0.2·min** | 0.3247 | **0.5000** | 0.2200 | 0.4084 |
| Match score | 32 | 50 | 22 | 41 |

Ranking: B, D, A, C.

**Current preferences come first.** Dana's taste prefers D (0.80) over C (0.417). Her Comedy preference still gives C 0.825 and D 0.240.

**A Guest counts through the Session Preference alone (2.4).** Without Gal, the same Room would give:
- A: mean 0.6088, min 0.2175, G = 0.5305
- B: G = 0.3500
- C: G = 0.3300
- D: mean 0.2033, min 0.1667, G = 0.1960

That ranking is A, B, C, D. Gal's Drama preference moves B to first place and D from last to second.

### 4.2 What the minimum term does

| Candidate | Participant scores u | mean | min | G |
| --- | --- | --- | --- | --- |
| P | (1.0, 0.0) | 0.500 | 0.0 | 0.400 |
| R | (0.9, 0.2) | 0.550 | 0.2 | 0.480 |
| Q | (0.5, 0.5) | 0.500 | 0.5 | **0.500** |
| S | (1, 1, 0) | 0.667 | 0.0 | **0.533** |
| T | (0.4, 0.4, 0.4) | 0.400 | 0.4 | 0.400 |

- **Compromise:** with two Participants, Q beats R, which beats P, although R has the highest mean.
- **Majority:** with three Participants, S (two fully satisfied) still beats T (everyone lukewarm), because the mean keeps 80% of the weight.

### 4.3 Two Inspiration Movies

Eli gives M (SF, Act) and N (Com), and candidate C (Com) is in neither similarity list.
- `sim_M(C) = 0.5·0 + 0.5·0 = 0`
- `sim_N(C) = 0.5·0 + 0.5·1 = 0.5`
- `Sess_Eli(C) = max(0, 0.5) = 0.5`

A Movie that fits one of the two moods scores as well as it fits that mood.

### 4.4 Why taste cannot override a session preference

For an initialized Participant and two candidates a and b:

```
u(a) − u(b) = 0.7 · ΔSess + 0.3 · ΔT,   with ΔT > −1
```

So `ΔSess > 3/7 ≈ 0.43` always gives `u(a) > u(b)`. For a Preferred Genre, `ΔSess` is 0 or 1. Taste therefore only orders candidates within "matches my genre" and within "does not match", never across.

## Data Models

These are preliminary relational tables. Room, Participant and Session Preference tables are in the `movie-night-rooms` design.

| Table or column | Content | Keys and rules |
| --- | --- | --- |
| `rooms.selected_movie_id` | Selected Movie, null until `closed` | — |
| `rooms.tied_movie_ids` | JSON list in rank order, set when entering `awaiting_host_choice` | — |
| `rooms.frozen_vote_counts` | JSON map from Movie ID to count, set at close | — |
| `group_recommendations` | `room_id`, `generated_at` | PK `room_id`, so at most one per Room; FK ON DELETE CASCADE |
| `ranked_movies` | `room_id`, `rank` (1–5), `movie_id`, `score` (G, 6 decimals) | PK (`room_id`, `rank`); unique (`room_id`, `movie_id`) (2.11); FK cascade |
| `votes` | `participant_id`, `room_id`, `movie_id`, `cast_at` | PK `participant_id`, so one Vote per Participant (BR-14); FK (`room_id`, `movie_id`) → `ranked_movies` (4.4); FK cascade from `participants` and `rooms` |

Ranked Movie details come from the shared `movies` table, which was filled when the lists were fetched. Rooms expire after [24] hours, well within the cache limits (D-28).

## Correctness Properties

All ranking properties are property-based tests with Hypothesis (D-37), as the note on Requirement 7 requires for 2.2–2.8, 2.10 and 2.11.

### Property 1: Every Participant counts (PBT)

For any inputs, Participant p and candidate c, raising `u_p(c)` by δ > 0 with everything else fixed raises `G(c)` by at least 0.8·δ/n.

**Validates: Requirements 2.2, 2.4** (also BR-7)

### Property 2: Taste only when initialized (PBT)

For any Participant without an initialized Taste Profile, `u_p = Sess_p`. For one with an initialized profile, `u_p = 0.7·Sess_p + 0.3·T_p`.

**Validates: Requirements 2.3, 2.4**

### Property 3: A Guest's Preferred Genre has effect (PBT)

For any Room in which a Guest has Preferred Genre g, and any other genre h: replacing g by h changes `G(c)` by at least 0.8/n for every candidate c that has exactly one of g and h.

**Validates: Requirements 2.5**

### Property 4: Skip invariance (PBT)

For any inputs, adding, removing or changing `skip` Ratings of any Participant changes no `G(c)` and no ranking.

**Validates: Requirements 2.6** (also BR-3)

### Property 5: Determinism (PBT)

For any inputs, shuffling the order of candidates and Participants gives identical Ranked Movies, scores and order. Equal rounded scores are ordered by ascending Movie ID.

**Validates: Requirements 2.7**

### Property 6: Shape (PBT)

For any inputs, at most [5] Ranked Movies, ranks 1..k without gaps, and no Movie twice.

**Validates: Requirements 2.8, 2.10, 2.11**

### Property 7: Bounds (PBT)

For any inputs, every `Sess`, `u` and `G` lies in [0, 1].

**Validates: Requirements 2.1** (also D-21–D-23)

### Property 8: Session priority (PBT)

For any initialized Participant and candidates a and b with `Sess(a) − Sess(b) > 3/7`, `u(a) > u(b)`.

**Validates: Requirements 2.2, 2.3** (also D-22)

### Property 9: Fairness (PBT)

For any two candidates with equal mean Participant score, the one with the higher minimum has the higher `G`.

**Validates: Requirements 2.2** (also D-23)

### Property 10: Purity

`ranking.group` imports nothing from `providers/`, `models/` or the network, clock or random modules (static check).

**Validates: Requirements 2.1, 2.9**

### Property 11: Pool (PBT)

For any provider lists, the pool is the same on every run, contains no Inspiration Movie of the Room, has at most [100] Movies, and each Participant with enough Movies in its queue contributes at least ⌊100/n⌋.

**Validates: Requirements 2.13, 7.1** (also R-6, D-26)

### Property 12: One Vote (stateful PBT)

For any interleaving of Vote requests, every Participant has at most one Vote, equal to the last one processed.

**Validates: Requirements 4.1, 4.2, 4.3, 4.9**

### Property 13: Close outcome (PBT)

For any Vote counts at close, a unique maximum gives `closed` with that Movie. Otherwise the result is `awaiting_host_choice`, with `tied_movie_ids` exactly the Movies at the maximum, and all Ranked Movies when there are no Votes.

**Validates: Requirements 5.1, 5.2**

### Property 14: Closed wins

For any change request on a `closed` Room, the answer is 409 `ROOM_CLOSED`.

**Validates: Requirements 5.9**

### Property 15: No provider calls after the start

With `FakeProvider` set to fail, voting, closing and selecting give the same responses as with it working.

**Validates: Requirements 5.10, 6.1**

## Error Handling

| Situation | Response | Criteria |
| --- | --- | --- |
| A non-Host starts or closes voting, or selects | 403 `HOST_ONLY` | 1.2, 5.4 |
| Someone lacks a valid Session Preference | 409 `PREFERENCES_INCOMPLETE` with their display names; stays `collecting` | 1.3 |
| Fewer than [2] Participants | 409 `NOT_ENOUGH_PARTICIPANTS` | 1.4 |
| Start while `voting` or `awaiting_host_choice` | 409 `ROOM_NOT_COLLECTING` | 1.5 |
| Empty candidate pool | 409 `NO_CANDIDATES`; stays `collecting` | 1.6 |
| Provider failing during the start | 503 `PROVIDER_UNAVAILABLE`; stays `collecting`; the Host may retry | 1.7 |
| Not a Participant | 403 `NOT_A_PARTICIPANT` | 1.9, 3.5, 4.7 |
| Same Vote again | 409 `DUPLICATE_VOTE`; counts unchanged | 4.3 |
| Vote for a Movie that is not Ranked | 400 `INVALID_VOTE_TARGET` | 4.4 |
| Vote while `collecting` | 409 `VOTING_NOT_OPEN` | 4.5 |
| Vote while `awaiting_host_choice` | 409 `VOTING_CLOSED` | 4.6 |
| Another Participant's Vote | 403 `FORBIDDEN` | 4.8 |
| Selecting a Movie that is not tied | 400 `INVALID_SELECTION` | 5.5 |
| Selecting while `collecting` or `voting` | 409 `NO_TIE_TO_RESOLVE` | 5.6 |
| Closing while `collecting` or `awaiting_host_choice` | 409 `VOTING_NOT_OPEN` | 5.7 |
| Any change to a `closed` Room | 409 `ROOM_CLOSED`, which takes precedence | 5.9 |
| Ranked Movie without stored details | Movie ID, rank and "Movie details are temporarily unavailable" | 6.2 |

## Testing Strategy

| Level | Scope | Notes |
| --- | --- | --- |
| Unit, property-based (Hypothesis) | `ranking.group`, `CandidatePoolBuilder` | Properties 1–11. The examples in "Worked examples" are fixed cases; their numbers are the expected values. |
| Integration (FastAPI test client, temporary SQLite, `FakeProvider`) | Every criterion of Requirements 1, 3, 4, 5 and 6 | One named test per criterion. Properties 13–15. |
| Stateful tests (Hypothesis) | Random sequences of vote, change, close, select and account deletion | Properties 12 and 14, and frozen counts |
| Concurrency | Two parallel Vote requests from one Participant | 4.9 |
| Frontend component (Vitest) | Ranked list with "Match score" label, current Vote marked with text (7.6), tie choice for the Host, missing-details notice | 3.1, 3.3, 6.2, 7.6 |
| End-to-end (Playwright, `FakeProvider`) | Journey 3: start voting → two Votes → close → tie → Host selects → all browsers show the Selected Movie | 1, 4, 5 |
| Performance | Pure ranking benchmark with [8] Participants and [100] candidates, 100 runs (7.1); `httpx` load script for Vote and close (7.2); polling timeliness (7.3); in the reference environment (D-17) | 7.1–7.3 |
| Security | One negative test per Host-only and Participant-only endpoint | 7.4 |
| Accessibility | axe checks on voting screens, plus a manual keyboard pass | 7.5, 7.6 |

## Sequence diagrams and data flows

Each diagram is shown as its PNG export, followed by its editable PlantUML source.

### 9.1 Start voting
![Sequence diagram: start voting](../../../docs/diagrams/seq-start-voting.png)

Source: `docs/diagrams/seq-start-voting.puml`.

#[[file:docs/diagrams/seq-start-voting.puml]]

### 9.2 Close voting with a tie, then the Host selects
![Sequence diagram: close voting with a tie](../../../docs/diagrams/seq-close-tie.png)

Source: `docs/diagrams/seq-close-tie.puml`.

#[[file:docs/diagrams/seq-close-tie.puml]]

## Architectural trade-offs

| Decision | Chosen | Alternative | Why |
| --- | --- | --- | --- |
| Participant score scale | Absolute scores in [0, 1] (D-24) | Min-max rescaling per Participant (R-4, rejected) | Keeps real suitability. Rescaling would stretch tiny differences, so a Participant with no real preference would steer the result as hard as one with a strong preference. |
| Aggregation | 0.8·mean + 0.2·min (D-23) | Pure mean, or pure minimum ("least misery") | The mean respects the majority, and the minimum adds protection against leaving one person unhappy (§4.2). Both are easy to explain. |
| Two Inspiration Movies | Maximum of the two similarities (D-21) | Mean | Inspiration Movies express alternative moods. The mean would punish a Movie that fits one mood perfectly. |
| Current vs. long-term | 70 / 30 (D-22) | 50 / 50 | Taste can never cancel a genre match (§4.4), which matches the product promise "what you feel like now". |
| Candidate pool | Round-robin across Participants, capped at [100] (D-25) | Take all lists in order | Every Participant reaches the pool even when others have long lists. The cap keeps 7.1. |
| Recommendation lifetime | Computed once at start and stored | Recompute on every view | Votes need a stable target (4.4). Closing and outages need no provider (5.10, 6.1). |
| Start concurrency | Warm the cache without a lock, then rank under the lock; if a list is missing, release the lock and repeat, at most [3] attempts (D-44) | Fetch the missing list inside the write lock | A provider call can take up to 15 seconds under rule 10, longer than other writers wait for the lock. Uses the preferences read under the lock. |

## Requirements traceability

| Requirement | Design elements | Properties | Main test levels |
| --- | --- | --- | --- |
| 1. Start voting | `GroupRecommendationService` §3.4, §9.1 | 11, 14 | integration, end-to-end |
| 2. Ranking properties | `ranking.group` §3.3, `CandidatePoolBuilder` §3.2, examples "Worked examples" | 1–11 | unit (PBT) |
| 3. Show the Group Recommendation | Room view `voting` section §3.1, `ranked_movies` | 6 | integration, component |
| 4. Vote | `VotingService` §3.5, `votes` | 12, 14 | integration, stateful, concurrency |
| 5. Close and choose | `VotingService` §3.5, `rooms` columns "Data Models", §9.2 | 13, 14, 15 | integration, stateful, end-to-end |
| 6. Provider failures after start | Stored recommendation, `movies` details "Data Models" | 15 | integration |
| 7. Non-functional | "Testing Strategy" performance, security, accessibility | 10 | performance, security, accessibility |

## Risks

Likelihood and impact are the team's estimates (Low, Medium, High). Each risk names how the design reduces it and how the team will notice it.

| Risk | Likelihood | Impact | Mitigation in this design | Early signal |
| --- | --- | --- | --- | --- |
| The group formula produces results the group feels are unfair | Medium | Medium | Mean plus minimum (D-23), session priority (§4.4), the worked examples in "Worked examples" as fixed tests, and bracketed weights that change only through `docs/DECISIONS.md` | Team Rooms during the beta; Properties 1, 8 and 9 |
| Starting voting is slow with [8] Participants because of provider calls | Medium | Medium | Lists fetched once and cached for [24] hours, before the write lock (D-44); the pool is capped at [100]; ranking is pure and in memory | Ranking benchmark for 7.1 and the start-voting timing in the end-to-end test |
| Participants keep changing preferences while the Host starts voting, so every attempt misses a list (D-44) | Low | Low | At most [3] attempts, then 503 and the Host may retry; a list already in the cache never causes a repeat | Logged count of repeated attempts |
| Niche Session Preferences give an empty or very small candidate pool | Low | Medium | Fallback from recommendations to similar to genre lists (§3.2); fewer than [5] Ranked Movies allowed (2.8); 409 `NO_CANDIDATES` keeps the Room open | Integration tests for 1.6 and 2.8 |
| Ties are frequent in small Rooms | Medium | Low | The Host chooses among the tied Movies (BR-15, §3.5); frozen counts keep the choice transparent | Close-outcome Property 13 |
