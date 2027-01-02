import { useId, useState, type FocusEvent, type KeyboardEvent } from 'react';
import { Link, useNavigate } from 'react-router';
import { signOut } from '../api/index.ts';
import { useSubmitGuard } from '../hooks/useSubmitGuard.ts';
import { useSession } from '../session/session.ts';
import { TEXT } from '../text.ts';
import styles from './AccountMenu.module.css';

// Delete account joins this menu in the task that implements it, so that no item does nothing.
const ITEMS = [
  { label: TEXT.nav.ratingHistory, to: '/history' },
  { label: TEXT.nav.about, to: '/about' },
] as const;

export function AccountMenu() {
  const session = useSession();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [signOutError, setSignOutError] = useState<string | null>(null);
  const { pending, run } = useSubmitGuard();
  const listId = useId();
  const signedIn = session.state.status === 'registered';

  function handleBlur(event: FocusEvent<HTMLDivElement>) {
    if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
  }
  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === 'Escape') setOpen(false);
  }

  /** Sign out (taste-profile-and-recommendations 2.2). A 401 means the Session had ended already. */
  function handleSignOut() {
    void run(async () => {
      setSignOutError(null);
      try {
        await signOut();
      } catch (error) {
        if (!session.handleAuthError(error)) {
          setSignOutError(TEXT.accountErrors.signOutFailed);
          return;
        }
      }
      setOpen(false);
      session.signedOut(); // first, so that /sign-in does not see a signed-in user
      navigate('/sign-in');
    });
  }

  return (
    <div className={styles.menu} onBlur={handleBlur} onKeyDown={handleKeyDown}>
      <button
        type="button"
        className={styles.trigger}
        aria-expanded={open}
        aria-controls={listId}
        onClick={() => setOpen((value) => !value)}
      >
        {TEXT.nav.account}
      </button>
      <ul id={listId} className={styles.list} hidden={!open} aria-label={TEXT.nav.accountMenu}>
        {ITEMS.map((item) => (
          <li key={item.to}>
            <Link to={item.to} className={styles.item} onClick={() => setOpen(false)}>
              {item.label}
            </Link>
          </li>
        ))}
        {signedIn && (
          <li>
            <button
              type="button"
              className={styles.item}
              aria-disabled={pending || undefined}
              onClick={handleSignOut}
            >
              {TEXT.nav.signOut}
            </button>
            <p role="alert" className={signOutError ? styles.error : undefined}>
              {signOutError}
            </p>
          </li>
        )}
      </ul>
    </div>
  );
}
