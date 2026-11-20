#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
recolector_v2.py
================
Segunda recolección del corpus de prensa mexicana: 12 periódicos generalistas,
el MISMO número de notas por periódico y, dentro de cada uno, MITAD de secciones
de alta expectativa de anglicismos y MITAD de baja expectativa.

Diseño
------
- Ventana fija: 18 de agosto a 17 de noviembre de 2026 (tres meses, sincrónico).
- Fuente de URLs: el sitemap de archivo de cada medio (mensual, diario o
  paginado). No se usa RSS porque solo alcanza lo reciente.
- Cada URL se clasifica por su sección (tomada de la ruta) en un subtema
  canónico. Los subtemas usan los mismos nombres que la Práctica 1 reconoce en
  SECCIONES_ALTA / SECCIONES_BAJA:
      alta: tecnologia, espectaculos, deportes, negocios
      baja: nacional, internacional, estados, sociedad
  Las secciones que no caen en ninguno (opinión, clima, horóscopos, estilo de
  vida, etc.) no se muestrean.
- Dentro de cada grupo se toma por turnos de cada subtema (round-robin) en un
  orden aleatorio con semilla fija, así el subtema que se agota cede su cupo a
  los demás sin romper el 50/50 entre grupos.
- Filtros de calidad: 150 a 4,000 palabras, fecha dentro de la ventana, sin
  notas de agencia (AP, EFE, AFP, Reuters, Bloomberg...), sin duplicados de
  texto entre medios, sin notas plantilla (clima, Hoy No Circula, lotería,
  "quién gana hoy", tipo de cambio, en vivo).
- Respeta robots.txt (y su Crawl-delay), se identifica con agente de usuario
  propio y deja >= 1.5 s entre peticiones al mismo medio. Los 12 medios se
  recorren en paralelo, un hilo por medio, así ningún servidor recibe más
  de una petición a la vez.

Correo de contacto
------------------
El agente de usuario lleva el correo que pongas en la variable de entorno
CORPUS_CONTACTO. En PowerShell:
    $env:CORPUS_CONTACTO = "tu_correo@dominio"

Uso
---
    python recolector_v2.py pool                  # 1. enumera candidatos (sitemaps)
    python recolector_v2.py secciones             # 2. muestra el reparto por sección
    python recolector_v2.py recolectar --por-medio 300   # 3. baja las notas
    python recolector_v2.py resumen               # 4. tabla de equidad

Se puede interrumpir con Ctrl-C y reanudar: lo ya aceptado o descartado no se
vuelve a pedir. Subir --por-medio después continúa donde se quedó.

Salida (misma forma que corpus_prensa_mx, más columnas):
    corpus_prensa_mx_v2/
      articulos.jsonl, manifiesto.csv, texto/<medio>/<id>.txt,
      crudo/<medio>/<id>.html.gz, candidatos/<medio>.csv, estado.json, log.txt
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import os
import random
import re
import sys
import threading
import time
import unicodedata
import urllib.robotparser as robotparser
import warnings
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

import requests
import trafilatura
from bs4 import BeautifulSoup

warnings.filterwarnings("ignore")
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# --------------------------------------------------------------------------
# CONFIGURACIÓN GENERAL
# --------------------------------------------------------------------------

CONTACTO = os.environ.get("CORPUS_CONTACTO", "").strip()
USER_AGENT = ("CorpusPrensaMX/2.0 (investigacion academica, UNAM FES Acatlan"
              + (f"; {CONTACTO}" if CONTACTO else "") + ")")

DESDE = dt.date(2026, 8, 18)
HASTA = dt.date(2026, 11, 17)
SEMILLA = 7

MIN_PALABRAS = 150
MAX_PALABRAS = 4000

RAIZ_DEF = Path(__file__).resolve().parent / "corpus_prensa_mx_v2"

SUBTEMAS = {
    "alta": ["tecnologia", "espectaculos", "deportes", "negocios"],
    "baja": ["nacional", "internacional", "estados", "sociedad"],
}
GRUPO_DE = {s: g for g, ss in SUBTEMAS.items() for s in ss}

# Notas plantilla o que no son prosa periodística. Se descartan por URL.
PLANTILLA = re.compile(
    r"(clima|pronostico-del-tiempo|hoy-no-circula|horoscopo|loteria|melate|"
    r"chispazo|tris-|resultados-del-sorteo|quien-gana-hoy|tipo-de-cambio|"
    r"precio-del-dolar|wall-street-hoy|bmv-hoy|en-vivo|minuto-a-minuto|"
    r"envivo|live-|transmision-en-vivo|donde-ver|a-que-hora-|"
    r"cartelera|programacion-|crucigrama|sudoku|galeria|fotogaleria|"
    r"oracion-|temblor-hoy|sismos?-hoy|alerta-amber|tipo-cambio|pronostico|"
    r"precio-de-la-gasolina|calendario-de-pagos|"
    r"video-|videos/|podcast|/fotos/|/opinion/|/columnas?/|/plumas/)", re.I)

AGENCIA_AUTOR = re.compile(
    r"\b(AP|EFE|AFP|Reuters|Europa Press|Bloomberg|Xinhua|Sputnik|DPA|ANSA|"
    r"Notimex|Agencias?|The New York Times|The Washington Post|"
    r"Associated Press|Prensa Latina)\b", re.I)
AGENCIA_TEXTO = re.compile(
    r"^.{0,120}?\((AP|EFE|AFP|Reuters|Europa Press|Xinhua|Sputnik|DPA|ANSA)\)",
    re.S)
AGENCIA_RUTA = re.compile(r"/(bloomberg|agencias?|afp|efe|ap-news|reuters)/", re.I)

# --------------------------------------------------------------------------
# LOS 12 PERIÓDICOS
# --------------------------------------------------------------------------
# tipo de sitemap:
#   mensual  -> plantilla con {Y} {m}
#   diario   -> plantilla con {fecha} (YYYY-MM-DD)
#   paginado -> plantilla con {n} (offset de 100 en 100)
#   wp       -> plantilla con {n} (post-sitemapN, N=1 es lo más reciente)
#
# secciones: clave de ruta -> subtema canónico. Se busca primero la clave de
# dos niveles ("nacional/politica") y luego la de uno ("nacional").

MEDIOS: dict[str, dict] = {
    "milenio": {
        "nombre": "Milenio",
        "dominio": "milenio.com",
        "tipo": "mensual",
        "sitemap": "https://www.milenio.com/sitemap/articles/sitemap-articles-{Y}-{m}.xml",
        "actual": "https://www.milenio.com/sitemap/articles/sitemap-articles-current.xml",
        "secciones": {
            "tecnologia": "tecnologia", "videojuegos": "tecnologia",
            "espectaculos": "espectaculos",
            "deportes": "deportes", "futbol": "deportes",
            "futbol-internacional": "deportes", "liga-mx": "deportes",
            "beisbol": "deportes", "motor": "deportes",
            "negocios": "negocios",
            "politica": "nacional", "internacional": "internacional",
            "estados": "estados", "comunidad": "estados", "policia": "sociedad",
            "ciencia-y-salud": "sociedad", "sociedad": "sociedad",
        },
    },
    "excelsior": {
        "nombre": "Excélsior",
        "dominio": "excelsior.com.mx",
        "tipo": "mensual",
        "sitemap": "https://www.excelsior.com.mx/sitemap-noticias-{Y}{m}.xml.gz",
        "secciones": {
            "hacker": "tecnologia", "tecnologia": "tecnologia",
            "funcion": "espectaculos", "espectaculos": "espectaculos",
            "adrenalina": "deportes", "deportes": "deportes",
            "dinero": "negocios", "finanzas": "negocios", "economia": "negocios",
            "nacional": "nacional", "politica": "nacional",
            "global": "internacional", "internacional": "internacional",
            "comunidad": "estados", "estados": "estados",
            "ciudad-de-mexico": "estados", "estado-de-mexico": "estados",
            "seguridad": "sociedad",
            "salud": "sociedad", "sociedad": "sociedad", "educacion": "sociedad",
        },
    },
    "elfinanciero": {
        "nombre": "El Financiero",
        "dominio": "elfinanciero.com.mx",
        "tipo": "diario",
        "sitemap": "https://www.elfinanciero.com.mx/arc/outboundfeeds/sitemap2/{fecha}/?outputType=xml",
        "alterno": "https://www.elfinanciero.com.mx/arc/outboundfeeds/sitemap/{fecha}/?outputType=xml",
        "secciones": {
            "tech": "tecnologia", "entretenimiento": "espectaculos",
            "espectaculos": "espectaculos",
            "deportes": "deportes", "empresas": "negocios",
            "economia": "negocios", "mercados": "negocios",
            "mis-finanzas": "negocios", "nacional": "nacional",
            "mundo": "internacional", "estados": "estados", "cdmx": "estados",
            "edomex": "estados", "monterrey": "estados", "salud": "sociedad",
        },
    },
    "heraldo": {
        "nombre": "El Heraldo de México",
        "dominio": "heraldodemexico.com.mx",
        "tipo": "mensual",
        "sitemap": "https://heraldodemexico.com.mx/sitemaps/articles/{Y}-{m}.xml",
        "secciones": {
            "tecnologia": "tecnologia", "espectaculos": "espectaculos",
            "deportes": "deportes", "economia": "negocios",
            "nacional": "nacional", "mundo": "internacional",
            "estados": "estados", "cdmx": "estados", "edomex": "estados",
            "policia": "sociedad", "salud": "sociedad",
        },
    },
    "larazon": {
        "nombre": "La Razón",
        "dominio": "razon.com.mx",
        "tipo": "diario",
        "sitemap": "https://www.razon.com.mx/arc/outboundfeeds/sitemap/{fecha}/?outputType=xml",
        "secciones": {
            "tecnologia": "tecnologia", "ciencia": "tecnologia",
            "entretenimiento": "espectaculos", "deportes": "deportes",
            "negocios": "negocios", "mexico": "nacional",
            "mundo": "internacional", "estados": "estados",
            "ciudad": "estados", "salud": "sociedad",
        },
    },
    "proceso": {
        "nombre": "Proceso",
        "dominio": "proceso.com.mx",
        "tipo": "mensual",
        "sitemap": "https://www.proceso.com.mx/sitemaps/articles/{Y}-{m}.xml",
        "secciones": {
            "ciencia-tecnologia": "tecnologia", "ciencia-y-tecnologia": "tecnologia",
            # Proceso no tiene sección de espectáculos: la cubre "cultura".
            "cultura/espectaculos": "espectaculos", "espectaculos": "espectaculos",
            "cultura": "espectaculos",
            "deportes": "deportes", "economia": "negocios",
            "nacional/politica": "nacional", "nacional": "nacional",
            "internacional": "internacional",
            "nacional/estados": "estados", "nacional/cdmx": "estados",
            "nacional/seguridad": "sociedad", "nacional/salud": "sociedad",
            "nacional/educacion": "sociedad",
        },
    },
    "publimetro": {
        "nombre": "Publimetro",
        "dominio": "publimetro.com.mx",
        "tipo": "diario",
        "sitemap": "https://www.publimetro.com.mx/arc/outboundfeeds/sitemap/{fecha}/?outputType=xml",
        "secciones": {
            "tecnologia": "tecnologia", "entretenimiento": "espectaculos",
            "deportes": "deportes", "economia": "negocios",
            "noticias": "nacional", "nacional": "nacional",
            "mundo": "internacional",
            "puebla": "estados", "guanajuato": "estados", "jalisco": "estados",
            "nuevo-leon": "estados", "cdmx": "estados", "queretaro": "estados",
            "estado-de-mexico": "estados",
        },
    },
    "sdpnoticias": {
        "nombre": "SDP Noticias",
        "dominio": "sdpnoticias.com",
        "tipo": "paginado",
        "sitemap": "https://www.sdpnoticias.com/arc/outboundfeeds/sitemap/?outputType=xml&from={n}",
        "secciones": {
            "tecnologia": "tecnologia", "geek": "tecnologia",
            "espectaculos": "espectaculos", "enelshow": "espectaculos",
            "famosos": "espectaculos", "deportes": "deportes",
            "economia": "negocios", "negocios": "negocios",
            "mexico": "nacional", "internacional": "internacional",
            "estados": "estados", "local": "estados", "salud": "sociedad",
        },
    },
    "cronica": {
        "nombre": "La Crónica de Hoy",
        "dominio": "cronica.com.mx",
        "tipo": "diario",
        "sitemap": "https://www.cronica.com.mx/arc/outboundfeeds/sitemap/{fecha}/?outputType=xml",
        "secciones": {
            "tecnologia": "tecnologia", "escenario": "espectaculos",
            "espectaculos": "espectaculos", "deportes": "deportes",
            "negocios": "negocios", "nacional": "nacional",
            "mundo": "internacional", "metropoli": "estados",
            "estados": "estados", "jalisco/guadalajara": "estados",
            "jalisco": "estados", "puebla": "estados", "hidalgo": "estados",
            "salud": "sociedad",
        },
    },
    "24horas": {
        "nombre": "24 Horas",
        "dominio": "24-horas.mx",
        "tipo": "wp",
        "sitemap": "https://24-horas.mx/sitemap/post-sitemap{n}.xml",
        "secciones": {
            "tecnologia": "tecnologia", "vida": "espectaculos",
            "espectaculos": "espectaculos", "dxt": "deportes",
            "negocios": "negocios", "mexico": "nacional",
            "mundo": "internacional", "estados": "estados", "cdmx": "estados",
            "edomex": "estados",
        },
    },
    "aristegui": {
        "nombre": "Aristegui Noticias",
        "dominio": "aristeguinoticias.com",
        "tipo": "wp",
        "sitemap": "https://editorial.aristeguinoticias.com/post-sitemap{n}.xml",
        "secciones": {
            "tecnologia": "tecnologia", "cultura": "espectaculos",
            "deportes": "deportes", "dinero-y-economia": "negocios",
            "mexico": "nacional", "mundo": "internacional",
            "estados": "estados", "salud": "sociedad",
        },
    },
    "tvazteca": {
        "nombre": "TV Azteca Noticias",
        "dominio": "tvazteca.com",
        "tipo": "mensual",
        "sitemap": "https://www.tvazteca.com/arc/outboundfeeds/sitemap-{Y}{m}.xml/?outputType=xml",
        # Limitación documentada: TV Azteca no tiene sección de negocios y su
        # sección de noticias (aztecanoticias) no se subdivide en la URL, así
        # que toda su mitad "baja" cae en el subtema nacional. Los realities
        # (La Granja VIP, MasterChef, Exatlón) quedan fuera por ser plantilla.
        "secciones": {
            "aztecanoticias/tecnologia": "tecnologia",
            "azteca7/noticias-videojuegos": "tecnologia",
            "azteca7/videojuegos": "tecnologia",
            "aztecauno/famosos": "espectaculos",
            "azteca7/chismes-famosos": "espectaculos",
            "azteca7/chismes-famosos-internacional": "espectaculos",
            "azteca7/peliculas": "espectaculos", "azteca7/series": "espectaculos",
            "azteca7/noticias-musica": "espectaculos",
            "aztecadeportes": "deportes",
            "aztecanoticias/internacional": "internacional",
            "aztecanoticias": "nacional",
        },
    },
}

# --------------------------------------------------------------------------
# UTILIDADES
# --------------------------------------------------------------------------

_log_lock = threading.Lock()


def log(msg: str, archivo: Path | None = None) -> None:
    linea = f"[{dt.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    with _log_lock:
        print(linea, flush=True)
        if archivo is not None:
            with open(archivo, "a", encoding="utf-8") as fh:
                fh.write(linea + "\n")


def id_de_url(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]


def contar_palabras(t: str) -> int:
    return len(t.split())


def huella_texto(t: str) -> str:
    """Hash de los primeros 400 caracteres normalizados: detecta la misma nota
    publicada por dos medios (típico con cables de agencia)."""
    s = unicodedata.normalize("NFKD", t.lower())
    s = re.sub(r"[^a-z0-9]+", "", s)[:400]
    return hashlib.sha1(s.encode()).hexdigest()


def fecha_de(txt: str) -> dt.date | None:
    if not txt:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", txt.strip())
    if m:
        try:
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    return None


def fecha_en_url(url: str) -> dt.date | None:
    m = re.search(r"/(20\d\d)/(\d{1,2})/(\d{1,2})/", url)
    if m:
        try:
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    return None


def en_ventana(d: dt.date | None, holgura: int = 0) -> bool:
    return d is not None and (DESDE - dt.timedelta(days=holgura)) <= d <= \
        (HASTA + dt.timedelta(days=holgura))


def claves_seccion(url: str) -> tuple[str, str]:
    """('nacional', 'nacional/politica') a partir de la ruta."""
    partes = [p.lower() for p in urlparse(url).path.split("/") if p]
    limpias = []
    for p in partes:
        if p.isdigit():
            # /2026/09/15/ después de la sección: ahí termina.
            # /1611/mexico/... (Aristegui, DDMM al inicio): se salta.
            if limpias:
                break
            continue
        if p.count("-") >= 3 or len(p) > 30 or "." in p:
            break
        limpias.append(p)
    s1 = limpias[0] if limpias else ""
    s2 = "/".join(limpias[:2]) if len(limpias) >= 2 else s1
    return s1, s2


def subtema_de(medio: str, url: str) -> tuple[str, str]:
    s1, s2 = claves_seccion(url)
    mapa = MEDIOS[medio]["secciones"]
    if s2 in mapa:
        return mapa[s2], s2
    if s1 in mapa:
        return mapa[s1], s1
    return "", s2 or s1


class Sesion:
    """Una por medio: delay propio, robots.txt propio, reintentos."""

    def __init__(self, dominio_home: str, delay: float, log_file: Path | None):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": USER_AGENT,
                               "Accept-Language": "es-MX,es;q=0.9"})
        self.log_file = log_file
        # robots.txt se baja con NUESTRO agente de usuario. RobotFileParser.read()
        # usa "Python-urllib", al que varios medios responden 403, y Python
        # interpreta ese 403 como "todo prohibido" aunque el robots.txt real
        # permita la recolección.
        self.rp = robotparser.RobotFileParser()
        try:
            r = self.s.get(f"https://{dominio_home}/robots.txt", timeout=30)
            if r.status_code in (401, 403):
                self.rp.disallow_all = True
            elif r.status_code >= 400:
                self.rp.allow_all = True
            else:
                self.rp.parse(r.text.splitlines())
        except Exception:
            self.rp = None
        cd = None
        if self.rp is not None:
            try:
                cd = self.rp.crawl_delay(USER_AGENT)
            except Exception:
                cd = None
        self.delay = max(delay, float(cd or 0))
        self.bloqueos = 0

    def permitido(self, url: str) -> bool:
        if self.rp is None:
            return True
        try:
            return self.rp.can_fetch(USER_AGENT, url)
        except Exception:
            return True

    def get(self, url: str, intentos: int = 3, binario: bool = False):
        if not self.permitido(url):
            log(f"  robots.txt lo prohíbe: {url}", self.log_file)
            return None
        for n in range(intentos):
            try:
                time.sleep(self.delay + random.uniform(0, 0.6))
                r = self.s.get(url, timeout=40)
                if r.status_code == 200:
                    if binario:
                        b = r.content
                        if b[:2] == b"\x1f\x8b":
                            b = gzip.decompress(b)
                        return b
                    if not r.encoding or r.encoding.lower() == "iso-8859-1":
                        r.encoding = r.apparent_encoding or "utf-8"
                    return r.text
                if r.status_code in (404, 410):
                    return None
                if r.status_code in (401, 403, 429):
                    self.bloqueos += 1
                    log(f"  HTTP {r.status_code} en {url}", self.log_file)
                    time.sleep(10 * (n + 1))
                    continue
                log(f"  HTTP {r.status_code} en {url}", self.log_file)
            except requests.RequestException as e:
                log(f"  error de red ({type(e).__name__}) en {url}", self.log_file)
            time.sleep(2 ** n)
        return None


def dominio_home(medio: str) -> str:
    u = MEDIOS[medio]["sitemap"]
    return urlparse(u).netloc


# --------------------------------------------------------------------------
# ENUMERACIÓN DE CANDIDATOS (modo pool)
# --------------------------------------------------------------------------


def parse_urlset(xml: bytes | str) -> list[tuple[str, str]]:
    sopa = BeautifulSoup(xml, "xml")
    pares = []
    for u in sopa.find_all("url"):
        loc = u.find("loc")
        if not loc:
            continue
        f = ""
        for et in ("publication_date", "lastmod"):
            n = u.find(et)
            if n and n.text.strip():
                f = n.text.strip()
                break
        pares.append((loc.text.strip(), f))
    return pares


def meses_ventana() -> list[tuple[int, int]]:
    out, d = [], DESDE.replace(day=1)
    while d <= HASTA:
        out.append((d.year, d.month))
        d = (d + dt.timedelta(days=32)).replace(day=1)
    return out


def enumerar(medio: str, ses: Sesion, lf: Path) -> list[tuple[str, str]]:
    cfg = MEDIOS[medio]
    tipo = cfg["tipo"]
    pares: list[tuple[str, str]] = []

    if tipo == "mensual":
        for (y, m) in meses_ventana():
            u = cfg["sitemap"].format(Y=y, m=f"{m:02d}")
            # el mes en curso, si el medio lo publica aparte (Milenio: -current)
            if cfg.get("actual") and (y, m) == (HASTA.year, HASTA.month):
                u = cfg["actual"]
            b = ses.get(u, binario=True)
            got = parse_urlset(b) if b else []
            log(f"  {medio}: {u} -> {len(got)}", lf)
            pares += got

    elif tipo == "diario":
        d = DESDE
        while d <= HASTA + dt.timedelta(days=1):
            u = cfg["sitemap"].format(fecha=d.isoformat())
            b = ses.get(u, binario=True)
            if b is None and cfg.get("alterno"):
                b = ses.get(cfg["alterno"].format(fecha=d.isoformat()), binario=True)
            got = parse_urlset(b) if b else []
            if d.day in (1, 15) or not got:
                log(f"  {medio}: {d} -> {len(got)}", lf)
            pares += got
            d += dt.timedelta(days=1)

    elif tipo == "paginado":
        n = 0
        while n <= 60000:
            b = ses.get(cfg["sitemap"].format(n=n), binario=True)
            got = parse_urlset(b) if b else []
            if not got:
                break
            pares += got
            fechas = [fecha_de(f) for _, f in got if fecha_de(f)]
            if n % 2000 == 0:
                log(f"  {medio}: from={n} -> {len(got)}  "
                    f"min={min(fechas) if fechas else '?'}", lf)
            if fechas and max(fechas) < DESDE:
                break
            n += 100

    elif tipo == "wp":
        n = 1
        while n <= 60:
            b = ses.get(cfg["sitemap"].format(n=n), binario=True)
            got = parse_urlset(b) if b else []
            if not got:
                break
            pares += got
            fechas = [fecha_de(f) for _, f in got if fecha_de(f)]
            log(f"  {medio}: post-sitemap{n} -> {len(got)}  "
                f"{min(fechas) if fechas else '?'}..{max(fechas) if fechas else '?'}", lf)
            if fechas and max(fechas) < DESDE:
                break
            n += 1

    # dedup + filtro de ventana (la fecha de la URL manda sobre la del sitemap)
    vistos, salida = set(), []
    dom = cfg["dominio"]
    for url, f in pares:
        url = url.split("#")[0]
        if url in vistos or not urlparse(url).netloc.endswith(dom):
            continue
        vistos.add(url)
        d = fecha_en_url(url) or fecha_de(f)
        if en_ventana(d):
            salida.append((url, d.isoformat()))
    return salida


def modo_pool(args) -> None:
    raiz = Path(args.salida)
    (raiz / "candidatos").mkdir(parents=True, exist_ok=True)
    lf = raiz / "log.txt"
    medios = args.medios.split(",") if args.medios else list(MEDIOS)
    log(f"POOL. Ventana {DESDE}..{HASTA}. UA: {USER_AGENT}", lf)

    def trabajo(medio):
        ses = Sesion(dominio_home(medio), args.delay, lf)
        try:
            cands = enumerar(medio, ses, lf)
        except Exception as e:
            log(f"  {medio}: FALLÓ la enumeración ({e!r})", lf)
            return
        with open(raiz / "candidatos" / f"{medio}.csv", "w", encoding="utf-8",
                  newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["url", "fecha", "seccion_url"])
            for url, f in cands:
                w.writerow([url, f, claves_seccion(url)[1]])
        log(f"== {medio}: {len(cands):,} candidatos en ventana", lf)

    hilos = [threading.Thread(target=trabajo, args=(m,)) for m in medios]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()


def leer_candidatos(raiz: Path, medio: str) -> list[dict]:
    p = raiz / "candidatos" / f"{medio}.csv"
    if not p.exists():
        return []
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def modo_secciones(args) -> None:
    raiz = Path(args.salida)
    medios = args.medios.split(",") if args.medios else list(MEDIOS)
    for medio in medios:
        cands = leer_candidatos(raiz, medio)
        c = Counter()
        por_sub = Counter()
        for r in cands:
            if PLANTILLA.search(r["url"]):
                continue
            sub, clave = subtema_de(medio, r["url"])
            c[(clave, sub or "-")] += 1
            por_sub[sub or "-"] += 1
        print(f"\n===== {medio}: {len(cands):,} candidatos")
        print("  por subtema:", dict(por_sub))
        for (clave, sub), n in c.most_common(args.top):
            print(f"   {n:>6}  {clave:<34} -> {sub}")


# --------------------------------------------------------------------------
# ALMACÉN
# --------------------------------------------------------------------------


class Almacen:
    CAMPOS = ["id", "medio", "medio_nombre", "seccion", "seccion_original",
              "grupo", "fecha_publicacion", "fecha_descarga", "titulo", "autor",
              "url", "n_palabras", "ruta_texto", "ruta_html"]

    def __init__(self, raiz: Path, guardar_html: bool = True):
        self.raiz = raiz
        self.guardar_html = guardar_html
        self.lock = threading.Lock()
        self.jsonl = raiz / "articulos.jsonl"
        self.csv_path = raiz / "manifiesto.csv"
        self.estado_path = raiz / "estado.json"
        self.log_file = raiz / "log.txt"
        for d in ("texto", "crudo"):
            (raiz / d).mkdir(parents=True, exist_ok=True)

        self.descartadas: dict[str, str] = {}
        if self.estado_path.exists():
            est = json.loads(self.estado_path.read_text(encoding="utf-8"))
            self.descartadas = est.get("descartadas", {})

        self.aceptadas: set[str] = set()
        self.huellas: set[str] = set()
        self.conteo: Counter = Counter()      # (medio, grupo)
        self.conteo_sub: Counter = Counter()  # (medio, subtema)
        if self.jsonl.exists():
            for l in self.jsonl.read_text(encoding="utf-8").splitlines():
                if not l.strip():
                    continue
                a = json.loads(l)
                self.aceptadas.add(a["url"])
                self.huellas.add(huella_texto(a["texto"]))
                self.conteo[(a["medio"], a["grupo"])] += 1
                self.conteo_sub[(a["medio"], a["seccion"])] += 1

        if not self.csv_path.exists():
            with open(self.csv_path, "w", encoding="utf-8", newline="") as fh:
                csv.DictWriter(fh, fieldnames=self.CAMPOS).writeheader()
        self._ultimo_persistir = 0.0

    def visto(self, url: str) -> bool:
        return url in self.aceptadas or url in self.descartadas

    def descartar(self, url: str, razon: str) -> None:
        with self.lock:
            self.descartadas[url] = razon
            self._persistir(forzar=False)

    def guardar(self, art: dict, html: str | None) -> bool:
        with self.lock:
            h = huella_texto(art["texto"])
            if h in self.huellas:
                self.descartadas[art["url"]] = "duplicado"
                return False
            medio, aid = art["medio"], art["id"]
            (self.raiz / "texto" / medio).mkdir(parents=True, exist_ok=True)
            rt = self.raiz / "texto" / medio / f"{aid}.txt"
            rt.write_text(art["texto"], encoding="utf-8")
            art["ruta_texto"] = str(rt.relative_to(self.raiz))
            art["ruta_html"] = ""
            if self.guardar_html and html:
                (self.raiz / "crudo" / medio).mkdir(parents=True, exist_ok=True)
                rh = self.raiz / "crudo" / medio / f"{aid}.html.gz"
                with gzip.open(rh, "wt", encoding="utf-8") as fh:
                    fh.write(html)
                art["ruta_html"] = str(rh.relative_to(self.raiz))
            with open(self.jsonl, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(art, ensure_ascii=False) + "\n")
            with open(self.csv_path, "a", encoding="utf-8", newline="") as fh:
                csv.DictWriter(fh, fieldnames=self.CAMPOS).writerow(
                    {k: art.get(k, "") for k in self.CAMPOS})
            self.aceptadas.add(art["url"])
            self.huellas.add(h)
            self.conteo[(medio, art["grupo"])] += 1
            self.conteo_sub[(medio, art["seccion"])] += 1
            self._persistir(forzar=False)
            return True

    def _persistir(self, forzar: bool = True) -> None:
        if not forzar and time.time() - self._ultimo_persistir < 20:
            return
        est = {"ventana": [DESDE.isoformat(), HASTA.isoformat()],
               "aceptadas": len(self.aceptadas),
               "descartadas": self.descartadas}
        tmp = self.estado_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(est, ensure_ascii=False, indent=0),
                       encoding="utf-8")
        os.replace(tmp, self.estado_path)
        self._ultimo_persistir = time.time()

    def cerrar(self) -> None:
        with self.lock:
            self._persistir(forzar=True)


# --------------------------------------------------------------------------
# EXTRACCIÓN
# --------------------------------------------------------------------------


def extraer(html: str, url: str) -> tuple[dict | None, str]:
    texto = trafilatura.extract(html, include_comments=False,
                                include_tables=False, favor_precision=True,
                                target_language="es", url=url)
    if not texto:
        return None, "sin_texto"
    texto = texto.strip()
    n = contar_palabras(texto)
    if n < MIN_PALABRAS:
        return None, "corta"
    if n > MAX_PALABRAS:
        return None, "larga"
    meta = trafilatura.extract_metadata(html, default_url=url)
    titulo = (getattr(meta, "title", "") or "").strip()
    autor = (getattr(meta, "author", "") or "").strip()
    fecha = (getattr(meta, "date", "") or "").strip()
    if AGENCIA_AUTOR.search(autor) or AGENCIA_TEXTO.search(texto) \
            or AGENCIA_RUTA.search(url):
        return None, "agencia"
    return {"titulo": titulo, "autor": autor, "fecha_meta": fecha,
            "texto": texto, "n_palabras": n}, "ok"


# --------------------------------------------------------------------------
# RECOLECCIÓN
# --------------------------------------------------------------------------


def colas_por_subtema(medio: str, cands: list[dict]) -> dict[str, list[dict]]:
    colas: dict[str, list[dict]] = defaultdict(list)
    for r in cands:
        if PLANTILLA.search(r["url"]):
            continue
        sub, clave = subtema_de(medio, r["url"])
        if not sub:
            continue
        colas[sub].append({**r, "subtema": sub, "clave": clave})
    rng = random.Random(f"{SEMILLA}-{medio}")
    for sub in colas:
        colas[sub].sort(key=lambda r: r["url"])   # orden estable antes de barajar
        rng.shuffle(colas[sub])
    return colas


def recolectar_medio(medio: str, alm: Almacen, cuota_grupo: int, delay: float,
                     parar: threading.Event) -> None:
    lf = alm.log_file
    cfg = MEDIOS[medio]
    cands = leer_candidatos(alm.raiz, medio)
    if not cands:
        log(f"  {medio}: sin candidatos; corre primero el modo pool", lf)
        return
    colas = colas_por_subtema(medio, cands)
    ses = Sesion(dominio_home(medio), delay, lf)
    log(f"== {medio}: inicia. Cuota {cuota_grupo} por grupo. Delay {ses.delay:.1f}s. "
        f"Pool: " + ", ".join(f"{s}={len(colas.get(s, []))}"
                               for g in SUBTEMAS for s in SUBTEMAS[g]), lf)

    for grupo, subs in SUBTEMAS.items():
        punteros = {s: 0 for s in subs}
        vivos = [s for s in subs if colas.get(s)]
        while alm.conteo[(medio, grupo)] < cuota_grupo and vivos and not parar.is_set():
            for s in list(vivos):
                if alm.conteo[(medio, grupo)] >= cuota_grupo or parar.is_set():
                    break
                cola = colas[s]
                # avanzar hasta el siguiente candidato no visto
                while punteros[s] < len(cola) and alm.visto(cola[punteros[s]]["url"]):
                    punteros[s] += 1
                if punteros[s] >= len(cola):
                    vivos.remove(s)
                    continue
                r = cola[punteros[s]]
                punteros[s] += 1
                url = r["url"]
                html = ses.get(url)
                if not html:
                    alm.descartar(url, "descarga")
                    if ses.bloqueos >= 15:
                        log(f"  {medio}: demasiados 403/429, me detengo con este medio", lf)
                        return
                    continue
                datos, razon = extraer(html, url)
                if not datos:
                    alm.descartar(url, razon)
                    continue
                fm = fecha_de(datos["fecha_meta"])
                if fm is not None and not en_ventana(fm, holgura=1):
                    alm.descartar(url, "fuera_de_ventana")
                    continue
                art = {
                    "id": id_de_url(url), "medio": medio,
                    "medio_nombre": cfg["nombre"], "seccion": s,
                    "seccion_original": r["clave"], "grupo": grupo,
                    "fecha_publicacion": datos["fecha_meta"] or r["fecha"],
                    "fecha_descarga": dt.datetime.now().isoformat(timespec="seconds"),
                    "titulo": datos["titulo"], "autor": datos["autor"],
                    "url": url, "n_palabras": datos["n_palabras"],
                    "texto": datos["texto"],
                }
                if alm.guardar(art, html):
                    n = alm.conteo[(medio, grupo)]
                    if n % 10 == 0 or n == cuota_grupo:
                        log(f"  {medio:<12} {grupo} {n:>4}/{cuota_grupo}  "
                            f"[{s}] {art['titulo'][:60]}", lf)
        if alm.conteo[(medio, grupo)] < cuota_grupo:
            log(f"  {medio}: grupo {grupo} se quedó en "
                f"{alm.conteo[(medio, grupo)]} (pool agotado o detenido)", lf)
    log(f"== {medio}: terminado. alta={alm.conteo[(medio, 'alta')]} "
        f"baja={alm.conteo[(medio, 'baja')]}", lf)


def modo_recolectar(args) -> None:
    raiz = Path(args.salida)
    alm = Almacen(raiz, guardar_html=not args.sin_html)
    medios = args.medios.split(",") if args.medios else list(MEDIOS)
    cuota = (args.por_medio or 300) // 2
    log(f"RECOLECTAR. {len(medios)} medios, {cuota} notas por grupo "
        f"({2 * cuota} por medio). UA: {USER_AGENT}", alm.log_file)
    parar = threading.Event()
    hilos = [threading.Thread(target=recolectar_medio,
                              args=(m, alm, cuota, args.delay, parar), daemon=True)
             for m in medios]
    for h in hilos:
        h.start()
    try:
        while any(h.is_alive() for h in hilos):
            time.sleep(1)
    except KeyboardInterrupt:
        log("Interrumpido: terminando la nota en curso de cada medio...", alm.log_file)
        parar.set()
        for h in hilos:
            h.join(timeout=90)
    alm.cerrar()
    modo_resumen(args)


# --------------------------------------------------------------------------
# RESUMEN
# --------------------------------------------------------------------------


def modo_resumen(args) -> None:
    raiz = Path(args.salida)
    p = raiz / "articulos.jsonl"
    if not p.exists():
        print("No hay artículos todavía.")
        return
    arts = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    tab = defaultdict(lambda: {"alta": 0, "baja": 0, "pal": 0})
    for a in arts:
        tab[a["medio"]][a["grupo"]] += 1
        tab[a["medio"]]["pal"] += a["n_palabras"]
    total = sum(a["n_palabras"] for a in arts)
    print("\n" + "=" * 70)
    print(f"{'medio':<14}{'alta':>7}{'baja':>7}{'notas':>8}{'palabras':>12}{'media':>8}")
    print("-" * 70)
    for m in MEDIOS:
        if m not in tab:
            continue
        t = tab[m]
        n = t["alta"] + t["baja"]
        print(f"{m:<14}{t['alta']:>7}{t['baja']:>7}{n:>8}{t['pal']:>12,}{t['pal'] // max(n, 1):>8}")
    print("-" * 70)
    print(f"{'TOTAL':<14}{'':>14}{len(arts):>8}{total:>12,}{total // max(len(arts), 1):>8}")
    print("=" * 70)
    est = raiz / "estado.json"
    if est.exists():
        d = json.loads(est.read_text(encoding="utf-8")).get("descartadas", {})
        print("Descartes:", dict(Counter(d.values())))


# --------------------------------------------------------------------------
# EQUILIBRAR
# --------------------------------------------------------------------------
# Si algún periódico no alcanzó la cuota, recorta a TODOS al mismo número por
# grupo (el mínimo observado). Se conservan las primeras k notas aceptadas de
# cada (medio, grupo): el orden de aceptación ya es aleatorio (semilla fija) y
# alterna subtemas, así que el recorte no sesga ni el tema ni la fecha.
# articulos.jsonl no se toca; la versión equilibrada va a equilibrado/.


def modo_equilibrar(args) -> None:
    raiz = Path(args.salida)
    arts = [json.loads(l) for l in (raiz / "articulos.jsonl").read_text(
        encoding="utf-8").splitlines() if l.strip()]
    por = defaultdict(list)
    for a in arts:
        por[(a["medio"], a["grupo"])].append(a)
    medios = sorted({m for m, _ in por})
    k = min(len(por[(m, g)]) for m in medios for g in SUBTEMAS)
    if args.por_medio and args.por_medio // 2 < k:
        k = args.por_medio // 2
    salida = raiz / "equilibrado"
    salida.mkdir(exist_ok=True)
    elegidos = [a for m in medios for g in SUBTEMAS for a in por[(m, g)][:k]]
    with open(salida / "articulos.jsonl", "w", encoding="utf-8") as fh:
        for a in elegidos:
            b = dict(a)
            b["ruta_texto"] = str(Path("..") / a["ruta_texto"])
            if a.get("ruta_html"):
                b["ruta_html"] = str(Path("..") / a["ruta_html"])
            fh.write(json.dumps(b, ensure_ascii=False) + "\n")
    with open(salida / "manifiesto.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=Almacen.CAMPOS)
        w.writeheader()
        for a in elegidos:
            w.writerow({c: a.get(c, "") for c in Almacen.CAMPOS})
    print(f"{len(medios)} medios x 2 grupos x {k} notas = {len(elegidos):,} notas, "
          f"{sum(a['n_palabras'] for a in elegidos):,} palabras -> {salida}")


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modo", choices=["pool", "secciones", "recolectar", "resumen",
                                    "equilibrar"])
    p.add_argument("--salida", default=str(RAIZ_DEF))
    p.add_argument("--medios", help="lista separada por comas")
    p.add_argument("--por-medio", type=int, default=None,
                   help="notas por periódico, mitad alta y mitad baja "
                        "(recolectar: 300 si se omite; equilibrar: tope opcional)")
    p.add_argument("--delay", type=float, default=1.5,
                   help="segundos entre peticiones al mismo medio (mínimo 1.0)")
    p.add_argument("--top", type=int, default=30, help="modo secciones")
    p.add_argument("--sin-html", action="store_true")
    args = p.parse_args()
    args.delay = max(args.delay, 1.0)

    {"pool": modo_pool, "secciones": modo_secciones,
     "recolectar": modo_recolectar, "resumen": modo_resumen,
     "equilibrar": modo_equilibrar}[args.modo](args)


if __name__ == "__main__":
    main()
