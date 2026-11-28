import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

const root = resolve("integraciones/gods-eye-view/motor");
const expected = "3e3e499d7b5a6e40fcae3c4656f2f60838184b59";
const required = [
  "package.json",
  "README.md",
  "LICENSE",
  "DATA_SOURCES.md",
  "src",
  "server",
  "public",
  "scripts",
];
const fail = (message) => {
  console.error(`[GEV VERIFY] FAIL: ${message}`);
  process.exitCode = 1;
};
if (!existsSync(root)) {
  fail("No existe el submódulo. Ejecuta git submodule update --init --recursive.");
  process.exit();
}
for (const item of required) {
  if (!existsSync(resolve(root, item))) fail(`Falta ${item} en el checkout upstream.`);
}
try {
  const actual = execFileSync("git", ["-C", root, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
  if (actual !== expected) fail(`Commit inesperado: ${actual}; esperado: ${expected}`);
  else console.log(`[GEV VERIFY] Commit upstream fijado: ${actual}`);
} catch (error) {
  fail(`No se pudo leer HEAD del submódulo: ${error.message}`);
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
if (process.exitCode) process.exit();
console.log("[GEV VERIFY] Estructura mínima y pin upstream correctos.");
