# Seguridad y datos personales

## Cómo está hecho

- No se conecta a ningún sistema del organismo ni guarda claves. Trabaja con archivos que ya están en tu PC.
- El panel solo atiende a la propia PC (127.0.0.1), con una clave nueva en cada arranque y control de origen: otra página web no puede usarlo.
- El bot del celular solo responde a tu número de chat, no abre puertos y no ejecuta comandos.
- La conexión con una IA de escritorio (MCP) solo lee y escribe en las carpetas permitidas.
- Antes de enviar a una IA de afuera se tapan los datos personales. Para expedientes sensibles, usá una IA local.
- La bitácora queda en un archivo local de tu usuario.
- Las claves van solo en el archivo `.env`, que nunca se sube a GitHub. La del correo, mejor como variable de entorno AMC_CLAVE_CORREO.
- Cada cambio pasa por controles automáticos: pruebas, búsqueda de datos personales, análisis de seguridad del código (bandit) y de dependencias con fallas conocidas (pip-audit).

## Recomendaciones para quien lo usa

- Bajalo solo de este repositorio oficial o de abogadomateocano.com.
- Si perdés el teléfono, revocá el token del bot en @BotFather.
- No pegues en el `.env` claves de cuentas personales: creá claves solo para esto.

## Reportar un problema

Si encontrás un problema de seguridad o un dato personal publicado por error, escribí a abogadomateocano@gmail.com en lugar de abrir un Issue público. Se responde y se corrige antes de hacerlo público.
