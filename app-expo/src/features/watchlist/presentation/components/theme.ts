import type { AssetType } from '../../business/models';

export const ACCENT = '#0d9488';

export const ASSET_STYLES: Record<AssetType, { box: string; text: string; label: string }> = {
  stock: { box: 'bg-sky-100', text: 'text-sky-800', label: 'Stock' },
  crypto: { box: 'bg-amber-100', text: 'text-amber-800', label: 'Crypto' },
};
