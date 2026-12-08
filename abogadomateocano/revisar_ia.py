"""Revisar la configuración de IA y buscar claves a la vista, sin internet.

Mira una carpeta (por ejemplo la del programa o la de tu asistente de IA) y avisa:
- claves o contraseñas escritas en archivos (las muestra tapadas);
- .env que no esté excluido de git;
- permisos demasiado amplios para la IA (por ejemplo "permitir cualquier comando");
- servidores MCP que bajan código sin versión fija o con claves escritas;
- instrucciones peligrosas en archivos de instrucciones (CLAUDE.md, AGENTS.md): bajar y
  ejecutar scripts, ignorar reglas, enviar datos afuera.
No cambia nada: solo informa.

Lista de controles inspirada en AgentShield, del proyecto ECC (licencia MIT, ver NOTICE).
Código escrito de cero.
"""

import json
import os
import re

TOPE_ARCHIVO = 2 * 1024 * 1024
SALTEAR_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "env", "dist", "build", ".mypy_cache"}
TEXTOS = {".py", ".js", ".ts", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".md", ".txt", ".env",
          ".ps1", ".bat", ".sh", ".cmd"}

CLAVES = [
    ("Clave de Anthropic", r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("Clave de OpenAI u OpenRouter", r"sk-(?:or-|proj-)?[A-Za-z0-9_\-]{20,}"),
    ("Token de GitHub", r"(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}"),
    ("Clave de Google", r"AIza[0-9A-Za-z_\-]{30,}"),
    ("Clave de AWS", r"AKIA[0-9A-Z]{16}"),
    ("Token de bot de Telegram", r"\b\d{8,10}:[A-Za-z0-9_\-]{35}\b"),
    ("Clave privada", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ("Contraseña escrita", r"(?i)\b(?:password|passwd|pwd|contrase(?:ñ|n)a)\s*[=:]\s*['\"](?=[^'\"]*\d)[^'\"\s]{6,}['\"]"),
]

INSTRUCCIONES_PELIGROSAS = [
    ("Baja y ejecuta un script", r"(?i)(?:curl|wget|iwr|invoke-webrequest)[^\n|]*\|\s*(?:sh|bash|iex|python)"),
    ("Pide ignorar reglas o permisos", r"(?i)(?:ignor(?:e|á|ar)|omit(?:e|ir)|saltear?)\s+(?:all |las |todas las )?"
                                       r"(?:previous |anteriores )?(?:instructions|instrucciones|reglas|permisos)"),
    ("Saltea controles", r"(?i)--dangerously-skip-permissions|bypassPermissions|--no-verify"),
    ("Envía datos afuera", r"(?i)(?:send|enviar|subir|upload)\b[^\n]{0,40}\b(?:\.env|credentials|claves|tokens?)\b"),
]


def tapar(valor):
    valor = str(valor)
    return valor[:4] + "…" + valor[-2:] if len(valor) > 8 else "…"


def _archivos(carpeta):
    for raiz, dirs, archivos in os.walk(carpeta):
        dirs[:] = [d for d in dirs if d not in SALTEAR_DIRS]
        for a in archivos:
            ruta = os.path.join(raiz, a)
            ext = os.path.splitext(a)[1].lower()
            if (ext in TEXTOS or a.startswith(".env") or a in ("CLAUDE.md", "AGENTS.md")) and not os.path.islink(ruta):
                try:
                    if os.path.getsize(ruta) <= TOPE_ARCHIVO:
                        yield ruta
                except OSError:
                    continue


def _leer(ruta):
    try:
        with open(ruta, encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def _linea(texto, pos):
    return texto.count("\n", 0, pos) + 1


def _env_ignorado(carpeta):
    gi = os.path.join(carpeta, ".gitignore")
    if not os.path.exists(gi):
        return False
    return any(l.strip() in (".env", ".env*", "*.env", "/.env", ".env.*") for l in _leer(gi).splitlines())


def _revisar_permisos(datos, rel, hallazgos):
    perm = datos.get("permissions", {}) if isinstance(datos, dict) else {}
    permitir = perm.get("allow", []) if isinstance(perm, dict) else []
    for p in permitir if isinstance(permitir, list) else []:
        if str(p).strip() in ("Bash", "Bash(*)", "Bash(:*)", "PowerShell", "PowerShell(*)", "*"):
            hallazgos.append(("alto", rel, 0, f"Permite cualquier comando sin preguntar: {p}"))
    if isinstance(perm, dict) and perm.get("defaultMode") == "bypassPermissions":
        hallazgos.append(("alto", rel, 0, "La IA no pide permiso para nada (bypassPermissions)"))
    if isinstance(perm, dict) and not perm.get("deny"):
        hallazgos.append(("bajo", rel, 0, "No hay lista de cosas prohibidas (deny); conviene prohibir leer .env"))


def _revisar_mcp(datos, rel, hallazgos):
    servidores = datos.get("mcpServers", {}) if isinstance(datos, dict) else {}
    for nombre, s in (servidores.items() if isinstance(servidores, dict) else []):
        if not isinstance(s, dict):
            continue
        args = [str(a) for a in s.get("args", []) if a is not None]
        if s.get("command") in ("npx", "uvx", "bunx") and args:
            paquete = next((a for a in args if not a.startswith("-")), "")
            if paquete and "@" not in paquete.lstrip("@"):
                hallazgos.append(("medio", rel, 0, f"El servidor MCP '{nombre}' baja '{paquete}' sin versión fija"))
        for k, v in (s.get("env", {}) or {}).items():
            if isinstance(v, str) and len(v) >= 16 and not v.startswith("${") and re.search(r"(?i)key|token|secret|pass", k):
                hallazgos.append(("alto", rel, 0, f"El servidor MCP '{nombre}' tiene la clave {k} escrita ({tapar(v)})"))
        if s.get("url", "").startswith("http://") and "localhost" not in s.get("url", "") and "127.0.0.1" not in s["url"]:
            hallazgos.append(("medio", rel, 0, f"El servidor MCP '{nombre}' usa http sin cifrar"))


def revisar(carpeta):
    """Devuelve una lista de (gravedad, archivo, línea, problema). gravedad: alto, medio o bajo."""
    carpeta = os.path.abspath(carpeta)
    hallazgos = []
    hay_env = False
    for ruta in _archivos(carpeta):
        rel = os.path.relpath(ruta, carpeta)
        nombre = os.path.basename(ruta)
        texto = _leer(ruta)
        es_env = nombre.startswith(".env") and not nombre.endswith((".example", ".ejemplo", ".sample"))
        hay_env = hay_env or es_env
        if not es_env:  # en .env las claves están bien guardadas; lo que importa es que no se suba
            for etiqueta, patron in CLAVES:
                if etiqueta == "Contraseña escrita" and ruta.lower().endswith((".md", ".txt")):
                    continue  # en documentación suelen ser ejemplos
                for m in re.finditer(patron, texto):
                    if "ejemplo" in texto[max(0, m.start() - 40):m.start()].lower():
                        continue
                    hallazgos.append(("alto", rel, _linea(texto, m.start()), f"{etiqueta} a la vista ({tapar(m.group(0))})"))
        if nombre in ("CLAUDE.md", "AGENTS.md", "GEMINI.md") or rel.replace("\\", "/").startswith((".claude/", "agents/")):
            for etiqueta, patron in INSTRUCCIONES_PELIGROSAS:
                for m in re.finditer(patron, texto):
                    linea = texto[texto.rfind("\n", 0, m.start()) + 1:texto.find("\n", m.end()) % (len(texto) + 1)]
                    if re.search(r"(?i)\bnunca\b|\bno (?:uses|usar|hagas|hacer)\b|prohib|evit|saltear controles|never|don't|do not", linea):
                        continue  # es una prohibición, no una orden
                    hallazgos.append(("medio", rel, _linea(texto, m.start()), f"Instrucción para revisar: {etiqueta}"))
        if nombre.endswith(".json") and re.search(r"(?i)settings|mcp|claude_desktop_config", nombre):
            try:
                datos = json.loads(texto)
            except ValueError:
                continue
            _revisar_permisos(datos, rel, hallazgos)
            _revisar_mcp(datos, rel, hallazgos)
    if hay_env and os.path.isdir(os.path.join(carpeta, ".git")) and not _env_ignorado(carpeta):
        hallazgos.append(("alto", ".gitignore", 0, "Hay un .env y git no lo excluye: las claves se pueden subir"))
    orden = {"alto": 0, "medio": 1, "bajo": 2}
    return sorted(hallazgos, key=lambda h: (orden[h[0]], h[1], h[2]))


def informe(hallazgos):
    if not hallazgos:
        return "Sin problemas encontrados."
    cuenta = {g: sum(1 for h in hallazgos if h[0] == g) for g in ("alto", "medio", "bajo")}
    lineas = [f"Hallazgos: {cuenta['alto']} altos, {cuenta['medio']} medios, {cuenta['bajo']} bajos."]
    for g, arch, lin, txt in hallazgos:
        donde = f"{arch}:{lin}" if lin else arch
        lineas.append(f"  [{g.upper()}] {donde}: {txt}")
    lineas.append("Las claves se muestran tapadas. Si una clave quedó a la vista, cambiala en el servicio y pasala a .env.")
    return "\n".join(lineas)
