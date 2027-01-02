import { Link } from 'react-router';
import { TEXT } from '../text.ts';
import styles from './Button.module.css';

export type StateAction = { label: string; onClick: () => void } | { label: string; to: string };

interface ButtonProps {
  action: StateAction;
  variant?: 'primary' | 'secondary';
}

/**
 * The submit button of a form, always the screen's one CTA. While `loading` it keeps its label,
 * shows a spinner with an accessible name and is `aria-disabled`, so it stays focusable and repeat
 * clicks do nothing (frontend-conventions.md, Interaction states). The form also guards against a
 * second request itself.
 */
export function SubmitButton({ label, loading }: { label: string; loading: boolean }) {
  return (
    <button
      type="submit"
      className={`${styles.button} ${styles.primary} ${loading ? styles.loading : ''}`}
      aria-disabled={loading || undefined}
      onClick={(event) => {
        if (loading) event.preventDefault();
      }}
    >
      {label}
      {loading && <span className={styles.spinner} role="img" aria-label={TEXT.loading} />}
    </button>
  );
}

/** A button or a link with the same look. Primary is the screen's one CTA (frontend-conventions.md). */
export function Button({ action, variant = 'primary' }: ButtonProps) {
  const className = `${styles.button} ${variant === 'primary' ? styles.primary : styles.secondary}`;
  if ('to' in action) {
    return (
      <Link to={action.to} className={className}>
        {action.label}
      </Link>
    );
  }
  return (
    <button type="button" className={className} onClick={action.onClick}>
      {action.label}
    </button>
  );
}
