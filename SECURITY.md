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

## Qué riesgos quedan (sin maquillar)

Nadie puede prometer cero riesgo. Estos son los que conocemos y cómo se reducen:

| Riesgo | Qué puede pasar | Qué se hizo y qué te toca |
|---|---|---|
| Tu cuenta de GitHub | Si alguien entra, puede cambiar el código que otros bajan | Verificación en dos pasos activa, llave de acceso o app y no SMS; no guardar claves en el código; proteger la rama principal para que todo cambio pase por un Pull Request |
| El bot de Telegram | Telegram no cifra de punta a punta los chats de bots | No mandes datos sensibles por el bot. El bot solo responde a los números autorizados y el equipo solo se cambia en el archivo `.env` de tu PC |
| La clave del bot o de una IA | Quien la tenga usa tu bot o tu cuenta | Van solo en `.env`, que no se sube. Si se filtra, se revoca en @BotFather o en el proveedor y se genera otra |
| Dependencias de terceros | Una librería puede traer una falla | Dependabot avisa, `pip-audit` y `bandit` corren en cada cambio, y se usan pocas librerías |
| Archivos maliciosos | Un PDF o Word armado para dañar | Se trabaja con copias, no se ejecutan macros ni programas de los archivos, y no se abren los de origen desconocido |
| La PC | Si la PC tiene un virus, no hay programa que alcance | Windows al día, antivirus, disco cifrado y copia de seguridad |
| Datos personales en una IA de afuera | Salen de tu control | Se tapan antes de enviar; los expedientes sensibles, solo con IA local |

Qué NO pasa por publicar el código: el código abierto no incluye ni tus claves, ni tus clientes, ni los datos de tu PC. Un repositorio público se puede copiar (fork), pero nadie puede cambiar el tuyo sin tu permiso.
