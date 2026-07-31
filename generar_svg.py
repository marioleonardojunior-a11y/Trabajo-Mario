"""Genera aeropuerto_ER.svg desde el mismo modelo que el .vsdx.

Sirve como vista previa y como formato alternativo: Visio tambien puede abrir
SVG (Archivo > Abrir) y convertirlo en formas editables.
"""

from xml.sax.saxutils import escape

import modelo as M

DPI = 72.0  # pulgadas -> unidades SVG


def X(v):
    return round(v * DPI, 2)


def Y(v):
    """SVG crece hacia abajo; el modelo, hacia arriba."""
    return round((M.PAGE_H - v) * DPI, 2)


def build():
    W, H = X(M.PAGE_W), X(M.PAGE_H)
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Calibri, Carlito, DejaVu Sans, sans-serif">',
        '<style>'
        '.hdr{font-weight:700;fill:#fff;font-size:9.7px}'
        '.sub{font-style:italic;fill:#E3ECF5;font-size:6.1px}'
        '.pk{font-weight:700;text-decoration:underline;font-size:7.6px;fill:#1A1A1A}'
        '.fk{font-style:italic;font-size:7.6px;fill:#1A1A1A}'
        '.at{font-size:7.6px;fill:#1A1A1A}'
        '.nt{font-style:italic;font-size:6.1px;fill:#8A8A8A}'
        '.card{font-weight:700;fill:#B02418;font-size:8.3px;text-anchor:middle}'
        '.rel{font-style:italic;fill:#44586B;font-size:6.8px;text-anchor:middle}'
        '.ttl{font-weight:700;fill:#1F3864;font-size:18.7px}'
        '.stl{fill:#5A6B7B;font-size:9.7px}'
        '.lg{font-size:7.9px;fill:#1A1A1A}'
        '.lgb{font-weight:700;font-size:8.6px;fill:#1F3864}'
        '</style>',
        f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]

    # --- Relaciones ---
    for rel in M.RELATIONSHIPS:
        pts = " ".join(f"{X(x)},{Y(y)}" for x, y in rel["points"])
        dash = ' stroke-dasharray="6 4"' if rel.get("recursive") else ""
        o.append(
            f'<polyline points="{pts}" fill="none" stroke="#5A6B7B" '
            f'stroke-width="0.9" stroke-linejoin="round"{dash}/>'
        )

        p = rel["points"]
        for pt, nb, txt in ((p[0], p[1], rel["card"][0]), (p[-1], p[-2], rel["card"][1])):
            dx, dy = nb[0] - pt[0], nb[1] - pt[1]
            n = (dx * dx + dy * dy) ** 0.5 or 1.0
            ux, uy = dx / n, dy / n
            cx = pt[0] + ux * 0.26 - uy * 0.14
            cy = pt[1] + uy * 0.26 + ux * 0.14
            o.append(f'<text class="card" x="{X(cx)}" y="{Y(cy) + 3}">{txt}</text>')

        best = M.label_segment(p)
        mx = (p[best][0] + p[best + 1][0]) / 2
        my = (p[best][1] + p[best + 1][1]) / 2
        label = rel["name"]
        w = len(label) * 3.3 + 8
        o.append(
            f'<rect x="{X(mx) - w / 2}" y="{Y(my) - 12.5}" width="{w}" height="10" '
            f'fill="#FFFFFF"/>'
        )
        o.append(f'<text class="rel" x="{X(mx)}" y="{Y(my) - 4.5}">{escape(label)}</text>')

    # --- Entidades ---
    for e in M.ENTITIES:
        hdr, body, _ = M.AREAS[e["area"]]
        l, b, r, t = M.rect(e)
        h = M.box_height(e)
        dash = ' stroke-dasharray="5 3"' if e.get("weak") else ""
        o.append(f'<g class="ent" id="ent-{e["id"]}" data-id="{e["id"]}">')
        o.append(
            f'<rect x="{X(l)}" y="{Y(t)}" width="{X(M.BOX_W)}" height="{X(h)}" '
            f'rx="6" fill="{body}" stroke="{hdr}" stroke-width="0.9"{dash}/>'
        )
        o.append(
            f'<path d="M {X(l)} {Y(t - M.HEADER_H)} L {X(l)} {Y(t) + 6} '
            f'A 6 6 0 0 1 {X(l) + 6} {Y(t)} L {X(r) - 6} {Y(t)} '
            f'A 6 6 0 0 1 {X(r)} {Y(t) + 6} L {X(r)} {Y(t - M.HEADER_H)} Z" '
            f'fill="{hdr}" stroke="{hdr}" stroke-width="0.9"{dash}/>'
        )
        cx = (l + r) / 2
        if e.get("subtitle"):
            o.append(f'<text class="hdr" x="{X(cx)}" y="{Y(t - 0.24)}" '
                     f'text-anchor="middle">{escape(e["id"])}</text>')
            o.append(f'<text class="sub" x="{X(cx)}" y="{Y(t - 0.42)}" '
                     f'text-anchor="middle">{escape(e["subtitle"])}</text>')
        else:
            o.append(f'<text class="hdr" x="{X(cx)}" y="{Y(t - 0.36)}" '
                     f'text-anchor="middle">{escape(e["id"])}</text>')

        y = t - M.HEADER_H - 0.21
        for a in e["attrs"]:
            k = a["kind"]
            cls = "pk" if k in (M.PK, M.PFK) else ("fk" if k == M.FK else "at")
            marker = k if k else ""
            o.append(f'<text class="at" x="{X(l + 0.1)}" y="{Y(y)}" '
                     f'font-weight="700" fill="#6B7C8C" font-size="6.6px">{marker}</text>')
            o.append(f'<text class="{cls}" x="{X(l + 0.42)}" y="{Y(y)}">'
                     f'{escape(a["name"])}</text>')
            if a["note"]:
                o.append(f'<text class="nt" x="{X(r - 0.1)}" y="{Y(y)}" '
                         f'text-anchor="end">{escape(a["note"])}</text>')
            y -= M.ATTR_H
        o.append('</g>')

    # --- Titulo ---
    o.append(f'<text class="ttl" x="{X(1.5)}" y="{Y(M.PAGE_H - 1.00)}">'
             f'{escape(M.TITLE)}</text>')
    o.append(f'<text class="stl" x="{X(1.5)}" y="{Y(M.PAGE_H - 1.48)}">'
             f'{escape(M.SUBTITLE)}</text>')

    # --- Leyenda ---
    lg_l, lg_b, lg_w, lg_h = M.LEGEND_BOX
    o.append(f'<rect x="{X(lg_l)}" y="{Y(lg_b + lg_h)}" width="{X(lg_w)}" '
             f'height="{X(lg_h)}" rx="4" fill="#FBFBFD" stroke="#B9C4CF" stroke-width="0.8"/>')
    paso = (lg_h - 0.5) / max(len(M.LEGEND) - 1, 1)
    yy = lg_b + lg_h - 0.32
    for i, txt in enumerate(M.LEGEND):
        cls = "lgb" if i == 0 else "lg"
        o.append(f'<text class="{cls}" x="{X(lg_l + 0.22)}" y="{Y(yy)}">{escape(txt)}</text>')
        yy -= paso

    # --- Areas funcionales (caja propia) ---
    ar_l, ar_b, ar_w, ar_h = M.AREAS_BOX
    o.append(f'<rect x="{X(ar_l)}" y="{Y(ar_b + ar_h)}" width="{X(ar_w)}" '
             f'height="{X(ar_h)}" rx="4" fill="#FBFBFD" stroke="#B9C4CF" stroke-width="0.8"/>')
    paso = (ar_h - 0.5) / (len(M.AREAS) + 1)
    yy = ar_b + ar_h - 0.32
    o.append(f'<text class="lgb" x="{X(ar_l + 0.22)}" y="{Y(yy)}">Areas funcionales</text>')
    yy -= paso * 1.4
    for key, (hc, bc, label) in M.AREAS.items():
        o.append(f'<rect x="{X(ar_l + 0.24)}" y="{Y(yy + 0.16)}" width="{X(0.30)}" '
                 f'height="{X(0.20)}" fill="{hc}" stroke="{hc}"/>')
        o.append(f'<text class="lg" x="{X(ar_l + 0.68)}" y="{Y(yy + 0.02)}">'
                 f'{escape(label)}</text>')
        yy -= paso

    # --- Notas ---
    nt_l, nt_b, nt_w, nt_h = M.NOTES_BOX
    o.append(f'<rect x="{X(nt_l)}" y="{Y(nt_b + nt_h)}" width="{X(nt_w)}" '
             f'height="{X(nt_h)}" rx="4" fill="#FBFBFD" stroke="#B9C4CF" stroke-width="0.8"/>')
    paso = (nt_h - 0.46) / max(len(M.NOTES) - 1, 1)
    yy = nt_b + nt_h - 0.30
    for i, ln in enumerate(M.NOTES):
        cls = "lgb" if i == 0 else "lg"
        o.append(f'<text class="{cls}" x="{X(nt_l + 0.22)}" y="{Y(yy)}">{escape(ln)}</text>')
        yy -= paso

    o.append("</svg>")
    return "\n".join(o)


def cajas_svg():
    """Caja de cada entidad en coordenadas SVG, para el visor HTML."""
    out = {}
    for e in M.ENTITIES:
        l, b, r, t = M.rect(e)
        out[e["id"]] = {"x": X(l), "y": Y(t), "w": X(r - l), "h": X(t - b)}
    return out


if __name__ == "__main__":
    with open("aeropuerto_ER.svg", "w", encoding="utf-8") as f:
        f.write(build())
    print("OK  aeropuerto_ER.svg")
