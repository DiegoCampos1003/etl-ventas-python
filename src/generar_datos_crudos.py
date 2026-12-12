"""Genera un CSV 'sucio' sintético (semilla fija) que simula una exportación manual de ventas."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(7)
RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "data" / "raw" / "ventas_crudas.csv"

PRODUCTOS = [("Audífonos Bluetooth", "Electrónica", 799), ("Teclado mecánico", "Electrónica", 1299),
             ("Cafetera", "Hogar", 1099), ("Lámpara LED", "Hogar", 329),
             ("Tapete de yoga", "Deportes", 349), ("Mancuernas 5kg", "Deportes", 499),
             ("Jeans", "Moda", 699), ("Sudadera", "Moda", 599)]
NOMBRES = ["ana garcía", "LUIS PÉREZ", "María López", "carlos ramírez", "SOFÍA TORRES", "Jorge Flores", "laura gómez", "DIEGO RIVERA"]
CIUDADES = ["CDMX", "cdmx", "Ciudad de Mexico", "Guadalajara", "guadalajara ", "Monterrey", "MONTERREY", "Puebla", "puebla"]


def main():
    filas = []
    for i in range(1, 1501):
        prod, cat, precio = random.choice(PRODUCTOS)
        d = date(2024, 1, 1) + timedelta(days=random.randint(0, 364))
        fecha = d.isoformat() if random.random() < 0.6 else d.strftime("%d/%m/%Y")
        if random.random() < 0.03:
            fecha = ""
        nombre = random.choice(NOMBRES)
        email = f"{nombre.split()[0].lower()}{random.randint(1, 30)}@correo.com"
        if random.random() < 0.05:
            email = email.upper()
        cantidad = random.choice([1, 1, 1, 2, 2, 3, 4])
        if random.random() < 0.03:
            cantidad = random.choice([0, -1, None])
        p = f"${precio:,.2f}" if random.random() < 0.5 else str(precio)
        filas.append({"id_venta": i, "fecha": fecha, "cliente": ("  " + nombre) if random.random() < 0.1 else nombre,
                      "email": email, "producto": prod, "categoria": cat, "cantidad": cantidad,
                      "precio": p, "ciudad": random.choice(CIUDADES)})
    df = pd.DataFrame(filas)
    # duplicados exactos (error típico de exportación)
    df = pd.concat([df, df.sample(40, random_state=1)], ignore_index=True)
    df = df.sample(frac=1, random_state=3).reset_index(drop=True)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA, index=False, encoding="utf-8")
    print(f"{len(df)} filas crudas escritas en {SALIDA}")


if __name__ == "__main__":
    main()
