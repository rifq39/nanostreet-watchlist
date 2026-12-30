export const watchlistKeys = {
  list: ['watchlists'] as const,
  detail: (id: number) => ['watchlists', id] as const,
  create: ['watchlists', 'create'] as const,
  delete: ['watchlists', 'delete'] as const,
};
