# Qué fallos pesan más en tu carpeta de fallos

`abogadomateocano precedentes CARPETA` lee los fallos de una carpeta (.txt, .docx o .pdf), busca qué fallo cita a cuál ("Fallos 347:802", "Sent. 18/22" o la carátula) y arma un ranking: un fallo pesa más si lo citan fallos que a su vez pesan, y las citas recientes cuentan más que las viejas (`--vida-media 10`: una cita de hace 10 años vale la mitad).

La clave de cada fallo sale del nombre del archivo ("Fallos 347-802.pdf", "Sent 18-22.docx") o de un `indice.csv` en la carpeta con las columnas archivo, clave, caratula y fecha.

Entrega, para cada fallo: puntaje, cuántos lo citan, cuántos de los últimos 5 años, y la lista de fallos posteriores que lo citan, para leer si alguno cambió el criterio. Al final, los fallos citados que no están en la carpeta (conviene sumarlos). `--csv` guarda la tabla.

Límites:
- El puntaje es relativo a la carpeta: con otra carpeta cambia.
- No dice si un fallo está vigente ni si sostiene lo que se le atribuye: eso se lee en el fallo y se coteja con la fuente oficial.

La idea de medir la autoridad de un fallo por su red de citas, con peso por antigüedad, viene del trabajo de Ignacio Adrián Lerer sobre la Corte Suprema (JurisRank, 2026). Este comando es código propio: no usa su servicio, su API ni sus datos, y sus puntajes no son los de JurisRank.
