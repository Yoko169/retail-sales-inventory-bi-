USE RetailAnalyticsBI;
GO

-- Vista 1: Alertas de Quiebre de Stock y Stock en Riesgo (Último registro por sede/producto)
CREATE OR ALTER VIEW vw_AlertasStock AS
WITH UltimoInventario AS (
    SELECT 
        i.ProductoID,
        i.SedeID,
        i.FechaID,
        i.StockActual,
        ROW_NUMBER() OVER (PARTITION BY i.ProductoID, i.SedeID ORDER BY i.FechaID DESC) AS rn
    FROM FactInventarioDiario i
)
SELECT 
    p.SKU,
    p.NombreProducto,
    p.Categoria,
    s.NombreSede,
    s.Distrito,
    c.Fecha AS UltimaFechaRegistro,
    u.StockActual,
    p.StockMinimo,
    CASE 
        WHEN u.StockActual = 0 THEN 'QUIEBRE TOTAL'
        WHEN u.StockActual <= p.StockMinimo THEN 'STOCK CRÍTICO'
        ELSE 'ÓPTIMO'
    END AS EstadoStock,
    (p.StockMinimo - u.StockActual) AS UnidadesFaltantes
FROM UltimoInventario u
INNER JOIN DimProducto p ON u.ProductoID = p.ProductoID
INNER JOIN DimSede s ON u.SedeID = s.SedeID
INNER JOIN DimCalendario c ON u.FechaID = c.FechaID
WHERE u.rn = 1;
GO

-- Vista 2: Resumen Mensual de Ventas por Categoría y Sede
CREATE OR ALTER VIEW vw_VentasMensuales AS
SELECT 
    c.Anio,
    c.Mes,
    c.NombreMes,
    s.NombreSede,
    s.Distrito,
    p.Categoria,
    COUNT(DISTINCT v.NumeroDocumento) AS TotalTickets,
    SUM(v.CantidadVendida) AS UnidadesVendidas,
    SUM(v.MontoTotal) AS VentasTotales,
    CAST(SUM(v.MontoTotal) / NULLIF(COUNT(DISTINCT v.NumeroDocumento), 0) AS DECIMAL(10, 2)) AS TicketPromedio
FROM FactVentas v
INNER JOIN DimCalendario c ON v.FechaID = c.FechaID
INNER JOIN DimSede s ON v.SedeID = s.SedeID
INNER JOIN DimProducto p ON v.ProductoID = p.ProductoID
GROUP BY c.Anio, c.Mes, c.NombreMes, s.NombreSede, s.Distrito, p.Categoria;
GO