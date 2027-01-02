import { fireEvent, screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { PLACEHOLDER_ROUTES } from '../src/routes.ts';
import { ADA, openAccountMenu, renderAt } from './helpers.tsx';

const ROUTES = [
  '/',
  '/sign-in',
  '/register',
  '/privacy-notice',
  ...PLACEHOLDER_ROUTES.map((route) => route.path.replace(':roomCode', 'ABC123')),
  '/about',
  '/no-such-page',
];

describe.each(ROUTES)('route %s', (path) => {
  it('taste-profile-and-recommendations 8.5: has a footer link to About', () => {
    renderAt(path);
    const footer = screen.getByRole('contentinfo');
    expect(within(footer).getByRole('link', { name: 'About' }).getAttribute('href')).toBe('/about');
  });

  it('taste-profile-and-recommendations 11.8: has the theme switch', () => {
    renderAt(path);
    expect(screen.getByRole('button', { name: /^Switch to (light|dark) theme$/ })).toBeTruthy();
  });
});

describe('shell', () => {
  it('taste-profile-and-recommendations 8.5: the footer link opens the About screen from another screen', () => {
    renderAt('/join');
    fireEvent.click(within(screen.getByRole('contentinfo')).getByRole('link', { name: 'About' }));
    expect(screen.getByRole('heading', { level: 1, name: 'About MovieMatch' })).toBeTruthy();
  });

  it('the start page leads to Join a Room', () => {
    renderAt('/');
    expect(screen.getByRole('heading', { level: 1, name: 'Join a Room' })).toBeTruthy();
  });

  it('placeholder screens show only the title and that they are not ready, with no form', async () => {
    renderAt('/onboarding', { me: ADA });
    expect((await screen.findByRole('heading', { level: 1 })).textContent).toBe('Rate movies');
    expect(screen.getByText('This screen is not ready yet.')).toBeTruthy();
    expect(screen.queryByRole('textbox')).toBeNull();
    expect(screen.queryByText(/task/i)).toBeNull();
  });

  it.each(['/sign-in', '/register', '/join'])(
    '%s has the top row with a link to its neighbour and no account menu',
    (path) => {
      renderAt(path);
      expect(screen.queryByRole('button', { name: 'Account' })).toBeNull();
      const header = screen.getByRole('banner');
      expect(within(header).getAllByRole('link')).toHaveLength(2);
    },
  );

  it('the account menu links only to Rating history and About until the other screens exist', async () => {
    renderAt('/history', { me: ADA });
    await openAccountMenu('Rating history');
    const menu = screen.getByRole('list', { name: 'Account menu' });
    expect(
      within(menu)
        .getAllByRole('link')
        .map((link) => link.textContent),
    ).toEqual(['Rating history', 'About']);
  });

  it('an unknown address shows the not-found card with a way back', () => {
    renderAt('/no-such-page');
    expect(screen.getByText('Page not found')).toBeTruthy();
    expect(screen.getByRole('link', { name: 'Go to the start' }).getAttribute('href')).toBe('/');
  });
});
