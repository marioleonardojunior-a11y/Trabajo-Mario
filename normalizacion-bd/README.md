# Normalización — Book_2.xlsx

Ejercicio de normalización de una tabla de pagos de estudiante, siguiendo el
método de las dos referencias en video (1FN, 2FN y 3FN de Edgar F. Codd).

## Tablas

1. **Tabla sin normalizar** (fila 4) — los datos originales tal como se
   registraron: alumno, artículo comprado, precio y forma de pago, todo
   junto en una sola fila por transacción.
2. **FN1** (fila 17, ya existente) — primera forma normal: se separan las
   columnas compuestas (`ALUMNO` → `NOMBRE`/`APELLIDO`, `ESTUDIO` →
   `ESCUELA`/`CARRERA`/`MATERIA`) para que cada celda tenga un solo valor
   atómico, igual que en el video 2 al separar `nombre` y `dirección`.
3. **FN2 - ARTICULO** (fila 27, nueva) — se saca el grupo repetitivo de
   artículo/precio de la tabla de transacciones a un catálogo propio:
   `CODIGO` (M1, C1) y `PRECIO`, sin duplicar el precio en cada fila. Es el
   mismo paso que crea la tabla `PRODUCTOS` en el video 2.
4. **FN3 - FACTURA** (fila 33, nueva) — tabla puente con clave primaria
   sustituta `ID_FACTURA` (como la `id_compra` del video 2, porque
   `NUMERO` + `CODIGO_ARTICULO` juntos no identifican de forma única cada
   compra). Relaciona por llave foránea al alumno (`NUMERO` → `FN1.NUMERO`)
   y al artículo (`CODIGO_ARTICULO` → `FN2.CODIGO`), guardando solo lo que
   depende de esa transacción en concreto: fecha, cantidad y forma de pago.

## Claves

Notación igual a la del modelo del aeropuerto en este repo: `PK` clave
primaria (negrita y subrayada), `FK` clave ajena (cursiva).

| Tabla | PK | FK |
|---|---|---|
| FN1 | `NUMERO` | — |
| FN2 - ARTICULO | `CODIGO` | — |
| FN3 - FACTURA | `ID_FACTURA` | `NUMERO` → FN1.NUMERO · `CODIGO_ARTICULO` → FN2.CODIGO |

## Nota sobre los datos de origen

Las filas 11 y 12 (alumno matrícula 45) tienen el mismo `ITEM FACTURA` (1) y
fechas con formato invertido (`03.07.2026` vs `07.03.2026`). Se conservaron
tal cual estaban en el archivo original — no se corrigieron porque no forma
parte del ejercicio de normalización.
