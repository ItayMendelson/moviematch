import { Link } from 'react-router';
import { TEXT } from '../text.ts';
import styles from './Wordmark.module.css';

export function Wordmark() {
  return (
    <Link to="/" className={styles.wordmark}>
      {TEXT.appName}
    </Link>
  );
}
