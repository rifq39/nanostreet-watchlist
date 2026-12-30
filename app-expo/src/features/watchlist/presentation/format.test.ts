import { countLabel, errorMessage } from './format';

test('countLabel and errorMessage give readable text', () => {
  expect(countLabel(1, 'asset')).toBe('1 asset');
  expect(countLabel(0, 'asset')).toBe('0 assets');
  expect(errorMessage('boom')).toBe('Something went wrong');
});
