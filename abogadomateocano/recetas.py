"""Recetas: cómo se arma cada tipo de documento.

Una receta es un archivo .yaml que cualquier empleado puede escribir sin saber
programar. Dice qué plantillas usar, qué datos hacen falta y dónde buscarlos.
Ver docs/COMO_ENSENARLE.md.
"""

import datetime as _dt
import os
import re

import yaml

from . import patrones, textos, validar

# Archivos de configuración que están en recetas/ pero no son recetas
NO_RECETAS = {"pases.yaml", "contratos.yaml", "citas.yaml", "feriados_extra.yaml", "feriados_provinciales.yaml", "lenguaje_claro.yaml",
               "normas_anuales.yaml", "requisitos_expediente.yaml", "caducidad.yaml", "regimenes.yaml",
               "antes_de_recurrir.yaml", "fuentes_publicas.yaml", "tabla_societaria.yaml", "tabla_prescripcion.yaml", "guia_sas.yaml"}

CALCULOS = {
    "hoy": lambda v, c: _dt.date.today().strftime("%d/%m/%Y"),
    "hoy_largo": lambda v, c: textos.fecha_larga(),
    "anio": lambda v, c: str(_dt.date.today().year),
    "en_letras": lambda v, c: textos.monto_en_letras(v.get(c)),
    "monto_formateado": lambda v, c: (
        textos.formatear_monto(textos.monto_a_numero(v.get(c)))
        if textos.monto_a_numero(v.get(c)) is not None else None
    ),
    "mayusculas": lambda v, c: (v.get(c) or "").upper() or None,
    "fecha_larga": lambda v, c: (
        textos.fecha_larga(textos.leer_fecha(v.get(c))) if textos.leer_fecha(v.get(c)) else None
    ),
}


class Receta:
    def __init__(self, ruta):
        self.ruta = os.path.abspath(ruta)
        self.carpeta = os.path.dirname(self.ruta)
        with open(ruta, encoding="utf-8") as f:
            self.datos = yaml.safe_load(f) or {}
        self.nombre = self.datos.get("nombre", os.path.basename(ruta))
        self.descripcion = self.datos.get("descripcion", "")
        self.campos = self.datos.get("campos", {}) or {}
        self.listas = self.datos.get("listas", {}) or {}
        self.documentos = self.datos.get("documentos", []) or []

    def ruta_plantilla(self, rel):
        candidatos = [os.path.join(self.carpeta, rel), os.path.join(self.carpeta, "..", rel), rel]
        for c in candidatos:
            if os.path.exists(c):
                return os.path.abspath(c)
        raise FileNotFoundError(f"No encuentro la plantilla {rel}")

    def resolver(self, paginas, datos_manual=None, preguntar=None, corregir_tildes=True,
                 usar_ia=True):
        """Completa los campos. Devuelve (valores, origen, alertas)."""
        datos_manual = datos_manual or {}
        valores, origen, alertas = {}, {}, []

        # 1) datos cargados a mano o en un archivo de datos
        for nombre, valor in datos_manual.items():
            valores[nombre] = valor
            origen[nombre] = "cargado a mano"

        # 2) buscar en los documentos del expediente
        for nombre, conf in self.campos.items():
            conf = conf or {}
            if nombre in valores:
                continue
            if "fijo" in conf:
                valores[nombre] = conf["fijo"]
                origen[nombre] = "fijo en la receta"
                continue
            encontrado = None
            for pag in paginas:
                if "buscar_regex" in conf:
                    encontrado = patrones.buscar_regex(conf["buscar_regex"], pag.texto)
                elif "buscar" in conf:
                    encontrado = patrones.buscar(conf["buscar"], pag.texto)
                if encontrado:
                    valores[nombre] = encontrado
                    origen[nombre] = pag.origen
                    break

        # 2 bis) lo que no se encontró y tiene "ia:" se le pregunta a la IA configurada
        pendientes = {n: (c or {}).get("ia") for n, c in self.campos.items()
                      if (c or {}).get("ia") and valores.get(n) in (None, "")}
        if pendientes and usar_ia and paginas:
            from . import ia
            if ia.activa():
                texto = "\n".join(p.texto for p in paginas)
                try:
                    for n, v in ia.extraer_campos(texto, pendientes).items():
                        if v:
                            valores[n] = v
                            origen[n] = "IA (verificar)"
                except Exception as e:  # la IA es opcional: si falla, se sigue sin ella
                    alertas.append(f"IA no disponible: {e}")

        # 3) listas (por ejemplo antecedentes "a orden N")
        for nombre, conf in self.listas.items():
            if nombre in valores:
                continue
            items = []
            regex = conf.get("buscar_regex")
            if regex:
                for pag in paginas:
                    for m in re.finditer(regex, pag.texto, flags=re.MULTILINE):
                        item = {k: re.sub(r"\s+", " ", v).strip() for k, v in m.groupdict().items() if v}
                        if corregir_tildes and "texto" in item:
                            item["texto"], _ = textos.corregir_acentos(item["texto"])
                        item["origen"] = pag.origen
                        items.append(item)
            valores[nombre] = items
            origen[nombre] = f"{len(items)} encontrados" if items else "sin resultados"

        # 4) calculados (montos en letras, fechas, etc.)
        for nombre, conf in self.campos.items():
            conf = conf or {}
            calc = conf.get("calcular")
            if not calc or nombre in datos_manual:
                continue
            funcion, _, campo = calc.partition(":")
            if funcion not in CALCULOS:
                alertas.append(f"{nombre}: el cálculo '{funcion}' no existe")
                continue
            resultado = CALCULOS[funcion](valores, campo.strip())
            if resultado:
                valores[nombre] = resultado
                origen[nombre] = f"calculado ({calc})"

        # 5) preguntar lo que falta y es obligatorio
        for nombre, conf in self.campos.items():
            conf = conf or {}
            if valores.get(nombre) not in (None, ""):
                continue
            pregunta = conf.get("pregunta", nombre)
            respuesta = preguntar(nombre, pregunta) if preguntar else None
            if respuesta:
                valores[nombre] = respuesta
                origen[nombre] = "respondido al armar"
            elif conf.get("obligatorio"):
                valores[nombre] = f"[COMPLETAR: {pregunta}]"
                origen[nombre] = "FALTA"
                alertas.append(f"Falta el dato obligatorio: {pregunta}")
            else:
                valores.setdefault(nombre, "")

        # 6) tildes y controles
        for nombre, conf in self.campos.items():
            conf = conf or {}
            valor = valores.get(nombre)
            if corregir_tildes and isinstance(valor, str) and conf.get("tildes", True):
                nuevo, cambios = textos.corregir_acentos(valor)
                if cambios:
                    valores[nombre] = nuevo
                    alertas.append(f"{nombre}: se agregaron tildes ({', '.join(b for _, b in cambios)})")
            if conf.get("control"):
                alertas.extend(validar.controlar_valor(conf["control"], valores.get(nombre)))
        return valores, origen, alertas
