import { Screen } from '../components/Screen.tsx';
import { TEXT } from '../text.ts';
import styles from './AboutPage.module.css';

/** Movie Data Provider attribution (taste-profile-and-recommendations 8.5, movie-data-api.md rule 8). */
export function AboutPage() {
  return (
    <Screen chrome={{ kind: 'header' }}>
      <div className={styles.layout}>
        <div>
          <h1 className={styles.title}>{TEXT.about.title}</h1>
          <p className={styles.intro}>{TEXT.about.intro}</p>
        </div>
        <section className={styles.provider} aria-labelledby="provider-heading">
          <h2 id="provider-heading" className={styles.heading}>
            {TEXT.about.providerHeading}
          </h2>
          <p>{TEXT.about.providerLead}</p>
          <div className={styles.logoPanel}>
            <img
              src="/tmdb-logo.svg"
              alt={TEXT.about.tmdbLogoAlt}
              className={styles.logo}
              width="273"
              height="36"
            />
          </div>
          <p>{TEXT.about.tmdbNotice}</p>
          <p className={styles.posters}>{TEXT.about.posters}</p>
        </section>
      </div>
    </Screen>
  );
}
