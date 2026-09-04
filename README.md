# Guía de Adventure Time

Los 280 episodios de la serie con la nota de tres sistemas de puntuación distintos, todas
llevadas a una misma escala sobre 5, y las recomendaciones de cinco listas de r/adventuretime
con el motivo de cada una. Cada episodio trae dentro los pasajes de la cronología de Ooo que
se apoyan en él, para que se vea qué historia aporta sin ir a ningún sitio.

La página interactiva está en `web/index.html`, que se abre directamente en el navegador sin
servidor. Los mismos datos en texto están en `data/episodes.tsv`, `data/episodes.csv` y
`data/guia.txt`.

### Presets

La forma más rápida de empezar es pinchar un preset, que configura todos los filtros de golpe
y los bloquea para que no se toquen por accidente. Se puede desbloquear para personalizar sin
que desaparezca el botón.

| Preset | Qué hace | Episodios |
|---|---|---|
| **Lore + PB & Marcy** | Lo importante del lore, el arco de Bubblegum y Marceline entero y los mejores episodios | 184 eps, 38 h |
| **Los imprescindibles** | Lo que la guía Fuller-Reduced marca como imprescindible, con nota 4 o más | 144 eps, 31 h |
| **Solo la historia** | Los episodios que sostienen tres o más momentos de la cronología | 89 eps, 20 h |
| **Los 20-30 mejores** | Nota media por encima de 4,50 | 21 eps, 5 h |

### Cómo se comporta la lista

Al subir la nota mínima no desaparece nada: lo que no la pasa se apaga y se queda en su sitio,
así que sigue viéndose el hueco que dejas al saltártelo, y se puede abrir y marcar igual. El
recuento de arriba solo cuenta lo que pasa el filtro.

En "nunca se descartan" eliges qué grupos se salvan de los filtros pase lo que pase. Hay un
botón por cada lista más un listón de momentos de la cronología, y cada botón lleva a cuántos
episodios alcanza, porque los tamaños son muy dispares:

| Grupo | Episodios |
|---|---|
| Imprescindibles de la guía Fuller-Reduced | 144 |
| Recomendados de la guía Fuller-Reduced | 72 |
| Lista de trama | 154 |
| Lista de esenciales | 56 |
| Arco de Lumpy Space Princess | 10 |
| Arco de Bubblegum y Marceline | 28 |

Encenderlos todos protege 229 de los 280 episodios y el filtro deja de descartar casi nada. De
fábrica vienen los imprescindibles y las tres citas de cronología, que juntos protegen 167: con
nota mínima de 4 sobre 5 pasan entonces 177 episodios, frente a los 103 que pasarían sin ninguna
protección y los 238 que pasarían con todos los grupos encendidos.

Los episodios que la guía da por relleno van con el fondo rayado, y se pueden esconder del todo.

Lo que marcas como visto se guarda en el `localStorage` del navegador que lo abre: no viaja a
otros dispositivos y se pierde si borras los datos del sitio. Las horas que muestra el recuento
son las que te quedan, ya descontado lo visto. Para pasar los vistos a otro navegador o
dispositivo hay dos botones: "Exportar vistos" descarga un fichero JSON y "Importar vistos" lo
lee y añade lo que falte sin borrar nada.

## Regenerarlo

```bash
./run.sh                  # descarga las fuentes otra vez y reconstruye todo
./run.sh --sin-descarga   # reconstruye con lo que ya hay en raw/
```

## Las fuentes y cómo se leen

### Notas

| Fuente | Qué es | Cómo pasa a la escala sobre 5 |
|---|---|---|
| **IMDb** | Nota pública de sus votantes, de miles a decenas de miles por episodio | Se divide entre dos |
| **seriesgraph** | Nota de la comunidad del sitio, entre 150 y 400 votantes por episodio | Se divide entre dos |
| **Overly Animated** | Ranking de los 280 episodios por Michael Smith, con una categoría de la A a la F | La letra es la nota: A vale 5, F vale 1 |

Las tres miden cosas distintas, así que la media es un consenso y no una verdad. La página
deja filtrar también por la más baja de las tres, que es el criterio estricto: solo pasan los
episodios que le gustan a todo el mundo.

`tvshows.denialof.services` se descartó como fuente de nota: su mapa de calor reutiliza los
mismos identificadores y las mismas notas de IMDb, así que contarla aparte habría hecho que
IMDb pesara el doble. Se comprueba descargándola, y se deja fuera.

### Recomendaciones

Cinco hilos de r/adventuretime, cada uno con su propio criterio. El contador de "cuántas
listas lo recomiendan" cuenta hilos distintos, no personas: dentro de un mismo hilo varios
usuarios pueden citar el mismo episodio y sigue contando como uno.

| Clave | Lista | Autor |
|---|---|---|
| `g` | Guía Fuller-Reduced, que clasifica los 279 episodios en Required, Recommended y Filler | u/reapertuesday |
| `p` | Los episodios que hacen avanzar la trama | u/aurkellie |
| `e` | Lista de esenciales, con los añadidos de los comentarios | u/kaijujube y otros |
| `l` | El arco de Lumpy Space Princess | u/Single-Purpose-7608 |
| `m` | El arco de Bubblegum y Marceline | u/noodle-kid y otros |

### Cronología

`atchronology.com` es la reconstrucción de la historia del multiverso que hizo Jagm, citando de
dónde sale cada dato. De ahí salen 1.143 pasajes repartidos en 126 momentos, cada uno con su
fecha en el universo, y cada momento apuntando a los episodios en los que se apoya.

Contar solo cuántas veces se cita a un episodio no sirve de mucho: dice que pesa, pero no qué
cuenta, y para averiguarlo hay que irse a la página a buscarlo. Por eso `scripts/parse_lore.py`
extrae el texto de los pasajes, y cada episodio los lleva dentro: se lee lo que aporta sin salir
de la guía. Van en su inglés original, porque traducirlos sería reescribir la fuente, y su autor
publicó el texto bajo licencia Creative Commons Attribution 4.0, que es lo que permite
reproducirlo.

La métrica que se usa para filtrar es el número de **momentos** distintos, no el de citas:
quince frases sacadas de una misma escena cuentan una sola cosa. Con ese criterio, 271 episodios
aparecen en algún momento, 193 en dos o más, 100 en tres o más y 32 en cinco o más.

El autor marca aparte sus propias notas y el material que no da por canónico, casi todo de los
cómics. Esos pasajes se conservan y se muestran con su etiqueta, pero no cuentan para el número
de momentos: son 64 no canónicos y 16 notas.

La página deja además filtrar por la parte de la historia que cuenta cada episodio (155 tocan el
pasado, 267 el presente y 17 el futuro) y buscar dentro del texto de los pasajes, no solo en los
títulos: `mushroom war` devuelve los 35 episodios de los que sale algo sobre la Gran Guerra de
las Setas.

## Los tres sitios que había que rodear

Tres de las siete fuentes no se dejan descargar sin más, y cada una necesitó una vía distinta:

- **IMDb** devuelve `202` con el cuerpo vacío a cualquier cliente que no sea un navegador, así
  que las notas no salen de la web sino de los ficheros que IMDb publica a diario en
  `datasets.imdbws.com`. Como los tres pesan 280 MB juntos, `scripts/fetch.sh` los descarga a
  un temporal, recorta la parte de la serie y solo guarda esa.
- **Reddit** devuelve `403` en `www`, en `old` y en el `.json` de cualquier hilo, y también a
  través de un proxy de lectura. La única vía que responde sin autenticación es el feed Atom
  del hilo, `…/comments/<id>.rss`, que trae el post y los comentarios. A veces contesta vacío,
  así que el script reintenta con pausas.
- **atchronology.com** protege el sitio con un reto de JavaScript: sirve una página que
  descifra un valor con AES y lo guarda en una cookie antes de dejar pasar. `scripts/fetch_atchronology.py`
  lee los tres valores del reto, los pasa por el `aes.js` del propio sitio ejecutado con Deno y
  repite la petición con la cookie resuelta. El `aes.js` asigna variables globales sin declarar,
  cosa que un módulo de Deno prohíbe, así que se ejecuta dentro de un `new Function`, que sí
  admite el modo laxo.

## Cómo se emparejan los episodios entre fuentes

Las fuentes no comparten numeración. IMDb y la guía Fuller-Reduced usan las diez temporadas de
emisión; Overly Animated usa las nueve del guion de producción; el hilo del arco de Bubblegum y
Marceline usa una tercera. Lo único común es el título, así que **el título normalizado es la
clave de unión** y el número solo sirve de comprobación.

`scripts/match.py` normaliza quitando acentos, artículos iniciales, prefijos de miniserie
(`Stakes Part 2:`) y puntuación, y luego prueba por este orden: título exacto, alias conocido,
número de episodio si la fuente numera igual que IMDb, subcadena única y parecido por encima
del 88 %. Cada emparejamiento que no sea exacto queda registrado, y `scripts/build.py` los
imprime todos al final para poder revisarlos.

La prioridad del número sobre el parecido importa: `Another Five More Short Graybles` contiene
como subcadena a `Five Short Graybles`, que es otro episodio distinto, y sin esa regla se
emparejaban mal.

## Los cabos sueltos

- IMDb parte `The More You Moe, The Moe You Know` en dos episodios de once minutos y, al revés,
  fusiona las dos partes de `Holly Jolly Secrets` en una sola entrada con una sola nota. La
  guía respeta la forma de IMDb, y las fuentes que lo cuentan de la otra manera se reparten
  entre las dos entradas o se juntan en una.
- `Diamonds and Lemons`, el cruce con Minecraft, aparece al final de la décima temporada
  marcado como especial: IMDb lo reconoce como episodio de la serie pero no le asigna número.
- Los nueve cortos de `Frog Seasons` quedan fuera porque ninguna fuente de nota los puntúa.
- En la lista de episodios de trama hay una entrada escrita `S8 El` que puede ser el 8 o el 9
  de la octava temporada. Al no poder saber cuál es, no se cuenta.
- Overly Animated escribe `The Dairy` donde el episodio se llama `The Diary`, y la guía
  Fuller-Reduced escribe `Holly Holly Secrets`. Las dos erratas están resueltas por alias.

## Estructura

```
run.sh                       rehace la guía entera
scripts/fetch.sh             descarga las siete fuentes a raw/
scripts/fetch_atchronology.py resuelve el reto de cookie de atchronology.com
scripts/build_imdb.py        base canónica de episodios desde los ficheros de IMDb
scripts/parse_reddit.py      convierte los feeds Atom en texto plano
scripts/parse_sources.py     un parser por fuente
scripts/parse_lore.py        extrae los pasajes de la cronología con su fecha y su momento
scripts/match.py             emparejador de títulos entre numeraciones distintas
scripts/build.py             cruza todo y escribe los datos y la guía en texto
scripts/build_web.py         compacta los datos y los mete en la página
data/curated_reddit.json     las recomendaciones que están en prosa, transcritas a mano
data/episodes.json           el dataset completo, con los pasajes de la cronología
data/lore.json               los 1.143 pasajes de la cronología por separado
data/episodes.tsv|csv        una fila por episodio, para filtrar con awk o una hoja de cálculo
data/guia.txt                la guía en texto, con el motivo de cada recomendación
web/template.html            la página sin los datos
web/index.html               la página lista para abrir en el navegador
```

`data/curated_reddit.json` está escrito a mano porque hay recomendaciones que viven dentro de
la prosa de un comentario y no hay expresión regular que las saque. Cada bloque cita a su autor
y solo recoge menciones en positivo: cuando alguien dice que un episodio no hace falta, no se
anota.

## Filtrar desde la línea de órdenes

Las columnas de `data/episodes.tsv` son, por orden: temporada, episodio, código, título,
estreno, imdb, imdb_votos, seriesgraph, seriesgraph_votos, oa_tier, oa_puesto, nota_media,
nota_minima, nota_maxima, n_recomendaciones, recomendado_por, imprescindible, relleno,
momentos_lore, pasajes_lore, eras_lore.

```bash
# los que llegan a 4 sobre 5 de media
awk -F'\t' 'NR>1 && $12>=4' data/episodes.tsv

# 4 de media y recomendados por dos listas o más
awk -F'\t' 'NR>1 && $12>=4 && $15>=2 {print $3, $12, $4}' data/episodes.tsv

# el criterio estricto: que ninguna de las tres notas baje de 4
awk -F'\t' 'NR>1 && $13>=4 {print $3, $4}' data/episodes.tsv

# los que cuentan historia: 4 de media y presentes en tres momentos de la cronología
awk -F'\t' 'NR>1 && $12>=4 && $19>=3 {print $3, $19" momentos", $4}' data/episodes.tsv

# lo que aporta un episodio a la cronología, en texto
grep -A6 'S05E14' data/guia.txt
```

## Publicar en la web

La página es HTML estático y `web/index.html` funciona tal cual, así que se puede publicar
gratis en cualquier hosting de ficheros estáticos. La opción más directa es GitHub Pages:

```bash
# crear el repo en GitHub y hacer push (si aún no se ha hecho)
gh repo create adventure-time-guide --public --source=. --push

# activar GitHub Pages desde la carpeta /web del branch main
gh api repos/{owner}/{repo}/pages -X POST -f source.branch=main -f source.path=/web
```

Alternativas si no quieres usar GitHub Pages:

- **Netlify** o **Vercel**: conectas el repo y le dices que publique la carpeta `web/`. Gratis
  para sitios estáticos, con dominio `*.netlify.app` o `*.vercel.app`.
- **Cloudflare Pages**: igual, gratis, dominio `*.pages.dev`.
- **Surge.sh**: desde la terminal, `npx surge web/` y ya está publicado con un subdominio
  gratuito.
