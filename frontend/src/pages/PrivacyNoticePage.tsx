import { useState, type FormEvent } from 'react';
import { acknowledgeNotice } from '../api/index.ts';
import { SubmitButton } from '../components/Button.tsx';
import { FormMessage } from '../components/FormMessage.tsx';
import { Screen } from '../components/Screen.tsx';
import { useSession } from '../session/session.ts';
import { TEXT } from '../text.ts';
import { describeAccountError } from './accountErrors.ts';
import styles from './AccountForm.module.css';
import { useFocusTitle } from '../hooks/useFocusTitle.ts';
import { useSubmitGuard } from '../hooks/useSubmitGuard.ts';

/**
 * The privacy notice before the first Rating (taste-profile-and-recommendations 4.1, 4.3, 4.4).
 * After the acknowledgement the route guard opens /onboarding.
 */
export function PrivacyNoticePage() {
  const session = useSession();
  const titleRef = useFocusTitle<HTMLHeadingElement>();
  const [formError, setFormError] = useState<string | null>(null);
  const { pending, run } = useSubmitGuard();

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void run(async () => {
      setFormError(null);
      try {
        session.signedIn(await acknowledgeNotice());
      } catch (error) {
        if (session.handleAuthError(error)) return; // the Session ended: the guard opens /sign-in
        setFormError(describeAccountError(error, []).message);
      }
    });
  }

  return (
    <Screen chrome={{ kind: 'header' }}>
      <div className={styles.layout}>
        <div>
          <h1 ref={titleRef} tabIndex={-1} className={styles.title}>
            {TEXT.privacyNotice.title}
          </h1>
        </div>
        <form className={styles.form} onSubmit={onSubmit} noValidate>
          <ul className={styles.statements}>
            <li>{TEXT.privacyNotice.ratingsPrivate}</li>
            <li>{TEXT.privacyNotice.posters}</li>
          </ul>
          <FormMessage message={formError} />
          <div className={styles.actions}>
            <SubmitButton label={TEXT.privacyNotice.submit} loading={pending} />
          </div>
        </form>
      </div>
    </Screen>
  );
}
