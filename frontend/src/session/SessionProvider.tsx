import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { ApiError, getMe, type Account } from '../api/index.ts';
import { SessionContext, type SessionState, type SessionValue } from './session.ts';

/**
 * Loads who is signed in once, from GET /api/me, and keeps it current (D-66).
 * 401 means signed out. 403 GUEST_NOT_ALLOWED means a Guest, since a Guest token opens only
 * Rooms (security-privacy.md, Actor resolution). Screens change the state only through the
 * functions below; the route guards then decide where the user goes.
 */
export function SessionProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<SessionState>({ status: 'loading' });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    getMe(controller.signal).then(
      (user) => setState({ status: 'registered', user }),
      (error: unknown) => {
        if (controller.signal.aborted) return;
        setState(stateFromError(error));
      },
    );
    return () => controller.abort();
  }, [attempt]);

  const retry = useCallback(() => {
    setState({ status: 'loading' });
    setAttempt((n) => n + 1);
  }, []);
  const signedIn = useCallback((user: Account) => setState({ status: 'registered', user }), []);
  const signedOut = useCallback(() => setState({ status: 'signedOut' }), []);
  const handleAuthError = useCallback((error: unknown) => {
    if (error instanceof ApiError && error.status === 401) {
      setState({ status: 'signedOut' });
      return true;
    }
    return false;
  }, []);

  const value = useMemo<SessionValue>(
    () => ({ state, retry, signedIn, signedOut, handleAuthError }),
    [state, retry, signedIn, signedOut, handleAuthError],
  );
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

function stateFromError(error: unknown): SessionState {
  if (error instanceof ApiError && error.status === 401) return { status: 'signedOut' };
  if (error instanceof ApiError && error.code === 'GUEST_NOT_ALLOWED') return { status: 'guest' };
  return { status: 'error' };
}
