/**
 * Flujo seguro de correo para J.A.R.V.I.S-G.
 * No contiene credenciales ni llama a Gmail directamente: el backend OAuth
 * debe inyectar sendMessage después de una confirmación humana explícita.
 */
export class EmailWorkflow {
  constructor({ speak = defaultSpeak, sendMessage, onState = () => {} } = {}) {
    this.speak = speak;
    this.sendMessage = sendMessage;
    this.onState = onState;
    this.draft = null;
    this.approved = false;
    this.status = "idle";
  }

  prepare({ to, subject, body }) {
    if (!to?.trim() || !subject?.trim() || !body?.trim()) {
      throw new Error("Destinatario, asunto y mensaje son obligatorios.");
    }
    this.draft = { to: to.trim(), subject: subject.trim(), body: body.trim() };
    this.approved = false;
    this.status = "draft";
    this.#emit();
    return this.draft;
  }

  update(changes) {
    if (!this.draft) throw new Error("No hay ningún borrador.");
    this.draft = { ...this.draft, ...changes };
    this.approved = false;
    this.status = "draft";
    this.#emit();
    return this.draft;
  }

  async readAloud() {
    if (!this.draft) throw new Error("No hay ningún borrador que leer.");
    const { to, subject, body } = this.draft;
    await this.speak(`Destinatario: ${to}. Asunto: ${subject}. Mensaje: ${body}`);
    this.status = "read";
    this.#emit();
  }

  approve() {
    if (!this.draft) throw new Error("No hay ningún borrador.");
    if (this.status !== "read") {
      throw new Error("Primero JARVIS debe leerte el correo completo.");
    }
    this.approved = true;
    this.status = "approved";
    this.#emit();
  }

  async send() {
    if (!this.draft) throw new Error("No hay ningún borrador.");
    if (!this.approved || this.status !== "approved") {
      throw new Error("Envío bloqueado: falta leer el correo y confirmar expresamente.");
    }
    if (typeof this.sendMessage !== "function") {
      throw new Error("Gmail todavía no está conectado. El correo no se ha enviado.");
    }
    const approvedSnapshot = JSON.stringify(this.draft);
    this.status = "sending";
    this.#emit();
    try {
      const result = await this.sendMessage({ ...this.draft });
      if (JSON.stringify(this.draft) !== approvedSnapshot) {
        throw new Error("El borrador cambió durante el envío; revisa el estado en Gmail.");
      }
      this.status = "sent";
      this.#emit();
      return result;
    } catch (error) {
      this.status = "error";
      this.#emit();
      throw error;
    } finally {
      this.approved = false;
    }
  }

  cancel() {
    this.draft = null;
    this.approved = false;
    this.status = "cancelled";
    this.#emit();
  }

  #emit() { this.onState({ status: this.status, draft: this.draft, approved: this.approved }); }
}

function defaultSpeak(text) {
  if (!("speechSynthesis" in globalThis) || !("SpeechSynthesisUtterance" in globalThis)) {
    return Promise.reject(new Error("La lectura en voz alta no está disponible en este navegador."));
  }
  return new Promise((resolve, reject) => {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "es-ES";
    utterance.onend = resolve;
    utterance.onerror = () => reject(new Error("No se pudo completar la lectura del correo."));
    speechSynthesis.cancel();
    speechSynthesis.speak(utterance);
  });
}
