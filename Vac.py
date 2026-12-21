import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Simulador de Proyectil 120 FPS", layout="wide")

# Inicializar valores de los parametros en session_state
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


def control_con_botones(
    titulo: str,
    unidad: str,
    clave: str,
    paso: float,
    minimo: float,
    maximo: float,
) -> None:
    st.markdown(f"**{titulo}:** `{st.session_state[clave]:g} {unidad}`")
    c_menos, c_mas = st.columns(2)
    with c_menos:
        st.button(
            f"- {paso:g} {unidad}",
            key=f"menos_{clave}",
            use_container_width=True,
            on_click=ajustar_parametro,
            args=(clave, -paso, minimo, maximo),
        )
    with c_mas:
        st.button(
            f"+ {paso:g} {unidad}",
            key=f"mas_{clave}",
            use_container_width=True,
            on_click=ajustar_parametro,
            args=(clave, paso, minimo, maximo),
        )


st.title("Simulador de Proyectil al Objetivo (120 FPS)")

col_controles, col_animacion = st.columns([1.15, 2.35], gap="large")

with col_controles:
    st.subheader("Parametros")
    control_con_botones("Altura inicial del proyectil", "m", "altura_inicial", 5.0, 0.0, 120.0)
    control_con_botones("Velocidad inicial", "m/s", "velocidad_inicial", 5.0, 5.0, 120.0)
    control_con_botones("Angulo de lanzamiento", "deg", "angulo_grados", 5.0, 0.0, 85.0)
    control_con_botones("Distancia al objetivo", "m", "distancia_objetivo", 10.0, 20.0, 300.0)
    control_con_botones("Altura del objetivo", "m", "altura_objetivo", 5.0, 0.0, 100.0)

    if st.button("Restablecer parametros", key="btn_reset_params", use_container_width=True):
        for clave, valor in defaults.items():
            st.session_state[clave] = valor

    gravedad = 9.81
    st.caption(f"Gravedad fija: {gravedad} m/s^2")

altura_inicial = st.session_state.altura_inicial
velocidad_inicial = st.session_state.velocidad_inicial
angulo_grados = st.session_state.angulo_grados
distancia_objetivo = st.session_state.distancia_objetivo
altura_objetivo = st.session_state.altura_objetivo

html_animacion = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<style>
  body {
    margin: 0;
    font-family: system-ui, -apple-system, sans-serif;
    background: #0f172a;
    color: #e2e8f0;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px;
    box-sizing: border-box;
  }
  canvas {
    width: 100%;
    max-width: 900px;
    height: auto;
    border-radius: 10px;
    background: #1e293b;
    border: 1px solid #334155;
    display: block;
  }
  .barra {
    width: 100%;
    max-width: 900px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
    gap: 10px;
    flex-wrap: wrap;
  }
  .botones { display: flex; gap: 8px; }
  button {
    background: #2563eb;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    font-weight: 600;
  }
  button:hover { background: #1d4ed8; }
  button.sec { background: #475569; }
  button.sec:hover { background: #334155; }
  .info { font-size: 13px; color: #cbd5e1; }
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

const h0 = __H0__;
const v0 = __V0__;
const angDeg = __ANG__;
const targetX = __TX__;
const targetY = __TY__;
const g = __G__;

const angRad = angDeg * Math.PI / 180;
const vx = v0 * Math.cos(angRad);
const vy = v0 * Math.sin(angRad);

const marginLeft = 60, marginRight = 40, marginBottom = 45, marginTop = 30;
const maxWorldX = Math.max(260, targetX + 30);
const maxWorldY = Math.max(110, h0 + (vy * vy) / (2 * g) + 15, targetY + 20);

const scaleX = (canvas.width - marginLeft - marginRight) / maxWorldX;
const scaleY = (canvas.height - marginTop - marginBottom) / maxWorldY;

const toCanvasX = (x) => marginLeft + x * scaleX;
const toCanvasY = (y) => canvas.height - marginBottom - y * scaleY;

const FIXED_DT = 1 / 120;
let accumulator = 0, lastFrameTime = null, simTime = 0;
let running = false, finished = false, hitTarget = false;
let trail = [];
let frameCount = 0, fpsTimer = 0;

function resetSim() {
  simTime = 0; accumulator = 0; lastFrameTime = null;
  running = false; finished = false; hitTarget = false;
  trail = [{ x: 0, y: h0 }];
  estadoEl.textContent = "Listo para lanzar";
  draw();
}

function stepPhysics() {
  if (!running || finished) return;
  simTime += FIXED_DT;
  const x = vx * simTime;
  const y = h0 + vy * simTime - 0.5 * g * simTime * simTime;
  trail.push({ x, y: Math.max(0, y) });

  if (Math.hypot(x - targetX, y - targetY) <= 6.5) {
    hitTarget = true; finished = true; running = false;
    estadoEl.textContent = `Impacto en el objetivo en t = ${simTime.toFixed(2)} s`;
    return;
  }
  if (y <= 0 || x > maxWorldX) {
    finished = true; running = false;
    estadoEl.textContent = `Cayo en x = ${x.toFixed(1)} m (t = ${simTime.toFixed(2)} s) - No alcanzo el objetivo`;
  }
}

function drawGrid() {
  ctx.strokeStyle = "#334155"; ctx.lineWidth = 1;
  ctx.font = "11px system-ui"; ctx.fillStyle = "#94a3b8";
  for (let x = 0; x <= maxWorldX; x += 25) {
    const cx = toCanvasX(x);
    ctx.beginPath(); ctx.moveTo(cx, marginTop); ctx.lineTo(cx, canvas.height - marginBottom); ctx.stroke();
    ctx.fillText(x + "m", cx - 10, canvas.height - marginBottom + 18);
  }
  for (let y = 0; y <= maxWorldY; y += 20) {
    const cy = toCanvasY(y);
    ctx.beginPath(); ctx.moveTo(marginLeft, cy); ctx.lineTo(canvas.width - marginRight, cy); ctx.stroke();
    ctx.fillText(y + "m", 14, cy + 4);
  }
  ctx.strokeStyle = "#64748b"; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(marginLeft, toCanvasY(0)); ctx.lineTo(canvas.width - marginRight, toCanvasY(0)); ctx.stroke();
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawGrid();

  const baseX = toCanvasX(0), baseY0 = toCanvasY(0), launchY = toCanvasY(h0);
  ctx.fillStyle = "#475569";
  ctx.fillRect(baseX - 10, launchY, 20, Math.max(0, baseY0 - launchY));

  ctx.save(); ctx.setLineDash([5, 5]); ctx.strokeStyle = "rgba(148,163,184,0.35)"; ctx.lineWidth = 1.5;
  ctx.beginPath();
  for (let t = 0; t < 25; t += 0.05) {
    const px = vx * t, py = h0 + vy * t - 0.5 * g * t * t;
    if (py < 0 || px > maxWorldX) break;
    if (t === 0) ctx.moveTo(toCanvasX(px), toCanvasY(py));
    else ctx.lineTo(toCanvasX(px), toCanvasY(py));
  }
  ctx.stroke(); ctx.restore();

  const tx = toCanvasX(targetX), ty = toCanvasY(targetY);
  if (targetY > 0) {
    ctx.strokeStyle = "#64748b"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(tx, baseY0); ctx.lineTo(tx, ty); ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(tx, ty, 12, 0, Math.PI * 2);
  ctx.fillStyle = hitTarget ? "#22c55e" : "#ef4444"; ctx.fill();
  ctx.beginPath(); ctx.arc(tx, ty, 6, 0, Math.PI * 2);
  ctx.fillStyle = "#f8fafc"; ctx.fill();

  if (trail.length > 1) {
    ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 2.5;
    ctx.beginPath();
    trail.forEach((p, i) => {
      if (i === 0) ctx.moveTo(toCanvasX(p.x), toCanvasY(p.y));
      else ctx.lineTo(toCanvasX(p.x), toCanvasY(p.y));
    });
    ctx.stroke();
  }

  const last = trail[trail.length - 1];
  ctx.beginPath(); ctx.arc(toCanvasX(last.x), toCanvasY(last.y), 7, 0, Math.PI * 2);
  ctx.fillStyle = "#fbbf24"; ctx.fill();
  ctx.lineWidth = 2; ctx.strokeStyle = "#f59e0b"; ctx.stroke();
}

function loop(timestamp) {
  if (lastFrameTime === null) lastFrameTime = timestamp;
  const dt = Math.min((timestamp - lastFrameTime) / 1000, 0.05);
  lastFrameTime = timestamp;

  frameCount++; fpsTimer += dt;
  if (fpsTimer >= 0.5) {
    fpsEl.textContent = `FPS pantalla: ${Math.round(frameCount / fpsTimer)} | Fisica: 120 Hz`;
    frameCount = 0; fpsTimer = 0;
  }

  if (running) {
    accumulator += dt;
    while (accumulator >= FIXED_DT) {
      stepPhysics();
      accumulator -= FIXED_DT;
    }
  }
  draw();
  requestAnimationFrame(loop);
}

document.getElementById("btnLanzar").addEventListener("click", () => {
  if (finished) resetSim();
  running = true;
  estadoEl.textContent = "Proyectil en vuelo...";
});
document.getElementById("btnReiniciar").addEventListener("click", resetSim);

resetSim();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

html_animacion = (
    html_animacion
    .replace("__H0__", str(altura_inicial))
    .replace("__V0__", str(velocidad_inicial))
    .replace("__ANG__", str(angulo_grados))
    .replace("__TX__", str(distancia_objetivo))
    .replace("__TY__", str(altura_objetivo))
    .replace("__G__", str(gravedad))
)

with col_animacion:
    components.html(html_animacion, height=540)
