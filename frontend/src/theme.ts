// Theme: the device's color-scheme setting first, then the user's choice, kept on this device only
// (taste-profile-and-recommendations 11.8, D-55). The choice is never sent to the server.
export type Theme = 'dark' | 'light';

export const THEME_KEY = 'mm_theme';

const listeners = new Set<() => void>();
// Used only when localStorage is blocked: the choice then lasts until the page closes.
let unsavedChoice: Theme | null = null;

function readStored(): Theme | null {
  try {
    const value = window.localStorage.getItem(THEME_KEY);
    return value === 'dark' || value === 'light' ? value : null;
  } catch {
    return null;
  }
}

function deviceTheme(): Theme {
  const query = window.matchMedia?.('(prefers-color-scheme: light)');
  return query?.matches ? 'light' : 'dark';
}

export function currentTheme(): Theme {
  return readStored() ?? unsavedChoice ?? deviceTheme();
}

function notify(): void {
  document.documentElement.dataset.theme = currentTheme();
  listeners.forEach((listener) => listener());
}

export function subscribeTheme(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function setTheme(theme: Theme): void {
  try {
    window.localStorage.setItem(THEME_KEY, theme);
    unsavedChoice = null;
  } catch {
    unsavedChoice = theme;
  }
  notify();
}

/** Call once before the first render. Returns a function that stops following the device setting. */
export function initTheme(): () => void {
  notify();
  const query = window.matchMedia?.('(prefers-color-scheme: light)');
  query?.addEventListener('change', notify);
  return () => query?.removeEventListener('change', notify);
}
