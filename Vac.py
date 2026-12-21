import math
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Simulador de Proyectil 120 FPS", layout="wide")

defaults = {
    "altura_inicial": 15.0,
    "velocidad_inicial": 38.0,
    "angulo_grados": 35.0,
    "distancia_objetivo": 140.0,
    "altura_objetivo": 0.0,
}

for clave, valor in defaults.items():
    if clave not in st.session_state:
        st.session_state[clave] = valor


def ajustar_parametro(clave: str, delta: float, minimo: float, maximo: float) -> None:
    nuevo = round(st.session_state[clave] + delta, 4)
    st.session_state[clave] = max(minimo, min(maximo, nuevo))


def bloque_parametro(
    titulo: str,
    unidad: str,
    clave: str,
    paso: float,
    minimo: float,
    maximo: float,
) -> None:
    st.markdown(f"**{titulo}:** `{st.session_state[clave]:g} {unidad}`")
    c_menos, c_mas = st.columns(2, gap="small")
    with c_menos:
        st.button(
            f"- {paso:g}",
            key=f"menos_{clave}",
            use_container_width=True,
            on_click=ajustar_parametro,
            args=(clave, -paso, minimo, maximo),
        )
    with c_mas:
        st.button(
            f"+ {paso:g}",
            key=f"mas_{clave}",
            use_container_width=True,
            on_click=ajustar_parametro,
            args=(clave, paso, minimo, maximo),
        )


st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 1.2rem;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.65rem;
        }
        .seccion-titulo {
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #94a3b8;
            border-bottom: 1px solid rgba(148, 163, 184, 0.25);
            padding-bottom: 0.25rem;
            margin-top: 0.25rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Simulador de Proyectil al Objetivo (120 FPS)")

h0 = st.session_state.altura_inicial
v0 = st.session_state.velocidad_inicial
ang_deg = st.session_state.angulo_grados
tx = st.session_state.distancia_objetivo
ty = st.session_state.altura_objetivo
g = 9.81

ang_rad = math.radians(ang_deg)
vy0 = v0 * math.sin(ang_rad)
h_max_teorica = h0 + (vy0**2) / (2 * g)

col_panel, col_escena = st.columns([1.1, 2.5], gap="large")

with col_panel:
    st.markdown('<div class="seccion-titulo">1. Lanzador</div>', unsafe_allow_html=True)
    bloque_parametro("Altura inicial", "m", "altura_inicial", 5.0, 0.0, 120.0)
    bloque_parametro("Velocidad inicial", "m/s", "velocidad_inicial", 5.0, 5.0, 120.0)
    bloque_parametro("Angulo", "deg", "angulo_grados", 5.0, 0.0, 85.0)

    st.markdown('<div class="seccion-titulo">2. Objetivo</div>', unsafe_allow_html=True)
    bloque_parametro("Distancia horizontal", "m", "distancia_objetivo", 10.0, 20.0, 300.0)
    bloque_parametro("Altura del objetivo", "m", "altura_objetivo", 5.0, 0.0, 100.0)

    st.markdown('<div class="seccion-titulo">3. Acciones</div>', unsafe_allow_html=True)
    if st.button("Restablecer valores", key="btn_reset_all", use_container_width=True):
        for clave, valor in defaults.items():
            st.session_state[clave] = valor

    m1, m2 = st.columns(2)
    m1.metric("Altura max.", f"{h_max_teorica:.1f} m")
    m2.metric("Gravedad", f"{g:.2f} m/s^2")

html_animacion = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: #0b1120;
    color: #e2e8f0;
    padding: 10px;
  }
  .marco {
    max-width: 960px;
    margin: 0 auto;
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 12px;
    padding: 12px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
  }
  canvas {
    width: 100%;
    height: 450px;
    border-radius: 8px;
    display: block;
    background: #0f172a;
  }
  .controles-barra {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px solid #1e293b;
    flex-wrap: wrap;
  }
  .grupo-btn {
    display: flex;
    gap: 8px;
  }
  button {
    background: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 7px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s ease, transform 0.08s ease;
  }
  button:hover { background: #1d4ed8; }
  button:active { transform: scale(0.98); }
  button.secundario { background: #334155; }
  button.secundario:hover { background: #475569; }
  .telemetria {
    display: flex;
    gap: 16px;
    font-size: 12.5px;
    color: #cbd5e1;
    flex-wrap: wrap;
  }
  .estado-badge {
    font-weight: 600;
    color: #38bdf8;
  }
</style>
</head>
<body>
  <div class="marco">
    <canvas id="escena"></canvas>
    <div class="controles-barra">
      <div class="grupo-btn">
        <button id="btnLanzar">Lanzar</button>
        <button id="btnReiniciar" class="secundario">Reiniciar</button>
      </div>
      <div class="telemetria">
        <span class="estado-badge" id="estadoTexto">Listo</span>
        <span id="posTexto">x: 0.0 m | y: __H0__ m</span>
        <span id="fpsTexto">120 Hz</span>
      </div>
    </div>
  </div>

<script>
const canvas = document.getElementById("escena");
const ctx = canvas.getContext("2d");

const estadoEl = document.getElementById("estadoTexto");
const posEl = document.getElementById("posTexto");
const fpsEl = document.getElementById("fpsTexto");

const h0 = __H0__;
const v0 = __V0__;
const angDeg = __ANG__;
const targetX = __TX__;
const targetY = __TY__;
const g = __G__;

const angRad = angDeg * Math.PI / 180;
const vx = v0 * Math.cos(angRad);
const vy0 = v0 * Math.sin(angRad);

const pad = { left: 58, right: 32, top: 28, bottom: 42 };
const maxWorldX = Math.max(260, targetX + 35);
const maxWorldY = Math.max(110, h0 + (vy0 * vy0) / (2 * g) + 18, targetY + 24);

let cssW = 900;
let cssH = 450;

function resizeCanvas() {
  const rect = canvas.getBoundingClientRect();
  cssW = Math.max(320, rect.width);
  cssH = Math.max(240, rect.height);
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(cssW * dpr);
  canvas.height = Math.round(cssH * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}

function toX(x) {
  const usableW = cssW - pad.left - pad.right;
  return pad.left + (x / maxWorldX) * usableW;
}

function toY(y) {
  const usableH = cssH - pad.top - pad.bottom;
  return cssH - pad.bottom - (y / maxWorldY) * usableH;
}

const FIXED_DT = 1 / 120;
let accumulator = 0;
let lastTimestamp = null;
let simTime = 0;
let running = false;
let finished = false;
let hitTarget = false;

let trail = [];
let shockwave = null;
let frameAcc = 0;
let timeAcc = 0;

function resetSim() {
  simTime = 0;
  accumulator = 0;
  lastTimestamp = null;
  running = false;
  finished = false;
  hitTarget = false;
  shockwave = null;
  trail = [{ x: 0, y: h0, vx: vx, vy: vy0, t: 0 }];
  estadoEl.textContent = "Listo";
  estadoEl.style.color = "#38bdf8";
  posEl.textContent = `x: 0.0 m | y: ${h0.toFixed(1)} m`;
}

function stepPhysics() {
  if (!running || finished) return;

  simTime += FIXED_DT;
  const x = vx * simTime;
  const y = h0 + vy0 * simTime - 0.5 * g * simTime * simTime;
  const vy = vy0 - g * simTime;

  trail.push({ x, y: Math.max(0, y), vx, vy, t: simTime });
  if (trail.length > 420) trail.shift();

  const distObjetivo = Math.hypot(x - targetX, y - targetY);
  if (distObjetivo <= 6.5) {
    hitTarget = true;
    finished = true;
    running = false;
    shockwave = { x: targetX, y: targetY, radius: 4, maxRadius: 42, alpha: 0.9, color: "#22c55e" };
    estadoEl.textContent = `Impacto en objetivo (${simTime.toFixed(2)} s)`;
    estadoEl.style.color = "#4ade80";
    return;
  }

  if (y <= 0 || x > maxWorldX) {
    finished = true;
    running = false;
    const clampedY = Math.max(0, y);
    shockwave = { x, y: clampedY, radius: 3, maxRadius: 26, alpha: 0.65, color: "#f59e0b" };
    estadoEl.textContent = `Impacto en suelo a ${x.toFixed(1)} m (${simTime.toFixed(2)} s)`;
    estadoEl.style.color = "#fbbf24";
  }
}

function drawBackground() {
  const skyGrad = ctx.createLinearGradient(0, pad.top, 0, cssH - pad.bottom);
  skyGrad.addColorStop(0, "#0f172a");
  skyGrad.addColorStop(1, "#172554");
  ctx.fillStyle = skyGrad;
  ctx.fillRect(pad.left, pad.top, cssW - pad.left - pad.right, cssH - pad.top - pad.bottom);

  ctx.font = "11px system-ui, sans-serif";
  ctx.textAlign = "center";
  for (let x = 0; x <= maxWorldX; x += 25) {
    const cx = toX(x);
    ctx.strokeStyle = x % 50 === 0 ? "rgba(148, 163, 184, 0.22)" : "rgba(148, 163, 184, 0.09)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(cx, pad.top);
    ctx.lineTo(cx, cssH - pad.bottom);
    ctx.stroke();
    ctx.fillStyle = "#94a3b8";
    ctx.fillText(`${x}m`, cx, cssH - pad.bottom + 16);
  }

  ctx.textAlign = "right";
  for (let y = 0; y <= maxWorldY; y += 20) {
    const cy = toY(y);
    ctx.strokeStyle = y % 40 === 0 ? "rgba(148, 163, 184, 0.22)" : "rgba(148, 163, 184, 0.09)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.left, cy);
    ctx.lineTo(cssW - pad.right, cy);
    ctx.stroke();
    ctx.fillStyle = "#94a3b8";
    ctx.fillText(`${y}m`, pad.left - 8, cy + 4);
  }

  const groundY = toY(0);
  ctx.fillStyle = "#1e293b";
  ctx.fillRect(pad.left, groundY, cssW - pad.left - pad.right, cssH - pad.bottom - groundY);
  ctx.strokeStyle = "#64748b";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(pad.left, groundY);
  ctx.lineTo(cssW - pad.right, groundY);
  ctx.stroke();
}

function drawLauncherAndGuide() {
  const baseX = toX(0);
  const groundY = toY(0);
  const launchY = toY(h0);

  if (h0 > 0) {
    ctx.fillStyle = "#334155";
    ctx.fillRect(baseX - 9, launchY, 18, groundY - launchY);
    ctx.strokeStyle = "#64748b";
    ctx.lineWidth = 1;
    ctx.strokeRect(baseX - 9, launchY, 18, groundY - launchY);
  }

  // Trayectoria predictiva punteada
  ctx.save();
  ctx.setLineDash([6, 6]);
  ctx.strokeStyle = "rgba(226, 232, 240, 0.28)";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  let started = false;
  for (let t = 0; t <= 30; t += 0.04) {
    const px = vx * t;
    const py = h0 + vy0 * t - 0.5 * g * t * t;
    if (py < 0 || px > maxWorldX) break;
    if (!started) {
      ctx.moveTo(toX(px), toY(py));
      started = true;
    } else {
      ctx.lineTo(toX(px), toY(py));
    }
  }
  ctx.stroke();
  ctx.restore();

  // Vector de velocidad inicial
  const vecLenPx = Math.min(65, v0 * 1.1);
  const endX = baseX + Math.cos(angRad) * vecLenPx;
  const endY = launchY - Math.sin(angRad) * vecLenPx;
  ctx.strokeStyle = "#fbbf24";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(baseX, launchY);
  ctx.lineTo(endX, endY);
  ctx.stroke();
}

function drawTarget() {
  const txPx = toX(targetX);
  const tyPx = toY(targetY);
  const groundY = toY(0);

  if (targetY > 0) {
    ctx.strokeStyle = "#64748b";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(txPx, groundY);
    ctx.lineTo(txPx, tyPx);
    ctx.stroke();
  }

  const rings = [
    { r: 14, color: hitTarget ? "#16a34a" : "#dc2626" },
    { r: 9, color: "#f8fafc" },
    { r: 4.5, color: hitTarget ? "#15803d" : "#b91c1c" },
  ];

  rings.forEach((ring) => {
    ctx.beginPath();
    ctx.arc(txPx, tyPx, ring.r, 0, Math.PI * 2);
    ctx.fillStyle = ring.color;
    ctx.fill();
  });
}

function drawTrailAndProjectile() {
  for (let i = 1; i < trail.length; i++) {
    const p0 = trail[i - 1];
    const p1 = trail[i];
    const ratio = i / trail.length;
    ctx.strokeStyle = `rgba(56, 189, 248, ${(0.15 + 0.85 * ratio).toFixed(2)})`;
    ctx.lineWidth = 1.5 + 2 * ratio;
    ctx.beginPath();
    ctx.moveTo(toX(p0.x), toY(p0.y));
    ctx.lineTo(toX(p1.x), toY(p1.y));
    ctx.stroke();
  }

  const curr = trail[trail.length - 1];
  const px = toX(curr.x);
  const py = toY(curr.y);

  // Resplandor suave
  const glow = ctx.createRadialGradient(px, py, 2, px, py, 16);
  glow.addColorStop(0, "rgba(251, 191, 36, 0.75)");
  glow.addColorStop(1, "rgba(251, 191, 36, 0)");
  ctx.fillStyle = glow;
  ctx.beginPath();
  ctx.arc(px, py, 16, 0, Math.PI * 2);
  ctx.fill();

  // Cuerpo del proyectil
  ctx.beginPath();
  ctx.arc(px, py, 6.5, 0, Math.PI * 2);
  ctx.fillStyle = "#fde047";
  ctx.fill();
  ctx.lineWidth = 1.8;
  ctx.strokeStyle = "#ca8a04";
  ctx.stroke();

  if (shockwave) {
    ctx.save();
    ctx.strokeStyle = shockwave.color;
    ctx.globalAlpha = Math.max(0, shockwave.alpha);
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(toX(shockwave.x), toY(shockwave.y), shockwave.radius, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    shockwave.radius += 1.4;
    shockwave.alpha -= 0.025;
    if (shockwave.alpha <= 0) shockwave = null;
  }

  posEl.textContent = `x: ${curr.x.toFixed(1)} m | y: ${curr.y.toFixed(1)} m`;
}

function render(timestamp) {
  if (lastTimestamp === null) lastTimestamp = timestamp;
  const rawDt = (timestamp - lastTimestamp) / 1000;
  lastTimestamp = timestamp;
  const dt = Math.min(rawDt, 0.05);

  frameAcc += 1;
  timeAcc += dt;
  if (timeAcc >= 0.4) {
    const fpsActual = Math.round(frameAcc / timeAcc);
    fpsEl.textContent = `${fpsActual} FPS | 120 Hz`;
    frameAcc = 0;
    timeAcc = 0;
  }

  if (running) {
    accumulator += dt;
    while (accumulator >= FIXED_DT) {
      stepPhysics();
      accumulator -= FIXED_DT;
    }
  }

  drawBackground();
  drawLauncherAndGuide();
  drawTarget();
  drawTrailAndProjectile();

  requestAnimationFrame(render);
}

document.getElementById("btnLanzar").addEventListener("click", () => {
  if (finished) resetSim();
  running = true;
  estadoEl.textContent = "En vuelo...";
  estadoEl.style.color = "#38bdf8";
});

document.getElementById("btnReiniciar").addEventListener("click", resetSim);

window.addEventListener("resize", resizeCanvas);

resizeCanvas();
resetSim();
requestAnimationFrame(render);
</script>
</body>
</html>
"""

html_animacion = (
    html_animacion
    .replace("__H0__", str(h0))
    .replace("__V0__", str(v0))
    .replace("__ANG__", str(ang_deg))
    .replace("__TX__", str(tx))
    .replace("__TY__", str(ty))
    .replace("__G__", str(g))
)

with col_escena:
    components.html(html_animacion, height=520)
