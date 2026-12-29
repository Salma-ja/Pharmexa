-- Pharmexa RAG Demo — SQL Server schema matching local database `PharmexadDB`
-- Collation: Arabic_CI_AS (case-insensitive)

CREATE TABLE dbo.DrugInteractions (
    DDInterID_A NVARCHAR(50)  NOT NULL,
    Drug_A      NVARCHAR(150) NOT NULL,
    DDInterID_B NVARCHAR(50)  NOT NULL,
    Drug_B      NVARCHAR(150) NOT NULL,
    level       NVARCHAR(50)  NOT NULL
);

CREATE TABLE dbo.DrugNameMapping (
    OriginalName NVARCHAR(255) NOT NULL PRIMARY KEY,
    DDInterName  NVARCHAR(255) NOT NULL
);

CREATE TABLE dbo.JordanianDrugs (
    Trade_name           NVARCHAR(300) NOT NULL,
    FILLING              NVARCHAR(300) NOT NULL,
    DOSAGE               NVARCHAR(300) NULL,
    CONCENTRATE          NVARCHAR(MAX) NULL,
    STORES               NVARCHAR(300) NOT NULL,
    Scientific_name      NVARCHAR(MAX) NULL,
    Manufacturer_Company NVARCHAR(300) NOT NULL,
    COUNTRY              NVARCHAR(100) NOT NULL,
    Marketing_Company    NVARCHAR(300) NOT NULL,
    COUNTRY2             NVARCHAR(100) NOT NULL,
    JordanianDrugID      INT           NOT NULL
);
