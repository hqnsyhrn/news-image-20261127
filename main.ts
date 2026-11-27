// WORLD NEWS — 27 NOVEMBER 2026. One square editorial image (1024x1024 PNG, at most
// 1 MiB) written to /output/entry.png, fully deterministic: the drawing is a static
// SVG committed beside this file (orthographic Natural Earth coastlines, four news
// markers, editorial typography), rasterized with the bundled @resvg/resvg-js using
// only fonts shipped in this repository. No network, no randomness: two runs write
// the same bytes.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';

const req = createRequire(import.meta.url);
const { Resvg } = req('./vendor/resvg/index.js');

const svg = readFileSync(new URL('./image/news-cover.svg', import.meta.url), 'utf8');
const png = new Resvg(svg, {
  fitTo: { mode: 'width', value: 1024 },
  font: {
    loadSystemFonts: false,
    fontFiles: [
      new URL('./image/fonts/DejaVuSans-Bold.ttf', import.meta.url).pathname,
      new URL('./image/fonts/DejaVuSans.ttf', import.meta.url).pathname,
    ],
    defaultFontFamily: 'DejaVu Sans',
  },
}).render().asPng();
writeFileSync(join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png'), png);
