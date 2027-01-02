import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { StrictMode } from 'react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it, vi } from 'vitest';
import { App } from '../src/App.tsx';
import { SessionProvider } from '../src/session/SessionProvider.tsx';
import {
  ADA,
  errorReply,
  lateMe,
  mockApi,
  NEW_ADA,
  openAccountMenu,
  renderAt,
  type LateMe,
  type Me,
  type MeBody,
} from './helpers.tsx';

describe('Who is signed in, and the route guards', () => {
  it.each(['/onboarding', '/recommendations', '/history', '/privacy-notice'])(
    'taste-profile-and-recommendations 2.4: a signed-out visitor who opens %s goes to sign-in',
    async (path) => {
      renderAt(path, { me: 'signed-out' });
      expect(await screen.findByRole('heading', { level: 1, name: 'Sign in' })).toBeTruthy();
    },
  );

  it.each(['/onboarding', '/privacy-notice'])(
    'a Guest (403 GUEST_NOT_ALLOWED) who opens %s goes to sign-in',
    async (path) => {
      renderAt(path, { me: 'guest' });
      expect(await screen.findByRole('heading', { level: 1, name: 'Sign in' })).toBeTruthy();
    },
  );

  it.each<[string, Me]>([
    ['/join', 'guest'],
    ['/join', 'signed-out'],
    ['/join', 'pending'],
    ['/rooms/ABC123', 'guest'],
    ['/rooms/ABC123', 'signed-out'],
    ['/rooms/ABC123', 'pending'],
    ['/rooms/ABC123/preference', 'guest'],
  ])('%s never redirects and never waits (GET /api/me: %s)', async (path, me) => {
    renderAt(path, { me });
    const title = path === '/join' ? 'Join a Room' : /Movie Night Room|Session Preference/;
    expect(screen.getByRole('heading', { level: 1, name: title })).toBeTruthy();
    await new Promise((resolve) => setTimeout(resolve, 20));
    expect(screen.getByRole('heading', { level: 1, name: title })).toBeTruthy();
    expect(screen.queryByLabelText('Password')).toBeNull();
  });

  it('an account screen waits with the loading card while GET /api/me is slow', () => {
    renderAt('/onboarding', { me: 'pending' });
    expect(screen.getByRole('status').textContent).toContain('Loading');
    expect(screen.queryByRole('heading', { level: 1 })).toBeNull();
  });

  it('an account screen shows the error card when GET /api/me fails, and Try again reloads it', async () => {
    const calls = mockApi('network-error');
    renderAt('/onboarding');
    const alert = await screen.findByRole('alert');
    expect(alert.textContent).toContain('MovieMatch could not check whether you are signed in.');
    fireEvent.click(within(alert).getByRole('button', { name: 'Try again' }));
    await waitFor(() => expect(calls.filter((c) => c.path === '/api/me')).toHaveLength(2));
  });

  it('taste-profile-and-recommendations 2.2: "Sign out" ends the Session and opens sign-in', async () => {
    const calls = mockApi(ADA, ({ path }) =>
      path === '/api/auth/sign-out' ? { status: 204 } : undefined,
    );
    renderAt('/onboarding');
    await openAccountMenu('Rate movies');
    const signOut = screen.getByRole('button', { name: 'Sign out' });
    fireEvent.click(signOut);
    fireEvent.click(signOut);
    expect(await screen.findByRole('heading', { level: 1, name: 'Sign in' })).toBeTruthy();
    expect(calls.filter((c) => c.path === '/api/auth/sign-out')).toEqual([
      { method: 'POST', path: '/api/auth/sign-out', body: undefined },
    ]);
  });

  it('taste-profile-and-recommendations 2.2: after signing out, opening an account screen leads to sign-in', async () => {
    mockApi(ADA, () => ({ status: 204 }));
    const { container } = renderAt('/history');
    await openAccountMenu('Rating history');
    fireEvent.click(screen.getByRole('button', { name: 'Sign out' }));
    await screen.findByRole('heading', { level: 1, name: 'Sign in' });
    expect(container.textContent).not.toContain('Sign out');
  });

  it('a Session that had already ended (401) on sign-out still signs out', async () => {
    mockApi(ADA, () => errorReply(401, 'NOT_SIGNED_IN'));
    renderAt('/onboarding');
    await openAccountMenu('Rate movies');
    fireEvent.click(screen.getByRole('button', { name: 'Sign out' }));
    expect(await screen.findByRole('heading', { level: 1, name: 'Sign in' })).toBeTruthy();
  });

  it('a network failure on sign-out says so and keeps the user signed in', async () => {
    mockApi(ADA, () => 'network-error');
    renderAt('/onboarding');
    await openAccountMenu('Rate movies');
    fireEvent.click(screen.getByRole('button', { name: 'Sign out' }));
    expect(await screen.findByText('You could not be signed out. Try again.')).toBeTruthy();
    expect(screen.getByRole('heading', { level: 1, name: 'Rate movies' })).toBeTruthy();
  });

  describe('a late GET /api/me after sign-in or register (race fix)', () => {
    /** Lets the late answer reach the app, then gives React time to react to it. */
    async function deliver(late: LateMe, me: Parameters<LateMe['answer']>[0]) {
      await act(async () => {
        late.answer(me);
        await new Promise((resolve) => setTimeout(resolve, 30));
      });
    }

    async function signInWhileMeIsPending(late: LateMe, body: MeBody) {
      mockApi(late, ({ path }) =>
        path === '/api/auth/sign-in' ? { status: 200, body } : undefined,
      );
      renderAt('/sign-in');
      fireEvent.change(await screen.findByLabelText('Email'), {
        target: { value: 'ada@example.com' },
      });
      fireEvent.change(screen.getByLabelText('Password'), {
        target: { value: 'correct-horse-42' },
      });
      fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
    }

    it('taste-profile-and-recommendations 2.1: a late 401 after sign-in does not sign the user out', async () => {
      const late = lateMe();
      await signInWhileMeIsPending(late, ADA);
      await screen.findByRole('heading', { level: 1, name: 'Rate movies' });
      await deliver(late, 'signed-out');
      expect(screen.getByRole('heading', { level: 1, name: 'Rate movies' })).toBeTruthy();
      expect(screen.queryByLabelText('Password')).toBeNull();
    });

    it('taste-profile-and-recommendations 2.1: a late network failure after sign-in is ignored', async () => {
      const late = lateMe();
      await signInWhileMeIsPending(late, NEW_ADA);
      await screen.findByRole('heading', { level: 1, name: 'Before you rate' });
      await deliver(late, 'network-error');
      expect(screen.getByRole('heading', { level: 1, name: 'Before you rate' })).toBeTruthy();
      expect(
        screen.queryByText('MovieMatch could not check whether you are signed in.'),
      ).toBeNull();
    });

    it('taste-profile-and-recommendations 2.1: a late success for the old request does not replace the new user', async () => {
      const late = lateMe();
      await signInWhileMeIsPending(late, NEW_ADA);
      await screen.findByRole('heading', { level: 1, name: 'Before you rate' });
      await deliver(late, { id: 99, display_name: 'Someone else', notice_acknowledged: true });
      expect(screen.getByRole('heading', { level: 1, name: 'Before you rate' })).toBeTruthy();
    });

    it('taste-profile-and-recommendations 1.1: a late 401 after register does not sign the new user out', async () => {
      const late = lateMe();
      mockApi(late, ({ path }) =>
        path === '/api/auth/register' ? { status: 201, body: NEW_ADA } : undefined,
      );
      renderAt('/register');
      fireEvent.change(await screen.findByLabelText('Display name'), {
        target: { value: 'Ada' },
      });
      fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'ada@example.com' } });
      fireEvent.change(screen.getByLabelText('Password'), {
        target: { value: 'correct-horse-42' },
      });
      fireEvent.click(screen.getByRole('button', { name: 'Create account' }));
      await screen.findByRole('heading', { level: 1, name: 'Before you rate' });
      await deliver(late, 'signed-out');
      expect(screen.getByRole('heading', { level: 1, name: 'Before you rate' })).toBeTruthy();
      expect(screen.queryByLabelText('Password')).toBeNull();
    });

    it('signing in aborts the pending GET /api/me', async () => {
      const late = lateMe();
      await signInWhileMeIsPending(late, ADA);
      await screen.findByRole('heading', { level: 1, name: 'Rate movies' });
      expect(late.aborted).toBe(true);
    });
  });

  it('"Try again" still loads GET /api/me again and uses its answer', async () => {
    let answer: Me = 'network-error';
    vi.stubGlobal(
      'fetch',
      vi.fn((input: string) => {
        if (input !== '/api/me') return Promise.resolve(new Response(null, { status: 404 }));
        if (answer === 'network-error') return Promise.reject(new TypeError('Failed to fetch'));
        return Promise.resolve(new Response(JSON.stringify(ADA), { status: 200 }));
      }),
    );
    renderAt('/onboarding');
    const alert = await screen.findByRole('alert');
    answer = ADA;
    fireEvent.click(within(alert).getByRole('button', { name: 'Try again' }));
    expect(await screen.findByRole('heading', { level: 1, name: 'Rate movies' })).toBeTruthy();
  });

  it('works under React StrictMode, which runs the effect twice', async () => {
    mockApi(ADA);
    render(
      <StrictMode>
        <MemoryRouter initialEntries={['/onboarding']}>
          <SessionProvider>
            <App />
          </SessionProvider>
        </MemoryRouter>
      </StrictMode>,
    );
    expect(await screen.findByRole('heading', { level: 1, name: 'Rate movies' })).toBeTruthy();
  });

  it.each<Me>(['signed-out', 'guest'])(
    '"Sign out" is offered only to a signed-in user (%s on About)',
    async (me) => {
      renderAt('/about', { me });
      fireEvent.click(screen.getByRole('button', { name: 'Account' }));
      await new Promise((resolve) => setTimeout(resolve, 20));
      expect(screen.queryByRole('button', { name: 'Sign out' })).toBeNull();
    },
  );
});
