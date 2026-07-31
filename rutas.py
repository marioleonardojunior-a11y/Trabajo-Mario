"""Trazado automatico de los conectores del diagrama.

En vez de fijar a mano cada polilinea, se generan varias rutas candidatas por
relacion (recta, en Z por un canal, en L por dos canales) y se elige la que
menos penalizacion acumula:

    cruce con una caja        -> prohibitivo
    cruce con otro conector   -> caro
    solapamiento colineal     -> caro (dos lineas encimadas se ven mal)
    salida repetida en un lado-> medio
    longitud y numero de giros-> desempate

Las relaciones se trazan de la mas corta a la mas larga, de modo que las
vecinas se quedan con el camino directo y las largas rodean por los canales.
Todos los segmentos son ortogonales.
"""

import hashlib
import json
import pathlib

EPS = 1e-6
PAD = 0.16          # holgura alrededor de las cajas
FRACCIONES = (0.18, 0.32, 0.46, 0.60, 0.74, 0.88)

P_CAJA = 10000.0
P_CRUCE = 60.0
P_SOLAPE = 2500.0
P_ANCLA = 45.0
P_GIRO = 3.0
P_LARGO = 0.6
PASADAS = 4        # pasadas de re-trazado (rip-up & reroute)


# --------------------------------------------------------------------- util
def _horizontal(p, q):
    return abs(p[1] - q[1]) < EPS


def _rango(a, b):
    return (min(a, b), max(a, b))


def _corta_rect(p, q, rect):
    """¿El segmento ortogonal p-q atraviesa el rectangulo (l, b, r, t)?"""
    l, b, r, t = rect
    if _horizontal(p, q):
        y = p[1]
        if not (b < y < t):
            return False
        x0, x1 = _rango(p[0], q[0])
        return x0 < r and x1 > l
    x = p[0]
    if not (l < x < r):
        return False
    y0, y1 = _rango(p[1], q[1])
    return y0 < t and y1 > b


def _cruce(p1, p2, q1, q2):
    """Devuelve ('cruce', 1) o ('solape', longitud) o None."""
    hp, hq = _horizontal(p1, p2), _horizontal(q1, q2)
    if hp != hq:
        h1, h2, v1, v2 = (p1, p2, q1, q2) if hp else (q1, q2, p1, p2)
        y = h1[1]
        x = v1[0]
        hx0, hx1 = _rango(h1[0], h2[0])
        vy0, vy1 = _rango(v1[1], v2[1])
        # Cruce estricto: no cuentan los toques en un extremo (union de tramos)
        if hx0 + EPS < x < hx1 - EPS and vy0 + EPS < y < vy1 - EPS:
            return ("cruce", 1.0)
        return None
    # Paralelos: solo importa si son colineales y se solapan
    if hp:
        if abs(p1[1] - q1[1]) > EPS:
            return None
        a0, a1 = _rango(p1[0], p2[0])
        b0, b1 = _rango(q1[0], q2[0])
    else:
        if abs(p1[0] - q1[0]) > EPS:
            return None
        a0, a1 = _rango(p1[1], p2[1])
        b0, b1 = _rango(q1[1], q2[1])
    sol = min(a1, b1) - max(a0, b0)
    return ("solape", sol) if sol > EPS else None


def _segmentos(pts):
    return list(zip(pts[:-1], pts[1:]))


def _limpiar(pts):
    """Elimina puntos repetidos y colineales consecutivos."""
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) > EPS or abs(p[1] - out[-1][1]) > EPS:
            out.append(p)
    i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if (abs(a[0] - b[0]) < EPS and abs(b[0] - c[0]) < EPS) or \
           (abs(a[1] - b[1]) < EPS and abs(b[1] - c[1]) < EPS):
            out.pop(i)
        else:
            i += 1
    return out


def _ancla(rect, lado, f):
    l, b, r, t = rect
    if lado == "top":
        return (l + (r - l) * f, t)
    if lado == "bottom":
        return (l + (r - l) * f, b)
    if lado == "left":
        return (l, b + (t - b) * f)
    return (r, b + (t - b) * f)


def _sale(p, lado, d=PAD):
    x, y = p
    return {"top": (x, y + d), "bottom": (x, y - d),
            "left": (x - d, y), "right": (x + d, y)}[lado]


# ---------------------------------------------------------------- candidatas
def _candidatas(ra, rb, canales_h, canales_v, con_rodeos=True):
    """Genera rutas ortogonales entre dos cajas.

    `con_rodeos` activa la familia mas cara (rodeos en L por dos canales); solo
    se pide cuando ninguna ruta simple evita las cajas.
    """
    out = []
    la, ba, raa, ta = ra
    lb, bb, rb_, tb = rb

    # 1) Recta horizontal, si los rangos verticales se solapan
    y0, y1 = max(ba, bb) + 0.35, min(ta, tb) - 0.35
    if y1 > y0:
        izq, der = (ra, rb) if raa <= lb else (rb, ra)
        for k in (0.30, 0.45, 0.60, 0.75):
            y = y0 + (y1 - y0) * k
            out.append([(izq[2], y), (der[0], y)])

    # 2) Recta vertical, si los rangos horizontales se solapan
    x0, x1 = max(la, lb) + 0.35, min(raa, rb_) - 0.35
    if x1 > x0:
        arr, aba = (ra, rb) if ba >= tb else (rb, ra)
        for k in (0.30, 0.45, 0.60, 0.75):
            x = x0 + (x1 - x0) * k
            out.append([(x, arr[1]), (x, aba[3])])

    # 3) En Z por un canal vertical: sale por un lateral y entra por el otro
    for fa in FRACCIONES:
        for fb in FRACCIONES:
            for lado_a, lado_b in (("right", "left"), ("left", "right")):
                pa = _ancla(ra, lado_a, fa)
                pb = _ancla(rb, lado_b, fb)
                for vx in canales_v:
                    sa, sb = _sale(pa, lado_a), _sale(pb, lado_b)
                    if not (min(sa[0], sb[0]) - 0.4 <= vx <= max(sa[0], sb[0]) + 0.4):
                        continue
                    out.append([pa, (vx, pa[1]), (vx, pb[1]), pb])

    # 4) En Z por un canal horizontal: sale por arriba/abajo y entra por el otro
    for fa in FRACCIONES:
        for fb in FRACCIONES:
            for lado_a, lado_b in (("bottom", "top"), ("top", "bottom")):
                pa = _ancla(ra, lado_a, fa)
                pb = _ancla(rb, lado_b, fb)
                for hy in canales_h:
                    sa, sb = _sale(pa, lado_a), _sale(pb, lado_b)
                    if not (min(sa[1], sb[1]) - 0.4 <= hy <= max(sa[1], sb[1]) + 0.4):
                        continue
                    out.append([pa, (pa[0], hy), (pb[0], hy), pb])

    if not con_rodeos:
        return out

    # 5) En L por un canal horizontal y otro vertical (rodeos largos)
    for fa in FRACCIONES[::2]:
        for fb in FRACCIONES[::2]:
            for lado_a in ("bottom", "top"):
                for lado_b in ("left", "right"):
                    pa = _ancla(ra, lado_a, fa)
                    pb = _ancla(rb, lado_b, fb)
                    for hy in canales_h:
                        for vx in canales_v:
                            out.append([pa, (pa[0], hy), (vx, hy), (vx, pb[1]), pb])
            for lado_a in ("left", "right"):
                for lado_b in ("top", "bottom"):
                    pa = _ancla(ra, lado_a, fa)
                    pb = _ancla(rb, lado_b, fb)
                    for vx in canales_v:
                        for hy in canales_h:
                            out.append([pa, (vx, pa[1]), (vx, hy), (pb[0], hy), pb])
    return out


def _bucle(rect, canales_h):
    """Lazo para una relacion reflexiva: sube al canal y vuelve a bajar."""
    l, b, r, t = rect
    arriba = min((h for h in canales_h if h > t + 0.2), default=t + 0.8)
    x1 = l + (r - l) * 0.26
    x2 = l + (r - l) * 0.46
    return [(x1, t), (x1, arriba), (x2, arriba), (x2, t)]


# ------------------------------------------------------------------ scoring
def _penaliza(pts, obstaculos, propias, trazadas, anclas_usadas, extremos):
    segs = _segmentos(pts)
    pen = 0.0
    largo = 0.0
    for p, q in segs:
        largo += abs(p[0] - q[0]) + abs(p[1] - q[1])
        for nombre, rc in obstaculos:
            if nombre in propias:
                continue
            if _corta_rect(p, q, rc):
                pen += P_CAJA
    for otra in trazadas:
        for a, bq in _segmentos(otra):
            for p, q in segs:
                r = _cruce(p, q, a, bq)
                if r is None:
                    continue
                if r[0] == "cruce":
                    pen += P_CRUCE
                else:
                    pen += P_SOLAPE * min(r[1], 2.0)
    for eid, punto in extremos:
        for usado_eid, usado_pt in anclas_usadas:
            if usado_eid != eid:
                continue
            if abs(usado_pt[0] - punto[0]) < 0.5 and abs(usado_pt[1] - punto[1]) < 0.5:
                pen += P_ANCLA
    pen += P_GIRO * max(len(segs) - 1, 0)
    pen += P_LARGO * largo
    return pen


# -------------------------------------------------------------------- salida
CACHE = pathlib.Path(__file__).with_name("rutas_cache.json")


def _huella(rects, relaciones, obstaculos_extra):
    """Identifica la entrada del trazado: si cambia, la cache se invalida."""
    datos = {
        "rects": {k: [round(v, 4) for v in val] for k, val in sorted(rects.items())},
        "rels": [[r["from"], r["to"], r["name"], bool(r.get("recursive"))]
                 for r in relaciones],
        "extra": [[round(v, 4) for v in e] for e in obstaculos_extra],
        "pesos": [PAD, P_CAJA, P_CRUCE, P_SOLAPE, P_ANCLA, P_GIRO, P_LARGO, PASADAS],
    }
    return hashlib.sha256(json.dumps(datos, sort_keys=True).encode()).hexdigest()


def calcular_rutas(rects, relaciones, obstaculos_extra, page_w, page_h,
                   margen_x, box_w, col_gap, n_cols, tops, alturas_fila, row_gap):
    """Rellena rel['points'] en cada relacion. Devuelve un informe.

    El trazado tarda minutos, asi que el resultado se guarda en
    `rutas_cache.json` y solo se recalcula si cambia el modelo o los pesos.
    """
    huella = _huella(rects, relaciones, obstaculos_extra)
    if CACHE.exists():
        guardado = json.loads(CACHE.read_text())
        if guardado.get("huella") == huella:
            for rel, pts in zip(relaciones, guardado["rutas"]):
                rel["points"] = [tuple(p) for p in pts]
            return guardado["informe"]
    # Canales verticales: centro de cada corredor entre columnas + margenes
    canales_v = [margen_x * 0.45, page_w - margen_x * 0.45]
    for i in range(n_cols - 1):
        borde = margen_x + i * (box_w + col_gap) + box_w
        for k in (0.30, 0.50, 0.70):
            canales_v.append(borde + col_gap * k)

    # Canales horizontales: corredor entre filas + por encima y por debajo
    canales_h = [tops[0] + row_gap * 0.45]
    for i in range(len(tops) - 1):
        inferior = tops[i] - alturas_fila[i]
        superior = tops[i + 1]
        for k in (0.30, 0.50, 0.70):
            canales_h.append(superior + (inferior - superior) * k)
    ultima_base = tops[-1] - alturas_fila[-1]
    for k in (0.30, 0.55, 0.80):
        canales_h.append(ultima_base - row_gap * k)

    obstaculos = [(eid, (l - PAD, b - PAD, r + PAD, t + PAD))
                  for eid, (l, b, r, t) in rects.items()]
    for i, (x, y, w, h) in enumerate(obstaculos_extra):
        obstaculos.append((f"__extra{i}", (x - PAD, y - PAD, x + w + PAD, y + h + PAD)))

    # De la mas corta a la mas larga
    def dist(rel):
        if rel["from"] == rel["to"]:
            return 0.0
        la, ba, ra_, ta = rects[rel["from"]]
        lb, bb, rb_, tb = rects[rel["to"]]
        return abs((la + ra_) / 2 - (lb + rb_) / 2) + abs((ba + ta) / 2 - (bb + tb) / 2)

    orden = sorted(range(len(relaciones)), key=lambda i: dist(relaciones[i]))

    informe = {"cruces": 0, "solapes": 0, "sobre_caja": 0, "detalle": []}

    def trazar(rel, otras, anclas):
        """Mejor ruta para `rel` evitando `otras`. Dos fases: primero rutas
        simples y, solo si ninguna evita las cajas, tambien los rodeos."""
        a, b = rel["from"], rel["to"]
        if a == b:
            return _limpiar(_bucle(rects[a], canales_h))
        mejor, mejor_pen = None, float("inf")
        for con_rodeos in (False, True):
            for c in _candidatas(rects[a], rects[b], canales_h, canales_v,
                                 con_rodeos=con_rodeos):
                c = _limpiar(c)
                if len(c) < 2:
                    continue
                pen = _penaliza(c, obstaculos, {a, b}, otras, anclas,
                                [(a, c[0]), (b, c[-1])])
                if pen < mejor_pen:
                    mejor_pen, mejor = pen, c
            # Solo se salta la fase de rodeos si la ruta simple ya esta limpia:
            # sin pisar cajas y sin ningun cruce ni solape.
            if mejor_pen < P_CRUCE:
                break
        return mejor

    # Pasada inicial, de la relacion mas corta a la mas larga
    rutas_por_idx = {}
    for idx in orden:
        otras = [rutas_por_idx[i] for i in rutas_por_idx]
        anclas = [(relaciones[i][e], rutas_por_idx[i][j])
                  for i in rutas_por_idx for e, j in (("from", 0), ("to", -1))]
        rutas_por_idx[idx] = trazar(relaciones[idx], otras, anclas)

    # Pasadas de re-trazado: se quita una relacion y se vuelve a trazar contra
    # el resto ya colocado. Solo se acepta si baja la penalizacion.
    for _ in range(PASADAS):
        cambios = 0
        for idx in orden:
            otras = [rutas_por_idx[i] for i in rutas_por_idx if i != idx]
            anclas = [(relaciones[i][e], rutas_por_idx[i][j])
                      for i in rutas_por_idx if i != idx
                      for e, j in (("from", 0), ("to", -1))]
            rel = relaciones[idx]
            actual = rutas_por_idx[idx]
            pen_actual = _penaliza(actual, obstaculos, {rel["from"], rel["to"]},
                                   otras, anclas,
                                   [(rel["from"], actual[0]), (rel["to"], actual[-1])])
            nueva = trazar(rel, otras, anclas)
            if nueva is None:
                continue
            pen_nueva = _penaliza(nueva, obstaculos, {rel["from"], rel["to"]},
                                  otras, anclas,
                                  [(rel["from"], nueva[0]), (rel["to"], nueva[-1])])
            if pen_nueva < pen_actual - EPS:
                rutas_por_idx[idx] = nueva
                cambios += 1
        if not cambios:
            break

    for idx, pts in rutas_por_idx.items():
        relaciones[idx]["points"] = pts

    # Informe final sobre el trazado ya completo
    for i, rel in enumerate(relaciones):
        for p, q in _segmentos(rel["points"]):
            for nombre, rc in obstaculos:
                if nombre in (rel["from"], rel["to"]):
                    continue
                if _corta_rect(p, q, rc):
                    informe["sobre_caja"] += 1
                    informe["detalle"].append(f"{rel['name']}: pisa {nombre}")
    for i in range(len(relaciones)):
        for j in range(i + 1, len(relaciones)):
            for p, q in _segmentos(relaciones[i]["points"]):
                for a2, b2 in _segmentos(relaciones[j]["points"]):
                    r = _cruce(p, q, a2, b2)
                    if r is None:
                        continue
                    if r[0] == "cruce":
                        informe["cruces"] += 1
                    elif r[1] > 0.05:
                        informe["solapes"] += 1

    CACHE.write_text(json.dumps({
        "huella": huella,
        "rutas": [[list(p) for p in r["points"]] for r in relaciones],
        "informe": informe,
    }, indent=1))
    return informe
