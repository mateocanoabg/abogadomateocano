# Recursos externos para seguir mejorando

Proyectos públicos que sirven de idea o de pieza para próximas versiones. El catálogo completo de fuentes que el programa ya consulta está en [FUENTES_PUBLICAS.md](FUENTES_PUBLICAS.md). Nada de esto está instalado: antes de sumar código ajeno se lee su licencia y se prueba aparte.

| Recurso | Qué es | Para qué nos sirve | Licencia (según su página) |
|---|---|---|---|
| Legalize-es (GitHub) | Toda la legislación consolidada de España como archivos de texto, con cada reforma guardada como un cambio fechado | Idea para el texto ordenado: guardar cada versión de una ley local con su fecha y ver qué cambió en cada reforma | El texto legal es de dominio público; ver la licencia del código en el repositorio |
| API de legislación consolidada del BOE | Textos consolidados por bloques, con cada versión | Modelo de cómo publicar textos ordenados por artículo y por fecha | Datos abiertos |
| "Algorithm for Automatic Legislative Text Consolidation" (arXiv 2501.16794, NLLP 2024) | Método para consolidar textos legales en forma automática | Cotejar nuestro texto ordenado con su enfoque | Artículo académico |
| AymurAI (Hugging Face) | Modelos para anonimizar y extraer datos de resoluciones judiciales en castellano, hechos en Argentina | Mejorar "Tapar datos" con un modelo local opcional | MIT |
| MAPA (Pangeanic, Hugging Face) | Detección de datos personales en textos legales en castellano, para administraciones públicas | Otra opción local para tapar datos | Apache 2.0 |
| RoBERTalex (PlanTL) | Modelo de lenguaje entrenado con textos jurídicos en castellano | Base para clasificar documentos del expediente sin enviar nada afuera | Ver su página |

## Datos y código de Argentina para sumar más adelante

Relevado el 06/10/2026 con las páginas de cada proyecto. Las licencias y las fechas pueden haber cambiado: antes de usar algo, volvé a leer su licencia, probalo aparte y, si es un servicio, no le envíes datos de clientes.

| Recurso | Qué ofrece | Licencia (según su página) | Cómo lo usaríamos |
|---|---|---|---|
| Base InfoLEG de normativa nacional (datos.jus.gob.ar) | Metadatos de unas 300.000 normas con su identificador | CC BY 4.0 | Armar un índice de normas y traer el texto solo de las que importan |
| Base SAIJ de normativa provincial (datos.jus.gob.ar) | Leyes, decretos-ley, códigos y constituciones provinciales | CC BY 4.0 | Ver qué provincias trae y cuáles tienen texto |
| SEDICI (UNLP) y SciELO Argentina | Doctrina y tesis con acceso abierto por OAI-PMH | La de cada obra, casi siempre Creative Commons | Cosecha incremental de doctrina, citando la fuente |
| Dataset `jurisprudencia-Argentina-SAIJ` (Hugging Face) | Sumarios de fallos del SAIJ en un solo archivo grande | Apache-2.0, pero el contenido sigue los términos del SAIJ | Procesarlo por líneas y filtrar por voces; no redistribuirlo |
| `saij-mcp` (GitHub y PyPI) | Cliente MCP del buscador público del SAIJ | MIT | Idea para un cliente propio, con el PDF del fallo como adjunto |
| `@ar-agents/boletin-oficial` | Boletín Oficial nacional como datos ordenados | MIT | Idea para avisar normas nuevas (está en TypeScript, habría que portarla) |
| ArgentinaDatos | Feriados y otros datos públicos | MIT | Contraste para el cálculo de plazos; no es fuente jurídica |
| `juriscraper` (Free Law Project) | Diseño de un lector por tribunal, con pruebas | BSD-2-Clause | Modelo de diseño para el directorio de portales judiciales |
| `ocrmypdf` y `docling` | Agregar texto a PDF escaneados y convertir PDF a texto | MPL-2.0 y MIT | Mejorar la lectura de escaneos, como opcional |
| `sqlite-vec` | Búsqueda por significado dentro de SQLite | MIT o Apache-2.0 | Complemento opcional del buscador por palabras |
| Proyecto de la Facultad de Derecho de la Universidad de Palermo (servidor MCP de legislación) | Cada respuesta trae huella, fecha de captura y enlace a la fuente | Sin licencia visible | Solo como idea: citar siempre fuente y fecha |
| `argentina-data-mcp` | Búsqueda en InfoLEG y Boletín Oficial | PolyForm Noncommercial | No se adapta: no permite uso comercial |

Lo que no vamos a usar: sitios de piratería de libros y cualquier servicio que pida enviar datos de clientes a un tercero.

¿Conocés otro? Sumalo con un Pull Request.
