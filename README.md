# Diagrama Entidad-Relación — Gestión de un Aeropuerto

Modelo lógico relacional de un aeropuerto: **19 entidades**, **24 relaciones**,
en 3ª forma normal, generado como archivo **Visio nativo (`.vsdx`)** totalmente
editable. Lienzo de 48 × 33 pulgadas (tamaño póster: en Visio se ve completo con
`Ver → Ajustar a la ventana` y se hace zoom sin perder calidad).

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `aeropuerto_ER.vsdx` | **El diagrama en Visio.** Doble clic para abrirlo; todas las formas son editables. |
| `aeropuerto_ER.svg` | Vector alternativo. Visio también lo abre (`Archivo → Abrir`) y lo convierte en formas. Sirve igual para Word, PowerPoint o Google Docs. |
| `aeropuerto_ER.png` | Vista previa en imagen, lista para pegar en cualquier documento. |
| `modelo.py` | Entidades, atributos, relaciones y posiciones. **Única fuente de verdad.** |
| `generar_vsdx.py` | Construye el paquete `.vsdx` (OPC/ZIP + XML de Visio). Sin dependencias. |
| `generar_svg.py` | Construye el SVG a partir del mismo modelo. |

## Entidades

**Infraestructura aeroportuaria** — `AEROPUERTO`, `TERMINAL`, `PUERTA_EMBARQUE`, `PISTA`

**Operación aérea y flota** — `AEROLINEA`, `MODELO_AVION`, `AVION`, `VUELO`, `MANTENIMIENTO`

**Comercial / pasajero** — `PASAJERO`, `RESERVA`, `TARJETA_EMBARQUE`, `EQUIPAJE`

**Personal y tripulación** — `EMPLEADO`, `PILOTO`, `AZAFATA`, `IDIOMA`, `EMPLEADO_IDIOMA`, `TRIPULACION_VUELO`

## Decisiones de modelado

1. **`VUELO` lleva inicio y destino, no país.** `id_aerop_inicio` e
   `id_aerop_destino` son dos claves ajenas distintas hacia `AEROPUERTO`. El país
   se consulta a través del aeropuerto; duplicarlo en el vuelo rompería la 3FN.
2. **`AEROLINEA` se identifica por su permiso de operación (AOC)**, con número,
   autoridad emisora y fechas de expedición y caducidad. **No almacena precios**:
   el importe es un hecho de la `RESERVA`, no de la compañía.
3. **`PASAJERO` no guarda datos del billete.** El billete se reparte entre
   `RESERVA` (contrato, clase y precio) y `TARJETA_EMBARQUE` (asiento y embarque),
   porque son hechos de cada vuelo concreto, no de la persona.
4. **Los idiomas de la tripulación son un atributo multivaluado**, así que se
   modelan con la entidad `IDIOMA` y la asociativa `EMPLEADO_IDIOMA`, que además
   guarda el nivel MCER y el certificado. Nunca como una columna `idiomas` con
   valores separados por comas.
5. **`PILOTO` y `AZAFATA` son subtipos de `EMPLEADO`** en relación 1:1: comparten
   la clave `id_empleado` y añaden sus licencias, certificados y horas de vuelo.
6. `TRIPULACION_VUELO` resuelve el N:M entre `VUELO` y `EMPLEADO`; su clave
   primaria es compuesta.
7. `EMPLEADO` tiene una relación reflexiva 1:N (`id_supervisor`), que admite
   `NULL` en la raíz de la jerarquía.
8. `RESERVA → TARJETA_EMBARQUE` es 1:1, implementada con `UNIQUE` sobre
   `id_reserva`.
9. `MODELO_AVION` se separa de `AVION` para no repetir las características
   técnicas del modelo en cada aeronave de la flota.

## Organización del lienzo

Rejilla de **6 columnas × 4 filas**. Las celdas que quedan libres se usan a
propósito como corredores de trazado y para la leyenda y las notas, de modo que
las líneas discurren por canales despejados. El resultado no tiene ningún cruce
de líneas:

- Canales horizontales entre filas (`CH_A1`, `CH_A2`, `CH_B1`, `CH_B2`, `CH_C1`,
  `CH_C2`) para los conectores que cambian de fila.
- Canal vertical por el margen izquierdo (`CH_IZQ`) para la única relación que
  atraviesa el diagrama de arriba abajo (`AEROPUERTO → EMPLEADO`).
- Las dos claves ajenas `AEROPUERTO → VUELO` se **anidan** (la salida más a la
  izquierda usa el canal más bajo) para que no se corten entre sí.
- Los helpers `_straight()` y `_vert()` **validan** que el conector quede dentro
  de ambas cajas: si mueves una entidad y una línea deja de encajar, el generador
  falla con un error en vez de producir un diagrama torcido.

## Notación

- `PK` clave primaria (negrita y subrayada)
- `FK` clave ajena (cursiva)
- `PF` clave primaria compuesta que además es ajena
- `UK` clave alternativa / `UNIQUE`
- Borde discontinuo: entidad débil o asociativa
- Color del encabezado: área funcional del subsistema

## Regenerar el diagrama

Edita `modelo.py` y ejecuta:

```bash
python3 generar_vsdx.py   # -> aeropuerto_ER.vsdx
python3 generar_svg.py    # -> aeropuerto_ER.svg
```

No hace falta instalar nada: sólo Python 3.

## Validación

El `.vsdx` se comprueba de forma independiente con **libvisio** (`vsd2text`,
`vsd2raw`), el mismo parser de Visio que usan LibreOffice e Inkscape:

- Página de 48 × 33 in, 148 formas, 136 trazados con sus colores de relleno y borde.
- Formato de texto intacto: 21 subrayados, que son exactamente las 21 claves
  primarias del modelo (15 `PK` simples + 6 `PF` compuestas), 91 negritas y 46 cursivas.
- Las 19 entidades y los 24 nombres de relación aparecen en el texto extraído.

Nota: es una validación fuerte, pero no equivale a haber abierto el archivo en
Microsoft Visio, que no está disponible en el entorno donde se genera.
