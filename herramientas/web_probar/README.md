# Versión para probar en el navegador

Es la página https://abogadomateocano.com/probar/: un chat que cuenta plazos, controla CUIT, CUIL, CBU y DNI, revisa un Word o un texto y tapa datos personales. Corre el mismo código de este repositorio dentro del navegador (Pyodide), sin servidor: lo que se escribe o se adjunta no sale del equipo de quien lo usa.

Archivos:
- ../../abogadomateocano/chat.html: la página (la usa también el panel de PC en /chat). El marcador {{PLAZO}} se reemplaza por un ejemplo ya resuelto.
- glue.py: puente entre la página y el módulo chat.

Para armarla: un zip `py/paquete.zip` con `glue.py`, `chat.py` y los módulos que usa (plazos, validar, utilidades, contratos, anonimizar) de `abogadomateocano/`, `recetas/contratos.yaml`, `recetas/feriados_*.yaml`, `recetas/lenguaje_claro.yaml` y el paquete `yaml` en Python puro.

Lo que necesita PDF o expedientes completos (armar, auditar, foliar, comparar, limpiar) queda para la versión de PC.
