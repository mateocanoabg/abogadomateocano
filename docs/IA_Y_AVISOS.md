# IA y avisos (opcionales)

Burocracia Cero funciona sin IA. Si querés que además lea el expediente, resuma y busque lo que falta, elegí la IA que prefieras. Todo se configura en un archivo `.env` (copiá `.env.ejemplo`).

## Opciones

| Opción | Costo | Privacidad |
|---|---|---|
| `local` (Ollama o LM Studio) | Gratis | Nada sale de tu PC. La mejor para expedientes. |
| `openrouter` | Hay modelos gratis | Sale a internet, con datos tapados |
| `openai`, `anthropic`, `gemini` | Pago por uso | Sale a internet, con datos tapados |
| `openai` con `BC_IA_URL` propia | Según el servidor | Servidor del organismo o de tu red |

Con cualquier IA de afuera, antes de enviar se tapan CUIT, DNI, CBU, correos y números de expediente, y se vuelven a poner en la respuesta. Los nombres de personas no se tapan: para expedientes con datos sensibles usá la opción local.

## IA local gratis en 3 pasos (Windows)

1. Bajá Ollama desde ollama.com e instalalo.
2. En una consola: `ollama pull llama3.2`
3. En el `.env`: `BC_IA_PROVEEDOR=local`

Probala con `python -m burocracia_cero ia`.

## Qué hace la IA en el programa

- Pestaña "IA" del panel: resume el expediente y marca faltantes e inconsistencias.
- En las recetas: un campo con `ia: "qué buscar"` se le pregunta a la IA solo si la búsqueda normal no lo encontró. Queda marcado "IA (verificar)" en el informe de control.

```yaml
campos:
  objeto:
    buscar_regex: "(?i)objeto\\s*:\\s*(.+)"
    ia: "qué se contrata, en una frase"
```

## Avisos por Telegram

1. En Telegram, hablale a @BotFather, creá un bot y copiá el token.
2. Hablale a @userinfobot para saber tu número de chat.
3. En el `.env`: `BC_TELEGRAM_TOKEN=...` y `BC_TELEGRAM_CHAT=...`
4. `python -m burocracia_cero bandeja --avisar` te envía los expedientes demorados.

El programa solo envía mensajes a tu chat; no recibe órdenes.

## Sumar otro proveedor

Todo está en `burocracia_cero/ia.py`. Cualquier servicio compatible con la API de OpenAI funciona solo con `BC_IA_URL`. Para otro formato, sumá un caso en la función `preguntar` y mandalo como Pull Request.
