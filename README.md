# Retail Sales & Inventory BI Pipeline

Proyecto de **Análisis de Datos e Inteligencia de Negocios (BI)** orientado a operaciones de retail/distribuidora en Lima. Implementa un flujo completo desde la generación y limpieza de datos en Python hasta el modelado estrella en SQL Server y la visualización de KPIs en Power BI.

## Objetivo
Identificar patrones de ventas y detectar **quiebres de stock** o productos en riesgo crítico para facilitar la reposición oportuna y la toma de decisiones comerciales.

## Estructura del Repositorio
```text
retail-sales-inventory-bi-/
├── data/
│   ├── raw/                # Datos crudos simulados (con duplicados y nulos)
│   └── processed/          # Tablas limpias listas para SQL Server / Power BI
├── scripts/
│   └── generate_and_clean.py  # Pipeline ETL en Python (pandas, numpy, openpyxl)
├── sql/
│   ├── 01_schema.sql       # Creación de BD y Modelo Estrella en SQL Server
│   └── 02_queries_kpi.sql  # Vistas y CTEs para KPIs y alertas de stock
├── powerbi/                # Archivo .pbix y capturas del dashboard
└── README.md
## Vista Previa del Dashboard

### Ventas y Rendimiento Comercial
![Dashboard Ventas](powerbi/dashboard_ventas.png)

### Inventario y Quiebres de Stock
![Dashboard Inventario](powerbi/dashboard_inventario.png)