import { useRef, useState, type FormEvent } from 'react';
import { signIn } from '../api/index.ts';
import { SubmitButton } from '../components/Button.tsx';
import { FormMessage } from '../components/FormMessage.tsx';
import { Screen } from '../components/Screen.tsx';
import { TextField } from '../components/TextField.tsx';
import { useSession } from '../session/session.ts';
import { TEXT } from '../text.ts';
import { describeAccountError, type AccountField } from './accountErrors.ts';
import styles from './AccountForm.module.css';
import { useFocusTitle } from '../hooks/useFocusTitle.ts';
import { useSubmitGuard } from '../hooks/useSubmitGuard.ts';

const FIELDS: readonly AccountField[] = ['email', 'password'];
type Errors = Partial<Record<'email' | 'password', string>>;

/** Sign in (taste-profile-and-recommendations 2.1, 2.3, 2.5). The route guard moves on after it. */
export function SignInPage() {
  const session = useSession();
  const titleRef = useFocusTitle<HTMLHeadingElement>();
  const emailRef = useRef<HTMLInputElement>(null);
  const passwordRef = useRef<HTMLInputElement>(null);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<Errors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const { pending, run } = useSubmitGuard();

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void run(async () => {
      const found: Errors = {};
      if (!email.trim()) found.email = TEXT.accountErrors.emailMissing;
      if (!password) found.password = TEXT.accountErrors.passwordMissing;
      setErrors(found);
      setFormError(null);
      if (found.email || found.password) {
        (found.email ? emailRef : passwordRef).current?.focus();
        return;
      }
      try {
        session.signedIn(await signIn({ email, password }));
      } catch (error) {
        const shown = describeAccountError(error, FIELDS);
        if (shown.kind === 'field') {
          setErrors({ [shown.field]: shown.message });
          (shown.field === 'email' ? emailRef : passwordRef).current?.focus();
          return;
        }
        setFormError(shown.message);
        if (shown.clearPassword) {
          setPassword('');
          passwordRef.current?.focus();
        }
      }
    });
  }

  return (
    <Screen chrome={{ kind: 'top-row', link: { label: TEXT.nav.register, to: '/register' } }}>
      <div className={styles.layout}>
        <div>
          <h1 ref={titleRef} tabIndex={-1} className={styles.title}>
            {TEXT.signIn.title}
          </h1>
          <p className={styles.lead}>{TEXT.signIn.lead}</p>
        </div>
        <form className={styles.form} onSubmit={onSubmit} noValidate>
          <TextField
            label={TEXT.signIn.email}
            name="email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={setEmail}
            error={errors.email}
            inputRef={emailRef}
          />
          <TextField
            label={TEXT.signIn.password}
            name="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={setPassword}
            error={errors.password}
            inputRef={passwordRef}
          />
          <FormMessage message={formError} />
          <div className={styles.actions}>
            <SubmitButton label={TEXT.signIn.submit} loading={pending} />
          </div>
        </form>
      </div>
    </Screen>
  );
}
