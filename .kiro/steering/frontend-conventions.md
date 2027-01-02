---
inclusion: fileMatch
fileMatchPattern: "frontend/**/*.{ts,tsx,css}"
---
# Frontend and UI/UX Conventions

Status: Confirmed (React + TypeScript, D-8; visual identity "Red seats, dark room", D-52).

## Code conventions
- TypeScript `strict` mode. ESLint and Prettier must pass.
- All backend calls go through `src/api/`. Components never call `fetch` directly.
- Use glossary terms from `product.md` in UI text. Keep UI text in one constants/i18n module.
- Use one small set of reusable components and one styling approach: CSS custom properties for the design tokens below, plus CSS Modules per component (D-49). Vite supports both without extra dependencies.

## Behavior conventions
- Mobile-first: swipe rating, Room join and voting work on a phone-sized screen. Every screen also works on a desktop browser.
- Swiping is never the only input. Every Rating and Vote has a visible button (Love / Like / Dislike / Haven't watched) and keyboard support. "Haven't watched" is the neutral `skip` Rating (BR-3); the UI says it is neutral. Show progress toward profile initialization (BR-11).
- Every async screen shows loading, empty and error states, including when the Movie Data Provider is unavailable. Error messages are plain language and say what the user can do next.
- Room screens show Participants, their status (Session Preference submitted, voted) and their Session Preferences, never anyone's Ratings (BR-18).
- The Session Preference screen offers one or two Inspiration Movies, or a Preferred Genre picked from a list. It shows the 2-movie limit clearly, and it blocks submission until the preference is valid (BR-6). The two cannot be combined (D-11), so choosing one clears the other.
- The group score is labelled "Match score" with a value from 0 to 100. Never show it as a percentage chance or a probability (D-29).
- Show the Movie Data Provider attribution on the About screen, linked from the footer (see `movie-data-api.md`).

## Accessibility thresholds
Target: WCAG 2.1 level AA. The specs refer to these thresholds:
- Text contrast at least 4.5:1 (3:1 for large text and for control borders and icons).
- Every action is operable with the keyboard, with a visible focus indicator.
- Color is never the only signal: each Rating option, status and current Vote also has a text label.
- Every icon-only control has an accessible name.

## Visual identity: "Red seats, dark room" (D-52)
**Direction (Confirmed, D-52):** the app is a cinema with the lights down. Dark is the signature theme, with charcoal walls, the poster is the hero of every screen, Seat red is spent once per screen on the main action, and the Room Code is spelled out on a letter board. Flat color only: no gradients, no purple, no amber. A light theme ("house lights up", D-55) uses the same reds, type and components on a warm paper ground. MovieMatch's own branding stays more prominent than any provider logo.

The design system and the screen mockups are in [docs/ui/](../../docs/ui/README.md), exported from the team's design canvas. The tokens below are the source of truth; if a mockup and this file disagree, this file wins and the mockup is corrected.

### Color tokens
| Token | Value | Name | Use | Status |
| --- | --- | --- | --- | --- |
| `--color-bg` | `#14171C` | House ink | Page background | Confirmed |
| `--color-surface` | `#1F242C` | Balcony | Cards, sheets, list rows | Confirmed |
| `--color-surface-raised` | `#2C323C` | | Disabled fills, dividers, empty progress cells | Confirmed |
| `--color-text` | `#EEF0F3` | Projector white | Primary text | Confirmed |
| `--color-text-muted` | `#9AA3AF` | Usher slate | Secondary text | Confirmed |
| `--color-cta` | `#D7263D` | Seat red | The one main action per screen (CTA), the Love Rating, the "Your Vote" tag | Confirmed |
| `--color-on-cta` | `#FFFFFF` | | Labels and icons on Seat red | Confirmed |
| `--color-accent` | `#F2636A` | Exit-sign red | Links, focus ring, progress, the selected-card border, Match score text, error borders | Confirmed |
| `--color-like` | `#F3B5AE` | Blush | The Like Rating button, label in `--color-ink` | Confirmed |
| `--color-dislike` | `#3A414D` | | The Dislike Rating button, label in `--color-text` | Confirmed |
| `--color-success` | `#4CC38A` | Exit green | "Preference submitted", "Voted", "Voting open"; always with a text label, in `--color-ink` on a filled chip | Confirmed |
| `--color-letterboard` | `#F2F0EA` | Letter board | Room Code tiles and the Selected Movie ticket, text in `--color-ink` | Confirmed |
| `--color-ink` | `#14171C` | Ink | Labels on fills that do not change with the theme: Blush, Exit green and the letter board. The same in both themes (D-85). Never use `--color-bg` for these labels: in the light theme it is paper. | Proposed (D-85) |
| `--color-border` | `#6E7684` | | Borders of inputs, secondary buttons and chips | Confirmed (D-53) |
| `--color-cta-hover` | `#C41F35` | | CTA hover | Confirmed (D-53) |
| `--color-cta-pressed` | `#B81E33` | | CTA pressed | Confirmed (D-53) |

### Contrast check
WCAG 2.1 contrast ratios, computed with the relative-luminance formula (F-37). AA needs 4.5:1 for normal text, and 3:1 for large text (24 px, or 18.66 px bold), control borders and icons.

| Foreground on background | Ratio | Result |
| --- | --- | --- |
| Text `#EEF0F3` on bg / on surface | 15.73 / 13.66 | Pass |
| Muted text `#9AA3AF` on bg / on surface / on raised | 7.04 / 6.11 / 5.05 | Pass |
| Accent `#F2636A` on bg / on surface | 5.79 / 5.02 | Pass (text, links, focus ring) |
| **On-CTA `#FFFFFF` on CTA `#D7263D`** | **4.96** | Pass: use white for CTA labels |
| **Text `#EEF0F3` on CTA `#D7263D`** | **4.34** | **Fails for normal text. Never use Projector white on Seat red.** |
| **CTA `#D7263D` as text on bg** | **3.62** | **Large text and icons only.** Seat red is a fill, not a text color. |
| On-CTA on CTA hover / pressed | 5.84 / 6.42 | Pass. Hover darkens, because a lighter red fails with white labels. |
| Ink `#14171C` on Like `#F3B5AE` | 10.29 | Pass |
| Text on Dislike `#3A414D` | 9.00 | Pass |
| Ink on success `#4CC38A`; success on bg / on surface | 8.11; 8.11 / 7.04 | Pass |
| Ink on letter board `#F2F0EA` | 15.76 | Pass |
| Border `#6E7684` on bg / on surface | 3.92 / 3.41 | Pass for control borders (3:1) |
| **Surface `#1F242C` against bg** | **1.15** | **A card edge alone never identifies a control.** Controls have a border or a filled CTA. |

Rules that follow from the check:
- **CTA buttons:** `--color-cta` fill, `--color-on-cta` label. Hover and pressed get darker, never lighter.
- **Interactive controls on any surface:** a 2 px `--color-border` border, or a filled CTA.
- **Focus ring:** 2 px `--color-accent` outline with a 2 px offset, so the ring sits on `--color-bg` (5.79:1 dark, 5.89:1 light), also around a red button.
- **Errors:** a `--color-accent` border and icon plus a plain-language message and one next step. Color is never the only error signal.
- **Text over posters:** never directly on a poster image. Captions go on `--color-surface` below or beside the poster.

### Light theme (D-55)
The app always starts in the dark theme; the device's `prefers-color-scheme` setting is not used (D-67). A theme switch in the header, and in the top row of Sign in, Register and Join (D-82), changes it, so every screen has one; the choice is kept in `localStorage` under `mm_theme` and never sent to the server (`taste-profile-and-recommendations` 11.8). Tokens are set on `:root[data-theme="dark"]` and `:root[data-theme="light"]`, so components never name a theme. Mockup: [Room view, light theme](../../docs/ui/room-light.png).

Only these tokens change. Seat red, on-CTA white, Ink, Blush, Exit green fills, the hover and pressed reds and the letter board are shared.

| Token | Dark | Light | Light use |
| --- | --- | --- | --- |
| `--color-bg` | `#14171C` | `#F7F5F0` | Page background (warm paper) |
| `--color-surface` | `#1F242C` | `#FFFFFF` | Cards, sheets, list rows |
| `--color-surface-raised` | `#2C323C` | `#ECE9E2` | Disabled fills, dividers |
| `--color-text` | `#EEF0F3` | `#14171C` | Primary text |
| `--color-text-muted` | `#9AA3AF` | `#5A626E` | Secondary text |
| `--color-accent` | `#F2636A` | `#B81E33` | Links, focus ring, progress, selected border, Match score text |
| `--color-success-text` | `#4CC38A` | `#1E7A4F` | Success text and icons outside a filled chip |
| `--color-border` | `#6E7684` | `#7D8592` | Control borders |
| `--color-board` | `#0D0F13` | `#14171C` | The letter board behind the Room Code tiles stays dark in both themes |

| Light-theme pair | Ratio | Result |
| --- | --- | --- |
| Text `#14171C` on bg / surface / raised | 16.49 / 17.96 / 14.82 | Pass |
| Muted `#5A626E` on bg / surface / raised | 5.66 / 6.16 / 5.08 | Pass |
| Accent `#B81E33` on bg / surface | 5.89 / 6.42 | Pass (text, links, focus ring) |
| Success text `#1E7A4F` on bg / surface | 4.88 / 5.31 | Pass |
| White on CTA `#D7263D` | 4.96 | Pass (same as dark) |
| Border `#7D8592` on bg / surface | 3.42 / 3.72 | Pass for control borders (3:1) |
| Ink `#14171C` on Like / success / letter board | 10.29 / 8.11 / 15.76 | Pass (same as dark, because Ink does not change) |
| **Bg `#F7F5F0` as a label on Like / letter board** | **1.60 / 1.05** | **Fails. Never use `--color-bg` as a label on a shared fill. Use `--color-ink` (D-85).** |
| **Blush `#F3B5AE` against bg** | **1.60** | **The Like button needs its 2 px `--color-border` border in the light theme.** |
| **Surface `#FFFFFF` against bg** | **1.09** | Same rule as dark: a card edge alone never identifies a control. |

### Typography
- **Display and headings:** Big Shoulders (condensed signage face), weights 800 and 900, line height 0.85 to 1.0. Used for the wordmark, screen titles, rank numbers, Room Code tiles and poster placeholders. Fallback: `"Arial Narrow", system-ui, sans-serif`.
- **Body and UI text:** Instrument Sans, weights 400, 500 and 600, line height 1.5. Fallback: `system-ui, sans-serif`.
- **Scale** (px, base 16): display 64 and 44 to 52 on phones, heading 40, title 24, body 16 (minimum for running text), small 13. Labels under 13 px are not used.
- **Font files:** self-hosted from `frontend/public/fonts/` with their OFL license files (Big Shoulders Display ExtraBold and Black, Instrument Sans Regular, Medium and SemiBold, D-83). No third-party font CDN, so visitors' IP addresses are not sent to a font provider (D-49). The design canvas loads Google Fonts only as a mockup tool. Licenses are in `docs/THIRD_PARTY.md`.

### Signature components
| Component | Rule | Criteria |
| --- | --- | --- |
| **Rating buttons** | Four buttons, each with an icon and a word: Love (Seat red), Like (Blush, label in `--color-ink`), Dislike (`--color-dislike`), Haven't watched (transparent, dashed `--color-border`, the neutral `skip`). 56 px high, 2 × 2 grid under the swipe card. | `taste-profile-and-recommendations` 5.2, 5.3, 11.5 |
| **Onboarding progress** | A film strip of [10] cells, filled with `--color-accent`, plus the text "6 of 10 Ratings". `role="img"` with the same text as its accessible name. | `taste-profile-and-recommendations` 5.4 |
| **Room Code letter board** | Six `--color-letterboard` tiles with `--color-ink` letters in Big Shoulders 900 on a `#0D0F13` board. Decorative (`aria-hidden`); the code is also given as text and in the "Copy Room Code" button. | `movie-night-rooms` 4.1 |
| **Participant status chips** | Text first: "Preference submitted", "Waiting", "Voted", "Host", "Guest". Success chips are filled `--color-success` with a check icon and a label in `--color-ink`. | `movie-night-rooms` 4.1, 4.2 |
| **Ranked Movie card** | Rank in Big Shoulders, poster, title, year and genres, "Match score NN" and the Vote count as text, as two values with a gap between them and no separator character. The current Vote has a 2 px `--color-accent` border, `aria-pressed="true"` and the tag "Your Vote". | `group-recommendations-and-voting` 3.1, 4.10, 7.6 |
| **Selected Movie ticket** | A `--color-letterboard` ticket with the poster, title, Vote count and Room Code, text in `--color-ink`. | `group-recommendations-and-voting` 5.8 |
| **State card** | One card for error, empty and loading states, with one next step (for example "Try again" on 503). | `taste-profile-and-recommendations` 5.8, 8.8 |

### Shape, space and motion
| Token group | Values |
| --- | --- |
| Spacing | 4 px base: `--space-1` 4, `-2` 8, `-3` 12, `-4` 16, `-6` 24, `-8` 32, `-12` 48. Phone screens use 24 px side padding. |
| Radius | `--radius-sm` 3 px (letter-board tiles), `--radius-md` 12 px (cards, Rating buttons), `--radius-lg` 14 px (sheets, ticket), `--radius-pill` 24 px (buttons, chips) |
| Elevation | None. Surfaces are flat; depth comes from `--color-surface` on `--color-bg`. |
| Motion | `--duration-fast` 120 ms, `--duration-base` 200 ms, ease-out. Under `prefers-reduced-motion: reduce`, swipe and page transitions become instant. |
| Touch targets | At least 44 × 44 px; CTAs are 48 px high. |

### Layout
- **Breakpoints, mobile-first:** below 600 px; 600–899 px; 900–1199 px; 1200 px and wider. Content width is at most 1200 px, centered. The mockups are drawn at 390 × 844 px.
- **Posters:** aspect ratio 2:3, `object-fit: cover`, `--radius-md`. Without a poster, show a flat placeholder with the title in Big Shoulders (`taste-profile-and-recommendations` 5.6, `movie-night-rooms` 3.13, `group-recommendations-and-voting` 3.3).
- **Poster grids** (Personal Recommendations, search results): 2, 3, 4 and 5 columns at the four breakpoints. Ranked Movies are a single-column list on phones, so rank, Match score and Votes stay readable.
- **Swipe card:** one poster at a time, width `min(90vw, 360px)`, with the four Rating buttons always visible below it.
- **Action bar:** the screen's CTA sits at the bottom of the phone screen, above a one-line explanation, where the thumb reaches it.

### Interaction states
| State | Primary button (CTA) | Secondary button and inputs | Selectable card (Rating option, Vote target, tie choice) |
| --- | --- | --- | --- |
| Default | CTA fill, on-CTA label | Transparent, `--color-border` border, text label | Surface, transparent border |
| Hover | `--color-cta-hover` | Border `--color-text-muted` | Border `--color-border` |
| Focus-visible | 2 px `--color-accent` outline, 2 px offset | Same | Same |
| Pressed | `--color-cta-pressed` | Surface fill | Surface fill |
| Selected | — | — | 2 px `--color-accent` border **and** a text tag ("Your Vote", "Your choice") and `aria-pressed="true"` (`group-recommendations-and-voting` 7.6) |
| Disabled | `--color-surface-raised` fill, `--color-text-muted` label, `aria-disabled` | `--color-text-muted` label and border | Not focusable |
| Loading | Label kept, spinner with accessible name, repeat clicks blocked | Same | — |

Use **one CTA per screen**, for example "Join Room", "Start voting", "Submit Session Preference" or "Choose this movie". All other actions are secondary buttons or links.

## Screens and navigation
Mockups for the main screens are in [docs/ui/](../../docs/ui/README.md). Navigation is kept as text on purpose: only the Room part is non-obvious, and the Room states diagram (`docs/diagrams/room-states.puml`) already shows it.
- A Registered User goes Sign in or Register, then the privacy notice (until acknowledged), then Onboarding (until the Taste Profile is initialized), then "Picked for you". From there they rate more, create a Room (and become its Host) or join one.
- A Guest starts at "Join a Room" and goes straight to the Room view.
- Every screen except Sign in, Register and Join has a header with the MovieMatch wordmark, an account menu (Rating history, About, Sign out, Delete account) and the theme switch. Sign in, Register and Join have a top row instead: the wordmark, one link to the neighbouring screen and the theme switch (D-82). An account menu item is added only when the task that implements it is done, so that no item does nothing.
- The About screen holds the Movie Data Provider attribution and is linked from the footer of every screen (`movie-data-api.md` rule 8).
- Room screens follow the Room state: `collecting` shows the Room view, `voting` the Group Recommendation, `awaiting_host_choice` the tie choice (Host) or a waiting message (others), and `closed` the Selected Movie. Polling moves every Participant to the next screen within [5] s (`group-recommendations-and-voting` 5.8).
