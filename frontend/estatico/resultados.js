// Página /resultados: muestra resumen.csv y las trazas de la última corrida de run_all.py.
"use strict";

const NOMBRES = {
  parte1: "Parte 1 · programación dinámica", parte2: "Parte 2 · voraz",
  variante1: "Variante 1 · solo completas", variante1_parcial: "Variante 1 · con parciales",
  variante2: "Variante 2 · solo completas", variante2_parcial: "Variante 2 · con parciales",
  variante3: "Variante 3 · en paralelo", variante4: "Variante 4 · con cruces",
};

function elemento(tipo, texto, clase) {
  const e = document.createElement(tipo);
  if (texto !== undefined) e.textContent = texto;
  if (clase) e.className = clase;
  return e;
}

function tiempo(segundos) {
  const s = parseFloat(segundos);
  if (!Number.isFinite(s)) return "—";
  return s < 1 ? (s * 1000).toFixed(2) + " ms" : s.toFixed(2) + " s";
}

async function verTraza(archivo, visor, boton) {
  if (!visor.hidden && visor.dataset.archivo === archivo) {
    visor.hidden = true;
    return;
  }
  boton.disabled = true;
  const respuesta = await fetch("/api/resultados/traza?archivo=" + encodeURIComponent(archivo));
  const dato = await respuesta.json();
  boton.disabled = false;
  visor.textContent = respuesta.ok ? dato.texto : dato.error;
  visor.dataset.archivo = archivo;
  visor.hidden = false;
  visor.scrollTop = 0;
}

function tabla_de(filas, visor) {
  const tabla = elemento("table", undefined, "tabla-datos corrida");
  const cabecera = tabla.createTHead().insertRow();
  ["Parte", "Resultado", "Tiempo", "Traza"].forEach((t) => cabecera.append(elemento("th", t)));
  const cuerpo = tabla.createTBody();
  for (const f of filas) {
    const fila = cuerpo.insertRow();
    if (f.resultado.startsWith("ERROR")) fila.className = "fila-error";
    else if (f.resultado.startsWith("no aplica")) fila.className = "fila-na";
    fila.insertCell().textContent = NOMBRES[f.parte] || f.parte;
    fila.insertCell().textContent = f.resultado;
    const celdaTiempo = fila.insertCell();
    celdaTiempo.textContent = tiempo(f.tiempo_s);
    celdaTiempo.className = "num";
    const celdaTraza = fila.insertCell();
    if (f.traza) {
      const boton = elemento("button", "Ver traza", "btn");
      boton.type = "button";
      boton.addEventListener("click", () => verTraza(f.traza, visor, boton));
      celdaTraza.append(boton);
    }
  }
  const envoltura = elemento("div", undefined, "desplazable");
  envoltura.append(tabla);
  return envoltura;
}

function tarjeta(nombre, filas) {
  const seccion = elemento("section", undefined, "panel caso-corrida");
  const visor = elemento("pre", "", "traza-corrida mono");
  visor.hidden = true;
  // Las soluciones de la entrega van a la vista; los enfoques de comparación quedan plegados.
  const principales = filas.filter((f) => f.parte in NOMBRES);
  const enfoques = filas.filter((f) => !(f.parte in NOMBRES));
  seccion.append(elemento("h2", nombre), tabla_de(principales, visor));
  if (enfoques.length) {
    const plegable = elemento("details", undefined, "plegable");
    plegable.append(elemento("summary", "Enfoques de comparación (" + enfoques.length + ")"), tabla_de(enfoques, visor));
    seccion.append(plegable);
  }
  seccion.append(visor);
  return seccion;
}

async function cargar() {
  const origen = document.getElementById("origen");
  const datos = await (await fetch("/api/resultados")).json();
  if (!datos.resumen.length) {
    origen.textContent = "No hay resultados en " + datos.carpeta + ". Ejecuta run_all.py y vuelve a cargar la página.";
    return;
  }
  const porCaso = new Map();
  for (const f of datos.resumen) {
    if (!porCaso.has(f.caso)) porCaso.set(f.caso, []);
    porCaso.get(f.caso).push(f);
  }
  const errores = datos.resumen.filter((f) => f.resultado.startsWith("ERROR")).length;
  origen.textContent = porCaso.size + " caso(s), " + errores + " error(es). Carpeta: " + datos.carpeta +
    (datos.version ? " · " + datos.version : "");
  const lista = document.getElementById("casos");
  for (const [nombre, filas] of porCaso) lista.append(tarjeta(nombre, filas));
}

cargar().catch(() => { document.getElementById("origen").textContent = "No se pudieron leer los resultados."; });
