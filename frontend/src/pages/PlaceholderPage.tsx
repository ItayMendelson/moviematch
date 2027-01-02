import { Screen } from '../components/Screen.tsx';
import type { Chrome } from '../components/TopBar.tsx';
import { TEXT } from '../text.ts';
import styles from './Page.module.css';
import { useFocusTitle } from '../hooks/useFocusTitle.ts';

/** A screen that a later task builds. It has no form, no data and no logic. */
export function PlaceholderPage({ title, chrome }: { title: string; chrome: Chrome }) {
  const titleRef = useFocusTitle<HTMLHeadingElement>();
  return (
    <Screen chrome={chrome}>
      <h1 ref={titleRef} tabIndex={-1} className={styles.title}>
        {title}
      </h1>
      <p className={styles.lead}>{TEXT.screenNotReady}</p>
    </Screen>
  );
}
