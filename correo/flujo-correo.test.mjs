import test from "node:test";
import assert from "node:assert/strict";
import { EmailWorkflow } from "./flujo-correo.mjs";
import { resolveContact } from "./contactos.mjs";
const draft = { to: "profesora@centro.es", subject: "Clase de hoy", body: "Hemos trabajado el tema indicado.", recipientVerified: true };
const make = extra => new EmailWorkflow({ speak: async () => {}, ...extra });

test("bloquea envío si no se ha leído y aprobado", async () => { let n=0; const f=make({sendMessage:async()=>n++}); f.prepare(draft); await assert.rejects(f.send(),/falta leer/); assert.equal(n,0); });
test("cualquier edición invalida la aprobación", async () => { const f=make({sendMessage:async()=>({})}); f.prepare(draft); await f.readAloud(); f.approve(); f.update({body:"Cambio"}); await assert.rejects(f.send(),/falta leer/); });
test("exige verificar dirección exacta", async () => { const f=make(); f.prepare({...draft,recipientVerified:false}); await f.readAloud(); assert.throws(()=>f.approve(),/dirección exacta/); });
test("solo envía una vez la versión aprobada", async () => { let sent; const f=make({sendMessage:async(m,meta)=>{sent={m,meta};return{id:"ok"}}}); f.prepare(draft); await f.readAloud(); f.approve(); const r=await f.send(); assert.equal(r.id,"ok"); assert.deepEqual(sent.m,{...draft,attachments:[]}); assert.ok(sent.meta.idempotencyKey); assert.equal(f.status,"sent"); });
test("falla de forma cerrada sin Gmail", async () => { const f=make(); f.prepare(draft); await f.readAloud(); f.approve(); await assert.rejects(f.send(),/Gmail todavía no está conectado/); });
test("contactos: coincidencia única, ambigua o inexistente", () => { const c=[{name:"Profe Ana",email:"ana@centro.es"}]; assert.equal(resolveContact("Profe Ana",c).status,"resolved"); assert.equal(resolveContact("Ana",c).status,"not_found"); assert.equal(resolveContact("Profe Ana",[...c,...c]).status,"ambiguous"); });
test("rechaza adjuntos demasiado grandes", () => { const f=make({maxAttachmentBytes:100}); assert.throws(()=>f.prepare({...draft,attachments:[{name:"grande.pdf",size:101}]}),/supera el límite/); });
test("no permite editar durante un envío", async () => { let release; const wait=new Promise(r=>release=r); const f=make({sendMessage:async()=>{await wait;return{id:"x"}}}); f.prepare(draft); await f.readAloud(); f.approve(); const pending=f.send(); assert.throws(()=>f.update({body:"race"}),/envío está en curso/); release(); await pending; });

test("reintenta con la misma clave para evitar duplicados tras un error de red", async () => {
  const keys=[]; let calls=0;
  const f=make({sendMessage:async(_m,meta)=>{keys.push(meta.idempotencyKey);calls++;if(calls===1)throw new Error("respuesta de red perdida");return{id:"ok"}}});
  f.prepare(draft); await f.readAloud(); f.approve();
  await assert.rejects(f.send(),/respuesta de red perdida/);
  await f.send();
  assert.equal(keys[0],keys[1]);
});
