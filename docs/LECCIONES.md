# Lecciones de expedientes reales

Resumen de los errores que más se repiten en contratos y expedientes de organismos públicos, sacados de la experiencia profesional del autor. Sin datos de nadie: solo lo que sirve para no repetirlos. Muchos de estos controles ya los hace el programa (marcados con ✔).

## Datos y forma
- ✔ Campos en blanco: fecha, monto, horario, domicilio, espacio, CUIT.
- ✔ Monto sin letras, o con letras distintas de la cifra.
- ✔ CUIT, CBU o DNI mal escritos.
- ✔ Año o edición del evento distintos dentro del mismo documento.
- ✔ Día de la semana que no corresponde a la fecha; horario después de medianoche sin aclarar el día.
- Fecha del servicio ya vencida al firmar, o pago que vence antes de la prestación.
- ✔ La misma parte nombrada de varias maneras (concesionario, adjudicado, adjudicatario).
- ✔ Nombres de organismos desactualizados (por ejemplo AFIP en lugar de ARCA).
- Cuenta de cobro cuyo titular o CUIT no es el de la contraparte.

## Entre documentos del mismo expediente (✔ todas en `auditar`)
- Un CUIT con un dígito cambiado en el acta que se arrastra al proyecto, al dictamen y a la resolución.
- El mismo monto con tres ceros de más o de menos en otro documento.
- Montos totales distintos entre presupuesto, proyecto y resolución.
- Actos de este año fechados con el año anterior (plantilla vieja).
- La ley impositiva o la norma anual del año anterior.
- El mismo artículo citado con dos incisos distintos para el mismo encuadre.
- Texto de llamado copiado en un proyecto de adjudicación.
- Persona jurídica sin estatuto, contrato social ni poder de quien firma.
- Constancia fiscal de mucho antes que el acto.
- Modificación presupuestaria mencionada sin el documento que la aprueba.

## Coherencia interna
- ✔ Figuras jurídicas mezcladas (locación, comodato, concesión, tenencia precaria) en un mismo texto.
- ✔ Cláusulas duplicadas con redacciones distintas.
- ✔ Remisiones a cláusulas que no existen.
- ✔ Anexos que "forman parte" del contrato pero no están adjuntos.
- Varias versiones del mismo contrato en el expediente, sin decir cuál vale.
- Normas transcriptas largas y con errores, en lugar de citarlas.

## Cláusulas de riesgo para el Estado (✔ todas en el control de contratos)
- Jurisdicción fuera del territorio, arbitraje o renuncia al fuero propio.
- Fuerza mayor que protege solo a la contraparte.
- Mora automática, penalidades o rescisión a favor de una sola parte.
- Título ejecutivo contra el Estado.
- Confidencialidad sobre el monto o las partes.
- Obligaciones en moneda extranjera sin fundamento.
- Anticipos sin garantía; renovación automática sin acto que la habilite.
- Cláusula penal sin tope o con índices raros; facultades "arbitrarias" o "discrecionales".
- Pago en especie sin autorización previa.
- Seguros con no repetición contra el organismo en lugar de a favor del Estado, o pólizas entregadas después de ocupar.
- Exclusividades sin plazo o extendidas a ediciones futuras; patrocinante que decide la programación.
- Requisitos técnicos (riders) sin adjuntar o sin tope de costo.
- Datos personales sin cláusula de encargado de tratamiento.

## Expediente y procedimiento
- Norma de excepción citada pero no agregada (o el archivo agregado es otra norma).
- Dos encuadres distintos del procedimiento en el mismo llamado.
- Valor de la unidad de contratación sin la norma que lo fija, o desactualizado.
- Constancias fiscales o registrales vencidas.
- Pliego firmado por quien no acredita poder.
- Falta informe técnico, fundamento de exclusividad o partida; urgencia invocada sin prueba.
- PDF escaneados sin texto (el programa los lee con OCR).
- Errores de la plantilla copiados en todos los dictámenes (años, leyes del año anterior).
- Impuesto de sellos mal distribuido: el contrato debe fijar la parte de cada uno.

## Citas normativas
- Artículos que no corresponden al tema citado (frecuente cuando la cita sale de memoria o de una IA).
- ✔ Ley nacional citada en un organismo provincial o municipal (acceso a la información, ética pública, contrataciones, procedimiento).
- Normas derogadas.
- Regla de oro: cada cita se coteja con el texto oficial y se anota la fecha de consulta. La lista negra de citas está en `recetas/citas.yaml`.

## Normas nacionales que suelen aparecer (A VERIFICAR siempre con el texto oficial)
Código Civil y Comercial (contratos, cláusula penal, caso fortuito, locación, comodato); Ley 17.418 de seguros; Ley 26.944 de responsabilidad del Estado; Ley 25.326 de datos personales; Ley 11.723 de propiedad intelectual; Ley 24.240 de defensa del consumidor; Ley 20.744 de contrato de trabajo y Ley 26.390 de trabajo infantil; Ley 27.539 de cupo en eventos de música en vivo; Ley 25.506 de firma digital.

Cada provincia o municipio debe sumar sus normas locales: administración financiera y contrataciones, procedimiento administrativo, acceso a la información, código fiscal y ley impositiva del año, ética pública.
