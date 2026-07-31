"""Modelo entidad-relacion de un aeropuerto.

Unica fuente de verdad: la consumen el generador de Visio (.vsdx), el de SVG y
la pagina HTML.

La posicion de cada entidad se declara con una rejilla (GRID); el tamano de las
cajas, los anchos de fila y el tamano de pagina se calculan solos. El trazado de
los conectores lo resuelve `rutas.calcular_rutas`, que elige canales despejados
y minimiza los cruces.

Sistema de coordenadas: pulgadas, origen abajo-izquierda (convencion Visio).
"""

import rutas

# --- Paleta por area funcional -------------------------------------------
AREAS = {
    "infra": ("#1F4E79", "#EAF1F8", "Infraestructura aeroportuaria"),
    "oper": ("#0F6B5C", "#E7F4F1", "Operacion aerea y flota"),
    "comercial": ("#B35C00", "#FDF0E3", "Comercial / pasajero"),
    "personal": ("#5B2C8D", "#F1EAF9", "Personal y tripulacion"),
}

# --- Geometria ------------------------------------------------------------
BOX_W = 5.8
HEADER_H = 0.55
ATTR_H = 0.30
BODY_PAD = 0.24

MARGEN_X = 1.6
MARGEN_INF = 1.0
COL_GAP = 2.2       # corredor vertical entre columnas
ROW_GAP = 2.2       # corredor horizontal entre filas
TITULO_H = 2.4
BANDA_GAP = 2.4     # hueco entre la ultima fila y la banda de leyenda/notas
BANDA_H = 4.6

# Marcadores de atributo
PK, FK, PFK, UK, AT = "PK", "FK", "PF", "UK", ""


def _a(name, kind=AT, note=""):
    return {"name": name, "kind": kind, "note": note}


# --- Entidades ------------------------------------------------------------
DEF = {
    # ================= Infraestructura =================
    "AEROPUERTO": ("infra", None, [
        _a("id_aeropuerto", PK),
        _a("codigo_iata", UK, "3 letras"),
        _a("codigo_icao", UK, "4 letras"),
        _a("nombre"),
        _a("ciudad"),
        _a("pais"),
        _a("direccion"),
        _a("latitud"),
        _a("longitud"),
        _a("altitud_m"),
        _a("zona_horaria"),
        _a("num_terminales"),
        _a("num_pistas"),
        _a("superficie_ha"),
        _a("telefono_informacion"),
        _a("web"),
    ]),
    "TERMINAL": ("infra", None, [
        _a("id_terminal", PK),
        _a("id_aeropuerto", FK),
        _a("codigo", UK, "ej. T4"),
        _a("nombre"),
        _a("tipo", AT, "nacional / internac."),
        _a("num_plantas"),
        _a("superficie_m2"),
        _a("capacidad_pax_hora"),
        _a("num_mostradores"),
        _a("num_controles_seguridad"),
        _a("anio_apertura"),
        _a("estado"),
    ]),
    "PUERTA_EMBARQUE": ("infra", None, [
        _a("id_puerta", PK),
        _a("id_terminal", FK),
        _a("codigo", UK, "ej. T4-J52"),
        _a("numero"),
        _a("tipo", AT, "finger / remota"),
        _a("dispone_pasarela"),
        _a("capacidad_aeronave", AT, "tamano max."),
        _a("planta"),
        _a("dispone_sala_vip"),
        _a("estado"),
        _a("fecha_ultima_revision"),
    ]),
    "PISTA": ("infra", None, [
        _a("id_pista", PK),
        _a("id_aeropuerto", FK),
        _a("designacion", UK, "ej. 09L/27R"),
        _a("longitud_m"),
        _a("ancho_m"),
        _a("orientacion_grados"),
        _a("tipo_superficie", AT, "asfalto / hormigon"),
        _a("resistencia_pcn"),
        _a("tipo_iluminacion"),
        _a("categoria_ils", AT, "CAT I / II / III"),
        _a("permite_despegue"),
        _a("permite_aterrizaje"),
        _a("estado"),
        _a("fecha_ultima_inspeccion"),
    ]),
    # ================= Operacion aerea y flota =================
    "AEROLINEA": ("oper", None, [
        _a("id_aerolinea", PK),
        _a("codigo_iata", UK, "2 letras"),
        _a("codigo_icao", UK, "3 letras"),
        _a("nombre"),
        _a("razon_social"),
        _a("num_permiso_operacion", UK, "AOC"),
        _a("autoridad_emisora", AT, "AESA / EASA / …"),
        _a("fecha_expedicion_permiso"),
        _a("fecha_caducidad_permiso"),
        _a("pais_origen"),
        _a("alianza", AT, "Star / SkyTeam / …"),
        _a("tipo_operador", AT, "regular / charter"),
        _a("flota_total"),
        _a("telefono_atencion"),
        _a("web"),
    ]),
    "MODELO_AVION": ("oper", None, [
        _a("id_modelo", PK),
        _a("fabricante", AT, "Airbus / Boeing"),
        _a("denominacion", UK, "ej. A320-200"),
        _a("capacidad_max_pax"),
        _a("capacidad_carga_kg"),
        _a("autonomia_km"),
        _a("velocidad_crucero_kmh"),
        _a("techo_maximo_m"),
        _a("num_motores"),
        _a("tipo_motor"),
        _a("envergadura_m"),
        _a("longitud_m"),
        _a("peso_max_despegue_kg"),
        _a("consumo_medio_l_h"),
    ]),
    "AVION": ("oper", None, [
        _a("matricula", PK, "ej. EC-MXY"),
        _a("id_aerolinea", FK),
        _a("id_modelo", FK),
        _a("num_serie", UK),
        _a("fecha_fabricacion"),
        _a("fecha_alta_en_flota"),
        _a("horas_vuelo_totales"),
        _a("ciclos_totales"),
        _a("configuracion_cabina"),
        _a("num_asientos_total"),
        _a("estado", AT, "operativo / taller"),
        _a("fecha_ultima_revision"),
        _a("fecha_proxima_revision"),
    ]),
    "ASIENTO": ("oper", None, [
        _a("id_asiento", PK),
        _a("matricula", FK),
        _a("fila"),
        _a("letra"),
        _a("clase", AT, "turista / business"),
        _a("posicion", AT, "ventanilla / pasillo"),
        _a("espacio_extra"),
        _a("salida_emergencia"),
        _a("reclinable"),
        _a("suplemento"),
    ]),
    "VUELO": ("oper", None, [
        _a("id_vuelo", PK),
        _a("numero_vuelo", UK, "unico por fecha"),
        _a("id_aerolinea", FK),
        _a("matricula", FK),
        _a("id_aerop_inicio", FK, "-> AEROPUERTO"),
        _a("id_aerop_destino", FK, "-> AEROPUERTO"),
        _a("id_puerta", FK),
        _a("fecha"),
        _a("hora_salida_prevista"),
        _a("hora_llegada_prevista"),
        _a("hora_salida_real"),
        _a("hora_llegada_real"),
        _a("duracion_min"),
        _a("distancia_km"),
        _a("tipo", AT, "nacional / internac."),
        _a("plazas_ofertadas"),
        _a("plazas_libres"),
        _a("combustible_cargado_l"),
        _a("estado"),
    ]),
    "MANTENIMIENTO": ("oper", None, [
        _a("id_mantenimiento", PK),
        _a("matricula", FK),
        _a("id_empleado", FK),
        _a("tipo", AT, "preventivo / correct."),
        _a("nivel", AT, "linea / hangar"),
        _a("descripcion"),
        _a("fecha_inicio"),
        _a("fecha_fin"),
        _a("horas_empleadas"),
        _a("piezas_sustituidas"),
        _a("costo_piezas"),
        _a("costo_mano_obra"),
        _a("costo_total"),
        _a("resultado"),
        _a("fecha_proxima_revision"),
    ]),
    "INCIDENCIA": ("oper", None, [
        _a("id_incidencia", PK),
        _a("id_vuelo", FK),
        _a("id_empleado_registra", FK, "-> EMPLEADO"),
        _a("tipo", AT, "retraso / cancelacion"),
        _a("categoria"),
        _a("descripcion"),
        _a("fecha_hora"),
        _a("gravedad", AT, "leve / grave"),
        _a("minutos_retraso"),
        _a("causa", AT, "meteo / tecnica / …"),
        _a("estado"),
        _a("compensacion_aplicada"),
        _a("importe_compensacion"),
    ]),
    "PROVEEDOR": ("oper", None, [
        _a("id_proveedor", PK),
        _a("cif", UK),
        _a("nombre_comercial"),
        _a("razon_social"),
        _a("tipo_servicio", AT, "catering / handling"),
        _a("persona_contacto"),
        _a("telefono"),
        _a("email"),
        _a("pais"),
        _a("fecha_alta_contrato"),
        _a("fecha_fin_contrato"),
        _a("estado_contrato"),
    ]),
    "SERVICIO_VUELO": ("oper", None, [
        _a("id_servicio", PK),
        _a("id_vuelo", FK),
        _a("id_proveedor", FK),
        _a("tipo", AT, "catering / limpieza"),
        _a("descripcion"),
        _a("fecha_hora_solicitud"),
        _a("fecha_hora_ejecucion"),
        _a("cantidad"),
        _a("unidad"),
        _a("costo_unitario"),
        _a("costo_total"),
        _a("estado"),
    ]),
    # ================= Comercial / pasajero =================
    "PASAJERO": ("comercial", None, [
        _a("id_pasajero", PK),
        _a("tipo_documento", AT, "DNI / pasaporte"),
        _a("num_documento", UK),
        _a("nombre"),
        _a("apellido1"),
        _a("apellido2"),
        _a("fecha_nacimiento"),
        _a("sexo"),
        _a("nacionalidad"),
        _a("email"),
        _a("telefono"),
        _a("direccion"),
        _a("num_viajero_frecuente", UK),
        _a("millas_acumuladas"),
        _a("nivel_fidelizacion"),
        _a("fecha_alta"),
    ]),
    "TARIFA": ("comercial", None, [
        _a("id_tarifa", PK),
        _a("id_aerolinea", FK),
        _a("codigo", UK, "ej. YFLEX"),
        _a("nombre", AT, "Basic / Flex / …"),
        _a("clase", AT, "turista / business"),
        _a("precio_base"),
        _a("equipaje_incluido_kg"),
        _a("num_maletas_incluidas"),
        _a("permite_cambios"),
        _a("costo_cambio"),
        _a("reembolsable"),
        _a("millas_otorgadas"),
        _a("fecha_vigencia_inicio"),
        _a("fecha_vigencia_fin"),
    ]),
    "RESERVA": ("comercial", None, [
        _a("id_reserva", PK),
        _a("localizador", UK, "6 caracteres"),
        _a("id_pasajero", FK),
        _a("id_vuelo", FK),
        _a("id_tarifa", FK),
        _a("fecha_reserva"),
        _a("canal_venta", AT, "web / agencia / …"),
        _a("clase"),
        _a("tarifa_base"),
        _a("tasas"),
        _a("descuento"),
        _a("precio_total"),
        _a("moneda"),
        _a("estado"),
        _a("fecha_cancelacion"),
    ]),
    "PAGO": ("comercial", None, [
        _a("id_pago", PK),
        _a("id_reserva", FK),
        _a("num_transaccion", UK),
        _a("metodo", AT, "tarjeta / transfer."),
        _a("importe"),
        _a("moneda"),
        _a("fecha_hora"),
        _a("estado", AT, "aprobado / rechazado"),
        _a("entidad_bancaria"),
        _a("ultimos4_tarjeta"),
        _a("fecha_reembolso"),
        _a("importe_reembolsado"),
    ]),
    "TARJETA_EMBARQUE": ("comercial", None, [
        _a("id_tarjeta", PK),
        _a("id_reserva", FK, "UNIQUE -> 1:1"),
        _a("id_asiento", FK),
        _a("codigo_barras", UK),
        _a("grupo_embarque"),
        _a("secuencia"),
        _a("hora_embarque"),
        _a("prioridad"),
        _a("fecha_emision"),
        _a("canal_emision", AT, "web / mostrador"),
        _a("embarcado"),
    ]),
    "EQUIPAJE": ("comercial", None, [
        _a("id_equipaje", PK),
        _a("id_reserva", FK),
        _a("etiqueta", UK),
        _a("tipo", AT, "mano / bodega"),
        _a("peso_kg"),
        _a("alto_cm"),
        _a("ancho_cm"),
        _a("largo_cm"),
        _a("exceso_peso"),
        _a("importe_exceso"),
        _a("es_especial", AT, "instrumento, ski…"),
        _a("estado"),
        _a("ubicacion_actual"),
    ]),
    # ================= Personal y tripulacion =================
    "EMPLEADO": ("personal", None, [
        _a("id_empleado", PK),
        _a("num_empleado", UK),
        _a("id_aeropuerto", FK),
        _a("id_puesto", FK),
        _a("id_supervisor", FK, "-> EMPLEADO"),
        _a("nombre"),
        _a("apellido1"),
        _a("apellido2"),
        _a("num_documento", UK),
        _a("fecha_nacimiento"),
        _a("email"),
        _a("telefono"),
        _a("fecha_contrato"),
        _a("tipo_contrato"),
        _a("turno"),
        _a("salario_bruto"),
        _a("estado"),
    ]),
    "PUESTO": ("personal", None, [
        _a("id_puesto", PK),
        _a("codigo", UK),
        _a("nombre"),
        _a("departamento"),
        _a("categoria", AT, "A / B / C"),
        _a("nivel_convenio"),
        _a("salario_base_min"),
        _a("salario_base_max"),
        _a("requiere_licencia"),
        _a("requiere_idiomas"),
        _a("descripcion"),
    ]),
    "PILOTO": ("personal", "subtipo de EMPLEADO", [
        _a("id_empleado", PFK, "-> EMPLEADO"),
        _a("num_licencia_atpl", UK),
        _a("tipo_licencia", AT, "ATPL / CPL"),
        _a("fecha_expedicion"),
        _a("fecha_caducidad_licencia"),
        _a("categoria", AT, "cmte. / primer of."),
        _a("horas_vuelo_totales"),
        _a("horas_ultimos_90_dias"),
        _a("habilitaciones_tipo", AT, "A320, B737…"),
        _a("clase_certif_medico", AT, "clase 1"),
        _a("fecha_caducidad_medico"),
    ]),
    "AZAFATA": ("personal", "subtipo de EMPLEADO (TCP)", [
        _a("id_empleado", PFK, "-> EMPLEADO"),
        _a("num_licencia_tcp", UK),
        _a("fecha_expedicion_licencia"),
        _a("fecha_caducidad_licencia"),
        _a("categoria", AT, "jefe cabina / TCP"),
        _a("horas_vuelo_acumuladas"),
        _a("cert_primeros_auxilios"),
        _a("cert_evacuacion"),
        _a("cert_mercancias_peligrosas"),
        _a("cert_extincion_incendios"),
        _a("formacion_seguridad"),
        _a("talla_uniforme"),
        _a("fecha_reconoc_medico"),
        _a("estado"),
    ]),
    "IDIOMA": ("personal", None, [
        _a("id_idioma", PK),
        _a("codigo_iso", UK, "ej. es, en"),
        _a("nombre"),
        _a("familia_linguistica"),
        _a("alfabeto"),
    ]),
    "EMPLEADO_IDIOMA": ("personal", "entidad asociativa (N:M)", [
        _a("id_empleado", PFK),
        _a("id_idioma", PFK),
        _a("nivel", AT, "A1 … C2 (MCER)"),
        _a("certificado"),
        _a("entidad_certificadora"),
        _a("fecha_acreditacion"),
        _a("fecha_caducidad"),
    ]),
    "TRIPULACION_VUELO": ("personal", "entidad asociativa (N:M)", [
        _a("id_vuelo", PFK),
        _a("id_empleado", PFK),
        _a("rol", AT, "cmte. / copil. / TCP"),
        _a("posicion_cabina"),
        _a("hora_presentacion"),
        _a("horas_servicio"),
        _a("dietas"),
        _a("observaciones"),
    ]),
}

# Entidades debiles / asociativas: borde discontinuo
DEBILES = {"EMPLEADO_IDIOMA", "TRIPULACION_VUELO"}

# --- Rejilla de colocacion ------------------------------------------------
# Cada None es una celda libre que queda como corredor de trazado.
GRID = [
    ["PISTA",  "AEROPUERTO",       "TERMINAL", "PUERTA_EMBARQUE",   "AEROLINEA",     "TARIFA",     "MODELO_AVION"],
    ["PASAJERO", "RESERVA",        "VUELO",     None,               "AVION",         "ASIENTO",    "PROVEEDOR"],
    ["PAGO",   "TARJETA_EMBARQUE", "EQUIPAJE", "TRIPULACION_VUELO", "MANTENIMIENTO", "INCIDENCIA", "SERVICIO_VUELO"],
    ["IDIOMA", "EMPLEADO_IDIOMA",  "EMPLEADO", "PILOTO",            "AZAFATA",       "PUESTO",     None],
]

N_COLS = len(GRID[0])


def _altura(attrs):
    return HEADER_H + len(attrs) * ATTR_H + BODY_PAD


# --- Calculo de la geometria ---------------------------------------------
_alturas_fila = [
    max(_altura(DEF[e][2]) for e in fila if e) for fila in GRID
]

PAGE_W = 2 * MARGEN_X + N_COLS * BOX_W + (N_COLS - 1) * COL_GAP
PAGE_H = (TITULO_H + sum(_alturas_fila) + ROW_GAP * (len(GRID) - 1)
          + BANDA_GAP + BANDA_H + MARGEN_INF)

_tops = []
_y = PAGE_H - TITULO_H
for h in _alturas_fila:
    _tops.append(_y)
    _y -= h + ROW_GAP


def col_left(i):
    return MARGEN_X + i * (BOX_W + COL_GAP)


ENTITIES = []
for _r, _fila in enumerate(GRID):
    for _c, _eid in enumerate(_fila):
        if not _eid:
            continue
        _area, _sub, _attrs = DEF[_eid]
        ENTITIES.append({
            "id": _eid, "area": _area, "subtitle": _sub, "attrs": _attrs,
            "weak": _eid in DEBILES,
            "cx": col_left(_c) + BOX_W / 2, "top": _tops[_r],
            "fila": _r, "col": _c,
        })

BY_ID = {e["id"]: e for e in ENTITIES}


def box_height(entity):
    return _altura(entity["attrs"])


def rect(entity):
    """Devuelve (left, bottom, right, top) en pulgadas."""
    h = box_height(entity)
    left = entity["cx"] - BOX_W / 2
    return (left, entity["top"] - h, left + BOX_W, entity["top"])


RECTS = {e["id"]: rect(e) for e in ENTITIES}

# --- Banda inferior: notas (izquierda) y leyenda (derecha) ----------------
_banda_top = _tops[-1] - _alturas_fila[-1] - BANDA_GAP
NOTES_BOX = (col_left(0), _banda_top - BANDA_H,
             col_left(4) + BOX_W - col_left(0), BANDA_H)
LEGEND_BOX = (col_left(5), _banda_top - BANDA_H, BOX_W, BANDA_H)
# La clave de colores va en su propia caja: asi su posicion no depende de
# cuanto ocupe el texto de la leyenda, que Visio y SVG maquetan distinto.
AREAS_BOX = (col_left(6), _banda_top - BANDA_H, BOX_W, BANDA_H)

# --- Relaciones -----------------------------------------------------------
# El trazado lo calcula el router; aqui solo se declara la semantica.
RELATIONSHIPS = [
    # Infraestructura
    {"name": "dispone de", "from": "AEROPUERTO", "to": "PISTA", "card": ("1", "N")},
    {"name": "se divide en", "from": "AEROPUERTO", "to": "TERMINAL", "card": ("1", "N")},
    {"name": "contiene", "from": "TERMINAL", "to": "PUERTA_EMBARQUE", "card": ("1", "N")},
    # Vuelo
    {"name": "es inicio de", "from": "AEROPUERTO", "to": "VUELO", "card": ("1", "N")},
    {"name": "es destino de", "from": "AEROPUERTO", "to": "VUELO", "card": ("1", "N")},
    {"name": "embarca por", "from": "PUERTA_EMBARQUE", "to": "VUELO", "card": ("1", "N")},
    {"name": "opera", "from": "AEROLINEA", "to": "VUELO", "card": ("1", "N")},
    {"name": "cubre", "from": "AVION", "to": "VUELO", "card": ("1", "N")},
    # Flota
    {"name": "posee flota", "from": "AEROLINEA", "to": "AVION", "card": ("1", "N")},
    {"name": "es del modelo", "from": "MODELO_AVION", "to": "AVION", "card": ("1", "N")},
    {"name": "esta equipado con", "from": "AVION", "to": "ASIENTO", "card": ("1", "N")},
    {"name": "recibe", "from": "AVION", "to": "MANTENIMIENTO", "card": ("1", "N")},
    {"name": "ejecuta", "from": "EMPLEADO", "to": "MANTENIMIENTO", "card": ("1", "N")},
    # Incidencias y servicios
    {"name": "registra", "from": "VUELO", "to": "INCIDENCIA", "card": ("1", "N")},
    {"name": "notifica", "from": "EMPLEADO", "to": "INCIDENCIA", "card": ("1", "N")},
    {"name": "consume", "from": "VUELO", "to": "SERVICIO_VUELO", "card": ("1", "N")},
    {"name": "presta", "from": "PROVEEDOR", "to": "SERVICIO_VUELO", "card": ("1", "N")},
    # Comercial
    {"name": "publica", "from": "AEROLINEA", "to": "TARIFA", "card": ("1", "N")},
    {"name": "admite", "from": "VUELO", "to": "RESERVA", "card": ("1", "N")},
    {"name": "realiza", "from": "PASAJERO", "to": "RESERVA", "card": ("1", "N")},
    {"name": "se aplica a", "from": "TARIFA", "to": "RESERVA", "card": ("1", "N")},
    {"name": "se liquida con", "from": "RESERVA", "to": "PAGO", "card": ("1", "N")},
    {"name": "genera", "from": "RESERVA", "to": "TARJETA_EMBARQUE", "card": ("1", "1")},
    {"name": "factura", "from": "RESERVA", "to": "EQUIPAJE", "card": ("1", "N")},
    {"name": "ocupa", "from": "ASIENTO", "to": "TARJETA_EMBARQUE", "card": ("1", "N")},
    # Personal
    {"name": "emplea a", "from": "AEROPUERTO", "to": "EMPLEADO", "card": ("1", "N")},
    {"name": "desempena", "from": "PUESTO", "to": "EMPLEADO", "card": ("1", "N")},
    {"name": "supervisa", "from": "EMPLEADO", "to": "EMPLEADO", "card": ("1", "N"),
     "recursive": True},
    {"name": "es piloto", "from": "EMPLEADO", "to": "PILOTO", "card": ("1", "1")},
    {"name": "es azafata", "from": "EMPLEADO", "to": "AZAFATA", "card": ("1", "1")},
    {"name": "acredita", "from": "EMPLEADO", "to": "EMPLEADO_IDIOMA", "card": ("1", "N")},
    {"name": "es hablado en", "from": "IDIOMA", "to": "EMPLEADO_IDIOMA", "card": ("1", "N")},
    {"name": "lleva", "from": "VUELO", "to": "TRIPULACION_VUELO", "card": ("1", "N")},
    {"name": "participa en", "from": "EMPLEADO", "to": "TRIPULACION_VUELO", "card": ("1", "N")},
]

# --- Trazado automatico ---------------------------------------------------
INFORME_RUTAS = rutas.calcular_rutas(
    rects=RECTS,
    relaciones=RELATIONSHIPS,
    obstaculos_extra=[NOTES_BOX, LEGEND_BOX, AREAS_BOX],
    page_w=PAGE_W, page_h=PAGE_H,
    margen_x=MARGEN_X, box_w=BOX_W, col_gap=COL_GAP,
    n_cols=N_COLS, tops=_tops, alturas_fila=_alturas_fila, row_gap=ROW_GAP,
)


def label_segment(points):
    """Indice del tramo donde colocar el nombre de la relacion: el horizontal
    mas largo, para que el texto se lea siempre en horizontal."""
    mejor, mejor_peso = 0, -1.0
    for k in range(len(points) - 1):
        (x1, y1), (x2, y2) = points[k], points[k + 1]
        largo = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        peso = largo + (1000.0 if abs(y2 - y1) < 1e-6 else 0.0)
        if peso > mejor_peso:
            mejor_peso, mejor = peso, k
    return mejor


# --- Textos ---------------------------------------------------------------
TITLE = "Diagrama Entidad-Relacion — Gestion de un Aeropuerto"
SUBTITLE = (
    f"Modelo logico relacional · {len(ENTITIES)} entidades · "
    f"{len(RELATIONSHIPS)} relaciones · 3ª forma normal"
)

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
]

NOTES = [
    "Reglas de negocio aplicadas",
    "",
    "1.  VUELO referencia dos veces a AEROPUERTO, en inicio y en destino: son dos claves ajenas distintas sobre la misma tabla, no un atributo 'pais'.",
    "2.  AEROLINEA se identifica por su permiso de operacion (AOC): numero, autoridad emisora y fechas de expedicion y caducidad. No almacena precios: el",
    "     precio vive en TARIFA (lo que la compania publica) y en RESERVA (lo que el pasajero paga de hecho).",
    "3.  PASAJERO no guarda datos del billete. El billete se reparte entre RESERVA (contrato y precio), PAGO (cobro) y TARJETA_EMBARQUE (asiento y",
    "     embarque), porque son hechos de cada vuelo concreto y no de la persona.",
    "4.  Los idiomas de la tripulacion son un atributo multivaluado: se modelan con la entidad IDIOMA y la asociativa EMPLEADO_IDIOMA, que ademas guarda",
    "     el nivel MCER y el certificado. Nunca como una columna 'idiomas' con valores separados por comas: eso rompe la 1ª forma normal.",
    "5.  PILOTO y AZAFATA son subtipos de EMPLEADO en relacion 1:1: comparten la clave id_empleado y anaden licencias, certificados y horas de vuelo.",
    "6.  TRIPULACION_VUELO resuelve el N:M entre VUELO y EMPLEADO; EMPLEADO_IDIOMA hace lo mismo entre EMPLEADO e IDIOMA. Claves compuestas.",
    "7.  EMPLEADO tiene una relacion reflexiva 1:N (id_supervisor), que admite NULL en la raiz de la jerarquia.",
    "8.  RESERVA -> TARJETA_EMBARQUE es 1:1, implementada con UNIQUE sobre id_reserva en TARJETA_EMBARQUE.",
    "9.  MODELO_AVION se separa de AVION para no repetir las caracteristicas tecnicas en cada aeronave; ASIENTO se separa porque la configuracion de",
    "     cabina depende de la unidad concreta, no solo del modelo.",
    "10. PUESTO se separa de EMPLEADO para no repetir departamento, categoria y banda salarial en cada ficha de personal.",
]
