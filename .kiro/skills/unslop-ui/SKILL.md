---
name: unslop-ui
description: Build or review a MovieMatch screen so that it looks designed, not AI-generated. Use when creating, restyling or reviewing any screen, component, form or dialog in frontend/, including spec tasks that say "Build the ... screen". Runs a loop of deciding, building, taking screenshots, critiquing and fixing. Not for backend work, tests or diagrams.
---

# Unslop UI

These rules remove what makes a UI look generated. They do not make it beautiful by themselves:
that comes from a clear direction, real content and looking at the result.

Remove decoration, never space or emphasis. A screen can pass every "no" rule and still look
worse, because it became flat and cramped. When a rule and good spacing conflict, spacing wins.

## What wins when sources disagree

1. The acceptance criteria in `.kiro/specs/`.
2. `.kiro/steering/frontend-conventions.md`: the source of truth for colors, fonts, sizes,
   spacing, components, states and accessibility. This skill never repeats its values.
3. The mockups in `docs/ui/`.
4. The rules of this skill.

If steering or a mockup breaks a rule below, say so once and ask the team. Do not "fix" one screen
on its own, because a screen that does not match the rest is worse.

## Workflow

For a small change, such as one button or one field, do steps 1, 4, 5 and 6 only.
When restyling, first list what already works and keep it.

1. **Look first.** Read `frontend-conventions.md`, the criteria the task cites, the screen's mockup
   in `docs/ui/`, the shared components and two neighboring screens. Reuse what exists. For a screen
   without a mockup, start from the closest one.
2. **Decide in five lines** before writing code: the user's one job here, the visual anchor, the
   single CTA, the type sizes, and what color means. Then write success criteria: the cited
   acceptance criteria that can be seen, plus the cases for this screen in
   [screen-checks.md](references/screen-checks.md).
3. **Learn from real apps** when the layout is still unclear. Ask the team for one or two apps that
   solve the same screen well, and borrow the structure, not the branding. Never claim to have
   looked at an app that you did not open.
4. **Build** with `FakeProvider` content, existing components and design tokens. Follow
   [ui-rules.md](references/ui-rules.md).
5. **Critique screenshots** (see below). Go through `ui-rules.md` and the screen's cases, then ask of
   every element: "would anyone miss this?" Look at each block at full size, because a shrunken
   overview hides cramped text. For a restyle, compare before and after side by side.
6. **Fix, take new screenshots and critique again** until a full pass finds nothing. Never hand over
   the first version. Judge what the screenshot shows, not what the code should do. If something
   still fails after three rounds, stop and report it.
7. **Report** with the template in [review-template.md](assets/review-template.md): how each success
   criterion was met, what changed between the first and final version, and what was not checked.

## Screenshots

Take them at 390 × 844 and 1280 × 800, in the dark theme and the light theme.

The app always starts dark and ignores the browser's color scheme (D-67), so `--color-scheme`
does not change the theme. A plain command gives the dark theme:

```bash
npx playwright screenshot --viewport-size=390,844 --full-page <url> <file>.png
```

For the light theme, set `mm_theme` to `light` in `localStorage` before the page loads, inside a
Playwright script:

```js
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
await context.addInitScript(() => window.localStorage.setItem('mm_theme', 'light'));
const page = await context.newPage();
await page.goto(url);
await page.screenshot({ path: 'file.png', fullPage: true });
```

- **Use `FakeProvider` only.** Never open a screen with real TMDB data for this loop. A screenshot
  with real posters would pass provider content to the AI agent and into the repository, which
  `movie-data-api.md` rules 9 and 12 forbid. A team member checks the real posters by eye.
- For screens behind sign-in, or a Room in a given state, take the screenshot inside a Playwright
  script that sets the state up. Use invented names. Never commit a saved session file.
- If the app or Playwright cannot run, say that the screen was not checked visually. Do not judge
  its looks from the code.

## Scan

Run it on the changed files before the last critique. It needs only Python:

```bash
uv run python .kiro/skills/unslop-ui/scripts/scan_ui.py frontend/src/pages/RoomPage.tsx
```

A hit is a question to answer, not always a mistake: capitals on a poster placeholder are part of
the design. Fix it, or give the reason in the report. A clean scan does not mean the screen looks
good, and it does not replace the screenshots.

## Evidence

For each new screen, save to `docs/ui/reviews/<screen>/`: `first.png`, `final.png` (same width and
theme) and `review.md` from the template. Keep `first.png` even when it is ugly, because it shows what
the loop changed. Never recreate it afterwards. Record only checks that were really run.
Keep nothing else except at most one extra image that shows the other theme and size. Save the working
screenshots outside the repository, for example in `/tmp`. When `review.md` records a result that was
seen on a screenshot which is not kept, it says "checked on a screenshot, not kept".

## Rules

- This skill judges how a screen looks and reads. `task-done-check` judges whether its criteria have
  passing tests. A screen task needs both.
- Do not change tokens, requirements or mockups to make a screen pass. Propose the change to the team.
- Ask before adding a dependency, including an icon set (`tech.md`, Dependency policy).
- A team member looks at the final screenshots before the pull request is merged.

## Permissions and maintenance

- The scan only reads the files it is given. It writes nothing and uses no network.
- When a token or component rule changes, change `frontend-conventions.md` only. When a spec adds a
  screen or a state, add it to `screen-checks.md`. After changing the scan, run its tests:

```bash
uv run --with pytest python -m pytest .kiro/skills/unslop-ui/scripts
```
