---
inclusion: always
---

# MovieMatch: Product and Domain Context

Persistent, cross-cutting context. Feature-level behavior belongs in `.kiro/specs/`, not here.

## Problem and users
Choosing a movie is slow, and slower in groups whose members have different tastes and moods.
Target users: individual viewers, couples, families, groups of friends.

## Value
Cut the time to pick a movie by combining each person's long-term taste with what they currently want to watch, then letting the group vote.

## Scope (in)
- Swipe-style onboarding and continuous rating to build a taste profile.
- Personal recommendations from accumulated ratings.
- Movie Night Rooms: temporary group sessions joined by a unique room code.
- Session Preferences: each participant says what they want tonight, either by naming movies, by suggesting genres (when they don't know a specific film), or by excluding genres (for example "no horror").
- Ranked group recommendations, then voting to choose one movie.
- Movie data from an external API (TMDB is the current choice) plus a lightweight, explainable ranking mechanism.

## Out of scope (do not build, do not propose)
- Streaming playback or streaming-service integration.
- Social networking (friends lists, feeds, comments, messaging).
- Training custom machine-learning models.

## Glossary (use these terms exactly in specs and code)
- **Taste Profile**: a user's accumulated ratings and derived genre/feature weights.
- **Rating**: a swipe outcome on a movie: `love`, `like`, `dislike`, or `not_watched` (shown to users as "Haven't watched").
- **Room**: a temporary group session identified by a Room Code.
- **Room Code**: short unique code used to join a Room.
- **Host**: the participant who created the Room.
- **Participant**: a user in a Room.
- **Session Preferences**: everything one Participant submits for the current Room: Movie Picks, Genre Suggestions, Genre Exclusions.
- **Movie Pick**: a specific movie a Participant currently wants to watch.
- **Genre Suggestion**: a genre (or sub-genre such as rom-com) a Participant would like tonight, used when they have no specific movie in mind.
- **Genre Exclusion**: a genre a Participant does not want tonight (for example horror).
- **Group Ranking**: ordered list of candidate movies for a Room.
- **Vote**: a Participant's choice among the top-ranked candidates.

## Business rules (proposed defaults; IDs are used for traceability)
Values in brackets are team defaults to confirm during requirements.
- BR-1: A Taste Profile is considered "initialized" after at least [10] ratings that are not `not_watched`.
- BR-2: A Room Code is unique among active Rooms and [6] characters long.
- BR-3: A Room holds at most [8] Participants.
- BR-4: Each Participant's Session Preferences contain at most 2 Movie Picks, at most [3] Genre Suggestions, and any number of Genre Exclusions, with at least one item in total. A genre cannot be both suggested and excluded by the same Participant.
- BR-5: Group Ranking uses each Participant's Taste Profile and Session Preferences; no Participant's input may be ignored.
- BR-6: Each Participant has exactly one active Vote per Room and may change it until voting closes.
- BR-7: Only the Host can start voting and close voting. Ties are broken by Group Ranking score, then by earliest submitted vote.
- BR-8: A Room expires after [24 hours] of inactivity and its data is deleted (see `business-and-legal.md`).
- BR-9: Movies a Participant rated `dislike` are excluded from that Participant's personal recommendations.
- BR-10: A `not_watched` Rating is a neutral signal: it does not count toward BR-1, does not change Taste Profile weights, and the movie stays eligible for recommendations.
- BR-11: A Genre Exclusion from any Participant removes movies of that genre from the Group Ranking (veto). [Alternative to confirm: a strong score penalty instead of removal.]
- BR-12: If exclusions leave fewer than [3] candidate movies, the system tells the Room which exclusions caused it and does not silently ignore them.
- BR-13: A Genre Suggestion raises the score of movies in that genre in the Group Ranking; a Movie Pick raises the score of that exact movie and, to a lesser degree, of similar movies.
- BR-14: Movie Picks, Genre Suggestions and Genre Exclusions are visible to the Room (they are shared on purpose); full Ratings and Taste Profiles are private (see `business-and-legal.md`).

## Core user journeys
1. New user rates movies via swipes (love, like, dislike, haven't watched) and sees personal recommendations.
2. Host creates a Room and shares the code. Participants join and submit Session Preferences: a movie or two, a genre, an exclusion, or a mix.
3. System produces a Group Ranking; participants vote; the chosen movie is shown to all.
