import { Link } from 'react-router';
import { AccountMenu } from './AccountMenu.tsx';
import { ThemeSwitch } from './ThemeSwitch.tsx';
import { Wordmark } from './Wordmark.tsx';
import styles from './TopBar.module.css';

/**
 * The header has the account menu. Sign in, Register and Join have a top row instead: the wordmark,
 * one link to the neighbouring screen and the theme switch, so that Guests and new visitors can also
 * change the theme (11.8, D-82).
 */
export type Chrome = { kind: 'header' } | { kind: 'top-row'; link: { label: string; to: string } };

export function TopBar({ chrome }: { chrome: Chrome }) {
  return (
    <header className={styles.bar}>
      <Wordmark />
      <div className={styles.actions}>
        {chrome.kind === 'top-row' ? (
          <Link to={chrome.link.to} className={styles.link}>
            {chrome.link.label}
          </Link>
        ) : (
          <AccountMenu />
        )}
        <ThemeSwitch />
      </div>
    </header>
  );
}
