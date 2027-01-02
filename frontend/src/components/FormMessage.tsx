import type { ReactNode } from 'react';
import { ErrorIcon } from './ErrorIcon.tsx';
import styles from './FormMessage.module.css';

/**
 * One form-level error. The alert region is always in the page and empty until needed, so that
 * screen readers announce the message reliably when it appears.
 */
export function FormMessage({ message }: { message: ReactNode | null }) {
  return (
    <div role="alert" className={message ? styles.message : styles.empty}>
      {message && (
        <>
          <ErrorIcon className={styles.icon} size={20} />
          <p>{message}</p>
        </>
      )}
    </div>
  );
}
