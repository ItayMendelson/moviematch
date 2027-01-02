import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { ApiError, getMe, type Account } from '../api/index.ts';
import { SessionContext, type SessionState, type SessionValue } from './session.ts';

/**
 * Loads who is signed in once, from GET /api/me, and keeps it current (D-66).
 * 401 means signed out. 403 GUEST_NOT_ALLOWED means a Guest, since a Guest token opens only
 * Rooms (security-privacy.md, Actor resolution). Screens change the state only through the
 * functions below; the route guards then decide where the user goes.
 *
 * Sign in and Register show their form while GET /api/me is still pending. Any later change of
 * the state (signedIn, signedOut, a 401 given to handleAuthError) makes that request obsolete:
 * it is aborted and its answer ignored, whether it succeeds or fails. Otherwise a late 401 would
 * overwrite a fresh sign-in.
 */
export function SessionProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<SessionState>({ status: 'loading' });
  const [attempt, setAttempt] = useState(0);
  const pending = useRef<AbortController | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    pending.current = controller;
    getMe(controller.signal).then(
      (user) => {
        if (!controller.signal.aborted) setState({ status: 'registered', user });
      },
      (error: unknown) => {
        if (!controller.signal.aborted) setState(stateFromError(error));
      },
    );
    return () => controller.abort();
  }, [attempt]);

  /** Aborts GET /api/me if it is still running, so that its answer is ignored. */
  const dropPendingCheck = useCallback(() => {
    pending.current?.abort();
    pending.current = null;
  }, []);

  const retry = useCallback(() => {
    setState({ status: 'loading' });
    setAttempt((n) => n + 1); // the effect aborts the previous request and starts a new one
  }, []);
  const signedIn = useCallback(
    (user: Account) => {
      dropPendingCheck();
      setState({ status: 'registered', user });
    },
    [dropPendingCheck],
  );
  const signedOut = useCallback(() => {
    dropPendingCheck();
    setState({ status: 'signedOut' });
  }, [dropPendingCheck]);
  const handleAuthError = useCallback(
    (error: unknown) => {
      if (error instanceof ApiError && error.status === 401) {
        dropPendingCheck();
        setState({ status: 'signedOut' });
        return true;
      }
      return false;
    },
    [dropPendingCheck],
  );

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
