# Documento teórico y metodológico: ETL de ventas

## 1. ¿Por qué? (problemática y contexto)
Los análisis y dashboards son tan confiables como los datos que los alimentan. En la práctica, las ventas llegan de exportaciones manuales, hojas de cálculo y sistemas distintos, con errores como duplicados, formatos de fecha mezclados, precios guardados como texto (`"$1,299.00"`), nombres con mayúsculas inconsistentes y valores imposibles (cantidades negativas). Analizar estos datos tal cual produce cifras incorrectas: duplicados que inflan los ingresos, fechas nulas que desaparecen de las series de tiempo, etc. Se dice que los analistas dedican entre el 60 % y el 80 % de su tiempo a preparar datos, por lo que automatizar esta etapa tiene alto valor.

## 2. ¿Para qué? (objetivo e impacto)
**Objetivo general:** construir un pipeline reproducible que transforme datos crudos de ventas en una tabla limpia, validada y consultable con SQL.

**Objetivos específicos**
1. Detectar y corregir inconsistencias de formato y de texto.
2. Validar reglas de negocio y apartar los registros inválidos con su motivo.
3. Cargar los datos en una base con restricciones que impidan reintroducir errores.
4. Producir un reporte de calidad que dé trazabilidad.

**Impacto:** el análisis posterior parte de datos confiables y cada decisión de limpieza queda documentada y es auditable.

## 3. ¿Cómo? (fundamento teórico y metodología)

### 3.1 Marco teórico
- **ETL:** patrón de integración de datos con tres fases: *Extract* (leer de la fuente), *Transform* (limpiar, estandarizar, validar) y *Load* (escribir en el destino). Se contrapone a ELT, donde la transformación ocurre dentro del almacén de datos.
- **Dimensiones de calidad de datos:** *completitud* (¿faltan valores?), *validez* (¿cumplen formato y rango?), *unicidad* (¿hay duplicados?), *consistencia* (¿se representa igual lo mismo?) y *exactitud*. Cada paso del pipeline ataca alguna.
- **Idempotencia:** ejecutar el pipeline varias veces produce el mismo resultado. Se logra recreando la tabla destino en cada corrida.
- **Principio de no pérdida silenciosa:** un registro rechazado se conserva en un archivo aparte con su motivo, en vez de eliminarse.
- **Integridad en el destino:** las restricciones `CHECK`, `NOT NULL` y `PRIMARY KEY` son la última línea de defensa si falla la validación en Python.

### 3.2 Problemas detectados y tratamiento
| Problema | Dimensión | Tratamiento en `src/etl.py` |
|---|---|---|
| Filas duplicadas exactas | Unicidad | `drop_duplicates()` |
| Espacios y mayúsculas en nombres | Consistencia | `strip()`, `title()`, `lower()` en email |
| Ciudad con variantes (`cdmx`, `Ciudad de Mexico`) | Consistencia | Diccionario de normalización |
| Fechas `AAAA-MM-DD` y `DD/MM/AAAA` | Validez | Dos `to_datetime` con formato explícito + `combine_first` |
| Precio como texto con `$` y `,` | Validez | Expresión regular + `to_numeric` |
| Fecha vacía, cantidad ≤ 0 o nula | Completitud / validez | Se aparta a `registros_rechazados.csv` con motivo |

**Decisión metodológica:** no se usa un parseo automático de fechas (`format="mixed"`) porque un valor como `05/03/2024` es ambiguo (¿5 de marzo o 3 de mayo?). Se declaran los formatos esperados; lo que no encaje se rechaza.

### 3.3 Metodología paso a paso
1. **Perfilado:** inspeccionar el CSV para catalogar los problemas (sección 3.2).
2. **Extracción:** leer todo como texto (`dtype=str`) para que pandas no adivine tipos y no pierda información.
3. **Transformación:** aplicar las limpiezas en orden (duplicados → texto → fechas → numéricos).
4. **Validación:** construir un motivo de rechazo por registro y separar válidos de inválidos.
5. **Enriquecimiento:** calcular `total = cantidad × precio`.
6. **Carga:** crear la tabla con `sql/esquema_destino.sql` e insertar con `to_sql`.
7. **Verificación:** comprobar que el conteo cargado coincide con lo esperado y que no hay totales ≤ 0.
8. **Reporte:** guardar métricas de calidad en `reporte_calidad.json`.

### 3.4 Evaluación del resultado
Métrica principal: **porcentaje aprovechado** = filas cargadas ÷ filas de entrada. Con los datos incluidos es 91.6 %. El restante (duplicados y rechazos) queda explicado en los archivos de salida.

## 4. Limitaciones y trabajo futuro
No se imputan valores faltantes; un registro con fecha vacía se rechaza en lugar de estimarse. Como mejora, se podrían agregar pruebas automatizadas con `pytest`, programar la ejecución (cron o Airflow), y usar un modelo dimensional (hechos y dimensiones) en lugar de una sola tabla.

## 5. Referencias
- Kimball, R. y Ross, M. *The Data Warehouse Toolkit.* Wiley.
- Wickham, H. (2014). *Tidy Data.* Journal of Statistical Software.
- Documentación de pandas: https://pandas.pydata.org/docs/
