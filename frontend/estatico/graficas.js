"use strict";

/* Página /graficas: dibuja en SVG propio (sin librerías) lo que devuelve /api/graficas.
   No mide ni recalcula nada: solo lee los archivos ya generados (visor_graficas.py). */

const $ = (sel) => document.querySelector(sel);
const SVGNS = "http://www.w3.org/2000/svg";

const PALETA = { fondo: "#FBF8F1", borde: "#DED3BE", texto: "#33301F", texto2: "#545037", texto3: "#625C42" };
const COLOR_MEDIDO = "#4E7A1E", COLOR_TEORICO = "#2A6FB0", COLOR_TERCERO = "#B5571E";
const FUENTE = "Segoe UI, system-ui, -apple-system, Roboto, Ubuntu, Arial, sans-serif";
const FUENTE_MONO = "ui-monospace, Consolas, 'DeVu Sans Mono', Menlo, monospace";

const ORDEN = [["parte1", "Parte 1"], ["parte2", "Parte 2"], ["variante1", "Variante 1"],
  ["variante2", "Variante 2"], ["variante3", "Variante 3"]];

const estado = { datos: null, parte: null };

/* ----------------------------- utilidades ------------------------------ */

function esc(t) {
  return String(t).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* Números con coma decimal (y separador de miles para enteros grandes). */
function coma(v) {
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v !== "number") return esc(v);
  if (Number.isInteger(v) && Math.abs(v) >= 10000) return v.toLocaleString("es-ES");
  if (Number.isInteger(v)) return String(v);
  const a = Math.abs(v);
  const dec = a >= 100 ? 1 : a >= 1 ? 2 : a >= 0.01 ? 3 : a >= 0.0001 ? 6 : 9;
  return v.toFixed(dec).replace(".", ",");
}

function tiempoUnidad(maxSeg) {
  return maxSeg >= 1e-3 ? { f: 1000, t: "ms" } : { f: 1e6, t: "µs" };
}

function el(tag, attrs, padre) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (padre) padre.appendChild(e);
  return e;
}

/* ----------------------------- tooltip --------------------------------- */

const tipCaja = () => $("#tooltip");

function tipHTML(filas) {
  return filas.map((f, i) =>
    '<div class="fila-tip' + (i === 0 ? " principal" : "") + '"><span>' + esc(f[0]) + "</span><b>" + coma(f[1]) + "</b></div>"
  ).join("");
}

function agregarTip(nodo, html) {
  const mostrar = () => {
    const tip = tipCaja();
    tip.innerHTML = html;
    const r = nodo.getBoundingClientRect();
    tip.style.left = Math.min(r.left, window.innerWidth - 300) + "px";
    tip.style.top = Math.max(r.top - 8, 60) + "px";
    tip.classList.add("visible");
    tip.setAttribute("aria-hidden", "false");
  };
  const ocultar = () => { tipCaja().classList.remove("visible"); tipCaja().setAttribute("aria-hidden", "true"); };
  nodo.addEventListener("mouseenter", mostrar);
  nodo.addEventListener("focus", mostrar);
  nodo.addEventListener("mouseleave", ocultar);
  nodo.addEventListener("blur", ocultar);
}

/* ----------------------------- descarga -------------------------------- */

function descargarBlob(blob, nombre) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = nombre;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

/* Exporta el SVG tal cual se ve (los estilos van incrustados como atributos) a .svg y a .png. */
function descargarImagen(svg, nombre) {
  const clon = svg.cloneNode(true);
  clon.setAttribute("xmlns", SVGNS);
  const vb = svg.viewBox.baseVal;
  clon.setAttribute("width", vb.width);
  clon.setAttribute("height", vb.height);
  const texto = '<?xml version="1.0" encoding="UTF-8"?>\n' + new XMLSerializer().serializeToString(clon);
  const blob = new Blob([texto], { type: "image/svg+xml;charset=utf-8" });
  descargarBlob(blob, nombre + ".svg");
  const url = URL.createObjectURL(blob);
  const img = new Image();
  img.onload = () => {
    const escala = 2, c = document.createElement("canvas");
    c.width = vb.width * escala;
    c.height = vb.height * escala;
    const ctx = c.getContext("2d");
    ctx.fillStyle = PALETA.fondo;
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.drawImage(img, 0, 0, c.width, c.height);
    URL.revokeObjectURL(url);
    c.toBlob((b) => descargarBlob(b, nombre + ".png"), "image/png");
  };
  img.src = url;
}

/* ----------------------------- núcleo del SVG --------------------------- */

function pasoBueno(rango, n) {
  const bruto = rango / n, exp = Math.pow(10, Math.floor(Math.log10(bruto))), f = bruto / exp;
  return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * exp;
}

function marcasLog(minimo, maximo) {
  const out = [];
  for (let e = Math.floor(Math.log10(minimo)); e <= Math.ceil(Math.log10(maximo)); e++)
    [1, 2, 5].forEach((m) => { const v = m * Math.pow(10, e); if (v >= minimo && v <= maximo) out.push(v); });
  return out.length > 8 ? out.filter((v) => { const d = Math.log10(v); return Math.abs(d - Math.round(d)) < 1e-9; }) : out;
}

/* Un panel de gráfica. cfg = {titulo, ejeX, ejeY, series:[{nombre,color,discontinua,sinPuntos,
   puntos:[{x,y,tip}]}], logY, leyenda:[{nombre,color,discontinua}]} */
function crearGrafico(cfg) {
  const W = 760, H = 340, M = { s: 74, i: 84, d: 18, f: 64 };
  const puntos = cfg.series.flatMap((s) => s.puntos);
  const xs = puntos.map((p) => p.x), ys = puntos.map((p) => p.y);
  let xmin = Math.min(...xs), xmax = Math.max(...xs);
  if (xmin === xmax) { xmin -= 1; xmax += 1; }
  const holguraX = (xmax - xmin) * 0.03;
  xmin -= holguraX; xmax += holguraX;
  let ymin, ymax;
  if (cfg.logY) {
    ymin = Math.min(...ys); ymax = Math.max(...ys);
    if (ymin === ymax) { ymin /= 2; ymax *= 2; }
  } else {
    ymin = 0; ymax = Math.max(...ys) * 1.06 || 1;  /* eje Y desde 0 (salvo escala log) */
  }
  const px = (x) => M.i + (x - xmin) / (xmax - xmin) * (W - M.i - M.d);
  const py = (y) => {
    if (cfg.logY) { const a = Math.log10(ymin), b = Math.log10(ymax); return H - M.f - (Math.log10(y) - a) / (b - a) * (H - M.s - M.f); }
    return H - M.f - (y - ymin) / (ymax - ymin) * (H - M.s - M.f);
  };

  const svg = el("svg", { viewBox: "0 0 " + W + " " + H, role: "img",
    "aria-label": cfg.titulo + ": " + cfg.ejeY + " contra " + cfg.ejeX });
  el("rect", { x: 0, y: 0, width: W, height: H, fill: PALETA.fondo }, svg);
  el("text", { x: 16, y: 24, "font-family": FUENTE, "font-size": 15, "font-weight": 750, fill: PALETA.texto }, svg)
    .textContent = cfg.titulo;
  el("text", { x: 16, y: 42, "font-family": FUENTE, "font-size": 11.5, "font-weight": 650, fill: PALETA.texto2 }, svg)
    .textContent = cfg.ejeY;
  el("text", { x: W - M.d, y: H - 10, "text-anchor": "end", "font-family": FUENTE, "font-size": 11.5, "font-weight": 650, fill: PALETA.texto2 }, svg)
    .textContent = cfg.ejeX;

  /* rejilla y marcas del eje Y */
  const marcasY = cfg.logY ? marcasLog(ymin, ymax) :
    (() => { const p = pasoBueno(ymax - ymin, 5), out = []; for (let v = 0; v <= ymax + 1e-12; v += p) out.push(v); return out; })();
  marcasY.forEach((v) => {
    const y = py(v);
    el("line", { x1: M.i, y1: y, x2: W - M.d, y2: y, stroke: PALETA.borde, "stroke-opacity": 0.55, "stroke-width": 1 }, svg);
    el("text", { x: M.i - 8, y: y + 4, "text-anchor": "end", "font-family": FUENTE_MONO, "font-size": 11.5, fill: PALETA.texto2 }, svg)
      .textContent = coma(v);
  });
  /* rejilla y marcas del eje X */
  const pX = pasoBueno(xmax - xmin, 6);
  for (let v = Math.ceil(xmin / pX) * pX; v <= xmax; v += pX) {
    const x = px(v);
    el("line", { x1: x, y1: M.s, x2: x, y2: H - M.f, stroke: PALETA.borde, "stroke-opacity": 0.3, "stroke-width": 1 }, svg);
    el("text", { x: x, y: H - M.f + 18, "text-anchor": "middle", "font-family": FUENTE_MONO, "font-size": 11.5, fill: PALETA.texto2 }, svg)
      .textContent = coma(v);
  }
  el("line", { x1: M.i, y1: H - M.f, x2: W - M.d, y2: H - M.f, stroke: PALETA.texto2, "stroke-width": 1.2 }, svg);
  el("line", { x1: M.i, y1: M.s, x2: M.i, y2: H - M.f, stroke: PALETA.texto2, "stroke-width": 1.2 }, svg);

  /* leyenda (solo cuando hay 2 o más series) */
  if (cfg.leyenda && cfg.leyenda.length >= 2) {
    const ancho = (it) => it.nombre.length * 7.4 + 46;
    const total = cfg.leyenda.reduce((a, it) => a + ancho(it) + 6, 0);
    let lx = M.i, ly = 60;
    cfg.leyenda.forEach((it) => {
      el("line", { x1: lx, y1: ly - 4, x2: lx + 26, y2: ly - 4, stroke: it.color, "stroke-width": 2.5,
        "stroke-dasharray": it.discontinua ? "6 5" : "none" }, svg);
      el("text", { x: lx + 32, y: ly, "font-family": FUENTE, "font-size": 12.5, "font-weight": 650, fill: PALETA.texto }, svg)
        .textContent = it.nombre;
      lx += ancho(it) + 6;
    });
  }

  /* series: línea continua con puntos (o discontinua) */
  cfg.series.forEach((s) => {
    if (!s.puntos.length) return;
    el("polyline", { points: s.puntos.map((p) => px(p.x) + "," + py(p.y)).join(" "), fill: "none",
      "pointer-events": "none",
      stroke: s.color, "stroke-width": 2.5, "stroke-linejoin": "round", "stroke-linecap": "round",
      "stroke-dasharray": s.discontinua ? "7 5" : "none" }, svg);
    if (!s.sinPuntos) s.puntos.forEach((p) => {
      const c = el("circle", { cx: px(p.x), cy: py(p.y), r: 4, fill: s.color,
        stroke: PALETA.fondo, "stroke-width": 1.2, tabindex: "0", role: "img",
        "aria-label": s.nombre + ": " + coma(p.y) + " con " + cfg.ejeX + " = " + coma(p.x) }, svg);
      if (p.tip) agregarTip(c, tipHTML(p.tip));
    });
  });
  return svg;
}

function bloqueGraf(tituloPanel, svg, nombreArchivo) {
  const bloque = document.createElement("div");
  bloque.className = "bloque-graf";
  const cab = document.createElement("div");
  cab.className = "cab-graf";
  cab.innerHTML = "<h4>" + esc(tituloPanel) + "</h4>";
  const acciones = document.createElement("div");
  acciones.className = "acciones-graf";
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "btn mini";
  btn.textContent = "Descargar imagen (.svg y .png)";
  btn.addEventListener("click", () => descargarImagen(svg, nombreArchivo));
  acciones.appendChild(btn);
  cab.appendChild(acciones);
  bloque.appendChild(cab);
  bloque.appendChild(svg);
  return bloque;
}

/* --------------------- paneles según el tipo de gráfica ---------------- */

function panelesTiempo(g, destino) {
  const maxSeg = Math.max(...g.series.flatMap((s) => s.puntos.map((p) => p.tiempo_s)));
  const u = tiempoUnidad(maxSeg);
  const teoricos = g.series.map((s) => ({ nombre: s.nombre, color: s.color, discontinua: true }));

  /* Panel A: tiempo medido y curva teórica (valor teórico × mediana de los cocientes). */
  const seriesA = [];
  const colorTeorico = (s) => (g.series.length === 1 ? COLOR_TEORICO : s.color);
  g.series.forEach((s) => {
    /* La curva teórica se dibuja primero y no captura el mouse: así no tapa ni bloquea los puntos medidos. */
    seriesA.push({ nombre: "teórica", color: colorTeorico(s), discontinua: true, sinPuntos: true,
      puntos: s.puntos.map((p) => ({ x: p.x, y: p.valor_teorico * s.mediana_cociente * u.f })) });
    seriesA.push({
      nombre: s.nombre, color: s.color,
      puntos: s.puntos.map((p) => ({
        x: p.x, y: p.tiempo_s * u.f,
        tip: [[g.eje_x, p.x], ["Tiempo medido (" + u.t + ")", p.tiempo_s * u.f],
               ["Valor teórico", p.valor_teorico],
               ["Cociente tiempo ÷ teórico (ns por unidad de trabajo)", p.cociente * 1e9]],
      })),
    });
  });
  const svgA = crearGrafico({
    titulo: "A · Medido y teórico", ejeX: g.eje_x, ejeY: "tiempo (" + u.t + ")", series: seriesA,
    leyenda: g.series.map((s) => ({ nombre: s.nombre, color: s.color }))
      .concat([{ nombre: "curva teórica (constante ajustada)",
        color: g.series.length === 1 ? COLOR_TEORICO : PALETA.texto2, discontinua: true }]),
  });
  destino.appendChild(bloqueGraf("Panel A · tiempo medido (línea con puntos) y curva teórica (discontinua)", svgA, g.id + "_A"));

  /* Panel B: cociente tiempo ÷ valor teórico, con la línea de la mediana. */
  const seriesB = g.series.map((s) => ({
    nombre: s.nombre, color: s.color,
    puntos: s.puntos.map((p) => ({
      x: p.x, y: p.cociente * 1e9,
      tip: [[g.eje_x, p.x], ["Tiempo ÷ teórico (ns por unidad de trabajo)", p.cociente * 1e9],
             ["Mediana de la serie (ns por unidad de trabajo)", s.mediana_cociente * 1e9]],
    })),
  }));
  g.series.forEach((s) => {
    const [mn, mx] = [s.puntos[0].x, s.puntos[s.puntos.length - 1].x];
    seriesB.push({ nombre: "mediana", color: colorTeorico(s), discontinua: true, sinPuntos: true,
      puntos: [{ x: mn, y: s.mediana_cociente * 1e9 }, { x: mx, y: s.mediana_cociente * 1e9 }] });
  });
  const svgB = crearGrafico({
    titulo: "B · Tiempo ÷ valor teórico", ejeX: g.eje_x,
    ejeY: "nanosegundos por unidad de trabajo", series: seriesB,
    leyenda: (g.series.length >= 2 ? g.series.map((s) => ({ nombre: s.nombre, color: s.color })) : [])
      .concat([{ nombre: "mediana", color: g.series.length === 1 ? COLOR_TEORICO : PALETA.texto2, discontinua: true }]),
  });
  destino.appendChild(bloqueGraf("Panel B · tiempo ÷ valor teórico; si la teoría se cumple, la línea se ve plana", svgB, g.id + "_B"));
}

function panelBarras(g, destino) {
  const W = 760, H = 320, M = { s: 54, i: 64, d: 18, f: 86 };
  const datos = g.familias;
  const anchoBarra = Math.min(110, (W - M.i - M.d) / datos.length * 0.62);
  const svg = el("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "aria-label": g.titulo });
  el("rect", { x: 0, y: 0, width: W, height: H, fill: PALETA.fondo }, svg);
  el("text", { x: 16, y: 22, "font-family": FUENTE, "font-size": 15, "font-weight": 750, fill: PALETA.texto }, svg)
    .textContent = g.titulo.split("·").pop().trim();
  el("text", { x: 16, y: 40, "font-family": FUENTE, "font-size": 11.5, "font-weight": 650, fill: PALETA.texto2 }, svg)
    .textContent = g.eje_y || "% de instancias con tamaño óptimo";
  const py = (v) => H - M.f - v / 100 * (H - M.s - M.f);
  const p = pasoBueno(100, 5);
  for (let v = 0; v <= 100; v += p) {
    el("line", { x1: M.i, y1: py(v), x2: W - M.d, y2: py(v), stroke: PALETA.borde, "stroke-opacity": 0.55 }, svg);
    el("text", { x: M.i - 8, y: py(v) + 4, "text-anchor": "end", "font-family": FUENTE_MONO, "font-size": 11.5, fill: PALETA.texto2 }, svg)
      .textContent = coma(v) + " %";
  }
  el("line", { x1: M.i, y1: H - M.f, x2: W - M.d, y2: H - M.f, stroke: PALETA.texto2, "stroke-width": 1.2 }, svg);
  el("line", { x1: M.i, y1: M.s, x2: M.i, y2: H - M.f, stroke: PALETA.texto2, "stroke-width": 1.2 }, svg);
  const paso = (W - M.i - M.d) / datos.length;
  datos.forEach((f, i) => {
    const cx = M.i + paso * (i + 0.5), color = f.nombre === "total" ? COLOR_TERCERO : COLOR_MEDIDO;
    const alto = py(0) - py(f.proporcion * 100);
    const rect = el("rect", { x: cx - anchoBarra / 2, y: py(f.proporcion * 100), width: anchoBarra, height: alto,
      fill: color, rx: 6, tabindex: "0", role: "img",
      "aria-label": f.etiqueta + ": " + coma(f.proporcion * 100) + " % óptimas" }, svg);
    agregarTip(rect, tipHTML([
      [g.eje_x, f.etiqueta], ["Instancias", f.instancias], ["Con tamaño óptimo", f.optimas],
      ["Proporción", f.proporcion * 100], ["Razón máxima voraz ÷ óptimo", f.razon_maxima],
      ["H(d) máxima", f.H_d_maxima], ["Veces que superó H(d)", f.superan_H_d]]));
    el("text", { x: cx, y: py(f.proporcion * 100) - 8, "text-anchor": "middle", "font-family": FUENTE, "font-size": 13, "font-weight": 750, fill: PALETA.texto }, svg)
      .textContent = coma(f.proporcion * 100) + " %";
    el("text", { x: cx, y: H - M.f + 20, "text-anchor": "middle", "font-family": FUENTE, "font-size": 12.5, "font-weight": 700, fill: PALETA.texto }, svg)
      .textContent = f.etiqueta;
    el("text", { x: cx, y: H - M.f + 38, "text-anchor": "middle", "font-family": FUENTE, "font-size": 11, fill: PALETA.texto3 }, svg)
      .textContent = "razón máx " + coma(f.razon_maxima) + " · H(d) " + coma(f.H_d_maxima);
    el("text", { x: cx, y: H - M.f + 53, "text-anchor": "middle", "font-family": FUENTE, "font-size": 10.5, fill: PALETA.texto3 }, svg)
      .textContent = f.instancias + " instancias";
  });
  const queOptimo = g.id.startsWith("variante1_optimas") ? "el costo óptimo" : "el tamaño óptimo";
  destino.appendChild(bloqueGraf("Proporción de instancias en que el voraz da " + queOptimo + "; bajo cada barra, la razón máxima frente a H(d)", svg, g.id));
}

function panelLineas(g, destino, extra) {
  const series = g.series.map((s) => ({
    nombre: s.nombre, color: s.color, discontinua: !!s.discontinua,
    puntos: s.puntos.map((p) => ({
      x: p.x, y: extra.escala ? extra.escala(p.y) : p.y,
      tip: extra.tip ? extra.tip(p, s) : [[g.eje_x, p.x], [s.nombre, p.y]],
    })),
  }));
  const svg = crearGrafico({ titulo: g.titulo.split("·").pop().trim(), ejeX: g.eje_x, ejeY: g.eje_y,
    series, logY: !!extra.logY, leyenda: series.map((s) => ({ nombre: s.nombre, color: s.color, discontinua: s.discontinua })) });
  destino.appendChild(bloqueGraf(extra.descripcion || g.titulo, svg, g.id));
}

/* ----------------------------- tarjetas -------------------------------- */

function chips(g) {
  let html = "";
  if (g.semilla !== null && g.semilla !== undefined)
    html += '<span class="chip">Semilla: <b>' + esc(g.semilla) + "</b></span>";
  if (html) html = '<div class="meta-grafica">' + html + "</div>";
  /* La versión del código y las rutas de los datos quedan plegadas. */
  let tecnico = "";
  if (g.version !== null && g.version !== undefined)
    tecnico += '<span class="chip">Versión del código: <b>' + esc(g.version) + "</b></span>";
  if (g.fijo !== null && g.fijo !== undefined) {
    const textoFijo = typeof g.fijo === "object"
      ? Object.keys(g.fijo).map((k) => k + " = " + coma(g.fijo[k])).join(", ")
      : String(g.fijo);
    tecnico += '<span class="chip">Fijo: <b>' + esc(textoFijo) + " fijo</b></span>";
  }
  tecnico += '<span class="chip mono">Datos: ' + esc(g.fuente) + "</span>";
  html += '<details class="plegable"><summary>Ver la versión del código y los datos usados</summary>' +
    '<div class="meta-grafica">' + tecnico + "</div></details>";
  return html;
}

function tablaDatos(filas) {
  const lista = Array.isArray(filas)
    ? filas
    : Object.keys(filas || {}).map((k) => Object.assign({ familia: k }, filas[k]));
  if (!lista.length) return '<p class="nota">Sin filas.</p>';
  const esNs = (c) => c === "cociente" || c === "tiempo_por_trabajo";
  const columnas = Object.keys(lista[0]);
  const celdas = (f) => columnas.map((c) => "<td>" + coma(esNs(c) ? f[c] * 1e9 : f[c]) + "</td>").join("");
  return '<div class="desplazable"><table class="tabla-datos"><thead><tr>' +
    columnas.map((c) => "<th>" + esc(esNs(c) ? c + " (ns por unidad de trabajo)" : c) + "</th>").join("") +
    "</tr></thead><tbody>" + lista.map((f) => "<tr>" + celdas(f) + "</tr>").join("") +
    "</tbody></table></div>";
}

function tarjetaGrafica(g) {
  const tarjeta = document.createElement("div");
  tarjeta.className = "tarjeta tarjeta-grafica";
  const h3 = document.createElement("h3");
  h3.textContent = g.titulo;
  tarjeta.appendChild(h3);
  tarjeta.insertAdjacentHTML("beforeend", chips(g));
  if (g.conclusion) tarjeta.insertAdjacentHTML("beforeend", '<p class="conclusion-grafica">' + esc(g.conclusion) + "</p>");
  const cuerpo = document.createElement("div");
  cuerpo.className = "salida-graficas";
  tarjeta.appendChild(cuerpo);

  if (!g.disponible) {
    cuerpo.innerHTML = '<div class="aviso-falta"><b>' + esc(g.mensaje || "No hay datos.") + "</b></div>";
  } else if (g.tipo === "tiempo") {
    panelesTiempo(g, cuerpo);
  } else if (g.tipo === "barras_optimas") {
    panelBarras(g, cuerpo);
  } else if (g.tipo === "perdida") {
    panelLineas(g, cuerpo, { descripcion: "Pérdida real de ahorro frente a la cota teórica, contra B; los valores están en unidades de tiempo (d_i)" });
  } else if (g.tipo === "puntos") {
    panelLineas(g, cuerpo, {});
  } else if (g.tipo === "razon") {
    panelLineas(g, cuerpo, {
      descripcion: "Peor razón medida para cada d (líneas con puntos) frente a la cota H(d) (discontinua); ninguna debe pasar por encima",
      tip: (p, s) => [["H(d)", p.x], [s.nombre, p.y]],
    });
  } else if (g.tipo === "comparacion_log") {
    const maxSeg = Math.max(...g.series.flatMap((s) => s.puntos.map((p) => p.y)));
    const u = tiempoUnidad(maxSeg);
    panelLineas(g, cuerpo, {
      logY: true,
      descripcion: "Tiempos del exacto y de la heurística con escala logarítmica (los números del eje Y son " + u.t + ")",
      escala: (y) => y * u.f,
      tip: (p) => [[g.eje_x, p.x], ["Exacto (" + u.t + ")", p.tiempo_exacto_s * u.f], ["Heurística (" + u.t + ")", p.tiempo_heuristica_s * u.f]],
    });
    g.eje_y = "tiempo (" + u.t + ", escala logarítmica)";
  }

  if (g.nota) tarjeta.insertAdjacentHTML("beforeend",
    '<details class="plegable"><summary>Ver el detalle numérico</summary><p class="nota-grafica">' + esc(g.nota) + "</p></details>");
  if (g.disponible && g.filas && (Array.isArray(g.filas) ? g.filas.length : Object.keys(g.filas).length)) {
    const detalle = document.createElement("details");
    detalle.className = "plegable";
    detalle.innerHTML = "<summary>Ver datos (tabla con todos los puntos medidos)</summary>" + tablaDatos(g.filas);
    tarjeta.appendChild(detalle);
  }
  return tarjeta;
}

/* ----------------------------- secciones ------------------------------- */

function mostrarSeccion(clave) {
  estado.parte = clave;
  document.querySelectorAll("#sel-parte .btn-parte").forEach((b) =>
    b.setAttribute("aria-pressed", String(b.dataset.parte === clave)));
  const sec = estado.datos.partes[clave];
  const caja = $("#seccion");
  caja.innerHTML = "";
  const titulo = document.createElement("h2");
  titulo.textContent = sec.titulo;
  caja.appendChild(titulo);
  if (sec.mensaje && !sec.disponible) {
    caja.insertAdjacentHTML("beforeend", '<div class="aviso-sin-datos"><b>' + esc(sec.titulo) + "</b>" + esc(sec.mensaje) + "</div>");
  } else if (sec.mensaje) {
    caja.insertAdjacentHTML("beforeend", '<div class="aviso-falta">' + esc(sec.mensaje) + "</div>");
  }
  Object.values(sec.graficas || {}).forEach((g) => caja.appendChild(tarjetaGrafica(g)));
}

function construirSelector() {
  const caja = $("#sel-parte");
  caja.innerHTML = "";
  ORDEN.forEach(([clave, etiqueta]) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "btn-parte";
    b.dataset.parte = clave;
    b.textContent = etiqueta;
    b.addEventListener("click", () => mostrarSeccion(clave));
    caja.appendChild(b);
  });
}

async function cargar() {
  $("#direccion").textContent = location.host || "127.0.0.1";
  construirSelector();
  let datos;
  try {
    datos = await (await fetch("/api/graficas")).json();
  } catch (e) {
    $("#seccion").innerHTML = '<div class="aviso-falta">No se pudo contactar el servidor local. ¿Sigue corriendo?</div>';
    return;
  }
  estado.datos = datos;
  const primera = ORDEN.find(([k]) => datos.partes[k].disponible);
  mostrarSeccion(primera ? primera[0] : "parte1");
}

cargar();
