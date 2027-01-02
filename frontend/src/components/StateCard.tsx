import { TEXT } from '../text.ts';
import { Button, type StateAction } from './Button.tsx';
import { ErrorIcon } from './ErrorIcon.tsx';
import styles from './StateCard.module.css';

type NextStep =
  { onRetry?: () => void; action?: never } | { onRetry?: never; action?: StateAction };

type StateCardProps = {
  variant: 'loading' | 'empty' | 'error';
  title: string;
  message?: string;
} & NextStep;

/**
 * One card for loading, empty and error states, each with at most one next step
 * (taste-profile-and-recommendations 5.8, 8.8). Retry is an action with the label "Try again".
 */
export function StateCard({ variant, title, message, onRetry, action }: StateCardProps) {
  const nextStep: StateAction | undefined = onRetry
    ? { label: TEXT.tryAgain, onClick: onRetry }
    : action;
  const isError = variant === 'error';
  return (
    <section
      className={`${styles.card} ${isError ? styles.error : ''}`}
      role={isError ? 'alert' : 'status'}
      aria-busy={variant === 'loading' ? true : undefined}
    >
      <div className={styles.heading}>
        {variant === 'loading' && <span className={styles.spinner} aria-hidden="true" />}
        {isError && <ErrorIcon className={styles.icon} />}
        <h2 className={styles.title}>{title}</h2>
      </div>
      {message && <p className={styles.message}>{message}</p>}
      {nextStep && variant !== 'loading' && <Button action={nextStep} />}
    </section>
  );
}
