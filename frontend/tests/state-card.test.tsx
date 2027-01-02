import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { describe, expect, it, vi } from 'vitest';
import { StateCard } from '../src/components/StateCard.tsx';

function renderCard(ui: React.ReactElement) {
  return render(<MemoryRouter>{ui}</MemoryRouter>);
}

describe('State card (frontend-conventions.md)', () => {
  it('loading: announces itself as a status and has no next step', () => {
    renderCard(<StateCard variant="loading" title="Loading recommendations" />);
    expect(screen.getByRole('status')).toHaveProperty('textContent', 'Loading recommendations');
    expect(screen.queryByRole('button')).toBeNull();
    expect(screen.queryByRole('link')).toBeNull();
  });

  it('error: is an alert with the message, and Try again calls onRetry once', () => {
    const onRetry = vi.fn();
    renderCard(
      <StateCard
        variant="error"
        title="Movie details did not load"
        message="Try again in a minute."
        onRetry={onRetry}
      />,
    );
    const alert = screen.getByRole('alert');
    expect(alert.textContent).toContain('Movie details did not load');
    expect(alert.textContent).toContain('Try again in a minute.');
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it('error without onRetry offers no button, so no retry appears where it cannot work', () => {
    renderCard(<StateCard variant="error" title="No access" />);
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('empty: shows one next step as a button', () => {
    const onClick = vi.fn();
    renderCard(
      <StateCard
        variant="empty"
        title="Nothing rated yet"
        action={{ label: 'Start rating', onClick }}
      />,
    );
    fireEvent.click(screen.getByRole('button', { name: 'Start rating' }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it('empty: shows one next step as a link', () => {
    renderCard(
      <StateCard
        variant="empty"
        title="Nothing rated yet"
        action={{ label: 'Start rating', to: '/onboarding' }}
      />,
    );
    expect(screen.getByRole('link', { name: 'Start rating' }).getAttribute('href')).toBe(
      '/onboarding',
    );
    expect(screen.getAllByRole('link')).toHaveLength(1);
  });
});
