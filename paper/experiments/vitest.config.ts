// Experiments that call the site's own modules run under vitest, from the repository root:
//   npx vitest run --config paper/experiments/vitest.config.ts
import { defineConfig } from 'vitest/config';
export default defineConfig({ test: { include: ['paper/experiments/*.exp.ts'], environment: 'happy-dom', testTimeout: 600_000 } });
