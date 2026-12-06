import { fileURLToPath } from 'node:url';

import aurelia from '@aurelia/vite-plugin';
import { defineConfig } from 'vite';

const path = (relative: string) => fileURLToPath(new URL(relative, import.meta.url));

// Two bundles are built straight into the Django app's static folder:
//   milton.js / milton.css              the public site
//   milton-admin.js / milton-admin.css  the Django admin and CMS editing UI
// File names are stable so templates can use {% static %}; cache busting is
// left to the project's staticfiles storage.
export default defineConfig({
  // Relative, so shared chunks resolve whatever the project's STATIC_URL is.
  base: './',
  plugins: [
    aurelia({
      // Components are registered explicitly as web components (see
      // src/shared/define.ts), so file-name conventions stay off.
      enableConventions: false,
    }),
  ],
  build: {
    outDir: path('../milton/static/milton'),
    emptyOutDir: true,
    rollupOptions: {
      input: {
        milton: path('./src/site/index.ts'),
        'milton-admin': path('./src/admin/index.ts'),
      },
      output: {
        entryFileNames: '[name].js',
        chunkFileNames: 'chunks/[name]-[hash].js',
        assetFileNames: '[name][extname]',
      },
    },
  },
});
