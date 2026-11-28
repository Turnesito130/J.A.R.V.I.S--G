/**
 * Flujo seguro de correo para J.A.R.V.I.S-G.
 * El adaptador Gmail se inyecta desde un backend OAuth; nunca se guardan tokens aquí.
 */
export class EmailWorkflow {
  constructor({ speak = defaultSpeak, sendMessage, onState = () => {}, onActivity = () => {}, maxAttachmentBytes = 10 * 1024 * 1024 } = {}) {
    this.speak = speak; this.sendMessage = sendMessage; this.onState = onState;
    this.onActivity = onActivity; this.maxAttachmentBytes = maxAttachmentBytes;
    this.draft = null; this.approvedSnapshot = null; this.status = "idle";
    this.lastAttemptId = null; this.sending = false;
  }

  prepare({ to, subject, body, recipientVerified = false, attachments = [] }) {
    this.#assertNotSending();
    if (!to?.trim() || !subject?.trim() || !body?.trim()) throw new Error("Destinatario, asunto y mensaje son obligatorios.");
    this.#validateAttachments(attachments);
    this.draft = { to: to.trim(), subject: subject.trim(), body: body.trim(), recipientVerified: Boolean(recipientVerified), attachments: [...attachments] };
    this.#invalidateApproval(); this.lastAttemptId = null; this.status = "draft"; this.#activity("draft_created"); this.#emit();
    return this.draft;
  }

  update(changes) {
    this.#assertNotSending();
    if (!this.draft) throw new Error("No hay ningún borrador.");
    const next = { ...this.draft, ...changes };
    if (Object.hasOwn(changes, "to")) next.recipientVerified = false;
    this.#validateAttachments(next.attachments || []);
    this.draft = next; this.#invalidateApproval(); this.lastAttemptId = null; this.status = "draft";
    this.#activity("draft_updated"); this.#emit(); return this.draft;
  }

  async readAloud() {
    if (!this.draft) throw new Error("No hay ningún borrador que leer.");
    const { to, subject, body, attachments = [] } = this.draft;
    const files = attachments.length ? ` Archivos adjuntos: ${attachments.map(a => a.name).join(", ")}.` : " Sin archivos adjuntos.";
    await this.speak(`Destinatario: ${to}. Asunto: ${subject}. Mensaje: ${body}.${files}`);
    this.status = "read"; this.#activity("draft_read"); this.#emit();
  }

  approve() {
    if (!this.draft || this.status !== "read") throw new Error("Primero JARVIS debe leerte el correo completo.");
    if (!this.draft.recipientVerified) throw new Error("Confirma la dirección exacta del destinatario antes de aprobar.");
    this.approvedSnapshot = this.#snapshot(); this.status = "approved";
    this.#activity("draft_approved"); this.#emit();
  }

  async send() {
    if (!this.draft || !(this.status === "approved" || this.status === "error") || !this.approvedSnapshot) throw new Error("Envío bloqueado: falta leer y aprobar esta versión.");
    if (this.#snapshot() !== this.approvedSnapshot) { this.#invalidateApproval(); throw new Error("El correo cambió después de aprobarlo. Vuelve a leerlo."); }
    if (typeof this.sendMessage !== "function") throw new Error("Gmail todavía no está conectado. El correo no se ha enviado.");
    if (this.sending) throw new Error("Ya hay un envío en curso.");
    const snapshot = this.#snapshot();
    const message = structuredClone(this.draft);
    const attemptId = this.lastAttemptId || globalThis.crypto?.randomUUID?.() || `jarvis-${Date.now()}-${Math.random().toString(36).slice(2)}`;
    this.lastAttemptId = attemptId; this.sending = true; this.status = "sending"; this.#emit();
    try {
      const result = await this.sendMessage(message, { idempotencyKey: attemptId });
      this.status = "sent"; this.lastAttemptId = null; this.#activity("message_sent", { attemptId, providerMessageId: result?.id || null });
      this.#emit(); this.approvedSnapshot = null; return result;
    } catch (error) {
      this.status = "error"; this.#activity("send_failed", { attemptId, reason: String(error?.message || error) });
      this.#emit(); throw error;
    } finally { this.sending = false; }
  }

  cancel() {
    this.#assertNotSending(); this.draft = null; this.#invalidateApproval();
    this.status = "cancelled"; this.#activity("draft_cancelled"); this.#emit();
  }

  #validateAttachments(files) {
    if (!Array.isArray(files)) throw new Error("Los adjuntos no tienen un formato válido.");
    for (const file of files) {
      if (!file?.name || !Number.isFinite(file.size) || file.size < 0) throw new Error("Hay un archivo adjunto no válido.");
      if (file.size > this.maxAttachmentBytes) throw new Error(`El archivo ${file.name} supera el límite de ${Math.round(this.maxAttachmentBytes / 1024 / 1024)} MB.`);
    }
  }
  #snapshot() { return JSON.stringify(this.draft, (_k, v) => typeof File !== "undefined" && v instanceof File ? { name: v.name, size: v.size, type: v.type, lastModified: v.lastModified } : v); }
  #invalidateApproval() { this.approvedSnapshot = null; }
  #assertNotSending() { if (this.sending) throw new Error("No se puede modificar ni cancelar mientras el envío está en curso."); }
  #activity(type, details = {}) { this.onActivity({ type, at: new Date().toISOString(), details }); }
  #emit() { this.onState({ status: this.status, draft: this.draft, approved: Boolean(this.approvedSnapshot), sending: this.sending }); }
}

function defaultSpeak(text) {
  if (!(globalThis.speechSynthesis && globalThis.SpeechSynthesisUtterance)) return Promise.reject(new Error("La lectura en voz alta no está disponible en este navegador."));
  return new Promise((resolve, reject) => {
    const utterance = new SpeechSynthesisUtterance(text); utterance.lang = "es-ES";
    utterance.onend = resolve; utterance.onerror = () => reject(new Error("No se pudo completar la lectura del correo."));
    speechSynthesis.cancel(); speechSynthesis.speak(utterance);
  });
}
