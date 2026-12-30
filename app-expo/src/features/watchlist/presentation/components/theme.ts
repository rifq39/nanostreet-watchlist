import type { AssetType, DailyChangeBasis, Trend } from '../../business/models';

export const ACCENT = '#0d9488';

export const ASSET_STYLES: Record<AssetType, { box: string; text: string; label: string }> = {
  stock: { box: 'bg-sky-100', text: 'text-sky-800', label: 'Stock' },
  crypto: { box: 'bg-amber-100', text: 'text-amber-800', label: 'Crypto' },
};

export const TREND_STYLES: Record<Trend, { box: string; text: string; icon: string }> = {
  up: { box: 'bg-emerald-100', text: 'text-emerald-800', icon: '#065f46' },
  down: { box: 'bg-rose-100', text: 'text-rose-800', icon: '#9f1239' },
  flat: { box: 'bg-slate-100', text: 'text-slate-700', icon: '#334155' },
};

export const BASIS_LABELS: Record<DailyChangeBasis, string> = {
  previous_close: 'Change vs previous close',
  rolling_24h: 'Change over 24 hours',
};
