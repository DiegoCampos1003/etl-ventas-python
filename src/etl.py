"""Pipeline ETL: extrae el CSV crudo, lo limpia/valida con pandas y lo carga en SQLite."""
import json
import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "data" / "raw" / "ventas_crudas.csv"
DB = RAIZ / "output" / "ventas.db"
RECHAZADOS = RAIZ / "output" / "registros_rechazados.csv"
REPORTE = RAIZ / "output" / "reporte_calidad.json"

CIUDADES = {"cdmx": "CDMX", "ciudad de mexico": "CDMX", "guadalajara": "Guadalajara",
            "monterrey": "Monterrey", "puebla": "Puebla"}


def extraer() -> pd.DataFrame:
    return pd.read_csv(ENTRADA, dtype=str)


def transformar(df: pd.DataFrame):
    rep = {"filas_entrada": len(df)}

    # 1. Duplicados exactos
    n = len(df)
    df = df.drop_duplicates().copy()
    rep["duplicados_eliminados"] = n - len(df)

    # 2. Texto: espacios, mayúsculas, categorías de ciudad
    for c in ["cliente", "producto", "categoria", "ciudad", "email"]:
        df[c] = df[c].str.strip()
    df["cliente"] = df["cliente"].str.title()
    df["email"] = df["email"].str.lower()
    df["ciudad"] = df["ciudad"].str.lower().map(CIUDADES)

    # 3. Fechas en dos formatos explícitos (ISO y DD/MM/AAAA)
    iso = pd.to_datetime(df["fecha"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df["fecha"], format="%d/%m/%Y", errors="coerce")
    df["fecha"] = iso.combine_first(dmy)

    # 4. Numéricos: quitar $ y comas
    df["precio"] = pd.to_numeric(df["precio"].str.replace(r"[$,]", "", regex=True), errors="coerce")
    df["cantidad"] = pd.to_numeric(df["cantidad"], errors="coerce")

    # 5. Validación: lo inválido se aparta con el motivo (no se descarta en silencio)
    motivos = pd.Series("", index=df.index)
    motivos[df["fecha"].isna()] += "fecha_invalida;"
    motivos[df["cantidad"].isna() | (df["cantidad"] <= 0)] += "cantidad_invalida;"
    motivos[df["precio"].isna() | (df["precio"] <= 0)] += "precio_invalido;"
    motivos[df["ciudad"].isna()] += "ciudad_desconocida;"
    rechazados = df[motivos != ""].assign(motivo=motivos[motivos != ""])
    limpios = df[motivos == ""].copy()

    limpios["cantidad"] = limpios["cantidad"].astype(int)
    limpios["total"] = (limpios["cantidad"] * limpios["precio"]).round(2)
    limpios["fecha"] = limpios["fecha"].dt.strftime("%Y-%m-%d")

    rep["registros_rechazados"] = len(rechazados)
    rep["filas_cargadas"] = len(limpios)
    rep["porcentaje_aprovechado"] = round(100 * len(limpios) / rep["filas_entrada"], 1)
    return limpios, rechazados, rep


def cargar(limpios: pd.DataFrame):
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.executescript((RAIZ / "sql" / "esquema_destino.sql").read_text(encoding="utf-8"))
    limpios.to_sql("ventas_limpias", con, if_exists="append", index=False)
    con.commit()
    return con


def verificar(con, esperado: int):
    n = con.execute("SELECT COUNT(*) FROM ventas_limpias").fetchone()[0]
    assert n == esperado, f"Se esperaban {esperado} filas y hay {n}"
    assert con.execute("SELECT COUNT(*) FROM ventas_limpias WHERE total <= 0").fetchone()[0] == 0


def main():
    if not ENTRADA.exists():
        raise SystemExit("Falta el CSV crudo. Ejecuta: python src/generar_datos_crudos.py")
    limpios, rechazados, rep = transformar(extraer())
    con = cargar(limpios)
    verificar(con, len(limpios))
    con.close()
    rechazados.to_csv(RECHAZADOS, index=False, encoding="utf-8")
    REPORTE.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
