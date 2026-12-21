#!/usr/bin/env node
// Run from a project with Playwright and its Chromium browser installed.
// Rasterize locally as inert images. Measure painted pixels including strokes.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const files = process.argv.slice(2);
if (!files.length) {
    console.error('Usage: node measure-module-icons.mjs <module.svg> [...]');
    process.exit(2);
}
const requireFromProject = createRequire(resolve('package.json'));
const { chromium } = requireFromProject('playwright');
const browser = await chromium.launch();
try {
    const page = await browser.newPage();
    for (const file of files) {
        const image = readFileSync(file).toString('base64');
        const [width, height] = await page.evaluate(async data => {
            const img = new Image();
            img.src = 'data:image/svg+xml;base64,' + data;
            await img.decode();
            const canvas = document.createElement('canvas');
            const side = 640;
            canvas.width = canvas.height = side;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(img, 0, 0, side, side);
            const { data: pixels } = ctx.getImageData(0, 0, side, side);
            let left = side, top = side, right = -1, bottom = -1;
            for (let i = 0; i < side * side; i++) {
                if (pixels[4 * i + 3] < 32) continue;
                const x = i % side, y = Math.floor(i / side);
                left = Math.min(left, x);
                right = Math.max(right, x);
                top = Math.min(top, y);
                bottom = Math.max(bottom, y);
            }
            return [Math.max(0, right - left + 1) / 10, Math.max(0, bottom - top + 1) / 10];
        }, image);
        const span = Math.max(width, height);
        // Advisory comparison to typical Core module glyphs, not an API constraint.
        const result = !span ? 'EMPTY' : span < 36 ? 'small' : span > 44 ? 'large' : 'in range';
        console.log(`${file}  ${width} × ${height} / 64  (${result})`);
        if (!span) process.exitCode = 1;
    }
} finally {
    await browser.close();
}
