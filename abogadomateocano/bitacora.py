"""Bitácora de la bandeja: qué expediente entró, cuándo salió y cuánto tardó.

No entra al GDE ni usa usuario ni clave. Funciona de dos formas:

1. Pegar la bandeja: en el Escritorio Único se selecciona toda la página de
   tareas (Ctrl+A, Ctrl+C) y se pega acá. Se guardan los números de
   expediente y se compara con la vez anterior.
2. Correos de aviso: si tu GDE manda mails cuando llega una tarea, se leen
   en modo solo lectura de tu casilla (IMAP) y se registran.

Todo queda en un archivo local (bitacora.db) que no sale de tu PC.
"""

import csv
import datetime as _dt
import email
import email.header
import imaplib
import os
import sqlite3

from . import patrones

RUTA_POR_DEFECTO = os.path.join(os.path.expanduser("~"), "abogadomateocano", "bitacora.db")


def _conectar(ruta=None):
    ruta = ruta or RUTA_POR_DEFECTO
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    con = sqlite3.connect(ruta)
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS fotos (id INTEGER PRIMARY KEY, fecha TEXT, origen TEXT);
        CREATE TABLE IF NOT EXISTS foto_items (foto INTEGER, expediente TEXT);
        CREATE TABLE IF NOT EXISTS eventos (
            id INTEGER PRIMARY KEY, fecha TEXT, expediente TEXT, evento TEXT, detalle TEXT
        );
        """
    )
    return con


def _numeros(texto):
    nums = patrones.buscar("documento_gde", texto, todos=True)
    cortos = patrones.buscar("numero_gde_corto", texto, todos=True)
    # Si un número corto ya está dentro de uno completo, no se repite
    for c in cortos:
        if not any(n.startswith(c) for n in nums):
            nums.append(c)
    return sorted(set(nums))


def registrar_bandeja(texto, ruta=None, fecha=None, origen="pegado"):
    """Guarda una foto de la bandeja y registra entradas y salidas."""
    fecha = (fecha or _dt.datetime.now()).isoformat(timespec="seconds")
    actuales = set(_numeros(texto))
    con = _conectar(ruta)
    previa = con.execute("SELECT id FROM fotos ORDER BY id DESC LIMIT 1").fetchone()
    anteriores = set()
    if previa:
        anteriores = {r[0] for r in con.execute(
            "SELECT expediente FROM foto_items WHERE foto = ?", (previa[0],))}
    cur = con.execute("INSERT INTO fotos (fecha, origen) VALUES (?, ?)", (fecha, origen))
    foto_id = cur.lastrowid
    con.executemany("INSERT INTO foto_items (foto, expediente) VALUES (?, ?)",
                    [(foto_id, n) for n in actuales])
    entraron = sorted(actuales - anteriores)
    salieron = sorted(anteriores - actuales)
    con.executemany("INSERT INTO eventos (fecha, expediente, evento, detalle) VALUES (?, ?, ?, ?)",
                    [(fecha, n, "entró", origen) for n in entraron]
                    + [(fecha, n, "salió", origen) for n in salieron])
    con.commit()
    con.close()
    return {"en_bandeja": sorted(actuales), "entraron": entraron, "salieron": salieron}


def informe(ruta=None, dias_alerta=5, hoy=None):
    """Expedientes que siguen en la bandeja y hace cuántos días llegaron."""
    hoy = hoy or _dt.datetime.now()
    con = _conectar(ruta)
    previa = con.execute("SELECT id FROM fotos ORDER BY id DESC LIMIT 1").fetchone()
    filas = []
    if previa:
        for (exp,) in con.execute("SELECT expediente FROM foto_items WHERE foto = ?", (previa[0],)):
            r = con.execute(
                "SELECT fecha FROM eventos WHERE expediente = ? AND evento = 'entró' "
                "ORDER BY id DESC LIMIT 1", (exp,)).fetchone()
            desde = _dt.datetime.fromisoformat(r[0]) if r else hoy
            dias = (hoy - desde).days
            filas.append({"expediente": exp, "desde": desde.strftime("%d/%m/%Y"), "dias": dias,
                          "demorado": dias >= dias_alerta})
    con.close()
    return sorted(filas, key=lambda f: -f["dias"])


def historial(ruta=None, expediente=None):
    con = _conectar(ruta)
    if expediente:
        filas = con.execute("SELECT fecha, expediente, evento, detalle FROM eventos "
                            "WHERE expediente = ? ORDER BY id", (expediente,)).fetchall()
    else:
        filas = con.execute("SELECT fecha, expediente, evento, detalle FROM eventos ORDER BY id").fetchall()
    con.close()
    return filas


def exportar_csv(destino, ruta=None):
    filas = historial(ruta)
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["fecha", "expediente", "evento", "detalle"])
        from .textos import celda_csv
        w.writerows([celda_csv(x) for x in fila] for fila in filas)
    return destino


def _decodificar(valor):
    partes = []
    for texto, codif in email.header.decode_header(valor or ""):
        if isinstance(texto, bytes):
            texto = texto.decode(codif or "utf-8", errors="ignore")
        partes.append(texto)
    return "".join(partes)


def leer_correos(servidor, usuario, clave, remitente="gde", dias=7, ruta=None, carpeta="INBOX"):
    """Lee avisos del GDE desde tu correo, en modo solo lectura, y los registra.

    La clave conviene que sea una "contraseña de aplicación" y que se guarde
    en una variable de entorno, nunca escrita en el código.
    """
    desde = (_dt.date.today() - _dt.timedelta(days=dias)).strftime("%d-%b-%Y")
    imap = imaplib.IMAP4_SSL(servidor)
    imap.login(usuario, clave)
    imap.select(carpeta, readonly=True)
    _, datos = imap.search(None, f'(SINCE "{desde}" FROM "{remitente}")')
    registrados = []
    con = _conectar(ruta)
    for num in datos[0].split():
        _, msg = imap.fetch(num, "(BODY.PEEK[HEADER.FIELDS (SUBJECT DATE)])")
        cabecera = email.message_from_bytes(msg[0][1])
        asunto = _decodificar(cabecera.get("Subject"))
        fecha = cabecera.get("Date", "")
        for n in _numeros(asunto) or ["(sin número)"]:
            ya = con.execute("SELECT 1 FROM eventos WHERE expediente = ? AND detalle = ?",
                             (n, asunto)).fetchone()
            if not ya:
                con.execute("INSERT INTO eventos (fecha, expediente, evento, detalle) VALUES (?, ?, ?, ?)",
                            (fecha, n, "aviso por correo", asunto))
                registrados.append((fecha, n, asunto))
    con.commit()
    con.close()
    imap.logout()
    return registrados
