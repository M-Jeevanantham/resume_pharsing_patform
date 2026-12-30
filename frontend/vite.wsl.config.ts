import { mergeConfig } from 'vite'
import base from './vite.config.ts'

export default mergeConfig(base, {
  cacheDir: 'node_modules/.vite-wsl',
  server: {
    port: 5176,
    proxy: { '/api/': 'http://127.0.0.1:8016' },
  },
})
