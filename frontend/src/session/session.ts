import { createContext, useContext } from 'react';
import type { Account } from '../api/index.ts';

export type SessionState =
  | { status: 'loading' }
  | { status: 'registered'; user: Account }
  | { status: 'guest' }
  | { status: 'signedOut' }
  | { status: 'error' };

export interface SessionValue {
  state: SessionState;
  /** Load GET /api/me again, after it failed. */
  retry: () => void;
  /** After register, sign-in or the notice: the guards move the user on (D-66). */
  signedIn: (user: Account) => void;
  signedOut: () => void;
  /**
   * Give it any error from a request. A 401 means the Session has ended: the state becomes
   * signed out, the guard opens /sign-in, and this returns true so the screen shows nothing.
   */
  handleAuthError: (error: unknown) => boolean;
}

export const SessionContext = createContext<SessionValue | null>(null);

export function useSession(): SessionValue {
  const session = useContext(SessionContext);
  if (!session) throw new Error('useSession() must be used inside <SessionProvider>.');
  return session;
}

/** Where a signed-in user belongs: the notice first, then rating (taste-profile-and-recommendations 4.1). */
export function homeFor(user: Account): string {
  return user.noticeAcknowledged ? '/onboarding' : '/privacy-notice';
}
