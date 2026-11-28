import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

// O .env fica na raiz do repo, compartilhado com o backend e o compose
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '..', '')
  return {
    plugins: [react()],
    envDir: '..',
    server: {
      host: env.FRONTEND_HOST,
      port: Number(env.FRONTEND_PORT) || 5173,
      strictPort: true, // porta diferente quebraria o CORS do backend
    },
  }
})
