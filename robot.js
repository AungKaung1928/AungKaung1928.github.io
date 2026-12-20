// Side-view illustration. The fixed field shows the vertical limits of a level sensor.
(() => {
  const cv = document.getElementById('art'),
    c = cv.getContext('2d'),
    play = document.getElementById('play');
  if (!c) return;
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let t = 0.048,
    run = !motion.matches,
    visible = true,
    last = 0,
    frame = 0;
  const pi = Math.PI,
    tau = pi * 2,
    { cos, sin, sqrt } = Math;
  const ink = '#091923',
    metal = '#4f6878',
    white = '#effbff',
    accent = '#62efb9';
  function paint(f, s, w) {
    if (f) {
      c.fillStyle = f;
      c.fill();
    }
    if (s) {
      c.strokeStyle = s;
      c.lineWidth = w;
      c.stroke();
    }
  }
  function path(d, f, s, w = 3) {
    let p = new Path2D(d);
    if (f) {
      c.fillStyle = f;
      c.fill(p);
    }
    if (s) {
      c.lineWidth = w;
      c.strokeStyle = s;
      c.stroke(p);
    }
  }
  function panel(d, f = white, w = 3) {
    path(d, f, ink, w);
  }
  function box(x, y, w, h, f, r = 0, s = null, b = 2) {
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    paint(f, s, b);
  }
  function oval(x, y, a, b, f, s = null, w = 2) {
    c.beginPath();
    c.ellipse(x, y, a, b, 0, 0, tau);
    paint(f, s, w);
  }
  function dot(x, y, r, f, s, w) {
    oval(x, y, r, r, f, s, w);
  }
  function line(x, y, u, v, f, w = 2) {
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(u, v);
    paint(null, f, w);
  }
  function local(x, y, r, s, fn) {
    c.save();
    c.translate(x, y);
    c.rotate(r);
    c.scale(s, s);
    fn();
    c.restore();
  }
  function stride(p, r, h) {
    p = p - Math.floor(p);
    return p < 0.5 ? [r * (1 - 4 * p), 0] : [-r * cos((p - 0.5) * tau), -h * sin((p - 0.5) * tau) ** 2];
  }
  const speed = 170,
    cadence = 0.92,
    scale = 1.04;
  function silver(x, y, u, v, far = false) {
    const g = c.createLinearGradient(x, y, u, v);
    (far
      ? ['#7b939e', '#5b7788', '#364a5c', '#273d50']
      : ['#f4fbff', '#c2d1dc', '#94a7b7', '#647787']
    ).forEach((col, i) => g.addColorStop([0, 0.29, 0.78, 1][i], col));
    return g;
  }
  function motor(x, y, r, far) {
    local(x, y, 0, r / 30, () => {
      oval(3, -2, 33, 31, silver(0, -32, 0, 27, far), ink, 1.7);
      dot(0, 0, 29, silver(-9, -28, 7, 25, far), '#394e60', 1);
      dot(-1, 1, 23, null, '#4a5d70', 1);
      dot(-1, 1, 20, silver(4, -23, -5, 24, far));
      for (let i = 0; i < 6; i++) dot(26 * cos((i * pi) / 3), 26 * sin((i * pi) / 3), 1.2, ink);
    });
  }
  function leg(x, y, phase, far) {
    const [dx, h] = stride(phase, speed / (4 * cadence * scale), 29),
      fx = x + dx - 2,
      fy = (far ? -22 : -8) + h;
    const X = fx - x,
      Y = fy - y,
      k = sqrt(83 * 83 - (X * X + Y * Y) / 4) / Math.hypot(X, Y),
      a = x + X / 2 - Y * k,
      b = y + Y / 2 + X * k;
    function link(x, y, u, v, upper) {
      local(x, y, Math.atan2(v - y, u - x) - pi / 2, 1, () => {
        panel(
          upper ? 'M-17 0Q-10 49 -9 82Q0 93 10 83L18 8Z' : 'M-9 0Q-4 43 -10 82H9Q4 57 9 5Z',
          silver(-12, 0, 12, 0, far),
          1.3,
        );
        if (!far) line(-5, 27, -5, 65, '#ffffff66', 1.6);
      });
    }
    link(a, b, fx, fy, false);
    box(fx - 10, fy - 5, 20, 13, ink, 6);
    line(fx - 6, fy - 4, fx + 6, fy - 4, metal, 2);
    link(x, y, a, b, true);
    motor(a, b, 10, far);
    motor(x, y, 30, far);
  }
  const roof = { x: 55, y: -53, lensY: -31 };
  function sensors() {
    // Roof sensor and protective hoop.
    local(roof.x, roof.y, 0, 1, () => {
      box(-25, -10, 53, 12, metal, 3, ink, 2);
      box(-20, -21, 41, 14, ink, 3);
      for (let i = -16; i <= 16; i += 5) line(i, -18, i, -9, metal, 2);
      oval(0, -21, 18, 5, '#121922');
      box(-16, -39, 32, 18, ink, 4);
      box(-16, -35, 32, 8, '#426975', 2);
      line(-12, -33, -5, -33, '#9bbac5', 2);
      oval(0, -39, 15, 3, '#344d59', ink, 1.5);
      path('M-24 -8V-29C-24 -57 24 -57 24 -29V-8', null, ink, 4);
      oval(0, -50, 10, 3, null, metal, 2);
    });
  }
  function glow(x, y, r) {
    let g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, accent + '39');
    g.addColorStop(1, accent + '00');
    box(x - r, y - r, r * 2, r * 2, g);
  }
  function grid() {
    // Parallel ground tracks keep both stance lanes at the same speed.
    for (let x = -96 - ((speed * t) % 72); x < 800; x += 72)
      line(x + 48, 253, x - 48, 420, accent + '35', 1);
    for (let i = 0; i < 11; i++) line(0, 251 + 1.65 * i * i, 680, 251 + 1.65 * i * i, accent + '39', 1);
  }
  function scan(x, y) {
    const reach = 340,
      rad = pi / 180;
    local(x, y, 0, 1, () => {
      const fade = c.createLinearGradient(0, 0, reach, 0);
      fade.addColorStop(0, accent + '27');
      fade.addColorStop(1, accent + '04');
      const top = -reach * Math.tan(52 * rad),
        bottom = reach * Math.tan(7 * rad);
      path('M0 0L340 ' + top + 'V' + bottom + 'Z', fade);
      for (const end of [top, bottom]) line(0, 0, reach, end, accent + '36', 1);
    });
  }
  function render() {
    c.setTransform(2, 0, 0, 2, 0, 0);
    c.clearRect(0, 0, 680, 420);
    c.lineCap = 'round';
    c.lineJoin = 'round';
    const u = t * cadence,
      s = scale,
      Y = -130 + (4.4 / s) * cos(2 * tau * u);
    glow(310, 208, 270);
    grid();
    scan(290 + s * roof.x, 342 + s * (Y + roof.y + roof.lensY));
    local(290, 342, 0, s, () => {
      oval(0, 0, 137, 8, '#0b243939');

      for (let x of [75, -75]) leg(x + 13, Y - 10, u + (x > 0 ? 0.5 : 0), true);
      local(0, Y, 0, 1, () => {
        panel(
          'M-122 -24Q-121 -48 -82 -52H83Q127 -52 142 -23V11Q142 32 123 33H105L71 13H-81Q-121 13 -122 -24Z',
          silver(0, -52, 0, 18),
          2,
        );
        panel('M-98 -50L-75 -61H5L18 -54L14 -49Z', silver(0, -61, 0, -48), 1);
        for (let i = 0; i < 3; i++) line(-68, -59 + i * 4, 5, -59 + i * 4, '#8b9baa', 1);
        box(-51, -20, 78, 31, '#8297a7', 5, '#506578', 1);
        for (let x of [-22, 1]) {
          box(x, -10, 15, 18, metal, 3);
          box(x + 2, -8, 10, 14, ink, 2);
        }
        for (let j = 0; j < 5; j++) line(-45 + j * 4, -12, -45 + j * 4, 3, metal, 2);
        box(132, -20, 11, 44, ink, 4);
        dot(138, -11, 3, metal);
        line(137, 3, 137, 8, accent, 2);
        box(103, 28, 35, 18, ink, 6);
        oval(128, 45, 8, 8, ink);
        oval(112, 45, 8, 8, ink);
        line(106, 35, 133, 35, metal, 2);
        box(-122, -27, 6, 18, '#ef6753', 3, ink, 1);
        sensors();
      });
      for (let x of [75, -75]) leg(x - 12, Y + 4, u + (x > 0 ? 0 : 0.5), false);
    });
  }

  function animate(ms) {
    if (!run || !visible) return;
    if (ms - last > 30) {
      t += Math.min(0.06, (ms - last) / 1000);
      last = ms;
      render();
    }
    frame = requestAnimationFrame(animate);
  }
  function playback() {
    cancelAnimationFrame(frame);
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
