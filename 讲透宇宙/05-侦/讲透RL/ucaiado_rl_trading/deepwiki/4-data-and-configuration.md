<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · page 4 Data and Configuration · fetched 2026-12-07 -->

# Data and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/misc/ajustes.tsv](data/misc/ajustes.tsv)
- [data/misc/config.txt](data/misc/config.txt)
- [data/misc/du.txt](data/misc/du.txt)

</details>



This document covers the data files, configuration parameters, and file formats used by the rl_trading system. This includes market data formats, configuration files, and the data processing pipeline for Brazilian interest rate futures trading.

For information about the preprocessing scripts that transform raw BVMF data, see [Data Processing Scripts](#3.5). For details about how environments consume this data during simulation, see [Interest Rate Environment](#3.2.2).

## Data Sources and Formats

The system processes multiple types of data files to support Brazilian interest rate futures trading simulations:

### Settlement Price Data

Settlement prices are stored in tab-separated value format and provide daily price adjustments for DI1 futures contracts.

**File Format: `data/misc/ajustes.tsv`**

| Column | Description | Example |
|--------|-------------|---------|
| `CMM` | Contract code (instrument + expiry) | `DI1F17`, `DI1G18` |
| `DATA` | Date in DD/MM/YYYY format | `02/01/2017` |
| `PU_ANTERIOR` | Previous settlement price | `99999.98` |
| `PU_ATUAL` | Current settlement price | `100000.0` |

The contract codes follow the pattern `DI1{MONTH}{YEAR}` where month letters map to expiration months as defined in the configuration.

```mermaid
graph LR
    subgraph "Settlement Data Flow"
        TSV["ajustes.tsv<br/>Settlement Prices"]
        DI_UTILS["di_utilities.py<br/>Price Calculations"]
        ENV["YieldCrvEnv<br/>Environment State"]
    end
    
    TSV --> DI_UTILS
    DI_UTILS --> ENV
    
    subgraph "Data Structure"
        CONTRACTS["Contract Codes<br/>DI1F17, DI1G18, etc."]
        PRICES["Settlement Prices<br/>PU_ANTERIOR → PU_ATUAL"]
        DATES["Trading Dates<br/>DD/MM/YYYY"]
    end
    
    TSV --> CONTRACTS
    TSV --> PRICES  
    TSV --> DATES
```

Sources: [data/misc/ajustes.tsv:1-708]()

### Market Configuration

Market-specific parameters are defined in a configuration file that maps instrument types, expiration codes, and trading parameters.

**File Format: `data/misc/config.txt`**

The configuration uses a three-column format with `ITEM`, `TIPO` (type), and `VALOR` (value):

| Configuration Type | Purpose | Examples |
|-------------------|---------|----------|
| `MULT` | Price multipliers by instrument | `DI1: 1`, `WIN: 0.2`, `DOL: 50` |
| `DI_VENC` | Month letter to month number mapping | `F: 1`, `G: 2`, `H: 3` |
| `LOTE` | Lot sizes by instrument | `DI1: 1`, `IND: 5`, `DOL: 5` |
| `IND_VENC` | Index expiration mappings | `G: 2`, `J: 4`, `M: 6` |

```mermaid
graph TD
    subgraph "Configuration Structure"
        CONFIG["config.txt"]
        
        MULT["Multipliers<br/>MULT type"]
        VENC["Expiration Mapping<br/>DI_VENC type"]
        LOTE["Lot Sizes<br/>LOTE type"]
        IND["Index Expiration<br/>IND_VENC type"]
    end
    
    CONFIG --> MULT
    CONFIG --> VENC
    CONFIG --> LOTE
    CONFIG --> IND
    
    subgraph "Usage in Code"
        DI_CALC["di_utilities.py<br/>Contract Calculations"]
        MATCHING["BvmfFileMatching<br/>Order Processing"]
        PARSER["LineParser<br/>Data Parsing"]
    end
    
    MULT --> DI_CALC
    VENC --> DI_CALC
    LOTE --> MATCHING
    MULT --> PARSER
```

Sources: [data/misc/config.txt:1-30]()

## Data Processing Pipeline

The system transforms raw BVMF exchange files into processed data suitable for simulation through a multi-stage pipeline:

```mermaid
flowchart TD
    subgraph "Raw Data Input"
        BVMF_ZIP["OFER_CPA_BMF_*.zip<br/>OFER_VDA_BMF_*.zip<br/>Raw BVMF Files"]
        SETTLEMENT["ajustes.tsv<br/>Settlement Prices"]
        CONFIG_FILE["config.txt<br/>Market Configuration"]
    end
    
    subgraph "Preprocessing Stage"
        EXTRACT["extract_data()<br/>Decompress & Filter"]
        CLEAN["LimitOrderBook<br/>Data Cleaning"]
        PARSER_STAGE["LineParser<br/>Row Processing"]
    end
    
    subgraph "Processed Output"
        TEMP_DATA["data/temp/<br/>Temporary Files"]
        PROCESSED["data/preprocessed/<br/>Clean Order Books"]
        INSTRUMENT_FILES["Instrument-specific<br/>ZIP Files"]
    end
    
    subgraph "Simulation Runtime"
        FILE_MATCHING["BvmfFileMatching<br/>Order Matching Engine"]
        ENV_STATE["Environment State<br/>Order Books & Prices"]
    end
    
    BVMF_ZIP --> EXTRACT
    SETTLEMENT --> CLEAN
    CONFIG_FILE --> PARSER_STAGE
    
    EXTRACT --> PARSER_STAGE
    PARSER_STAGE --> CLEAN
    CLEAN --> TEMP_DATA
    TEMP_DATA --> PROCESSED
    PROCESSED --> INSTRUMENT_FILES
    
    INSTRUMENT_FILES --> FILE_MATCHING
    SETTLEMENT --> FILE_MATCHING
    CONFIG_FILE --> FILE_MATCHING
    FILE_MATCHING --> ENV_STATE
```

Sources: [market_gym/lob/matching.py](), [market_gym/lob/parser.py](), [market_gym/utils/di_utilities.py]()

## File Organization Structure

The data directory is organized to support the preprocessing pipeline and simulation runtime:

```mermaid
graph TD
    subgraph "Data Directory Structure"
        DATA_ROOT["data/"]
        
        MISC["misc/<br/>Configuration Files"]
        TEMP["temp/<br/>Temporary Processing"]
        PREPROCESSED["preprocessed/<br/>Ready for Simulation"]
        RAW["(raw BVMF files)"]
    end
    
    DATA_ROOT --> MISC
    DATA_ROOT --> TEMP  
    DATA_ROOT --> PREPROCESSED
    DATA_ROOT --> RAW
    
    subgraph "File Types"
        TSV_FILES["*.tsv<br/>Settlement Data"]
        CONFIG_FILES["config.txt<br/>Market Parameters"]
        ZIP_PROCESSED["*.zip<br/>Processed Order Books"]
        TEMP_FILES["Intermediate<br/>Processing Files"]
    end
    
    MISC --> TSV_FILES
    MISC --> CONFIG_FILES
    PREPROCESSED --> ZIP_PROCESSED
    TEMP --> TEMP_FILES
    
    subgraph "Code Access Patterns"
        DI_UTILS_ACCESS["di_utilities.py<br/>Reads config.txt & ajustes.tsv"]
        MATCHING_ACCESS["BvmfFileMatching<br/>Reads preprocessed ZIPs"]
        PREPROCESSING["Preprocessing Scripts<br/>Write to temp/ & preprocessed/"]
    end
    
    TSV_FILES --> DI_UTILS_ACCESS
    CONFIG_FILES --> DI_UTILS_ACCESS
    ZIP_PROCESSED --> MATCHING_ACCESS
    TEMP_FILES --> PREPROCESSING
```

Sources: [market_gym/utils/di_utilities.py](), [market_gym/lob/matching.py]()

## Configuration Parameters Reference

### Contract Code Mapping

The system uses letter codes to represent expiration months for futures contracts:

| Letter Code | Month Number | Month Name |
|-------------|--------------|------------|
| `F` | 1 | January |
| `G` | 2 | February |
| `H` | 3 | March |
| `J` | 4 | April |
| `K` | 5 | May |
| `M` | 6 | June |
| `N` | 7 | July |
| `Q` | 8 | August |
| `U` | 9 | September |
| `V` | 10 | October |
| `X` | 11 | November |
| `Z` | 12 | December |

### Instrument Multipliers

Price multipliers are applied to normalize different instrument types:

| Instrument | Multiplier | Purpose |
|------------|------------|---------|
| `DI1` | 1 | Interest rate futures (base unit) |
| `WIN` | 0.2 | Mini Ibovespa futures |
| `IND` | 1 | Full Ibovespa futures |
| `DOL` | 50 | USD futures |
| `WDO` | 10 | Mini USD futures |

### Lot Size Configuration

Trading lot sizes vary by instrument type:

| Instrument | Lot Size | Description |
|------------|----------|-------------|
| `DI1` | 1 | Single contract trading |
| `IND` | 5 | Index futures lot |
| `DOL` | 5 | USD futures lot |
| `WIN` | 1 | Mini contracts |
| `WDO` | 1 | Mini USD contracts |

Sources: [data/misc/config.txt:1-30]()

---

