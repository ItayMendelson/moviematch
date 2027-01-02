import { useCallback, useRef, useState } from 'react';

/**
 * Runs one submission at a time. The ref, not the state, blocks a second click that arrives before
 * React renders the loading state, so a double click sends one request.
 */
export function useSubmitGuard() {
  const running = useRef(false);
  const [pending, setPending] = useState(false);
  const run = useCallback(async (task: () => Promise<void>) => {
    if (running.current) return;
    running.current = true;
    setPending(true);
    try {
      await task();
    } finally {
      running.current = false;
      setPending(false);
    }
  }, []);
  return { pending, run };
}
