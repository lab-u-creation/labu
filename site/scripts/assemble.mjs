import { copyFile, cp, mkdir, readdir, rm } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const siteRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const repoRoot = path.resolve(siteRoot, '..');
const dist = path.join(siteRoot, 'dist');
const output = path.join(repoRoot, 'public');

await mkdir(output, { recursive: true });
for (const name of await readdir(output)) {
  await rm(path.join(output, name), { recursive: true, force: true });
}
for (const name of await readdir(dist)) {
  await cp(path.join(dist, name), path.join(output, name), { recursive: true });
}
await copyFile(path.join(siteRoot, 'overrides/assets/app.js'), path.join(output, 'assets/app.js'));
await mkdir(path.join(output, 'api'), { recursive: true });
await copyFile(path.join(siteRoot, 'php/public/index.php'), path.join(output, 'api/index.php'));
await copyFile(path.join(siteRoot, 'static/.htaccess'), path.join(output, '.htaccess'));
const passwordFile = path.join(siteRoot, 'static/.htpasswd');
try {
  await copyFile(passwordFile, path.join(output, '.htpasswd'));
} catch (error) {
  if (error.code !== 'ENOENT') throw error;
}
