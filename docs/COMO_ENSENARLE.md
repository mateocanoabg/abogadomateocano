# Cómo enseñarle a abogadomateocano el trabajo de tu oficina

No hace falta programar. Hay dos caminos.

## Camino rápido: desde un Word que ya tenés

1. Elegí un documento bien hecho que ya usaste (una resolución, una nota, un contrato). **Hacé una copia y borrale primero todo dato sensible que no vaya a cambiar.**
2. Anotá qué partes cambian cada vez: el nombre del interesado, el CUIT, el monto, el expediente.
3. Corré:

```
python -m abogadomateocano ensenar copia.docx --cambia "NOMBRE QUE CAMBIA=interesado" --cambia "20-00000000-0=cuit" --cambia "$ 10.000,00=monto" --nombre "Mi documento"
```

4. Se crean dos archivos en `mis_recetas/`: la plantilla (.docx) con los campos `{{ interesado }}`, `{{ cuit }}`, `{{ monto }}`, y la receta (.yaml) con un esqueleto. Abrí la receta y completá dónde se busca cada dato.

## La receta, explicada

```yaml
nombre: Resolución de subsidio
descripcion: Para qué sirve, en una línea.

documentos:                      # uno o varios documentos con los mismos datos
  - plantilla: ../plantillas/mi_plantilla.docx
    salida: "Resolucion {expediente}.docx"

campos:
  expediente:
    pregunta: Número de expediente      # lo que se pregunta si no se encuentra
    buscar: expediente_gde              # patrón ya armado (lista abajo)
    control: expediente                 # control automático
    obligatorio: true                   # si falta, queda marcado [COMPLETAR]
    tildes: false                       # no tocar tildes en este campo
  interesado:
    buscar_regex: "(?i)raz[oó]n social\\s*:\\s*(.+)"   # búsqueda propia: lo que está entre paréntesis
  monto:
    buscar: monto
    control: monto
  monto_letras:
    calcular: en_letras:monto           # PESOS UN MIL ... CON 00/100
  fecha:
    calcular: hoy_largo                 # 7 de diciembre de 2026
  multa:
    fijo: "hasta el diez por ciento (10%)"   # siempre el mismo texto

listas:
  antecedentes:                         # para repetir "Que a orden N obra ..."
    buscar_regex: "(?m)^\\s*(?P<orden>\\d{1,3})\\s+(?P<documento>[A-Z]{2,6}-\\d{4}-\\d{6,8}\\S*)\\s+(?P<texto>.+)$"
```

### Patrones listos (`buscar:`)

`expediente_gde`, `documento_gde`, `numero_gde_corto`, `cuit`, `dni`, `monto`, `fecha`, `fecha_larga`, `email`, `orden`, `cbu`.

### Controles (`control:`)

`cuit` (dígito verificador), `dni`, `expediente` (formato GDE), `monto` (que sea un número positivo), `fecha` (que exista y tenga un año razonable).

### Cálculos (`calcular:`)

`hoy`, `hoy_largo`, `anio`, `en_letras:campo`, `monto_formateado:campo`, `mayusculas:campo`, `fecha_larga:campo`.

## En la plantilla Word

- Un dato: `{{ interesado }}`
- Repetir párrafos: en un párrafo solo `{%p for a in antecedentes %}`, después el párrafo a repetir con `{{ a.orden }}` y `{{ a.texto }}`, y al final en otro párrafo solo `{%p endfor %}`.
- Algo condicional: `{% if plazo %}por el plazo de {{ plazo }}{% endif %}`

Todo lo que permite la librería [docxtpl](https://docxtpl.readthedocs.io) funciona.

## Controles de contratos

En `recetas/contratos.yaml` cada tipo de contrato tiene:

- `clausulas`: lo que no puede faltar, con las palabras que la delatan.
- `alertas_rojas`: lo que no debería estar.
- `documentos`: lo que hay que pedir.

Para endurecer los controles de tu organismo, sumá líneas. Para un tipo nuevo, copiá uno y cambiale el nombre.

## Compartir lo que hiciste

Pasá tu receta y tu plantilla (sin datos reales) a `recetas_comunidad/<tu-provincia-o-municipio>/` y mandala como Pull Request, o adjuntala en un Issue. Ver [CONTRIBUTING.md](../CONTRIBUTING.md).
