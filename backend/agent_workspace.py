"""Isolated local Git workspaces for the J.A.R.V.I.S Code MVP.

This first slice clones repositories into a private workspace and supports
bounded file inspection/editing plus diffs. It deliberately does not execute
project code or push changes; those require a separate sandbox/approval layer.
"""
from __future__ import annotations

import base64
import os
import re
import subprocess
import uuid
from pathlib import Path

WORKSPACE_ROOT = Path(os.getenv("JARVIS_WORKSPACE_ROOT", "./jarvis-workspaces")).resolve()
GITHUB_TOKEN = os.getenv("JARVIS_GITHUB_TOKEN", "")
MAX_FILE_BYTES = 200_000
MAX_FILES = 500
IGNORED_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}
BLOCKED_NAMES = {".env", ".env.local", ".env.production", ".npmrc", ".pypirc", "id_rsa", "id_ed25519", "credentials.json"}


class WorkspaceError(ValueError):
    pass


def _run_git(args: list[str], cwd: Path | None = None) -> str:
    env = os.environ.copy()
    if GITHUB_TOKEN:
        raw = base64.b64encode(f"x-access-token:{GITHUB_TOKEN}".encode()).decode()
        env["GIT_CONFIG_COUNT"] = "1"
        env["GIT_CONFIG_KEY_0"] = "http.https://github.com/.extraheader"
        env["GIT_CONFIG_VALUE_0"] = f"AUTHORIZATION: basic {raw}"
    try:
        result = subprocess.run(
            ["git", *args], cwd=str(cwd) if cwd else None, env=env,
            capture_output=True, text=True, timeout=90, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise WorkspaceError("No se pudo ejecutar Git en el servidor.") from exc
    if result.returncode:
        # Never return stdout/stderr: Git may include private remote details.
        raise WorkspaceError("Git no pudo completar la operación. Comprueba el repositorio, permisos y rama.")
    return result.stdout.strip()


def _workspace_path(workspace_id: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{32}", str(workspace_id)):
        raise WorkspaceError("Identificador de espacio de trabajo no válido.")
    path = (WORKSPACE_ROOT / workspace_id).resolve()
    if not path.is_relative_to(WORKSPACE_ROOT):
        raise WorkspaceError("Ruta de espacio de trabajo no permitida.")
    if not path.is_dir() or not (path / ".git").is_dir():
        raise WorkspaceError("No existe ese espacio de trabajo.")
    return path


def create_workspace(repository: str, base_branch: str | None = None) -> dict:
    repository = str(repository or "").strip()
    match = re.fullmatch(r"([A-Za-z0-9_.-]{1,100})/([A-Za-z0-9_.-]{1,100})", repository)
    if not match or match.group(1) in {".", ".."} or match.group(2) in {".", ".."}:
        raise WorkspaceError("Indica el repositorio con formato propietario/repositorio.")
    if base_branch and (
        len(base_branch) > 120
        or base_branch.startswith("-")
        or base_branch.endswith(("/", "."))
        or "//" in base_branch
        or ".." in base_branch
        or "@{" in base_branch
        or not re.fullmatch(r"[A-Za-z0-9_./-]+", base_branch)
    ):
        raise WorkspaceError("Nombre de rama no válido.")
    WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)
    workspace_id = uuid.uuid4().hex
    target = WORKSPACE_ROOT / workspace_id
    url = f"https://github.com/{repository}.git"
    try:
        clone_args = ["clone", "--depth", "1"]
        if base_branch:
            clone_args += ["--branch", base_branch]
        clone_args += [url, str(target)]
        _run_git(clone_args)
        work_branch = f"jarvis/work-{workspace_id[:8]}"
        _run_git(["switch", "-c", work_branch], cwd=target)
        return {
            "workspace_id": workspace_id,
            "repository": repository,
            "base_branch": base_branch or "default",
            "work_branch": work_branch,
            "status": "ready",
        }
    except Exception:
        if target.exists():
            import shutil
            shutil.rmtree(target, ignore_errors=True)
        raise


def list_files(workspace_id: str) -> dict:
    root = _workspace_path(workspace_id)
    files = []
    for current, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not (Path(current) / d).is_symlink()]
        for name in names:
            path = Path(current) / name
            if path.is_symlink() or name in BLOCKED_NAMES:
                continue
            relative = path.relative_to(root).as_posix()
            try:
                if path.stat().st_size <= MAX_FILE_BYTES:
                    files.append(relative)
            except OSError:
                continue
            if len(files) >= MAX_FILES:
                return {"files": sorted(files), "truncated": True}
    return {"files": sorted(files), "truncated": False}


def _safe_file(root: Path, relative_path: str) -> Path:
    raw = str(relative_path or "").replace("\\", "/")
    parts = raw.split("/")
    if not raw or raw.startswith("/") or any(part in ("", ".", "..") for part in parts):
        raise WorkspaceError("Ruta de archivo no válida.")
    if any(part in IGNORED_DIRS or part in BLOCKED_NAMES for part in parts):
        raise WorkspaceError("Ese archivo o directorio está protegido.")
    candidate = root / raw
    current = root
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise WorkspaceError("No se permiten enlaces simbólicos en rutas de trabajo.")
    path = candidate.resolve()
    if not path.is_relative_to(root):
        raise WorkspaceError("La ruta sale del espacio de trabajo.")
    if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".secret"}:
        raise WorkspaceError("Ese tipo de archivo puede contener credenciales y está protegido.")
    return path


def read_file(workspace_id: str, relative_path: str) -> dict:
    root = _workspace_path(workspace_id)
    path = _safe_file(root, relative_path)
    if not path.is_file():
        raise WorkspaceError("No se encontró el archivo.")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise WorkspaceError("El archivo supera el límite de lectura de 200 KB.")
    try:
        content = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        raise WorkspaceError("El archivo no es texto UTF-8 legible.") from exc
    return {"path": relative_path, "content": content, "bytes": path.stat().st_size}


def write_file(workspace_id: str, relative_path: str, content: str) -> dict:
    root = _workspace_path(workspace_id)
    path = _safe_file(root, relative_path)
    content = str(content)
    if len(content.encode("utf-8")) > MAX_FILE_BYTES:
        raise WorkspaceError("El archivo nuevo supera el límite de 200 KB.")
    if path.exists() and not path.is_file():
        raise WorkspaceError("La ruta no es un archivo normal.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return {"saved": True, "path": relative_path, "bytes": path.stat().st_size}


def workspace_diff(workspace_id: str) -> dict:
    root = _workspace_path(workspace_id)
    diff = _run_git(["diff", "--no-ext-diff", "--", "."], cwd=root)
    status = _run_git(["status", "--short"], cwd=root)
    return {"diff": diff[:100_000], "status": status[:20_000]}


TERMINAL_COMMANDS = {
    "pwd": ["pwd"],
    "list": ["find", ".", "-maxdepth", "2", "-type", "f", "-not", "-path", "./.git/*"],
    "git_status": ["git", "status", "--short", "--branch"],
    "git_diff_stat": ["git", "diff", "--stat"],
    "python_version": ["python", "--version"],
    "node_version": ["node", "--version"],
    "npm_version": ["npm", "--version"],
    "python_compile": ["python", "-m", "compileall", "-q", "."],
    "pytest": ["python", "-m", "pytest", "-q"],
    "npm_test": ["npm", "test"],
    "npm_build": ["npm", "run", "build"],
}
CODE_EXECUTION_COMMANDS = {"python_compile", "pytest", "npm_test", "npm_build"}


def run_terminal_command(workspace_id: str, command: str, confirm_execution: bool = False) -> dict:
    """Run a small allowlist of commands inside a Codespaces devcontainer only."""
    root = _workspace_path(workspace_id)
    if os.getenv("CODESPACES", "").lower() != "true" or os.getenv("JARVIS_TERMINAL_ENABLED", "").lower() != "true":
        raise WorkspaceError(
            "La terminal remota solo se habilita dentro de un GitHub Codespace y con JARVIS_TERMINAL_ENABLED=true."
        )
    if command not in TERMINAL_COMMANDS:
        raise WorkspaceError("Comando no permitido. No se acepta una shell libre.")
    if command in CODE_EXECUTION_COMMANDS and not confirm_execution:
        raise WorkspaceError("Este comando ejecuta código del proyecto. Confirma la ejecución explícitamente.")
    if command == "pytest" and not any((root / name).exists() for name in ("tests", "test", "pytest.ini", "pyproject.toml")):
        raise WorkspaceError("No encuentro una configuración o carpeta de pruebas Python.")
    if command in {"npm_test", "npm_build"}:
        package_file = root / "package.json"
        if not package_file.is_file():
            raise WorkspaceError("Este proyecto no contiene package.json.")
        try:
            import json
            package = json.loads(package_file.read_text(encoding="utf-8"))
            script_name = "test" if command == "npm_test" else "build"
            if script_name not in package.get("scripts", {}):
                raise WorkspaceError("El proyecto no define el script npm " + script_name + ".")
        except (OSError, ValueError) as exc:
            raise WorkspaceError("No se pudo leer package.json.") from exc
    env = {
        "PATH": os.getenv("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": str(root / ".jarvis-home"),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "CI": "1",
        "npm_config_audit": "false",
        "npm_config_fund": "false",
    }
    Path(env["HOME"]).mkdir(exist_ok=True)
    try:
        result = subprocess.run(
            TERMINAL_COMMANDS[command],
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
            shell=False,
            start_new_session=True,
        )
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or "") + (exc.stderr or "")
        return {"command": command, "exit_code": 124, "timed_out": True, "output": output[-12000:]}
    except OSError as exc:
        raise WorkspaceError("No se pudo iniciar el comando en el Codespace.") from exc
    output = ((result.stdout or "") + (result.stderr or ""))[-12000:]
    return {
        "command": command,
        "exit_code": result.returncode,
        "timed_out": False,
        "output": output or ("Comando completado sin salida." if result.returncode == 0 else "El comando terminó con error sin mostrar detalles."),
        "execution_warning": (
            "Se ha ejecutado código del proyecto dentro del contenedor Codespaces. "
            "No ejecutes proyectos de origen desconocido."
            if command in CODE_EXECUTION_COMMANDS else None
        ),
    }


def sync_project_files(workspace_id: str, files: list[dict]) -> dict:
    """Copy an explicitly selected local project snapshot into an isolated Git workspace."""
    _workspace_path(workspace_id)
    if not isinstance(files, list) or not files or len(files) > 100:
        raise WorkspaceError("Envía entre 1 y 100 archivos por sincronización.")
    prepared = []
    seen = set()
    total_bytes = 0
    for item in files:
        if not isinstance(item, dict):
            raise WorkspaceError("Formato de archivo no válido.")
        relative = str(item.get("path") or "")
        body = item.get("content")
        if not isinstance(body, str):
            raise WorkspaceError("El contenido de cada archivo debe ser texto.")
        root = _workspace_path(workspace_id)
        target = _safe_file(root, relative)
        if relative in seen:
            raise WorkspaceError("La sincronización contiene rutas duplicadas.")
        seen.add(relative)
        size = len(body.encode("utf-8"))
        if size > MAX_FILE_BYTES:
            raise WorkspaceError("Un archivo supera el límite de 200 KB.")
        total_bytes += size
        if total_bytes > 2_000_000:
            raise WorkspaceError("El proyecto supera el límite total de 2 MB por sincronización.")
        if target.exists() and not target.is_file():
            raise WorkspaceError("Una ruta de destino no es un archivo normal.")
        prepared.append((relative, body))
    written = []
    try:
        for relative, body in prepared:
            result = write_file(workspace_id, relative, body)
            written.append(result["path"])
    except WorkspaceError as exc:
        raise WorkspaceError(f"Sincronización parcial: {len(written)} archivos escritos. {exc}") from exc
    return {
        "synced": len(written),
        "files": written,
        "bytes": total_bytes,
        "note": "Copiados al workspace remoto aislado; no se ha hecho commit ni push.",
    }
