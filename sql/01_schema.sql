IF DB_ID('RetailAnalyticsBI') IS NULL
BEGIN
    CREATE DATABASE RetailAnalyticsBI;
END
GO

USE RetailAnalyticsBI;
GO

-- 1. Dimensión Producto
CREATE TABLE DimProducto (
    ProductoID INT IDENTITY(1,1) PRIMARY KEY,
    SKU VARCHAR(20) NOT NULL UNIQUE,
    NombreProducto VARCHAR(120) NOT NULL,
    Categoria VARCHAR(60) NOT NULL,
    Subcategoria VARCHAR(60) NULL,
    CostoUnitario DECIMAL(10, 2) NOT NULL CHECK (CostoUnitario >= 0),
    PrecioVenta DECIMAL(10, 2) NOT NULL CHECK (PrecioVenta >= 0),
    StockMinimo INT NOT NULL DEFAULT 10 CHECK (StockMinimo >= 0)
);
GO

-- 2. Dimensión Sede (Tiendas o almacenes en Lima)
CREATE TABLE DimSede (
    SedeID INT IDENTITY(1,1) PRIMARY KEY,
    CodigoSede VARCHAR(15) NOT NULL UNIQUE,
    NombreSede VARCHAR(80) NOT NULL,
    Distrito VARCHAR(60) NOT NULL,
    TipoSede VARCHAR(30) NOT NULL -- Ej: 'Tienda', 'Distribuidora', 'Almacén'
);
GO

-- 3. Dimensión Calendario (Clave para inteligencia de tiempo en Power BI)
CREATE TABLE DimCalendario (
    FechaID INT PRIMARY KEY,        -- Formato YYYYMMDD (ej: 20261225)
    Fecha DATE NOT NULL UNIQUE,
    Anio INT NOT NULL,
    Trimestre INT NOT NULL,
    Mes INT NOT NULL,
    NombreMes VARCHAR(20) NOT NULL,
    DiaSemana VARCHAR(20) NOT NULL,
    EsFinDeSemana BIT NOT NULL
);
GO

-- 4. Tabla de Hechos: Ventas
CREATE TABLE FactVentas (
    VentaID INT IDENTITY(1,1) PRIMARY KEY,
    NumeroDocumento VARCHAR(30) NOT NULL,
    FechaID INT NOT NULL,
    ProductoID INT NOT NULL,
    SedeID INT NOT NULL,
    CantidadVendida INT NOT NULL CHECK (CantidadVendida > 0),
    PrecioUnitarioAplicado DECIMAL(10, 2) NOT NULL,
    MontoTotal AS (CantidadVendida * PrecioUnitarioAplicado) PERSISTED,
    CONSTRAINT FK_FactVentas_Calendario FOREIGN KEY (FechaID) REFERENCES DimCalendario(FechaID),
    CONSTRAINT FK_FactVentas_Producto FOREIGN KEY (ProductoID) REFERENCES DimProducto(ProductoID),
    CONSTRAINT FK_FactVentas_Sede FOREIGN KEY (SedeID) REFERENCES DimSede(SedeID)
);
GO

-- 5. Tabla de Hechos: Inventario Diario (Snapshot)
CREATE TABLE FactInventarioDiario (
    InventarioID INT IDENTITY(1,1) PRIMARY KEY,
    FechaID INT NOT NULL,
    ProductoID INT NOT NULL,
    SedeID INT NOT NULL,
    StockActual INT NOT NULL CHECK (StockActual >= 0),
    CONSTRAINT FK_FactInv_Calendario FOREIGN KEY (FechaID) REFERENCES DimCalendario(FechaID),
    CONSTRAINT FK_FactInv_Producto FOREIGN KEY (ProductoID) REFERENCES DimProducto(ProductoID),
    CONSTRAINT FK_FactInv_Sede FOREIGN KEY (SedeID) REFERENCES DimSede(SedeID),
    CONSTRAINT UQ_Inventario_Diario UNIQUE (FechaID, ProductoID, SedeID)
);
GO