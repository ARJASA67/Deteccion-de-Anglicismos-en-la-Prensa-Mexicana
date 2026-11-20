"""
generar_windows.py
==================
Envoltorio de generar_practica.py (skill practicas-arturo) para Windows.

El generador original supone Linux: convierte a PDF con LibreOffice
(soffice), busca el paquete docx de npm en /usr/local/lib y lee el texto del
PDF con la codificacion por defecto. Aqui se reemplazan esas tres piezas:

  * to_pdf        -> Microsoft Word por COM, desde PowerShell
  * NODE_PATH     -> reporte_final/_node/node_modules (npm install docx@9)
  * pdf_pages_text-> pdfinfo/pdftotext con salida UTF-8

Uso (desde reporte_final/):
    ..\\.venv\\Scripts\\python generar_windows.py spec.json -o Reporte_Final_Anglicismos.docx --preview preview
"""

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = Path(os.environ.get(
    "PRACTICAS_ARTURO",
    r"C:\Users\arjas\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\rpm\cf463a72"
    r"\5852d4e2\plugin_01RkArEpKuUKinCGHh4ZE57x\skills\practicas-arturo"))

os.environ["NODE_PATH"] = str(AQUI / "_node" / "node_modules")

spec = importlib.util.spec_from_file_location("generar_practica",
                                              SKILL / "scripts" / "generar_practica.py")
gp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gp)

PS_WORD = r"""
$ErrorActionPreference = 'Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $d = $w.Documents.Open('%(docx)s', $false, $true)
    $d.ExportAsFixedFormat('%(pdf)s', 17)
    $d.Close(0)
} finally {
    $w.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($w) | Out-Null
}
"""


def to_pdf(docx_path, outdir):
    pdf = Path(outdir) / (Path(docx_path).stem + ".pdf")
    if pdf.exists():
        pdf.unlink()
    script = PS_WORD % {"docx": str(Path(docx_path).resolve()), "pdf": str(pdf.resolve())}
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print("AVISO: Word no pudo exportar a PDF:\n" + r.stderr[-1500:], file=sys.stderr)
    return pdf if pdf.exists() else None


def pdf_pages_text(pdf):
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout
    n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    pages = []
    for i in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-enc", "UTF-8", "-f", str(i), "-l", str(i),
                            "-layout", str(pdf), "-"],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace").stdout
        pages.append(re.sub(r"\s+", " ", t))
    return pages


gp.to_pdf = to_pdf
gp.pdf_pages_text = pdf_pages_text

if __name__ == "__main__":
    gp.main()
