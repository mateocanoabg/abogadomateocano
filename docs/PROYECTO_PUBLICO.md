# Publicado, y seguir mejorándolo

Se puede publicar hoy y seguir mejorando mañana. Es lo normal en el software libre. Cómo se hace sin romper nada:

## Reglas del juego

1. **La rama `main` es la versión estable.** Lo que está ahí funciona y pasó todas las pruebas.
2. **Las mejoras se hacen en ramas aparte** y entran por Pull Request. Si hay algo en duda, no entra.
3. **Cada versión tiene un número** (0.6.0, 0.7.0...). Cambios chicos suben el último número; funciones nuevas, el del medio; cuando algo deja de funcionar como antes, el primero. Todo queda anotado en `CHANGELOG.md`.
4. **Cada versión importante lleva un Release** en GitHub con el archivo para bajar y lo que cambió.
5. **Quien lo use sin conocimientos técnicos** baja el Release, no el código de la rama. Así nunca recibe a medias lo que estás probando.

## Quién puede cambiar qué

- Cualquiera puede **copiar** el repositorio (fork) y hacer su propia versión. La licencia Apache 2.0 lo permite y exige que mantengan tu nombre y el aviso.
- Cualquiera puede **proponer** una mejora (Pull Request) o contar un problema (Issue).
- **Solo vos aceptás** lo que entra. Nadie modifica tu repositorio sin tu permiso.

## Antes de cada publicación

- Que pasen las pruebas y el análisis de seguridad.
- Revisar que no se haya colado ningún dato de clientes, del organismo ni claves (hay un control automático, pero la última mirada es humana).
- Anotar el cambio en `CHANGELOG.md` y subir el número de versión.

## Lo que conviene activar en GitHub (una sola vez)

- Verificación en dos pasos en la cuenta.
- Protección de la rama `main`: obligar a que los cambios entren por Pull Request.
- Alertas de seguridad y análisis de secretos (en un repositorio público son gratis).
- Reporte privado de vulnerabilidades, para que te avisen sin hacerlo público.
- Discusiones, para que la gente pregunte y se ayude entre sí sin llenar de Issues.

## Mantenerlo vivo

Un proyecto abierto vive de las respuestas: contestar los Issues, agradecer los Pull Requests y publicar una versión cada tanto. Si no podés atenderlo, decilo en el README para que nadie espere lo que no va a llegar.
