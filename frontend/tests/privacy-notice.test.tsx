import { fireEvent, screen, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ADA, errorReply, mockApi, NEW_ADA, renderAt } from './helpers.tsx';

describe('Privacy notice', () => {
  it('taste-profile-and-recommendations 4.3: the notice says Ratings are private, deleted with the account and never shown to others', async () => {
    renderAt('/privacy-notice', { me: NEW_ADA });
    expect(
      await screen.findByText(
        'Your Ratings are private. Only you can see them. Other Participants in a Room never see them, and they are deleted when you delete your account.',
      ),
    ).toBeTruthy();
  });

  it('taste-profile-and-recommendations 4.4: the notice says posters come from the Movie Data Provider, which receives the IP address', async () => {
    renderAt('/privacy-notice', { me: NEW_ADA });
    expect(
      await screen.findByText(
        'Poster images load directly from the Movie Data Provider, TMDB, so it receives your IP address.',
      ),
    ).toBeTruthy();
  });

  it.each(['/onboarding', '/recommendations', '/history'])(
    'taste-profile-and-recommendations 4.1: a user who has not acknowledged the notice and opens %s sees the notice first',
    async (path) => {
      renderAt(path, { me: NEW_ADA });
      expect(
        await screen.findByRole('heading', { level: 1, name: 'Before you rate' }),
      ).toBeTruthy();
    },
  );

  it('taste-profile-and-recommendations 4.1: a user who already acknowledged it and opens /privacy-notice goes to rating', async () => {
    renderAt('/privacy-notice', { me: ADA });
    expect(await screen.findByRole('heading', { level: 1, name: 'Rate movies' })).toBeTruthy();
  });

  it('taste-profile-and-recommendations 4.1: "Continue to rating" records the acknowledgement once and opens rating', async () => {
    const calls = mockApi(NEW_ADA, ({ path }) =>
      path === '/api/me/privacy-notice' ? { status: 200, body: ADA } : undefined,
    );
    renderAt('/privacy-notice');
    const button = await screen.findByRole('button', { name: 'Continue to rating' });
    fireEvent.submit(button.closest('form')!);
    fireEvent.submit(button.closest('form')!);
    expect(await screen.findByRole('heading', { level: 1, name: 'Rate movies' })).toBeTruthy();
    expect(calls.filter((c) => c.path === '/api/me/privacy-notice')).toHaveLength(1);
  });

  it('an ended Session (401) while acknowledging leads to sign-in (useSession handleAuthError)', async () => {
    mockApi(NEW_ADA, () => errorReply(401, 'NOT_SIGNED_IN', 'Please sign in.'));
    renderAt('/privacy-notice');
    fireEvent.click(await screen.findByRole('button', { name: 'Continue to rating' }));
    expect(await screen.findByLabelText('Password')).toBeTruthy();
    expect(screen.getByRole('heading', { level: 1, name: 'Sign in' })).toBeTruthy();
  });

  it('a network failure while acknowledging shows a plain message and stays', async () => {
    mockApi(NEW_ADA, () => 'network-error');
    renderAt('/privacy-notice');
    fireEvent.click(await screen.findByRole('button', { name: 'Continue to rating' }));
    await waitFor(() =>
      expect(screen.getByRole('alert').textContent).toContain('MovieMatch could not be reached.'),
    );
    expect(screen.getByRole('heading', { level: 1, name: 'Before you rate' })).toBeTruthy();
  });
});
