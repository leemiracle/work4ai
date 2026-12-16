<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 5 Development Tools · fetched 2026-11-12 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/README.md](tools/README.md)

</details>



The openctp repository provides a suite of development tools designed to support the entire trading application development lifecycle. These tools enable developers to interactively explore the API, diagnose system issues, monitor market data, and process trading data. All tools interface with the CTPAPI standard, allowing them to work with any supported broker through DLL/SO swapping.

This page provides an overview of the development tool ecosystem. For detailed documentation:
- Interactive CLI tools (ctpcommand, ctpoptcommand): see [Interactive CLI Tools](#5.1)
- Market data and connection tools (prices, ctpping, ctpdump): see [Market Data and Connection Tools](#5.2)
- Data processing tools (ctpsettle, settlement_parser): see [Data Processing and Analysis Tools](#5.3)

## Tool Categories

The development tools are organized into three functional categories based on their primary use cases:

| Category | Tools | Location | Primary Purpose |
|----------|-------|----------|-----------------|
| Interactive CLI Tools | `ctpcommand`, `ctpoptcommand` | `tools/` | REPL-style interface for exploring API, executing trades, and querying data |
| Market Data & Connection Tools | `prices`, `ctpping`, `ctpdump` | `tools/` | Market data display, connection testing, and packet analysis |
| Data Processing Tools | `ctpsettle`, `settlement_parser.py` | `tools/`, `demos/` | Settlement parsing and data conversion to structured formats |

**Sources:** [tools/README.md:1-20]()

## Tool Ecosystem Architecture

Development Tools Integration with CTPAPI

```mermaid
graph TB
    subgraph "Developer Workflow"
        DEV["Developer"]
        LEARN["1. Learn API"]
        TEST["2. Test Strategies"]
        DEBUG["3. Debug Issues"]
        MONITOR["4. Monitor Systems"]
        ANALYZE["5. Analyze Data"]
    end
    
    subgraph "Interactive CLI Tools - tools/"
        ctpcommand["ctpcommand<br/>CThostFtdcTraderApi<br/>CThostFtdcTraderSpi"]
        ctpoptcommand["ctpoptcommand<br/>Options Trading<br/>Bank Transfers"]
    end
    
    subgraph "Market Data & Connection Tools - tools/"
        prices["prices<br/>CThostFtdcMdApi<br/>CThostFtdcMdSpi"]
        ctpping["ctpping<br/>Connection Test"]
        ctpdump["ctpdump<br/>Packet Analyzer"]
    end
    
    subgraph "Data Processing Tools - tools/, demos/"
        ctpsettle["ctpsettle<br/>Settlement→JSON"]
        settlement_parser["settlement_parser.py<br/>Python Parser"]
    end
    
    subgraph "CTPAPI Standard Interface"
        TraderAPI["CThostFtdcTraderApi<br/>Trading Operations"]
        MdAPI["CThostFtdcMdApi<br/>Market Data"]
        TraderSPI["CThostFtdcTraderSpi<br/>Callbacks"]
        MdSPI["CThostFtdcMdSpi<br/>Callbacks"]
    end
    
    subgraph "Backend Systems (via DLL Swap)"
        CTP["CTP Production<br/>thosttraderapi.dll"]
        TTS["TTS 7x24<br/>thosttraderapi_se.dll"]
        XTP["XTP<br/>thosttraderapi_xtp.dll"]
        TORA["TORA<br/>thosttraderapi_tora.dll"]
    end
    
    DEV --> LEARN
    DEV --> TEST
    DEV --> DEBUG
    DEV --> MONITOR
    DEV --> ANALYZE
    
    LEARN --> ctpcommand
    LEARN --> ctpoptcommand
    TEST --> ctpcommand
    DEBUG --> ctpdump
    DEBUG --> ctpping
    MONITOR --> prices
    ANALYZE --> ctpsettle
    ANALYZE --> settlement_parser
    
    ctpcommand --> TraderAPI
    ctpcommand --> TraderSPI
    ctpoptcommand --> TraderAPI
    prices --> MdAPI
    prices --> MdSPI
    ctpping --> TraderAPI
    ctpping --> MdAPI
    ctpdump --> TraderAPI
    ctpdump --> MdAPI
    ctpsettle --> TraderAPI
    settlement_parser --> TraderAPI
    
    TraderAPI --> CTP
    TraderAPI --> TTS
    TraderAPI --> XTP
    TraderAPI --> TORA
    MdAPI --> CTP
    MdAPI --> TTS
    MdAPI --> XTP
    MdAPI --> TORA
```

**Key Characteristics:**
- All tools use the standard `CThostFtdcTraderApi` and `CThostFtdcMdApi` interfaces
- Tools work with any broker through DLL/SO replacement (e.g., `thosttraderapi.dll` vs `thosttraderapi_se.dll`)
- Consistent interface across all environments (production CTP, TTS 7x24, XTP, TORA, etc.)
- Zero code changes required when switching between trading systems

**Sources:** [tools/README.md:1-20]()

## Interactive CLI Tools (REPL-Style)

The interactive command-line tools provide a REPL (Read-Eval-Print Loop) interface for real-time interaction with trading systems. These tools are essential for learning the API, testing strategies, and performing manual trading operations.

### ctpcommand

Tool Location and Interface Mapping
```mermaid
graph LR
    ctpcommand_exec["ctpcommand executable<br/>tools/ctpcommand/"]
    
    TraderAPI["CThostFtdcTraderApi<br/>Login, Query, Order"]
    TraderSPI["CThostFtdcTraderSpi<br/>OnRspQryInstrument<br/>OnRspQryOrder<br/>OnRspQryPosition"]
    
    Commands["Interactive Commands:<br/>qryinstrument<br/>qryorder<br/>qryposition<br/>qryaccount<br/>orderinsert"]
    
    ctpcommand_exec --> TraderAPI
    ctpcommand_exec --> TraderSPI
    ctpcommand_exec --> Commands
```

**Key Features:**
- Interactive REPL for futures trading
- Query contracts, positions, orders, account balances
- Execute trading commands
- Works with CTP and all compatible systems

**Common Use Cases:**
- Exploring contract specifications (`qryinstrument`)
- Checking account balance and margin (`qryaccount`)
- Monitoring positions (`qryposition`)
- Testing order entry logic (`orderinsert`)

**Sources:** [tools/README.md:9-11]()

### ctpoptcommand

**Key Features:**
- Interactive REPL for stock options trading
- Supports options-specific operations
- Bank-futures transfer operations
- Settlement information queries

**Differences from ctpcommand:**
- Uses stock options API interfaces
- Includes bank transfer commands
- Additional options-specific queries

For detailed command reference and usage examples, see [Interactive CLI Tools](#5.1).

**Sources:** [tools/README.md:9-11]()

## Market Data and Connection Tools

These tools provide capabilities for monitoring market data, testing system connectivity, and analyzing network traffic. They are essential for system diagnostics and operational monitoring.

### prices

Market Data Display Tool Architecture
```mermaid
graph LR
    prices_exec["prices executable<br/>tools/prices/"]
    
    MdAPI["CThostFtdcMdApi<br/>SubscribeMarketData"]
    MdSPI["CThostFtdcMdSpi<br/>OnRtnDepthMarketData"]
    
    DLL["Swappable DLL:<br/>thostmduserapi.dll<br/>thostmduserapi_se.dll<br/>thostmduserapi_xtp.dll"]
    
    Display["Console Display:<br/>Real-time quotes<br/>Bid/Ask prices<br/>Last price/volume"]
    
    prices_exec --> MdAPI
    prices_exec --> MdSPI
    MdAPI --> DLL
    MdSPI --> Display
```

**Key Features:**
- Real-time market data display using `CThostFtdcMdApi`
- Subscribes to market data via `SubscribeMarketData()`
- Receives updates through `OnRtnDepthMarketData()` callback
- Console-based visualization of price updates
- DLL swapping for different market data sources

**Use Cases:**
- Monitoring real-time market conditions
- Testing market data connectivity
- Validating DLL implementations

**Sources:** [tools/README.md:5-7]()

### ctpping

**Key Features:**
- Connection testing for `CThostFtdcTraderApi` and `CThostFtdcMdApi`
- Measures network latency and response times
- Validates server availability
- Diagnostics for connection issues

**Use Cases:**
- Pre-production connectivity verification
- Troubleshooting connection failures
- Performance benchmarking

### ctpdump

**Key Features:**
- Packet-level analysis of CTP protocol traffic
- Captures trading and market data messages
- Network debugging and protocol inspection
- Traffic analysis for optimization

**Use Cases:**
- Debugging communication issues
- Understanding protocol behavior
- Performance optimization
- Security auditing

For detailed usage and command reference, see [Market Data and Connection Tools](#5.2).

**Sources:** [tools/README.md:5-7]()

## Data Export and Analysis Tools

### ctpdump

The `ctpdump` tool extracts comprehensive data from CTP systems and exports it in JSON format for analysis and processing.

**Exported Data Types:**
- Contract information (`CThostFtdcInstrumentField`)
- Commission rates (`CThostFtdcInstrumentCommissionRateField`)
- Margin rates (`CThostFtdcInstrumentMarginRateField`)
- Market data (`CThostFtdcDepthMarketDataField`)
- Account funds (`CThostFtdcTradingAccountField`)
- Positions (`CThostFtdcInvestorPositionField`)
- Orders (`CThostFtdcOrderField`)

**Output Format:**
All data is exported as structured JSON files, making it easy to integrate with data analysis tools and custom applications.

**Sources:** [tools/README.md:15-17]()

### ctpsettle

The `ctpsettle` tool parses CTP settlement statements and converts them to structured JSON format for further processing and analysis.

**Key Features:**
- Parses settlement statements from `CThostFtdcSettlementInfoField`
- Converts settlement data to JSON format
- Enables programmatic access to settlement information
- Facilitates integration with accounting and risk management systems

**Sources:** [tools/README.md:23-25]()

### ctpschema

The `ctpschema` tool generates code templates and schema definitions based on CTP header files and interface definitions.

**Key Features:**
- Reverse-engineers CTP header files to generate templates
- Creates schema definitions for `CThostFtdcTraderApi` and `CThostFtdcMdApi` interfaces
- Generates code templates for automated code generation
- Supports multiple programming languages through template system

**Code Generation Process:**
1. Analyzes CTP header files and interface definitions
2. Extracts structure definitions and function signatures
3. Generates template files based on code patterns
4. Outputs templates for automated code generation

**Sources:** [tools/README.md:27-29]()

### prices

The `prices` tool provides real-time market data display capabilities for CTP systems.

**Key Features:**
- Real-time market data display using `CThostFtdcMdApi` and `CThostFtdcMdSpi`
- Support for multiple CTP-compatible systems through DLL replacement
- Console-based market data visualization
- Compatible with CTP stock options and other trading channels

**Data Display:**
- Real-time price updates (`CThostFtdcDepthMarketDataField`)
- Bid/ask prices and volumes
- Last traded price and volume
- Market depth information

```mermaid
graph LR
    prices["prices Tool"]
    MdAPI["CThostFtdcMdApi"]
    MdSPI["CThostFtdcMdSpi"]
    MarketData["Market Data<br/>CThostFtdcDepthMarketDataField"]
    
    prices --> MdAPI
    prices --> MdSPI
    MdAPI --> MarketData
    MdSPI --> MarketData
    
    prices --> Display["Console Display<br/>Real-time Quotes<br/>Price Updates"]
```

**Sources:** [tools/README.md:9-11]()

## Integration with CTP API Infrastructure

All development tools integrate with the core CTP API infrastructure through standardized interfaces:

| Tool | Primary API | Secondary API | Key Interfaces |
|------|-------------|---------------|----------------|
| `ctpping` | `CThostFtdcTraderApi` | `CThostFtdcMdApi` | Connection testing |
| `ctpcommand` | `CThostFtdcTraderApi` | `CThostFtdcTraderSpi` | Interactive queries |
| `ctpdump` | `CThostFtdcTraderApi` | `CThostFtdcMdApi` | Data export |
| `ctpsettle` | `CThostFtdcTraderApi` | - | Settlement parsing |
| `ctpschema` | `CThostFtdcTraderApi` | - | Schema generation |
| `prices` | `CThostFtdcMdApi` | `CThostFtdcMdSpi` | Market data display |

**Sources:** [tools/README.md:1-30](), [readme.md:23-24]()

---

