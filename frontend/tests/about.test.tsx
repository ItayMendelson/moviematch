import { screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import tmdbLogo from '../public/tmdb-logo.svg?raw';
import { renderAt } from './helpers.tsx';

// SHA-256 of the file as TMDB publishes it (blue_short, themoviedb.org/about/logos-attribution).
const TMDB_LOGO_SHA256 = '8e7b30f73a4020692ccca9c88bafe5dcb6f8a62a4c6bc55cd9ba82bb2cd95f6c';

describe('taste-profile-and-recommendations 8.5: About screen attribution', () => {
  it('shows the exact TMDB notice', () => {
    renderAt('/about');
    expect(
      screen.getByText(
        'This product uses TMDB and the TMDB APIs but is not endorsed, certified, or otherwise approved by TMDB.',
      ),
    ).toBeTruthy();
  });

  it('shows the TMDB logo with a text alternative', () => {
    renderAt('/about');
    const logo = screen.getByRole('img', { name: 'TMDB' });
    expect(logo.getAttribute('src')).toBe('/tmdb-logo.svg');
  });

  it('ships the logo file unmodified', async () => {
    const bytes = new TextEncoder().encode(tmdbLogo);
    const digest = await crypto.subtle.digest('SHA-256', bytes);
    const hex = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
    expect(hex).toBe(TMDB_LOGO_SHA256);
  });

  it('says that poster images load from the provider, which sees the visitor IP address', () => {
    renderAt('/about');
    const statement = screen.getByText(/Poster images load directly from the Movie Data Provider/);
    expect(statement.textContent).toContain('IP address');
  });

  it('shows the MovieMatch wordmark and the screen title', () => {
    renderAt('/about');
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('About MovieMatch');
    expect(screen.getByRole('link', { name: 'MovieMatch' })).toBeTruthy();
  });
});
