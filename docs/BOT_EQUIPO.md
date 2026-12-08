# El bot de Telegram, solo o en equipo

Hay tres formas de usarlo. Elegí según cuánta gente lo va a usar y cuánta privacidad necesitás.

| Forma | Para quién | Ventaja | Cuidado |
|---|---|---|---|
| **A. Cada uno su bot** | Cada persona con su PC | Máxima privacidad: nadie ve lo de otro | Cada uno instala el programa |
| **B. Un bot compartido** | Oficina chica, colegas que no quieren instalar nada | Los colegas solo usan Telegram; el dueño controla quién entra y qué puede hacer | Todo pasa por la PC del dueño |
| C. Un grupo de Telegram con el bot | Solo para avisos | Todo el grupo ve los avisos de la bandeja | En un grupo el bot no contesta órdenes de nadie. Las órdenes, siempre por privado (AMC_TELEGRAM_USUARIO con tu id) |

## A. Cada uno su bot

1. En Telegram, hablale a @BotFather, escribí `/newbot` y copiá el token.
2. Hablale a @userinfobot y copiá tu número.
3. En el `.env`: `AMC_TELEGRAM_TOKEN=...` y `AMC_TELEGRAM_CHAT=...`
4. En la PC: `python -m abogadomateocano bot`

## B. Un bot compartido por la oficina

El dueño del bot hace lo del punto A y además suma a su equipo en el `.env`:

```
AMC_TELEGRAM_NOMBRE=Mateo
AMC_TELEGRAM_EQUIPO=111111111:Ana:colega,222222222:Juan:lector
```

- Cada integrante le pasa al dueño su número (con @userinfobot) y le escribe al bot **en privado**.
- **colega**: plazos, revisar archivos, tapar datos, lenguaje claro, pases, planillas y bandeja.
- **lector**: solo consultas (plazos, antigüedad, CUIT, lenguaje claro, pases, astreintes, qué código rige).
- Solo el dueño ve `/equipo` (quiénes están) y `/uso` (qué usó cada uno).
- El equipo se cambia **solo en el .env de la PC** y reiniciando el bot. Desde Telegram nadie puede sumarse ni cambiar su rol. La baja es inmediata: borrás la línea y reiniciás.

### Pensado para quien no se lleva con la tecnología

- `/menu` muestra 8 botones grandes: calcular un plazo, revisar un archivo, texto de pase, controlar CUIT o CBU, lenguaje claro, tapar datos, antigüedad y "Necesito ayuda".
- Al tocar un botón, el bot pregunta solo lo que falta ("Escribí la fecha y los días").
- Cualquier mensaje que no entiende devuelve el menú, nunca un error técnico.
- **Una palabra al enviar un archivo** (en el texto que acompaña al archivo): `tapar`, `claro`, `norma`, `auditar` o `contrato locacion_servicios`. Sin palabra, lo revisa.
- "Necesito ayuda" le avisa al dueño en el momento.
- Si algo falla, el colega lee "No pude con eso. Ya le avisé a ..." y el dueño recibe el detalle.

### Transparencia

- Por defecto el dueño recibe una línea por cada función que usa un integrante ("[Ana] usó: /plazo"), **sin el contenido**. Se apaga con `AMC_TELEGRAM_ESPEJO=no`.
- Al entrar (`/start`), cada integrante lee que el dueño ve ese resumen.
- El registro de uso queda en `TuUsuario/abogadomateocano/uso_bot.csv`: fecha, quién, rol, función y si se permitió. Nunca el texto ni los archivos.

## Cuidados para todos

- Los chats con bots de Telegram **no tienen cifrado de punta a punta**. Para expedientes con datos personales o secreto profesional, usá la app en la PC, o tapá los datos antes de enviar.
- El bot no abre puertos ni ejecuta comandos: solo hace las funciones de la lista.
- Si perdés el teléfono o se filtra el token, revocalo en @BotFather con `/revoke`.
