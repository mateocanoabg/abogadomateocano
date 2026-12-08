"""Bandeja de aprobación: nada sale sin que una persona apruebe el texto exacto.

Un agente (o el bot) propone un mensaje para alguien de afuera. Queda como borrador con
una huella (sha256) del texto. La persona aprueba esa huella. Si el texto cambia después,
la aprobación vieja ya no sirve. Cada mensaje aprobado se puede retirar para enviar una
sola vez, y queda el recibo. Todo en un archivo local (aprobaciones.db), sin internet.

Idea adaptada del patrón "operator-approval-loop" del proyecto ECC (licencia MIT, ver NOTICE).
Código escrito de cero.
"""

import datetime as dt
import hashlib
import os
import secrets
import sqlite3

RUTA_POR_DEFECTO = os.path.join(os.path.expanduser("~"), "abogadomateocano", "aprobaciones.db")
MAX_TEXTO = 20000
ESTADOS = ("borrador", "aprobado", "rechazado", "retirado", "enviado")


class ErrorAprobacion(Exception):
    pass


def huella(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _ahora():
    return dt.datetime.now().isoformat(timespec="seconds")


def _limpiar(valor, tope, nombre):
    valor = "".join(c for c in str(valor or "") if c in "\n\t" or ord(c) >= 32).strip()
    if not valor:
        raise ErrorAprobacion(f"Falta {nombre}")
    if len(valor) > tope:
        raise ErrorAprobacion(f"{nombre} es demasiado largo ({len(valor)} caracteres; máximo {tope})")
    return valor


class Bandeja:
    def __init__(self, ruta=None):
        self.ruta = ruta or RUTA_POR_DEFECTO
        os.makedirs(os.path.dirname(os.path.abspath(self.ruta)), exist_ok=True)
        self.db = sqlite3.connect(self.ruta, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS pedidos(
            id INTEGER PRIMARY KEY, destino TEXT NOT NULL, canal TEXT NOT NULL, texto TEXT NOT NULL,
            huella TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1, estado TEXT NOT NULL,
            motivo TEXT, origen TEXT, creado TEXT, actualizado TEXT);
        CREATE TABLE IF NOT EXISTS decisiones(
            id INTEGER PRIMARY KEY, pedido INTEGER NOT NULL, version INTEGER NOT NULL, huella TEXT NOT NULL,
            decision TEXT NOT NULL, quien TEXT NOT NULL, cuando TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS envios(
            pedido INTEGER NOT NULL, version INTEGER NOT NULL, ficha TEXT NOT NULL, retirado TEXT NOT NULL,
            enviado TEXT, recibo TEXT, PRIMARY KEY(pedido, version));
        """)

    def proponer(self, destino, canal, texto, motivo="", origen="agente"):
        """Guarda un borrador. Si ya había uno abierto para el mismo destino y canal, lo reemplaza
        y sube la versión: cualquier aprobación anterior deja de valer."""
        destino = _limpiar(destino, 200, "el destino")
        canal = _limpiar(canal, 50, "el canal")
        texto = _limpiar(texto, MAX_TEXTO, "el texto")
        h = huella(texto)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            fila = self.db.execute("SELECT id, version FROM pedidos WHERE destino=? AND canal=? AND estado IN "
                                   "('borrador','aprobado')", (destino, canal)).fetchone()
            if fila:
                self.db.execute("UPDATE pedidos SET texto=?, huella=?, version=version+1, estado='borrador', "
                                "motivo=?, origen=?, actualizado=? WHERE id=?",
                                (texto, h, motivo, origen, _ahora(), fila["id"]))
                pid = fila["id"]
            else:
                pid = self.db.execute("INSERT INTO pedidos(destino, canal, texto, huella, estado, motivo, origen, "
                                      "creado, actualizado) VALUES(?,?,?,?, 'borrador', ?,?,?,?)",
                                      (destino, canal, texto, h, motivo, origen, _ahora(), _ahora())).lastrowid
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        return pid, h[:10]

    def pendientes(self):
        return [dict(f) for f in self.db.execute(
            "SELECT id, destino, canal, motivo, substr(huella,1,10) AS huella, version, texto "
            "FROM pedidos WHERE estado='borrador' ORDER BY id")]

    def _decidir(self, pid, huella_vista, quien, decision):
        quien = _limpiar(quien, 100, "quién decide")
        huella_vista = (huella_vista or "").strip().lower()
        if len(huella_vista) < 8:
            raise ErrorAprobacion("Indicá al menos 8 caracteres de la huella del texto que leíste")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            f = self.db.execute("SELECT * FROM pedidos WHERE id=?", (pid,)).fetchone()
            if not f:
                raise ErrorAprobacion("No existe ese pedido")
            if f["estado"] != "borrador":
                raise ErrorAprobacion(f"El pedido está {f['estado']}, no se puede decidir")
            if not f["huella"].startswith(huella_vista):
                raise ErrorAprobacion("El texto cambió desde que lo leíste: volvé a leerlo")
            self.db.execute("INSERT INTO decisiones(pedido, version, huella, decision, quien, cuando) "
                            "VALUES(?,?,?,?,?,?)", (pid, f["version"], f["huella"], decision, quien, _ahora()))
            self.db.execute("UPDATE pedidos SET estado=?, actualizado=? WHERE id=?",
                            ("aprobado" if decision == "aprobar" else "rechazado", _ahora(), pid))
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def aprobar(self, pid, huella_vista, quien):
        self._decidir(pid, huella_vista, quien, "aprobar")

    def rechazar(self, pid, huella_vista, quien):
        self._decidir(pid, huella_vista, quien, "rechazar")

    def retirar(self, pid):
        """Entrega el texto aprobado para enviarlo UNA sola vez. Devuelve (ficha, destino, canal, texto)."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            f = self.db.execute("SELECT * FROM pedidos WHERE id=?", (pid,)).fetchone()
            if not f or f["estado"] != "aprobado":
                raise ErrorAprobacion("Solo se puede retirar un pedido aprobado")
            d = self.db.execute("SELECT * FROM decisiones WHERE pedido=? ORDER BY id DESC LIMIT 1", (pid,)).fetchone()
            if not d or d["decision"] != "aprobar" or d["version"] != f["version"] or d["huella"] != f["huella"]:
                raise ErrorAprobacion("La aprobación no corresponde al texto actual")
            if huella(f["texto"]) != f["huella"]:
                raise ErrorAprobacion("El texto guardado no coincide con su huella")
            ficha = secrets.token_hex(8)
            try:
                self.db.execute("INSERT INTO envios(pedido, version, ficha, retirado) VALUES(?,?,?,?)",
                                (pid, f["version"], ficha, _ahora()))
            except sqlite3.IntegrityError:
                raise ErrorAprobacion("Ese mensaje ya fue retirado para enviar")
            self.db.execute("UPDATE pedidos SET estado='retirado', actualizado=? WHERE id=?", (_ahora(), pid))
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        return ficha, f["destino"], f["canal"], f["texto"]

    def marcar_enviado(self, pid, ficha, recibo="ok"):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            e = self.db.execute("SELECT * FROM envios WHERE pedido=? AND ficha=? AND enviado IS NULL",
                                (pid, ficha)).fetchone()
            if not e:
                raise ErrorAprobacion("Ficha inválida o ya usada")
            self.db.execute("UPDATE envios SET enviado=?, recibo=? WHERE pedido=? AND ficha=?",
                            (_ahora(), str(recibo)[:500], pid, ficha))
            self.db.execute("UPDATE pedidos SET estado='enviado', actualizado=? WHERE id=?", (_ahora(), pid))
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def historial(self, pid):
        return [dict(f) for f in self.db.execute(
            "SELECT version, decision, quien, cuando, substr(huella,1,10) AS huella FROM decisiones "
            "WHERE pedido=? ORDER BY id", (pid,))]
