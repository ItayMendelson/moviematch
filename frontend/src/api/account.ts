import { request } from './client.ts';

/** The signed-in Registered User, as `GET /api/me` returns it (taste-profile-and-recommendations design 3.1). */
export interface Account {
  id: number;
  displayName: string;
  noticeAcknowledged: boolean;
}

interface AccountBody {
  id: number;
  display_name: string;
  notice_acknowledged: boolean;
}

function toAccount(body: AccountBody): Account {
  return {
    id: body.id,
    displayName: body.display_name,
    noticeAcknowledged: body.notice_acknowledged,
  };
}

export async function getMe(signal?: AbortSignal): Promise<Account> {
  return toAccount(await request<AccountBody>('/api/me', { signal }));
}

export async function register(input: {
  displayName: string;
  email: string;
  password: string;
}): Promise<Account> {
  const body = { display_name: input.displayName, email: input.email, password: input.password };
  return toAccount(await request<AccountBody>('/api/auth/register', { method: 'POST', body }));
}

export async function signIn(input: { email: string; password: string }): Promise<Account> {
  return toAccount(
    await request<AccountBody>('/api/auth/sign-in', { method: 'POST', body: input }),
  );
}

export async function signOut(): Promise<void> {
  await request<undefined>('/api/auth/sign-out', { method: 'POST' });
}

export async function acknowledgeNotice(): Promise<Account> {
  return toAccount(await request<AccountBody>('/api/me/privacy-notice', { method: 'POST' }));
}
