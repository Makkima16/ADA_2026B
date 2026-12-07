"use strict";

/* Visor de la sustentación individual. Los planes de las tres reglas los calcula
   resolver_variante2 (src/aceleracion/variante2_presupuesto/variante2.py); aquí solo se dibujan. */

const $ = (sel) => document.querySelector(sel);

function esc(texto) {
  return String(texto).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function num(x) {
  if (x === null || x === undefined) return "—";
  const v = Number(x);
  return Number.isInteger(v) ? String(v) : String(Math.round(v * 100) / 100).replace(".", ",");
}

const QUE_HACE = {
  1: "Parte del plan del método rápido (voraz) y cambia una etapa acelerada o una interacción auditada por otra, mientras la duración baje y todos los riesgos sigan cubiertos.",
  2: "Prueba dos costos de auditoría (el mínimo a* y el del voraz), acelera con lo que sobra de B en cada uno y devuelve el de menor duración.",
  3: "Audita con a*, parte las etapas en dos mitades, acelera cada mitad por separado con B − a* y devuelve la de menor duración total.",
};

function mostrarError(mensaje) {
  $("#mensaje-error").textContent = mensaje;
  $("#banner-error").classList.remove("oculto");
  $("#panel-resultado").classList.add("oculto");
}

async function analizar(texto, nombre) {
  $("#banner-error").classList.add("oculto");
  $("#calculando").classList.remove("oculto");
  let respuesta, datos;
  try {
    respuesta = await fetch("/api/sustentacion/resolver", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto: texto, nombre: nombre }),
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
  dibujar(datos);
}

function dibujar(v) {
  $("#panel-resultado").classList.remove("oculto");
  $("#subtitulo-caso").textContent = "Caso " + v.nombre + " · " + v.n + " etapas, " + v.r +
    " categorías de riesgo, presupuesto B = " + v.B + ", duración sin acelerar " + v.duracion_original;
  const s = v.sustentacion;
  if (!s) {
    $("#estado-regla").innerHTML = "<p><b>Sin solución:</b> " + esc(v.motivo_sin_solucion || "la auditoría no cabe en B") + "</p>";
    $("#reglas").innerHTML = "";
    return;
  }
  $("#estado-regla").innerHTML = '<div class="aviso-regla">' + (s.regla_activa
    ? "Regla activa en el código: <b>regla " + s.regla_activa + "</b>. Es la que devuelve la variante."
    : "Ninguna regla activa (<span class='mono'>REGLA = None</span>): la variante devuelve la solución exacta.") +
    " Referencia exacta (a* = " + num(v.a_estrella) + " y programación dinámica con B − a*): duración <b>" +
    num(s.duracion_exacta) + "</b>.</div>";
  $("#reglas").innerHTML = s.reglas.map((p) => {
    const activa = p.regla === s.regla_activa;
    let h = '<div class="regla' + (activa ? " activa" : "") + '"><h3>Regla ' + p.regla + (activa ? " · activa" : "") + "</h3>";
    h += "<p>" + QUE_HACE[p.regla] + "</p>";
    if (p.duracion === null) {
      h += "<p><b>No encuentra un plan que quepa en B.</b></p>";
    } else {
      const dif = p.duracion - s.duracion_exacta;
      h += "<p>Audita: <b>" + esc(p.J.join(", ")) + "</b> (costo " + num(p.costo_auditoria) + ")</p>";
      h += "<p>Acelera: <b>" + esc(p.aceleradas.join(", ") || "ninguna") + "</b> (costo " + num(p.costo_aceleracion) + ")</p>";
      h += "<p>Gasto total: " + num(p.costo_auditoria + p.costo_aceleracion) + " de B = " + v.B + "</p>";
      h += '<p class="duracion-regla">Duración ' + v.duracion_original + " → <b>" + p.duracion + "</b> · " +
        (dif === 0 ? "igual al exacto" : dif + " más que el exacto") + "</p>";
    }
    h += "<details open><summary>Pasos</summary><ul>" + p.pasos.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul></details>";
    return h + "</div>";
  }).join("");
  $("#panel-resultado").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function cargarEjemplos() {
  const caja = $("#ejemplos");
  try {
    const datos = await (await fetch("/api/sustentacion/ejemplos")).json();
    caja.innerHTML = "";
    datos.ejemplos.forEach((e) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "ejemplo";
      b.innerHTML = "<b>" + esc(e.titulo) + "</b><span>" + esc(e.descripcion) + "</span>";
      b.addEventListener("click", () => analizar(e.texto, e.nombre));
      caja.appendChild(b);
    });
    if (!datos.ejemplos.length) caja.innerHTML = '<span class="nota">No hay ejemplos en este equipo.</span>';
  } catch (err) {
    caja.innerHTML = '<span class="nota">No se pudieron cargar los ejemplos.</span>';
  }
}

$("#direccion").textContent = location.host || "127.0.0.1";
$("#entrada-archivo").addEventListener("change", (e) => {
  const archivo = e.target.files[0];
  if (!archivo) return;
  const lector = new FileReader();
  lector.onload = () => analizar(lector.result, archivo.name.replace(/\.json$/i, ""));
  lector.readAsText(archivo);
  e.target.value = "";
});
cargarEjemplos();
