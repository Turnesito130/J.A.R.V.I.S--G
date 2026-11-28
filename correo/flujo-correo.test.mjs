import test from "node:test";
import assert from "node:assert/strict";
import { EmailWorkflow } from "./flujo-correo.mjs";

const draft = { to: "profesora@centro.es", subject: "Clase de hoy", body: "Hemos trabajado el tema indicado." };

test("bloquea el envío si el correo no se ha leído y aprobado", async () => {
  let sends = 0;
  const flow = new EmailWorkflow({ speak: async () => {}, sendMessage: async () => { sends++; } });
  flow.prepare(draft);
  await assert.rejects(flow.send(), /falta leer/);
  assert.equal(sends, 0);
});

test("una edición después de leer invalida la aprobación", async () => {
  let sends = 0;
  const flow = new EmailWorkflow({ speak: async () => {}, sendMessage: async () => { sends++; } });
  flow.prepare(draft);
  await flow.readAloud();
  flow.approve();
  flow.update({ body: "Texto corregido." });
  await assert.rejects(flow.send(), /falta leer/);
  assert.equal(sends, 0);
});

test("envía únicamente la versión leída y aprobada", async () => {
  let sent;
  const flow = new EmailWorkflow({ speak: async () => {}, sendMessage: async value => { sent = value; return { id: "sent-1" }; } });
  flow.prepare(draft);
  await flow.readAloud();
  flow.approve();
  const result = await flow.send();
  assert.equal(result.id, "sent-1");
  assert.deepEqual(sent, draft);
  assert.equal(flow.status, "sent");
});

test("sin adaptador Gmail, falla de forma cerrada", async () => {
  const flow = new EmailWorkflow({ speak: async () => {} });
  flow.prepare(draft);
  await flow.readAloud();
  flow.approve();
  await assert.rejects(flow.send(), /Gmail todavía no está conectado/);
  assert.notEqual(flow.status, "sent");
});
