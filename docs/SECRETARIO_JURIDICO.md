# Funciones de secretario o secretaria jurídica

Qué hace en el día a día quien secunda a un abogado, a un jefe de área o a una asesoría de gobierno, y cuánto de eso ya hace este programa. Todo corre en tu PC, sin IA y sin internet, salvo que vos la conectes.

## Lo que ya está

| La tarea | Cómo se pide | Qué entrega |
|---|---|---|
| Saber qué vence hoy y qué se está durmiendo | `abogadomateocano parte planilla.xlsx` | Parte del día: vencidos, vencen hoy, vencen pronto, sin movimiento hace semanas y planilla con datos faltantes. Opcional en Word con `--word` |
| Armar un escrito de trámite | `abogadomateocano escrito pronto_despacho --dato caratula="..."` | Un Word de una página con huecos [COMPLETAR] donde falta un dato. Tipos: pronto despacho, acompaña documentación, prórroga, copias, autorización, domicilio electrónico |
| Controlar antes de entregar | `abogadomateocano controlar escrito.docx` | "SALE" o "NO SALE": huecos, comentarios al margen, cambios sin aceptar, texto oculto, autor del archivo y rastros de herramientas de IA |
| Controlar un expediente completo | `abogadomateocano auditar *.pdf --tramite ...` | Los errores que están entre documentos (CUIT, montos, fechas, incisos, personería, documentos que faltan) |
| Decirle al jefe lo que importa, no una lista larga | `abogadomateocano auditar *.pdf --resumen` | Los hallazgos agrupados en pocas cosas para resolver, lo más pesado primero |
| Caducidad de instancia y plazos | `caducidad`, `astreintes`, `regimen`, `plazos` | Tablero de vencimientos y cuentas |
| Leyes, decretos y ordenanzas | `norma ordenar`, `norma controlar`, `norma proyecto` | Texto ordenado, cuadro comparativo, observaciones en rojo y azul |
| Documentos del expediente | `indice`, `preguntar`, `lote`, `tapar` | Índice por página, búsqueda con cita de página, datos personales tapados |
| Trabajo desde el celular | `bot` | Lo mismo con botones, solo o con un equipo con roles |

Con una IA de escritorio conectada por MCP, todo lo anterior se pide en una conversación: "qué vence hoy en esta planilla", "controlá este Word antes de enviarlo".

## Cómo se arma la planilla del parte diario

Una hoja de Excel o un CSV con estas columnas (el orden no importa; las que no tengas, dejalas afuera):

- `causa` (o `expediente`): el nombre o número;
- `juzgado` (u `organo`);
- `vencimiento`: fecha en DD/MM/AAAA;
- `ultimo_movimiento`: fecha de la última novedad;
- `tarea`: qué hay que hacer;
- `responsable`.

El programa no consulta ningún sistema judicial: trabaja con las fechas que cargues. Los feriados nacionales los descuenta; los provinciales sin verificar, no, y avisa.

## Lo que se aprendió de trabajar con jefes de área

- Prefieren dos líneas que veinte: "en vez de 20 observaciones, 10 si se resuelven estas". Por eso existe `--resumen`.
- Los escritos de trámite tienen que ser cortos. Por eso los escritos cortos no traen citas: una cita sin verificar es peor que ninguna.
- Un archivo que sale con autor equivocado, comentarios olvidados o un hueco sin completar le resta credibilidad a todo el trabajo. Por eso existe `controlar`.
- Nada sale hacia afuera sin que lo vea una persona. El programa propone; firma quien responde.

## Lo que todavía no está (y se puede sumar)

- Bandeja de entrada y pases del sistema de gestión documental de tu organismo: cada provincia tiene el suyo. Se resuelve con una receta propia o con un conector que escribas vos.
- Avisos automáticos de novedades de causas: hoy se hacen con una planilla cargada a mano. Cada poder judicial tiene su portal; ver [PORTALES_JUDICIALES.md](PORTALES_JUDICIALES.md).
- Liquidaciones, regulación de honorarios y cálculo de intereses: dependen de tablas que cambian y que cada jurisdicción publica distinto.

Si necesitás una de esas, abrí un Issue contando el caso sin datos personales, o proponé la mejora con un Pull Request.
