import { describe, expect, it } from 'vitest';
import tokensCss from '../src/styles/tokens.css?raw';

/*
 * Recomputes both contrast tables of .kiro/steering/frontend-conventions.md from the colors in
 * src/styles/tokens.css. Colors are read from the file. The expected ratios are typed in from the
 * tables and never computed from the tokens, so a changed token cannot silently change the test.
 *
 * Partly verifies taste-profile-and-recommendations 11.4 (colour thresholds only): the axe checks
 * and the keyboard pass are still open and belong to taste task 11.2.
 */

type Theme = 'dark' | 'light';

function blockBody(selector: RegExp): string {
  const match = selector.exec(tokensCss);
  if (!match) throw new Error(`tokens.css has no block for ${selector}`);
  return match[1];
}

function parseColors(body: string): Record<string, string> {
  const colors: Record<string, string> = {};
  for (const [, name, value] of body.matchAll(/(--color-[a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;/g)) {
    colors[name] = value.toUpperCase();
  }
  return colors;
}

const shared = parseColors(blockBody(/:root\s*\{([^}]*)\}/));
const themes: Record<Theme, Record<string, string>> = {
  dark: { ...shared, ...parseColors(blockBody(/:root\[data-theme=['"]dark['"]\]\s*\{([^}]*)\}/)) },
  light: {
    ...shared,
    ...parseColors(blockBody(/:root\[data-theme=['"]light['"]\]\s*\{([^}]*)\}/)),
  },
};

function channel(value: number): number {
  const s = value / 255;
  return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
}

function luminance(hex: string): number {
  const n = parseInt(hex.slice(1), 16);
  return (
    0.2126 * channel((n >> 16) & 255) + 0.7152 * channel((n >> 8) & 255) + 0.0722 * channel(n & 255)
  );
}

function ratio(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return Math.round(((hi + 0.05) / (lo + 0.05)) * 100) / 100;
}

const NORMAL_TEXT = 4.5;
const NON_TEXT = 3;

interface Row {
  label: string;
  fg: string;
  bg: string;
  expected: number;
  min: number;
  /** The documented result: does the pair reach `min`? */
  passes: boolean;
}

const pass = (label: string, fg: string, bg: string, expected: number, min = NORMAL_TEXT): Row => ({
  label,
  fg,
  bg,
  expected,
  min,
  passes: true,
});
const fail = (label: string, fg: string, bg: string, expected: number, min = NORMAL_TEXT): Row => ({
  label,
  fg,
  bg,
  expected,
  min,
  passes: false,
});

const TABLES: Record<Theme, Row[]> = {
  dark: [
    pass('text on bg', '--color-text', '--color-bg', 15.73),
    pass('text on surface', '--color-text', '--color-surface', 13.66),
    pass('muted on bg', '--color-text-muted', '--color-bg', 7.04),
    pass('muted on surface', '--color-text-muted', '--color-surface', 6.11),
    pass('muted on raised', '--color-text-muted', '--color-surface-raised', 5.05),
    pass('accent on bg', '--color-accent', '--color-bg', 5.79),
    pass('accent on surface', '--color-accent', '--color-surface', 5.02),
    pass('on-CTA on CTA', '--color-on-cta', '--color-cta', 4.96),
    fail('text on CTA (never use)', '--color-text', '--color-cta', 4.34),
    fail('CTA as normal text on bg (large text only)', '--color-cta', '--color-bg', 3.62),
    pass('on-CTA on CTA hover', '--color-on-cta', '--color-cta-hover', 5.84),
    pass('on-CTA on CTA pressed', '--color-on-cta', '--color-cta-pressed', 6.42),
    pass('ink on Like', '--color-ink', '--color-like', 10.29),
    pass('text on Dislike', '--color-text', '--color-dislike', 9.0),
    pass('ink on success', '--color-ink', '--color-success', 8.11),
    pass('success on bg', '--color-success', '--color-bg', 8.11),
    pass('success on surface', '--color-success', '--color-surface', 7.04),
    pass('ink on letter board', '--color-ink', '--color-letterboard', 15.76),
    pass('border on bg', '--color-border', '--color-bg', 3.92, NON_TEXT),
    pass('border on surface', '--color-border', '--color-surface', 3.41, NON_TEXT),
    fail('surface against bg (card edge alone)', '--color-surface', '--color-bg', 1.15, NON_TEXT),
  ],
  light: [
    pass('text on bg', '--color-text', '--color-bg', 16.49),
    pass('text on surface', '--color-text', '--color-surface', 17.96),
    pass('text on raised', '--color-text', '--color-surface-raised', 14.82),
    pass('muted on bg', '--color-text-muted', '--color-bg', 5.66),
    pass('muted on surface', '--color-text-muted', '--color-surface', 6.16),
    pass('muted on raised', '--color-text-muted', '--color-surface-raised', 5.08),
    pass('accent on bg', '--color-accent', '--color-bg', 5.89),
    pass('accent on surface', '--color-accent', '--color-surface', 6.42),
    pass('success text on bg', '--color-success-text', '--color-bg', 4.88),
    pass('success text on surface', '--color-success-text', '--color-surface', 5.31),
    pass('on-CTA on CTA', '--color-on-cta', '--color-cta', 4.96),
    pass('border on bg', '--color-border', '--color-bg', 3.42, NON_TEXT),
    pass('border on surface', '--color-border', '--color-surface', 3.72, NON_TEXT),
    pass('ink on Like', '--color-ink', '--color-like', 10.29),
    pass('ink on success', '--color-ink', '--color-success', 8.11),
    pass('ink on letter board', '--color-ink', '--color-letterboard', 15.76),
    fail('bg as a label on Like (never use)', '--color-bg', '--color-like', 1.6),
    fail('bg as a label on letter board (never use)', '--color-bg', '--color-letterboard', 1.05),
    fail('Blush against bg (Like needs its border)', '--color-like', '--color-bg', 1.6, NON_TEXT),
    fail('surface against bg (card edge alone)', '--color-surface', '--color-bg', 1.09, NON_TEXT),
  ],
};

describe.each(['dark', 'light'] as const)(
  'taste-profile-and-recommendations 11.4: %s contrast table',
  (theme) => {
    it.each(TABLES[theme])('$label', (row) => {
      const fg = themes[theme][row.fg];
      const bg = themes[theme][row.bg];
      expect(fg, `${row.fg} is defined in tokens.css`).toBeDefined();
      expect(bg, `${row.bg} is defined in tokens.css`).toBeDefined();
      const actual = ratio(fg, bg);
      expect(actual).toBe(row.expected);
      expect(actual >= row.min).toBe(row.passes);
    });
  },
);

describe('taste-profile-and-recommendations 11.4: pairs documented as failing', () => {
  it('Seat red as text stays usable for large text and icons only (3:1 to below 4.5:1)', () => {
    const value = ratio(themes.dark['--color-cta'], themes.dark['--color-bg']);
    expect(value).toBeGreaterThanOrEqual(NON_TEXT);
    expect(value).toBeLessThan(NORMAL_TEXT);
  });
});

// Hex values as listed in the color-token and light-theme tables of frontend-conventions.md.
const DARK_TOKENS: Record<string, string> = {
  '--color-bg': '#14171C',
  '--color-surface': '#1F242C',
  '--color-surface-raised': '#2C323C',
  '--color-text': '#EEF0F3',
  '--color-text-muted': '#9AA3AF',
  '--color-cta': '#D7263D',
  '--color-on-cta': '#FFFFFF',
  '--color-accent': '#F2636A',
  '--color-like': '#F3B5AE',
  '--color-dislike': '#3A414D',
  '--color-success': '#4CC38A',
  '--color-letterboard': '#F2F0EA',
  '--color-ink': '#14171C',
  '--color-border': '#6E7684',
  '--color-cta-hover': '#C41F35',
  '--color-cta-pressed': '#B81E33',
  '--color-success-text': '#4CC38A',
  '--color-board': '#0D0F13',
};
const LIGHT_CHANGES: Record<string, string> = {
  '--color-bg': '#F7F5F0',
  '--color-surface': '#FFFFFF',
  '--color-surface-raised': '#ECE9E2',
  '--color-text': '#14171C',
  '--color-text-muted': '#5A626E',
  '--color-accent': '#B81E33',
  '--color-success-text': '#1E7A4F',
  '--color-border': '#7D8592',
  '--color-board': '#14171C',
};

describe('taste-profile-and-recommendations 11.8: both themes define the documented tokens', () => {
  it('dark theme has exactly the documented values', () => {
    expect(themes.dark).toEqual(DARK_TOKENS);
  });

  it('light theme changes only the documented tokens and shares the rest', () => {
    expect(themes.light).toEqual({ ...DARK_TOKENS, ...LIGHT_CHANGES });
  });
});
