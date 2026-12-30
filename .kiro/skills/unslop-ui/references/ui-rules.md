# UI rules

Values such as colors, sizes, spacing and radii are in `.kiro/steering/frontend-conventions.md`.
These rules say how to use them well.

## Color and surface

- Use tokens only. A color written directly in a component is a mistake.
- Color carries meaning: the CTA, a Rating, a status, the current Vote, an error. Icons, labels and
  normal rows stay neutral, so the one colored thing stands out.
- No glows, shadows, colored left borders, or grid, dot or noise backgrounds.
- Fewer borders. Separate with space first, then a light fill, then a line. When you remove a box or
  a line, replace it with more space than it had. Controls keep the border steering requires.

## Posters and images

- The poster is the visual anchor of every screen that shows Movies. Cut text to make room for it.
  Screens without Movies have another anchor, such as the Room Code letter board.
- Reserve the poster's space before it loads, so nothing moves when it arrives.
- A missing or broken poster shows the title placeholder at the same size, never a broken image.
- Do not draw fake posters or photos with SVG or CSS shapes. The title placeholder is enough.

## Type

- Use three or four sizes per screen, from the steering scale. Build the rest of the hierarchy with
  weight and color. Do not make everything one size.
- No eyebrow labels: the small, spaced, uppercase tag above a heading.
- Do not squeeze text beside a wide control. If a label wraps into a narrow column, shrink the
  control or stack them.
- Long titles and names wrap or are cut cleanly. They never push a button or a count off its place.

## Layout and space

- Group related things with clearly different gaps, never one equal gap. Each level is about three
  times the one inside it, for example 8, 24 and 48 px, or 4, 12 and 32 px in a dense list.
- Every block has one lead, the thing people look for: a title, a rank, a Room Code. If you squint
  and nothing stands out, the block failed.
- Larger text needs larger gaps. Line height is not a gap: facts in one block need at least 4 px
  between them, and an action needs at least 12 px between it and the facts.
- Put controls next to what they change. The CTA stays in the action bar, as steering says.
- Align to shared edges. Numbers in a column, such as Match scores and Vote counts, are right-aligned
  with `tabular-nums`.
- Do not turn values into a sentence to save a row. Keep them as short labeled values.
- On a desktop width, use the extra space for larger posters or more columns. Do not stretch one
  phone column across the page.

## Words

- Delete text that repeats the label or explains the obvious. Skip greetings.
- Use the glossary terms of `product.md`, not internal names: "Match score", never "G(c)" or an error
  code.
- No marketing words: seamless, effortless, elevate, unlock, reimagined, powerful, curated,
  supercharge, game-changing, cutting-edge.
- Buttons name the action: "Join Room", not "Submit", "OK" or "Confirm".
- Errors name the cause, mark the field and offer the fix. "Try again" is right only when repeating
  the action can help, such as when movie data is unavailable. Where a criterion gives the exact
  message, use it.
- No em dashes, middots, pipes or decorative symbols in UI text. Use space, a new line or a comma.
- One format for dates and one for numbers in the whole app.
- Never invent numbers, reviews or claims.

## Icons

- Emoji are not icons. Use one icon set with one stroke width, and record its license in
  `docs/THIRD_PARTY.md`.
- No sparkles icon, including beside recommendations. No arrows on buttons. A chevron on a row that
  opens something is fine.

## Behavior

- Never open a dialog from a dialog.
- If a row opens something, the full row is clickable and shows it on hover.
- One loading state per page: the State card, or a spinner inside a button, as steering defines. It keeps
  the space of the content that replaces it, so nothing jumps.
- Polling is invisible. A refresh never shows the loading state again, moves the scroll position,
  steals focus or reorders what someone is about to tap.
- No toast when the result is already visible. "Copy Room Code" changes its own label to "Copied".
- Motion only answers something the user did, such as a swipe. No fade-in on load or scroll.
- Badges are for differences that matter. If every row has the same one, remove it, unless a
  criterion requires it.
- The current page of a list lives in the URL, so refresh and back work.
- Same job, same component, on every screen.
