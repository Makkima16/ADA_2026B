"use strict";

/* Reconocimiento del tipo de caso, común a las páginas del visor. Sin dependencias:
   - `detectar(texto)` mira el JSON del caso y dice qué trae (presupuesto de la Parte 1, presupuesto
     conjunto de la Variante 2, etapas en paralelo, variante ponderada por costos).
   - `aviso` pinta un aviso visible (role="status", texto + enlace) encima del resultado;
     `limpiarAvisos` lo borra cuando se carga otro archivo.
   - `guardarCasoEnSesion` / `casoDeSesion` llevan el caso de una página a otra con sessionStorage
     (los enlaces usan ?caso=sesion).
   Funciona en el navegador (variable global TipoCaso) y en Node (module.exports), para poder probarlo. */

(function (raiz, fabrica) {
  const api = fabrica();
  if (typeof module === "object" && module.exports) module.exports = api;   // Node (pruebas)
  else raiz.TipoCaso = api;                                                 // navegador
})(typeof self !== "undefined" ? self : this, function () {

  const CLAVE_SESION = "visor-caso-de-otra-pagina";

  /* ------------------------- detección del tipo de caso ------------------------- */

  /* La arista llega como {origen, destino} (formato de la profesora) o como par [origen, destino]. */
  function extremos(arista) {
    if (!arista || typeof arista !== "object") return null;
    if (typeof arista.origen === "string" && typeof arista.destino === "string") return [arista.origen, arista.destino];
    if (Array.isArray(arista) && arista.length >= 2) return [String(arista[0]), String(arista[1])];
    return null;
  }

  /* ¿El flujo es una simple cadena (una etapa detrás de otra)? Sin "flujo" cuenta como cadena,
     que es como lo lee la Parte 1. No lo es si alguna etapa tiene 2 o más entradas o salidas,
     si hay más de un inicio o más de un final, o si las aristas no forman una sola línea. */
  function flujoEsCadena(flujo) {
    if (!Array.isArray(flujo) || flujo.length === 0) return true;
    const salidas = {}, entradas = {}, nodos = new Set();
    for (const arista of flujo) {
      const par = extremos(arista);
      if (!par) return false;
      salidas[par[0]] = (salidas[par[0]] || 0) + 1;
      entradas[par[1]] = (entradas[par[1]] || 0) + 1;
      nodos.add(par[0]);
      nodos.add(par[1]);
    }
    let inicios = 0, finales = 0;
    for (const nodo of nodos) {
      if (salidas[nodo] > 1 || entradas[nodo] > 1) return false;
      if (!entradas[nodo]) inicios++;
      if (!salidas[nodo]) finales++;
    }
    return inicios === 1 && finales === 1 && flujo.length === nodos.size - 1;
  }

  /* Devuelve qué trae el caso, o null si el texto no es un objeto JSON (y entonces no avisa nada). */
  function detectar(texto) {
    if (typeof texto !== "string" || !texto.trim()) return null;
    let dato;
    try {
      dato = JSON.parse(texto);
    } catch (e) {
      return null;
    }
    if (!dato || typeof dato !== "object" || Array.isArray(dato)) return null;
    const params = dato.parametros && typeof dato.parametros === "object" && !Array.isArray(dato.parametros)
      ? dato.parametros : {};
    const tieneAceleracion = Object.prototype.hasOwnProperty.call(params, "presupuesto_aceleracion_B");
    const tieneConjunto = Object.prototype.hasOwnProperty.call(params, "presupuesto_conjunto_aceleracion_y_auditoria");
    return {
      aceleracion: tieneAceleracion,
      B: tieneAceleracion ? params.presupuesto_aceleracion_B : null,
      conjunto: tieneConjunto,
      presupuestoConjunto: tieneConjunto ? params.presupuesto_conjunto_aceleracion_y_auditoria : null,
      flujoNoCadena: !flujoEsCadena(dato.flujo),
      ponderada: params.variante === "auditoria_ponderada",
      cruces: params.variante === "paralelo_con_cruces",
    };
  }

  /* ------------------------------ avisos visibles ------------------------------ */

  const ICONO_ALERTA =
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v5"/><path d="M12 16v.5"/></svg>';

  function caja(id) {
    return typeof id === "string" ? document.querySelector(id) : id || null;
  }

  /* Borra los avisos anteriores (al cargar otro archivo o al analizar de nuevo). */
  function limpiarAvisos(id) {
    const contenedor = caja(id);
    if (contenedor) contenedor.innerHTML = "";
  }

  /* Pinta un aviso visible encima del resultado: texto (y un enlace, si se pide) con role="status".
     El texto llega por textContent, así que nunca se interpreta como HTML. `detalle`, si se da,
     queda plegado en «Detalle técnico» (el error técnico que reemplaza el aviso). */
  function aviso(id, opciones) {
    const contenedor = caja(id);
    if (!contenedor || !opciones) return null;
    const div = document.createElement("div");
    div.className = "aviso ambar";
    div.setAttribute("role", "status");
    div.innerHTML = ICONO_ALERTA;
    const span = document.createElement("span");
    span.textContent = opciones.texto || "";
    if (opciones.href) {
      const enlace = document.createElement("a");
      enlace.href = opciones.href;
      enlace.textContent = opciones.enlace || "Ábrelo aquí";
      span.append(" ", enlace);
    }
    div.appendChild(span);
    if (opciones.detalle) {
      const plegable = document.createElement("details");
      plegable.className = "detalle-tecnico";
      const resumen = document.createElement("summary");
      resumen.textContent = "Detalle técnico";
      const pre = document.createElement("pre");
      pre.textContent = opciones.detalle;
      plegable.appendChild(resumen);
      plegable.appendChild(pre);
      div.appendChild(plegable);
    }
    contenedor.appendChild(div);
    return div;
  }

  /* --------------------- llevar el caso a la otra página --------------------- */

  function guardarCasoEnSesion(texto, nombre) {
    try {
      sessionStorage.setItem(CLAVE_SESION, JSON.stringify({ texto: texto, nombre: nombre }));
    } catch (e) { /* sin sessionStorage no hay enlace automático; la página de destino avisa */ }
  }

  /* Lee (y consume) el caso guardado por otra página; null si no hay nada. */
  function casoDeSesion() {
    let crudo = null;
    try {
      crudo = sessionStorage.getItem(CLAVE_SESION);
      sessionStorage.removeItem(CLAVE_SESION);
    } catch (e) {
      return null;
    }
    if (!crudo) return null;
    try {
      const guardado = JSON.parse(crudo);
      return guardado && typeof guardado.texto === "string" ? guardado : null;
    } catch (e) {
      return null;
    }
  }

  /* ?caso=sesion (viene de otra página) o ?caso=NOMBRE (de «Pruebas aleatorias»): entrega el caso a `usar(texto, nombre)`. */
  function casoDeLaDireccion(usar, fallar) {
    const nombre = new URLSearchParams(location.search).get("caso");
    if (!nombre) return;
    if (nombre === "sesion") {
      const guardado = casoDeSesion();
      if (guardado) usar(guardado.texto, guardado.nombre);
      return;
    }
    fetch("/api/aleatorios/caso?nombre=" + encodeURIComponent(nombre))
      .then((r) => r.json().then((d) => ({ ok: r.ok, d: d })))
      .then(({ ok, d }) => { if (ok) usar(d.texto, nombre); else fallar(d.error || "No se encontró el caso " + nombre + "."); })
      .catch(() => fallar("No se pudo contactar el servidor local. ¿Sigue corriendo?"));
  }

  return {
    casoDeLaDireccion: casoDeLaDireccion,
    detectar: detectar,
    aviso: aviso,
    limpiarAvisos: limpiarAvisos,
    guardarCasoEnSesion: guardarCasoEnSesion,
    casoDeSesion: casoDeSesion,
    CLAVE_SESION: CLAVE_SESION,
  };
});
