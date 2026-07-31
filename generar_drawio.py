"""Genera aeropuerto_ER.drawio desde el mismo modelo que el resto de formatos.

Se abre en draw.io / diagrams.net (Archivo > Abrir desde > Dispositivo) y todas
las tablas y lineas quedan editables.

Cada entidad es un `swimlane` con `childLayout=stackLayout`: es la forma de
"tabla" clasica de draw.io, de modo que al arrastrar una fila o cambiar el alto
la lista se recoloca sola. Cada fila es un punto de conexion valido.
"""

import pathlib
from xml.sax.saxutils import escape, quoteattr

import modelo as M

SALIDA = pathlib.Path(__file__).with_name("aeropuerto_ER.drawio")

ESCALA = 60.0                       # pulgadas -> unidades de draw.io
FILA_H = M.ATTR_H * ESCALA          # 18
CAB_H = M.HEADER_H * ESCALA         # 33
ANCHO = M.BOX_W * ESCALA            # 348


def X(v):
    return round(v * ESCALA, 2)


def Y(v):
    """draw.io crece hacia abajo; el modelo, hacia arriba."""
    return round((M.PAGE_H - v) * ESCALA, 2)


def _estilo_entidad(ent):
    hdr, cuerpo, _ = M.AREAS[ent["area"]]
    guion = "dashed=1;dashPattern=8 4;" if ent.get("weak") else "dashed=0;"
    return (
        "swimlane;html=1;fontStyle=1;childLayout=stackLayout;horizontal=1;"
        f"startSize={CAB_H:.0f};horizontalStack=0;resizeParent=1;"
        "resizeParentMax=0;resizeLast=0;collapsible=1;marginBottom=0;"
        "whiteSpace=wrap;verticalAlign=middle;align=center;fontSize=13;"
        f"fillColor={hdr};fontColor=#FFFFFF;strokeColor={hdr};{guion}"
        "swimlaneFillColor=" + cuerpo + ";arcSize=6;rounded=1;"
    )


def _estilo_fila(ent):
    _, cuerpo, _ = M.AREAS[ent["area"]]
    return (
        "text;html=1;strokeColor=none;align=left;verticalAlign=middle;"
        "spacingLeft=6;spacingRight=6;overflow=hidden;rotatable=0;"
        "points=[[0,0.5],[1,0.5]];portConstraint=eastwest;whiteSpace=wrap;"
        f"fontSize=10;fillColor={cuerpo};fontColor=#1A1A1A;"
    )


def _texto_fila(a):
    """Etiqueta HTML de un atributo: PK en negrita y subrayado, FK en cursiva."""
    marca = a["kind"] or ""
    nombre = escape(a["name"])
    if a["kind"] in (M.PK, M.PFK):
        nombre = f"<b><u>{nombre}</u></b>"
    elif a["kind"] == M.FK:
        nombre = f"<i>{nombre}</i>"
    prefijo = f"<b>{marca}</b>&nbsp;&nbsp;" if marca else "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
    nota = ""
    if a["note"]:
        nota = (f'&nbsp;&nbsp;<font color="#8A8A8A" style="font-size:9px">'
                f'<i>{escape(a["note"])}</i></font>')
    return prefijo + nombre + nota


def _fraccion(rect, punto):
    """Punto de salida/entrada como fraccion 0..1 del lado de la caja."""
    l, b, r, t = rect
    fx = (punto[0] - l) / (r - l)
    fy = (t - punto[1]) / (t - b)      # draw.io mide desde arriba
    return round(min(max(fx, 0.0), 1.0), 4), round(min(max(fy, 0.0), 1.0), 4)


def build():
    o = []
    o.append('<mxfile host="app.diagrams.net" type="device">')
    o.append(f'  <diagram id="er-aeropuerto" name={quoteattr(M.TITLE)}>')
    o.append(
        f'    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" '
        f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{X(M.PAGE_W):.0f}" pageHeight="{X(M.PAGE_H):.0f}" '
        f'math="0" shadow="0">'
    )
    o.append("      <root>")
    o.append('        <mxCell id="0" />')
    o.append('        <mxCell id="1" parent="0" />')

    # ---- Titulo ----
    o.append(
        f'        <mxCell id="titulo" value={quoteattr(M.TITLE)} '
        f'style="text;html=1;align=left;verticalAlign=middle;fontSize=30;'
        f'fontStyle=1;fontColor=#1F3864;strokeColor=none;fillColor=none;" '
        f'vertex="1" parent="1">'
    )
    o.append(f'          <mxGeometry x="{X(M.MARGEN_X)}" y="{Y(M.PAGE_H - 1.25)}" '
             f'width="1600" height="40" as="geometry" />')
    o.append("        </mxCell>")
    o.append(
        f'        <mxCell id="subtitulo" value={quoteattr(M.SUBTITLE)} '
        f'style="text;html=1;align=left;verticalAlign=middle;fontSize=14;'
        f'fontColor=#5A6B7B;strokeColor=none;fillColor=none;" '
        f'vertex="1" parent="1">'
    )
    o.append(f'          <mxGeometry x="{X(M.MARGEN_X)}" y="{Y(M.PAGE_H - 1.75)}" '
             f'width="1600" height="24" as="geometry" />')
    o.append("        </mxCell>")

    # ---- Entidades ----
    for e in M.ENTITIES:
        l, b, r, t = M.rect(e)
        eid = f"ent_{e['id']}"
        alto = CAB_H + FILA_H * len(e["attrs"])
        etiqueta = e["id"]
        if e.get("subtitle"):
            etiqueta += (f'<br><font style="font-size:9px"><i>'
                         f'{escape(e["subtitle"])}</i></font>')
        o.append(
            f'        <mxCell id="{eid}" value={quoteattr(etiqueta)} '
            f'style={quoteattr(_estilo_entidad(e))} vertex="1" parent="1">'
        )
        o.append(f'          <mxGeometry x="{X(l)}" y="{Y(t)}" '
                 f'width="{ANCHO:.0f}" height="{alto:.0f}" as="geometry" />')
        o.append("        </mxCell>")

        estilo_fila = _estilo_fila(e)
        for i, a in enumerate(e["attrs"]):
            o.append(
                f'        <mxCell id="{eid}_a{i}" value={quoteattr(_texto_fila(a))} '
                f'style={quoteattr(estilo_fila)} vertex="1" parent="{eid}">'
            )
            o.append(f'          <mxGeometry y="{CAB_H + i * FILA_H:.0f}" '
                     f'width="{ANCHO:.0f}" height="{FILA_H:.0f}" as="geometry" />')
            o.append("        </mxCell>")

    # ---- Relaciones ----
    # Se conservan los puntos calculados por el router, y los extremos se fijan
    # con exitX/entryX para que draw.io reproduzca el mismo trazado.
    for i, rel in enumerate(M.RELATIONSHIPS):
        pts = rel["points"]
        ra = M.RECTS[rel["from"]]
        rb = M.RECTS[rel["to"]]
        sx, sy = _fraccion(ra, pts[0])
        tx, ty = _fraccion(rb, pts[-1])
        guion = "dashed=1;" if rel.get("recursive") else "dashed=0;"
        estilo = (
            "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;"
            "startArrow=none;endArrow=none;strokeColor=#5A6B7B;strokeWidth=1.4;"
            f"exitX={sx};exitY={sy};exitDx=0;exitDy=0;exitPerimeter=0;"
            f"entryX={tx};entryY={ty};entryDx=0;entryDy=0;entryPerimeter=0;"
            f"fontSize=10;fontStyle=2;fontColor=#44586B;labelBackgroundColor=#FFFFFF;"
            f"{guion}"
        )
        rid = f"rel_{i}"
        o.append(
            f'        <mxCell id="{rid}" value={quoteattr(rel["name"])} '
            f'style={quoteattr(estilo)} edge="1" parent="1" '
            f'source="ent_{rel["from"]}" target="ent_{rel["to"]}">'
        )
        o.append('          <mxGeometry relative="1" as="geometry">')
        interiores = pts[1:-1]
        if interiores:
            o.append('            <Array as="points">')
            for x, y in interiores:
                o.append(f'              <mxPoint x="{X(x)}" y="{Y(y)}" />')
            o.append("            </Array>")
        o.append("          </mxGeometry>")
        o.append("        </mxCell>")

        # Cardinalidades como etiquetas ancladas a cada extremo
        for pos, txt in ((-1, rel["card"][0]), (1, rel["card"][1])):
            o.append(
                f'        <mxCell id="{rid}_c{pos}" value={quoteattr(txt)} '
                f'style="edgeLabel;html=1;align=center;verticalAlign=middle;'
                f'resizable=0;points=[];fontSize=11;fontStyle=1;fontColor=#B02418;" '
                f'vertex="1" connectable="0" parent="{rid}">'
            )
            o.append(f'          <mxGeometry x="{pos}" relative="1" as="geometry">')
            o.append('            <mxPoint as="offset" />')
            o.append("          </mxGeometry>")
            o.append("        </mxCell>")

    # ---- Leyenda, areas y notas ----
    def caja_texto(cid, caja, titulo, lineas, monoespaciada=False):
        x, y, w, h = caja
        cuerpo = "<br>".join(escape(t) if t else "&nbsp;" for t in lineas)
        valor = f"<b>{escape(titulo)}</b><br>&nbsp;<br>{cuerpo}"
        o.append(
            f'        <mxCell id="{cid}" value={quoteattr(valor)} '
            f'style="rounded=1;whiteSpace=wrap;html=1;align=left;'
            f'verticalAlign=top;spacing=8;fillColor=#FBFBFD;strokeColor=#B9C4CF;'
            f'fontSize=11;fontColor=#1A1A1A;arcSize=4;" vertex="1" parent="1">'
        )
        o.append(f'          <mxGeometry x="{X(x)}" y="{Y(y + h)}" '
                 f'width="{X(w)}" height="{X(h)}" as="geometry" />')
        o.append("        </mxCell>")

    caja_texto("notas", M.NOTES_BOX, M.NOTES[0], M.NOTES[2:])
    caja_texto("leyenda", M.LEGEND_BOX, M.LEGEND[0], M.LEGEND[2:])

    # Areas funcionales: marco + una muestra de color por area
    ax, ay, aw, ah = M.AREAS_BOX
    o.append(
        f'        <mxCell id="areas" value="&lt;b&gt;Areas funcionales&lt;/b&gt;" '
        f'style="rounded=1;whiteSpace=wrap;html=1;align=left;verticalAlign=top;'
        f'spacing=8;fillColor=#FBFBFD;strokeColor=#B9C4CF;fontSize=11;'
        f'fontColor=#1A1A1A;arcSize=4;" vertex="1" parent="1">'
    )
    o.append(f'          <mxGeometry x="{X(ax)}" y="{Y(ay + ah)}" '
             f'width="{X(aw)}" height="{X(ah)}" as="geometry" />')
    o.append("        </mxCell>")
    paso = (ah - 0.9) / len(M.AREAS)
    yy = ay + ah - 0.95
    for clave, (hdr, cuerpo, etiqueta) in M.AREAS.items():
        o.append(
            f'        <mxCell id="area_{clave}" value="" '
            f'style="rounded=0;html=1;fillColor={hdr};strokeColor={hdr};" '
            f'vertex="1" parent="1">'
        )
        o.append(f'          <mxGeometry x="{X(ax + 0.22)}" y="{Y(yy)}" '
                 f'width="{X(0.28):.0f}" height="{X(0.18):.0f}" as="geometry" />')
        o.append("        </mxCell>")
        o.append(
            f'        <mxCell id="area_lbl_{clave}" value={quoteattr(etiqueta)} '
            f'style="text;html=1;align=left;verticalAlign=middle;fontSize=11;'
            f'strokeColor=none;fillColor=none;" vertex="1" parent="1">'
        )
        o.append(f'          <mxGeometry x="{X(ax + 0.62)}" y="{Y(yy + 0.02)}" '
                 f'width="{X(aw - 0.8)}" height="{X(0.24):.0f}" as="geometry" />')
        o.append("        </mxCell>")
        yy -= paso

    o.append("      </root>")
    o.append("    </mxGraphModel>")
    o.append("  </diagram>")
    o.append("</mxfile>")
    return "\n".join(o)


if __name__ == "__main__":
    SALIDA.write_text(build(), encoding="utf-8")
    print(f"OK  {SALIDA.name}  ({SALIDA.stat().st_size // 1024} KB)")
