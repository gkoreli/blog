import { copyFileSync, readFileSync, readdirSync } from 'node:fs';
import { copyPublicAssets, writeRoot as writeStaticRoot } from '@nisli/ssg';
import { join } from 'node:path';
import { POSTS_DIR, DIST, PUBLIC_DIR } from './paths.js';

export function discoverPosts(): string[] {
  return readdirSync(POSTS_DIR)
    .filter(f => f.endsWith('.md') || f.endsWith('.ts'))
    .sort()
    .map(f => join(POSTS_DIR, f));
}

export function writeRoot(filename: string, content: string): void {
  writeStaticRoot(DIST, filename, content);
}

export function copyAssets(): void {
  copyPublicAssets({ publicDir: PUBLIC_DIR, outDir: DIST });

  // Keep the article's browser demo on the same engine as its installed JS bindings.
  const wasm = new URL(import.meta.resolve('@gkoreli/ghostty-vt-js/wasm'));
  copyFileSync(wasm, join(DIST, 'ghostty-vt.wasm'));
  const notices = ['LICENSE', 'THIRD_PARTY_NOTICES.md'].map(file => readFileSync(new URL('../' + file, wasm), 'utf8'));
  writeRoot('ghostty-vt-licenses.txt', notices.join('\n'));
}
