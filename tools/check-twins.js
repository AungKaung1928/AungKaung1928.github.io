// check-twins.js: every page states each English block in Japanese too (EN/JA twins).
// Per page, the number of lang="en" elements (the <html lang="en"> tag excluded) must equal the number of lang="ja"
// elements. Redirect stubs (meta refresh) are skipped. Optional argument: site root (default: this repo).
const fs = require('fs'), path = require('path');
const root = process.argv[2] || path.join(__dirname, '..');
const files = ['index.html', '404.html', ...fs.readdirSync(path.join(root, 'projects')).filter(f => f.endsWith('.html')).map(f => 'projects/' + f)];
let bad = 0, checked = 0;
for (const f of files) {
  const s = fs.readFileSync(path.join(root, f), 'utf8');
  if (/http-equiv="refresh"/i.test(s)) continue;
  checked++;
  const en = (s.match(/lang="en"/g) || []).length - (/<html[^>]*lang="en"/.test(s) ? 1 : 0);
  const ja = (s.match(/lang="ja"/g) || []).length;
  if (en !== ja) { bad++; console.log(`${f}: ${en} English blocks, ${ja} Japanese blocks`); }
}
console.log(bad ? `check-twins: ${bad} pages with unpaired EN/JA blocks` : `check-twins: ok (${checked} pages)`);
process.exit(bad ? 1 : 0);
