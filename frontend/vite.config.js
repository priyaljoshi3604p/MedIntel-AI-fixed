import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Dev-server proxy so the frontend can call the backend with relative
// "/api/..." paths without hitting CORS or hardcoding a host/port.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
