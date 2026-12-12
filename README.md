# 🔄 ETL de ventas con Python y SQL

Pipeline **ETL** (Extract, Transform, Load) que toma una exportación de ventas con errores típicos del mundo real (duplicados, fechas en dos formatos, precios como texto, ciudades escritas de varias formas, cantidades inválidas), la limpia y valida con **pandas**, y la carga en una base de datos **SQLite** con restricciones de integridad.

> 📄 Documento teórico y metodológico: [`docs/teoria.md`](docs/teoria.md)

## Objetivo
Convertir datos crudos y poco confiables en una tabla limpia y auditable, **sin descartar nada en silencio**: cada registro inválido se aparta con su motivo y se genera un reporte de calidad.

## Requisitos
- Python 3.9 o superior
- Dependencias: `pip install -r requirements.txt` (pandas ≥ 2.0)

## Cómo ejecutarlo (paso a paso)
```bash
git clone https://github.com/DiegoCampos1003/etl-ventas-python.git
cd etl-ventas-python
python -m venv .venv && source .venv/bin/activate   # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/generar_datos_crudos.py   # 1. (opcional) regenera data/raw/ventas_crudas.csv
python src/etl.py                    # 2. ejecuta el pipeline
```

### Resultados (carpeta `output/`)
| Archivo | Contenido |
|---|---|
| `ventas.db` | SQLite con la tabla `ventas_limpias` |
| `registros_rechazados.csv` | Filas inválidas con su `motivo` |
| `reporte_calidad.json` | Métricas: entrada, duplicados, rechazos, % aprovechado |

Ejemplo de reporte con los datos incluidos: 1,540 filas de entrada → 40 duplicados → 89 rechazadas → **1,411 cargadas (91.6 %)**.

## Estructura
```
etl-ventas-python/
├── README.md
├── requirements.txt
├── docs/teoria.md
├── data/raw/ventas_crudas.csv    # insumo de datos
├── sql/esquema_destino.sql       # DDL de la tabla destino
├── src/
│   ├── generar_datos_crudos.py   # datos sintéticos "sucios" reproducibles
│   └── etl.py                    # extract → transform → validate → load
└── output/                       # resultados
```

## Datos
CSV **sintético** (semilla fija) que imita una exportación manual. Para usar datos reales, reemplaza `data/raw/ventas_crudas.csv` por tu archivo (por ejemplo, de Kaggle o datos.gob.mx) y ajusta los diccionarios de limpieza en `src/etl.py`.

## Habilidades demostradas
pandas · Limpieza y validación de datos · Diseño de pipelines ETL · SQLite · Control de calidad de datos · Rutas relativas y reproducibilidad
