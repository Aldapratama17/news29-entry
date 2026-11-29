// RED BULLETIN — Sunday 29 November 2026.
// Local artwork source: render.py. Runtime uses only Node standard library.
import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const candidate = 'candidateA.png';
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
mkdirSync(outputDir, { recursive: true });
copyFileSync(join(dirname(fileURLToPath(import.meta.url)), 'assets', candidate),
             join(outputDir, 'entry.png'));
