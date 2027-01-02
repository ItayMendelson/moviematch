import type { ReactNode } from 'react';
import { TEXT } from '../text.ts';
import { Footer } from './Footer.tsx';
import { TopBar, type Chrome } from './TopBar.tsx';
import styles from './Screen.module.css';

/** The frame of every screen: top bar, content and the shared footer. */
export function Screen({ chrome, children }: { chrome: Chrome; children: ReactNode }) {
  return (
    <div className={styles.page}>
      <a href="#main" className={styles.skip}>
        {TEXT.skipToContent}
      </a>
      <div className={styles.frame}>
        <TopBar chrome={chrome} />
        <main id="main" className={styles.main}>
          {children}
        </main>
        <Footer />
      </div>
    </div>
  );
}
