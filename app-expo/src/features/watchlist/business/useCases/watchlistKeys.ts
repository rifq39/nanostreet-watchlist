export const watchlistKeys = {
  list: ['watchlists'] as const,
  detail: (id: number) => ['watchlists', id] as const,
  sortedDetail: (id: number, sort: string) => ['watchlists', id, sort] as const,
  items: (id: number) => ['watchlists', id, 'items'] as const,
  create: ['watchlists', 'create'] as const,
  delete: ['watchlists', 'delete'] as const,
  search: (query: string) => ['search', query] as const,
  addItem: ['watchlists', 'addItem'] as const,
  removeItem: ['watchlists', 'removeItem'] as const,
  reorderItems: ['watchlists', 'reorderItems'] as const,
};
