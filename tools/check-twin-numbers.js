// check-twin-numbers.js: an English block and the Japanese twin right after it state the same numbers.
// Compared per pair: decimals and integers >= 10 (small counts are words in Japanese, e.g. 三つ); English
// number words ("eleven", "twenty-seven") count as digits. Pairs whose element contains the same tag nested are
// skipped (pairing would be unreliable). Known wording-only differences are listed in ALLOW by page and diff.
// Optional argument: site root (default: this repo).
const fs = require('fs'), path = require('path');
const root = process.argv[2] || path.join(__dirname, '..');
const ALLOW = new Set([
  'projects/cube-pose-cnn.html|EN:|JA:1000',   // "a thousand to one" = 1000対1
  'projects/fleet-monitoring.html|EN:|JA:100', // "the last hundred lines" = 末尾100行
  'projects/index.html|EN:6275|JA:',           // EN repeats "6,275 of 6,275", JA states it once
  'projects/microduck-rl.html|EN:|JA:0.5',     // "half a second" = 0.5秒
  'projects/microduck-rl.html|EN:|JA:100',     // "about a hundred steps" = 約100 step
  'projects/so-arm100.html|EN:|JA:100',        // "1M steps" = 100万step, and one more such pair
  'projects/so-arm100.html|EN:695|JA:69.5',    // 695k = 69.5万
]);
const WORDS = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(' ');
const wordRe = new RegExp('\\b(twenty-seven|thirty|' + [...WORDS].sort((a, b) => b.length - a.length).join('|') + ')\\b', 'gi');
const entities = { '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' ' };
function numbers(html) {
  let t = html.replace(/<[^>]+>/g, ' ').replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
    .replace(/&[a-z]+;|&#39;/g, m => entities[m] ?? m).replace(/−/g, '-');
  t = t.replace(wordRe, w => { const l = w.toLowerCase(); return ' ' + (l === 'twenty-seven' ? 27 : l === 'thirty' ? 30 : WORDS.indexOf(l)) + ' '; });
  const out = [];
  for (const m of t.matchAll(/(?<![0-9A-Za-z_.])\d+(?:[.,]\d+)*/g)) {
    const n = m[0].replace(/,/g, '');
    if (n.includes('.') || parseInt(n, 10) >= 10) out.push(n);
  }
  return out;
}
function minus(a, b) { const r = [...a]; for (const x of b) { const i = r.indexOf(x); if (i >= 0) r.splice(i, 1); } return r.sort(); }
const files = ['index.html', '404.html', ...fs.readdirSync(path.join(root, 'projects')).filter(f => f.endsWith('.html')).map(f => 'projects/' + f)];
const pair = /<(span|p|li|div|h[1-6]|figcaption|td|dd|dt)([^>]*)lang="en"([^>]*)>([\s\S]*?)<\/\1>\s*<\1[^>]*lang="ja"[^>]*>([\s\S]*?)<\/\1>/g;
let bad = 0, pairs = 0;
for (const f of files) {
  const s = fs.readFileSync(path.join(root, f), 'utf8');
  for (const m of s.matchAll(pair)) {
    if (m[4].includes('<' + m[1]) || m[5].includes('<' + m[1])) continue;
    pairs++;
    const en = numbers(m[4]), ja = numbers(m[5]);
    const key = `${f}|EN:${minus(en, ja).join(',')}|JA:${minus(ja, en).join(',')}`;
    if (key.endsWith('|EN:|JA:') || ALLOW.has(key)) continue;
    bad++;
    console.log(`${key}  ${m[4].replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim().slice(0, 90)}`);
  }
}
console.log(bad ? `check-twin-numbers: ${bad} EN/JA pairs state different numbers` : `check-twin-numbers: ok (${pairs} pairs)`);
process.exit(bad ? 1 : 0);
