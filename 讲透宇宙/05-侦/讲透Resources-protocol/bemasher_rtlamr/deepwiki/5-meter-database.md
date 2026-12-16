<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 5 Meter Database · fetched 2026-11-16 -->

# Meter Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meters.csv](meters.csv)
- [meters.md](meters.md)

</details>



The meter database serves as rtlamr's compatibility reference for smart utility meters that transmit via Encoder Receiver Transmitter (ERT) protocols. This database contains detailed specifications for hundreds of meter models from various manufacturers, including their ERT types, operating frequencies, and utility classifications. The database enables users to verify meter compatibility before attempting to receive transmissions and helps configure rtlamr for optimal signal reception.

For detailed information about specific supported meters, see [Supported Meters](#5.1). For technical details about ERT type classifications, see [ERT Type Reference](#5.2).

## Database Structure

The meter database is implemented as a CSV file located at [meters.csv:1-68]() with the following schema:

| Column | Purpose | Example |
|--------|---------|---------|
| URL | FCC filing reference | `https://fcc.io/EO945ES-1` |
| Manufacturer | Meter manufacturer | `Itron`, `Landis+Gyr` |
| Model Name | Specific meter model | `45ES-1`, `AirPoint Focus` |
| Commodity | Utility type | `Electric`, `Gas`, `Water` |
| ERT Type | Protocol classification | `4`, `5`, `7`, `8`, `12` |
| Lower (MHz) | Minimum frequency | `910` |
| Upper (MHz) | Maximum frequency | `920` |

## Meter Database Integration Architecture

This diagram illustrates how data defined in `meters.csv` and `meters.md` maps to rtlamr's internal configuration and protocol selection logic.

```mermaid
graph TB
    subgraph "Database Files"
        CSV["meters.csv"]
        MD["meters.md"]
    end
    
    subgraph "ERT Type Classifications"
        E_TYPES["Electric: 04, 05, 07, 08, 12<br/>Gas: 00, 01, 02, 09, 12<br/>Water: 03, 11, 13"]
    end
    
    subgraph "Frequency Bands"
        ISM["900MHz ISM Band<br/>902-928 MHz"]
        RANGES["Meter-Specific Ranges<br/>910-920 MHz typical"]
    end
    
    subgraph "rtlamr Configuration Space"
        CONFIG["Receiver Configuration<br/>-msgtype flag validation"]
        PARSER_SEL["Protocol Decoder Selection<br/>SCM, SCM+, IDM, R900"]
        FREQ_CONFIG["RTL-SDR Tuning<br/>-centerfreq flag"]
    end
    
    CSV --> E_TYPES
    CSV --> RANGES
    MD --> E_TYPES
    
    E_TYPES --> PARSER_SEL
    RANGES --> FREQ_CONFIG
    
    CONFIG -.-> PARSER_SEL
    CONFIG -.-> FREQ_CONFIG
    
    PARSER_SEL --> CONFIG
    FREQ_CONFIG --> CONFIG
```

**Sources:** [meters.csv:1-68](), [meters.md:5-7]()

## ERT Type Distribution

The database categorizes meters by their ERT (Encoder Receiver Transmitter) type, which determines the protocol and message format used for transmission. The mapping of commodities to ERT types is documented in [meters.md:5-7]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        ELEC["Electric Meters"]
        GAS["Gas Meters"] 
        WATER["Water Meters"]
    end
    
    subgraph "Code Entity Space (ERT Types)"
        E_ERT["Types: 04, 05, 07, 08, 12"]
        G_ERT["Types: 00, 01, 02, 09, 12"]
        W_ERT["Types: 03, 11, 13"]
    end
    
    subgraph "rtlamr Protocol Decoders"
        SCM["SCM Parser<br/>(Standard Consumption)"]
        SCMP["SCM+ Parser<br/>(Enhanced)"]
        IDM["IDM Parser<br/>(Interval Data)"]
        R900["R900 Parser<br/>(Neptune)"]
    end
    
    ELEC --> E_ERT
    GAS --> G_ERT
    WATER --> W_ERT
    
    E_ERT --> SCM
    G_ERT --> SCM
    W_ERT --> SCM
    
    E_ERT --> SCMP
    G_ERT --> IDM
    W_ERT --> R900
```

**Sources:** [meters.md:5-7](), [meters.csv:1-68]()

## Manufacturer Distribution

The database includes comprehensive coverage of major smart meter manufacturers, with Itron representing the largest portion of the catalog [meters.csv:2-58]().

| Manufacturer | Electric Models | Gas Models | Water Models | Total Models |
|--------------|----------------|------------|--------------|--------------|
| Itron | 37 | 9 | 8 | 54 |
| Landis+Gyr | 7 | 0 | 0 | 7 |
| Schlumberger | 2 | 0 | 0 | 2 |
| Sensus | 0 | 1 | 0 | 1 |

**Key Manufacturers:**
- **Itron**: Dominant manufacturer with models across all utility types [meters.csv:2-58]().
- **Landis+Gyr**: Specialized in electric meters with AirPoint series [meters.csv:59-65]().
- **Schlumberger**: Includes CENTRON OOK RF and AMR R300 models [meters.csv:66-68]().
- **Sensus**: Represented by the R-275 gas meter [meters.csv:67]().

## Frequency Band Analysis

Most meters operate within the 900 MHz ISM band, with specific frequency ranges varying by model. Frequency data is captured in the `Lower (MHz)` and `Upper (MHz)` columns of [meters.csv:1]().

```mermaid
graph TD
    subgraph "ISM Band Coverage"
        BAND["902-928 MHz<br/>ISM Band"]
    end
    
    subgraph "Common Frequency Ranges"
        R1["910-920 MHz<br/>Most common range"]
        R2["902.2-927.8 MHz<br/>Wide band models"]
        R3["913.672-916.138 MHz<br/>Narrow band models"]
        R4["Single frequency<br/>917.58 MHz"]
    end
    
    subgraph "Example Models in meters.csv"
        M1["Itron 45ES-1<br/>(Line 9)"]
        M2["Itron AMI4<br/>(Line 21)"]
        M3["Landis+Gyr AirPoint Focus<br/>(Line 60)"]
        M4["Schlumberger CENTRON<br/>(Line 66)"]
    end
    
    BAND --> R1
    BAND --> R2
    BAND --> R3
    BAND --> R4
    
    R1 --> M1
    R2 --> M2
    R3 --> M3
    R4 --> M4
```

**Sources:** [meters.csv:9-68]()

## Database Usage Patterns

The meter database serves multiple purposes within the rtlamr ecosystem:

### Compatibility Verification
Users can verify their meter model compatibility before configuring rtlamr by searching [meters.csv]() for their specific manufacturer and model combination.

### Protocol Selection
The ERT type field guides users in selecting appropriate message type filters (`-msgtype` flag) when running rtlamr. For details on how these types map to protocols, see [ERT Type Reference](#5.2).

### Frequency Configuration  
The frequency range data helps optimize RTL-SDR tuning parameters for specific meter models, though most users can rely on the default 900 MHz ISM band settings.

### Regulatory Compliance
FCC ID links in the `URL` column provide access to official regulatory filings and technical specifications for each meter model [meters.csv:9-13]().

## Database Maintenance

The database is community-maintained with contributions accepted through a structured submission process. Users can submit new meter information or corrections via the Google Form referenced in [meters.md:3]().

**Update Process:**
1. Users submit meter information via web form [meters.md:3]().
2. Submissions are validated against FCC databases.
3. Verified entries are added to the `meters.csv` database [meters.md:9]().
4. Updates are distributed with rtlamr releases.

**Sources:** [meters.md:1-9](), [meters.csv:1-68]()

---

