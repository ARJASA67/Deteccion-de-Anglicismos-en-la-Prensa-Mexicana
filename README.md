# Anglicismos no asimilados en la prensa digital mexicana

Proyecto semestral de **Procesamiento del Lenguaje Natural** · Licenciatura en Ciencia de Datos, UNAM FES Acatlán · Profesor Fernando Soto · Arturo Jaramillo Salmerón · 2026.

Los recursos que existen para detectar anglicismos en español, el corpus COALAS y el Observatorio Lázaro, se construyen sobre prensa de España. Este proyecto arma un corpus propio de prensa mexicana y mide cuántos préstamos del inglés sin adaptar aparecen, dónde se concentran y cómo se comportan en la morfología, la sintaxis y la semántica.

## Corpus

- **12,000 notas** de **12 periódicos nacionales**, 1,000 por periódico, publicadas del 18 de agosto al 17 de noviembre de 2026.
- La mitad de las notas de cada periódico viene de secciones de **alta expectativa** (deportes, espectáculos, negocios, tecnología) y la otra mitad de secciones de **baja expectativa** (nacional, estados, internacional, sociedad).
- Periódicos: 24 Horas, Aristegui Noticias, La Crónica de Hoy, El Financiero, Excélsior, El Heraldo de México, La Razón, Milenio, Proceso, Publimetro, SDP Noticias y TV Azteca Noticias.

## Resultados principales

- Un detector por reglas (`lexico_anglicismos.py`: 1,052 formas y 11 patrones ortográficos) encuentra **12,526 apariciones de 2,526 formas**, 2.16 por mil palabras.
- Una muestra estratificada de 300 aciertos anotada a mano da una **precisión de 0.546** (IC 0.479–0.611). Corregida por esa precisión, la densidad baja a **1.18 por mil palabras**.
- Las secciones de alta expectativa multiplican la densidad por 4.6 en bruto y por 6.0 ya corregida: la hipótesis de la distribución desigual se sostiene con cualquier criterio.
- El orden de las secciones es casi el mismo que en la prensa española, y 10 de los 20 lemas más frecuentes coinciden con los de Lázaro.
- El modelo de Lázaro (`pylazaro`) sobre 60,000 oraciones marca también 1.18 préstamos por mil palabras, unos 1.00 por mil tokens: **la mitad** de lo que el mismo modelo marca en la prensa española.

El detalle está en el reporte final: [`reporte_final/preview/Reporte_Anglicismos.pdf`](reporte_final/preview/Reporte_Anglicismos.pdf).

## Contenido del repositorio

| Ruta | Qué es |
|---|---|
| `recolector_v2.py` | Recolector del corpus v2: sitemaps y RSS, extracción con trafilatura, cuotas por periódico y sección. |
| `verificar_v2.py` | Revisión de cuotas y balance del corpus descargado. |
| `lexico_anglicismos.py` | Detector por reglas: lista de formas y patrones ortográficos. |
| `Practica_1` … `Practica_5` (`.ipynb` y `.pdf`) | Limpieza del corpus, estadística del lenguaje, análisis morfosintáctico, sintáctico y semántico (spaCy, NLTK, gensim, sentence-transformers, BETO). |
| `Practica_0_Motivacion.pdf`, `Avance_Proyecto_Anglicismos.pdf`, `protocolo_anglicismos.docx` | Motivación, avance y protocolo del proyecto. |
| `corpus_prensa_mx_v2/manifiesto.csv` | Las 12,000 notas: id, periódico, sección, grupo, fecha, título, autor, URL y número de palabras. **Sin el texto.** |
| `corpus_prensa_mx_v2/procesado/` | Metadatos por nota, frecuencias, candidatos a anglicismo y las tablas, figuras y salidas de cada práctica. |
| `reporte_final/` | Reporte (`.docx` y `.pdf`), figuras, scripts de análisis, tablas de densidad y métricas, y la especificación (`spec/`) con la que se genera el documento. |
| `presentacion/` | Presentación final como página web con estética de noticiero, más la guía del presentador. |

## Qué no está y por qué

- **El texto de las notas.** Son artículos íntegros con derechos de autor de cada periódico, así que no se redistribuyen. Se publican las URLs y los metadatos en `manifiesto.csv`, y con `recolector_v2.py` se puede volver a descargar el material.
- **Oraciones citadas.** Las muestras de precisión y recall del reporte se publican como `*_sin_texto.csv`: conservan `doc_id`, `n_oracion`, la forma detectada y las etiquetas, pero no la oración. Algunas tablas (`contextos_prestamos.csv`) y las salidas de los cuadernos sí incluyen fragmentos breves como ejemplos.
- **Archivos intermedios pesados.** Los `.pkl` del procesamiento (más de 1.5 GB) y los modelos entrenados de la Práctica 5 (821 MB) no caben en GitHub; se regeneran corriendo los cuadernos.
- **Los artículos de referencia en PDF.** Se citan abajo.

## Cómo reproducirlo

Con Python 3.12:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download es_core_news_sm
python -m spacy download es_core_news_md
```

1. Descargar el corpus con `recolector_v2.py`, que toma las URLs de los sitemaps de archivo de cada periódico, respeta `robots.txt` y deja al menos 1.5 s entre peticiones al mismo sitio. Conviene poner un correo de contacto en la variable de entorno `CORPUS_CONTACTO`, que se agrega al agente de usuario. Los modos van en orden: `pool` (enumera candidatos), `secciones` (reparto por sección), `recolectar --por-medio 1000` (baja las notas) y `resumen` (tabla de equidad). La salida queda en `corpus_prensa_mx_v2/`, que es donde la buscan los cuadernos.
2. Verificar cuotas y balance con `python verificar_v2.py`.
3. Correr los cuadernos en orden, de la Práctica 1 a la 5.
4. Los scripts de `reporte_final/` calculan las métricas y figuras del reporte. `pylazaro` necesita su propio entorno (`requirements_lazaro.txt`), porque usa otra versión de PyTorch.

Las notas en línea cambian o desaparecen, así que una nueva descarga puede no coincidir nota por nota con la original.

`LEEME.md` es la guía de la primera versión del recolector (corpus v1) y se conserva como referencia.

## Presentación

`presentacion/PLN_Noticias.html` es un solo archivo con todo incrustado: se abre en Chrome y funciona sin conexión. Teclas: → y ← para avanzar y retroceder, F pantalla completa, P ventana del presentador, H cintillo, ? ayuda.

- `noticiero.html` es la fuente que se edita; `construir.py` genera `PLN_Noticias.html` incrustando `assets/`.
- `Guia_PLN_Noticias.pdf` es la guía del presentador; su fuente está en `guia_fuente/`.
- Los logos de los periódicos y las bibliotecas son marcas de sus dueños y se usan con fines académicos; sus fuentes están en `assets/logos/FUENTES.md`.

## Referencias principales

- Álvarez-Mellado, E., y Lignos, C. (2022). Detecting Unassimilated Borrowings in Spanish: An Annotated Corpus and Approaches to Modeling. *Proceedings of ACL 2022*, 3868–3888. https://doi.org/10.18653/v1/2022.acl-long.268
- Álvarez-Mellado, E., Espinosa-Anke, L., Gonzalo Arroyo, J., Lignos, C., y Porta Zamorano, J. (2021). Overview of ADoBo 2021: Automatic Detection of Unassimilated Borrowings in the Spanish Press. *Procesamiento del Lenguaje Natural*, 67, 277–285.
- Álvarez-Mellado, E. (2026). Observatorio Lázaro: A self-populating database of anglicism usage in the Spanish press. arXiv:2608.00713v2. https://doi.org/10.48550/arXiv.2608.00713
- Observatorio Lázaro: https://observatoriolazaro.es/

La lista completa está en el reporte final.
