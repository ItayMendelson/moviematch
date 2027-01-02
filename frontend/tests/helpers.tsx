import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { vi } from 'vitest';
import { App } from '../src/App.tsx';
import { SessionProvider } from '../src/session/SessionProvider.tsx';

/** A synthetic Registered User as the backend returns it (example.com addresses only). */
export interface MeBody {
  id: number;
  display_name: string;
  notice_acknowledged: boolean;
}

export const ADA: MeBody = { id: 7, display_name: 'Ada', notice_acknowledged: true };
export const NEW_ADA: MeBody = { ...ADA, notice_acknowledged: false };

export type Reply = { status: number; body?: unknown } | 'network-error' | 'pending';

export interface ApiCall {
  method: string;
  path: string;
  body: unknown;
}

/** GET /api/me answers: a user, signed out (401), a Guest (403), a network failure or never. */
export type Me = MeBody | 'signed-out' | 'guest' | 'network-error' | 'pending' | LateMe;

/** A GET /api/me answer that the test releases later with `answer()`. */
export interface LateMe {
  kind: 'late';
  answer: (me: Exclude<Me, 'pending' | LateMe>) => void;
  /** True once the app aborted the pending request. */
  readonly aborted: boolean;
  /** Used by the fetch mock: the response once answered, or an AbortError once aborted. */
  settle: (signal?: AbortSignal | null) => Promise<Response>;
}

/**
 * Creates a late GET /api/me. Like a real fetch, the pending request rejects with an
 * AbortError when the app aborts it.
 */
export function lateMe(): LateMe {
  let release: ((me: Exclude<Me, 'pending' | LateMe>) => void) | undefined;
  const answered = new Promise<Exclude<Me, 'pending' | LateMe>>((resolve) => {
    release = resolve;
  });
  let aborted = false;
  return {
    kind: 'late',
    answer: (me) => release?.(me),
    get aborted() {
      return aborted;
    },
    settle: (signal) =>
      new Promise<Response>((resolve, reject) => {
        signal?.addEventListener('abort', () => {
          aborted = true;
          reject(new DOMException('Aborted', 'AbortError'));
        });
        void answered.then((me) => {
          const reply = meReply(me);
          if (reply === 'network-error') {
            reject(new TypeError('Failed to fetch'));
            return;
          }
          if (reply === 'pending') return;
          resolve(responseFor(reply));
        });
      }),
  };
}

function responseFor(reply: { status: number; body?: unknown }): Response {
  const text = reply.body === undefined ? null : JSON.stringify(reply.body);
  return new Response(text, { status: reply.status });
}

export function errorReply(status: number, code: string, message = 'Server message'): Reply {
  return { status, body: { error: { code, message } } };
}

function meReply(me: Exclude<Me, LateMe>): Reply {
  if (me === 'signed-out') return errorReply(401, 'NOT_SIGNED_IN', 'Please sign in.');
  if (me === 'guest') return errorReply(403, 'GUEST_NOT_ALLOWED');
  if (me === 'network-error' || me === 'pending') return me;
  return { status: 200, body: me };
}

/**
 * Replaces fetch. `handle` answers every request except GET /api/me; undefined means 404.
 * Returns the list of calls, in order, so tests can count requests.
 */
export function mockApi(me: Me, handle: (call: ApiCall) => Reply | undefined = () => undefined) {
  const calls: ApiCall[] = [];
  vi.stubGlobal(
    'fetch',
    vi.fn((input: string, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      const body = typeof init?.body === 'string' ? JSON.parse(init.body) : undefined;
      const call = { method, path: input, body };
      calls.push(call);
      const isMe = method === 'GET' && input === '/api/me';
      if (isMe && typeof me === 'object' && 'kind' in me) {
        return me.settle(init?.signal);
      }
      const reply = isMe
        ? meReply(me as Exclude<Me, LateMe>)
        : (handle(call) ?? errorReply(404, 'NOT_FOUND'));
      if (reply === 'pending') return new Promise<Response>(() => {});
      if (reply === 'network-error') return Promise.reject(new TypeError('Failed to fetch'));
      return Promise.resolve(responseFor(reply));
    }),
  );
  return calls;
}

/** Renders the app at `path`. Without `mockApi` first, GET /api/me answers 401 (signed out). */
export function renderAt(path: string, options: { me?: Me } = {}) {
  if (!vi.isMockFunction(globalThis.fetch)) mockApi(options.me ?? 'signed-out');
  return render(
    <MemoryRouter initialEntries={[path]}>
      <SessionProvider>
        <App />
      </SessionProvider>
    </MemoryRouter>,
  );
}

/**
 * Opens the account menu once the screen with this title is shown. While GET /api/me loads, the
 * loading card has its own header, so a menu opened earlier would be replaced.
 */
export async function openAccountMenu(title: string) {
  await screen.findByRole('heading', { level: 1, name: title });
  fireEvent.click(screen.getByRole('button', { name: 'Account' }));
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
