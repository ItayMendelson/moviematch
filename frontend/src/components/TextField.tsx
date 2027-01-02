import { useId, type ReactNode, type Ref } from 'react';
import { ErrorIcon } from './ErrorIcon.tsx';
import styles from './TextField.module.css';

interface TextFieldProps {
  label: string;
  name: string;
  value: string;
  onChange: (value: string) => void;
  type?: 'text' | 'email' | 'password';
  autoComplete: string;
  hint?: string;
  error?: ReactNode;
  inputRef?: Ref<HTMLInputElement>;
}

/**
 * A labelled input with an optional hint and error. The error is linked with aria-describedby and
 * marked with aria-invalid, so a screen reader reads it with the label; color is never the only
 * signal, because the icon and the message appear too (frontend-conventions.md).
 */
export function TextField({
  label,
  name,
  value,
  onChange,
  type = 'text',
  autoComplete,
  hint,
  error,
  inputRef,
}: TextFieldProps) {
  const id = useId();
  const hintId = `${id}-hint`;
  const errorId = `${id}-error`;
  // While there is an error it replaces the hint, so that the same rule is not said twice.
  const showHint = Boolean(hint) && !error;
  const describedBy = error ? errorId : showHint ? hintId : '';
  return (
    <div className={styles.field}>
      <label htmlFor={id} className={styles.label}>
        {label}
      </label>
      <input
        id={id}
        ref={inputRef}
        name={name}
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        autoComplete={autoComplete}
        spellCheck={type === 'text' ? undefined : false}
        autoCapitalize={type === 'text' ? undefined : 'none'}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy || undefined}
        className={`${styles.input} ${error ? styles.invalid : ''}`}
      />
      {error && (
        <p id={errorId} className={styles.error}>
          <ErrorIcon className={styles.icon} size={18} />
          <span>{error}</span>
        </p>
      )}
      {showHint && (
        <p id={hintId} className={styles.hint}>
          {hint}
        </p>
      )}
    </div>
  );
}
