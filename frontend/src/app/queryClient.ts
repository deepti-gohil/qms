import { QueryClient } from "@tanstack/react-query";

export const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: 1,              // 👈 change this (0 / 1 / 2)
        retryDelay: 1000,      // 👈 ms between retries
        refetchOnWindowFocus: false,
        refetchOnReconnect: false,
      },
      mutations: {
        retry: 0,              // 👈 IMPORTANT for QMS
      },
    },
  });
