"""Genera PLN_Noticias.html autocontenido a partir de noticiero.html.

Reemplaza cada referencia assets/<archivo> (fuentes woff2 e imágenes) por un
data URI en base64, de modo que la presentación funcione con un solo archivo.

Uso:  .venv\\Scripts\\python presentacion\\construir.py
"""
import base64
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(AQUI, "noticiero.html")
SALIDA = os.path.join(AQUI, "PLN_Noticias.html")
ASSETS = os.path.join(AQUI, "assets")

MIME = {
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
}

# assets/<nombre> dentro de url(...), src="..." o src='...'
PATRON = re.compile(r"assets/([A-Za-z0-9_.\-/]+)")
# Cualquier referencia que siga apuntando a assets/ después de incrustar
RESTO = re.compile(r"""(?:src=["']?|url\(["']?|href=["']?)assets/[^"')\s>]*""")


def data_uri(nombre, cache={}):
    if nombre not in cache:
        ruta = os.path.join(ASSETS, nombre)
        ext = os.path.splitext(nombre)[1].lower()
        if ext not in MIME:
            sys.exit(f"Tipo de archivo sin MIME conocido: {nombre}")
        if not os.path.isfile(ruta):
            sys.exit(f"No existe el asset: {ruta}")
        with open(ruta, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        cache[nombre] = f"data:{MIME[ext]};base64,{b64}"
    return cache[nombre]


def main():
    with open(FUENTE, encoding="utf-8") as f:
        html = f.read()

    usados = []

    def sustituir(m):
        nombre = m.group(1)
        ext = os.path.splitext(nombre)[1].lower()
        # Solo archivos reales; deja intacto el texto del comentario ("carpeta assets/.")
        if ext not in MIME:
            return m.group(0)
        usados.append(nombre)
        return data_uri(nombre)

    salida = PATRON.sub(sustituir, html)
    salida = salida.replace(
        "Archivo fuente: usa la carpeta assets/. construir.py genera\n   PLN_Noticias.html con todo incrustado.",
        "Archivo generado por construir.py a partir de noticiero.html,\n   con fuentes e imágenes incrustadas. No editar: editar noticiero.html.",
    )

    restantes = RESTO.findall(salida)
    if restantes:
        sys.exit(f"Quedaron referencias sin incrustar: {restantes}")

    with open(SALIDA, "w", encoding="utf-8", newline="") as f:
        f.write(salida)

    print(f"Incrustados {len(usados)} usos de {len(set(usados))} archivos:")
    for n in sorted(set(usados)):
        print(f"  {n:28s} {os.path.getsize(os.path.join(ASSETS, n)) / 1024:7.1f} KB")
    print(f"Escrito {SALIDA} ({os.path.getsize(SALIDA) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
