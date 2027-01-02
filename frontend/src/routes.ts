import type { Chrome } from './components/TopBar.tsx';
import { TEXT } from './text.ts';

export interface PlaceholderRoute {
  path: string;
  title: string;
  chrome: Chrome;
}

const header: Chrome = { kind: 'header' };

// Screens that later tasks build. Each one is a placeholder until then.
export const PLACEHOLDER_ROUTES: readonly PlaceholderRoute[] = [
  // taste 5.3
  {
    path: '/sign-in',
    title: TEXT.screens.signIn,
    chrome: { kind: 'top-row', link: { label: TEXT.nav.register, to: '/register' } },
  },
  // taste 5.3
  {
    path: '/register',
    title: TEXT.screens.register,
    chrome: { kind: 'top-row', link: { label: TEXT.nav.signIn, to: '/sign-in' } },
  },
  // taste 5.3 (privacy notice)
  { path: '/privacy-notice', title: TEXT.screens.privacyNotice, chrome: header },
  // taste Onboarding task
  { path: '/onboarding', title: TEXT.screens.onboarding, chrome: header },
  // taste Personal Recommendations task
  { path: '/recommendations', title: TEXT.screens.recommendations, chrome: header },
  // taste Rating history task
  { path: '/history', title: TEXT.screens.ratingHistory, chrome: header },
  // movie-night-rooms Join task
  {
    path: '/join',
    title: TEXT.screens.join,
    chrome: { kind: 'top-row', link: { label: TEXT.nav.signIn, to: '/sign-in' } },
  },
  // movie-night-rooms Room view task (later Room states are shown on this route)
  { path: '/rooms/:roomCode', title: TEXT.screens.room, chrome: header },
  // movie-night-rooms Session Preference task
  { path: '/rooms/:roomCode/preference', title: TEXT.screens.sessionPreference, chrome: header },
];
