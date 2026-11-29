import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

const root = resolve("GOD'S EYE VIEW");
const markerPath = resolve("integraciones/gods-eye-view/UPSTREAM-COMMIT.txt");
const expected = "3e3e499d7b5a6e40fcae3c4656f2f60838184b59";
const required = [
  "package.json",
  "package-lock.json",
  "README.md",
  "LICENSE",
  "DATA_SOURCES.md",
  "THIRD_PARTY_NOTICES.md",
  "index.html",
  "vite.config.js",
  "src",
  "server",
  "public",
  "scripts",
];
let failed = false;
const fail = (message) => {
  failed = true;
  console.error(`[GEV VERIFY] FAIL: ${message}`);
};

if (!existsSync(root)) fail("No existe la carpeta GOD'S EYE VIEW.");
for (const item of required) {
  if (!existsSync(resolve(root, item))) fail(`Falta ${item} en la copia vendorizada.`);
}
if (!existsSync(markerPath)) {
  fail("Falta integraciones/gods-eye-view/UPSTREAM-COMMIT.txt.");
} else {
  const marker = readFileSync(markerPath, "utf8");
  if (!marker.includes(expected)) fail("El marcador no fija el commit upstream esperado.");
  else console.log(`[GEV VERIFY] Commit upstream fijado: ${expected}`);
}
try {
  const pkg = JSON.parse(readFileSync(resolve(root, "package.json"), "utf8"));
  const range = pkg.engines?.node ?? "";
  if (!range.includes("24.14.0") || !range.includes("26")) {
    fail(`Revisar requisito Node declarado por upstream: ${range}`);
  } else {
    console.log(`[GEV VERIFY] Node upstream: ${range}`);
  }
} catch (error) {
  fail(`No se pudo validar package.json: ${error.message}`);
}
if (existsSync(".gitmodules")) fail("Quedó un .gitmodules: la integración debe ser una copia física, no un submódulo.");
if (failed) process.exit(1);
console.log("[GEV VERIFY] Copia física, estructura y pin upstream correctos.");
