"""Uso por consola: python -m abogadomateocano <comando> ...

Comandos:
  armar      arma los documentos de una receta con los PDF del expediente
  revisar    controla un Word o PDF ya escrito (propio o ajeno)
  contrato   controla un contrato: cláusulas que faltan y cláusulas peligrosas
  bandeja    registra la bandeja pegada y muestra lo que lleva más días
  correos    lee avisos del GDE desde tu correo (solo lectura)
  pase       arma un texto de pase para copiar
  ensenar    convierte un Word viejo en plantilla y crea su receta
  panel      abre la app en el navegador (recomendado)
  comparar   muestra qué cambió entre dos versiones de un documento
  limpiar    saca autor, comentarios y datos ocultos de un Word o PDF
  ia         prueba la IA configurada o resume un expediente
  ventana    abre la ventana simple (sin navegador)
  lote       arma un documento por cada fila de una planilla (Excel o CSV)
  plazo      calcula el vencimiento de un plazo en días hábiles
  preguntar  busca en el expediente dónde dice algo (con página), sin IA
  indice     arma el índice del expediente: qué hay en cada página
  claro      sugerencias de lenguaje claro para un documento
  tapar      tapa datos personales antes de publicar o compartir
  bot        usar la herramienta desde el celular por Telegram
  mcp        conectar la herramienta con una IA de escritorio (MCP)
  conectar   muestra o escribe la configuración para tu IA (Claude, Cursor y otras)
  norma      leyes, decretos y ordenanzas: texto ordenado, cuadro comparativo, control y proyecto
  auditar    cruza los datos de todos los documentos de un expediente
  parte      parte del día: qué vence, qué está vencido y qué está quieto, desde una planilla
  escrito    escrito corto de una página (pronto despacho, prórroga, copias, autorización...)
  controlar  controla un Word o PDF antes de entregarlo (huecos, comentarios, rastros)
  caducidad  tablero de caducidad de instancia desde una planilla de causas
  astreintes cuánto se acumuló de astreintes
  recurso    lista de control de un recurso antes de presentarlo
  regimen    qué código o ley rige según la fecha
"""

import argparse
import json
import os
import sys

from . import CONTACTO, FIRMA, WEB, __version__, armar as _armar, avisos, documentos, bitacora, contratos, ensenar, extraer, ia, pases, validar
from . import anonimizar, claridad, indice, lote, plazos, preguntar

def textos_leer_fecha(texto):
    from . import textos
    f = textos.leer_fecha(texto)
    if f is None:
        raise SystemExit("Fecha no reconocida. Usá DD/MM/AAAA")
    return f


BANNER = f"""
  ==========================================================
    ABOGADOMATEOCANO {__version__}
    Creado por el Dr. Mateo Cano, abogado (Catamarca)
    Libre y gratis - abogadomateocano.com
  ==========================================================
"""

SERVICIOS = f"""
  ¿Querés que abogadomateocano funcione en tu oficina sin perder tiempo?

  El programa es y seguirá siendo gratis. Lo que ofrece el Dr. Mateo Cano,
  abogado y autor de abogadomateocano, es el trabajo alrededor:

  Para organismos y municipios
    - Puesta en marcha: instalación, plantillas y recetas propias, capacitación.
    - Soporte y actualizaciones con abono mensual, por organismo.
    - Técnica legislativa: proyectos, textos ordenados, cuadros comparativos.
    - Auditoría de expedientes y contratos con informe de hallazgos.

  Para empresas y estudios
    - Prevención laboral del lado de la empresa: tablero de causas, revisión
      previa de despidos y sanciones, protocolos, auditoría de legajos.
    - Revisión y redacción de contratos. Cobro de cheques, pagarés y facturas.
    - Control de proveedores con registros públicos.

  Primer paso: una charla corta para ver qué tareas se repiten en tu oficina.
  Detalle completo: docs/SERVICIOS.md
  Contacto: {CONTACTO} - {WEB}
"""


def _preguntar(nombre, pregunta):
    if not sys.stdin.isatty():
        return None
    try:
        return input(f"  {pregunta}: ").strip() or None
    except EOFError:
        return None


def _leer_datos(ruta):
    if not ruta:
        return {}
    with open(ruta, encoding="utf-8") as f:
        if ruta.endswith(".json"):
            return json.load(f)
        import yaml
        return yaml.safe_load(f) or {}


def _ruta_pases():
    for c in (os.path.join(os.getcwd(), "recetas", "pases.yaml"), pases.RUTA):
        if os.path.exists(c):
            return c
    return pases.RUTA


def main(argv=None):
    p = argparse.ArgumentParser(prog="abogadomateocano", description=BANNER,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=FIRMA)
    sub = p.add_subparsers(dest="comando")

    a = sub.add_parser("armar", help="armar documentos con una receta")
    a.add_argument("receta")
    a.add_argument("archivos", nargs="*", help="PDF, Word o imágenes del expediente")
    a.add_argument("--datos", help="archivo .yaml o .json con datos cargados a mano")
    a.add_argument("--salida", default="salida")
    a.add_argument("--autor", default="", help="autor que queda en las propiedades del Word")
    a.add_argument("--sin-ocr", action="store_true")

    r = sub.add_parser("revisar", help="controlar un documento ya escrito")
    r.add_argument("archivos", nargs="+")

    k = sub.add_parser("contrato", help="controlar un contrato")
    k.add_argument("archivo")
    k.add_argument("--tipo", default="general", help="ver tipos con: contrato --tipos x")
    k.add_argument("--tipos", action="store_true", help="listar los tipos de contrato")

    b = sub.add_parser("bandeja", help="registrar la bandeja pegada (o desde un .txt)")
    b.add_argument("--archivo", help="txt con la bandeja copiada; sin esto, se lee lo que pegues")
    b.add_argument("--dias", type=int, default=5, help="días desde los que se marca para mirar")
    b.add_argument("--csv", help="exportar el historial a este .csv")
    b.add_argument("--db", help="ruta de la bitácora (por defecto en tu carpeta de usuario)")
    b.add_argument("--avisar", action="store_true", help="enviar el resumen por Telegram")

    c = sub.add_parser("correos", help="leer avisos del GDE de tu correo (solo lectura)")
    c.add_argument("--servidor", required=True)
    c.add_argument("--usuario", required=True)
    c.add_argument("--remitente", default="gde")
    c.add_argument("--dias", type=int, default=7)
    c.add_argument("--db")

    s = sub.add_parser("pase", help="armar un texto de pase")
    s.add_argument("clave", nargs="?")
    s.add_argument("--dato", action="append", default=[], help="campo=valor")

    e = sub.add_parser("ensenar", help="convertir un Word viejo en plantilla + receta")
    e.add_argument("documento")
    e.add_argument("--cambia", action="append", default=[],
                   help='"texto que cambia=nombre_campo" (repetir por cada dato)')
    e.add_argument("--nombre", default="Documento nuevo")
    e.add_argument("--carpeta", default="mis_recetas")

    cp = sub.add_parser("comparar", help="comparar dos versiones")
    cp.add_argument("version1")
    cp.add_argument("version2")
    cp.add_argument("--html", default="comparacion.html")
    lp = sub.add_parser("limpiar", help="limpiar datos ocultos")
    lp.add_argument("archivos", nargs="+")
    lp.add_argument("--autor", default="")
    sub.add_parser("ventana", help="abrir la ventana simple")
    pn = sub.add_parser("panel", help="abrir la app en el navegador")
    pn.add_argument("--puerto", type=int, default=8765)
    pn.add_argument("--sin-navegador", action="store_true")
    i = sub.add_parser("ia", help="probar la IA o resumir un expediente")
    i.add_argument("archivos", nargs="*", help="sin archivos, solo prueba la conexión")

    lo = sub.add_parser("lote", help="un documento por fila de una planilla")
    lo.add_argument("receta")
    lo.add_argument("planilla", nargs="?", help=".xlsx o .csv con una columna por dato")
    lo.add_argument("--vacia", help="crear la planilla vacía de la receta en este archivo (.xlsx o .csv)")
    lo.add_argument("--salida", default="salida_lote")
    lo.add_argument("--autor", default="")
    pl = sub.add_parser("plazo", help="vencimiento en días hábiles")
    pl.add_argument("fecha", help="fecha de notificación DD/MM/AAAA")
    pl.add_argument("dias", type=int)
    pr = sub.add_parser("preguntar", help="dónde dice algo en el expediente")
    pr.add_argument("pregunta")
    pr.add_argument("archivos", nargs="+")
    pr.add_argument("-n", type=int, default=5)
    ix = sub.add_parser("indice", help="índice del expediente")
    ix.add_argument("archivos", nargs="+")
    ix.add_argument("--csv", default="indice_expediente.csv")
    cl = sub.add_parser("claro", help="lenguaje claro")
    cl.add_argument("archivos", nargs="+")
    tp = sub.add_parser("tapar", help="tapar datos personales")
    tp.add_argument("archivos", nargs="+")
    tp.add_argument("--salida", default="tapados")
    sub.add_parser("diagnostico", help="informe para pedir ayuda, sin datos personales")
    fo = sub.add_parser("foliar", help="unir PDF y numerar las fojas")
    fo.add_argument("archivos", nargs="+")
    fo.add_argument("--desde", type=int, default=1)
    fo.add_argument("--dorso", action="store_true", help="numerar solo el frente de cada hoja")
    fo.add_argument("--salida", default="foliado.pdf")
    se = sub.add_parser("separar", help="separar un PDF por páginas")
    se.add_argument("archivo")
    se.add_argument("--paginas", default=None, help="por ejemplo 1-3,4,5-9")
    se.add_argument("--salida", default="separados")
    wp = sub.add_parser("pdf", help="pasar Word a PDF (con Word o LibreOffice de la PC)")
    wp.add_argument("archivos", nargs="+")
    pw = sub.add_parser("word", help="pasar un PDF a Word editable (los escaneados, con OCR si hay Tesseract)")
    pw.add_argument("archivos", nargs="+")
    pw.add_argument("--sin-ocr", action="store_true")
    an = sub.add_parser("antiguedad", help="años, meses y días entre dos fechas")
    an.add_argument("desde")
    an.add_argument("hasta", nargs="?")
    da = sub.add_parser("dato", help="controlar CUIT, CUIL, CBU o DNI")
    da.add_argument("valores", nargs="+")
    ca = sub.add_parser("calendario", help="vencimientos de una planilla a un archivo .ics")
    ca.add_argument("planilla")
    ca.add_argument("--salida", default="vencimientos.ics")
    op = sub.add_parser("opinion", help="enviar una opinión, idea o error (lo ves antes y lo enviás vos)")
    op.add_argument("texto", nargs="*")
    op.add_argument("--tipo", choices=["opinion", "idea", "error"], default="opinion")
    op.add_argument("--sin-diagnostico", action="store_true")
    ri = sub.add_parser("revisar-ia", help="buscar claves a la vista y permisos peligrosos de la IA")
    ri.add_argument("carpeta", nargs="?", default=".")
    ap = sub.add_parser("aprobar", help="bandeja de mensajes que esperan tu aprobación")
    ap.add_argument("--db", default=None)
    ap.add_argument("--id", type=int)
    ap.add_argument("--huella")
    ap.add_argument("--rechazar", action="store_true")
    ap.add_argument("--quien", default="titular")
    sub.add_parser("bot", help="usar desde el celular por Telegram")
    sub.add_parser("mcp", help="servidor MCP para una IA de escritorio")
    cn = sub.add_parser("conectar", help="configuración para conectar tu IA por MCP")
    cn.add_argument("--escribir", choices=["claude", "cursor"], default="", help="sumarla al archivo de esa IA (guarda una copia)")
    no = sub.add_parser("norma", help="técnica legislativa: ordenar, comparar, controlar, proyecto, lista")
    no.add_argument("accion", choices=["ordenar", "comparar", "controlar", "proyecto", "lista"])
    no.add_argument("archivos", nargs="*", help="ordenar/comparar: vigente y modificatoria; controlar: el proyecto")
    no.add_argument("--tipo", default="", help="ley, decreto, resolucion u ordenanza")
    no.add_argument("--datos", help="proyecto: .yaml o .json con titulo, visto, considerandos, articulado...")
    no.add_argument("--nombre", default="la norma modificatoria", help="ordenar: cómo citar la modificatoria")
    no.add_argument("--salida", default=".")
    au = sub.add_parser("auditar", help="cruzar los datos entre todos los documentos de un expediente")
    au.add_argument("archivos", nargs="*")
    au.add_argument("--tramite", default="", help="tipo de trámite (ver --tramites)")
    au.add_argument("--tramites", action="store_true", help="listar los tipos de trámite")
    au.add_argument("--anio", type=int)
    au.add_argument("--csv", help="guardar los hallazgos en una planilla CSV")
    au.add_argument("--resumen", action="store_true", help="agrupar los hallazgos en pocas cosas para resolver")
    pa = sub.add_parser("parte", help="parte del día desde una planilla (causa, juzgado, vencimiento, ultimo_movimiento, tarea)")
    pa.add_argument("planilla")
    pa.add_argument("--word", help="guardarlo también como Word")
    pa.add_argument("--hoy", help="fecha de hoy DD/MM/AAAA (para probar)")
    es = sub.add_parser("escrito", help="escrito corto de una página")
    es.add_argument("tipo", nargs="?", default="")
    es.add_argument("--dato", action="append", default=[], help="clave=valor (se repite)")
    es.add_argument("--salida", default="Escrito.docx")
    co = sub.add_parser("controlar", help="controlar un Word o PDF antes de entregarlo")
    co.add_argument("archivo")
    co.add_argument("--autor", default="", help="autor que debe figurar en el archivo")
    co.add_argument("--estricto", action="store_true", help="avisar también rayas largas y comillas angulares")
    cd = sub.add_parser("caducidad", help="tablero de caducidad (planilla: causa, fuero, ultimo_impulso)")
    cd.add_argument("planilla")
    cd.add_argument("--aviso", type=int, default=30, help="avisar si vence en menos de N días")
    at = sub.add_parser("astreintes", help="monto acumulado de astreintes")
    at.add_argument("monto_diario")
    at.add_argument("desde")
    at.add_argument("hasta", nargs="?")
    at.add_argument("--tope", type=float)
    rc = sub.add_parser("recurso", help="lista de control de un recurso escrito")
    rc.add_argument("archivo")
    rc.add_argument("--tipo", default="extraordinario", help="extraordinario, casacion o apelacion")
    rg = sub.add_parser("regimen", help="qué norma rige según la fecha")
    rg.add_argument("fecha")
    rg.add_argument("--materia", default="")
    fu = sub.add_parser("fuentes", help="dónde buscar leyes, boletines, fallos, doctrina y libros gratis y legales")
    fu.add_argument("texto", nargs="*", help="palabras para buscar en el catálogo")
    fu.add_argument("--categoria", default="", help="normativa, boletin, jurisprudencia, doctrina, biblioteca, programa...")
    fu.add_argument("--jurisdiccion", default="", help="Nación, Catamarca, Córdoba, Exterior...")
    fu.add_argument("--resumen", action="store_true", help="cuántas fuentes hay por tipo")
    fu.add_argument("--libros", default="", help="buscar libros en Open Library y ver si se leen gratis")
    fu.add_argument("--oai", default="", help="id de un repositorio OAI del catálogo (o su dirección)")
    fu.add_argument("--palabras", default="", help="palabras para --oai")
    fu.add_argument("--paginas", type=int, default=5)
    fu.add_argument("--chequear", action="store_true", help="probar si las direcciones encontradas responden")
    fu.add_argument("--markdown", action="store_true", help="rehacer docs/FUENTES_PUBLICAS.md")
    de = sub.add_parser("despacho", help="providencia, cédula u oficio de una página con huecos (sin tipo: la lista)")
    de.add_argument("tipo", nargs="?", default="")
    de.add_argument("--dato", action="append", default=[], help="clave=valor (se repite)")
    de.add_argument("--salida", default="Despacho.docx")
    pv = sub.add_parser("proveido", help="controlar una providencia antes de firmarla (archivo o texto)")
    pv.add_argument("origen")
    pv.add_argument("--hoy", default="", help="fecha de hoy DD/MM/AAAA (para probar)")
    pd = sub.add_parser("paradas", help="causas sin movimiento y agenda de impulso (planilla: causa, juzgado, ultimo_movimiento)")
    pd.add_argument("planilla")
    pd.add_argument("--desde", type=int, default=30, help="mostrar las que llevan N días o más sin movimiento")
    pd.add_argument("--csv", help="guardar la agenda en una planilla")
    pd.add_argument("--hoy", default="", help="fecha de hoy DD/MM/AAAA (para probar)")
    ti = sub.add_parser("tiempos", help="cuánto tarda cada tipo de trámite, desde una planilla, sin datos personales")
    ti.add_argument("planilla")
    ti.add_argument("--desde", required=True, help="columna con la fecha de inicio")
    ti.add_argument("--hasta", required=True, help="columna con la fecha de fin")
    ti.add_argument("--por", default="", help="columna que agrupa (tipo de proceso, materia)")
    ti.add_argument("--minimo", type=int, default=5, help="menos casos que esto: sin cifras")
    ti.add_argument("--csv", help="guardar la tabla anónima")
    ti.add_argument("--hoy", default="", help="fecha de corte DD/MM/AAAA (para probar)")
    sub.add_parser("servicios", help="soporte, instalación y servicios profesionales del autor")

    from . import cli_empresa
    cli_empresa.agregar(sub)
    args = p.parse_args(argv)
    for flujo in (sys.stdout, sys.stderr):  # en Windows, con la salida a un archivo, un caracter raro no corta el programa
        try:
            flujo.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if args.comando == "mcp":  # por MCP la salida estándar es del protocolo: nada de carteles
        from .mcp_servidor import main as mcp_main
        return mcp_main()
    print(BANNER)
    from . import opinion as _opinion
    _opinion.contar(args.comando)

    if args.comando == "conectar":
        from . import conectar
        try:
            print(conectar.correr(args.escribir))
        except ValueError as e:
            print(e)
            return 1
        return 0
    if args.comando == "diagnostico":
        from . import diagnostico
        texto = diagnostico.correr()
        print(texto)
        diagnostico.guardar(texto)
        print("\nGuardado en la carpeta actual como diagnostico.txt")
        return 0
    if args.comando in ("foliar", "separar", "antiguedad", "dato", "calendario", "pdf", "word"):
        from . import utilidades
        if args.comando == "pdf":
            for a in args.archivos:
                print("  -", utilidades.word_a_pdf(a))
        elif args.comando == "word":
            for a in args.archivos:
                d, n, o, v = utilidades.pdf_a_word(a, ocr=not args.sin_ocr)
                print(f"  - {d} ({n} páginas, {o} leídas con OCR)")
                if v:
                    print("    Sin texto legible en las páginas:", ", ".join(map(str, v)), "(¿está instalado Tesseract?)")
        elif args.comando == "foliar":
            d, a, b = utilidades.foliar(args.archivos, args.salida, args.desde, solo_impares=args.dorso)
            print(f"Listo: {d} (fojas {a} a {b})")
        elif args.comando == "separar":
            for h in utilidades.separar_pdf(args.archivo, args.salida, args.paginas):
                print("  -", h)
        elif args.comando == "antiguedad":
            hasta = plazos.leer_fecha(args.hasta) if args.hasta else None
            print(utilidades.texto_antiguedad(plazos.leer_fecha(args.desde), hasta))
        elif args.comando == "dato":
            for v in args.valores:
                print(utilidades.controlar_dato(v))
        else:
            ev = utilidades.leer_vencimientos(args.planilla)
            print(f"{len(ev)} vencimientos en", utilidades.vencimientos_ics(ev, args.salida))
        return 0
    if args.comando == "opinion":
        texto = " ".join(args.texto) or input("Escribí tu opinión, idea o el error: ")
        enlace, correo = _opinion.armar(args.tipo, texto, not args.sin_diagnostico)
        print("Revisá el texto. Nada se envió todavía.\n")
        print(correo)
        print("\nPara publicarlo en GitHub abrí este enlace y tocá 'Submit':\n" + enlace)
        print("Si no tenés GitHub, copiá el texto de arriba y envialo por correo.")
        return 0
    if args.comando == "norma":
        from . import legislar
        if args.accion == "lista":
            for i, x in enumerate(legislar.LISTA_DE_CONTROL, 1):
                print(f"{i:2}. {x}")
            return 0
        if args.accion == "proyecto":
            destino = os.path.join(args.salida, f"Proyecto de {args.tipo or 'decreto'}.docx")
            print("Listo:", legislar.proyecto_docx(args.tipo or "decreto", _leer_datos(args.datos), destino))
            return 0
        textos_ = [legislar.leer_texto(a) for a in args.archivos]
        if args.accion == "controlar":
            av = legislar.controlar_norma(textos_[0], args.tipo)
            print(legislar.informe_norma(av))
            print("Word:", legislar.observaciones_docx(textos_[0], av, os.path.join(args.salida, "Observaciones.docx")))
            return 0
        if len(textos_) != 2:
            raise SystemExit("Pasá dos archivos: el texto vigente y la norma modificatoria (o la versión nueva).")
        if args.accion == "ordenar":
            enc, arts, notas, av = legislar.aplicar_modificaciones(textos_[0], textos_[1], args.nombre)
            for x in av:
                print("  !", x)
            print("Texto ordenado:", legislar.texto_ordenado_docx(enc, arts, notas, os.path.join(args.salida, "Texto ordenado.docx")))
            nuevo = legislar.texto_plano(enc, arts)
        else:
            nuevo = textos_[1]
        filas = legislar.cuadro(textos_[0], nuevo)
        print("Cuadro comparativo:", legislar.cuadro_docx(filas, os.path.join(args.salida, "Cuadro comparativo.docx")))
        return 0
    if args.comando == "auditar":
        from . import auditar
        if args.tramites:
            for k, v in auditar.tramites().items():
                print(f"  {k}: {v}")
            return 0
        h = auditar.auditar(args.archivos, args.tramite, args.anio)
        print(auditar.informe_resumen(h) if args.resumen else auditar.informe(h))
        if args.csv:
            print("Planilla:", auditar.guardar_csv(h, args.csv))
        return 0
    if args.comando == "parte":
        import datetime as _dt
        from . import causas, secretario
        hoy = textos_leer_fecha(args.hoy) if args.hoy else _dt.date.today()
        g = secretario.parte_diario(causas.leer_planilla(args.planilla), hoy=hoy)
        print(secretario.informe_parte(g, hoy))
        if args.word:
            print("Word:", secretario.parte_docx(g, args.word, hoy))
        return 0
    if args.comando == "escrito":
        from . import secretario
        if not args.tipo:
            for k, v in secretario.tipos_escrito().items():
                print(f"  {k}: {v}")
            print("Datos comunes: organo, caratula, expediente, compareciente, caracter, matricula")
            return 0
        datos = dict(x.split("=", 1) for x in args.dato if "=" in x)
        ruta, faltan = secretario.escrito_corto(args.tipo, datos, args.salida)
        print("Escrito:", ruta)
        if faltan:
            print("Quedaron huecos [COMPLETAR] en:", ", ".join(faltan))
        return 0
    if args.comando == "controlar":
        from . import secretario
        print(secretario.informe_salida(secretario.control_salida(args.archivo, args.autor, args.estricto)))
        return 0
    from . import cli_empresa as _ce
    if args.comando in _ce.COMANDOS:
        return _ce.ejecutar(args)
    if args.comando in ("despacho", "proveido", "paradas", "tiempos"):
        import datetime as _dt
        from . import causas, juzgado
        hoy = textos_leer_fecha(args.hoy) if getattr(args, "hoy", "") else _dt.date.today()
        try:
            if args.comando == "despacho":
                if not args.tipo:
                    for k, v in juzgado.listar_modelos().items():
                        print(f"  {k}: {v}")
                    print("Datos comunes: " + ", ".join(juzgado.COMUNES))
                    return 0
                datos = dict(x.split("=", 1) for x in args.dato if "=" in x)
                ruta, faltan = juzgado.modelo(args.tipo, datos, args.salida)
                print("Documento:", ruta)
                if faltan:
                    print("Quedaron huecos [COMPLETAR] en:", ", ".join(faltan))
            elif args.comando == "proveido":
                print(juzgado.informe_proveido(juzgado.controlar_proveido(args.origen, hoy=hoy)))
            elif args.comando == "paradas":
                res = juzgado.causas_paradas(causas.leer_planilla(args.planilla), hoy=hoy, desde_dias=args.desde)
                print(juzgado.informe_paradas(res, hoy))
                if args.csv:
                    print("Agenda:", juzgado.guardar_agenda_csv(res, args.csv))
            else:
                res = juzgado.tiempos(causas.leer_planilla(args.planilla), args.desde, args.hasta, args.por, args.minimo)
                print(juzgado.informe_tiempos(res, hoy))
                if args.csv:
                    print("Tabla anónima:", juzgado.guardar_tiempos_csv(res, args.csv, hoy))
        except ValueError as e:
            print("Error:", e)
            return 1
        return 0
    if args.comando in ("caducidad", "astreintes", "recurso", "regimen"):
        from . import causas
        if args.comando == "caducidad":
            print(causas.informe_caducidad(causas.tablero_caducidad(causas.leer_planilla(args.planilla), aviso_dias=args.aviso)))
        elif args.comando == "astreintes":
            print(causas.astreintes(args.monto_diario, args.desde, args.hasta, args.tope)["texto"])
        elif args.comando == "recurso":
            texto = "\n".join(pg.texto for pg in extraer.leer(args.archivo))
            print(causas.informe_recurso(causas.revisar_recurso(texto, args.tipo)))
        else:
            print(causas.regimen(args.fecha, args.materia))
        return 0
    if args.comando == "fuentes":
        from . import fuentes
        if args.markdown:
            destino = os.path.join(fuentes.RAIZ, "docs", "FUENTES_PUBLICAS.md")
            with open(destino, "w", encoding="utf-8") as fh:
                fh.write(fuentes.a_markdown())
            print("Listo:", destino)
        elif args.libros:
            print(fuentes.informe_libros(fuentes.libros(args.libros)))
        elif args.oai:
            print(fuentes.informe_oai(fuentes.oai(args.oai, args.palabras, paginas=args.paginas)))
        elif args.resumen:
            print(fuentes.resumen())
        else:
            lista = fuentes.buscar(" ".join(args.texto), args.categoria, args.jurisdiccion)
            print(fuentes.informe_chequeo(fuentes.chequear(lista)) if args.chequear else fuentes.informe(lista))
        return 0
    if args.comando == "servicios":
        print(SERVICIOS)
        return 0
    if args.comando == "revisar-ia":
        from . import revisar_ia
        print(revisar_ia.informe(revisar_ia.revisar(args.carpeta)))
        return 0
    if args.comando == "aprobar":
        from .aprobaciones import Bandeja
        b = Bandeja(args.db)
        if args.id is None:
            pend = b.pendientes()
            print(f"Esperan aprobación: {len(pend)}")
            for f in pend:
                print(f"\n#{f['id']} a {f['destino']} por {f['canal']} (huella {f['huella']})\n{f['texto']}")
            print("\nPara aprobar: aprobar --id N --huella XXXXXXXX")
            return 0
        (b.rechazar if args.rechazar else b.aprobar)(args.id, args.huella, args.quien)
        print("Rechazado." if args.rechazar else "Aprobado.")
        return 0
    if args.comando == "armar":
        res = _armar.armar(args.receta, args.archivos, _leer_datos(args.datos), args.salida,
                           preguntar=_preguntar, autor=args.autor, usar_ocr=not args.sin_ocr)
        print("Documentos armados:")
        for g in res["generados"]:
            print("  -", g)
        print(f"Alertas: {len(res['alertas'])}")
        for al in res["alertas"]:
            print("  !", al)
        print("Informe de control:", res["informe"])
    elif args.comando == "revisar":
        for ruta in args.archivos:
            texto = "\n".join(pg.texto for pg in extraer.leer(ruta))
            alertas = validar.revisar_texto(texto)
            print(f"{os.path.basename(ruta)}: {len(alertas)} alertas")
            for al in alertas:
                print("  !", al)
    elif args.comando == "contrato":
        if args.tipos:
            for clave, t in contratos.cargar().get("tipos", {}).items():
                print(f"  {clave}: {t.get('nombre', '')}")
            return 0
        texto = "\n".join(pg.texto for pg in extraer.leer(args.archivo))
        print(contratos.informe(contratos.revisar_contrato(texto, args.tipo)))
        for al in validar.revisar_texto(texto):
            print("  !", al)
    elif args.comando == "bandeja":
        if args.csv:
            print("Exportado:", bitacora.exportar_csv(args.csv, args.db))
            return 0
        if args.archivo:
            with open(args.archivo, encoding="utf-8", errors="ignore") as f:
                texto = f.read()
        else:
            print("Pegá la bandeja y terminá con Ctrl+Z y Enter (Windows) o Ctrl+D (Linux/Mac):")
            texto = sys.stdin.read()
        res = bitacora.registrar_bandeja(texto, args.db)
        print(f"En bandeja: {len(res['en_bandeja'])}. Entraron: {len(res['entraron'])}. "
              f"Salieron: {len(res['salieron'])}.")
        filas = bitacora.informe(args.db, args.dias)
        for f in filas:
            marca = "PARA MIRAR " if f["demorado"] else ""
            print(f"  {marca}{f['expediente']}: {f['dias']} días (desde {f['desde']})")
        if args.avisar:
            avisos.enviar(avisos.texto_demorados(filas))
            print("Aviso enviado por Telegram.")
    elif args.comando == "correos":
        clave = os.environ.get("AMC_CLAVE_CORREO")
        if not clave:
            import getpass
            clave = getpass.getpass("Contraseña de aplicación del correo: ")
        for fecha, n, asunto in bitacora.leer_correos(args.servidor, args.usuario, clave,
                                                      args.remitente, args.dias, args.db):
            print(f"  {fecha} | {n} | {asunto}")
    elif args.comando == "pase":
        ruta = _ruta_pases()
        if not args.clave:
            for k, v in pases.cargar(ruta).items():
                print(f"  {k}: {v.get('descripcion', '')}")
            return 0
        datos = dict(d.split("=", 1) for d in args.dato if "=" in d)
        print(pases.armar_pase(args.clave, datos, ruta))
    elif args.comando == "ensenar":
        os.makedirs(args.carpeta, exist_ok=True)
        reemplazos = {}
        for item in args.cambia:
            texto, _, campo = item.rpartition("=")
            reemplazos[texto] = campo
        base = os.path.join(args.carpeta, args.nombre.replace(" ", "_"))
        conteo = ensenar.plantilla_desde_documento(args.documento, base + ".docx", reemplazos)
        ensenar.receta_desde_plantilla(base + ".docx", base + ".yaml", args.nombre)
        print("Plantilla:", base + ".docx")
        print("Receta:", base + ".yaml")
        for campo, n in conteo.items():
            aviso = "  (no se encontró el texto)" if n == 0 else ""
            print(f"  {campo}: {n} reemplazos{aviso}")
    elif args.comando == "comparar":
        cambios = documentos.comparar(args.version1, args.version2)
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(documentos.informe_html(args.version1, args.version2, cambios))
        print(f"{len(cambios)} diferencias. Informe: {args.html}")
    elif args.comando == "limpiar":
        for ruta in args.archivos:
            base, ext = os.path.splitext(ruta)
            print("Listo:", documentos.limpiar(ruta, base + "_limpio" + ext, args.autor))
    elif args.comando == "panel":
        from .panel import servir
        return servir(args.puerto, not args.sin_navegador)
    elif args.comando == "ia":
        conf = ia.config()
        print(f"Proveedor: {conf['proveedor']}  Modelo: {conf['modelo']}  Anonimiza: {conf['anonimizar']}")
        if not args.archivos:
            print(ia.preguntar("Respondé solo: funcionando"))
        else:
            print(ia.resumir_expediente("\n".join(p.texto for p in extraer.leer_varios(args.archivos))))
    elif args.comando == "lote":
        if args.vacia:
            print("Planilla vacía:", lote.planilla_vacia(args.receta, args.vacia))
            print("Completá una fila por documento (la segunda fila es ayuda: podés borrarla).")
            return 0
        if not args.planilla:
            print("Falta la planilla. Para crearla: lote <receta> --vacia planilla.xlsx")
            return 1
        res, resumen = lote.armar_lote(args.receta, args.planilla, args.salida, args.autor)
        for r in res:
            print(f"  fila {r['fila']}: {', '.join(r['documentos']) or 'sin documentos'} ({len(r['alertas'])} alertas)")
        print("Resumen:", resumen)
    elif args.comando == "plazo":
        print(plazos.informe(plazos.leer_fecha(args.fecha), args.dias))
    elif args.comando == "preguntar":
        print(preguntar.informe(preguntar.preguntar(args.archivos, args.pregunta, args.n), args.pregunta))
    elif args.comando == "indice":
        filas = indice.filas(args.archivos)
        print(indice.resumen(filas))
        print("Planilla:", indice.guardar_csv(filas, args.csv))
    elif args.comando == "claro":
        for ruta in args.archivos:
            print(f"== {os.path.basename(ruta)}")
            print(claridad.informe(claridad.revisar("\n".join(pg.texto for pg in extraer.leer(ruta)))))
    elif args.comando == "tapar":
        for ruta in args.archivos:
            destino, tabla, n = anonimizar.anonimizar_archivo(ruta, args.salida)
            print(f"{os.path.basename(ruta)}: {n} datos tapados. Archivo: {destino}")
            print(f"  Tabla privada (NO compartir): {tabla}")
        print("Revisá el resultado antes de publicar: es una ayuda, no una garantía.")
    elif args.comando == "bot":
        from .bot import main as bot_main
        return bot_main()
    elif args.comando == "ventana":
        from .ventana import abrir
        abrir()
    else:
        p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
