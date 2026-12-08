# Leyes, decretos, resoluciones y ordenanzas

Herramientas para quien redacta, revisa u observa normas: asesorías de gobierno, legislaturas, concejos deliberantes, secretarías legales y técnicas, y estudios que asesoran al Estado. Sin IA y sin internet.

## Qué hace

| Necesitás | Comando | Resultado |
|---|---|---|
| Saber cómo queda una ley después de una reforma | `norma ordenar vigente.docx modificatoria.docx --nombre "Ley 1234"` | Texto ordenado en Word, con una nota en cada artículo tocado, y el cuadro comparativo |
| Comparar el texto vigente con un proyecto completo | `norma comparar vigente.docx proyecto.docx` | Cuadro comparativo artículo por artículo (nuevo, modificado, se quita, derogado) |
| Revisar un proyecto antes de elevarlo o de firmarlo | `norma controlar proyecto.docx --tipo decreto` | Observaciones de técnica legislativa y un Word con lo observado en rojo, la sugerencia en azul y el texto limpio al final |
| Armar el proyecto desde cero | `norma proyecto --tipo ley --datos datos.yaml` | Proyecto con fórmula, articulado numerado, artículo de forma y fundamentos |
| La lista de control | `norma lista` | 18 preguntas antes de elevar |

En la app está en la pestaña **Leyes y decretos**. Desde el celular: enviá el proyecto con la palabra `norma`.

## Cómo lee la modificatoria

Reconoce las fórmulas de uso común, con el texto nuevo entre comillas:

- "Sustitúyese el artículo 5° de la Ley ..., el que quedará redactado de la siguiente manera: "ARTÍCULO 5°.- ...""
- "Modifícase el artículo ...", "Reemplázase el artículo ..."
- "Incorpórase como artículo 5° bis ... el siguiente: "...""
- "Derógase el artículo 7°", "Deróganse los artículos 7° y 9°"

Lo que no puede aplicar lo avisa: un artículo que no existe, una incorporación con un número que ya está, un artículo tocado dos veces, una modificación sin el texto nuevo. **El texto ordenado es de trabajo: cotejalo con la publicación oficial antes de citarlo.**

## Qué controla

Numeración correlativa y sin repetidos; artículo de forma al final; remisiones a artículos que no existen y remisiones relativas ("el artículo anterior"); derogación genérica ("toda norma que se oponga"); modificaciones sin transcribir el texto nuevo; "y/o"; plazos en días sin decir si son hábiles o corridos; reglamentación sin plazo; artículos muy largos; normas citadas sin número o decretos sin año; vigencia desde una fecha pasada; régimen u organismo sin autoridad de aplicación; algo que genera gasto sin decir cómo se paga; sanciones sin procedimiento ni defensa; verbos en futuro; motivos dentro del artículo; artículos declamativos; montos fijos en pesos; anexos citados; partes que quedaron sin completar; y en decretos y resoluciones: visto, considerandos que empiezan con "Que", fórmula "Por ello" y la norma que da competencia a quien firma.

## Orden sugerido de un proyecto

| Bloque | Contenido |
|---|---|
| Preliminar | Objeto, ámbito de aplicación, definiciones (solo las necesarias) |
| Orgánico | Autoridad de aplicación y sus funciones |
| Sustantivo | Derechos, obligaciones, requisitos, beneficios, procedimiento |
| Sancionatorio | Infracciones, sanciones, procedimiento y destino de las multas |
| Financiero | De dónde sale el dinero y qué partida se afecta |
| Final | Transitorias, modificaciones y derogaciones expresas, adhesión de municipios, plazo para reglamentar, vigencia |
| De forma | "Comuníquese, publíquese y archívese" |

## Reglas de redacción que más se olvidan

- Un tema por artículo. Los motivos van en los fundamentos o en los considerandos, no en el artículo.
- Verbos en presente: "la autoridad otorga", no "otorgará".
- Decir quién hace qué. Misma palabra para el mismo concepto en todo el texto.
- Remisiones con número de artículo, nunca "el anterior".
- Derogaciones y modificaciones expresas, con número de norma y artículo, transcribiendo el artículo completo como queda.
- Plazos: hábiles o corridos, y desde cuándo corren.
- Montos en una unidad que se actualiza (módulo, JUS, unidad tributaria), no en pesos fijos.
- Autoridad de aplicación con nombre estable: "el ministerio con competencia en la materia, o el organismo que lo reemplace".
- Régimen transitorio: qué pasa con los trámites en curso.

## Para leer más (fuentes públicas)

- Manual de Técnica Legislativa del Digesto Jurídico Argentino (dir. Antonio A. Martino).
- Héctor Pérez Bourbon, Manual de Técnica Legislativa (Fundación Konrad Adenauer y UCA, 2007).
- Decreto nacional 336/2017: lineamientos para la redacción de documentos administrativos.
- CABA: Manual de Lenguaje Claro (Resolución 185/SECLYT/22), con una parte de técnica legislativa.
- Directrices de técnica normativa de España (BOE-A-2005-13020): buen espejo para el orden de las disposiciones.

Cada provincia tiene su constitución, el reglamento de sus cámaras y, a veces, su propio manual: sumalos en `recetas_comunidad` y compartilos con un Pull Request.
