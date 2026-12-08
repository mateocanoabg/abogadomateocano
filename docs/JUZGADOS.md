# Funciones para juzgados, funcionarios judiciales y secretarios

Qué hace quien lleva un despacho (juez, funcionario judicial, secretario, prosecretario, mesa de entradas) y cuánto de eso resuelve este programa. Todo corre en tu PC, sin IA y sin internet, y no juzga a nadie: no compara juzgados ni señala personas. Las cifras salen solo de las planillas que cargás vos.

## Lo que hay

| La tarea | Cómo se pide | Qué entrega |
|---|---|---|
| Proveído, cédula u oficio de una página | `abogadomateocano despacho traslado --dato parte="la actora" --dato plazo=5` | Un Word con huecos [COMPLETAR] donde falta un dato. Sin tipo, muestra la lista: se tiene presente, traslado, intimación, vista, audiencia, prueba, pasan los autos a resolver, cédula y oficio |
| Controlar una providencia antes de firmarla | `abogadomateocano proveido providencia.docx` | "PUEDE FIRMARSE" o "NO FIRMAR TODAVÍA", con lo grave primero: sin fecha, plazo que no coincide en letras y números, traslado sin plazo, intimación sin apercibimiento, falta decir cómo se notifica, audiencia en día inhábil, fecha anterior al proveído, normas citadas a verificar |
| Ver qué causas están paradas | `abogadomateocano paradas causas.xlsx` | Tramos de 30, 60, 90 y 180 días sin movimiento, con qué mirar en cada tramo y una fecha hábil para volver a mirarlas. `--csv agenda.csv` la guarda como planilla |
| Saber cuánto tarda cada tipo de trámite | `abogadomateocano tiempos causas.xlsx --desde ingreso --hasta sentencia --por tipo` | Mediana, cuartiles y cantidad de casos por tipo. Los grupos con menos de 5 casos no muestran cifras. `--csv` guarda una tabla anónima |
| Parte del día, caducidad, control de salida | `parte`, `caducidad`, `controlar` | Ver [SECRETARIO_JURIDICO.md](SECRETARIO_JURIDICO.md) |

Con una IA de escritorio conectada por MCP (`abogadomateocano conectar`), se pide en una conversación: "controlá esta providencia", "qué causas llevan más de 90 días quietas en esta planilla".

## Reglas de diseño

- Los modelos no traen citas de normas. Cada código procesal es distinto y una cita sin verificar es peor que ninguna: lo que no se sabe queda como hueco.
- El control de providencias no reemplaza la lectura de quien firma. Avisa de lo mecánico (fechas, plazos, huecos, notificación) y marca como A VERIFICAR cualquier norma que encuentre.
- Las estadísticas leen solo las columnas que indicás. Si agrupás por una columna con más de 30 valores distintos (por ejemplo, nombres), el programa se niega: casi seguro no es un tipo de trámite.
- Nada se envía ni se publica solo. Una tabla de tiempos que se publique debe revisarse antes con los datos crudos a la vista, con la cantidad de casos y la fecha de corte.

## Planillas

- Paradas: `causa`, `juzgado` (opcional), `tipo` (opcional), `ultimo_movimiento` en DD/MM/AAAA.
- Tiempos: dos columnas de fechas (los nombres los elegís con `--desde` y `--hasta`) y, si querés agrupar, una columna de tipo de proceso o materia. Las filas con fecha ilegible o con la segunda fecha anterior a la primera se dejan afuera y se cuentan.

## Lo que falta

- Estadística propia del juzgado con gráficos.
- Modelos de resoluciones de fondo (sentencias, autos interlocutorios): requieren un criterio que el programa no tiene.
- Conexión con los sistemas de gestión de cada poder judicial: el programa no entra a ninguno.
