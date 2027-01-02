import { useRef, useState, type FormEvent, type ReactNode } from 'react';
import { Link } from 'react-router';
import { register } from '../api/index.ts';
import { SubmitButton } from '../components/Button.tsx';
import { FormMessage } from '../components/FormMessage.tsx';
import { Screen } from '../components/Screen.tsx';
import { TextField } from '../components/TextField.tsx';
import { useSession } from '../session/session.ts';
import { TEXT } from '../text.ts';
import { characterCount, describeAccountError, type AccountField } from './accountErrors.ts';
import styles from './AccountForm.module.css';
import { useFocusTitle } from '../hooks/useFocusTitle.ts';
import { useSubmitGuard } from '../hooks/useSubmitGuard.ts';

const FIELDS: readonly AccountField[] = ['display_name', 'email', 'password'];
type Errors = Partial<Record<AccountField, ReactNode>>;

/** The same rules as the backend (1.2, 1.9, D-65), for quicker feedback. The backend decides. */
function checkFields(displayName: string, email: string, password: string): Errors {
  const found: Errors = {};
  const nameLength = characterCount(displayName.trim());
  if (nameLength < 1 || nameLength > 40) found.display_name = TEXT.accountErrors.displayName;
  if (!email.trim()) found.email = TEXT.accountErrors.emailMissing;
  const passwordLength = characterCount(password);
  if (passwordLength < 8 || passwordLength > 128)
    found.password = TEXT.accountErrors.passwordLength;
  return found;
}

/** Register (taste-profile-and-recommendations 1.1, 1.4–1.9). The route guard moves on after it. */
export function RegisterPage() {
  const session = useSession();
  const titleRef = useFocusTitle<HTMLHeadingElement>();
  const nameRef = useRef<HTMLInputElement>(null);
  const emailRef = useRef<HTMLInputElement>(null);
  const passwordRef = useRef<HTMLInputElement>(null);
  const [displayName, setDisplayName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<Errors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const { pending, run } = useSubmitGuard();

  function focusFirst(found: Errors) {
    const first = FIELDS.find((field) => found[field]);
    const target = { display_name: nameRef, email: emailRef, password: passwordRef };
    if (first) target[first].current?.focus();
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void run(async () => {
      const found = checkFields(displayName, email, password);
      setErrors(found);
      setFormError(null);
      if (Object.keys(found).length > 0) {
        focusFirst(found);
        return;
      }
      try {
        session.signedIn(await register({ displayName, email, password }));
      } catch (error) {
        const shown = describeAccountError(error, FIELDS);
        if (shown.kind === 'form') {
          setFormError(shown.message);
          return;
        }
        const message = shown.signInLink ? (
          <>
            {shown.message} <Link to="/sign-in">{TEXT.accountErrors.signInInstead}</Link>
          </>
        ) : (
          shown.message
        );
        const next = { [shown.field]: message };
        setErrors(next);
        focusFirst(next);
      }
    });
  }

  return (
    <Screen chrome={{ kind: 'top-row', link: { label: TEXT.nav.signIn, to: '/sign-in' } }}>
      <div className={styles.layout}>
        <div>
          <h1 ref={titleRef} tabIndex={-1} className={styles.title}>
            {TEXT.register.title}
          </h1>
          <p className={styles.lead}>{TEXT.register.lead}</p>
        </div>
        <form className={styles.form} onSubmit={onSubmit} noValidate>
          <TextField
            label={TEXT.register.displayName}
            name="display_name"
            autoComplete="name"
            hint={TEXT.register.displayNameHint}
            value={displayName}
            onChange={setDisplayName}
            error={errors.display_name}
            inputRef={nameRef}
          />
          <TextField
            label={TEXT.register.email}
            name="email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={setEmail}
            error={errors.email}
            inputRef={emailRef}
          />
          <TextField
            label={TEXT.register.password}
            name="password"
            type="password"
            autoComplete="new-password"
            hint={TEXT.register.passwordHint}
            value={password}
            onChange={setPassword}
            error={errors.password}
            inputRef={passwordRef}
          />
          <p className={styles.note}>{TEXT.register.stored}</p>
          <FormMessage message={formError} />
          <div className={styles.actions}>
            <SubmitButton label={TEXT.register.submit} loading={pending} />
          </div>
        </form>
      </div>
    </Screen>
  );
}
