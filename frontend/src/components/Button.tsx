import { Link } from 'react-router';
import styles from './Button.module.css';

export type StateAction = { label: string; onClick: () => void } | { label: string; to: string };

interface ButtonProps {
  action: StateAction;
  variant?: 'primary' | 'secondary';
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
