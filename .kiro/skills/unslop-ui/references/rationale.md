# Why this skill

**Recurring task.** The three plans contain a screen for every part of the app: sign-in, Onboarding,
recommendations, Rooms, preferences and voting. Each one needs the same steps: read the design, build,
look at the result, fix what is wrong.

**Why a skill and not only steering.** Steering says what our UI looks like, and Kiro loads it
for `.ts`, `.tsx` and `.css` files in `frontend/`. This skill is a procedure with a clear end, needed only when a screen
is built or reviewed. Colors, fonts and sizes stay in `frontend-conventions.md`, so there is one place
to change them.

**Why a custom skill.** General UI rules do not know our palette, our Room states or the rule that
movie data must not reach AI tools. This one is based on a general UI skill written by a team member,
cut down and tied to MovieMatch.

**How it differs from `task-done-check`.** That skill asks whether the acceptance criteria have passing
tests. A screen can pass all its tests and still be cramped or confusing.

**Limits.**
- The agent judges its own work, so a team member still looks at the final screenshots.
- The scan finds known patterns in the code. It cannot tell whether a screen looks good.
- Real posters are checked only by a person, because the loop runs on `FakeProvider`.

**Evidence of use.** `docs/ui/reviews/<screen>/`: the first and final screenshot of each screen, and
what the critique changed.
