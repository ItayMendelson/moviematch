// All UI text lives here (frontend-conventions.md). English only (taste-profile-and-recommendations 11.7).
export const TEXT = {
  appName: 'MovieMatch',
  skipToContent: 'Skip to content',
  screenNotReady: 'This screen is not ready yet.',
  tryAgain: 'Try again',
  loading: 'Loading',
  nav: {
    about: 'About',
    ratingHistory: 'Rating history',
    signIn: 'Sign in',
    register: 'Register',
    account: 'Account',
    accountMenu: 'Account menu',
    footer: 'Footer',
  },
  theme: {
    switchToLight: 'Switch to light theme',
    switchToDark: 'Switch to dark theme',
  },
  screens: {
    signIn: 'Sign in',
    register: 'Register',
    privacyNotice: 'Privacy notice',
    onboarding: 'Rate movies',
    recommendations: 'Picked for you',
    ratingHistory: 'Rating history',
    join: 'Join a Room',
    room: 'Movie Night Room',
    sessionPreference: 'Session Preference',
  },
  notFound: {
    title: 'Page not found',
    message: 'This page does not exist. Check the address, or go back to the start.',
    action: 'Go to the start',
  },
  errors: {
    network: 'MovieMatch could not be reached. Check your connection and try again.',
    unreadable: 'MovieMatch could not read the answer from the server. Try again in a moment.',
  },
  about: {
    title: 'About MovieMatch',
    intro:
      'MovieMatch helps you and your group choose a movie faster. It learns your taste from quick ratings and combines it with what each person wants to watch tonight.',
    providerHeading: 'Movie data',
    providerLead: 'Movie information comes from TMDB, the Movie Data Provider.',
    // Approved wording, movie-data-api.md "Attribution" (D-84).
    tmdbNotice:
      'This product uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB.',
    tmdbLogoAlt: 'TMDB',
    posters:
      'Poster images load directly from the Movie Data Provider. It therefore sees your IP address and the images you load.',
  },
} as const;
