# Corpus de prensa mexicana — recolección cruda

Paso 1 del proyecto: juntar el texto. **Sin ninguna transformación lingüística.**

## Instalación

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Abre `recolector_prensa_mx.py` y pon tu correo real en la constante `CONTACTO`.

## Uso

```bash
# 1. Ver qué feeds responden hoy (30 segundos). Corre esto SIEMPRE primero.
python recolector_prensa_mx.py check

# 1b. Descubrir feeds y sitemaps en ~20 medios más, sin adivinar URLs.
#     Añade lo que encuentre a tu feeds_validos.json sin borrar lo que ya sirve.
python descubrir_feeds.py --fusionar corpus_prensa_mx/feeds_validos.json \
                          --salida corpus_prensa_mx

# 1c. Para medios que solo tienen sitemap de noticias y no RSS:
python recolector_prensa_mx.py sitemap --objetivo-palabras 150000

# 2a. Un mes hacia atrás de La Jornada. Esto es lo que te da el corpus hoy mismo.
python recolector_prensa_mx.py archivo --desde 2026-08-11 --hasta 2026-09-10

# 2b. O varios medios, solo lo publicado hoy, parando al llegar a la meta.
python recolector_prensa_mx.py rss --objetivo-palabras 120000

# 3. Verificar lo que bajó
jupyter notebook verificar_corpus.ipynb
```

Se puede interrumpir con Ctrl-C y reanudar: `estado.json` recuerda qué URLs ya
bajaron y no las vuelve a pedir.

## Salida

```
corpus_prensa_mx/
├── articulos.jsonl     un objeto JSON por línea (el archivo principal)
├── manifiesto.csv      la misma tabla sin el texto, para inspección rápida
├── texto/<medio>/*.txt un archivo plano UTF-8 por artículo
├── crudo/<medio>/*.html HTML original, por si hay que re-extraer
├── estado.json         control de reanudación
└── log.txt
```

## Para el mes completo con varios medios

Los feeds RSS solo muestran lo reciente (24-48 h). Para acumular un mes de varios
medios hay que correr el modo `rss` a diario:

```bash
# crontab -e   →  todos los días a las 23:00
0 23 * * * cd /ruta/al/proyecto && ./.venv/bin/python recolector_prensa_mx.py rss >> cron.log 2>&1
```

En Windows usa el Programador de tareas con la misma línea.

## Cosas que no debes hacer

- No bajes `--delay` de 1.0 segundos.
- No uses `--ignorar-robots` sin una razón que puedas defender.
- No redistribuyas el texto completo de las notas: publica URLs, metadatos y tus
  anotaciones. El uso para investigación es una cosa; republicar el corpus es otra.
  (La Jornada ofrece sus feeds explícitamente para uso no comercial.)
- No edites `articulos.jsonl` ni `texto/` una vez descargados. Ese es tu dato
  original y debe quedar inmutable; todo procesamiento va a archivos nuevos.
