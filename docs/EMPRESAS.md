# Funciones para empresas: pymes, medianas y grandes

Todo corre en la PC, sin IA, sin internet y sin conectarse con sistemas ajenos. Todas siguen el mismo camino: fecha de inicio más plazo, fecha límite, días que faltan, semáforo y qué hacer. Usan el mismo calendario con feriados que los plazos.

El programa no trae tasas, índices, topes ni plazos legales: los carga el usuario, según su contrato, su estatuto o la sentencia. Lo laboral (liquidaciones, vacaciones, indemnizaciones) queda afuera hasta cotejar la reforma laboral con el texto oficial.

| Tarea | Comando | Planilla (columnas) | Qué entrega |
|---|---|---|---|
| Todo lo que vence | `vencimientos contratos.xlsx` (o varias planillas) | contraparte, tipo, fin (o inicio y meses), preaviso, renovacion, responsable, unidad, monto, moneda | Vencido, Aviso vencido, Crítico, Alerta, Vigente; fecha límite para avisar la no renovación (corrida a día hábil); montos en juego y resumen por unidad. `--csv` guarda la planilla |
| Obligaciones que se repiten | `recurrentes obligaciones.csv --desde 01/01/2027 --hasta 31/03/2027` | nombre, frecuencia (mensual, anual, semanal, cada N dias), dia, mes, corrimiento, responsable | Agenda corrida al día hábil anterior o siguiente, con el motivo |
| Alquiler con ajuste | `alquiler --inicio 01/01/2026 --fin 31/12/2028 --monto 500000 --cada 3 --base 100 --actual 130` | | Fechas de ajuste, monto ajustado con tu índice y alerta si termina en menos de 90 días |
| Quién puede firmar | `poder poderes.xlsx "Juan Pérez" --acto "contrato de compra" --monto 2000000` | apoderado, tipo, facultades, otorgamiento, vencimiento, estado, limite_monto, instrumento | Vigente y habilitado, Vencido, Revocado, Excede el límite o Acto no contemplado |
| Intereses | `intereses --capital 100000 --desde 01/01/2026 --hasta 01/07/2026 --tasas tasas.csv` | desde, tasa (anual %) | Detalle por tramo y total, interés simple |
| Juicios de la empresa | `juicios juicios.xlsx` | expediente, fuero, monto, moneda, estado, ultimo_movimiento, proxima_actuacion, responsable | Activos por estado, monto reclamado, causas quietas y próximas actuaciones. No estima resultados |
| Contrato antes de firmar | `checklist --si renovacion_automatica --no garantia_personal --monto 2000000` (`--lista` muestra las preguntas) | política propia en YAML (opcional) | Aprobado por regla, Requiere revisión de legales o Bloqueado por política, y nivel de firma |
| Calendario societario | `societario --cierre 31/12 --meses 4 --designacion 10/05/2024 --ejercicios 3` | | Fecha límite de asamblea y de renovación de autoridades con el plazo que fija tu estatuto (A VERIFICAR) |
| Actas y libros | `actas actas.xlsx` | acta, fecha, firmada, transcripta, libro, hojas_restantes | Actas sin firmar o sin transcribir y libros por agotarse |
| Cobranzas | `cobranzas cuentas.xlsx` | cliente, vencimiento (o fecha y dias_pago), monto, pagado | Saldos a vencer, 1 a 30, 31 a 60, 61 a 90 y más de 90 días; orden de cobro y paso siguiente |
| Intimaciones | `reclamos reclamos.xlsx` | contraparte, motivo, sentido (enviado o recibido), enviado o recibido, plazo_dias, habiles, respuesta | Vencimiento y qué sigue: esperar, reiterar, escalar o responder |
| Legajos de proveedores | `legajos legajos.xlsx` | contraparte, categoria, documento, vencimiento, presentado | Habilitado, Por vencer o Bloqueado, con lo que falta pedir |
| Aprobaciones | `aprobacion matriz.xlsx --area compras --tipo servicio --monto 500000` | area, tipo, monto_min, monto_max, aprueba, requisitos | Quién aprueba y qué más hace falta (gana la regla más específica) |
| Stock | `stock stock.xlsx` | codigo, descripcion, existencia, minimo, consumo_diario, demora_dias, lote | Artículos por pedir y cuánto |

Para empresas grandes: `vencimientos` acepta varias planillas (una por sucursal o sociedad) y arma el tablero consolidado por unidad.

Con una IA de escritorio conectada (`abogadomateocano conectar`): "qué contratos tengo que avisar este mes", "¿Juan Pérez puede firmar esto?".

Son controles por reglas: no reemplazan la lectura del contrato ni el consejo profesional.
