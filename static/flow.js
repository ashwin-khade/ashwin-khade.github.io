// Draws AI ideas moving through five steps. Illustrative numbers only.
const canvas = document.getElementById("flow");
const ctx = canvas.getContext("2d");
const still = window.matchMedia("(prefers-reduced-motion: reduce)");
const STEPS = 5;
// For each idea, the step where it stops. STEPS means it goes live.
const stops = [2, 5, 1, 3, 2, 5, 1, 4, 5, 2, 1, 3];
const BLUE = "#6f93ff", GOLD = "#ffb21a", LINE = "#3a5092", NAVY = "#0a1633";
let width = 0, height = 0, tracks = [], frame = 0, visible = true;

function layout() {
  const ratio = window.devicePixelRatio || 1;
  width = canvas.clientWidth;
  height = canvas.clientHeight;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  const stepX = (g) => ((g + 0.5) / STEPS) * width;
  tracks = stops.map((stop, i) => {
    const points = [{ x: 0, y: ((i + 0.5) / stops.length) * height }];
    for (let g = 0; g <= Math.min(stop, STEPS - 1); g++) {
      const alive = stops.map((s, n) => (s >= g ? n : -1)).filter((n) => n >= 0);
      const spread = height * (0.94 - g * 0.12);
      const y = height / 2 + ((alive.indexOf(i) + 0.5) / alive.length - 0.5) * spread;
      points.push({ x: stepX(g), y });
    }
    const live = stop === STEPS;
    if (live) points.push({ x: width, y: points.at(-1).y });
    return { points, live, offset: (i * 0.37) % 1 };
  });
}

function pointAt(points, x) {
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1], b = points[i];
    if (x <= b.x) {
      const t = (x - a.x) / (b.x - a.x);
      return a.y + (b.y - a.y) * t * t * (3 - 2 * t);
    }
  }
  return points.at(-1).y;
}

function dot(x, y, r, fill, stroke) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }
}

function draw(time) {
  ctx.clearRect(0, 0, width, height);
  for (let g = 0; g < STEPS; g++) {
    const x = ((g + 0.5) / STEPS) * width;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, height);
    ctx.strokeStyle = LINE;
    ctx.lineWidth = 1;
    ctx.stroke();
  }
  for (const { points, live } of tracks) {
    const end = points.at(-1).x;
    ctx.beginPath();
    ctx.moveTo(0, points[0].y);
    for (let x = 0; x < end; x += 4) ctx.lineTo(x, pointAt(points, x));
    ctx.lineTo(end, points.at(-1).y);
    ctx.globalAlpha = live ? 0.95 : 0.5;
    ctx.strokeStyle = live ? GOLD : BLUE;
    ctx.lineWidth = live ? 2 : 1.25;
    ctx.stroke();
    ctx.globalAlpha = 1;
  }
  for (const { points, live, offset } of tracks) {
    const end = points.at(-1);
    if (!live) dot(end.x, end.y, 4, NAVY, BLUE);
    else for (const p of points.slice(1, -1)) dot(p.x, p.y, 4.5, GOLD);
    if (still.matches) continue;
    const x = ((time / 11000 + offset) % 1) * width;
    if (x < end.x) dot(x, pointAt(points, x), 3, "#ffffff");
  }
}

function tick(time) {
  draw(time);
  frame = !still.matches && visible ? requestAnimationFrame(tick) : 0;
}
function start() {
  cancelAnimationFrame(frame);
  frame = requestAnimationFrame(tick);
}
new ResizeObserver(() => { layout(); start(); }).observe(canvas);
new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; if (visible) start(); }).observe(canvas);
still.addEventListener("change", start);
