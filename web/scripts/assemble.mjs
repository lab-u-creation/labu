import { copyFile, cp, mkdir, rm } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const webRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const repoRoot = path.resolve(webRoot, '..');
const dist = path.join(webRoot, 'dist');
const output = path.join(repoRoot, 'public');
const source = path.join(repoRoot, 'chatgpt.site/public_html');

await rm(output, { recursive: true, force: true });
await mkdir(output, { recursive: true });
await cp(dist, output, { recursive: true });
await cp(path.join(source, 'assets'), path.join(output, 'assets'), { recursive: true });

for (const name of ['robots.txt', 'sitemap.xml', 'release-settings.json']) {
  await copyFile(path.join(source, name), path.join(output, name));
}

await copyFile(path.join(webRoot, 'overrides/assets/app.js'), path.join(output, 'assets/app.js'));
await mkdir(path.join(output, 'api'), { recursive: true });
await copyFile(path.join(repoRoot, 'php/public/index.php'), path.join(output, 'api/index.php'));
await copyFile(path.join(webRoot, 'static/.htaccess'), path.join(output, '.htaccess'));
