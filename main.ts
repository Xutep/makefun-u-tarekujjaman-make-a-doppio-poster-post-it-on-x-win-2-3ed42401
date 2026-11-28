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

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

// The gate only accepts an X post address of this shape (RULES.txt):
// https://x.com/<handle>/status/<digits> — or the same on twitter.com,
// with www./mobile. in front, or /i/web/status/<digits>. Anything else is
// refused here, with a clear error, instead of handing the house a file
// it would reject.
const POST_URL_RE =
  /^https:\/\/(www\.|mobile\.)?(x\.com|twitter\.com)\/([^/]+\/status\/\d+|i\/web\/status\/\d+)$/;

function fail(message: string, code = 1): never {
  console.error(`main.ts: ${message}`);
  process.exit(code);
}

const source = join(BOT_DIR, 'POST.json');
const target = join(OUTPUT_DIR, 'POST.json');

let raw: string;
try {
  raw = readFileSync(source, 'utf8');
} catch (err) {
  fail(`cannot read POST.json from ${source}: ${(err as Error).message}`);
}

let parsed: { url?: unknown };
try {
  parsed = JSON.parse(raw) as { url?: unknown };
} catch (err) {
  fail(`POST.json is not valid JSON: ${(err as Error).message}`);
}
const url = parsed.url;

// The gate reads only `url`, so any other key is ignored — but it usually
// means the file was edited for another purpose, so say so instead of
// silently accepting it.
const extraKeys = Object.keys(parsed).filter((k) => k !== 'url');
if (extraKeys.length > 0) {
  console.error(
    `main.ts: warning: POST.json has extra keys (${extraKeys.join(', ')}); only "url" is handed in`,
  );
}

if (typeof url !== 'string' || !POST_URL_RE.test(url)) {
  fail(
    `POST.json url is not a valid X post address (expected https://x.com/<handle>/status/<digits>): ${JSON.stringify(url)}`,
    2,
  );
}

try {
  mkdirSync(OUTPUT_DIR, { recursive: true });
  copyFileSync(source, target);
} catch (err) {
  fail(`could not copy POST.json to ${target}: ${(err as Error).message}`);
}

// Read back what was written: the gate reads this file, so it must be
// byte-for-byte the POST.json we validated.
if (readFileSync(target, 'utf8') !== raw) {
  fail(`copied POST.json at ${target} does not match ${source}`);
}

console.log(`main.ts: handed in ${url}`);
