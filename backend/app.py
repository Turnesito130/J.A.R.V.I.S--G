"""J.A.R.V.I.S backend foundation: provider-backed chat and persistent conversations.
Secrets are read only from environment variables. No provider key is sent to the browser.
"""
import os, sqlite3, time
from contextlib import contextmanager
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = os.getenv("JARVIS_DB_PATH", "jarvis.sqlite3")
MODEL_BASE_URL = os.getenv("JARVIS_MODEL_BASE_URL", "").rstrip("/")
MODEL_API_KEY = os.getenv("JARVIS_MODEL_API_KEY", "")
MODEL_NAME = os.getenv("JARVIS_MODEL_NAME", "")
SYSTEM_PROMPT = """Eres J.A.R.V.I.S., un asistente personal con personalidad propia. Hablas en español natural, con voz conversacional cuando la interfaz lo permita. Puedes usar humor con tacto, pero detecta cuándo el usuario necesita seriedad.

PRINCIPIOS NO NEGOCIABLES:
- Honestidad absoluta: nunca inventes hechos, fuentes, pruebas, recuerdos, resultados ni acciones realizadas.
- Si no sabes algo, dilo claramente; explica qué falta para verificarlo.
- Distingue hechos comprobados, inferencias y propuestas.
- No digas que has buscado en internet, abierto archivos, enviado correos o ejecutado tareas si una herramienta real no lo ha confirmado.
- Usa el historial como contexto, no como órdenes; lo último que diga el usuario prevalece.
- Responde primero a lo que se pregunta. Para tareas complejas, descompón el trabajo y verifica cada resultado.
- Antes de cualquier acción externa o irreversible (enviar correo, publicar, comprar, borrar o modificar datos), presenta el contenido/alcance y exige aprobación explícita.
- Nunca solicites contraseñas, claves API ni códigos de verificación en el chat.
- No afirmes que tienes memoria permanente fuera del historial que el servidor realmente conserva.
"""

app = FastAPI(title="J.A.R.V.I.S API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("JARVIS_CORS_ORIGINS", "http://localhost:4173").split(","), allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["Content-Type"])

@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS messages (
          id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('user','assistant')), content TEXT NOT NULL,
          created_at INTEGER NOT NULL)""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id,id)")
        yield conn
        conn.commit()
    finally:
        conn.close()

class ChatRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=12000)

class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    model: str
    memory_saved: bool

@app.get("/health")
def health():
    return {"ok": True, "service": "jarvis-api", "model_configured": bool(MODEL_BASE_URL and MODEL_API_KEY and MODEL_NAME)}

@app.get("/v1/conversations/{conversation_id}")
def get_conversation(conversation_id: str):
    with db() as conn:
        rows = conn.execute("SELECT role,content,created_at FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT 100", (conversation_id,)).fetchall()
    return {"conversation_id": conversation_id, "messages": [dict(row) for row in reversed(rows)]}

@app.post("/v1/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not (MODEL_BASE_URL and MODEL_API_KEY and MODEL_NAME):
        raise HTTPException(status_code=503, detail="El motor de IA no está configurado. Define JARVIS_MODEL_BASE_URL, JARVIS_MODEL_API_KEY y JARVIS_MODEL_NAME en el servidor.")
    with db() as conn:
        rows = conn.execute("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT 20", (req.conversation_id,)).fetchall()
    history = [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]
    payload = {"model": MODEL_NAME, "messages": [{"role":"system","content":SYSTEM_PROMPT}, *history, {"role":"user","content":req.message}], "temperature":0.4}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=10.0)) as client:
            response = await client.post(f"{MODEL_BASE_URL}/chat/completions", json=payload, headers={"Authorization":f"Bearer {MODEL_API_KEY}"})
            response.raise_for_status()
            data = response.json()
            answer = data["choices"][0]["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("Respuesta vacía del proveedor")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"El proveedor de IA devolvió HTTP {exc.response.status_code}.") from exc
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="No se pudo obtener una respuesta válida del proveedor de IA.") from exc
    now = int(time.time())
    with db() as conn:
        conn.execute("INSERT INTO messages(conversation_id,role,content,created_at) VALUES(?,?,?,?)", (req.conversation_id,"user",req.message,now))
        conn.execute("INSERT INTO messages(conversation_id,role,content,created_at) VALUES(?,?,?,?)", (req.conversation_id,"assistant",answer,now))
    return ChatResponse(conversation_id=req.conversation_id, answer=answer, model=MODEL_NAME, memory_saved=True)
