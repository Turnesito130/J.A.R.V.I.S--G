import { readFileSync } from "node:fs";

const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const open = "<script>";
const close = "</script>";
let cursor = 0;
let checked = 0;
while (true) {
  const start = html.indexOf(open, cursor);
  if (start < 0) break;
  const bodyStart = start + open.length;
  const end = html.indexOf(close, bodyStart);
  if (end < 0) throw new Error("Etiqueta script sin cierre.");
  new Function(html.slice(bodyStart, end));
  checked += 1;
  cursor = end + close.length;
}
if (!checked) throw new Error("No se encontró el script principal de la interfaz.");
process.stdout.write(`Interfaz J.A.R.V.I.S: ${checked} script(s), sintaxis JavaScript correcta.\\n`);

const browserScript = readFileSync(new URL("./browser.js", import.meta.url), "utf8");
new Function(browserScript);
process.stdout.write("Navegador web integrado: sintaxis JavaScript correcta.\\n");
