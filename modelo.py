"""Modelo entidad-relacion de un aeropuerto.

Define las entidades, sus atributos y las relaciones entre ellas, junto con la
posicion de cada caja en el lienzo. Este modulo es la unica fuente de verdad:
tanto el generador de Visio (.vsdx) como el de SVG lo consumen.

Sistema de coordenadas: pulgadas, origen abajo-izquierda (convencion Visio).

Disposicion: rejilla de 6 columnas x 4 filas. Las celdas libres (C4R2, C6R1,
C5R3, C6R3, C6R4) se usan como corredores de trazado y para leyenda/notas, de
modo que las lineas discurren por canales despejados y casi no se cruzan.
"""

# --- Lienzo ---------------------------------------------------------------
PAGE_W = 48.0
PAGE_H = 33.0

# --- Paleta por area funcional -------------------------------------------
AREAS = {
    "infra": ("#1F4E79", "#EAF1F8", "Infraestructura aeroportuaria"),
    "oper": ("#0F6B5C", "#E7F4F1", "Operacion aerea y flota"),
    "comercial": ("#B35C00", "#FDF0E3", "Comercial / pasajero"),
    "personal": ("#5B2C8D", "#F1EAF9", "Personal y tripulacion"),
}

# Geometria de las cajas
BOX_W = 5.8
HEADER_H = 0.55
ATTR_H = 0.30
BODY_PAD = 0.24

# Centros de columna (paso 7.8 = 5.8 de caja + 2.0 de corredor)
C1, C2, C3, C4, C5, C6 = 4.4, 12.2, 20.0, 27.8, 35.6, 43.4
# Borde superior de cada fila (paso 7.3 / 8.2 segun altura maxima de la fila)
R1, R2, R3, R4 = 30.6, 23.3, 15.1, 8.1

# Canales horizontales despejados entre filas
CH_A1, CH_A2 = 24.10, 24.50   # entre R1 y R2
CH_B1, CH_B2 = 15.90, 16.30   # entre R2 y R3
CH_C1, CH_C2 = 9.00, 9.50     # entre R3 y R4
CH_IZQ = 0.75                 # canal vertical por el margen izquierdo

# Marcadores de atributo
PK, FK, PFK, UK, AT = "PK", "FK", "PF", "UK", ""


def _attr(name, kind=AT, note=""):
    return {"name": name, "kind": kind, "note": note}


# --- Entidades ------------------------------------------------------------
# cx = centro X, top = borde superior. La altura se calcula sola.
ENTITIES = [
    # ---------------- Fila 1: infraestructura + aerolinea ----------------
    {
        "id": "PISTA", "area": "infra", "cx": C1, "top": R1,
        "attrs": [
            _attr("id_pista", PK),
            _attr("id_aeropuerto", FK),
            _attr("designacion", UK, "ej. 09L/27R"),
            _attr("longitud_m"),
            _attr("ancho_m"),
            _attr("orientacion_grados"),
            _attr("tipo_superficie", AT, "asfalto / hormigon"),
            _attr("resistencia_pcn"),
            _attr("tipo_iluminacion"),
            _attr("categoria_ils", AT, "CAT I / II / III"),
            _attr("estado", AT, "operativa / cerrada"),
            _attr("fecha_ultima_inspeccion"),
        ],
    },
    {
        "id": "AEROPUERTO", "area": "infra", "cx": C2, "top": R1,
        "attrs": [
            _attr("id_aeropuerto", PK),
            _attr("codigo_iata", UK, "3 letras"),
            _attr("codigo_icao", UK, "4 letras"),
            _attr("nombre"),
            _attr("ciudad"),
            _attr("pais"),
            _attr("direccion"),
            _attr("latitud"),
            _attr("longitud"),
            _attr("altitud_m"),
            _attr("zona_horaria"),
            _attr("num_terminales"),
            _attr("num_pistas"),
            _attr("telefono_informacion"),
            _attr("web"),
        ],
    },
    {
        "id": "TERMINAL", "area": "infra", "cx": C3, "top": R1,
        "attrs": [
            _attr("id_terminal", PK),
            _attr("id_aeropuerto", FK),
            _attr("codigo", UK, "ej. T4"),
            _attr("nombre"),
            _attr("tipo", AT, "nacional / internac."),
            _attr("num_plantas"),
            _attr("superficie_m2"),
            _attr("capacidad_pax_hora"),
            _attr("num_mostradores"),
            _attr("anio_apertura"),
            _attr("estado"),
        ],
    },
    {
        "id": "PUERTA_EMBARQUE", "area": "infra", "cx": C4, "top": R1,
        "attrs": [
            _attr("id_puerta", PK),
            _attr("id_terminal", FK),
            _attr("codigo", UK, "ej. T4-J52"),
            _attr("numero"),
            _attr("tipo", AT, "finger / remota"),
            _attr("dispone_pasarela"),
            _attr("capacidad_aeronave", AT, "tamano max."),
            _attr("planta"),
            _attr("estado"),
            _attr("fecha_ultima_revision"),
        ],
    },
    {
        "id": "AEROLINEA", "area": "oper", "cx": C5, "top": R1,
        "attrs": [
            _attr("id_aerolinea", PK),
            _attr("codigo_iata", UK, "2 letras"),
            _attr("codigo_icao", UK, "3 letras"),
            _attr("nombre"),
            _attr("num_permiso_operacion", UK, "AOC"),
            _attr("autoridad_emisora", AT, "AESA / EASA / …"),
            _attr("fecha_expedicion_permiso"),
            _attr("fecha_caducidad_permiso"),
            _attr("pais_origen"),
            _attr("alianza", AT, "Star / SkyTeam / …"),
            _attr("tipo_operador", AT, "regular / charter"),
            _attr("flota_total"),
            _attr("telefono_atencion"),
            _attr("web"),
        ],
    },
    # ---------------- Fila 2: comercial + vuelo + flota ------------------
    {
        "id": "PASAJERO", "area": "comercial", "cx": C1, "top": R2,
        "attrs": [
            _attr("id_pasajero", PK),
            _attr("tipo_documento", AT, "DNI / pasaporte"),
            _attr("num_documento", UK),
            _attr("nombre"),
            _attr("apellido1"),
            _attr("apellido2"),
            _attr("fecha_nacimiento"),
            _attr("sexo"),
            _attr("nacionalidad"),
            _attr("email"),
            _attr("telefono"),
            _attr("direccion"),
            _attr("num_viajero_frecuente", UK),
            _attr("nivel_fidelizacion"),
        ],
    },
    {
        "id": "RESERVA", "area": "comercial", "cx": C2, "top": R2,
        "attrs": [
            _attr("id_reserva", PK),
            _attr("localizador", UK, "6 caracteres"),
            _attr("id_pasajero", FK),
            _attr("id_vuelo", FK),
            _attr("fecha_reserva"),
            _attr("canal_venta", AT, "web / agencia / …"),
            _attr("clase", AT, "turista / business"),
            _attr("tarifa_base"),
            _attr("tasas"),
            _attr("precio_total"),
            _attr("moneda"),
            _attr("estado"),
            _attr("fecha_cancelacion"),
        ],
    },
    {
        "id": "VUELO", "area": "oper", "cx": C3, "top": R2,
        "attrs": [
            _attr("id_vuelo", PK),
            _attr("numero_vuelo", UK, "unico por fecha"),
            _attr("id_aerolinea", FK),
            _attr("matricula", FK),
            _attr("id_aerop_inicio", FK, "-> AEROPUERTO"),
            _attr("id_aerop_destino", FK, "-> AEROPUERTO"),
            _attr("id_puerta", FK),
            _attr("fecha"),
            _attr("hora_salida_prevista"),
            _attr("hora_llegada_prevista"),
            _attr("hora_salida_real"),
            _attr("hora_llegada_real"),
            _attr("duracion_min"),
            _attr("distancia_km"),
            _attr("tipo", AT, "nacional / internac."),
            _attr("plazas_ofertadas"),
            _attr("plazas_libres"),
            _attr("estado"),
        ],
    },
    {
        "id": "AVION", "area": "oper", "cx": C5, "top": R2,
        "attrs": [
            _attr("matricula", PK, "ej. EC-MXY"),
            _attr("id_aerolinea", FK),
            _attr("id_modelo", FK),
            _attr("num_serie", UK),
            _attr("fecha_fabricacion"),
            _attr("fecha_alta_en_flota"),
            _attr("horas_vuelo_totales"),
            _attr("ciclos_totales"),
            _attr("configuracion_cabina"),
            _attr("estado", AT, "operativo / taller"),
            _attr("fecha_proxima_revision"),
        ],
    },
    {
        "id": "MODELO_AVION", "area": "oper", "cx": C6, "top": R2,
        "attrs": [
            _attr("id_modelo", PK),
            _attr("fabricante", AT, "Airbus / Boeing"),
            _attr("denominacion", UK, "ej. A320-200"),
            _attr("capacidad_max_pax"),
            _attr("capacidad_carga_kg"),
            _attr("autonomia_km"),
            _attr("velocidad_crucero_kmh"),
            _attr("num_motores"),
            _attr("tipo_motor"),
            _attr("envergadura_m"),
            _attr("longitud_m"),
            _attr("peso_max_despegue_kg"),
        ],
    },
    # ---------------- Fila 3: documentos + puentes -----------------------
    {
        "id": "TARJETA_EMBARQUE", "area": "comercial", "cx": C1, "top": R3,
        "attrs": [
            _attr("id_tarjeta", PK),
            _attr("id_reserva", FK, "UNIQUE -> 1:1"),
            _attr("codigo_barras", UK),
            _attr("asiento"),
            _attr("grupo_embarque"),
            _attr("secuencia"),
            _attr("hora_embarque"),
            _attr("prioridad"),
            _attr("fecha_emision"),
            _attr("canal_emision", AT, "web / mostrador"),
        ],
    },
    {
        "id": "EQUIPAJE", "area": "comercial", "cx": C2, "top": R3,
        "attrs": [
            _attr("id_equipaje", PK),
            _attr("id_reserva", FK),
            _attr("etiqueta", UK),
            _attr("tipo", AT, "mano / bodega"),
            _attr("peso_kg"),
            _attr("alto_cm"),
            _attr("ancho_cm"),
            _attr("largo_cm"),
            _attr("exceso_peso"),
            _attr("importe_exceso"),
            _attr("estado"),
            _attr("ubicacion_actual"),
        ],
    },
    {
        "id": "TRIPULACION_VUELO", "area": "personal", "cx": C3, "top": R3,
        "weak": True, "subtitle": "entidad asociativa (N:M)",
        "attrs": [
            _attr("id_vuelo", PFK),
            _attr("id_empleado", PFK),
            _attr("rol", AT, "cmte. / copil. / TCP"),
            _attr("posicion_cabina"),
            _attr("hora_presentacion"),
            _attr("horas_servicio"),
            _attr("dietas"),
            _attr("observaciones"),
        ],
    },
    {
        "id": "MANTENIMIENTO", "area": "oper", "cx": C4, "top": R3,
        "attrs": [
            _attr("id_mantenimiento", PK),
            _attr("matricula", FK),
            _attr("id_empleado", FK),
            _attr("tipo", AT, "preventivo / correct."),
            _attr("nivel", AT, "linea / hangar"),
            _attr("descripcion"),
            _attr("fecha_inicio"),
            _attr("fecha_fin"),
            _attr("horas_empleadas"),
            _attr("costo_piezas"),
            _attr("costo_mano_obra"),
            _attr("costo_total"),
            _attr("resultado"),
            _attr("fecha_proxima_revision"),
        ],
    },
    # ---------------- Fila 4: personal -----------------------------------
    {
        "id": "IDIOMA", "area": "personal", "cx": C1, "top": R4,
        "attrs": [
            _attr("id_idioma", PK),
            _attr("codigo_iso", UK, "ej. es, en"),
            _attr("nombre"),
            _attr("familia_linguistica"),
        ],
    },
    {
        "id": "EMPLEADO_IDIOMA", "area": "personal", "cx": C2, "top": R4,
        "weak": True, "subtitle": "entidad asociativa (N:M)",
        "attrs": [
            _attr("id_empleado", PFK),
            _attr("id_idioma", PFK),
            _attr("nivel", AT, "A1 … C2 (MCER)"),
            _attr("certificado"),
            _attr("entidad_certificadora"),
            _attr("fecha_acreditacion"),
            _attr("fecha_caducidad"),
        ],
    },
    {
        "id": "EMPLEADO", "area": "personal", "cx": C3, "top": R4,
        "attrs": [
            _attr("id_empleado", PK),
            _attr("num_empleado", UK),
            _attr("id_aeropuerto", FK),
            _attr("id_supervisor", FK, "-> EMPLEADO"),
            _attr("nombre"),
            _attr("apellido1"),
            _attr("apellido2"),
            _attr("num_documento", UK),
            _attr("fecha_nacimiento"),
            _attr("email"),
            _attr("telefono"),
            _attr("puesto"),
            _attr("departamento"),
            _attr("fecha_contrato"),
            _attr("tipo_contrato"),
            _attr("turno"),
            _attr("salario_bruto"),
            _attr("estado"),
        ],
    },
    {
        "id": "PILOTO", "area": "personal", "cx": C4, "top": R4,
        "subtitle": "subtipo de EMPLEADO",
        "attrs": [
            _attr("id_empleado", PFK, "-> EMPLEADO"),
            _attr("num_licencia_atpl", UK),
            _attr("tipo_licencia", AT, "ATPL / CPL"),
            _attr("fecha_expedicion"),
            _attr("fecha_caducidad_licencia"),
            _attr("categoria", AT, "cmte. / primer of."),
            _attr("horas_vuelo_totales"),
            _attr("horas_ultimos_90_dias"),
            _attr("habilitaciones_tipo", AT, "A320, B737…"),
            _attr("clase_certif_medico", AT, "clase 1"),
            _attr("fecha_caducidad_medico"),
        ],
    },
    {
        "id": "AZAFATA", "area": "personal", "cx": C5, "top": R4,
        "subtitle": "subtipo de EMPLEADO (TCP)",
        "attrs": [
            _attr("id_empleado", PFK, "-> EMPLEADO"),
            _attr("num_licencia_tcp", UK),
            _attr("fecha_expedicion_licencia"),
            _attr("fecha_caducidad_licencia"),
            _attr("categoria", AT, "jefe cabina / TCP"),
            _attr("horas_vuelo_acumuladas"),
            _attr("cert_primeros_auxilios"),
            _attr("cert_evacuacion"),
            _attr("cert_mercancias_peligrosas"),
            _attr("formacion_seguridad"),
            _attr("talla_uniforme"),
            _attr("fecha_reconoc_medico"),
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
    return (left, entity["top"] - h, left + BOX_W, entity["top"])


def anchor(eid, side, f=0.5):
    """Punto sobre un lado de la caja; f = fraccion 0..1 a lo largo del lado."""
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


def _straight(left_id, right_id, y):
    """Segmento perfectamente horizontal entre el lado derecho de `left_id` y el
    izquierdo de `right_id`, a la altura `y`. Evita escalones innecesarios."""
    for eid in (left_id, right_id):
        _, b, _, t = rect(BY_ID[eid])
        if not (b <= y <= t):
            raise ValueError(f"y={y} fuera de {eid} (rango {b:.2f}-{t:.2f})")
    return [(rect(BY_ID[left_id])[2], y), (rect(BY_ID[right_id])[0], y)]


def _vert(top_id, bottom_id, x):
    """Segmento perfectamente vertical entre la base de `top_id` y el borde
    superior de `bottom_id`."""
    for eid in (top_id, bottom_id):
        l, _, r, _ = rect(BY_ID[eid])
        if not (l <= x <= r):
            raise ValueError(f"x={x} fuera de {eid} (rango {l:.2f}-{r:.2f})")
    return [(x, rect(BY_ID[top_id])[1]), (x, rect(BY_ID[bottom_id])[3])]


def _bajar_girar(desde, hasta, canal):
    """Sale hacia abajo, recorre `canal` en horizontal y vuelve a bajar."""
    return [desde, (desde[0], canal), (hasta[0], canal), hasta]


def label_segment(points):
    """Indice del tramo donde colocar el nombre de la relacion.

    Se prefiere el tramo horizontal mas largo: el texto se lee en horizontal y
    asi nunca queda pegado a un tramo vertical ni se sale del lienzo.
    """
    mejor, mejor_len = 0, -1.0
    for k in range(len(points) - 1):
        (x1, y1), (x2, y2) = points[k], points[k + 1]
        largo = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        # Los tramos horizontales puntuan por encima de cualquier vertical.
        peso = largo + (1000.0 if abs(y2 - y1) < 1e-6 else 0.0)
        if peso > mejor_len:
            mejor_len, mejor = peso, k
    return mejor


# --- Relaciones -----------------------------------------------------------
RELATIONSHIPS = [
    # ------- Infraestructura -------
    {
        "name": "dispone de", "from": "AEROPUERTO", "to": "PISTA",
        "card": ("1", "N"),
        "points": _straight("PISTA", "AEROPUERTO", 28.50)[::-1],
    },
    {
        "name": "se divide en", "from": "AEROPUERTO", "to": "TERMINAL",
        "card": ("1", "N"),
        "points": _straight("AEROPUERTO", "TERMINAL", 28.50),
    },
    {
        "name": "contiene", "from": "TERMINAL", "to": "PUERTA_EMBARQUE",
        "card": ("1", "N"),
        "points": _straight("TERMINAL", "PUERTA_EMBARQUE", 28.50),
    },
    # ------- Aeropuerto -> vuelo (dos claves ajenas) -------
    # Se anidan: la salida mas a la izquierda usa el canal mas bajo, para que
    # las dos lineas no se corten entre si.
    {
        "name": "es inicio de", "from": "AEROPUERTO", "to": "VUELO",
        "card": ("1", "N"),
        "points": _bajar_girar(A("AEROPUERTO", "bottom", 0.55),
                               A("VUELO", "top", 0.18), CH_A1),
    },
    {
        "name": "es destino de", "from": "AEROPUERTO", "to": "VUELO",
        "card": ("1", "N"),
        "points": _bajar_girar(A("AEROPUERTO", "bottom", 0.75),
                               A("VUELO", "top", 0.32), CH_A2),
    },
    {
        "name": "embarca por", "from": "PUERTA_EMBARQUE", "to": "VUELO",
        "card": ("1", "N"),
        "points": _bajar_girar(A("PUERTA_EMBARQUE", "bottom", 0.15),
                               A("VUELO", "top", 0.82), CH_A2),
    },
    # ------- Flota -------
    {
        "name": "opera", "from": "AEROLINEA", "to": "VUELO",
        "card": ("1", "N"),
        # Entra por el lateral derecho de VUELO usando el corredor C3/C4.
        "points": [
            A("AEROLINEA", "bottom", 0.10),
            (A("AEROLINEA", "bottom", 0.10)[0], CH_A1),
            (24.00, CH_A1),
            (24.00, 22.50),
            A("VUELO", "right", 0.87),
        ],
    },
    {
        "name": "posee flota", "from": "AEROLINEA", "to": "AVION",
        "card": ("1", "N"),
        "points": _vert("AEROLINEA", "AVION", C5),
    },
    {
        "name": "es del modelo", "from": "MODELO_AVION", "to": "AVION",
        "card": ("1", "N"),
        "points": _straight("AVION", "MODELO_AVION", 21.00)[::-1],
    },
    {
        "name": "cubre", "from": "AVION", "to": "VUELO",
        "card": ("1", "N"),
        "points": _straight("VUELO", "AVION", 20.00)[::-1],
    },
    # ------- Comercial -------
    {
        "name": "admite", "from": "VUELO", "to": "RESERVA",
        "card": ("1", "N"),
        "points": _straight("RESERVA", "VUELO", 20.50)[::-1],
    },
    {
        "name": "realiza", "from": "PASAJERO", "to": "RESERVA",
        "card": ("1", "N"),
        "points": _straight("PASAJERO", "RESERVA", 21.00),
    },
    {
        "name": "genera", "from": "RESERVA", "to": "TARJETA_EMBARQUE",
        "card": ("1", "1"),
        "points": _bajar_girar(A("RESERVA", "bottom", 0.25),
                               A("TARJETA_EMBARQUE", "top", 0.60), CH_B2),
    },
    {
        "name": "factura", "from": "RESERVA", "to": "EQUIPAJE",
        "card": ("1", "N"),
        "points": _vert("RESERVA", "EQUIPAJE", C2 + 1.0),
    },
    # ------- Puentes vuelo <-> personal -------
    {
        "name": "lleva", "from": "VUELO", "to": "TRIPULACION_VUELO",
        "card": ("1", "N"),
        "points": _vert("VUELO", "TRIPULACION_VUELO", C3),
    },
    {
        "name": "participa en", "from": "EMPLEADO", "to": "TRIPULACION_VUELO",
        "card": ("1", "N"),
        "points": _vert("TRIPULACION_VUELO", "EMPLEADO", C3 + 1.16)[::-1],
    },
    {
        "name": "recibe", "from": "AVION", "to": "MANTENIMIENTO",
        "card": ("1", "N"),
        "points": _bajar_girar(A("AVION", "bottom", 0.20),
                               A("MANTENIMIENTO", "top", 0.75), CH_B2),
    },
    {
        "name": "ejecuta", "from": "EMPLEADO", "to": "MANTENIMIENTO",
        "card": ("1", "N"),
        "points": [
            A("EMPLEADO", "top", 0.92),
            (A("EMPLEADO", "top", 0.92)[0], CH_C1),
            (A("MANTENIMIENTO", "bottom", 0.36)[0], CH_C1),
            A("MANTENIMIENTO", "bottom", 0.36),
        ],
    },
    # ------- Personal -------
    {
        "name": "emplea a", "from": "AEROPUERTO", "to": "EMPLEADO",
        "card": ("1", "N"),
        # Baja por el margen izquierdo, que esta completamente despejado.
        "points": [
            A("AEROPUERTO", "left", 0.22),
            (CH_IZQ, A("AEROPUERTO", "left", 0.22)[1]),
            (CH_IZQ, CH_C2),
            (A("EMPLEADO", "top", 0.08)[0], CH_C2),
            A("EMPLEADO", "top", 0.08),
        ],
    },
    {
        "name": "supervisa", "from": "EMPLEADO", "to": "EMPLEADO",
        "card": ("1", "N"), "recursive": True,
        "points": [
            A("EMPLEADO", "top", 0.25),
            (A("EMPLEADO", "top", 0.25)[0], 8.70),
            (A("EMPLEADO", "top", 0.45)[0], 8.70),
            A("EMPLEADO", "top", 0.45),
        ],
    },
    {
        "name": "es piloto", "from": "EMPLEADO", "to": "PILOTO",
        "card": ("1", "1"),
        "points": _straight("EMPLEADO", "PILOTO", 6.00),
    },
    {
        "name": "es azafata", "from": "EMPLEADO", "to": "AZAFATA",
        "card": ("1", "1"),
        # Pasa por debajo de PILOTO y sube por el corredor C4/C5.
        "points": [
            A("EMPLEADO", "right", 0.18),
            (31.70, A("EMPLEADO", "right", 0.18)[1]),
            (31.70, A("AZAFATA", "left", 0.45)[1]),
            A("AZAFATA", "left", 0.45),
        ],
    },
    {
        "name": "acredita", "from": "EMPLEADO", "to": "EMPLEADO_IDIOMA",
        "card": ("1", "N"),
        "points": _straight("EMPLEADO_IDIOMA", "EMPLEADO", 6.50)[::-1],
    },
    {
        "name": "es hablado en", "from": "IDIOMA", "to": "EMPLEADO_IDIOMA",
        "card": ("1", "N"),
        "points": _straight("IDIOMA", "EMPLEADO_IDIOMA", 7.00),
    },
]

# --- Textos y cajas auxiliares -------------------------------------------
TITLE = "Diagrama Entidad-Relacion — Gestion de un Aeropuerto"
SUBTITLE = (
    f"Modelo logico relacional · {len(ENTITIES)} entidades · "
    f"{len(RELATIONSHIPS)} relaciones · 3ª forma normal"
)

# (x_izq, y_inf, ancho, alto) — ocupan celdas libres de la rejilla
LEGEND_BOX = (40.50, 24.10, 5.80, 6.50)  # celda libre C6R1
NOTES_BOX = (32.70, 9.80, 13.60, 5.30)   # celdas libres C5R3 + C6R3

LEGEND = [
    "Leyenda",
    "",
    "PK    clave primaria  (negrita y subrayada)",
    "FK    clave ajena  (cursiva)",
    "PF    clave primaria compuesta",
    "         que ademas es ajena",
    "UK    clave alternativa / UNIQUE",
    "",
    "1 — N    uno a muchos",
    "1 — 1    uno a uno",
    "",
    "Borde discontinuo:  entidad debil",
    "o asociativa (resuelve un N:M)",
    "",
    "Areas funcionales:",
]

NOTES = [
    "Reglas de negocio aplicadas",
    "",
    "1.  VUELO referencia dos veces a AEROPUERTO, en inicio y en destino: son dos claves",
    "     ajenas distintas sobre la misma tabla, no un atributo 'pais'.",
    "2.  AEROLINEA se identifica por su permiso de operacion (AOC): numero, autoridad que",
    "     lo expide y fechas de expedicion y caducidad. No almacena precios: el importe es",
    "     un hecho de la RESERVA, no de la compania.",
    "3.  PASAJERO no guarda datos del billete. El billete se reparte entre RESERVA (contrato",
    "     y precio) y TARJETA_EMBARQUE (asiento y embarque), que son hechos de cada vuelo.",
    "4.  Los idiomas de la tripulacion son un atributo multivaluado: se modelan con la entidad",
    "     IDIOMA y la asociativa EMPLEADO_IDIOMA, que ademas guarda el nivel MCER y el",
    "     certificado. Nunca como una columna 'idiomas' con valores separados por comas.",
    "5.  PILOTO y AZAFATA son subtipos de EMPLEADO en relacion 1:1: comparten la clave",
    "     id_empleado y anaden sus licencias, certificados y horas de vuelo propias.",
    "6.  TRIPULACION_VUELO resuelve el N:M entre VUELO y EMPLEADO; su clave es compuesta.",
    "7.  EMPLEADO tiene una relacion reflexiva 1:N (id_supervisor), que admite NULL en la raiz.",
    "8.  RESERVA -> TARJETA_EMBARQUE es 1:1, implementada con UNIQUE sobre id_reserva.",
]
