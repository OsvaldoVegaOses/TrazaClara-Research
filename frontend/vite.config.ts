import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

const proxy = { '/api': process.env.TRAZACLARA_API || 'http://127.0.0.1:8765' };

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
});
