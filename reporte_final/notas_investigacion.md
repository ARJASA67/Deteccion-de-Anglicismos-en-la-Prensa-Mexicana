# Notas de investigación para el reporte final

Material reunido en la sesión 1 (2026-11-18). Los PDF fuente están en `reporte_final/fuentes/`.
Para leerlos: `pdftotext -layout -enc UTF-8 archivo.pdf salida.txt`.

## Observatorio Lázaro — Álvarez-Mellado (2026), arXiv:2608.00713v2 (4 nov 2026)
"Observatorio Lázaro: A self-populating database of anglicism usage in the Spanish press". Universidad Autónoma de Madrid.
DOI 10.48550/arXiv.2608.00713. Archivo: `fuentes/lazaro_arxiv.pdf`.

- **Escala:** desde abril de 2020; corte al 24 jul 2026: 1,880,377 artículos, 993.4 M tokens de spaCy (incluyen puntuación; la tasa por palabra ortográfica es 10–15 % más alta), 2,007,647 préstamos (tokens), 68,424 lemas distintos.
- **Fuentes:** 8 medios generalistas en 2020; 26 desde sep 2022 (El País, El Mundo, La Vanguardia, elDiario.es, ABC, 20minutos, El Confidencial, EFE, Marca, El Economista, Cinco Días, Elle, Fotogramas, Rolling Stone, Men's Health, Muy Interesante, Diez Minutos, El Salto, La Marea, Jotdown, SINC, Climática, El Mundo Today, Público, Expansión, Pikara).
- **Ritmo diario:** 2020–22: 640 artículos, 195,000 tokens, 440 préstamos (180 distintos, 19 nuevos). 2022–hoy: 890 artículos, 566,000 tokens, 1,110 préstamos (430 distintos, 35 nuevos).
- **Pipeline:** feeds RSS → texto de la página → limpieza (HTML, embeds, cookies, menús) → oraciones y tokens con spaCy → etiquetado BIO → lema con Pattern (en inglés) → MySQL. Guarda la oración, offsets, si va en titular y si va entre comillas o cursivas. Las URLs ya vistas no se reprocesan.
- **Modelo:**
  - 2020–ago 2022: CRF con rasgos hechos a mano.
  - Desde ago 2022: BiLSTM-CRF con embeddings bilingües es–en, BPE y caracteres, entrenado en COALAS.
  - Desempeño: F1 = 0.86 a nivel de span (P 0.90, R 0.82); clase inglés F1 0.87; clase "otro" F1 0.23 (R 0.13).
  - Se distribuye en HuggingFace (doi 10.57967/hf/11427) y como biblioteca `pylazaro` (MIT).
- **Anotación:** κ de Cohen = 0.91; 9 lingüistas; 9,110 tokens.
- **Definición de préstamo:** préstamos léxicos no asimilados, sobre todo del inglés.
  - Quedan fuera los préstamos adaptados (fútbol), los asimilados registrados en diccionario sin cursiva (bar), los calcos semánticos, los anglicismos sintácticos, las siglas y los nombres propios.
  - Sigue a Poplack y Dion (2012): el cambio de código y el préstamo son fenómenos distintos.
  - La asimilación se decide con el DLE (RAE), que el propio COALAS reconoce como centrado en España.
- **Auditoría de precisión** (1,000 spans, 1,000 lemas distintos, estratificada por frecuencia):
  - Precisión estricta en bruto 0.68; relajada 0.82.
  - Ponderada por tokens 0.87; ponderada por tipos 0.59.
  - Por estrato: único (1 aparición) 0.54; bajo (2–10) 0.63; medio (11–100) 0.75; alto (101–1000) 0.77; muy alto (>1000) 0.94.
  - Errores: TP 683; idioma equivocado 79; frontera 61; nombre propio 50; palabra española 40; uso metalingüístico 30; URL, correo o hashtag 20; cambio de código 15; otros 22.
  - El recall no se puede medir sobre los datos desplegados porque solo se guardan las oraciones con detección.
- **Densidad:**
  - En bruto, 2,020 por millón de tokens, es decir 2.02 por mil.
  - Corregida por precisión, 1.76 por mil; corregida además por recall, 2.14 por mil.
  - En 2023–2025, estable en 1,817 por millón.
- **Distribución:**
  - Los 10 lemas más frecuentes acumulan el 21 % de los tokens y los 100 primeros el 51 %.
  - 58.7 % de los tipos aparece una sola vez (53.6 % tras corregir por precisión).
  - Pendiente de Zipf −1.365 (rangos 10 a 5,000).
  - Productividad potencial de Baayen P = 0.020 y C de Herdan = 0.767.
  - Heaps β = 0.655 (R² 0.999); corregido, β = 0.611.
  - 0.069 primeras apariciones por mil tokens.
- **Top 20:** look 108,915; online 60,145; influencer 54,257; app 42,910; reality 30,859; streaming 28,765; ranking 27,069; top 26,284; podcast 26,004; show 24,781; software 23,720; marketing 21,320; newsletter 19,423; thriller 17,064; shock 16,590; startup 15,759; smartphone 14,870; casting 13,229; post 13,103; prime time 12,986.
- **Densidad por sección** (por millón de tokens): moda 10,471; tecnología 5,041; mujer 5,031; música 4,306; hombre 3,350; televisión 2,937; cine 2,841; estilo de vida 2,541; famosos 2,485; motor 2,261; portada 2,061; economía 1,978; cultura 1,830; deporte 1,610; opinión 1,420; salud 1,298; ciencia 878; internacional 700; política 661; nacional 592. El rango es de más de un orden de magnitud.
- **Otros hallazgos:**
  - Las palabras de registro general (look, top, boom, shock) aparecen en todas las secciones, así que el préstamo es en parte estilístico.
  - El préstamo se comporta como una clase abierta.
- **Limitaciones:**
  - Discontinuidad en 2022, cuando cambiaron el modelo y los medios.
  - Recall no medido sobre los datos desplegados.
  - Lematización no validada.
  - Solo cubre prensa de España.
- **Antecedentes citados por Lázaro** (citar como "según [Lázaro]"):
  - Rodríguez González (2002): los anglicismos eran cerca del 2 % del vocabulario de El País en 1991.
  - Gerding et al. (2014), prensa chilena: los préstamos son cerca del 30 % de los neologismos, y el 80 % de ellos anglicismos.
  - Chesley (2010), prensa francesa: un préstamo nuevo cada mil palabras.
  - La búsqueda en diccionario dio F1 de 0.47 (Serigos, 2017) y 0.26 (Álvarez-Mellado, 2020a).
  - El nombre del observatorio es un homenaje a Lázaro Carreter.

## Presentación eLex 2023 (`fuentes/lazaro_elex.pdf`)
- Por qué no basta un diccionario ni los patrones: *prime time* se lee como primar + timar, *social media* está hecho de palabras españolas, y "Johnny Cash" no es préstamo mientras "estoy sin cash" sí. "When rules can't take you there, ML might take you close enough".
- Desempeño de los modelos:
  - El CRF obtuvo F1 = 87 en titulares (325,000 tokens).
  - En COALAS, el BiLSTM-CRF obtuvo F1 = 85 y el CRF solo 55.
- Datos de mayo de 2023: 30,000 artículos, 40,000 préstamos, 6,000 únicos y 2,000 nuevos.

## COALAS — Álvarez-Mellado y Lignos, ACL 2022, pp. 3868–3888, doi 10.18653/v1/2022.acl-long.268 (`fuentes/coalas_acl2022.pdf`)
- **Corpus:** 372,701 tokens; 3,161 spans (3,038 en inglés, 123 de otros idiomas); 1,683 tipos únicos.
- **Particiones:**
  - Entrenamiento: 231,126 tokens.
  - Desarrollo: 82,578 tokens.
  - Prueba: 58,997 tokens, con 1,239 préstamos en inglés y 46 de otros idiomas.
- **Densidad:** 6 préstamos por mil tokens en entrenamiento y 20 por mil en prueba (las particiones se armaron densas en préstamos). El 92 % de los préstamos de prueba no aparece en entrenamiento.
- **Resultados en prueba:**

  | Modelo | F1 | P | R |
  |---|---|---|---|
  | CRF de referencia | 55.44 | 77.89 | 43.04 |
  | BETO | 80.71 | — | — |
  | mBERT | 82.02 | — | — |
  | BiLSTM-CRF (BETO+BERT+BPE+caracteres) | 83.63 | — | — |
  | BiLSTM-CRF con embeddings de *codeswitch* (el desplegado) | aprox. 0.86 | 0.90 | 0.82 |

- **Alcance:** solo español de España. La asimilación se decide con el DLE, cuyos criterios centrados en España se reconocen. Citan a McClelland (2021): el español de España tendería a usar más anglicismos que otras variedades.

## ADoBo 2021 — Álvarez-Mellado et al., *Procesamiento del Lenguaje Natural* 67:277–285 (`fuentes/adobo2021.pdf`, arXiv 2110.15682)
- 4 equipos, 9 corridas. Los F1 van de 37.29 a 85.03.
- Mejor equipo, Marrouviere: F1 85.03 (P 88.81, R 81.56).
- Segundo, Versae: F1 84.80 (P 88.77, R 81.17).
- La unión de las corridas (1), (2) y (4) llega a F1 87.83.
- Evaluación de coincidencia exacta con SeqScore. También probaron versiones del conjunto de prueba en minúsculas y sin comillas: sin pistas de mayúscula baja la precisión.

## Resultados propios ya verificados (corpus v2)
- **P2:**
  - Corpus: 12,000 notas; 5,928,859 tokens; 103,899 tipos; 224,809 oraciones; 38.1 % de hapax.
  - Ley de Zipf −1.060; Heaps β = 0.491.
  - Anglicismos: 12,526 apariciones de 2,526 formas; densidad 2.16 por mil palabras. Por lista: 9,114 apariciones de 499 formas; por patrón: 3,412 de 2,027.
  - H2: alta 3.53 contra baja 0.76 por mil; razón 4.63; G² = 5600.6; IC bootstrap [4.22, 5.06].
  - Densidad por sección (por mil): tecnología 5.35, espectáculos 4.67, deportes 2.70, negocios 1.53, internacional 1.39, sociedad 0.58, nacional 0.58, estados 0.57.
  - Densidad por medio (por mil): tvazteca 3.52, cronica 2.81, sdpnoticias 2.69, milenio 2.39, elfinanciero 2.30, heraldo 2.28, excelsior 2.24, publimetro 1.93, larazon 1.80, 24horas 1.66, proceso 1.42, aristegui 1.41.
  - Fuente: `corpus_prensa_mx_v2/procesado/resultados/resultados_practica2.txt`, sección 5.
- **Coincidencias con Lázaro** por sección (Lázaro convertido a por mil tokens): tecnología 5.04 contra 5.35 nuestro; nacional 0.59 contra 0.58; internacional 0.70 contra 1.39; deporte 1.61 contra 2.70; economía 1.98 contra negocios 1.53.
- **Falsos positivos que se ven a simple vista:** with, was, how, know, good, we're (inglés citado o cambio de código), saffir (de Saffir-Simpson), ksh, deshacer (el patrón sh en des-hacer), rick, mette, roles, casual, gay, spa, jet, film, data (el verbo "datar"); rapero, hackeo y pitcheo ya están adaptados.
- **P3, P4 y P5:** ver el resumen y la memoria de la sesión. P5 final: `resultados_p5/resultados_practica5.txt` (19:49).

## Auditoría de precisión propia (sesión 2, 18 nov 2026) — VALIDADA por Arturo
- **Validación (18 nov):** Arturo revisó las 300 filas y llenó 84. En 47 coincide con Claude.
  - Su registro está en `validacion_arturo.csv`, con columnas de su etiqueta original, la etiqueta aplicada y el motivo del ajuste.
  - Su archivo de Excel no se copió, porque convirtió 6 oraciones que empiezan con guion en `#NAME?`. Solo se pasó su columna al CSV del proyecto.
- **Etiqueta nueva `asimilado` (decisión de Arturo):**
  - Son 22 palabras con grafía inglesa que Arturo considera ya integradas: chat, set(s), rock, pop, rap(s), punks, chip(s), gays, meme, hardware, software, jet, coach y whisky. Él las había marcado "adaptado" con la idea de "no tiene traducción directa".
  - Ese criterio es el de préstamo necesario frente a préstamo de lujo (Gómez Capuz, Rodríguez González), y va en el marco teórico. Mide la motivación del préstamo, no si el detector acertó.
  - Cuentan como acierto en la precisión principal, que usa la definición ortográfica del avance, y como error en la precisión "sin asimilados".
  - **Ojo:** "sin asimilados" se aproxima al criterio COALAS, pero no es idéntico. COALAS solo excluye lo que el DLE trae en redonda. software, hardware, jet y whisky probablemente están en cursiva en el DLE, y software es el número 11 del top de Lázaro. Además, fans, ring, blog, top, spa y videoclips (nota "DLE?") Arturo las dejó como TP.
- **Ajustes por consistencia (acordados con Arturo):**
  - boutique, amateur(s) y ballets pasan a otro_idioma, igual que vedette.
  - 'Playlist', The Good Wife y Dancing With the Stars son nombre_propio.
  - pop-punk y pick-up son frontera, igual que tie-break.
- **Etiquetas finales:** TP 117, nombre propio 110, cambio de código 28, asimilado 22, adaptado 5, fragmento 5, otro idioma 5, frontera 4, palabra española 4.
- **Precisión final (TP + asimilado):**
  - En bruto 0.463 [0.413, 0.513].
  - Ponderada por tokens 0.546 [0.479, 0.611].
  - Ponderada por tipos 0.235 [0.176, 0.301].
  - Relajada (+ frontera) 0.477.
- **Precisión sin asimilados:** en bruto 0.390 [0.340, 0.440]; por tokens 0.391 [0.314, 0.466]; por tipos 0.219.
- Por celda, principal / sin asimilados:
  - alto-lista 0.786 / 0.429;
  - bajo-lista 0.612 / 0.571;
  - medio-lista 0.612 / 0.469;
  - único-lista 0.653 / 0.592;
  - medio-patrón 0.333;
  - bajo-patrón 0.204;
  - único-patrón 0.122.
  - Los asimilados se concentran en el estrato alto.
- **Densidad corregida final:** 2.16 × 0.546 = **1.18 por mil palabras** [1.03, 1.32]. Sin asimilados es 0.84 [0.68, 1.01].
- **pylazaro contra las etiquetas finales:**
  - pylazaro marca ENG el 78.6 % de los TP, el 31.8 % de los asimilados, el 2.7 % de los nombres propios y el 0 % de los cambios de código.
  - Con TP + asimilado, el acuerdo es 0.830: ambos sí 99, solo nosotros 40, solo pylazaro 11, ninguno 150.
  - Con TP solo, el acuerdo es 0.857: 92 / 25 / 18 / 165.
  - **Hallazgo para el reporte: pylazaro parte en dos los asimilados de Arturo.**
    - Marca ENG meme, hardware, software (2), punks, jet y whisky, es decir, lo que el DLE trae en cursiva o no registra.
    - No marca gays, chat, set(s), rock, pop, coach, chip(s), rap(s), que es lo que el DLE trae en redonda.
    - Es la frontera de asimilación de COALAS, y coincide con la intuición de Arturo solo en parte.
  - Los TP que pylazaro no marca son 25: fans, blog, spa, videoclips y show (formas del DLE), vocabulario deportivo y técnico (bogeys, coaches, touchdowns, quarterback, aquaplaning, antidumping, kilowatt, tracks, unfollow, shampoos, sheriff) y mayúsculas de formato (Startup, Draft, Skate).
  - El recall relativo a pylazaro no cambia: 0.639, alta 0.667 y baja 0.500. Depende de la detección, no de las etiquetas.

### Cifras preliminares (antes de la validación, solo etiquetas de Claude)
- Scripts: `reporte_final/muestra_precision.py` (muestra), `etiquetas_claude.py` (etiquetas y métricas), `correr_pylazaro.py` (corre en `.venv_lazaro`, porque pylazaro exige torch<2.6 y transformers<4.46).
- Re-detección: 12,526 aciertos y 2,526 formas, idéntico a P1/P2; las 12,526 oraciones quedaron ubicadas.
- Muestra: 300 aciertos de 286 formas, semilla 42. Estratos como los de Lázaro: único (1), bajo (2–10), medio (11–100), alto (>100), cruzados con el origen (lista o patrón). En el estrato alto entran las 14 formas, con 2 aciertos cada una; no hay formas de patrón con más de 100 apariciones.
- Etiquetas de Claude: TP 137, nombre propio 107, cambio de código 29, fragmento 9, adaptado 5, otro idioma 5, frontera 4, palabra española 4.
- Criterio de TP: el del avance (grafía original conservada). Las formas que el DLE posiblemente registra en redonda (rock, pop, fan, chip, set, chat, blog, rap…) cuentan como TP, con la nota "DLE?".
- **Precisión estricta:**
  - En bruto 0.457 [0.407, 0.503].
  - Ponderada por tokens 0.536 [0.467, 0.601].
  - Ponderada por tipos 0.221 [0.166, 0.283].
  - Relajada (TP más frontera) 0.470.
  - IC 95 % por bootstrap estratificado.
- Por estrato y origen: alto-lista 0.786; medio-lista 0.592; bajo-lista 0.612; único-lista 0.653; medio-patrón 0.333; bajo-patrón 0.204; único-patrón 0.102.
- **La lista funciona y los patrones casi no:** el error principal son los nombres propios que el filtro de mayúsculas no atrapa, como apellidos y títulos de obras en inglés, seguidos de citas y tuits en inglés.
- Densidad corregida por precisión: 2.16 × 0.536 = **1.16 por mil** [1.01, 1.30]. Lázaro: 2.02 en bruto y 1.76 corregida.
- **Contra pylazaro (BiLSTM-CRF flair-cs, el modelo de Lázaro desde 2022):**
  - Sobre los 300 aciertos, pylazaro marca ENG 110, OTHER 1 y O 189.
  - Acuerdo binario con las etiquetas de Claude: 0.837. Ambos sí 99; solo nosotros 38; solo pylazaro 11; ninguno 152.
  - pylazaro marca ENG el 72.3 % de nuestros TP, el 2.8 % de los nombres propios y el 0 % de los cambios de código, así que coincide con nuestra tipología de errores.
  - De los 38 TP que pylazaro no marca, 18 son formas posiblemente registradas en el DLE (criterio COALAS). Las demás son vocabulario deportivo o técnico que pylazaro no ve: bogeys, coaches, touchdowns, quarterback, aquaplaning, antidumping, tracks, unfollow, shampoos.
  - Los 11 casos en que solo pylazaro marca son 4 de frontera (kick-off, pop-punk, pick-up, tie-break, donde pylazaro toma el span completo), boutique, overol, eShop, Sharing, Playlist, tools-and-guides y ksh.
- **Recall relativo a pylazaro**, sobre 2,000 oraciones al azar (1,000 de alta y 1,000 de baja):
  - pylazaro da 61 spans ENG; el detector cubre 0.639 (alta 0.667 de 51; baja 0.500 de 10).
  - Huecos del léxico: token, hospitality, brandy, kill switch, stories, flag football, queer, hate, premium, bestsellers, carry trade, passed ball, power bank, e-commerce, goggles, pinball, bitcoins.
  - Hay 62 de 105 aciertos del detector que pylazaro no marca: citas en inglés, nombres propios y formas asimiladas.
- Salidas: `muestra_precision.csv` (para que Arturo valide la columna `etiqueta_arturo`), `muestra_precision_pylazaro.csv`, `recall_pylazaro_oraciones.csv`, `recall_pylazaro_spans.csv` y `aciertos_detector.pkl` (de uso local, contiene oraciones).

## Métricas comparables con Lázaro — FINALES (con la validación de Arturo)

| Métrica (todos los aciertos) | Bruto | Corregido | Sin asimilados | Lázaro | Lázaro corr. |
|---|---|---|---|---|---|
| Densidad por mil tokens de spaCy | 1.83 | 1.00 | 0.72 | 2.02 | 1.76 |
| Densidad por mil palabras | 2.16 | 1.18 | 0.84 | — | — |
| Top 10 lemas / apariciones | 0.272 | 0.382 | 0.302 | 0.21 | — |
| Top 100 lemas / apariciones | 0.632 | 0.786 | 0.725 | 0.51 | — |
| Hapax / tipos | 0.734 | 0.523 | 0.545 | 0.587 | 0.536 |
| Aporte de hapax a tokens | 0.139 | 0.040 | 0.054 | 0.02 | — |
| Zipf (rangos 10–5,000) | −0.949 | −1.459 | −1.406 | −1.365 | — |
| P de Baayen | 0.139 | 0.040 | 0.054 | 0.020 | 0.012 |
| C de Herdan | 0.824 | 0.708 | 0.728 | 0.767 | 0.738 |
| β de Heaps (R² 0.988 / 0.972) | 0.838 | 0.733 | 0.761 | 0.655 | 0.611 |
| Tipos por mil tokens de spaCy | 0.347 | 0.076 | 0.071 | 0.069 | — |

- N corregido 6,843 de 12,526; tipos esperados 518 de 2,374.
- **Solo la lista:** densidad 1.33 / 0.91 / 0.62 por mil tokens de spaCy; top 10 0.374; top 100 0.849; hapax 0.280; Zipf −1.737; C 0.653; β 0.647.
- **Por grupo, por mil tokens con puntuación (bruto / corregido / sin asimilados):**
  - alta 3.07 / 1.75 / 1.23;
  - baja 0.67 / 0.29 / 0.23;
  - razón 4.6× / 6.0× / 5.3×. **H2 se sostiene con cualquier criterio.**
- **Por sección (corregido / sin asimilados):**
  - tecnología 2.60 / 1.94;
  - espectáculos 2.40 / 1.60;
  - deportes 1.30 / 0.95;
  - negocios 0.71 / 0.54;
  - internacional 0.45 / 0.36;
  - sociedad 0.23 / 0.18;
  - nacional 0.24 / 0.18;
  - estados 0.26 / 0.20.
  - Los brutos no cambian. El orden coincide con el de Lázaro.
- **Por medio (corregido):**
  - tvazteca 1.61, sdpnoticias 1.36, cronica 1.34, milenio 1.12, heraldo 1.12;
  - elfinanciero 1.11, excelsior 1.11, publimetro 1.03, larazon 0.95, 24horas 0.82;
  - proceso 0.63, aristegui 0.47.
- El top 20 y su cruce con Lázaro (10 en común) no cambian. Las cifras corregidas de cada lema están en `top20_lemas.csv`.

### Versión preliminar (sesión 2, antes de validar)
- Las versiones corregidas usan la precisión por celda (estrato × origen) de `muestra_precision.csv`, con el mismo descuento que hace Lázaro. Se recalculan solas cuando Arturo llena `etiqueta_arturo`.
- Lemas: se pliegan los plurales ingleses (fans → fan) cuando el singular existe. Quedan 2,374 lemas de 2,526 formas.
- Denominadores:
  - 5,801,495 palabras (es el de P2, da 2.16 por mil).
  - 6,653,739 tokens con puntuación (NLTK).
  - 6,838,620 tokens de spaCy (P3), equiparable a Lázaro.
- Salidas: `metricas_lazaro.json`, `densidad_por_seccion.csv`, `densidad_por_medio.csv`, `densidad_por_grupo.csv`, `top20_lemas.csv`.

| Métrica (todos los aciertos) | Bruto | Corregido | Lázaro | Lázaro corr. |
|---|---|---|---|---|
| Densidad por mil tokens de spaCy | 1.83 | 0.98 | 2.02 | 1.76 |
| Densidad por mil palabras | 2.16 | 1.16 | — | — |
| Top 10 lemas / apariciones | 0.272 | 0.388 | 0.21 | — |
| Top 100 lemas / apariciones | 0.632 | 0.789 | 0.51 | — |
| Hapax / tipos | 0.734 | 0.493 | 0.587 | 0.536 |
| Aporte de hapax a tokens | 0.139 | 0.035 | 0.02 | — |
| Zipf (rangos 10–5,000; nosotros 10–2,374) | −0.949 | −1.527 | −1.365 | — |
| P de Baayen | 0.139 | 0.035 | 0.020 | 0.012 |
| C de Herdan | 0.824 | 0.701 | 0.767 | 0.738 |
| β de Heaps (R² 0.988 / 0.970) | 0.838 | 0.728 | 0.655 | 0.611 |
| Tipos por mil tokens de spaCy | 0.347 | 0.070 | 0.069 (primeras apariciones) | — |

- **Solo la lista (alta precisión):** densidad 1.33 por mil tokens de spaCy (corregida 0.89); top 10 0.374; top 100 0.849; hapax/tipos 0.280; Zipf −1.737; P 0.012; C 0.653; β 0.647.
- **Cuidado al interpretar:**
  - P y la proporción de hapax bajan conforme crece N. Lázaro tiene 2 M de préstamos y nosotros 12.5 mil, así que no se comparan directo; C y β dependen menos de N.
  - En bruto la cola de hapax está inflada por el ruido de los patrones (único-patrón tiene precisión 0.10). Al corregir, la forma de la distribución se acerca a la de Lázaro: hapax 0.49 contra 0.54, Zipf −1.53 contra −1.37, β 0.73 contra 0.61.
  - Nuestra concentración es mayor (top 100 = 63–79 % contra 51 %), porque el corpus es chico y de solo 3 meses.
- **La densidad corregida es casi la mitad de la de Lázaro (0.98 contra 1.76).** Además, nuestro TP incluye formas que el DLE ya registra (fan, rock, pop, chip), que Lázaro no cuenta, así que con el criterio de COALAS la diferencia sería todavía mayor.
  - Sin la corrección por recall esto no es concluyente: el detector cubre 0.64 de lo que encuentra pylazaro.
  - Lázaro corrige además por recall y llega a 2.14.
  - Una estimación gruesa (detector ⊂ pylazaro, recall de pylazaro 0.82) da un recall absoluto de ≈ 0.52 y una densidad de ≈ 1.9 por mil. Presentarla como orden de magnitud, no como cifra.
- **Densidad por sección (por mil tokens con puntuación; bruta y corregida) frente a Lázaro:**
  - Tecnología 4.70 / 2.54, Lázaro 5.04.
  - Espectáculos 4.06 / 2.36, Lázaro entre 2.48 y 4.31 (TV, cine, música y famosos).
  - Deportes 2.35 / 1.27, Lázaro 1.61.
  - Negocios 1.33 / 0.70, Lázaro (economía) 1.98.
  - Internacional 1.21 / 0.44, Lázaro 0.70.
  - Nacional 0.50 / 0.23, Lázaro entre 0.59 y 0.66.
  - Sociedad 0.51 / 0.23, Lázaro (salud y ciencia) entre 0.88 y 1.30.
  - Estados 0.50 / 0.26, sin equivalente.
  - **El orden de las secciones coincide con Lázaro:** tecnología arriba, nacional abajo.
- **Por grupo (corregido, por mil tokens con puntuación):** alta 1.72, baja 0.29, razón 5.9× (en bruto 4.6×). **H2 se sostiene y se fortalece**, porque el ruido de los patrones cae sobre todo en baja (citas en inglés y nombres propios de internacional).
- **Densidad corregida por medio:** tvazteca 1.58, sdpnoticias 1.33, cronica 1.32, heraldo 1.10, milenio 1.10, elfinanciero 1.09, excelsior 1.09, publimetro 1.02, larazon 0.94, 24horas 0.80, proceso 0.61, aristegui 0.46. Al corregir, aristegui baja más que proceso (más citas e internacional).
- **Top 20 de lemas:** fan 613, influencer 535, show 510, reality 368, pop 299, rock 282, streaming 214, chip 209, app 190, ring 189, software 149, top 145, chat 141, set 134, post 125, meme 102, podcast 101, ranking 98, country 92 y with 92 (falso positivo).
  - **10 coinciden con el top 20 de Lázaro:** influencer, show, reality, streaming, app, software, top, post, podcast y ranking.
  - Lugar en nuestro corpus de los demás lemas del top de Lázaro: look 29, online 21, marketing 23, smartphone 25, thriller 58, shock 75, casting 106, startup 158; newsletter y prime time no aparecen (prime time es multipalabra y el detector trabaja por token).
  - En México dominan el espectáculo y la música (fan, pop, rock, country, reality); look, que es el primero de Lázaro y típico de la moda, aquí queda en el lugar 29. Ring es boxeo y lucha, y la prensa mexicana tiene más deportes de contacto.

## Cifras finales de P3 y P4 (corpus v2; releídas en la sesión 2)
- **Ojo:** P3 y P4 trabajan con 11,880 apariciones de 2,269 formas. Son menos que las 12,526 de P2 porque spaCy tokeniza distinto, por ejemplo con guiones y apóstrofos. Decirlo en el reporte.
- **P3** (`resultados_p3/resultados_practica3.txt`):
  - Modelo `es_core_news_sm` 3.8.0; 6,838,620 tokens etiquetados en 394.8 s.
  - 96,128 formas y 76,032 lemas (−20.9 %); los verbos se reducen 61.0 %.
  - Sustantivos (NOUN más PROPN) 28.34 %; densidad léxica 0.4586; razón sustantivo/verbo 3.15.
  - Chi² por medios 26,707.6 (gl 121, V de Cramér 0.020); por secciones 41,821.5 (gl 77, V 0.032). Son diferencias significativas pero de efecto pequeño.
  - Tiempo presente: tecnología 68.1 %, sociedad 62.5 % y negocios 58.3 %. Pasado: deportes 46.7 % e internacional 46.3 %.
  - Hipótesis A (NOUN con lema idéntico): 76.4 % contra 69.6 %, razón 1.10×, **refutada**.
  - Hipótesis B (PROPN): 42.5 % contra 20.3 %, razón **2.09×**, G² 2177.3, IC de Wilson [41.6 %, 43.4 %], **sostenida**.
  - Etiquetas de los préstamos: NOUN 47.1 %, PROPN 42.5 %, VERB 6.2 % (*influencer* sale como VERB), ADJ 3.5 %.
  - Señal sin léxico (por mil): alta 38.56 contra baja 46.17. **Se invierte**, porque la señal PROPN capta nombres propios, que abundan en las secciones de baja expectativa.
  - Lemas característicos por G²: deportes (liga, club, gol), espectáculos (película, cantante, influencer), tecnología (apple, dispositivo, iphone, ia). El lematizador inventa «iphonir».
- **P4** (`resultados_p4/resultados_practica4.txt`):
  - 220,542 oraciones; parseo en 385.2 s.
  - Longitud media 28.28 tokens; profundidad 5.49; MDD 2.525; subordinación 0.434.
  - Alta contra baja: longitud 29.79 contra 31.34 (t −9.63); profundidad 5.54 contra 5.83 (t −18.41); MDD 2.579 contra 2.595 (p 0.027); subordinación 0.442 contra 0.451. Las secciones de alta expectativa escriben oraciones algo más cortas y planas.
  - Más complejos: proceso (32.71) y 24horas (32.49). Más simples: publimetro (27.86) y tecnología (27.31).
  - **Integración sintáctica de los préstamos:**
    - Determinante, en todos los marcados: 29.7 % contra 56.1 % (razón 0.53, G² 1766.7).
    - Determinante, en NOUN sin flat ni appos (n = 5,315): **49.0 % [47.6, 50.3] contra 56.1 %**, razón 0.87, G² 50.0.
    - Adjetivo, en todos: 10.9 % contra 24.8 % (G² 1162.2).
    - Adjetivo, en NOUN sin flat ni appos: **19.1 % [18.1, 20.2] contra 24.8 %**, razón 0.77, G² 74.0.
  - Posición: flat 20.93 % contra 0.25 %, porque son fragmentos de nombre propio. Los préstamos aparecen menos como objeto directo (11.8 % contra 23.3 %) y como oblicuo (10.1 % contra 17.6 %).
  - Con el control de nombres propios la diferencia baja mucho, pero sigue siendo significativa: los préstamos llevan menos determinante y menos adjetivo. Esto es la inversión respecto al v1.
- **Figuras disponibles para el reporte:**
  - P2 (`resultados/figuras`): 01 a 10, entre ellas 04_zipf, 05_heaps y 10_anglicismos_h2.
  - P3: 01_distribucion_pos, 06_mapa_calor_perfil, 07_tiempos_verbales, 08_candidatos_morfologia y otras.
  - P4: 04_complejidad_por_grupo, 06_sintaxis_prestamos y otras.
  - P5: 01_proyeccion_documentos, 04_variacion_contextual, 05_prestamo_vs_equivalente, 06_bert_contextual y otras.

## Marco teórico: referencias verificadas (sesión 2, búsqueda web)
- **Haugen, E. (1950).** The analysis of linguistic borrowing. *Language*, 26(2), 210–231.
  - Concibe el préstamo como un proceso, no como un estado.
  - Su tipología: *loanwords* (importación sin sustitución morfémica), *loanblends* (híbridos) y *loanshifts* (sustitución sin importación, que incluyen calcos y préstamos semánticos).
  - Sus datos vienen del noruego de inmigrantes en Estados Unidos.
  - Uso en el proyecto: nuestro objeto son los *loanwords* con importación total; los calcos quedan fuera.
- **Poplack, S., Sankoff, D. y Miller, C. (1988).** The social correlates and linguistic processes of lexical borrowing and assimilation. *Linguistics*, 26(1), 47–104.
  - Estudian anglicismos en el francés de Ottawa-Hull con un corpus grande.
  - Miden la integración por varias vías: fonológica, morfológica, sintáctica y de aceptación en el diccionario.
  - Sostienen que hace falta frecuencia suficiente para ver patrones de uso.
  - Uso en el proyecto: justifica medir la integración morfosintáctica, como en P3 y P4.
- **Poplack, S. y Dion, N. (2012).** Myths and facts about loanword development. *Language Variation and Change*, 24(3), 279–315.
  - Los préstamos esporádicos (*nonce borrowings*) se integran gramaticalmente desde su primera aparición; pocos llegan a hacerse frecuentes y entrar al diccionario.
  - El cambio de código y el préstamo son fenómenos distintos, y uno no es la etapa previa del otro.
  - Uso en el proyecto: por eso las citas y los tuits en inglés son falsos positivos (la etiqueta `cambio_codigo`). COALAS adopta este mismo criterio.
- **Haspelmath, M. (2009).** Lexical borrowing: Concepts and issues. En M. Haspelmath y U. Tadmor (eds.), *Loanwords in the World's Languages: A Comparative Handbook* (pp. 35–54). De Gruyter Mouton.
  - Define *loanword* y distingue entre préstamos culturales y préstamos nucleares.
  - Las pp. 35–54 vienen de una reseña; el inicio en la p. 35 está confirmado en el índice.
- **Gómez Capuz, J.** *Préstamos del español: lengua y sociedad*. Arco/Libros, Cuadernos de lengua española, 74 pp., ISBN 84-7635-570-X.
  - **Fecha dudosa:** la reseña de la Revista de Filología de la ULL (2008) y su ficha dicen 2005; el propio autor la cita como 2004.
  - Recomendación: citar 2005, que respalda el ISBN, o confirmar con Arturo.
  - Contenido: es una obra didáctica, con marco sociolingüístico y una taxonomía de los préstamos según su grado de integración (extranjerismo, préstamo adaptado y calco).
- **Rodríguez González, F. y Lillo Buades, A. (1997).** *Nuevo diccionario de anglicismos*. Gredos (Biblioteca Románica Hispánica), 562 pp., ISBN 84-249-1883-5.
  - Recoge 523 anglicismos según un estudio que lo compara con otros diccionarios.
  - Su sucesor es el *Gran diccionario de anglicismos* (Rodríguez González, 2017).
- **RAE y ASALE (2010).** *Ortografía de la lengua española*. Espasa. Capítulo VI (https://www.rae.es/ortografía/extranjerismos-crudos).
  - Los extranjerismos crudos conservan la grafía y la pronunciación originales y se marcan en cursiva o, en segundo término, entre comillas. En los titulares de prensa se admiten comillas simples.
  - Los adaptados no llevan marca.
  - Uso en el proyecto: esta es la base normativa de nuestra definición ortográfica. Además, la marca gráfica es una señal que el detector todavía no usa, y Lázaro sí la guarda.
  - Los números de página varían entre fuentes; citar el capítulo.
- **Lara, L. F. (dir.).** *Diccionario del español de México* (DEM). El Colegio de México.
  - Edición impresa: 2010, 2 tomos, 1,706 pp.
  - Segunda edición en línea: 2019, en https://dem.colmex.mx, con unas 90,000 acepciones.
  - Uso en el proyecto: es la alternativa mexicana al DLE para decidir la asimilación (*fan*, *rock*, *chip*…). Las formas marcadas "DLE?" en la muestra podrían contrastarse con el DEM.
- **McClelland (2021):** se cita a través de COALAS (ver arriba); no se verificó directamente.
