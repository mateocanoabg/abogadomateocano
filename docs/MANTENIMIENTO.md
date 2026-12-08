# Mantenimiento: mejorar el programa y pedir ayuda

Este programa es libre. Podés cambiarlo, mejorarlo con tu propia IA y, si querés, compartir la mejora.

## Si algo no funciona

1. Abrí una consola en la carpeta del programa y escribí:

   `python -m abogadomateocano diagnostico`

   Eso hace pruebas chicas con datos inventados y guarda un informe corto en `diagnostico.txt`. No lee tus documentos, no incluye datos personales ni rutas de tu PC, y no envía nada.
2. Pegá el informe en un pedido de ayuda en GitHub (pestaña Issues, "Algo no funciona") o enviámelo a abogadomateocano@gmail.com.
3. Si usás una IA de escritorio conectada al programa, pedile: "corré el diagnóstico".
4. Revisamos el informe, se arregla el código y se publica una versión nueva. Para actualizar, bajá la versión nueva y copiá tu carpeta `mis_recetas`.

Nadie puede entrar a tu computadora desde el programa. No tiene acceso remoto. Si hiciera falta ver tu pantalla, se coordina aparte, con tu permiso y en el momento.

## Opinar o proponer una mejora

`python -m abogadomateocano opinion --tipo idea "lo que se te ocurra"`

Arma el pedido completo (tu texto, qué funciones usás más y el diagnóstico) y te muestra un enlace de GitHub. Lo revisás y lo enviás vos. Si no tenés GitHub, te deja el texto listo para el correo. El programa no envía nada por su cuenta: solo cuenta en tu PC qué funciones usás, sin contenido. Para apagar ese contador: variable AMC_SIN_CONTADOR=1.

## Revisar que tu IA no tenga claves a la vista

`python -m abogadomateocano revisar-ia CARPETA`

Busca claves escritas en archivos, permisos demasiado amplios para la IA y servidores MCP riesgosos. Muestra las claves tapadas y no cambia nada.

## Si querés mejorarlo con tu IA

Podés pedirle a tu IA (Claude, ChatGPT, Gemini u otra) que cambie el código o que arme una receta nueva. Para que no se rompa nada:

- Trabajá sobre una copia de la carpeta.
- Pedile que después de cada cambio corra las pruebas: `python -m unittest discover tests`.
- Pedile que no agregue conexiones a internet, ni envíos de datos, ni accesos fuera de la carpeta de trabajo.
- Las recetas y plantillas propias van en `mis_recetas` y `plantillas`; casi nunca hace falta tocar el código.

## Si querés devolver la mejora

- **Con GitHub:** hacé un "Pull Request". Antes de aceptarlo se corren las pruebas y el control de seguridad. Nada se publica sin revisión.
- **Sin GitHub:** contá la mejora en "Discussions" o enviála por correo con una frase de qué hace.
- **Una receta nueva** (por ejemplo, un tipo de nota de tu oficina): copiá el archivo `.yaml` y su plantilla a `recetas_comunidad`. No incluyas datos reales de nadie.

## Qué se revisa antes de aceptar una mejora

- Que pasen todas las pruebas.
- Que el análisis de seguridad (bandit) y el de librerías (pip-audit) den limpio.
- Que no haya claves, datos personales ni nombres reales.
- Que el texto sea neutral y no critique a ninguna institución.
- Que no abra puertos, no envíe datos afuera ni lea fuera de la carpeta de trabajo.

## Qué no va a haber

No hay acceso remoto escondido, ni actualizaciones automáticas silenciosas, ni envío de informes sin que vos lo pegues o lo envíes. Eso protege a cada oficina.

Dr. Mateo Cano, abogadomateocano.com
