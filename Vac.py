import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Simulador de Proyectil 120 FPS", layout="wide")

st.title("Simulador de Proyectil al Objetivo (120 FPS)")

col_controles, col_animacion = st.columns([1, 2.5], gap="large")

with col_controles:
    st.subheader("Parametros")
    altura_inicial = st.slider(
        "Altura inicial del proyectil (m):",
        min_value=0.0,
        max_value=80.0,
        value=15.0,
        step=0.5,
    )
    velocidad_inicial = st.slider(
        "Velocidad inicial (m/s):",
        min_value=10.0,
        max_value=80.0,
        value=38.0,
        step=1.0,
    )
    angulo_grados = st.slider(
        "Angulo de lanzamiento (grados):",
        min_value=0.0,
        max_value=85.0,
        value=35.0,
        step=1.0,
    )
    distancia_objetivo = st.slider(
        "Distancia al objetivo (m):",
        min_value=20.0,
        max_value=250.0,
        value=140.0,
        step=5.0,
    )
    altura_objetivo = st.slider(
        "Altura del objetivo (m):",
        min_value=0.0,
        max_value=60.0,
        value=0.0,
        step=1.0,
    )
    gravedad = 9.81
    st.caption(f"Gravedad fija: {gravedad} m/s²")

html_animacion = f"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<style>
  body {{
    margin: 0;
    font-family: system-ui, -apple-system, sans-serif;
    background: #0f172a;
    color: #e2e8f0;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px;
    box-sizing: border-box;
  }}
  canvas {{
    width: 100%;
    max-width: 900px;
    height: auto;
    border-radius: 10px;
    background: #1e293b;
    border: 1px solid #334155;
    display: block;
  }}
  .barra {{
    width: 100%;
    max-width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .botones {{
    display: flex;
    gap: 8px;
  }}
  button {{
    background: #2563eb;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    font-weight: 600;
  }}
  button:hover {{
    background: #1d4ed8;
  }}
  button.sec {{
    background: #475569;
  }}
  button.sec:hover {{
    background: #334155;
  }}
  .info {{
    font-size: 13px;
    color: #cbd5e1;
  }}
</style>
</head>
<body>
  <canvas id="canvas" width="900" height="460"></canvas>
  <div class="barra">
    <div class="botones">
      <button id="btnLanzar">Lanzar</button>
      <button id="btnReiniciar" class="sec">Reiniciar</button>
    </div>
    <div class="info" id="estado">Listo para lanzar</div>
    <div class="info" id="fpsInfo">Objetivo: 120 FPS</div>
  </div>

<script>
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const estadoEl = document.getElementById("estado");
const fpsEl = document.getElementById("fpsInfo");

// Parametros desde Streamlit
const h0 = {altura_inicial};
const v0 = {velocidad_inicial};
const angDeg = {angulo_grados};
const targetX = {distancia_objetivo};
const targetY = {altura_objetivo};
const g = {gravedad};

const angRad = angDeg * Math.PI / 180;
const vx = v0 * Math.cos(angRad);
const vy = v0 * Math.sin(angRad);

// Escala del mundo al lienzo
const marginLeft = 60;
const marginRight = 40;
const marginBottom = 45;
const marginTop = 30;
const maxWorldX = Math.max(260, targetX + 30);
const maxWorldY = Math.max(110, h0 + (vy * vy) / (2 * g) + 15, targetY + 20);

const scaleX = (canvas.width - marginLeft - marginRight) / maxWorldX;
const scaleY = (canvas.height - marginTop - marginBottom) / maxWorldY;

function toCanvasX(x) {{
  return marginLeft + x * scaleX;
}}
function toCanvasY(y) {{
  return canvas.height - marginBottom - y * scaleY;
}}

// Simulacion con paso fijo de 120 Hz (1 / 120 s)
const FIXED_DT = 1 / 120;
let accumulator = 0;
let lastFrameTime = null;
let simTime = 0;
let running = false;
let finished = false;
let hitTarget = false;
let trail = [];

// Calculo de FPS reales
let frameCount = 0;
let fpsTimer = 0;

function resetSim() {{
  simTime = 0;
  accumulator = 0;
  lastFrameTime = null;
  running = false;
  finished = false;
  hitTarget = false;
  trail = [{{ x: 0, y: h0 }}];
  estadoEl.textContent = "Listo para lanzar";
  draw();
}}

function stepPhysics() {{
  if (!running || finished) return;

  simTime += FIXED_DT;
  const x = vx * simTime;
  const y = h0 + vy * simTime - 0.5 * g * simTime * simTime;

  trail.push({{ x, y: Math.max(0, y) }});

  // Comprobar impacto con el objetivo (radio de 6 metros en escala visual)
  const dx = x - targetX;
  const dy = y - targetY;
  const hitRadius = 6.5;
  if (Math.hypot(dx, dy) <= hitRadius) {{
    hitTarget = true;
    finished = true;
    running = false;
    estadoEl.textContent = `Impacto en el objetivo en t = ${{simTime.toFixed(2)}} s`;
    return;
  }}

  // Comprobar impacto con el suelo o salida de pantalla
  if (y <= 0 || x > maxWorldX) {{
    finished = true;
    running = false;
    const dist = x.toFixed(1);
    estadoEl.textContent = `Cayo en x = ${{dist}} m (t = ${{simTime.toFixed(2)}} s) - No alcanzo el objetivo`;
  }}
}}

function drawGrid() {{
  ctx.strokeStyle = "#334155";
  ctx.lineWidth = 1;
  ctx.font = "11px system-ui";
  ctx.fillStyle = "#94a3b8";

  // Eje X cada 25 m
  for (let x = 0; x <= maxWorldX; x += 25) {{
    const cx = toCanvasX(x);
    ctx.beginPath();
    ctx.moveTo(cx, marginTop);
    ctx.lineTo(cx, canvas.height - marginBottom);
    ctx.stroke();
    ctx.fillText(x + "m", cx - 10, canvas.height - marginBottom + 18);
  }}

  // Eje Y cada 20 m
  for (let y = 0; y <= maxWorldY; y += 20) {{
    const cy = toCanvasY(y);
    ctx.beginPath();
    ctx.moveTo(marginLeft, cy);
    ctx.lineTo(canvas.width - marginRight, cy);
    ctx.stroke();
    ctx.fillText(y + "m", 14, cy + 4);
  }}

  // Suelo
  ctx.strokeStyle = "#64748b";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(marginLeft, toCanvasY(0));
  ctx.lineTo(canvas.width - marginRight, toCanvasY(0));
  ctx.stroke();
}}

function draw() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawGrid();

  // Plataforma de lanzamiento segun la altura inicial
  const baseX = toCanvasX(0);
  const baseY0 = toCanvasY(0);
  const launchY = toCanvasY(h0);
  ctx.fillStyle = "#475569";
  ctx.fillRect(baseX - 10, launchY, 20, Math.max(0, baseY0 - launchY));

  // Trayectoria teorica punteada
  ctx.save();
  ctx.setLineDash([5, 5]);
  ctx.strokeStyle = "rgba(148, 163, 184, 0.35)";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  for (let t = 0; t < 25; t += 0.05) {{
    const px = vx * t;
    const py = h0 + vy * t - 0.5 * g * t * t;
    if (py < 0 || px > maxWorldX) break;
    if (t === 0) ctx.moveTo(toCanvasX(px), toCanvasY(py));
    else ctx.lineTo(toCanvasX(px), toCanvasY(py));
  }}
  ctx.stroke();
  ctx.restore();

  // Objetivo (diana)
  const tx = toCanvasX(targetX);
  const ty = toCanvasY(targetY);
  if (targetY > 0) {{
    ctx.strokeStyle = "#64748b";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(tx, baseY0);
    ctx.lineTo(tx, ty);
    ctx.stroke();
  }}
  ctx.beginPath();
  ctx.arc(tx, ty, 12, 0, Math.PI * 2);
  ctx.fillStyle = hitTarget ? "#22c55e" : "#ef4444";
  ctx.fill();
  ctx.beginPath();
  ctx.arc(tx, ty, 6, 0, Math.PI * 2);
  ctx.fillStyle = "#f8fafc";
  ctx.fill();

  // Estela del proyectil
  if (trail.length > 1) {{
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    trail.forEach((p, i) => {{
      const cx = toCanvasX(p.x);
      const cy = toCanvasY(p.y);
      if (i === 0) ctx.moveTo(cx, cy);
      else ctx.lineTo(cx, cy);
    }});
    ctx.stroke();
  }}

  // Proyectil actual
  const last = trail[trail.length - 1];
  const px = toCanvasX(last.x);
  const py = toCanvasY(last.y);
  ctx.beginPath();
  ctx.arc(px, py, 7, 0, Math.PI * 2);
  ctx.fillStyle = "#fbbf24";
  ctx.fill();
  ctx.lineWidth = 2;
  ctx.strokeStyle = "#f59e0b";
  ctx.stroke();
}}

function loop(timestamp) {{
  if (lastFrameTime === null) lastFrameTime = timestamp;
  const dt = Math.min((timestamp - lastFrameTime) / 1000, 0.05);
  lastFrameTime = timestamp;

  // Contador de FPS
  frameCount++;
  fpsTimer += dt;
  if (fpsTimer >= 0.5) {{
    const fps = Math.round(frameCount / fpsTimer);
    fpsEl.textContent = `FPS pantalla: ${{fps}} | Fisica: 120 Hz`;
    frameCount = 0;
    fpsTimer = 0;
  }}

  if (running) {{
    accumulator += dt;
    while (accumulator >= FIXED_DT) {{
      stepPhysics();
      accumulator -= FIXED_DT;
    }}
  }}

  draw();
  requestAnimationFrame(loop);
}}

document.getElementById("btnLanzar").addEventListener("click", () => {{
  if (finished) resetSim();
  running = true;
  estadoEl.textContent = "Proyectil en vuelo...";
}});

document.getElementById("btnReiniciar").addEventListener("click", resetSim);

resetSim();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

with col_animacion:
    components.html(html_animacion, height=540)
