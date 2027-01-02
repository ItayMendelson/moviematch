import type { ReactNode } from 'react';
import { Navigate } from 'react-router';
import { Screen } from '../components/Screen.tsx';
import { StateCard } from '../components/StateCard.tsx';
import { TEXT } from '../text.ts';
import { homeFor, useSession } from './session.ts';

/**
 * The only place that moves a user after register, sign-in, the notice or sign-out (D-66).
 * Forms change the session state and never navigate themselves.
 */

/**
 * Account screens. Signed-out visitors and Guests go to /sign-in. `notice` decides what happens
 * with the privacy notice (taste-profile-and-recommendations 4.1): on "required" screens a user who
 * has not acknowledged it goes to /privacy-notice; the notice screen itself sends a user who already
 * acknowledged it to /onboarding.
 */
export function RequireRegisteredUser({
  notice,
  children,
}: {
  notice: 'required' | 'notice-screen';
  children: ReactNode;
}) {
  const { state, retry } = useSession();
  if (state.status === 'loading') {
    return (
      <Screen chrome={{ kind: 'header' }}>
        <StateCard variant="loading" title={TEXT.loading} />
      </Screen>
    );
  }
  if (state.status === 'error') {
    return (
      <Screen chrome={{ kind: 'header' }}>
        <StateCard
          variant="error"
          title={TEXT.accountErrors.sessionCheckFailed}
          message={TEXT.errors.network}
          onRetry={retry}
        />
      </Screen>
    );
  }
  if (state.status !== 'registered') return <Navigate to="/sign-in" replace />;
  const acknowledged = state.user.noticeAcknowledged;
  if (notice === 'required' && !acknowledged) return <Navigate to="/privacy-notice" replace />;
  if (notice === 'notice-screen' && acknowledged) return <Navigate to="/onboarding" replace />;
  return children;
}

/**
 * Sign in and Register. A signed-in user goes on to the notice or to rating. In every other state,
 * including while GET /api/me is slow or has failed, the form is shown.
 */
export function RedirectIfSignedIn({ children }: { children: ReactNode }) {
  const { state } = useSession();
  if (state.status === 'registered') return <Navigate to={homeFor(state.user)} replace />;
  return children;
}
