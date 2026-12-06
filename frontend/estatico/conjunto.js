"use strict";

/* Visor de la Variante 2 (presupuesto conjunto). Toda la lógica del problema vive en src/aceleracion
   (variante2.py), invocada desde el servidor local: aquí solo se pide el análisis y se dibuja la
   respuesta, el paso a paso y la comparación con el método rápido. */

const $ = (sel) => document.querySelector(sel);

const estado = { res: null, version: "completas" };

/* Los nombres vienen del archivo y se insertan como HTML: se escapan siempre. */
function esc(texto) {
  return String(texto).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* Enteros sin decimales; decimales con coma y sin ceros de más. */
function num(x) {
  if (x === null || x === undefined) return "—";
  const v = Number(x);
  if (Number.isInteger(v)) return String(v);
  return String(Math.round(v * 100) / 100).replace(".", ",");
}

const tiempo = (s) => (s < 1 ? (s * 1000).toFixed(3) + " ms" : s.toFixed(2) + " s").replace(".", ",");

/* ------------------------- cargar el caso ------------------------------ */

async function analizar(texto, nombreCaso) {
  $("#banner-error").classList.add("oculto");
  TipoCaso.limpiarAvisos("#avisos-tipo");
  const tipo = TipoCaso.detectar(texto);
  if (!tipo) {
    /* Texto ilegible: no es JSON. Se muestra el banner de error, sin enlaces a otras páginas
       y sin abrir ningún caso anterior de la sesión. */
    mostrarError("El archivo no es JSON con el formato de la profesora, así que esta página no puede leerlo.", "No se pudo leer el caso");
    return;
  }
  if (!tipo.conjunto) {
    /* No trae el presupuesto conjunto: esta página no es la que corresponde y no se manda el pedido. */
    const aAuditoria = tipo.ponderada;
    const aParalelo = tipo.flujoNoCadena;
    TipoCaso.guardarCasoEnSesion(texto, nombreCaso);
    TipoCaso.aviso("#avisos-tipo", {
      texto: aAuditoria
        ? "Este caso es de auditoría con costos: se analiza en la página de auditoría."
        : aParalelo
        ? "Este archivo tiene etapas en paralelo y no trae un presupuesto compartido: se analiza en la página de etapas en paralelo."
        : "Este archivo no trae un presupuesto compartido para auditar y acelerar: se analiza en la Parte 1, con su propio presupuesto.",
      href: aAuditoria ? "/auditoria?caso=sesion" : aParalelo ? "/paralelo?caso=sesion" : "/aceleracion?caso=sesion",
      enlace: aAuditoria ? "Ábrelo en «¿Qué conviene auditar?»" : aParalelo ? "Ábrelo en «¿Y si hay caminos en paralelo?»" : "Ábrelo en «¿Qué conviene acelerar?»",
      detalle: "El archivo no trae parametros.presupuesto_conjunto_aceleracion_y_auditoria, que es lo que resuelve esta página (Variante 2).",
    });
    $("#salida").classList.add("oculto");
    $("#vacio").classList.remove("oculto");
    $("#panel-resultado").scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }
  $("#calculando").classList.remove("oculto");
  let respuesta, datos;
  try {
    respuesta = await fetch("/api/conjunto/resolver", {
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
  estado.version = "completas";
  $("#vacio").classList.add("oculto");
  $("#salida").classList.remove("oculto");
  $("#subtitulo-caso").textContent = "Caso " + datos.nombre + " · " + (datos.n === 1 ? "1 etapa" : datos.n + " etapas") + ", " +
    (datos.r === 1 ? "1 categoría de riesgo" : datos.r + " categorías de riesgo") + ", presupuesto B = " + datos.B;
  dibujar();
  $("#panel-resultado").scrollIntoView({ behavior: "smooth", block: "start" });
}

function mostrarError(mensaje, titulo) {
  $("#titulo-error").textContent = titulo || "No pudimos analizar el caso";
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
    const datos = await (await fetch("/api/conjunto/ejemplos")).json();
    caja.innerHTML = "";
    if (!datos.ejemplos.length) {
      caja.innerHTML = '<span class="nota">No hay ejemplos disponibles en este equipo.</span>';
      return;
    }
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

/* ------------------------- dibujo del resultado ------------------------ */

function versionActual() {
  const r = estado.res;
  return estado.version === "parciales" && r.parciales ? r.parciales : r;
}

function tarjeta(clave, valor, pie, clase) {
  return '<div class="stat ' + (clase || "") + '"><span class="clave">' + clave + '</span><span class="grande">' +
    valor + '</span><span class="pie">' + pie + "</span></div>";
}

function dibujarSinSolucion(v) {
  $("#con-solucion").classList.add("oculto");
  const caja = $("#sin-solucion");
  caja.classList.remove("oculto");
  const motivo = String(v.motivo_sin_solucion || "");
  let html = "<h3>No hay solución</h3><p>" + esc(motivo.charAt(0).toUpperCase() + motivo.slice(1)) + "</p>";
  if (v.a_estrella !== null && v.a_estrella !== undefined) {
    html += "<p>El costo mínimo de auditoría es <b>a* = " + num(v.a_estrella) +
      "</b> y el presupuesto es <b>B = " + v.B + "</b>. " +
      "Sube el presupuesto o baja los costos de auditoría.</p>";
  } else {
    html += "<p>Ninguna combinación de interacciones cubre todas las categorías de riesgo: no existe una auditoría " +
      "posible y, por lo tanto, no hay solución.</p>";
  }
  if (v.costo_voraz !== null && v.costo_voraz !== undefined) {
    html += "<p class='nota'>Tampoco ayuda el método rápido: su auditoría costaría " + num(v.costo_voraz) + ".</p>";
  }
  caja.innerHTML = html;
}

function dibujarBarra(v) {
  const B = Number(v.B);
  const partes = [
    { clase: "seg-aud", titulo: "Costo de revisar (a*)", valor: v.a_estrella },
    { clase: "seg-acel", titulo: "Aceleración", valor: v.costo_aceleracion },
    { clase: "seg-sobra", titulo: "Sin usar", valor: B - v.a_estrella - v.costo_aceleracion },
  ];
  if (B <= 0) {
    $("#barra-presupuesto").innerHTML = '<p class="nota">El presupuesto B es 0: no hay nada que repartir.</p>';
    $("#leyenda-barra").textContent = "";
    return;
  }
  let html = "";
  partes.forEach((p) => {
    const ancho = Math.max(0, (p.valor / B) * 100);
    if (ancho <= 0) return;
    html += '<div class="segmento ' + p.clase + '" style="flex: ' + ancho + ' 1 0" title="' + esc(p.titulo) + ": " + num(p.valor) + '">' +
      '<span class="titulo">' + p.titulo + '</span><span class="valor">' + num(p.valor) + "</span></div>";
  });
  $("#barra-presupuesto").innerHTML = html;
  $("#leyenda-barra").innerHTML = partes.map((p) =>
    "<span><b>" + p.titulo + ":</b> " + num(p.valor) + " de " + B + "</span>").join(" · ");
}

function dibujarAuditoria(v) {
  const items = v.J_optimo.map((k) => {
    const o = v.opciones[k - 1];
    return '<li class="item-aud">' + esc(o.etiqueta) + " — costo " + num(o.costo) + "</li>";
  }).join("");
  $("#auditoria").innerHTML = "<p>Para cubrir " + (v.r === 1 ? "la única categoría de riesgo" : "las " + v.r + " categorías de riesgo") + " se auditan " +
    v.J_optimo.length + (v.J_optimo.length === 1 ? " interacción" : " interacciones") +
    ", al menor costo posible: <b>a* = " + num(v.a_estrella) + "</b>, el costo mínimo de revisar los riesgos (hallado con " + esc(v.metodo_a_estrella) + ").</p>" +
    '<ul class="lista-auditoria">' + items + "</ul>";
}

function dibujarDecisiones(v) {
  if (!v.decisiones) {
    $("#decisiones").innerHTML = '<p class="nota">La tabla de decisiones es demasiado grande para mostrarla aquí; queda en la evidencia de texto.</p>';
    return;
  }
  const filas = v.decisiones.map((dc) =>
    "<tr" + (dc.acelerada ? ' class="fila-elegida"' : "") + "><td>" + esc(v.ids[dc.i - 1]) + "</td><td>" +
    (dc.acelerada ? "<b>Sí</b> — cuesta " + v.c[dc.i - 1] + " y ahorra " + v.d[dc.i - 1] : "No") +
    "</td><td>" + dc.b + "</td><td>" + dc.b_despues + "</td></tr>").join("");
  $("#decisiones").innerHTML =
    "<p>Con los <b>" + v.B_restante + "</b> que sobran tras la auditoría, la programación dinámica decide etapa por etapa " +
    "si conviene acelerar. La tabla se recorre de la última etapa hacia la primera; en cada fila queda el presupuesto " +
    "disponible antes y después de la decisión.</p>" +
    '<div style="overflow-x:auto"><table class="tabla-cmp"><thead><tr><th>Etapa</th><th>¿Se acelera?</th>' +
    "<th>Presupuesto antes</th><th>Presupuesto después</th></tr></thead><tbody>" + filas + "</tbody></table></div>";
}

function dibujarVoraz(v) {
  let html;
  if (!v.hay_solucion_voraz) {
    html = "<p>El método rápido gasta <b>" + num(v.costo_voraz) + "</b> en auditoría, más de lo que permite el " +
      "presupuesto B = " + v.B + ": <b>no cabe</b> y no quedaría nada para acelerar.</p>";
  } else {
    html = "<p>En auditoría, el método rápido gasta <b>" + num(v.costo_voraz) + "</b>, contra <b>a* = " + num(v.a_estrella) +
      "</b> de la más barata. Le quedan " + num(v.B_restante_voraz) + " para acelerar (contra " + num(v.B_restante) +
      ") y así el proceso ahorra " + num(v.ahorro_con_voraz) + " de tiempo.</p>";
    if (v.perdida_real > 0) {
      html += "<p>Ahorro perdido por auditar con el método rápido: <b>" + num(v.perdida_real) + "</b> (pérdida real). " +
        "Lo máximo que se garantiza perder en este caso es <b>" + num(v.perdida_maxima) + "</b>.</p>";
    } else {
      html += "<p>En este caso el método rápido no pierde ahorro (<b>0</b>), pero eso no está garantizado en general: " +
        "solo se garantiza que la pérdida no pasa de <b>" + num(v.perdida_maxima) + "</b>.</p>";
    }
  }
  html += "<p class='nota'>El método rápido (voraz) no garantiza la auditoría más barata: a lo sumo gasta " +
    num(v.gasto_maximo_voraz) + " (H(d) · a*, con H(d) = " + num(v.cota_Hd) + " en este caso).</p>";
  $("#voraz").innerHTML = html;
}

function dibujarTabla(v) {
  const detalle = document.getElementById("detalle-tabla-dp");
  if (!v.tabla_dp) {
    detalle.classList.add("oculto");
    return;
  }
  detalle.classList.remove("oculto");
  const camino = new Set((v.decisiones || []).map((dc) => dc.i + "," + dc.b));
  const B = v.tabla_dp[0].length - 1;
  let html = "<p class='nota'>Cada celda DP[i][b] es el mayor ahorro con las primeras i etapas y b de presupuesto. " +
    "La respuesta está en la esquina inferior derecha; las celdas del camino de la solución van resaltadas.</p>";
  html += '<div class="desplazable"><table class="tabla-dp"><thead><tr><th>i \\ b</th>';
  for (let b = 0; b <= B; b++) html += "<th>" + b + "</th>";
  html += "</tr></thead><tbody>";
  v.tabla_dp.forEach((fila, i) => {
    html += "<tr><th>" + i + "</th>" + fila.map((x, b) =>
      "<td" + (camino.has(i + "," + b) ? ' class="camino"' : "") + ">" + x + "</td>").join("") + "</tr>";
  });
  $("#tabla-dp").innerHTML = html + "</tbody></table></div>";
}

function dibujar() {
  const r = estado.res, v = versionActual();
  $("#barra-version").classList.toggle("oculto", !r.parciales);
  document.querySelectorAll("[data-version]").forEach((b) =>
    b.setAttribute("aria-pressed", String(b.dataset.version === estado.version)));
  $("#nombre-version").textContent = v.version;
  if (!v.hay_solucion) {
    dibujarSinSolucion(v);
    return;
  }
  $("#sin-solucion").classList.add("oculto");
  $("#con-solucion").classList.remove("oculto");
  const acel = v.aceleradas.length ? v.aceleradas.map((i) => esc(v.ids[i - 1])).join(", ") : "ninguna";
  const sinUsar = v.B_restante - v.costo_aceleracion;
  const respuesta = "<b>Respuesta:</b> se gastan " + num(v.a_estrella) + " en revisar los riesgos y " +
    num(v.costo_aceleracion) + " en acelerar; el proceso pasa de durar " + num(v.duracion_original) +
    " a " + num(v.duracion_final) + ".";
  let html = tarjeta("Presupuesto B", num(v.B), "el único presupuesto, para auditar y para acelerar");
  html += tarjeta("Costo de revisar los riesgos (a*)", num(v.a_estrella), "lo más barato que cubre todos los riesgos · " + esc(v.metodo_a_estrella));
  html += tarjeta("Sobra para acelerar", num(v.B_restante), "lo que sobra tras revisar (B − a*), lo que se lleva la programación dinámica");
  html += tarjeta("Etapas aceleradas", acel, "costo " + v.costo_aceleracion + " de " + num(v.B_restante) +
    (sinUsar > 0 ? " · sobran " + sinUsar + " sin usar" : ""));
  html += tarjeta("Duración", v.duracion_original + " → " + v.duracion_final,
    "se ahorran " + v.ahorro + " de tiempo · " + tiempo(v.tiempo_s), "destacada");
  $("#resumen").innerHTML = '<p class="respuesta">' + respuesta + "</p>" + html;
  dibujarBarra(v);
  dibujarAuditoria(v);
  dibujarDecisiones(v);
  dibujarVoraz(v);
  dibujarTabla(v);
  $("#cota-hd").textContent = num(v.cota_Hd);
  $("#evidencia").textContent = v.evidencia;
}

/* ------------------------- eventos ------------------------------------- */

$("#direccion").textContent = location.host || "127.0.0.1";
document.querySelectorAll("[data-version]").forEach((b) =>
  b.addEventListener("click", () => { estado.version = b.dataset.version; dibujar(); }));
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

/* Si se llega desde otra página del visor, la dirección trae ?caso=sesion: el caso viene en sessionStorage. */
(function cargarCasoDeOtraPagina() {
  if (new URLSearchParams(location.search).get("caso") !== "sesion") return;
  const guardado = TipoCaso.casoDeSesion();
  if (!guardado) return;
  $("#entrada-texto").value = guardado.texto;
  analizar(guardado.texto, guardado.nombre);
})();
