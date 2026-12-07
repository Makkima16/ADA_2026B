// Después de cada ejecución en una página, pide al servidor guardar sus resultados y su log, y muestra dónde quedaron.
"use strict";

(function () {
  const PARTES = {
    "/api/aceleracion/resolver": "parte1", "/api/resolver": "parte2", "/api/auditoria/variante": "variante1",
    "/api/conjunto/resolver": "variante2", "/api/paralelo/resolver": "variante3", "/api/cruces/resolver": "variante4",
  };
  const pedir = window.fetch.bind(window);
  let ultimo = 0;

  function aviso(titulo, lineas) {
    let caja = document.getElementById("aviso-guardado");
    if (!caja) {
      caja = document.createElement("aside");
      caja.id = "aviso-guardado";
      caja.setAttribute("role", "status");
      caja.style.cssText = "position:fixed;right:16px;bottom:16px;z-index:50;max-width:min(560px,calc(100vw - 32px));" +
        "background:var(--panel,#FBF8F1);border:2px solid var(--primario,#5F6D25);border-radius:12px;padding:14px 16px;" +
        "box-shadow:0 10px 26px rgba(60,55,25,.18);font-size:14px;overflow-wrap:anywhere;";
      document.body.appendChild(caja);
    }
    caja.textContent = "";
    const cerrar = document.createElement("button");
    cerrar.type = "button";
    cerrar.textContent = "Cerrar";
    cerrar.style.cssText = "float:right;margin-left:12px;cursor:pointer;";
    cerrar.addEventListener("click", () => caja.remove());
    const encabezado = document.createElement("strong");
    encabezado.textContent = titulo;
    caja.append(cerrar, encabezado);
    for (const linea of lineas) {
      const p = document.createElement("div");
      p.textContent = linea;
      p.style.cssText = "margin-top:6px;font-family:var(--mono,monospace);";
      caja.appendChild(p);
    }
  }

  async function guardar(parte, cuerpo) {
    const mio = ++ultimo;
    try {
      const respuesta = await pedir("/api/guardar/" + parte, { method: "POST", headers: { "Content-Type": "application/json" }, body: cuerpo });
      const dato = await respuesta.json();
      if (mio !== ultimo) return;
      if (!respuesta.ok) aviso("No se pudieron guardar los archivos", [dato.error]);
      else aviso("Resultados y log guardados en:", [dato.carpeta].concat(dato.archivos));
    } catch (e) {
      if (mio === ultimo) aviso("No se pudieron guardar los archivos", ["No se pudo contactar el servidor local."]);
    }
  }

  window.avisoGuardado = aviso;                       // lo usa también la página de pruebas aleatorias

  window.fetch = async function (ruta, opciones) {
    const respuesta = await pedir(ruta, opciones);
    if (PARTES[ruta] && respuesta.ok) guardar(PARTES[ruta], opciones.body);
    return respuesta;
  };
})();
