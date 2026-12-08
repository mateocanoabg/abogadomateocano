"""Genera las plantillas Word genéricas de la carpeta plantillas/.

Se escriben desde cero, sin textos de ningún organismo en particular.
Para cambiarlas: editá este archivo y corré  python herramientas/crear_plantillas.py
o abrí directamente el .docx en Word (los campos van entre {{ }}).
"""

import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

DESTINO = os.path.join(os.path.dirname(__file__), "..", "plantillas")


def nuevo():
    d = Document()
    estilo = d.styles["Normal"]
    estilo.font.name = "Arial"
    estilo.font.size = Pt(12)
    estilo.paragraph_format.space_after = Pt(6)
    estilo.paragraph_format.line_spacing = 1.5
    for s in d.sections:
        s.left_margin = Cm(3)
        s.right_margin = Cm(2)
        s.top_margin = Cm(2.5)
        s.bottom_margin = Cm(2.5)
    cp = d.core_properties
    cp.author = "Dr. Mateo Cano"
    cp.last_modified_by = "Dr. Mateo Cano"
    cp.comments = "Plantilla libre de abogadomateocano (abogadomateocano.com)"
    return d


def p(d, texto="", negrita=False, centro=False, derecha=False, justificado=True):
    par = d.add_paragraph()
    if texto:
        r = par.add_run(texto)
        r.bold = negrita
    if centro:
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif derecha:
        par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif justificado:
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return par


def guardar(d, nombre):
    os.makedirs(DESTINO, exist_ok=True)
    d.save(os.path.join(DESTINO, nombre))


def proyecto_resolucion():
    d = nuevo()
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "VISTO:", negrita=True)
    p(d, "El expediente {{ expediente }}, por el cual se tramita {{ objeto }}; y")
    p(d, "CONSIDERANDO:", negrita=True)
    p(d, "{%p for a in antecedentes %}")
    p(d, "Que a orden {{ a.orden }} obra {{ a.texto }}.")
    p(d, "{%p endfor %}")
    p(d, "Que {{ fundamento }}.")
    p(d, "Que se cuenta con la afectación presupuestaria correspondiente ({{ imputacion }}).")
    p(d, "Que ha tomado intervención el servicio jurídico permanente, sin formular objeciones.")
    p(d, "Que la presente se dicta en uso de las facultades conferidas por {{ norma_competencia }}.")
    p(d, "Por ello,", negrita=False)
    p(d, "{{ cargo_autoridad }}", negrita=True, centro=True)
    p(d, "RESUELVE:", negrita=True, centro=True)
    p(d, "ARTÍCULO 1°.- Apruébase {{ objeto }}, con {{ interesado }} (CUIT {{ cuit }}), por la suma "
         "total de {{ monto_letras }} ({{ monto_formateado }}), por el plazo de {{ plazo }}.")
    p(d, "ARTÍCULO 2°.- Impútese el gasto a {{ imputacion }}.")
    p(d, "ARTÍCULO 3°.- Notifíquese a {{ interesado }} y a las áreas que correspondan.")
    p(d, "ARTÍCULO 4°.- Comuníquese, publíquese si corresponde y archívese.")
    guardar(d, "proyecto_resolucion.docx")


def dictamen_juridico():
    d = nuevo()
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "{{ area_dictaminante }}", negrita=True)
    p(d, "Expediente: {{ expediente }}")
    p(d, "Referencia: {{ objeto }}")
    p(d, "{{ destinatario }}")
    p(d, "SU DESPACHO:", negrita=True)
    p(d, "I. OBJETO", negrita=True)
    p(d, "Se solicita dictamen sobre el expediente {{ expediente }}, por el cual se tramita {{ objeto }}.")
    p(d, "II. ANTECEDENTES", negrita=True)
    p(d, "{%p for a in antecedentes %}")
    p(d, "A orden {{ a.orden }} obra {{ a.texto }}.")
    p(d, "{%p endfor %}")
    p(d, "III. ANÁLISIS", negrita=True)
    p(d, "La intervención de este servicio jurídico se limita a los aspectos legales del trámite. "
         "No abarca razones de oportunidad, mérito o conveniencia, ni cuestiones técnicas o "
         "económicas, que corresponden a las áreas competentes.")
    p(d, "Encuadre normativo: {{ normativa }}.")
    p(d, "Control de requisitos:", negrita=True)
    p(d, "a) Identificación del interesado: {{ interesado }}, CUIT {{ cuit }}.")
    p(d, "b) Monto: {{ monto_letras }} ({{ monto_formateado }}).")
    p(d, "c) Afectación presupuestaria: {{ imputacion }}.")
    p(d, "d) Competencia para dictar el acto: {{ norma_competencia }}.")
    p(d, "{{ analisis }}")
    p(d, "IV. CONCLUSIÓN", negrita=True)
    p(d, "Por lo expuesto, este servicio jurídico considera que, desde el punto de vista legal, "
         "{{ conclusion }}.")
    p(d, "Atentamente.")
    guardar(d, "dictamen_juridico.docx")


def providencia_pase():
    d = nuevo()
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "Expediente: {{ expediente }}")
    p(d, "{{ texto_pase }}")
    guardar(d, "providencia_pase.docx")


def nota():
    d = nuevo()
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "{{ destinatario }}")
    p(d, "{{ cargo_destinatario }}")
    p(d, "S / D", negrita=True)
    p(d, "Ref.: {{ referencia }}")
    p(d, "Me dirijo a usted a fin de {{ motivo }}.")
    p(d, "{{ cuerpo }}")
    p(d, "Sin otro particular, la saludo atentamente.")
    guardar(d, "nota.docx")


def contrato_locacion_servicios():
    d = nuevo()
    p(d, "CONTRATO DE LOCACIÓN DE SERVICIOS", negrita=True, centro=True)
    p(d, "En la ciudad de {{ lugar }}, a los {{ fecha }}, entre {{ organismo }}, representado en este "
         "acto por {{ autoridad }}, en su carácter de {{ cargo_autoridad }}, conforme {{ norma_competencia }}, "
         "en adelante \"EL COMITENTE\", y {{ interesado }}, CUIT {{ cuit }}, con domicilio en {{ domicilio }}, "
         "en adelante \"EL PRESTADOR\", se celebra el presente contrato, sujeto a las siguientes cláusulas:")
    clausulas = [
        ("OBJETO", "EL PRESTADOR prestará los siguientes servicios: {{ objeto }}. Tareas y entregables: {{ tareas }}."),
        ("PLAZO", "El plazo de vigencia es de {{ plazo }}, desde el {{ fecha_inicio }} hasta el {{ fecha_fin }}. "
                  "Cualquier prórroga deberá acordarse por escrito antes del vencimiento."),
        ("PRECIO", "El precio total es de {{ monto_letras }} ({{ monto_formateado }}), que incluye todos los "
                   "impuestos y gastos a cargo de EL PRESTADOR."),
        ("FORMA DE PAGO", "El pago se efectuará {{ forma_pago }}, contra presentación de factura y certificación "
                          "de conformidad del área requirente."),
        ("IMPUTACIÓN", "El gasto se imputa a la partida presupuestaria {{ imputacion }}."),
        ("RELACIÓN ENTRE LAS PARTES", "Este contrato no genera relación laboral ni de dependencia. EL PRESTADOR "
                                       "es responsable de sus obligaciones fiscales y previsionales y de los "
                                       "seguros que correspondan a su actividad."),
        ("INCUMPLIMIENTO Y PENALIDADES", "Ante incumplimiento, EL COMITENTE podrá intimar su cumplimiento y "
                                          "aplicar una multa de {{ multa }}, sin perjuicio de la rescisión."),
        ("RESCISIÓN", "EL COMITENTE podrá rescindir el contrato por incumplimiento, o sin causa con un preaviso "
                      "de {{ preaviso }}, pagando solo los servicios efectivamente prestados."),
        ("FUERZA MAYOR", "Ninguna de las partes responde por el incumplimiento causado por caso fortuito o "
                         "fuerza mayor debidamente acreditado. En ese caso se pagará solo lo efectivamente prestado."),
        ("PROPIEDAD Y DATOS", "Los resultados del trabajo son propiedad de EL COMITENTE. Si EL PRESTADOR accede a "
                              "datos personales, lo hace como encargado de tratamiento, solo para este contrato y "
                              "con deber de reserva."),
        ("CESIÓN", "EL PRESTADOR no podrá ceder, transferir ni subcontratar este contrato sin autorización escrita."),
        ("SELLOS", "El impuesto de sellos se distribuye por partes iguales; la parte de EL COMITENTE queda "
                   "alcanzada por la exención que le corresponda."),
        ("DOMICILIOS Y NOTIFICACIONES", "Las partes constituyen domicilio especial en los indicados y "
                                        "domicilio electrónico en {{ email }}, donde serán válidas las notificaciones."),
        ("JURISDICCIÓN", "Para cualquier controversia las partes se someten a los tribunales ordinarios de "
                         "{{ jurisdiccion }}."),
    ]
    for i, (titulo, texto) in enumerate(clausulas, 1):
        par = p(d)
        par.add_run(f"{titulo}. ").bold = True
        par.add_run(f"CLÁUSULA {i}: {texto}")
    p(d, "En prueba de conformidad se firman dos (2) ejemplares de un mismo tenor y a un solo efecto.")
    guardar(d, "contrato_locacion_servicios.docx")


def acta_recepcion():
    d = nuevo()
    p(d, "ACTA DE RECEPCIÓN Y CONFORMIDAD", negrita=True, centro=True)
    p(d, "En {{ lugar }}, a los {{ fecha }}, {{ responsable }}, en su carácter de {{ cargo_responsable }}, "
         "deja constancia de que {{ interesado }} (CUIT {{ cuit }}) entregó o prestó de conformidad lo "
         "siguiente: {{ objeto }}, correspondiente al expediente {{ expediente }}.")
    p(d, "Observaciones: {{ observaciones }}")
    p(d, "Se extiende la presente para ser agregada al expediente y continuar el trámite de pago.")
    guardar(d, "acta_recepcion.docx")


def adenda():
    d = nuevo()
    p(d, "ADENDA N° {{ numero_adenda }} AL {{ contrato_original }}", negrita=True, centro=True)
    p(d, "En la ciudad de {{ lugar }}, a los {{ fecha }}, entre {{ organismo }}, representado en este acto por "
         "{{ autoridad }}, en su carácter de {{ cargo_autoridad }}, conforme {{ norma_competencia }}, y "
         "{{ interesado }}, CUIT {{ cuit }}, acuerdan celebrar la presente adenda, sujeta a lo siguiente:")
    p(d, "ANTECEDENTES. Las partes firmaron el {{ contrato_original }} el {{ fecha_contrato_original }}, "
         "tramitado por el expediente {{ expediente }}. {{ motivo }}.")
    p(d, "PRIMERA. MODIFICACIÓN. Se modifica la cláusula {{ clausula_modificada }}, que queda redactada así: "
         "\"{{ texto_nuevo }}\".")
    p(d, "SEGUNDA. MONTO. {{ efecto_monto }}")
    p(d, "TERCERA. PLAZO. {{ efecto_plazo }}")
    p(d, "CUARTA. VIGENCIA DEL RESTO. Todas las demás cláusulas del contrato original siguen vigentes en cuanto "
         "no se opongan a la presente.")
    p(d, "QUINTA. VIGENCIA DE LA ADENDA. Esta adenda rige desde {{ vigencia }}.")
    p(d, "En prueba de conformidad se firman dos (2) ejemplares de un mismo tenor y a un solo efecto.")
    guardar(d, "adenda.docx")


def inicio_expediente():
    d = nuevo()
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "A {{ destinatario }}", negrita=True)
    p(d, "S / D", negrita=True)
    p(d, "Ref.: Solicitud de inicio de expediente - {{ tema }}")
    p(d, "Me dirijo a usted a fin de solicitar el inicio del trámite correspondiente a {{ tema }}.")
    p(d, "Solicitante: {{ solicitante }}, CUIT/CUIL {{ cuit }}.")
    p(d, "Área que impulsa: {{ area }}.")
    p(d, "Motivo y necesidad: {{ motivo }}.")
    p(d, "Monto estimado: {{ monto_letras }} ({{ monto_formateado }}).")
    p(d, "Documentación que se acompaña:", negrita=True)
    p(d, "{{ documentacion }}")
    p(d, "Sin otro particular, la saludo atentamente.")
    guardar(d, "inicio_expediente.docx")


def memorandum():
    d = nuevo()
    p(d, "MEMORÁNDUM N° {{ numero }}", negrita=True, centro=True)
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "De: {{ remitente }}")
    p(d, "Para: {{ destinatario }}")
    p(d, "Asunto: {{ asunto }}", negrita=True)
    p(d, "{{ texto }}")
    p(d, "Plazo de respuesta: {{ plazo_respuesta }}.")
    guardar(d, "memorandum.docx")


def cedula_notificacion():
    d = nuevo()
    p(d, "CÉDULA DE NOTIFICACIÓN", negrita=True, centro=True)
    p(d, "Expediente: {{ expediente }}")
    p(d, "Destinatario: {{ notificado }}")
    p(d, "Domicilio: {{ domicilio }}")
    p(d, "Por la presente se le notifica que en el expediente indicado se dictó {{ acto }} el {{ fecha_acto }}, "
         "cuya copia se acompaña. {{ parte_dispositiva }}")
    p(d, "Plazo: {{ plazo }}. Recursos que proceden: {{ recursos }}.")
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "CONSTANCIA DE ENTREGA", negrita=True)
    p(d, "Recibí copia el día ____/____/______ a las ____:____ horas. Firma: ______________ "
         "Aclaración: ______________ DNI: ______________")
    guardar(d, "cedula_notificacion.docx")


def conformidad_factura():
    d = nuevo()
    p(d, "CERTIFICACIÓN DE SERVICIOS Y CONFORMIDAD DE FACTURA", negrita=True, centro=True)
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "Expediente: {{ expediente }}")
    p(d, "{{ responsable }}, en su carácter de {{ cargo_responsable }}, certifica que {{ interesado }} "
         "(CUIT {{ cuit }}) prestó de conformidad {{ objeto }} durante {{ periodo }}, según lo pactado en "
         "{{ contrato }}.")
    p(d, "Se presta conformidad a la factura {{ factura }} por {{ monto_letras }} ({{ monto_formateado }}).")
    p(d, "Observaciones: {{ observaciones }}")
    p(d, "Se remiten las actuaciones al área contable para continuar el trámite de pago.")
    guardar(d, "conformidad_factura.docx")


def carta_documento():
    d = nuevo()
    p(d, "CARTA DOCUMENTO / INTIMACIÓN", negrita=True, centro=True)
    p(d, "Remitente: {{ remitente }}, {{ domicilio_remitente }}")
    p(d, "Destinatario: {{ destinatario }}, {{ domicilio_destinatario }}")
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "{{ antecedentes }}")
    p(d, "Por la presente INTIMO a usted para que en el plazo de {{ plazo }} de recibida {{ intimacion }}, "
         "bajo apercibimiento de {{ apercibimiento }}.")
    p(d, "{{ reserva }}")
    p(d, "Queda usted debidamente notificado.")
    p(d, "")
    p(d, "{{ firmante }}", derecha=True)
    guardar(d, "carta_documento.docx")


def convenio_privado():
    d = nuevo()
    p(d, "CONVENIO", negrita=True, centro=True)
    p(d, "En {{ lugar }}, a {{ fecha }}, entre {{ parte_1 }}, en adelante \"{{ denominacion_1 }}\", y {{ parte_2 }}, "
         "en adelante \"{{ denominacion_2 }}\", convienen lo siguiente:")
    clausulas = [
        ("ANTECEDENTES", "{{ antecedentes }}"),
        ("OBJETO", "{{ objeto }}"),
        ("CONTRAPRESTACIÓN", "{{ contraprestacion }}"),
        ("OBLIGACIONES DE LAS PARTES", "{{ obligaciones }}"),
        ("PLAZO", "{{ plazo }}"),
        ("INCUMPLIMIENTO", "{{ incumplimiento }}"),
        ("GASTOS Y CERTIFICACIÓN DE FIRMAS", "{{ gastos }}"),
        ("DOMICILIOS Y JURISDICCIÓN", "Las partes constituyen domicilio en los indicados al comienzo, donde serán válidas "
                                       "todas las notificaciones, y se someten a {{ jurisdiccion }}."),
    ]
    ordinales = ["PRIMERA", "SEGUNDA", "TERCERA", "CUARTA", "QUINTA", "SEXTA", "SÉPTIMA", "OCTAVA"]
    for o, (titulo, texto) in zip(ordinales, clausulas):
        p(d, f"{o}. {titulo}. {texto}")
    p(d, "En prueba de conformidad se firman {{ ejemplares }} ejemplares de un mismo tenor y a un solo efecto.")
    guardar(d, "convenio_privado.docx")


def pedido_documentacion():
    d = nuevo()
    p(d, "PEDIDO DE DOCUMENTACIÓN", negrita=True, centro=True)
    p(d, "{{ lugar }}, {{ fecha }}", derecha=True)
    p(d, "A: {{ destinatario }}")
    p(d, "Ref.: {{ referencia }}")
    p(d, "Para continuar el trámite de referencia, se le solicita presentar dentro de {{ plazo }} la siguiente documentación:")
    p(d, "{{ documentacion }}")
    p(d, "La documentación se recibe en {{ lugar_entrega }}. Si falta algo, el trámite queda en espera hasta completarlo.")
    p(d, "{{ firmante }}", derecha=True)
    guardar(d, "pedido_documentacion.docx")


def convenio_honorarios():
    d = nuevo()
    p(d, "CONVENIO DE HONORARIOS PROFESIONALES", negrita=True, centro=True)
    p(d, "En {{ lugar }}, a {{ fecha }}, entre {{ cliente }}, en adelante EL CLIENTE, y {{ profesional }}, "
         "{{ matricula }}, en adelante EL PROFESIONAL, convienen:")
    p(d, "PRIMERA. ENCARGO. EL CLIENTE encomienda a EL PROFESIONAL {{ encargo }}.")
    p(d, "SEGUNDA. ALCANCE. El encargo comprende {{ alcance }}. Lo que no está incluido se presupuesta aparte.")
    p(d, "TERCERA. HONORARIOS. {{ honorarios }}. Se pagan {{ forma_pago }}.")
    p(d, "CUARTA. GASTOS. Los gastos de {{ gastos }} están a cargo de EL CLIENTE y no forman parte de los honorarios.")
    p(d, "QUINTA. INFORMACIÓN. EL CLIENTE entrega la documentación y la información veraz que se le pida, y "
         "EL PROFESIONAL le informa el estado del asunto {{ frecuencia_informe }}.")
    p(d, "SEXTA. CONFIDENCIALIDAD. Toda la información del asunto es reservada.")
    p(d, "SÉPTIMA. NORMA APLICABLE. En lo no previsto rige {{ ley_arancelaria }}.")
    p(d, "En prueba de conformidad se firman dos ejemplares de un mismo tenor.")
    guardar(d, "convenio_honorarios.docx")


def autorizacion_venta():
    d = nuevo()
    p(d, "AUTORIZACIÓN DE VENTA", negrita=True, centro=True)
    p(d, "En {{ lugar }}, a {{ fecha }}, {{ propietario }}, en adelante EL PROPIETARIO, autoriza a {{ corredor }}, "
         "{{ matricula }}, en adelante EL CORREDOR, a ofrecer en venta el inmueble ubicado en {{ inmueble }}, "
         "{{ datos_catastrales }}.")
    p(d, "PRIMERA. PRECIO. Se ofrece por {{ precio }}, pagadero {{ forma_pago }}.")
    p(d, "SEGUNDA. PLAZO Y EXCLUSIVIDAD. La autorización dura {{ plazo }} y {{ exclusividad }}.")
    p(d, "TERCERA. COMISIÓN. EL PROPIETARIO paga a EL CORREDOR {{ comision }} al {{ momento_comision }}.")
    p(d, "CUARTA. DOCUMENTACIÓN. EL PROPIETARIO declara que el inmueble {{ situacion_dominial }} y entrega {{ documentacion }}.")
    p(d, "QUINTA. PUBLICIDAD Y VISITAS. EL CORREDOR puede publicar el inmueble y mostrarlo {{ visitas }}.")
    p(d, "SEXTA. RESERVAS. Las reservas que reciba EL CORREDOR se informan a EL PROPIETARIO dentro de las 24 horas.")
    p(d, "En prueba de conformidad se firman dos ejemplares de un mismo tenor.")
    guardar(d, "autorizacion_venta.docx")


if __name__ == "__main__":
    for f in (proyecto_resolucion, dictamen_juridico, providencia_pase, nota,
              contrato_locacion_servicios, acta_recepcion, adenda, inicio_expediente,
              memorandum, cedula_notificacion, conformidad_factura, carta_documento, convenio_privado,
              pedido_documentacion, convenio_honorarios, autorizacion_venta):
        f()
        print("ok", f.__name__)
