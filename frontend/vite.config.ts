import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // FastAPI backend (uv run uvicorn app.api.main:app --reload --port 8000)
    proxy: { '/api': 'http://localhost:8000' },
  },
})
