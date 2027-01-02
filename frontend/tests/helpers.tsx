import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { App } from '../src/App.tsx';

export function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

/** Makes `prefers-color-scheme` report the given scheme, and lets a test change it later. */
export function mockDeviceScheme(initial: 'dark' | 'light') {
  let light = initial === 'light';
  const listeners = new Set<() => void>();
  window.matchMedia = ((query: string) => ({
    media: query,
    get matches() {
      return light && query.includes('light');
    },
    addEventListener: (_: string, listener: () => void) => listeners.add(listener),
    removeEventListener: (_: string, listener: () => void) => listeners.delete(listener),
  })) as unknown as typeof window.matchMedia;
  return {
    change(next: 'dark' | 'light') {
      light = next === 'light';
      listeners.forEach((listener) => listener());
    },
  };
}
