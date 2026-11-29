import { readFileSync } from "node:fs";

const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const scripts = [...html.matchAll(/<script>([\\s\\S]*?)<\\/script>/gi)];
if (!scripts.length) throw new Error("No se encontró el script principal de la interfaz.");
for (const [, source] of scripts) new Function(source);
process.stdout.write("Interfaz J.A.R.V.I.S: sintaxis JavaScript correcta.\\n");
