// Theme: dark until the user chooses, then the user's choice, kept on this device only
// (taste-profile-and-recommendations 11.8, D-55, D-67). The device's color-scheme setting is not
// used, and the choice is never sent to the server.
export type Theme = 'dark' | 'light';

export const THEME_KEY = 'mm_theme';

const DEFAULT_THEME: Theme = 'dark';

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

/** The stored choice; a missing or invalid value, or blocked localStorage, gives dark. */
export function currentTheme(): Theme {
  return readStored() ?? unsavedChoice ?? DEFAULT_THEME;
}

function apply(): void {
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
  apply();
}

/**
 * Call once before the first render. index.html already sets data-theme="dark", so the first
 * paint is dark; this switches to the stored choice, if there is one.
 */
export function initTheme(): void {
  apply();
}
