# Fuentes públicas, bibliotecas y programas libres

Este archivo se arma solo desde `recetas/fuentes_publicas.yaml` con `python -m abogadomateocano fuentes --markdown`. Para sumar o corregir una fuente, cambiá el .yaml.

Solo fuentes oficiales, de acceso abierto o de dominio público. Nada de sitios de piratería. **Automatizar:** *si* = API o datos abiertos; *cuidado* = de a una consulta, con pausa y leyendo sus condiciones; *no* = captcha, prohíbe robots, pide cuenta o trae datos personales. **A VERIFICAR** = falta confirmar la dirección o el contenido.

Desde la PC: `python -m abogadomateocano fuentes caducidad` busca en el catálogo; `fuentes --libros "derecho administrativo"` busca libros que se puedan leer gratis; `fuentes --oai oai_sedici_unlp --palabras usucapion` busca tesis y artículos.

Fuentes en el catálogo: 207  
  Doctrina, tesis y revistas: 70  
  Jurisprudencia: 26  
  Boletines oficiales: 25  
  Programas libres y gratis: 18  
  Bibliotecas y libros gratis: 14  
  Normativa: 13  
  Datos abiertos y API: 13  
  Registros públicos (consulta puntual): 12  
  Exterior: 8  
  Dominio público: 4  
  Compras públicas: 2  
  Trámites (con cuenta propia): 2  
Estado: verificado 91, probado 83, a_verificar 33

## Normativa

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Normas de la Provincia de Buenos Aires](https://normas.gba.gob.ar/) | Buenos Aires | Texto de leyes y decretos bonaerenses con su estado | no declara | cuidado | verificado 2026-12-08 |
| [Normativa de la Ciudad de Buenos Aires](https://boletinoficial.buenosaires.gob.ar/normativaba) | CABA | Leyes, decretos y resoluciones de la Ciudad con texto original | no declara | cuidado | verificado 2026-12-08 |
| [Digesto Legislativo de Catamarca](https://digesto.catamarca.gob.ar/) | Catamarca | Leyes, decretos y resoluciones con estado de vigencia y PDF por norma | no declara | cuidado | probado 2026-11-17 |
| [Senado de Catamarca](https://sitiosenado.catamarca.gob.ar/) | Catamarca | Proyectos de ley en PDF | no declara | cuidado | probado 2026-11-17 |
| [Legislación del Boletín Oficial de Córdoba](https://boletinoficial.cba.gov.ar/legislacion/) | Córdoba | Leyes y textos ordenados publicados | no declara | cuidado | verificado 2026-12-08 |
| [Base SAIJ de normativa provincial (datos abiertos)](https://datos.jus.gob.ar/dataset/base-saij-de-normativa-provincial) | General | Leyes, decretos-ley, códigos y constituciones de las 24 jurisdicciones, con estado de vigencia | CC BY 4.0 | si | verificado 2026-11-15 |
| [Base InfoLEG de normativa nacional (datos abiertos)](https://datos.jus.gob.ar/dataset/base-de-datos-legislativos-infoleg) | Nación | Índice de unas 300.000 normas nacionales, qué modifica cada una y enlace al texto | CC BY 4.0 | si | verificado 2026-11-15 |
| [Buscador de normativa de argentina.gob.ar](https://www.argentina.gob.ar/normativa) | Nación | Texto actualizado de normas nacionales y algunas provinciales | no declara | cuidado | verificado 2026-11-15 |
| [clarius/normas (leyes y decretos nacionales en Markdown)](https://github.com/clarius/normas) | Nación | Leyes y decretos nacionales de SAIJ en Markdown con metadatos, actualizados de lunes a viernes | MIT | si | verificado 2026-11-15 |
| [InfoLEG, textos originales y actualizados](https://servicios.infoleg.gob.ar/infolegInternet/) | Nación | Leer el texto original y el texto actualizado de una norma nacional | no declara | cuidado | probado 2026-11-17 |
| [SAIJ (Sistema Argentino de Información Jurídica)](https://www.saij.gob.ar/) | Nación | Leyes nacionales y provinciales, jurisprudencia, doctrina y dictámenes de la PTN | acceso abierto | cuidado | probado 2026-11-17 |
| [Compendio jurídico y biblioteca digital del Boletín de Salta](https://boletinoficialsalta.gob.ar/) | Salta | Índices de leyes y decretos, compendios y boletines digitalizados desde 1920 | acceso libre y gratuito (Decreto 2187/12, según el sitio) | cuidado | verificado 2026-12-08 |
| [Normativa de Santa Fe](https://www.santafe.gob.ar/normativa/) | Santa Fe | Normas provinciales enlazadas desde el Boletín Oficial | no declara | cuidado | verificado 2026-12-08 |

## Boletines oficiales

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Boletín Oficial de la Provincia de Buenos Aires](https://boletinoficial.gba.gob.ar/) | Buenos Aires | Normas y avisos bonaerenses por sección | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de la Ciudad de Buenos Aires](https://boletinoficial.buenosaires.gob.ar/) | CABA | Edición del día, separata y documentos en archivos separados | descarga gratuita (según la Ciudad) | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de Catamarca](https://portal.catamarca.gob.ar/boletin) | Catamarca | Ediciones del boletín provincial; tiene una API de consulta en api-portal.catamarca.gob.ar | no declara | cuidado | probado 2026-11-22 |
| [Boletín Oficial del Chaco](https://chaco.gov.ar/boletin) | Chaco | Boletines por número y fecha | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial del Chubut](https://boletin.chubut.gov.ar/) | Chubut | Boletines con sumario por número | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de Córdoba](https://boletinoficial.cba.gov.ar/) | Córdoba | Cinco secciones, incluida la de municipios y comunas | edición electrónica oficial y auténtica (según el sitio) | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de Corrientes](https://boletinoficial.corrientes.gob.ar/) | Corrientes | Boletines del mes y anteriores, sucesorios y edictos | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de Entre Ríos](https://www.entrerios.gov.ar/boletin/) | Entre Ríos | Consulta y descarga gratuita, con firma digital desde 2019 | consulta gratuita (según el sitio) | cuidado | verificado 2026-12-08 |
| Boletín Oficial de Formosa (falta dirección) | Formosa | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| [Boletín Oficial de Jujuy](https://boletinoficial.jujuy.gob.ar/) | Jujuy | Boletines en PDF por número y año | no declara | cuidado | verificado 2026-12-08 |
| Boletín Oficial de La Pampa (falta dirección) | La Pampa | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| Boletín Oficial de La Rioja (falta dirección) | La Rioja | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| [Boletín Oficial de Mendoza](https://boe.mendoza.gov.ar/) | Mendoza | Boletines diarios en PDF | no declara | cuidado | verificado 2026-12-08 |
| Boletín Oficial de Misiones (falta dirección) | Misiones | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| [Boletín Oficial de la República Argentina](https://www.boletinoficial.gob.ar/) | Nación | Normas nacionales, sociedades y avisos, por sección y fecha | no declara | cuidado | verificado 2026-11-15 |
| [Boletín Oficial del Neuquén](https://boletinoficial.neuquen.gov.ar/) | Neuquén | Ediciones con detalle y descarga | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de Río Negro](https://boletinoficial.rionegro.gov.ar/) | Río Negro | Boletines firmados digitalmente; los PDF están en rionegro.gov.ar/download/boletin/ | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de Salta](https://boletinoficialsalta.gob.ar/) | Salta | Boletín del día, ediciones anteriores e índices | acceso libre y gratuito (según el sitio) | cuidado | verificado 2026-12-08 |
| [Boletín Oficial de San Juan](https://boletinoficial.sanjuan.gob.ar/) | San Juan | Boletines provinciales | no declara | cuidado | verificado 2026-12-08 |
| [Boletín Oficial y Judicial de San Luis](https://boletinoficial.sanluis.gov.ar/) | San Luis | Boletines por número, solo en formato digital desde 2024 | no declara | cuidado | verificado 2026-12-08 |
| Boletín Oficial de Santa Cruz (falta dirección) | Santa Cruz | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| [Boletín Oficial de Santa Fe](https://www.santafe.gob.ar/boletinoficial/) | Santa Fe | Boletín del día en PDF y en texto por sección | no declara | cuidado | verificado 2026-12-08 |
| Boletín Oficial de Santiago del Estero (falta dirección) | Santiago del Estero | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| Boletín Oficial de Tierra del Fuego (falta dirección) | Tierra del Fuego | Falta la dirección oficial confirmada | no declara | cuidado | A VERIFICAR |
| [Boletín Oficial de Tucumán](https://boletin.tucuman.gov.ar/) | Tucumán | Último boletín en texto y biblioteca de boletines firmados | no declara | cuidado | verificado 2026-12-08 |

## Jurisprudencia

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [JUBA (Suprema Corte de Buenos Aires)](https://juba.scba.gov.ar/Busquedas.aspx) | Buenos Aires | Sumarios por materia y fallos de la Suprema Corte bonaerense | no declara | cuidado | verificado 2026-12-06 |
| [Juristeca (Poder Judicial de la Ciudad)](https://juristeca.jusbaires.gob.ar/buscador-juristeca/buscador-jurisprudencia/) | CABA | Jurisprudencia de la Ciudad con texto completo | acceso libre a la base (según el sitio) | cuidado | verificado 2026-12-06 |
| [Jurisprudencia del Poder Judicial de Catamarca](https://consulta.jurisprudencia.juscatamarca.gob.ar/) | Catamarca | Sentencias y sumarios con búsqueda por carátula, tribunal, materia y fecha | no declara | cuidado | probado 2026-12-06 |
| [Eureka (Poder Judicial del Chubut)](https://apps1cloud.juschubut.gov.ar/eureka) | Chubut | Jurisprudencia del Chubut | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Córdoba](https://www.justiciacordoba.gob.ar/Jurisemia) | Córdoba | Fallos del Poder Judicial de Córdoba | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Corrientes](https://www.juscorrientes.gov.ar/jurisprudencia/) | Corrientes | Fallos del Poder Judicial de Corrientes | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Entre Ríos](https://www.jusentrerios.gov.ar/jurisprudencia/) | Entre Ríos | Fallos del Poder Judicial de Entre Ríos | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Formosa](https://www.jusformosa.gob.ar/decisiones-judiciales/jurisprudencia) | Formosa | Decisiones del Poder Judicial de Formosa | no declara | cuidado | verificado 2026-12-06 |
| [marianbasti/jurisprudencia-Argentina-SAIJ (Hugging Face)](https://huggingface.co/datasets/marianbasti/jurisprudencia-Argentina-SAIJ) | General | Sumarios y fallos del SAIJ en un archivo grande, para filtrar por materia | Apache-2.0 la copia; el contenido sigue los términos del SAIJ | si | probado 2026-12-06 |
| [Jurisprudencia de Jujuy](https://jurisprudencia.justiciajujuy.gov.ar/public/home) | Jujuy | Fallos del Poder Judicial de Jujuy | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de La Pampa](https://consultarjurisprudencia.justicialapampa.gob.ar/) | La Pampa | Fallos del Poder Judicial de La Pampa | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Mendoza (incluye primera instancia)](https://wwwjuri.jus.mendoza.gov.ar/jurisprudencia/consultar/index.php) | Mendoza | Fallos de todas las instancias de Mendoza | no declara | cuidado | verificado 2026-12-06 |
| [Base de jurisprudencia del Poder Judicial de la Nación](https://jurisprudencia.pjn.gov.ar/) | Nación | Fallos de cámaras nacionales y federales | no declara | no | A VERIFICAR |
| [Corte Suprema, Secretaría de Jurisprudencia](https://sj.csjn.gov.ar/) | Nación | Fallos desde 1994, sumarios desde 1863 y tomos de Fallos | no declara | cuidado | verificado 2026-11-15 |
| [Repositorio del Ministerio Público de la Defensa](https://repositorio.mpd.gov.ar/jspui/) | Nación | Fallos, estudios de jurisprudencia, boletines y libros en PDF | no declara | cuidado | verificado 2026-11-15 |
| [Tribunales federales y nacionales (por provincia y cámara)](https://www.csjn.gov.ar/tribunales-federales-nacionales/) | Nación | Llegar a la jurisprudencia de cada cámara federal | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia civil de Neuquén](http://juriscivil.jusneuquen.gov.ar/) | Neuquén | Fallos civiles de Neuquén | no declara | cuidado | verificado 2026-12-06 |
| [Fallos de Río Negro (todos los fueros)](https://jusrionegro.gov.ar/fallos/) | Río Negro | Fallos de todos los fueros de Río Negro | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Salta](https://www.justiciasalta.gov.ar/es/jurisprudencia-inicio) | Salta | Fallos del Poder Judicial de Salta | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de San Juan](https://www.jussanjuan.gov.ar/jurisprudencia/) | San Juan | Fallos del Poder Judicial de San Juan | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de San Luis](https://jurisprudencia.justiciasanluis.gov.ar/listado/registros_jurisprudencia_search.php) | San Luis | Fallos del Poder Judicial de San Luis | no declara | cuidado | verificado 2026-12-06 |
| [Jurisprudencia de Santa Cruz](https://jurisprudencia.jussantacruz.gob.ar/) | Santa Cruz | Fallos del Poder Judicial de Santa Cruz | no declara | cuidado | verificado 2026-12-06 |
| [Base de jurisprudencia de Santa Fe](https://portal.justiciasantafe.gov.ar/bdj/index.php) | Santa Fe | Fallos del Poder Judicial de Santa Fe | no declara | cuidado | verificado 2026-12-06 |
| [Fallos y sumarios de Santiago del Estero](http://fallos-sumarios.jussantiago.gov.ar/ayuda.php) | Santiago del Estero | Fallos y sumarios de Santiago del Estero | sus condiciones prohíben volcar los datos a una base | no | verificado 2026-12-06 |
| [Jurisprudencia de Tierra del Fuego](https://juris.justierradelfuego.gov.ar/) | Tierra del Fuego | Fallos del Poder Judicial de Tierra del Fuego | no declara | cuidado | verificado 2026-12-06 |
| [Blog de jurisprudencia de Tucumán](https://www.justucuman.gov.ar/blogjurisprudencia) | Tucumán | Fallos seleccionados del Poder Judicial de Tucumán | no declara | cuidado | verificado 2026-12-06 |

## Doctrina, tesis y revistas

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Acta Judicial (Letrados de Justicia)](https://revistaactajudicial.letradosdejusticia.es/index.php/raj/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (ES) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Anales de Derecho (Universidad de Murcia)](https://revistas.um.es/analesderecho/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (ES) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Debates Juridicos y Sociales (U. de Concepcion)](https://debatesjuridicosysociales.cl/ojs/index.php/djs/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Derecho Global. Estudios sobre Derecho y Justicia (UdeG)](https://derechoglobal.cucsh.udg.mx/index.php/DG/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (MX) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Derecho y Justicia (UCSH)](https://ediciones.ucsh.cl/index.php/derechoyjusticia/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Desafios Juridicos (UANL)](https://desafiosjuridicos.uanl.mx/index.php/ds/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (MX) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Dialnet OAI Articles](https://dialnet.unirioja.es/oai/OAIHandler) | Exterior | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (ES) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Enfoques Juridicos (Universidad Veracruzana)](https://enfoquesjuridicos.uv.mx/index.php/letrasjuridicas/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (MX) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Estudios Constitucionales (U. de Talca)](https://estudiosconstitucionales.utalca.cl/index.php/home/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Juridica Ibero (Universidad Iberoamericana)](https://juridica.ibero.mx/index.php/juridi/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (MX) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [OIT, publicaciones y Labordoc](https://www.ilo.org/es/publications) | Exterior | Informes y estudios de trabajo; se pueden reutilizar citando a la OIT desde 2023 | reuso citando la fuente | cuidado | verificado 2026-11-15 |
| [Pro Jure Revista de Derecho (PUCV)](https://rdpucv.cl/index.php/rderecho/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Quadripartita Ratio (UdeG)](https://quadripartitaratio.cucsh.udg.mx/index.php/QR/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (MX) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Chilena de Derecho Informatico (U. de Chile)](https://derechoinformatico.uchile.cl/index.php/RCHDI/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Chilena de Derecho y Ciencia Politica (UCT)](https://derechoycienciapolitica.uct.cl/index.php/RDCP/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista de Derecho Publico: Teoria y Metodo](https://www.revistasmarcialpons.es/index.php/revistaderechopublico/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (ES) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista de Derecho UCLAEH](https://ojs.claeh.edu.uy/publicaciones/index.php/rderecho/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (UY) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Derecho Social y Empresa (U. de La Rioja)](https://publicaciones.unirioja.es/ojs/index.php/revistaderechosocialyempresa/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (ES) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Pedagogia Universitaria y Didactica del Derecho (U. de Chile)](https://pedagogiaderecho.uchile.cl/index.php/RPUD/oai) | Exterior | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CL) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revistas del IIJ UNAM](https://revistas.juridicas.unam.mx/) | Exterior | 13 revistas abiertas (derecho privado, social, constitucional, comparado) | reproducción sin fines de lucro citando la fuente | cuidado | verificado 2026-11-15 |
| [SciELO Colombia](http://www.scielo.org.co/oai/scielo-oai.php) | Exterior | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (CO) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [SciELO Mexico](https://www.scielo.org.mx/oai/scielo-oai.php) | Exterior | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (MX) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [SciELO Peru](http://www.scielo.org.pe/oai/scielo-oai.php) | Exterior | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (PE) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Academia Nacional de Derecho de Córdoba](https://www.acaderc.org.ar/encontrar-publicaciones/) | General | Anales, cuadernos y tesis, varios con PDF gratis | no declara | cuidado | verificado 2026-11-15 |
| [Academia. Revista sobre Ensenanza del Derecho (UBA)](http://revistas.derecho.uba.ar/index.php/academia/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Anales de Ciencias Juridicas (Universidad Nacional de La Rioja)](https://revistaelectronica.unlar.edu.ar/index.php/anales/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Anales de la Facultad de Ciencias Juridicas y Sociales (UNLP)](https://revistas.unlp.edu.ar/RevistaAnalesJursoc/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [BDigital UNCuyo](http://bdigital.uncu.edu.ar/OAI) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [CONICET Digital](https://ri.conicet.gov.ar/) | General | Más de 290.000 títulos de investigación, con filtro por disciplina | CC BY 2.5 AR (según el sitio) | cuidado | verificado 2026-11-15 |
| [CONICET Digital](https://ri.conicet.gov.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | cuidado | A VERIFICAR |
| [Dialnet](https://dialnet.unirioja.es/) | General | Índice enorme de artículos; parte con PDF libre | por revista | cuidado | verificado 2026-11-15 |
| [Forum. Revista del Centro de Derecho Constitucional (UCA)](https://erevistas.uca.edu.ar/index.php/FORUM/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [In Iure (Universidad Nacional de La Rioja)](https://revistaelectronica.unlar.edu.ar/index.php/iniure/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [LA Referencia](https://www.lareferencia.info/) | General | Buscador que junta los repositorios de América Latina | por obra | cuidado | verificado 2026-11-15 |
| [Pensamiento Civil](https://pensamientocivil.com.ar/) | General | Doctrina y fallos de civil, familia, consumo, laboral y procesal | no declara | cuidado | verificado 2026-11-15 |
| [Prudentia Iuris (UCA)](https://erevistas.uca.edu.ar/index.php/PRUDENTIA/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Ratio Iuris. Revista de Derecho (UCES)](https://publicacionescientificas.uces.edu.ar/index.php/ratioiurisB/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RDI (Universidad Nacional del Comahue)](https://rdi.uncoma.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RDI UBA (SISBI; Universidad de Buenos Aires)](https://repositoriouba.sisbi.uba.ar/gsdl/cgi-bin/oaiserver.cgi) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RDU (Universidad Nacional de Cordoba)](https://rdu.unc.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Redalyc](https://www.redalyc.org/) | General | Revistas latinoamericanas de acceso abierto | por revista (Creative Commons) | cuidado | A VERIFICAR |
| [Redalyc](http://oai.redalyc.org/redalyc/oai) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (Latam) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RepHip (Universidad Nacional de Rosario)](https://rephip.unr.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Repositorio Institucional UCA](https://repositorio.uca.edu.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Repositorio Institucional UNSAM](https://ri.unsam.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Repositorio S21 (Universidad Siglo 21)](https://repositorio.21.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Repositorio UAI (Universidad Abierta Interamericana)](http://repositorio.uai.edu.ar:8080/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | cuidado | A VERIFICAR |
| [Repositorio UCES](http://dspace.uces.edu.ar:8180/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | cuidado | A VERIFICAR |
| [Repositorio UdeSA (Universidad de San Andres)](https://dspaceapi.live.udesa.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Repositorio UNDAV (Universidad Nacional de Avellaneda)](http://undavdigital.undav.edu.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Repositorio UNGS](http://repositorio.ungs.edu.ar:8080/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | cuidado | A VERIFICAR |
| [Repositorio UNLZ (Lomas de Zamora)](http://repositorio.unlz.edu.ar:8080/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | cuidado | A VERIFICAR |
| [Republica y Derecho (UNCuyo)](https://revistaryd.derecho.uncu.edu.ar/index.php/revista/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Argumentos (Poder Judicial de Cordoba)](https://revistaargumentos.justiciacordoba.gob.ar/index.php/primera/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista de la Asociación Argentina de Derecho Administrativo](https://aada.org.ar/revista-aada/) | General | Derecho administrativo, reformas a la Ley 19.549 y administración digital | no declara | cuidado | verificado 2026-11-15 |
| [Revista Debates sobre Derechos Humanos (UNPAZ)](https://publicaciones.unpaz.edu.ar/OJS/index.php/debatesddhh/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista del Notariado](https://www.revista-notariado.org.ar/) | General | Números completos desde 2014: sucesiones, dominio, títulos y regularización | no declara | cuidado | verificado 2026-11-15 |
| [Revista Electronica del Instituto Gioja (UBA)](http://revistas.derecho.uba.ar/index.php/revista-gioja/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Juridica Universidad Nacional del Oeste](https://revistajuridica.uno.edu.ar/index.php/revistauno/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Revista Pensamiento Penal](https://revista.pensamientopenal.com.ar/index.php/rpp/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RID-UNAJ (Universidad Nacional Arturo Jauretche)](https://rid.unaj.edu.ar/server/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RID-UNRN (Universidad Nacional de Rio Negro)](https://rid.unrn.edu.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RID-UNS (Universidad Nacional del Sur)](https://repositoriodigital.uns.edu.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RIDAA (Universidad Nacional de Quilmes)](https://ridaa.unq.edu.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [RIUFLO (Universidad de Flores)](https://repositorio.uflo.edu.ar/server/oai/snrd) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [SciELO Argentina](http://www.scielo.org.ar/oai/scielo-oai.php) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [SEDICI (UNLP)](https://sedici.unlp.edu.ar/oai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [SNRD (Sistema Nacional de Repositorios Digitales)](http://repositoriosdigitales.mincyt.gob.ar:8090/xoai/request) | General | Repositorio con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | cuidado | A VERIFICAR |
| [Universidad de San Andres Law Review](https://revistasdigitales.udesa.edu.ar/index.php/revistajuridica/oai) | General | Revista con tesis, artículos o notas a fallo, cosechable por OAI-PMH (AR) | por obra, casi siempre Creative Commons | si | probado 2026-12-06 |
| [Buscador de dictámenes de la Procuración del Tesoro de la Nación](https://busquedadictamenes.ptn.gob.ar/) | Nación | Doctrina administrativa para dictámenes cuando falta criterio local | no declara | cuidado | probado 2026-11-17 |

## Bibliotecas y libros gratis

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Biblioteca Judicial de la Corte de Catamarca (catálogo Koha)](https://juscatamarca.gob.ar/biblioteca-judicial/) | Catamarca | Saber qué libros en papel hay en la sala antes de ir; el catálogo se busca sin cuenta | no declara | no | verificado 2026-11-15 |
| [Biblioteca Jurídica Virtual del IIJ UNAM](https://biblio.juridicas.unam.mx/bjv) | Exterior | Casi 7.000 libros de derecho a texto completo, por capítulo | reproducción sin fines de lucro citando la fuente | cuidado | verificado 2026-11-15 |
| [Biblioteca Virtual del Poder Judicial de Paraguay](https://www.pj.gov.py/ebook/) | Exterior | 68 obras y la Gaceta Judicial, útil para contratos con partes paraguayas | acceso libre y gratuito (según el sitio) | cuidado | verificado 2026-11-15 |
| [Códigos electrónicos del BOE (España)](https://www.boe.es/biblioteca_juridica/index.php?tipo=C) | Exterior | Unos 380 códigos actualizados en PDF y ePub, útiles para contratos con España | gratis en PDF y ePub (según el BOE) | cuidado | verificado 2026-11-15 |
| [IMPO Uruguay, descarga gratuita](https://www.impo.com.uy/tienda/43-descarga-gratuita) | Exterior | Unos 30 libros gratis de laboral, internacional y tributario | no declara | cuidado | verificado 2026-11-15 |
| [DOAB (libros académicos de acceso abierto)](https://www.doabooks.org/) | General | Más de 100.000 libros revisados por pares, algunos de derecho en español | CC BY 4.0 salvo aviso | cuidado | verificado 2026-11-15 |
| [Gordillo, Tratado de derecho administrativo (regalado por el autor)](https://www.gordillo.com/) | General | Once tomos completos por capítulo: acto, procedimiento, defensa del usuario y más | acceso y reproducción gratuitas (según el sitio) | cuidado | verificado 2026-11-15 |
| [Libros de la Facultad de Derecho de la UBA](https://www.derecho.uba.ar/publicaciones/libros/pub_libros_catalogo.php) | General | Unos 110 títulos; algunos con PDF directo, como Derecho e Inteligencia Artificial (2026) | no declara | cuidado | verificado 2026-11-15 |
| [OAPEN](https://www.oapen.org/) | General | Más de 40.000 libros de acceso abierto | por libro | cuidado | verificado 2026-11-15 |
| [Open Library](https://openlibrary.org/) | General | Buscar un libro por título, autor o tema y ver si se puede leer gratis o pedir prestado en línea | datos abiertos; cada libro con su propia condición | si | verificado 2026-11-15 |
| [Portal de Libros de la UNLP](https://libros.unlp.edu.ar/) | General | Libros en PDF, ePub y Mobi, incluidas las Obras completas de Joaquín V. González | Creative Commons según el libro | cuidado | verificado 2026-11-15 |
| [Biblioteca del Congreso de la Nación](https://bcn.gob.ar/) | Nación | Dossiers legislativos, compilaciones y códigos en PDF | no declara | cuidado | verificado 2026-11-15 |
| [Biblioteca digital del Ministerio Público Fiscal](https://www.mpf.gob.ar/biblioteca/ebooks/) | Nación | Libros electrónicos (CPP Federal comentado, dictámenes) y copias de los tomos del CCyC comentado | por obra | cuidado | verificado 2026-11-15 |
| [Ediciones SAIJ y Biblioteca Digital del Ministerio de Justicia](https://www.bibliotecadigital.gob.ar/) | Nación | Libros gratis en PDF y EPUB, entre ellos el Código Civil y Comercial comentado | distribución gratuita, reproducción citando la fuente, venta prohibida (según los tomos) | no | A VERIFICAR |

## Dominio público

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Biblioteca Virtual Miguel de Cervantes](https://www.cervantesvirtual.com/) | General | Textos jurídicos argentinos del siglo XIX (Código con notas de Segovia y otros) | no declara licencia de reuso | cuidado | verificado 2026-11-15 |
| [Internet Archive](https://archive.org/) | General | Escaneos de libros viejos, entre ellos el Código Civil de Vélez (1874) y Alberdi | cada obra con su condición; usar solo lo marcado como dominio público | cuidado | verificado 2026-11-15 |
| [Proyecto Gutenberg](https://www.gutenberg.org/) | General | Libros clásicos en dominio público | dominio público según la ley de Estados Unidos | cuidado | A VERIFICAR |
| [Wikisource en español](https://es.wikisource.org/) | General | Textos en dominio público, por ejemplo obras de Alberdi | dominio público o CC BY-SA según la obra | cuidado | verificado 2026-11-15 |

## Datos abiertos y API

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Datos abiertos del Poder Judicial de la Ciudad](https://jusbairesabierto.gob.ar/repositorio-de-datos-abiertos/) | CABA | Datos de gestión judicial de la Ciudad | no declara | si | verificado 2026-12-06 |
| [Nager.Date](https://date.nager.at/) | General | Feriados nacionales de muchos países, para contratos con el exterior | MIT | si | probado 2026-11-19 |
| [API de series de tiempo](https://apis.datos.gob.ar/series/api/) | Nación | Índices oficiales (precios, salarios) para actualizar montos | datos abiertos | si | probado 2026-12-03 |
| [API Georef (provincias, municipios, calles)](https://apis.datos.gob.ar/georef/api/) | Nación | Normalizar domicilios y saber a qué municipio y departamento pertenece una dirección | datos abiertos | si | probado 2026-11-19 |
| [API pública del Banco Central](https://api.bcra.gob.ar/) | Nación | Tasas, cotizaciones y variables del BCRA para intereses y actualizaciones | datos abiertos | si | probado 2026-12-03 |
| [ArgentinaDatos](https://api.argentinadatos.com/) | Nación | Feriados y otros datos públicos, para contrastar el cálculo de plazos | MIT | si | probado 2026-11-19 |
| [Datos abiertos de Justicia](https://datos.jus.gob.ar/) | Nación | InfoLEG, SAIJ provincial, Tesauro, Registro Nacional de Sociedades y estadísticas | CC BY 4.0 | si | probado 2026-11-15 |
| [Datos abiertos de la Corte Suprema](https://datos.csjn.gov.ar/) | Nación | Estadística y presupuesto de la Corte (no trae fallos) | no declara | si | verificado 2026-10-16 |
| [endomorphosis/ipfs_argentina_laws (Hugging Face)](https://huggingface.co/datasets/endomorphosis/ipfs_argentina_laws) | Nación | Leyes nacionales y Constitución a texto completo, por artículo (Parquet, unos 49 MB) | cita CC BY 4.0 de InfoLEG | si | verificado 2026-11-15 |
| [Estadísticas del Poder Judicial de la Nación](https://estadisticas.pjn.gov.ar/datos_estadisticos/datos_estadisticos.php) | Nación | Causas ingresadas y resueltas por fuero | no declara | cuidado | verificado 2026-12-06 |
| [Metadatos oficiales de InfoLEG, SAIJ provincial y Tesauro (GitHub)](https://github.com/datos-justicia-argentina) | Nación | Diccionario de campos de las bases oficiales | ver cada repositorio | si | verificado 2026-11-15 |
| [Portal de datos abiertos de la Nación](https://datos.gob.ar/) | Nación | Miles de datasets públicos del Estado nacional | por dataset, casi siempre CC BY 4.0 | si | verificado 2026-11-15 |
| [Tesauro SAIJ de derecho argentino](https://datos.jus.gob.ar/dataset/tesauro-saij-de-derecho-argentino) | Nación | Vocabulario jurídico controlado para clasificar documentos | CC BY 4.0 | si | verificado 2026-11-15 |

## Registros públicos (consulta puntual)

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Lista consolidada de sanciones del Consejo de Seguridad de la ONU](https://scsanctions.un.org/resources/xml/en/consolidated.xml) | Exterior | Control de sanciones internacionales | consulta pública | si | probado 2026-11-17 |
| [Listas de sanciones de OFAC (Estados Unidos)](https://sanctionslistservice.ofac.treas.gov/) | Exterior | Control de sanciones internacionales en contratos con el exterior | consulta pública | si | probado 2026-11-17 |
| [ARCA, base de facturas apócrifas](https://servicioscf.afip.gob.ar/Facturacion/facturasApocrifas/default.aspx) | Nación | Controlar que un proveedor no emita facturas apócrifas antes de pagar | consulta pública | cuidado | probado 2026-11-17 |
| [ARCA, constancia de inscripción](https://seti.afip.gob.ar/padron-puc-constancia-internet/ConsultaConstanciaAction.do) | Nación | Ver si un proveedor está inscripto, en qué impuestos y con qué actividad | consulta pública | cuidado | probado 2026-10-25 |
| [BCRA, Central de Deudores (API)](https://api.bcra.gob.ar/CentralDeDeudores/v1.0) | Nación | Situación de un CUIT en el sistema financiero, actual y de 24 meses | API pública del BCRA | cuidado | probado 2026-11-14 |
| [BCRA, cheques denunciados (API)](https://api.bcra.gob.ar/cheques/v1.0) | Nación | Saber si un cheque fue denunciado antes de recibirlo | API pública del BCRA | cuidado | probado 2026-11-14 |
| [Consulta pública de causas del PJN](https://scw.pjn.gov.ar/) | Nación | Ver una causa federal o nacional por número o parte | consulta pública | no | probado 2026-11-17 |
| [INPI (marcas y patentes)](https://www.inpi.gob.ar/) | Nación | Consultar marcas antes de un contrato de licencia o franquicia | consulta pública | cuidado | A VERIFICAR |
| [NIC Argentina](https://nic.ar/) | Nación | Ver a quién pertenece un dominio .ar (útil ante sitios falsos) | consulta pública | cuidado | A VERIFICAR |
| [REPET (Registro de personas y entidades vinculadas a terrorismo)](https://repet.jus.gob.ar/) | Nación | Control de cumplimiento antes de contratar; publica listas en JSON | consulta pública | si | probado 2026-11-17 |
| [REPSAL (empleadores sancionados)](https://repsal.trabajo.gob.ar/) | Nación | Ver si un proveedor o contratista tiene sanciones laborales | consulta pública | cuidado | probado 2026-11-17 |
| [Superintendencia de Seguros, consulta de aseguradoras y productores](https://seguro2.ssn.gob.ar/) | Nación | Controlar que una aseguradora o productor esté habilitado | consulta pública | no | probado 2026-11-17 |

## Compras públicas

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [COMPR.AR Catamarca](https://comprar.catamarca.gob.ar/) | Catamarca | Procesos de compra provinciales y fechas de apertura | consulta pública | cuidado | probado 2026-11-17 |
| [COMPR.AR (compras de la Nación)](https://comprar.gob.ar/) | Nación | Procesos de compra, proveedores y penalidades nacionales | consulta pública | cuidado | probado 2026-11-17 |

## Trámites (con cuenta propia)

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Firma digital remota (firmar.gob.ar)](https://firmar.gob.ar/) | Nación | Firmar digitalmente un PDF con certificado de la Nación | servicio con cuenta | no | A VERIFICAR |
| [Trámites a Distancia (TAD) de la Nación](https://tramitesadistancia.gob.ar/) | Nación | Iniciar y seguir trámites propios ante organismos nacionales | servicio con cuenta | no | verificado 2026-11-17 |

## Exterior

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [Base de Jurisprudencia Nacional de Uruguay](https://bjn.poderjudicial.gub.uy/BJNPUBLICA/busquedaSimple.seam) | Exterior | Fallos uruguayos | no declara | cuidado | probado 2026-12-05 |
| [BOE, legislación consolidada (España)](https://www.boe.es/datosabiertos/) | Exterior | Textos consolidados con cada versión, modelo de texto ordenado por fecha | condiciones del aviso legal del BOE | si | verificado 2026-10-16 |
| [Buscador de jurisprudencia del Poder Judicial de Chile](https://juris.pjud.cl/) | Exterior | Fallos chilenos | no declara | cuidado | probado 2026-12-05 |
| [CISG-online (compraventa internacional)](https://cisg-online.org/search-for-cases) | Exterior | Fallos sobre la Convención de Viena de compraventa internacional | no declara | cuidado | probado 2026-12-05 |
| [EUR-Lex (derecho de la Unión Europea)](https://eur-lex.europa.eu/) | Exterior | Normas europeas para contratos con empresas de la UE (por ejemplo datos personales) | reutilización permitida citando la fuente | cuidado | A VERIFICAR |
| [IMPO (normativa de Uruguay)](https://www.impo.com.uy/) | Exterior | Normativa uruguaya | no declara | cuidado | verificado 2026-11-15 |
| [Ley Chile (Biblioteca del Congreso de Chile)](https://www.bcn.cl/leychile) | Exterior | Normativa chilena para contratos con partes de Chile | no declara | cuidado | A VERIFICAR |
| [NORMLEX (OIT)](https://normlex.ilo.org/) | Exterior | Convenios de la OIT y ratificaciones por país | no declara | cuidado | A VERIFICAR |

## Programas libres y gratis

| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |
|---|---|---|---|---|---|
| [7-Zip](https://www.7-zip.org/) | General | Comprimir y abrir zip y rar, con clave si hace falta | LGPL | no | A VERIFICAR |
| [Calibre](https://calibre-ebook.com/) | General | Ordenar la biblioteca de libros electrónicos y convertir entre formatos | GPL-3.0 | no | A VERIFICAR |
| [ClamAV (antivirus libre)](https://www.clamav.net/) | General | Revisar archivos recibidos antes de abrirlos | GPL-2.0 | si | A VERIFICAR |
| [Docling](https://github.com/docling-project/docling) | General | Pasar PDF a texto o Markdown respetando tablas y títulos | MIT | si | verificado 2026-10-07 |
| [FreeTSA (sello de tiempo)](https://freetsa.org/) | General | Sello de tiempo gratuito (RFC 3161) para probar que un archivo existía en una fecha | servicio gratuito | si | probado 2026-11-28 |
| [KeePassXC](https://keepassxc.org/) | General | Guardar las claves de la oficina cifradas en la propia PC | GPL-3.0 | no | A VERIFICAR |
| [LibreOffice](https://www.libreoffice.org/) | General | Reemplaza Word, Excel y PowerPoint; abre y guarda .docx y .xlsx; pasa a PDF sin Word | MPL-2.0 | si | verificado 2026-10-07 |
| [Microsoft Presidio](https://github.com/microsoft/presidio) | General | Detectar y tapar datos personales en textos | MIT | si | verificado 2026-10-31 |
| [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) | General | Agregar texto buscable a un PDF escaneado o a una foto de contrato (reemplaza a CamScanner en la PC) | MPL-2.0 | si | verificado 2026-10-07 |
| [Ollama (IA local)](https://ollama.com/) | General | Correr una IA chica en la propia PC, sin enviar documentos afuera | MIT | si | verificado 2026-10-07 |
| [ONLYOFFICE Desktop Editors](https://www.onlyoffice.com/) | General | Otra alternativa libre a Office, muy parecida en pantalla | AGPL-3.0 | no | A VERIFICAR |
| [Pandoc](https://pandoc.org/) | General | Convertir entre Word, Markdown, HTML y PDF | GPL-2.0 | si | A VERIFICAR |
| [PDF Arranger](https://github.com/pdfarranger/pdfarranger) | General | Unir, separar, rotar y reordenar páginas con el mouse | GPL-3.0 | no | A VERIFICAR |
| [PDFCraft](https://github.com/PDFCraftTool/pdfcraft) | General | Más de 80 herramientas de PDF (unir, separar, comprimir, OCR, firmar) que corren en el propio navegador | MIT según su página; un espejo dice AGPL, leer el LICENSE antes de adaptar código | no | verificado 2026-12-08 |
| [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF) | General | Herramientas de PDF en la propia PC o red de la oficina | leer su LICENSE (cambió con las versiones) | no | A VERIFICAR |
| [SumatraPDF](https://www.sumatrapdfreader.org/) | General | Lector liviano de PDF, ePub y Mobi para PC con poca memoria | GPL-3.0 | no | A VERIFICAR |
| [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) | General | Leer el texto de imágenes y escaneos, en castellano | Apache-2.0 | si | verificado 2026-10-07 |
| [Zotero](https://www.zotero.org/) | General | Guardar doctrina y fallos con su cita armada | AGPL-3.0 | no | A VERIFICAR |

¿Falta tu provincia o cambió una dirección? Sumala con un Pull Request: dirección oficial, fecha y quién la verificó.
