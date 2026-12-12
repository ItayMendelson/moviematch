---
inclusion: fileMatch
fileMatchPattern: "frontend/**/*.{ts,tsx,css}"
---
# Frontend and UI/UX Conventions

Status: Proposed (depends on the React + TypeScript stack in `tech.md`), except the visual direction, which the team approved (D-47).

## Code conventions
- TypeScript `strict` mode. ESLint and Prettier must pass.
- All backend calls go through `src/api/`. Components never call `fetch` directly.
- Use glossary terms from `product.md` in UI text. Keep UI text in one constants/i18n module.
- Use one small set of reusable components and one styling approach: CSS custom properties for the design tokens below, plus CSS Modules per component (D-49, Proposed). Vite supports both without extra dependencies.

## Behavior conventions
- Mobile-first: swipe rating, Room join and voting work on a phone-sized screen. Every screen also works on a desktop browser.
- Swiping is never the only input. Every Rating and Vote has a visible button (Love / Like / Dislike / Haven't watched) and keyboard support. "Haven't watched" is the neutral `skip` Rating (BR-3); the UI says it is neutral. Show progress toward profile initialization (BR-11).
- Every async screen shows loading, empty and error states, including when the Movie Data Provider is unavailable. Error messages are plain language and say what the user can do next.
- Room screens show Participants, their status (Session Preference submitted, voted) and their Session Preferences, never anyone's Ratings (BR-18).
- The Session Preference screen offers one or two Inspiration Movies, or a Preferred Genre picked from a list. It shows the 2-movie limit clearly, and it blocks submission until the preference is valid (BR-6). The two cannot be combined (D-11), so choosing one clears the other.
- The group score is labelled "Match score" with a value from 0 to 100. Never show it as a percentage chance or a probability (D-29).
- Show the Movie Data Provider attribution on the About screen, linked from the footer (see `movie-data-api.md`).

## Accessibility thresholds
Target: WCAG 2.1 level AA (Proposed). The specs refer to these thresholds:
- Text contrast at least 4.5:1 (3:1 for large text and for control borders and icons).
- Every action is operable with the keyboard, with a visible focus indicator.
- Color is never the only signal: each Rating option, status and current Vote also has a text label.
- Every icon-only control has an accessible name.

## Visual identity (D-47)
**Direction (Confirmed):** cinematic, modern and minimal, dark mode only, rounded components, layouts built around movie posters. MovieMatch's own branding stays more prominent than any provider logo.

### Color tokens
| Token | Value | Use | Status |
| --- | --- | --- | --- |
| `--color-bg` | `#050334` | Page background | Confirmed |
| `--color-surface` | `#273674` | Cards, sheets, inputs, secondary surfaces | Confirmed |
| `--color-accent` | `#79C8F2` | Secondary accent: links, focus ring, selected state, current Vote outline | Confirmed |
| `--color-cta` | `#FF9D45` | Primary accent: the one main action per screen (CTA) | Confirmed |
| `--color-text` | `#F5F5F7` | Primary text | Confirmed |
| `--color-text-muted` | `#A4AFC7` | Secondary text, also control borders | Confirmed (border use Proposed, D-48) |
| `--color-on-cta` | `#050334` | Text and icons on CTA buttons | Proposed (D-48) |
| `--color-cta-hover` | `#FFB370` | CTA hover | Proposed (D-48) |
| `--color-cta-pressed` | `#E8832B` | CTA pressed | Proposed (D-48) |
| `--color-accent-hover` | `#A2DAF6` | Link and secondary-button hover | Proposed (D-48) |
| `--color-error` | `#FF8A8A` | Error text and icons, always with a text message | Proposed (D-48) |
| `--color-success` | `#7FE0A8` | Success text and icons, always with a text message | Proposed (D-48) |
| `--color-disabled` | `#7C88A6` | Disabled labels | Proposed (D-48) |

### Contrast check
WCAG 2.1 contrast ratios were computed with the WCAG relative-luminance formula. AA needs 4.5:1 for normal text, and 3:1 for large text, control borders and icons.

| Foreground on background | Ratio | Result |
| --- | --- | --- |
| Text `#F5F5F7` on bg `#050334` | 18.04 | Pass |
| Text `#F5F5F7` on surface `#273674` | 10.34 | Pass |
| Muted text `#A4AFC7` on bg | 8.92 | Pass |
| Muted text `#A4AFC7` on surface | 5.11 | Pass |
| Accent `#79C8F2` on bg / on surface | 10.62 / 6.09 | Pass (text and focus ring) |
| CTA `#FF9D45` on bg / on surface (as text or icon) | 9.50 / 5.44 | Pass |
| **On-CTA `#050334` on CTA `#FF9D45`** | **9.50** | Pass: use this for CTA labels |
| **Text `#F5F5F7` on CTA `#FF9D45`** | **1.90** | **Fails. Never put light text on the CTA color.** |
| On-CTA on CTA hover / pressed | 11.16 / 7.21 | Pass |
| Error `#FF8A8A` on bg / on surface | 8.66 / 4.96 | Pass |
| Success `#7FE0A8` on bg / on surface | 12.28 / 7.04 | Pass |
| **Surface `#273674` against bg `#050334`** | **1.75** | **Below 3:1.** A card edge alone must not be the only way to identify a control. |
| Muted text as a control border, on bg / on surface | 8.92 / 5.11 | Pass: use it for input and secondary-button borders |
| Disabled `#7C88A6` on bg / on surface | 5.55 / 3.18 | Disabled controls are exempt in WCAG; still legible on bg |

Rules that follow from the check:
- **CTA buttons:** `--color-cta` background, `--color-on-cta` label.
- **Interactive controls on any surface:** a 1 px `--color-text-muted` border, or a filled CTA.
- **Text over posters:** never place text directly on a poster image. Captions go on `--color-surface` below the poster.

### Typography
- **Headings:** Outfit, weights 600 and 700, line height 1.2. Fallback: `"Segoe UI", system-ui, sans-serif`.
- **Body and UI text:** Inter, weights 400, 500 and 600, line height 1.5. Fallback: `system-ui, sans-serif`.
- **Scale** (rem, base 16 px): 0.75, 0.875, 1 (body, minimum for running text), 1.125, 1.25, 1.5, 2, 2.5.
- **Font files:** self-hosted from `frontend/public/fonts/` with their OFL license files. No third-party font CDN, so visitors' IP addresses are not sent to a font provider (D-49, Proposed). Licenses are in `docs/THIRD_PARTY.md`.

### Shape, space and motion
| Token group | Values |
| --- | --- |
| Spacing | 4 px base: `--space-1` 4, `-2` 8, `-3` 12, `-4` 16, `-6` 24, `-8` 32, `-12` 48 |
| Radius | `--radius-sm` 8 px (inputs, chips), `--radius-md` 12 px (buttons, cards), `--radius-lg` 20 px (swipe card, sheets), `--radius-pill` 999 px (badges) |
| Elevation | `--shadow-card`: `0 8px 24px rgb(0 0 0 / 0.35)` |
| Motion | `--duration-fast` 120 ms, `--duration-base` 200 ms, ease-out. Under `prefers-reduced-motion: reduce`, swipe and page transitions become instant. |
| Touch targets | At least 44 × 44 px |

### Layout
- **Breakpoints, mobile-first:** below 600 px; 600–899 px; 900–1199 px; 1200 px and wider. Content width is at most 1200 px, centered.
- **Posters:** aspect ratio 2:3, `object-fit: cover`, `--radius-md`. Without a poster, show a `--color-surface` placeholder with the title in `--color-text` (`taste-profile-and-recommendations` 5.6, `movie-night-rooms` 3.13).
- **Poster grids** (recommendations, Ranked Movies, search results): 2, 3, 4 and 5 columns at the four breakpoints.
- **Swipe card:** one poster at a time, width `min(90vw, 360px)`, with the four Rating buttons always visible below it.

### Interaction states
| State | Primary button (CTA) | Secondary button and inputs | Selectable card (Rating option, Vote target) |
| --- | --- | --- | --- |
| Default | CTA fill, on-CTA label | Transparent or surface, muted border, text label | Surface, muted border |
| Hover | `--color-cta-hover` | Border `--color-accent-hover` | Border `--color-accent` |
| Focus-visible | 2 px `--color-accent` outline, 2 px offset | Same | Same |
| Pressed | `--color-cta-pressed` | Surface fill | Surface fill |
| Selected | — | — | 2 px `--color-accent` border **and** a text label, for example "Your vote" (`group-recommendations-and-voting` 7.6) |
| Disabled | Surface fill, `--color-disabled` label, `aria-disabled` | `--color-disabled` label and border | Not focusable |
| Loading | Label kept, spinner with accessible name, repeat clicks blocked | Same | — |

Use **one CTA per screen**, for example "Start voting", "Submit preference" or "Get recommendations". All other actions are secondary buttons.
