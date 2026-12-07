"use strict";

/* Visor de las Variantes 3 (/paralelo) y 4 (/cruces): la página /cruces marca <body data-variante="4">. Toda la lógica del problema vive en src/aceleracion/variante3_paralelo,
   invocada desde el servidor local: aquí solo se pide el análisis y se dibuja el grafo y el paso a paso. */

const $ = (sel) => document.querySelector(sel);
const CRUCES = document.body.dataset.variante === "4";
const API = CRUCES ? "/api/cruces/" : "/api/paralelo/";

const estado = { res: null, vista: "heuristica", cuadros: [], pos: 0, temporizador: null };

/* Los nombres vienen del archivo y se insertan como HTML: se escapan siempre. */
function esc(texto) {
  return String(texto).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

const nombre = (i) => esc(estado.res.ids[i - 1]);
const lista = (etapas, sep) => (etapas.length ? etapas.map(nombre).join(sep || ", ") : "ninguna");
const costoDe = (etapas) => etapas.reduce((a, i) => a + estado.res.c[i - 1], 0);
const tiempo = (s) => (s < 1 ? (s * 1000).toFixed(3) + " ms" : s.toFixed(2) + " s").replace(".", ",");

/* ------------------------- cargar el caso ------------------------------ */

async function analizar(texto, nombreCaso) {
  $("#banner-error").classList.add("oculto");
  TipoCaso.limpiarAvisos("#avisos-tipo");
  const tipo = TipoCaso.detectar(texto);
  if (tipo && tipo.conjunto && !tipo.aceleracion) {
    /* Solo trae el presupuesto conjunto (Variante 2): la Variante 3 no aplica y no se manda el pedido. */
    TipoCaso.guardarCasoEnSesion(texto, nombreCaso);
    TipoCaso.aviso("#avisos-tipo", {
      texto: "Este caso usa un solo presupuesto para auditar y acelerar (Variante 2).",
      href: "/conjunto?caso=sesion",
      enlace: "Ábrelo en «Un presupuesto para todo»",
      detalle: "El archivo trae parametros.presupuesto_conjunto_aceleracion_y_auditoria y no trae " +
        "parametros.presupuesto_aceleracion_B; esta página resuelve la Variante 3, que necesita este último.",
    });
    $("#salida").classList.add("oculto");
    $("#vacio").classList.remove("oculto");
    $("#panel-resultado").scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }
  if (!CRUCES && tipo && tipo.cruces) {
    TipoCaso.guardarCasoEnSesion(texto, nombreCaso);
    TipoCaso.aviso("#avisos-tipo", { texto: "Este caso tiene ramas que se cruzan (Variante 4).",
      href: "/cruces?caso=sesion", enlace: "Ábrelo en la página de la Variante 4" });
  }
  $("#calculando").classList.remove("oculto");
  $("#calculando").scrollIntoView({ behavior: "smooth", block: "center" });
  let respuesta, datos;
  try {
    respuesta = await fetch(API + "resolver", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto: texto, nombre: nombreCaso }),
    });
    datos = await respuesta.json();
  } catch (e) {
    mostrarError("No se pudo contactar el servidor local. ¿Sigue corriendo?");
    return;
  } finally {
    $("#calculando").classList.add("oculto");
  }
  if (!respuesta.ok) {
    mostrarError(datos.error || "Error desconocido del servidor.");
    return;
  }
  estado.res = datos;
  $("#vacio").classList.add("oculto");
  $("#salida").classList.remove("oculto");
  const cuantos = (k, uno, varios) => k + " " + (k === 1 ? uno : varios);
  $("#subtitulo-caso").textContent = (datos.nombre === "caso" ? "Tu caso" : "Caso " + datos.nombre) + ": " + cuantos(datos.n, "etapa", "etapas") + ", " +
    cuantos(datos.m, "conexión de orden", "conexiones de orden") + ", presupuesto B = " + datos.B;
  $("#evidencia").textContent = datos.evidencia;
  document.querySelector('[data-vista="exacto"]').disabled = !datos.exacto;
  dibujarResumen();
  if (CRUCES) dibujarCruces();
  cambiarVista("heuristica");
  $("#panel-resultado").scrollIntoView({ behavior: "smooth", block: "start" });
}

function mostrarError(mensaje) {
  detener();
  $("#mensaje-error").textContent = mensaje;
  $("#banner-error").classList.remove("oculto");
  $("#salida").classList.add("oculto");
  $("#vacio").classList.remove("oculto");
  $("#banner-error").scrollIntoView({ behavior: "smooth", block: "center" });
}

function leerArchivo(archivo) {
  TipoCaso.limpiarAvisos("#avisos-tipo");
  if (!archivo) return;
  const lector = new FileReader();
  lector.onload = () => {
    $("#entrada-texto").value = lector.result;
    analizar(lector.result, archivo.name.replace(/\.json$/i, ""));
  };
  lector.readAsText(archivo);
}

async function cargarEjemplos() {
  const caja = $("#ejemplos");
  try {
    const datos = await (await fetch(API + "ejemplos")).json();
    caja.innerHTML = "";
    datos.ejemplos.forEach((e) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "ejemplo";
      boton.innerHTML = "<b>" + esc(e.titulo) + "</b><span>" + esc(e.descripcion) + "</span>";
      boton.addEventListener("click", () => {
        $("#entrada-texto").value = e.texto;
        analizar(e.texto, e.nombre);
      });
      caja.appendChild(boton);
    });
  } catch (err) {
    caja.innerHTML = '<span class="nota">No se pudieron cargar los ejemplos.</span>';
  }
}

/* ------------------------- tarjetas de resultado ----------------------- */

function tarjeta(clave, valor, pie, clase) {
  return '<div class="stat ' + (clase || "") + '"><span class="clave">' + clave + '</span><span class="grande">' +
    valor + '</span><span class="pie">' + pie + "</span></div>";
}

function dibujarResumen() {
  const r = estado.res, h = r.heuristica, x = r.exacto;
  const solucion = (s) => "Acelera " + lista(s.aceleradas) + " · costo " + s.costo + " de " + r.B +
    " · " + tiempo(s.tiempo_s) + (s.valida ? "" : " · COMPROBACIÓN FALLIDA");
  const mejor = x || h;
  let html = '<p class="respuesta"><b>Respuesta:</b> sin gastar nada el proceso dura ' + r.duracion_original + ". " +
    (x ? "Lo mejor posible es que dure " + x.duracion + (x.aceleradas.length ? ", acelerando " + lista(x.aceleradas) : "") + ". "
      : "Con tantas etapas no se puede comprobar el mejor resultado posible. ") +
    (!x ? "El método rápido lo deja en " + mejor.duracion + "."
      : h.duracion === x.duracion ? "El método rápido también lo consigue." : "El método rápido se queda en " + h.duracion + ".") + "</p>";
  html += tarjeta("Sin acelerar", r.duracion_original, "Duración del camino más largo (ruta crítica)");
  html += tarjeta("Método rápido (heurística)", h.duracion, solucion(h));
  if (x) {
    const brecha = h.duracion - x.duracion;
    html += tarjeta("Mejor posible (prueba todo)", x.duracion, solucion(x), "destacada");
    html += tarjeta("Diferencia con el mejor posible", brecha, brecha === 0 ? "En este caso el método rápido llega al mejor resultado (no siempre pasa)"
      : "El método rápido termina " + brecha + (brecha === 1 ? " unidad" : " unidades") + " por encima");
  } else {
    html += tarjeta("Mejor posible (prueba todo)", "—", "No se corre: " + r.n + " etapas superan el límite de " + r.limite_exacto);
  }
  $("#resumen").innerHTML = html;
}

/* ------------------------- Variante 4: una sola ruta y todas las rutas -- */

function dibujarCruces() {
  const r = estado.res, m = r.mochila, de_mas = m.duracion - m.promete;
  let html = '<p class="respuesta">Si se mira <b>solo la ruta ' + lista(m.ruta, " → ") + "</b> y se resuelve como en la Parte 1 " +
    "(acelerando " + lista(m.aceleradas) + ", costo " + m.costo + " de " + r.B + "), esa ruta queda en <b>" + m.promete + "</b>. " +
    (de_mas > 0 ? "Pero el proceso completo dura <b>" + m.duracion + "</b>: ahora la ruta más larga es " + lista(m.ruta_critica, " → ") + "."
      : "El proceso completo también dura " + m.duracion + ": en este caso ninguna otra ruta quedó más larga.") +
    (r.exacto ? " Lo mejor posible es " + r.exacto.duracion + "." : "") + "</p>";
  if (r.rutas.filas) {
    html += '<p class="nota">Duración de cada una de las ' + r.rutas.total + " rutas según lo que se acelere. El proceso dura lo que diga la fila más alta.</p>" +
      '<div class="desplazable"><table class="tabla-cmp"><thead><tr><th>Ruta</th>' + r.rutas.columnas.map((c) => "<th>" + esc(c) + "</th>").join("") + "</tr></thead><tbody>";
    const maximos = r.rutas.columnas.map((_, k) => Math.max(...r.rutas.filas.map((f) => f.duraciones[k])));
    html += r.rutas.filas.map((f) => "<tr><td>" + lista(f.ruta, " → ") + "</td>" +
      f.duraciones.map((v, k) => "<td>" + (v === maximos[k] ? "<b>" + v + "</b>" : v) + "</td>").join("") + "</tr>").join("");
    html += '<tr class="fila-elegida"><td>Duración del proceso</td>' + maximos.map((v) => "<td><b>" + v + "</b></td>").join("") + "</tr></tbody></table></div>";
  } else {
    html += '<p class="nota">Hay ' + r.rutas.total + " rutas: son demasiadas para listarlas.</p>";
  }
  $("#cruces").innerHTML = html;
}

/* ------------------------- cuadros del paso a paso --------------------- */

/* Por qué se elige esa etapa; si hay empate en d / c se dice qué lo decidió: el ahorro d o el número. */
function motivo(p) {
  const r = estado.res, e = p.etapa - 1;
  const empatadas = p.candidatas.filter((i) => i !== p.etapa && r.d[i - 1] * r.c[e] === r.d[e] * r.c[i - 1]);
  if (!empatadas.length) return "se elige " + nombre(p.etapa) + ": es la que más ahorra por unidad de costo entre las que se pueden pagar.";
  const grupo = [p.etapa].concat(empatadas).map(nombre);
  const porAhorro = empatadas.every((i) => r.d[i - 1] < r.d[e]);
  return "empatan " + grupo.slice(0, -1).join(", ") + " y " + grupo[grupo.length - 1] + " en ahorro por unidad de costo; se elige " + nombre(p.etapa) +
    (porAhorro ? " porque es la que más tiempo ahorra." : " por tener el número menor entre las que más tiempo ahorran.");
}

function cuadrosDeLaHeuristica() {
  const r = estado.res;
  const cuadros = [{
    titulo: "Inicio", aceleradas: [], ruta: r.ruta_original, duracion: r.duracion_original, candidatas: [], elegida: 0,
    frase: "Sin acelerar nada, el proceso dura " + r.duracion_original + ". Tenemos " + r.B + " de presupuesto.",
  }];
  const aceleradas = [];
  r.pasos.forEach((p, k) => {
    const filas = p.candidatas.map((i) => {
      const c = r.c[i - 1], d = r.d[i - 1];
      return "<tr" + (i === p.etapa ? ' class="fila-elegida"' : "") + "><td>" + nombre(i) + "</td><td>" + d +
        "</td><td>" + c + "</td><td>" + (c === 0 ? "∞" : (d / c).toFixed(3).replace(".", ",")) + "</td></tr>";
    }).join("");
    cuadros.push({
      titulo: "Paso " + (k + 1) + " · elegir", aceleradas: aceleradas.slice(), ruta: p.ruta, duracion: p.duracion_antes,
      candidatas: p.candidatas, elegida: p.etapa,
      frase: "En la ruta crítica " + lista(p.ruta, " → ") + " " + motivo(p),
      detalle: '<table class="tabla-cmp"><thead><tr><th>Candidata</th><th>Ahorra (d)</th><th>Cuesta (c)</th><th>Ahorro por unidad de costo (d / c)</th></tr></thead><tbody>' +
        filas + "</tbody></table><p>Si dos empatan en d / c, gana la que más ahorra (d); si también empatan, la de menor número.</p>",
    });
    aceleradas.push(p.etapa);
    const siguiente = r.pasos[k + 1];
    const baja = p.duracion_antes - p.duracion_despues;
    cuadros.push({
      titulo: "Paso " + (k + 1) + " · volver a medir", aceleradas: aceleradas.slice(),
      ruta: siguiente ? siguiente.ruta : r.heuristica.ruta, duracion: p.duracion_despues, candidatas: [], elegida: p.etapa,
      frase: "Se acelera " + nombre(p.etapa) + " y queda " + p.restante + " de presupuesto. " + (baja > 0
        ? "La duración baja de " + p.duracion_antes + " a " + p.duracion_despues + "."
        : "La duración NO baja (sigue en " + p.duracion_despues + "): hay otra ruta igual de larga que no pasa por esa etapa."),
    });
  });
  const x = r.exacto;
  cuadros.push({
    titulo: "Fin", aceleradas: r.heuristica.aceleradas, ruta: r.heuristica.ruta, duracion: r.heuristica.duracion,
    candidatas: [], elegida: 0,
    frase: "Ninguna etapa de la ruta crítica sirve y se puede pagar. El método rápido termina en " + r.heuristica.duracion + "." +
      (x ? (x.duracion < r.heuristica.duracion ? " Lo mejor posible era " + x.duracion + "." : " Es el mejor resultado posible.") : ""),
  });
  return cuadros;
}

function cuadroActual() {
  const r = estado.res;
  if (estado.vista === "heuristica") return estado.cuadros[estado.pos];
  if (estado.vista === "original") {
    return { aceleradas: [], ruta: r.ruta_original, duracion: r.duracion_original, candidatas: [], elegida: 0,
      frase: "Así dura el proceso sin gastar nada: " + r.duracion_original + ", por la ruta " + lista(r.ruta_original, " → ") + "." };
  }
  if (estado.vista === "mochila") {
    const m = r.mochila;
    return { aceleradas: m.aceleradas, ruta: m.ruta_critica, duracion: m.duracion, candidatas: [], elegida: 0,
      frase: "Mirando una sola ruta se acelera " + lista(m.aceleradas) + ". Prometía " + m.promete + " y el proceso dura " + m.duracion + "." };
  }
  const x = r.exacto;
  return { aceleradas: x.aceleradas, ruta: x.ruta, duracion: x.duracion, candidatas: [], elegida: 0,
    frase: "La mejor combinación acelera " + lista(x.aceleradas) + " y el proceso dura " + x.duracion +
      ". Se halló probando todas las combinaciones." };
}

/* ------------------------- dibujo del grafo ---------------------------- */

const ANCHO = 140, ALTO = 70, SEP_X = 54, SEP_Y = 26, MARGEN = 20;

function posiciones() {
  /* Una columna por nivel de precedencia; cada columna se centra en vertical. */
  const r = estado.res, columnas = [];
  r.columnas.forEach((col, k) => { (columnas[col] = columnas[col] || []).push(k + 1); });
  const filas = Math.max(...columnas.map((c) => c.length));
  const alto = MARGEN * 2 + filas * ALTO + (filas - 1) * SEP_Y;
  const pos = [];
  columnas.forEach((etapas, col) => {
    const altoColumna = etapas.length * ALTO + (etapas.length - 1) * SEP_Y;
    etapas.forEach((i, fila) => {
      pos[i] = { x: MARGEN + col * (ANCHO + SEP_X), y: (alto - altoColumna) / 2 + fila * (ALTO + SEP_Y) };
    });
  });
  return { pos: pos, ancho: MARGEN * 2 + columnas.length * ANCHO + (columnas.length - 1) * SEP_X, alto: alto };
}

function dibujarGrafo(cuadro) {
  const r = estado.res, { pos, ancho, alto } = posiciones();
  const enRuta = new Set(cuadro.ruta), aceleradas = new Set(cuadro.aceleradas), candidatas = new Set(cuadro.candidatas);
  const tramos = new Set(cuadro.ruta.slice(1).map((v, k) => cuadro.ruta[k] + ">" + v));
  const punta = (id, clase) => '<marker id="' + id + '" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" ' +
    'markerUnits="userSpaceOnUse" orient="auto"><path class="punta ' + clase + '" d="M0 0L10 5L0 10z"/></marker>';
  let svg = '<svg width="' + ancho + '" height="' + alto + '" viewBox="0 0 ' + ancho + " " + alto +
    '" role="img" aria-label="Grafo de etapas. Duración ' + cuadro.duracion + '"><defs>' + punta("punta", "") +
    punta("punta-critica", "critica") + "</defs>";
  /* Las aristas de la ruta crítica se dibujan al final para que queden encima. */
  const orden = r.aristas.slice().sort((a, b) => tramos.has(a.join(">")) - tramos.has(b.join(">")));
  orden.forEach(([u, v]) => {
    const critica = tramos.has(u + ">" + v);
    const x1 = pos[u].x + ANCHO, y1 = pos[u].y + ALTO / 2, x2 = pos[v].x, y2 = pos[v].y + ALTO / 2;
    /* Una arista que salta columnas se arquea para no quedar escondida detrás de las cajas. */
    const salto = r.columnas[v - 1] - r.columnas[u - 1] > 1 ? -(ALTO / 2 + SEP_Y / 2) : 0;
    const medio = (x2 - x1) / 2;
    svg += '<path class="arista ' + (critica ? "critica" : "") + '" marker-end="url(#' + (critica ? "punta-critica" : "punta") +
      ')" d="M' + x1 + " " + y1 + " C" + (x1 + medio) + " " + (y1 + salto) + " " + (x2 - medio) + " " + (y2 + salto) +
      " " + x2 + " " + y2 + '"/>';
  });
  for (let i = 1; i <= r.n; i++) {
    const acelerada = aceleradas.has(i);
    const clases = ["nodo", acelerada ? "acelerada" : "", enRuta.has(i) ? "critica" : "",
      candidatas.has(i) ? "candidata" : "", cuadro.elegida === i ? "elegida" : ""].join(" ");
    const duracion = r.t[i - 1] - (acelerada ? r.d[i - 1] : 0);
    const cx = pos[i].x + ANCHO / 2, y = pos[i].y;
    svg += '<g class="' + clases + '"><rect x="' + pos[i].x + '" y="' + y + '" width="' + ANCHO + '" height="' + ALTO + '" rx="12"/>' +
      '<text class="id" x="' + cx + '" y="' + (y + 18) + '">' + nombre(i) + (acelerada ? " · acelerada" : "") + "</text>" +
      '<text class="dur" x="' + cx + '" y="' + (y + 43) + '">' + duracion + "</text>" +
      '<text class="cd" x="' + cx + '" y="' + (y + 60) + '">cuesta ' + r.c[i - 1] + " · ahorra " + r.d[i - 1] + "</text></g>";
  }
  $("#grafo").innerHTML = svg + "</svg>";
  const zonaGrafo = $("#grafo");
  $("#aviso-deslizar").classList.toggle("oculto",
    zonaGrafo.scrollWidth <= zonaGrafo.clientWidth && zonaGrafo.scrollHeight <= zonaGrafo.clientHeight);
}

/* ------------------------- vistas y controles -------------------------- */

function dibujar() {
  const cuadro = cuadroActual();
  const esPaso = estado.vista === "heuristica";
  $("#reproductor").classList.toggle("oculto", !esPaso);
  if (esPaso) {
    $("#titulo-paso").textContent = cuadro.titulo + "  (" + (estado.pos + 1) + " de " + estado.cuadros.length + ")";
    $("#slider-paso").max = estado.cuadros.length - 1;
    $("#slider-paso").value = estado.pos;
  }
  $("#frase").innerHTML = cuadro.frase;
  $("#detalle").innerHTML = cuadro.detalle || "";
  $("#detalle").classList.toggle("oculto", !cuadro.detalle);
  $("#medida-duracion").textContent = cuadro.duracion;
  $("#medida-costo").textContent = costoDe(cuadro.aceleradas) + " de " + estado.res.B;
  dibujarGrafo(cuadro);
}

function cambiarVista(vista) {
  detener();
  estado.vista = vista;
  estado.pos = 0;
  estado.cuadros = cuadrosDeLaHeuristica();
  document.querySelectorAll("[data-vista]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.vista === vista)));
  dibujar();
}

function ir(pos) {
  estado.pos = Math.max(0, Math.min(estado.cuadros.length - 1, pos));
  dibujar();
}

function detener() {
  clearInterval(estado.temporizador);
  estado.temporizador = null;
  $("#btn-auto").textContent = "Reproducir";
}

function alternarReproduccion() {
  if (estado.temporizador) { detener(); return; }
  if (estado.pos === estado.cuadros.length - 1) ir(0);
  $("#btn-auto").textContent = "Pausar";
  estado.temporizador = setInterval(() => {
    ir(estado.pos + 1);
    if (estado.pos === estado.cuadros.length - 1) detener();
  }, 2200);
}

const mover = (pos) => { detener(); ir(pos); };

$("#direccion").textContent = location.host || "127.0.0.1";
$("#btn-inicio").addEventListener("click", () => mover(0));
$("#btn-anterior").addEventListener("click", () => mover(estado.pos - 1));
$("#btn-siguiente").addEventListener("click", () => mover(estado.pos + 1));
$("#btn-final").addEventListener("click", () => mover(estado.cuadros.length - 1));
$("#btn-auto").addEventListener("click", alternarReproduccion);
$("#slider-paso").addEventListener("input", (e) => mover(Number(e.target.value)));
document.querySelectorAll("[data-vista]").forEach((b) => b.addEventListener("click", () => cambiarVista(b.dataset.vista)));
document.addEventListener("keydown", (e) => {
  if (!estado.res || estado.vista !== "heuristica" || /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
  if (e.key === "ArrowLeft") mover(estado.pos - 1);
  if (e.key === "ArrowRight") mover(estado.pos + 1);
});
$("#btn-texto").addEventListener("click", () => analizar($("#entrada-texto").value, "caso_texto"));
$("#entrada-archivo").addEventListener("change", (e) => { leerArchivo(e.target.files[0]); e.target.value = ""; });
const zona = $("#zona-archivo");
zona.addEventListener("dragover", (e) => { e.preventDefault(); zona.classList.add("arrastrando"); });
zona.addEventListener("dragleave", () => zona.classList.remove("arrastrando"));
zona.addEventListener("drop", (e) => {
  e.preventDefault();
  zona.classList.remove("arrastrando");
  leerArchivo(e.dataTransfer.files[0]);
});
cargarEjemplos();

/* El caso puede venir de otra página (?caso=sesion) o de «Pruebas aleatorias» (?caso=NOMBRE). */
TipoCaso.casoDeLaDireccion((texto, nombre) => {
  $("#entrada-texto").value = texto;
  analizar(texto, nombre);
}, mostrarError);
