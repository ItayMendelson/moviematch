import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { ThemeSwitch } from '../src/components/ThemeSwitch.tsx';
import { initTheme, THEME_KEY } from '../src/theme.ts';
import { mockDeviceScheme } from './helpers.tsx';

const html = () => document.documentElement;
let stop: (() => void) | undefined;

function start(): void {
  stop = initTheme();
}

afterEach(() => {
  stop?.();
  stop = undefined;
});

describe('taste-profile-and-recommendations 11.8: theme', () => {
  it('starts in the dark theme when the device prefers dark and nothing is stored', () => {
    mockDeviceScheme('dark');
    start();
    expect(html().dataset.theme).toBe('dark');
    expect(window.localStorage.getItem(THEME_KEY)).toBeNull();
  });

  it('starts in the light theme when the device prefers light and nothing is stored', () => {
    mockDeviceScheme('light');
    start();
    expect(html().dataset.theme).toBe('light');
  });

  it('follows a change of the device setting until the user chooses a theme', () => {
    const device = mockDeviceScheme('dark');
    start();
    device.change('light');
    expect(html().dataset.theme).toBe('light');
  });

  it('the switch changes the theme, names the theme it switches to and stores the choice', () => {
    mockDeviceScheme('dark');
    start();
    render(<ThemeSwitch />);
    fireEvent.click(screen.getByRole('button', { name: 'Switch to light theme' }));
    expect(html().dataset.theme).toBe('light');
    expect(window.localStorage.getItem(THEME_KEY)).toBe('light');
    fireEvent.click(screen.getByRole('button', { name: 'Switch to dark theme' }));
    expect(html().dataset.theme).toBe('dark');
    expect(window.localStorage.getItem(THEME_KEY)).toBe('dark');
  });

  it('keeps the choice after a reload, even though the device setting says otherwise', () => {
    mockDeviceScheme('dark');
    start();
    const view = render(<ThemeSwitch />);
    fireEvent.click(screen.getByRole('button', { name: 'Switch to light theme' }));

    // A reload: the page and its in-memory state are gone, localStorage stays.
    view.unmount();
    stop?.();
    delete html().dataset.theme;
    start();

    expect(html().dataset.theme).toBe('light');
  });

  it('ignores a later change of the device setting once the user has chosen', () => {
    const device = mockDeviceScheme('dark');
    start();
    render(<ThemeSwitch />);
    fireEvent.click(screen.getByRole('button', { name: 'Switch to light theme' }));
    device.change('dark');
    device.change('light');
    device.change('dark');
    expect(html().dataset.theme).toBe('light');
  });

  it('ignores a stored value that is not a theme', () => {
    mockDeviceScheme('light');
    window.localStorage.setItem(THEME_KEY, 'purple');
    start();
    expect(html().dataset.theme).toBe('light');
  });
});
