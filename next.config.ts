import type { NextConfig } from 'next';
import { initOpenNextCloudflareForDev } from '@opennextjs/cloudflare';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

// Content hash of the plain stylesheets, appended to their URLs so browsers fetch a new copy after every change.
const cssVersion = createHash('sha1').update(readFileSync('styles.css')).update(readFileSync('site.css')).update(readFileSync('home.css')).digest('hex').slice(0, 10);

const nextConfig: NextConfig = {
  trailingSlash: true,
  env: { CSS_VERSION: cssVersion },
  images: { unoptimized: true },
  // next dev doesn't map a folder URL to its index.html; static hosts already do
  async rewrites() {
    return [{ source: '/admin/', destination: '/admin/index.html' }];
  },
  async redirects() {
    return [
      { source: '/', destination: '/th/', permanent: false },
      // the For buyers page was removed; old links land on the directory
      { source: '/:locale(th|en)/for-buyers/', destination: '/:locale/tools/', permanent: true },
      // categories renamed or merged for 2027 (old-categories.json); an empty target goes to the category list
      ...Object.entries(JSON.parse(readFileSync('old-categories.json', 'utf8')) as Record<string, string>).map(([from, to]) => (
        { source: `/:locale(th|en)/categories/${from}/`, destination: `/:locale/categories/${to ? `${to}/` : ''}`, permanent: true })),
    ];
  },
};

export default nextConfig;

// Gives `next dev` the same Cloudflare bindings (the local D1 database) as production.
initOpenNextCloudflareForDev();
