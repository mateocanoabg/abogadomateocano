# Cambios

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
