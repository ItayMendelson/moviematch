import { ApiError } from '../api/index.ts';
import { TEXT } from '../text.ts';

export type AccountField = 'display_name' | 'email' | 'password';

export type AccountError =
  | { kind: 'field'; field: AccountField; message: string; signInLink?: boolean }
  | { kind: 'form'; message: string; clearPassword?: boolean };

const FIELD_MESSAGES: Record<AccountField, string> = {
  display_name: TEXT.accountErrors.displayName,
  email: TEXT.accountErrors.email,
  password: TEXT.accountErrors.passwordLength,
};

/**
 * The field that an INVALID_INPUT message names. The backend writes the field name in single
 * quotes, for example "Invalid value for field 'email'." (D-64). This is a contract (D-66): a name
 * this form does not know gives null, and the caller shows the general error.
 */
export function fieldFromMessage(
  message: string,
  fields: readonly AccountField[],
): AccountField | null {
  const match = /'([a-z_]+)'/.exec(message);
  const name = match?.[1];
  return fields.find((field) => field === name) ?? null;
}

/** Turn a failed account request into what the form shows. Server messages are never shown as they are. */
export function describeAccountError(
  error: unknown,
  fields: readonly AccountField[],
): AccountError {
  if (!(error instanceof ApiError)) {
    return { kind: 'form', message: TEXT.accountErrors.serverProblem };
  }
  switch (error.code) {
    case 'EMAIL_TAKEN':
      return {
        kind: 'field',
        field: 'email',
        message: TEXT.accountErrors.emailTaken,
        signInLink: true,
      };
    case 'INVALID_CREDENTIALS':
      return { kind: 'form', message: TEXT.accountErrors.invalidCredentials, clearPassword: true };
    case 'TOO_MANY_ATTEMPTS':
      return { kind: 'form', message: TEXT.accountErrors.tooManyAttempts };
    case 'INVALID_INPUT': {
      const field = fieldFromMessage(error.message, fields);
      return field
        ? { kind: 'field', field, message: FIELD_MESSAGES[field] }
        : { kind: 'form', message: TEXT.accountErrors.unknownField };
    }
    default:
      return {
        kind: 'form',
        message: error.canRetry ? TEXT.errors.network : TEXT.accountErrors.serverProblem,
      };
  }
}

/** Length in characters as the backend counts them (Unicode code points, not UTF-16 units). */
export function characterCount(value: string): number {
  return Array.from(value).length;
}
