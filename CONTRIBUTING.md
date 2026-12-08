# Cómo sumarse a abogadomateocano

Gracias por querer mejorar el Estado. Todo aporte suma: una idea, un error encontrado, una receta, una plantilla o código.

## Sin saber programar

- **Ideas y errores:** pestaña "Issues", botón "New issue", y elegí el formulario que corresponda.
- **Recetas o plantillas:** adjuntalas en un Issue de tipo "Nueva receta". Nosotros la sumamos.

## Con GitHub

1. Hacé un "Fork" del repositorio.
2. Creá una rama con un nombre claro: `receta-mendoza-subsidios`, `arreglo-cuit`.
3. Hacé tus cambios.
4. Corré las pruebas: `python -m unittest discover -s tests` y `python herramientas/chequear_datos.py`.
5. Abrí un "Pull Request" contando qué cambia y por qué.

## Reglas

1. **Ningún dato real.** Nada de nombres de personas, CUIT, DNI, números de expediente, montos o direcciones reales. Usá datos inventados y marcalos como ficticios. El control automático rechaza el aporte si encuentra un CUIT válido que no esté en la lista de ejemplos.
2. **Nada protegido.** No subas documentos internos de un organismo que no puedan publicarse. Subí plantillas escritas por vos o modelos que ya sean públicos.
3. **Recetas de la comunidad** van en `recetas_comunidad/<provincia-o-municipio>/` con un README corto: qué arma, qué norma usa y quién la aportó.
4. **Texto claro.** Frases cortas, castellano llano.
5. **Autoría.** Tus aportes se publican con la misma licencia (Apache 2.0). Tu nombre queda en el historial y, si querés, en [AUTORES.md](AUTORES.md). El aviso de autoría original del archivo NOTICE se conserva siempre.

## Versiones

Cada mejora aceptada se anota en [CHANGELOG.md](CHANGELOG.md). Cuando se juntan varias, se publica una versión nueva en "Releases" para que todos actualicen bajando el ZIP nuevo.

## Decisiones

El proyecto lo mantiene su autor, el Dr. Mateo Cano, que revisa y decide qué se incorpora. Se prioriza lo que sirve a más organismos y lo que evita errores.
