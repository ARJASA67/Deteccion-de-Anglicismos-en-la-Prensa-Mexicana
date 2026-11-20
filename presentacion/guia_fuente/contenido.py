# Contenido de la guía del presentador. Cada sección: (num, nombre, segundos, diapositivas, preguntas)
# Cada diapositiva: (n, título, [puntos], "menciona" o None)

CIFRAS = [
    ("1.18", "anglicismos por mil palabras (1.00 por mil tokens de spaCy)"),
    ("12,000", "notas · 12 periódicos · 5.9 M de palabras · 92 días"),
    ("12,526", "apariciones detectadas en bruto (2.16 por mil)"),
    ("0.546", "precisión del detector [0.479, 0.611]; se esperaba ≈ 0.87"),
    ("110 / 300", "errores por nombre propio en la auditoría"),
    ("6.0×", "alta contra baja expectativa, corregida (H2 pedía 2×)"),
    ("1.00 vs 2.02", "México contra España, mismo modelo, por mil tokens"),
    ("0.89", "Spearman entre tu detector y pylazaro por periódico"),
    ("2.09×", "más probable que un préstamo salga como nombre propio"),
    ("12 de 14", "pares préstamo–equivalente arriba del percentil 99"),
]

SECCIONES = [
("01", "Presentación", 90, [
  (1, "Portada", [
    "Abre en tono de noticiero: «Bienvenidos a esta edición especial de PLN Noticias».",
    "Di tu nombre, la carrera (Ciencia de Datos, UNAM FES Acatlán) y el tema: anglicismos no asimilados en la prensa digital mexicana.",
  ], None),
  (2, "El gancho: 1 de cada 1,000", [
    "<b>1 de cada 1,000</b> palabras publicadas en la prensa mexicana es un anglicismo sin adaptar (1.18 por mil).",
    "Ejemplos: <i>influencer</i>, <i>streaming</i>, <i>reality</i>, <i>playoffs</i>, <i>nearshoring</i>.",
  ], "La cifra no existía: es un resultado del proyecto y se confirma con dos métodos distintos (lo explicas en Resultados)."),
  (3, "El problema", [
    "Los recursos que existen son de España: COALAS, ADoBo, el Observatorio Lázaro y pylazaro.",
    "Usan prensa española y el diccionario de la RAE (DLE) para decidir qué es asimilado.",
    "México, el país con más hispanohablantes, no tiene corpus, detector ni cifras propias. Ese es el vacío.",
  ], None),
  (4, "Objetivos", [
    "General: construir un corpus de prensa mexicana y caracterizar sus anglicismos no asimilados en cuatro niveles: léxico, morfosintáctico, sintáctico y semántico.",
    "Seis específicos: recolectar, limpiar, detectar, medir, firma gramatical y significado.",
  ], "Avisa que al final regresas a cada objetivo para decir si se cumplió."),
  (5, "Hipótesis", [
    "<b>H1:</b> detección automática con precisión cercana a 0.87, la de Lázaro.",
    "<b>H1a</b> firma morfológica (el etiquetador los manda a nombre propio) · <b>H1b</b> se integran como un sustantivo español · <b>H1c</b> quedan cerca de su equivalente.",
    "<b>H2:</b> al menos el doble en alta expectativa (tecnología, espectáculos, deportes, negocios) que en baja (nacional, internacional, estados, sociedad).",
  ], "Quedan como «pendientes»; el marcador se llena en Conclusiones."),
], [
  ("¿Por qué solo los no asimilados y no todos los anglicismos?",
   "Porque los adaptados (<i>hackear</i>, <i>futbol</i>) ya siguen la ortografía del español y no se distinguen por su forma. Los no asimilados conservan la grafía inglesa, así que se pueden detectar y contar de forma automática. Además es el mismo objeto de estudio de Lázaro, lo que permite comparar."),
  ("¿De dónde sale la meta de 0.87?",
   "Es la precisión por tokens que reporta Lázaro sobre la prensa española. Tomarla como referencia permite medir qué tan lejos queda un detector por reglas de un modelo entrenado."),
]),

("02", "Observatorio Lázaro", 120, [
  (6, "Observatorio Lázaro", [
    "Elena Álvarez-Mellado (Universidad Autónoma de Madrid; doctora por la UNED, maestra por Brandeis) creó el observatorio en 2020. Premio Adam Kilgarriff 2022.",
    "Constantine Lignos (Brandeis): coautor de COALAS y codirector de su doctorado.",
    "Cuatro productos: el observatorio (2020), ADoBo (2021), COALAS (2022) y pylazaro, libre con licencia MIT.",
    "1,880,377 artículos desde abril de 2020; revisa 26 medios cada día.",
  ], None),
  (7, "Los 26 medios de Lázaro", [
    "Empezó con 8 medios en abril de 2020; desde septiembre de 2022 revisa 26.",
    "Incluye revistas de moda, música y estilo de vida (Elle, Rolling Stone, Fotogramas), justo donde más anglicismos hay.",
  ], "Tu corpus solo tiene periódicos de información general. Importa cuando compares con España."),
  (8, "Cómo funciona pylazaro", [
    "Flujo: RSS → limpieza → spaCy (oraciones y tokens) → BiLSTM-CRF etiqueta cada token → base de datos.",
    "Esquema BIO: B inicia un préstamo, I lo continúa, O es todo lo demás. Por eso detecta <i>reality show</i> como una sola unidad.",
    "Entrenado con COALAS: 372,701 tokens (231,126 de entrenamiento, 82,578 de desarrollo, 58,997 de prueba), anotados por 9 lingüistas con κ = 0.91.",
  ], None),
  (9, "Métricas del modelo", [
    "En su conjunto de prueba: F1 0.86, precisión 0.90, exhaustividad 0.82.",
    "Buscar en un diccionario da 0.47 y un CRF con rasgos a mano 0.55. El salto viene de leer el contexto.",
  ], "Sus resultados sobre la prensa española los guardas para la sección 13."),
], [
  ("¿Por qué no usaste pylazaro como detector principal?",
   "Porque un objetivo era construir un detector propio y medir el efecto de cada filtro. Además pylazaro está entrenado con prensa española y decide la asimilación con el DLE. Lo usé como instrumento independiente de validación sobre 60,000 oraciones."),
  ("¿Qué significa κ = 0.91?",
   "Es la kappa de acuerdo entre anotadores: cuánto coinciden los lingüistas más allá de lo que coincidirían por azar. 0.91 es un acuerdo casi perfecto, por eso COALAS es una referencia confiable."),
]),

("03", "Marco teórico", 60, [
  (10, "Definición operativa", [
    "Tres condiciones: <b>origen inglés</b> (fuera los galicismos: <i>boutique</i>, <i>ballet</i>), <b>dentro de un texto en español</b> (fuera citas y tuits: cambio de código) y <b>grafía original</b> (fuera los adaptados: <i>hackear</i>, <i>futbol</i>, <i>overol</i>).",
    "Sigues a Poplack y Dion: el préstamo y el cambio de código son fenómenos distintos.",
    "Diferencia con Lázaro: ellos deciden con el DLE; tú con la grafía, porque el DLE está centrado en España.",
  ], None),
  (11, "Qué sí y qué no se busca", [
    "Es la tabla con la que etiquetaste a mano los 300 aciertos de la auditoría.",
    "Los asimilados (<i>chat</i>, <i>rock</i>, <i>set</i>, <i>chip</i>, <i>software</i>) cumplen la definición pero se reportan aparte, porque Lázaro no los cuenta.",
    "No cuentan: adaptados, pasajes en inglés, nombres propios o títulos, préstamos de otras lenguas y palabras españolas que activan una regla (<i>deshacer</i>).",
  ], None),
], [
  ("¿Por qué no usar el diccionario de la RAE para decidir?",
   "Porque el DLE refleja sobre todo el uso de España: una palabra puede estar asimilada en México y no en el DLE, o al revés. El criterio ortográfico se puede verificar y no depende de un país."),
  ("¿Cómo distingues un préstamo de un cambio de código?",
   "El préstamo es una palabra inglesa aislada dentro de una oración en español («la <i>influencer</i> señaló»). El cambio de código es un pasaje completo en inglés, como una cita o un tuit («Something went wrong»). Solo el primero cuenta."),
]),

("04", "Datos", 80, [
  (12, "Los 12 periódicos", [
    "Doce periódicos nacionales de información general, unos formales y otros populares.",
    "Cinco quedaron fuera: El Universal (su robots.txt lo prohíbe), La Jornada y Sin Embargo (verificación antirrobots), El Sol de México y La Prensa (error de acceso).",
    "Se reemplazaron con La Crónica, 24 Horas, Aristegui y TV Azteca.",
  ], None),
  (13, "Cómo se recolectó", [
    "Tres vías, RSS, sitemaps y portadas, porque cada medio expone su contenido distinto (<i>recolector_v2.py</i>).",
    "Cada sección se traduce a 8 secciones comunes; cuota de 500 notas de alta y 500 de baja expectativa por periódico.",
    "trafilatura extrae solo el cuerpo de la nota; se guarda en JSON por líneas con medio, sección y fecha.",
  ], "Se respetó el robots.txt de cada sitio, con pausa entre peticiones y un agente con correo de contacto."),
  (14, "El corpus en cifras", [
    "12,000 notas, 5,928,859 tokens (≈ 5.9 millones), 92 días (18 ago – 17 nov 2026), 103,899 formas distintas.",
    "Igualar notas no iguala palabras: una nota de Proceso tiene 592 palabras y una de SDP 383. Por eso todo se compara en densidades por mil palabras.",
  ], None),
], [
  ("¿Por qué cuotas iguales por periódico y por grupo de secciones?",
   "Para que ni el tamaño del medio ni su tema dominante se cuelen en las comparaciones. Así una diferencia entre secciones o periódicos no es un efecto de cuántas notas aporta cada uno."),
  ("¿Tres meses son suficientes?",
   "Para medir densidades sí: son casi 6 millones de palabras. La limitación es la estacionalidad: temas como huracanes o béisbol pesan más de lo normal, y lo reconozco en Limitaciones."),
]),

("05", "Materiales", 30, [
  (15, "Bibliotecas", [
    "Todo es código abierto, en Python 3.12; cada biblioteca cubre una etapa.",
    "trafilatura y feedparser/requests recolectan; pandas, NumPy y NLTK cuentan; spaCy etiqueta; gensim, BETO (transformers) y sentence-transformers dan vectores; scikit-learn clasifica; matplotlib grafica.",
    "pylazaro vive en un entorno virtual aparte porque sus versiones de torch chocan con las de BETO.",
  ], None),
], [
  ("¿Qué es BETO?",
   "Un modelo tipo BERT entrenado con texto en español (Universidad de Chile). Aquí se usó para la prueba de sustitución: ocultar el préstamo y ver qué palabra propone."),
  ("¿Para qué usaste la regresión logística?",
   "Con validación cruzada de cinco particiones, predice el grupo, el periódico y la sección de cada nota a partir del promedio de sus vectores. Se reporta la ganancia sobre el azar, no la exactitud bruta."),
]),

("06", "Limpieza del corpus", 40, [
  (16, "Tres versiones de cada nota", [
    "<i>texto_crudo</i> (tal como sale), <i>texto_norm</i> para el detector (conserva mayúsculas y tildes) y <i>texto_limpio</i> para conteos (minúsculas, sin puntuación).",
    "La limpieza quita solo el 0.88% de los caracteres y no descarta ninguna nota.",
    "Se aprenden 18,913 nombres propios del corpus: formas con mayúscula en al menos 80% de sus apariciones. Quitar palabras vacías reduce 44.5% de los tokens.",
  ], "Ningún anglicismo lleva tilde: conservar acentos da el filtro más barato."),
], [
  ("¿Por qué no un solo texto limpio?",
   "Porque cada uso necesita algo distinto. Si bajas todo a minúsculas pierdes la diferencia entre nombre propio y préstamo; si quitas acentos pierdes el filtro de tildes. Los conteos, en cambio, sí necesitan minúsculas y sin puntuación."),
  ("¿Cómo aprendes los nombres propios?",
   "Una forma que aparece con mayúscula inicial en al menos el 80% de sus apariciones se considera nombre propio; salieron 18,913. El costo es que también atrapa préstamos que casi siempre van con mayúscula, como <i>vip</i>, <i>tour</i> o <i>ceo</i>."),
]),

("07", "Reglas del detector", 100, [
  (17, "El detector, paso a paso", [
    "Es una cascada y el orden importa: cada filtro descarta antes de que el siguiente vea la palabra.",
    "Orden: (1) menos de 3 letras, tilde o ñ; (2) adaptado, nombre propio, URL o marca; (3) prefijo culto fuera de la lista; (4) lista de 1,052 formas; (5) 11 reglas.",
    "De 41,463 candidatos quedan 12,526: 9,114 por la lista y 3,412 por las reglas. Solo el filtro de nombres propios descarta el 56%.",
  ], None),
  (18, "Las 11 reglas ortográficas", [
    "Secuencias que el español no forma solo: sh (683), -ing (597), w inicial (563), ck (500), oo (321), tt (301), ff (159), ss final (105), ght (88), w final (84), kn inicial (11).",
    "Las cuatro primeras aportan casi todo; juntas suman 3,412 aciertos.",
  ], "Descartaste tres reglas más (-y, ee y ph) porque capturaban <i>hay</i>, <i>leer</i> o nombres propios."),
  (19, "Qué encuentra cada mecanismo", [
    "La lista (1,052 formas en 6 dominios) capta los préstamos que ya circulan: 9,114 aciertos.",
    "Las reglas encuentran los nuevos: <i>nearshoring</i> aparece 33 veces en negocios y no estaba en la lista; también <i>fracking</i>, <i>blockchain</i>, <i>cashback</i>.",
  ], "<i>Smishing</i> y <i>scraping</i> vienen de seguridad informática."),
], [
  ("¿Por qué reglas y no un modelo de aprendizaje?",
   "No existe un corpus mexicano anotado para entrenar. Las reglas permiten construir el detector desde cero, entender qué aporta cada filtro y producir el primer material de evaluación. El costo se ve en la precisión, 0.546."),
  ("¿Por qué importa el orden de la cascada?",
   "Porque una palabra descartada en un filtro ya no llega a los siguientes. El filtro de nombres propios, que descarta el 56%, es el que más quita ruido y también el que más préstamos reales se lleva."),
]),

("08", "Análisis léxico", 85, [
  (20, "Dunning, Baayen y Herdan", [
    "<b>G² de Dunning:</b> compara frecuencias observadas contra esperadas y funciona con frecuencias bajas. Alta contra baja: 5,600.6 contra un umbral de 3.84.",
    "<b>P de Baayen:</b> hapax entre todas las apariciones; mide si la clase sigue abierta. 0.040 corregida (0.139 en bruto).",
    "<b>C de Herdan:</b> log V / log N, riqueza léxica que no depende del tamaño. Préstamos 0.708 corregida; periódicos entre 0.784 y 0.802.",
  ], "Como Herdan casi no cambia entre periódicos, la riqueza léxica no explica la densidad de préstamos."),
  (21, "El corpus como texto natural", [
    "Zipf con pendiente −1.06 (teórica −1) y Heaps β = 0.491 (típico en prensa: 0.4 a 0.6).",
    "El 38.1% del vocabulario aparece una sola vez; 171 formas cubren la mitad del texto.",
    "Entropía de 10.59 bits sin contexto y 6.69 con la palabra previa: el contexto quita 3.9 bits.",
  ], None),
  (22, "Densidad por sección", [
    "En bruto: 12,526 apariciones de 2,526 formas, 2.16 por mil palabras.",
    "Tecnología 5.35, espectáculos 4.67, deportes 2.70, negocios 1.53… estados apenas 0.57, casi diez veces menos.",
    "Alta contra baja: 4.63 veces (intervalo 4.22–5.06). Aclara que todavía es en bruto.",
  ], None),
], [
  ("¿Por qué G² y no ji cuadrada?",
   "Dunning mostró que la razón de verosimilitud se comporta mejor con frecuencias bajas, que es justo el caso de los préstamos. Con 3.84 como umbral (p = 0.05, un grado de libertad), 5,600 es una diferencia indudable."),
  ("¿Qué te dice la P de Baayen?",
   "La proporción de hapax entre todas las apariciones: si es alta, siguen entrando palabras nuevas. Corregida queda en 0.040 contra 0.139 en bruto, porque la corrección quita errores del detector, que suelen ser formas raras."),
]),

("09", "Análisis morfosintáctico", 40, [
  (23, "Firma morfológica", [
    "spaCy etiqueta como nombre propio (PROPN) al 42.5% de los préstamos contra 20.3% del resto: 2.09 veces más (G² = 2,177.3).",
    "<i>app</i> es PROPN en 97.4% de sus 155 apariciones; <i>influencer</i> sale como verbo (infinitivo en -er) y <i>gamer</i> como adjetivo.",
    "La otra firma, el lema idéntico, no distingue nada (1.10 veces).",
  ], None),
], [
  ("¿Por qué se equivoca el etiquetador?",
   "No conoce estas palabras y decide por su forma: lo raro o con mayúscula lo empuja a nombre propio y la terminación -er a verbo. Ese error sistemático es justo la «firma»: el préstamo deja huella en la morfología."),
  ("¿Qué es el lema idéntico?",
   "Que el lematizador devuelva la palabra sin cambios. Se esperaba que pasara más con los préstamos, pero ocurre casi igual que con el resto (1.10 veces), así que no sirve como señal."),
]),

("10", "Análisis sintáctico", 40, [
  (24, "Integración sintáctica", [
    "Sí se integra: toma artículo y concuerda en género («la <i>influencer</i> señaló»).",
    "Contra sustantivos españoles de frecuencia parecida lleva menos determinante (49.0% vs 56.1%), menos adjetivo (19.1% vs 24.8%) y es menos veces objeto directo (11.8% vs 23.3%).",
    "Con 11,880 apariciones la diferencia es significativa: se integra, pero un poco menos.",
  ], "Es lo esperable de palabras que todavía están entrando."),
], [
  ("¿Por qué comparar con sustantivos de frecuencia parecida?",
   "Porque la frecuencia cambia el comportamiento sintáctico. Emparejar por frecuencia evita que la diferencia se deba solo a que los préstamos son palabras raras."),
  ("Si se integra, ¿por qué H1b se refuta?",
   "Porque H1b decía que se integra <i>igual</i> que un sustantivo español, y no es así: aparece en menos posiciones. Se integra, pero un poco menos."),
]),

("11", "Análisis semántico", 60, [
  (25, "Préstamo y equivalente (Word2Vec)", [
    "Word2Vec entrenado con el propio corpus: un par al azar tiene coseno mediano de 0.167; <i>app</i>–aplicación 0.720, <i>fans</i>–aficionados 0.698, <i>show</i>–espectáculo 0.682.",
    "12 de 14 pares quedan arriba del percentil 99 del azar. Fallan <i>look</i> y <i>software</i>: no significan lo mismo que imagen o programa.",
    "Además la sección de una nota se adivina con 0.50 de ganancia sobre el azar y el periódico con 0.17.",
  ], None),
  (26, "BETO: prueba de sustitución", [
    "Se oculta el préstamo con [MASK] en 40 contextos y se ve si BETO propone el equivalente.",
    "<i>podcast</i> → programa 77.5% · <i>app</i> → aplicación 60% · <i>streaming</i> → transmisión 5% · <i>influencer</i> → famoso 0%.",
    "Para <i>influencer</i> propone cantante, joven o actriz: es una profesión, no un sinónimo de famoso.",
  ], None),
], [
  ("¿Por qué usar Word2Vec y además BETO?",
   "Miden cosas distintas. Word2Vec da un vector fijo por palabra a partir del corpus y sirve para comparar pares. BETO lee el contexto de cada oración y muestra qué palabra española encajaría en ese lugar."),
  ("¿Qué significa que <i>streaming</i> casi nunca se sustituya por transmisión?",
   "Que en el uso real el préstamo no siempre equivale a la palabra española. Hay préstamos con equivalente claro (<i>app</i>, <i>podcast</i>) y otros que cubren un hueco (<i>influencer</i>)."),
]),

("12", "Resultados", 140, [
  (27, "Precisión del detector", [
    "Auditoría manual de 300 aciertos estratificados, con el mismo diseño que Lázaro.",
    "139 cumplen la definición (117 anglicismos + 22 asimilados). Errores: nombre propio 110, cambio de código 28, otros 23.",
    "Precisión ponderada por tokens: <b>0.546</b> [0.479, 0.611], lejos del 0.87 esperado.",
  ], None),
  (28, "Las 20 palabras más detectadas", [
    "Arriba: <i>fan</i> (613), <i>influencer</i> (535), <i>show</i> (510), <i>reality</i> (368), todas de espectáculos.",
    "Asimiladas (en gris): <i>pop</i>, <i>rock</i>, <i>chip</i>, <i>chat</i>, <i>set</i>, <i>meme</i>, <i>software</i>.",
    "Errores: <i>post</i> (casi siempre «Washington Post») y <i>with</i> (tuits en inglés).",
  ], None),
  (29, "Fe de erratas", [
    "Precisión por mecanismo: lista 0.65; -ing 0.33, ck 0.26, sh 0.19, w inicial 0.12, tt 0.08, oo 0.",
    "<i>deshacer</i> cae en sh por el prefijo des-; <i>with</i> (92) viene de tuits; <i>saffir</i> (31) de la escala de huracanes; <i>data</i> (17) del verbo datar.",
    "El filtro de nombres propios se come préstamos reales: <i>vip</i> (398), <i>tour</i> (363), <i>ceo</i> (210).",
  ], None),
  (30, "Densidad corregida", [
    "Aplicando a cada aparición la precisión de su estrato, la densidad baja de 2.16 a <b>1.18</b> por mil palabras.",
    "pylazaro sobre 60,000 oraciones da 1.18 [1.12, 1.24].",
    "Dos instrumentos que no comparten nada llegan a la misma cifra: eso valida la corrección. De aquí sale el «1 de cada 1,000».",
  ], None),
  (31, "H2: el tema manda", [
    "H2 pedía al menos 2×: en bruto 4.6×, corregida 6.0× (1.75 contra 0.29 por mil tokens) y según pylazaro 5.71× (5.05–6.53).",
    "Corregir la fortaleció: en baja expectativa solo el 26% de los aciertos son préstamos, contra 52% en alta.",
  ], "Esperabas que la corrección debilitara la diferencia y pasó lo contrario."),
], [
  ("¿Cómo se corrige la densidad?",
   "Cada aparición se pondera con la precisión que tuvo su estrato en la auditoría manual; así se descuenta el ruido esperado. El resultado, 1.18 por mil palabras, coincide con lo que da pylazaro."),
  ("Con 0.546 de precisión, ¿por qué confiar en tus cifras?",
   "Porque no reporto la cifra en bruto: la corrijo con la auditoría y valido la corrección con un instrumento independiente que da exactamente lo mismo. Además H2 se sostiene con los tres criterios."),
]),

("13", "Lázaro contra este trabajo", 100, [
  (32, "Comparación punto por punto", [
    "Precisión por tokens: 0.546 contra 0.87. Se explica por los nombres propios: 37% de tu muestra contra 5% de la suya (su error principal es el idioma equivocado, 79 de 1,000).",
    "La lista sola tiene 0.65, cerca de su 0.68 en bruto. Exhaustividad ≈ 0.59 (estimada) contra 0.82.",
    "Ya corregida, la distribución se parece: 52.3% de hapax contra 53.6%; 10 de las 20 palabras más frecuentes coinciden.",
  ], "Un modelo secuencial ve el contexto; las reglas solo ven la palabra."),
  (33, "pylazaro sobre el corpus mexicano", [
    "1,911 segmentos en 60,000 oraciones. Tu detector cubre el 71.9% de ellos y pylazaro confirma el 41.4% de tus aciertos.",
    "627 tipos; 399 aparecen una sola vez.",
    "Te faltó vocabulario de videojuegos y tecnología (<i>gameplay</i> 29, <i>premium</i> 17, <i>chance</i> 15, <i>chatbot</i> 10) y préstamos de varias palabras (13.6%): <i>reality show</i>, <i>hip hop</i>, <i>power bank</i>.",
  ], None),
  (34, "México contra España", [
    "Con el mismo modelo: México 1.00 por mil tokens, España 2.02.",
    "Sección por sección, México queda entre 0.41 y 0.66 veces el valor español.",
    "Reserva: el modelo está entrenado con prensa española y puede perder exhaustividad con vocabulario mexicano.",
  ], "1.00 por mil tokens de spaCy es lo mismo que 1.18 por mil palabras: cambia la unidad, no el resultado."),
], [
  ("¿Es justa la comparación si Lázaro incluye revistas?",
   "Por eso se compara con el mismo modelo en los dos corpus y sección por sección. Aun así, en cada sección comparable México queda entre 0.41 y 0.66 del valor español."),
  ("¿Por qué aquí México da 1.00 y antes 1.18?",
   "Es la misma densidad en otra unidad: 1.18 por mil palabras equivale a 1.00 por mil tokens de spaCy, que es la unidad del modelo de Lázaro. Se usa para comparar con España en los mismos términos."),
]),

("14", "Periódicos mexicanos", 55, [
  (35, "El pronóstico por periódico", [
    "Densidad corregida: TV Azteca 1.61, SDP 1.36, La Crónica 1.34… Proceso 0.63, Aristegui 0.47.",
    "Arriba, medios con mucha televisión y espectáculos; abajo, análisis político.",
    "pylazaro ordena casi igual (Spearman 0.89). Del primero al último hay 3.4×; entre secciones, 6.0×.",
  ], "El tema pesa más que el medio, pero el medio no es neutral."),
  (36, "La palabra de cada periódico", [
    "Núcleo común a los doce: <i>show</i>, <i>fans</i>, <i>influencer</i>, <i>pop</i>, <i>reality</i>. Lo que distingue a cada uno está en la orilla.",
    "Excélsior: <i>trading</i> (plataformas de inversión); La Crónica: <i>rock</i> (cobertura musical); TV Azteca: <i>fans</i> (124).",
    "En los medios con menos préstamos pesan los errores: <i>post</i> en Proceso, <i>with</i> en Aristegui, <i>data</i> en 24 Horas.",
  ], None),
], [
  ("Si hay cuotas por sección, ¿por qué difieren los periódicos?",
   "Porque dentro de la misma sección cada medio cubre temas distintos y con otro registro: TV Azteca y SDP cubren mucha televisión y espectáculos; Proceso y Aristegui, política. Las cuotas controlan el tema general, no el estilo."),
  ("¿Qué significa un Spearman de 0.89?",
   "Que tu detector corregido y pylazaro ordenan a los doce periódicos casi igual (es una correlación de rangos). Aunque las cifras exactas difieran, la conclusión sobre qué medio usa más préstamos es robusta."),
]),

("15", "Limitaciones y discusión", 70, [
  (37, "Limitaciones", [
    "La exhaustividad (≈ 0.59) se estima contra pylazaro, no contra una anotación humana; supone que pylazaro funciona igual en México.",
    "Un solo anotador, sin acuerdo entre anotadores (Lázaro reporta κ = 0.91). El texto limpio no conserva cursivas ni comillas.",
    "Palabra por palabra: no ve <i>prime time</i>, <i>kill switch</i> ni <i>power bank</i>. Tres meses exageran lo estacional: <i>saffir</i>, <i>outs</i>, <i>playoffs</i>.",
  ], None),
  (38, "Qué falló y cómo mejorarlo", [
    "Nombres propios (110 de 300) → filtro con reconocimiento de entidades. Es la mejora con más efecto.",
    "Reglas (12% a 33%) → validar cada acierto con su contexto. Lista con huecos (<i>gameplay</i>, <i>premium</i>) → ampliarla con lo que encuentra pylazaro.",
    "Varias palabras (13.6%) → un modelo secuencial. Anotación → segundo anotador y medir κ.",
  ], None),
], [
  ("¿Qué cambiarías primero?",
   "El filtro de nombres propios, por uno con reconocimiento de entidades (NER). Son el 37% de la muestra y además se comen préstamos reales como <i>vip</i>, <i>tour</i> y <i>ceo</i>."),
  ("¿Por qué importan las cursivas y las comillas?",
   "En prensa son las marcas tipográficas típicas de un extranjerismo. Al perderlas en la extracción se pierde una pista que ayudaría a separar préstamos de nombres propios."),
]),

("16", "Conclusiones", 75, [
  (39, "El marcador final", [
    "<b>H1 parcial:</b> 0.546; la lista sola 0.61–0.79. La lista sirve, las reglas no.",
    "<b>H1a en parte:</b> PROPN 2.09×, el lema idéntico no. <b>H1b se refuta:</b> determinante 49.0% contra 56.1%.",
    "<b>H1c se cumple:</b> 12 de 14 pares. <b>H2 se cumple</b> con los tres criterios: 4.6×, 6.0×, 5.71×.",
  ], "Los seis objetivos se cumplen; el quinto (firma gramatical), en parte."),
  (40, "Lo que deja el proyecto", [
    "12,000 notas balanceadas, 300 aciertos validados a mano y 60,000 oraciones procesadas con pylazaro.",
    "Hasta donde sabes, el primer material de evaluación de anglicismos para la prensa mexicana.",
    "México usa alrededor de la mitad de anglicismos que España.",
  ], "Un detector por reglas sirve para empezar; para un observatorio hace falta un modelo que lea el contexto."),
], [
  ("¿Cuál es el aporte principal?",
   "Un corpus mexicano balanceado con auditoría manual y comparación directa con Lázaro. De ahí salen una cifra validada (1.18 por mil palabras) y la respuesta de que México usa la mitad que España."),
  ("¿Qué sigue?",
   "Anotar datos mexicanos con un segundo anotador, entrenar o ajustar un modelo secuencial con ellos y, con eso, montar un observatorio continuo para México."),
]),

("—", "Cierre", 15, [
  (41, "Gracias · ¿Preguntas?", [
    "«Con esto cierro la emisión. Muchas gracias». Abre la ronda de preguntas.",
  ], None),
], []),
]
