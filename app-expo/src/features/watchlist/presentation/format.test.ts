import { countLabel, errorMessage, formatPercent, formatPrice } from './format';

test('countLabel and errorMessage give readable text', () => {
  expect(countLabel(1, 'asset')).toBe('1 asset');
  expect(countLabel(0, 'asset')).toBe('0 assets');
  expect(errorMessage('boom')).toBe('Something went wrong');
});

test('prices stay readable from expensive shares to tiny coins', () => {
  expect(formatPrice(700000, 'USD')).toBe('$700,000.00');
  expect(formatPrice(0.5, 'USD')).toBe('$0.50');
  expect(formatPrice(0.000012347, 'USD')).toBe('$0.00001235');
  expect(formatPrice(1.2e-9, 'USD')).toBe('$0.0000000012');
});

test('prices keep their own currency', () => {
  expect(formatPrice(250, 'GBp')).toBe('250.00 GBp');
  expect(formatPrice(250, null)).toBe('250.00');
});

test('daily change shows its direction', () => {
  expect(formatPercent(2.345678)).toBe('+2.35%');
  expect(formatPercent(-1.5)).toBe('-1.50%');
  expect(formatPercent(0)).toBe('0.00%');
  expect(formatPercent(-0.001)).toBe('-<0.01%');
});
