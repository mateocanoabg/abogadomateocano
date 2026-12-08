# Cambios


## 0.14.0 (08-12-2026)
- Cinco herramientas para pymes (abogadomateocano/pyme.py), en la línea de comandos, el chat y el servidor MCP:
  - prescripcion: fecha probable de prescripción de una deuda o reclamo, con lo que suspende o interrumpe el plazo (CCyC arts. 2541, 2542, 2545 y 2546). Los plazos discutidos no dan fecha.
  - clausulas: marca cláusulas que suelen traer problemas (renovación automática, jurisdicción, límites de responsabilidad, multas, exclusividad, cambio de precio, cesión).
  - cobro: qué tan fuertes son los papeles para cobrar (cheque, pagaré, factura de crédito electrónica, factura, remito, reconocimiento).
  - carta-recibida: hasta cuándo contestar una intimación recibida y qué guardar.
  - datos-personales: puntos a revisar sobre datos de clientes y empleados (Ley 25.326, arts. 6, 7, 9, 12, 14, 16 y 21).
- Tabla de prescripción: LCT art. 256 y CCyC arts. 2541, 2545 y 2546 verificados; estado de la jurisprudencia de seguros de consumo.
- No calcula indemnizaciones laborales ni impuestos: siguen afuera hasta cotejar las reformas con el texto oficial.

## 0.13.0 (08-12-2026)
- Comando sas: guía para constituir una SAS (Ley 27.349). Reglas de la ley cotejadas con el texto oficial, notas por jurisdicción (Ciudad de Buenos Aires con la RG IGJ 11/2026; Catamarca con la Ley 5834), lista de datos a juntar y pasos posteriores. Tabla editable en recetas/guia_sas.yaml, con estado verificado o verificar por fila.
- Semáforo de vigencia: reconoce citas de resoluciones generales ("RG IGJ 11/2024", "Resolución General IGJ N° 3/2020") y admite filas que exigen nombrar el organismo, para no confundir resoluciones de distintos entes. Suma la RG IGJ 11/2024 y la RG IGJ 3/2020, derogadas por la RG IGJ 11/2026.
- Tabla societaria: administradores de SAS (art. 50 de la Ley 27.349) pasa a verificado.

## 0.12.0 (08-12-2026)
- Comando vigencia: avisa si un escrito cita normas que ya no rigen como se las suele citar (Ley 25.323, multas de la Ley 24.013, CPCC Ley 2339 de Catamarca y otras), con tabla editable en recetas/vigencia_normas.json. Solo filas cotejadas con el texto oficial.
- Comando guia: dirección, teléfono y correo de 70 juzgados y organismos de Catamarca, con fuente oficial y fecha (recetas/guia_judicial_catamarca.json).
- Tabla de prescripción editable (recetas/tabla_prescripcion.yaml) con estado verificado o verificar.

## 0.11.1 (diciembre de 2026)
- El panel y el chat incorporan el semáforo de vencimientos de empresas: sección "Empresas" en el panel (subir una planilla .csv o .xlsx, ver el informe y bajar el semáforo en .csv, con planilla de ejemplo de datos ficticios) y en el chat de la página de prueba (planilla .csv o ejemplo; se calcula en el navegador, no sube nada).
- Planilla de ejemplo en ejemplos/vencimientos_ficticio.csv.
- recetas/tabla_societaria.yaml: tabla editable de plazos societarios (SA, SRL y SAS) con norma y estado; solo trae lo cotejado con el texto de la Ley 19.550, el resto figura como "verificar".


## 0.11.0 (diciembre de 2026)
- Para empresas (pymes, medianas y grandes), docs/EMPRESAS.md: semáforo de vencimientos con fecha límite para avisar la no renovación (contratos, alquileres, pólizas, NDA, habilitaciones, documentación del personal; una o varias planillas, por unidad o sucursal), obligaciones recurrentes corridas a día hábil, ajuste de alquiler con el índice que cargue el usuario, control de poderes y facultades de firma, intereses por tramos con tasas propias, juicios y reclamos de la empresa, checklist de contrato contra la política de la empresa con nivel de firma, calendario societario con los plazos del estatuto, actas y libros, cobranzas por antigüedad con orden de cobro, intimaciones enviadas y recibidas, legajos de proveedores y contratistas (habilitado o bloqueado), matriz de aprobaciones y punto de pedido de stock. Quince comandos y cuatro herramientas MCP.
- Ranking de precedentes dentro de una carpeta de fallos (comando precedentes, docs/PRECEDENTES.md): red de citas con peso por antigüedad, citas recibidas, fallos posteriores para controlar y citados que faltan. Idea inspirada en el análisis de redes de citas de JurisRank (I. A. Lerer); código propio, sin su servicio ni sus datos.
- El programa no trae tasas, índices ni topes: los carga el usuario. Lo laboral (liquidaciones, vacaciones, indemnizaciones) sigue afuera hasta cotejar la reforma laboral con el texto oficial.


## 0.10.0 (diciembre de 2026)
- Funciones para juzgados, funcionarios judiciales y secretarios (docs/JUZGADOS.md): modelos de proveído, cédula y oficio escritos de cero con huecos (comando despacho); control de una providencia antes de firmarla (comando proveido: fecha, plazo en letras y números, notificación, audiencias en días inhábiles, normas a verificar); causas paradas por tramos con agenda para volver a mirarlas (comando paradas); tiempos por tipo de trámite desde una planilla, con mediana, cuartiles y cantidad de casos, sin datos personales (comando tiempos). Tres herramientas MCP nuevas.
- docs/PARA_QUIEN.md: una oficina nueva (juzgados y secretarías).


## 0.9.0 (diciembre de 2026)
- Contratos entre privados, del lado de la empresa: contrato de trabajo, apercibimiento o suspensión por escrito, carta de despido con causa, contrato con proveedor o cliente (pyme), acuerdo de confidencialidad y compraventa internacional. Usan cláusulas comunes propias (no las del Estado) y marcan lo que preocupa: sanciones sin hechos concretos, descuentos de sueldo, motivos genéricos de despido, renuncias anticipadas, Incoterm y ley aplicable que faltan. Las normas que se nombran se verifican antes de usar.
- PDF a Word editable (comando word y sección nueva del panel). Los escaneos se leen con OCR si la PC tiene Tesseract; queda el texto de cada página, sin el diseño original, y avisa qué páginas no se pudieron leer.
- Chat: entiende negaciones ("no quiero tapar nada"), actúa solo si está seguro y, si duda entre dos cosas, te deja elegir; recuerda el tema (después de un plazo, "¿y con 15 días?" lo recalcula); registro opcional y apagable, en tu navegador y sin números, de lo que no entendió.
- docs/PARA_QUIEN.md: tres tipos de oficina nuevos (RR.HH., pymes y administración, comercio exterior y relaciones internacionales).

## Cambios previos de la 0.8.x (08-12-2026)
- Panel con interfaz nueva: pantalla de inicio con 6 tarjetas grandes, más herramientas abajo, botón Inicio en cada sección, colores sobrios (verde azulado; rojo solo para errores, verde para lo correcto) y letra normal en los resultados.
- El vencimiento del plazo aparece grande arriba; las notas técnicas, en letra chica.
- Resumen al revisar o armar: "N cosas para mirar antes de firmar".
- Los huecos [COMPLETAR ...] se muestran completos (antes se cortaban a 40 caracteres).
- Versión para probar en el navegador (herramientas/web_probar): chat con voz y adjuntos, sin servidor.

## 0.8.0 (diciembre de 2026)

- Catálogo de fuentes públicas (recetas/fuentes_publicas.yaml y docs/FUENTES_PUBLICAS.md): 207 fuentes oficiales y abiertas. Boletines oficiales de las 24 jurisdicciones (17 con dirección verificada el 08-12-2026, 7 por completar), normativa, jurisprudencia de todos los poderes judiciales, 54 repositorios y revistas con OAI-PMH, bibliotecas y libros gratis y legales, datos abiertos, registros públicos de consulta puntual, compras públicas, fuentes del exterior y programas libres que reemplazan Office y Adobe. Cada fuente dice su licencia, si se puede automatizar y cuándo se verificó. Nada de sitios de piratería.
- Comando fuentes: buscar en el catálogo sin internet, buscar libros que se leen gratis en Open Library, buscar tesis y artículos por OAI-PMH, probar si las direcciones responden y rehacer la guía. También por MCP (buscar_fuentes_publicas, buscar_libro_gratis, buscar_tesis_y_articulos).
- Cinco modelos nuevos para más oficinas: carta documento o intimación, convenio privado (para certificar firmas ante escribano), convenio de honorarios, autorización de venta de inmueble y pedido de documentación.
- docs/PARA_QUIEN.md: qué usar en cada tipo de oficina (abogados y estudios, áreas legales del Estado, escribanías y martilleros, contadores, mesas de entradas y gestores, colegios profesionales y defensorías).
- Conectar la IA propia para gastar menos tokens: la IA usa las herramientas del programa para lo mecánico (sección nueva en IA_Y_AVISOS y aviso en el servidor MCP).
- Bot, tercera revisión externa de seguridad (verificada punto por punto, con pruebas): las órdenes se atienden solo por chat privado, también las del dueño, y en un grupo no contesta nada; avisos internos, pedidos de ayuda y errores van al privado del dueño, sin el texto del usuario ni detalles de la PC; solo envía archivos de su carpeta; controla el tamaño real de lo que baja; nombres de archivo que no se pisan; una orden nueva cancela el botón pendiente; el botón de pases respeta los permisos; en el equipo, sin rol queda como lector y se avisan las entradas mal escritas; tope de 100 filas por planilla desde el celular; el registro de uso no guarda el texto del archivo.
- Técnica legislativa: aplica "Suprímese" (quita una expresión de un artículo), avisa "Renuméranse", marca "Modifícase" como fórmula imprecisa y reconoce "en todo lo que se oponga" como derogación genérica.
- Documentos por trámite: se sumaron ofertas, retiro de pliego y adjudicación (licitación), propuesta y antecedentes (locación de servicios), declaración jurada e informe técnico (ayudas), propuesta de explotación y libre deuda (concesión).
- Probado en una PC con Windows y Python 3.14 (126 pruebas): arreglado el nombre de archivo con ":" que Windows leía como unidad de disco; la salida a un archivo ya no se corta por un caracter raro; las fuentes que fallan dicen por qué (certificado incompleto, rechazo del sitio, sin respuesta) y, si está la librería truststore, se usan los certificados de Windows como en el navegador.
- Comando servicios y docs/SERVICIOS.md: puesta en marcha, soporte mensual por organismo y servicios profesionales del autor. El programa sigue siendo gratis.

## 0.7.0 (diciembre de 2026)

- **Secretario o secretaria jurídica** (comandos `parte`, `escrito`, `controlar`; también por MCP):
  - Parte del día desde una planilla de causas: vencidos, vencen hoy, vencen pronto, sin movimiento hace semanas y datos que faltan. Con descuento de feriados y salida en Word.
  - Escritos cortos de una página (pronto despacho, acompaña documentación, prórroga, copias, autorización, domicilio electrónico) con huecos [COMPLETAR] y sin citas de normas.
  - Control antes de entregar un Word o PDF: huecos, comentarios al margen, cambios sin aceptar, texto oculto, autor del archivo y rastros de herramientas de IA. Dice "SALE" o "NO SALE".
- **Auditar con resumen** (`auditar --resumen`): los hallazgos agrupados en pocas cosas para resolver, lo más pesado primero.
- **Minería**: cuatro tipos de trámite nuevos (concesión, cateo, caducidad y cesión) con los documentos que cada uno exige, y controles de nombre de mina distinto entre documentos, expediente judicial distinto, cateo de más de 10.000 hectáreas, cateo sin canon ni edictos y caducidad sin intimación previa. Lista de trabajo sin verificar: cotejar los artículos con el texto oficial.
- Guías nuevas: [Funciones de secretario jurídico](docs/SECRETARIO_JURIDICO.md), [Comparación con otros asistentes](docs/COMPARACION.md) y [Publicado, y seguir mejorándolo](docs/PROYECTO_PUBLICO.md). La lista de proyectos y datos públicos para mejoras futuras (docs/RECURSOS_EXTERNOS.md) suma datos abiertos de InfoLEG y SAIJ, SEDICI, SciELO y librerías con su licencia.
- SECURITY.md: tabla de riesgos que quedan y qué hacer con cada uno.

## 0.6.0 (diciembre de 2026)

- **Leyes, decretos, resoluciones y ordenanzas** (pestaña nueva, comando `norma`, celular e IA de escritorio):
  - Texto ordenado: aplica la norma modificatoria ("Sustitúyese", "Incorpórase", "Derógase") sobre la vigente y deja una nota en cada artículo tocado.
  - Cuadro comparativo de texto vigente y texto propuesto, en Word apaisado.
  - Control de técnica legislativa: numeración, artículo de forma, remisiones a artículos que no existen o relativas, derogaciones genéricas, vigencia, autoridad de aplicación, reglamentación sin plazo, gasto sin financiamiento, plazos sin aclarar, sanciones sin procedimiento, verbos en futuro, motivos dentro del artículo, montos fijos y partes del decreto (visto, considerando, competencia).
  - Observaciones en Word: lo observado en rojo, la sugerencia en azul y el texto limpio al final.
  - Proyecto de ley, decreto, resolución u ordenanza desde los datos y el articulado. Lista de control de 18 puntos. Guía en docs/LEGISLAR.md.
- **Auditar un expediente** (comando `auditar`): cruza los datos de todos los documentos. CUIT casi iguales (un dígito que se arrastró), montos con ceros de más, montos totales distintos, montos en letras, fechas del año anterior, la ley anual de otro año, el mismo artículo con dos incisos, llamado mezclado con adjudicación, tilde invertida, personería sin acreditar, constancia fiscal vieja y documentos que cada tipo de trámite exige. Indicios con archivo y página, y planilla de hallazgos.
- **Juicios** (pestaña nueva): tablero de caducidad de instancia con ferias, astreintes acumuladas, lista de control antes de recurrir (extraordinario, casación, apelación) y qué código rige según la fecha.
- **Bot en equipo**: un bot compartido por la oficina con roles (colega o lector), menú de botones para quien no quiere escribir órdenes, una palabra al enviar un archivo (tapar, claro, norma, auditar, contrato), botón "Necesito ayuda", resumen al dueño de lo que usa cada uno (avisado al entrar) y registro de uso sin contenido. Guía en docs/BOT_EQUIPO.md.
- Directorio de portales públicos de los poderes judiciales de todo el país (docs/PORTALES_JUDICIALES.md).
- Seguridad (tercera revisión externa, cada punto con prueba): el estado del panel y las descargas piden la clave de la sesión; planillas a prueba de fórmulas de Excel; recetas solo de sus carpetas y la oficial no se pisa; nombres de archivo del celular saneados; cabeceras CSP completas y nosniff; comparación de clave en tiempo constante; rutas de la IA sin distinguir mayúsculas en Windows; la IA de escritorio no recibe .env, tablas privadas ni registros.

## 0.5.0 (diciembre de 2026)

- Pestaña "Herramientas" (también por consola, celular e IA de escritorio): foliar PDF (une y numera fojas, con opción frente y dorso), separar PDF por páginas, pasar Word a PDF (con Word o LibreOffice de la PC), antigüedad entre dos fechas, controlar CUIT, CUIL, CBU y DNI, y vencimientos al calendario (.ics con aviso dos días antes).
- Modelos nuevos: memorándum interno, cédula de notificación con constancia de entrega y certificación de servicios con conformidad de factura.

- Opiniones con permiso: comando "opinion" arma un pedido en GitHub ya completo (texto, funciones usadas y diagnóstico). Lo ves antes y lo enviás vos. El programa solo cuenta en tu PC qué funciones usás, sin contenido; se apaga con AMC_SIN_CONTADOR=1.
- Bandeja de aprobación: un agente o la IA propone un mensaje y no sale hasta que una persona aprueba ese texto exacto. Si el texto cambia, hay que aprobar de nuevo. Cada mensaje se envía una sola vez y queda el recibo.
- Revisar configuración de IA: busca claves a la vista (las muestra tapadas), .env que se podría subir, permisos de "cualquier comando", servidores MCP sin versión fija e instrucciones peligrosas.
- Clasificar mensajes en 4 grupos (descartar, para leer, reunión, para responder) sin IA.
- Feriados provinciales: se elige la provincia con AMC_PROVINCIA. Catamarca verificada con el Digesto (11/05, 25/08 y 07/09). Las demás provincias solo avisan "verificar" hasta que alguien confirme la norma.
- Seguridad (revisión de otras IA, cada punto verificado y probado): ruta de receta del panel con realpath; el panel solo se abre con la clave que pone el programa en la dirección; rechaza tamaños de envío negativos; los errores inesperados no muestran rutas internas; el bot solo obedece a su dueño aunque esté en un grupo (AMC_TELEGRAM_USUARIO); nombres de archivo sin comillas ni saltos de línea al enviarlos; nombres de carpetas de salida de la IA limpios.
- Ideas adaptadas del proyecto ECC (licencia MIT), con código propio. Ver NOTICE.

## 0.4.1 (diciembre de 2026)

- Comando "diagnostico" (y herramienta para la IA de escritorio): informe corto con versión, librerías y pruebas con datos inventados. No incluye documentos, datos personales ni rutas de la PC. Sirve para pedir ayuda.
- Guía de mantenimiento: cómo mejorar el programa con tu IA, cómo devolver mejoras y cómo pedir ayuda.
- Plantillas de ayuda de GitHub actualizadas para pegar el diagnóstico.
- Lenguaje claro: más de 70 expresiones nuevas. Las fórmulas con efecto jurídico (hace lugar, notifíquese, archívese, visto, considerando) no se tocan.

## 0.4.0 (diciembre de 2026)

- Nuevo nombre: abogadomateocano (abogadomateocano.com). Textos más neutrales.
- Muchos documentos desde una planilla Excel o CSV: una fila = un documento. Planilla vacía por receta.
- Plantillas nuevas: adenda e inicio de expediente.
- Plazos en días hábiles con feriados nacionales (librería libre holidays) y asuetos propios de la oficina.
- Buscar en el expediente con página, sin IA ni internet, e índice de todo el expediente en planilla.
- Lenguaje claro: oraciones largas, expresiones con forma más simple e índice de lectura.
- Tapar datos personales (DNI, CUIT, CBU, correos, teléfonos, domicilios y nombres) con tabla privada para volver atrás. La IA externa usa el mismo tapado.
- Uso desde el celular con un bot propio de Telegram que solo responde a su dueño.
- Conexión con IA de escritorio por MCP, limitada a carpetas permitidas.
- Controles de seguridad automáticos (bandit, pip-audit, Dependabot). Plantillas con autor Dr. Mateo Cano.

## 0.3.0 (diciembre de 2026)

- Más fácil: el instalador de Windows instala Python si falta y crea un acceso directo en el Escritorio. Letra y botones más grandes. Pestaña de Ayuda.
- Comparar dos versiones de un documento (rojo y verde), para ver qué cambió entre versiones.
- Limpiar Word y PDF antes de enviar (autor, comentarios, datos ocultos).
- 20 alertas nuevas de cláusulas riesgosas para el Estado, cotejadas entre cuatro fuentes: indemnidad a favor del contratista, renuncia a prerrogativas, mínimos garantizados, aprobación tácita, lucro cesante, cesión libre, preferencia, datos de compradores, uso del escudo oficial y más.
- Panel más seguro: clave por sesión en cada pedido, control de Origin y Sec-Fetch-Site, límite de archivos y descargas encerradas en su carpeta.
- Tabla inicial de normas por provincia (A VERIFICAR) para que cada jurisdicción la complete.

## 0.2.0 (diciembre de 2026)

- App en el navegador (`panel`): armar, revisar contratos, bandeja, pases e IA en pestañas. Solo atiende en la propia PC.
- IA opcional a elección: local (Ollama, LM Studio), OpenRouter, OpenAI, Anthropic, Gemini o servidor propio, configurada en `.env`. Tapa CUIT, DNI, CBU, correos y expedientes antes de enviar afuera.
- Campos de receta con `ia:` para completar lo que la búsqueda no encuentra.
- Avisos por Telegram con el resumen de la bandeja.
- Controles nuevos: día de la semana contra fecha, horarios después de medianoche, CBU, una parte con varios nombres, figuras jurídicas mezcladas, remisiones a cláusulas inexistentes, anexos citados, párrafos repetidos, años distintos, cuotas que no suman el total, citas nacionales en organismos locales y nombres desactualizados.
- Control de contratos ampliado: concesión de espacios, contratación directa, legítimo abono, rescisión, ticketing y patrocinio; alertas de título ejecutivo, mora automática, moneda extranjera, confidencialidad, pago en especie y seguros mal armados.
- Guía de lecciones de expedientes reales (docs/LECCIONES.md).

## 0.1.0 (diciembre de 2026)

Primera versión pública, creada por el Dr. Mateo Cano.

- Armado de proyecto de resolución y dictamen con los mismos datos, desde PDF, Word o imágenes (OCR opcional).
- Informe de control con el origen de cada dato (archivo y página).
- Control de contratos por tipo: cláusulas faltantes, cláusulas peligrosas y documentos a pedir.
- Revisión de cualquier documento: CUIT, montos en letras y números, fechas, huecos, tildes.
- Bitácora de bandeja: entradas, salidas y días de demora; lectura opcional de correos de aviso.
- Textos de pase listos para copiar.
- Enseñarle un documento nuevo desde un Word viejo.
- Ventana simple para Windows.
