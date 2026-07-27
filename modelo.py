"""Modelo entidad-relacion de un aeropuerto.

Define las entidades, sus atributos y las relaciones entre ellas, junto con la
posicion de cada caja en el lienzo. Este modulo es la unica fuente de verdad:
tanto el generador de Visio (.vsdx) como el de SVG lo consumen.

Sistema de coordenadas: pulgadas, origen abajo-izquierda (convencion Visio).
"""

# --- Lienzo ---------------------------------------------------------------
PAGE_W = 36.0
PAGE_H = 22.0

# --- Paleta por area funcional -------------------------------------------
AREAS = {
    "infra": ("#1F4E79", "#EAF1F8", "Infraestructura aeroportuaria"),
    "oper": ("#0F6B5C", "#E7F4F1", "Operacion aerea"),
    "comercial": ("#B35C00", "#FDF0E3", "Comercial / pasajero"),
    "personal": ("#5B2C8D", "#F1EAF9", "Personal"),
}

# Geometria de las cajas
BOX_W = 5.2
HEADER_H = 0.55
ATTR_H = 0.30
BODY_PAD = 0.24

# Centros de columna
C1, C2, C3, C4, C5 = 4.4, 11.2, 18.0, 24.8, 31.6
# Borde superior de cada fila
R1, R2, R3 = 20.2, 15.6, 10.2

# Marcadores de atributo
PK, FK, PFK, UK, AT = "PK", "FK", "PF", "UK", ""


def _attr(name, kind=AT, note=""):
    return {"name": name, "kind": kind, "note": note}


# --- Entidades ------------------------------------------------------------
# cx = centro X, top = borde superior. La altura se calcula sola.
ENTITIES = [
    {
        "id": "AEROPUERTO",
        "area": "infra",
        "cx": C1, "top": R1,
        "attrs": [
            _attr("id_aeropuerto", PK),
            _attr("codigo_iata", UK, "3 letras"),
            _attr("codigo_icao", UK, "4 letras"),
            _attr("nombre"),
            _attr("ciudad"),
            _attr("pais"),
            _attr("zona_horaria"),
            _attr("num_terminales"),
        ],
    },
    {
        "id": "TERMINAL",
        "area": "infra",
        "cx": C2, "top": R1,
        "attrs": [
            _attr("id_terminal", PK),
            _attr("id_aeropuerto", FK),
            _attr("nombre"),
            _attr("capacidad_pax"),
            _attr("tipo", AT, "nac./int."),
        ],
    },
    {
        "id": "AEROLINEA",
        "area": "oper",
        "cx": C3, "top": R1,
        "attrs": [
            _attr("id_aerolinea", PK),
            _attr("codigo_iata", UK),
            _attr("nombre"),
            _attr("pais_origen"),
            _attr("alianza"),
        ],
    },
    {
        "id": "AVION",
        "area": "oper",
        "cx": C4, "top": R1,
        "attrs": [
            _attr("matricula", PK),
            _attr("id_aerolinea", FK),
            _attr("modelo"),
            _attr("fabricante"),
            _attr("capacidad_pax"),
            _attr("anio_fabricacion"),
            _attr("autonomia_km"),
        ],
    },
    {
        "id": "PASAJERO",
        "area": "comercial",
        "cx": C5, "top": R1,
        "attrs": [
            _attr("id_pasajero", PK),
            _attr("num_pasaporte", UK),
            _attr("nombre"),
            _attr("apellido"),
            _attr("fecha_nacimiento"),
            _attr("nacionalidad"),
            _attr("email"),
            _attr("telefono"),
        ],
    },
    {
        "id": "PISTA",
        "area": "infra",
        "cx": C1, "top": R2,
        "attrs": [
            _attr("id_pista", PK),
            _attr("id_aeropuerto", FK),
            _attr("designacion", AT, "ej. 09L/27R"),
            _attr("longitud_m"),
            _attr("ancho_m"),
            _attr("superficie"),
            _attr("estado"),
        ],
    },
    {
        "id": "PUERTA_EMBARQUE",
        "area": "infra",
        "cx": C2, "top": R2,
        "attrs": [
            _attr("id_puerta", PK),
            _attr("id_terminal", FK),
            _attr("numero"),
            _attr("tipo", AT, "finger/remota"),
            _attr("estado"),
        ],
    },
    {
        "id": "VUELO",
        "area": "oper",
        "cx": C3, "top": R2,
        "attrs": [
            _attr("id_vuelo", PK),
            _attr("numero_vuelo", UK),
            _attr("id_aerolinea", FK),
            _attr("matricula", FK),
            _attr("id_aerop_origen", FK),
            _attr("id_aerop_destino", FK),
            _attr("id_puerta", FK),
            _attr("salida_programada"),
            _attr("llegada_programada"),
            _attr("salida_real"),
            _attr("estado"),
        ],
    },
    {
        "id": "RESERVA",
        "area": "comercial",
        "cx": C4, "top": R2,
        "attrs": [
            _attr("id_reserva", PK),
            _attr("localizador", UK),
            _attr("id_pasajero", FK),
            _attr("id_vuelo", FK),
            _attr("fecha_reserva"),
            _attr("clase"),
            _attr("precio"),
            _attr("estado"),
        ],
    },
    {
        "id": "TARJETA_EMBARQUE",
        "area": "comercial",
        "cx": C5, "top": R2,
        "attrs": [
            _attr("id_tarjeta", PK),
            _attr("id_reserva", FK, "UNIQUE -> 1:1"),
            _attr("asiento"),
            _attr("secuencia"),
            _attr("hora_embarque"),
            _attr("prioridad"),
        ],
    },
    {
        "id": "EMPLEADO",
        "area": "personal",
        "cx": C1, "top": R3,
        "attrs": [
            _attr("id_empleado", PK),
            _attr("id_aeropuerto", FK),
            _attr("id_supervisor", FK, "-> EMPLEADO"),
            _attr("nombre"),
            _attr("apellido"),
            _attr("puesto"),
            _attr("fecha_contrato"),
            _attr("salario"),
        ],
    },
    {
        "id": "TRIPULACION_VUELO",
        "area": "personal",
        "cx": C2, "top": R3,
        "weak": True,
        "subtitle": "entidad asociativa (N:M)",
        "attrs": [
            _attr("id_vuelo", PFK),
            _attr("id_empleado", PFK),
            _attr("rol", AT, "cmte./copil./TCP"),
            _attr("horas_servicio"),
        ],
    },
    {
        "id": "MANTENIMIENTO",
        "area": "oper",
        "cx": C3, "top": R3,
        "attrs": [
            _attr("id_mantenimiento", PK),
            _attr("matricula", FK),
            _attr("id_empleado", FK),
            _attr("tipo", AT, "prev./correct."),
            _attr("descripcion"),
            _attr("fecha_inicio"),
            _attr("fecha_fin"),
            _attr("costo"),
        ],
    },
    {
        "id": "EQUIPAJE",
        "area": "comercial",
        "cx": C4, "top": R3,
        "attrs": [
            _attr("id_equipaje", PK),
            _attr("id_reserva", FK),
            _attr("etiqueta", UK),
            _attr("peso_kg"),
            _attr("tipo", AT, "mano/bodega"),
            _attr("estado"),
        ],
    },
]

BY_ID = {e["id"]: e for e in ENTITIES}


def box_height(entity):
    return HEADER_H + len(entity["attrs"]) * ATTR_H + BODY_PAD


def rect(entity):
    """Devuelve (left, bottom, right, top) en pulgadas."""
    h = box_height(entity)
    left = entity["cx"] - BOX_W / 2
    top = entity["top"]
    return (left, top - h, left + BOX_W, top)


# Anclas: fraccion 0..1 a lo largo del lado indicado
def anchor(eid, side, f=0.5):
    l, b, r, t = rect(BY_ID[eid])
    if side == "top":
        return (l + (r - l) * f, t)
    if side == "bottom":
        return (l + (r - l) * f, b)
    if side == "left":
        return (l, b + (t - b) * f)
    if side == "right":
        return (r, b + (t - b) * f)
    raise ValueError(side)


A = anchor


def _v(p_from, p_to):
    """Ruta ortogonal en L vertical: sale en vertical, gira, entra en vertical."""
    mid_y = (p_from[1] + p_to[1]) / 2
    return [p_from, (p_from[0], mid_y), (p_to[0], mid_y), p_to]


def _h(p_from, p_to):
    """Ruta ortogonal en L horizontal."""
    mid_x = (p_from[0] + p_to[0]) / 2
    return [p_from, (mid_x, p_from[1]), (mid_x, p_to[1]), p_to]


def _straight(left_id, right_id, y):
    """Segmento perfectamente horizontal entre el lado derecho de `left_id` y el
    izquierdo de `right_id`, a la altura `y`. Evita escalones innecesarios."""
    for eid in (left_id, right_id):
        _, b, _, t = rect(BY_ID[eid])
        if not (b <= y <= t):
            raise ValueError(f"y={y} fuera de {eid} (rango {b:.2f}-{t:.2f})")
    return [(rect(BY_ID[left_id])[2], y), (rect(BY_ID[right_id])[0], y)]


# --- Relaciones -----------------------------------------------------------
# card: (lado_origen, lado_destino) con notacion 1 / N
RELATIONSHIPS = [
    {
        "name": "dispone de",
        "from": "AEROPUERTO", "to": "TERMINAL",
        "card": ("1", "N"),
        "points": _straight("AEROPUERTO", "TERMINAL", 19.00),
    },
    {
        "name": "contiene",
        "from": "TERMINAL", "to": "PUERTA_EMBARQUE",
        "card": ("1", "N"),
        "points": [A("TERMINAL", "bottom", 0.5), A("PUERTA_EMBARQUE", "top", 0.5)],
    },
    {
        "name": "posee",
        "from": "AEROPUERTO", "to": "PISTA",
        "card": ("1", "N"),
        "points": [A("AEROPUERTO", "bottom", 0.5), A("PISTA", "top", 0.5)],
    },
    {
        "name": "emplea",
        "from": "AEROPUERTO", "to": "EMPLEADO",
        "card": ("1", "N"),
        "points": [
            A("AEROPUERTO", "left", 0.30),
            (1.15, A("AEROPUERTO", "left", 0.30)[1]),
            (1.15, A("EMPLEADO", "left", 0.55)[1]),
            A("EMPLEADO", "left", 0.55),
        ],
    },
    {
        "name": "opera flota",
        "from": "AEROLINEA", "to": "AVION",
        "card": ("1", "N"),
        "points": _straight("AEROLINEA", "AVION", 19.00),
    },
    {
        "name": "programa",
        "from": "AEROLINEA", "to": "VUELO",
        "card": ("1", "N"),
        "points": [A("AEROLINEA", "bottom", 0.5), A("VUELO", "top", 0.5)],
    },
    {
        "name": "es operado por",
        "from": "AVION", "to": "VUELO",
        "card": ("1", "N"),
        "points": [
            A("AVION", "bottom", 0.35),
            (A("AVION", "bottom", 0.35)[0], 16.25),
            (A("VUELO", "top", 0.82)[0], 16.25),
            A("VUELO", "top", 0.82),
        ],
    },
    {
        "name": "es origen de",
        "from": "AEROPUERTO", "to": "VUELO",
        "card": ("1", "N"),
        "points": [
            A("AEROPUERTO", "bottom", 0.18),
            (A("AEROPUERTO", "bottom", 0.18)[0], 16.85),
            (A("VUELO", "top", 0.18)[0], 16.85),
            A("VUELO", "top", 0.18),
        ],
    },
    {
        "name": "es destino de",
        "from": "AEROPUERTO", "to": "VUELO",
        "card": ("1", "N"),
        "points": [
            A("AEROPUERTO", "bottom", 0.34),
            (A("AEROPUERTO", "bottom", 0.34)[0], 16.55),
            (A("VUELO", "top", 0.34)[0], 16.55),
            A("VUELO", "top", 0.34),
        ],
    },
    {
        "name": "sale por",
        "from": "PUERTA_EMBARQUE", "to": "VUELO",
        "card": ("1", "N"),
        "points": _straight("PUERTA_EMBARQUE", "VUELO", 14.50),
    },
    {
        "name": "admite",
        "from": "VUELO", "to": "RESERVA",
        "card": ("1", "N"),
        "points": _straight("VUELO", "RESERVA", 13.50),
    },
    {
        "name": "realiza",
        "from": "PASAJERO", "to": "RESERVA",
        "card": ("1", "N"),
        "points": [
            A("PASAJERO", "bottom", 0.5),
            (A("PASAJERO", "bottom", 0.5)[0], 15.95),
            (A("RESERVA", "top", 0.5)[0], 15.95),
            A("RESERVA", "top", 0.5),
        ],
    },
    {
        "name": "genera",
        "from": "RESERVA", "to": "TARJETA_EMBARQUE",
        "card": ("1", "1"),
        "points": _straight("RESERVA", "TARJETA_EMBARQUE", 13.90),
    },
    {
        "name": "factura",
        "from": "RESERVA", "to": "EQUIPAJE",
        "card": ("1", "N"),
        "points": [A("RESERVA", "bottom", 0.5), A("EQUIPAJE", "top", 0.5)],
    },
    {
        "name": "lleva",
        "from": "VUELO", "to": "TRIPULACION_VUELO",
        "card": ("1", "N"),
        "points": [
            A("VUELO", "bottom", 0.28),
            (A("VUELO", "bottom", 0.28)[0], 10.85),
            (A("TRIPULACION_VUELO", "top", 0.68)[0], 10.85),
            A("TRIPULACION_VUELO", "top", 0.68),
        ],
    },
    {
        "name": "participa en",
        "from": "EMPLEADO", "to": "TRIPULACION_VUELO",
        "card": ("1", "N"),
        "points": _straight("EMPLEADO", "TRIPULACION_VUELO", 9.20),
    },
    {
        "name": "recibe",
        "from": "AVION", "to": "MANTENIMIENTO",
        "card": ("1", "N"),
        "points": [
            A("AVION", "left", 0.28),
            (21.05, A("AVION", "left", 0.28)[1]),
            (21.05, A("MANTENIMIENTO", "right", 0.45)[1]),
            A("MANTENIMIENTO", "right", 0.45),
        ],
    },
    {
        "name": "ejecuta",
        "from": "EMPLEADO", "to": "MANTENIMIENTO",
        "card": ("1", "N"),
        "points": [
            A("EMPLEADO", "bottom", 0.5),
            (A("EMPLEADO", "bottom", 0.5)[0], 6.65),
            (A("MANTENIMIENTO", "bottom", 0.32)[0], 6.65),
            A("MANTENIMIENTO", "bottom", 0.32),
        ],
    },
    {
        "name": "supervisa",
        "from": "EMPLEADO", "to": "EMPLEADO",
        "card": ("1", "N"),
        "recursive": True,
        "points": [
            A("EMPLEADO", "top", 0.30),
            (A("EMPLEADO", "top", 0.30)[0], 11.05),
            (A("EMPLEADO", "top", 0.70)[0], 11.05),
            A("EMPLEADO", "top", 0.70),
        ],
    },
]

TITLE = "Diagrama Entidad-Relacion — Gestion de un Aeropuerto"
SUBTITLE = (
    f"Modelo logico relacional · {len(ENTITIES)} entidades · "
    f"{len(RELATIONSHIPS)} relaciones · 3ª forma normal"
)

NOTES = [
    "Reglas de negocio aplicadas",
    "",
    "1.  Un VUELO referencia dos veces a AEROPUERTO (origen y destino):",
    "     son dos claves ajenas distintas sobre la misma tabla.",
    "2.  TRIPULACION_VUELO resuelve la relacion N:M entre VUELO y",
    "     EMPLEADO; su clave primaria es compuesta (id_vuelo, id_empleado).",
    "3.  EMPLEADO tiene una relacion reflexiva 1:N (id_supervisor),",
    "     por lo que admite NULL en la raiz de la jerarquia.",
    "4.  RESERVA → TARJETA_EMBARQUE es 1:1: se implementa con",
    "     UNIQUE sobre id_reserva en TARJETA_EMBARQUE.",
    "5.  numero_vuelo es unico dentro de la aerolinea y la fecha;",
    "     id_vuelo actua como clave subrogada.",
    "6.  Un AVION puede no tener vuelos asignados (participacion opcional),",
    "     pero todo VUELO exige un AVION antes del despegue.",
    "7.  La puerta de embarque NO se repite en TARJETA_EMBARQUE: se",
    "     obtiene de VUELO.id_puerta y asi se evita la redundancia (3FN).",
]
