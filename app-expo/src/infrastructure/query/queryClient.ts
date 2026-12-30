import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Show the error right away. The user can press "Try again".
      retry: false,
      // Always send the request, so being offline is an error and not an endless spinner.
      networkMode: 'always',
    },
    mutations: { networkMode: 'always' },
  },
});
