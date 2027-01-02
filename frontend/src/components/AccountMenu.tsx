import { useId, useState, type FocusEvent, type KeyboardEvent } from 'react';
import { Link } from 'react-router';
import { TEXT } from '../text.ts';
import styles from './AccountMenu.module.css';

// Sign out and Delete account join this menu in the tasks that implement them,
// so that no item does nothing.
const ITEMS = [
  { label: TEXT.nav.ratingHistory, to: '/history' },
  { label: TEXT.nav.about, to: '/about' },
] as const;

export function AccountMenu() {
  const [open, setOpen] = useState(false);
  const listId = useId();

  function handleBlur(event: FocusEvent<HTMLDivElement>) {
    if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
  }
  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === 'Escape') setOpen(false);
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
      </ul>
    </div>
  );
}
