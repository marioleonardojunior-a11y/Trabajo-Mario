"""Genera aeropuerto_ER.html: el diagrama para abrir en el navegador.

Pagina autocontenida (sin recursos externos) con el SVG incrustado y un visor
con zoom y arrastre, mas la referencia completa del esquema.
"""

import json
import pathlib
import re
from xml.sax.saxutils import escape

import modelo as M
import generar_svg

SALIDA = pathlib.Path(__file__).with_name("aeropuerto_ER.html")
REPO = "https://github.com/marioleonardojunior-a11y/Trabajo-Mario"

CSS = """
:root {
  --paper:#F4F7FA; --surface:#FFFFFF; --surface-2:#EDF2F7;
  --ink:#0F1720; --muted:#5A6B7C; --line:#D5DEE7;
  --acc:#1F4E79; --acc-soft:#E3ECF5; --hi:#C2410C;
  --infra:#1F4E79; --oper:#0F6B5C; --comercial:#B35C00; --personal:#5B2C8D;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
  --r:10px;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper:#0B1118; --surface:#131C25; --surface-2:#1A242F;
    --ink:#E3EBF2; --muted:#93A4B5; --line:#25313D;
    --acc:#7FB0DC; --acc-soft:#16283A; --hi:#F59E5B;
    --infra:#6FA3D6; --oper:#4FBFA8; --comercial:#E0913F; --personal:#A98AD8;
  }
}
:root[data-theme="dark"] {
  --paper:#0B1118; --surface:#131C25; --surface-2:#1A242F;
  --ink:#E3EBF2; --muted:#93A4B5; --line:#25313D;
  --acc:#7FB0DC; --acc-soft:#16283A; --hi:#F59E5B;
  --infra:#6FA3D6; --oper:#4FBFA8; --comercial:#E0913F; --personal:#A98AD8;
}
:root[data-theme="light"] {
  --paper:#F4F7FA; --surface:#FFFFFF; --surface-2:#EDF2F7;
  --ink:#0F1720; --muted:#5A6B7C; --line:#D5DEE7;
  --acc:#1F4E79; --acc-soft:#E3ECF5; --hi:#C2410C;
  --infra:#1F4E79; --oper:#0F6B5C; --comercial:#B35C00; --personal:#5B2C8D;
}

* { box-sizing:border-box; }
body {
  margin:0; background:var(--paper); color:var(--ink);
  font-family:var(--sans); font-size:16px; line-height:1.6;
  -webkit-font-smoothing:antialiased;
}
.envoltura { max-width:1240px; margin:0 auto; padding:0 24px; }

/* ---------- cabecera ---------- */
.cabecera { padding:56px 0 32px; display:flex; flex-direction:column; gap:14px; }
.eyebrow {
  font-family:var(--mono); font-size:11.5px; letter-spacing:.16em;
  text-transform:uppercase; color:var(--acc); margin:0;
}
h1 {
  margin:0; font-size:clamp(30px,4.4vw,46px); line-height:1.1;
  letter-spacing:-.022em; font-weight:660; text-wrap:balance;
}
.entradilla { margin:0; max-width:62ch; color:var(--muted); font-size:17px; }
.cifras { display:flex; flex-wrap:wrap; gap:0; margin-top:10px;
  border:1px solid var(--line); border-radius:var(--r); background:var(--surface);
  overflow:hidden; }
.cifra { padding:12px 20px; border-right:1px solid var(--line); flex:1 1 auto;
  min-width:132px; }
.cifra:last-child { border-right:0; }
.cifra b { display:block; font-family:var(--mono); font-size:22px; font-weight:620;
  letter-spacing:-.02em; font-variant-numeric:tabular-nums; }
.cifra span { font-size:12px; color:var(--muted); letter-spacing:.03em; }

/* ---------- visor ---------- */
.visor { margin:8px 0 8px; }
.barra {
  display:flex; align-items:center; gap:8px; flex-wrap:wrap;
  padding:8px 10px; border:1px solid var(--line); border-bottom:0;
  border-radius:var(--r) var(--r) 0 0; background:var(--surface);
}
.barra button {
  font:inherit; font-size:13px; font-family:var(--mono);
  padding:6px 12px; border-radius:7px; border:1px solid var(--line);
  background:var(--surface-2); color:var(--ink); cursor:pointer;
}
.barra button:hover { border-color:var(--acc); color:var(--acc); }
.barra button:focus-visible { outline:2px solid var(--acc); outline-offset:2px; }
.pista-uso { margin-left:auto; font-size:12.5px; color:var(--muted); }
#lienzo {
  position:relative; height:min(72vh,760px); overflow:hidden;
  border:1px solid var(--line); border-radius:0 0 var(--r) var(--r);
  background:var(--surface); cursor:grab; touch-action:none;
}
#lienzo.arrastrando { cursor:grabbing; }
#mundo { position:absolute; top:0; left:0; transform-origin:0 0; }
#mundo svg { display:block; }
#lienzo .ent { cursor:pointer; }
#lienzo .ent.destacada > rect:first-of-type {
  stroke:var(--hi); stroke-width:5;
}
@media (prefers-reduced-motion:no-preference) {
  #lienzo .ent.destacada > rect:first-of-type { animation:latido 1.1s ease-out 2; }
  @keyframes latido { 0%,100% { stroke-width:5; } 50% { stroke-width:12; } }
}

/* ---------- secciones ---------- */
section { padding:44px 0 8px; }
h2 {
  margin:0 0 6px; font-size:23px; letter-spacing:-.015em; font-weight:640;
}
.sub-sec { margin:0 0 22px; color:var(--muted); font-size:15px; max-width:66ch; }

.buscador { display:flex; gap:10px; align-items:center; margin-bottom:22px; }
.buscador input {
  flex:1; font:inherit; font-family:var(--mono); font-size:14px;
  padding:10px 14px; border-radius:8px;
  border:1px solid var(--line); background:var(--surface); color:var(--ink);
}
.buscador input:focus-visible { outline:2px solid var(--acc); outline-offset:1px; }
.contador { font-family:var(--mono); font-size:13px; color:var(--muted);
  font-variant-numeric:tabular-nums; white-space:nowrap; }

.grupo { margin-bottom:34px; }
.grupo-tit {
  display:flex; align-items:center; gap:9px; margin-bottom:14px;
  font-family:var(--mono); font-size:12px; letter-spacing:.12em;
  text-transform:uppercase; color:var(--muted);
}
.punto { width:11px; height:11px; border-radius:3px; flex:none; }

.rejilla { display:grid; gap:16px;
  grid-template-columns:repeat(auto-fill,minmax(290px,1fr)); }
.tarjeta {
  border:1px solid var(--line); border-radius:var(--r); overflow:hidden;
  background:var(--surface); display:flex; flex-direction:column;
  text-align:left; font:inherit; color:inherit; cursor:pointer; padding:0;
}
.tarjeta:hover { border-color:var(--acc); }
.tarjeta:focus-visible { outline:2px solid var(--acc); outline-offset:2px; }
.tarjeta-cab { padding:9px 13px; color:#fff; }
.tarjeta-cab b { font-family:var(--mono); font-size:13.5px; letter-spacing:.02em;
  font-weight:640; }
.tarjeta-cab i { display:block; font-size:11px; opacity:.85; font-style:italic; }
.tarjeta ul { list-style:none; margin:0; padding:9px 13px 12px;
  display:flex; flex-direction:column; gap:2px; }
.tarjeta li { display:flex; align-items:baseline; gap:8px;
  font-family:var(--mono); font-size:12.5px; }
.marca {
  flex:none; width:22px; font-size:9.5px; font-weight:700; letter-spacing:.04em;
  color:var(--muted); padding-top:1px;
}
.n-pk { font-weight:700; text-decoration:underline; text-underline-offset:2px; }
.n-fk { font-style:italic; }
.nota { margin-left:auto; font-size:10.5px; color:var(--muted);
  font-style:italic; text-align:right; }

/* ---------- tabla de relaciones ---------- */
.marco-tabla { overflow-x:auto; border:1px solid var(--line);
  border-radius:var(--r); background:var(--surface); }
table { border-collapse:collapse; width:100%; font-size:13.5px; }
th, td { text-align:left; padding:9px 14px; border-bottom:1px solid var(--line);
  white-space:nowrap; }
th { font-family:var(--mono); font-size:11px; letter-spacing:.1em;
  text-transform:uppercase; color:var(--muted); font-weight:600; }
tr:last-child td { border-bottom:0; }
td.ent-col { font-family:var(--mono); font-size:12.5px; }
td.card-col { font-family:var(--mono); color:var(--hi); font-weight:650;
  font-variant-numeric:tabular-nums; }
td.rel-col { font-style:italic; color:var(--muted); }

/* ---------- reglas ---------- */
.reglas { list-style:none; margin:0; padding:0; display:flex;
  flex-direction:column; gap:12px; counter-reset:r; }
.reglas li {
  display:grid; grid-template-columns:auto 1fr; gap:14px; align-items:start;
  padding:15px 18px; border:1px solid var(--line); border-radius:var(--r);
  background:var(--surface); max-width:none;
}
.reglas li::before {
  counter-increment:r; content:counter(r,decimal-leading-zero);
  font-family:var(--mono); font-size:12px; color:var(--acc); font-weight:650;
  padding-top:3px;
}
.reglas code { font-family:var(--mono); font-size:.9em;
  background:var(--acc-soft); padding:1px 5px; border-radius:4px; }

footer { padding:40px 0 60px; color:var(--muted); font-size:13.5px;
  border-top:1px solid var(--line); margin-top:44px; }
footer a { color:var(--acc); }
"""

JS = """
(function () {
  var lienzo = document.getElementById('lienzo');
  var mundo = document.getElementById('mundo');
  var W = ANCHO_SVG, H = ALTO_SVG;
  var esc = 1, tx = 0, ty = 0;

  function aplicar() {
    mundo.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + esc + ')';
  }
  function ajustar() {
    var c = lienzo.getBoundingClientRect();
    esc = Math.min(c.width / W, c.height / H) * 0.97;
    tx = (c.width - W * esc) / 2;
    ty = (c.height - H * esc) / 2;
    aplicar();
  }
  function zoom(f, cx, cy) {
    var c = lienzo.getBoundingClientRect();
    if (cx === undefined) { cx = c.width / 2; cy = c.height / 2; }
    var nuevo = Math.min(Math.max(esc * f, 0.04), 8);
    f = nuevo / esc;
    tx = cx - (cx - tx) * f;
    ty = cy - (cy - ty) * f;
    esc = nuevo;
    aplicar();
  }

  document.getElementById('mas').onclick = function () { zoom(1.3); };
  document.getElementById('menos').onclick = function () { zoom(1 / 1.3); };
  document.getElementById('ajustar').onclick = ajustar;
  document.getElementById('cien').onclick = function () {
    var c = lienzo.getBoundingClientRect();
    var cx = c.width / 2, cy = c.height / 2;
    zoom(1 / esc, cx, cy);
  };

  lienzo.addEventListener('wheel', function (e) {
    e.preventDefault();
    var c = lienzo.getBoundingClientRect();
    zoom(Math.pow(0.999, e.deltaY), e.clientX - c.left, e.clientY - c.top);
  }, { passive: false });

  var pt = null;
  lienzo.addEventListener('pointerdown', function (e) {
    pt = { x: e.clientX, y: e.clientY, tx: tx, ty: ty };
    lienzo.setPointerCapture(e.pointerId);
    lienzo.classList.add('arrastrando');
  });
  lienzo.addEventListener('pointermove', function (e) {
    if (!pt) return;
    tx = pt.tx + (e.clientX - pt.x);
    ty = pt.ty + (e.clientY - pt.y);
    aplicar();
  });
  function soltar() { pt = null; lienzo.classList.remove('arrastrando'); }
  lienzo.addEventListener('pointerup', soltar);
  lienzo.addEventListener('pointercancel', soltar);

  // Centrar y resaltar una entidad concreta
  var CAJAS = CAJAS_JSON;
  var previa = null;
  function enfocar(id) {
    var caja = CAJAS[id];
    if (!caja) return;
    var c = lienzo.getBoundingClientRect();
    esc = Math.min(c.width / (caja.w * 2.1), c.height / (caja.h * 1.5), 1.15);
    tx = c.width / 2 - (caja.x + caja.w / 2) * esc;
    ty = c.height / 2 - (caja.y + caja.h / 2) * esc;
    aplicar();
    if (previa) previa.classList.remove('destacada');
    var g = document.getElementById('ent-' + id);
    if (g) { g.classList.add('destacada'); previa = g; }
    lienzo.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  Array.prototype.forEach.call(document.querySelectorAll('.tarjeta'), function (b) {
    b.addEventListener('click', function () { enfocar(b.dataset.id); });
  });
  Array.prototype.forEach.call(document.querySelectorAll('#lienzo .ent'), function (g) {
    g.addEventListener('click', function () { enfocar(g.dataset.id); });
  });

  // Filtro del esquema
  var caja = document.getElementById('filtro');
  var cont = document.getElementById('contador');
  var total = document.querySelectorAll('.tarjeta').length;
  caja.addEventListener('input', function () {
    var q = caja.value.trim().toLowerCase();
    var vistas = 0;
    Array.prototype.forEach.call(document.querySelectorAll('.tarjeta'), function (t) {
      var ok = !q || t.dataset.busca.indexOf(q) !== -1;
      t.style.display = ok ? '' : 'none';
      if (ok) vistas++;
    });
    Array.prototype.forEach.call(document.querySelectorAll('.grupo'), function (g) {
      var algo = g.querySelector('.tarjeta:not([style*="none"])');
      g.style.display = algo ? '' : 'none';
    });
    cont.textContent = vistas + ' / ' + total;
  });

  window.addEventListener('resize', ajustar);
  ajustar();
})();
"""


def _svg_inline():
    """SVG listo para incrustar: sus reglas CSS se limitan al visor para que no
    choquen con las clases de la pagina."""
    svg = pathlib.Path("aeropuerto_ER.svg").read_text(encoding="utf-8")
    m = re.search(r"<style>(.*?)</style>", svg, re.S)
    reglas = re.sub(r"(^|\})\s*\.([a-z-]+)\s*\{",
                    lambda g: (g.group(1) or "") + "#lienzo ." + g.group(2) + "{",
                    m.group(1))
    svg = svg[:m.start()] + "<style>" + reglas + "</style>" + svg[m.end():]
    ancho = float(re.search(r'width="([\d.]+)"', svg).group(1))
    alto = float(re.search(r'height="([\d.]+)"', svg).group(1))
    return svg, ancho, alto


def _tarjeta(e):
    hdr = M.AREAS[e["area"]][0]
    busca = (e["id"] + " " + " ".join(a["name"] for a in e["attrs"])).lower()
    filas = []
    for a in e["attrs"]:
        cls = "n-pk" if a["kind"] in (M.PK, M.PFK) else (
            "n-fk" if a["kind"] == M.FK else "")
        nota = f'<span class="nota">{escape(a["note"])}</span>' if a["note"] else ""
        filas.append(
            f'<li><span class="marca">{a["kind"]}</span>'
            f'<span class="{cls}">{escape(a["name"])}</span>{nota}</li>'
        )
    sub = f'<i>{escape(e["subtitle"])}</i>' if e.get("subtitle") else ""
    return (
        f'<button class="tarjeta" data-id="{e["id"]}" data-busca="{escape(busca)}" '
        f'title="Ver {e["id"]} en el diagrama">'
        f'<div class="tarjeta-cab" style="background:{hdr}">'
        f'<b>{e["id"]}</b>{sub}</div>'
        f'<ul>{"".join(filas)}</ul></button>'
    )


def build():
    svg, ancho, alto = _svg_inline()
    n_attr = sum(len(e["attrs"]) for e in M.ENTITIES)
    n_pk = sum(1 for e in M.ENTITIES for a in e["attrs"]
               if a["kind"] in (M.PK, M.PFK))
    inf = M.INFORME_RUTAS

    o = []
    o.append(f"<title>Diagrama E-R — Gestion de un Aeropuerto</title>")
    o.append(f"<style>{CSS}</style>")

    o.append('<div class="envoltura">')
    o.append('<header class="cabecera">')
    o.append('<p class="eyebrow">Modelo de datos · 3ª forma normal</p>')
    o.append("<h1>Diagrama Entidad-Relación<br>Gestión de un Aeropuerto</h1>")
    o.append('<p class="entradilla">Modelo lógico relacional completo: '
             'infraestructura aeroportuaria, operación aérea y flota, venta y '
             'pasaje, y personal de tierra y tripulación. Pulsa cualquier '
             'entidad para localizarla en el diagrama.</p>')
    o.append('<div class="cifras">')
    for val, et in ((len(M.ENTITIES), "entidades"),
                    (len(M.RELATIONSHIPS), "relaciones"),
                    (n_attr, "atributos"),
                    (n_pk, "claves primarias"),
                    (inf["cruces"], "cruces de línea")):
        o.append(f'<div class="cifra"><b>{val}</b><span>{et}</span></div>')
    o.append("</div></header>")

    # ---- visor ----
    o.append('<div class="visor">')
    o.append('<div class="barra">'
             '<button id="ajustar" type="button">Ajustar</button>'
             '<button id="menos" type="button">&minus;</button>'
             '<button id="mas" type="button">+</button>'
             '<button id="cien" type="button">100 %</button>'
             '<span class="pista-uso">Arrastra para mover · rueda para acercar</span>'
             "</div>")
    o.append('<div id="lienzo"><div id="mundo">')
    o.append(svg)
    o.append("</div></div></div>")

    # ---- esquema ----
    o.append('<section><h2>Esquema completo</h2>')
    o.append('<p class="sub-sec">Las 26 tablas con todos sus campos. '
             '<b>PK</b> clave primaria, <b>FK</b> clave ajena, '
             '<b>PF</b> clave primaria compuesta que además es ajena, '
             '<b>UK</b> clave alternativa.</p>')
    o.append('<div class="buscador">'
             '<input id="filtro" type="search" placeholder="Filtrar por tabla o campo… '
             '(p. ej. licencia, permiso, idioma)" aria-label="Filtrar esquema">'
             f'<span class="contador" id="contador">{len(M.ENTITIES)} / '
             f'{len(M.ENTITIES)}</span></div>')
    for clave, (hdr, cuerpo, etiqueta) in M.AREAS.items():
        ents = [e for e in M.ENTITIES if e["area"] == clave]
        o.append('<div class="grupo">')
        o.append(f'<div class="grupo-tit"><span class="punto" '
                 f'style="background:{hdr}"></span>{escape(etiqueta)} '
                 f'· {len(ents)}</div>')
        o.append('<div class="rejilla">')
        o.extend(_tarjeta(e) for e in ents)
        o.append("</div></div>")
    o.append("</section>")

    # ---- relaciones ----
    o.append('<section><h2>Relaciones</h2>')
    o.append('<p class="sub-sec">Cada fila es una clave ajena del modelo. '
             'La cardinalidad se lee de izquierda a derecha.</p>')
    o.append('<div class="marco-tabla"><table><thead><tr>'
             "<th>Desde</th><th>Card.</th><th>Hacia</th><th>Relación</th>"
             "</tr></thead><tbody>")
    for r in M.RELATIONSHIPS:
        card = f'{r["card"][0]} — {r["card"][1]}'
        o.append(f'<tr><td class="ent-col">{r["from"]}</td>'
                 f'<td class="card-col">{card}</td>'
                 f'<td class="ent-col">{r["to"]}</td>'
                 f'<td class="rel-col">{escape(r["name"])}</td></tr>')
    o.append("</tbody></table></div></section>")

    # ---- reglas ----
    o.append('<section><h2>Reglas de negocio</h2>')
    o.append('<p class="sub-sec">Las decisiones de modelado que sostienen el '
             'diagrama, y por qué se tomaron.</p>')
    o.append('<ul class="reglas">')
    texto = []
    actual = None
    for ln in M.NOTES[2:]:
        if re.match(r"^\d+\.\s", ln.strip()):
            if actual:
                texto.append(actual)
            actual = re.sub(r"^\d+\.\s*", "", ln.strip())
        elif actual is not None:
            actual += " " + ln.strip()
    if actual:
        texto.append(actual)
    for t in texto:
        t = escape(t)
        t = re.sub(r"\b([A-Z][A-Z_]{3,})\b", r"<code>\1</code>", t)
        o.append(f"<li><span>{t}</span></li>")
    o.append("</ul></section>")

    o.append(f'<footer>Generado desde <code>modelo.py</code>: la misma fuente '
             f'produce el archivo de Visio (.vsdx), el SVG y esta pagina. '
             f'El trazado de los conectores lo resuelve un router automatico '
             f'que verifica que ninguna linea pise una caja '
             f'({inf["sobre_caja"]}) y minimiza los cruces ({inf["cruces"]}). '
             f'Codigo y archivos en <a href="{REPO}">GitHub</a>.</footer>')
    o.append("</div>")

    js = (JS.replace("ANCHO_SVG", str(ancho))
            .replace("ALTO_SVG", str(alto))
            .replace("CAJAS_JSON", json.dumps(generar_svg.cajas_svg())))
    o.append(f"<script>{js}</script>")
    return "\n".join(o)


if __name__ == "__main__":
    SALIDA.write_text(build(), encoding="utf-8")
    print(f"OK  {SALIDA.name}  ({SALIDA.stat().st_size // 1024} KB)")
