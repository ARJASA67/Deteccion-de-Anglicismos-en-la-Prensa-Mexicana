import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contenido import CIFRAS, SECCIONES
A = 'file:///C:/Ciencias/NLP/corpus/presentacion/assets/'
mmss = lambda s: f"{s//60}:{s%60:02d}"
css = f"""
@page{{size:148mm 210mm;margin:13mm 11mm 14mm}}
*{{box-sizing:border-box}}
body{{font-variant-ligatures:none;font:400 10.4pt/1.42 "Segoe UI",Arial,sans-serif;color:#1d1d1d;margin:0}}
i{{font-style:italic}} b{{font-weight:800}}
.portada{{page-break-after:always}}
.kick{{display:inline-block;background:#e10600;color:#fff;font:800 8pt "Arial Narrow",Arial;letter-spacing:.12em;text-transform:uppercase;padding:3px 8px}}
h1{{font:900 25pt/1.02 "Segoe UI",Arial;text-transform:uppercase;margin:8px 0 4px;letter-spacing:-.01em}}
.sub{{color:#555;font-size:10pt;margin-bottom:12px}}
h2.t{{font:800 9.5pt "Arial Narrow",Arial;letter-spacing:.1em;text-transform:uppercase;color:#e10600;margin:14px 0 6px;border-bottom:2px solid #e10600;padding-bottom:3px}}
.uso p{{margin:0 0 5px}}
table{{width:100%;border-collapse:collapse;font-size:9pt}}
td{{padding:3px 5px;border-bottom:1px solid #e3e3e3;vertical-align:top}}
td.n{{font:800 9pt "Arial Narrow",Arial;color:#e10600;width:20px}} td.r{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}
tr.tot td{{font-weight:800;border-bottom:none}}
.cf td.k{{font:900 10.5pt "Segoe UI",Arial;white-space:nowrap;width:30%}}
.sec{{margin-top:16px}} .banda{{page-break-after:avoid}} .dia h3{{page-break-after:avoid}}
.banda{{break-inside:avoid;background:#141414;color:#fff;padding:8px 10px 8px;border-bottom:4px solid #e10600;margin-bottom:10px}}
.banda .num{{font:800 8pt "Arial Narrow",Arial;letter-spacing:.14em;color:#ff6a5c}}
.banda .nom{{font:900 15pt/1.1 "Segoe UI",Arial;text-transform:uppercase}}
.banda .tiempo{{font:500 8.5pt "Arial Narrow",Arial;color:#cfcfcf;letter-spacing:.04em;margin-top:2px}}
.dia{{margin:0 0 10px;page-break-inside:avoid}}
.dia h3{{font:800 11pt/1.2 "Segoe UI",Arial;margin:0 0 3px}}
.dia h3 span{{font:800 8.5pt "Arial Narrow",Arial;color:#fff;background:#e10600;padding:1px 5px;margin-right:6px;vertical-align:1px}}
ul{{margin:0;padding-left:15px}} li{{margin:0 0 2px}} li::marker{{color:#e10600}}
.men{{margin:4px 0 0 0;padding:4px 8px;border-left:3px solid #e10600;background:#fff3f2;font-size:9.6pt}}
.men b{{font:800 8pt "Arial Narrow",Arial;letter-spacing:.08em;text-transform:uppercase;color:#c40000;margin-right:4px}}
.qa{{background:#f2f2f2;border-top:3px solid #262626;padding:8px 10px 6px;margin-top:12px;page-break-inside:avoid}}
.qa .lbl{{font:800 8pt "Arial Narrow",Arial;letter-spacing:.12em;text-transform:uppercase;color:#262626;margin-bottom:5px}}
.q{{font-weight:800;margin:0 0 2px}} .q:before{{content:"P  ";color:#e10600;font:900 9pt "Arial Narrow",Arial}}
.a{{margin:0 0 8px;font-size:9.8pt}} .a:before{{content:"R  ";color:#777;font:900 9pt "Arial Narrow",Arial}}
"""
o = [f"<!doctype html><html lang=es><meta charset=utf-8><title>PLN Noticias · Guía del presentador</title><style>{css}</style><body>"]
total = sum(s[2] for s in SECCIONES)
o.append('<div class="portada"><span class="kick">PLN Noticias · guía del presentador</span>')
o.append('<h1>Anglicismos no asimilados en la prensa digital mexicana</h1>')
o.append(f'<div class="sub">Arturo Jaramillo Salmerón · Procesamiento del Lenguaje Natural · UNAM FES Acatlán<br>41 diapositivas · {mmss(total)} min</div>')
o.append('<h2 class="t">Cómo usar esta guía</h2><div class="uso">'
         '<p>Cada sección trae, por diapositiva, los <b>puntos clave</b> y, en rojo, algo que <b>vale la pena mencionar</b>. Al final de cada sección hay <b>dos preguntas posibles</b> con su respuesta.</p>'
         '<p>El tiempo de cada sección es el mismo que marca la ventana del presentador (tecla <b>P</b>).</p></div>')
o.append('<h2 class="t">Reloj de la presentación</h2><table>')
t = 0
for num, nom, seg, dias, _ in SECCIONES:
    r = f"#{dias[0][0]}" + (f"–{dias[-1][0]}" if len(dias) > 1 else "")
    o.append(f'<tr><td class="n">{num}</td><td>{nom} <span style="color:#888">{r}</span></td><td class="r">{mmss(seg)}</td><td class="r" style="color:#888">{mmss(t)}–{mmss(t+seg)}</td></tr>')
    t += seg
o.append(f'<tr class="tot"><td></td><td>Total</td><td class="r">{mmss(total)}</td><td></td></tr></table>')
o.append('<h2 class="t">Cifras para tener a la mano</h2><table class="cf">')
for k, v in CIFRAS: o.append(f'<tr><td class="k">{k}</td><td>{v}</td></tr>')
o.append('</table></div>')
t = 0
for num, nom, seg, dias, qa in SECCIONES:
    banda=(f'<div class="banda"><div class="num">SECCIÓN {num}</div><div class="nom">{nom}</div>'
             f'<div class="tiempo">{mmss(seg)} min · del minuto {mmss(t)} al {mmss(t+seg)} · diapositivas {dias[0][0]}–{dias[-1][0]}</div></div>')
    o.append('<div class="sec">')
    t += seg
    for n, tit, puntos, men in dias:
        o.append(f'<div class="dia">{banda}<h3><span>#{n}</span>{tit}</h3><ul>' + ''.join(f'<li>{p}</li>' for p in puntos) + '</ul>')
        banda = ''
        if men: o.append(f'<div class="men"><b>Menciona</b>{men}</div>')
        o.append('</div>')
    if qa:
        o.append('<div class="qa"><div class="lbl">Preguntas posibles</div>' + ''.join(f'<p class="q">{q}</p><p class="a">{a}</p>' for q, a in qa) + '</div>')
    o.append('</div>')
o.append('</body></html>')
open(sys.argv[1], 'w', encoding='utf-8').write('\n'.join(o)); print('ok')
