# Cambios

## 0.3.0 (diciembre de 2026)

- Más fácil: el instalador de Windows instala Python si falta y crea un acceso directo en el Escritorio. Letra y botones más grandes. Pestaña de Ayuda.
- Comparar dos versiones de un documento (rojo y verde), para detectar el doble contrato.
- Limpiar Word y PDF antes de enviar (autor, comentarios, datos ocultos).
- 20 alertas nuevas de cláusulas riesgosas para el Estado, cotejadas entre cuatro fuentes: indemnidad a favor del contratista, renuncia a prerrogativas, mínimos garantizados, aprobación tácita, lucro cesante, cesión libre, preferencia, datos de compradores, uso del escudo oficial y más.
- Panel más seguro: clave por sesión en cada pedido, control de Origin y Sec-Fetch-Site, límite de archivos y descargas encerradas en su carpeta.
- Tabla inicial de normas por provincia (A VERIFICAR) para que cada jurisdicción la complete.

## 0.2.0 (diciembre de 2026)

- App en el navegador (`panel`): armar, revisar contratos, bandeja, pases e IA en pestañas. Solo atiende en la propia PC.
- IA opcional a elección: local (Ollama, LM Studio), OpenRouter, OpenAI, Anthropic, Gemini o servidor propio, configurada en `.env`. Tapa CUIT, DNI, CBU, correos y expedientes antes de enviar afuera.
- Campos de receta con `ia:` para completar lo que la búsqueda no encuentra.
- Avisos por Telegram de expedientes demorados.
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
