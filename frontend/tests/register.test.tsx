import { fireEvent, screen, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { errorReply, mockApi, NEW_ADA, renderAt, type ApiCall } from './helpers.tsx';

function fill(name: string, email: string, password: string) {
  fireEvent.change(screen.getByLabelText('Display name'), { target: { value: name } });
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } });
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: password } });
}

function submit() {
  fireEvent.click(screen.getByRole('button', { name: /Create account/ }));
}

const posts = (calls: ApiCall[]) => calls.filter((c) => c.path === '/api/auth/register');

async function openRegister(reply: Parameters<typeof mockApi>[1] = () => undefined) {
  const calls = mockApi('signed-out', reply);
  renderAt('/register');
  await screen.findByRole('heading', { level: 1, name: 'Register' });
  return calls;
}

describe('Register', () => {
  it('taste-profile-and-recommendations 1.4: the form states what is stored and why', async () => {
    await openRegister();
    const text = screen.getByText(/^We store your display name/).textContent ?? '';
    for (const item of [
      'display name',
      'email address',
      'a hash of your password (never the password itself)',
      'your Ratings',
      'the Movies shown to you for rating',
      'your Room activity',
      'to sign you in',
      'to learn your taste',
      'to run your Movie Night Rooms',
    ]) {
      expect(text).toContain(item);
    }
    expect(text).not.toMatch(/delete/i); // deletion is mentioned in the notice only (D-66)
  });

  it('taste-profile-and-recommendations 1.1: a valid form creates the account, signs in and opens the privacy notice', async () => {
    const calls = await openRegister(({ path }) =>
      path === '/api/auth/register' ? { status: 201, body: NEW_ADA } : undefined,
    );
    fill('  Ada  ', 'ada@example.com', 'correct-horse-42');
    submit();
    expect(await screen.findByRole('heading', { level: 1, name: 'Before you rate' })).toBeTruthy();
    expect(posts(calls)).toEqual([
      {
        method: 'POST',
        path: '/api/auth/register',
        body: { display_name: '  Ada  ', email: 'ada@example.com', password: 'correct-horse-42' },
      },
    ]);
  });

  it('taste-profile-and-recommendations 1.5: EMAIL_TAKEN marks the email field, keeps the values and offers sign-in', async () => {
    await openRegister(() => errorReply(409, 'EMAIL_TAKEN'));
    fill('Ada', 'ada@example.com', 'correct-horse-42');
    submit();
    const email = screen.getByLabelText('Email');
    await waitFor(() => expect(email.getAttribute('aria-invalid')).toBe('true'));
    expect(document.activeElement).toBe(email);
    const describedBy = email.getAttribute('aria-describedby') ?? '';
    const message = document.getElementById(describedBy.split(' ')[0])?.textContent ?? '';
    expect(message).toContain('An account with this email already exists.');
    expect(screen.getByRole('link', { name: 'Sign in instead' }).getAttribute('href')).toBe(
      '/sign-in',
    );
    expect((screen.getByLabelText('Display name') as HTMLInputElement).value).toBe('Ada');
    expect((email as HTMLInputElement).value).toBe('ada@example.com');
    expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('correct-horse-42');
  });

  it.each([
    ["Invalid value for field 'email'.", 'Email', 'Enter a valid email address'],
    ["Invalid value for field 'display_name'.", 'Display name', 'Enter a display name of 1 to 40'],
    ["The field 'password' is required.", 'Password', 'Use at least 8 and at most 128'],
  ])(
    'taste-profile-and-recommendations 1.6: INVALID_INPUT naming a field marks that field (%s)',
    async (serverMessage, label, shown) => {
      await openRegister(() => errorReply(400, 'INVALID_INPUT', serverMessage));
      fill('Ada', 'ada@example.com', 'correct-horse-42');
      submit();
      const field = screen.getByLabelText(label);
      await waitFor(() => expect(field.getAttribute('aria-invalid')).toBe('true'));
      expect(document.activeElement).toBe(field);
      expect(screen.getByText(new RegExp(shown))).toBeTruthy();
      expect(screen.queryByText(serverMessage)).toBeNull();
    },
  );

  it('taste-profile-and-recommendations 1.6: INVALID_INPUT naming an unknown field shows the general error (D-66)', async () => {
    await openRegister(() => errorReply(400, 'INVALID_INPUT', "Unknown field 'admin'."));
    fill('Ada', 'ada@example.com', 'correct-horse-42');
    submit();
    expect((await screen.findByRole('alert')).textContent).toBe(
      'MovieMatch could not accept one of the values. Check the form, then send it again.',
    );
    expect(screen.queryByText(/admin/)).toBeNull();
  });

  it('a server error (500) says that the problem is on the server side', async () => {
    await openRegister(() => errorReply(500, 'INTERNAL_ERROR'));
    fill('Ada', 'ada@example.com', 'correct-horse-42');
    submit();
    expect((await screen.findByRole('alert')).textContent).toBe(
      'MovieMatch had a problem on its side. Try again in a moment.',
    );
  });

  it.each([
    ['', 'ada@example.com', 'correct-horse-42', 'Display name'],
    ['   ', 'ada@example.com', 'correct-horse-42', 'Display name'],
    ['x'.repeat(41), 'ada@example.com', 'correct-horse-42', 'Display name'],
    ['Ada', '  ', 'correct-horse-42', 'Email'],
    ['Ada', 'ada@example.com', 'x'.repeat(7), 'Password'],
    ['Ada', 'ada@example.com', 'x'.repeat(129), 'Password'],
  ])(
    'taste-profile-and-recommendations 1.2, 1.9: an invalid value is caught before sending (name %j)',
    async (name, email, password, label) => {
      const calls = await openRegister();
      fill(name, email, password);
      submit();
      const field = screen.getByLabelText(label);
      await waitFor(() => expect(field.getAttribute('aria-invalid')).toBe('true'));
      expect(document.activeElement).toBe(field);
      expect(posts(calls)).toEqual([]);
    },
  );

  it('taste-profile-and-recommendations 1.2, 1.9: the boundary values 40 characters and 8 characters are sent', async () => {
    const calls = await openRegister(() => ({ status: 201, body: NEW_ADA }));
    fill('y'.repeat(40), 'ada@example.com', 'x'.repeat(8));
    submit();
    await screen.findByRole('heading', { level: 1, name: 'Before you rate' });
    expect(posts(calls)).toHaveLength(1);
  });

  it('a double submit sends one request, and the button shows that it is working', async () => {
    const calls = await openRegister(() => 'pending');
    fill('Ada', 'ada@example.com', 'correct-horse-42');
    const form = screen.getByRole('button', { name: /Create account/ }).closest('form')!;
    fireEvent.submit(form);
    fireEvent.submit(form);
    submit();
    await waitFor(() => expect(posts(calls)).toHaveLength(1));
    const button = screen.getByRole('button', { name: /Create account/ });
    expect(button.getAttribute('aria-disabled')).toBe('true');
    expect(screen.getByRole('img', { name: 'Loading' })).toBeTruthy();
    expect(posts(calls)).toHaveLength(1);
  });

  it('a network failure shows a plain message and keeps the typed values', async () => {
    await openRegister(() => 'network-error');
    fill('Ada', 'ada@example.com', 'correct-horse-42');
    submit();
    expect((await screen.findByRole('alert')).textContent).toContain(
      'MovieMatch could not be reached.',
    );
    expect((screen.getByLabelText('Email') as HTMLInputElement).value).toBe('ada@example.com');
    expect(
      screen.getByRole('button', { name: 'Create account' }).getAttribute('aria-disabled'),
    ).toBe(null);
  });

  it('autofill: autocomplete values, an email input and no browser validation messages', async () => {
    await openRegister();
    expect(screen.getByLabelText('Display name').getAttribute('autocomplete')).toBe('name');
    expect(screen.getByLabelText('Email').getAttribute('autocomplete')).toBe('email');
    expect(screen.getByLabelText('Email').getAttribute('type')).toBe('email');
    expect(screen.getByLabelText('Password').getAttribute('autocomplete')).toBe('new-password');
    expect(screen.getByRole('button', { name: 'Create account' }).closest('form')!.noValidate).toBe(
      true,
    );
  });
});
