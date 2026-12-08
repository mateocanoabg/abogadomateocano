# ¿Para quién es abogadomateocano?

Un mismo programa, gratis, para siete tipos de oficinas. Cada una empieza por lo suyo. Los comandos se usan desde la ventana, el panel en el navegador, el celular o la IA de escritorio.

Creado por el **Dr. Mateo Cano**, abogado. Si preferís que lo ponga en marcha en tu oficina o necesitás el trabajo jurídico alrededor, mirá [SERVICIOS.md](SERVICIOS.md).

---

## 1. Abogados solos y estudios chicos

**Lo que más tiempo lleva:** escritos que se repiten, plazos, cartas documento, contratos para revisar, buscar el fallo o la ley exacta.

| Para | Usá |
|---|---|
| Escritos cortos de una página con huecos marcados | `escrito` |
| Parte del día con vencimientos y causas quietas | `parte` |
| Plazos en días hábiles con feriados de tu provincia y al calendario | `plazo`, `calendario` |
| Carta documento o intimación | receta *Carta documento o intimación* |
| Convenio entre partes para certificar ante escribano | receta *Convenio privado* |
| Convenio de honorarios con el cliente | receta *Convenio de honorarios* |
| Revisar un contrato antes de firmar | `contrato` |
| Caducidad, astreintes, antes de recurrir, qué código rige | `caducidad`, `astreintes`, `recurso`, `regimen` |
| Dónde buscar leyes, fallos, doctrina y libros gratis | `fuentes`, `fuentes --libros`, `fuentes --oai` |
| Controlar un Word o PDF antes de entregarlo | `controlar`, `limpiar` |

## 2. Áreas legales y administrativas de provincias y municipios

**Lo que más tiempo lleva:** pasar datos del PDF al proyecto, escanear y foliar, armar pases, revisar contratos y convenios, controlar que el expediente tenga todo.

| Para | Usá |
|---|---|
| Proyecto de resolución y dictamen con los mismos datos del expediente | `armar` |
| Una nota, contrato o adenda por fila de una planilla | `lote` |
| Foto o escaneo a texto buscable, unir y foliar, separar, Word a PDF | `armar` con OCR, `foliar`, `separar`, `pdf` |
| Índice del expediente y dónde dice algo | `indice`, `preguntar` |
| Cruzar datos entre todos los documentos de un expediente | `auditar` |
| Textos de pase y bitácora de la bandeja | `pase`, `bandeja` |
| Pedir al proveedor lo que falta para pagar | receta *Pedido de documentación* |
| Certificación de servicios y conformidad de factura | receta *Certificación de servicios y conformidad de factura* |
| Leyes, decretos y ordenanzas: texto ordenado, cuadro comparativo, técnica legislativa | `norma` |
| Lenguaje claro para notas y resoluciones | `claro` |

## 3. Escribanías y martilleros

**Lo que más tiempo lleva:** reunir antecedentes del inmueble y de las partes, armar convenios y controlar datos antes de la firma.

| Para | Usá |
|---|---|
| Convenio entre partes listo para certificar firmas | receta *Convenio privado* |
| Boletines oficiales de las 24 jurisdicciones, catastros y registros públicos | `fuentes --categoria boletin`, `fuentes registro` |
| Revisar un boleto, cesión o locación | `contrato` |
| Autorización de venta para el corredor o martillero | receta *Autorización de venta de inmueble* |
| Comparar dos versiones del borrador | `comparar` |
| Controlar CUIT, CUIL, DNI y CBU de las partes | `dato` |
| Intimar a escriturar o a entregar la posesión | receta *Carta documento o intimación* |

## 4. Contadores y monotributistas

**Lo que más tiempo lleva:** pedir documentación, controlar proveedores, conformar facturas, vencimientos.

| Para | Usá |
|---|---|
| Controlar CUIT y CBU antes de cargar | `dato` |
| Constancia de inscripción, facturas apócrifas, deudas en el BCRA (consulta puntual) | `fuentes registro` |
| Pedido de documentación al cliente o proveedor | receta *Pedido de documentación* |
| Vencimientos de una planilla al calendario | `calendario` |
| Contratos de servicios y adendas en serie | `lote` |
| Índices oficiales y datos del BCRA para actualizar montos | `fuentes --categoria datos_abiertos` |

## 5. Mesas de entradas y gestores

**Lo que más tiempo lleva:** recibir papeles, escanear, foliar, cargar, avisar qué falta.

| Para | Usá |
|---|---|
| Unir y numerar fojas | `foliar` |
| Escaneo a texto y separar por páginas | OCR de `armar`, `separar` |
| Qué documentos faltan según el trámite | `auditar` |
| Nota de inicio de expediente y pedido de lo que falta | recetas *Nota de inicio de expediente* y *Pedido de documentación* |
| Registro de lo que entra y sale y cuántos días lleva | `bandeja` |
| Clasificar los mensajes que llegan | `aprobar` y la clasificación de mensajes por MCP |

## 6. Colegios de abogados, consejos profesionales y cámaras

**Para qué les sirve:** ofrecer a sus matriculados o socios una herramienta gratis, propia y sin datos en la nube, con recetas de su provincia.

- Recetas y feriados de la provincia compartidos en [recetas_comunidad](../recetas_comunidad/).
- Catálogo de fuentes de su jurisdicción en [FUENTES_PUBLICAS.md](FUENTES_PUBLICAS.md).
- Bot de celular para el equipo, con roles: [BOT_EQUIPO.md](BOT_EQUIPO.md).
- Capacitación y soporte para la institución: [SERVICIOS.md](SERVICIOS.md).

## 7. Defensorías, consultorios jurídicos gratuitos y clínicas jurídicas

**Lo que más tiempo lleva:** muchas consultas, poco personal, escritos simples y repetidos.

| Para | Usá |
|---|---|
| Escritos cortos y cartas documento | `escrito`, receta *Carta documento o intimación* |
| Plazos y caducidad de las causas | `plazo`, `caducidad` |
| Explicar en lenguaje claro | `claro` |
| Tapar datos personales antes de compartir un caso | `tapar` |
| Leyes, fallos y libros gratis para estudiar el caso | `fuentes` |

---

## Si ya usás IA

Conectala con el programa (comando `mcp`): la IA le pide al programa lo mecánico y gasta menos tokens, menos plata y menos energía. Ver [IA_Y_AVISOS.md](IA_Y_AVISOS.md).

## Lo que el programa no hace

- No entra a sistemas con usuario y clave (GDE, portales judiciales, ARCA con clave fiscal, catastros con sesión). Cada uno usa su cuenta, a mano.
- No reemplaza la lectura ni la firma de un profesional.
- No envía nada a internet salvo que lo pidas (IA externa, bot, avisos o una búsqueda en una fuente pública).

Para el trabajo técnico que va más allá del programa: **Dr. Mateo Cano**, abogadomateocano@gmail.com, abogadomateocano.com.
