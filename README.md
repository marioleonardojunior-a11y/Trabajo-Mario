# Diagrama Entidad-Relación — Gestión de un Aeropuerto

Modelo lógico relacional de un aeropuerto, en **14 entidades** y **19 relaciones**,
generado como archivo **Visio nativo (`.vsdx`)** totalmente editable.

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `aeropuerto_ER.vsdx` | **El diagrama en Visio.** Ábrelo con doble clic; todas las formas son editables (mover, cambiar color, añadir atributos). |
| `aeropuerto_ER.svg` | Vector alternativo. Visio también lo abre (`Archivo → Abrir`) y lo convierte en formas. Útil también para Word, PowerPoint o Google Docs. |
| `aeropuerto_ER.png` | Vista previa en imagen, lista para pegar en cualquier documento. |
| `modelo.py` | Definición del modelo: entidades, atributos, relaciones y posiciones. **Única fuente de verdad.** |
| `generar_vsdx.py` | Construye el paquete `.vsdx` (OPC/ZIP + XML de Visio). Sin dependencias externas. |
| `generar_svg.py` | Construye el SVG a partir del mismo modelo. |

## Entidades

**Infraestructura aeroportuaria** — `AEROPUERTO`, `TERMINAL`, `PUERTA_EMBARQUE`, `PISTA`
**Operación aérea** — `AEROLINEA`, `AVION`, `VUELO`, `MANTENIMIENTO`
**Comercial / pasajero** — `PASAJERO`, `RESERVA`, `TARJETA_EMBARQUE`, `EQUIPAJE`
**Personal** — `EMPLEADO`, `TRIPULACION_VUELO`

## Decisiones de modelado

1. `VUELO` referencia dos veces a `AEROPUERTO` (origen y destino): son dos claves
   ajenas distintas sobre la misma tabla.
2. `TRIPULACION_VUELO` es una **entidad asociativa** que resuelve la relación N:M
   entre `VUELO` y `EMPLEADO`; su clave primaria es compuesta.
3. `EMPLEADO` tiene una **relación reflexiva** 1:N (`id_supervisor`), que admite
   `NULL` en la raíz de la jerarquía.
4. `RESERVA → TARJETA_EMBARQUE` es **1:1**, implementada con `UNIQUE` sobre
   `id_reserva`.
5. La puerta de embarque **no** se repite en `TARJETA_EMBARQUE`: se obtiene de
   `VUELO.id_puerta`, evitando una dependencia transitiva (3FN).

## Notación

- `PK` clave primaria (negrita y subrayada)
- `FK` clave ajena (cursiva)
- `PF` clave primaria compuesta que además es ajena
- `UK` clave alternativa / `UNIQUE`
- Borde discontinuo: entidad débil / asociativa
- Color del encabezado: área funcional del subsistema

## Regenerar el diagrama

Edita `modelo.py` (añadir atributos, entidades o relaciones) y ejecuta:

```bash
python3 generar_vsdx.py   # -> aeropuerto_ER.vsdx
python3 generar_svg.py    # -> aeropuerto_ER.svg
```

No hace falta instalar nada: sólo Python 3.

## Validación

El `.vsdx` se comprobó de forma independiente con **libvisio** (`vsd2text`,
`vsd2raw`), el mismo parser de Visio que usan LibreOffice e Inkscape: página de
36 × 22 in, 118 formas, 106 trazados con sus colores de relleno y borde, y el
formato de texto intacto (15 claves primarias subrayadas, 70 negritas, 37 cursivas).
