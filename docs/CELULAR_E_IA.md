# Usarlo desde el celular o pedírselo a una IA

## Desde el celular (Telegram)

Cada persona usa su propio bot, o el dueño lo comparte con su equipo con roles y botones (ver [BOT_EQUIPO.md](BOT_EQUIPO.md)). Nadie que no esté cargado puede darle órdenes.

1. En Telegram, hablale a @BotFather, escribí `/newbot` y copiá el token.
2. Hablale a @userinfobot y copiá tu número de chat.
3. En el `.env`: `AMC_TELEGRAM_TOKEN=...` y `AMC_TELEGRAM_CHAT=...`
4. En la PC: `python -m abogadomateocano bot` (o el botón del panel, si lo dejás corriendo).

Desde el teléfono:

| Escribís | Hace |
|---|---|
| `/plazo 04/12/2026 10` | Vencimiento de 10 días hábiles |
| `/recetas` | Qué documentos se pueden armar |
| `/planilla adenda` | Te manda la planilla vacía de la adenda |
| (enviás la planilla completa) | Te devuelve un Word por fila |
| (enviás un Word o PDF) | Lo revisa: CUIT, montos, fechas, huecos |
| `/tipo locacion_servicios` y después el archivo | Lo revisa como contrato |
| `/claro <texto>` | Sugerencias de lenguaje claro |
| `/tapar <texto>` | Tapa datos personales |
| `/bandeja` | Resumen de la bitácora |
| `/pase` | Textos de pase |

Cuidados que ya trae:

- Solo responde a tu número de chat. Los demás mensajes se ignoran sin contestar.
- No abre puertos en la PC: es la PC la que consulta a Telegram.
- No ejecuta comandos ni entra a ningún sistema. Solo hace lo de la tabla.
- Los archivos que mandás quedan en `TuUsuario/abogadomateocano/celular`.
- Si perdés el teléfono, revocá el token en @BotFather (`/revoke`).

## Pedírselo a una IA de escritorio (MCP)

MCP es el estándar abierto con el que una IA (Claude, ChatGPT de escritorio y otras) usa programas de tu PC. Con esto le decís a tu IA, por ejemplo, "armame la adenda N° 2 del contrato de sonido, cambia la cláusula de precio" y la IA usa esta herramienta, con sus controles.

Más fácil: `pip install mcp` y después `python -m abogadomateocano conectar` (muestra la configuración lista) o `python -m abogadomateocano conectar --escribir claude` (la suma al archivo de Claude de escritorio, con copia de lo anterior; también sirve `cursor`). Claude Code: `claude mcp add abogadomateocano -- python -m abogadomateocano mcp`.

ChatGPT, Grok y las apps del celular piden un servidor MCP en internet (con https). No se ofrece a propósito: el programa trabaja con archivos de tu PC y no se expone. Con esas IA usá el chat del panel o el bot de Telegram.

A mano:

1. `pip install mcp`
2. En la configuración de tu IA de escritorio, sumá un servidor MCP con este comando:

```json
{
  "mcpServers": {
    "abogadomateocano": {
      "command": "python",
      "args": ["-m", "abogadomateocano", "mcp"],
      "cwd": "C:\\ruta\\donde\\descomprimiste\\abogadomateocano"
    }
  }
}
```

3. Reiniciá la IA. Vas a ver herramientas como `armar_documento`, `armar_desde_planilla`, `revisar_documento`, `calcular_plazo`, `preguntar_al_expediente`, `indice_del_expediente`, `lenguaje_claro` y `tapar_datos_personales`.

Cuidados que ya trae:

- Solo lee y escribe dentro de `TuUsuario/abogadomateocano` (o las carpetas que agregues en `AMC_MCP_CARPETAS`, separadas por `;`).
- No ejecuta comandos, no entra a sistemas y no envía nada a internet. Lo que la IA mande a su propio servidor depende de la IA que elijas: para expedientes con datos, usá una IA local.
- Todo documento lo revisa y firma una persona.


## Si usás el bot en un grupo

El bot recibe órdenes solo por chat privado, del dueño y de su equipo. En un grupo no contesta órdenes de nadie, porque todo lo que respondiera quedaría a la vista de todos. Si `AMC_TELEGRAM_CHAT` es un grupo, ese grupo solo recibe los avisos de la bandeja; agregá en .env `AMC_TELEGRAM_USUARIO=` con tu id personal y hablale al bot por privado.
