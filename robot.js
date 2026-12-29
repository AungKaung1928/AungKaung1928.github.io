// Learning to cross. Illustrative motion only.
(() => {
  const cv = document.getElementById('art'),
    c = cv.getContext('2d'),
    play = document.getElementById('play');
  if (!c) return;
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let t = motion.matches ? 3.99 : 0,
    run = !motion.matches,
    visible = true,
    last = 0,
    frame = 0;
  // The camera follows a four-stone cycle. Feet stay in terrain coordinates.
  const ink = '#102839', shade = '#365568', white = '#eefaff',
    blue = '#bddaea', mint = '#62efb9', dark = '#09292a';
  const heights = [326, 320, 306, 292];
  const stoneX = i => 165 + 114 * i;
  const stoneY = i => heights[(i + 4) % 4];
  const mix = (a, b, u) => a + (b - a) * u;
  function ease(x) {
    x = Math.min(1, Math.max(0, x));
    return x * x * (3 - 2 * x);
  }
  function stroke(x, y, u, v, color, width) {
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(u, v);
    c.lineWidth = width;
    c.strokeStyle = color;
    c.stroke();
  }
  function oval(x, y, rx, ry, color, width = 0) {
    c.beginPath();
    c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    if (width) {
      c.lineWidth = width;
      c.strokeStyle = color;
      c.stroke();
    } else {
      c.fillStyle = color;
      c.fill();
    }
  }
  function shape(d, fill, edge, width = 2) {
    const path = new Path2D(d);
    c.fillStyle = fill;
    c.fill(path);
    if (edge) {
      c.lineWidth = width;
      c.strokeStyle = edge;
      c.stroke(path);
    }
  }
  function stone(i, offset) {
    const x = stoneX(i) - offset, y = stoneY(i);
    // Samples settle into a surface as the dog approaches.
    // The next loop's first target stays a point cloud until the dog stops.
    const solid = i === 7 ? 0 : i === 3 ? ease((t - 0.05) / 0.85) : ease((642 - x) / 135);
    c.save();
    c.translate(x, y);
    c.globalAlpha = solid;
    shape('M-46 3L45 -6L55 33L21 49L-31 45L-56 29Z', '#006358');
    shape('M-46 3L-26 17L-31 45L-56 29Z', ink + 'aa');
    shape('M-26 17L19 18L-31 45Z', blue + '23');
    shape('M19 18L45 -6L55 33L21 49L-31 45Z', dark + '8f');
    shape('M19 18L55 33L21 49Z', blue + '21');
    shape('M-46 3L-36 -14L-8 -22L27 -21L48 -10L43 6L19 18L-26 17Z',
      '#00483e', mint + 'cc', 1.3);
    if (solid < 1) {
      c.globalAlpha = 1 - solid;
      for (let j = 0; j < 63; j++) {
        const u = j % 9 - 4, v = Math.floor(j / 9) - 3;
        if (u * u + v * v > 19) continue;
        const scatter = (1 - solid) * 16;
        const dx = u * 11 + Math.sin(37 * j) * scatter * 0.4;
        const dy = v * 6 - u + scatter * (Math.cos(13 * j + t * Math.PI / 6) - 0.7);
        oval(dx, dy, 1.6, 1.6, j % 3 ? mint : blue);
      }
    }
    c.restore();
  }

  function target(x, y, alpha) {
    c.globalAlpha = alpha;
    oval(x, y, 20, 7, mint, 1.3);
    oval(x, y, 13, 4, mint, 1.5);
    oval(x, y, 5, 2.5, mint);
    c.globalAlpha = 1;
  }
  function arc(x, y, u, v, lift) {
    c.beginPath();
    c.moveTo(x, y);
    c.quadraticCurveTo((x + u) / 2, (y + v) / 2 - 2 * lift, u, v);
    c.setLineDash([1, 6]);
    c.lineWidth = 2.6;
    c.strokeStyle = mint;
    c.stroke();
    c.setLineDash([]);
  }
  function paw(i, phase, front, far, offset) {
    const dx = far ? 21 : -19, dy = far ? -9 : 7;
    const x = stoneX(i) + dx - offset, y = stoneY(i) + dy;
    const ty = stoneY(i + 1) + dy;
    let tx = x + 114;
    let u = ease(phase), slip = 0, lift = 47;
    if (front && !far && t < 3.2) {
      // Reach for the rim, lose contact, then withdraw to try again.
      tx -= 21;
      u = ease((t - 0.65) / 0.78) - ease((t - 1.86) / 0.81);
      slip = ease((t - 1.5) / 0.25) * (1 - ease((t - 1.86) / 0.46));
      lift = 38;
    }
    const fx = mix(x, tx, u) - 24 * slip;
    const fy = mix(y, ty, u) - 4 * u * (1 - u) * lift + 26 * slip;
    if ((u === 0 || u === 1) && !slip) target(fx, fy, 0.55);
    if (front && !far && t < 3.2) {
      if (t > 0.3 && t < 1.5) {
        target(tx, ty, ease((t - 0.3) / 0.5));
        arc(x, y, tx, ty, lift);
      } else if (t > 2.15) {
        target(tx + 21, ty, ease((t - 2.15) / 0.6));
        arc(x, y, tx + 21, ty, 47);
      }
    } else if (phase >= -1 && phase < 1) {
      const alpha = front && !far && i === 2 ? 1 : ease(phase + 1);
      target(tx, ty, alpha);
      c.globalAlpha = alpha * ease((1 - phase) * 4);
      if (front) arc(x, y, tx, ty, lift);
      c.globalAlpha = 1;
    }
    return {fx, fy, front, far};
  }

  // Equal-length rigid links. Solve the knee from the hip and planted foot.
  function leg({fx, fy, front, far}, x, y, pitch) {
    const hip = (front ? 94 : -94) + (far ? 7 : -7);
    const hx = x + hip * Math.cos(pitch), hy = y + hip * Math.sin(pitch) - (far ? 10 : 0);
    const dx = fx - hx, dy = fy - 8 - hy;
    const d = Math.hypot(dx, dy);
    const k = Math.sqrt(Math.max(0, 84 * 84 - d * d / 4)) / d;
    const a = hx + dx / 2 - dy * k, b = hy + dy / 2 + dx * k;
    const color = far ? '#9daec6' : white;
    stroke(a, b, fx, fy - 8, ink, 17);
    stroke(a, b, fx, fy - 8, far ? shade : blue, 12);
    stroke(fx - 6, fy - 7, fx + 7, fy - 7, ink, 14);
    stroke(fx - 5, fy - 9, fx + 6, fy - 9, shade, 6);
    stroke(hx, hy, a, b, ink, 28);
    stroke(hx, hy, a, b, color, 23);
    oval(a, b, 7, 7, ink);
    oval(a, b, 3.5, 3.5, far ? shade : blue);
    oval(hx, hy, 22, 22, ink);
    oval(hx, hy, 19.5, 19.5, color);
    oval(hx, hy, 11, 11, far ? shade : blue);
  }
  function body(x, y, pitch, dip) {
    c.save();
    c.translate(x, y);
    c.rotate(pitch);
    const wag = Math.sin(t * Math.PI);
    stroke(-113, -26, -149, -48 + wag * 4, ink, 19);
    stroke(-149, -48 + wag * 4, -161, -76 + wag * 7, ink, 15);
    stroke(-113, -26, -149, -48 + wag * 4, white, 14);
    stroke(-149, -48 + wag * 4, -161, -76 + wag * 7, white, 10);
    shape('M-131 -17Q-131 -58 -91 -58H65L99 -88L133 -63L116 -1Q111 17 90 17H-96Q-131 17 -131 -17Z', white, ink, 3);
    shape('M-123 -8Q-115 0 -90 0H87L113 -9Q111 16 90 16H-96Q-119 15 -123 -8Z', blue);
    stroke(85, -74, 119, -46, ink, 12);
    stroke(85, -74, 119, -46, mint, 6);
    c.translate(118, -83);
    c.rotate(0.12 + 0.12 * dip + 0.035 * wag);
    shape('M-41 -6Q-41 -42 -9 -42H17Q42 -42 44 -15L60 -12Q69 -10 68 2L65 16Q63 29 42 29H-9Q-41 29 -41 -6Z', white, ink, 3);
    shape('M-8 -23H28Q40 -23 41 -11V0Q41 10 28 10H-8Q-20 10 -20 -2V-11Q-20 -23 -8 -23Z', ink);
    oval(21, -6, 5, 7, mint);
    stroke(61, -7, 66, -5, ink, 10);
    shape('M-13 -36Q-37 -44 -46 -24L-54 9Q-56 23 -42 21L-27 15Q-20 12 -19 1Z', shade, ink, 3);
    c.restore();
  }

  function render() {
    c.setTransform(2, 0, 0, 2, 0, 0);
    c.clearRect(0, 0, 680, 420);
    c.lineCap = c.lineJoin = 'round';
    const steps = Math.max(0, (t - 3.2) / 2.2);
    const i = Math.floor(steps), u = steps - i;
    const offset = 114 * (i + ease(u));
    for (let j = i - 2; j <= i + 5; j++) stone(j, offset);

    const feet = [];
    for (const far of [true, false]) {
      for (const front of [false, true]) {
        const phase = (t < 3.2 ? (t - 3.2) / 0.55 : u * 4) - (far ? 2 : 0) - (front ? 1 : 0);
        feet.push(paw(i + (front ? 2 : 0), phase, front, far, offset));
      }
    }
    const lean = ease((t - 0.55) / 0.87) - ease((t - 1.8) / 0.9);
    const dip = ease((t - 1.5) / 0.26) - ease((t - 1.91) / 0.7);
    const rear = mix(stoneY(i), stoneY(i + 1), ease(u));
    const fore = mix(stoneY(i + 2), stoneY(i + 3), ease(u));
    const x = 279 + lean * 19, y = (rear + fore) / 2 - 125 + 14 * dip - 4 * Math.sin(4 * Math.PI * u) ** 2;
    const pitch = (fore - rear) / 228 + 0.17 * dip;
    for (const foot of feet) if (foot.far) leg(foot, x, y, pitch);
    body(x, y, pitch, dip);
    for (const foot of feet) if (!foot.far) leg(foot, x, y, pitch);
  }

  function animate(ms) {
    if (!run || !visible) return;
    t = (t + Math.min(0.06, (ms - last) / 1000)) % 12;
    last = ms;
    render();
    frame = requestAnimationFrame(animate);
  }
  function playback() {
    cancelAnimationFrame(frame);
    cv.setAttribute('aria-label', document.documentElement.lang === 'ja'
      ? '犬型ロボットが足を滑らせ、足場を選び直して渡る様子を描いたイラスト'
      : 'Illustration of a robot dog slipping, choosing a safer foothold and crossing stepping stones');
    play.textContent =
      document.documentElement.lang === 'ja' ? (run ? 'Ⅱ 停止' : '▷ 再生') : run ? 'Ⅱ Pause' : '▷ Play';
    last = performance.now();
    if (run && visible) frame = requestAnimationFrame(animate);
  }
  if (!play) {
    render();
    return;
  }
  play.onclick = () => {
    run = !run;
    playback();
  };
  new IntersectionObserver(([e]) => {
    visible = e.isIntersecting;
    playback();
  }).observe(cv);

  motion.addEventListener('change', () => {
    run = !motion.matches;
    playback();
  });
  document.addEventListener('langchange', playback);
  play.hidden = false;
  render();
  playback();
})();
