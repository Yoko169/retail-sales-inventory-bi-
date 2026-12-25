import os
import numpy as np
import pandas as pd

# Crear carpetas de salida si no existen
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

np.random.seed(42)

# -------------------------------------------------------------------------
# 1. GENERACIÓN DE DATOS CRUDOS (Simulación Retail / Distribuidora en Lima)
# -------------------------------------------------------------------------
productos = pd.DataFrame({
    "SKU": [f"PRD-{i:03d}" for i in range(1, 11)],
    "NombreProducto": [
        "Arroz Extra 5kg", "Aceite Vegetal 1L", "Leche Evaporada 400g",
        "Azúcar Rubia 1kg", "Atún en Trozos 170g", "Detergente 800g",
        "Papel Higiénico 4un", "Fideos Spaghetti 500g", "Galleta Soda Pack",
        "Agua Sin Gas 2.5L"
    ],
    "Categoria": [
        "Abarrotes", "Abarrotes", "Lácteos", "Abarrotes", "Conservas",
        "Limpieza", "Limpieza", "Abarrotes", "Snacks", "Bebidas"
    ],
    "CostoUnitario": [16.50, 7.20, 3.40, 3.80, 4.90, 6.80, 5.10, 2.90, 2.50, 2.10],
    "PrecioVenta":   [21.90, 9.50, 4.50, 4.90, 6.50, 9.20, 7.50, 3.90, 3.50, 3.00],
    "StockMinimo":   [20, 25, 30, 20, 25, 15, 20, 30, 25, 40]
})

sedes = pd.DataFrame({
    "CodigoSede": ["SJL-01", "ATE-02", "SMP-03"],
    "NombreSede": ["Tienda SJL Central", "Distribuidora Ate", "Tienda SMP Norte"],
    "Distrito": ["San Juan de Lurigancho", "Ate", "San Martín de Porres"],
    "TipoSede": ["Tienda", "Distribuidora", "Tienda"]
})

fechas = pd.date_range(start="2026-01-01", end="2026-12-31", freq="D")

# Generar ventas crudas (con duplicados y nulos intencionales para limpiar)
n_ventas = 1500
ventas_raw = pd.DataFrame({
    "NumeroDocumento": [f"B001-{np.random.randint(10000, 99999)}" for _ in range(n_ventas)],
    "Fecha": np.random.choice(fechas, n_ventas),
    "SKU": np.random.choice(productos["SKU"], n_ventas),
    "CodigoSede": np.random.choice(sedes["CodigoSede"], n_ventas),
    "CantidadVendida": np.random.randint(1, 15, n_ventas),
})
ventas_raw = ventas_raw.merge(productos[["SKU", "PrecioVenta"]], on="SKU", how="left")
ventas_raw.rename(columns={"PrecioVenta": "PrecioUnitarioAplicado"}, inplace=True)

# Inyectar suciedad intencional (duplicados, espacios, nulos)
ventas_raw = pd.concat([ventas_raw, ventas_raw.sample(25, random_state=42)], ignore_index=True)
ventas_raw.loc[ventas_raw.sample(15, random_state=7).index, "PrecioUnitarioAplicado"] = np.nan
ventas_raw["SKU"] = ventas_raw["SKU"].apply(lambda x: f" {x} " if np.random.rand() < 0.05 else x)

# Generar inventario diario (últimos 30 días)
inv_rows = []
for f in fechas[-30:]:
    for sku in productos["SKU"]:
        for sede in sedes["CodigoSede"]:
            inv_rows.append({
                "Fecha": f,
                "SKU": sku,
                "CodigoSede": sede,
                "StockActual": int(np.random.choice([0, 5, 12, 18, 35, 50, 80], p=[0.08, 0.12, 0.15, 0.15, 0.2, 0.15, 0.15]))
            })
inv_raw = pd.DataFrame(inv_rows)

# Guardar crudos
productos.to_excel("data/raw/productos.xlsx", index=False)
sedes.to_csv("data/raw/sedes.csv", index=False)
ventas_raw.to_csv("data/raw/ventas_raw.csv", index=False)
inv_raw.to_csv("data/raw/inventario_diario_raw.csv", index=False)

# -------------------------------------------------------------------------
# 2. LIMPIEZA Y VALIDACIÓN (ETL)
# -------------------------------------------------------------------------
ventas_clean = ventas_raw.copy()

# Normalizar texto (quitar espacios)
ventas_clean["SKU"] = ventas_clean["SKU"].astype(str).str.strip().str.upper()
ventas_clean["CodigoSede"] = ventas_clean["CodigoSede"].astype(str).str.strip().str.upper()

# Eliminar duplicados exactos
duplicados_antes = ventas_clean.duplicated().sum()
ventas_clean = ventas_clean.drop_duplicates()

# Imputar precios faltantes usando el catálogo oficial de productos
nulos_antes = ventas_clean["PrecioUnitarioAplicado"].isna().sum()
mapa_precios = productos.set_index("SKU")["PrecioVenta"].to_dict()
ventas_clean["PrecioUnitarioAplicado"] = ventas_clean["PrecioUnitarioAplicado"].fillna(
    ventas_clean["SKU"].map(mapa_precios)
)

# Calcular FechaID (YYYYMMDD) y MontoTotal
ventas_clean["Fecha"] = pd.to_datetime(ventas_clean["Fecha"])
ventas_clean["FechaID"] = ventas_clean["Fecha"].dt.strftime("%Y%m%d").astype(int)
ventas_clean["MontoTotal"] = (ventas_clean["CantidadVendida"] * ventas_clean["PrecioUnitarioAplicado"]).round(2)

# Inventario limpio
inv_clean = inv_raw.drop_duplicates(subset=["Fecha", "SKU", "CodigoSede"]).copy()
inv_clean["FechaID"] = pd.to_datetime(inv_clean["Fecha"]).dt.strftime("%Y%m%d").astype(int)

# Dimensión Calendario
calendario = pd.DataFrame({"Fecha": fechas})
calendario["FechaID"] = calendario["Fecha"].dt.strftime("%Y%m%d").astype(int)
calendario["Anio"] = calendario["Fecha"].dt.year
calendario["Trimestre"] = calendario["Fecha"].dt.quarter
calendario["Mes"] = calendario["Fecha"].dt.month
calendario["NombreMes"] = calendario["Fecha"].dt.strftime("%B")
calendario["DiaSemana"] = calendario["Fecha"].dt.strftime("%A")
calendario["EsFinDeSemana"] = calendario["Fecha"].dt.day_of_week.isin([5, 6]).astype(int)

# Exportar procesados
productos.to_csv("data/processed/dim_producto.csv", index=False)
sedes.to_csv("data/processed/dim_sede.csv", index=False)
calendario.to_csv("data/processed/dim_calendario.csv", index=False)
ventas_clean.to_csv("data/processed/fact_ventas.csv", index=False)
inv_clean.to_csv("data/processed/fact_inventario_diario.csv", index=False)

print("ETL completado:")
print(f"- Duplicados eliminados en ventas: {duplicados_antes}")
print(f"- Precios nulos imputados en ventas: {nulos_antes}")
print(f"- Filas finales en fact_ventas.csv: {len(ventas_clean)}")
print(f"- Filas finales en fact_inventario_diario.csv: {len(inv_clean)}")