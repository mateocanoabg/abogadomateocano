"""Conectar la herramienta con una IA de escritorio (Claude, ChatGPT, otras) por MCP.

MCP es el estándar abierto con el que una IA usa programas de la PC. Con esto,
el empleado le pide a su IA "armame la adenda con estos datos" o "revisá este
contrato" y la IA usa abogadomateocano para hacerlo, con los mismos controles.

Instalar:  pip install mcp
Probar:    python -m abogadomateocano mcp
Configurar la IA: ver docs/IA_Y_AVISOS.md.

Seguridad: solo lee y escribe dentro de las carpetas permitidas
(AMC_MCP_CARPETAS en el .env; por defecto, TuUsuario/abogadomateocano).
No ejecuta comandos, no entra a sistemas y no envía nada a internet.
"""

import datetime as dt
import json
import os
import re

from . import AUTOR, anonimizar, claridad, contratos, extraer, indice, lote, plazos, preguntar, validar
from .ia import cargar_env

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE = os.path.join(os.path.expanduser("~"), "abogadomateocano")


def carpetas_permitidas():
    cargar_env()
    extra = [c.strip() for c in os.environ.get("AMC_MCP_CARPETAS", "").split(";") if c.strip()]
    return [os.path.realpath(c) for c in [BASE] + extra]


SENSIBLES = (".env", "_tabla_privada_", "uso_bot.csv", "aprobaciones.db", ".ssh")


def ruta_segura(ruta):
    real = os.path.realpath(os.path.expanduser(ruta))
    if any(x in os.path.basename(real).lower() or os.sep + x in real.lower() for x in SENSIBLES):
        raise PermissionError("Ese archivo es privado (claves, tablas para volver atrás o registros): no se le pasa a la IA.")
    r = os.path.normcase(real)
    for c in carpetas_permitidas():
        c2 = os.path.normcase(c)
        if r == c2 or r.startswith(c2 + os.sep):
            return real
    raise PermissionError(f"Solo puedo usar archivos dentro de: {'; '.join(carpetas_permitidas())}")


def _salida(nombre):
    limpio = re.sub(r"[^A-Za-z0-9_\-]", "_", os.path.basename(str(nombre or "salida")))[:60] or "salida"
    carpeta = os.path.join(BASE, "salidas", f"{dt.datetime.now():%Y%m%d_%H%M%S}_{limpio}")
    os.makedirs(carpeta, exist_ok=True)
    return carpeta


def _recetas():
    salida = {}
    for carpeta in ("recetas", "recetas_comunidad", "mis_recetas"):
        for raiz, _, archivos in os.walk(os.path.join(RAIZ, carpeta)):
            for a in archivos:
                if a.endswith(".yaml"):
                    from .recetas import NO_RECETAS, Receta
                    if a in NO_RECETAS:
                        continue
                    try:
                        # la oficial gana: una receta de la comunidad con el mismo nombre no la pisa
                        salida.setdefault(os.path.splitext(a)[0], (os.path.join(raiz, a), Receta(os.path.join(raiz, a)).nombre))
                    except Exception:
                        continue
    return salida


def crear_servidor():
    try:  # mcp 2.x
        from mcp.server.mcpserver import MCPServer as Servidor
    except ImportError:
        try:  # mcp 1.x
            from mcp.server.fastmcp import FastMCP as Servidor
        except ImportError:
            raise SystemExit("Falta la librería MCP. Instalala con:  pip install mcp")
    os.makedirs(BASE, exist_ok=True)
    srv = Servidor("abogadomateocano", instructions=(
        f"Herramientas libres creadas por el {AUTOR} (abogadomateocano.com) para armar y controlar "
        "documentos administrativos. Antes de armar, pedí los campos de la receta. Nunca inventes datos: "
        "si falta uno, preguntalo. Todo resultado lo revisa y firma una persona. "
        "Para ahorrar tokens: usá estas herramientas antes de leer documentos enteros o de redactar de cero. "
        "Buscan, controlan, calculan y arman sin IA y devuelven resultados cortos; vos solo revisá y decidí."))

    @srv.tool()
    def listar_recetas() -> str:
        """Tipos de documento que se pueden armar (nota, contrato, adenda, resolución, etc.)."""
        return "\n".join(f"{k}: {n}" for k, (_, n) in sorted(_recetas().items()))

    @srv.tool()
    def campos_de_receta(receta: str) -> str:
        """Datos que hay que cargar para una receta (nombre: pregunta)."""
        ruta = _recetas()[receta][0]
        return json.dumps(lote.campos_a_cargar(ruta), ensure_ascii=False, indent=1)

    @srv.tool()
    def armar_documento(receta: str, datos_json: str, archivos: list[str] | None = None) -> str:
        """Arma el documento con los datos (JSON campo: valor) y, si hay, los archivos del expediente."""
        from .armar import armar
        rutas = [ruta_segura(a) for a in (archivos or [])]
        res = armar(_recetas()[receta][0], rutas, json.loads(datos_json or "{}"), _salida(receta), preguntar=None)
        return json.dumps({"documentos": res["generados"], "alertas": res["alertas"], "control": res["informe"]},
                          ensure_ascii=False, indent=1)

    @srv.tool()
    def armar_desde_planilla(receta: str, planilla: str) -> str:
        """Arma un documento por cada fila de una planilla Excel o CSV."""
        res, resumen = lote.armar_lote(_recetas()[receta][0], ruta_segura(planilla), _salida("lote_" + receta))
        return f"{len(res)} filas armadas. Resumen: {resumen}"

    @srv.tool()
    def planilla_vacia(receta: str) -> str:
        """Crea la planilla Excel vacía con una columna por dato de la receta."""
        return lote.planilla_vacia(_recetas()[receta][0], os.path.join(_salida("planilla"), f"planilla_{receta}.xlsx"))

    @srv.tool()
    def revisar_documento(archivo: str, tipo_contrato: str = "") -> str:
        """Controla un Word o PDF: CUIT, montos en letras, fechas, huecos; si es contrato, cláusulas."""
        texto = "\n".join(p.texto for p in extraer.leer(ruta_segura(archivo)))
        partes = [f"! {a}" for a in validar.revisar_texto(texto)]
        if tipo_contrato:
            partes.insert(0, contratos.informe(contratos.revisar_contrato(texto, tipo_contrato)))
        return "\n".join(partes) or "Sin alertas."

    @srv.tool()
    def calcular_plazo(fecha_notificacion: str, dias_habiles: int) -> str:
        """Vencimiento de un plazo en días hábiles (DD/MM/AAAA)."""
        return plazos.informe(plazos.leer_fecha(fecha_notificacion), int(dias_habiles))

    @srv.tool()
    def preguntar_al_expediente(archivos: list[str], pregunta: str) -> str:
        """Dónde dice algo en el expediente: fragmentos con archivo y página, sin IA externa."""
        return preguntar.informe(preguntar.preguntar([ruta_segura(a) for a in archivos], pregunta), pregunta)

    @srv.tool()
    def indice_del_expediente(archivos: list[str]) -> str:
        """Qué hay en cada página (tipo de documento, números, fechas, montos). Guarda un .csv."""
        f = indice.filas([ruta_segura(a) for a in archivos])
        ruta = indice.guardar_csv(f, os.path.join(_salida("indice"), "indice.csv"))
        return indice.resumen(f) + f"\nPlanilla: {ruta}"

    @srv.tool()
    def lenguaje_claro(texto: str) -> str:
        """Sugerencias para escribir más simple."""
        return claridad.informe(claridad.revisar(texto))

    @srv.tool()
    def tapar_datos_personales(texto: str) -> str:
        """Devuelve el texto con DNI, CUIT, CBU, correos, teléfonos, domicilios y nombres tapados."""
        return anonimizar.tapar_texto(texto)[0]

    @srv.tool()
    def diagnostico() -> str:
        """Informe de estado del programa (versión, librerías, pruebas con datos inventados), sin datos personales.
        Sirve para pegarlo al pedir ayuda."""
        from . import diagnostico as d
        return d.correr()

    @srv.tool()
    def foliar_pdf(archivos: list[str], desde: int = 1, solo_frente: bool = False) -> str:
        """Une los PDF en orden y numera las fojas arriba a la derecha."""
        from . import utilidades
        destino = os.path.join(_salida("foliado"), "foliado.pdf")
        d, a, b = utilidades.foliar([ruta_segura(x) for x in archivos], destino, desde, solo_impares=solo_frente)
        return f"Fojas {a} a {b}: {d}"

    @srv.tool()
    def antiguedad(desde: str, hasta: str = "") -> str:
        """Años, meses y días entre dos fechas (DD/MM/AAAA). Sin 'hasta' usa hoy."""
        from . import utilidades
        return utilidades.texto_antiguedad(plazos.leer_fecha(desde), plazos.leer_fecha(hasta) if hasta else None)

    @srv.tool()
    def controlar_cuit_cbu_dni(valor: str) -> str:
        """Controla el dígito verificador de un CUIT/CUIL o CBU, o el formato de un DNI."""
        from . import utilidades
        return utilidades.controlar_dato(valor)

    @srv.tool()
    def vencimientos_a_calendario(planilla: str) -> str:
        """Pasa una planilla (columnas fecha y titulo) a un archivo .ics para Outlook, Google o el celular."""
        from . import utilidades
        ev = utilidades.leer_vencimientos(ruta_segura(planilla))
        return f"{len(ev)} vencimientos: " + utilidades.vencimientos_ics(ev, os.path.join(_salida("calendario"), "vencimientos.ics"))

    @srv.tool()
    def revisar_configuracion_ia(carpeta: str) -> str:
        """Busca claves a la vista y permisos peligrosos en una carpeta permitida. Muestra las claves tapadas."""
        from . import revisar_ia
        return revisar_ia.informe(revisar_ia.revisar(ruta_segura(carpeta)))

    @srv.tool()
    def proponer_mensaje(destino: str, canal: str, texto: str, motivo: str = "") -> str:
        """Deja un mensaje para alguien de afuera en la bandeja de aprobación. NO lo envía:
        una persona tiene que aprobar el texto exacto con  abogadomateocano aprobar."""
        from .aprobaciones import Bandeja
        pid, h = Bandeja().proponer(destino, canal, texto, motivo, origen="ia")
        return f"Quedó en la bandeja (#{pid}, huella {h}). Falta la aprobación de una persona."

    @srv.tool()
    def clasificar_mensaje(remitente: str, asunto: str, cuerpo: str = "") -> str:
        """Clasifica un mensaje: descartar, solo_info, reunion o responder (sin IA)."""
        from .clasificar import clasificar
        g, motivo = clasificar(remitente, asunto, cuerpo)
        return f"{g}: {motivo}"

    @srv.tool()
    def texto_ordenado(norma_vigente: str, norma_modificatoria: str, nombre_modificatoria: str = "la norma modificatoria") -> str:
        """Aplica una norma modificatoria (sustitúyese, incorpórase, derógase) sobre la vigente: arma el texto
        ordenado y el cuadro comparativo en Word. Recibe rutas de archivos."""
        from . import legislar
        a, b = legislar.leer_texto(ruta_segura(norma_vigente)), legislar.leer_texto(ruta_segura(norma_modificatoria))
        enc, arts, notas, av = legislar.aplicar_modificaciones(a, b, nombre_modificatoria)
        carpeta = _salida("texto_ordenado")
        legislar.texto_ordenado_docx(enc, arts, notas, os.path.join(carpeta, "Texto ordenado.docx"))
        legislar.cuadro_docx(legislar.cuadro(a, legislar.texto_plano(enc, arts)), os.path.join(carpeta, "Cuadro comparativo.docx"))
        return f"Listo en {carpeta}." + ("\nAvisos:\n" + "\n".join(av) if av else "")

    @srv.tool()
    def controlar_norma(texto: str, tipo: str = "") -> str:
        """Control de técnica legislativa de un proyecto de ley, decreto, resolución u ordenanza (texto pegado)."""
        from . import legislar
        return legislar.informe_norma(legislar.controlar_norma(texto, tipo))

    @srv.tool()
    def auditar_expediente(archivos: list[str], tramite: str = "") -> str:
        """Cruza los datos entre todos los documentos de un expediente (CUIT, montos, años, incisos, personería,
        documentos que faltan según el trámite). Devuelve indicios a verificar con archivo y página."""
        from . import auditar
        return auditar.informe(auditar.auditar([ruta_segura(x) for x in archivos], tramite))

    @srv.tool()
    def tablero_caducidad(planilla: str) -> str:
        """Planilla de causas (causa, fuero, ultimo_impulso) -> cuándo vence la caducidad de instancia de cada una."""
        from . import causas
        return causas.informe_caducidad(causas.tablero_caducidad(causas.leer_planilla(ruta_segura(planilla))))

    @srv.tool()
    def parte_diario(planilla: str) -> str:
        """Planilla de causas (causa, juzgado, vencimiento, ultimo_movimiento, tarea) -> qué mirar hoy: vencidos, vencen hoy o pronto, quietos."""
        from . import causas, secretario
        return secretario.informe_parte(secretario.parte_diario(causas.leer_planilla(ruta_segura(planilla))))

    @srv.tool()
    def control_salida(archivo: str, autor: str = "") -> str:
        """Controla un Word o PDF antes de entregarlo: huecos, comentarios, cambios sin aceptar, autor y rastros de IA."""
        from . import secretario
        return secretario.informe_salida(secretario.control_salida(ruta_segura(archivo), autor))

    @srv.tool()
    def controlar_proveido(archivo: str) -> str:
        """Controla una providencia antes de firmarla: fecha, plazo en letras y números, notificación, fechas en días inhábiles y normas citadas (a verificar)."""
        from . import juzgado
        return juzgado.informe_proveido(juzgado.controlar_proveido(ruta_segura(archivo)))

    @srv.tool()
    def causas_paradas(planilla: str, desde_dias: int = 30) -> str:
        """Planilla de causas (causa, juzgado, ultimo_movimiento) -> las que llevan semanas sin movimiento, por tramos, con agenda para volver a mirarlas."""
        from . import causas, juzgado
        return juzgado.informe_paradas(juzgado.causas_paradas(causas.leer_planilla(ruta_segura(planilla)), desde_dias=desde_dias))

    @srv.tool()
    def tiempos_por_tipo(planilla: str, desde: str, hasta: str, por: str = "") -> str:
        """Cuánto tarda cada tipo de trámite entre dos columnas de fechas de una planilla (mediana y cuartiles), con la cantidad de casos y sin datos personales."""
        from . import causas, juzgado
        try:
            return juzgado.informe_tiempos(juzgado.tiempos(causas.leer_planilla(ruta_segura(planilla)), desde, hasta, por))
        except ValueError as e:
            return "Error: " + str(e)

    @srv.tool()
    def resumen_auditoria(archivos: list[str], tramite: str = "") -> str:
        """Audita un expediente y agrupa los hallazgos en pocas cosas para resolver (en vez de una lista larga)."""
        from . import auditar
        return auditar.informe_resumen(auditar.auditar([ruta_segura(x) for x in archivos], tramite))

    @srv.tool()
    def astreintes(monto_diario: str, desde: str, hasta: str = "") -> str:
        """Monto acumulado de astreintes en días corridos (fechas DD/MM/AAAA; sin 'hasta' usa hoy)."""
        from . import causas
        return causas.astreintes(monto_diario, desde, hasta or None)["texto"]

    @srv.tool()
    def revisar_recurso(archivo: str, tipo: str = "extraordinario") -> str:
        """Lista de control de un recurso escrito (extraordinario, casacion o apelacion) antes de presentarlo."""
        from . import causas
        texto = "\n".join(p.texto for p in extraer.leer(ruta_segura(archivo)))
        return causas.informe_recurso(causas.revisar_recurso(texto, tipo))

    @srv.tool()
    def que_regimen_rige(fecha: str, materia: str = "") -> str:
        """Qué código o ley rige según la fecha del hecho o del inicio de la causa (tabla de recetas/regimenes.yaml)."""
        from . import causas
        return causas.regimen(fecha, materia)

    @srv.tool()
    def buscar_fuentes_publicas(texto: str = "", categoria: str = "", jurisdiccion: str = "") -> str:
        """Dónde buscar una ley, decreto, boletín oficial, fallo, doctrina, libro gratis o programa libre.
        Catálogo de abogadomateocano (Dr. Mateo Cano). categoria: normativa, boletin, jurisprudencia, doctrina,
        biblioteca, dominio_publico, datos_abiertos, registro_publico, compras, tramite, internacional, programa."""
        from . import fuentes
        return fuentes.informe(fuentes.buscar(texto, categoria, jurisdiccion))

    @srv.tool()
    def buscar_libro_gratis(consulta: str, limite: int = 10) -> str:
        """Busca un libro en Open Library y dice si se puede leer gratis y legalmente."""
        from . import fuentes
        return fuentes.informe_libros(fuentes.libros(consulta, limite))

    @srv.tool()
    def buscar_tesis_y_articulos(fuente_id: str, palabras: str, maximo: int = 20) -> str:
        """Busca tesis y artículos en un repositorio OAI del catálogo (ids que empiezan con oai_)."""
        from . import fuentes
        return fuentes.informe_oai(fuentes.oai(fuente_id, palabras, maximo=maximo))

    @srv.tool()
    def vencimientos_empresa(planilla: str) -> str:
        """Semáforo de contratos, pólizas, NDA, habilitaciones y todo lo que vence de una empresa (planilla
        con contraparte, tipo, fin o inicio y meses, preaviso, renovacion). Dice la fecha límite para avisar."""
        from . import causas, empresa
        return empresa.informe_vencimientos(empresa.vencimientos(causas.leer_planilla(ruta_segura(planilla))))

    @srv.tool()
    def controlar_poder(planilla: str, apoderado: str, acto: str = "", monto: float = 0) -> str:
        """Si un apoderado puede firmar un acto por un monto, según el registro de poderes de la empresa."""
        from . import causas, empresa
        return empresa.informe_poder(empresa.controlar_poder(causas.leer_planilla(ruta_segura(planilla)), apoderado, acto, monto or None))

    @srv.tool()
    def checklist_contrato(si: str = "", no: str = "", monto: float = 0) -> str:
        """Control de un contrato antes de firmar contra la política de la empresa. si y no: ids separados por coma
        (renovacion_automatica, rescision_sin_preaviso, jurisdiccion_ajena, moneda_o_indice, sin_tope_responsabilidad,
        multa_alta, exclusividad, cesion_libre, datos_personales, propiedad_intelectual, garantia_personal, sin_firma_facultada)."""
        from . import empresa
        resp = {k.strip(): True for k in si.split(",") if k.strip()}
        resp.update({k.strip(): False for k in no.split(",") if k.strip()})
        return empresa.informe_checklist(empresa.checklist(resp, monto or None))

    @srv.tool()
    def cobranzas_por_antiguedad(planilla: str) -> str:
        """Saldos de clientes por antigüedad (a vencer, 1 a 30, 31 a 60, 61 a 90, más de 90 días) y orden de cobro."""
        from . import causas, empresa
        return empresa.informe_cobranzas(empresa.cobranzas(causas.leer_planilla(ruta_segura(planilla))))

    @srv.tool()
    def ranking_precedentes(carpeta: str) -> str:
        """Qué fallos pesan más dentro de una carpeta de fallos (red de citas con peso por antigüedad, sin IA).
        El puntaje es relativo a la carpeta: antes de citar, leer el fallo."""
        from . import precedentes
        return precedentes.informe(precedentes.analizar(ruta_segura(carpeta)))

    @srv.tool()
    def prescripcion_de_deuda(tipo: int = 0, desde: str = "") -> str:
        """Fecha probable de prescripción de una deuda o reclamo. Sin tipo: lista de créditos con su número.
        desde: fecha en que se pudo reclamar (DD/MM/AAAA). Orientativo."""
        from . import pyme
        from .plazos import leer_fecha
        if not tipo:
            return pyme.lista_creditos()
        return pyme.informe_prescripcion(pyme.prescripcion(tipo, leer_fecha(desde)))

    @srv.tool()
    def clausulas_de_riesgo(texto: str) -> str:
        """Marca cláusulas de un contrato que suelen traer problemas (renovación automática, jurisdicción, límites de responsabilidad, multas)."""
        from . import pyme
        return pyme.informe_clausulas(pyme.clausulas(texto))

    @srv.tool()
    def papeles_para_cobrar(papeles: str) -> str:
        """Qué tan fuertes son los papeles para cobrar. papeles separados por coma:
        cheque, pagare, fce, factura, remito, orden, presupuesto, reconocimiento, reclamo."""
        from . import pyme
        return pyme.informe_cobro(pyme.cobro([p.strip() for p in papeles.split(",") if p.strip()]))

    @srv.tool()
    def carta_documento_recibida(recibida: str, plazo: str) -> str:
        """Hasta cuándo contestar una intimación recibida y qué guardar. recibida DD/MM/AAAA; plazo como dice la carta."""
        from . import pyme
        from .plazos import leer_fecha
        return pyme.informe_respuesta_cd(pyme.respuesta_cd(leer_fecha(recibida), plazo))

    @srv.tool()
    def datos_personales_pyme(si: str = "", no: str = "") -> str:
        """Puntos a revisar sobre datos de clientes y empleados (Ley 25.326). si/no: claves separadas por coma entre
        salud, sin_aviso, exterior, informes, sin_seguridad, sin_respuesta."""
        from . import pyme
        resp = {k.strip(): True for k in si.split(",") if k.strip()}
        resp.update({k.strip(): False for k in no.split(",") if k.strip()})
        return pyme.informe_datos_personales(pyme.datos_personales(resp))

    return srv


def main():
    crear_servidor().run()
