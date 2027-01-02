import { Screen } from '../components/Screen.tsx';
import { StateCard } from '../components/StateCard.tsx';
import { TEXT } from '../text.ts';

export function NotFoundPage() {
  return (
    <Screen chrome={{ kind: 'header' }}>
      <StateCard
        variant="empty"
        title={TEXT.notFound.title}
        message={TEXT.notFound.message}
        action={{ label: TEXT.notFound.action, to: '/' }}
      />
    </Screen>
  );
}
