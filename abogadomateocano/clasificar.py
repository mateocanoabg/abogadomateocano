"""Clasificar mensajes entrantes en 4 grupos, sin IA (reglas simples y explicables).

- descartar: avisos automáticos, publicidad, notificaciones de sistemas.
- solo_info: copias, recibos, comunicados generales. Basta un resumen de una línea.
- reunion: tiene fecha, hora o enlace de videollamada. Hay que mirar la agenda.
- responder: alguien pregunta o pide algo. Se arma un borrador que pasa por la bandeja de aprobación.

Idea adaptada del agente "chief-of-staff" del proyecto ECC (licencia MIT, ver NOTICE). Código escrito de cero.
"""

import re

GRUPOS = ("descartar", "solo_info", "reunion", "responder")

_AUTOMATICOS = re.compile(r"(?i)no-?reply|noreply|no_responder|notificaci(?:on|ones)@|alerts?@|mailer-daemon|newsletter|"
                          r"boletin@|marketing@|promo")
_PUBLICIDAD = re.compile(r"(?i)darse de baja|unsubscribe|oferta exclusiva|% off|descuento|promoci[oó]n")
_REUNION = re.compile(r"(?i)meet\.google\.com|zoom\.us|teams\.microsoft|webex|\.ics\b|reuni[oó]n|audiencia|"
                      r"turno|entrevista|videollamada|\b\d{1,2}[:.]\d{2}\s*(?:h|hs|horas)?\b")
_PEDIDO = re.compile(r"(?i)\?|¿|podr[ií]a|necesit|solicit|consult|quer[ií]a saber|me (?:pas|envi)|"
                     r"presupuesto|honorarios|cu[aá]nto (?:sale|cuesta)|urgente|plazo|vence")
_INFO = re.compile(r"(?i)recibo|comprobante|factura|constancia de|para su conocimiento|comunicado|"
                   r"se informa|newsletter|bolet[ií]n")


def clasificar(remitente="", asunto="", cuerpo="", en_copia=False):
    """Devuelve (grupo, motivo)."""
    rem, texto = remitente or "", f"{asunto or ''}\n{cuerpo or ''}"
    if _AUTOMATICOS.search(rem):
        return "descartar", "remitente automático"
    if _PUBLICIDAD.search(texto) and not _PEDIDO.search(asunto or ""):
        return "descartar", "publicidad o lista de correo"
    if _REUNION.search(texto) and not en_copia:
        return "reunion", "tiene fecha, hora o enlace de reunión"
    if en_copia:
        return "solo_info", "llegó en copia"
    if _PEDIDO.search(texto):
        return "responder", "hay una pregunta o un pedido"
    if _INFO.search(texto):
        return "solo_info", "es informativo"
    return "solo_info", "sin pedido claro"


def resumen(mensajes):
    """mensajes: lista de dicts con remitente, asunto, cuerpo y opcional en_copia. Devuelve texto corto."""
    grupos = {g: [] for g in GRUPOS}
    for m in mensajes:
        g, motivo = clasificar(m.get("remitente"), m.get("asunto"), m.get("cuerpo"), m.get("en_copia", False))
        grupos[g].append((m, motivo))
    lineas = [f"Para responder: {len(grupos['responder'])}. Reuniones: {len(grupos['reunion'])}. "
              f"Para leer: {len(grupos['solo_info'])}. Descartados: {len(grupos['descartar'])}."]
    for g, titulo in (("responder", "PARA RESPONDER"), ("reunion", "REUNIONES"), ("solo_info", "PARA LEER")):
        if grupos[g]:
            lineas.append(titulo)
            for m, motivo in grupos[g]:
                lineas.append(f"  - {m.get('remitente', '')}: {m.get('asunto', '')} ({motivo})")
    return "\n".join(lineas)
