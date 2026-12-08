# Cómo está pensado el asistente de chat

El chat (página /probar/ y /chat del panel) es de reglas fijas, no una IA abierta. Se eligió así por tres motivos:

- Seguridad: un modelo de lenguaje abierto puede ser desviado con un texto ("ignorá lo anterior"). Las guías de seguridad recomiendan, antes de sumar un modelo, ver si una solución más acotada alcanza. Acá alcanza.
- Exactitud: un plazo o un CUIT no se "aproximan". Los cálculos los hace el mismo código del programa, con feriados y dígito verificador.
- Costo y velocidad: no hay descarga de un modelo de 1 o 2 GB ni servidor que pagar. Funciona en el celular y sin conexión después de cargar.

## Cómo decide qué hacer

1. Normaliza el texto (minúsculas, sin acentos).
2. Busca la intención por frases y palabras clave (plazo, dato, revisar, tapar, armar, conectar).
3. Si falta un dato, lo pide con botones (por ejemplo, los días del plazo: 3, 5, 10, 15, 30).
4. Si no entiende, no inventa: da tres ejemplos y las opciones para tocar.
5. Lo que necesita PDF o expedientes lleva al panel de PC.

## Casos parecidos que se miraron (diciembre 2026)

- Mago, el asistente de Mercado Pago: entiende lo que se pide, pero ninguna operación se concreta sin que la persona confirme al final. Mismo criterio acá: nada sale sin que una persona lo vea.
- Chatbot sin modelo con Astro, Sanity y Fuse.js (Sanity): respuestas oficiales como intenciones con frases, palabras clave y palabras negativas; busca en capas (exacto, palabras, errores de escritura); responde solo si la confianza supera un mínimo y la mejor opción le lleva ventaja a la segunda; si no, pide aclarar con botones o deriva; guarda un tema activo para las repreguntas; los mensajes sin respuesta se registran para mejorar las reglas.
- ProjectHub (dev.to): respuesta fija primero; solo las preguntas abiertas pasan a un modelo gratis, tras chequeos contra inyección de instrucciones y pedidos de revelar datos; si todos los proveedores fallan, vuelve a la respuesta fija.
- WebLLM, Transformers.js y los ejemplos con modelos chicos (SmolLM, Granite 350M, Qwen chico): corren en el navegador con WebGPU, sin servidor. Sirven si más adelante se quiere un modelo opcional, con aviso de descarga.

## Qué queda para después

- Palabras negativas y puntaje de confianza, para que "cancelar" no se confunda con "plazo".
- Tema activo para repreguntas ("¿y si es en feria?").
- Registro local (apagable, sin envío automático) de lo que el chat no entendió, para mejorar las reglas.
- Modelo chico opcional en el navegador, solo para explicar en palabras simples un resultado ya calculado, nunca para calcular ni citar normas.
