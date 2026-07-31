"""Visor web del diagrama draw.io de Mario (el continuado con sus correcciones).

Produce dos archivos desde `mario_drawio.py`:
  aeropuerto_ER_mario.svg   vector del diagrama
  aeropuerto_ER_mario.html  pagina autocontenida con zoom y arrastre
"""

import pathlib
from xml.sax.saxutils import escape

import mario_drawio as D

SVG_OUT = pathlib.Path(__file__).with_name("aeropuerto_ER_mario.svg")
HTML_OUT = pathlib.Path(__file__).with_name("aeropuerto_ER_mario.html")

S = D.ESCALA


def X(v):
    return round(v * S, 1)


def Y(v):
    return round((D.PAGE_H - v) * S, 1)


# Campos que cambiaron respecto al archivo original de Mario
ORIGINAL = {
    "AEROPUERTO": 6, "AEROLINEA": 4, "AGENCIA_VIAJES": 3, "TORRE_CONTROL": 4,
    "AVION": 8, "PILOTO": 5, "AZAFATA": 4, "VUELO": 8, "CALENDARIO_VUELOS": 3,
    "VUELO_AZAFATA": 2, "PASAJERO": 7, "CHECK_IN": 4,
}
NUEVOS = {
    "AEROLINEA": {"Permiso_operacion", "Autoridad_emisora", "Fecha_permiso",
                  "Fecha_caducidad_permiso"},
    "VUELO": {"ID_Aeropuerto_Inicio", "ID_Aeropuerto_Destino"},
}


def svg():
    W, H = X(D.PAGE_W), X(D.PAGE_H)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif">',
         '<style>'
         '#lienzo .t{font-size:13px;font-weight:700;fill:#1A1A2E}'
         '#lienzo .n{font-size:11px;fill:#1A1A2E}'
         '#lienzo .k{font-size:10px;fill:#334155}'
         '#lienzo .r{font-size:10.5px;font-style:italic;fill:#334155}'
         '#lienzo .ent{cursor:pointer}'
         '</style>',
         f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>']

    for rel in D.RELS:
        pts = rel["points"]
        p = " ".join(f"{X(x)},{Y(y)}" for x, y in pts)
        o.append(f'<polyline points="{p}" fill="none" stroke="#334155" '
                 f'stroke-width="1.6" stroke-linejoin="round"/>')
        # nombre sobre el tramo horizontal mas largo
        k = max(range(len(pts) - 1),
                key=lambda i: abs(pts[i + 1][0] - pts[i][0])
                + (1000 if abs(pts[i + 1][1] - pts[i][1]) < 1e-6 else 0))
        mx = (pts[k][0] + pts[k + 1][0]) / 2
        my = (pts[k][1] + pts[k + 1][1]) / 2
        w = len(rel["name"]) * 5.4 + 10
        o.append(f'<rect x="{X(mx) - w / 2}" y="{Y(my) - 14}" width="{w}" '
                 f'height="13" fill="#FFFFFF"/>')
        o.append(f'<text class="r" x="{X(mx)}" y="{Y(my) - 4}" '
                 f'text-anchor="middle">{escape(rel["name"])}</text>')

    for eid, (area, attrs) in D.DEF.items():
        stroke, fill, _ = D.AREAS[area]
        l, b, r, t = D.POS[eid]
        dash = ' stroke-dasharray="7 4"' if eid in D.DEBILES else ""
        o.append(f'<g class="ent" id="ent-{eid}" data-id="{eid}">')
        o.append(f'<rect x="{X(l)}" y="{Y(t)}" width="{X(D.BOX_W)}" '
                 f'height="{X(D.alto(eid))}" rx="3" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="1.4"{dash}/>')
        o.append(f'<line x1="{X(l)}" y1="{Y(t - D.CAB_H)}" x2="{X(r)}" '
                 f'y2="{Y(t - D.CAB_H)}" stroke="{stroke}" stroke-width="1.2"/>')
        o.append(f'<text class="t" x="{X((l + r) / 2)}" y="{Y(t - 0.34)}" '
                 f'text-anchor="middle">{eid}</text>')
        y = t - D.CAB_H - 0.33
        for nombre, clave, tipo in attrs:
            dec = ' text-decoration="underline"' if clave in (D.PK, D.PFK) else ""
            it = ' font-style="italic"' if clave == D.FK else ""
            peso = ' font-weight="700"' if nombre in NUEVOS.get(eid, ()) else ""
            col = ' fill="#B45309"' if nombre in NUEVOS.get(eid, ()) else ""
            o.append(f'<text class="n" x="{X(l + 0.1)}" y="{Y(y)}"'
                     f'{dec}{it}{peso}{col}>{escape(nombre)}</text>')
            o.append(f'<text class="k" x="{X(l + 2.9)}" y="{Y(y)}" '
                     f'text-anchor="middle">{escape(clave)}</text>')
            o.append(f'<text class="k" x="{X(l + 4.2)}" y="{Y(y)}" '
                     f'text-anchor="middle">{escape(tipo)}</text>')
            y -= D.FILA_H
        o.append("</g>")
    o.append("</svg>")
    return "\n".join(o), W, H


CSS = """
:root{--paper:#F5F6F8;--surface:#fff;--surface-2:#ECEFF3;--ink:#14181F;
--muted:#5B6672;--line:#D8DEE5;--acc:#2A5C8A;--nuevo:#B45309;
--sans:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
@media (prefers-color-scheme:dark){:root{--paper:#0C1116;--surface:#151B22;
--surface-2:#1D242C;--ink:#E5EAF0;--muted:#93A0AD;--line:#262F39;
--acc:#7BAAD8;--nuevo:#E8A34E;}}
:root[data-theme="dark"]{--paper:#0C1116;--surface:#151B22;--surface-2:#1D242C;
--ink:#E5EAF0;--muted:#93A0AD;--line:#262F39;--acc:#7BAAD8;--nuevo:#E8A34E;}
:root[data-theme="light"]{--paper:#F5F6F8;--surface:#fff;--surface-2:#ECEFF3;
--ink:#14181F;--muted:#5B6672;--line:#D8DEE5;--acc:#2A5C8A;--nuevo:#B45309;}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);
font-size:16px;line-height:1.6}
.w{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding:48px 0 26px;display:flex;flex-direction:column;gap:12px}
.eb{margin:0;font-family:var(--mono);font-size:11.5px;letter-spacing:.15em;
text-transform:uppercase;color:var(--acc)}
h1{margin:0;font-size:clamp(28px,4vw,42px);line-height:1.1;letter-spacing:-.022em;
font-weight:660;text-wrap:balance}
.lead{margin:0;max-width:60ch;color:var(--muted);font-size:17px}
.barra{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:8px 10px;
border:1px solid var(--line);border-bottom:0;border-radius:10px 10px 0 0;
background:var(--surface)}
.barra button{font:inherit;font-family:var(--mono);font-size:13px;padding:6px 12px;
border-radius:7px;border:1px solid var(--line);background:var(--surface-2);
color:var(--ink);cursor:pointer}
.barra button:hover{border-color:var(--acc);color:var(--acc)}
.barra button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.hint{margin-left:auto;font-size:12.5px;color:var(--muted)}
#lienzo{position:relative;height:min(74vh,780px);overflow:hidden;
border:1px solid var(--line);border-radius:0 0 10px 10px;background:var(--surface);
cursor:grab;touch-action:none}
#lienzo.drag{cursor:grabbing}
#mundo{position:absolute;top:0;left:0;transform-origin:0 0}
#mundo svg{display:block}
#lienzo .ent.on>rect:first-of-type{stroke:var(--nuevo);stroke-width:4}
section{padding:40px 0 4px}
h2{margin:0 0 6px;font-size:22px;letter-spacing:-.015em;font-weight:640}
.sub{margin:0 0 20px;color:var(--muted);font-size:15px;max-width:64ch}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:10px;
background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line)}
th{font-family:var(--mono);font-size:11px;letter-spacing:.09em;
text-transform:uppercase;color:var(--muted);font-weight:600}
tr:last-child td{border-bottom:0}
td.e{font-family:var(--mono);font-size:12.5px;white-space:nowrap}
td.num{font-family:var(--mono);font-variant-numeric:tabular-nums;
color:var(--muted);white-space:nowrap}
.chip{display:inline-block;font-family:var(--mono);font-size:11px;padding:1px 7px;
border-radius:999px;background:var(--surface-2);color:var(--nuevo);
border:1px solid var(--line)}
.g{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));
margin-bottom:8px}
.c{border:1px solid var(--line);border-radius:10px;background:var(--surface);
padding:15px 17px}
.c b{display:block;font-size:14px;margin-bottom:4px}
.c s{color:var(--muted);text-decoration-thickness:1px}
.c code{font-family:var(--mono);font-size:12.5px;color:var(--nuevo)}
footer{padding:34px 0 56px;color:var(--muted);font-size:13.5px;
border-top:1px solid var(--line);margin-top:38px}
"""

JS = """
(function(){
var L=document.getElementById('lienzo'),M=document.getElementById('mundo');
var W=__W__,H=__H__,s=1,tx=0,ty=0;
function ap(){M.style.transform='translate('+tx+'px,'+ty+'px) scale('+s+')';}
function fit(){var c=L.getBoundingClientRect();s=Math.min(c.width/W,c.height/H)*.97;
tx=(c.width-W*s)/2;ty=(c.height-H*s)/2;ap();}
function z(f,cx,cy){var c=L.getBoundingClientRect();
if(cx===undefined){cx=c.width/2;cy=c.height/2;}
var n=Math.min(Math.max(s*f,.05),8);f=n/s;tx=cx-(cx-tx)*f;ty=cy-(cy-ty)*f;s=n;ap();}
document.getElementById('mas').onclick=function(){z(1.3)};
document.getElementById('menos').onclick=function(){z(1/1.3)};
document.getElementById('fit').onclick=fit;
document.getElementById('cien').onclick=function(){z(1/s)};
L.addEventListener('wheel',function(e){e.preventDefault();
var c=L.getBoundingClientRect();z(Math.pow(.999,e.deltaY),e.clientX-c.left,e.clientY-c.top);
},{passive:false});
var p=null;
L.addEventListener('pointerdown',function(e){p={x:e.clientX,y:e.clientY,tx:tx,ty:ty};
L.setPointerCapture(e.pointerId);L.classList.add('drag');});
L.addEventListener('pointermove',function(e){if(!p)return;
tx=p.tx+(e.clientX-p.x);ty=p.ty+(e.clientY-p.y);ap();});
function up(){p=null;L.classList.remove('drag');}
L.addEventListener('pointerup',up);L.addEventListener('pointercancel',up);
var prev=null;
function foco(id){var g=document.getElementById('ent-'+id);if(!g)return;
var bb=g.getBBox(),c=L.getBoundingClientRect();
s=Math.min(c.width/(bb.width*2.2),c.height/(bb.height*1.4),1.3);
tx=c.width/2-(bb.x+bb.width/2)*s;ty=c.height/2-(bb.y+bb.height/2)*s;ap();
if(prev)prev.classList.remove('on');g.classList.add('on');prev=g;
L.scrollIntoView({behavior:'smooth',block:'center'});}
Array.prototype.forEach.call(document.querySelectorAll('[data-ir]'),function(b){
b.addEventListener('click',function(){foco(b.dataset.ir)});b.style.cursor='pointer';});
Array.prototype.forEach.call(document.querySelectorAll('#lienzo .ent'),function(g){
g.addEventListener('click',function(){foco(g.dataset.id)});});
window.addEventListener('resize',fit);fit();
})();
"""


def build():
    s, W, H = svg()
    SVG_OUT.write_text(s, encoding="utf-8")

    o = ["<title>Diagrama E-R Aeropuerto — corregido</title>",
         f"<style>{CSS}</style>", '<div class="w">']
    o.append('<header><p class="eb">draw.io · continuacion del original</p>'
             "<h1>Diagrama Entidad-Relación<br>Aeropuerto y Aerolíneas</h1>"
             '<p class="lead">Tu diagrama, con las correcciones aplicadas. '
             'Pulsa cualquier tabla de la lista para localizarla arriba. '
             'Los campos en <span style="color:var(--nuevo);font-weight:600">'
             "naranja</span> son los que resuelven cada corrección.</p></header>")

    o.append('<div class="barra">'
             '<button id="fit" type="button">Ajustar</button>'
             '<button id="menos" type="button">&minus;</button>'
             '<button id="mas" type="button">+</button>'
             '<button id="cien" type="button">100 %</button>'
             '<span class="hint">Arrastra para mover · rueda para acercar</span>'
             "</div>")
    o.append('<div id="lienzo"><div id="mundo">' + s + "</div></div>")

    # ---- correcciones ----
    o.append('<section><h2>Tus correcciones</h2>'
             '<p class="sub">Lo que pediste, y dónde está en el diagrama.</p>'
             '<div class="g">')
    for tit, antes, ahora, ir in (
        ("Aerolínea: fuera precio, dentro permiso",
         "Precio DECIMAL(10,2)",
         "Permiso_operacion, Autoridad_emisora, Fecha_permiso, "
         "Fecha_caducidad_permiso", "AEROLINEA"),
        ("Vuelo: inicio y destino, no país",
         "Pais VARCHAR(100)",
         "ID_Aeropuerto_Inicio, ID_Aeropuerto_Destino", "VUELO"),
        ("Pasajero: sin boleto",
         "Boleto VARCHAR(50)",
         "Entidad BOLETO propia, con el precio", "BOLETO"),
        ("Azafata: mucho más detallada, con idiomas",
         "4 campos",
         "15 campos + IDIOMA y AZAFATA_IDIOMA", "AZAFATA"),
    ):
        o.append(f'<div class="c" data-ir="{ir}"><b>{escape(tit)}</b>'
                 f'<s>{escape(antes)}</s><br><code>{escape(ahora)}</code></div>')
    o.append("</div></section>")

    # ---- tabla de entidades ----
    o.append('<section><h2>Las 15 tablas</h2>'
             '<p class="sub">Cuántos campos tenía cada una en tu archivo y '
             'cuántos tiene ahora. Pulsa una fila para verla en el diagrama.</p>'
             '<div class="tw"><table><thead><tr><th>Tabla</th><th>Antes</th>'
             "<th>Ahora</th><th>Área</th></tr></thead><tbody>")
    for eid, (area, attrs) in D.DEF.items():
        antes = ORIGINAL.get(eid)
        etq = D.AREAS[area][2]
        cel = (f'<span class="chip">nueva</span>' if antes is None
               else f"{antes}")
        o.append(f'<tr data-ir="{eid}"><td class="e">{eid}</td>'
                 f'<td class="num">{cel}</td>'
                 f'<td class="num">{len(attrs)}</td>'
                 f"<td>{escape(etq)}</td></tr>")
    o.append("</tbody></table></div></section>")

    inf = D.INFORME
    o.append(f'<footer>{len(D.DEF)} tablas · {len(D.RELS)} relaciones · '
             f'{sum(len(v[1]) for v in D.DEF.values())} campos. '
             f'Trazado verificado: {inf["sobre_caja"]} líneas por encima de una '
             f'caja, {inf["cruces"]} cruces, {inf["solapes"]} solapamientos. '
             f'El archivo editable es <code>aeropuerto_ER_mario.drawio</code>.'
             "</footer></div>")
    o.append("<script>"
             + JS.replace("__W__", str(W)).replace("__H__", str(H))
             + "</script>")
    return "\n".join(o)


if __name__ == "__main__":
    HTML_OUT.write_text(build(), encoding="utf-8")
    print(f"OK  {SVG_OUT.name} y {HTML_OUT.name} "
          f"({HTML_OUT.stat().st_size // 1024} KB)")
