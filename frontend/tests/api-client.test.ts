import { afterEach, describe, expect, it, vi } from 'vitest';
import { ApiError, request } from '../src/api/index.ts';

function respond(body: BodyInit | null, status: number): void {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(body, { status })));
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('API client', () => {
  it('returns the parsed JSON body on success', async () => {
    respond(JSON.stringify({ ok: true }), 200);
    await expect(request<{ ok: boolean }>('/api/ping')).resolves.toEqual({ ok: true });
  });

  it('sends a JSON body with its content type, and keeps the session cookie on the same origin', async () => {
    respond('{}', 200);
    await request('/api/things', { method: 'POST', body: { name: 'Noa' } });
    const [path, init] = vi.mocked(fetch).mock.calls[0];
    expect(path).toBe('/api/things');
    expect(init?.method).toBe('POST');
    expect(init?.body).toBe('{"name":"Noa"}');
    expect(init?.headers).toEqual({ 'Content-Type': 'application/json' });
    expect(init?.credentials).toBe('same-origin');
  });

  it('resolves with undefined for 204 No Content', async () => {
    respond(null, 204);
    await expect(request('/api/things/1', { method: 'DELETE' })).resolves.toBeUndefined();
  });

  it('turns {"error": {"code", "message"}} into an ApiError that can be retried on 503', async () => {
    respond(
      JSON.stringify({
        error: { code: 'PROVIDER_UNAVAILABLE', message: 'Movie data is temporarily unavailable.' },
      }),
      503,
    );
    const error = await request('/api/recommendations').catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({
      status: 503,
      code: 'PROVIDER_UNAVAILABLE',
      message: 'Movie data is temporarily unavailable.',
      canRetry: true,
    });
  });

  it.each([502, 504])(
    'offers a retry on %i, which nginx sends while the backend is down or restarting',
    async (status) => {
      respond('<html>Bad gateway</html>', status);
      const error = await request('/api/ping').catch((e: unknown) => e);
      expect(error).toMatchObject({ status, code: 'UNREADABLE_RESPONSE', canRetry: true });
    },
  );

  it('does not offer a retry for a server error that repeating cannot fix', async () => {
    respond(
      JSON.stringify({ error: { code: 'INTERNAL_ERROR', message: 'Something broke.' } }),
      500,
    );
    const error = await request('/api/ping').catch((e: unknown) => e);
    expect(error).toMatchObject({ status: 500, canRetry: false });
  });

  it('does not offer a retry for a conflict such as ROOM_CLOSED', async () => {
    respond(JSON.stringify({ error: { code: 'ROOM_CLOSED', message: 'Voting has ended.' } }), 409);
    const error = await request('/api/rooms/ABC123/votes', { method: 'PUT', body: {} }).catch(
      (e: unknown) => e,
    );
    expect(error).toMatchObject({ status: 409, code: 'ROOM_CLOSED', canRetry: false });
  });

  it('maps an error body of the wrong shape to UNREADABLE_RESPONSE with a plain message', async () => {
    respond('<html>Bad gateway</html>', 502);
    const error = await request('/api/ping').catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({ status: 502, code: 'UNREADABLE_RESPONSE' });
    expect((error as ApiError).message).not.toContain('<html>');
  });

  it('maps a success body that is not JSON to UNREADABLE_RESPONSE', async () => {
    respond('not json', 200);
    await expect(request('/api/ping')).rejects.toMatchObject({ code: 'UNREADABLE_RESPONSE' });
  });

  it('maps a network failure to NETWORK_ERROR, which can be retried', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')));
    const error = await request('/api/ping').catch((e: unknown) => e);
    expect(error).toMatchObject({ status: 0, code: 'NETWORK_ERROR', canRetry: true });
  });

  it('lets an aborted request stay an AbortError, so screens can ignore it', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new DOMException('Aborted', 'AbortError')));
    await expect(request('/api/ping')).rejects.toMatchObject({ name: 'AbortError' });
  });
});

describe('fetch stays inside src/api', () => {
  it('no other source file calls fetch directly (frontend-conventions.md)', () => {
    const files = import.meta.glob('/src/**/*.{ts,tsx}', {
      query: '?raw',
      import: 'default',
      eager: true,
    }) as Record<string, string>;
    const offenders = Object.entries(files)
      .filter(([path]) => !path.startsWith('/src/api/'))
      .filter(([, source]) => /\bfetch\s*\(/.test(source))
      .map(([path]) => path);
    expect(Object.keys(files).length).toBeGreaterThan(10);
    expect(offenders).toEqual([]);
  });
});
