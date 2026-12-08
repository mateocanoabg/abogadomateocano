# Versión para probar en el navegador

Es la página https://abogadomateocano.com/probar/: un chat que cuenta plazos, controla CUIT, CUIL, CBU y DNI, revisa un Word o un texto y tapa datos personales. Corre el mismo código de este repositorio dentro del navegador (Pyodide), sin servidor: lo que se escribe o se adjunta no sale del equipo de quien lo usa.

Archivos:
- plantilla_chat.html: la página. El marcador {{PLAZO}} se reemplaza por un ejemplo ya resuelto.
- glue.py: puente entre la página y los módulos plazos, validar, utilidades, contratos y anonimizar.

Para armarla: un zip `py/paquete.zip` con `glue.py`, esos módulos de `abogadomateocano/`, `recetas/contratos.yaml`, `recetas/feriados_*.yaml`, `recetas/lenguaje_claro.yaml` y el paquete `yaml` en Python puro.

Lo que necesita PDF o expedientes completos (armar, auditar, foliar, comparar, limpiar) queda para la versión de PC.
