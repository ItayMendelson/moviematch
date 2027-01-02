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
    signOut: 'Sign out',
    account: 'Account',
    accountMenu: 'Account menu',
    footer: 'Footer',
  },
  signIn: {
    title: 'Sign in',
    lead: 'Sign in to rate Movies and get Personal Recommendations.',
    email: 'Email',
    password: 'Password',
    submit: 'Sign in',
  },
  register: {
    title: 'Register',
    lead: 'Create an account so your Ratings are saved across visits.',
    displayName: 'Display name',
    displayNameHint: '1 to 40 characters. Others in a Room will see it.',
    email: 'Email',
    password: 'Password',
    passwordHint: 'At least 8 characters.',
    // What is stored and why (taste-profile-and-recommendations 1.4, 11.6; D-66).
    stored:
      'We store your display name, your email address, a hash of your password (never the password itself), your Ratings, the Movies shown to you for rating, and your Room activity. We use them to sign you in, to learn your taste and to run your Movie Night Rooms. Nothing is used for marketing.',
    submit: 'Create account',
  },
  privacyNotice: {
    title: 'Before you rate',
    // taste-profile-and-recommendations 4.3
    ratingsPrivate:
      'Your Ratings are private. Only you can see them. Other Participants in a Room never see them, and they are deleted when you delete your account.',
    // taste-profile-and-recommendations 4.4 (D-50)
    posters:
      'Poster images load directly from the Movie Data Provider, TMDB, so it receives your IP address.',
    submit: 'Continue to rating',
  },
  accountErrors: {
    emailTaken: 'An account with this email already exists.',
    signInInstead: 'Sign in instead',
    invalidCredentials: 'Email or password is incorrect.',
    tooManyAttempts:
      'Too many sign-in attempts for this email. Wait up to 10 minutes, then try again.',
    displayName: 'Enter a display name of 1 to 40 characters.',
    email: 'Enter a valid email address, for example name@example.com.',
    emailMissing: 'Enter your email address.',
    passwordLength: 'Use at least 8 and at most 128 characters.',
    passwordMissing: 'Enter your password.',
    serverProblem: 'MovieMatch had a problem on its side. Try again in a moment.',
    // INVALID_INPUT that names a field the form does not know (D-66).
    unknownField:
      'MovieMatch could not accept one of the values. Check the form, then send it again.',
    signOutFailed: 'You could not be signed out. Try again.',
    sessionCheckFailed: 'MovieMatch could not check whether you are signed in.',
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
