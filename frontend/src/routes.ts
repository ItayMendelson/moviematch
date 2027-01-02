import type { Chrome } from './components/TopBar.tsx';
import { TEXT } from './text.ts';

export interface PlaceholderRoute {
  path: string;
  title: string;
  chrome: Chrome;
  /**
   * "registered": an account screen. Signed-out visitors and Guests go to /sign-in, and a user who
   * has not acknowledged the privacy notice goes to /privacy-notice first (D-66). "open": everyone,
   * including Guests, with no check and no redirect.
   */
  access: 'registered' | 'open';
}

const header: Chrome = { kind: 'header' };

// Screens that later tasks build. Each one is a placeholder until then.
export const PLACEHOLDER_ROUTES: readonly PlaceholderRoute[] = [
  // taste Onboarding task
  { path: '/onboarding', title: TEXT.screens.onboarding, chrome: header, access: 'registered' },
  // taste Personal Recommendations task
  {
    path: '/recommendations',
    title: TEXT.screens.recommendations,
    chrome: header,
    access: 'registered',
  },
  // taste Rating history task
  { path: '/history', title: TEXT.screens.ratingHistory, chrome: header, access: 'registered' },
  // movie-night-rooms Join task
  {
    path: '/join',
    title: TEXT.screens.join,
    chrome: { kind: 'top-row', link: { label: TEXT.nav.signIn, to: '/sign-in' } },
    access: 'open',
  },
  // movie-night-rooms Room view task (later Room states are shown on this route)
  { path: '/rooms/:roomCode', title: TEXT.screens.room, chrome: header, access: 'open' },
  // movie-night-rooms Session Preference task
  {
    path: '/rooms/:roomCode/preference',
    title: TEXT.screens.sessionPreference,
    chrome: header,
    access: 'open',
  },
];
