# Diagrama Entidad-Relación — Gestión de un Aeropuerto

Modelo lógico relacional de un aeropuerto: **26 entidades**, **34 relaciones**,
**330 atributos**, en 3ª forma normal. Se genera en cuatro formatos desde una
única fuente (`modelo.py`).

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `aeropuerto_ER.html` | **Para abrir en el navegador.** Diagrama con zoom y arrastre, esquema completo filtrable y las reglas de negocio. Autocontenido: un solo archivo, sin internet. |
| `aeropuerto_ER.vsdx` | **El diagrama en Visio.** Doble clic para abrirlo; todas las formas son editables. |
| `aeropuerto_ER.svg` | Vector. Visio también lo abre (`Archivo → Abrir`) y lo convierte en formas. Sirve para Word, PowerPoint o Google Docs. |
| `aeropuerto_ER.png` | Imagen, lista para pegar en cualquier documento. |
| `modelo.py` | Entidades, atributos, relaciones y rejilla de colocación. **Única fuente de verdad.** |
| `rutas.py` | Router: calcula el trazado de los conectores y verifica que no haya cruces. |
| `generar_vsdx.py` | Construye el paquete `.vsdx` (OPC/ZIP + XML de Visio). Sin dependencias. |
| `generar_svg.py` | Construye el SVG. |
| `generar_html.py` | Construye la página HTML incrustando el SVG. |
| `rutas_cache.json` | Trazado ya calculado. Se regenera solo si cambia el modelo. |

## Entidades

**Infraestructura aeroportuaria (4)** — `AEROPUERTO`, `TERMINAL`, `PUERTA_EMBARQUE`, `PISTA`

**Operación aérea y flota (9)** — `AEROLINEA`, `MODELO_AVION`, `AVION`, `ASIENTO`, `VUELO`, `MANTENIMIENTO`, `INCIDENCIA`, `PROVEEDOR`, `SERVICIO_VUELO`

**Comercial / pasajero (6)** — `PASAJERO`, `TARIFA`, `RESERVA`, `PAGO`, `TARJETA_EMBARQUE`, `EQUIPAJE`

**Personal y tripulación (7)** — `EMPLEADO`, `PUESTO`, `PILOTO`, `AZAFATA`, `IDIOMA`, `EMPLEADO_IDIOMA`, `TRIPULACION_VUELO`

## Decisiones de modelado

1. **`VUELO` lleva inicio y destino, no país.** `id_aerop_inicio` e
   `id_aerop_destino` son dos claves ajenas distintas hacia `AEROPUERTO`.
2. **`AEROLINEA` se identifica por su permiso de operación (AOC)**: número,
   autoridad emisora y fechas de expedición y caducidad. **No almacena precios**:
   el precio vive en `TARIFA` (lo que la compañía publica) y en `RESERVA` (lo que
   el pasajero paga de hecho).
3. **`PASAJERO` no guarda datos del billete.** El billete se reparte entre
   `RESERVA` (contrato y precio), `PAGO` (cobro) y `TARJETA_EMBARQUE` (asiento y
   embarque), porque son hechos de cada vuelo concreto y no de la persona.
4. **Los idiomas de la tripulación son un atributo multivaluado**: entidad
   `IDIOMA` más la asociativa `EMPLEADO_IDIOMA`, que guarda el nivel MCER y el
   certificado. Una columna `idiomas` con valores separados por comas rompería
   la 1ª forma normal.
5. **`PILOTO` y `AZAFATA` son subtipos de `EMPLEADO`** en relación 1:1:
   comparten `id_empleado` y añaden licencias, certificados y horas de vuelo.
6. `TRIPULACION_VUELO` y `EMPLEADO_IDIOMA` resuelven los dos N:M del modelo, con
   clave primaria compuesta.
7. `EMPLEADO` tiene una relación reflexiva 1:N (`id_supervisor`), que admite
   `NULL` en la raíz de la jerarquía.
8. `RESERVA → TARJETA_EMBARQUE` es 1:1, con `UNIQUE` sobre `id_reserva`.
9. `MODELO_AVION` se separa de `AVION` para no repetir las características
   técnicas; `ASIENTO` se separa porque la configuración de cabina depende de la
   unidad concreta, no solo del modelo.
10. `PUESTO` se separa de `EMPLEADO` para no repetir departamento, categoría y
    banda salarial en cada ficha.

## Cómo se coloca el diagrama

La posición se declara con una rejilla (`GRID` en `modelo.py`): 7 columnas × 4
filas. El alto de cada fila, el tamaño de página y el centro de cada caja se
calculan solos a partir del número de atributos, así que añadir un campo no
descuadra nada.

Las celdas que quedan vacías son deliberadas: sirven de corredor de trazado.

## Cómo se trazan las líneas

`rutas.py` genera varias rutas candidatas por relación (recta, en Z por un
canal, en L por dos canales) y elige la de menor penalización:

| Situación | Penalización |
|---|---|
| La línea pasaría por encima de una caja | prohibitiva |
| Cruza otro conector | alta |
| Se solapa en paralelo con otro conector | muy alta |
| Sale por un punto ya usado en ese lado | media |
| Longitud y número de giros | desempate |

Se trazan de la relación más corta a la más larga (las vecinas se quedan el
camino directo, las largas rodean), y después se hacen varias pasadas de
*rip-up & reroute*: se quita una línea, se vuelve a trazar contra el resto y
solo se acepta si mejora.

Resultado verificado sobre el trazado final:

- **0** líneas por encima de una caja
- **0** solapamientos
- **9** cruces entre líneas (de 34 relaciones)

El cálculo tarda unos 3 minutos, así que el resultado se guarda en
`rutas_cache.json` y solo se recalcula si cambia el modelo o los pesos.

## Notación

- `PK` clave primaria (negrita y subrayada)
- `FK` clave ajena (cursiva)
- `PF` clave primaria compuesta que además es ajena
- `UK` clave alternativa / `UNIQUE`
- Borde discontinuo: entidad débil o asociativa
- Color del encabezado: área funcional del subsistema

## Regenerar

Edita `modelo.py` y ejecuta:

```bash
python3 generar_vsdx.py   # -> aeropuerto_ER.vsdx  (recalcula el trazado si hace falta)
python3 generar_svg.py    # -> aeropuerto_ER.svg
python3 generar_html.py   # -> aeropuerto_ER.html
```

Sin dependencias: sólo Python 3.

## Validación

El `.vsdx` se comprueba con **libvisio** (`vsd2text`, `vsd2raw`), el mismo parser
de Visio que usan LibreOffice e Inkscape:

- Página de 57 × 40,3 in, 204 formas, 186 trazados con sus colores.
- Formato de texto intacto: 28 subrayados, exactamente las 28 claves primarias
  del modelo (`PK` + `PF`); 126 negritas y 66 cursivas.
- Las 26 entidades y los 34 nombres de relación aparecen en el texto extraído.

La página HTML se prueba con Playwright: sin errores de consola, zoom y filtro
operativos, el tema explícito gana sobre la preferencia del sistema, y sin
desborde horizontal a 390, 768 ni 1440 px.

Nota: es una validación fuerte, pero no equivale a abrir el `.vsdx` en Microsoft
Visio, que no está disponible en el entorno donde se genera.
