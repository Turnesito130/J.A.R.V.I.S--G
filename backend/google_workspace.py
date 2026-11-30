"""Google Workspace OAuth integration for J.A.R.V.I.S.

Tokens are encrypted at rest. The browser only sees a one-time OAuth redirect;
Google client secrets and refresh tokens remain on the backend.
"""
import base64
import hashlib
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from email.message import EmailMessage
from urllib.parse import urlencode

import httpx
from cryptography.fernet import Fernet, InvalidToken

DB_PATH = os.getenv("JARVIS_DB_PATH", "jarvis.sqlite3")
CLIENT_ID = os.getenv("JARVIS_GOOGLE_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("JARVIS_GOOGLE_CLIENT_SECRET", "")
REDIRECT_URI = os.getenv("JARVIS_GOOGLE_REDIRECT_URI", "")
ENCRYPTION_KEY = os.getenv("JARVIS_GOOGLE_TOKEN_ENCRYPTION_KEY", "")
ALLOWED_EMAIL = os.getenv("JARVIS_GOOGLE_ALLOWED_EMAIL", "").strip().lower()

SCOPES = [
    "openid", "email", "profile",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/contacts.readonly",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/tasks",
]


class GoogleWorkspaceError(Exception):
    pass


@contextmanager
def _db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS google_oauth_states (
        state_hash TEXT PRIMARY KEY, expires_at INTEGER NOT NULL
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS google_workspace_tokens (
        email TEXT PRIMARY KEY, encrypted_token BLOB NOT NULL, updated_at INTEGER NOT NULL
    )""")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def configured():
    return bool(CLIENT_ID and CLIENT_SECRET and REDIRECT_URI and ENCRYPTION_KEY and ALLOWED_EMAIL)


def _fernet():
    if not ENCRYPTION_KEY:
        raise GoogleWorkspaceError("Falta configurar JARVIS_GOOGLE_TOKEN_ENCRYPTION_KEY en el servidor.")
    try:
        return Fernet(ENCRYPTION_KEY.encode("ascii"))
    except Exception as exc:
        raise GoogleWorkspaceError("La clave de cifrado de Google no es válida; debe ser una clave Fernet.") from exc


def authorization_url():
    if not configured():
        raise GoogleWorkspaceError("Google Workspace aún no está configurado en el servidor.")
    state = secrets.token_urlsafe(32)
    digest = hashlib.sha256(state.encode()).hexdigest()
    with _db() as conn:
        conn.execute("DELETE FROM google_oauth_states WHERE expires_at < ?", (int(time.time()),))
        conn.execute("INSERT INTO google_oauth_states(state_hash,expires_at) VALUES(?,?)",
                     (digest, int(time.time()) + 600))
    params = {
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
        "state": state,
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params)


async def finish_authorization(code: str, state: str):
    digest = hashlib.sha256(state.encode()).hexdigest()
    with _db() as conn:
        row = conn.execute("SELECT expires_at FROM google_oauth_states WHERE state_hash=?", (digest,)).fetchone()
        if not row or row["expires_at"] < int(time.time()):
            raise GoogleWorkspaceError("La autorización ha caducado o no es válida. Vuelve a conectar Google.")
        conn.execute("DELETE FROM google_oauth_states WHERE state_hash=?", (digest,))
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post("https://oauth2.googleapis.com/token", data={
            "code": code, "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
            "redirect_uri": REDIRECT_URI, "grant_type": "authorization_code",
        })
        if response.is_error:
            raise GoogleWorkspaceError("Google no pudo completar la autorización. Revisa el cliente OAuth y la URI de retorno.")
        token = response.json()
        info = await client.get("https://openidconnect.googleapis.com/v1/userinfo",
                                headers={"Authorization": "Bearer " + token["access_token"]})
        if info.is_error:
            raise GoogleWorkspaceError("No se pudo verificar la cuenta de Google autorizada.")
        profile = info.json()
    email = str(profile.get("email", "")).lower()
    if not email or not profile.get("email_verified"):
        raise GoogleWorkspaceError("Google no confirmó una dirección de correo verificada.")
    if ALLOWED_EMAIL and email != ALLOWED_EMAIL:
        raise GoogleWorkspaceError("Se autorizó una cuenta distinta de la cuenta personal configurada.")
    token["expires_at"] = int(time.time()) + int(token.get("expires_in", 3600))
    encrypted = _fernet().encrypt(json.dumps(token).encode())
    with _db() as conn:
        conn.execute("""INSERT INTO google_workspace_tokens(email,encrypted_token,updated_at)
            VALUES(?,?,?) ON CONFLICT(email) DO UPDATE SET
            encrypted_token=excluded.encrypted_token,updated_at=excluded.updated_at""",
            (email, encrypted, int(time.time())))
    return email


def _load_token(email=None):
    with _db() as conn:
        if email:
            row = conn.execute("SELECT email,encrypted_token FROM google_workspace_tokens WHERE email=?",
                               (email.lower(),)).fetchone()
        else:
            row = conn.execute("SELECT email,encrypted_token FROM google_workspace_tokens ORDER BY updated_at DESC LIMIT 1").fetchone()
    if not row:
        raise GoogleWorkspaceError("Google todavía no está conectado. Autoriza la cuenta desde Ajustes.")
    try:
        return row["email"], json.loads(_fernet().decrypt(row["encrypted_token"]))
    except (InvalidToken, ValueError, TypeError) as exc:
        raise GoogleWorkspaceError("No se pudo descifrar la autorización guardada. Revisa la clave de cifrado del servidor.") from exc


async def access_token(email=None):
    account, token = _load_token(email)
    if int(token.get("expires_at", 0)) > int(time.time()) + 60:
        return account, token["access_token"]
    refresh = token.get("refresh_token")
    if not refresh:
        raise GoogleWorkspaceError("La autorización no incluye refresh token. Desconecta y vuelve a autorizar Google.")
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post("https://oauth2.googleapis.com/token", data={
            "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
            "refresh_token": refresh, "grant_type": "refresh_token",
        })
    if response.is_error:
        raise GoogleWorkspaceError("Google ha rechazado la renovación. Vuelve a conectar la cuenta.")
    refreshed = response.json()
    token.update(refreshed)
    token["refresh_token"] = refresh
    token["expires_at"] = int(time.time()) + int(refreshed.get("expires_in", 3600))
    encrypted = _fernet().encrypt(json.dumps(token).encode())
    with _db() as conn:
        conn.execute("UPDATE google_workspace_tokens SET encrypted_token=?,updated_at=? WHERE email=?",
                     (encrypted, int(time.time()), account))
    return account, token["access_token"]


async def google_api(method, url, *, email=None, params=None, json_body=None, data=None, headers=None):
    account, bearer = await access_token(email)
    request_headers = {"Authorization": "Bearer " + bearer}
    if headers:
        request_headers.update(headers)
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.request(method, url, headers=request_headers, params=params,
                                        json=json_body, data=data)
    if response.status_code == 401:
        raise GoogleWorkspaceError("Google requiere volver a autorizar la cuenta.")
    if response.is_error:
        detail = ""
        try:
            detail = response.json().get("error", {}).get("message", "")
        except Exception:
            pass
        raise GoogleWorkspaceError("La API de Google respondió HTTP " + str(response.status_code) +
                                   (": " + detail[:300] if detail else "."))
    if response.status_code == 204 or not response.content:
        return account, {}
    return account, response.json()


async def status():
    try:
        email, _ = _load_token()
        return {"configured": configured(), "connected": True, "email": email,
                "services": ["gmail_send", "calendar_events", "contacts_read", "drive_file", "tasks"]}
    except GoogleWorkspaceError:
        return {"configured": configured(), "connected": False, "email": None,
                "services": ["gmail_send", "calendar_events", "contacts_read", "drive_file", "tasks"]}


async def disconnect(email=None):
    account, token = _load_token(email)
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            await client.post("https://oauth2.googleapis.com/revoke",
                              data={"token": token.get("refresh_token") or token.get("access_token")})
    finally:
        with _db() as conn:
            conn.execute("DELETE FROM google_workspace_tokens WHERE email=?", (account,))
    return {"disconnected": True, "email": account}


async def send_email(to: str, subject: str, body: str, *, approved: bool, email=None):
    if not approved:
        raise GoogleWorkspaceError("El envío requiere aprobación explícita del usuario.")
    msg = EmailMessage()
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode().rstrip("=")
    return await google_api("POST", "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                            email=email, json_body={"raw": raw})


async def search_gmail(query: str, *, email=None, limit=10):
    _, listing = await google_api("GET", "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                                  email=email, params={"q": query, "maxResults": max(1, min(limit, 25))})
    messages = []
    for item in listing.get("messages", [])[:25]:
        _, detail = await google_api("GET", "https://gmail.googleapis.com/gmail/v1/users/me/messages/" + item["id"],
                                     email=email, params={"format": "metadata",
                                                          "metadataHeaders": ["From", "To", "Subject", "Date"]})
        headers = {h["name"].lower(): h["value"] for h in detail.get("payload", {}).get("headers", [])}
        messages.append({"id": detail.get("id"), "threadId": detail.get("threadId"),
                         "from": headers.get("from", ""), "to": headers.get("to", ""),
                         "subject": headers.get("subject", ""), "date": headers.get("date", ""),
                         "snippet": detail.get("snippet", "")})
    return {"messages": messages}


async def list_events(time_min: str, time_max: str, *, email=None, limit=30):
    return await google_api("GET", "https://www.googleapis.com/calendar/v3/calendars/primary/events",
                            email=email, params={"timeMin": time_min, "timeMax": time_max,
                                                 "singleEvents": "true", "orderBy": "startTime",
                                                 "maxResults": max(1, min(limit, 100))})


async def create_event(event: dict, *, approved: bool, email=None):
    if not approved:
        raise GoogleWorkspaceError("Crear el evento requiere aprobación explícita del usuario.")
    return await google_api("POST", "https://www.googleapis.com/calendar/v3/calendars/primary/events",
                            email=email, json_body=event)


async def search_contacts(query: str, *, email=None, limit=20):
    return await google_api("GET", "https://people.googleapis.com/v1/people:searchContacts",
                            email=email, params={"readMask": "names,emailAddresses",
                                                 "pageSize": max(1, min(limit, 100)),
                                                 "query": query})


async def list_drive_files(query: str = "", *, email=None, limit=30):
    params = {"pageSize": max(1, min(limit, 100)), "fields": "files(id,name,mimeType,modifiedTime,webViewLink)",
              "orderBy": "modifiedTime desc"}
    if query:
        escaped = query.replace("\\", "\\\\").replace("'", "\\'")
        params["q"] = "trashed = false and name contains '" + escaped + "'"
    else:
        params["q"] = "trashed = false"
    return await google_api("GET", "https://www.googleapis.com/drive/v3/files",
                            email=email, params=params)


async def list_tasks(*, email=None, limit=30):
    _, lists = await google_api("GET", "https://tasks.googleapis.com/tasks/v1/users/@me/lists",
                                email=email, params={"maxResults": 100})
    result = []
    for task_list in lists.get("items", [])[:10]:
        _, tasks = await google_api("GET", "https://tasks.googleapis.com/tasks/v1/lists/" +
                                    task_list["id"] + "/tasks", email=email,
                                    params={"maxResults": max(1, min(limit, 100)), "showCompleted": True})
        result.append({"list": task_list, "tasks": tasks.get("items", [])})
    return {"items": result}


async def create_task(title: str, notes: str = "", due: str | None = None, *, approved: bool, email=None):
    if not approved:
        raise GoogleWorkspaceError("Crear la tarea requiere aprobación explícita del usuario.")
    _, lists = await google_api("GET", "https://tasks.googleapis.com/tasks/v1/users/@me/lists",
                                email=email, params={"maxResults": 100})
    items = lists.get("items", [])
    if not items:
        raise GoogleWorkspaceError("No existe ninguna lista de Google Tasks.")
    task = {"title": title}
    if notes:
        task["notes"] = notes
    if due:
        task["due"] = due
    return await google_api("POST", "https://tasks.googleapis.com/tasks/v1/lists/" +
                            items[0]["id"] + "/tasks", email=email, json_body=task)
