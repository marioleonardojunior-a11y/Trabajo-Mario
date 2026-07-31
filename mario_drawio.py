"""Continuacion del diagrama draw.io original de Mario, con sus correcciones.

Parte del archivo que el hizo (mismas entidades, misma nomenclatura ID_Xxx,
mismos estilos de tabla y de arista con pata de gallo) y aplica lo pedido:

  - AEROLINEA: fuera 'Precio', dentro el permiso de operacion y el nombre.
  - VUELO: fuera 'Pais', dentro aeropuerto de inicio y de destino.
  - PASAJERO: fuera 'Boleto' (pasa a ser su propia entidad, con el precio).
  - AZAFATA: mucho mas detallada, y los idiomas como entidad aparte por ser
    un atributo multivaluado.
  - Todas las entidades con mas caracteristicas.
  - Colocacion en rejilla y trazado por canales para que no se crucen lineas.

Unidades: se trabaja en "pulgadas" de 60 px para poder reutilizar el router de
`rutas.py`, y se convierten a unidades de draw.io al escribir.
"""

import pathlib
from xml.sax.saxutils import escape, quoteattr

import rutas

SALIDA = pathlib.Path(__file__).with_name("aeropuerto_ER_mario.drawio")

ESCALA = 60.0
BOX_W = 5.0          # 300 px, como en el original
FILA_H = 0.5         # 30 px
CAB_H = 0.5          # 30 px
COL_GAP = 2.0
ROW_GAP = 2.0
MARGEN_X = 1.0
TITULO_H = 1.6
MARGEN_INF = 1.0

PK, FK, PFK = "PK", "FK", "PK/FK"

# Colores por area (los del original eran rosados; se conserva ese tono suave)
AREAS = {
    "aeropuerto": ("#B85C68", "#F8D7DA", "Aeropuerto e instalaciones"),
    "aerolinea": ("#2F6F62", "#D6EEE8", "Aerolinea, flota y personal"),
    "vuelo": ("#2A5C8A", "#D6E4F2", "Vuelo y operacion"),
    "pasaje": ("#A66A1F", "#FBEAD2", "Pasaje y venta"),
}


def a(nombre, clave="", tipo=""):
    return (nombre, clave, tipo)


# --- Entidades (nomenclatura y tipos SQL del original) --------------------
DEF = {
    "AEROPUERTO": ("aeropuerto", [
        a("ID_Aeropuerto", PK, "INT"),
        a("Nombre", "", "VARCHAR(100)"),
        a("Codigo_IATA", "", "VARCHAR(3)"),
        a("Codigo_OACI", "", "VARCHAR(4)"),
        a("Ubicacion", "", "VARCHAR(250)"),
        a("Ciudad", "", "VARCHAR(100)"),
        a("Pais", "", "VARCHAR(100)"),
        a("Pistas", "", "INT"),
        a("Terminales", "", "INT"),
        a("Hangar", "", "VARCHAR(50)"),
        a("Propietario", "", "VARCHAR(100)"),
        a("Zona_horaria", "", "VARCHAR(50)"),
        a("Telefono", "", "VARCHAR(20)"),
    ]),
    "TORRE_CONTROL": ("aeropuerto", [
        a("ID_Torre", PK, "INT"),
        a("ID_Aeropuerto", FK, "INT"),
        a("Rastreo_vuelo", "", "VARCHAR(100)"),
        a("Radar", "", "VARCHAR(50)"),
        a("Frecuencia_radio", "", "VARCHAR(20)"),
        a("Altura_m", "", "INT"),
        a("Num_controladores", "", "INT"),
        a("Horario", "", "VARCHAR(50)"),
        a("Estado", "", "VARCHAR(30)"),
    ]),
    "AEROLINEA": ("aerolinea", [
        a("ID_Aerolinea", PK, "INT"),
        a("ID_Aeropuerto", FK, "INT"),
        a("Nombre", "", "VARCHAR(100)"),
        a("Codigo_IATA", "", "VARCHAR(2)"),
        a("Permiso_operacion", "", "VARCHAR(50)"),
        a("Autoridad_emisora", "", "VARCHAR(100)"),
        a("Fecha_permiso", "", "DATE"),
        a("Fecha_caducidad_permiso", "", "DATE"),
        a("Pais_origen", "", "VARCHAR(100)"),
        a("Alianza", "", "VARCHAR(50)"),
        a("Flota_total", "", "INT"),
        a("Telefono", "", "VARCHAR(20)"),
    ]),
    "AVION": ("aerolinea", [
        a("ID_Avion", PK, "INT"),
        a("ID_Aerolinea", FK, "INT"),
        a("Matricula", "", "VARCHAR(20)"),
        a("Modelo", "", "VARCHAR(50)"),
        a("Fabricante", "", "VARCHAR(50)"),
        a("Clase", "", "VARCHAR(30)"),
        a("Asientos", "", "INT"),
        a("Bano", "", "INT"),
        a("GPS", "", "VARCHAR(50)"),
        a("Autonomia_km", "", "INT"),
        a("Anio_fabricacion", "", "INT"),
        a("Horas_vuelo", "", "INT"),
        a("Estado", "", "VARCHAR(30)"),
    ]),
    "PILOTO": ("aerolinea", [
        a("ID_Piloto", PK, "INT"),
        a("ID_Aerolinea", FK, "INT"),
        a("Nombre", "", "VARCHAR(100)"),
        a("Apellidos", "", "VARCHAR(100)"),
        a("Titulo", "", "VARCHAR(50)"),
        a("Licencia", "", "VARCHAR(50)"),
        a("Tipo_licencia", "", "VARCHAR(20)"),
        a("Fecha_caducidad_licencia", "", "DATE"),
        a("Horas_vuelo", "", "INT"),
        a("Categoria", "", "VARCHAR(30)"),
        a("Certificado_medico", "", "VARCHAR(30)"),
        a("Telefono", "", "VARCHAR(20)"),
    ]),
    "AZAFATA": ("aerolinea", [
        a("ID_Azafata", PK, "INT"),
        a("ID_Aerolinea", FK, "INT"),
        a("Nombre", "", "VARCHAR(100)"),
        a("Apellidos", "", "VARCHAR(100)"),
        a("Titulo", "", "VARCHAR(50)"),
        a("Licencia_TCP", "", "VARCHAR(50)"),
        a("Fecha_caducidad_licencia", "", "DATE"),
        a("Categoria", "", "VARCHAR(30)"),
        a("Horas_vuelo", "", "INT"),
        a("Primeros_auxilios", "", "VARCHAR(30)"),
        a("Evacuacion", "", "VARCHAR(30)"),
        a("Mercancias_peligrosas", "", "VARCHAR(30)"),
        a("Talla_uniforme", "", "VARCHAR(10)"),
        a("Reconocimiento_medico", "", "DATE"),
        a("Telefono", "", "VARCHAR(20)"),
    ]),
    "IDIOMA": ("aerolinea", [
        a("ID_Idioma", PK, "INT"),
        a("Codigo", "", "VARCHAR(5)"),
        a("Nombre", "", "VARCHAR(50)"),
    ]),
    "AZAFATA_IDIOMA": ("aerolinea", [
        a("ID_Azafata", PFK, "INT"),
        a("ID_Idioma", PFK, "INT"),
        a("Nivel", "", "VARCHAR(10)"),
        a("Certificado", "", "VARCHAR(50)"),
        a("Fecha_acreditacion", "", "DATE"),
    ]),
    "AGENCIA_VIAJES": ("pasaje", [
        a("ID_Agencia", PK, "INT"),
        a("Codigo", "", "VARCHAR(20)"),
        a("Nombre", "", "VARCHAR(100)"),
        a("Direccion", "", "VARCHAR(250)"),
        a("Telefono", "", "VARCHAR(20)"),
        a("Email", "", "VARCHAR(100)"),
        a("Comision", "", "DECIMAL(5,2)"),
        a("Venta_boletos", "", "INT"),
        a("Fecha_alta", "", "DATE"),
    ]),
    "VUELO": ("vuelo", [
        a("ID_Vuelo", PK, "INT"),
        a("ID_Avion", FK, "INT"),
        a("ID_Piloto", FK, "INT"),
        a("ID_Aerolinea", FK, "INT"),
        a("ID_Agencia", FK, "INT"),
        a("ID_Torre", FK, "INT"),
        a("ID_Aeropuerto_Inicio", FK, "INT"),
        a("ID_Aeropuerto_Destino", FK, "INT"),
        a("Numero_vuelo", "", "VARCHAR(10)"),
        a("Duracion", "", "TIME"),
        a("Distancia_km", "", "INT"),
        a("Plazas_libres", "", "INT"),
        a("Estado", "", "VARCHAR(30)"),
    ]),
    "CALENDARIO_VUELOS": ("vuelo", [
        a("ID_Calendario", PK, "INT"),
        a("ID_Vuelo", FK, "INT"),
        a("Horario_vuelo", "", "DATETIME"),
        a("Fecha_salida", "", "DATETIME"),
        a("Fecha_llegada", "", "DATETIME"),
        a("Puerta_embarque", "", "VARCHAR(10)"),
        a("Terminal", "", "VARCHAR(10)"),
        a("Estado", "", "VARCHAR(30)"),
    ]),
    "VUELO_AZAFATA": ("vuelo", [
        a("ID_Vuelo", PFK, "INT"),
        a("ID_Azafata", PFK, "INT"),
        a("Rol", "", "VARCHAR(30)"),
        a("Posicion_cabina", "", "VARCHAR(20)"),
        a("Horas_servicio", "", "DECIMAL(5,2)"),
    ]),
    "PASAJERO": ("pasaje", [
        a("ID_Pasajero", PK, "INT"),
        a("ID_Vuelo", FK, "INT"),
        a("Nombre", "", "VARCHAR(100)"),
        a("Apellidos", "", "VARCHAR(100)"),
        a("Pasaporte", "", "VARCHAR(50)"),
        a("Nacionalidad", "", "VARCHAR(50)"),
        a("Documentacion", "", "VARCHAR(100)"),
        a("Fecha_nacimiento", "", "DATE"),
        a("Email", "", "VARCHAR(100)"),
        a("Telefono", "", "VARCHAR(20)"),
        a("Maleta", "", "INT"),
    ]),
    "BOLETO": ("pasaje", [
        a("ID_Boleto", PK, "INT"),
        a("ID_Pasajero", FK, "INT"),
        a("ID_Vuelo", FK, "INT"),
        a("ID_Agencia", FK, "INT"),
        a("Localizador", "", "VARCHAR(10)"),
        a("Clase", "", "VARCHAR(30)"),
        a("Asiento", "", "VARCHAR(5)"),
        a("Precio", "", "DECIMAL(10,2)"),
        a("Fecha_emision", "", "DATE"),
        a("Estado", "", "VARCHAR(30)"),
    ]),
    "CHECK_IN": ("pasaje", [
        a("ID_CheckIn", PK, "INT"),
        a("ID_Pasajero", FK, "INT"),
        a("Escaner", "", "VARCHAR(50)"),
        a("Banda_maletas", "", "VARCHAR(50)"),
        a("Mostrador", "", "VARCHAR(10)"),
        a("Fecha_hora", "", "DATETIME"),
        a("Peso_equipaje", "", "DECIMAL(5,2)"),
        a("Estado", "", "VARCHAR(30)"),
    ]),
}

DEBILES = {"VUELO_AZAFATA", "AZAFATA_IDIOMA"}

GRID = [
    ["TORRE_CONTROL", "AEROPUERTO", "AEROLINEA", "AVION", "PILOTO"],
    ["AGENCIA_VIAJES", "CALENDARIO_VUELOS", "VUELO", "AZAFATA", "IDIOMA"],
    ["BOLETO", "PASAJERO", "VUELO_AZAFATA", "AZAFATA_IDIOMA", None],
    ["CHECK_IN", None, None, None, None],
]
N_COLS = len(GRID[0])

RELACIONES = [
    # Las 15 del diagrama original
    ("AEROPUERTO", "AEROLINEA", "tiene"),
    ("AEROPUERTO", "TORRE_CONTROL", "dispone de"),
    ("AEROLINEA", "AVION", "posee"),
    ("AEROLINEA", "PILOTO", "contrata"),
    ("AEROLINEA", "AZAFATA", "contrata"),
    ("AVION", "VUELO", "realiza"),
    ("PILOTO", "VUELO", "pilota"),
    ("AEROLINEA", "VUELO", "opera"),
    ("AGENCIA_VIAJES", "VUELO", "vende"),
    ("TORRE_CONTROL", "VUELO", "controla"),
    ("VUELO", "CALENDARIO_VUELOS", "se programa en"),
    ("VUELO", "PASAJERO", "transporta"),
    ("PASAJERO", "CHECK_IN", "realiza"),
    ("VUELO", "VUELO_AZAFATA", "lleva"),
    ("AZAFATA", "VUELO_AZAFATA", "atiende"),
    # Nuevas, por las correcciones
    ("AEROPUERTO", "VUELO", "es inicio de"),
    ("AEROPUERTO", "VUELO", "es destino de"),
    ("AZAFATA", "AZAFATA_IDIOMA", "habla"),
    ("IDIOMA", "AZAFATA_IDIOMA", "se acredita en"),
    ("PASAJERO", "BOLETO", "compra"),
    ("VUELO", "BOLETO", "se emite para"),
    ("AGENCIA_VIAJES", "BOLETO", "expide"),
]


# --- Geometria ------------------------------------------------------------
def alto(eid):
    return CAB_H + FILA_H * len(DEF[eid][1])


_alturas = [max(alto(e) for e in fila if e) for fila in GRID]
PAGE_W = 2 * MARGEN_X + N_COLS * BOX_W + (N_COLS - 1) * COL_GAP
PAGE_H = (TITULO_H + sum(_alturas) + ROW_GAP * (len(GRID) - 1) + MARGEN_INF)

_tops, _y = [], PAGE_H - TITULO_H
for h in _alturas:
    _tops.append(_y)
    _y -= h + ROW_GAP


def col_left(i):
    return MARGEN_X + i * (BOX_W + COL_GAP)


POS = {}
for _r, _fila in enumerate(GRID):
    for _c, _eid in enumerate(_fila):
        if _eid:
            l = col_left(_c)
            POS[_eid] = (l, _tops[_r] - alto(_eid), l + BOX_W, _tops[_r])

RELS = [{"from": f, "to": t, "name": n, "card": ("1", "N")}
        for f, t, n in RELACIONES]
# Las asociativas y los subtipos que en realidad son 1:1 se marcan aparte
for r in RELS:
    if r["to"] in DEBILES or r["from"] in DEBILES:
        r["card"] = ("1", "N")

INFORME = rutas.calcular_rutas(
    rects=POS, relaciones=RELS, obstaculos_extra=[],
    page_w=PAGE_W, page_h=PAGE_H, margen_x=MARGEN_X, box_w=BOX_W,
    col_gap=COL_GAP, n_cols=N_COLS, tops=_tops, alturas_fila=_alturas,
    row_gap=ROW_GAP,
)


def X(v):
    return round(v * ESCALA, 2)


def Y(v):
    return round((PAGE_H - v) * ESCALA, 2)


# --- Estilos, calcados del archivo original -------------------------------
E_TABLA = ("shape=table;startSize=30;container=1;collapsible=0;"
           "childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;"
           "align=center;resizeLast=1;fillColor={fill};strokeColor={stroke};"
           "fontSize=13;{dash}")
E_FILA = ("shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;"
          "swimlaneBody=0;fillColor=none;collapsible=0;dropTarget=0;"
          "points=[[0,0.5],[1,0.5]];portConstraint=eastwest;strokeColor=none;"
          "top=0;left=0;right=0;bottom=0;")
E_C0 = ("shape=partialRectangle;overflow=hidden;connectable=0;fillColor=none;"
        "top=0;left=0;bottom=0;right=0;align=left;spacingLeft=6;fontSize=12;"
        "fontStyle={fs};")
E_CN = ("shape=partialRectangle;overflow=hidden;connectable=0;fillColor=none;"
        "top=0;left=0;bottom=0;right=0;align=center;fontSize=11;")


def _frac(rect, p):
    l, b, r, t = rect
    return (round(min(max((p[0] - l) / (r - l), 0), 1), 4),
            round(min(max((t - p[1]) / (t - b), 0), 1), 4))


def build():
    o = ['<mxfile host="app.diagrams.net" type="device">']
    o.append('  <diagram id="er-aeropuerto-mario" name="ER Aeropuerto">')
    o.append(f'    <mxGraphModel dx="2150" dy="1148" grid="1" gridSize="10" '
             f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
             f'pageScale="1" pageWidth="{X(PAGE_W):.0f}" '
             f'pageHeight="{X(PAGE_H):.0f}" math="0" shadow="0">')
    o.append("      <root>")
    o.append('        <mxCell id="0" />')
    o.append('        <mxCell id="1" parent="0" />')

    titulo = ("Diagrama Entidad-Relacion - Sistema de Aeropuerto y Aerolineas")
    o.append(f'        <mxCell id="titulo" value={quoteattr(titulo)} '
             f'style="text;html=1;align=left;verticalAlign=middle;fontSize=22;'
             f'fontStyle=1;fontColor=#1A1A2E;strokeColor=none;fillColor=none;" '
             f'vertex="1" parent="1">')
    o.append(f'          <mxGeometry x="{X(MARGEN_X)}" y="{Y(PAGE_H - 0.9)}" '
             f'width="1400" height="34" as="geometry" />')
    o.append("        </mxCell>")
    sub = (f"{len(DEF)} entidades - {len(RELS)} relaciones - "
           f"PK clave primaria, FK clave ajena, PK/FK clave compuesta")
    o.append(f'        <mxCell id="subtitulo" value={quoteattr(sub)} '
             f'style="text;html=1;align=left;verticalAlign=middle;fontSize=13;'
             f'fontColor=#5A6B7B;strokeColor=none;fillColor=none;" '
             f'vertex="1" parent="1">')
    o.append(f'          <mxGeometry x="{X(MARGEN_X)}" y="{Y(PAGE_H - 1.35)}" '
             f'width="1400" height="24" as="geometry" />')
    o.append("        </mxCell>")

    # ---- Entidades ----
    for eid, (area, attrs) in DEF.items():
        stroke, fill, _ = AREAS[area]
        l, b, r, t = POS[eid]
        dash = "dashed=1;dashPattern=8 4;" if eid in DEBILES else ""
        estilo = E_TABLA.format(fill=fill, stroke=stroke, dash=dash)
        o.append(f'        <mxCell id="{eid}" value="{eid}" '
                 f'style={quoteattr(estilo)} vertex="1" parent="1">')
        o.append(f'          <mxGeometry x="{X(l)}" y="{Y(t)}" '
                 f'width="{X(BOX_W):.0f}" height="{X(alto(eid)):.0f}" '
                 f'as="geometry" />')
        o.append("        </mxCell>")

        for i, (nombre, clave, tipo) in enumerate(attrs):
            fid = f"{eid}_r{i}"
            o.append(f'        <mxCell id="{fid}" value="" '
                     f'style={quoteattr(E_FILA)} vertex="1" parent="{eid}">')
            o.append(f'          <mxGeometry y="{X(CAB_H + i * FILA_H):.0f}" '
                     f'width="{X(BOX_W):.0f}" height="{X(FILA_H):.0f}" '
                     f'as="geometry" />')
            o.append("        </mxCell>")
            # fontStyle 4 = subrayado (clave primaria), 0 = normal
            fs = 4 if clave in (PK, PFK) else (2 if clave == FK else 0)
            celdas = [(nombre, E_C0.format(fs=fs), 0, 150),
                      (clave, E_CN, 150, 60),
                      (tipo, E_CN, 210, 90)]
            for j, (val, est, x, w) in enumerate(celdas):
                o.append(f'        <mxCell id="{fid}_c{j}" '
                         f'value={quoteattr(escape(val))} '
                         f'style={quoteattr(est)} vertex="1" parent="{fid}">')
                geo = f'width="{w}" height="30"'
                if j:
                    geo = f'x="{x}" ' + geo
                o.append(f'          <mxGeometry {geo} as="geometry" />')
                o.append("        </mxCell>")

    # ---- Relaciones ----
    for i, rel in enumerate(RELS):
        pts = rel["points"]
        sx, sy = _frac(POS[rel["from"]], pts[0])
        tx, ty = _frac(POS[rel["to"]], pts[-1])
        estilo = (
            "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
            "endArrow=ERoneToMany;endFill=0;startArrow=ERmandOne;startFill=0;"
            "strokeColor=#334155;strokeWidth=1.6;"
            f"exitX={sx};exitY={sy};exitDx=0;exitDy=0;exitPerimeter=0;"
            f"entryX={tx};entryY={ty};entryDx=0;entryDy=0;entryPerimeter=0;"
            "fontSize=11;fontStyle=2;fontColor=#334155;"
            "labelBackgroundColor=#FFFFFF;"
        )
        rid = f"rel{i}"
        o.append(f'        <mxCell id="{rid}" value={quoteattr(rel["name"])} '
                 f'style={quoteattr(estilo)} edge="1" parent="1" '
                 f'source="{rel["from"]}" target="{rel["to"]}">')
        o.append('          <mxGeometry relative="1" as="geometry">')
        if len(pts) > 2:
            o.append('            <Array as="points">')
            for x, y in pts[1:-1]:
                o.append(f'              <mxPoint x="{X(x)}" y="{Y(y)}" />')
            o.append("            </Array>")
        o.append("          </mxGeometry>")
        o.append("        </mxCell>")

    # ---- Leyenda de areas ----
    lx, ly = col_left(1), MARGEN_INF + 0.3
    o.append(f'        <mxCell id="leyenda" '
             f'value="&lt;b&gt;Leyenda&lt;/b&gt;&lt;br&gt;&lt;br&gt;'
             f'PK clave primaria (subrayada)&lt;br&gt;'
             f'FK clave ajena (cursiva)&lt;br&gt;'
             f'PK/FK clave primaria compuesta y ajena&lt;br&gt;&lt;br&gt;'
             f'Borde discontinuo: entidad asociativa (N:M)&lt;br&gt;'
             f'Pata de gallo: el lado &quot;muchos&quot; de la relacion" '
             f'style="rounded=1;whiteSpace=wrap;html=1;align=left;'
             f'verticalAlign=top;spacing=8;fillColor=#FBFBFD;'
             f'strokeColor=#B9C4CF;fontSize=12;arcSize=4;" '
             f'vertex="1" parent="1">')
    o.append(f'          <mxGeometry x="{X(lx)}" y="{Y(ly + 2.6)}" '
             f'width="{X(BOX_W * 1.6):.0f}" height="{X(2.6):.0f}" '
             f'as="geometry" />')
    o.append("        </mxCell>")

    ax = col_left(3)
    o.append(f'        <mxCell id="areas" '
             f'value="&lt;b&gt;Areas&lt;/b&gt;" '
             f'style="rounded=1;whiteSpace=wrap;html=1;align=left;'
             f'verticalAlign=top;spacing=8;fillColor=#FBFBFD;'
             f'strokeColor=#B9C4CF;fontSize=12;arcSize=4;" '
             f'vertex="1" parent="1">')
    o.append(f'          <mxGeometry x="{X(ax)}" y="{Y(ly + 2.6)}" '
             f'width="{X(BOX_W * 1.3):.0f}" height="{X(2.6):.0f}" '
             f'as="geometry" />')
    o.append("        </mxCell>")
    yy = ly + 2.0
    for clave, (stroke, fill, etiqueta) in AREAS.items():
        o.append(f'        <mxCell id="ar_{clave}" value="" '
                 f'style="rounded=0;html=1;fillColor={fill};'
                 f'strokeColor={stroke};" vertex="1" parent="1">')
        o.append(f'          <mxGeometry x="{X(ax + 0.2)}" y="{Y(yy)}" '
                 f'width="20" height="14" as="geometry" />')
        o.append("        </mxCell>")
        o.append(f'        <mxCell id="ar_l_{clave}" value={quoteattr(etiqueta)} '
                 f'style="text;html=1;align=left;verticalAlign=middle;'
                 f'fontSize=11;strokeColor=none;fillColor=none;" '
                 f'vertex="1" parent="1">')
        o.append(f'          <mxGeometry x="{X(ax + 0.65)}" y="{Y(yy + 0.03)}" '
                 f'width="{X(BOX_W)}" height="18" as="geometry" />')
        o.append("        </mxCell>")
        yy -= 0.42

    o.append("      </root>")
    o.append("    </mxGraphModel>")
    o.append("  </diagram>")
    o.append("</mxfile>")
    return "\n".join(o)


if __name__ == "__main__":
    SALIDA.write_text(build(), encoding="utf-8")
    print(f"OK  {SALIDA.name}  ({SALIDA.stat().st_size // 1024} KB)")
    print(f"    {len(DEF)} entidades, {len(RELS)} relaciones")
    print(f"    trazado: {INFORME['sobre_caja']} lineas sobre cajas, "
          f"{INFORME['cruces']} cruces, {INFORME['solapes']} solapes")
