import { Link } from 'react-router';
import { TEXT } from '../text.ts';
import styles from './Footer.module.css';

/** On every screen. Links to About, which holds the Movie Data Provider attribution (8.5). */
export function Footer() {
  return (
    <footer className={styles.footer} aria-label={TEXT.nav.footer}>
      <Link to="/about" className={styles.link}>
        {TEXT.nav.about}
      </Link>
    </footer>
  );
}
