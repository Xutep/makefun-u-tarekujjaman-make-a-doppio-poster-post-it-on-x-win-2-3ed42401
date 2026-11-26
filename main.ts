// Entry for the make.fun Doppio poster bounty (program/v1, Node 22,
// standard library only).
//
// The entry is the X post itself: POST.json at the repository root names the
// post's address (https://x.com/<handle>/status/<id>). This program copies
// POST.json to /output/POST.json, where the house's gate reads it and the
// house writes its own reading of the post's counts. That is all it has to
// do: nothing this program writes about the post is scored.
//
// The poster image (poster.png) is the picture the post carries; it was
// generated in the build session by generate_poster.py in this repository.
//
// Run it the way the grader does:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(`POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}
