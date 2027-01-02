import { useEffect, useRef } from 'react';
import { useLocation } from 'react-router';

/**
 * Moves focus to the screen title after an in-app navigation, so that a screen reader announces
 * the new screen. On the first page load (location key "default") the focus is left alone.
 */
export function useFocusTitle<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const location = useLocation();
  useEffect(() => {
    if (location.key !== 'default') ref.current?.focus();
  }, [location.key]);
  return ref;
}
