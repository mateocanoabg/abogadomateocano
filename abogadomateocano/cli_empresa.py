"""Comandos para empresas y para el ranking de precedentes (se enganchan en cli.py)."""

import datetime as dt

COMANDOS = ("vencimientos", "recurrentes", "alquiler", "poder", "intereses", "juicios", "checklist",
            "societario", "actas", "cobranzas", "reclamos", "legajos", "aprobacion", "stock", "precedentes", "vigencia", "guia", "sas", "prescripcion", "clausulas", "cobro", "carta-recibida", "datos-personales")


def agregar(sub):
    hoy = {"default": "", "help": "fecha de hoy DD/MM/AAAA (para probar)"}
    a = sub.add_parser("vencimientos", help="semáforo de contratos, pólizas, NDA, habilitaciones y todo lo que vence (una o varias planillas)")
    a.add_argument("planillas", nargs="+")
    a.add_argument("--critico", type=int, default=15)
    a.add_argument("--alerta", type=int, default=45)
    a.add_argument("--csv")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("recurrentes", help="obligaciones que se repiten, corridas a día hábil (planilla: nombre, frecuencia, dia, mes, corrimiento)")
    a.add_argument("planilla")
    a.add_argument("--desde", default="")
    a.add_argument("--hasta", default="")
    a = sub.add_parser("alquiler", help="próximos ajustes de un alquiler y monto con el índice que cargues")
    a.add_argument("--inicio", required=True)
    a.add_argument("--fin", required=True)
    a.add_argument("--monto", required=True, type=float)
    a.add_argument("--cada", required=True, type=int, help="meses entre ajustes")
    a.add_argument("--base", type=float, help="valor del índice al inicio")
    a.add_argument("--actual", type=float, help="valor actual del índice")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("poder", help="si un apoderado puede firmar un acto por un monto (registro en planilla)")
    a.add_argument("planilla")
    a.add_argument("apoderado")
    a.add_argument("--acto", default="")
    a.add_argument("--monto", type=float)
    a.add_argument("--fecha", default="")
    a = sub.add_parser("intereses", help="interés simple por tramos con tu tabla de tasas (planilla: desde, tasa)")
    a.add_argument("--capital", required=True, type=float)
    a.add_argument("--desde", required=True)
    a.add_argument("--hasta", required=True)
    a.add_argument("--tasas", required=True, help="planilla con columnas desde y tasa (anual %%)")
    a = sub.add_parser("juicios", help="juicios y reclamos de la empresa: contingencias, quietos y próximas actuaciones")
    a.add_argument("planilla")
    a.add_argument("--quietos", type=int, default=90)
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("checklist", help="control de un contrato antes de firmar contra la política de la empresa")
    a.add_argument("--si", default="", help="ids que son SÍ, separados por coma (ver --lista)")
    a.add_argument("--no", default="", help="ids que son NO, separados por coma")
    a.add_argument("--monto", type=float)
    a.add_argument("--politica", default="", help="YAML propio con reglas y firmas")
    a.add_argument("--lista", action="store_true", help="mostrar las preguntas y sus ids")
    a = sub.add_parser("societario", help="fecha de asamblea y vencimiento de mandatos con los plazos del estatuto")
    a.add_argument("--cierre", required=True, help="fecha de cierre de ejercicio")
    a.add_argument("--meses", type=int, help="meses para tratar el balance (según estatuto)")
    a.add_argument("--designacion", default="")
    a.add_argument("--ejercicios", type=int)
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("actas", help="actas sin firmar o sin transcribir y libros con pocas hojas")
    a.add_argument("planilla")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("cobranzas", help="saldos de clientes por antigüedad y orden de cobro")
    a.add_argument("planilla")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("reclamos", help="intimaciones y cartas enviadas o recibidas: vencimiento y qué sigue")
    a.add_argument("planilla")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("legajos", help="documentación de proveedores, clientes y contratistas: habilitado o bloqueado")
    a.add_argument("planilla")
    a.add_argument("--requisitos", default="", help="YAML propio: categoria: [documentos]")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("aprobacion", help="quién aprueba un gasto o contrato según la matriz de la empresa")
    a.add_argument("planilla")
    a.add_argument("--area", required=True)
    a.add_argument("--tipo", required=True)
    a.add_argument("--monto", required=True, type=float)
    a = sub.add_parser("stock", help="artículos por debajo del punto de pedido y cuánto pedir")
    a.add_argument("planilla")
    a = sub.add_parser("precedentes", help="qué fallos pesan más en una carpeta de fallos (red de citas, sin IA)")
    a.add_argument("carpeta")
    a.add_argument("--vida-media", type=float, default=10.0, help="años en que una cita pierde la mitad del peso")
    a.add_argument("--csv")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("vigencia", help="avisa si un escrito cita normas que ya no rigen como se las suele citar (tabla editable)")
    a.add_argument("archivo", help="escrito en .txt, .docx o .pdf")
    a = sub.add_parser("guia", help="dirección, teléfono y correo de juzgados y organismos de Catamarca, con fuente oficial")
    a.add_argument("consulta", nargs="+")
    a = sub.add_parser("sas", help="guía para constituir una SAS: reglas de la ley, notas por provincia y datos a juntar")
    a.add_argument("--jurisdiccion", help="caba o catamarca")
    a.add_argument("--checklist", action="store_true", help="lista de datos a juntar y pasos posteriores")
    a = sub.add_parser("prescripcion", help="fecha probable de prescripción de una deuda o reclamo (sin --tipo: lista de créditos)")
    a.add_argument("--tipo", type=int, help="número de la lista")
    a.add_argument("--desde", help="fecha en que se pudo reclamar (DD/MM/AAAA)")
    a.add_argument("--hoy", **hoy)
    a = sub.add_parser("clausulas", help="marca cláusulas de un contrato que suelen traer problemas")
    a.add_argument("archivo", help="contrato en .txt, .docx o .pdf")
    a = sub.add_parser("cobro", help="qué tan fuertes son tus papeles para cobrar una deuda")
    a.add_argument("papeles", nargs="*", help="cheque pagare fce factura remito orden presupuesto reconocimiento reclamo")
    a = sub.add_parser("carta-recibida", help="hasta cuándo contestar una carta documento recibida y qué guardar")
    a.add_argument("recibida", help="fecha en que la recibiste (DD/MM/AAAA)")
    a.add_argument("plazo", nargs="+", help="plazo que dice la carta: 48 horas, 10 días hábiles")
    a = sub.add_parser("datos-personales", help="puntos a revisar sobre datos de clientes y empleados (Ley 25.326)")
    a.add_argument("--si", nargs="*", default=[], help="salud sin_aviso exterior informes sin_seguridad sin_respuesta")
    a.add_argument("--no", nargs="*", default=[], help="las que no aplican")


def _f(texto):
    from .plazos import leer_fecha
    return leer_fecha(texto) if texto else None


def ejecutar(args):
    from . import causas, empresa
    leer = causas.leer_planilla
    hoy = _f(getattr(args, "hoy", "")) or dt.date.today()
    c = args.comando
    try:
        if c == "vencimientos":
            filas = empresa.leer_varias(args.planillas, leer) if len(args.planillas) > 1 else leer(args.planillas[0])
            r = empresa.vencimientos(filas, hoy=hoy, critico=args.critico, alerta=args.alerta)
            print(empresa.informe_vencimientos(r))
            if args.csv:
                print("Planilla:", empresa.guardar_vencimientos_csv(r, args.csv))
        elif c == "recurrentes":
            d = _f(args.desde) or dt.date.today()
            h = _f(args.hasta) or empresa.sumar_meses(d, 3)
            print(empresa.informe_recurrentes(empresa.recurrentes(leer(args.planilla), d, h), d, h))
        elif c == "alquiler":
            print(empresa.informe_alquiler(empresa.alquiler(_f(args.inicio), _f(args.fin), args.monto, args.cada, hoy, args.base, args.actual)))
        elif c == "poder":
            print(empresa.informe_poder(empresa.controlar_poder(leer(args.planilla), args.apoderado, args.acto, args.monto, _f(args.fecha))))
        elif c == "intereses":
            print(empresa.informe_intereses(empresa.intereses(args.capital, _f(args.desde), _f(args.hasta), empresa.leer_tasas(leer(args.tasas)))))
        elif c == "juicios":
            print(empresa.informe_juicios(empresa.juicios(leer(args.planilla), hoy, args.quietos)))
        elif c == "checklist":
            pol, firmas = empresa.cargar_politica(args.politica) if args.politica else (empresa.POLITICA, empresa.FIRMAS)
            if args.lista:
                for r in pol:
                    print(f"  {r['id']}: {r['pregunta']} (si es sí: {r.get('si', 'revisar')})")
                return 0
            resp = {k.strip(): True for k in args.si.split(",") if k.strip()}
            resp.update({k.strip(): False for k in args.no.split(",") if k.strip()})
            print(empresa.informe_checklist(empresa.checklist(resp, args.monto, pol, firmas)))
        elif c == "societario":
            print(empresa.informe_societario(empresa.societario(_f(args.cierre), hoy, args.meses, _f(args.designacion), args.ejercicios)))
        elif c == "actas":
            print(empresa.informe_actas(empresa.actas(leer(args.planilla), hoy)))
        elif c == "cobranzas":
            print(empresa.informe_cobranzas(empresa.cobranzas(leer(args.planilla), hoy)))
        elif c == "reclamos":
            print(empresa.informe_reclamos(empresa.reclamos(leer(args.planilla), hoy)))
        elif c == "legajos":
            req = None
            if args.requisitos:
                import yaml
                with open(args.requisitos, encoding="utf-8") as f:
                    req = yaml.safe_load(f)
            print(empresa.informe_legajos(empresa.legajos(leer(args.planilla), hoy, req)))
        elif c == "aprobacion":
            print(empresa.informe_aprobacion(empresa.aprobacion(leer(args.planilla), args.area, args.tipo, args.monto)))
        elif c == "stock":
            print(empresa.informe_stock(empresa.stock(leer(args.planilla))))
        elif c == "precedentes":
            from . import precedentes
            r = precedentes.analizar(args.carpeta, hoy, args.vida_media)
            print(precedentes.informe(r))
            if args.csv:
                print("Planilla:", precedentes.guardar_csv(r, args.csv))
        elif c == "vigencia":
            from . import vigencia
            from .precedentes import _leer
            texto = _leer(args.archivo)
            print(vigencia.informe(vigencia.revisar(texto), len(vigencia.citas(texto))))
        elif c == "guia":
            from . import guia
            print(guia.informe(" ".join(args.consulta)))
        elif c == "sas":
            from . import sas
            print(sas.informe(args.jurisdiccion, args.checklist))
        elif c == "prescripcion":
            from . import pyme
            if not args.tipo:
                print(pyme.lista_creditos())
            else:
                if not args.desde:
                    raise ValueError("Falta --desde (fecha en que se pudo reclamar)")
                print(pyme.informe_prescripcion(pyme.prescripcion(args.tipo, _f(args.desde), hoy)))
        elif c == "clausulas":
            from . import pyme
            from .precedentes import _leer
            print(pyme.informe_clausulas(pyme.clausulas(_leer(args.archivo))))
        elif c == "cobro":
            from . import pyme
            print(pyme.informe_cobro(pyme.cobro(args.papeles)))
        elif c == "carta-recibida":
            from . import pyme
            print(pyme.informe_respuesta_cd(pyme.respuesta_cd(_f(args.recibida), " ".join(args.plazo))))
        elif c == "datos-personales":
            from . import pyme
            resp = {k: True for k in args.si}
            resp.update({k: False for k in args.no})
            print(pyme.informe_datos_personales(pyme.datos_personales(resp)))
    except (ValueError, FileNotFoundError) as e:
        print("Error:", e)
        return 1
    return 0
