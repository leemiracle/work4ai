<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 3 Database Structure · fetched 2026-11-12 -->

# Database Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compression/categories/cryptos_categories.gzip](compression/categories/cryptos_categories.gzip)
- [compression/categories/currencies_categories.gzip](compression/categories/currencies_categories.gzip)
- [compression/categories/equities_categories.gzip](compression/categories/equities_categories.gzip)
- [compression/categories/etfs_categories.gzip](compression/categories/etfs_categories.gzip)
- [compression/categories/funds_categories.gzip](compression/categories/funds_categories.gzip)
- [compression/categories/indices_categories.gzip](compression/categories/indices_categories.gzip)
- [compression/categories/moneymarkets_categories.gzip](compression/categories/moneymarkets_categories.gzip)
- [compression/equities.bz2](compression/equities.bz2)
- [compression/etfs.bz2](compression/etfs.bz2)
- [compression/funds.bz2](compression/funds.bz2)
- [compression/indices.bz2](compression/indices.bz2)
- [compression/moneymarkets.bz2](compression/moneymarkets.bz2)
- [database/equities/ASE.csv](database/equities/ASE.csv)
- [database/equities/NMS.csv](database/equities/NMS.csv)
- [examples/FInance Database - 1. Getting Started.ipynb](examples/FInance Database - 1. Getting Started.ipynb)

</details>



FinanceDatabase employs a three-layer data architecture designed to balance data completeness, distribution efficiency, and query performance. This document explains how financial instrument data flows through these layers: raw CSV files, compressed full datasets (.bz2), and compressed category metadata (.gzip).

## Overview

The database architecture consists of three distinct layers, each serving a specific purpose in the data pipeline:

**Three-Layer Architecture Diagram**

```mermaid
graph TB
    subgraph "Layer 1: Raw Data"
        CSV["database/*.csv<br>Source of Truth<br>Human-readable"]
    end
    
    subgraph "Layer 2: Compressed Full Data"
        BZ2["compression/*.bz2<br>Complete Datasets<br>BZ2 Compression"]
    end
    
    subgraph "Layer 3: Category Metadata"
        GZIP["compression/categories/*_categories.gzip<br>Unique Values per Column<br>GZIP Compression"]
        JSON["compression/categories/categories.json<br>GICS Hierarchy"]
    end
    
    CSV -->|"Weekly Automation"| BZ2
    CSV -->|"Extract Categories"| GZIP
    JSON -->|"Validation"| GZIP
    
    BZ2 -->|"Loaded by<br>Python Package"| PKG["Python Package<br>Asset Classes"]
    GZIP -->|"Loaded for<br>show_options()"| PKG
```

**Layer Characteristics:**

| Layer | Format | Purpose | Size | Loading |
|-------|--------|---------|------|---------|
| 1: Raw CSV | CSV | Source of truth, editable | Largest | Not loaded by package |
| 2: Compressed Full Data | .bz2 | Complete instrument data | ~10-20% of CSV | Loaded once per session |
| 3: Category Metadata | .gzip | Filtering options | <1% of CSV | Loaded on demand |

This architecture enables the Python package to quickly provide filtering options (Layer 3) without loading complete datasets (Layer 2) until needed. For details on each layer, see the corresponding subsections: [Raw Database Files](#3.1), [Compressed Data Files](#3.2), [Category Files](#3.3), and [Compression Strategy](#3.4).

Sources: [database/equities/NMS.csv:1](), [compression/equities.bz2:1](), [compression/categories/equities_categories.gzip:1](), [.github/workflows/database_update.yml:196-339]()

## Data Flow Through Layers

The database maintains data consistency through an automated pipeline that transforms raw CSV files into optimized compressed formats.

**Data Transformation Pipeline**

```mermaid
flowchart TB
    subgraph "Data Sources"
        EXT["External APIs<br>NASDAQ/NYSE/AMEX"]
        MAN["Manual Updates<br>GitHub Issues/PRs"]
    end
    
    subgraph "Layer 1: database/ Directory"
        CSV1["equities.csv<br>300,000+ rows"]
        CSV2["etfs.csv<br>40,000+ rows"]
        CSV3["Other CSVs<br>funds, indices, etc"]
    end
    
    subgraph "Transformation Jobs"
        COMP["Compression Job<br>.github/workflows/<br>database_update.yml:196-222"]
        CAT["Categorization Job<br>.github/workflows/<br>database_update.yml:249-339"]
        VAL["Validation Job<br>.github/workflows/<br>database_update.yml:367-397"]
    end
    
    subgraph "Layer 2: compression/ Directory"
        BZ2_1["equities.bz2<br>Full data, BZ2"]
        BZ2_2["etfs.bz2<br>Full data, BZ2"]
        BZ2_3["Other .bz2 files"]
    end
    
    subgraph "Layer 3: compression/categories/ Directory"
        GZIP1["equities_categories.gzip<br>Unique values, GZIP"]
        GZIP2["etfs_categories.gzip<br>Unique values, GZIP"]
        GZIP3["Other *_categories.gzip"]
        GJSON["categories.json<br>GICS hierarchy"]
    end
    
    EXT -->|"Weekly Cron"| CSV1
    MAN -->|"Manual"| CSV1
    MAN -->|"Manual"| CSV2
    MAN -->|"Manual"| CSV3
    
    CSV1 --> COMP
    CSV2 --> COMP
    CSV3 --> COMP
    
    COMP --> BZ2_1
    COMP --> BZ2_2
    COMP --> BZ2_3
    
    CSV1 --> CAT
    CSV2 --> CAT
    CSV3 --> CAT
    
    CAT --> GZIP1
    CAT --> GZIP2
    CAT --> GZIP3
    
    GZIP1 --> VAL
    GJSON --> VAL
```

**Pipeline Stages:**

1. **Data Ingestion**: Raw CSV files are updated either automatically (equities) or manually (other assets)
2. **Compression**: Full datasets compressed to .bz2 format (10-20% of original size)
3. **Category Extraction**: Unique values extracted and compressed to .gzip format (<1% of original)
4. **Validation**: GICS categories validated against `categories.json` schema

The pipeline runs on every push to the repository and on a weekly schedule (Sundays at 12:00 UTC). See [Automated Update Pipeline](#5) for details on the workflow orchestration.

Sources: [.github/workflows/database_update.yml:1-6](), [.github/workflows/database_update.yml:196-339](), [.github/workflows/database_update.yml:367-397]()

## Asset Class Files

Seven asset classes are supported, each with files in all three layers:

**Asset Class File Mapping**

| Asset Class | Layer 1 (Raw) | Layer 2 (Compressed) | Layer 3 (Categories) |
|-------------|---------------|----------------------|----------------------|
| Equities | database/equities.csv | compression/equities.bz2 | compression/categories/equities_categories.gzip |
| ETFs | database/etfs.csv | compression/etfs.bz2 | compression/categories/etfs_categories.gzip |
| Funds | database/funds.csv | compression/funds.bz2 | compression/categories/funds_categories.gzip |
| Indices | database/indices.bz2 | compression/indices.bz2 | compression/categories/indices_categories.gzip |
| Currencies | database/currencies.csv | compression/currencies.bz2 | compression/categories/currencies_categories.gzip |
| Cryptos | database/cryptos.csv | compression/cryptos.bz2 | compression/categories/cryptos_categories.gzip |
| Money Markets | database/moneymarkets.csv | compression/moneymarkets.bz2 | compression/categories/moneymarkets_categories.gzip |

Each asset class has a distinct schema optimized for its instrument type. For example, equities include sector/industry classification (GICS), while ETFs focus on category groups and fund families. See [Raw Database Files](#3.1) for detailed schemas.

Sources: [database/equities/NMS.csv:1](), [compression/equities.bz2:1](), [compression/categories/equities_categories.gzip:1](), [.github/workflows/database_update.yml:203-222]()

## Compression Formats

The database uses two different compression algorithms, each optimized for its specific use case:

**Compression Format Comparison**

```mermaid
graph LR
    subgraph "Layer 2: Full Data"
        BZ2["BZ2 Compression<br>Higher ratio<br>Slower decompression<br>Used for complete datasets"]
    end
    
    subgraph "Layer 3: Categories"
        GZIP["GZIP Compression<br>Lower ratio<br>Faster decompression<br>Used for metadata"]
    end
    
    CSV["Raw CSV"] --> BZ2
    CSV --> EXT["Extract<br>unique values"] --> GZIP
```

**Format Characteristics:**

| Format | Use Case | Compression Ratio | Speed | Package Usage |
|--------|----------|-------------------|-------|---------------|
| BZ2 | Complete instrument data | 10-20% of original | Slower | Loaded once, cached in memory |
| GZIP | Category metadata | <1% of original | Faster | Loaded on-demand for filtering |

The choice of BZ2 for full datasets prioritizes storage efficiency (important for large files like `equities.csv` with 300,000+ rows), while GZIP for category metadata prioritizes access speed (important for interactive filtering operations). See [Compression Strategy](#3.4) for the detailed rationale behind these choices.

Sources: [compression/equities.bz2:1](), [compression/categories/equities_categories.gzip:1](), [.github/workflows/database_update.yml:196-222](), [.github/workflows/database_update.yml:249-339]()

## Category Metadata Structure

Layer 3 files contain extracted metadata that enables efficient filtering without loading complete datasets. Each asset class has a corresponding `*_categories.gzip` file storing unique values for every column.

**Category File Structure**

```mermaid
graph TB
    subgraph "equities_categories.gzip"
        direction TB
        COL1["Column: sector<br>11 unique values"]
        COL2["Column: industry_group<br>24 unique values"]
        COL3["Column: industry<br>63 unique values"]
        COL4["Column: country<br>111 unique values"]
        COL5["Column: exchange<br>83 unique values"]
        COL6["Column: market_cap<br>5 unique values"]
    end
    
    subgraph "categories.json"
        GICS["GICS Hierarchy<br>Sector → Industry Group → Industry<br>Validation Schema"]
    end
    
    GICS -.->|"Validates"| COL1
    GICS -.->|"Validates"| COL2
    GICS -.->|"Validates"| COL3
```

The category files serve two purposes:
1. **Filtering**: Provide available options to `show_options()` method without loading full datasets
2. **Validation**: Enable checking user filters against known valid values

For equities, the GICS hierarchy defined in `categories.json` enforces consistency across the sector/industry group/industry relationships. The validation job ensures all combinations in the database match the GICS standard. See [Category Files](#3.3) for implementation details.

Sources: [compression/categories/equities_categories.gzip:1](), [compression/categories/cryptos_categories.gzip:1](), [.github/workflows/database_update.yml:367-397]()

## Layer Dependencies

The three layers have specific dependencies that determine the order of processing:

**Layer Dependency Graph**

```mermaid
graph TB
    L1["Layer 1: Raw CSV<br>database/*.csv<br>Source of Truth"]
    
    L2A["Layer 2: equities.bz2"]
    L2B["Layer 2: etfs.bz2"]
    L2C["Layer 2: Other .bz2"]
    
    L3A["Layer 3: equities_categories.gzip"]
    L3B["Layer 3: etfs_categories.gzip"]
    L3C["Layer 3: Other *_categories.gzip"]
    L3D["Layer 3: categories.json"]
    
    PKG["Python Package<br>financedatabase"]
    
    L1 -->|"BZ2 compression"| L2A
    L1 -->|"BZ2 compression"| L2B
    L1 -->|"BZ2 compression"| L2C
    
    L1 -->|"Extract + GZIP"| L3A
    L1 -->|"Extract + GZIP"| L3B
    L1 -->|"Extract + GZIP"| L3C
    
    L3D -->|"GICS validation"| L3A
    
    L2A -->|"Loaded by asset class"| PKG
    L2B -->|"Loaded by asset class"| PKG
    L2C -->|"Loaded by asset class"| PKG
    
    L3A -->|"show_options()"| PKG
    L3B -->|"show_options()"| PKG
    L3C -->|"show_options()"| PKG
```

**Dependency Rules:**

1. **Layer 1 → Layer 2**: Full datasets can be compressed independently
2. **Layer 1 → Layer 3**: Category extraction requires parsing CSV columns
3. **Layer 3 (JSON) → Layer 3 (GZIP)**: GICS validation requires `categories.json`
4. **Layers 2 & 3 → Python Package**: Package depends on both compressed formats

This architecture allows the Python package to make intelligent loading decisions: category files load first for quick filtering, then full datasets load only when data is actually needed. See [Python Package](#4) for implementation details.

Sources: [.github/workflows/database_update.yml:196-222](), [.github/workflows/database_update.yml:249-339](), [.github/workflows/database_update.yml:367-397]()

## Data Organization by Asset Class

Each asset class has a specific data structure designed to capture the relevant attributes for that financial instrument type.

```mermaid
graph LR
    Database["FinanceDatabase"] --> Equities["Equities<br>(Stocks)"]
    Database --> ETFs["ETFs"]
    Database --> Funds["Funds"]
    Database --> Indices["Indices"]
    Database --> Currencies["Currencies"]
    Database --> Cryptos["Cryptocurrencies"]
    Database --> MoneyMarkets["Money Markets"]
    
    Equities --- EquitiesDetail["Key fields:<br>symbol, name, sector,<br>industry_group, industry,<br>market_cap, country"]
    ETFs --- ETFsDetail["Key fields:<br>symbol, name, category_group,<br>category, family"]
    Funds --- FundsDetail["Key fields:<br>symbol, name, category_group,<br>category, family"]
    Indices --- IndicesDetail["Key fields:<br>symbol, name, category_group,<br>category"]
    Currencies --- CurrenciesDetail["Key fields:<br>symbol, base_currency,<br>quote_currency"]
    Cryptos --- CryptosDetail["Key fields:<br>symbol, name, cryptocurrency,<br>currency"]
    MoneyMarkets --- MoneyMarketsDetail["Key fields:<br>symbol, name, currency,<br>family"]
```

Sources: [database/equities/NMS.csv:1-2](), [compression/etfs.bz2:1-2]()

## Conclusion

The database structure of FinanceDatabase is designed to efficiently store, organize, and provide access to a wide range of financial data across multiple asset classes. The combination of raw CSV files, compressed data files, and categorization files creates a system that balances comprehensive data storage with efficient distribution and access.

For details on how to access this data through the Python package, see [Python Package](#4), and for information on the specific asset categories and their organization, see [Asset Class Modules](#4.3).

---

