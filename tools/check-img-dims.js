// check-img-dims.js: every <img> in the site pages has width and height, so the browser reserves its box before
// the image loads and the page does not jump (layout shift). Use the file's pixel size plus CSS height:auto.
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
const files = [...fs.readdirSync(root).filter(f => f.endsWith('.html')),
  ...fs.readdirSync(path.join(root, 'projects')).filter(f => f.endsWith('.html')).map(f => 'projects/' + f)];
let bad = 0, imgs = 0;
for (const f of files) {
  const s = fs.readFileSync(path.join(root, f), 'utf8');
  for (const m of s.matchAll(/<img\b[^>]*>/g)) {
    imgs++;
    if (!/\swidth=/.test(m[0]) || !/\sheight=/.test(m[0])) {
      bad++; console.log(`${f}:${s.slice(0, m.index).split('\n').length}: <img> without width/height: ${m[0].slice(0, 80)}`);
    }
  }
}
console.log(bad ? `check-img-dims: ${bad} of ${imgs} images without width/height` : `check-img-dims: ok (${imgs} images, ${files.length} files)`);
process.exit(bad ? 1 : 0);
