import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';

const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');

test('la consola contiene controles esenciales y etiquetas accesibles', () => {
  for (const id of ['coreWrap','micBtn','chatBtn','voiceBtn','settingsBtn','chat','messages','composer','messageInput','speechToggle','memoryToggle','voiceSelect']) {
    assert.match(html, new RegExp('id="' + id + '"'), 'Falta el control ' + id);
  }
  assert.match(html, /aria-live="polite"/);
  assert.match(html, /aria-label="Conversación"/);
});

test('el JavaScript embebido se puede analizar sin errores de sintaxis', () => {
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
  assert.equal(scripts.length, 1, 'Se espera un único script local');
  assert.doesNotThrow(() => new vm.Script(scripts[0][1]), 'JavaScript inválido');
});

test('el paquete no contiene claves de API', () => {
  assert.doesNotMatch(html, /AIza[0-9A-Za-z_-]{20,}/);
  assert.doesNotMatch(html, /sk-[A-Za-z0-9]{20,}/);
});

test('el historial local está acotado y el contenido del usuario se inserta como texto', () => {
  assert.match(html, /slice\(-100\)/);
  assert.match(html, /d\.textContent\s*=/);
  assert.doesNotMatch(html, /innerHTML\s*=/);
});

test('la interfaz declara honestamente las funciones aún no conectadas', () => {
  assert.match(html, /todavía no tengo conectado un modelo de inteligencia artificial/i);
  assert.match(html, /IA NO CONECTADA/);
});
