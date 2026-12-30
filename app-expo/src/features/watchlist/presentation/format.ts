export function countLabel(count: number, noun: string): string {
  return `${count} ${noun}${count === 1 ? '' : 's'}`;
}

export function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'Something went wrong';
}

const CURRENCY_SYMBOLS: Record<string, string> = { USD: '$', EUR: '€', GBP: '£', JPY: '¥' };

/** 700000 -> "700,000.00". Below 1, keeps 4 significant digits: 0.000012347 -> "0.00001235". */
function formatAmount(value: number): string {
  if (value >= 1) {
    const [whole, cents] = value.toFixed(2).split('.');
    return `${whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}.${cents}`;
  }
  const leadingZeros = Math.max(0, -Math.floor(Math.log10(value)) - 1);
  const fixed = value.toFixed(Math.min(leadingZeros + 4, 100));
  // Drop extra zeros but keep at least two decimals.
  return fixed.replace(/(\.\d\d\d*?)0+$/, '$1');
}

export function formatPrice(price: number, currency: string | null): string {
  const amount = formatAmount(price);
  if (!currency) return amount;
  // Case matters: Yahoo uses "GBp" for pence and "GBP" for pounds.
  const symbol = CURRENCY_SYMBOLS[currency];
  return symbol ? `${symbol}${amount}` : `${amount} ${currency}`;
}

export function formatPercent(change: number): string {
  if (change === 0) return '0.00%';
  const sign = change > 0 ? '+' : '-';
  const size = Math.abs(change);
  // A tiny move must not look like no move.
  return size < 0.005 ? `${sign}<0.01%` : `${sign}${size.toFixed(2)}%`;
}
