import { fireEvent, screen, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ADA, errorReply, mockApi, NEW_ADA, renderAt, type ApiCall } from './helpers.tsx';

function fill(email: string, password: string) {
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } });
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: password } });
}

function submit() {
  fireEvent.click(screen.getByRole('button', { name: /^Sign in/ }));
}

const posts = (calls: ApiCall[]) => calls.filter((c) => c.path === '/api/auth/sign-in');

async function openSignIn(reply: Parameters<typeof mockApi>[1] = () => undefined) {
  const calls = mockApi('signed-out', reply);
  renderAt('/sign-in');
  await screen.findByLabelText('Password');
  return calls;
}

describe('Sign in', () => {
  it('taste-profile-and-recommendations 2.1, 4.1: signing in before the notice is acknowledged opens the notice', async () => {
    const calls = await openSignIn(() => ({ status: 200, body: NEW_ADA }));
    fill('ada@example.com', 'correct-horse-42');
    submit();
    expect(await screen.findByRole('heading', { level: 1, name: 'Before you rate' })).toBeTruthy();
    expect(posts(calls)[0].body).toEqual({
      email: 'ada@example.com',
      password: 'correct-horse-42',
    });
  });

  it('taste-profile-and-recommendations 2.1: signing in after the notice was acknowledged opens rating', async () => {
    await openSignIn(() => ({ status: 200, body: ADA }));
    fill('ada@example.com', 'correct-horse-42');
    submit();
    const title = await screen.findByRole('heading', { level: 1, name: 'Rate movies' });
    expect(document.activeElement).toBe(title); // the new screen is announced
  });

  it('taste-profile-and-recommendations 2.3: wrong credentials show one message and clear the password', async () => {
    await openSignIn(() =>
      errorReply(401, 'INVALID_CREDENTIALS', 'Email or password is incorrect.'),
    );
    fill('ada@example.com', 'wrong-password');
    submit();
    expect((await screen.findByRole('alert')).textContent).toBe('Email or password is incorrect.');
    const password = screen.getByLabelText('Password') as HTMLInputElement;
    expect(password.value).toBe('');
    expect(document.activeElement).toBe(password);
    expect((screen.getByLabelText('Email') as HTMLInputElement).value).toBe('ada@example.com');
  });

  it('taste-profile-and-recommendations 2.5: too many attempts shows how long to wait, and the form stays usable', async () => {
    await openSignIn(() => errorReply(429, 'TOO_MANY_ATTEMPTS'));
    fill('ada@example.com', 'wrong-password');
    submit();
    expect((await screen.findByRole('alert')).textContent).toBe(
      'Too many sign-in attempts for this email. Wait up to 10 minutes, then try again.',
    );
    expect(screen.getByRole('button', { name: 'Sign in' }).getAttribute('aria-disabled')).toBe(
      null,
    );
  });

  it.each([
    ['', 'correct-horse-42', 'Email', 'Enter your email address.'],
    ['ada@example.com', '', 'Password', 'Enter your password.'],
  ])(
    'an empty field is caught before sending (%j, %j)',
    async (email, password, label, message) => {
      const calls = await openSignIn();
      fill(email, password);
      submit();
      const field = screen.getByLabelText(label);
      await waitFor(() => expect(field.getAttribute('aria-invalid')).toBe('true'));
      expect(screen.getByText(message)).toBeTruthy();
      expect(document.activeElement).toBe(field);
      expect(posts(calls)).toEqual([]);
    },
  );

  it('a double submit sends one request', async () => {
    const calls = await openSignIn(() => 'pending');
    fill('ada@example.com', 'correct-horse-42');
    const form = screen.getByLabelText('Password').closest('form')!;
    fireEvent.submit(form);
    fireEvent.submit(form);
    await waitFor(() => expect(posts(calls)).toHaveLength(1));
    expect(screen.getByRole('img', { name: 'Loading' })).toBeTruthy();
  });

  it('a network failure shows a plain message', async () => {
    await openSignIn(() => 'network-error');
    fill('ada@example.com', 'correct-horse-42');
    submit();
    expect((await screen.findByRole('alert')).textContent).toContain(
      'MovieMatch could not be reached.',
    );
  });

  it.each(['pending', 'network-error'] as const)(
    'the form is shown while GET /api/me is %s',
    async (me) => {
      mockApi(me);
      renderAt('/sign-in');
      expect(await screen.findByLabelText('Password')).toBeTruthy();
      expect(screen.getByRole('button', { name: 'Sign in' })).toBeTruthy();
    },
  );

  it('autofill: email and current-password, an email input, and no browser validation', async () => {
    await openSignIn();
    expect(screen.getByLabelText('Email').getAttribute('autocomplete')).toBe('email');
    expect(screen.getByLabelText('Email').getAttribute('type')).toBe('email');
    expect(screen.getByLabelText('Password').getAttribute('autocomplete')).toBe('current-password');
    expect(screen.getByLabelText('Password').closest('form')!.noValidate).toBe(true);
  });

  it.each([
    [ADA, 'Rate movies'],
    [NEW_ADA, 'Before you rate'],
  ])('a signed-in user who opens /sign-in or /register goes on', async (me, title) => {
    for (const path of ['/sign-in', '/register']) {
      mockApi(me);
      const view = renderAt(path);
      expect(await screen.findByRole('heading', { level: 1, name: title })).toBeTruthy();
      view.unmount();
    }
  });
});
