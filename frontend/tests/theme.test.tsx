import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import indexHtml from '../index.html?raw';
import { ThemeSwitch } from '../src/components/ThemeSwitch.tsx';
import { initTheme, setTheme, THEME_KEY } from '../src/theme.ts';
import { mockDeviceScheme } from './helpers.tsx';

const html = () => document.documentElement;

/** A reload: the page and its in-memory state are gone, localStorage stays. */
function reload(): void {
  delete html().dataset.theme;
  initTheme();
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe('taste-profile-and-recommendations 11.8: theme', () => {
  it('starts in the dark theme on a device set to light, when nothing is stored (D-67)', () => {
    mockDeviceScheme('light');
    initTheme();
    expect(html().dataset.theme).toBe('dark');
    expect(window.localStorage.getItem(THEME_KEY)).toBeNull();
  });

  it('a change of the device setting does not change the theme (D-67)', () => {
    const device = mockDeviceScheme('dark');
    initTheme();
    device.change('light');
    expect(html().dataset.theme).toBe('dark');
  });

  it('the first paint is already dark: index.html sets data-theme="dark" before any script runs', () => {
    const root = /<html\b[^>]*>/.exec(indexHtml)?.[0] ?? '';
    expect(root).toContain('data-theme="dark"');
    const scriptAt = indexHtml.indexOf('<script');
    expect(indexHtml.indexOf('data-theme="dark"')).toBeLessThan(scriptAt);
  });

  it('the switch changes the theme, names the theme it switches to and stores the choice', () => {
    initTheme();
    render(<ThemeSwitch />);
    fireEvent.click(screen.getByRole('button', { name: 'Switch to light theme' }));
    expect(html().dataset.theme).toBe('light');
    expect(window.localStorage.getItem(THEME_KEY)).toBe('light');
    fireEvent.click(screen.getByRole('button', { name: 'Switch to dark theme' }));
    expect(html().dataset.theme).toBe('dark');
    expect(window.localStorage.getItem(THEME_KEY)).toBe('dark');
  });

  it('the choice of light survives a reload, on a device set to dark', () => {
    mockDeviceScheme('dark');
    initTheme();
    const view = render(<ThemeSwitch />);
    fireEvent.click(screen.getByRole('button', { name: 'Switch to light theme' }));
    view.unmount();
    reload();
    expect(html().dataset.theme).toBe('light');
  });

  it.each(['purple', '', 'LIGHT', '"light"'])(
    'an invalid stored value (%j) gives the dark theme, also on a device set to light',
    (value) => {
      mockDeviceScheme('light');
      window.localStorage.setItem(THEME_KEY, value);
      initTheme();
      expect(html().dataset.theme).toBe('dark');
    },
  );

  it('blocked localStorage gives the dark theme, and a choice lasts until the page closes', () => {
    mockDeviceScheme('light');
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new DOMException('blocked', 'SecurityError');
    });
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new DOMException('blocked', 'SecurityError');
    });
    initTheme();
    expect(html().dataset.theme).toBe('dark');
    setTheme('light');
    expect(html().dataset.theme).toBe('light');

    // Clear the in-memory choice, so that it does not leak into other tests.
    vi.restoreAllMocks();
    setTheme('dark');
  });
});
