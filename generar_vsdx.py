"""Genera aeropuerto_ER.vsdx: un archivo Visio nativo, editable, sin dependencias.

Un .vsdx es un paquete OPC (ZIP) con partes XML. Se construye aqui a mano el
minimo necesario para que Visio lo abra con formas totalmente editables:

    [Content_Types].xml
    _rels/.rels
    docProps/{core,app,custom}.xml
    visio/document.xml            (+ _rels)
    visio/pages/pages.xml         (+ _rels)
    visio/pages/page1.xml
    visio/windows.xml
"""

import zipfile
from xml.sax.saxutils import escape

import modelo as M

NS = "http://schemas.microsoft.com/office/visio/2012/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

# Estilos de caracter reutilizables: (tamano_pulgadas, flags, color)
# flags: 1=negrita, 2=cursiva, 4=subrayado
CHAR_TITLE = (0.26, 1, "#1F3864")
CHAR_SUB = (0.135, 0, "#5A6B7B")
CHAR_HEADER = (0.135, 1, "#FFFFFF")
CHAR_SUBHEAD = (0.085, 2, "#E3ECF5")
CHAR_PK = (0.105, 5, "#1A1A1A")
CHAR_FK = (0.105, 2, "#1A1A1A")
CHAR_UK = (0.105, 0, "#1A1A1A")
CHAR_PLAIN = (0.105, 0, "#1A1A1A")
CHAR_NOTE = (0.085, 2, "#7A7A7A")
CHAR_CARD = (0.115, 1, "#B02418")
CHAR_RELNAME = (0.095, 2, "#44586B")
CHAR_LEGEND = (0.11, 0, "#1A1A1A")
CHAR_LEGEND_B = (0.12, 1, "#1F3864")


class ShapeIds:
    def __init__(self):
        self.n = 0

    def next(self):
        self.n += 1
        return self.n


def cell(name, value, unit=None):
    u = f' U="{unit}"' if unit else ""
    return f'<Cell N="{name}" V="{value}"{u}/>'


def char_section(runs):
    """runs: lista de (size, style, color) -> Section Character con una Row por run."""
    rows = []
    for ix, (size, style, color) in enumerate(runs):
        rows.append(
            f'<Row IX="{ix}">'
            f'{cell("Size", size)}{cell("Style", style)}{cell("Color", color)}'
            f'{cell("ColorTrans", 0)}'
            f"</Row>"
        )
    return f'<Section N="Character">{"".join(rows)}</Section>'


def para_section(halign):
    """halign: 0=izquierda, 1=centro, 2=derecha."""
    return (
        f'<Section N="Paragraph"><Row IX="0">{cell("HorzAlign", halign)}'
        f'{cell("SpLine", -1.2)}{cell("SpBefore", 0)}{cell("SpAfter", 0)}'
        f"</Row></Section>"
    )


def text_el(parts):
    """parts: lista de (indice_de_run, texto). Genera <Text> con marcas <cp/>."""
    out = []
    for ix, txt in parts:
        out.append(f'<cp IX="{ix}"/>{escape(txt)}')
    return f"<Text>{''.join(out)}</Text>"


def rect_geometry(w, h, no_fill=0, no_line=0, rounded=0.0):
    """Rectangulo en coordenadas locales, opcionalmente con esquinas superiores
    redondeadas (usado en la cabecera de cada entidad)."""
    c = f'{cell("NoFill", no_fill)}{cell("NoLine", no_line)}'
    if rounded > 0:
        r = rounded
        rows = [
            f'<Row T="MoveTo" IX="1">{cell("X", 0)}{cell("Y", 0)}</Row>',
            f'<Row T="LineTo" IX="2">{cell("X", w)}{cell("Y", 0)}</Row>',
            f'<Row T="LineTo" IX="3">{cell("X", w)}{cell("Y", round(h - r, 4))}</Row>',
            f'<Row T="EllipticalArcTo" IX="4">{cell("X", round(w - r, 4))}{cell("Y", h)}'
            f'{cell("A", round(w - r * 0.293, 4))}{cell("B", round(h - r * 0.293, 4))}'
            f'{cell("C", 0)}{cell("D", 1)}</Row>',
            f'<Row T="LineTo" IX="5">{cell("X", round(r, 4))}{cell("Y", h)}</Row>',
            f'<Row T="EllipticalArcTo" IX="6">{cell("X", 0)}{cell("Y", round(h - r, 4))}'
            f'{cell("A", round(r * 0.293, 4))}{cell("B", round(h - r * 0.293, 4))}'
            f'{cell("C", 0)}{cell("D", 1)}</Row>',
            f'<Row T="LineTo" IX="7">{cell("X", 0)}{cell("Y", 0)}</Row>',
        ]
    else:
        rows = [
            f'<Row T="MoveTo" IX="1">{cell("X", 0)}{cell("Y", 0)}</Row>',
            f'<Row T="LineTo" IX="2">{cell("X", w)}{cell("Y", 0)}</Row>',
            f'<Row T="LineTo" IX="3">{cell("X", w)}{cell("Y", h)}</Row>',
            f'<Row T="LineTo" IX="4">{cell("X", 0)}{cell("Y", h)}</Row>',
            f'<Row T="LineTo" IX="5">{cell("X", 0)}{cell("Y", 0)}</Row>',
        ]
    return f'<Section N="Geometry" IX="0">{c}{"".join(rows)}</Section>'


def base_shape(sid, name, left, bottom, w, h, extra_cells="", body=""):
    cx, cy = left + w / 2, bottom + h / 2
    return (
        f'<Shape ID="{sid}" NameU="{name}" Name="{name}" Type="Shape" '
        f'LineStyle="0" FillStyle="0" TextStyle="0">'
        f'{cell("PinX", round(cx, 4))}{cell("PinY", round(cy, 4))}'
        f'{cell("Width", round(w, 4))}{cell("Height", round(h, 4))}'
        f'{cell("LocPinX", round(w / 2, 4))}{cell("LocPinY", round(h / 2, 4))}'
        f'{cell("Angle", 0)}{cell("FlipX", 0)}{cell("FlipY", 0)}'
        f"{extra_cells}{body}"
        f"</Shape>"
    )


# --------------------------------------------------------------------------
# Formas de alto nivel
# --------------------------------------------------------------------------

def entity_shapes(ids, ent):
    """Devuelve el XML de una entidad: cabecera de color + cuerpo con atributos."""
    header_color, body_color, _ = M.AREAS[ent["area"]]
    left, bottom, right, top = M.rect(ent)
    w = M.BOX_W
    h = M.box_height(ent)
    body_h = h - M.HEADER_H
    weak = ent.get("weak", False)
    line_pattern = 2 if weak else 1
    border = header_color

    out = []

    # --- Cuerpo (se dibuja primero para quedar por debajo de la cabecera) ---
    lines = []
    runs = []
    for a in ent["attrs"]:
        kind = a["kind"]
        if kind in (M.PK, M.PFK):
            runs.append(CHAR_PK)
        elif kind == M.FK:
            runs.append(CHAR_FK)
        elif kind == M.UK:
            runs.append(CHAR_UK)
        else:
            runs.append(CHAR_PLAIN)
        prefix = f"{kind}  " if kind else "      "
        txt = f"{prefix}{a['name']}"
        if a["note"]:
            txt += f"   ({a['note']})"
        lines.append(txt)

    parts = []
    for i, ln in enumerate(lines):
        parts.append((i, ln + ("\n" if i < len(lines) - 1 else "")))

    body_cells = (
        cell("FillForegnd", body_color)
        + cell("FillBkgnd", body_color)
        + cell("FillPattern", 1)
        + cell("LineColor", border)
        + cell("LineWeight", 0.011)
        + cell("LinePattern", line_pattern)
        + cell("Rounding", 0)
        + cell("VerticalAlign", 0)
        + cell("LeftMargin", 0.1)
        + cell("RightMargin", 0.07)
        + cell("TopMargin", 0.09)
        + cell("BottomMargin", 0.05)
        + cell("ShdwPattern", 0)
    )
    out.append(
        base_shape(
            ids.next(), f"{ent['id']}_cuerpo", left, bottom, w, body_h,
            extra_cells=body_cells,
            body=rect_geometry(w, body_h) + char_section(runs) + para_section(0)
            + text_el(parts),
        )
    )

    # --- Cabecera ---
    head_runs = [CHAR_HEADER]
    head_parts = [(0, ent["id"])]
    if ent.get("subtitle"):
        head_runs.append(CHAR_SUBHEAD)
        head_parts = [(0, ent["id"] + "\n"), (1, ent["subtitle"])]

    head_cells = (
        cell("FillForegnd", header_color)
        + cell("FillBkgnd", header_color)
        + cell("FillPattern", 1)
        + cell("LineColor", border)
        + cell("LineWeight", 0.011)
        + cell("LinePattern", line_pattern)
        + cell("VerticalAlign", 1)
        + cell("LeftMargin", 0.06)
        + cell("RightMargin", 0.06)
        + cell("TopMargin", 0.02)
        + cell("BottomMargin", 0.02)
        + cell("ShdwPattern", 0)
    )
    out.append(
        base_shape(
            ids.next(), f"{ent['id']}_cabecera", left, top - M.HEADER_H, w, M.HEADER_H,
            extra_cells=head_cells,
            body=rect_geometry(w, M.HEADER_H, rounded=0.09)
            + char_section(head_runs) + para_section(1) + text_el(head_parts),
        )
    )
    return out


def polyline_shape(ids, name, points, color="#5A6B7B", weight=0.012, pattern=1):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    w = max(maxx - minx, 0.001)
    h = max(maxy - miny, 0.001)

    rows = []
    for i, (x, y) in enumerate(points):
        t = "MoveTo" if i == 0 else "LineTo"
        rows.append(
            f'<Row T="{t}" IX="{i + 1}">'
            f'{cell("X", round(x - minx, 4))}{cell("Y", round(y - miny, 4))}</Row>'
        )
    geom = (
        f'<Section N="Geometry" IX="0">{cell("NoFill", 1)}{cell("NoLine", 0)}'
        f'{"".join(rows)}</Section>'
    )
    extra = (
        cell("LineColor", color)
        + cell("LineWeight", weight)
        + cell("LinePattern", pattern)
        + cell("BeginArrow", 0)
        + cell("EndArrow", 0)
        + cell("LineCap", 1)
        + cell("Rounding", 0.05)
        + cell("ShdwPattern", 0)
    )
    return base_shape(ids.next(), name, minx, miny, w, h, extra_cells=extra, body=geom)


def text_shape(ids, name, left, bottom, w, h, runs, parts, halign=0,
               valign=0, fill=None, line=None, line_weight=0.011):
    extra = cell("VerticalAlign", valign)
    if fill:
        extra += cell("FillForegnd", fill) + cell("FillBkgnd", fill) + cell("FillPattern", 1)
        no_fill = 0
    else:
        extra += cell("FillPattern", 0)
        no_fill = 1
    if line:
        extra += cell("LineColor", line) + cell("LineWeight", line_weight) + cell("LinePattern", 1)
        no_line = 0
    else:
        extra += cell("LinePattern", 0)
        no_line = 1
    extra += (
        cell("LeftMargin", 0.06) + cell("RightMargin", 0.06)
        + cell("TopMargin", 0.04) + cell("BottomMargin", 0.04)
        + cell("ShdwPattern", 0)
    )
    return base_shape(
        ids.next(), name, left, bottom, w, h, extra_cells=extra,
        body=rect_geometry(w, h, no_fill=no_fill, no_line=no_line)
        + char_section(runs) + para_section(halign) + text_el(parts),
    )


def card_label(ids, name, pt, neighbour, text):
    """Etiqueta de cardinalidad desplazada hacia dentro del segmento."""
    dx, dy = neighbour[0] - pt[0], neighbour[1] - pt[1]
    n = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / n, dy / n
    # 0.22" a lo largo del segmento y 0.13" perpendicular, para no pisar la linea
    cx = pt[0] + ux * 0.26 - uy * 0.14
    cy = pt[1] + uy * 0.26 + ux * 0.14
    w, h = 0.34, 0.22
    return text_shape(
        ids, name, cx - w / 2, cy - h / 2, w, h,
        [CHAR_CARD], [(0, text)], halign=1, valign=1,
    )


# --------------------------------------------------------------------------
# Ensamblado de la pagina
# --------------------------------------------------------------------------

def build_page():
    ids = ShapeIds()
    shapes = []

    # Relaciones primero: quedan por debajo de las cajas
    for i, rel in enumerate(M.RELATIONSHIPS):
        pts = rel["points"]
        pattern = 2 if rel.get("recursive") else 1
        shapes.append(
            polyline_shape(ids, f"rel_{i}_{rel['name'].replace(' ', '_')}", pts,
                           pattern=pattern)
        )
        c_from, c_to = rel["card"]
        shapes.append(card_label(ids, f"card_{i}_a", pts[0], pts[1], c_from))
        shapes.append(card_label(ids, f"card_{i}_b", pts[-1], pts[-2], c_to))

        # Nombre de la relacion sobre el tramo mas largo
        best, best_len = 0, -1.0
        for k in range(len(pts) - 1):
            seg = ((pts[k + 1][0] - pts[k][0]) ** 2 + (pts[k + 1][1] - pts[k][1]) ** 2) ** 0.5
            if seg > best_len:
                best_len, best = seg, k
        mx = (pts[best][0] + pts[best + 1][0]) / 2
        my = (pts[best][1] + pts[best + 1][1]) / 2
        w, h = 1.5, 0.20
        shapes.append(
            text_shape(ids, f"nombre_rel_{i}", mx - w / 2, my + 0.035, w, h,
                       [CHAR_RELNAME], [(0, rel["name"])], halign=1, valign=1,
                       fill="#FFFFFF")
        )

    # Entidades
    for ent in M.ENTITIES:
        shapes.extend(entity_shapes(ids, ent))

    # Titulo
    shapes.append(
        text_shape(ids, "titulo", 1.8, M.PAGE_H - 1.35, 20.0, 0.45,
                   [CHAR_TITLE], [(0, M.TITLE)], halign=0, valign=1)
    )
    shapes.append(
        text_shape(ids, "subtitulo", 1.8, M.PAGE_H - 1.72, 24.0, 0.28,
                   [CHAR_SUB], [(0, M.SUBTITLE)], halign=0, valign=1)
    )

    # Leyenda
    lg_left, lg_bottom, lg_w, lg_h = 1.8, 2.4, 9.6, 3.9
    shapes.append(
        text_shape(ids, "leyenda_marco", lg_left, lg_bottom, lg_w, lg_h,
                   [CHAR_LEGEND], [(0, "")], fill="#FBFBFD", line="#B9C4CF")
    )
    leg_runs = [CHAR_LEGEND_B] + [CHAR_LEGEND] * 7
    leg_lines = [
        "Leyenda",
        "PK   clave primaria  (negrita y subrayada)",
        "FK   clave ajena  (cursiva)",
        "PF   clave primaria compuesta y a la vez ajena",
        "UK   clave alternativa / unique",
        "1 — N   uno a muchos          1 — 1   uno a uno",
        "Borde discontinuo:  entidad debil / asociativa",
        "Color del encabezado:  area funcional del subsistema",
    ]
    parts = [(i, ln + ("\n" if i < len(leg_lines) - 1 else "")) for i, ln in enumerate(leg_lines)]
    shapes.append(
        text_shape(ids, "leyenda_texto", lg_left + 0.25, lg_bottom + 0.2,
                   lg_w - 0.5, lg_h - 0.4, leg_runs, parts, halign=0, valign=0)
    )

    # Areas funcionales (muestras de color)
    y = lg_bottom - 0.55
    x = lg_left
    for key, (hdr, body, label) in M.AREAS.items():
        shapes.append(
            text_shape(ids, f"area_{key}", x, y, 0.3, 0.2, [CHAR_LEGEND], [(0, "")],
                       fill=hdr, line=hdr)
        )
        shapes.append(
            text_shape(ids, f"area_lbl_{key}", x + 0.38, y - 0.02, 2.1, 0.24,
                       [CHAR_LEGEND], [(0, label)], halign=0, valign=1)
        )
        x += 2.6

    # Notas / reglas de negocio
    nt_left, nt_bottom, nt_w, nt_h = 12.4, 2.4, 12.6, 3.9
    shapes.append(
        text_shape(ids, "notas_marco", nt_left, nt_bottom, nt_w, nt_h,
                   [CHAR_LEGEND], [(0, "")], fill="#FBFBFD", line="#B9C4CF")
    )
    note_runs = [CHAR_LEGEND_B] + [CHAR_LEGEND] * (len(M.NOTES) - 1)
    note_parts = [
        (i, ln + ("\n" if i < len(M.NOTES) - 1 else "")) for i, ln in enumerate(M.NOTES)
    ]
    shapes.append(
        text_shape(ids, "notas_texto", nt_left + 0.25, nt_bottom + 0.2,
                   nt_w - 0.5, nt_h - 0.4, note_runs, note_parts, halign=0, valign=0)
    )

    return shapes


# --------------------------------------------------------------------------
# Partes del paquete OPC
# --------------------------------------------------------------------------
XML_DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'

CONTENT_TYPES = XML_DECL + (
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
    '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '<Override PartName="/docProps/custom.xml" ContentType="application/vnd.openxmlformats-officedocument.custom-properties+xml"/>'
    '<Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>'
    '<Override PartName="/visio/pages/pages.xml" ContentType="application/vnd.ms-visio.pages+xml"/>'
    '<Override PartName="/visio/pages/page1.xml" ContentType="application/vnd.ms-visio.page+xml"/>'
    '<Override PartName="/visio/windows.xml" ContentType="application/vnd.ms-visio.windows+xml"/>'
    "</Types>"
)

ROOT_RELS = XML_DECL + (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
    '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties" Target="docProps/custom.xml"/>'
    "</Relationships>"
)

DOC_RELS = XML_DECL + (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.microsoft.com/visio/2010/relationships/windows" Target="windows.xml"/>'
    "</Relationships>"
)

PAGES_RELS = XML_DECL + (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page1.xml"/>'
    "</Relationships>"
)

CORE = XML_DECL + (
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    "<dc:title>Diagrama Entidad-Relacion - Aeropuerto</dc:title>"
    "<dc:subject>Modelo de datos aeroportuario</dc:subject>"
    "<dc:creator>Mario</dc:creator>"
    "<cp:lastModifiedBy>Mario</cp:lastModifiedBy>"
    '<dcterms:created xsi:type="dcterms:W3CDTF">2026-07-27T00:00:00Z</dcterms:created>'
    '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-07-27T00:00:00Z</dcterms:modified>'
    "<cp:category>Base de datos</cp:category>"
    "</cp:coreProperties>"
)

APP = XML_DECL + (
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
    'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
    "<Application>Microsoft Visio</Application><AppVersion>16.0000</AppVersion>"
    "<Company></Company><Manager></Manager><Template></Template>"
    "<HeadingPairs><vt:vector size=\"2\" baseType=\"variant\">"
    '<vt:variant><vt:lpstr>Paginas</vt:lpstr></vt:variant>'
    '<vt:variant><vt:i4>1</vt:i4></vt:variant>'
    "</vt:vector></HeadingPairs>"
    '<TitlesOfParts><vt:vector size="1" baseType="lpstr">'
    "<vt:lpstr>ER Aeropuerto</vt:lpstr></vt:vector></TitlesOfParts>"
    "</Properties>"
)

CUSTOM = XML_DECL + (
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" '
    'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
    '<property fmtid="{D5CDD505-2E9C-101B-9397-08002B2CF9AE}" pid="2" name="Idioma">'
    "<vt:lpwstr>es-ES</vt:lpwstr></property>"
    "</Properties>"
)

WINDOWS = XML_DECL + (
    f'<Windows xmlns="{NS}" xmlns:r="{R_NS}" ClientWidth="1600" ClientHeight="900">'
    '<Window ID="0" WindowType="Drawing" WindowState="1073741824" WindowLeft="0" '
    'WindowTop="0" WindowWidth="1600" WindowHeight="900" ContainerType="Page" '
    'Page="0" ViewScale="-1" ViewCenterX="18" ViewCenterY="11">'
    '<ShowRulers>1</ShowRulers><ShowGrid>1</ShowGrid><ShowPageBreaks>0</ShowPageBreaks>'
    "<ShowGuides>1</ShowGuides><ShowConnectionPoints>0</ShowConnectionPoints>"
    "<GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings>"
    "<SnapExtensions>34</SnapExtensions><DynamicGridEnabled>1</DynamicGridEnabled>"
    "<TabSplitterPos>0.5</TabSplitterPos></Window></Windows>"
)


def document_xml():
    style_cells = (
        cell("LineWeight", 0.01) + cell("LineColor", "#000000") + cell("LinePattern", 1)
        + cell("Rounding", 0) + cell("EndArrowSize", 2) + cell("BeginArrow", 0)
        + cell("EndArrow", 0) + cell("LineCap", 0) + cell("BeginArrowSize", 2)
        + cell("LineColorTrans", 0)
        + cell("FillForegnd", "#FFFFFF") + cell("FillBkgnd", "#FFFFFF")
        + cell("FillPattern", 1) + cell("ShdwForegnd", "#000000")
        + cell("ShdwBkgnd", "#FFFFFF") + cell("ShdwPattern", 0)
        + cell("FillForegndTrans", 0) + cell("FillBkgndTrans", 0)
        + cell("ShdwForegndTrans", 0) + cell("ShdwBkgndTrans", 0)
        + cell("LeftMargin", 0.05) + cell("RightMargin", 0.05)
        + cell("TopMargin", 0.05) + cell("BottomMargin", 0.05)
        + cell("VerticalAlign", 1) + cell("TextBkgnd", 0) + cell("TextDirection", 0)
        + cell("TextBkgndTrans", 0)
    )
    char_default = (
        f'<Section N="Character"><Row IX="0">'
        f'{cell("Color", "#000000")}{cell("Style", 0)}{cell("Case", 0)}'
        f'{cell("Pos", 0)}{cell("Size", 0.1667)}{cell("ColorTrans", 0)}'
        f'{cell("Font", "Calibri")}{cell("Strikethru", 0)}'
        f"</Row></Section>"
    )
    para_default = (
        f'<Section N="Paragraph"><Row IX="0">'
        f'{cell("IndFirst", 0)}{cell("IndLeft", 0)}{cell("IndRight", 0)}'
        f'{cell("SpLine", -1.2)}{cell("SpBefore", 0)}{cell("SpAfter", 0)}'
        f'{cell("HorzAlign", 1)}{cell("Bullet", 0)}{cell("Flags", 0)}'
        f"</Row></Section>"
    )
    return XML_DECL + (
        f'<VisioDocument xmlns="{NS}" xmlns:r="{R_NS}" xml:space="preserve">'
        '<DocumentSettings TopPage="0" DefaultTextStyle="0" DefaultLineStyle="0" '
        'DefaultFillStyle="0" DefaultGuideStyle="0">'
        "<GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings>"
        "<SnapExtensions>34</SnapExtensions><SnapAngles/>"
        "<DynamicGridEnabled>1</DynamicGridEnabled><ProtectStyles>0</ProtectStyles>"
        "<ProtectShapes>0</ProtectShapes><ProtectMasters>0</ProtectMasters>"
        "<ProtectBkgnds>0</ProtectBkgnds></DocumentSettings>"
        "<Colors/>"
        "<FaceNames>"
        '<FaceName NameU="Calibri" UnicodeRanges="-536870145 1073743103 9 0" '
        'CharSets="1073742335 -539557888" Panos="2 15 5 2 2 2 4 3 2 4" Flags="325"/>'
        "</FaceNames>"
        "<StyleSheets>"
        f'<StyleSheet ID="0" NameU="No Style" Name="No Style">'
        f"{style_cells}{char_default}{para_default}</StyleSheet>"
        "</StyleSheets>"
        '<DocumentSheet NameU="TheDoc" Name="TheDoc" LineStyle="0" FillStyle="0" TextStyle="0">'
        f'{cell("OutputFormat", 0)}{cell("LockPreview", 0)}{cell("AddMarkup", 0)}'
        f'{cell("ViewMarkup", 0)}{cell("PreviewQuality", 0)}{cell("PreviewScope", 0)}'
        f'{cell("DocLangID", 3082)}'
        "</DocumentSheet>"
        "</VisioDocument>"
    )


def pages_xml():
    page_cells = (
        cell("PageWidth", M.PAGE_W) + cell("PageHeight", M.PAGE_H)
        + cell("ShdwOffsetX", 0.1181) + cell("ShdwOffsetY", -0.1181)
        + cell("PageScale", 1, "IN_F") + cell("DrawingScale", 1, "IN_F")
        + cell("DrawingSizeType", 3) + cell("DrawingScaleType", 0)
        + cell("InhibitSnap", 0) + cell("PageLockReplace", 0)
        + cell("PageLockDuplicate", 0) + cell("UIVisibility", 0)
        + cell("ShdwType", 0) + cell("ShdwObliqueAngle", 0)
        + cell("ShdwScaleFactor", 1) + cell("DrawingResizeType", 1)
    )
    return XML_DECL + (
        f'<Pages xmlns="{NS}" xmlns:r="{R_NS}" xml:space="preserve">'
        f'<Page ID="0" NameU="ER Aeropuerto" Name="ER Aeropuerto" '
        f'ViewScale="-1" ViewCenterX="{M.PAGE_W / 2}" ViewCenterY="{M.PAGE_H / 2}">'
        f'<PageSheet LineStyle="0" FillStyle="0" TextStyle="0">{page_cells}</PageSheet>'
        f'<Rel r:id="rId1"/>'
        f"</Page></Pages>"
    )


def page1_xml(shapes):
    return XML_DECL + (
        f'<PageContents xmlns="{NS}" xmlns:r="{R_NS}" xml:space="preserve">'
        f'<Shapes>{"".join(shapes)}</Shapes>'
        f"</PageContents>"
    )


def build(path="aeropuerto_ER.vsdx"):
    shapes = build_page()
    parts = {
        "[Content_Types].xml": CONTENT_TYPES,
        "_rels/.rels": ROOT_RELS,
        "docProps/core.xml": CORE,
        "docProps/app.xml": APP,
        "docProps/custom.xml": CUSTOM,
        "visio/document.xml": document_xml(),
        "visio/_rels/document.xml.rels": DOC_RELS,
        "visio/pages/pages.xml": pages_xml(),
        "visio/pages/_rels/pages.xml.rels": PAGES_RELS,
        "visio/pages/page1.xml": page1_xml(shapes),
        "visio/windows.xml": WINDOWS,
    }
    # [Content_Types].xml debe ir primero en el ZIP
    order = ["[Content_Types].xml"] + [k for k in parts if k != "[Content_Types].xml"]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in order:
            z.writestr(name, parts[name].encode("utf-8"))
    return path, len(shapes)


if __name__ == "__main__":
    p, n = build()
    print(f"OK  {p}  ({n} formas, {len(M.ENTITIES)} entidades, "
          f"{len(M.RELATIONSHIPS)} relaciones)")
