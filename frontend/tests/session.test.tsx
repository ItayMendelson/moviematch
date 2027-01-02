import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ADA, errorReply, mockApi, openAccountMenu, renderAt, type Me } from './helpers.tsx';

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
