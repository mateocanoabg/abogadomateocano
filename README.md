<h1 align="center">BUROCRACIA CERO</h1>

<h2 align="center">Creado por el Dr. Mateo Cano</h2>

<p align="center"><b>Abogado, San Fernando del Valle de Catamarca, Argentina</b><br>
abogadomateocano@gmail.com</p>

<p align="center">Herramienta libre y gratuita para que cualquier provincia, municipio u organismo del Estado argentino arme sus actos administrativos en minutos, controle los errores antes de firmar y lleve un registro de su bandeja de trabajo.</p>

---

## El problema

Buena parte del trabajo administrativo es copiar y pegar: sacar datos de un PDF escaneado, pegarlos en el proyecto de resolución, volver a pegarlos en el dictamen, después en el pase. En cada copia se cuela un error: un CUIT con un dígito cambiado, un monto que en letras dice una cosa y en números otra, un plazo vencido, una cláusula que falta en el contrato.

Esos errores frenan expedientes, generan observaciones y, a veces, abren la puerta a irregularidades que nadie detecta a tiempo.

## Qué hace

| Función | Para qué sirve |
|---|---|
| **Armar documentos** | Lee los PDF y Word del expediente (también escaneados, con OCR), encuentra expediente, CUIT, montos, razón social e índice, y arma el proyecto de resolución y el dictamen con los mismos datos. Un solo ingreso, dos documentos. |
| **Informe de control** | Cada documento sale con un CONTROL.txt que dice qué dato se usó y de qué archivo y página salió. Quien firma sabe exactamente qué revisar. |
| **Controlar contratos** | Para cada tipo de contrato (servicios, inmueble, comodato, actuación artística, proveedores, convenio, subsidio, adenda) avisa qué cláusulas faltan, cuáles preocupan y qué documentos hay que pedir. |
| **Revisar cualquier documento** | CUIT con dígito verificador mal, montos en letras distintos a los números, fechas imposibles, huecos sin completar, tildes faltantes, espacios dobles. Sirve también para revisar lo que manda otra área. |
| **Comparar versiones** | Subís dos versiones de un contrato o resolución y ves en rojo y verde qué cambió. Detecta el "doble contrato". |
| **Limpiar antes de enviar** | Saca autor, comentarios y datos ocultos de Word y PDF. |
| **Bitácora de bandeja** | Pegás tu bandeja de tareas del GDE y registra qué entró, qué salió y cuántos días lleva cada expediente. Marca los demorados. Exporta a Excel. Opcional: lee los correos de aviso en modo solo lectura. |
| **Textos de pase** | Pases frecuentes listos para copiar y pegar, con los datos que faltan marcados. |
| **Enseñarle un documento nuevo** | Le das un Word viejo, le decís qué partes cambian, y lo convierte en plantilla con su receta. Sin programar. |
| **IA a elección (opcional)** | Cada usuario conecta la IA que quiera: una local y gratis en su PC, o la de su preferencia con su clave. Lee el expediente, resume y marca faltantes. Antes de enviar afuera tapa CUIT, DNI, CBU y correos. Ver [docs/IA_Y_AVISOS.md](docs/IA_Y_AVISOS.md). |
| **Avisos por Telegram (opcional)** | Te avisa los expedientes demorados en tu propio bot. |
| **Lecciones de expedientes reales** | Los errores que más se repiten en contratos del Estado, convertidos en controles. Ver [docs/LECCIONES.md](docs/LECCIONES.md). |

**No entra al GDE, no usa usuario ni clave y no envía nada a internet** (salvo que vos actives una IA externa o los avisos). Todo queda en la PC de quien lo usa.

## Cómo se usa

### La app (Windows)

1. Bajá este repositorio (botón verde "Code", luego "Download ZIP") y descomprimilo.
2. Doble clic en `iniciar_windows.bat`. La primera vez instala lo necesario (incluso Python, si falta) y deja un acceso directo "Burocracia Cero" en el Escritorio. Después se abre en el navegador, con letra grande y pestañas para armar, revisar contratos, comparar, limpiar, bandeja, pases e IA. Funciona solo en tu PC.

### Por consola

```
pip install -r requirements.txt

# Armar proyecto de resolución + dictamen con el ejemplo ficticio
python -m burocracia_cero armar recetas/resolucion_y_dictamen.yaml ejemplos/expediente_ficticio.txt --datos ejemplos/datos_ficticios.yaml

# Controlar un contrato
python -m burocracia_cero contrato mi_contrato.docx --tipo locacion_servicios

# Revisar cualquier documento
python -m burocracia_cero revisar dictamen.docx

# Registrar la bandeja (pegás y cerrás con Ctrl+Z y Enter); --avisar la envía por Telegram
python -m burocracia_cero bandeja --avisar

# Abrir la app en el navegador
python -m burocracia_cero panel

# Probar la IA configurada o resumir un expediente
python -m burocracia_cero ia
python -m burocracia_cero ia expediente.pdf

# Ver y armar textos de pase
python -m burocracia_cero pase
python -m burocracia_cero pase devolucion_por_faltantes --dato area=Compras --dato "faltantes=constancia de ARCA"

# Convertir un Word viejo en plantilla
python -m burocracia_cero ensenar resolucion_vieja.docx --cambia "JUAN PEREZ=interesado" --cambia "$ 50.000,00=monto" --nombre "Resolucion de subsidio"
```

Para PDF escaneados hay que instalar además [Tesseract](https://github.com/tesseract-ocr/tesseract) con el idioma español.

## Enseñarle cómo trabaja tu oficina

Cada tipo de documento es una **receta**: un archivo de texto (.yaml) que dice qué plantilla usar, qué datos hacen falta y dónde buscarlos. Cualquier empleado puede escribir una sin saber programar. Está explicado paso a paso en [docs/COMO_ENSENARLE.md](docs/COMO_ENSENARLE.md).

Las recetas de cada provincia o municipio se comparten en la carpeta [recetas_comunidad](recetas_comunidad/). Las normas de cada jurisdicción se van sumando en [docs/NORMAS_POR_PROVINCIA.md](docs/NORMAS_POR_PROVINCIA.md).

## Sumarse y proponer mejoras

Este proyecto mejora con cada oficina que lo usa:

- **Encontraste un error o tenés una idea:** abrí un "Issue" (pestaña Issues, botón "New issue"). No hace falta saber programar.
- **Tenés una receta o plantilla que sirve a otros:** mandala por Pull Request o adjuntala en un Issue. Ver [CONTRIBUTING.md](CONTRIBUTING.md).
- **Querés usar la última versión:** en "Releases" está cada versión con lo que cambió ([CHANGELOG.md](CHANGELOG.md)).

**Regla de oro:** nunca subir expedientes, nombres, CUIT ni datos reales. Solo plantillas vacías y ejemplos ficticios. Cada propuesta pasa por un control automático que busca datos personales.

## Reconocimiento y licencia

Burocracia Cero fue creado por el **Dr. Mateo Cano** y se publica bajo la [Licencia Apache 2.0](LICENSE): se puede usar, copiar, modificar y redistribuir gratis, también dentro del Estado, **con la condición de conservar el aviso de autoría del archivo [NOTICE](NOTICE)**.

Si tu organismo lo adopta, si lo mejorás o si lo citás en un trabajo, contalo y mencioná al autor. Para citarlo, GitHub ofrece el botón "Cite this repository" (archivo [CITATION.cff](CITATION.cff)).

Contacto: **abogadomateocano@gmail.com**

## Aviso

Es una herramienta de ayuda. No es asesoramiento legal ni reemplaza la lectura y la firma responsable de cada funcionario. Las plantillas son modelos generales que cada organismo debe adaptar a su normativa. Se ofrece "tal cual", sin garantías, según la licencia.
