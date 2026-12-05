# MovieMatch – Personal and Group Movie Discovery

## Problem

Finding a movie to watch can be a frustrating and time-consuming experience. Users often spend significant time browsing movie catalogs without finding suitable options. This problem becomes even more challenging in group viewing situations, where participants have different personal tastes and current viewing preferences.

## Target Users

Individual movie viewers, couples, families, and groups of friends looking for a simple and efficient way to discover and select movies.

## Expected Value

MovieMatch aims to reduce the time and effort required to choose a movie by providing personalized and group-based recommendations. The system learns users' movie preferences through an interactive rating experience and combines long-term personal tastes with current viewing preferences to support more relevant recommendations and shared decisions.

## Proposed Scope

MovieMatch will be a web-based application with the following core features:

- Interactive Onboarding: Users rate a selection of movies through a swipe-style interface to establish an initial personal taste profile.

- Continuous Taste Refinement: Users can continue rating movies and update their preferences over time.

- Personal Recommendations: The system provides movie recommendations based on each user's accumulated preferences.

- Movie Night Rooms: Users can create temporary group viewing sessions and invite other participants using a unique room code.

- Session-Based Preferences: Each participant selects one or two movies that represent what they are currently interested in watching.

- Group Recommendations and Voting: The system combines personal tastes and session-based preferences to generate ranked group recommendations, allowing participants to vote and select a movie together.

- External Movie Data Integration: The system utilizes an external movie data and recommendation API, such as TMDB, together with a lightweight ranking mechanism.

To maintain a manageable scope, the project will exclude streaming services, social networking features, and custom machine-learning model training.
