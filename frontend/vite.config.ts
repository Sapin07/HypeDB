import { defineConfig, loadEnv } from 'vite'

// O .env fica na raiz do repo, compartilhado com o backend e o compose
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '..', '')
  return {
    envDir: '..',
    server: {
      host: env.FRONTEND_HOST,
      port: Number(env.FRONTEND_PORT) || 5173,
      strictPort: true, // porta diferente quebraria o CORS do backend
    },
  }
})
