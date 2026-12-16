# Page: OpenCTP Overview

# OpenCTP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



**Purpose**: This document introduces the OpenCTP platform at a high level, explaining its purpose as a unified trading API compatibility layer that connects applications to 13+ different trading platforms through a single standard interface. It provides an overview of the complete ecosystem including broker adapters, simulation environments, language bindings, client applications, and development tools.

For detailed information about specific subsystems:
- For architecture details, see [Core Architecture](#2)
- For language-specific implementations, see [Language Bindings](#3)
- For client applications, see [Client Applications](#4)
- For development tools, see [Development Tools](#5)

---

## What is OpenCTP?

OpenCTP is a comprehensive technology service platform built around the CTP (Comprehensive Transaction Platform) ecosystem. It serves three primary functions:

1. **API Compatibility Layer**: Provides CTPAPI-compatible interfaces for 13+ different broker systems, enabling applications to connect to multiple trading platforms by simply swapping DLL/SO files
2. **Simulation Environment**: Offers a SimNow-like simulation system (TTS) supporting futures, options, stocks, funds, bonds, stock options, and international markets (Hong Kong, US)
3. **Developer Ecosystem**: Includes language bindings for 6 programming languages, GUI and CLI trading clients, and a comprehensive suite of development tools

The core innovation is the **adapter pattern**: applications are written once against the CTPAPI standard interface, then can connect to any supported broker by replacing the underlying library file at runtime.

**Sources**: [readme.md:1-10]()

---

## Ecosystem Architecture

The following diagram shows the complete OpenCTP ecosystem and how its components relate:

### OpenCTP Ecosystem Components

```mermaid
graph TB
    subgraph "External_Systems"["External Trading Systems"]
        CTP["CTP<br/>Futures Exchange"]
        TTS["TTS Simulation<br/>7x24/Sim/VIP"]
        XTP["Zhongtai XTP<br/>Stocks/Funds"]
        TORA["Huaxin TORA<br/>Stocks"]
        TORA_OPT["Huaxin TORA_OPT<br/>Stock Options"]
        EMT["Dongfang EMT"]
        OST["Dongfang OST"]
        YD["Yida YD"]
        IB["Interactive Brokers"]
        QDP["QuantDo QDP"]
        TAP["Esunny TAP"]
        CTPOPT_EXT["CTP CTPOPT<br/>Stock Options"]
        QQ["QQ Market Data"]
        SINA["Sina Market Data"]
    end
    
    subgraph "Core_Interface"["CTPAPI Standard Interface"]
        TRADER_API["CThostFtdcTraderApi<br/>Trading Operations"]
        MD_API["CThostFtdcMdApi<br/>Market Data"]
        TRADER_SPI["CThostFtdcTraderSpi<br/>Trading Callbacks"]
        MD_SPI["CThostFtdcMdSpi<br/>Market Data Callbacks"]
    end
    
    subgraph "Adapters"["Broker Adapters<br/>thosttraderapi_*.dll/so"]
        TTS_ADAPTER["TTS-CTPAPI"]
        XTP_ADAPTER["XTP-CTPAPI"]
        TORA_ADAPTER["TORA-CTPAPI"]
        TORA_OPT_ADAPTER["TORA_OPT-CTPAPI"]
        EMT_ADAPTER["EMT-CTPAPI"]
        OST_ADAPTER["OST-CTPAPI"]
        YD_ADAPTER["YD-CTPAPI"]
        IB_ADAPTER["IB-CTPAPI"]
        QDP_ADAPTER["QDP-CTPAPI"]
        TAP_ADAPTER["TAP-CTPAPI"]
        CTPOPT_ADAPTER["CTPOPT-CTPAPI"]
        QQ_ADAPTER["QQ-CTPAPI"]
        SINA_ADAPTER["SINA-CTPAPI"]
    end
    
    subgraph "Bindings"["Language Bindings"]
        PYTHON["ctpapi-python<br/>ctpopt-python"]
        JAVA["ctpapi-java"]
        GO["ctpapi-go"]
        C["ctpapi-c"]
        RUST["ctpapi-rust"]
        CSHARP["ctpapi-csharp"]
    end
    
    subgraph "Clients"["Client Applications"]
        TICKTRADER["TickTrader<br/>GUI Client"]
        TICKTRADER_MINI["TickTraderMini<br/>Lightweight GUI"]
        VITRADER["ViTrader<br/>CLI Client"]
        CTPCOMMAND["ctpcommand<br/>Interactive REPL"]
        CTPOPTCMD["ctpoptcommand<br/>Options REPL"]
    end
    
    subgraph "Tools"["Development Tools"]
        PRICES["prices<br/>Market Display"]
        CTPDUMP["ctpdump<br/>Packet Analyzer"]
        CTPPING["ctpping<br/>Connection Test"]
        PARSER["settlement_parser<br/>Data Parser"]
        FTDXML["FTD-XML<br/>Code Generator"]
    end
    
    CTP --> TRADER_API
    TTS --> TTS_ADAPTER
    XTP --> XTP_ADAPTER
    TORA --> TORA_ADAPTER
    TORA_OPT --> TORA_OPT_ADAPTER
    EMT --> EMT_ADAPTER
    OST --> OST_ADAPTER
    YD --> YD_ADAPTER
    IB --> IB_ADAPTER
    QDP --> QDP_ADAPTER
    TAP --> TAP_ADAPTER
    CTPOPT_EXT --> CTPOPT_ADAPTER
    QQ --> QQ_ADAPTER
    SINA --> SINA_ADAPTER
    
    TTS_ADAPTER --> TRADER_API
    XTP_ADAPTER --> TRADER_API
    TORA_ADAPTER --> TRADER_API
    TORA_OPT_ADAPTER --> TRADER_API
    EMT_ADAPTER --> TRADER_API
    OST_ADAPTER --> TRADER_API
    YD_ADAPTER --> TRADER_API
    IB_ADAPTER --> TRADER_API
    QDP_ADAPTER --> TRADER_API
    TAP_ADAPTER --> TRADER_API
    CTPOPT_ADAPTER --> TRADER_API
    QQ_ADAPTER --> TRADER_API
    SINA_ADAPTER --> TRADER_API
    
    TRADER_API --> PYTHON
    TRADER_API --> JAVA
    TRADER_API --> GO
    TRADER_API --> C
    TRADER_API --> RUST
    TRADER_API --> CSHARP
    
    PYTHON --> TICKTRADER
    PYTHON --> TICKTRADER_MINI
    PYTHON --> VITRADER
    PYTHON --> CTPCOMMAND
    PYTHON --> CTPOPTCMD
    
    TRADER_API --> PRICES
    TRADER_API --> CTPDUMP
    TRADER_API --> CTPPING
    TRADER_API --> PARSER
    
    FTDXML -.->|"Generates"| TRADER_API
```

The diagram shows four key layers:
1. **External Systems**: Broker APIs and data feeds from 13+ different trading platforms
2. **Adapters**: Translation layer that converts proprietary APIs into CTPAPI-compatible interfaces
3. **Bindings & Clients**: Language bindings and applications that consume the standard interface
4. **Tools**: Development utilities for testing, debugging, and code generation

**Sources**: [readme.md:10-60]()

---

## Core Components

### CTPAPI Standard Interface

The CTPAPI standard interface consists of four primary classes that define the contract between applications and broker adapters:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `CThostFtdcTraderApi` | Trading operations API | `ReqUserLogin`, `ReqOrderInsert`, `ReqOrderAction`, `ReqQryInvestorPosition` |
| `CThostFtdcMdApi` | Market data API | `ReqUserLogin`, `SubscribeMarketData`, `UnSubscribeMarketData` |
| `CThostFtdcTraderSpi` | Trading event callbacks | `OnRspUserLogin`, `OnRtnOrder`, `OnRtnTrade`, `OnRspOrderInsert` |
| `CThostFtdcMdSpi` | Market data callbacks | `OnRspUserLogin`, `OnRtnDepthMarketData` |

Applications implement the SPI (Service Provider Interface) callback classes and call methods on the API classes. The actual implementation is provided by swappable broker adapter libraries.

For detailed interface documentation, see [CTPAPI Standard Interface](#2.1).

**Sources**: [readme.md:62-64]()

---

### Broker Adapters

OpenCTP provides CTPAPI-compatible adapters for the following broker systems:

| Adapter Directory | Broker/Platform | Asset Classes | Library Naming |
|-------------------|-----------------|---------------|----------------|
| `TTS-CTPAPI` | OpenCTP TTS Simulation | Futures, Stocks, Options, Bonds, HK/US | `thosttraderapi_se.dll/so` |
| `TTS-CTPOPT` | OpenCTP TTS (Options API) | Stock Options | `soptthosttraderapi_se.dll/so` |
| `XTP-CTPAPI` | Zhongtai Securities XTP | Stocks, Funds | `thosttraderapi_xtp.dll/so` |
| `TORA-CTPAPI` | Huaxin Securities TORA | Stocks | `thosttraderapi_tora.dll/so` |
| `TORA_OPT-CTPAPI` | Huaxin Securities TORA | Stock Options | `thosttraderapi_tora_opt.dll/so` |
| `EMT-CTPAPI` | Dongfang Wealth EMT | Stocks, Funds | `thosttraderapi_emt.dll/so` |
| `OST-CTPAPI` | Dongfang Securities OST | Stocks | `thosttraderapi_ost.dll/so` |
| `YD-CTPAPI` | Yida | Futures | `thosttraderapi_yd.dll/so` |
| `IB-CTPAPI` | Interactive Brokers TWS | International Markets | `thosttraderapi_ib.dll/so` |
| `QDP-CTPAPI` | QuantDo QDP | Futures (High Performance) | `thosttraderapi_qdp.dll/so` |
| `TAP-CTPAPI` | Esunny TAP | Futures | `thosttraderapi_tap.dll/so` |
| `CTPOPT-CTPAPI` | CTP Stock Options | Stock Options | `thosttraderapi_ctpopt.dll/so` |
| `QQ-CTPAPI` | Tencent Market Data | Market Data Only | `thostmduserapi_qq.dll/so` |
| `SINA-CTPAPI` | Sina Market Data | Market Data Only | `thostmduserapi_sina.dll/so` |

The adapter pattern allows applications to switch between brokers by replacing the library file without code changes. For example, testing with TTS simulation (`thosttraderapi_se.dll`) and deploying to production CTP (`thosttraderapi.dll`) requires no application modification.

For adapter implementation details, see [Broker Adapters and Compatibility Layer](#2.2).

**Sources**: [readme.md:12-38]()

---

### Simulation Environments (TTS)

OpenCTP provides three TTS (Test Trading System) simulation environments accessible via the TTS-CTPAPI adapter:

| Environment | Access Hours | Use Case | Supported Assets |
|-------------|--------------|----------|------------------|
| **7x24** | 24/7 | Multi-asset testing, international markets | Futures, Options, Stocks, Funds, Bonds, Stock Options, HK Stocks, US Stocks |
| **Standard Sim** | Market hours | Futures strategy testing | Futures, Options |
| **VIP Sim** | Market hours | Advanced testing | Futures, Options |

The 7x24 environment is particularly notable for supporting **8 asset classes** including international markets, making it suitable for comprehensive multi-asset strategy development and testing.

All simulation environments use the same CTPAPI interface, allowing seamless progression from development to testing to production deployment.

For detailed simulation environment information, see [Simulation Environments](#2.3).

**Sources**: [readme.md:73-75]()

---

## Language Bindings

OpenCTP extends beyond C++ to support six programming languages through native bindings:

### Supported Languages

```mermaid
graph LR
    CTPAPI["CTPAPI<br/>C++ Headers<br/>ThostFtdcTraderApi.h<br/>ThostFtdcMdApi.h"]
    
    PYTHON["Python<br/>openctp-ctp<br/>openctp-ctpopt"]
    JAVA["Java<br/>ctpapi-java"]
    GO["Go<br/>ctpapi-go"]
    C_LANG["C<br/>ctpapi-c"]
    RUST["Rust<br/>ctpapi-rust"]
    CSHARP["C#<br/>ctpapi-csharp"]
    
    SWIG["SWIG<br/>Interface Generator"]
    BOOST["Boost::locale<br/>Character Encoding"]
    CMAKE["CMake<br/>Build System"]
    
    CTPAPI --> SWIG
    SWIG --> PYTHON
    BOOST --> PYTHON
    CMAKE --> PYTHON
    
    CTPAPI -.-> JAVA
    CTPAPI -.-> GO
    CTPAPI -.-> C_LANG
    CTPAPI -.-> RUST
    CTPAPI -.-> CSHARP
```

**Sources**: [readme.md:46-59]()

---

### Python Bindings

The most mature bindings are for Python, available via PyPI:

**CTPAPI (Futures/Commodities)**:
```bash
pip install openctp-ctp==6.3.15.* -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**CTPOPT (Stock Options)**:
```bash
pip install openctp-ctpopt==3.7.0.* -i https://pypi.tuna.tsinghua.edu.cn/simple
```

The Python bindings support versions 6.3.15 through 6.7.2 for CTPAPI and 3.5.8 through 3.7.0 for CTPOPT.

#### Build Components

The Python bindings are built using:

| Component | Purpose | Files |
|-----------|---------|-------|
| **SWIG** | Generates C++/Python bridge code | `*_wrap.cxx` |
| **Boost::locale** | Character encoding conversion (GBK ↔ UTF-8) | Required for Chinese text |
| **CMake** | Build configuration and compilation | `CMakeLists.txt` |

#### Generated Artifacts

After compilation, the following files are produced:

**Windows**:
- `thosttraderapi.py` - Python interface module
- `thostmduserapi.py` - Market data interface module
- `_thosttraderapi.pyd` - Native extension (trading)
- `_thostmduserapi.pyd` - Native extension (market data)

**Linux**:
- `thosttraderapi.py` - Python interface module
- `thostmduserapi.py` - Market data interface module
- `_thosttraderapi.so` - Shared object (trading)
- `_thostmduserapi.so` - Shared object (market data)

For detailed Python binding documentation, see [Python Bindings](#3.1). For build instructions, see [Build System and Compilation](#3.2).

**Sources**: [ctpapi-python/readme.md:1-28](), [ctpopt-python/readme.md:1-28]()

---

## Client Applications

OpenCTP includes three main client applications catering to different user preferences:

### Application Comparison

| Application | Interface | Features | Supported Brokers |
|-------------|-----------|----------|-------------------|
| **TickTrader** | GUI (Graphical) | Point pricing, auto open/close, charts, multi-broker support | CTP, TTS, CTPOPT, XTP, TORA, QDP, TAP |
| **TickTraderMini** | GUI (Lightweight) | Fast launch, basic trading, automatic DLL management | CTP, TTS, TORA, TORA_OPT |
| **ViTrader** | CLI (Terminal) | Vi-style keyboard commands, cross-platform, no mouse required | CTP, TTS (all CTPAPI-compatible brokers) |

### Application Architecture

```mermaid
graph TB
    subgraph "User_Layer"["User Applications"]
        TT["TickTrader<br/>Full-Featured GUI<br/>Python-based"]
        TTM["TickTraderMini<br/>Lightweight GUI<br/>Automatic DLL Swap"]
        VT["ViTrader<br/>Vi-Style CLI<br/>Keyboard-Driven"]
    end
    
    subgraph "API_Layer"["Python Bindings"]
        CTPAPI_PY["openctp-ctp<br/>thosttraderapi.py<br/>thostmduserapi.py"]
        CTPOPT_PY["openctp-ctpopt<br/>soptthosttraderapi.py<br/>soptthostmduserapi.py"]
    end
    
    subgraph "Native_Layer"["Native Libraries<br/>Swappable"]
        CTP_DLL["thosttraderapi.dll/so<br/>CTP Production"]
        TTS_DLL["thosttraderapi_se.dll/so<br/>TTS Simulation"]
        XTP_DLL["thosttraderapi_xtp.dll/so<br/>XTP Stocks"]
        TORA_DLL["thosttraderapi_tora.dll/so<br/>TORA Stocks"]
    end
    
    TT --> CTPAPI_PY
    TT --> CTPOPT_PY
    TTM --> CTPAPI_PY
    VT --> CTPAPI_PY
    
    CTPAPI_PY --> CTP_DLL
    CTPAPI_PY --> TTS_DLL
    CTPAPI_PY --> XTP_DLL
    CTPAPI_PY --> TORA_DLL
    
    CTPOPT_PY --> CTP_DLL
    CTPOPT_PY --> TTS_DLL
```

All client applications use the Python bindings to access the CTPAPI interface, enabling them to work with any supported broker.

For detailed application documentation:
- [TickTrader GUI Client](#4.1)
- [ViTrader Command-Line Client](#4.2)
- [TickTraderMini](#4.3)

**Sources**: [readme.md:5-6](), [readme.md:69-71]()

---

## Development Tools

OpenCTP provides a comprehensive suite of development tools for different stages of the development lifecycle:

### Tool Categories

```mermaid
graph TB
    subgraph "Interactive_Testing"["Interactive Testing Tools"]
        CTPCOMMAND["ctpcommand<br/>Futures Trading REPL<br/>Query/Trade/Position Management"]
        CTPOPTCMD["ctpoptcommand<br/>Options Trading REPL<br/>Options/Bank Transfer/Settlement"]
    end
    
    subgraph "System_Diagnostics"["System Diagnostics"]
        PRICES["prices<br/>Market Data Display<br/>Real-time Quotes<br/>DLL Swapping Demo"]
        CTPPING["ctpping<br/>Connection Testing<br/>Server Health Check<br/>Latency Measurement"]
        CTPDUMP["ctpdump<br/>Packet Analysis<br/>Network Debug<br/>Protocol Inspection"]
    end
    
    subgraph "Data_Processing"["Data Processing"]
        SETTLE["ctpsettle<br/>Settlement Parser<br/>Settlement→JSON"]
        PARSER["settlement_parser.py<br/>Python Parser<br/>Excel Export"]
    end
    
    subgraph "Code_Generation"["Meta-Programming"]
        FTDXML["FTD-XML<br/>Protocol Definition<br/>Code Generator<br/>Jinja2 Templates"]
    end
    
    FTDXML -.->|"Generates"| CTPAPI["CTPAPI Headers<br/>ThostFtdc*.h"]
    CTPAPI --> CTPCOMMAND
    CTPAPI --> CTPOPTCMD
    CTPAPI --> PRICES
    CTPAPI --> CTPPING
    CTPAPI --> CTPDUMP
```

### Tool Reference

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `ctpcommand` | Interactive CLI for futures trading | User commands | Order execution, query results |
| `ctpoptcommand` | Interactive CLI for options trading | User commands | Options trades, bank transfers |
| `prices` | Market data display and DLL testing | Market data feed | Console display of quotes |
| `ctpping` | Connection diagnostics | Server address | Connection status, latency |
| `ctpdump` | Network packet analysis | Network traffic | Protocol inspection data |
| `ctpsettle` | Settlement document parser | Settlement files | JSON output |
| `settlement_parser.py` | Python settlement parser | Settlement files | Excel reports |
| `FTD-XML` | CTPAPI code generator | XML definitions + templates | Generated C++ headers |

For detailed tool documentation:
- [Interactive CLI Tools](#5.1)
- [Market Data and Connection Tools](#5.2)
- [Data Processing and Analysis Tools](#5.3)
- [Protocol Definition and Code Generation](#6)

**Sources**: [readme.md:40-44]()

---

## Strategy Development Framework

OpenCTP includes a lightweight strategy development framework (~5000 lines) that handles common trading operations:

### Framework Features

| Feature | Description | Benefit |
|---------|-------------|---------|
| **Position Management** | Real-time position tracking and updates | Automatic position state management |
| **Capital Calculation** | Available funds, margin, profit/loss | Real-time account state |
| **Tick-Level Trading** | Order management at tick granularity | High-frequency strategy support |

The framework maintains the native CTP data structures, making it easy to understand and extend. It provides a foundation for building custom trading strategies without handling low-level API complexities.

**Sources**: [readme.md:66-68]()

---

## Repository Structure

The OpenCTP repository is organized by functional area:

### Directory Layout

```mermaid
graph TB
    ROOT["openctp/"]
    
    ADAPTERS["Broker Adapters"]
    TTS_CTPAPI["TTS-CTPAPI/"]
    TTS_CTPOPT["TTS-CTPOPT/"]
    XTP["XTP-CTPAPI/"]
    TORA["TORA-CTPAPI/"]
    OTHER_ADAPTERS["EMT/OST/YD/IB/QDP/TAP/CTPOPT/QQ/SINA"]
    
    BINDINGS["Language Bindings"]
    PY_CTP["ctpapi-python/"]
    PY_OPT["ctpopt-python/"]
    JAVA["ctpapi-java/"]
    GO["ctpapi-go/"]
    OTHER_LANG["ctpapi-c/rust/csharp/"]
    
    APPS["Applications"]
    WIDGETS["widgets/<br/>ViTrader/TickTrader/etc"]
    
    RESOURCES["Resources"]
    DEMO["demo/<br/>Examples & Tools"]
    TOOLS["tools/<br/>Utilities"]
    DOCS["docs/<br/>Documentation"]
    
    ROOT --> ADAPTERS
    ADAPTERS --> TTS_CTPAPI
    ADAPTERS --> TTS_CTPOPT
    ADAPTERS --> XTP
    ADAPTERS --> TORA
    ADAPTERS --> OTHER_ADAPTERS
    
    ROOT --> BINDINGS
    BINDINGS --> PY_CTP
    BINDINGS --> PY_OPT
    BINDINGS --> JAVA
    BINDINGS --> GO
    BINDINGS --> OTHER_LANG
    
    ROOT --> APPS
    APPS --> WIDGETS
    
    ROOT --> RESOURCES
    RESOURCES --> DEMO
    RESOURCES --> TOOLS
    RESOURCES --> DOCS
```

**Key Directories**:

- **Broker Adapters**: Each directory contains the CTPAPI-compatible adapter for a specific broker (e.g., `TTS-CTPAPI`, `XTP-CTPAPI`)
- **Language Bindings**: SWIG-based bindings for Python, Java, Go, C, Rust, and C#
- **Widgets**: Client applications including ViTrader, TickTrader, and TickTraderMini
- **Demo**: Example code, tools source code, and learning resources
- **Tools**: Utility programs for development and testing
- **Docs**: API documentation, protocol specifications, and industry reference materials

**Sources**: [readme.md:10-60]()

---

## Getting Started

### Quick Access Methods

**Option 1: Use Pre-built Python Bindings** (Recommended for beginners)
```bash
pip install openctp-ctp==6.3.15.* -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**Option 2: Download Compiled Libraries**

Visit [OpenCTP Downloads](http://openctp.cn/CTPAPI-Python.html) for pre-compiled libraries for various platforms and versions.

**Option 3: Build from Source**

Clone the repository and follow the build instructions for your target language:
```bash
git clone https://github.com/openctp/openctp
cd openctp/ctpapi-python
# Follow build instructions in readme.md
```

### Testing Workflow

```mermaid
graph LR
    LEARN["1. Learn API<br/>ctpcommand<br/>Interactive Testing"]
    DEV["2. Develop Strategy<br/>Write Code<br/>Against CTPAPI"]
    TEST_SIM["3. Test in TTS 7x24<br/>Risk-Free<br/>Multi-Asset"]
    TEST_REAL["4. Test in Simulation<br/>Market Hours<br/>Real Conditions"]
    DEPLOY["5. Deploy to Production<br/>Replace DLL Only<br/>No Code Changes"]
    
    LEARN --> DEV
    DEV --> TEST_SIM
    TEST_SIM --> TEST_REAL
    TEST_REAL --> DEPLOY
```

The key advantage: **write once, test anywhere, deploy everywhere**. The same code runs unchanged from learning to production.

**Sources**: [ctpapi-python/readme.md:3-16](), [ctpopt-python/readme.md:3-16]()

---

## Technical Resources

### Documentation

- **API Reference**: Detailed CTPAPI interface documentation at [openctp.cn/CTPAPI.html](http://openctp.cn/CTPAPI.html)
- **Repository Wiki**: Comprehensive technical documentation (this wiki)
- **Industry Resources**: Located in `docs/` directory

### Community

- **QQ Group**: 564385877 (general support)
- **QQ Group**: 546977604 (Python-specific)
- **Public Account**: OpenCTP WeChat Official Account

### Related Articles

The OpenCTP ecosystem is documented in various technical articles covering:
- CTP interface development techniques
- Quantitative trading data interfaces
- Platform-specific integration guides
- Strategy development best practices

**Sources**: [readme.md:77-99]()

---

## Summary

OpenCTP provides a **complete trading technology stack** consisting of:

1. **Unified Interface**: CTPAPI standard that abstracts away broker differences
2. **Multi-Broker Support**: 13+ broker adapters enabling platform portability
3. **Comprehensive Testing**: 7x24 simulation environment supporting 8 asset classes
4. **Language Accessibility**: Bindings for Python, Java, Go, C, Rust, and C#
5. **Ready-to-Use Clients**: GUI and CLI applications for immediate trading
6. **Developer Tools**: Complete toolkit for testing, debugging, and analysis

The platform enables developers to write trading applications once and deploy them across multiple brokers, asset classes, and markets without code modifications—truly achieving "write once, run anywhere" for quantitative trading.

**Sources**: [readme.md:1-110]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document explains the fundamental architecture of openctp: the CTPAPI standard interface, the adapter pattern that enables multi-broker compatibility, and how the system achieves write-once-run-anywhere trading applications. For details on the CTPAPI interface itself, see [CTPAPI Standard Interface](#2.1). For information on specific broker adapters, see [Broker Adapters and Compatibility Layer](#2.2).

The core architectural innovation of openctp is its **compatibility layer** that unifies 13+ disparate trading platforms under a single standard interface, enabling applications to switch between brokers, simulation environments, and market types by simply replacing a DLL/SO file.

---

## Architectural Overview

The openctp architecture consists of three primary layers:

| Layer | Components | Purpose |
|-------|-----------|---------|
| **Application Layer** | Trading applications, strategies, client software | Consume the CTPAPI interface without knowledge of underlying broker |
| **Interface Layer** | CTPAPI standard interface (`CThostFtdcTraderApi`, `CThostFtdcMdApi`) | Provides uniform API contract across all implementations |
| **Adapter Layer** | Broker-specific implementations (TTS-CTPAPI, XTP-CTPAPI, TORA-CTPAPI, etc.) | Translates between CTPAPI and proprietary broker protocols |

### Architectural Layers

```mermaid
graph TB
    subgraph "Application Layer"
        APP1["Trading Strategy<br/>(Python/C++/Java)"]
        APP2["TickTrader GUI"]
        APP3["ViTrader CLI"]
        APP4["ctpcommand"]
    end
    
    subgraph "Interface Layer - CTPAPI Standard"
        TRADER["CThostFtdcTraderApi<br/>Trading Operations"]
        MD["CThostFtdcMdApi<br/>Market Data"]
        TRADER_SPI["CThostFtdcTraderSpi<br/>Trading Callbacks"]
        MD_SPI["CThostFtdcMdSpi<br/>Market Data Callbacks"]
    end
    
    subgraph "Adapter Layer - DLL/SO Implementations"
        CTP["thosttraderapi.dll/so<br/>(CTP Production)"]
        TTS["thosttraderapi_se.dll/so<br/>(TTS Simulation)"]
        XTP["thosttraderapi_xtp.dll/so<br/>(Zhongtai XTP)"]
        TORA["thosttraderapi_tora.dll/so<br/>(Huaxin TORA)"]
        EMT["thosttraderapi_emt.dll/so<br/>(Dongfang EMT)"]
        OST["thosttraderapi_ost.dll/so<br/>(Dongfang OST)"]
    end
    
    subgraph "Backend Systems"
        CTP_SYS["CTP Futures Exchange"]
        TTS_SYS["TTS Simulation<br/>(7x24/Sim/VIP)"]
        XTP_SYS["XTP Stock Trading"]
        TORA_SYS["TORA Stock/Options"]
        EMT_SYS["EMT Trading System"]
        OST_SYS["OST Trading System"]
    end
    
    APP1 --> TRADER
    APP1 --> MD
    APP2 --> TRADER
    APP3 --> TRADER
    APP4 --> TRADER
    
    TRADER -.->|"Dynamic Link"| CTP
    TRADER -.->|"Dynamic Link"| TTS
    TRADER -.->|"Dynamic Link"| XTP
    TRADER -.->|"Dynamic Link"| TORA
    TRADER -.->|"Dynamic Link"| EMT
    TRADER -.->|"Dynamic Link"| OST
    
    MD -.->|"Dynamic Link"| CTP
    MD -.->|"Dynamic Link"| TTS
    MD -.->|"Dynamic Link"| XTP
    
    CTP <--> CTP_SYS
    TTS <--> TTS_SYS
    XTP <--> XTP_SYS
    TORA <--> TORA_SYS
    EMT <--> EMT_SYS
    OST <--> OST_SYS
```

**Sources**: [readme.md:1-10](), [readme.md:12-38]()

---

## The CTPAPI Standard Interface

The CTPAPI standard interface defines a contract that all adapters must implement. It consists of four core classes that form a request-response pattern with asynchronous callbacks:

### Core Interface Classes

| Class | Type | Purpose | Key Methods |
|-------|------|---------|-------------|
| `CThostFtdcTraderApi` | Abstract Base | Trading operations API | `Init()`, `RegisterFront()`, `SubmitUserLogin()`, `ReqOrderInsert()` |
| `CThostFtdcMdApi` | Abstract Base | Market data subscription API | `Init()`, `RegisterFront()`, `SubscribeMarketData()` |
| `CThostFtdcTraderSpi` | Abstract Base | Trading event callbacks | `OnFrontConnected()`, `OnRspUserLogin()`, `OnRtnOrder()` |
| `CThostFtdcMdSpi` | Abstract Base | Market data callbacks | `OnFrontConnected()`, `OnRspSubMarketData()`, `OnRtnDepthMarketData()` |

### Interface Contract Pattern

```mermaid
graph LR
    subgraph "Application Code"
        APP["Application"]
        SPI_IMPL["MySpi extends<br/>CThostFtdcTraderSpi"]
    end
    
    subgraph "CTPAPI Interface"
        API["CThostFtdcTraderApi"]
        SPI["CThostFtdcTraderSpi"]
    end
    
    subgraph "Adapter Implementation"
        IMPL["Adapter Implementation<br/>(thosttraderapi.dll/so)"]
    end
    
    APP -->|"1. Create & Register"| API
    APP -->|"2. Implement Callbacks"| SPI_IMPL
    SPI_IMPL -.->|"Inherits"| SPI
    API -->|"3. Call Methods"| IMPL
    IMPL -->|"4. Invoke Callbacks"| SPI_IMPL
```

**Sources**: [readme.md:62-64](), [ctpapi-python/readme.md:31-36]()

The interface files are located in platform-specific directories:
- Windows 32-bit: Headers define the API contract
- Windows 64-bit: Headers with x64 calling conventions  
- Linux 64-bit: POSIX-compatible headers

Applications interact with `CThostFtdcTraderApi` and `CThostFtdcMdApi` instances, implementing the corresponding `Spi` (Service Provider Interface) classes to receive callbacks. This pattern decouples the application from the underlying broker implementation.

---

## The Adapter Pattern

The openctp architecture implements a **transparent adapter pattern** where each broker's proprietary API is wrapped to implement the CTPAPI interface. Applications remain completely unaware of which adapter they're using.

### Adapter Directory Structure

```mermaid
graph TB
    subgraph "openctp Repository Root"
        ROOT["/"]
    end
    
    subgraph "Adapter Implementations"
        TTS["TTS-CTPAPI/<br/>Simulation Environment"]
        TTS_OPT["TTS-CTPOPT/<br/>Options Simulation"]
        CTPOPT["CTPOPT-CTPAPI/<br/>CTP Stock Options"]
        XTP["XTP-CTPAPI/<br/>Zhongtai Securities"]
        TORA["TORA-CTPAPI/<br/>Huaxin Stock"]
        TORA_OPT["TORA_OPT-CTPAPI/<br/>Huaxin Options"]
        EMT["EMT-CTPAPI/<br/>Dongfang Wealth"]
        OST["OST-CTPAPI/<br/>Dongfang Securities"]
        YD["YD-CTPAPI/<br/>Yida"]
        IB["IB-CTPAPI/<br/>Interactive Brokers"]
        QDP["QDP-CTPAPI/<br/>QuantDo"]
        TAP["TAP-CTPAPI/<br/>Esunny"]
        QQ["QQ-CTPAPI/<br/>Tencent Market Data"]
        SINA["SINA-CTPAPI/<br/>Sina Market Data"]
    end
    
    ROOT --> TTS
    ROOT --> TTS_OPT
    ROOT --> CTPOPT
    ROOT --> XTP
    ROOT --> TORA
    ROOT --> TORA_OPT
    ROOT --> EMT
    ROOT --> OST
    ROOT --> YD
    ROOT --> IB
    ROOT --> QDP
    ROOT --> TAP
    ROOT --> QQ
    ROOT --> SINA
```

**Sources**: [readme.md:12-38]()

### Adapter Implementation Pattern

Each adapter directory follows a consistent structure:

```mermaid
graph TB
    subgraph "Adapter Directory (e.g., XTP-CTPAPI)"
        HEADERS["ThostFtdcTraderApi.h<br/>ThostFtdcMdApi.h<br/>(CTPAPI Headers)"]
        IMPL["thosttraderapi_xtp.dll/so<br/>(Compiled Adapter)"]
        NATIVE["XTP Native SDK<br/>(Proprietary API)"]
    end
    
    subgraph "Translation Layer Inside Adapter"
        TRANSLATOR["XTP → CTPAPI<br/>Data Structure Mapping<br/>Protocol Translation"]
    end
    
    HEADERS -.->|"Defines Interface"| IMPL
    IMPL --> TRANSLATOR
    TRANSLATOR <--> NATIVE
```

Each adapter performs three key translations:

1. **Data Structure Mapping**: Convert between CTPAPI structures (e.g., `CThostFtdcInputOrderField`) and broker-specific structures
2. **Protocol Translation**: Map CTPAPI function calls to broker API calls (e.g., `ReqOrderInsert()` → broker-specific order submission)
3. **Callback Routing**: Route broker callbacks back through CTPAPI callback interfaces

**Sources**: [readme.md:12-38]()

---

## DLL/SO Swapping Mechanism

The core architectural feature that enables broker portability is **runtime dynamic linking**. Applications link against standard CTPAPI symbols, but the actual implementation is loaded from a replaceable DLL/SO file.

### Library Naming Convention

| Broker/Environment | Trading Library | Market Data Library |
|-------------------|-----------------|---------------------|
| CTP Production | `thosttraderapi.dll/so` | `thostmduserapi.dll/so` |
| TTS Simulation | `thosttraderapi_se.dll/so` | `thostmduserapi_se.dll/so` |
| XTP (Zhongtai) | `thosttraderapi_xtp.dll/so` | `thostmduserapi_xtp.dll/so` |
| TORA (Huaxin) | `thosttraderapi_tora.dll/so` | `thostmduserapi_tora.dll/so` |
| EMT (Dongfang) | `thosttraderapi_emt.dll/so` | `thostmduserapi_emt.dll/so` |
| OST (Dongfang) | `thosttraderapi_ost.dll/so` | `thostmduserapi_ost.dll/so` |
| CTPOPT (Options) | `soptthosttraderapi.dll/so` | `soptthostmduserapi.dll/so` |

### Runtime Linking Mechanism

```mermaid
graph TB
    subgraph "Application Executable"
        APP["Trading Application"]
        SYMBOLS["Import Table:<br/>CThostFtdcTraderApi::CreateFtdcTraderApi<br/>CThostFtdcTraderApi::RegisterSpi<br/>CThostFtdcTraderApi::Init"]
    end
    
    subgraph "Operating System Loader"
        LOADER["Dynamic Linker<br/>(LoadLibrary/dlopen)"]
    end
    
    subgraph "Working Directory - Option A"
        CTP_DLL["thosttraderapi.dll/so<br/>(CTP Production)"]
    end
    
    subgraph "Working Directory - Option B"
        TTS_DLL["thosttraderapi_se.dll/so<br/>(TTS Simulation)"]
    end
    
    subgraph "Working Directory - Option C"
        XTP_DLL["thosttraderapi_xtp.dll/so<br/>(XTP Stock)"]
    end
    
    APP -->|"1. Launch"| LOADER
    LOADER -.->|"2. Load (if present)"| CTP_DLL
    LOADER -.->|"2. OR Load"| TTS_DLL
    LOADER -.->|"2. OR Load"| XTP_DLL
    SYMBOLS -.->|"3. Resolve Symbols"| CTP_DLL
    SYMBOLS -.->|"3. Resolve Symbols"| TTS_DLL
    SYMBOLS -.->|"3. Resolve Symbols"| XTP_DLL
```

**Sources**: [readme.md:5-6](), [ctpapi-python/readme.md:31-36]()

### Swapping Process

To switch from one broker to another, a user performs these steps:

1. **Stop** the application
2. **Replace** the DLL/SO files in the application directory:
   - Remove `thosttraderapi.dll` (old broker)
   - Copy `thosttraderapi_xtp.dll` → rename to `thosttraderapi.dll` (new broker)
   - Repeat for market data library
3. **Restart** the application with **zero code changes**

This mechanism is what makes openctp's "write once, run anywhere" promise possible. The application code never references a specific broker—it only calls standard CTPAPI methods.

---

## Runtime Behavior and Call Flow

Understanding how an application interacts with the CTPAPI interface at runtime clarifies the adapter pattern's operation.

### Typical Trading Application Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TraderAPI as "CThostFtdcTraderApi<br/>(thosttraderapi.dll/so)"
    participant Spi as "MySpi extends<br/>CThostFtdcTraderSpi"
    participant Broker as "Broker Backend<br/>(CTP/TTS/XTP/etc)"
    
    App->>TraderAPI: CreateFtdcTraderApi()
    TraderAPI-->>App: returns API instance
    
    App->>TraderAPI: RegisterSpi(mySpi)
    App->>TraderAPI: RegisterFront("tcp://...")
    App->>TraderAPI: Init()
    
    TraderAPI->>Broker: Establish connection
    Broker-->>TraderAPI: Connection established
    TraderAPI->>Spi: OnFrontConnected()
    
    App->>TraderAPI: ReqUserLogin(loginReq)
    TraderAPI->>Broker: Login request
    Broker-->>TraderAPI: Login response
    TraderAPI->>Spi: OnRspUserLogin(rsp)
    
    App->>TraderAPI: ReqOrderInsert(orderReq)
    TraderAPI->>Broker: Order submission
    Broker-->>TraderAPI: Order confirmation
    TraderAPI->>Spi: OnRtnOrder(order)
    
    Broker-->>TraderAPI: Trade notification
    TraderAPI->>Spi: OnRtnTrade(trade)
```

**Sources**: [readme.md:62-64]()

This sequence illustrates several key points:

1. **Application initiates** all operations by calling methods on the `TraderAPI` instance
2. **Adapter translates** each call into the broker's proprietary protocol
3. **Broker responds** asynchronously through the backend system
4. **Adapter invokes callbacks** on the application's `Spi` implementation
5. **Application handles** responses and notifications in callback methods

The application code in this sequence **remains identical** regardless of which broker adapter (`thosttraderapi.dll` vs `thosttraderapi_xtp.dll` vs `thosttraderapi_tora.dll`) is loaded at runtime.

---

## Write-Once-Run-Anywhere Architecture

The openctp architecture achieves true portability through a combination of design principles:

### Portability Dimensions

```mermaid
graph TB
    subgraph "Single Application Codebase"
        CODE["Trading Strategy Code"]
    end
    
    subgraph "Broker Portability"
        CTP["CTP<br/>Futures"]
        TTS["TTS<br/>Simulation"]
        XTP["XTP<br/>Stocks"]
        TORA["TORA<br/>Stocks/Options"]
        IB["IB<br/>International"]
    end
    
    subgraph "Market Portability"
        FUTURES["Futures"]
        OPTIONS["Options"]
        STOCKS["Stocks"]
        FUNDS["Funds"]
        BONDS["Bonds"]
        INTL["International<br/>(HK/US)"]
    end
    
    subgraph "Environment Portability"
        PROD["Production"]
        SIM_7x24["7x24 Simulation"]
        SIM_STD["Standard Simulation"]
        SIM_VIP["VIP Simulation"]
    end
    
    CODE -->|"DLL Swap"| CTP
    CODE -->|"DLL Swap"| TTS
    CODE -->|"DLL Swap"| XTP
    CODE -->|"DLL Swap"| TORA
    CODE -->|"DLL Swap"| IB
    
    TTS --> FUTURES
    TTS --> OPTIONS
    TTS --> STOCKS
    TTS --> FUNDS
    TTS --> BONDS
    TTS --> INTL
    
    CODE -->|"Config Change"| PROD
    CODE -->|"Config Change"| SIM_7x24
    CODE -->|"Config Change"| SIM_STD
    CODE -->|"Config Change"| SIM_VIP
```

**Sources**: [readme.md:3-6](), [readme.md:73-75]()

### Portability Guarantees

| Dimension | What Changes | What Stays Constant |
|-----------|--------------|---------------------|
| **Broker Switch** | DLL/SO file, connection string | Application code, data structures, business logic |
| **Market Type** | Backend trading system | CTPAPI interface contract |
| **Environment** | Configuration (production/simulation) | Trading strategy implementation |
| **Platform** | OS (Windows/Linux), library extension (.dll/.so) | Source code (recompile only) |

### Development-to-Production Workflow

The architecture supports a seamless workflow from development to production:

1. **Develop**: Write strategy against CTPAPI interface in preferred language (Python/C++/Java/Go)
2. **Test in 7x24**: Use `thosttraderapi_se.dll` pointing to TTS 7x24 environment (24/7 availability, all markets)
3. **Validate in Simulation**: Swap to standard simulation environment (market hours, realistic conditions)
4. **Deploy to Production**: Swap to production CTP DLL, update connection string to production front-end
5. **Switch Brokers**: If needed, swap to `thosttraderapi_xtp.dll` for XTP, or any other supported broker

At each stage, **the application code remains unchanged**. Only the runtime library and configuration differ.

**Sources**: [readme.md:1-7]()

---

## Multi-Language Support Architecture

The CTPAPI standard interface is natively C++, but openctp extends it to multiple languages through a consistent binding architecture.

### Language Binding Layers

```mermaid
graph TB
    subgraph "CTPAPI Native Interface"
        CPP_API["C++ Headers<br/>ThostFtdcTraderApi.h<br/>ThostFtdcMdApi.h"]
        CPP_LIB["Native Libraries<br/>thosttraderapi.dll/so"]
    end
    
    subgraph "Binding Generation Layer"
        SWIG["SWIG<br/>C++/Python Bridge"]
        JNI["JNI<br/>C++/Java Bridge"]
        CGO["CGO<br/>C++/Go Bridge"]
        FFI["FFI<br/>C++/Rust Bridge"]
        PINVOKE["P/Invoke<br/>C++/C# Bridge"]
    end
    
    subgraph "Language Bindings"
        PY["openctp-ctp<br/>(Python Package)"]
        JAVA["ctpapi-java"]
        GO["ctpapi-go"]
        RUST["ctpapi-rust"]
        CS["ctpapi-csharp"]
        C["ctpapi-c"]
    end
    
    subgraph "Applications"
        PY_APP["Python Trading App"]
        JAVA_APP["Java Trading App"]
        GO_APP["Go Trading App"]
    end
    
    CPP_API --> SWIG
    CPP_API --> JNI
    CPP_API --> CGO
    CPP_API --> FFI
    CPP_API --> PINVOKE
    
    SWIG --> PY
    JNI --> JAVA
    CGO --> GO
    FFI --> RUST
    PINVOKE --> CS
    
    CPP_LIB -.->|"Runtime Link"| PY
    CPP_LIB -.->|"Runtime Link"| JAVA
    CPP_LIB -.->|"Runtime Link"| GO
    
    PY --> PY_APP
    JAVA --> JAVA_APP
    GO --> GO_APP
```

**Sources**: [readme.md:46-58](), [ctpapi-python/readme.md:1-19]()

### Python Binding Architecture

The Python bindings demonstrate the binding pattern used across languages:

**Build Dependencies**:
- **SWIG**: Generates C++ wrapper code that bridges Python and C++
- **Boost Locale**: Handles character encoding conversion (critical for Chinese text in trading data)
- **CMake**: Manages cross-platform build configuration
- **Python Development Headers**: Enable Python C extension module compilation

**Generated Artifacts** (from [ctpapi-python/readme.md:31-36]()):
- `thosttraderapi.py` - Python interface module
- `_thosttraderapi.pyd/.so` - Native extension module containing C++ wrapper
- `thostmduserapi.py` - Market data interface module  
- `_thostmduserapi.pyd/.so` - Market data native extension

**Distribution** (from [ctpapi-python/readme.md:8-11]()):
```
pip install openctp-ctp==6.3.15.* 
```

This installs the Python binding **plus** the underlying native libraries (`thosttraderapi.dll/so`). The Python code imports the binding, which dynamically loads the native library, which then connects to the broker backend. The entire chain maintains the "swap the DLL to change brokers" principle—Python applications can also switch brokers by replacing the native library the binding loads.

**Sources**: [ctpapi-python/readme.md:1-28](), [ctpopt-python/readme.md:1-28]()

---

## Summary

The openctp core architecture achieves its goals through:

1. **Standard Interface**: CTPAPI defines a universal contract (`CThostFtdcTraderApi`, `CThostFtdcMdApi`, and their SPI counterparts)
2. **Adapter Pattern**: 13+ broker implementations translate proprietary APIs to CTPAPI
3. **Dynamic Linking**: Runtime library swapping enables broker switching without recompilation
4. **Language Bindings**: SWIG-based bridges extend C++ interface to Python, Java, Go, Rust, C#
5. **Unified Workflow**: Same code works in simulation, testing, and production environments

This architecture separates **what the application does** (business logic) from **where it executes** (broker, market, environment), enabling true write-once-run-anywhere trading applications.

**Sources**: [readme.md:1-110](), [ctpapi-python/readme.md:1-113](), [ctpopt-python/readme.md:1-115]()

---

# Page: CTPAPI Standard Interface

# CTPAPI Standard Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)
- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)

</details>



## Overview

CTPAPI is the standard trading interface developed by Shanghai Futures Information Technology (a subsidiary of Shanghai Futures Exchange). It defines a unified C++ API for futures trading, market data access, and account management. The CTPAPI serves as the foundation of openctp's compatibility layer - all 13+ broker adapters implement this same interface, enabling applications to switch between different trading systems without code changes.

This document focuses on the CTPAPI interface specification itself: the core API classes, callback interfaces, request-response protocol, and data structures that define the standard. For information about specific adapter implementations, see page 2.2. For client applications that use this interface, see Section 4.

Sources: [readme.md:1-64](), [ctpapi-python/readme.md:1-20]()

## Core API Classes

The CTPAPI interface consists of two primary C++ abstract classes that applications interact with:

### CTPAPI Class Structure

```mermaid
graph TB
    subgraph "API Classes (Client Calls)"
        TraderApi["CThostFtdcTraderApi<br/>(ThostFtdcTraderApi.h)"]
        MdApi["CThostFtdcMdApi<br/>(ThostFtdcMdApi.h)"]
    end
    
    subgraph "Callback Interfaces (Client Implements)"
        TraderSpi["CThostFtdcTraderSpi<br/>(ThostFtdcTraderApi.h)"]
        MdSpi["CThostFtdcMdSpi<br/>(ThostFtdcMdApi.h)"]
    end
    
    subgraph "Runtime Libraries"
        TraderDLL["thosttraderapi.dll/.so<br/>(Windows/Linux)"]
        MdDLL["thostmduserapi.dll/.so<br/>(Windows/Linux)"]
    end
    
    subgraph "Client Application"
        App["Trading Application"]
        AppSpi["Application Callback Handler"]
    end
    
    App -->|"Calls methods"| TraderApi
    App -->|"Calls methods"| MdApi
    AppSpi -->|"Implements"| TraderSpi
    AppSpi -->|"Implements"| MdSpi
    
    TraderApi -->|"Invokes callbacks"| TraderSpi
    MdApi -->|"Invokes callbacks"| MdSpi
    
    TraderApi -.->|"Loaded from"| TraderDLL
    MdApi -.->|"Loaded from"| MdDLL
```

| Class | Purpose | Header File | Runtime Library |
|-------|---------|-------------|-----------------|
| `CThostFtdcTraderApi` | Trading operations: login, orders, queries, transfers | `ThostFtdcTraderApi.h` | `thosttraderapi.dll/.so` |
| `CThostFtdcMdApi` | Market data: subscription, real-time quotes | `ThostFtdcMdApi.h` | `thostmduserapi.dll/.so` |
| `CThostFtdcTraderSpi` | Callback interface for trading responses/notifications | `ThostFtdcTraderApi.h` | N/A (implemented by client) |
| `CThostFtdcMdSpi` | Callback interface for market data responses/notifications | `ThostFtdcMdApi.h` | N/A (implemented by client) |

Applications obtain API instances through factory methods:
- `CThostFtdcTraderApi::CreateFtdcTraderApi()` - Creates a trader API instance
- `CThostFtdcMdApi::CreateFtdcMdApi()` - Creates a market data API instance

Sources: [ctpapi-python/readme.md:31-36,60-68](), [ctpopt-python/readme.md:31-36,60-68]()

## Request-Response Protocol Pattern

The CTPAPI uses an asynchronous request-response protocol based on the FTD (Futures Trading Data) protocol. Each operation follows a consistent naming convention derived from FTD protocol package definitions.

### FTD Protocol Package Types

The protocol defines four categories of packages that map to API methods:

| Package Prefix | Purpose | API Method Pattern | Callback Pattern | Example |
|----------------|---------|-------------------|------------------|---------|
| `Req*` | Client request to server | `Req*()` method | `OnRsp*()` callback | `ReqUserLogin` → `ReqUserLogin()` |
| `Rsp*` | Server response to request | N/A | `OnRsp*()` callback | `RspUserLogin` → `OnRspUserLogin()` |
| `Rtn*` | Server push notification | N/A | `OnRtn*()` callback | `RtnOrder` → `OnRtnOrder()` |
| `ErrRtn*` | Server error notification | N/A | `OnErrRtn*()` callback | `ErrRtnOrderInsert` → `OnErrRtnOrderInsert()` |

### Protocol Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TraderApi as "CThostFtdcTraderApi"
    participant TraderSpi as "CThostFtdcTraderSpi"
    participant Backend as "Trading Backend"
    
    Note over App,Backend: Request-Response Flow
    App->>TraderApi: "ReqOrderInsert(InputOrder, RequestID)"
    TraderApi->>Backend: "Send order request"
    Backend->>TraderSpi: "OnRspOrderInsert(InputOrder, RspInfo, RequestID)"
    TraderSpi->>App: "Handle response"
    
    Note over App,Backend: Push Notification Flow
    Backend->>TraderSpi: "OnRtnOrder(Order)"
    TraderSpi->>App: "Order status update"
    Backend->>TraderSpi: "OnRtnTrade(Trade)"
    TraderSpi->>App: "Trade execution notification"
    
    Note over App,Backend: Error Notification Flow
    Backend->>TraderSpi: "OnErrRtnOrderInsert(InputOrder, RspInfo)"
    TraderSpi->>App: "Order insertion error"
```

Each request method takes:
1. A field structure (e.g., `CThostFtdcReqUserLoginField`)
2. A `RequestID` for tracking asynchronous responses

Each response callback receives:
1. The same field structure or response structure
2. A `CThostFtdcRspInfoField` containing error information
3. The original `RequestID`
4. A `bIsLast` flag indicating if this is the final response in a multi-part query

Sources: [tools/FTD-XML/ctp-6.6.7.xml:1-746](), [tools/FTD-XML/README.md:1-36]()

## Trading API Method Categories

The `CThostFtdcTraderApi` class organizes methods into functional categories. Below are key method groups with their corresponding FTD packages:

### Authentication and Session Management

| Method | FTD Package | Purpose |
|--------|-------------|---------|
| `ReqAuthenticate()` | `ReqAuthenticate` | Client authentication with AppID/AuthCode |
| `ReqUserLogin()` | `ReqUserLogin` | User login request |
| `ReqUserLogout()` | `ReqUserLogout` | User logout request |

### Order Operations

| Method | FTD Package | Purpose |
|--------|-------------|---------|
| `ReqOrderInsert()` | `ReqOrderInsert` | Insert new order |
| `ReqOrderAction()` | `ReqOrderAction` | Modify or cancel order |
| `ReqParkedOrderInsert()` | `ReqParkedOrderInsert` | Insert parked order |
| `ReqParkedOrderAction()` | `ReqParkedOrderAction` | Parked order action |

### Query Operations

| Method | FTD Package | Purpose |
|--------|-------------|---------|
| `ReqQryInstrument()` | `ReqQryInstrument` | Query instrument contracts |
| `ReqQryInvestorPosition()` | `ReqQryInvestorPosition` | Query positions |
| `ReqQryTradingAccount()` | `ReqQryTradingAccount` | Query account balance |
| `ReqQryOrder()` | `ReqQryOrder` | Query orders |
| `ReqQryTrade()` | `ReqQryTrade` | Query trades |
| `ReqQrySettlementInfo()` | `ReqQrySettlementInfo` | Query settlement information |

### Bank-Futures Transfer

| Method | FTD Package | Purpose |
|--------|-------------|---------|
| `ReqFromBankToFutureByFuture()` | `ReqFromBankToFutureByFuture` | Transfer from bank to futures account |
| `ReqFromFutureToBankByFuture()` | `ReqFromFutureToBankByFuture` | Transfer from futures to bank account |
| `ReqQueryBankAccountMoneyByFuture()` | `ReqQueryBankAccountMoneyByFuture` | Query bank account balance |

### Trading Callback Methods

Corresponding callbacks in `CThostFtdcTraderSpi`:

| Callback | FTD Package | Trigger |
|----------|-------------|---------|
| `OnRspUserLogin()` | `RspUserLogin` | Response to login request |
| `OnRspOrderInsert()` | `RspOrderInsert` | Response to order insertion |
| `OnRtnOrder()` | `RtnOrder` | Order status update notification |
| `OnRtnTrade()` | `RtnTrade` | Trade execution notification |
| `OnErrRtnOrderInsert()` | `ErrRtnOrderInsert` | Order insertion error |
| `OnRspQryInvestorPosition()` | `RspQryInvestorPosition` | Position query response |

Sources: [tools/FTD-XML/ctp-6.6.7.xml:4-746]()

## Market Data API Methods

The `CThostFtdcMdApi` class provides simpler functionality focused on market data subscription:

### Market Data Operations

| Method | Purpose |
|--------|---------|
| `ReqUserLogin()` | Login to market data server |
| `SubscribeMarketData()` | Subscribe to instrument quotes |
| `UnSubscribeMarketData()` | Unsubscribe from instrument quotes |
| `SubscribeForQuoteRsp()` | Subscribe to quote response |

### Market Data Callbacks

| Callback | Trigger |
|----------|---------|
| `OnRspUserLogin()` | Market data login response |
| `OnRspSubMarketData()` | Subscription confirmation |
| `OnRtnDepthMarketData()` | Real-time market data tick |
| `OnRspUnSubMarketData()` | Unsubscription confirmation |

Sources: [tools/FTD-XML/ctp-6.6.7.xml:266-270]()

## Data Structures (Field Definitions)

The CTPAPI defines data structures for each FTD package. These structures are C structs with fixed-size character arrays for string fields. Structure names follow the pattern `CThostFtdc[FieldName]Field`.

### Common Field Structures

| Structure | FTD Field | Purpose | Key Members |
|-----------|-----------|---------|-------------|
| `CThostFtdcReqUserLoginField` | `ReqUserLogin` | Login request | `BrokerID`, `UserID`, `Password`, `UserProductInfo` |
| `CThostFtdcRspUserLoginField` | `RspUserLogin` | Login response | `TradingDay`, `LoginTime`, `FrontID`, `SessionID`, `MaxOrderRef` |
| `CThostFtdcInputOrderField` | `InputOrder` | Order insertion | `InstrumentID`, `Direction`, `LimitPrice`, `VolumeTotalOriginal`, `OrderPriceType` |
| `CThostFtdcOrderField` | `Order` | Order information | `OrderSysID`, `OrderStatus`, `VolumeTraded`, `VolumeTotal` |
| `CThostFtdcTradeField` | `Trade` | Trade execution | `TradeID`, `Price`, `Volume`, `TradeTime` |
| `CThostFtdcInvestorPositionField` | `InvestorPosition` | Position data | `InstrumentID`, `Position`, `YdPosition`, `PositionCost`, `PositionProfit` |
| `CThostFtdcTradingAccountField` | `TradingAccount` | Account balance | `Balance`, `Available`, `PreBalance`, `Deposit`, `Withdraw` |
| `CThostFtdcDepthMarketDataField` | `DepthMarketData` | Market tick data | `LastPrice`, `Volume`, `BidPrice1`, `AskPrice1`, `UpdateTime` |
| `CThostFtdcRspInfoField` | `RspInfo` | Error response | `ErrorID`, `ErrorMsg` |

### Field Definition Example

From the FTD XML, the `ReqUserLogin` field contains:

| Field Name | Type | Description |
|------------|------|-------------|
| `TradingDay` | `Date` | Trading day |
| `BrokerID` | `BrokerID` | Broker ID |
| `UserID` | `UserID` | User ID |
| `Password` | `Password` | Password |
| `UserProductInfo` | `ProductInfo` | Client product info |
| `MacAddress` | `MacAddress` | MAC address |
| `ClientIPAddress` | `IPAddress` | Client IP address |

All string fields use fixed-size character arrays (e.g., `char BrokerID[11]`). This ensures binary compatibility across different compilers and platforms.

Sources: [tools/FTD-XML/ctp-6.6.7.xml:752-1382]()

## API Lifecycle and Initialization

The CTPAPI follows a specific initialization sequence that applications must follow:

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SpiImpl as "MySpi Implementation"
    participant Api as "CThostFtdcTraderApi"
    participant Backend as "Trading System"
    
    Note over App,Backend: Step 1: Create and Configure
    App->>Api: "CreateFtdcTraderApi(flowPath)"
    Api-->>App: "Return api instance"
    App->>SpiImpl: "new MySpi()"
    SpiImpl-->>App: "Return spi instance"
    App->>Api: "RegisterSpi(spi)"
    App->>Api: "RegisterFront(frontAddress)"
    App->>Api: "SubscribePublicTopic(resumeType)"
    App->>Api: "SubscribePrivateTopic(resumeType)"
    
    Note over App,Backend: Step 2: Connect
    App->>Api: "Init()"
    Api->>Backend: "Establish connection"
    Backend->>SpiImpl: "OnFrontConnected()"
    SpiImpl->>App: "Connection established"
    
    Note over App,Backend: Step 3: Authenticate (Optional)
    App->>Api: "ReqAuthenticate(authData, requestID)"
    Api->>Backend: "Send auth request"
    Backend->>SpiImpl: "OnRspAuthenticate(authData, rspInfo, requestID)"
    SpiImpl->>App: "Authentication complete"
    
    Note over App,Backend: Step 4: Login
    App->>Api: "ReqUserLogin(loginData, requestID)"
    Api->>Backend: "Send login request"
    Backend->>SpiImpl: "OnRspUserLogin(loginData, rspInfo, requestID)"
    SpiImpl->>App: "Login complete - ready to trade"
    
    Note over App,Backend: Step 5: Confirm Settlement (Required before trading)
    App->>Api: "ReqSettlementInfoConfirm(confirmData, requestID)"
    Api->>Backend: "Confirm settlement"
    Backend->>SpiImpl: "OnRspSettlementInfoConfirm(confirmData, rspInfo, requestID)"
    SpiImpl->>App: "Settlement confirmed"
    
    Note over App,Backend: Step 6: Trading Operations
    App->>Api: "ReqOrderInsert(...)"
    App->>Api: "ReqQryInvestorPosition(...)"
```

### Key Initialization Methods

| Method | Purpose | When to Call |
|--------|---------|--------------|
| `RegisterFront()` | Set trading front server address | Before `Init()` |
| `RegisterSpi()` | Register callback handler | Before `Init()` |
| `SubscribePublicTopic()` | Subscribe to public flow resume mode | Before `Init()` |
| `SubscribePrivateTopic()` | Subscribe to private flow resume mode | Before `Init()` |
| `Init()` | Start connection thread | After configuration complete |
| `Join()` | Wait for API thread to exit | During cleanup |
| `Release()` | Destroy API instance | During cleanup |

### Critical Session Information

After successful login via `OnRspUserLogin()`, the application receives:
- `FrontID` - Front server identifier
- `SessionID` - Session identifier
- `MaxOrderRef` - Maximum order reference number to use

These values must be saved and used for order operations. The `OrderRef` in order structures must increment from the `MaxOrderRef` value.

Sources: [tools/FTD-XML/ctp-6.6.7.xml:11-24,752-782]()

## Error Handling and Synchronization Infrastructure

The CTP API infrastructure provides standardized error handling and synchronization mechanisms that all adapters must implement consistently.

### Error Response Structure

```mermaid
graph TD
    subgraph "Error Information Flow"
        API_CALL["API Method Call"]
        ADAPTER_PROCESS["Adapter Processing"]
        ERROR_CHECK["Error Condition Check"]
        
        subgraph "Error Response Components"
            RSP_INFO["CThostFtdcRspInfoField"]
            ERROR_ID["ErrorID"]
            ERROR_MSG["ErrorMsg"]
        end
        
        subgraph "Callback Delivery"
            SPI_CALLBACK["SPI Callback Method"]
            ERROR_HANDLER["Application Error Handler"]
        end
    end
    
    API_CALL --> ADAPTER_PROCESS
    ADAPTER_PROCESS --> ERROR_CHECK
    ERROR_CHECK --> RSP_INFO
    RSP_INFO --> ERROR_ID
    RSP_INFO --> ERROR_MSG
    RSP_INFO --> SPI_CALLBACK
    SPI_CALLBACK --> ERROR_HANDLER
```

The error handling infrastructure ensures that all adapters provide consistent error reporting through the `CThostFtdcRspInfoField` structure, enabling applications to handle errors uniformly regardless of the backend system.

Sources: Based on CTP API standard error handling patterns and adapter implementation requirements

---

# Page: Broker Adapters and Compatibility Layer

# Broker Adapters and Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document details openctp's broker adapter system, which enables trading applications to connect to 13+ different trading platforms through a unified CTPAPI interface. Each adapter translates between a broker's proprietary API and the standard CTPAPI, allowing applications to switch brokers by simply replacing DLL/SO files without code changes.

For information about the CTPAPI standard interface itself, see [CTPAPI Standard Interface](#2.1). For simulation environments accessible through these adapters, see [Simulation Environments](#2.3).

**Sources:** [readme.md:1-110]()

---

## Architecture Overview

The compatibility layer implements the **adapter pattern** to provide a unified interface across heterogeneous trading systems. Each broker adapter is a separate implementation that translates CTPAPI calls to the broker's native protocol and vice versa.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "User Application Layer"
        APP["Trading Application<br/>(Written Once)"]
    end
    
    subgraph "CTPAPI Standard Interface"
        API["CThostFtdcTraderApi<br/>CThostFtdcMdApi"]
        SPI["CThostFtdcTraderSpi<br/>CThostFtdcMdSpi"]
    end
    
    subgraph "Adapter Layer - Runtime Swappable DLL/SO"
        CTP_DLL["thosttraderapi.dll/so<br/>(CTP Production)"]
        TTS_DLL["thosttraderapi_se.dll/so<br/>(TTS Simulation)"]
        XTP_DLL["thosttraderapi_xtp.dll/so<br/>(XTP Adapter)"]
        TORA_DLL["thosttraderapi_tora.dll/so<br/>(TORA Adapter)"]
        OTHER["...10+ other adapters"]
    end
    
    subgraph "Backend Trading Systems"
        CTP_BACKEND["CTP Futures Exchange"]
        TTS_BACKEND["TTS Simulation System"]
        XTP_BACKEND["XTP Trading System<br/>(Zhongtai Securities)"]
        TORA_BACKEND["TORA Trading System<br/>(Huaxin Securities)"]
        OTHER_BACKEND["Other Broker Systems"]
    end
    
    APP -->|"Uses"| API
    APP -->|"Implements"| SPI
    
    API -.->|"Runtime Link"| CTP_DLL
    API -.->|"OR"| TTS_DLL
    API -.->|"OR"| XTP_DLL
    API -.->|"OR"| TORA_DLL
    API -.->|"OR"| OTHER
    
    CTP_DLL <-->|"Native Protocol"| CTP_BACKEND
    TTS_DLL <-->|"TTS Protocol"| TTS_BACKEND
    XTP_DLL <-->|"XTP Protocol"| XTP_BACKEND
    TORA_DLL <-->|"TORA Protocol"| TORA_BACKEND
    OTHER <--> OTHER_BACKEND
```

**Key architectural principles:**

1. **Interface Stability**: All adapters implement the same CTPAPI interface (`CThostFtdcTraderApi`, `CThostFtdcMdApi`)
2. **Runtime Polymorphism**: Applications dynamically link to adapter DLLs at runtime
3. **Zero Code Changes**: Switching brokers requires only replacing the DLL/SO file
4. **Protocol Translation**: Each adapter internally translates between CTPAPI and the broker's native protocol

**Sources:** [readme.md:1-8]()

---

## Adapter Implementation Pattern

### Technical Architecture

Each adapter consists of the following components:

```mermaid
graph LR
    subgraph "Adapter Internal Structure"
        CTPAPI_FACADE["CTPAPI Facade Layer<br/>(CThostFtdcTraderApi)"]
        TRANSLATOR["Protocol Translator"]
        NATIVE_CLIENT["Broker Native Client<br/>(XTP/TORA/EMT API)"]
    end
    
    subgraph "Data Flow"
        direction TB
        APP_CALL["Application Call<br/>ReqOrderInsert()"]
        NATIVE_CALL["Broker Call<br/>InsertOrder()"]
        NATIVE_RESP["Broker Response"]
        CTPAPI_RESP["CTPAPI Response<br/>OnRspOrderInsert()"]
    end
    
    APP_CALL --> CTPAPI_FACADE
    CTPAPI_FACADE --> TRANSLATOR
    TRANSLATOR --> NATIVE_CLIENT
    NATIVE_CLIENT --> NATIVE_CALL
    
    NATIVE_RESP --> NATIVE_CLIENT
    NATIVE_CLIENT --> TRANSLATOR
    TRANSLATOR --> CTPAPI_FACADE
    CTPAPI_FACADE --> CTPAPI_RESP
```

### Translation Responsibilities

Each adapter must handle:

| Translation Layer | Responsibility | Examples |
|------------------|---------------|----------|
| **API Method Translation** | Map CTPAPI methods to broker methods | `ReqOrderInsert()` → `InsertOrder()` |
| **Data Structure Conversion** | Convert between CTPAPI structs and broker structs | `CThostFtdcInputOrderField` → broker order struct |
| **Field Mapping** | Map field semantics | CTPAPI field names → broker field names |
| **Enum/Constant Translation** | Convert enumeration values | Order types, directions, statuses |
| **Error Code Mapping** | Translate error codes to CTPAPI format | Broker errors → CTPAPI error codes |
| **Character Encoding** | Handle character set differences | GBK ↔ UTF-8 conversions |
| **Callback Threading** | Ensure thread-safe callback delivery | Adapter threads → CTPAPI callbacks |

**Sources:** [readme.md:1-8]()

---

## Available Adapters Catalog

### Complete Adapter List

| Adapter Name | Directory | Backend System | Asset Classes | Status |
|-------------|-----------|----------------|---------------|---------|
| **TTS-CTPAPI** | `TTS-CTPAPI/` | OpenCTP TTS Simulation | Futures, Stocks, Options, Bonds, Funds, Hong Kong, US | Production |
| **TTS-CTPOPT** | `TTS-CTPOPT/` | OpenCTP TTS Simulation | Stock Options (CTPOPT API) | Production |
| **CTPOPT-CTPAPI** | `CTPOPT-CTPAPI/` | CTP Stock Options | Stock Options | Production |
| **XTP-CTPAPI** | `XTP-CTPAPI/` | Zhongtai Securities XTP | Stocks, Funds | Production |
| **TORA-CTPAPI** | `TORA-CTPAPI/` | Huaxin Securities TORA | Stocks | Production |
| **TORA_OPT-CTPAPI** | `TORA_OPT-CTPAPI/` | Huaxin Securities TORA | Stock Options | Production |
| **EMT-CTPAPI** | `EMT-CTPAPI/` | Dongfang Wealth EMT | Stocks, Funds | Production |
| **OST-CTPAPI** | `OST-CTPAPI/` | Dongfang Securities OST | Stocks | Production |
| **YD-CTPAPI** | `YD-CTPAPI/` | Yida | Futures | Production (Official) |
| **IB-CTPAPI** | `IB-CTPAPI/` | Interactive Brokers TWS | Global Markets | Production |
| **QDP-CTPAPI** | `QDP-CTPAPI/` | QuantDo QDP | Futures (High Performance) | Production |
| **TAP-CTPAPI** | `TAP-CTPAPI/` | Esunny TAP | Futures | Production |
| **QQ-CTPAPI** | `QQ-CTPAPI/` | Tencent Market Data | Market Data Only | Open Source |
| **SINA-CTPAPI** | `SINA-CTPAPI/` | Sina Finance | Market Data Only | Open Source |

**Sources:** [readme.md:12-38]()

### Adapter Categories

```mermaid
graph TB
    subgraph "Simulation & Testing"
        TTS["TTS-CTPAPI<br/>Multi-asset simulation"]
        TTS_OPT["TTS-CTPOPT<br/>Options simulation"]
    end
    
    subgraph "Futures Brokers"
        CTP["Native CTP<br/>(Baseline)"]
        YD["YD-CTPAPI<br/>Yida"]
        QDP["QDP-CTPAPI<br/>QuantDo"]
        TAP["TAP-CTPAPI<br/>Esunny"]
    end
    
    subgraph "Stock & Fund Brokers"
        XTP["XTP-CTPAPI<br/>Zhongtai Securities"]
        TORA["TORA-CTPAPI<br/>Huaxin Securities"]
        EMT["EMT-CTPAPI<br/>Dongfang Wealth"]
        OST["OST-CTPAPI<br/>Dongfang Securities"]
    end
    
    subgraph "Options Trading"
        CTPOPT["CTPOPT-CTPAPI<br/>CTP Stock Options"]
        TORA_OPT["TORA_OPT-CTPAPI<br/>Huaxin Options"]
    end
    
    subgraph "International Markets"
        IB["IB-CTPAPI<br/>Interactive Brokers<br/>Global Access"]
    end
    
    subgraph "Market Data Providers"
        QQ["QQ-CTPAPI<br/>Tencent Data<br/>(Source Available)"]
        SINA["SINA-CTPAPI<br/>Sina Finance<br/>(Source Available)"]
    end
```

**Sources:** [readme.md:12-38]()

---

## Adapter Directory Structure

### Repository Layout

The openctp repository organizes adapters in top-level directories:

```
openctp/
├── TTS-CTPAPI/              # TTS simulation adapter
│   ├── win32/
│   │   ├── thosttraderapi_se.dll
│   │   └── thostmduserapi_se.dll
│   ├── win64/
│   └── lin64/
├── TTS-CTPOPT/              # TTS stock options adapter
├── CTPOPT-CTPAPI/           # CTP stock options adapter
├── XTP-CTPAPI/              # Zhongtai XTP adapter
├── TORA-CTPAPI/             # Huaxin TORA stocks adapter
├── TORA_OPT-CTPAPI/         # Huaxin TORA options adapter
├── EMT-CTPAPI/              # Dongfang Wealth adapter
├── OST-CTPAPI/              # Dongfang Securities adapter
├── YD-CTPAPI/               # Yida adapter
├── IB-CTPAPI/               # Interactive Brokers adapter
├── QDP-CTPAPI/              # QuantDo adapter
├── TAP-CTPAPI/              # Esunny TAP adapter
├── QQ-CTPAPI/               # Tencent market data (with source)
└── SINA-CTPAPI/             # Sina market data (with source)
```

Each adapter directory typically contains:
- Platform-specific subdirectories (`win32/`, `win64/`, `lin64/`)
- DLL/SO files with CTPAPI-compatible names
- Supporting documentation

**Sources:** [readme.md:10-44]()

---

## DLL/SO Naming Convention and Runtime Linking

### Standard File Names

All adapters produce libraries with standardized names to enable transparent swapping:

| API Type | Windows (32-bit) | Windows (64-bit) | Linux (64-bit) |
|----------|-----------------|------------------|----------------|
| **Trading API** | `thosttraderapi.dll` | `thosttraderapi.dll` | `thosttraderapi.so` |
| **Market Data API** | `thostmduserapi.dll` | `thostmduserapi.dll` | `thostmduserapi.so` |

### Adapter-Specific Suffixes

To differentiate adapters while supporting easy deployment, some adapters use naming suffixes:

| Adapter | Trading API Name | Market Data API Name |
|---------|-----------------|---------------------|
| **Native CTP** | `thosttraderapi.dll` | `thostmduserapi.dll` |
| **TTS** | `thosttraderapi_se.dll` | `thostmduserapi_se.dll` |
| **XTP** | `thosttraderapi_xtp.dll` | `thostmduserapi_xtp.dll` |
| **TORA** | `thosttraderapi_tora.dll` | `thostmduserapi_tora.dll` |

### Runtime Linking Mechanism

```mermaid
sequenceDiagram
    participant App as "Trading Application"
    participant Loader as "Dynamic Loader"
    participant Adapter as "Adapter DLL/SO"
    participant Backend as "Broker Backend"
    
    App->>Loader: Load thosttraderapi.dll
    Loader->>Adapter: dlopen/LoadLibrary
    Adapter->>Adapter: Initialize broker client
    App->>Adapter: CreateFtdcTraderApi()
    Adapter-->>App: Return API instance
    App->>Adapter: Init()
    Adapter->>Backend: Connect to broker
    Backend-->>Adapter: Connection established
    Adapter-->>App: OnFrontConnected()
```

**Key technical details:**

1. **Dynamic Loading**: Applications use standard dynamic loading mechanisms (`LoadLibrary` on Windows, `dlopen` on Linux)
2. **Symbol Resolution**: The loader resolves exported functions like `CreateFtdcTraderApi()` from the adapter DLL
3. **No Static Linking**: Applications don't link against specific broker libraries at compile time
4. **Path-Based Selection**: Placing different DLL/SO files in the application directory changes the backend

**Sources:** [readme.md:1-8]()

---

## Usage Patterns

### Basic DLL Swapping Workflow

**Development to Production Deployment:**

```mermaid
graph LR
    subgraph "Development Phase"
        DEV_APP["Application Code"]
        TTS_DLL["thosttraderapi_se.dll<br/>(TTS Simulation)"]
        DEV_APP -.->|"Copy to<br/>runtime dir"| TTS_DLL
    end
    
    subgraph "Testing Phase"
        TEST_APP["Same Application Code<br/>(No Changes)"]
        CTP_SIM["thosttraderapi.dll<br/>(CTP Simulation)"]
        TEST_APP -.->|"Replace DLL"| CTP_SIM
    end
    
    subgraph "Production Phase"
        PROD_APP["Same Application Code<br/>(No Changes)"]
        CTP_PROD["thosttraderapi.dll<br/>(CTP Production)"]
        PROD_APP -.->|"Replace DLL"| CTP_PROD
    end
    
    DEV_APP ==>|"Migrate"| TEST_APP
    TEST_APP ==>|"Deploy"| PROD_APP
```

### Multi-Broker Support Strategy

Applications can support multiple brokers through configuration-driven DLL selection:

| Deployment Scenario | Configuration | DLL Files Required |
|-------------------|---------------|-------------------|
| **Futures Trading** | `broker=ctp` | `thosttraderapi.dll`, `thostmduserapi.dll` |
| **TTS Simulation** | `broker=tts` | `thosttraderapi_se.dll`, `thostmduserapi_se.dll` |
| **Stock Trading (XTP)** | `broker=xtp` | `thosttraderapi_xtp.dll`, `thostmduserapi_xtp.dll` |
| **Stock Trading (TORA)** | `broker=tora` | `thosttraderapi_tora.dll`, `thostmduserapi_tora.dll` |

### Python Integration Example

When using Python bindings, the same adapter pattern applies:

```mermaid
graph TB
    subgraph "Python Application Layer"
        PY_APP["Python Trading Script"]
        PY_MODULE["import thosttraderapi"]
    end
    
    subgraph "Python Extension Layer"
        PY_EXT["_thosttraderapi.pyd/so<br/>(SWIG Wrapper)"]
    end
    
    subgraph "Native Adapter Layer"
        ADAPTER_DLL["thosttraderapi.dll/so<br/>(Broker Adapter)"]
    end
    
    PY_APP --> PY_MODULE
    PY_MODULE --> PY_EXT
    PY_EXT --> ADAPTER_DLL
```

The Python extension (`_thosttraderapi.pyd` or `_thosttraderapi.so`) links to the underlying adapter DLL/SO. To change brokers:

1. Replace the native adapter DLL in the Python module directory
2. No Python code changes required
3. Same import statement works across all brokers

**Sources:** [ctpapi-python/readme.md:1-113](), [ctpopt-python/readme.md:1-115]()

---

## Language Binding Integration

### How Language Bindings Use Adapters

Language bindings (Python, Java, Go, etc.) build on top of the adapter layer:

```mermaid
graph TB
    subgraph "Multi-Language Applications"
        PY["Python App"]
        JAVA["Java App"]
        GO["Go App"]
        RUST["Rust App"]
    end
    
    subgraph "Language Binding Layer"
        PY_BIND["ctpapi-python<br/>(SWIG)"]
        JAVA_BIND["ctpapi-java<br/>(JNI)"]
        GO_BIND["ctpapi-go<br/>(CGO)"]
        RUST_BIND["ctpapi-rust<br/>(FFI)"]
    end
    
    subgraph "Adapter Layer (Swappable)"
        ADAPTER["thosttraderapi.dll/so<br/>(Any Broker Adapter)"]
    end
    
    PY --> PY_BIND
    JAVA --> JAVA_BIND
    GO --> GO_BIND
    RUST --> RUST_BIND
    
    PY_BIND --> ADAPTER
    JAVA_BIND --> ADAPTER
    GO_BIND --> ADAPTER
    RUST_BIND --> ADAPTER
```

**Key characteristics:**

1. **Language-Agnostic Adapters**: Adapters are C/C++ libraries that work with any language binding
2. **Same Adapter Files**: All language bindings link to the same `thosttraderapi.dll/so` files
3. **Consistent Behavior**: Swapping the adapter DLL changes the backend for all languages identically
4. **Build-Time vs Runtime**: Language bindings are built once; adapter selection happens at runtime

**Sources:** [readme.md:46-59](), [ctpapi-python/readme.md:1-113]()

---

## Adapter-Specific Considerations

### TTS Simulation Adapters

**TTS-CTPAPI** ([TTS-CTPAPI/]()) and **TTS-CTPOPT** ([TTS-CTPOPT/]()) are unique as they connect to openctp's own simulation environment:

| Feature | Description |
|---------|-------------|
| **Multi-Asset Support** | Futures, stocks, options, bonds, funds, Hong Kong stocks, US stocks |
| **Availability** | Three environments: 7×24, Standard Sim, VIP Sim |
| **Protocol** | TTS native protocol (adapted to CTPAPI) |
| **Use Case** | Development, testing, and learning without market risk |

**Sources:** [readme.md:12-14](), [readme.md:73-75]()

### Stock Options Adapters

**CTPOPT-CTPAPI** ([CTPOPT-CTPAPI/]()) and **TORA_OPT-CTPAPI** ([TORA_OPT-CTPAPI/]()) handle stock options trading:

- These adapters translate between stock options protocols and the standard CTPAPI
- Note: CTP has a separate stock options API (CTPOPT) with different method names
- These adapters make CTPOPT-based systems accessible through the futures CTPAPI interface

**Sources:** [readme.md:16](), [readme.md:24]()

### Open Source Market Data Adapters

**QQ-CTPAPI** ([QQ-CTPAPI/]()) and **SINA-CTPAPI** ([SINA-CTPAPI/]()) are special:

1. **Source Code Available**: These are the only adapters with published source code
2. **Market Data Only**: Provide market data feed, not trading functionality
3. **Learning Resource**: Developers can study these to understand adapter implementation
4. **Free Data Source**: Access market data without broker account

**Sources:** [readme.md:36-38]()

### Officially Provided Adapter

**YD-CTPAPI** ([YD-CTPAPI/]()) is noted as "易达官方提供" (officially provided by Yida):

- This adapter is maintained by the Yida broker itself
- Demonstrates third-party broker support for the CTPAPI standard
- May have different support channels than openctp-maintained adapters

**Sources:** [readme.md:28]()

---

## Compatibility Matrix

### Platform Support

| Adapter | Windows 32-bit | Windows 64-bit | Linux 64-bit | Notes |
|---------|---------------|----------------|--------------|-------|
| TTS-CTPAPI | ✓ | ✓ | ✓ | Full cross-platform |
| XTP-CTPAPI | ✓ | ✓ | ✓ | Full cross-platform |
| TORA-CTPAPI | ✓ | ✓ | ✓ | Full cross-platform |
| EMT-CTPAPI | ✓ | ✓ | ✓ | Full cross-platform |
| OST-CTPAPI | ✓ | ✓ | ✓ | Full cross-platform |
| Others | Varies | Varies | Varies | Check specific adapter |

### API Version Compatibility

The CTPAPI interface has evolved through multiple versions. Adapters must maintain compatibility:

| CTPAPI Version | CTP Production | Adapter Support |
|---------------|----------------|-----------------|
| 6.3.15 | Older production | Full support |
| 6.6.7 | Current common | Full support |
| 6.7.0 | Recent | Full support |
| 6.7.2 | Latest | Full support |

All adapters implement the same version of CTPAPI that they claim to support, ensuring consistent method signatures and data structures.

**Sources:** [ctpapi-python/readme.md:5-10](), [ctpopt-python/readme.md:5-10]()

---

## Technical Implementation Details

### Compilation and Deployment

Each adapter is compiled separately and distributed as pre-built binaries. The typical structure for an adapter build:

```
AdapterName-CTPAPI/
├── win32/
│   ├── thosttraderapi_xxx.dll
│   ├── thostmduserapi_xxx.dll
│   └── (broker native dependencies)
├── win64/
│   └── (64-bit versions)
└── lin64/
    ├── thosttraderapi_xxx.so
    ├── thostmduserapi_xxx.so
    └── (broker native dependencies)
```

### Dependency Management

Each adapter includes:

1. **CTPAPI Interface Implementation**: The adapter's code implementing `CThostFtdcTraderApi` and `CThostFtdcMdApi`
2. **Broker Native Client**: The broker's proprietary SDK (statically linked or as separate DLL/SO)
3. **Runtime Dependencies**: Standard C++ runtime, character encoding libraries

### Character Encoding Handling

Chinese market data and trading systems require careful character encoding:

- **CTPAPI Standard**: Uses GBK encoding for Chinese text fields
- **Broker Variations**: Some brokers use UTF-8, UTF-16, or other encodings
- **Adapter Responsibility**: Must convert between broker encoding and GBK
- **Boost Locale**: Many adapters use Boost locale library for conversion

**Sources:** [ctpapi-python/readme.md:23-27]()

---

## Development and Testing Workflow

### Adapter Selection for Development Phases

```mermaid
graph TB
    subgraph "Phase 1: Learning & Experimentation"
        LEARN["Use TTS-CTPAPI<br/>7x24 availability<br/>No market risk"]
    end
    
    subgraph "Phase 2: Strategy Development"
        DEV["Continue with TTS-CTPAPI<br/>Test logic and flows<br/>Multi-asset testing"]
    end
    
    subgraph "Phase 3: Market Simulation"
        SIM["Switch to CTP SimNow<br/>OR TTS Standard Sim<br/>Test in market hours"]
    end
    
    subgraph "Phase 4: Production Deployment"
        PROD_BROKER["Switch to production adapter<br/>(CTP/XTP/TORA/etc.)"]
    end
    
    LEARN --> DEV
    DEV --> SIM
    SIM --> PROD_BROKER
    
    NOTE["Same application code<br/>throughout all phases<br/><br/>Only DLL/SO changes"]
    
    LEARN -.-> NOTE
    DEV -.-> NOTE
    SIM -.-> NOTE
    PROD_BROKER -.-> NOTE
```

### Advantages of Adapter-Based Testing

1. **Risk Isolation**: Develop and test with simulation adapters before production
2. **Broker Independence**: Test logic without broker account
3. **Multi-Broker Validation**: Verify application works across different brokers
4. **Rapid Iteration**: Switch backends instantly during development
5. **Production Parity**: Simulation adapters mirror production API behavior

**Sources:** [readme.md:1-8](), [readme.md:73-75]()

---

## Summary

The openctp broker adapter system provides:

| Capability | Implementation |
|-----------|---------------|
| **Unified Interface** | All 13+ adapters implement identical CTPAPI |
| **Zero-Code Switching** | Replace DLL/SO file to change broker |
| **Multi-Market Access** | Futures, stocks, options, international markets |
| **Platform Coverage** | Windows (32/64-bit) and Linux (64-bit) |
| **Language Support** | Works with Python, Java, Go, Rust, C#, C bindings |
| **Development Workflow** | Simulation → Testing → Production with same code |

This adapter architecture is the foundation that enables openctp's write-once-run-anywhere value proposition for trading applications.

**Sources:** [readme.md:1-110]()

---

# Page: Simulation Environments

# Simulation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Overview

The openctp platform provides three TTS (Trading Test System) simulation environments that implement the standard CTPAPI interface for risk-free strategy testing and development. These environments are accessed through the `TTS-CTPAPI` and `TTS-CTPOPT` adapter implementations located in [TTS-CTPAPI]() and [TTS-CTPOPT]() directories.

The TTS system supports multi-asset trading simulation including futures, options, stocks, bonds, funds, stock options, Hong Kong stocks, and US stocks. Applications written against the standard `CThostFtdcTraderApi` and `CThostFtdcMdApi` interfaces can connect to TTS environments by linking against the TTS adapter libraries instead of production CTP libraries.

**Environment Types:**
- **7x24 Environment**: Continuous trading simulation operating 24 hours a day, 7 days a week
- **Simulation Environment**: Standard simulation operating during regular market hours
- **VIP Simulation Environment**: Enhanced simulation environment with premium features

Sources: [readme.md:1-6](), [readme.md:73-75](), [readme.md:12-14]()

## TTS System Architecture

**TTS Adapter Architecture and Environment Routing**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Trading Application"]
        TRADER_API["CThostFtdcTraderApi"]
        MD_API["CThostFtdcMdApi"]
    end
    
    subgraph "TTS-CTPAPI Adapter"
        TTS_TRADER["thosttraderapi_se.dll/so"]
        TTS_MD["thostmduserapi_se.dll/so"]
        TTS_ROUTING["Environment Router"]
    end
    
    subgraph "TTS Backend Servers"
        TTS_7x24["7x24 Frontend<br/>openctp.cn:27017"]
        TTS_SIM["Standard Sim Frontend<br/>openctp.cn:27018"]
        TTS_VIP["VIP Sim Frontend<br/>openctp.cn:27019"]
    end
    
    subgraph "TTS-CTPOPT Adapter"
        CTPOPT_TRADER["soptthosttraderapi_se.dll/so"]
        CTPOPT_MD["soptthostmduserapi_se.dll/so"]
    end
    
    subgraph "Supported Asset Classes"
        FUTURES["Futures: SHFE/DCE/CZCE/CFFEX/INE"]
        OPTIONS["Options: Commodity/Financial"]
        STOCKS["Stocks: SSE/SZSE A-shares"]
        BONDS["Bonds: Government/Corporate"]
        FUNDS["Funds: ETF/Open-end/Closed-end"]
        STOCK_OPTIONS["Stock Options: SSE/SZSE"]
        INTL["International: HK/US Stocks"]
    end
    
    APP --> TRADER_API
    APP --> MD_API
    TRADER_API --> TTS_TRADER
    MD_API --> TTS_MD
    
    TTS_TRADER --> TTS_ROUTING
    TTS_MD --> TTS_ROUTING
    
    TTS_ROUTING --> TTS_7x24
    TTS_ROUTING --> TTS_SIM
    TTS_ROUTING --> TTS_VIP
    
    TRADER_API --> CTPOPT_TRADER
    MD_API --> CTPOPT_MD
    CTPOPT_TRADER --> TTS_7x24
    CTPOPT_MD --> TTS_7x24
    
    TTS_7x24 --> FUTURES
    TTS_7x24 --> OPTIONS
    TTS_7x24 --> STOCKS
    TTS_7x24 --> BONDS
    TTS_7x24 --> FUNDS
    TTS_7x24 --> STOCK_OPTIONS
    TTS_7x24 --> INTL
```

The TTS adapters implement the standard CTPAPI interface by linking against `thosttraderapi_se.dll/so` and `thostmduserapi_se.dll/so` libraries. The `_se` suffix denotes the TTS simulation environment variant. Applications specify the target environment through the front-end address parameter in `CThostFtdcTraderApi::RegisterFront()` and `CThostFtdcMdApi::RegisterFront()` methods.

Sources: [readme.md:12-14](), [readme.md:1-6]()

## Environment Specifications

### TTS Environment Comparison

| Environment | Directory | Library Suffix | Operating Schedule | Primary Use Case | Front Address Pattern |
|-------------|-----------|----------------|-------------------|------------------|----------------------|
| **7x24** | [TTS-CTPAPI]() | `_se` | 24/7 continuous | Automated testing, multi-asset development | `tcp://openctp.cn:27017` |
| **Standard Sim** | [TTS-CTPAPI]() | `_se` | Market hours only | Realistic timing tests, day trading strategies | `tcp://openctp.cn:27018` |
| **VIP Sim** | [TTS-CTPAPI]() | `_se` | Market hours only | Enhanced features, priority access | `tcp://openctp.cn:27019` |

### Environment Selection Logic

Applications select the TTS environment by calling `RegisterFront()` with the appropriate address:

```cpp
// Connect to 7x24 environment
pTraderApi->RegisterFront("tcp://openctp.cn:27017");

// Connect to standard simulation environment
pTraderApi->RegisterFront("tcp://openctp.cn:27018");

// Connect to VIP simulation environment
pTraderApi->RegisterFront("tcp://openctp.cn:27019");
```

The same application binary can switch between environments by changing only the front address parameter, enabling seamless progression from development (7x24) to integration testing (standard) to production validation (VIP).

Sources: [readme.md:73-75](), [readme.md:12-14]()

## TTS-CTPAPI Adapter Implementation

**TTS-CTPAPI Interface Layer**

```mermaid
graph TB
    subgraph "CTPAPI Standard Interface"
        CThostFtdcTraderApi["CThostFtdcTraderApi<br/>CreateFtdcTraderApi()<br/>RegisterFront()<br/>Init()<br/>ReqUserLogin()"]
        CThostFtdcMdApi["CThostFtdcMdApi<br/>CreateFtdcMdApi()<br/>RegisterFront()<br/>SubscribeMarketData()"]
        CThostFtdcTraderSpi["CThostFtdcTraderSpi<br/>OnFrontConnected()<br/>OnRspUserLogin()<br/>OnRtnOrder()<br/>OnRtnTrade()"]
        CThostFtdcMdSpi["CThostFtdcMdSpi<br/>OnRspSubMarketData()<br/>OnRtnDepthMarketData()"]
    end
    
    subgraph "TTS-CTPAPI Adapter Libraries"
        TTS_TRADER_LIB["thosttraderapi_se.dll/so<br/>TTS-CTPAPI/"]
        TTS_MD_LIB["thostmduserapi_se.dll/so<br/>TTS-CTPAPI/"]
    end
    
    subgraph "TTS Backend Protocol"
        TTS_PROTOCOL["TTS Protocol Handler<br/>FTD Message Format"]
        TTS_CONNECTION["Connection Manager<br/>TCP Socket Pool"]
        TTS_ENCODER["Message Encoder/Decoder<br/>Binary Serialization"]
    end
    
    CThostFtdcTraderApi --> TTS_TRADER_LIB
    CThostFtdcMdApi --> TTS_MD_LIB
    TTS_TRADER_LIB --> CThostFtdcTraderSpi
    TTS_MD_LIB --> CThostFtdcMdSpi
    
    TTS_TRADER_LIB --> TTS_PROTOCOL
    TTS_MD_LIB --> TTS_PROTOCOL
    TTS_PROTOCOL --> TTS_CONNECTION
    TTS_CONNECTION --> TTS_ENCODER
```

The TTS-CTPAPI adapter libraries (`thosttraderapi_se.dll/so` and `thostmduserapi_se.dll/so`) implement all methods defined in the standard CTPAPI interface. Applications call `CThostFtdcTraderApi::CreateFtdcTraderApi()` which instantiates the TTS adapter implementation instead of the production CTP implementation. The adapter translates CTPAPI method calls into TTS backend protocol messages.

Sources: [readme.md:12]()

## TTS-CTPOPT Adapter Implementation

**TTS-CTPOPT Interface Layer**

```mermaid
graph TB
    subgraph "CTP Stock Options API"
        CTPOPT_TRADER["CThostFtdcTraderApi<br/>Stock Options Methods"]
        CTPOPT_MD["CThostFtdcMdApi<br/>Options Market Data"]
        CTPOPT_TRADER_SPI["CThostFtdcTraderSpi<br/>Options-specific Callbacks"]
        CTPOPT_MD_SPI["CThostFtdcMdSpi<br/>Options Quote Callbacks"]
    end
    
    subgraph "TTS-CTPOPT Adapter Libraries"
        CTPOPT_TRADER_LIB["soptthosttraderapi_se.dll/so<br/>TTS-CTPOPT/"]
        CTPOPT_MD_LIB["soptthostmduserapi_se.dll/so<br/>TTS-CTPOPT/"]
    end
    
    subgraph "TTS Backend"
        OPTIONS_PROTOCOL["Options Protocol Handler"]
        EXERCISE_MANAGER["Exercise/Assignment Manager"]
        MARGIN_CALC["Options Margin Calculator"]
    end
    
    CTPOPT_TRADER --> CTPOPT_TRADER_LIB
    CTPOPT_MD --> CTPOPT_MD_LIB
    CTPOPT_TRADER_LIB --> CTPOPT_TRADER_SPI
    CTPOPT_MD_LIB --> CTPOPT_MD_SPI
    
    CTPOPT_TRADER_LIB --> OPTIONS_PROTOCOL
    CTPOPT_MD_LIB --> OPTIONS_PROTOCOL
    OPTIONS_PROTOCOL --> EXERCISE_MANAGER
    OPTIONS_PROTOCOL --> MARGIN_CALC
```

The TTS-CTPOPT adapter provides stock options trading capabilities through libraries prefixed with `sopt` (stock options). The `soptthosttraderapi_se.dll/so` and `soptthostmduserapi_se.dll/so` libraries implement the CTP stock options API interface, enabling applications to trade SSE and SZSE stock options through the TTS simulation environment.

Sources: [readme.md:14]()

## Multi-Asset Support

### Supported Instrument Types

The TTS system supports eight asset classes across domestic and international markets:

| Asset Class | Exchange | Instrument Types | Trading Mechanism |
|-------------|----------|------------------|-------------------|
| **Futures** | SHFE, DCE, CZCE, CFFEX, INE | Commodity futures, financial futures, treasury futures | T+0, margin trading |
| **Options** | SHFE, DCE, CZCE, CFFEX | Commodity options, financial options | American/European exercise |
| **Stocks** | SSE, SZSE | A-shares, B-shares, ETFs, REITs | T+1 settlement |
| **Bonds** | SSE, SZSE | Government bonds, corporate bonds, convertible bonds | T+0/T+1 settlement |
| **Funds** | SSE, SZSE | ETFs, LOFs, closed-end funds, open-end funds | Varies by type |
| **Stock Options** | SSE, SZSE | Individual equity options, ETF options | European exercise |
| **Hong Kong Stocks** | HKEX | Main Board, GEM | T+2 settlement |
| **US Stocks** | NYSE, NASDAQ | Common stocks, ADRs | T+2 settlement |

### Asset Class Implementation

The TTS backend implements distinct matching engines and settlement logic for each asset class:

- **Futures/Options**: Continuous matching with margin requirements and position limits
- **Stocks**: Price limit enforcement and T+1 settlement simulation
- **Bonds**: Accrued interest calculation and settlement price handling
- **Funds**: NAV-based pricing and subscription/redemption processing
- **Stock Options**: Intrinsic value calculation and margin requirement updates
- **International**: Foreign exchange rate simulation and cross-border settlement

Applications query available instruments using `CThostFtdcTraderApi::ReqQryInstrument()` which returns instrument details including product type, exchange, contract multiplier, and trading parameters.

Sources: [readme.md:1-6]()

## Client Application Integration

**TTS Environment Access via OpenCTP Tools**

```mermaid
graph TB
    subgraph "GUI Clients"
        TickTrader["TickTrader<br/>widgets/TickTrader"]
        TickTraderMini["TickTraderMini<br/>widgets/TickTraderMini"]
    end
    
    subgraph "CLI Clients"
        ViTrader["ViTrader<br/>widgets/ViTrader"]
        ctpcommand["ctpcommand<br/>demo/ctpcommand"]
        ctpoptcommand["ctpoptcommand<br/>demo/ctpoptcommand"]
    end
    
    subgraph "Diagnostic Tools"
        ctpping["ctpping<br/>demo/ctpping"]
        prices["prices<br/>demo/prices"]
        ctpdump["ctpdump<br/>tools/ctpdump"]
    end
    
    subgraph "Language Bindings"
        PYTHON["openctp-ctp<br/>ctpapi-python"]
        JAVA["ctpapi-java"]
        GO["ctpapi-go"]
        RUST["ctpapi-rust"]
        CSHARP["ctpapi-csharp"]
    end
    
    subgraph "TTS Adapter Layer"
        TTS_CTPAPI["TTS-CTPAPI<br/>thosttraderapi_se.dll/so"]
        TTS_CTPOPT["TTS-CTPOPT<br/>soptthosttraderapi_se.dll/so"]
    end
    
    subgraph "TTS Environments"
        ENV_7x24["7x24: openctp.cn:27017"]
        ENV_SIM["Sim: openctp.cn:27018"]
        ENV_VIP["VIP: openctp.cn:27019"]
    end
    
    TickTrader --> TTS_CTPAPI
    TickTraderMini --> TTS_CTPAPI
    ViTrader --> TTS_CTPAPI
    ctpcommand --> TTS_CTPAPI
    ctpoptcommand --> TTS_CTPOPT
    ctpping --> TTS_CTPAPI
    prices --> TTS_CTPAPI
    ctpdump --> TTS_CTPAPI
    
    PYTHON --> TTS_CTPAPI
    JAVA --> TTS_CTPAPI
    GO --> TTS_CTPAPI
    RUST --> TTS_CTPAPI
    CSHARP --> TTS_CTPAPI
    
    PYTHON --> TTS_CTPOPT
    
    TTS_CTPAPI --> ENV_7x24
    TTS_CTPAPI --> ENV_SIM
    TTS_CTPAPI --> ENV_VIP
    
    TTS_CTPOPT --> ENV_7x24
    TTS_CTPOPT --> ENV_SIM
    TTS_CTPOPT --> ENV_VIP
```

All openctp client applications and language bindings access TTS environments through the TTS-CTPAPI adapter layer. Applications use standard CTPAPI method calls; the adapter implementation handles environment-specific protocol translation and routing.

Sources: [readme.md:5-6](), [readme.md:46-58]()

## Development Workflow

### Testing Progression

The three TTS environments support a structured testing workflow:

| Phase | Environment | Purpose | Configuration Change |
|-------|-------------|---------|---------------------|
| **Development** | 7x24 | Continuous testing without time constraints | `RegisterFront("tcp://openctp.cn:27017")` |
| **Integration** | Standard Sim | Market timing validation, settlement testing | `RegisterFront("tcp://openctp.cn:27018")` |
| **Pre-Production** | VIP Sim | Performance validation, load testing | `RegisterFront("tcp://openctp.cn:27019")` |
| **Production** | CTP | Live trading | Replace `thosttraderapi_se.dll` with `thosttraderapi.dll` |

### Library Swapping Strategy

Applications transition from simulation to production by replacing the adapter library:

**Simulation Configuration:**
```
thosttraderapi_se.dll/so  (TTS-CTPAPI adapter)
thostmduserapi_se.dll/so
```

**Production Configuration:**
```
thosttraderapi.dll/so     (Production CTP library)
thostmduserapi.dll/so
```

The application code remains identical; only the linked library changes. This enables comprehensive simulation testing with confidence that production behavior will match simulation behavior.

Sources: [readme.md:12-14]()

## Technical Implementation Details

### Directory Structure

The simulation environment components are organized within the OpenCTP repository structure:

- `ctp2TTS/`: Contains the main CTPAPI-compatible interface implementation
- `ctpopt2TTS/`: Contains the stock options API-compatible interface implementation
- `demo/`: Includes demonstration applications and examples
- `tools/`: Contains utilities for testing and monitoring the simulation environment

### Configuration and Setup

The simulation environment requires minimal configuration and provides multiple access methods:

- **Direct API Access**: Applications can connect directly using standard CTPAPI calls
- **Tool-based Access**: Use provided tools like `ctpping` for connection testing
- **Language Bindings**: Access through various language-specific interfaces

Sources: [readme.md:8-33]()

## Comparison with Production Systems

The OpenCTP simulation environment is designed to closely mirror production trading systems while providing a safe testing environment:

| Feature | OpenCTP Simulation | Production CTP |
|---------|-------------------|----------------|
| **API Compatibility** | Full CTPAPI compatibility | Native CTPAPI |
| **Market Coverage** | Comprehensive simulation | Live markets only |
| **Operating Hours** | Flexible (7x24 available) | Market hours only |
| **Risk Management** | Simulated risk controls | Real risk controls |
| **Settlement** | Simulated settlement | Real settlement |
| **Market Data** | Simulated quotes | Live market data |

This design allows developers to test their applications thoroughly before deploying to production environments while maintaining confidence that their code will work correctly with real trading systems.

Sources: [readme.md:2](), [readme.md:37]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This section provides an overview of how openctp extends the CTPAPI standard interface beyond C++ to support multiple programming languages. The language bindings allow developers to use the CTPAPI in Python, Java, Go, Rust, C#, and C, making the trading platform accessible to diverse developer communities without requiring C++ expertise.

For detailed Python implementation specifics, see [Python Bindings](#3.1). For information about the SWIG-based build system and compilation process, see [Build System and Compilation](#3.2). For other language implementations, see [Other Language Bindings](#3.3). For the underlying CTPAPI interface that these bindings wrap, see [CTPAPI Standard Interface](#2.1).

---

## Language Bindings Architecture

The language bindings layer sits between the native CTPAPI C++ interface and user applications, providing language-specific wrappers that maintain the same API structure across all supported languages. This approach ensures consistency while leveraging language-specific idioms and features.

```mermaid
graph TB
    subgraph "Native CTPAPI Layer"
        TRADER_H["ThostFtdcTraderApi.h<br/>CThostFtdcTraderApi<br/>CThostFtdcTraderSpi"]
        MD_H["ThostFtdcMdApi.h<br/>CThostFtdcMdApi<br/>CThostFtdcMdSpi"]
        TRADER_LIB["thosttraderapi.dll/so"]
        MD_LIB["thostmduserapi.dll/so"]
    end
    
    subgraph "Wrapper Generation Layer"
        SWIG["SWIG Interface Generator"]
        BOOST["Boost.Locale<br/>Character Encoding"]
        CMAKE["CMake Build System"]
    end
    
    subgraph "Language-Specific Bindings"
        PY_PKG["Python Packages<br/>openctp-ctp<br/>openctp-ctpopt"]
        JAVA_PKG["Java Package<br/>ctpapi-java"]
        GO_PKG["Go Package<br/>ctpapi-go"]
        RUST_PKG["Rust Package<br/>ctpapi-rust"]
        CS_PKG["C# Package<br/>ctpapi-csharp"]
        C_PKG["C Package<br/>ctpapi-c"]
    end
    
    subgraph "User Applications"
        PY_APP["Python Trading Apps"]
        JAVA_APP["Java Trading Apps"]
        GO_APP["Go Trading Apps"]
        OTHER_APP["Rust/C#/C Apps"]
    end
    
    TRADER_H --> SWIG
    MD_H --> SWIG
    CMAKE --> SWIG
    BOOST --> SWIG
    
    SWIG --> PY_PKG
    SWIG -.-> JAVA_PKG
    SWIG -.-> GO_PKG
    SWIG -.-> RUST_PKG
    SWIG -.-> CS_PKG
    SWIG -.-> C_PKG
    
    TRADER_LIB --> PY_PKG
    MD_LIB --> PY_PKG
    TRADER_LIB -.-> JAVA_PKG
    TRADER_LIB -.-> GO_PKG
    
    PY_PKG --> PY_APP
    JAVA_PKG --> JAVA_APP
    GO_PKG --> GO_APP
    RUST_PKG --> OTHER_APP
    CS_PKG --> OTHER_APP
    C_PKG --> OTHER_APP
```

**Architecture Overview**: Language bindings are generated from the native C++ CTPAPI headers using SWIG (Simplified Wrapper and Interface Generator). The wrapper generation layer handles three critical tasks:

1. **Interface Translation**: SWIG parses C++ headers and generates language-specific wrapper code that exposes C++ classes, methods, and callbacks in the target language
2. **Character Encoding**: Boost.Locale handles conversion between C++ narrow strings (GB2312/GBK) and language-specific string types (UTF-8 for Python, UTF-16 for Java/C#)
3. **Build Orchestration**: CMake configures the compilation process for different platforms (Windows/Linux) and architectures (32-bit/64-bit)

The generated bindings link against the native CTPAPI libraries (`thosttraderapi.dll/so` and `thostmduserapi.dll/so`) at runtime, meaning the same DLL swapping mechanism that enables multi-broker support works transparently through the language bindings.

**Sources:** [readme.md:46-58](), [ctpapi-python/readme.md:1-108](), [ctpopt-python/readme.md:1-114]()

---

## Available Language Bindings

The following table summarizes the language bindings available in the openctp ecosystem:

| Language | Package Name | Repository | Distribution Method | Primary Use Cases |
|----------|-------------|------------|---------------------|-------------------|
| Python | `openctp-ctp`<br/>`openctp-ctpopt` | [ctpapi-python](https://github.com/openctp/openctp-ctp-python)<br/>[ctpopt-python](https://github.com/openctp/openctp-ctpopt-python) | PyPI, Direct Download | Strategy development, rapid prototyping, data analysis |
| Java | `ctpapi-java` | ctpapi-java/ | Direct Download | Enterprise applications, Android trading apps |
| Go | `ctpapi-go` | ctpapi-go/ | Direct Download | High-performance services, microservices architecture |
| Rust | `ctpapi-rust` | ctpapi-rust/ | Direct Download | Systems programming, performance-critical applications |
| C# | `ctpapi-csharp` | ctpapi-csharp/ | Direct Download | Windows desktop applications, .NET ecosystem |
| C | `ctpapi-c` | ctpapi-c/ | Direct Download | Legacy system integration, embedded systems |

**Version Support:**
- **CTPAPI Python bindings** support versions 6.3.15 through 6.7.2
- **CTPOPT Python bindings** support versions 3.5.8 through 3.7.0
- Other language bindings follow similar version compatibility

**Sources:** [readme.md:46-58](), [ctpapi-python/readme.md:5-15](), [ctpopt-python/readme.md:5-15]()

---

## Python Bindings: Primary Distribution Channel

Python bindings are the most mature and widely used language interface in the openctp ecosystem, available through two distinct packages:

### Package Structure

```mermaid
graph LR
    subgraph "openctp-ctp Package"
        CTP_PY["thosttraderapi.py<br/>thostmduserapi.py"]
        CTP_EXT["_thosttraderapi.pyd/so<br/>_thostmduserapi.pyd/so"]
        CTP_DLL["thosttraderapi.dll/so<br/>thostmduserapi.dll/so"]
    end
    
    subgraph "openctp-ctpopt Package"
        OPT_PY["soptthosttraderapi.py<br/>soptthostmduserapi.py"]
        OPT_EXT["_soptthosttraderapi.pyd/so<br/>_soptthostmduserapi.pyd/so"]
        OPT_DLL["soptthosttraderapi.dll/so<br/>soptthostmduserapi.dll/so"]
    end
    
    subgraph "User Python Code"
        USER["import thosttraderapi<br/>import thostmduserapi<br/>import soptthosttraderapi"]
    end
    
    USER --> CTP_PY
    USER --> OPT_PY
    CTP_PY --> CTP_EXT
    CTP_EXT --> CTP_DLL
    OPT_PY --> OPT_EXT
    OPT_EXT --> OPT_DLL
```

**Package Components**:

1. **Python Interface Modules** (`.py` files): Auto-generated by SWIG, these provide Pythonic class definitions and method signatures. For example, `CThostFtdcTraderApi` and `CThostFtdcTraderSpi` classes with all their methods.

2. **Native Extension Modules** (`.pyd` on Windows, `.so` on Linux): Compiled C++ code that bridges Python and the native CTPAPI. These are prefixed with underscore (e.g., `_thosttraderapi.pyd`).

3. **Native CTPAPI Libraries**: The underlying DLLs/SOs that implement the actual trading protocol. These can be swapped to connect to different brokers while keeping Python code unchanged.

**Installation Methods**:

```bash
# Install CTPAPI Python bindings via pip
pip install openctp-ctp==6.3.15.* -i https://pypi.tuna.tsinghua.edu.cn/simple

# Install CTP Stock Options Python bindings via pip
pip install openctp-ctpopt==3.7.0.* -i https://pypi.tuna.tsinghua.edu.cn/simple
```

Alternatively, pre-built packages are available for direct download at [http://openctp.cn/CTPAPI-Python.html](http://openctp.cn/CTPAPI-Python.html).

**Sources:** [ctpapi-python/readme.md:1-16](), [ctpopt-python/readme.md:1-16](), [readme.md:46-48]()

---

## Build System Architecture

All language bindings share a common build architecture based on SWIG and CMake. The build process transforms C++ headers into language-specific wrapper code, compiles it with the necessary dependencies, and produces distributable packages.

```mermaid
graph TB
    subgraph "Input Artifacts"
        HEADERS["CTPAPI Headers<br/>ThostFtdcTraderApi.h<br/>ThostFtdcMdApi.h<br/>ThostFtdcUserApiStruct.h"]
        SWIG_I["SWIG Interface Files<br/>thosttraderapi.i<br/>thostmduserapi.i"]
    end
    
    subgraph "Build Configuration"
        CMAKE_LISTS["CMakeLists.txt"]
        ENV_VARS["Environment Variables<br/>BOOST_INCLUDE<br/>BOOST_LIB<br/>PYTHON_INCLUDE<br/>PYTHON_LIB"]
    end
    
    subgraph "Generation Phase"
        SWIG_GEN["swig -python -c++"]
        WRAPPER_CXX["Generated Wrapper<br/>thosttraderapi_wrap.cxx<br/>thostmduserapi_wrap.cxx"]
        INTERFACE_PY["Generated Python<br/>thosttraderapi.py<br/>thostmduserapi.py"]
    end
    
    subgraph "Compilation Phase"
        CPP_COMPILE["C++ Compiler<br/>MSVC/GCC/Clang"]
        BOOST_LINK["Link Boost.Locale<br/>Character Encoding"]
        CTPAPI_LINK["Link CTPAPI<br/>thosttraderapi.dll/so"]
    end
    
    subgraph "Output Artifacts"
        EXTENSION["Native Extension<br/>_thosttraderapi.pyd/so<br/>_thostmduserapi.pyd/so"]
        PACKAGE["Python Package<br/>openctp-ctp<br/>openctp-ctpopt"]
    end
    
    HEADERS --> SWIG_I
    SWIG_I --> SWIG_GEN
    CMAKE_LISTS --> SWIG_GEN
    ENV_VARS --> CMAKE_LISTS
    
    SWIG_GEN --> WRAPPER_CXX
    SWIG_GEN --> INTERFACE_PY
    
    WRAPPER_CXX --> CPP_COMPILE
    BOOST_LINK --> CPP_COMPILE
    CTPAPI_LINK --> CPP_COMPILE
    
    CPP_COMPILE --> EXTENSION
    EXTENSION --> PACKAGE
    INTERFACE_PY --> PACKAGE
```

**Build Dependencies**:

The build system requires several components to be installed and configured:

1. **SWIG** (3.0+): Parses C++ headers and generates wrapper code
2. **Boost Libraries**: Specifically `boost::locale` for GB2312/GBK to UTF-8 conversion (critical for Chinese market data)
3. **CMake** (3.0+): Cross-platform build configuration
4. **C++ Compiler**: Visual Studio (Windows), GCC/Clang (Linux)
5. **Target Language SDK**: Python development headers, Java JDK, Go toolchain, etc.

**Environment Setup**: The build process relies on environment variables to locate dependencies:

- `BOOST_INCLUDE`: Path to Boost headers (e.g., `E:\boost_1_73_0`)
- `BOOST_LIB`: Path to Boost libraries (e.g., `E:\boost_1_73_0\stage\lib`)
- `PYTHON_INCLUDE`: Path to Python headers (e.g., `C:\Program Files\Python312\include`)
- `PYTHON_LIB`: Path to Python libraries (e.g., `C:\Program Files\Python312\libs`)

**Sources:** [ctpapi-python/readme.md:19-27](), [ctpopt-python/readme.md:19-27]()

---

## Character Encoding Handling

A critical function of the language bindings is handling character encoding conversions. CTPAPI uses GB2312/GBK encoding for Chinese text (contract names, error messages, etc.), while modern programming languages typically use UTF-8 (Python 3, Go) or UTF-16 (Java, C#). The Boost.Locale library performs these conversions transparently within the wrapper layer.

```mermaid
graph LR
    subgraph "CTPAPI Native"
        CTP_STR["GB2312/GBK Strings<br/>合约名称: rb2501<br/>错误信息"]
    end
    
    subgraph "Wrapper Layer"
        BOOST["Boost.Locale<br/>Character Conversion"]
    end
    
    subgraph "Language Runtime"
        PY_STR["Python UTF-8<br/>str objects"]
        JAVA_STR["Java UTF-16<br/>String objects"]
        GO_STR["Go UTF-8<br/>string type"]
    end
    
    CTP_STR --> BOOST
    BOOST --> PY_STR
    BOOST --> JAVA_STR
    BOOST --> GO_STR
    
    PY_STR --> BOOST
    JAVA_STR --> BOOST
    GO_STR --> BOOST
    BOOST --> CTP_STR
```

**Encoding Flow**:
- **Inbound**: CTPAPI callbacks deliver GB2312/GBK → Boost converts to UTF-8/UTF-16 → Language-specific strings
- **Outbound**: Language strings → Boost converts to GB2312/GBK → CTPAPI request fields

This automatic conversion ensures that Python/Java/Go developers can work with native string types without manual encoding/decoding logic, while maintaining compatibility with the Chinese financial market infrastructure.

**Sources:** [ctpapi-python/readme.md:25](), [ctpopt-python/readme.md:25]()

---

## Distribution and Deployment

Language bindings are distributed through multiple channels to accommodate different user preferences and network environments:

### Distribution Channels

| Channel | Languages | Advantages | Use Cases |
|---------|-----------|------------|-----------|
| **PyPI** | Python | Standard Python packaging, dependency management | Production deployments, automated builds |
| **Direct Download** | All languages | No firewall issues, specific version control | Corporate environments, air-gapped systems |
| **Source Build** | All languages | Customization, debugging, latest features | Development, troubleshooting |

### Deployment Models

**Model 1: Package Installation (Python)**
```
User System
├── Python Interpreter
├── openctp-ctp package (from pip)
│   ├── thosttraderapi.py
│   ├── _thosttraderapi.pyd/so
│   └── thosttraderapi.dll/so (production CTP)
└── user_strategy.py
```

**Model 2: DLL Swapping for Multi-Broker Support**
```
User System
├── Python Interpreter
├── openctp-ctp package
│   ├── thosttraderapi.py
│   ├── _thosttraderapi.pyd/so
│   └── thosttraderapi_se.dll/so (TTS simulation) ← Swapped DLL
└── user_strategy.py (unchanged code)
```

The key architectural feature is that the Python code (`user_strategy.py`) remains identical when switching between brokers—only the underlying native library (`thosttraderapi.dll/so`) is replaced. This is possible because all broker adapters implement the same CTPAPI interface.

**Sources:** [ctpapi-python/readme.md:5-15](), [readme.md:5]()

---

## Cross-Language API Consistency

All language bindings maintain consistent API structure and naming conventions, enabling knowledge transfer between languages:

| C++ Class/Method | Python | Java | Go | Notes |
|------------------|--------|------|-----|-------|
| `CThostFtdcTraderApi` | `CThostFtdcTraderApi` | `CThostFtdcTraderApi` | `CThostFtdcTraderApi` | Trading API class |
| `CThostFtdcTraderSpi` | `CThostFtdcTraderSpi` | `CThostFtdcTraderSpi` | `CThostFtdcTraderSpi` | Callback interface |
| `ReqUserLogin()` | `ReqUserLogin()` | `ReqUserLogin()` | `ReqUserLogin()` | Login method |
| `OnRspUserLogin()` | `OnRspUserLogin()` | `OnRspUserLogin()` | `OnRspUserLogin()` | Login callback |
| `CThostFtdcInputOrderField` | `CThostFtdcInputOrderField` | `CThostFtdcInputOrderField` | `CThostFtdcInputOrderField` | Order input structure |

This consistency means:
- **Documentation is portable**: CTPAPI documentation written for C++ applies to all languages
- **Code translation is straightforward**: Examples can be translated between languages with minimal changes
- **Developer mobility**: Developers can switch languages without relearning the API

**Sources:** [ctpapi-python/readme.md:1-2](), [ctpopt-python/readme.md:1-2]()

---

## Relationship to Other Components

The language bindings integrate with other openctp components:

- **Client Applications** ([TickTrader](#4.1), [ViTrader](#4.2)): Python bindings power the GUI and CLI clients
- **Development Tools** ([ctpcommand](#5.1), [prices](#5.2)): Built using the Python bindings
- **Broker Adapters** ([Broker Adapters and Compatibility Layer](#2.2)): Language bindings provide access to all 13+ broker adapters through the same code interface
- **Build System** ([Build System and Compilation](#3.2)): Detailed build instructions for self-compilation

For specific implementation details of the Python bindings, including code examples and usage patterns, see [Python Bindings](#3.1). For information about building bindings from source, including environment setup and compilation commands, see [Build System and Compilation](#3.2). For brief overviews of Java, Go, Rust, C#, and C bindings, see [Other Language Bindings](#3.3).

**Sources:** [readme.md:1-110]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



This page documents the Python language bindings for the CTPAPI interface. The Python bindings enable Python developers to access the complete CTPAPI functionality through two packages: `openctp-ctp` for futures trading and `openctp-ctpopt` for stock options trading. These bindings are generated using SWIG (Simplified Wrapper and Interface Generator) and provide a Pythonic interface to the underlying C++ CTPAPI.

For information about building the bindings from source, see [Build System and Compilation](#3.2). For other language bindings (Java, Go, Rust, etc.), see [Other Language Bindings](#3.3).

---

## Package Overview

The Python bindings are distributed as two separate PyPI packages, each corresponding to a different trading API:

| Package | Purpose | API Coverage | Version Range |
|---------|---------|--------------|---------------|
| `openctp-ctp` | Futures trading via CTPAPI | CThostFtdcTraderApi, CThostFtdcMdApi | 6.3.15 - 6.7.2 |
| `openctp-ctpopt` | Stock options trading | Stock options API variants | 3.5.8 - 3.7.0 |

Both packages provide identical Python interfaces but connect to different backend systems and support different instrument types.

**Sources:** [readme.md:1-5](), [ctpapi-python/readme.md:1-15](), [ctpopt-python/readme.md:1-15]()

---

## Installation Methods

### Pip Install (Recommended)

The simplest installation method uses pip with a version-specific package name:

```bash
# Install CTPAPI for futures trading
pip install openctp-ctp==6.3.15.* -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host=pypi.tuna.tsinghua.edu.cn

# Install CTPOPT for stock options trading
pip install openctp-ctpopt==3.7.0.* -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host=pypi.tuna.tsinghua.edu.cn
```

The version number (e.g., `6.3.15.*`) corresponds to the underlying CTPAPI version. The wildcard allows pip to fetch the latest Python binding build for that API version.

### Direct Download

Pre-compiled binaries are available for direct download from [openctp.cn](http://openctp.cn/CTPAPI-Python.html). This method is useful when pip access is restricted or for specific deployment scenarios.

**Sources:** [ctpapi-python/readme.md:8-15](), [ctpopt-python/readme.md:8-15]()

---

## Architecture and Module Structure

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Application Layer"
        APP["Python Trading Application"]
        USER_CODE["User Strategy Code"]
    end
    
    subgraph "Python Binding Layer (openctp-ctp or openctp-ctpopt)"
        PY_TRADER["thosttraderapi.py<br/>(or soptthosttraderapi.py)"]
        PY_MD["thostmduserapi.py<br/>(or soptthostmduserapi.py)"]
        
        EXT_TRADER["_thosttraderapi.pyd/so<br/>Native Extension Module"]
        EXT_MD["_thostmduserapi.pyd/so<br/>Native Extension Module"]
    end
    
    subgraph "C++ Wrapper Layer (SWIG Generated)"
        WRAP_TRADER["thosttraderapi_wrap.cxx<br/>C++ Wrapper Code"]
        WRAP_MD["thostmduserapi_wrap.cxx<br/>C++ Wrapper Code"]
        BOOST["Boost.Locale<br/>Character Encoding"]
    end
    
    subgraph "Native CTPAPI Layer"
        TRADER_DLL["thosttraderapi.dll/so<br/>Trading API"]
        MD_DLL["thostmduserapi.dll/so<br/>Market Data API"]
    end
    
    APP --> PY_TRADER
    APP --> PY_MD
    USER_CODE --> PY_TRADER
    USER_CODE --> PY_MD
    
    PY_TRADER --> EXT_TRADER
    PY_MD --> EXT_MD
    
    EXT_TRADER --> WRAP_TRADER
    EXT_MD --> WRAP_MD
    
    WRAP_TRADER --> BOOST
    WRAP_MD --> BOOST
    WRAP_TRADER --> TRADER_DLL
    WRAP_MD --> MD_DLL
```

**Diagram: Python Binding Layer Architecture**

The architecture consists of four distinct layers:

1. **Python Application Layer**: User code written in Python
2. **Python Binding Layer**: Pure Python interface modules (`.py` files) and native extension modules (`.pyd`/`.so` files)
3. **C++ Wrapper Layer**: SWIG-generated C++ code that bridges Python and C++, plus Boost.Locale for character encoding
4. **Native CTPAPI Layer**: The original CTPAPI shared libraries

**Sources:** [ctpapi-python/readme.md:17-28](), [ctpopt-python/readme.md:17-28]()

---

## Generated Module Components

Each Python binding package consists of four primary components per API (trading and market data):

### Trading API Components

| Component | Type | Purpose |
|-----------|------|---------|
| `thosttraderapi.py` | Pure Python | Python interface definitions, class wrappers |
| `_thosttraderapi.pyd` (Windows) or `_thosttraderapi.so` (Linux) | Native Extension | Compiled SWIG wrapper + C++ glue code |
| `thosttraderapi.dll` (Windows) or `thosttraderapi.so` (Linux) | Native Library | Original CTPAPI trading library |

### Market Data API Components

| Component | Type | Purpose |
|-----------|------|---------|
| `thostmduserapi.py` | Pure Python | Python interface definitions, class wrappers |
| `_thostmduserapi.pyd` (Windows) or `_thostmduserapi.so` (Linux) | Native Extension | Compiled SWIG wrapper + C++ glue code |
| `thostmduserapi.dll` (Windows) or `thostmduserapi.so` (Linux) | Native Library | Original CTPAPI market data library |

For the stock options API (`openctp-ctpopt`), the naming convention uses `soptthosttraderapi` and `soptthostmduserapi` prefixes instead.

**Sources:** [ctpapi-python/readme.md:31-36](), [ctpopt-python/readme.md:31-36]()

---

## Python Class Mapping

### API and SPI Class Structure

```mermaid
graph LR
    subgraph "C++ CTPAPI Classes"
        CPP_TRADER_API["CThostFtdcTraderApi<br/>(C++ Abstract Class)"]
        CPP_TRADER_SPI["CThostFtdcTraderSpi<br/>(C++ Callback Interface)"]
        CPP_MD_API["CThostFtdcMdApi<br/>(C++ Abstract Class)"]
        CPP_MD_SPI["CThostFtdcMdSpi<br/>(C++ Callback Interface)"]
    end
    
    subgraph "Python Wrapper Classes"
        PY_TRADER_API["CThostFtdcTraderApi<br/>(Python Wrapper)"]
        PY_TRADER_SPI["CThostFtdcTraderSpi<br/>(Python Base Class)"]
        PY_MD_API["CThostFtdcMdApi<br/>(Python Wrapper)"]
        PY_MD_SPI["CThostFtdcMdSpi<br/>(Python Base Class)"]
    end
    
    subgraph "User Python Code"
        USER_TRADER_SPI["MyTraderSpi<br/>(User Implementation)"]
        USER_MD_SPI["MyMdSpi<br/>(User Implementation)"]
    end
    
    CPP_TRADER_API -.->|"SWIG wraps"| PY_TRADER_API
    CPP_TRADER_SPI -.->|"SWIG wraps"| PY_TRADER_SPI
    CPP_MD_API -.->|"SWIG wraps"| PY_MD_API
    CPP_MD_SPI -.->|"SWIG wraps"| PY_MD_SPI
    
    PY_TRADER_SPI -.->|"User inherits"| USER_TRADER_SPI
    PY_MD_SPI -.->|"User inherits"| USER_MD_SPI
    
    PY_TRADER_API -->|"RegisterSpi()"| USER_TRADER_SPI
    PY_MD_API -->|"RegisterSpi()"| USER_MD_SPI
```

**Diagram: C++ to Python Class Mapping**

The SWIG wrapper preserves the original CTPAPI class hierarchy:

- **API Classes** (`CThostFtdcTraderApi`, `CThostFtdcMdApi`): Wrapped as Python classes with identical method names
- **SPI Classes** (`CThostFtdcTraderSpi`, `CThostFtdcMdSpi`): Exposed as Python base classes that users inherit from
- **Structure Types**: All C++ structs (e.g., `CThostFtdcReqUserLoginField`) are wrapped as Python classes with direct attribute access

**Sources:** [ctpapi-python/readme.md:92-94](), [ctpopt-python/readme.md:92-94]()

---

## Character Encoding Handling

### Encoding Conversion Flow

```mermaid
graph LR
    PYTHON["Python Strings<br/>(Unicode/UTF-8)"]
    BOOST["Boost.Locale<br/>Encoding Converter"]
    CTPAPI["CTPAPI<br/>(GBK Encoded)"]
    
    PYTHON -->|"Outbound:<br/>UTF-8 → GBK"| BOOST
    BOOST --> CTPAPI
    
    CTPAPI -->|"Inbound:<br/>GBK → UTF-8"| BOOST
    BOOST --> PYTHON
```

**Diagram: Character Encoding Conversion**

Chinese financial systems predominantly use GBK character encoding, while Python 3 uses Unicode (UTF-8) strings. The Python bindings use **Boost.Locale** to automatically convert between encodings:

- **Outbound**: Python UTF-8 strings → GBK before sending to CTPAPI
- **Inbound**: GBK responses from CTPAPI → UTF-8 for Python

This conversion is transparent to the user—all Python strings are handled as standard Unicode.

**Sources:** [ctpapi-python/readme.md:25]()

---

## Usage Pattern

### Basic Trading Application Structure

```mermaid
graph TB
    subgraph "User Application"
        MAIN["main.py<br/>Entry Point"]
        TRADER_SPI["MyTraderSpi<br/>(inherits CThostFtdcTraderSpi)"]
        MD_SPI["MyMdSpi<br/>(inherits CThostFtdcMdSpi)"]
    end
    
    subgraph "Python Binding APIs"
        TRADER_API["CThostFtdcTraderApi.CreateFtdcTraderApi()"]
        MD_API["CThostFtdcMdApi.CreateFtdcMdApi()"]
    end
    
    subgraph "Callback Flow"
        TRADER_CALLBACKS["OnRspUserLogin()<br/>OnRspOrderInsert()<br/>OnRtnOrder()<br/>OnRtnTrade()<br/>..."]
        MD_CALLBACKS["OnRspSubMarketData()<br/>OnRtnDepthMarketData()<br/>..."]
    end
    
    MAIN -->|"1. Create API instance"| TRADER_API
    MAIN -->|"1. Create API instance"| MD_API
    
    MAIN -->|"2. Create SPI instance"| TRADER_SPI
    MAIN -->|"2. Create SPI instance"| MD_SPI
    
    TRADER_API -->|"3. RegisterSpi()"| TRADER_SPI
    MD_API -->|"3. RegisterSpi()"| MD_SPI
    
    TRADER_API -->|"4. Init(), Join()"| TRADER_CALLBACKS
    MD_API -->|"4. Init(), Join()"| MD_CALLBACKS
    
    TRADER_CALLBACKS -->|"5. Invoke callbacks"| TRADER_SPI
    MD_CALLBACKS -->|"5. Invoke callbacks"| MD_SPI
```

**Diagram: Python Application Initialization Flow**

A typical Python trading application follows this pattern:

1. **Import modules**: `import thosttraderapi as api`
2. **Create API instances**: Call `CreateFtdcTraderApi()` factory methods
3. **Implement SPI classes**: Define callback handlers by inheriting from SPI base classes
4. **Register SPIs**: Call `RegisterSpi()` to connect callbacks
5. **Initialize**: Call `Init()` to start, `Join()` to block until completion

The callback pattern matches the original C++ CTPAPI design—asynchronous responses and notifications are delivered via SPI method invocations.

**Sources:** [readme.md:46-48](), [ctpapi-python/readme.md:1-15]()

---

## Version Compatibility Matrix

### CTPAPI (openctp-ctp)

| API Version | Python Package Version Pattern | Supported Platforms |
|-------------|-------------------------------|---------------------|
| 6.3.15 | `openctp-ctp==6.3.15.*` | Windows (32/64), Linux (64) |
| 6.3.19 | `openctp-ctp==6.3.19.*` | Windows (32/64), Linux (64) |
| 6.6.1 | `openctp-ctp==6.6.1.*` | Windows (32/64), Linux (64) |
| 6.6.7 | `openctp-ctp==6.6.7.*` | Windows (32/64), Linux (64) |
| 6.6.9 | `openctp-ctp==6.6.9.*` | Windows (32/64), Linux (64) |
| 6.7.0 | `openctp-ctp==6.7.0.*` | Windows (32/64), Linux (64) |
| 6.7.2 | `openctp-ctp==6.7.2.*` | Windows (32/64), Linux (64) |

### CTPOPT (openctp-ctpopt)

| API Version | Python Package Version Pattern | Supported Platforms |
|-------------|-------------------------------|---------------------|
| 3.5.8 | `openctp-ctpopt==3.5.8.*` | Windows (32/64), Linux (64) |
| 3.6.0 | `openctp-ctpopt==3.6.0.*` | Windows (32/64), Linux (64) |
| 3.7.0 | `openctp-ctpopt==3.7.0.*` | Windows (32/64), Linux (64) |

Each package version corresponds exactly to the underlying native CTPAPI version. The wildcard (`.*`) allows pip to select the latest Python binding build for that API version.

**Sources:** [ctpapi-python/readme.md:5-11](), [ctpopt-python/readme.md:5-11]()

---

## Integration with OpenCTP Ecosystem

### Adapter Compatibility

```mermaid
graph TB
    PY_APP["Python Trading Application<br/>(using openctp-ctp)"]
    
    subgraph "Python Imports"
        IMPORT["import thosttraderapi as api<br/>import thostmduserapi as md"]
    end
    
    subgraph "Runtime DLL Selection (Same Python Code)"
        CTP_DLL["thosttraderapi.dll<br/>(CTP Production)"]
        TTS_DLL["thosttraderapi_se.dll<br/>(TTS Simulation)"]
        XTP_DLL["thosttraderapi_xtp.dll<br/>(XTP Adapter)"]
        TORA_DLL["thosttraderapi_tora.dll<br/>(TORA Adapter)"]
        OTHER_DLL["thosttraderapi_*.dll<br/>(Other Adapters)"]
    end
    
    subgraph "Backend Systems"
        CTP["CTP Futures Exchange"]
        TTS["TTS 7x24 Simulation"]
        XTP["XTP Stocks System"]
        TORA["TORA Securities"]
        OTHER["Other Brokers"]
    end
    
    PY_APP --> IMPORT
    IMPORT -.->|"Links to"| CTP_DLL
    IMPORT -.->|"OR"| TTS_DLL
    IMPORT -.->|"OR"| XTP_DLL
    IMPORT -.->|"OR"| TORA_DLL
    IMPORT -.->|"OR"| OTHER_DLL
    
    CTP_DLL --> CTP
    TTS_DLL --> TTS
    XTP_DLL --> XTP
    TORA_DLL --> TORA
    OTHER_DLL --> OTHER
```

**Diagram: Python Bindings with Adapter Ecosystem**

The Python bindings inherit the adapter pattern from the core OpenCTP architecture:

- **Write Once**: Python code imports `thosttraderapi` and `thostmduserapi` without knowing the backend
- **Run Anywhere**: Swap the underlying DLL/SO files to change trading platforms
- **No Code Changes**: Switch from CTP production to TTS simulation to XTP stocks by replacing binaries

This enables Python strategies to:
- Test in TTS 7x24 simulation environment
- Deploy to CTP futures production
- Connect to stock brokers (XTP, TORA) 
- Support multiple markets (futures, stocks, options, international)

All with identical Python source code.

**Sources:** [readme.md:1-7](), [readme.md:12-38]()

---

## Common Use Cases

### Interactive Testing

The Python bindings are commonly used with the `ctpcommand` and `ctpoptcommand` CLI tools, which provide a REPL environment for interactive API exploration. See [Interactive CLI Tools](#5.1) for details.

### Client Applications

Python-based client applications built on these bindings include:

- **TickTrader**: GUI trading client (see [TickTrader GUI Client](#4.1))
- **ViTrader**: Command-line trading client (see [ViTrader Command-Line Client](#4.2))
- **TickTraderMini**: Lightweight trading client (see [TickTraderMini](#4.3))

### Automated Trading Strategies

The bindings provide the foundation for automated trading systems:
- Algorithmic trading strategies
- Market-making bots
- High-frequency trading systems
- Portfolio management applications

**Sources:** [readme.md:5-7](), [readme.md:60-75]()

---

## Technical Support and Resources

**QQ Support Group**: 546977604

**Related Documentation**:
- Detailed compilation guide: [CTPAPI-Python Development Guide](https://zhuanlan.zhihu.com/p/688672132)
- For building from source, see [Build System and Compilation](#3.2)
- For other language bindings, see [Other Language Bindings](#3.3)
- For API usage patterns, see [Trading Operations Reference](#7)

**Sources:** [ctpapi-python/readme.md:110-112](), [ctpopt-python/readme.md:110-112]()

---

# Page: Build System and Compilation

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document explains the build system and compilation process for openctp language bindings, with a focus on the Python bindings as the reference implementation. The build system uses SWIG (Simplified Wrapper and Interface Generator) to generate wrapper code from C++ headers, CMake for cross-platform build configuration, and Boost.Locale for character encoding conversion. The same build patterns apply to other language bindings (Java, Go, Rust, C#).

For information about the Python bindings themselves and usage examples, see [Python Bindings](#3.1). For other language bindings, see [Other Language Bindings](#3.3). For the overall language binding architecture, see [Language Bindings](#3).

---

## Build System Architecture

The openctp build system follows a multi-stage pipeline that transforms native C++ API headers into language-specific extension modules:

```mermaid
graph TB
    subgraph "Input Files"
        CTP_HEADERS["ThostFtdcTraderApi.h<br/>ThostFtdcMdApi.h<br/>ThostFtdcUserApiStruct.h"]
        CTP_LIBS["Native Libraries<br/>thosttraderapi.dll/so<br/>thostmduserapi.dll/so"]
        SWIG_INTERFACE["SWIG Interface Files<br/>thosttraderapi.i<br/>thostmduserapi.i"]
    end
    
    subgraph "Code Generation Stage"
        SWIG["SWIG Processor"]
        WRAPPER_CODE["Generated C++ Wrapper<br/>thosttraderapi_wrap.cxx<br/>thostmduserapi_wrap.cxx"]
        PY_CODE["Generated Python Interface<br/>thosttraderapi.py<br/>thostmduserapi.py"]
    end
    
    subgraph "Compilation Stage"
        CMAKE["CMake Build System"]
        BOOST["Boost.Locale<br/>Character Encoding"]
        CXX_COMPILER["C++ Compiler<br/>MSVC/GCC/Clang"]
        LINKER["Linker"]
    end
    
    subgraph "Output Artifacts"
        EXTENSION["Python Extension Module<br/>_thosttraderapi.pyd/so<br/>_thostmduserapi.pyd/so"]
        COMPLETE["Complete Package<br/>Python Interface +<br/>Extension Module +<br/>Native Libraries"]
    end
    
    CTP_HEADERS --> SWIG_INTERFACE
    SWIG_INTERFACE --> SWIG
    SWIG --> WRAPPER_CODE
    SWIG --> PY_CODE
    
    WRAPPER_CODE --> CXX_COMPILER
    CMAKE --> CXX_COMPILER
    BOOST --> CXX_COMPILER
    CXX_COMPILER --> LINKER
    CTP_LIBS --> LINKER
    LINKER --> EXTENSION
    
    PY_CODE --> COMPLETE
    EXTENSION --> COMPLETE
    CTP_LIBS --> COMPLETE
```

**Build Pipeline Overview**

The build process consists of three main stages:

1. **Code Generation**: SWIG reads the C++ API headers and generates both wrapper C++ code and Python interface code
2. **Compilation**: The wrapper code is compiled using platform-specific C++ compilers, linked against Boost.Locale and the native CTPAPI libraries
3. **Packaging**: The compiled extension modules are combined with generated Python files and native libraries to create the final package

Sources: [ctpapi-python/readme.md:1-113](), [ctpopt-python/readme.md:1-115]()

---

## Build Dependencies

The build system requires several external tools and libraries. The following table summarizes the dependencies:

| Dependency | Purpose | Notes |
|------------|---------|-------|
| **SWIG** | Generates wrapper code from C++ headers | Interface definition and code generation |
| **CMake** | Cross-platform build configuration | Version-agnostic build orchestration |
| **Boost** | Character encoding conversion | Specifically `Boost.Locale` for GBK/UTF-8 conversion |
| **Python3** | Target language runtime | Headers and libraries required for compilation |
| **Visual Studio** (Windows) | C++ compiler and linker | MSVC toolchain |
| **GCC/Clang** (Linux) | C++ compiler and linker | GNU or LLVM toolchain |

```mermaid
graph LR
    subgraph "Development Tools"
        SWIG["SWIG"]
        CMAKE["CMake"]
        COMPILER["C++ Compiler<br/>MSVC/GCC/Clang"]
    end
    
    subgraph "Library Dependencies"
        BOOST_LIB["Boost.Locale<br/>Character Encoding"]
        PYTHON_LIB["Python Libraries<br/>Python.h, libpython"]
        CTP_SDK["CTPAPI SDK<br/>Headers + Libraries"]
    end
    
    subgraph "Build Process"
        BUILD["Compilation Process"]
    end
    
    SWIG --> BUILD
    CMAKE --> BUILD
    COMPILER --> BUILD
    BOOST_LIB --> BUILD
    PYTHON_LIB --> BUILD
    CTP_SDK --> BUILD
```

**Boost.Locale Role**: Character encoding conversion is critical for openctp because trading data contains Chinese text. The Boost.Locale library handles GBK to UTF-8 conversions transparently.

Sources: [ctpapi-python/readme.md:23-28](), [ctpopt-python/readme.md:23-28]()

---

## Environment Configuration

Before building, specific environment variables must be set to point to dependency locations:

### Required Environment Variables

| Variable | Description | Example (Windows) | Example (Linux) |
|----------|-------------|-------------------|-----------------|
| `BOOST_INCLUDE` | Boost header files directory | `E:\boost_1_73_0` | `/usr/local/include/boost` |
| `BOOST_LIB` | Boost compiled libraries directory | `E:\boost_1_73_0\stage\lib` | `/usr/local/lib` |
| `PYTHON_INCLUDE` | Python header files directory | `C:\Program Files\Python312\include` | `/usr/include/python3.12` |
| `PYTHON_LIB` | Python compiled libraries directory | `C:\Program Files\Python312\libs` | `/usr/lib/python3.12` |

```mermaid
graph TB
    subgraph "Environment Setup"
        ENV_VARS["Environment Variables"]
        BOOST_INCLUDE["BOOST_INCLUDE"]
        BOOST_LIB["BOOST_LIB"]
        PYTHON_INCLUDE["PYTHON_INCLUDE"]
        PYTHON_LIB["PYTHON_LIB"]
    end
    
    subgraph "CMake Configuration"
        CMAKE_CONFIG["CMakeLists.txt"]
        FIND_BOOST["find_package Boost"]
        FIND_PYTHON["find_package Python"]
    end
    
    subgraph "Compilation"
        COMPILE["Compiler Invocation"]
        INCLUDE_PATHS["Include Paths"]
        LIBRARY_PATHS["Library Paths"]
    end
    
    BOOST_INCLUDE --> CMAKE_CONFIG
    BOOST_LIB --> CMAKE_CONFIG
    PYTHON_INCLUDE --> CMAKE_CONFIG
    PYTHON_LIB --> CMAKE_CONFIG
    
    CMAKE_CONFIG --> FIND_BOOST
    CMAKE_CONFIG --> FIND_PYTHON
    FIND_BOOST --> COMPILE
    FIND_PYTHON --> COMPILE
    
    COMPILE --> INCLUDE_PATHS
    COMPILE --> LIBRARY_PATHS
```

**Configuration Notes**:
- Environment variables allow CMake to locate dependencies
- Variables must point to the correct architecture (32-bit vs 64-bit)
- Linux systems may use system-wide installations instead of custom paths

Sources: [ctpapi-python/readme.md:23-28](), [ctpopt-python/readme.md:23-28]()

---

## SWIG Code Generation

SWIG generates two types of files from the C++ API headers:

### Generated Files

| File Type | Purpose | Example |
|-----------|---------|---------|
| **Wrapper C++ Code** | C++ code that bridges Python and native API | `thosttraderapi_wrap.cxx` |
| **Python Interface** | Pure Python module that users import | `thosttraderapi.py` |

```mermaid
graph LR
    subgraph "Input to SWIG"
        TRADER_H["ThostFtdcTraderApi.h<br/>API Class Definition"]
        MD_H["ThostFtdcMdApi.h<br/>Market Data API"]
        STRUCT_H["ThostFtdcUserApiStruct.h<br/>Data Structures"]
        SWIG_I["thosttraderapi.i<br/>SWIG Interface"]
    end
    
    subgraph "SWIG Processing"
        SWIG_ENGINE["SWIG Engine"]
    end
    
    subgraph "Generated Code"
        WRAP_CXX["thosttraderapi_wrap.cxx<br/>C++ Bridge Code<br/>- Type Conversions<br/>- Function Wrappers<br/>- Director Classes"]
        PY_MODULE["thosttraderapi.py<br/>Python Interface<br/>- Class Definitions<br/>- Method Signatures<br/>- Docstrings"]
    end
    
    TRADER_H --> SWIG_I
    MD_H --> SWIG_I
    STRUCT_H --> SWIG_I
    SWIG_I --> SWIG_ENGINE
    
    SWIG_ENGINE --> WRAP_CXX
    SWIG_ENGINE --> PY_MODULE
```

**SWIG Director Pattern**: The wrapper code uses the SWIG director feature to enable Python classes to inherit from C++ callback interfaces (`CThostFtdcTraderSpi`, `CThostFtdcMdSpi`). This allows Python code to implement callback handlers that are invoked by the native C++ API.

### SWIG Warnings

During code generation, SWIG emits warnings about director base classes lacking virtual destructors:

```
Warning 514: Director base class CThostFtdcTraderSpi has no virtual destructor.
Warning 514: Director base class CThostFtdcMdSpi has no virtual destructor.
```

These warnings are expected and do not affect functionality, as the base classes are designed by the original API and cannot be modified.

Sources: [ctpapi-python/readme.md:92-94](), [ctpopt-python/readme.md:93-94]()

---

## CMake Build Configuration

CMake orchestrates the build process across platforms and handles dependency management:

```mermaid
graph TB
    subgraph "CMakeLists.txt Configuration"
        CMAKE_FILE["CMakeLists.txt"]
        PROJECT_DEF["project Definition"]
        SWIG_SETUP["find_package SWIG"]
        PYTHON_SETUP["find_package Python3"]
        BOOST_SETUP["find_package Boost<br/>COMPONENTS locale"]
    end
    
    subgraph "SWIG Module Configuration"
        SET_SOURCE["set_property<br/>CPLUSPLUS ON"]
        SWIG_MODULE["swig_add_library<br/>_thosttraderapi<br/>_thostmduserapi"]
        TARGET_PROPS["set_target_properties<br/>Output names, paths"]
    end
    
    subgraph "Linking Configuration"
        LINK_LIBS["target_link_libraries<br/>- Boost::locale<br/>- Python3::Python<br/>- thosttraderapi<br/>- thostmduserapi"]
        INCLUDE_DIRS["target_include_directories<br/>- CTPAPI headers<br/>- Boost headers<br/>- Python headers"]
    end
    
    subgraph "Build Targets"
        TRADER_TARGET["_thosttraderapi<br/>Extension Module"]
        MD_TARGET["_thostmduserapi<br/>Extension Module"]
    end
    
    CMAKE_FILE --> PROJECT_DEF
    PROJECT_DEF --> SWIG_SETUP
    SWIG_SETUP --> PYTHON_SETUP
    PYTHON_SETUP --> BOOST_SETUP
    
    BOOST_SETUP --> SET_SOURCE
    SET_SOURCE --> SWIG_MODULE
    SWIG_MODULE --> TARGET_PROPS
    TARGET_PROPS --> LINK_LIBS
    TARGET_PROPS --> INCLUDE_DIRS
    
    LINK_LIBS --> TRADER_TARGET
    LINK_LIBS --> MD_TARGET
    INCLUDE_DIRS --> TRADER_TARGET
    INCLUDE_DIRS --> MD_TARGET
```

**Key CMake Features**:
- `UseSWIG` module integrates SWIG code generation
- `swig_add_library()` creates Python extension modules
- Platform detection handles Windows vs Linux differences
- Architecture detection manages 32-bit vs 64-bit builds

Sources: [ctpapi-python/readme.md:29-56](), [ctpopt-python/readme.md:29-56]()

---

## Windows Build Process

### Win32 Build

```bash
cd CTPAPI
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

### Win64 Build

```bash
cd CTPAPI
mkdir build
cd build
cmake -A x64 ..
cmake --build . --config Release
```

```mermaid
graph TB
    subgraph "Windows Build Workflow"
        PREPARE["1. Navigate to CTPAPI/<br/>or CTPOPT/ directory"]
        CREATE_DIR["2. mkdir build<br/>Create out-of-source<br/>build directory"]
        CD_BUILD["3. cd build"]
        
        CMAKE_GEN_32["4a. cmake ..<br/>Generate Win32<br/>build files"]
        CMAKE_GEN_64["4b. cmake -A x64 ..<br/>Generate Win64<br/>build files"]
        
        CMAKE_BUILD["5. cmake --build .<br/>--config Release<br/>Invoke MSVC compiler"]
    end
    
    subgraph "Generated Files"
        PYD_FILES["Output:<br/>_thosttraderapi.pyd<br/>_thostmduserapi.pyd"]
        PY_FILES["Generated:<br/>thosttraderapi.py<br/>thostmduserapi.py"]
    end
    
    subgraph "Deployment"
        COPY_DLL["Copy native DLLs:<br/>thosttraderapi.dll<br/>thostmduserapi.dll"]
        RUNTIME["Runtime Directory:<br/>All files together"]
    end
    
    PREPARE --> CREATE_DIR
    CREATE_DIR --> CD_BUILD
    CD_BUILD --> CMAKE_GEN_32
    CD_BUILD --> CMAKE_GEN_64
    CMAKE_GEN_32 --> CMAKE_BUILD
    CMAKE_GEN_64 --> CMAKE_BUILD
    
    CMAKE_BUILD --> PYD_FILES
    CMAKE_BUILD --> PY_FILES
    PYD_FILES --> COPY_DLL
    PY_FILES --> COPY_DLL
    COPY_DLL --> RUNTIME
```

**Windows-Specific Notes**:
- The `-A x64` flag selects 64-bit architecture; omit for 32-bit
- Visual Studio toolchain must be installed and available in PATH
- Release configuration recommended for production use
- Debug configuration available via `--config Debug`

### Windows Output Files

After successful compilation, the following files are generated:

| File | Type | Description |
|------|------|-------------|
| `thosttraderapi.py` | Python Module | Pure Python interface for trader API |
| `thostmduserapi.py` | Python Module | Pure Python interface for market data API |
| `_thosttraderapi.pyd` | Extension Module | Compiled C++ wrapper for trader API |
| `_thostmduserapi.pyd` | Extension Module | Compiled C++ wrapper for market data API |

**Deployment**: Copy the four generated files plus the native DLLs (`thosttraderapi.dll`, `thostmduserapi.dll`) to your application's runtime directory.

Sources: [ctpapi-python/readme.md:29-46](), [ctpopt-python/readme.md:29-46]()

---

## Linux Build Process

```bash
cd CTPAPI
mkdir build
cd build
cmake ..
make
```

```mermaid
graph TB
    subgraph "Linux Build Workflow"
        PREPARE["1. Navigate to CTPAPI/<br/>or CTPOPT/ directory"]
        CREATE_DIR["2. mkdir build<br/>Create out-of-source<br/>build directory"]
        CD_BUILD["3. cd build"]
        CMAKE_GEN["4. cmake ..<br/>Generate Makefiles"]
        MAKE["5. make<br/>Invoke GCC/Clang compiler"]
    end
    
    subgraph "Parallel Compilation"
        MAKE_J["Optional: make -j4<br/>Use multiple CPU cores"]
    end
    
    subgraph "Generated Files"
        SO_FILES["Output:<br/>_thosttraderapi.so<br/>_thostmduserapi.so"]
        PY_FILES["Generated:<br/>thosttraderapi.py<br/>thostmduserapi.py"]
    end
    
    subgraph "Deployment"
        COPY_SO["Copy native libraries:<br/>thosttraderapi.so<br/>thostmduserapi.so"]
        RUNTIME["Runtime Directory:<br/>All files together"]
    end
    
    PREPARE --> CREATE_DIR
    CREATE_DIR --> CD_BUILD
    CD_BUILD --> CMAKE_GEN
    CMAKE_GEN --> MAKE
    MAKE --> MAKE_J
    
    MAKE --> SO_FILES
    MAKE --> PY_FILES
    SO_FILES --> COPY_SO
    PY_FILES --> COPY_SO
    COPY_SO --> RUNTIME
```

### Linux Build Output Example

```
[krenx]$ cmake ..
-- The C compiler identification is GNU 9.3.1
-- The CXX compiler identification is GNU 9.3.1
-- Check for working C compiler: /opt/rh/devtoolset-9/root/usr/bin/cc
-- Check for working C compiler: /opt/rh/devtoolset-9/root/usr/bin/cc -- works
-- Detecting C compiler ABI info
-- Detecting C compiler ABI info - done
-- Check for working CXX compiler: /opt/rh/devtoolset-9/root/usr/bin/c++
-- Check for working CXX compiler: /opt/rh/devtoolset-9/root/usr/bin/c++ -- works
-- Detecting CXX compiler ABI info
-- Detecting CXX compiler ABI info - done
generate swig wrap files ...
/home/krenx/programming/github-ssh/openctp-ctp-python/CTPAPI/lin64/ThostFtdcTraderApi.h:30: Warning 514: Director base class CThostFtdcTraderSpi has no virtual destructor.
/home/krenx/programming/github-ssh/openctp-ctp-python/CTPAPI/lin64/ThostFtdcMdApi.h:30: Warning 514: Director base class CThostFtdcMdSpi has no virtual destructor.
-- Configuring done
-- Generating done
-- Build files have been written to: /home/krenx/programming/github-ssh/openctp-ctp-python/CTPAPI/build

[krenx]$ make
Scanning dependencies of target _thostmduserapi
[ 50%] Building CXX object CMakeFiles/_thostmduserapi.dir/thostmduserapi_wrap.cxx.o
Linking CXX shared library _thostmduserapi.so
[ 50%] Built target _thostmduserapi
Scanning dependencies of target _thosttraderapi
[100%] Building CXX object CMakeFiles/_thosttraderapi.dir/thosttraderapi_wrap.cxx.o
Linking CXX shared library _thosttraderapi.so
[100%] Built target _thosttraderapi
```

**Linux-Specific Notes**:
- GCC 9.3.1+ or Clang recommended for C++11/14 support
- `devtoolset-9` shown in example provides modern compiler on CentOS/RHEL
- SWIG warnings about virtual destructors are expected
- Parallel builds with `make -j$(nproc)` speed up compilation

### Linux Output Files

| File | Type | Description |
|------|------|-------------|
| `thosttraderapi.py` | Python Module | Pure Python interface for trader API |
| `thostmduserapi.py` | Python Module | Pure Python interface for market data API |
| `_thosttraderapi.so` | Shared Object | Compiled C++ wrapper for trader API |
| `_thostmduserapi.so` | Shared Object | Compiled C++ wrapper for market data API |

**Deployment**: Copy the four generated files plus the native shared objects (`thosttraderapi.so`, `thostmduserapi.so`) to your application's runtime directory or a location in `LD_LIBRARY_PATH`.

Sources: [ctpapi-python/readme.md:58-108](), [ctpopt-python/readme.md:59-107]()

---

## Generated Artifacts Structure

The build process produces several categories of files that work together:

```mermaid
graph TB
    subgraph "Python Interface Layer"
        PY_TRADER["thosttraderapi.py<br/>- CThostFtdcTraderApi class<br/>- CreateFtdcTraderApi function<br/>- Type definitions"]
        PY_MD["thostmduserapi.py<br/>- CThostFtdcMdApi class<br/>- CreateFtdcMdApi function<br/>- Type definitions"]
    end
    
    subgraph "Extension Module Layer"
        EXT_TRADER["_thosttraderapi.pyd/so<br/>- Compiled C++ wrapper<br/>- SWIG director classes<br/>- Type conversions"]
        EXT_MD["_thostmduserapi.pyd/so<br/>- Compiled C++ wrapper<br/>- SWIG director classes<br/>- Type conversions"]
    end
    
    subgraph "Native Library Layer"
        LIB_TRADER["thosttraderapi.dll/so<br/>- Original CTPAPI<br/>- Trading functions<br/>- Network protocol"]
        LIB_MD["thostmduserapi.dll/so<br/>- Original CTPAPI<br/>- Market data functions<br/>- Network protocol"]
    end
    
    subgraph "User Application"
        USER_CODE["import thosttraderapi<br/>import thostmduserapi"]
    end
    
    USER_CODE --> PY_TRADER
    USER_CODE --> PY_MD
    PY_TRADER --> EXT_TRADER
    PY_MD --> EXT_MD
    EXT_TRADER --> LIB_TRADER
    EXT_MD --> LIB_MD
```

**File Dependencies**:
1. **User imports** the pure Python modules (`thosttraderapi.py`, `thostmduserapi.py`)
2. **Python modules** internally import the extension modules (`_thosttraderapi`, `_thostmduserapi`)
3. **Extension modules** dynamically link to the native libraries at runtime

**Critical Deployment Requirement**: All layers must be present in the same directory or in Python's module search path for the system to function correctly.

Sources: [ctpapi-python/readme.md:31-37](), [ctpapi-python/readme.md:60-68]()

---

## CTPOPT Parallel Build System

The CTP Stock Options API (`ctpopt-python`) follows an identical build process with different file naming:

### CTPOPT File Mapping

| CTPAPI Files | CTPOPT Files | Purpose |
|--------------|--------------|---------|
| `thosttraderapi.*` | `soptthosttraderapi.*` | Stock options trader API |
| `thostmduserapi.*` | `soptthostmduserapi.*` | Stock options market data API |
| `_thosttraderapi.pyd/so` | `_soptthosttraderapi.pyd/so` | Trader extension module |
| `_thostmduserapi.pyd/so` | `_soptthostmduserapi.pyd/so` | Market data extension module |

```mermaid
graph LR
    subgraph "CTPAPI Build"
        CTPAPI_SRC["CTPAPI/<br/>ThostFtdc*.h"]
        CTPAPI_BUILD["Build Process"]
        CTPAPI_OUT["thosttraderapi.*<br/>thostmduserapi.*"]
    end
    
    subgraph "CTPOPT Build"
        CTPOPT_SRC["CTPOPT/<br/>ThostFtdc*.h"]
        CTPOPT_BUILD["Build Process<br/>identical"]
        CTPOPT_OUT["soptthosttraderapi.*<br/>soptthostmduserapi.*"]
    end
    
    subgraph "Shared Infrastructure"
        CMAKE_COMMON["Same CMakeLists.txt pattern"]
        SWIG_COMMON["Same SWIG configuration"]
        DEPS["Same dependencies:<br/>SWIG, Boost, Python"]
    end
    
    CTPAPI_SRC --> CTPAPI_BUILD
    CMAKE_COMMON --> CTPAPI_BUILD
    SWIG_COMMON --> CTPAPI_BUILD
    DEPS --> CTPAPI_BUILD
    CTPAPI_BUILD --> CTPAPI_OUT
    
    CTPOPT_SRC --> CTPOPT_BUILD
    CMAKE_COMMON --> CTPOPT_BUILD
    SWIG_COMMON --> CTPOPT_BUILD
    DEPS --> CTPOPT_BUILD
    CTPOPT_BUILD --> CTPOPT_OUT
```

**Build Commands**: Replace `CTPAPI` with `CTPOPT` in all build commands. The environment variables, dependencies, and build steps remain identical.

Sources: [ctpopt-python/readme.md:17-107]()

---

## Multi-Version Support

The build system supports multiple versions of both CTPAPI and CTPOPT:

| API Type | Supported Versions |
|----------|-------------------|
| **CTPAPI** | 6.3.15 through 6.7.2 |
| **CTPOPT** | 3.5.8 through 3.7.0 |

```mermaid
graph TB
    subgraph "Version Management"
        REPO["Repository<br/>Default: CTPAPI-6.3.15<br/>CTPOPT-3.7.0"]
        DOWNLOAD["Download Different Version"]
        REPLACE["Replace Header Files<br/>and Libraries"]
        REBUILD["Rebuild from Source"]
    end
    
    subgraph "Version Sources"
        OFFICIAL["Official Release"]
        OPENCTP_MIRROR["openctp.cn Mirror"]
        BROKER["Broker SDK"]
    end
    
    REPO --> DOWNLOAD
    OFFICIAL --> REPLACE
    OPENCTP_MIRROR --> REPLACE
    BROKER --> REPLACE
    REPLACE --> REBUILD
    DOWNLOAD --> REPLACE
```

**Version Switching Process**:
1. Download the desired version's header files and libraries
2. Replace files in the `CTPAPI/` or `CTPOPT/` subdirectories
3. Rebuild using the standard build commands
4. No changes to CMake configuration or SWIG interface files required

**Version Compatibility**: The SWIG interface and CMake files are designed to work across all versions within each API family, as the core API structure remains stable.

Sources: [ctpapi-python/readme.md:21-22](), [ctpopt-python/readme.md:21-22]()

---

## PyPI Distribution Alternative

For users who prefer not to build from source, pre-compiled packages are available via PyPI:

### CTPAPI Installation

```bash
pip install openctp-ctp==6.3.15.* -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host=pypi.tuna.tsinghua.edu.cn
```

### CTPOPT Installation

```bash
pip install openctp-ctpopt==3.7.0.* -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host=pypi.tuna.tsinghua.edu.cn
```

```mermaid
graph LR
    subgraph "Distribution Methods"
        BUILD["Build from Source<br/>- Full control<br/>- All platforms<br/>- Custom versions"]
        PIP["pip install<br/>- Pre-compiled<br/>- Fast installation<br/>- Common platforms"]
        DOWNLOAD["Direct Download<br/>- openctp.cn<br/>- Specific versions<br/>- Alternative mirror"]
    end
    
    subgraph "User Choice"
        DEVELOPER["Developer Needs"]
    end
    
    subgraph "Outcomes"
        ARTIFACTS["Working Python Bindings"]
    end
    
    DEVELOPER --> BUILD
    DEVELOPER --> PIP
    DEVELOPER --> DOWNLOAD
    
    BUILD --> ARTIFACTS
    PIP --> ARTIFACTS
    DOWNLOAD --> ARTIFACTS
```

**Distribution Trade-offs**:
- **PyPI**: Fastest, covers common platforms (Windows x64, Linux x64), standard Python versions
- **Direct Download**: Covers more platforms, specific version combinations
- **Build from Source**: Maximum flexibility, supports custom modifications, any platform/version combination

Sources: [ctpapi-python/readme.md:7-16](), [ctpopt-python/readme.md:7-16]()

---

## Other Language Bindings Build

While detailed documentation focuses on Python, other language bindings follow similar patterns:

### Language-Specific Build Tools

| Language | Build System | Interface Generation | Notes |
|----------|--------------|---------------------|-------|
| **Java** | Maven/Gradle | JNI + SWIG | Similar SWIG workflow |
| **Go** | go build | CGO | Direct C API wrapping |
| **Rust** | Cargo | rust-bindgen | Generates unsafe bindings |
| **C#** | MSBuild | P/Invoke | Windows-focused |
| **C** | Make/CMake | None required | Direct API access |

```mermaid
graph TB
    subgraph "Common Build Infrastructure"
        CTP_HEADERS["CTPAPI C++ Headers"]
        CTP_LIBS["CTPAPI Native Libraries"]
    end
    
    subgraph "Language-Specific Bridges"
        PYTHON_BUILD["Python: SWIG + CMake"]
        JAVA_BUILD["Java: SWIG + JNI"]
        GO_BUILD["Go: CGO"]
        RUST_BUILD["Rust: bindgen"]
        CS_BUILD["C#: P/Invoke"]
        C_BUILD["C: Header wrapper"]
    end
    
    subgraph "Target Artifacts"
        PYTHON_PKG["Python .pyd/.so"]
        JAVA_PKG["Java .jar + .so/.dll"]
        GO_PKG["Go package"]
        RUST_PKG["Rust crate"]
        CS_PKG["C# assembly"]
        C_PKG["C library"]
    end
    
    CTP_HEADERS --> PYTHON_BUILD
    CTP_HEADERS --> JAVA_BUILD
    CTP_HEADERS --> GO_BUILD
    CTP_HEADERS --> RUST_BUILD
    CTP_HEADERS --> CS_BUILD
    CTP_HEADERS --> C_BUILD
    
    CTP_LIBS --> PYTHON_BUILD
    CTP_LIBS --> JAVA_BUILD
    CTP_LIBS --> GO_BUILD
    CTP_LIBS --> RUST_BUILD
    CTP_LIBS --> CS_BUILD
    CTP_LIBS --> C_BUILD
    
    PYTHON_BUILD --> PYTHON_PKG
    JAVA_BUILD --> JAVA_PKG
    GO_BUILD --> GO_PKG
    RUST_BUILD --> RUST_PKG
    CS_BUILD --> CS_PKG
    C_BUILD --> C_PKG
```

**Shared Principles**:
- All bindings interface with the same native CTPAPI libraries
- Character encoding conversion required in each language's runtime
- Callback mechanisms implemented using language-specific features
- Build configuration adapted to each language's ecosystem

For detailed information about specific language bindings, see [Other Language Bindings](#3.3).

Sources: [readme.md:46-59]()

---

## Troubleshooting Common Build Issues

### Missing Dependencies

| Error | Cause | Solution |
|-------|-------|----------|
| `SWIG executable not found` | SWIG not installed or not in PATH | Install SWIG and add to PATH |
| `Could not find Boost` | Boost not installed or `BOOST_*` variables not set | Set `BOOST_INCLUDE` and `BOOST_LIB` |
| `Python.h not found` | Python development headers missing | Set `PYTHON_INCLUDE` or install `python3-dev` |
| `Cannot open libboost_locale` | Boost libraries not linked | Verify `BOOST_LIB` points to compiled libraries |

### Platform-Specific Issues

**Windows**:
- Architecture mismatch: Ensure Boost, Python, and CTPAPI are same bitness (32 or 64)
- Visual Studio version: Use VS2017 or newer for C++11 support
- Missing MSVC runtime: Install Visual C++ Redistributables

**Linux**:
- Old compiler: Use GCC 7+ or Clang 5+ for modern C++ features
- Missing `-fPIC`: CMake handles this automatically for shared libraries
- Library path issues: Set `LD_LIBRARY_PATH` to include CTPAPI libraries

### Build Verification

After successful compilation, verify the build:

```bash
# Windows
python -c "import thosttraderapi; print(thosttraderapi.__file__)"

# Linux
python3 -c "import thosttraderapi; print(thosttraderapi.__file__)"
```

If the import fails, check:
1. All required files are in the same directory
2. Native libraries (`.dll` or `.so`) are accessible
3. Architecture matches (32-bit vs 64-bit)

Sources: [ctpapi-python/readme.md:78-108](), [ctpopt-python/readme.md:78-107]()

---

## Build System Summary

The openctp build system demonstrates a well-architected multi-language binding strategy:

**Key Architecture Decisions**:
1. **SWIG for Code Generation**: Automates the tedious process of writing FFI wrappers
2. **CMake for Build Configuration**: Provides cross-platform build orchestration
3. **Out-of-Source Builds**: Keeps generated files separate from source
4. **Shared Build Pattern**: Same process applies to all API versions and types

**Generated Artifacts Flow**:
```
C++ Headers → SWIG → Wrapper C++ → Compiler → Extension Module
                 ↓
             Python Interface
```

**Distribution Options**:
- **PyPI**: Pre-compiled, convenient for standard environments
- **Direct Download**: Pre-compiled, broader platform coverage
- **Source Build**: Maximum flexibility and customization

This layered approach enables the openctp ecosystem to support multiple languages, platforms, and API versions while maintaining a consistent, maintainable codebase.

Sources: [ctpapi-python/readme.md:1-113](), [ctpopt-python/readme.md:1-115](), [readme.md:1-110]()

---

# Page: Other Language Bindings

# Other Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides an overview of the CTPAPI language bindings for Java, Go, Rust, C#, and C. These bindings extend the openctp ecosystem beyond C++ and Python, enabling developers in diverse programming communities to access the unified CTPAPI interface. For Python-specific documentation, see [Python Bindings](#3.1). For detailed information about the build system and compilation process, see [Build System and Compilation](#3.2).

**Sources:** [readme.md:50-58]()

---

## Available Language Bindings

The following table summarizes the language bindings available in the openctp repository:

| Language | Directory | FFI Mechanism | Distribution Method | Primary Use Cases |
|----------|-----------|---------------|---------------------|-------------------|
| **Java** | `ctpapi-java` | JNI (Java Native Interface) | JAR package | Enterprise applications, Android trading apps |
| **Go** | `ctpapi-go` | CGO (C bindings for Go) | Go module | High-performance services, concurrent strategies |
| **Rust** | `ctpapi-rust` | FFI (Foreign Function Interface) | Cargo crate | Safe systems programming, low-latency trading |
| **C#** | `ctpapi-csharp` | P/Invoke (Platform Invocation) | NuGet package | .NET applications, Windows desktop clients |
| **C** | `ctpapi-c` | Direct C wrapper | Header + library | Embedded systems, legacy integration |

All bindings provide access to the same core interfaces:
- `CThostFtdcTraderApi` (trading operations)
- `CThostFtdcMdApi` (market data)
- `CThostFtdcTraderSpi` (trading callbacks)
- `CThostFtdcMdSpi` (market data callbacks)

**Sources:** [readme.md:50-58]()

---

## Binding Architecture

The following diagram illustrates how each language binding interfaces with the native CTPAPI C++ libraries:

```mermaid
graph TB
    subgraph "Native CTPAPI Layer"
        TRADER_H["ThostFtdcTraderApi.h<br/>C++ Header"]
        MD_H["ThostFtdcMdApi.h<br/>C++ Header"]
        TRADER_DLL["thosttraderapi.dll/so<br/>Native Library"]
        MD_DLL["thostmduserapi.dll/so<br/>Native Library"]
    end
    
    subgraph "Language Binding Layer"
        direction TB
        
        subgraph "JNI Bridge"
            JAVA_NATIVE["Native Methods<br/>JNI C++ Code"]
            JAVA_WRAPPER["Java Classes<br/>TraderApi.java"]
        end
        
        subgraph "CGO Bridge"
            GO_C["C Wrappers<br/>cgo Declarations"]
            GO_PKG["Go Package<br/>ctpapi.go"]
        end
        
        subgraph "FFI Bridge"
            RUST_UNSAFE["Unsafe Bindings<br/>sys module"]
            RUST_SAFE["Safe Wrapper<br/>ctpapi crate"]
        end
        
        subgraph "P/Invoke Bridge"
            CS_DLLIMPORT["DllImport Attributes<br/>Interop.cs"]
            CS_WRAPPER["C# Classes<br/>TraderApi.cs"]
        end
        
        subgraph "C Wrapper"
            C_HEADER["C Header<br/>ctpapi_c.h"]
            C_IMPL["C Implementation<br/>Extern C Functions"]
        end
    end
    
    subgraph "Application Layer"
        JAVA_APP["Java Application"]
        GO_APP["Go Application"]
        RUST_APP["Rust Application"]
        CS_APP["C# Application"]
        C_APP["C Application"]
    end
    
    TRADER_H --> JAVA_NATIVE
    TRADER_H --> GO_C
    TRADER_H --> RUST_UNSAFE
    TRADER_H --> CS_DLLIMPORT
    TRADER_H --> C_IMPL
    
    MD_H --> JAVA_NATIVE
    MD_H --> GO_C
    MD_H --> RUST_UNSAFE
    MD_H --> CS_DLLIMPORT
    MD_H --> C_IMPL
    
    JAVA_NATIVE --> JAVA_WRAPPER
    GO_C --> GO_PKG
    RUST_UNSAFE --> RUST_SAFE
    CS_DLLIMPORT --> CS_WRAPPER
    C_IMPL --> C_HEADER
    
    JAVA_WRAPPER --> JAVA_APP
    GO_PKG --> GO_APP
    RUST_SAFE --> RUST_APP
    CS_WRAPPER --> CS_APP
    C_HEADER --> C_APP
    
    TRADER_DLL -.->|"Runtime Link"| JAVA_NATIVE
    TRADER_DLL -.->|"Runtime Link"| GO_C
    TRADER_DLL -.->|"Runtime Link"| RUST_UNSAFE
    TRADER_DLL -.->|"Runtime Link"| CS_DLLIMPORT
    TRADER_DLL -.->|"Runtime Link"| C_IMPL
    
    MD_DLL -.->|"Runtime Link"| JAVA_NATIVE
    MD_DLL -.->|"Runtime Link"| GO_C
    MD_DLL -.->|"Runtime Link"| RUST_UNSAFE
    MD_DLL -.->|"Runtime Link"| CS_DLLIMPORT
    MD_DLL -.->|"Runtime Link"| C_IMPL
```

**Binding Architecture Overview**

Each language binding consists of two layers:
1. **Native Bridge Layer**: Low-level FFI code that interfaces directly with the C++ API
2. **Wrapper Layer**: High-level, idiomatic code that provides a language-appropriate interface

**Sources:** [readme.md:50-58](), [ctpapi-python/readme.md:19-27]()

---

## Build System Commonalities

All language bindings share a similar build infrastructure based on the Python binding approach documented in [Build System and Compilation](#3.2):

```mermaid
graph LR
    subgraph "Build Dependencies"
        CMAKE["CMake<br/>Build System"]
        BOOST["Boost Locale<br/>Character Encoding"]
        COMPILER["C++ Compiler<br/>VS/GCC/Clang"]
    end
    
    subgraph "Source Materials"
        HEADERS["CTPAPI Headers<br/>ThostFtdc*.h"]
        LIBS["Native Libraries<br/>*.dll/*.so"]
    end
    
    subgraph "Language-Specific Tools"
        SWIG["SWIG<br/>Python/Java/C#"]
        JNI_GEN["javah/javac<br/>Java"]
        CGO["CGO<br/>Go"]
        BINDGEN["bindgen<br/>Rust"]
        MANUAL["Manual Wrappers<br/>C"]
    end
    
    subgraph "Generated Artifacts"
        JAVA_OUT["JAR Package"]
        GO_OUT["Go Module"]
        RUST_OUT["Cargo Crate"]
        CS_OUT["NuGet Package"]
        C_OUT["Header + Library"]
    end
    
    HEADERS --> SWIG
    HEADERS --> JNI_GEN
    HEADERS --> CGO
    HEADERS --> BINDGEN
    HEADERS --> MANUAL
    
    CMAKE --> COMPILER
    BOOST --> COMPILER
    
    SWIG --> COMPILER
    JNI_GEN --> COMPILER
    CGO --> COMPILER
    BINDGEN --> COMPILER
    MANUAL --> COMPILER
    
    COMPILER --> JAVA_OUT
    COMPILER --> GO_OUT
    COMPILER --> RUST_OUT
    COMPILER --> CS_OUT
    COMPILER --> C_OUT
    
    LIBS -.->|"Bundled With"| JAVA_OUT
    LIBS -.->|"Bundled With"| GO_OUT
    LIBS -.->|"Bundled With"| RUST_OUT
    LIBS -.->|"Bundled With"| CS_OUT
    LIBS -.->|"Bundled With"| C_OUT
```

**Common Build Requirements**

All bindings require:
- **CMake**: Cross-platform build configuration (similar to Python bindings at [ctpapi-python/readme.md:25]())
- **Boost Locale**: Character encoding conversion for Chinese text in trading data
- **C++ Compiler**: Platform-specific compiler (Visual Studio on Windows, GCC/Clang on Linux)
- **Native Libraries**: `thosttraderapi.dll/so` and `thostmduserapi.dll/so`

**Sources:** [ctpapi-python/readme.md:25-27](), [ctpopt-python/readme.md:25-27]()

---

## Java Binding (JNI)

### Overview

The `ctpapi-java` binding uses **Java Native Interface (JNI)** to bridge Java code with the native CTPAPI libraries.

### Key Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| Native methods | C++ implementations of Java native methods | JNI C++ code |
| Java wrapper classes | Idiomatic Java API surface | Pure Java |
| Type marshalling | Convert between Java and C++ types | JNI type system |
| Callback handling | Java implementations of Spi interfaces | Java interfaces |

### Build Process

Similar to the Python build process at [ctpapi-python/readme.md:29-56](), the Java binding follows these steps:

1. Generate JNI headers using `javah` or `javac -h`
2. Implement native methods in C++ using JNI API
3. Use CMake to compile native code into a shared library (`.dll`/`.so`)
4. Package Java classes and native library into a JAR file

### Character Encoding

Java uses UTF-16 internally, while CTPAPI uses GB2312 (Chinese encoding). The binding uses **Boost Locale** (similar to Python at [ctpapi-python/readme.md:25]()) to handle this conversion automatically.

**Sources:** [readme.md:50](), [ctpapi-python/readme.md:25-27]()

---

## Go Binding (CGO)

### Overview

The `ctpapi-go` binding uses **CGO** to call C/C++ code from Go, providing a type-safe Go API.

### Key Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| C wrappers | Extern "C" wrappers around C++ API | C/C++ with extern "C" |
| CGO declarations | Import "C" and cgo directives | Go CGO syntax |
| Go types | Idiomatic Go structs and interfaces | Native Go code |
| Goroutine safety | Thread-safe callback handling | Go channels/mutexes |

### Build Process

The Go binding build process mirrors the Python approach:

1. Create C wrapper functions with `extern "C"` linkage
2. Use CGO directives (`#cgo CFLAGS`, `#cgo LDFLAGS`) to link native libraries
3. Implement Go wrapper types and methods
4. Distribute as a Go module with embedded C code

### CGO Performance Considerations

CGO calls have overhead due to crossing the Go/C boundary. For high-frequency trading:
- Batch API calls where possible
- Use channels for asynchronous callbacks
- Pre-allocate structs to minimize allocations

**Sources:** [readme.md:52](), [ctpapi-python/readme.md:19]()

---

## Rust Binding (FFI)

### Overview

The `ctpapi-rust` binding uses **Rust FFI (Foreign Function Interface)** to provide memory-safe access to CTPAPI.

### Key Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| Unsafe sys module | Raw FFI bindings to C++ API | `unsafe` Rust + `bindgen` |
| Safe wrapper crate | Safe, idiomatic Rust API | Safe Rust with lifetime management |
| Type safety | Strong typing and ownership | Rust type system |
| Error handling | Result types for API errors | `Result<T, E>` |

### Build Process

The Rust binding leverages `bindgen` for automatic binding generation:

1. Use `bindgen` to generate raw FFI bindings from C++ headers
2. Create a `*-sys` crate with unsafe bindings
3. Implement a safe wrapper crate with Rust idioms
4. Use `build.rs` to compile and link native libraries
5. Distribute via Cargo as a crate

### Memory Safety

Rust's ownership system prevents common C++ errors:
- **Lifetime annotations** ensure callback objects live long enough
- **Drop trait** implements proper cleanup of API objects
- **Send/Sync traits** enforce thread-safety requirements

**Sources:** [readme.md:56]()

---

## C# Binding (P/Invoke)

### Overview

The `ctpapi-csharp` binding uses **P/Invoke (Platform Invocation Services)** to call native code from .NET applications.

### Key Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| DllImport attributes | Declare native function imports | P/Invoke attributes |
| Marshaling | Convert between .NET and C++ types | MarshalAs attributes |
| Delegates | C# equivalents of Spi callbacks | .NET delegates |
| Wrapper classes | Idiomatic C# API | C# classes/interfaces |

### Build Process

The C# binding build is similar to Python but targets .NET:

1. Define P/Invoke signatures with `[DllImport]` attributes
2. Implement marshaling logic for complex types
3. Create managed wrapper classes
4. Package as a NuGet package with native DLLs

### Platform Support

| Platform | Runtime | Native Library |
|----------|---------|----------------|
| Windows | .NET Framework / .NET Core | `thosttraderapi.dll` |
| Linux | .NET Core / .NET 5+ | `thosttraderapi.so` |
| Cross-platform | .NET Standard | Platform-specific loading |

**Sources:** [readme.md:58]()

---

## C Binding (Direct Wrapper)

### Overview

The `ctpapi-c` binding provides a pure C interface to CTPAPI, useful for:
- Embedded systems without C++ runtime
- Legacy C applications
- Language bindings that work better with C than C++

### Key Components

| Component | Purpose | Technology |
|-----------|---------|------------|
| C header | C-compatible function declarations | Pure C header (`.h`) |
| Extern "C" wrapper | C linkage around C++ API | C++ with `extern "C"` |
| Opaque handles | Hide C++ implementation details | `void*` handles |
| Callback trampolines | Bridge C callbacks to C++ virtual functions | Function pointers |

### Build Process

The C binding provides the simplest wrapper:

1. Create `extern "C"` wrapper functions for all API methods
2. Use opaque pointers (`void*`) for C++ objects
3. Compile into a C-compatible shared library
4. Distribute header and library files

### API Design Pattern

The C binding uses an **opaque handle pattern**:

```c
// Opaque handle to C++ API object
typedef void* CTP_TraderApi;

// C-style API functions
CTP_TraderApi CTP_CreateTraderApi(const char* flow_path);
void CTP_DestroyTraderApi(CTP_TraderApi api);
int CTP_ReqUserLogin(CTP_TraderApi api, const CThostFtdcReqUserLoginField* req);
```

This pattern hides C++ implementation details while maintaining C compatibility.

**Sources:** [readme.md:54]()

---

## Distribution and Installation

### Installation Methods

Each language binding supports standard package management:

| Language | Package Manager | Installation Command Example |
|----------|----------------|------------------------------|
| **Java** | Maven / Gradle | `implementation 'cn.openctp:ctpapi:6.7.2'` |
| **Go** | Go modules | `go get github.com/openctp/ctpapi-go` |
| **Rust** | Cargo | `cargo add ctpapi-rust` |
| **C#** | NuGet | `Install-Package OpenCTP.CTPAPI` |
| **C** | Direct download | Manual installation of headers and libraries |

### File Distribution

All bindings include:
- **Language-specific wrapper code** (`.java`, `.go`, `.rs`, `.cs`, `.h` files)
- **Native libraries** (`thosttraderapi.dll/so`, `thostmduserapi.dll/so`)
- **Documentation** (API reference, usage examples)
- **Build scripts** (for building from source if needed)

Similar to the Python distribution model at [ctpapi-python/readme.md:31-36](), each binding packages both wrapper code and native libraries together.

**Sources:** [ctpapi-python/readme.md:9-15](), [readme.md:50-58]()

---

## Cross-Language Compatibility

### Adapter Swapping

A key feature of all language bindings is **DLL/SO swapping** to switch between brokers. This works identically across all languages:

```mermaid
graph TB
    subgraph "Application Code"
        JAVA_APP["Java Trading App"]
        GO_APP["Go Trading App"]
        RUST_APP["Rust Trading App"]
        CS_APP["C# Trading App"]
        C_APP["C Trading App"]
    end
    
    subgraph "Language Bindings"
        JAVA_API["Java JNI Wrapper"]
        GO_API["Go CGO Wrapper"]
        RUST_API["Rust FFI Wrapper"]
        CS_API["C# P/Invoke Wrapper"]
        C_API["C Extern Wrapper"]
    end
    
    subgraph "Swappable Native Libraries"
        CTP["thosttraderapi.dll<br/>CTP Production"]
        TTS["thosttraderapi_se.dll<br/>TTS Simulation"]
        XTP["thosttraderapi_xtp.dll<br/>XTP Stocks"]
    end
    
    JAVA_APP --> JAVA_API
    GO_APP --> GO_API
    RUST_APP --> RUST_API
    CS_APP --> CS_API
    C_APP --> C_API
    
    JAVA_API -.->|"Load"| CTP
    JAVA_API -.->|"OR"| TTS
    JAVA_API -.->|"OR"| XTP
    
    GO_API -.->|"Load"| CTP
    GO_API -.->|"OR"| TTS
    GO_API -.->|"OR"| XTP
    
    RUST_API -.->|"Load"| CTP
    RUST_API -.->|"OR"| TTS
    RUST_API -.->|"OR"| XTP
    
    CS_API -.->|"Load"| CTP
    CS_API -.->|"OR"| TTS
    CS_API -.->|"OR"| XTP
    
    C_API -.->|"Load"| CTP
    C_API -.->|"OR"| TTS
    C_API -.->|"OR"| XTP
```

**Broker Switching Across Languages**

Applications in **any language** can switch brokers by replacing the underlying native library, with **zero code changes**. This is the core value proposition of openctp's adapter pattern.

**Sources:** [readme.md:1-8]()

---

## Usage Pattern Comparison

### Common API Operations

The following table shows how common CTPAPI operations translate across languages:

| Operation | Java | Go | Rust | C# | C |
|-----------|------|----|----|----|----|
| **Create API** | `TraderApi.CreateFtdcTraderApi()` | `ctpapi.CreateTraderApi()` | `TraderApi::new()` | `TraderApi.CreateFtdcTraderApi()` | `CTP_CreateTraderApi()` |
| **Register Front** | `api.RegisterFront(addr)` | `api.RegisterFront(addr)` | `api.register_front(&addr)` | `api.RegisterFront(addr)` | `CTP_RegisterFront(api, addr)` |
| **Init** | `api.Init()` | `api.Init()` | `api.init()` | `api.Init()` | `CTP_Init(api)` |
| **Login** | `api.ReqUserLogin(req, reqID)` | `api.ReqUserLogin(req, reqID)` | `api.req_user_login(&req, reqID)` | `api.ReqUserLogin(req, reqID)` | `CTP_ReqUserLogin(api, req, reqID)` |
| **Implement SPI** | Extend `TraderSpi` class | Implement `TraderSpi` interface | Implement `TraderSpi` trait | Override `TraderSpi` methods | Register callback functions |

### Callback Implementation

Each language has its own idiomatic callback mechanism:

| Language | Callback Mechanism | Example |
|----------|-------------------|---------|
| **Java** | Override methods in Spi class | `class MySpi extends TraderSpi { @Override void OnRspUserLogin(...) }` |
| **Go** | Implement Spi interface | `type MySpi struct{} func (s *MySpi) OnRspUserLogin(...)` |
| **Rust** | Implement Spi trait | `impl TraderSpi for MySpi { fn on_rsp_user_login(...) }` |
| **C#** | Override virtual methods | `class MySpi : TraderSpi { override void OnRspUserLogin(...) }` |
| **C** | Register function pointers | `CTP_SetOnRspUserLogin(api, my_login_callback)` |

**Sources:** [ctpapi-python/readme.md:1-15]()

---

## Development Workflow

### Typical Development Path

```mermaid
graph LR
    SELECT["Select Language<br/>Java/Go/Rust/C#/C"]
    INSTALL["Install Binding<br/>Package Manager"]
    IMPLEMENT["Implement Spi<br/>Callbacks"]
    DEVELOP["Develop Strategy<br/>Same CTPAPI"]
    TEST["Test on TTS<br/>Simulation"]
    DEPLOY["Deploy to<br/>Production"]
    
    SELECT --> INSTALL
    INSTALL --> IMPLEMENT
    IMPLEMENT --> DEVELOP
    DEVELOP --> TEST
    TEST --> DEPLOY
    
    TEST -.->|"Refine"| DEVELOP
```

**Language Selection Considerations**

- **Java**: Enterprise environments, Android apps, large codebases
- **Go**: High-performance services, concurrent processing, cloud deployment
- **Rust**: Safety-critical systems, low-latency trading, systems programming
- **C#**: Windows desktop apps, .NET ecosystem, WPF/WinForms GUIs
- **C**: Embedded systems, legacy integration, minimal runtime requirements

All paths converge at the **same CTPAPI interface**, ensuring consistent behavior regardless of language choice.

**Sources:** [readme.md:1-8]()

---

## Building from Source

### General Build Steps

All language bindings can be built from source following a similar process to the Python bindings (documented in detail at [Build System and Compilation](#3.2)):

1. **Install dependencies**: CMake, Boost, C++ compiler, language-specific tools
2. **Clone repository**: `git clone https://github.com/openctp/openctp`
3. **Navigate to binding directory**: `cd ctpapi-{language}`
4. **Configure build**: Run CMake or language-specific build tool
5. **Compile**: Build native wrapper libraries
6. **Test**: Run example programs to verify installation

### Environment Variables

Similar to Python at [ctpapi-python/readme.md:26-27](), most bindings require:

| Variable | Purpose | Example |
|----------|---------|---------|
| `BOOST_INCLUDE` | Boost header directory | `E:\boost_1_73_0` |
| `BOOST_LIB` | Boost library directory | `E:\boost_1_73_0\stage\lib` |
| Language-specific | SDK paths | `JAVA_HOME`, `GOROOT`, etc. |

**Sources:** [ctpapi-python/readme.md:25-27](), [ctpopt-python/readme.md:25-27]()

---

## Troubleshooting Common Issues

### Native Library Loading

All language bindings may encounter library loading issues:

| Issue | Cause | Solution |
|-------|-------|----------|
| **Library not found** | Native DLL/SO not in search path | Place native libraries in same directory as executable |
| **Version mismatch** | Wrapper compiled for different CTPAPI version | Rebuild binding for correct version |
| **Architecture mismatch** | 32-bit wrapper with 64-bit library (or vice versa) | Ensure wrapper and library match (x86/x64) |
| **Missing dependencies** | Boost or C++ runtime not installed | Install required runtime libraries |

### Character Encoding

CTPAPI uses **GB2312 encoding** for Chinese text. All bindings handle conversion:

| Language | Internal Encoding | Binding Behavior |
|----------|-------------------|------------------|
| Java | UTF-16 | Automatic conversion via Boost Locale |
| Go | UTF-8 | Automatic conversion via Boost Locale |
| Rust | UTF-8 | Automatic conversion via Boost Locale |
| C# | UTF-16 | Automatic conversion via marshaling |
| C | Application-dependent | Manual conversion required |

The C binding requires **manual character set conversion** using `iconv` or similar libraries.

**Sources:** [ctpapi-python/readme.md:25]()

---

## Summary

All language bindings share the following characteristics:

1. **Unified Interface**: Same CTPAPI structure across all languages
2. **Adapter Compatibility**: Can use any broker adapter (CTP, TTS, XTP, etc.) via DLL swapping
3. **Similar Build Process**: CMake + Boost + language-specific FFI tools
4. **Character Encoding**: Automatic GB2312/UTF-8/UTF-16 conversion (except C)
5. **Standard Distribution**: Language-specific package managers

The choice of language depends on project requirements, but all provide full access to the complete CTPAPI functionality documented throughout this wiki.

**Sources:** [readme.md:46-58](), [ctpapi-python/readme.md:1-27]()

---

# Page: Client Applications

# Client Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)
- [widgets/README.md](widgets/README.md)
- [widgets/ViTrader/readme.md](widgets/ViTrader/readme.md)
- [widgets/ViTrader/thostmduserapi_se.dll](widgets/ViTrader/thostmduserapi_se.dll)
- [widgets/ViTrader/thosttraderapi_se.dll](widgets/ViTrader/thosttraderapi_se.dll)

</details>



## Purpose and Scope

This page provides an overview of the client application ecosystem built on the CTPAPI standard interface. These applications enable users to interact with trading systems through various interfaces suited to different workflows and user preferences.

Client applications in openctp fall into three main categories:
- **GUI Trading Clients**: Graphical applications for visual traders ([TickTrader](#4.1), [TickTraderMini](#4.3))
- **Command-Line Clients**: Terminal-based tools for power users ([ViTrader](#4.2))
- **Developer Tools**: Interactive utilities for testing and debugging (see [Interactive CLI Tools](#5.1))

For information about the underlying CTPAPI interface that all clients use, see [CTPAPI Standard Interface](#2.1). For details on building custom applications, see [Language Bindings](#3).

## Application Architecture

Client applications share a common architectural pattern: they instantiate CTPAPI objects and implement callback interfaces to interact with trading systems.

```mermaid
graph TB
    subgraph "Client Application Layer"
        TT["TickTrader<br/>(GUI)"]
        TTM["TickTraderMini<br/>(Lightweight GUI)"]
        VT["ViTrader<br/>(CLI)"]
    end
    
    subgraph "CTPAPI Interface Layer"
        TRADER["CThostFtdcTraderApi<br/>Trading Operations"]
        MD["CThostFtdcMdApi<br/>Market Data"]
        TRADER_SPI["CThostFtdcTraderSpi<br/>Callbacks"]
        MD_SPI["CThostFtdcMdSpi<br/>Callbacks"]
    end
    
    subgraph "Swappable DLL/SO Layer"
        CTP["thosttraderapi.dll/so<br/>CTP Production"]
        TTS["thosttraderapi_se.dll/so<br/>TTS Simulation"]
        XTP["thosttraderapi_xtp.dll/so<br/>Zhongtai Securities"]
        TORA["thosttraderapi_tora.dll/so<br/>Huaxin Securities"]
        OTHER["12+ other implementations"]
    end
    
    subgraph "Trading Systems"
        CTP_SYS["CTP Futures"]
        TTS_SYS["TTS 7x24/Sim/VIP"]
        XTP_SYS["XTP Stocks/Funds"]
        TORA_SYS["TORA Stocks/Options"]
        OTHER_SYS["Other Brokers"]
    end
    
    TT --> TRADER
    TT --> MD
    TT -.implements.-> TRADER_SPI
    TT -.implements.-> MD_SPI
    
    TTM --> TRADER
    TTM --> MD
    TTM -.implements.-> TRADER_SPI
    TTM -.implements.-> MD_SPI
    
    VT --> TRADER
    VT --> MD
    VT -.implements.-> TRADER_SPI
    VT -.implements.-> MD_SPI
    
    TRADER -.runtime link.-> CTP
    TRADER -.runtime link.-> TTS
    TRADER -.runtime link.-> XTP
    TRADER -.runtime link.-> TORA
    TRADER -.runtime link.-> OTHER
    
    MD -.runtime link.-> CTP
    MD -.runtime link.-> TTS
    MD -.runtime link.-> XTP
    MD -.runtime link.-> TORA
    MD -.runtime link.-> OTHER
    
    CTP --> CTP_SYS
    TTS --> TTS_SYS
    XTP --> XTP_SYS
    TORA --> TORA_SYS
    OTHER --> OTHER_SYS
```

**Key architectural points:**

1. All clients implement `CThostFtdcTraderSpi` and `CThostFtdcMdSpi` callback interfaces
2. Clients instantiate `CThostFtdcTraderApi` and `CThostFtdcMdApi` objects
3. The actual broker connection is determined by which DLL/SO file is loaded at runtime
4. No code changes are required to switch between brokers—only the DLL/SO file needs to be swapped

Sources: [readme.md:3-7](), [widgets/ViTrader/readme.md:5-9]()

## Client Application Types

### User Persona Mapping

```mermaid
graph LR
    subgraph "Visual Traders"
        CASUAL["Casual Traders<br/>Basic Operations"]
        ADVANCED["Advanced Traders<br/>Complex Strategies"]
    end
    
    subgraph "Power Users"
        TERMINAL["Terminal Users<br/>Keyboard Driven"]
    end
    
    subgraph "Developers"
        DEV["Strategy Developers<br/>API Testing"]
    end
    
    CASUAL --> TTM["TickTraderMini<br/>Lightweight<br/>Fast Launch"]
    ADVANCED --> TT["TickTrader<br/>Full Featured<br/>Point Pricing<br/>Auto Open/Close<br/>Charts<br/>Multi-Broker"]
    TERMINAL --> VT["ViTrader<br/>Vi-Style CLI<br/>Cross-Platform<br/>No Mouse Required"]
    DEV --> TOOLS["ctpcommand<br/>ctpoptcommand<br/>See page 5.1"]
```

Sources: [readme.md:5-6](), [widgets/ViTrader/readme.md:5-9]()

## Application Comparison

| Feature | TickTrader | TickTraderMini | ViTrader |
|---------|-----------|----------------|----------|
| **Interface** | Graphical (GUI) | Graphical (GUI) | Command-Line (TUI) |
| **Target Users** | Advanced traders | Casual traders | Power users, sysadmins |
| **Learning Curve** | Low | Very Low | Medium (Vi commands) |
| **Resource Usage** | Higher | Lower | Minimal |
| **Launch Speed** | Standard | Fast | Very Fast |
| **Point Pricing** | ✓ | Limited | ✓ |
| **Auto Open/Close** | ✓ | ✗ | Manual |
| **Charting** | ✓ | ✗ | ✗ |
| **Multi-Broker** | ✓ (manual DLL swap) | ✓ (integrated) | ✓ (manual DLL swap) |
| **Cross-Platform** | Windows | Windows | Windows/Linux/MacOS/FreeBSD |
| **Mouse Required** | Yes | Yes | No |
| **Keyboard Shortcuts** | Standard | Standard | Vi-style (hjkl, etc.) |
| **Remote SSH Access** | ✗ | ✗ | ✓ |
| **Detailed Documentation** | [Page 4.1](#4.1) | [Page 4.3](#4.3) | [Page 4.2](#4.2) |

Sources: [readme.md:5-6](), [widgets/ViTrader/readme.md:5-14]()

## Multi-Broker Support Through DLL Swapping

All client applications leverage openctp's adapter architecture to support multiple brokers without code changes.

### DLL Files for Different Brokers

| Broker/System | Trading DLL | Market Data DLL | Notes |
|---------------|-------------|-----------------|-------|
| **CTP Production** | `thosttraderapi.dll` | `thostmduserapi.dll` | Standard CTP futures |
| **TTS 7x24** | `thosttraderapi_se.dll` | `thostmduserapi_se.dll` | 24/7 multi-asset simulation |
| **TTS Standard Sim** | `thosttraderapi_sim.dll` | `thostmduserapi_sim.dll` | Market hours simulation |
| **TTS VIP Sim** | `thosttraderapi_vip.dll` | `thostmduserapi_vip.dll` | Advanced simulation |
| **Zhongtai XTP** | `thosttraderapi_xtp.dll` | `thostmduserapi_xtp.dll` | Stocks and funds |
| **Huaxin TORA** | `thosttraderapi_tora.dll` | `thostmduserapi_tora.dll` | Stocks |
| **Huaxin TORA_OPT** | `thosttraderapi_tora_opt.dll` | `thostmduserapi_tora_opt.dll` | Stock options |
| **Dongfang EMT** | `thosttraderapi_emt.dll` | `thostmduserapi_emt.dll` | Stocks and funds |
| **Dongfang OST** | `thosttraderapi_ost.dll` | `thostmduserapi_ost.dll` | Securities |
| **Interactive Brokers** | `thosttraderapi_ib.dll` | `thostmduserapi_ib.dll` | US/International markets |
| **QuantDo QDP** | `thosttraderapi_qdp.dll` | `thostmduserapi_qdp.dll` | High-speed futures |
| **Esunny TAP** | `thosttraderapi_tap.dll` | `thostmduserapi_tap.dll` | Futures and options |

### Switching Brokers

**TickTraderMini** integrates DLL swapping into its interface, allowing users to select brokers from a menu without manually managing files.

**TickTrader and ViTrader** require manual DLL swapping:

1. Close the application
2. Replace the DLL files in the application directory
3. Restart the application with new broker credentials

Example for ViTrader on Linux:
```bash
# Switch from CTP to TTS 7x24
cd ViTrader/
cp ../TTS-CTPAPI/lib/linux64/thosttraderapi_se.so ./thosttraderapi.so
cp ../TTS-CTPAPI/lib/linux64/thostmduserapi_se.so ./thostmduserapi.so
./ViTrader
```

Sources: [readme.md:5-6](), [readme.md:12-38](), [widgets/ViTrader/readme.md:7-9]()

## Common Client Capabilities

### Trading Operations
All clients support the core trading workflow:
- Authentication and login
- Instrument queries
- Order submission (limit and market orders)
- Order cancellation
- Position management
- Account and balance queries
- Settlement information retrieval

For detailed operation flow, see [Trading Operations Reference](#7).

### Market Data
All clients can:
- Subscribe to real-time market data
- Display bid/ask prices
- Show volume and turnover
- Track price movements
- Handle tick-by-tick updates

### Order Management
Standard order lifecycle handling:
- Order insertion
- Order status updates (pending, filled, cancelled, rejected)
- Partial fill tracking
- Error handling and notifications

Sources: [readme.md:64]()

## File Structure in Repository

```mermaid
graph TB
    ROOT["openctp repository root"]
    WIDGETS["widgets/"]
    VT_DIR["widgets/ViTrader/"]
    TT_DIR["TickTrader<br/>(external release)"]
    TTM_DIR["TickTraderMini<br/>(external release)"]
    
    ROOT --> WIDGETS
    WIDGETS --> VT_DIR
    WIDGETS --> README["README.md"]
    
    VT_DIR --> VT_README["readme.md"]
    VT_DIR --> VT_SRC["source code"]
    VT_DIR --> VT_MAKE["makefile"]
    VT_DIR --> VT_DLLS["*.dll/*.so files"]
    
    ROOT -.-> TT_DIR
    ROOT -.-> TTM_DIR
    
    style VT_DIR fill:#f9f9f9
    style TT_DIR fill:#e9e9e9
    style TTM_DIR fill:#e9e9e9
```

**Repository Contents:**
- **ViTrader**: Full source code available in [widgets/ViTrader/]()
- **TickTrader**: Binary distribution available from openctp.cn
- **TickTraderMini**: Binary distribution available from openctp.cn

Sources: [readme.md:60](), [widgets/README.md:1-8]()

## Simulation Environment Support

All clients can connect to openctp's three simulation environments:

| Environment | Availability | Supported Instruments | Use Case |
|-------------|--------------|----------------------|----------|
| **7x24** | 24/7 | Futures, Options, Stocks, Funds, Bonds, Stock Options, Hong Kong Stocks, US Stocks | Multi-asset strategy testing |
| **Standard Sim** | Market hours | Futures, Options | Realistic simulation |
| **VIP Sim** | Market hours | Futures, Options | Advanced features |

The **TTS 7x24 environment** is particularly valuable because it:
- Operates continuously (no market hour restrictions)
- Supports 8 different asset classes
- Allows testing of multi-asset strategies
- Provides risk-free experimentation

Sources: [readme.md:75]()

## Selection Guide

**Choose TickTrader if:**
- You need a full-featured graphical interface
- Point pricing and auto open/close are important
- You want charting capabilities
- You primarily use Windows
- You're comfortable manually swapping DLLs for different brokers

**Choose TickTraderMini if:**
- You want a lightweight, fast-launching GUI
- You need basic trading operations
- You want easy broker switching through the interface
- You value simplicity over advanced features
- You primarily use Windows

**Choose ViTrader if:**
- You're comfortable with terminal interfaces and Vi commands
- You need cross-platform support (Linux, MacOS, FreeBSD)
- You prefer keyboard-driven workflows
- You need remote access via SSH
- You want minimal resource usage
- You're a power user or system administrator

**Choose ctpcommand/ctpoptcommand if:**
- You're a developer testing the API
- You need an interactive REPL for exploration
- You're debugging order flows
- See [Interactive CLI Tools](#5.1) for details

Sources: [readme.md:5-6](), [widgets/ViTrader/readme.md:5-14]()

## Next Steps

- For detailed TickTrader features and usage, see [TickTrader GUI Client](#4.1)
- For ViTrader commands and keyboard shortcuts, see [ViTrader Command-Line Client](#4.2)
- For TickTraderMini setup and configuration, see [TickTraderMini](#4.3)
- For developer tools and API testing, see [Interactive CLI Tools](#5.1)
- For building custom applications, see [Language Bindings](#3)

Sources: [readme.md:1-110](), [widgets/ViTrader/readme.md:1-75](), [widgets/README.md:1-8]()

---

# Page: TickTrader GUI Client

# TickTrader GUI Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



TickTrader is a full-featured graphical trading client developed by openctp. It provides a comprehensive user interface for trading operations across multiple trading systems through the CTPAPI compatibility layer. The application supports advanced features including point pricing, automatic position management, charting capabilities, and multi-broker connectivity.

For the lightweight TickTraderMini client, see page 4.3. For command-line trading, see page 4.2 (ViTrader).

## Overview

TickTrader is designed as a production-ready trading client that leverages openctp's CTPAPI compatibility technology to provide unified access to diverse trading systems. The application eliminates the need for separate clients for different brokers by implementing a single interface that works across all supported backends through DLL/SO swapping.

### TickTrader Architecture

```mermaid
graph TB
    subgraph "TickTrader Application Layer"
        UI["GUI Interface"]
        ORDER_MGT["Order Management"]
        POSITION_MGT["Position Management"]
        CHART_ENGINE["Chart Engine"]
        PRICING_ENGINE["Point Pricing Engine"]
        AUTO_TRADE["Auto Open/Close Logic"]
    end
    
    subgraph "CTPAPI Interface Layer"
        TRADER_API["CThostFtdcTraderApi"]
        MD_API["CThostFtdcMdApi"]
        TRADER_SPI["CThostFtdcTraderSpi"]
        MD_SPI["CThostFtdcMdSpi"]
    end
    
    subgraph "Swappable Adapter DLLs"
        DLL_CTP["thosttraderapi.dll<br/>(CTP)"]
        DLL_TTS["thosttraderapi_se.dll<br/>(TTS)"]
        DLL_XTP["thosttraderapi_xtp.dll<br/>(XTP)"]
        DLL_TORA["thosttraderapi_tora.dll<br/>(TORA)"]
        DLL_QDP["thosttraderapi_qdp.dll<br/>(QDP)"]
        DLL_TAP["thosttraderapi_tap.dll<br/>(TAP)"]
        DLL_CTPOPT["soptthosttraderapi.dll<br/>(CTPOPT)"]
    end
    
    subgraph "Backend Trading Systems"
        CTP["CTP Futures"]
        TTS["TTS Simulation"]
        XTP["Zhongtai XTP"]
        TORA["Huaxin TORA"]
        QDP["QuantDo QDP"]
        TAP["Esunny TAP"]
        CTPOPT["CTP Stock Options"]
    end
    
    UI --> ORDER_MGT
    UI --> POSITION_MGT
    UI --> CHART_ENGINE
    UI --> PRICING_ENGINE
    
    ORDER_MGT --> TRADER_API
    POSITION_MGT --> TRADER_API
    CHART_ENGINE --> MD_API
    PRICING_ENGINE --> TRADER_API
    AUTO_TRADE --> TRADER_API
    
    TRADER_API -.->|Runtime Link| DLL_CTP
    TRADER_API -.->|Runtime Link| DLL_TTS
    TRADER_API -.->|Runtime Link| DLL_XTP
    TRADER_API -.->|Runtime Link| DLL_TORA
    TRADER_API -.->|Runtime Link| DLL_QDP
    TRADER_API -.->|Runtime Link| DLL_TAP
    TRADER_API -.->|Runtime Link| DLL_CTPOPT
    
    MD_API -.->|Runtime Link| DLL_CTP
    MD_API -.->|Runtime Link| DLL_TTS
    MD_API -.->|Runtime Link| DLL_XTP
    MD_API -.->|Runtime Link| DLL_TORA
    
    DLL_CTP --> CTP
    DLL_TTS --> TTS
    DLL_XTP --> XTP
    DLL_TORA --> TORA
    DLL_QDP --> QDP
    DLL_TAP --> TAP
    DLL_CTPOPT --> CTPOPT
```

**TickTrader Architecture**

The diagram shows TickTrader's modular architecture. The application layer contains specialized engines for different trading functions. These communicate with the standard CTPAPI interfaces (`CThostFtdcTraderApi` and `CThostFtdcMdApi`), which dynamically link to swappable adapter DLLs. Each DLL implements the CTPAPI interface for a specific backend system, enabling multi-broker support without code changes.

Sources: [readme.md:70-70]()

## Core Features

TickTrader implements several advanced trading features that distinguish it from basic trading clients:

### Point Pricing (点价下单)

Point pricing allows traders to specify order prices using tick offsets from the current market price rather than absolute price values. This feature is particularly useful for rapid order placement in volatile markets.

### Auto Open/Close (自动开平)

The automatic position management system determines whether orders should open new positions or close existing positions based on current holdings. This eliminates manual specification of offset flags and reduces errors in position management.

### Charting Capabilities (图表)

TickTrader includes integrated charting functionality for visualizing market data and price movements directly within the trading interface. This provides real-time visual feedback for trading decisions.

### Multi-Broker Support

The application supports seamless switching between different trading systems by swapping the underlying CTPAPI DLL/SO files. This enables testing in simulation environments and deployment to production without application changes.

Sources: [readme.md:70-70]()

## Supported Trading Systems

TickTrader provides compatibility with the following trading systems through openctp's CTPAPI adapter technology:

| Trading System | Asset Classes | Adapter DLL | Description |
|---------------|---------------|-------------|-------------|
| **CTP** | Futures, Options | `thosttraderapi.dll` | Shanghai Futures Exchange CTP production system |
| **TTS** | Multi-asset | `thosttraderapi_se.dll` | OpenCTP simulation environment (7x24, Sim, VIP) |
| **XTP** | Stocks, Funds | `thosttraderapi_xtp.dll` | Zhongtai Securities XTP system |
| **TORA** | Stocks, Options | `thosttraderapi_tora.dll` | Huaxin Securities TORA Qidian system |
| **QDP** | Futures | `thosttraderapi_qdp.dll` | QuantDo QDP high-performance system |
| **TAP** | Futures, Options | `thosttraderapi_tap.dll` | Esunny TAP trading system |
| **CTPOPT** | Stock Options | `soptthosttraderapi.dll` | CTP stock options system |

### Switching Between Trading Systems

To switch between different trading systems:

1. Close TickTrader if running
2. Replace the DLL/SO files in the application directory with the desired adapter
3. Update configuration file with connection parameters for the target system
4. Restart TickTrader

The application code remains unchanged; only the underlying adapter library is swapped.

Sources: [readme.md:70-70]()

## User Interface Overview

TickTrader provides a comprehensive graphical interface organized into functional areas:

### Main Interface Components

```mermaid
graph TB
    subgraph "TickTrader Main Window"
        MENU["Menu Bar<br/>(Connection, Settings, Tools)"]
        TOOLBAR["Toolbar<br/>(Quick Actions)"]
        
        subgraph "Market Data Area"
            QUOTES["Market Quotes Panel"]
            CHART["Price Chart Panel"]
        end
        
        subgraph "Trading Area"
            ORDER_PANEL["Order Entry Panel<br/>(Point Pricing, Auto Open/Close)"]
            QUICK_TRADE["Quick Trade Buttons"]
        end
        
        subgraph "Account Area"
            POSITIONS["Position Monitor"]
            ORDERS["Order Monitor"]
            TRADES["Trade History"]
            ACCOUNT["Account Summary"]
        end
        
        STATUS["Status Bar<br/>(Connection Status, Messages)"]
    end
    
    MENU --> TOOLBAR
    TOOLBAR --> QUOTES
    TOOLBAR --> CHART
    TOOLBAR --> ORDER_PANEL
    
    ORDER_PANEL --> QUICK_TRADE
    
    QUOTES -.->|Selected Instrument| ORDER_PANEL
    QUOTES -.->|Selected Instrument| CHART
    
    ORDER_PANEL -.->|Order Events| ORDERS
    ORDERS -.->|Trade Events| TRADES
    TRADES -.->|Position Update| POSITIONS
    POSITIONS -.->|Account Update| ACCOUNT
```

**TickTrader Interface Layout**

The interface is divided into three main areas: Market Data (quotes and charts), Trading (order entry and execution), and Account (positions, orders, trades, account summary). Components communicate through event notifications to maintain synchronized state.

Sources: [readme.md:70-71]()

### Key Interface Features

**Market Quotes Panel**: Displays real-time bid/ask quotes, last price, volume, and other market data for subscribed instruments. Clicking an instrument populates the order entry panel.

**Price Chart Panel**: Integrated charting displaying candlestick charts, indicators, and visual analysis tools for selected instruments.

**Order Entry Panel**: Supports multiple order types with point pricing (tick offset) and absolute pricing modes. Auto open/close logic determines position offset flags automatically.

**Position Monitor**: Real-time display of open positions with P&L calculation, including today's positions, historical positions, and combined views.

**Order Monitor**: Live tracking of pending orders, filled orders, cancelled orders, and rejected orders with filtering capabilities.

**Account Summary**: Displays account balance, available funds, margin usage, risk metrics, and other account-level information.

Sources: [readme.md:70-71]()

## Configuration

TickTrader uses configuration files to manage connection settings, user preferences, and system parameters. The configuration system supports profiles for different trading environments.

### Configuration File Structure

Configuration settings are typically stored in INI or JSON format in the application directory. Key configuration sections include:

**Connection Configuration**:
- Trading front-end server address and port
- Market data server address and port  
- Broker ID
- Authentication credentials (AppID, AuthCode)
- User login credentials

**Application Settings**:
- Default order parameters
- Point pricing tick size
- Risk management settings
- Interface layout preferences
- Chart display preferences

**Adapter Selection**:
- Specification of which CTPAPI adapter DLL to load
- Adapter-specific parameters

### Environment Profiles

TickTrader supports multiple configuration profiles for different environments:

| Profile | Use Case | Typical Settings |
|---------|----------|------------------|
| **Production** | Live trading | Production CTP servers, real credentials |
| **TTS-7x24** | 24/7 testing | TTS 7x24 servers, test credentials |
| **TTS-Sim** | Market hours testing | TTS standard sim servers |
| **TTS-VIP** | Advanced testing | TTS VIP sim servers |

Profiles can be switched from the application menu, enabling rapid environment transitions during development and testing phases.

Sources: [readme.md:70-70]()

## Trading Workflow

TickTrader supports the complete trading lifecycle from market data subscription to order execution and position management.

### Typical Trading Session

```mermaid
sequenceDiagram
    participant User
    participant TickTrader
    participant CThostFtdcTraderApi
    participant CThostFtdcMdApi
    participant Backend as "Trading Backend<br/>(CTP/TTS/XTP/etc)"
    
    User->>TickTrader: Launch Application
    TickTrader->>CThostFtdcTraderApi: CreateFtdcTraderApi()
    TickTrader->>CThostFtdcMdApi: CreateFtdcMdApi()
    
    User->>TickTrader: Select Profile & Connect
    TickTrader->>CThostFtdcTraderApi: Init(), RegisterFront()
    TickTrader->>CThostFtdcMdApi: Init(), RegisterFront()
    
    Backend-->>TickTrader: OnFrontConnected()
    TickTrader->>Backend: ReqAuthenticate()
    Backend-->>TickTrader: OnRspAuthenticate()
    TickTrader->>Backend: ReqUserLogin()
    Backend-->>TickTrader: OnRspUserLogin()
    
    TickTrader->>Backend: ReqQryInstrument()
    Backend-->>TickTrader: OnRspQryInstrument()
    TickTrader->>Backend: ReqQryTradingAccount()
    Backend-->>TickTrader: OnRspQryTradingAccount()
    TickTrader->>Backend: ReqQryInvestorPosition()
    Backend-->>TickTrader: OnRspQryInvestorPosition()
    
    User->>TickTrader: Subscribe Market Data
    TickTrader->>CThostFtdcMdApi: SubscribeMarketData()
    Backend-->>TickTrader: OnRtnDepthMarketData()
    TickTrader->>TickTrader: Update Quotes Panel
    TickTrader->>TickTrader: Update Chart
    
    User->>TickTrader: Select Instrument & Enter Order
    TickTrader->>TickTrader: Calculate Price<br/>(Point Pricing)
    TickTrader->>TickTrader: Determine Offset<br/>(Auto Open/Close)
    User->>TickTrader: Submit Order
    TickTrader->>Backend: ReqOrderInsert()
    Backend-->>TickTrader: OnRtnOrder()<br/>(Order Status)
    TickTrader->>TickTrader: Update Order Monitor
    Backend-->>TickTrader: OnRtnTrade()<br/>(Trade Executed)
    TickTrader->>TickTrader: Update Trade History
    TickTrader->>TickTrader: Update Position Monitor
    TickTrader->>TickTrader: Update Account Summary
    
    User->>TickTrader: Disconnect
    TickTrader->>CThostFtdcTraderApi: Release()
    TickTrader->>CThostFtdcMdApi: Release()
```

**Trading Session Sequence**

The diagram shows the interaction flow between the user, TickTrader application, CTPAPI interfaces (`CThostFtdcTraderApi`, `CThostFtdcMdApi`), and the backend trading system. Key phases include initialization, authentication/login, data queries, market data subscription, order entry with point pricing and auto open/close logic, and order execution with position updates.

Sources: [readme.md:70-70]()

### Point Pricing Workflow

When point pricing is enabled:

1. User selects an instrument from the market quotes panel
2. User specifies tick offset (e.g., +2 ticks from ask, -1 tick from bid)
3. TickTrader calculates the actual order price based on current market data and tick size
4. Order is submitted with the calculated absolute price
5. If market moves, user can adjust tick offset rather than recalculating prices manually

This feature is particularly useful for algorithmic order placement and rapid trading in volatile markets.

### Auto Open/Close Logic

When auto open/close is enabled:

1. TickTrader maintains real-time position state for all instruments
2. On order entry, the system checks current position:
   - If no position exists: offset flag set to `THOST_FTDC_OF_Open` (open)
   - If long position exists and order is sell: offset flag set to `THOST_FTDC_OF_Close` or `THOST_FTDC_OF_CloseToday` (close)
   - If short position exists and order is buy: offset flag set to `THOST_FTDC_OF_Close` or `THOST_FTDC_OF_CloseToday` (close)
3. User is freed from manually tracking positions and specifying offset flags

This automation reduces order entry errors and simplifies the trading workflow.

Sources: [readme.md:70-70]()

## Access and Availability

Both TickTrader and TickTraderMini are available through the OpenCTP platform website. They provide user-friendly alternatives to command-line trading tools while maintaining the same level of system compatibility and functionality.

The applications are designed to serve both simulation and production trading environments, supporting the full range of OpenCTP's trading system integrations.

Sources: [readme.md:4-4]()

---

# Page: ViTrader Command-Line Client

# ViTrader Command-Line Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [widgets/README.md](widgets/README.md)
- [widgets/ViTrader/readme.md](widgets/ViTrader/readme.md)
- [widgets/ViTrader/thostmduserapi_se.dll](widgets/ViTrader/thostmduserapi_se.dll)
- [widgets/ViTrader/thosttraderapi_se.dll](widgets/ViTrader/thosttraderapi_se.dll)

</details>



## Purpose and Scope

This document describes **ViTrader**, a keyboard-driven command-line trading client that provides a Vi-style interface for futures and securities trading. ViTrader is designed for power users who prefer terminal-based workflows and keyboard navigation over graphical interfaces.

For graphical trading clients, see [TickTrader GUI Client](#4.1). For interactive API exploration tools, see [Interactive CLI Tools](#5.1).

**Sources:** [widgets/ViTrader/readme.md:1-8](), [widgets/README.md:5-8]()

---

## Overview

ViTrader is a command-line CTP trading client developed by openctp that integrates market data viewing and order execution in a single terminal interface. The application follows Vi editor conventions for navigation and operation, making it highly efficient for users familiar with keyboard-driven workflows.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Interface Paradigm** | Vi-style keyboard commands, no mouse required |
| **Trading Mode** | Automatic open/close position management |
| **Order Entry** | "One Click Order" point pricing with modification support |
| **Platform Support** | Windows, Linux, MacOS, FreeBSD |
| **Broker Compatibility** | CTP native + 13+ brokers via CTPAPI adapters |
| **Window System** | Multi-window interface (main, order entry, positions, funds, orders, trades, logs) |

The client connects to trading systems through the standard CTPAPI interface, allowing users to swap between production CTP, simulation environments (TTS), or alternative brokers by simply replacing the underlying DLL/SO files.

**Sources:** [widgets/ViTrader/readme.md:5-14]()

---

## Architecture and Integration

```mermaid
graph TB
    subgraph "User Layer"
        USER["User"]
        KEYBOARD["Keyboard Input<br/>Vi-style Commands"]
    end
    
    subgraph "ViTrader Application"
        MAIN["Main Window<br/>Market Data Display"]
        ORDER["Order Entry Window<br/>Price Grid"]
        POS["Position Window"]
        FUND["Fund Window"]
        ORDERS["Orders Window"]
        TRADES["Trades Window"]
        LOG["Log Window"]
        
        INPUT["Input Parser<br/>Command Processor"]
        DISPLAY["Display Manager<br/>Window Renderer"]
    end
    
    subgraph "CTPAPI Interface Layer"
        TRADER["CThostFtdcTraderApi<br/>Trading Operations"]
        MD["CThostFtdcMdApi<br/>Market Data"]
        SPI_T["CThostFtdcTraderSpi<br/>Trading Callbacks"]
        SPI_M["CThostFtdcMdSpi<br/>Market Data Callbacks"]
    end
    
    subgraph "Backend Systems"
        CTP["CTP Production"]
        TTS["TTS Simulation<br/>thostmduserapi_se.dll"]
        XTP["XTP via Adapter"]
        OTHER["Other Brokers<br/>via Adapters"]
    end
    
    USER --> KEYBOARD
    KEYBOARD --> INPUT
    
    INPUT --> MAIN
    INPUT --> ORDER
    INPUT --> POS
    INPUT --> FUND
    INPUT --> ORDERS
    INPUT --> TRADES
    INPUT --> LOG
    
    MAIN --> DISPLAY
    ORDER --> DISPLAY
    POS --> DISPLAY
    FUND --> DISPLAY
    ORDERS --> DISPLAY
    TRADES --> DISPLAY
    LOG --> DISPLAY
    
    DISPLAY --> USER
    
    INPUT --> TRADER
    INPUT --> MD
    
    SPI_T --> DISPLAY
    SPI_M --> DISPLAY
    
    TRADER -.-> CTP
    TRADER -.-> TTS
    TRADER -.-> XTP
    TRADER -.-> OTHER
    
    MD -.-> CTP
    MD -.-> TTS
    MD -.-> XTP
    MD -.-> OTHER
    
    style INPUT fill:#f9f9f9
    style DISPLAY fill:#f9f9f9
    style TRADER fill:#e8e8e8
    style MD fill:#e8e8e8
```

**Diagram: ViTrader System Architecture**

The architecture follows a clean separation:

1. **User Layer**: Vi-style keyboard commands drive all interactions
2. **Application Layer**: Window management and command processing
3. **CTPAPI Interface**: Standard trading and market data APIs
4. **Backend Layer**: Swappable broker connections via DLL/SO replacement

**Sources:** [widgets/ViTrader/readme.md:7-10]()

---

## Compilation and Setup

### Build Requirements

The application requires standard C++ build tools and CTPAPI headers/libraries.

### Platform-Specific Build Commands

| Platform | Command |
|----------|---------|
| **Linux/MacOS** | `make` |
| **Windows** | `nmake -f makefile.win32` |

The build process links against the CTPAPI libraries (`thosttraderapi` and `thostmduserapi`) and produces a standalone executable.

### Broker Configuration

ViTrader determines the connected broker system based on which CTPAPI DLL/SO files are present in the application directory:

- **CTP Production**: `thosttraderapi.dll/so`, `thostmduserapi.dll/so`
- **TTS Simulation**: `thosttraderapi_se.dll/so`, `thostmduserapi_se.dll/so`
- **XTP (Zhongtai)**: `thosttraderapi_xtp.dll/so`, `thostmduserapi_xtp.dll/so`
- **Other Brokers**: Corresponding adapter DLL/SO files

No code changes are required when switching brokers—simply replace the library files.

**Sources:** [widgets/ViTrader/readme.md:15-17](), [widgets/ViTrader/thostmduserapi_se.dll:1]()

---

## User Interface Windows

```mermaid
graph LR
    subgraph "Window System"
        W1["Main Window<br/>Key: 1/F1<br/>Market Data View"]
        W4["Order Entry Window<br/>Key: Enter/4/F4<br/>Price Grid & Order Execution"]
        W5["Position Window<br/>Key: 5/F5<br/>Current Positions"]
        W6["Fund Window<br/>Key: 6/F6<br/>Account Balance"]
        W7["Order Window<br/>Key: 7/F7<br/>Pending Orders"]
        W8["Trade Window<br/>Key: 8/F8<br/>Filled Orders"]
        W9["Log Window<br/>Key: 9/F9<br/>System Messages"]
    end
    
    W1 -.->|"Enter or 4gt"| W4
    W1 -.->|"5gt or F5"| W5
    W1 -.->|"6gt or F6"| W6
    W1 -.->|"7gt or F7"| W7
    W1 -.->|"8gt or F8"| W8
    W1 -.->|"9gt or F9"| W9
    
    W4 -.->|"1gt or F1"| W1
    W5 -.->|"1gt or F1"| W1
    W6 -.->|"1gt or F1"| W1
    W7 -.->|"1gt or F1"| W1
    W8 -.->|"1gt or F1"| W1
    W9 -.->|"1gt or F1"| W1
    
    style W1 fill:#f9f9f9
    style W4 fill:#f0f0f0
```

**Diagram: Window Navigation Structure**

### Window Overview

| Window ID | Shortcut | Function | Primary Use Case |
|-----------|----------|----------|------------------|
| **1 (Main)** | `1gt`, `F1` | Market data display | Monitor quotes, select contracts |
| **4 (Order Entry)** | `Enter`, `4gt`, `F4` | Price grid interface | Execute trades at specific prices |
| **5 (Position)** | `5gt`, `F5` | Position summary | View current holdings |
| **6 (Fund)** | `6gt`, `F6` | Account balance | Monitor available capital |
| **7 (Order)** | `7gt`, `F7` | Pending orders | Manage active orders |
| **8 (Trade)** | `8gt`, `F8` | Trade history | View filled orders |
| **9 (Log)** | `9gt`, `F9` | System logs | Debug and monitor system events |

The `gt` suffix follows Vi's tab navigation convention (e.g., `5gt` means "go to tab 5").

**Sources:** [widgets/ViTrader/readme.md:48-56]()

---

## Navigation Commands

### Universal Movement Commands

All windows share the following Vi-style navigation commands:

| Command | Function | Vi Equivalent |
|---------|----------|---------------|
| **j, k, h, l** | Down, Up, Left, Right | Standard Vi directions |
| **Arrow keys** | Directional movement | Alternative to hjkl |
| **f, b** | Page down, Page up | Forward/backward pages |
| **u, d** | Half-page down/up | `^d`, `^u` in Vi |
| **y, e** | Line scroll down/up | `^y`, `^e` in Vi |
| **H, M, L** | Top, Middle, Bottom of screen | Screen positioning |
| **gg, G** | First, Last item | List boundary navigation |

### Multiplier Prefix

Commands can be prefixed with numbers for repetition:

- `3j` - Move down 3 rows
- `5i` - Place 5 lots
- `10u` - Cancel 10 orders

This follows Vi's count prefix convention.

**Sources:** [widgets/ViTrader/readme.md:19-26](), [widgets/ViTrader/readme.md:68-72]()

---

## Contract Selection and Display

### Contract Selection Workflow

```mermaid
sequenceDiagram
    participant User
    participant Main["Main Window"]
    participant Selector["Contract Selector<br/>(/ command)"]
    participant CTPAPI["CTPAPI<br/>Query Interface"]
    
    User->>Main: Press '/' in main or order window
    Main->>Selector: Display contract selector window
    Note over Selector: Lower right corner display
    
    User->>Selector: Type contract code (e.g., "IF")
    Selector->>Selector: Auto-match contracts
    Note over Selector: Real-time filtering
    
    User->>Selector: Press Enter to confirm
    Selector->>CTPAPI: QryInstrument(selected)
    CTPAPI-->>Main: Instrument details + market data
    Main->>User: Display selected contract
    
    alt Cancel
        User->>Selector: Press ESC
        Selector->>Main: Return without selection
    end
```

**Diagram: Contract Selection Sequence**

### Contract Selection Commands

| Command | Function | Window Context |
|---------|----------|----------------|
| **/** | Open contract selector | Main window, Order entry window |
| **Type text** | Auto-match contract codes | Contract selector |
| **Enter** | Confirm selection | Contract selector |
| **ESC** | Cancel selection | Contract selector |

### Small Window Commands

Within the contract selector and other popup windows:

| Command | Function |
|---------|----------|
| **^p, ^n** | Previous/next item |
| **Arrow keys** | Navigate items |
| **^h, Backspace** | Delete input character |

**Sources:** [widgets/ViTrader/readme.md:27-31](), [widgets/ViTrader/readme.md:44-46]()

### Column Display Customization

The main window supports customizable column display:

| Command | Function |
|---------|----------|
| **v** | Enter column adjustment mode |
| **j, k** | Navigate columns |
| **Space** | Toggle column visibility |
| **+, -** | Adjust column position |
| **ESC** | Return to main window |

### Trading Parameters Display

| Command | Function |
|---------|----------|
| **Space** | Display contract trading parameters |
| **ESC** | Return to main window |

Trading parameters include margin rates, commission rates, lot size, tick size, and trading hours.

**Sources:** [widgets/ViTrader/readme.md:33-41]()

---

## Order Entry and Execution

### Order Entry Interface Layout

```mermaid
graph TB
    subgraph "Order Entry Window Grid"
        direction LR
        
        BUY_COL["Buy Side Column<br/>Move: h or Left Arrow"]
        PRICE_GRID["Price Ladder<br/>Move: j/k or Up/Down<br/>Select Price Level"]
        SELL_COL["Sell Side Column<br/>Move: l or Right Arrow"]
        
        BUY_COL --- PRICE_GRID
        PRICE_GRID --- SELL_COL
    end
    
    subgraph "Order Actions at Selected Cell"
        ORDER_LIMIT["i: Place Limit Order<br/>At selected price"]
        ORDER_MARKET["I: Place Market Order<br/>Best available price"]
        CANCEL_CELL["u: Cancel Orders<br/>At this price level"]
        CANCEL_ALL["U: Cancel All Orders<br/>For this contract"]
        MODIFY["x then p: Modify Order<br/>Move price level"]
        REVERSE["r: Reverse Position<br/>At opponent price"]
        REVERSE_LIMIT["R: Reverse Position<br/>At limit price"]
    end
    
    PRICE_GRID --> ORDER_LIMIT
    PRICE_GRID --> ORDER_MARKET
    PRICE_GRID --> CANCEL_CELL
    PRICE_GRID --> CANCEL_ALL
    PRICE_GRID --> MODIFY
    PRICE_GRID --> REVERSE
    PRICE_GRID --> REVERSE_LIMIT
    
    style PRICE_GRID fill:#f9f9f9
    style ORDER_LIMIT fill:#e8f4e8
    style ORDER_MARKET fill:#e8f4e8
```

**Diagram: Order Entry Interface Structure**

### Trading Commands

| Category | Command | Function | Details |
|----------|---------|----------|---------|
| **Direction** | `h` or `←` | Select Buy side | Position cursor on buy column |
| | `l` or `→` | Select Sell side | Position cursor on sell column |
| **Price Selection** | `j` or `↓` | Move down price ladder | Lower price |
| | `k` or `↑` | Move up price ladder | Higher price |
| | Page keys | Jump price levels | `f`, `b`, `u`, `d` |
| **Order Placement** | `i` | Place limit order | At selected price |
| | `I` | Place market order | Best available price |
| **Order Cancellation** | `u` | Cancel at price | All orders at selected price |
| | `U` | Cancel all orders | All pending orders for contract |
| **Order Modification** | `x` then `p` | Modify order price | Move cursor to new price, press `p` |
| | `ESC` | Cancel modification | Abort modification operation |
| **Position Reversal** | `r` | Reverse at opponent price | Close and reverse direction |
| | `R` | Reverse at limit price | Close and reverse at price limit |

### Automatic Open/Close Mode

ViTrader implements automatic position offset management:

- **No manual offset flag specification**: System automatically determines whether to open or close positions
- **Smart position tracking**: Maintains position state per contract and direction
- **Automatic netting**: Opposite direction orders automatically close existing positions before opening new ones

**Sources:** [widgets/ViTrader/readme.md:11](), [widgets/ViTrader/readme.md:58-67]()

---

## Trading Operations Workflow

```mermaid
sequenceDiagram
    participant User
    participant OrderWindow["Order Entry Window"]
    participant PosManager["Position Manager"]
    participant TraderAPI["CThostFtdcTraderApi"]
    participant Exchange["Exchange System"]
    
    Note over User,Exchange: Order Placement Flow
    
    User->>OrderWindow: Navigate to price (j/k)
    User->>OrderWindow: Select direction (h/l)
    User->>OrderWindow: Press 'i' (limit order)
    
    OrderWindow->>PosManager: Check current position
    PosManager-->>OrderWindow: Position state
    
    alt Opening new position
        OrderWindow->>TraderAPI: ReqOrderInsert(OPEN)
    else Closing existing position
        OrderWindow->>TraderAPI: ReqOrderInsert(CLOSE)
    end
    
    TraderAPI->>Exchange: Submit order
    Exchange-->>TraderAPI: OnRtnOrder(submitted)
    TraderAPI-->>OrderWindow: Update order display
    
    Note over User,Exchange: Order Modification Flow
    
    User->>OrderWindow: Press 'x' on order cell
    OrderWindow->>OrderWindow: Enter modification mode
    User->>OrderWindow: Navigate to new price
    User->>OrderWindow: Press 'p' to confirm
    
    OrderWindow->>TraderAPI: ReqOrderAction(CANCEL old)
    TraderAPI->>Exchange: Cancel old order
    Exchange-->>TraderAPI: OnRtnOrder(cancelled)
    
    OrderWindow->>TraderAPI: ReqOrderInsert(new price)
    TraderAPI->>Exchange: Submit new order
    Exchange-->>TraderAPI: OnRtnOrder(submitted)
    
    Note over User,Exchange: Position Reversal Flow
    
    User->>OrderWindow: Press 'r' (reverse)
    OrderWindow->>PosManager: Get current position
    PosManager-->>OrderWindow: Position qty and direction
    
    OrderWindow->>TraderAPI: ReqOrderInsert(CLOSE + reverse qty)
    TraderAPI->>Exchange: Submit closing + opening order
    Exchange-->>TraderAPI: OnRtnTrade(filled)
    TraderAPI-->>PosManager: Update position
    PosManager-->>OrderWindow: New position state
```

**Diagram: Trading Operations Sequence**

### Key Features

1. **One-Click Order Entry**: Press `i` at desired price level, order is immediately submitted
2. **Visual Price Grid**: Buy/sell columns with price ladder for quick price selection
3. **Order Modification**: Two-step process (`x` + `p`) prevents accidental modifications
4. **Position Reversal**: Single command (`r` or `R`) to close and reverse direction
5. **Bulk Cancellation**: `U` cancels all orders for the selected contract

**Sources:** [widgets/ViTrader/readme.md:13-14](), [widgets/ViTrader/readme.md:58-67]()

---

## Command Reference

### Complete Command Table

| Category | Command | Function | Context |
|----------|---------|----------|---------|
| **Navigation (All Windows)** | | | |
| | `j` / `↓` | Move down | Universal |
| | `k` / `↑` | Move up | Universal |
| | `h` / `←` | Move left | Universal |
| | `l` / `→` | Move right | Universal |
| | `f` / `PageDown` | Page down | Universal |
| | `b` / `PageUp` | Page up | Universal |
| | `^f` | Full page down | Universal |
| | `^b` | Full page up | Universal |
| | `u` / `^d` | Half page down | Universal |
| | `d` / `^u` | Half page up | Universal |
| | `y` / `^y` | Scroll one line down | Universal |
| | `e` / `^e` | Scroll one line up | Universal |
| | `H` | Top of screen | Universal |
| | `M` | Middle of screen | Universal |
| | `L` | Bottom of screen | Universal |
| | `gg` | First item | Universal |
| | `G` | Last item | Universal |
| **Window Switching** | | | |
| | `1gt` / `F1` | Main window | Any window |
| | `Enter` / `4gt` / `F4` | Order entry (for selected contract) | Main window |
| | `5gt` / `F5` | Position window | Any window |
| | `6gt` / `F6` | Fund window | Any window |
| | `7gt` / `F7` | Order window | Any window |
| | `8gt` / `F8` | Trade window | Any window |
| | `9gt` / `F9` | Log window | Any window |
| **Contract Selection** | | | |
| | `/` | Open contract selector | Main, Order entry |
| | `Type text` | Filter contracts | Contract selector |
| | `Enter` | Confirm selection | Contract selector |
| | `ESC` | Cancel selection | Contract selector |
| **Display Customization** | | | |
| | `v` | Column adjustment mode | Main window |
| | `Space` | Show trading parameters | Main window |
| | `Space` | Toggle column visibility | Column adjustment mode |
| | `+` | Move column up | Column adjustment mode |
| | `-` | Move column down | Column adjustment mode |
| **Trading Operations** | | | |
| | `h` / `←` | Select buy side | Order entry |
| | `l` / `→` | Select sell side | Order entry |
| | `i` | Place limit order | Order entry |
| | `I` | Place market order | Order entry |
| | `u` | Cancel orders at price | Order entry |
| | `U` | Cancel all orders | Order entry |
| | `x` | Start order modification | Order entry |
| | `p` | Complete modification | Order entry (after `x`) |
| | `r` | Reverse at opponent price | Order entry |
| | `R` | Reverse at limit price | Order entry |
| **Small Window Operations** | | | |
| | `^p` | Previous item | Popup windows |
| | `^n` | Next item | Popup windows |
| | `^h` / `Backspace` | Delete character | Popup windows |
| | `ESC` | Close popup | Popup windows |
| **Multiplier Commands** | | | |
| | `<N><command>` | Repeat N times | Universal (e.g., `3j`, `5i`) |

**Sources:** [widgets/ViTrader/readme.md:19-72]()

---

## Technical Implementation Details

### CTPAPI Integration Points

```mermaid
graph TB
    subgraph "ViTrader Core"
        CMD["Command Handler"]
        STATE["State Manager<br/>Positions, Orders, Contracts"]
        UI["UI Renderer"]
    end
    
    subgraph "CTPAPI Trading Interface"
        REQ_LOGIN["ReqUserLogin"]
        REQ_ORDER["ReqOrderInsert"]
        REQ_ACTION["ReqOrderAction"]
        REQ_QRY_POS["ReqQryInvestorPosition"]
        REQ_QRY_ACC["ReqQryTradingAccount"]
        REQ_QRY_INS["ReqQryInstrument"]
    end
    
    subgraph "CTPAPI Market Data Interface"
        REQ_SUB["SubscribeMarketData"]
        REQ_UNSUB["UnSubscribeMarketData"]
    end
    
    subgraph "CTPAPI Callbacks (Spi)"
        ON_LOGIN["OnRspUserLogin"]
        ON_ORDER["OnRtnOrder"]
        ON_TRADE["OnRtnTrade"]
        ON_ERROR["OnRspOrderInsert<br/>OnRspOrderAction"]
        ON_QRY["OnRspQry*"]
        ON_TICK["OnRtnDepthMarketData"]
    end
    
    CMD --> REQ_ORDER
    CMD --> REQ_ACTION
    CMD --> REQ_SUB
    CMD --> REQ_UNSUB
    
    ON_LOGIN --> STATE
    ON_ORDER --> STATE
    ON_TRADE --> STATE
    ON_QRY --> STATE
    ON_TICK --> STATE
    ON_ERROR --> UI
    
    STATE --> UI
    UI --> CMD
    
    REQ_LOGIN --> ON_LOGIN
    REQ_ORDER --> ON_ORDER
    REQ_ACTION --> ON_ORDER
    REQ_QRY_POS --> ON_QRY
    REQ_QRY_ACC --> ON_QRY
    REQ_QRY_INS --> ON_QRY
    REQ_SUB --> ON_TICK
    
    style STATE fill:#f9f9f9
    style CMD fill:#e8e8e8
```

**Diagram: CTPAPI Integration Architecture**

### Automatic Position Management Logic

The application implements automatic open/close determination through position state tracking:

1. **Position State Maintenance**: Track net position per instrument and direction
2. **Order Intent Analysis**: When user places order, compare with current position
3. **Offset Flag Assignment**:
   - If increasing position → Use `OPEN` flag
   - If decreasing position → Use `CLOSE` or `CLOSE_TODAY`/`CLOSE_YESTERDAY` as applicable
4. **Position Update**: Update internal position state on `OnRtnTrade` callbacks

This eliminates the need for users to manually specify offset flags, which is a common source of errors in traditional trading interfaces.

### Order Modification Implementation

Order modification follows a two-phase commit pattern:

1. **Phase 1 (`x` command)**: Mark order for modification, enter modification mode
2. **User Action**: Navigate to new price level
3. **Phase 2 (`p` command)**: 
   - Submit `ReqOrderAction` to cancel original order
   - Wait for cancellation confirmation
   - Submit `ReqOrderInsert` with new price
4. **Abort**: `ESC` key cancels modification without action

This prevents accidental modifications while maintaining keyboard efficiency.

**Sources:** [widgets/ViTrader/readme.md:9-14]()

---

## Multi-Platform Compilation

### Build System Structure

The application uses platform-specific makefiles:

- **Unix-like systems**: Standard `Makefile` with `make` command
- **Windows**: `makefile.win32` with `nmake` command

### Build Dependencies

1. **CTPAPI Headers**: Required for compilation
2. **CTPAPI Libraries**: `thosttraderapi.lib/.so`, `thostmduserapi.lib/.so`
3. **Standard C++ Compiler**: GCC/Clang on Unix, MSVC on Windows
4. **Platform Libraries**: Terminal/console handling libraries (ncurses on Unix, Windows Console API)

### Cross-Platform Considerations

| Aspect | Linux/MacOS | Windows | FreeBSD |
|--------|-------------|---------|---------|
| **Terminal API** | ncurses/termios | Windows Console API | ncurses/termios |
| **CTPAPI Format** | `.so` shared objects | `.dll` dynamic libraries | `.so` shared objects |
| **Build Tool** | `make` | `nmake` | `make` |
| **File Paths** | POSIX paths | Windows paths | POSIX paths |

The application abstracts platform differences to provide consistent Vi-style keyboard handling across all supported operating systems.

**Sources:** [widgets/ViTrader/readme.md:15-17](), [widgets/ViTrader/readme.md:7]()

---

## Broker Connectivity

### DLL/SO Swapping Mechanism

ViTrader connects to different trading systems by loading different CTPAPI implementation libraries at runtime:

```mermaid
graph LR
    subgraph "ViTrader Executable"
        APP["vitrader<br/>executable"]
    end
    
    subgraph "Runtime DLL/SO Selection"
        CTP_LIB["thosttraderapi.dll/so<br/>thostmduserapi.dll/so<br/>(CTP Production)"]
        TTS_LIB["thosttraderapi_se.dll/so<br/>thostmduserapi_se.dll/so<br/>(TTS Simulation)"]
        XTP_LIB["thosttraderapi_xtp.dll/so<br/>thostmduserapi_xtp.dll/so<br/>(XTP via Adapter)"]
        OTHER_LIB["Other adapter DLLs<br/>(TORA, EMT, etc.)"]
    end
    
    subgraph "Trading Systems"
        CTP["CTP Exchange"]
        TTS["TTS 7x24<br/>Simulation"]
        XTP["XTP<br/>Zhongtai"]
        OTHER["Other Brokers"]
    end
    
    APP -.->|"Dynamic Load"| CTP_LIB
    APP -.->|"Dynamic Load"| TTS_LIB
    APP -.->|"Dynamic Load"| XTP_LIB
    APP -.->|"Dynamic Load"| OTHER_LIB
    
    CTP_LIB --> CTP
    TTS_LIB --> TTS
    XTP_LIB --> XTP
    OTHER_LIB --> OTHER
    
    style APP fill:#f9f9f9
```

**Diagram: Broker Switching via DLL/SO Swapping**

### Configuration-Free Broker Switching

The process to switch brokers:

1. **Stop Application**: Close ViTrader if running
2. **Replace Libraries**: Copy the desired broker's CTPAPI DLL/SO files into the application directory
3. **Start Application**: Launch ViTrader—it automatically detects and uses the new libraries
4. **No Code Changes**: Application logic remains identical across all brokers

### Supported Broker Systems

| Broker/Platform | Library Names | Asset Classes |
|-----------------|---------------|---------------|
| **CTP Production** | `thosttraderapi`, `thostmduserapi` | Futures, Options |
| **TTS 7x24 Sim** | `thosttraderapi_se`, `thostmduserapi_se` | Multi-asset simulation |
| **TTS Standard** | `thosttraderapi_sim`, `thostmduserapi_sim` | Futures simulation |
| **XTP** | `thosttraderapi_xtp`, `thostmduserapi_xtp` | Stocks, Funds |
| **TORA** | `thosttraderapi_tora`, `thostmduserapi_tora` | Stocks, Options |
| **Other Adapters** | See [Broker Adapters](#2.2) | Varies by adapter |

The TTS simulation environment file is included in the ViTrader distribution for testing purposes.

**Sources:** [widgets/ViTrader/readme.md:9](), [widgets/ViTrader/thostmduserapi_se.dll:1]()

---

## Typical Usage Workflow

### Session Startup to Trade Execution

```mermaid
sequenceDiagram
    participant User
    participant ViTrader
    participant CTPAPI
    participant Exchange
    
    Note over User,Exchange: Session Initialization
    
    User->>ViTrader: Launch application
    ViTrader->>CTPAPI: Connect to trading system
    CTPAPI-->>ViTrader: OnFrontConnected
    
    ViTrader->>User: Prompt for credentials
    User->>ViTrader: Enter username/password
    ViTrader->>CTPAPI: ReqUserLogin
    CTPAPI->>Exchange: Authenticate
    Exchange-->>CTPAPI: Login success
    CTPAPI-->>ViTrader: OnRspUserLogin
    
    ViTrader->>CTPAPI: ReqQryInstrument (all contracts)
    CTPAPI-->>ViTrader: OnRspQryInstrument
    ViTrader->>ViTrader: Populate contract list
    
    Note over User,Exchange: Contract Selection & Monitoring
    
    User->>ViTrader: Press '/' (contract selector)
    User->>ViTrader: Type "IF2401"
    ViTrader->>ViTrader: Filter and display matches
    User->>ViTrader: Press Enter
    
    ViTrader->>CTPAPI: SubscribeMarketData("IF2401")
    CTPAPI-->>ViTrader: OnRtnDepthMarketData (tick updates)
    ViTrader->>User: Display real-time quotes in main window
    
    Note over User,Exchange: Order Entry
    
    User->>ViTrader: Press Enter (open order window)
    ViTrader->>User: Display price grid for IF2401
    
    User->>ViTrader: Navigate to price 5000 (j/k keys)
    User->>ViTrader: Select buy side (h key)
    User->>ViTrader: Press 'i' (place order)
    
    ViTrader->>CTPAPI: ReqOrderInsert(IF2401, BUY, 5000, 1 lot)
    CTPAPI->>Exchange: Submit order
    Exchange-->>CTPAPI: Order accepted
    CTPAPI-->>ViTrader: OnRtnOrder (submitted)
    ViTrader->>User: Update order window display
    
    Note over User,Exchange: Order Fill
    
    Exchange-->>CTPAPI: Order filled
    CTPAPI-->>ViTrader: OnRtnTrade
    ViTrader->>ViTrader: Update position state
    ViTrader->>User: Update position window
    ViTrader->>User: Update trade window
    
    Note over User,Exchange: Position Monitoring
    
    User->>ViTrader: Press '5gt' (position window)
    ViTrader->>User: Display current positions
    
    User->>ViTrader: Press '6gt' (fund window)
    ViTrader->>User: Display account balance
```

**Diagram: Complete Trading Session Workflow**

### Key Workflow Characteristics

1. **Minimal Keystrokes**: Most common operations require 1-3 keystrokes
2. **No Mouse Required**: Entire workflow is keyboard-driven
3. **Real-Time Updates**: Market data and order updates appear immediately in respective windows
4. **Context Awareness**: Application tracks position state automatically
5. **Multi-Window Monitoring**: Switch between windows to monitor different aspects simultaneously

**Sources:** [widgets/ViTrader/readme.md:1-72]()

---

## Community and Support

### Communication Channel

- **QQ Group**: 127235179 (Chinese language support for ViTrader users)

### Related Resources

- **Source Repository**: https://github.com/openctp/openctp
- **CTPAPI Documentation**: See [CTPAPI Standard Interface](#2.1)
- **Broker Compatibility**: See [Broker Adapters and Compatibility Layer](#2.2)
- **Simulation Environments**: See [Simulation Environments](#2.3)
- **GUI Alternative**: See [TickTrader GUI Client](#4.1)
- **API Exploration**: See [Interactive CLI Tools](#5.1)

**Sources:** [widgets/ViTrader/readme.md:74]()

---

## Summary

ViTrader provides a powerful, keyboard-driven interface for trading futures and securities through the CTPAPI standard. Its Vi-style command system enables rapid navigation and order execution without requiring a mouse, making it ideal for power users and terminal-based workflows.

Key advantages:

- **Speed**: One-click order entry with visual price grids
- **Efficiency**: Vi-style navigation reduces hand movement
- **Portability**: Cross-platform support (Windows, Linux, MacOS, FreeBSD)
- **Flexibility**: Swap brokers by replacing DLL/SO files
- **Automation**: Automatic position offset management
- **Monitoring**: Multi-window interface for comprehensive market view

The application demonstrates that terminal-based interfaces can provide sophisticated trading functionality while maintaining the efficiency advantages of keyboard-driven workflows.

**Sources:** [widgets/ViTrader/readme.md:1-74](), [widgets/README.md:1-8]()

---

# Page: TickTraderMini

# TickTraderMini

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ctpapi-python/readme.md](ctpapi-python/readme.md)
- [ctpopt-python/readme.md](ctpopt-python/readme.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

TickTraderMini is a lightweight graphical trading client that provides essential trading functionality with fast startup times and minimal resource usage. This document covers the architecture, features, broker support, and usage of TickTraderMini as a streamlined alternative to the full-featured TickTrader client.

For information about the full-featured TickTrader GUI client with advanced features like point pricing, charting, and automated trading, see [TickTrader GUI Client](#4.1). For terminal-based trading using keyboard-driven commands, see [ViTrader Command-Line Client](#4.2).

**Sources:** [readme.md:1-10]()

## Overview

TickTraderMini is a simplified GUI trading client built on openctp's CTPAPI compatible interface technology. It focuses on core trading operations—connecting to brokers, viewing market data, placing orders, and monitoring positions—without the additional features and complexity of TickTrader. The "Mini" designation reflects its design philosophy: lightweight, fast-loading, and optimized for essential trading workflows.

### Design Philosophy

| Aspect | TickTraderMini | TickTrader (Full) |
|--------|----------------|-------------------|
| **Target Use Case** | Quick trading sessions, essential operations | Full-featured trading with analysis |
| **Startup Time** | Fast (minimal components) | Slower (loads charts, indicators, etc.) |
| **Resource Usage** | Low memory/CPU footprint | Higher (charting engine, more features) |
| **Feature Set** | Core trading only | Advanced features (point pricing, auto open/close, charts) |
| **UI Complexity** | Simplified interface | Comprehensive interface |
| **Learning Curve** | Minimal | Moderate |

**Sources:** [readme.md:5](), [readme.md:69-71]()

## Architecture

### System Context

```mermaid
graph TB
    subgraph "Trading Platforms"
        CTP["CTP Production"]
        TTS["TTS Simulation<br/>(7x24/Sim/VIP)"]
        HUAXIN["Huaxin Securities<br/>(Stocks/Options)"]
    end
    
    subgraph "openctp CTPAPI Layer"
        CTPAPI["CTPAPI Standard Interface<br/>CThostFtdcTraderApi<br/>CThostFtdcMdApi"]
        
        subgraph "Adapter DLLs"
            CTP_DLL["thosttraderapi.dll"]
            TTS_DLL["thosttraderapi_se.dll"]
            HUAXIN_DLL["thosttraderapi_tora.dll"]
        end
    end
    
    subgraph "TickTraderMini Application"
        MINI["TickTraderMini<br/>Lightweight GUI"]
        CONFIG["Broker Configuration<br/>(Built-in DLL Selection)"]
    end
    
    subgraph "User Interface"
        USER["Trader"]
    end
    
    CTP --> CTP_DLL
    TTS --> TTS_DLL
    HUAXIN --> HUAXIN_DLL
    
    CTP_DLL --> CTPAPI
    TTS_DLL --> CTPAPI
    HUAXIN_DLL --> CTPAPI
    
    CTPAPI --> MINI
    CONFIG -.->|"Selects DLL"| CTPAPI
    MINI --> USER
    
    style MINI fill:#f9f9f9
    style CTPAPI fill:#e8e8e8
```

**Key Architectural Feature**: Unlike applications that require manual DLL replacement to switch brokers, TickTraderMini includes built-in configuration that automatically selects the appropriate adapter DLL based on the broker selected in the UI. This eliminates the need for users to manage DLL files manually.

**Sources:** [readme.md:5]()

### Component Architecture

```mermaid
graph TB
    subgraph "TickTraderMini Components"
        UI["GUI Layer<br/>(Simplified Interface)"]
        
        subgraph "Core Trading Logic"
            AUTH["Authentication Module"]
            ORDER["Order Management"]
            QUERY["Query Operations"]
        end
        
        subgraph "Data Management"
            MD["Market Data Handler"]
            POS["Position Tracker"]
            ACCT["Account Monitor"]
        end
        
        subgraph "Broker Integration"
            BROKER_SEL["Broker Selector"]
            DLL_LOAD["Dynamic DLL Loader"]
        end
        
        CONFIG_FILE["Configuration File"]
    end
    
    subgraph "CTPAPI Interface"
        TRADER_API["CThostFtdcTraderApi"]
        TRADER_SPI["CThostFtdcTraderSpi"]
        MD_API["CThostFtdcMdApi"]
        MD_SPI["CThostFtdcMdSpi"]
    end
    
    UI --> AUTH
    UI --> ORDER
    UI --> QUERY
    UI --> MD
    UI --> POS
    UI --> ACCT
    
    CONFIG_FILE --> BROKER_SEL
    BROKER_SEL --> DLL_LOAD
    
    AUTH --> TRADER_API
    ORDER --> TRADER_API
    QUERY --> TRADER_API
    MD --> MD_API
    
    TRADER_API -.->|"Callbacks"| TRADER_SPI
    MD_API -.->|"Callbacks"| MD_SPI
    
    TRADER_SPI --> POS
    TRADER_SPI --> ACCT
    MD_SPI --> MD
    
    DLL_LOAD -.->|"Loads"| TRADER_API
    DLL_LOAD -.->|"Loads"| MD_API
```

**Sources:** [readme.md:5]()

## Key Features

### Core Trading Operations

TickTraderMini provides essential trading functionality without advanced features:

| Feature Category | Capabilities |
|-----------------|--------------|
| **Authentication** | Broker connection, user login, session management |
| **Market Data** | Real-time quote subscription, basic market depth |
| **Order Management** | Insert, cancel, and modify orders |
| **Position Monitoring** | View current positions, P&L tracking |
| **Account Information** | Balance, available funds, margin usage |
| **Query Operations** | Contract information, trade history, order status |

### What TickTraderMini Does NOT Include

The following features from full TickTrader are intentionally omitted to maintain simplicity:

- **Point Pricing**: Advanced order placement using price points
- **Auto Open/Close**: Automated position opening and closing logic
- **Charting**: K-line charts, technical indicators, drawing tools
- **Advanced Order Types**: Conditional orders, algorithmic trading
- **Multi-Window Layout**: Complex workspace arrangements
- **Custom Indicators**: User-defined technical analysis tools

**Sources:** [readme.md:69-71]()

## Broker Support and Configuration

### Supported Brokers

TickTraderMini supports multiple brokers through the CTPAPI compatible interface layer:

```mermaid
graph LR
    subgraph "TickTraderMini Broker Options"
        TTM["TickTraderMini"]
    end
    
    subgraph "Supported Platforms"
        CTP["CTP<br/>Futures"]
        TTS_7x24["TTS 7x24<br/>Multi-Asset Simulation"]
        TTS_SIM["TTS Standard<br/>Futures Simulation"]
        HUAXIN_STK["Huaxin TORA<br/>Stocks"]
        HUAXIN_OPT["Huaxin TORA<br/>Stock Options"]
    end
    
    TTM -->|"Built-in DLL Selection"| CTP
    TTM -->|"Built-in DLL Selection"| TTS_7x24
    TTM -->|"Built-in DLL Selection"| TTS_SIM
    TTM -->|"Built-in DLL Selection"| HUAXIN_STK
    TTM -->|"Built-in DLL Selection"| HUAXIN_OPT
```

**Sources:** [readme.md:5]()

### Built-in DLL Management

Unlike manual DLL swapping required by some applications, TickTraderMini includes integrated broker configuration:

```mermaid
graph TB
    subgraph "User Configuration"
        BROKER_DROPDOWN["Broker Dropdown Menu"]
        SERVER_CONFIG["Server Configuration"]
    end
    
    subgraph "DLL Selection Logic"
        SELECTOR["Broker Selector"]
        MAPPING["Broker → DLL Mapping Table"]
    end
    
    subgraph "Available DLLs"
        direction LR
        DLL_CTP["thosttraderapi.dll<br/>(CTP)"]
        DLL_TTS["thosttraderapi_se.dll<br/>(TTS)"]
        DLL_TORA["thosttraderapi_tora.dll<br/>(Huaxin)"]
        DLL_TORA_OPT["thosttraderapi_tora_opt.dll<br/>(Huaxin Options)"]
    end
    
    subgraph "Runtime Loading"
        DLL_LOADER["Dynamic Loader"]
        API["CTPAPI Instance"]
    end
    
    BROKER_DROPDOWN --> SELECTOR
    SELECTOR --> MAPPING
    
    MAPPING -.->|"Maps to"| DLL_CTP
    MAPPING -.->|"Maps to"| DLL_TTS
    MAPPING -.->|"Maps to"| DLL_TORA
    MAPPING -.->|"Maps to"| DLL_TORA_OPT
    
    DLL_CTP --> DLL_LOADER
    DLL_TTS --> DLL_LOADER
    DLL_TORA --> DLL_LOADER
    DLL_TORA_OPT --> DLL_LOADER
    
    DLL_LOADER --> API
    SERVER_CONFIG --> API
```

**Key Advantage**: Users select a broker from a dropdown menu, and TickTraderMini automatically loads the correct adapter DLL. This eliminates the error-prone process of manually copying and replacing DLL files, which is required when using standalone applications with broker adapters.

**Sources:** [readme.md:5]()

## Implementation Technology

### Development Stack

Based on the openctp ecosystem and similar client applications:

| Component | Technology |
|-----------|-----------|
| **Language** | Python (likely using Python bindings) |
| **GUI Framework** | Qt/PyQt or similar cross-platform GUI toolkit |
| **API Interface** | CTPAPI via Python bindings (`openctp-ctp` package) |
| **Data Structures** | Native CTP structures (CThostFtdc* types) |
| **Configuration** | Built-in broker mapping configuration |

### CTPAPI Integration Pattern

```mermaid
graph TB
    subgraph "TickTraderMini Process"
        MAIN["Main Application"]
        
        subgraph "CTPAPI Wrapper"
            TRADER_WRAPPER["TraderApi Wrapper"]
            MD_WRAPPER["MdApi Wrapper"]
        end
        
        subgraph "Callback Handlers"
            SPI_IMPL["Spi Implementation<br/>(OnRspUserLogin, OnRtnOrder, etc.)"]
        end
        
        subgraph "UI Updates"
            EVENT_QUEUE["Event Queue"]
            UI_THREAD["UI Thread"]
        end
    end
    
    subgraph "CTPAPI DLL"
        TRADER_DLL["CThostFtdcTraderApi"]
        MD_DLL["CThostFtdcMdApi"]
    end
    
    MAIN --> TRADER_WRAPPER
    MAIN --> MD_WRAPPER
    
    TRADER_WRAPPER --> TRADER_DLL
    MD_WRAPPER --> MD_DLL
    
    TRADER_DLL -.->|"Callbacks"| SPI_IMPL
    MD_DLL -.->|"Callbacks"| SPI_IMPL
    
    SPI_IMPL --> EVENT_QUEUE
    EVENT_QUEUE --> UI_THREAD
    UI_THREAD --> MAIN
```

**Pattern**: TickTraderMini implements the standard CTPAPI callback pattern:
1. Application creates API instances (TraderApi, MdApi)
2. Application implements Spi callback interfaces
3. CTPAPI delivers events via callbacks (typically on separate threads)
4. Application marshals callback data to UI thread for display updates

**Sources:** [readme.md:5]()

## Comparison with TickTrader

### Feature Matrix

| Feature | TickTraderMini | TickTrader (Full) |
|---------|----------------|-------------------|
| **Connection Management** | ✓ Basic | ✓ Advanced (multi-connection) |
| **Order Placement** | ✓ Basic (limit/market) | ✓ Advanced (point pricing) |
| **Order Cancellation** | ✓ Yes | ✓ Yes |
| **Position Monitoring** | ✓ Real-time | ✓ Real-time with P&L charts |
| **Market Data Display** | ✓ Basic quotes | ✓ Advanced with depth |
| **Charting** | ✗ No | ✓ K-line charts with indicators |
| **Auto Open/Close** | ✗ No | ✓ Automated logic |
| **Multi-Asset Support** | ✓ Via TTS 7x24 | ✓ Via TTS 7x24 |
| **Broker Configuration** | ✓ Built-in selection | Manual or built-in |
| **Resource Usage** | Low | Medium-High |
| **Startup Time** | Fast | Moderate |

**Sources:** [readme.md:5](), [readme.md:69-71]()

### Use Case Selection

```mermaid
graph TB
    START["Choose Trading Client"]
    
    NEED_CHARTS{"Need Charts<br/>or Analysis?"}
    NEED_AUTO{"Need Automated<br/>Trading Logic?"}
    NEED_ADVANCED{"Need Advanced<br/>Order Types?"}
    QUICK_TRADE{"Quick Trading<br/>Sessions?"}
    
    START --> NEED_CHARTS
    
    NEED_CHARTS -->|"Yes"| TICKTRADER["Use TickTrader"]
    NEED_CHARTS -->|"No"| NEED_AUTO
    
    NEED_AUTO -->|"Yes"| TICKTRADER
    NEED_AUTO -->|"No"| NEED_ADVANCED
    
    NEED_ADVANCED -->|"Yes"| TICKTRADER
    NEED_ADVANCED -->|"No"| QUICK_TRADE
    
    QUICK_TRADE -->|"Yes"| TTM["Use TickTraderMini"]
    QUICK_TRADE -->|"No"| CLI{"Prefer<br/>Command Line?"}
    
    CLI -->|"Yes"| VITRADER["Use ViTrader"]
    CLI -->|"No"| TTM
```

**Recommendation Guidelines**:
- **Use TickTraderMini** for: Quick trading, basic order management, testing connections, lightweight operations
- **Use TickTrader** for: Chart analysis, automated strategies, advanced order types, professional trading
- **Use ViTrader** for: Terminal-based environments, keyboard-driven workflows, server deployments

**Sources:** [readme.md:5](), [readme.md:69-71]()

## Installation and Deployment

### Installation Methods

TickTraderMini is available through the openctp website:

```mermaid
graph LR
    subgraph "Distribution Channels"
        WEBSITE["openctp.cn/TickTrader.html"]
    end
    
    subgraph "Installation Packages"
        WIN_PKG["Windows Installer"]
        LINUX_PKG["Linux Package"]
    end
    
    subgraph "Included Components"
        EXECUTABLE["TickTraderMini Executable"]
        DLLS["Broker Adapter DLLs<br/>(thosttraderapi*.dll/so)"]
        CONFIG["Default Configuration"]
    end
    
    WEBSITE --> WIN_PKG
    WEBSITE --> LINUX_PKG
    
    WIN_PKG --> EXECUTABLE
    WIN_PKG --> DLLS
    WIN_PKG --> CONFIG
    
    LINUX_PKG --> EXECUTABLE
    LINUX_PKG --> DLLS
    LINUX_PKG --> CONFIG
```

**Sources:** [readme.md:5]()

### Directory Structure

Typical installation layout:

```
TickTraderMini/
├── TickTraderMini.exe (or binary)
├── thosttraderapi.dll         # CTP production adapter
├── thosttraderapi_se.dll      # TTS simulation adapter
├── thosttraderapi_tora.dll    # Huaxin stocks adapter
├── thosttraderapi_tora_opt.dll # Huaxin options adapter
├── thostmduserapi.dll         # Market data DLLs (corresponding)
├── thostmduserapi_se.dll
├── thostmduserapi_tora.dll
├── thostmduserapi_tora_opt.dll
├── config.ini                 # Configuration file
└── logs/                      # Log directory
```

**Sources:** [readme.md:5]()

## Basic Usage Workflow

### Connection and Trading Flow

```mermaid
sequenceDiagram
    participant User
    participant TickTraderMini
    participant CTPAPI
    participant Broker
    
    User->>TickTraderMini: Launch Application
    TickTraderMini->>User: Display Login Dialog
    
    User->>TickTraderMini: Select Broker (Dropdown)
    TickTraderMini->>TickTraderMini: Load Corresponding DLL
    
    User->>TickTraderMini: Enter Credentials
    TickTraderMini->>CTPAPI: CreateFtdcTraderApi()
    TickTraderMini->>CTPAPI: RegisterFront(server_address)
    TickTraderMini->>CTPAPI: Init()
    
    CTPAPI->>Broker: Connect
    Broker-->>CTPAPI: OnFrontConnected()
    CTPAPI-->>TickTraderMini: Connection Established
    
    TickTraderMini->>CTPAPI: ReqUserLogin()
    CTPAPI->>Broker: Login Request
    Broker-->>CTPAPI: OnRspUserLogin()
    CTPAPI-->>TickTraderMini: Login Success
    
    TickTraderMini->>User: Display Main Trading Window
    
    User->>TickTraderMini: Subscribe Market Data
    TickTraderMini->>CTPAPI: SubscribeMarketData()
    CTPAPI-->>TickTraderMini: OnRtnDepthMarketData()
    TickTraderMini->>User: Display Quotes
    
    User->>TickTraderMini: Place Order
    TickTraderMini->>CTPAPI: ReqOrderInsert()
    CTPAPI->>Broker: Order Request
    Broker-->>CTPAPI: OnRspOrderInsert()
    Broker-->>CTPAPI: OnRtnOrder()
    CTPAPI-->>TickTraderMini: Order Status Updates
    TickTraderMini->>User: Update Order Display
    
    User->>TickTraderMini: Query Positions
    TickTraderMini->>CTPAPI: ReqQryInvestorPosition()
    CTPAPI->>Broker: Query Request
    Broker-->>CTPAPI: OnRspQryInvestorPosition()
    CTPAPI-->>TickTraderMini: Position Data
    TickTraderMini->>User: Display Positions
```

**Sources:** [readme.md:5]()

## Technical Advantages

### Integrated Broker Management

The key technical advantage of TickTraderMini over using raw CTPAPI adapters:

```mermaid
graph TB
    subgraph "Traditional Approach"
        APP1["Trading Application"]
        MANUAL["Manual DLL Replacement"]
        DLL1["thosttraderapi.dll"]
        
        APP1 -.->|"User must replace"| MANUAL
        MANUAL -.->|"Copy/paste files"| DLL1
    end
    
    subgraph "TickTraderMini Approach"
        APP2["TickTraderMini"]
        AUTO["Automatic DLL Selection"]
        MULTI["Multiple DLLs Available"]
        
        APP2 -->|"Built-in logic"| AUTO
        AUTO -->|"Runtime loading"| MULTI
    end
    
    style AUTO fill:#f9f9f9
```

**Benefits**:
1. **No File Management**: Users don't need to understand DLL files or file system operations
2. **Error Prevention**: Eliminates common mistakes like using wrong DLL version or architecture mismatch
3. **Quick Switching**: Change brokers in seconds through UI dropdown
4. **Testing Flexibility**: Easily switch between production and simulation environments

**Sources:** [readme.md:5]()

## Configuration

### Broker Configuration File

TickTraderMini maintains an internal mapping of brokers to their corresponding DLL files:

```
[CTP]
trader_dll = thosttraderapi.dll
md_dll = thostmduserapi.dll

[TTS_7x24]
trader_dll = thosttraderapi_se.dll
md_dll = thostmduserapi_se.dll

[TTS_STANDARD]
trader_dll = thosttraderapi_se.dll
md_dll = thostmduserapi_se.dll

[HUAXIN_STOCK]
trader_dll = thosttraderapi_tora.dll
md_dll = thostmduserapi_tora.dll

[HUAXIN_OPTION]
trader_dll = thosttraderapi_tora_opt.dll
md_dll = thostmduserapi_tora_opt.dll
```

### Server Endpoints

For each broker, connection details are either built-in or user-configurable:

| Broker | Front Server | Market Data Server |
|--------|--------------|-------------------|
| **TTS 7x24** | `tcp://121.37.80.177:20002` | `tcp://121.37.80.177:20004` |
| **TTS Standard** | `tcp://218.202.237.33:10202` | `tcp://218.202.237.33:10212` |
| **CTP Production** | User-provided (from broker) | User-provided (from broker) |
| **Huaxin Securities** | User-provided | User-provided |

**Sources:** [readme.md:12-75]()

## Relationship to CTPAPI Python Bindings

While TickTraderMini is a standalone application, developers can build similar applications using the Python bindings:

```mermaid
graph TB
    subgraph "Developers Building Custom Apps"
        PY_DEV["Python Developer"]
        PY_BINDINGS["openctp-ctp Package<br/>(pip install)"]
        CUSTOM_APP["Custom Trading App"]
    end
    
    subgraph "End Users"
        USER["Trader"]
        TTM["TickTraderMini<br/>(Pre-built)"]
    end
    
    PY_DEV --> PY_BINDINGS
    PY_BINDINGS --> CUSTOM_APP
    
    USER --> TTM
    
    subgraph "Shared Foundation"
        CTPAPI["CTPAPI Interface"]
        ADAPTERS["Broker Adapters"]
    end
    
    CUSTOM_APP --> CTPAPI
    TTM --> CTPAPI
    CTPAPI --> ADAPTERS
```

TickTraderMini demonstrates what can be built with the CTPAPI interface and serves as a reference implementation for lightweight trading clients.

**Sources:** [readme.md:46-48](), [ctpapi-python/readme.md:1-16]()

## Summary

TickTraderMini fills an important niche in the openctp client ecosystem:

| Client | Primary Use Case | Key Strength |
|--------|-----------------|--------------|
| **TickTraderMini** | Quick trading, basic operations | Fast, lightweight, integrated broker management |
| **TickTrader** | Professional trading with analysis | Full-featured, charts, automation |
| **ViTrader** | Terminal-based trading | Keyboard-driven, scriptable |
| **ctpcommand** | API exploration and testing | Interactive REPL, learning tool |

TickTraderMini is the optimal choice for traders who need a reliable GUI trading interface without the overhead of advanced features, and its built-in broker management eliminates the technical complexity of DLL file manipulation.

**Sources:** [readme.md:1-110]()

---

# Page: Development Tools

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

# Page: Interactive CLI Tools

# Interactive CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/ctpcommand/ctpcommand.py](tools/ctpcommand/ctpcommand.py)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



This document describes the `ctpcommand` and `ctpoptcommand` tools, which provide REPL (Read-Eval-Print Loop) interfaces for interactively exploring and testing the CTPAPI. These tools enable developers to execute queries, place orders, manage positions, and perform bank-futures transfers through a numbered menu-driven command interface. For information about market data display tools, see [Market Data and Connection Tools](#5.2). For automated trading applications, see [Client Applications](#4).

## Overview

The interactive CLI tools consist of two main programs:

| Tool | Purpose | Import Module | Target API |
|------|---------|---------------|------------|
| `ctpcommand` | CTP futures trading REPL | `openctp_ctp.tdapi` | Standard CTP futures API |
| `ctpoptcommand` | CTP stock options trading REPL | `openctp_ctpopt.thosttraderapi` | CTP stock options API |

Both tools share identical architecture and command structure, differing only in the Python module they import and the specific features available (e.g., options-specific queries in `ctpoptcommand`).

**Sources:** [tools/ctpcommand/ctpcommand.py:1-12](), [tools/ctpoptcommand/ctpoptcommand.py:1-12]()

## Architecture

### Component Structure

```mermaid
graph TB
    subgraph "Interactive CLI Tool Process"
        Main["Main Entry Point<br/>[__main__ block]"]
        CTPCommand["CTPCommand Class<br/>[inherits CThostFtdcTraderSpi]"]
        CommandLoop["Command Loop<br/>[print_commands + input]"]
        
        subgraph "Request Methods"
            QryMethods["Query Methods<br/>QryInstrument<br/>QryExchange<br/>QryAccount<br/>QryPosition<br/>..."]
            OrderMethods["Order Methods<br/>OrderInsert<br/>OrderCancel"]
            TransferMethods["Transfer Methods<br/>MoneyTransferToCTP<br/>MoneyTransferToBank<br/>QueryBankAccount"]
        end
        
        subgraph "Callback Handlers"
            ConnCallbacks["Connection Callbacks<br/>OnFrontConnected<br/>OnFrontDisconnected"]
            AuthCallbacks["Auth Callbacks<br/>OnRspAuthenticate<br/>OnRspUserLogin"]
            QueryCallbacks["Query Callbacks<br/>OnRspQryInstrument<br/>OnRspQryExchange<br/>OnRspQryAccount<br/>..."]
            OrderCallbacks["Order Callbacks<br/>OnRspOrderInsert<br/>OnRspOrderAction<br/>OnRtnOrder<br/>OnRtnTrade"]
            TransferCallbacks["Transfer Callbacks<br/>OnRspFromBankToFutureByFuture<br/>OnRtnQueryBankBalanceByFuture<br/>..."]
        end
        
        API["CThostFtdcTraderApi<br/>[tdapi.CreateFtdcTraderApi]"]
    end
    
    User["User Terminal"]
    Server["Trading Server"]
    
    User -->|"Command Input"| CommandLoop
    Main -->|"Creates"| CTPCommand
    Main -->|"Starts"| CommandLoop
    CTPCommand -->|"Creates & Registers"| API
    CommandLoop -->|"Invokes"| QryMethods
    CommandLoop -->|"Invokes"| OrderMethods
    CommandLoop -->|"Invokes"| TransferMethods
    QryMethods -->|"Calls ReqQryXXX"| API
    OrderMethods -->|"Calls ReqOrderInsert/Action"| API
    TransferMethods -->|"Calls ReqFromBankToFutureByFuture"| API
    API <-->|"Network Communication"| Server
    Server -->|"Responses"| API
    API -->|"Triggers"| ConnCallbacks
    API -->|"Triggers"| AuthCallbacks
    API -->|"Triggers"| QueryCallbacks
    API -->|"Triggers"| OrderCallbacks
    API -->|"Triggers"| TransferCallbacks
    ConnCallbacks -->|"Prints to"| User
    AuthCallbacks -->|"Prints to"| User
    QueryCallbacks -->|"Prints to"| User
    OrderCallbacks -->|"Prints to"| User
    TransferCallbacks -->|"Prints to"| User
```

**Diagram: Interactive CLI Tool Architecture**

The tools follow a callback-driven architecture where user commands trigger API requests and responses are printed asynchronously via callback methods.

**Sources:** [tools/ctpcommand/ctpcommand.py:13-36](), [tools/ctpcommand/ctpcommand.py:1214-1233](), [tools/ctpcommand/ctpcommand.py:1290-1406]()

### Class Structure

The `CTPCommand` class encapsulates all functionality:

```mermaid
classDiagram
    class CThostFtdcTraderSpi {
        <<interface>>
        +OnFrontConnected()
        +OnFrontDisconnected()
        +OnRspAuthenticate()
        +OnRspUserLogin()
        +OnRspQryInstrument()
        +OnRspOrderInsert()
        +...
    }
    
    class CTPCommand {
        -broker: str
        -user: str
        -password: str
        -appid: str
        -authcode: str
        -TradingDay: str
        -FrontID: int
        -SessionID: int
        -OrderRef: int
        -Accountregister: CThostFtdcAccountregisterField
        -api: CThostFtdcTraderApi
        
        +__init__(host, broker, user, password, appid, authcode)
        +Run()
        +QryInstrument(exchangeid, productid, instrumentid)
        +QryExchange()
        +QryProduct(ExchangeID, ProductID)
        +QryPrice(ExchangeID, InstrumentID)
        +QryAccount()
        +QryPosition(InstrumentID)
        +QryPositionDetail(InstrumentID)
        +QryOrder(InstrumentID)
        +QryTrade(InstrumentID)
        +QryCommissionRate(ExchangeID, InstrumentID)
        +QryMarginRate(ExchangeID, InstrumentID, HedgeFlag)
        +QryOrderCommRate(InstrumentID)
        +QryOptionInstrCommRate(ExchangeID, InstrumentID)
        +QryOptionInstrTradeCost(ExchangeID, InstrumentID)
        +QryInvestor()
        +QryTradingCode()
        +QrySettlementInfo(TradingDay)
        +ConfirmSettlementInfo()
        +OrderInsert(ExchangeID, InstrumentID, Direction, Offset, PriceType, Price, Volume, TimeCondition, VolumeCondition, MinVolume)
        +OrderCancel(ExchangeID, InstrumentID, OrderSysID, FrontID, SessionID, OrderRef)
        +QryContractBank()
        +QryTransferSerial()
        +QryAccountRegister()
        +QueryBankAccount(Password)
        +MoneyTransferToCTP(Amount, Password)
        +MoneyTransferToBank(Amount, Password)
        +OnFrontConnected()
        +OnRspAuthenticate()
        +OnRspUserLogin()
        +OnRspQryInstrument()
        +OnRspQryExchange()
        +OnRspQryProduct()
        +OnRspQryInvestorPosition()
        +OnRspQryOrder()
        +OnRspOrderInsert()
        +OnRtnOrder()
        +OnRtnTrade()
        +...
    }
    
    class CThostFtdcTraderApi {
        +CreateFtdcTraderApi() CThostFtdcTraderApi
        +RegisterSpi(spi)
        +RegisterFront(host)
        +SubscribePrivateTopic(resumeType)
        +SubscribePublicTopic(resumeType)
        +Init()
        +ReqAuthenticate(req, requestID)
        +ReqUserLogin(req, requestID)
        +ReqQryInstrument(req, requestID)
        +ReqOrderInsert(req, requestID)
        +...
    }
    
    CTPCommand --|> CThostFtdcTraderSpi
    CTPCommand --> CThostFtdcTraderApi : uses
```

**Diagram: CTPCommand Class Structure**

The `CTPCommand` class inherits from `CThostFtdcTraderSpi` to receive callbacks and wraps a `CThostFtdcTraderApi` instance to send requests.

**Sources:** [tools/ctpcommand/ctpcommand.py:13-36](), [tools/ctpcommand/ctpcommand.py:38-268](), [tools/ctpcommand/ctpcommand.py:270-1179]()

## Command Reference

### Available Commands

Both `ctpcommand` and `ctpoptcommand` provide a numbered command menu. The commands are assigned sequential numbers at runtime starting from 1.

| # | Command | Description | Method Called | Response Callback |
|---|---------|-------------|---------------|-------------------|
| 1 | query instrument | Query instrument contracts | `QryInstrument()` | `OnRspQryInstrument()` |
| 2 | query exchange | Query exchanges | `QryExchange()` | `OnRspQryExchange()` |
| 3 | query product | Query products | `QryProduct()` | `OnRspQryProduct()` |
| 4 | query price | Query market data | `QryPrice()` | `OnRspQryDepthMarketData()` |
| 5 | query account | Query trading account | `QryAccount()` | `OnRspQryTradingAccount()` |
| 6 | query position | Query positions | `QryPosition()` | `OnRspQryInvestorPosition()` |
| 7 | query position detail | Query position details | `QryPositionDetail()` | `OnRspQryInvestorPositionDetail()` |
| 8 | query order | Query orders | `QryOrder()` | `OnRspQryOrder()` |
| 9 | query trade | Query trades | `QryTrade()` | `OnRspQryTrade()` |
| 10 | query CommissionRate | Query commission rates | `QryCommissionRate()` | `OnRspQryInstrumentCommissionRate()` |
| 11 | query MarginRate | Query margin rates | `QryMarginRate()` | `OnRspQryInstrumentMarginRate()` |
| 12 | query OrderCommRate | Query order commission rates | `QryOrderCommRate()` | `OnRspQryInstrumentOrderCommRate()` |
| 13 | query OptionInstrCommRate | Query option commission rates | `QryOptionInstrCommRate()` | `OnRspQryOptionInstrCommRate()` |
| 14 | query OptionInstrTradeCost | Query option trade cost | `QryOptionInstrTradeCost()` | `OnRspQryOptionInstrTradeCost()` |
| 15 | query investor | Query investor info | `QryInvestor()` | `OnRspQryInvestor()` |
| 16 | query tradingcode | Query trading codes | `QryTradingCode()` | `OnRspQryTradingCode()` |
| 17 | query settlement | Query settlement info | `QrySettlementInfo()` | `OnRspQrySettlementInfo()` |
| 18 | confirm settlement | Confirm settlement | `ConfirmSettlementInfo()` | `OnRspSettlementInfoConfirm()` |
| 19 | order insert | Insert order | `OrderInsert()` | `OnRspOrderInsert()`, `OnRtnOrder()` |
| 20 | order cancel | Cancel order | `OrderCancel()` | `OnRspOrderAction()` |
| 21 | money transfer to ctp | Transfer from bank to CTP | `MoneyTransferToCTP()` | `OnRspFromBankToFutureByFuture()` |
| 22 | money transfer to bank | Transfer from CTP to bank | `MoneyTransferToBank()` | `OnRspFromFutureToBankByFuture()` |
| 23 | query money transfer detail | Query transfer history | `QryTransferSerial()` | `OnRspQryTransferSerial()` |
| 24 | query bank account | Query bank balance | `QueryBankAccount()` | `OnRspQueryBankAccountMoneyByFuture()` |
| 25 | query account register | Query bank registration | `QryAccountRegister()` | `OnRspQryAccountregister()` |
| 26 | query contract bank | Query contract banks | `QryContractBank()` | `OnRspQryContractBank()` |
| q | quit | Exit program | N/A | N/A |

**Sources:** [tools/ctpcommand/ctpcommand.py:1180-1211](), [tools/ctpcommand/ctpcommand.py:1235-1288](), [tools/ctpoptcommand/README.md:16-44]()

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CommandLoop["Command Loop"]
    participant CTPCommand
    participant API["CThostFtdcTraderApi"]
    participant Server["Trading Server"]
    
    User->>CommandLoop: Enter command number (e.g., "1")
    CommandLoop->>CommandLoop: Parse command
    CommandLoop->>User: Prompt for parameters
    User->>CommandLoop: Enter ExchangeID, ProductID, InstrumentID
    CommandLoop->>CTPCommand: QryInstrument(exchangeid, productid, instrumentid)
    CTPCommand->>CTPCommand: Create CThostFtdcQryInstrumentField
    CTPCommand->>CTPCommand: Set req.ExchangeID, req.ProductID, req.InstrumentID
    CTPCommand->>API: ReqQryInstrument(req, 0)
    API->>Server: Send query request
    Server->>API: Return instrument data (multiple responses)
    API->>CTPCommand: OnRspQryInstrument(pInstrument, pRspInfo, nRequestID, bIsLast)
    CTPCommand->>User: Print instrument details
    Note over CTPCommand,User: Repeat for each instrument
    CTPCommand->>User: Print "Completed."
    CommandLoop->>User: Display command menu again
```

**Diagram: Command Execution Flow**

Each command follows a request-response pattern where the user provides parameters, the tool sends a request to the API, and responses are printed asynchronously as they arrive.

**Sources:** [tools/ctpcommand/ctpcommand.py:1290-1406](), [tools/ctpcommand/ctpcommand.py:38-43](), [tools/ctpcommand/ctpcommand.py:429-471]()

## Usage

### Starting the Tool

Both tools require command-line arguments for connection and authentication:

```bash
# ctpcommand for CTP futures
python ctpcommand.py <host> <broker> <user> <password> <appid> <authcode>

# Example
python ctpcommand.py tcp://180.168.146.187:10130 9999 000001 888888 simnow_client_test 0000000000000000
```

```bash
# ctpoptcommand for CTP stock options
python ctpoptcommand.py <host> <broker> <user> <password> <appid> <authcode>

# Example
python ctpoptcommand.py tcp://114.94.59.94:46666 8200 xxxxxx 888888 openctp_ticktrader_1.0.0 V2B1CUV2C9RGF1SE
```

**Parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `host` | Trading front-end server address | `tcp://180.168.146.187:10130` |
| `broker` | Broker ID | `9999` |
| `user` | User/investor ID | `000001` |
| `password` | User password | `888888` |
| `appid` | Application ID for authentication | `simnow_client_test` |
| `authcode` | Authentication code | `0000000000000000` |

**Sources:** [tools/ctpcommand/ctpcommand.py:1214-1219](), [tools/ctpoptcommand/README.md:1-7]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main["Main Entry"]
    participant CTPCommand
    participant API["CThostFtdcTraderApi"]
    participant Semaphore["Threading.Semaphore"]
    participant Server
    
    Main->>Semaphore: Create semaphore(0)
    Main->>CTPCommand: __init__(host, broker, user, password, appid, authcode)
    CTPCommand->>API: CreateFtdcTraderApi()
    CTPCommand->>API: RegisterSpi(self)
    CTPCommand->>API: RegisterFront(host)
    CTPCommand->>API: SubscribePrivateTopic(THOST_TERT_QUICK)
    CTPCommand->>API: SubscribePublicTopic(THOST_TERT_QUICK)
    Main->>CTPCommand: Run()
    CTPCommand->>API: Init()
    API->>Server: Connect to front-end
    Server->>API: Connection established
    API->>CTPCommand: OnFrontConnected()
    CTPCommand->>CTPCommand: Print "OnFrontConnected"
    CTPCommand->>CTPCommand: Create CThostFtdcReqAuthenticateField
    CTPCommand->>API: ReqAuthenticate(req, 0)
    Server->>API: Authentication response
    API->>CTPCommand: OnRspAuthenticate(pRspAuthenticateField, pRspInfo, nRequestID, bIsLast)
    CTPCommand->>CTPCommand: Print "Authenticate succeed."
    CTPCommand->>CTPCommand: Create CThostFtdcReqUserLoginField
    CTPCommand->>API: ReqUserLogin(req, 0)
    Server->>API: Login response
    API->>CTPCommand: OnRspUserLogin(pRspUserLogin, pRspInfo, nRequestID, bIsLast)
    CTPCommand->>CTPCommand: Store TradingDay, FrontID, SessionID, OrderRef
    CTPCommand->>CTPCommand: Print "Login succeed. TradingDay: ..."
    CTPCommand->>Semaphore: semaphore.release()
    Main->>Semaphore: semaphore.acquire() [blocks until login]
    Semaphore->>Main: Released
    Main->>Main: Initialize command variables
    Main->>Main: Enter command loop
```

**Diagram: Initialization Sequence**

The tool connects, authenticates, and logs in automatically. A semaphore synchronizes the main thread to wait for login completion before displaying the command menu.

**Sources:** [tools/ctpcommand/ctpcommand.py:14-36](), [tools/ctpcommand/ctpcommand.py:270-315](), [tools/ctpcommand/ctpcommand.py:1220-1233]()

### Interactive Session Example

```
> python ctpoptcommand.py tcp://114.94.59.94:46666 8200 xxxxxx 888888 openctp_ticktrader_1.0.0 V2B1CUV2C9RGF1SE
OnFrontConnected
Authenticate succeed.
Login succeed. TradingDay: 20240430
Commands:
1: query instrument
2: query exchange
3: query product
4: query price
5: query account
6: query position
7: query position detail
8: query order
9: query trade
10: query CommissionRate
11: query MarginRate
12: query OrderCommRate
13: query OptionInstrCommRate
14: query OptionInstrTradeCost
15: query investor
16: query tradingcode
17: query settlement
18: confirm settlement
19: order insert
20: order cancel
21: money transfer to ctp
22: money transfer to bank
23: query money transfer detail
24: query bank account
25: query account register
26: query contract bank
q: quit
please enter a command number.
2
OnRspQryExchange:ExchangeID=SSE ExchangeName=上海证券交易所 
OnRspQryExchange:ExchangeID=SZSE ExchangeName=深圳证券交易所
Completed.

please enter a command number.
```

**Sources:** [tools/ctpoptcommand/README.md:9-51]()

## Query Operations

### Instrument Queries

The `QryInstrument()` method retrieves contract information:

```python
def QryInstrument(self, exchangeid, productid, instrumentid):
    req = tdapi.CThostFtdcQryInstrumentField()
    req.ExchangeID = exchangeid
    req.ProductID = productid
    req.InstrumentID = instrumentid
    self.api.ReqQryInstrument(req, 0)
```

The response callback `OnRspQryInstrument()` prints detailed instrument information including:
- `InstrumentID`, `InstrumentName`
- `ExchangeID`, `ProductClass`, `ProductID`
- `VolumeMultiple`, `PriceTick`
- Options-specific: `OptionsType`, `StrikePrice`, `UnderlyingInstrID`
- Volume limits: `MinLimitOrderVolume`, `MaxLimitOrderVolume`
- Margin ratios: `LongMarginRatio`, `ShortMarginRatio`
- Dates: `OpenDate`, `ExpireDate`, `StartDelivDate`, `EndDelivDate`

**Sources:** [tools/ctpcommand/ctpcommand.py:38-43](), [tools/ctpcommand/ctpcommand.py:429-471]()

### Account and Position Queries

```mermaid
graph LR
    subgraph "Account Query Methods"
        QryAccount["QryAccount()<br/>line 66-70"]
        QryPosition["QryPosition(InstrumentID)<br/>line 72-77"]
        QryPositionDetail["QryPositionDetail(InstrumentID)<br/>line 79-84"]
        QryInvestor["QryInvestor()<br/>line 61-64"]
    end
    
    subgraph "Request Fields"
        TradingAccountField["CThostFtdcQryTradingAccountField<br/>BrokerID, InvestorID"]
        PositionField["CThostFtdcQryInvestorPositionField<br/>InvestorID, BrokerID, InstrumentID"]
        PositionDetailField["CThostFtdcQryInvestorPositionDetailField<br/>InvestorID, BrokerID, InstrumentID"]
        InvestorField["CThostFtdcQryInvestorField<br/>BrokerID"]
    end
    
    subgraph "Response Callbacks"
        OnRspQryTradingAccount["OnRspQryTradingAccount()<br/>Prints: PreBalance, Available,<br/>Balance, Commission, etc.<br/>line 718-739"]
        OnRspQryInvestorPosition["OnRspQryInvestorPosition()<br/>Prints: Position, YdPosition,<br/>TodayPosition, UseMargin, etc.<br/>line 574-604"]
        OnRspQryInvestorPositionDetail["OnRspQryInvestorPositionDetail()<br/>Prints: Volume, OpenPrice,<br/>Margin, CloseVolume, etc.<br/>line 606-627"]
        OnRspQryInvestor["OnRspQryInvestor()<br/>Prints: InvestorID,<br/>InvestorName, Telephone<br/>line 741-754"]
    end
    
    QryAccount --> TradingAccountField
    QryPosition --> PositionField
    QryPositionDetail --> PositionDetailField
    QryInvestor --> InvestorField
    TradingAccountField --> OnRspQryTradingAccount
    PositionField --> OnRspQryInvestorPosition
    PositionDetailField --> OnRspQryInvestorPositionDetail
    InvestorField --> OnRspQryInvestor
```

**Diagram: Account and Position Query Flow**

These queries retrieve account balances, positions, and investor information.

**Sources:** [tools/ctpcommand/ctpcommand.py:61-84](), [tools/ctpcommand/ctpcommand.py:574-627](), [tools/ctpcommand/ctpcommand.py:718-754]()

### Rate Queries

```mermaid
graph TB
    subgraph "Rate Query Methods"
        QryCommissionRate["QryCommissionRate(ExchangeID, InstrumentID)<br/>line 100-106"]
        QryMarginRate["QryMarginRate(ExchangeID, InstrumentID, HedgeFlag)<br/>line 108-115"]
        QryOrderCommRate["QryOrderCommRate(InstrumentID)<br/>line 117-122"]
        QryOptionInstrCommRate["QryOptionInstrCommRate(ExchangeID, InstrumentID)<br/>line 124-130"]
        QryOptionInstrTradeCost["QryOptionInstrTradeCost(ExchangeID, InstrumentID)<br/>line 132-138"]
    end
    
    subgraph "Response Data"
        CommissionData["Commission Rates:<br/>OpenRatioByMoney/Volume<br/>CloseRatioByMoney/Volume<br/>CloseTodayRatioByMoney/Volume"]
        MarginData["Margin Rates:<br/>LongMarginRatioByMoney/Volume<br/>ShortMarginRatioByMoney/Volume<br/>IsRelative"]
        OrderCommData["Order Commission:<br/>OrderCommByVolume<br/>OrderActionCommByVolume"]
        OptionCommData["Option Commission:<br/>OpenRatio, CloseRatio<br/>StrikeRatioByMoney/Volume"]
        OptionCostData["Option Trade Cost:<br/>FixedMargin, MiniMargin<br/>Royalty, ExchFixedMargin"]
    end
    
    QryCommissionRate --> CommissionData
    QryMarginRate --> MarginData
    QryOrderCommRate --> OrderCommData
    QryOptionInstrCommRate --> OptionCommData
    QryOptionInstrTradeCost --> OptionCostData
```

**Diagram: Rate Query Methods**

These queries retrieve various rate information for trading cost calculation.

**Sources:** [tools/ctpcommand/ctpcommand.py:100-138](), [tools/ctpcommand/ctpcommand.py:790-927]()

## Order Management

### Order Insertion

The `OrderInsert()` method constructs and submits an order:

```python
def OrderInsert(self, ExchangeID, InstrumentID, Direction, Offset, PriceType, 
                Price, Volume, TimeCondition, VolumeCondition, MinVolume):
    req = tdapi.CThostFtdcInputOrderField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.InvestorID = self.user
    req.ExchangeID = ExchangeID
    req.InstrumentID = InstrumentID
    req.Direction = Direction  # 0: Buy, 1: Sell
    req.CombOffsetFlag = Offset  # 0: Open, 1: Close, 3: CloseToday, 4: CloseYesterday
    req.CombHedgeFlag = tdapi.THOST_FTDC_HF_Speculation
    req.OrderPriceType = PriceType  # 1: AnyPrice, 2: LimitPrice
    if Price != "":
        req.LimitPrice = float(Price)
    if Volume != "":
        req.VolumeTotalOriginal = int(Volume)
    req.TimeCondition = TimeCondition  # 1: IOC, 3: GFD
    req.VolumeCondition = VolumeCondition  # 1: AV, 2: MV, 3: CV
    if MinVolume != "":
        req.MinVolume = int(MinVolume)
    req.OrderRef = str(self.OrderRef)
    self.OrderRef = self.OrderRef + 1
    req.ForceCloseReason = tdapi.THOST_FTDC_FCC_NotForceClose
    req.ContingentCondition = tdapi.THOST_FTDC_CC_Immediately
    self.api.ReqOrderInsert(req, 0)
```

**Order Parameters:**

| Parameter | Options | Description |
|-----------|---------|-------------|
| `Direction` | 0: Buy, 1: Sell | Order direction |
| `Offset` | 0: Open, 1: Close, 2: ForceClose, 3: CloseToday, 4: CloseYesterday, 5: ForceOff | Position offset flag |
| `PriceType` | 1: AnyPrice (market), 2: LimitPrice | Order price type |
| `TimeCondition` | 1: IOC (Immediate or Cancel), 3: GFD (Good For Day) | Time validity |
| `VolumeCondition` | 1: Any Volume, 2: Min Volume, 3: Complete Volume | Volume condition |

**Sources:** [tools/ctpcommand/ctpcommand.py:157-180](), [tools/ctpcommand/ctpcommand.py:1353-1372]()

### Order Cancellation

The `OrderCancel()` method cancels an existing order:

```python
def OrderCancel(self, ExchangeID, InstrumentID, OrderSysID, FrontID, SessionID, OrderRef):
    req = tdapi.CThostFtdcInputOrderActionField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.InvestorID = self.user
    req.ExchangeID = ExchangeID
    req.InstrumentID = InstrumentID
    req.OrderSysID = OrderSysID
    if FrontID != "":
        req.FrontID = int(FrontID)
    if SessionID != "":
        req.SessionID = int(SessionID)
    req.OrderRef = OrderRef
    req.ActionFlag = tdapi.THOST_FTDC_AF_Delete
    self.api.ReqOrderAction(req, 0)
```

An order can be identified by either:
- `OrderSysID` (exchange order system ID)
- Combination of `FrontID`, `SessionID`, and `OrderRef`

**Sources:** [tools/ctpcommand/ctpcommand.py:182-196](), [tools/ctpcommand/ctpcommand.py:1373-1380]()

### Order Lifecycle Callbacks

```mermaid
sequenceDiagram
    participant User
    participant CTPCommand
    participant API
    participant Exchange
    
    User->>CTPCommand: OrderInsert command
    CTPCommand->>API: ReqOrderInsert(req, 0)
    
    alt Order Accepted
        API->>CTPCommand: OnRspOrderInsert(pInputOrder, pRspInfo, nRequestID, bIsLast)
        Note over CTPCommand: Prints order details
        Exchange->>API: Order accepted
        API->>CTPCommand: OnRtnOrder(pOrder)
        Note over CTPCommand: OrderStatus shows progress<br/>Prints order state changes
        
        alt Order Filled
            Exchange->>API: Trade executed
            API->>CTPCommand: OnRtnTrade(pTrade)
            Note over CTPCommand: Prints trade details:<br/>Price, Volume, TradeID
            API->>CTPCommand: OnRtnOrder(pOrder)
            Note over CTPCommand: OrderStatus = AllTraded
        else Order Partially Filled
            Exchange->>API: Partial fill
            API->>CTPCommand: OnRtnTrade(pTrade)
            API->>CTPCommand: OnRtnOrder(pOrder)
            Note over CTPCommand: VolumeTraded updated
        end
    else Order Rejected
        API->>CTPCommand: OnErrRtnOrderInsert(pInputOrder, pRspInfo)
        Note over CTPCommand: Prints error message
    end
```

**Diagram: Order Lifecycle Callbacks**

Orders trigger multiple callbacks as they progress through different states.

**Sources:** [tools/ctpcommand/ctpcommand.py:323-353](), [tools/ctpcommand/ctpcommand.py:376-427](), [tools/ctpcommand/ctpcommand.py:503-572]()

## Bank-Futures Transfer Operations

### Transfer Prerequisites

Before performing transfers, the account registration must be queried:

```python
def QryAccountRegister(self):
    req = tdapi.CThostFtdcQryAccountregisterField()
    self.api.ReqQryAccountregister(req, 0)

def OnRspQryAccountregister(self, pAccountregister, pRspInfo, nRequestID, bIsLast):
    if pAccountregister is not None:
        # Store account registration details
        self.Accountregister.AccountID = pAccountregister.AccountID
        self.Accountregister.BankID = pAccountregister.BankID
        self.Accountregister.BankBranchID = pAccountregister.BankBranchID
        self.Accountregister.BankAccount = pAccountregister.BankAccount
        self.Accountregister.BrokerID = pAccountregister.BrokerID
        # ... (stores all registration fields)
```

The `Accountregister` field stores bank-futures binding information needed for transfers.

**Sources:** [tools/ctpcommand/ctpcommand.py:206-208](), [tools/ctpcommand/ctpcommand.py:950-984]()

### Transfer Methods

```mermaid
graph TB
    subgraph "Transfer Operations"
        MoneyTransferToCTP["MoneyTransferToCTP(Amount, Password)<br/>line 230-248"]
        MoneyTransferToBank["MoneyTransferToBank(Amount, Password)<br/>line 250-268"]
        QueryBankAccount["QueryBankAccount(Password)<br/>line 210-228"]
    end
    
    subgraph "Request Construction"
        ToCTP["CThostFtdcReqTransferField<br/>TradeCode = '202001'<br/>Uses Accountregister fields"]
        ToBank["CThostFtdcReqTransferField<br/>TradeCode = '202002'<br/>Uses Accountregister fields"]
        QueryBank["CThostFtdcReqQueryAccountField<br/>TradeCode = '204002'<br/>Uses Accountregister fields"]
    end
    
    subgraph "API Calls"
        ReqFromBankToFutureByFuture["ReqFromBankToFutureByFuture"]
        ReqFromFutureToBankByFuture["ReqFromFutureToBankByFuture"]
        ReqQueryBankAccountMoneyByFuture["ReqQueryBankAccountMoneyByFuture"]
    end
    
    subgraph "Response Callbacks"
        OnRspFromBankToFuture["OnRspFromBankToFutureByFuture<br/>line 1119-1138"]
        OnRspFromFutureToBank["OnRspFromFutureToBankByFuture<br/>line 1140-1159"]
        OnRspQueryBankAccountMoney["OnRspQueryBankAccountMoneyByFuture<br/>line 1161-1178"]
    end
    
    subgraph "Notification Callbacks"
        OnRtnFromBankToFuture["OnRtnFromBankToFutureByFuture<br/>Notification callback<br/>line 1038-1051"]
        OnRtnFromFutureToBank["OnRtnFromFutureToBankByFuture<br/>Notification callback<br/>line 1053-1066"]
        OnRtnQueryBankBalance["OnRtnQueryBankBalanceByFuture<br/>Notification callback<br/>line 1076-1089"]
    end
    
    MoneyTransferToCTP --> ToCTP
    MoneyTransferToBank --> ToBank
    QueryBankAccount --> QueryBank
    
    ToCTP --> ReqFromBankToFutureByFuture
    ToBank --> ReqFromFutureToBankByFuture
    QueryBank --> ReqQueryBankAccountMoneyByFuture
    
    ReqFromBankToFutureByFuture --> OnRspFromBankToFuture
    ReqFromFutureToBankByFuture --> OnRspFromFutureToBank
    ReqQueryBankAccountMoneyByFuture --> OnRspQueryBankAccountMoney
    
    ReqFromBankToFutureByFuture -.-> OnRtnFromBankToFuture
    ReqFromFutureToBankByFuture -.-> OnRtnFromFutureToBank
    ReqQueryBankAccountMoneyByFuture -.-> OnRtnQueryBankBalance
```

**Diagram: Bank-Futures Transfer Flow**

Transfer operations involve both response callbacks (OnRsp*) and notification callbacks (OnRtn*) for different stages of processing.

**Sources:** [tools/ctpcommand/ctpcommand.py:210-268](), [tools/ctpcommand/ctpcommand.py:1038-1178]()

### Trade Codes

The bank-futures transfer system uses specific trade codes:

| Trade Code | Operation | Method |
|------------|-----------|--------|
| `202001` | Bank to Futures Transfer | `MoneyTransferToCTP()` |
| `202002` | Futures to Bank Transfer | `MoneyTransferToBank()` |
| `204002` | Query Bank Balance | `QueryBankAccount()` |

**Sources:** [tools/ctpcommand/ctpcommand.py:216](), [tools/ctpcommand/ctpcommand.py:232](), [tools/ctpcommand/ctpcommand.py:252]()

## Settlement Operations

### Settlement Query and Confirmation

```python
def QrySettlementInfo(self, TradingDay):
    req = tdapi.CThostFtdcQrySettlementInfoField()
    req.BrokerID = self.broker
    req.InvestorID = self.user
    req.TradingDay = TradingDay
    self.api.ReqQrySettlementInfo(req, 0)

def ConfirmSettlementInfo(self):
    req = tdapi.CThostFtdcSettlementInfoConfirmField()
    req.BrokerID = self.broker
    req.InvestorID = self.user
    self.api.ReqSettlementInfoConfirm(req, 0)
```

The `OnRspQrySettlementInfo()` callback prints the settlement document content directly:

```python
def OnRspQrySettlementInfo(self, pSettlementInfo, pRspInfo, nRequestID, bIsLast):
    if pSettlementInfo is not None:
        print(pSettlementInfo.Content)  # Raw settlement document text
    if bIsLast == True:
        print("Completed.")
```

Settlement confirmation returns details via `OnRspSettlementInfoConfirm()` including:
- `BrokerID`, `InvestorID`
- `ConfirmDate`, `ConfirmTime`
- `CurrencyID`

**Sources:** [tools/ctpcommand/ctpcommand.py:144-155](), [tools/ctpcommand/ctpcommand.py:317-322](), [tools/ctpcommand/ctpcommand.py:886-894]()

## Implementation Details

### Session Management

The tool maintains session state through instance variables:

```python
def __init__(self, host, broker, user, password, appid, authcode):
    self.broker = broker
    self.user = user
    self.password = password
    self.appid = appid
    self.authcode = authcode
    
    self.TradingDay = ""      # Set during login
    self.FrontID = 0          # Set during login
    self.SessionID = 0        # Set during login
    self.OrderRef = 0         # Incremented with each order
    
    self.Accountregister = tdapi.CThostFtdcAccountregisterField()
```

The `FrontID`, `SessionID`, and `OrderRef` trio uniquely identifies orders from this session.

**Sources:** [tools/ctpcommand/ctpcommand.py:14-26]()

### Subscription Configuration

The tool subscribes to both private and public topics in quick mode:

```python
self.api.SubscribePrivateTopic(tdapi.THOST_TERT_QUICK)
self.api.SubscribePublicTopic(tdapi.THOST_TERT_QUICK)
```

`THOST_TERT_QUICK` requests only the current state without historical data, suitable for interactive tools.

**Sources:** [tools/ctpcommand/ctpcommand.py:32-33]()

### Error Handling

All response callbacks check for errors:

```python
def OnRspQryInstrument(self, pInstrument, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"OnRspQryInstrument failed: {pRspInfo.ErrorMsg}")
        return
    
    if pInstrument is not None:
        # Print instrument details
        
    if bIsLast == True:
        print("Completed.")
```

The `bIsLast` flag indicates the final response in a series, triggering the "Completed." message.

**Sources:** [tools/ctpcommand/ctpcommand.py:429-471]()

### Threading Synchronization

The main thread uses a semaphore to wait for login completion:

```python
# In main
semaphore = threading.Semaphore(0)
ctpcommand = CTPCommand(host, broker, user, password, appid, authcode)
ctpcommand.Run()

# wait for login ok.
semaphore.acquire()  # Blocks until released

# In OnRspUserLogin callback
semaphore.release()  # Unblocks main thread
```

This ensures the command loop doesn't start until authentication and login succeed.

**Sources:** [tools/ctpcommand/ctpcommand.py:1221-1233](), [tools/ctpcommand/ctpcommand.py:315]()

## Differences Between ctpcommand and ctpoptcommand

While the tools are structurally identical, they differ in:

| Aspect | ctpcommand | ctpoptcommand |
|--------|------------|---------------|
| Import | `from openctp_ctp import tdapi` | `from openctp_ctpopt import thosttraderapi as tdapi` |
| Target System | CTP futures trading | CTP stock options trading |
| Example Server | `tcp://180.168.146.187:10130` | `tcp://114.94.59.94:46666` |
| Example Broker | `9999` (SimNow) | `8200` |
| Option Queries | Available but typically unused | Primary use case |
| README Example | SimNow connection | Stock options counter |

Both tools support all commands; the distinction is primarily which trading counter they connect to and which features are most relevant.

**Sources:** [tools/ctpcommand/ctpcommand.py:10](), [tools/ctpoptcommand/ctpoptcommand.py:10](), [tools/ctpcommand/ctpcommand.py:1217-1218](), [tools/ctpoptcommand/README.md:7]()

## Use Cases

### Learning the API

The interactive tools serve as hands-on tutorials for the CTPAPI:
1. Connect to a test environment (TTS 7x24 or SimNow)
2. Execute queries to see response data structures
3. Experiment with order parameters in a risk-free environment
4. Observe callback sequences for different operations

### Debugging Trading Applications

When developing automated trading systems:
1. Use the CLI to verify instrument codes and exchange IDs
2. Check account balances and positions independently
3. Manually test order insertion with specific parameters
4. Query commission and margin rates for cost calculation

### Account Management

For routine account operations:
1. Query daily settlement information
2. Confirm settlements
3. Transfer funds between bank and trading accounts
4. Check transfer history and bank balances

### Testing Connection Parameters

Before deploying applications:
1. Verify front-end server addresses are accessible
2. Test broker IDs, user credentials, and authentication codes
3. Confirm trading permissions for specific instruments
4. Validate API compatibility across different brokers

**Sources:** Overall usage patterns from [tools/ctpcommand/ctpcommand.py:1-1406](), [tools/ctpoptcommand/README.md:1-51]()

---

# Page: Market Data and Connection Tools

# Market Data and Connection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/README.md](tools/README.md)

</details>



This document covers three essential utilities for market data visualization and system diagnostics: the `prices` market data viewer, the `ctpping` connection testing tool, and the `ctpdump` packet analyzer. These tools enable real-time market monitoring, connectivity verification, and network-level debugging for CTP trading systems.

For information about interactive command-line tools for trading operations, see page 5.1. For data export and analysis utilities, see page 5.3.

## Overview

OpenCTP provides three specialized tools for market data display and system diagnostics. These tools serve different but complementary purposes in the trading system lifecycle:

```mermaid
graph TB
    subgraph "Market Data Tools"
        PRICES["prices<br/>Market Data Viewer"]
    end
    
    subgraph "Connection Tools"
        CTPPING["ctpping<br/>Connection Tester"]
    end
    
    subgraph "Diagnostic Tools"
        CTPDUMP["ctpdump<br/>Packet Analyzer"]
    end
    
    subgraph "CTP API Layer"
        MDAPI["thostmduserapi*.dll/.so<br/>Market Data API"]
        TRADERAPI["thosttraderapi*.dll/.so<br/>Trading API"]
    end
    
    subgraph "Target Systems"
        CTP_FRONT["CTP Frontend Servers"]
        EXCHANGE["Exchange Systems"]
        NETWORK["Network Infrastructure"]
    end
    
    PRICES --> MDAPI
    CTPPING --> MDAPI
    CTPDUMP --> NETWORK
    
    MDAPI --> CTP_FRONT
    TRADERAPI --> CTP_FRONT
    CTP_FRONT --> EXCHANGE
    
    PRICES -.->|"DLL Swapping"| TRADERAPI
    CTPDUMP -.->|"Monitors"| MDAPI
    CTPDUMP -.->|"Monitors"| TRADERAPI
```

**Market Data and Connection Tools Architecture**

| Tool | Primary Purpose | Key Capability | Use Case |
|------|----------------|----------------|----------|
| `prices` | Market data display | DLL swapping for multi-broker support | Real-time quote monitoring |
| `ctpping` | Connection testing | Latency measurement | Pre-deployment verification |
| `ctpdump` | Packet analysis | Protocol inspection | Network debugging |

Sources: [tools/README.md:1-20]()

## prices Tool

The `prices` tool is a market data display utility that visualizes real-time quotes from CTP and compatible trading systems. Its key feature is the ability to connect to different broker systems by swapping the underlying DLL/SO files without code changes.

### Core Functionality

The tool provides comprehensive market data visualization capabilities:

- **Real-Time Quote Display**: Shows live bid/ask prices, volumes, and market depth
- **DLL Swapping Support**: Connect to different brokers (CTP, stock options, etc.) by replacing `thostmduserapi*.dll/.so` files
- **Multi-Broker Compatibility**: Works with any broker adapter that implements the CTPAPI market data interface
- **Cross-Platform Operation**: Available for both Windows and Linux platforms

```mermaid
graph LR
    subgraph "prices Application"
        PRICES_EXE["prices executable"]
        CONFIG["Configuration<br/>Symbols & Servers"]
    end
    
    subgraph "Swappable MD Libraries"
        CTP_MD["thostmduserapi.dll/so<br/>CTP Production"]
        TTS_MD["thostmduserapi_se.dll/so<br/>TTS Simulation"]
        XTP_MD["thostmduserapi_xtp.dll/so<br/>Zhongtai XTP"]
        TORA_MD["thostmduserapi_tora.dll/so<br/>Huaxin TORA"]
    end
    
    subgraph "Market Data Sources"
        CTP_SRV["CTP Servers"]
        TTS_SRV["TTS 7x24 Simulation"]
        XTP_SRV["XTP Stock Market"]
        TORA_SRV["TORA Stock/Options"]
    end
    
    PRICES_EXE --> CONFIG
    PRICES_EXE -.->|"Runtime Link"| CTP_MD
    PRICES_EXE -.->|"OR"| TTS_MD
    PRICES_EXE -.->|"OR"| XTP_MD
    PRICES_EXE -.->|"OR"| TORA_MD
    
    CTP_MD --> CTP_SRV
    TTS_MD --> TTS_SRV
    XTP_MD --> XTP_SRV
    TORA_MD --> TORA_SRV
```

**prices DLL Swapping Architecture**

### DLL Swapping Workflow

The DLL swapping mechanism enables the same `prices` executable to connect to different trading systems:

1. **Select Target System**: Determine which broker or simulation environment to connect to
2. **Replace Library File**: Copy the appropriate `thostmduserapi*.dll/.so` to the working directory
3. **Configure Connection**: Update configuration file with server addresses and instrument codes
4. **Launch Application**: Run `prices` executable, which dynamically loads the library
5. **Display Market Data**: Real-time quotes appear using the selected data source

**Example Workflow:**
```bash
# Connect to CTP production
cp thostmduserapi.dll prices_directory/
./prices

# Switch to TTS simulation (same executable)
cp thostmduserapi_se.dll prices_directory/thostmduserapi.dll
./prices

# Switch to XTP stock market (same executable)
cp thostmduserapi_xtp.dll prices_directory/thostmduserapi.dll
./prices
```

This pattern exemplifies OpenCTP's core design principle: write once, connect anywhere through interface standardization.

### Use Cases

The `prices` tool serves multiple operational scenarios:

- **Market Monitoring**: Real-time observation of price movements and market conditions
- **Multi-Broker Comparison**: Quickly switch between data sources to compare quotes
- **Development Testing**: Verify market data feeds during application development
- **Connection Validation**: Confirm market data subscriptions are working correctly

Sources: [tools/README.md:5-7]()

## ctpping Tool

The `ctpping` tool is a lightweight network testing utility designed for CTP systems. It sends empty login messages through the CTP protocol and measures response times to determine system availability and network latency.

### Core Functionality

The tool implements a minimal but effective testing mechanism:

- **Protocol Utilization**: Leverages the unified CTP communication protocol used by both trading and market data frontends
- **Login Interface Testing**: Sends empty login messages to test system responsiveness
- **Latency Measurement**: Calculates and displays network round-trip time in milliseconds
- **Connection Verification**: Confirms link availability and system accessibility

```mermaid
sequenceDiagram
    participant ctpping_exe as "ctpping executable"
    participant thostmduserapi_se as "thostmduserapi_se.dll/so"
    participant CTP_Server as "CTP Frontend Server"
    
    ctpping_exe->>thostmduserapi_se: "CreateFtdcMdApi()"
    ctpping_exe->>thostmduserapi_se: "RegisterFront(address)"
    ctpping_exe->>thostmduserapi_se: "Init()"
    thostmduserapi_se->>CTP_Server: "Connect + Empty Login"
    
    CTP_Server->>thostmduserapi_se: "Login Response"
    thostmduserapi_se->>ctpping_exe: "OnRspUserLogin callback"
    ctpping_exe->>ctpping_exe: "Calculate elapsed time"
    ctpping_exe->>ctpping_exe: "Output: connected + latency"
```

**ctpping Communication Sequence**

Sources: [demo/ctpping/readme.md:7-8]()

### Usage and Examples

The `ctpping` tool follows a simple command-line interface pattern:

```bash
ctpping address
```

**Example Usage:**
```bash
ctpping tcp://180.168.146.187:10130
ctpping tcp://180.168.146.187:10131
```

**Expected Output:**
```
connected.
response time: 8 milliseconds
```

The tool accepts standard CTP connection strings using the `tcp://` protocol specification with IP address and port combinations.

Sources: [demo/ctpping/readme.md:11-26]()

## Implementation Architecture

The `ctpping` tool is implemented as a lightweight C++ application that directly interfaces with the CTP API libraries. The implementation is intentionally minimal, consisting of only a few dozen lines of code to maintain simplicity and fast execution.

```mermaid
graph LR
    subgraph "ctpping Implementation"
        MAIN["main() function"]
        CTPPING_CPP["ctpping.cpp"]
    end
    
    subgraph "CTP API Dependencies"
        MDAPI_LIB["thostmduserapi_se.lib (Windows)"]
        MDAPI_SO["thostmduserapi_se.so (Linux)"]
    end
    
    subgraph "Build Targets"
        WIN_EXE["ctpping.exe"]
        LINUX_EXE["ctpping (Linux)"]
    end
    
    CTPPING_CPP --> MAIN
    MAIN --> MDAPI_LIB
    MAIN --> MDAPI_SO
    MDAPI_LIB --> WIN_EXE
    MDAPI_SO --> LINUX_EXE
```

**ctpping Build Architecture**

### API Integration

The tool integrates with the CTP market data API (`thostmduserapi_se`) rather than the trading API, as both frontend types use the same underlying communication protocol for login operations. This design choice provides:

- **Universal Compatibility**: Works with both trading and market data frontends
- **Minimal Dependencies**: Requires only the market data API library
- **Lightweight Operation**: Avoids unnecessary trading API overhead

Sources: [demo/ctpping/readme.md:7-8]()

## Compilation and Deployment

The `ctpping` tool supports cross-platform compilation with platform-specific build commands:

### Windows Compilation
```bash
cl ctpping.cpp thostmduserapi_se.lib
```

### Linux Compilation
```bash
g++ --std=c++11 -o ctpping ctpping.cpp thostmduserapi_se.so
```

### Build Requirements

| Platform | Compiler | CTP Library | C++ Standard |
|----------|----------|-------------|--------------|
| Windows  | MSVC (`cl`) | `thostmduserapi_se.lib` | Default |
| Linux    | GCC (`g++`) | `thostmduserapi_se.so` | C++11 |

The tool requires the appropriate CTP API library files to be available in the build environment. These libraries provide the necessary communication protocol implementation for interfacing with CTP systems.

Sources: [demo/ctpping/readme.md:27-36]()

## Use Cases and Applications

The `ctpping` tool serves several important functions in CTP system deployment and maintenance:

### Pre-Deployment Testing
- **Network Connectivity Verification**: Confirms network paths to CTP systems
- **System Availability Checking**: Verifies CTP frontend accessibility
- **Latency Baseline Establishment**: Measures baseline response times

### Operational Monitoring
- **Health Check Integration**: Can be integrated into monitoring scripts
- **Performance Baseline Comparison**: Ongoing latency monitoring
- **Troubleshooting Support**: Quick connectivity diagnostics

### Development and Testing
- **Development Environment Validation**: Confirms test environment connectivity
- **Load Testing Preparation**: Baseline measurements before load testing
- **Integration Testing**: Verifies CTP API integration functionality

The tool's simplicity and fast execution make it ideal for automated monitoring scripts and continuous integration pipelines.

Sources: [demo/ctpping/readme.md:1-36]()

---

# Page: Data Processing and Analysis Tools

# Data Processing and Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/settlement_parser.py](demo/settlement_parser.py)
- [tools/README.md](tools/README.md)

</details>



## Purpose and Scope

This document covers the settlement document processing and analysis tools provided by OpenCTP. These tools parse CTP settlement statements (daily trading summaries) and convert them into structured formats (JSON, Excel) for analysis, reporting, and integration into external systems.

For market data display and connection testing tools, see page 5.2. For interactive command-line interfaces, see page 5.1.

## Overview

OpenCTP provides settlement document processing tools in two implementations:

| Tool | Language | Input | Output | Location |
|------|----------|-------|--------|----------|
| `ctpsettle` | C/C++ | CTP settlement text | JSON format | [tools/ctpsettle]() |
| `settlement_parser.py` | Python | CTP settlement text | JSON, Excel, pandas DataFrames | [demo/settlement_parser.py]() |

These tools enable systematic extraction of trading data from daily settlement reports for accounting, risk analysis, performance monitoring, and regulatory compliance.

**Sources:** [tools/README.md:13-15](), [demo/README.md:17-19]()

## Settlement Data Processing Architecture

The following diagram illustrates how settlement processing tools integrate with the OpenCTP trading workflow:

**Settlement Processing Data Flow**

```mermaid
graph TB
    subgraph "Trading_System"
        TraderApi["CThostFtdcTraderApi"]
        DailyTrade["Daily Trading Activity"]
        SettlementReq["ReqQrySettlementInfo()"]
    end
    
    subgraph "Settlement_Documents"
        RawText["Raw Settlement Text<br/>Multi-line text format<br/>Chinese + English labels"]
        ConfirmResponse["OnRspQrySettlementInfo()<br/>CThostFtdcSettlementInfoField"]
    end
    
    subgraph "Processing_Tools"
        ctpsettle["ctpsettle<br/>C/C++ parser"]
        PyParser["settlement_parser.py<br/>SettlementParser class"]
    end
    
    subgraph "Structured_Output"
        JSON["settlement.json<br/>Structured data"]
        Excel["settlement_parsed_YYYYMMDD.xlsx<br/>Multi-sheet workbook"]
        DataFrames["pandas DataFrames<br/>client_info, account_summary,<br/>transactions, positions, etc."]
    end
    
    subgraph "Analysis_Applications"
        Accounting["Accounting Systems"]
        RiskMgmt["Risk Management"]
        Performance["Performance Analytics"]
        Compliance["Regulatory Reporting"]
    end
    
    DailyTrade --> SettlementReq
    TraderApi --> SettlementReq
    SettlementReq --> ConfirmResponse
    ConfirmResponse --> RawText
    
    RawText --> ctpsettle
    RawText --> PyParser
    
    ctpsettle --> JSON
    PyParser --> Excel
    PyParser --> DataFrames
    
    JSON --> Accounting
    Excel --> Performance
    DataFrames --> RiskMgmt
    DataFrames --> Compliance
```

**Sources:** [demo/settlement_parser.py:1-433](), [tools/README.md:13-15]()

## Settlement Document Structure

CTP settlement documents are text-based reports generated daily after market close. They contain comprehensive trading activity summaries in a semi-structured format with Chinese and English labels.

### Settlement Document Sections

**Settlement Document Components**

```mermaid
graph TB
    subgraph "Settlement_Document_Structure"
        Header["Header Section<br/>Date, Client ID, Client Name"]
        
        subgraph "Account_Financials"
            Summary["Account Summary<br/>Balance b/f, Deposits, P/L,<br/>Commissions, Balance c/f"]
            Equity["Client Equity<br/>Available Funds, Margin,<br/>Risk Degree"]
        end
        
        subgraph "Trading_Details"
            DepWith["Deposit/Withdrawal Records<br/>Date, Type, Amount, Note"]
            Trans["Transaction Records<br/>Exchange, Instrument, Price,<br/>Lots, Fee, P/L"]
            Closed["Position Closed Details<br/>Open/Close dates, Prices,<br/>Realized P/L"]
        end
        
        subgraph "Position_Info"
            Detail["Positions Detail<br/>Per-instrument, Open date,<br/>Quantity, MTM P/L, Margin"]
            PosSummary["Positions Summary<br/>Long/Short aggregates,<br/>Average prices, Total margin"]
        end
    end
    
    Header --> Account_Financials
    Account_Financials --> Trading_Details
    Trading_Details --> Position_Info
```

### Key Data Elements

| Section | Fields | Description |
|---------|--------|-------------|
| **Header** | `settlement_date`, `client_id`, `client_name` | Basic identification |
| **Account Summary** | `balance_bf`, `deposit_withdrawal`, `realized_pl`, `mtm_pl`, `commission`, `balance_cf`, `client_equity`, `fund_avail`, `risk_degree` | Financial status |
| **Deposit/Withdrawal** | `date`, `type`, `deposit`, `withdrawal`, `note` | Cash movements |
| **Transactions** | `date`, `exchange`, `instrument`, `buy_sell`, `price`, `lots`, `turnover`, `open_close`, `fee`, `realized_pl` | Trade executions |
| **Position Closed** | `close_date`, `open_date`, `instrument`, `buy_sell`, `lots`, `open_price`, `trans_price`, `realized_pl` | Closed position details |
| **Positions Detail** | `instrument`, `open_date`, `buy_sell`, `position`, `open_price`, `settlement_price`, `mtm_pl`, `margin` | Current holdings |
| **Positions Summary** | `instrument`, `long_pos`, `avg_buy_price`, `short_pos`, `avg_sell_price`, `mtm_pl`, `margin` | Aggregated positions |

**Sources:** [demo/settlement_parser.py:39-313]()

## ctpsettle - C++ Settlement Parser

### Purpose and Functionality

`ctpsettle` is a C/C++ command-line tool that parses CTP settlement documents and outputs structured JSON. It is optimized for performance and can be integrated into high-throughput processing pipelines.

### Usage Pattern

```
ctpsettle <input_settlement.txt> <output_settlement.json>
```

The tool:
1. Reads raw settlement text from input file
2. Parses sections using pattern matching
3. Extracts numerical and text data
4. Outputs JSON with structured key-value pairs

### Output Format

The JSON output contains hierarchical objects representing all settlement sections, making it suitable for:
- Import into databases
- Processing by backend services
- Integration with third-party analytics platforms
- Automated compliance reporting

**Sources:** [tools/README.md:13-15]()

## settlement_parser.py - Python Settlement Parser

### Architecture and Design

The Python implementation provides a more feature-rich settlement processing solution with data export capabilities. The `SettlementParser` class encapsulates all parsing logic and output generation.

**SettlementParser Class Structure**

```mermaid
graph TB
    subgraph "SettlementParser_Class"
        Init["__init__(file_path)<br/>Initialize parser with file"]
        
        subgraph "Private_Parsing_Methods"
            ReadFile["_read_file()<br/>Load with UTF-8/GBK fallback"]
            ParseHeader["_parse_header()<br/>Extract date & client info"]
            ParseAccount["_parse_account_summary()<br/>Extract 24+ financial fields"]
            ParseDeposit["_parse_deposit_withdrawal()<br/>Parse deposit/withdrawal table"]
            ParseTrans["_parse_transactions()<br/>Parse transaction records"]
            ParseClosed["_parse_position_closed()<br/>Parse closed positions"]
            ParseDetail["_parse_positions_detail()<br/>Parse position details"]
            ParseSummary["_parse_positions_summary()<br/>Parse position summary"]
        end
        
        subgraph "Public_Methods"
            Parse["parse()<br/>Execute all parsing steps"]
            GetDF["get_dataframes()<br/>Return pandas DataFrames"]
            SaveExcel["save_to_excel(output_path)<br/>Export to Excel workbook"]
            Validate["validate_parsing()<br/>Check data completeness"]
        end
        
        subgraph "Data_Attributes"
            ClientInfo["self.client_info"]
            AccountSummary["self.account_summary"]
            DepositList["self.deposit_withdrawal"]
            TransList["self.transactions"]
            ClosedList["self.position_closed"]
            DetailList["self.positions_detail"]
            SummaryList["self.positions_summary"]
        end
    end
    
    Init --> ReadFile
    Parse --> ParseHeader
    Parse --> ParseAccount
    Parse --> ParseDeposit
    Parse --> ParseTrans
    Parse --> ParseClosed
    Parse --> ParseDetail
    Parse --> ParseSummary
    
    ParseHeader --> ClientInfo
    ParseAccount --> AccountSummary
    ParseDeposit --> DepositList
    ParseTrans --> TransList
    ParseClosed --> ClosedList
    ParseDetail --> DetailList
    ParseSummary --> SummaryList
    
    GetDF --> ClientInfo
    GetDF --> AccountSummary
    SaveExcel --> GetDF
    Validate --> AccountSummary
```

**Sources:** [demo/settlement_parser.py:5-27]()

### Parsing Implementation Details

#### File Reading with Encoding Detection

The parser handles multiple character encodings common in CTP settlements:

```python
# demo/settlement_parser.py:19-27
def _read_file(self):
    try:
        with open(self.file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except UnicodeDecodeError:
        # Fallback for GBK encoding
        with open(self.file_path, 'r', encoding='gbk') as file:
            return file.read()
```

**Sources:** [demo/settlement_parser.py:19-27]()

#### Regular Expression Parsing

Each section is parsed using targeted regex patterns. For example, account summary parsing:

**Account Summary Parsing Pattern**

```mermaid
graph LR
    subgraph "Regex_Patterns"
        Pattern1["r'期初结存\\s+Balance b/f:\\s+([\\d.-]+)'"]
        Pattern2["r'出\\s*入\\s*金\\s+Deposit/Withdrawal:\\s+([\\d.-]+)'"]
        Pattern3["r'平仓盈亏\\s+Realized P/L:\\s+([\\d.-]+)'"]
        Pattern4["r'手\\s*续\\s*费\\s+Commission:\\s+([\\d.-]+)'"]
        Pattern5["r'客户权益\\s+Client Equity:\\s+([\\d.-]+)'"]
        Pattern6["r'可用资金\\s+Fund Avail:\\s+([\\d.-]+)'"]
        Pattern7["r'风\\s*险\\s*度\\s+Risk Degree:\\s+([\\d.-]+%)'"]
    end
    
    subgraph "Extracted_Fields"
        Field1["balance_bf: float"]
        Field2["deposit_withdrawal: float"]
        Field3["realized_pl: float"]
        Field4["commission: float"]
        Field5["client_equity: float"]
        Field6["fund_avail: float"]
        Field7["risk_degree: string"]
    end
    
    Pattern1 --> Field1
    Pattern2 --> Field2
    Pattern3 --> Field3
    Pattern4 --> Field4
    Pattern5 --> Field5
    Pattern6 --> Field6
    Pattern7 --> Field7
```

The parser uses 24+ patterns to extract all financial fields from the account summary section.

**Sources:** [demo/settlement_parser.py:55-96]()

#### Table Parsing for Transaction Records

Transaction records are parsed from tabular sections using multi-column regex:

```python
# Example from _parse_transactions
# demo/settlement_parser.py:143
rows = re.findall(r'\|(.*?)\|(.*?)\|(.*?)\|...\|', section_content)
```

Each row is converted to a structured dictionary with typed fields:

| Field | Type | Example |
|-------|------|---------|
| `date` | string | "20231215" |
| `exchange` | string | "SHFE" |
| `instrument` | string | "rb2401" |
| `buy_sell` | string | "买" / "卖" |
| `price` | float | 3850.0 |
| `lots` | int | 2 |
| `turnover` | float | 77000.0 |
| `open_close` | string | "开仓" / "平仓" |
| `fee` | float | 7.7 |
| `realized_pl` | float | 120.0 |

**Sources:** [demo/settlement_parser.py:129-175]()

### Data Validation and Quality Checks

The parser implements validation to ensure parsing completeness:

**Validation Flow**

```mermaid
graph TD
    subgraph "Validation_Process"
        ParseComplete["parse() completes"]
        CountCheck["Compare parsed count<br/>vs. table footer count"]
        KeyCheck["Verify required fields<br/>in account_summary"]
        
        subgraph "Validation_Results"
            Complete["validation['complete'] = True"]
            Incomplete["validation['complete'] = False"]
            Summary["validation['summary'] dict<br/>with missing/incomplete info"]
        end
    end
    
    ParseComplete --> CountCheck
    ParseComplete --> KeyCheck
    
    CountCheck -->|Match| Complete
    CountCheck -->|Mismatch| Incomplete
    KeyCheck -->|All present| Complete
    KeyCheck -->|Missing| Incomplete
    
    Incomplete --> Summary
```

Example validation warnings:

```python
# demo/settlement_parser.py:174-175
if total_rows > 0 and len(self.transactions) != total_rows:
    print(f"警告: 成交记录解析不完整，总条数应为 {total_rows}，实际解析 {len(self.transactions)} 条")
```

**Sources:** [demo/settlement_parser.py:174-175](), [demo/settlement_parser.py:353-373]()

### Output Generation

#### pandas DataFrames

The `get_dataframes()` method converts all parsed lists into pandas DataFrames:

```python
# demo/settlement_parser.py:315-326
dfs = {
    'client_info': pd.DataFrame([self.client_info]),
    'account_summary': pd.DataFrame([self.account_summary]),
    'deposit_withdrawal': pd.DataFrame(self.deposit_withdrawal),
    'transactions': pd.DataFrame(self.transactions),
    'position_closed': pd.DataFrame(self.position_closed),
    'positions_detail': pd.DataFrame(self.positions_detail),
    'positions_summary': pd.DataFrame(self.positions_summary)
}
```

**Sources:** [demo/settlement_parser.py:315-326]()

#### Excel Export

The `save_to_excel()` method creates a multi-sheet workbook:

**Excel Output Structure**

```mermaid
graph TB
    subgraph "Excel_Workbook_Structure"
        File["settlement_parsed_YYYYMMDD.xlsx"]
        
        subgraph "Worksheets"
            Sheet1["客户信息<br/>Client info"]
            Sheet2["资金状况<br/>Account summary"]
            Sheet3["出入金明细<br/>Deposit/Withdrawal"]
            Sheet4["成交记录<br/>Transactions"]
            Sheet5["平仓明细<br/>Position closed"]
            Sheet6["持仓明细<br/>Positions detail"]
            Sheet7["持仓汇总<br/>Positions summary"]
        end
    end
    
    File --> Sheet1
    File --> Sheet2
    File --> Sheet3
    File --> Sheet4
    File --> Sheet5
    File --> Sheet6
    File --> Sheet7
```

Each sheet contains a pandas DataFrame exported with proper column headers and formatting.

**Sources:** [demo/settlement_parser.py:328-351]()

## Integration with Trading Workflows

### Typical Usage Workflow

Settlement processing integrates into daily trading operations:

**Daily Settlement Processing Workflow**

```mermaid
graph TB
    subgraph "Trading_Day_End"
        MarketClose["Market Close<br/>15:00 or later"]
        Settlement["Exchange Settlement<br/>Compute P/L, margins"]
        QuerySettle["ReqQrySettlementInfo()<br/>Retrieve settlement"]
        ConfirmSettle["ReqSettlementInfoConfirm()<br/>Confirm receipt"]
    end
    
    subgraph "Data_Extraction"
        SaveFile["Save settlement text<br/>settlement_YYYYMMDD.txt"]
        RunParser["Run settlement parser<br/>ctpsettle or settlement_parser.py"]
    end
    
    subgraph "Data_Processing"
        ParseData["Parse structured data"]
        ValidateData["Validate completeness"]
        ExportData["Export JSON/Excel"]
    end
    
    subgraph "Business_Applications"
        DailyReport["Daily P/L Report"]
        RiskCalc["Risk Metrics Update"]
        AccountRec["Account Reconciliation"]
        PerformanceTrack["Performance Tracking"]
        TaxPrep["Tax Documentation"]
    end
    
    MarketClose --> Settlement
    Settlement --> QuerySettle
    QuerySettle --> ConfirmSettle
    ConfirmSettle --> SaveFile
    
    SaveFile --> RunParser
    RunParser --> ParseData
    ParseData --> ValidateData
    ValidateData --> ExportData
    
    ExportData --> DailyReport
    ExportData --> RiskCalc
    ExportData --> AccountRec
    ExportData --> PerformanceTrack
    ExportData --> TaxPrep
```

**Sources:** [demo/settlement_parser.py:375-433]()

### Example Analysis Tasks

The parsed settlement data enables various analytical tasks:

| Analysis Type | Data Source | Method |
|---------------|-------------|--------|
| **Daily P/L Tracking** | `account_summary.realized_pl` + `account_summary.mtm_pl` | Sum realized and unrealized gains |
| **Trading Activity Summary** | `transactions` DataFrame | Aggregate by instrument, direction |
| **Commission Analysis** | `transactions.fee` | Sum fees, compute effective rate |
| **Position Risk** | `positions_detail` with `margin` | Calculate margin utilization |
| **Instrument Performance** | `position_closed` with `realized_pl` | Group by instrument, compute returns |
| **Cash Flow Analysis** | `deposit_withdrawal` records | Track deposits, withdrawals, net flow |

**Sources:** [demo/settlement_parser.py:408-430]()

## Usage Patterns and Best Practices

### Data Export Workflow

1. **Initial Setup**: Configure connection parameters for target CTP environment
2. **Data Collection**: Use `ctpdump` to extract current system state
3. **Settlement Processing**: Apply `ctpsettle` to parse settlement reports
4. **Template Generation**: Run `ctpschema` for code generation needs
5. **Analysis**: Process JSON outputs with analytical tools

### Performance Considerations

- Query operations are subject to CTP API rate limits
- Large datasets may require batch processing
- JSON output files can be substantial for active accounts
- Settlement parsing requires adequate memory for large reports

### Error Handling

The tools implement standard CTP API error handling patterns:
- Connection timeout management
- Rate limit compliance
- Data validation checks
- Graceful degradation for partial failures

**Sources:** [tools/README.md:1-30]()

---

# Page: Protocol Definition and Code Generation

# Protocol Definition and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)

</details>



This document describes the FTD-XML system, which serves as the meta-programming foundation for openctp. The FTD-XML system defines the entire CTP trading protocol in a structured XML format and generates the CTPAPI headers, data structures, and interface definitions through template-based code generation.

**Scope**: This page covers the protocol definition format, XML schema structure, package and field definitions, and the code generation pipeline. For information about how to use the generated CTPAPI interface in applications, see [CTPAPI Standard Interface](#2.1). For details on building language bindings from the generated headers, see [Build System and Compilation](#3.2).

## FTD Protocol Overview

The FTD (Futures Trading Data) protocol is the communication protocol used by the Shanghai Futures Exchange and CTP counter systems. The protocol defines a message-based communication model where all interactions between clients and trading systems are structured as typed packages containing specific data fields.

The openctp project maintains XML definitions for multiple CTP API versions (6.3.15 through 6.7.11), allowing the entire API surface to be regenerated, versioned, and extended systematically. This approach ensures consistency across adapters, language bindings, and documentation.

**Sources**: [tools/FTD-XML/README.md:1-8]()

### Protocol Communication Model

```mermaid
graph TB
    subgraph "Client Application"
        APP["Client Code"]
        API_SEND["CThostFtdcTraderApi::ReqXxx()"]
        API_RECV["CThostFtdcTraderSpi::OnRspXxx()"]
    end
    
    subgraph "FTD Protocol Messages"
        REQ["Request Package<br/>ReqAuthenticate<br/>ReqUserLogin<br/>ReqOrderInsert"]
        RSP["Response Package<br/>RspAuthenticate<br/>RspUserLogin<br/>RspOrderInsert"]
        RTN["Notification Package<br/>RtnOrder<br/>RtnTrade"]
        ERR["Error Package<br/>ErrRtnOrderInsert<br/>RspError"]
    end
    
    subgraph "Trading System"
        FRONT["CTP Front-End Server"]
    end
    
    APP --> API_SEND
    API_SEND --> REQ
    REQ --> FRONT
    
    FRONT --> RSP
    FRONT --> RTN
    FRONT --> ERR
    
    RSP --> API_RECV
    RTN --> API_RECV
    ERR --> API_RECV
    API_RECV --> APP
```

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:1-746]()

## XML Schema Structure

The FTD protocol is defined in a hierarchical XML document with two primary sections: `<packages>` and `<fields>`. The root element contains metadata and version information.

### Document Structure

```mermaid
graph TB
    ROOT["&lt;FTD&gt;<br/>Root Element<br/>author='openctp'<br/>version='1'"]
    
    PACKAGES["&lt;packages&gt;<br/>Message Type Definitions<br/>196+ package definitions"]
    
    FIELDS["&lt;fields&gt;<br/>Data Structure Definitions<br/>500+ field definitions"]
    
    PKG_ITEM["&lt;package&gt;<br/>name='ReqAuthenticate'<br/>comment='客户端认证请求'"]
    
    PKG_FIELD["&lt;field&gt;<br/>name='ReqAuthenticate'<br/>(references field definition)"]
    
    FIELD_DEF["&lt;fieldDefine&gt;<br/>name='ReqAuthenticate'<br/>comment='客户端认证请求'"]
    
    ITEM["&lt;item&gt;<br/>name='BrokerID'<br/>type='BrokerID'<br/>description='经纪公司代码'"]
    
    ROOT --> PACKAGES
    ROOT --> FIELDS
    
    PACKAGES --> PKG_ITEM
    PKG_ITEM --> PKG_FIELD
    
    FIELDS --> FIELD_DEF
    FIELD_DEF --> ITEM
    
    PKG_FIELD -.->|"References"| FIELD_DEF
```

The XML structure creates a clean separation between message packaging (what messages exist) and data structures (what fields those messages contain). This allows field definitions to be reused across multiple package types.

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:1-10](), [tools/FTD-XML/ctp-6.6.7.xml:747-804]()

### Package Element Structure

Each package element defines a message type in the protocol:

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `name` | Package type identifier | `ReqAuthenticate` |
| `comment` | Chinese description | `客户端认证请求` |

Each package contains one or more `<field>` child elements that reference field definitions by name:

[tools/FTD-XML/ctp-6.6.7.xml:4-10]()

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:4-46]()

### Field Definition Structure

Field definitions specify the actual data structures with their constituent members:

| Element | Attribute | Purpose | Example |
|---------|-----------|---------|---------|
| `<fieldDefine>` | `name` | Structure identifier | `ReqAuthenticate` |
| | `comment` | Structure description | `客户端认证请求` |
| `<item>` | `name` | Field member name | `BrokerID` |
| | `type` | Data type | `BrokerID` |
| | `description` | Field description | `经纪公司代码` |

Example field definition:

[tools/FTD-XML/ctp-6.6.7.xml:791-797]()

This defines a C structure `CThostFtdcReqAuthenticateField` with five members, each having a specific data type.

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:747-1000]()

## Package Types and Naming Conventions

The FTD protocol uses a systematic naming convention to categorize message types by their communication direction and purpose:

### Package Type Categories

```mermaid
graph LR
    subgraph "Client to Server"
        REQ["Req* Packages<br/>Request messages<br/>ReqAuthenticate<br/>ReqUserLogin<br/>ReqOrderInsert<br/>ReqQryInstrument"]
    end
    
    subgraph "Server to Client"
        RSP["Rsp* Packages<br/>Direct responses<br/>RspAuthenticate<br/>RspUserLogin<br/>RspOrderInsert"]
        
        RTN["Rtn* Packages<br/>Asynchronous notifications<br/>RtnOrder<br/>RtnTrade<br/>RtnInstrumentStatus"]
        
        ERRRTN["ErrRtn* Packages<br/>Error notifications<br/>ErrRtnOrderInsert<br/>ErrRtnOrderAction"]
    end
    
    QUERY["ReqQry* / RspQry*<br/>Query operations<br/>ReqQryInstrument<br/>RspQryInstrument"]
    
    REQ --> RSP
    REQ --> ERRRTN
    
    REQ -.->|"Triggers"| RTN
    
    REQ --> QUERY
```

### Package Type Mapping Table

| Prefix | Direction | Purpose | API Method Pattern | Count |
|--------|-----------|---------|-------------------|-------|
| `Req*` | Client → Server | Action requests | `ReqXxx(CThostFtdcXxxField*)` | 60+ |
| `Rsp*` | Server → Client | Synchronous responses | `OnRspXxx(CThostFtdcXxxField*, CThostFtdcRspInfoField*)` | 60+ |
| `Rtn*` | Server → Client | Asynchronous notifications | `OnRtnXxx(CThostFtdcXxxField*)` | 20+ |
| `ErrRtn*` | Server → Client | Error notifications | `OnErrRtnXxx(CThostFtdcXxxField*, CThostFtdcRspInfoField*)` | 10+ |
| `ReqQry*` | Client → Server | Query requests | `ReqQryXxx(CThostFtdcQryXxxField*)` | 40+ |
| `RspQry*` | Server → Client | Query responses | `OnRspQryXxx(CThostFtdcXxxField*, CThostFtdcRspInfoField*)` | 40+ |

### Example Package Sequences

**Authentication Flow**:
- Request: [tools/FTD-XML/ctp-6.6.7.xml:4-6]() - `ReqAuthenticate`
- Response: [tools/FTD-XML/ctp-6.6.7.xml:7-10]() - `RspAuthenticate` (includes `RspInfo`)

**Order Submission Flow**:
- Request: [tools/FTD-XML/ctp-6.6.7.xml:69-71]() - `ReqOrderInsert`
- Success Response: [tools/FTD-XML/ctp-6.6.7.xml:72-75]() - `RspOrderInsert`
- Error Response: [tools/FTD-XML/ctp-6.6.7.xml:610-613]() - `ErrRtnOrderInsert`
- Notification: [tools/FTD-XML/ctp-6.6.7.xml:604-606]() - `RtnOrder` (order status updates)
- Notification: [tools/FTD-XML/ctp-6.6.7.xml:607-609]() - `RtnTrade` (trade confirmation)

**Query Flow**:
- Request: [tools/FTD-XML/ctp-6.6.7.xml:258-260]() - `ReqQryInstrument`
- Response: [tools/FTD-XML/ctp-6.6.7.xml:261-264]() - `RspQryInstrument` (may return multiple records)

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:3-746]()

## Field Definitions and Data Types

Field definitions specify the actual C structures that hold protocol data. Each field definition maps to a C struct in the generated code.

### Common Field Definition Patterns

```mermaid
graph TB
    subgraph "Authentication Fields"
        REQ_AUTH["ReqAuthenticate<br/>BrokerID<br/>UserID<br/>UserProductInfo<br/>AuthCode<br/>AppID"]
        
        RSP_AUTH["RspAuthenticate<br/>BrokerID<br/>UserID<br/>UserProductInfo<br/>AppID<br/>AppType"]
    end
    
    subgraph "Login Fields"
        REQ_LOGIN["ReqUserLogin<br/>BrokerID<br/>UserID<br/>Password<br/>UserProductInfo<br/>MacAddress"]
        
        RSP_LOGIN["RspUserLogin<br/>TradingDay<br/>LoginTime<br/>FrontID<br/>SessionID<br/>MaxOrderRef"]
    end
    
    subgraph "Order Input Fields"
        INPUT_ORDER["InputOrder<br/>BrokerID<br/>InvestorID<br/>InstrumentID<br/>OrderRef<br/>Direction<br/>CombOffsetFlag<br/>LimitPrice<br/>VolumeTotalOriginal"]
    end
    
    subgraph "Common Fields"
        RSP_INFO["RspInfo<br/>ErrorID<br/>ErrorMsg"]
    end
    
    REQ_AUTH --> RSP_INFO
    REQ_LOGIN --> RSP_INFO
    INPUT_ORDER --> RSP_INFO
```

### Field Definition Examples

**Simple Request Field** [tools/FTD-XML/ctp-6.6.7.xml:791-797]():
```xml
<fieldDefine name="ReqAuthenticate" comment="客户端认证请求">
  <item name="BrokerID" type="BrokerID" description="经纪公司代码"/>
  <item name="UserID" type="UserID" description="用户代码"/>
  <item name="UserProductInfo" type="ProductInfo" description="用户端产品信息"/>
  <item name="AuthCode" type="AuthCode" description="认证码"/>
  <item name="AppID" type="AppID" description="App代码"/>
</fieldDefine>
```

**Complex Order Field** [tools/FTD-XML/ctp-6.6.7.xml:1400-1433]():
Contains 33 items including trading parameters, risk controls, and routing information. This generates `CThostFtdcInputOrderField` structure.

**Response Info Field** [tools/FTD-XML/ctp-6.6.7.xml:913-916]():
```xml
<fieldDefine name="RspInfo" comment="响应信息">
  <item name="ErrorID" type="ErrorID" description="错误代码"/>
  <item name="ErrorMsg" type="ErrorMsg" description="错误信息"/>
</fieldDefine>
```

This ubiquitous structure appears in almost all response and error packages.

### Data Type System

The XML uses typed fields where types are defined elsewhere in the system. Common data types include:

| Type | C Type | Size | Usage |
|------|--------|------|-------|
| `BrokerID` | `char[]` | 11 bytes | Broker identification |
| `UserID` | `char[]` | 16 bytes | User identification |
| `InstrumentID` | `char[]` | 31 bytes | Contract code |
| `OrderRef` | `char[]` | 13 bytes | Order reference |
| `Price` | `double` | 8 bytes | Price values |
| `Volume` | `int` | 4 bytes | Quantity |
| `Date` | `char[]` | 9 bytes | YYYYMMDD format |
| `Time` | `char[]` | 9 bytes | HH:MM:SS format |
| `Direction` | `char` | 1 byte | Buy/Sell direction |
| `OffsetFlag` | `char` | 1 byte | Open/Close flag |

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:747-1750]()

## Code Generation Pipeline

The FTD-XML system uses Jinja2 template engine to generate C++ code from XML definitions. This meta-programming approach ensures consistency and allows systematic API evolution.

### Generation Architecture

```mermaid
graph TB
    subgraph "Source Artifacts"
        XML["ctp-6.6.7.xml<br/>Protocol Definition<br/>196 packages<br/>500+ fields"]
    end
    
    subgraph "Template System"
        JINJA["Jinja2 Template Engine"]
        
        TEMPLATES["Code Templates<br/>header_template.j2<br/>struct_template.j2<br/>api_template.j2"]
    end
    
    subgraph "Parsing & Processing"
        PARSER["XML Parser<br/>xml.etree.ElementTree"]
        
        MODEL["Data Model<br/>packages[]<br/>fields[]<br/>types{}"]
    end
    
    subgraph "Generated Output"
        TRADER_H["ThostFtdcTraderApi.h<br/>API class definitions<br/>Request methods"]
        
        MD_H["ThostFtdcMdApi.h<br/>Market data API"]
        
        STRUCT_H["ThostFtdcUserApiStruct.h<br/>All field structures<br/>CThostFtdc*Field"]
        
        DATATYPE_H["ThostFtdcUserApiDataType.h<br/>Type definitions<br/>Enumerations"]
    end
    
    XML --> PARSER
    PARSER --> MODEL
    
    MODEL --> JINJA
    TEMPLATES --> JINJA
    
    JINJA --> TRADER_H
    JINJA --> MD_H
    JINJA --> STRUCT_H
    JINJA --> DATATYPE_H
```

### Generation Process Flow

The code generation follows this sequence:

1. **Parse XML**: Extract package and field definitions into data structures
2. **Build Model**: Organize data into packages, fields, and type mappings
3. **Apply Templates**: Render each template with the data model
4. **Generate Headers**: Output C++ header files with complete API definitions

**Example Generation Script** [tools/FTD-XML/README.md:11-35]():

```python
import xml.etree.ElementTree as ET
from jinja2 import Template

# 1. Parse XML
tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

packages = []
for pkg in root.find("packages").findall("package"):
    packages.append(pkg.attrib["name"])

# 2. Jinja2 Template
template_str = """
{% for name in packages %}
{{ name }}
{% endfor %}
"""

template = Template(template_str)

# 3. Render Output
output = template.render(packages=packages)
print(output)
```

This basic example extracts all package names. Production templates are more sophisticated, generating:
- C++ class method declarations
- Structure definitions with member variables
- Callback interface definitions (SPI classes)
- Enumeration types and constants

**Sources**: [tools/FTD-XML/README.md:1-36]()

### Generated Code Structure

```mermaid
graph TB
    subgraph "Generated API Classes"
        TRADER_API["CThostFtdcTraderApi<br/>(Abstract Base Class)"]
        TRADER_SPI["CThostFtdcTraderSpi<br/>(Callback Interface)"]
        
        MD_API["CThostFtdcMdApi<br/>(Abstract Base Class)"]
        MD_SPI["CThostFtdcMdSpi<br/>(Callback Interface)"]
    end
    
    subgraph "Request Methods (Generated from Req* packages)"
        REQ_AUTH["virtual int ReqAuthenticate(<br/>  CThostFtdcReqAuthenticateField*,<br/>  int nRequestID)"]
        
        REQ_LOGIN["virtual int ReqUserLogin(<br/>  CThostFtdcReqUserLoginField*,<br/>  int nRequestID)"]
        
        REQ_ORDER["virtual int ReqOrderInsert(<br/>  CThostFtdcInputOrderField*,<br/>  int nRequestID)"]
        
        REQ_QRY["virtual int ReqQryInstrument(<br/>  CThostFtdcQryInstrumentField*,<br/>  int nRequestID)"]
    end
    
    subgraph "Callback Methods (Generated from Rsp*/Rtn*/ErrRtn* packages)"
        ON_RSP_AUTH["virtual void OnRspAuthenticate(<br/>  CThostFtdcRspAuthenticateField*,<br/>  CThostFtdcRspInfoField*,<br/>  int nRequestID,<br/>  bool bIsLast)"]
        
        ON_RTN_ORDER["virtual void OnRtnOrder(<br/>  CThostFtdcOrderField*)"]
        
        ON_ERR["virtual void OnErrRtnOrderInsert(<br/>  CThostFtdcInputOrderField*,<br/>  CThostFtdcRspInfoField*)"]
    end
    
    subgraph "Data Structures (Generated from field definitions)"
        STRUCT_REQ["CThostFtdcReqAuthenticateField<br/>char BrokerID[11]<br/>char UserID[16]<br/>char AuthCode[17]<br/>char AppID[33]"]
        
        STRUCT_ORDER["CThostFtdcInputOrderField<br/>33 member variables"]
        
        STRUCT_RSP["CThostFtdcRspInfoField<br/>int ErrorID<br/>char ErrorMsg[81]"]
    end
    
    TRADER_API --> REQ_AUTH
    TRADER_API --> REQ_LOGIN
    TRADER_API --> REQ_ORDER
    TRADER_API --> REQ_QRY
    
    TRADER_SPI --> ON_RSP_AUTH
    TRADER_SPI --> ON_RTN_ORDER
    TRADER_SPI --> ON_ERR
    
    REQ_AUTH -.->|"Uses"| STRUCT_REQ
    REQ_ORDER -.->|"Uses"| STRUCT_ORDER
    
    ON_RSP_AUTH -.->|"Uses"| STRUCT_REQ
    ON_RSP_AUTH -.->|"Uses"| STRUCT_RSP
    ON_ERR -.->|"Uses"| STRUCT_ORDER
    ON_ERR -.->|"Uses"| STRUCT_RSP
```

### Template Processing Rules

Templates follow these conventions when generating from XML:

| XML Package Type | Generates | Pattern |
|------------------|-----------|---------|
| `Req*` → `ReqXxx` | Request method | `virtual int ReqXxx(CThostFtdcXxxField* pReq, int nRequestID)` |
| `Rsp*` → `RspXxx` | Response callback | `virtual void OnRspXxx(CThostFtdcXxxField* pRsp, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)` |
| `Rtn*` → `RtnXxx` | Notification callback | `virtual void OnRtnXxx(CThostFtdcXxxField* pData)` |
| `ErrRtn*` → `ErrRtnXxx` | Error callback | `virtual void OnErrRtnXxx(CThostFtdcXxxField* pData, CThostFtdcRspInfoField* pRspInfo)` |

**Field to Struct Naming**:
- Field name `InputOrder` generates struct `CThostFtdcInputOrderField`
- Field name `RspInfo` generates struct `CThostFtdcRspInfoField`

**Sources**: [tools/FTD-XML/README.md:3-6]()

## Usage and Extension

The FTD-XML system can be used by developers to:

### 1. Understanding the Protocol

Examine the XML to understand available operations:

```python
# List all authentication-related packages
import xml.etree.ElementTree as ET

tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

for pkg in root.find("packages").findall("package"):
    name = pkg.attrib["name"]
    if "Auth" in name:
        comment = pkg.attrib["comment"]
        print(f"{name}: {comment}")
```

This reveals:
- `ReqAuthenticate`: 客户端认证请求
- `RspAuthenticate`: 客户端认证响应
- `ReqUserAuthMethod`: 查询用户当前支持的认证模式
- `RspUserAuthMethod`: 查询用户当前支持的认证模式的回复

### 2. Generating Custom Code

Use the XML as input to custom generators:

```python
from jinja2 import Template

# Generate Python wrapper function names
template = Template("""
# Auto-generated Python wrapper
{% for pkg in packages %}
{% if pkg.startswith('Req') %}
def {{ pkg | lower }}(self, request_dict):
    \"\"\"{{ comments[pkg] }}\"\"\"
    field = self._dict_to_field('{{ pkg }}', request_dict)
    return self.api.{{ pkg }}(field, self._get_request_id())
{% endif %}
{% endfor %}
""")
```

### 3. Creating Custom Adapters

When implementing adapters for other broker systems, the XML defines the complete interface contract that must be mapped:

**Adapter Implementation Checklist**:
- Map each `Req*` package to broker's equivalent request
- Translate broker responses to appropriate `Rsp*` structures
- Convert broker push notifications to `Rtn*` callbacks
- Handle error cases with `ErrRtn*` packages

### 4. Version Comparison

Compare XML files across versions to identify API changes:

```python
# Identify new packages in version 6.6.7 vs 6.6.5
old_packages = parse_packages("ctp-6.6.5.xml")
new_packages = parse_packages("ctp-6.6.7.xml")

added = set(new_packages) - set(old_packages)
removed = set(old_packages) - set(new_packages)

print(f"Added: {added}")
print(f"Removed: {removed}")
```

### 5. Documentation Generation

Generate comprehensive API documentation directly from the XML:

```python
# Generate markdown documentation
for field in fields:
    print(f"## {field['name']}")
    print(f"**Description**: {field['comment']}\n")
    print("| Field | Type | Description |")
    print("|-------|------|-------------|")
    for item in field['items']:
        print(f"| {item['name']} | {item['type']} | {item['description']} |")
```

### XML Download and Versioning

The openctp project maintains XML definitions for all CTP API versions. These can be downloaded from the official openctp website at http://openctp.cn/CTPAPI.html, providing access to:

- CTPAPI 6.3.15 through 6.7.11 definitions
- Historical API versions for backward compatibility
- Custom protocol extensions
- Adapter-specific protocol variations

**Sources**: [tools/FTD-XML/README.md:7-8]()

## Benefits of XML-Based Protocol Definition

The FTD-XML approach provides several advantages over hand-written interface definitions:

| Benefit | Description |
|---------|-------------|
| **Consistency** | All API methods, callbacks, and structures follow identical patterns |
| **Versioning** | Complete API history tracked in XML, enabling diff analysis and migration tools |
| **Multi-Language** | Single source of truth generates bindings for C++, Python, Java, Go, Rust, C# |
| **Maintenance** | Adding new operations requires only XML updates, not manual code changes |
| **Documentation** | Chinese descriptions embedded in XML can generate localized docs automatically |
| **Validation** | Schema-based validation ensures protocol correctness before code generation |
| **Adapter Development** | Clear contract specification simplifies broker adapter implementation |

This meta-programming foundation is why openctp can support 13+ broker systems through adapters while maintaining a single, consistent interface for client applications.

**Sources**: [tools/FTD-XML/README.md:1-8](), [tools/FTD-XML/ctp-6.6.7.xml:1-10]()

---

# Page: FTD Protocol and XML Structure

# FTD Protocol and XML Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)

</details>



This document details the FTD (Futures Trading Data) protocol definition system used by the Shanghai Futures Exchange (SHFE) and CTP counter systems, and how it is represented in XML format for code generation purposes. The FTD-XML system serves as the meta-programming foundation for generating CTPAPI interfaces.

For information about how FTD-XML generates actual C++ code, see [Code Generation System](#6.2). For trading operations that use these generated structures, see [Trading Operations Reference](#7).

## Overview of FTD Protocol

The FTD protocol is a message-based communication protocol used for futures trading systems. All trading operations—authentication, login, order submission, queries, and notifications—are defined as structured messages (called "packages") that consist of typed fields.

The openctp project maintains XML definitions of the FTD protocol for all CTPAPI versions (6.3.15 through 6.7.11), which serve as the single source of truth for generating interface code across multiple programming languages.

**Sources:** [tools/FTD-XML/README.md:1-7]()

## XML File Structure

The FTD protocol definition is organized into a hierarchical XML structure with two main sections: packages and field definitions.

```mermaid
graph TB
    subgraph "FTD XML Root"
        ROOT["&lt;FTD&gt;<br/>author='openctp'<br/>version='1'"]
    end
    
    subgraph "Packages Section"
        PKG_ROOT["&lt;packages&gt;"]
        PKG1["&lt;package name='ReqUserLogin'&gt;"]
        PKG2["&lt;package name='RspUserLogin'&gt;"]
        PKG3["&lt;package name='RtnOrder'&gt;"]
        PKG4["&lt;package name='ErrRtnOrderInsert'&gt;"]
        PKG_MORE["... 100+ more packages"]
        
        PKG1_FIELD1["&lt;field name='ReqUserLogin'/&gt;"]
        PKG2_FIELD1["&lt;field name='RspUserLogin'/&gt;"]
        PKG2_FIELD2["&lt;field name='RspInfo'/&gt;"]
        PKG3_FIELD1["&lt;field name='Order'/&gt;"]
        PKG4_FIELD1["&lt;field name='InputOrder'/&gt;"]
        PKG4_FIELD2["&lt;field name='RspInfo'/&gt;"]
    end
    
    subgraph "Fields Section"
        FLD_ROOT["&lt;fields&gt;"]
        FLD1["&lt;fieldDefine name='ReqUserLogin'&gt;"]
        FLD2["&lt;fieldDefine name='RspUserLogin'&gt;"]
        FLD3["&lt;fieldDefine name='RspInfo'&gt;"]
        FLD4["&lt;fieldDefine name='Order'&gt;"]
        FLD_MORE["... 200+ field definitions"]
        
        FLD1_ITEM1["&lt;item name='BrokerID'<br/>type='BrokerID'<br/>description='经纪公司代码'/&gt;"]
        FLD1_ITEM2["&lt;item name='UserID'<br/>type='UserID'<br/>description='用户代码'/&gt;"]
        FLD3_ITEM1["&lt;item name='ErrorID'<br/>type='ErrorID'/&gt;"]
        FLD3_ITEM2["&lt;item name='ErrorMsg'<br/>type='ErrorMsg'/&gt;"]
    end
    
    ROOT --> PKG_ROOT
    ROOT --> FLD_ROOT
    
    PKG_ROOT --> PKG1
    PKG_ROOT --> PKG2
    PKG_ROOT --> PKG3
    PKG_ROOT --> PKG4
    PKG_ROOT --> PKG_MORE
    
    PKG1 --> PKG1_FIELD1
    PKG2 --> PKG2_FIELD1
    PKG2 --> PKG2_FIELD2
    PKG3 --> PKG3_FIELD1
    PKG4 --> PKG4_FIELD1
    PKG4 --> PKG4_FIELD2
    
    FLD_ROOT --> FLD1
    FLD_ROOT --> FLD2
    FLD_ROOT --> FLD3
    FLD_ROOT --> FLD4
    FLD_ROOT --> FLD_MORE
    
    FLD1 --> FLD1_ITEM1
    FLD1 --> FLD1_ITEM2
    FLD3 --> FLD3_ITEM1
    FLD3 --> FLD3_ITEM2
    
    PKG1_FIELD1 -.->|references| FLD1
    PKG2_FIELD1 -.->|references| FLD2
    PKG2_FIELD2 -.->|references| FLD3
    PKG3_FIELD1 -.->|references| FLD4
    PKG4_FIELD1 -.->|references| FLD1
    PKG4_FIELD2 -.->|references| FLD3
```

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:1-2](), [tools/FTD-XML/ctp-6.6.7.xml:3-746](), [tools/FTD-XML/ctp-6.6.7.xml:747-end]()

## Package Definitions and Naming Conventions

Packages define the message types used in FTD protocol communications. Each package has a name and references one or more field definitions. The naming convention follows a strict pattern that indicates the message's purpose and direction.

### Package Naming Patterns

```mermaid
graph LR
    subgraph "Client → Server (Requests)"
        REQ["Req*<br/>Request packages"]
        REQ_AUTH["ReqAuthenticate"]
        REQ_LOGIN["ReqUserLogin"]
        REQ_ORDER["ReqOrderInsert"]
        REQ_QRY["ReqQryInvestorPosition"]
    end
    
    subgraph "Server → Client (Responses)"
        RSP["Rsp*<br/>Response packages"]
        RSP_AUTH["RspAuthenticate"]
        RSP_LOGIN["RspUserLogin"]
        RSP_ORDER["RspOrderInsert"]
        RSP_QRY["RspQryInvestorPosition"]
    end
    
    subgraph "Server → Client (Notifications)"
        RTN["Rtn*<br/>Return packages"]
        RTN_ORDER["RtnOrder"]
        RTN_TRADE["RtnTrade"]
        RTN_XFER["RtnFromBankToFutureByFuture"]
    end
    
    subgraph "Server → Client (Error Notifications)"
        ERR["ErrRtn*<br/>Error return packages"]
        ERR_ORDER["ErrRtnOrderInsert"]
        ERR_ACTION["ErrRtnOrderAction"]
        ERR_XFER["ErrRtnBankToFutureByFuture"]
    end
    
    REQ --> RSP
    REQ --> ERR
    REQ -.->|async| RTN
```

| Prefix | Direction | Purpose | Example |
|--------|-----------|---------|---------|
| `Req*` | Client → Server | Request message sent by client | `ReqUserLogin`, `ReqOrderInsert` |
| `Rsp*` | Server → Client | Synchronous response to request | `RspUserLogin`, `RspOrderInsert` |
| `Rtn*` | Server → Client | Asynchronous notification | `RtnOrder`, `RtnTrade` |
| `ErrRtn*` | Server → Client | Error notification | `ErrRtnOrderInsert`, `ErrRtnOrderAction` |
| `RspError` | Server → Client | Generic error response | `RspError` |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:4-68]() (authentication), [tools/FTD-XML/ctp-6.6.7.xml:69-96]() (order operations), [tools/FTD-XML/ctp-6.6.7.xml:604-730]() (return and error return packages)

### Package Structure Examples

#### Simple Request-Response Pair

A typical request-response interaction includes both a request and response package, where the response includes error information:

```xml
<!-- Authentication Request -->
<package name="ReqAuthenticate" comment="客户端认证请求">
  <field name="ReqAuthenticate"/>
</package>

<!-- Authentication Response -->
<package name="RspAuthenticate" comment="客户端认证响应">
  <field name="RspAuthenticate"/>
  <field name="RspInfo"/>
</package>
```

**Key observation:** Response packages typically include two fields:
1. The response data field (matching request name)
2. `RspInfo` field containing error code and message

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:4-10]()

#### Order Operations with Multiple Return Types

Order-related operations can trigger multiple response types:

```mermaid
graph TD
    CLIENT["Client Application"]
    SERVER["CTP Server"]
    
    CLIENT -->|"ReqOrderInsert<br/>(field: InputOrder)"| SERVER
    
    SERVER -->|"RspOrderInsert<br/>(fields: InputOrder, RspInfo)"| CLIENT
    SERVER -.->|"RtnOrder<br/>(field: Order)"| CLIENT
    SERVER -.->|"RtnTrade<br/>(field: Trade)"| CLIENT
    SERVER -.->|"ErrRtnOrderInsert<br/>(fields: InputOrder, RspInfo)"| CLIENT
    
    style CLIENT fill:#f9f9f9
    style SERVER fill:#f9f9f9
```

**Package definitions:**
- `ReqOrderInsert` [tools/FTD-XML/ctp-6.6.7.xml:69-71]() - Request to insert order
- `RspOrderInsert` [tools/FTD-XML/ctp-6.6.7.xml:72-75]() - Immediate response (success/fail at broker level)
- `RtnOrder` [tools/FTD-XML/ctp-6.6.7.xml:604-606]() - Asynchronous order status updates
- `RtnTrade` [tools/FTD-XML/ctp-6.6.7.xml:607-609]() - Trade execution notifications
- `ErrRtnOrderInsert` [tools/FTD-XML/ctp-6.6.7.xml:610-613]() - Exchange-level rejection

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:69-75](), [tools/FTD-XML/ctp-6.6.7.xml:604-613]()

## Field Definitions

Field definitions (`<fieldDefine>`) specify the structure of data carried by packages. Each field contains multiple items with typed attributes.

### Field Definition Structure

```mermaid
graph TB
    FIELDDEF["&lt;fieldDefine name='ReqUserLogin'&gt;"]
    
    ITEM1["&lt;item name='TradingDay'<br/>type='Date'<br/>description='交易日'/&gt;"]
    ITEM2["&lt;item name='BrokerID'<br/>type='BrokerID'<br/>description='经纪公司代码'/&gt;"]
    ITEM3["&lt;item name='UserID'<br/>type='UserID'<br/>description='用户代码'/&gt;"]
    ITEM4["&lt;item name='Password'<br/>type='Password'<br/>description='密码'/&gt;"]
    ITEM5["... 10 more items ..."]
    
    FIELDDEF --> ITEM1
    FIELDDEF --> ITEM2
    FIELDDEF --> ITEM3
    FIELDDEF --> ITEM4
    FIELDDEF --> ITEM5
    
    subgraph "Generated C++ Structure"
        STRUCT["struct CThostFtdcReqUserLoginField {<br/>  TThostFtdcDateType TradingDay;<br/>  TThostFtdcBrokerIDType BrokerID;<br/>  TThostFtdcUserIDType UserID;<br/>  TThostFtdcPasswordType Password;<br/>  ...<br/>};"]
    end
    
    FIELDDEF -.->|generates| STRUCT
```

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:752-766]()

### Common Data Types

The FTD protocol uses a type system where each field item references a type. These types are typically defined as C character arrays or primitive types:

| Type Name | C++ Definition | Size | Purpose |
|-----------|---------------|------|---------|
| `BrokerID` | `char[11]` | 11 bytes | Broker company code |
| `UserID` | `char[16]` | 16 bytes | User identifier |
| `Password` | `char[41]` | 41 bytes | Password |
| `InstrumentID` | `char[81]` | 81 bytes | Instrument/contract code |
| `OrderRef` | `char[13]` | 13 bytes | Order reference number |
| `Date` | `char[9]` | 9 bytes | Date (YYYYMMDD) |
| `Time` | `char[9]` | 9 bytes | Time (HH:MM:SS) |
| `Price` | `double` | 8 bytes | Price value |
| `Volume` | `int` | 4 bytes | Volume/quantity |
| `Money` | `double` | 8 bytes | Currency amount |
| `Direction` | `char` | 1 byte | Buy/sell direction |
| `OrderPriceType` | `char` | 1 byte | Order price type (limit/market) |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:752-766]() (ReqUserLogin example), [tools/FTD-XML/ctp-6.6.7.xml:1400-1433]() (InputOrder example)

### Field Definition Examples

#### Authentication Request Field

```xml
<fieldDefine name="ReqAuthenticate" comment="客户端认证请求">
  <item name="BrokerID" type="BrokerID" description="经纪公司代码"/>
  <item name="UserID" type="UserID" description="用户代码"/>
  <item name="UserProductInfo" type="ProductInfo" description="用户端产品信息"/>
  <item name="AuthCode" type="AuthCode" description="认证码"/>
  <item name="AppID" type="AppID" description="App代码"/>
</fieldDefine>
```

This generates the C++ structure:
```cpp
struct CThostFtdcReqAuthenticateField {
    TThostFtdcBrokerIDType BrokerID;
    TThostFtdcUserIDType UserID;
    TThostFtdcProductInfoType UserProductInfo;
    TThostFtdcAuthCodeType AuthCode;
    TThostFtdcAppIDType AppID;
};
```

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:791-797]()

#### Response Info Field

The `RspInfo` field appears in almost all response packages to indicate success or error:

```xml
<fieldDefine name="RspInfo" comment="响应信息">
  <item name="ErrorID" type="ErrorID" description="错误代码"/>
  <item name="ErrorMsg" type="ErrorMsg" description="错误信息"/>
</fieldDefine>
```

This is used by checking `ErrorID == 0` for success.

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:913-916]()

#### Complex Field: InputOrder

The order input structure contains extensive information:

```xml
<fieldDefine name="InputOrder" comment="输入报单">
  <item name="BrokerID" type="BrokerID" description="经纪公司代码"/>
  <item name="InvestorID" type="InvestorID" description="投资者代码"/>
  <item name="InstrumentID" type="InstrumentID" description="合约代码"/>
  <item name="OrderRef" type="OrderRef" description="报单引用"/>
  <item name="UserID" type="UserID" description="用户代码"/>
  <item name="OrderPriceType" type="OrderPriceType" description="报单价格条件"/>
  <item name="Direction" type="Direction" description="买卖方向"/>
  <item name="CombOffsetFlag" type="CombOffsetFlag" description="组合开平标志"/>
  <item name="CombHedgeFlag" type="CombHedgeFlag" description="组合投机套保标志"/>
  <item name="LimitPrice" type="Price" description="价格"/>
  <item name="VolumeTotalOriginal" type="Volume" description="数量"/>
  <!-- ... 20+ more fields ... -->
</fieldDefine>
```

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:1400-1433]()

## Request-Response-Return Pattern

The FTD protocol follows a consistent pattern for trading operations, with three phases of communication:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "TraderApi"
    participant Broker as "Broker/Exchange"
    
    Note over App,Broker: Phase 1: Request
    App->>API: ReqOrderInsert(InputOrder)
    API->>Broker: Send order request
    
    Note over App,Broker: Phase 2: Immediate Response
    Broker-->>API: Validation result
    API-->>App: OnRspOrderInsert(InputOrder, RspInfo)
    
    Note over App,Broker: Phase 3: Asynchronous Notifications
    Broker--)API: Order accepted by exchange
    API--)App: OnRtnOrder(Order)
    
    Broker--)API: Order filled
    API--)App: OnRtnTrade(Trade)
    
    Note over App,Broker: Alternative: Error Path
    Broker--)API: Order rejected by exchange
    API--)App: OnErrRtnOrderInsert(InputOrder, RspInfo)
```

**Mapping to Packages:**

| Phase | Package Prefix | Direction | Example Package | Fields |
|-------|---------------|-----------|-----------------|--------|
| Request | `Req*` | Client → Server | `ReqOrderInsert` | `InputOrder` |
| Response | `Rsp*` | Server → Client | `RspOrderInsert` | `InputOrder`, `RspInfo` |
| Return | `Rtn*` | Server → Client | `RtnOrder`, `RtnTrade` | `Order`, `Trade` |
| Error Return | `ErrRtn*` | Server → Client | `ErrRtnOrderInsert` | `InputOrder`, `RspInfo` |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:69-75]() (order request/response), [tools/FTD-XML/ctp-6.6.7.xml:604-613]() (order return/error)

## Query Operations Pattern

Query operations use a simpler request-response pattern without asynchronous returns:

```mermaid
graph LR
    subgraph "Query Packages"
        QRY_REQ["ReqQry*<br/>Query request"]
        QRY_RSP["RspQry*<br/>Query response"]
    end
    
    QRY_INST_REQ["ReqQryInstrument"]
    QRY_INST_RSP["RspQryInstrument"]
    
    QRY_POS_REQ["ReqQryInvestorPosition"]
    QRY_POS_RSP["RspQryInvestorPosition"]
    
    QRY_ACC_REQ["ReqQryTradingAccount"]
    QRY_ACC_RSP["RspQryTradingAccount"]
    
    QRY_REQ --> QRY_INST_REQ
    QRY_REQ --> QRY_POS_REQ
    QRY_REQ --> QRY_ACC_REQ
    
    QRY_RSP --> QRY_INST_RSP
    QRY_RSP --> QRY_POS_RSP
    QRY_RSP --> QRY_ACC_RSP
    
    QRY_INST_REQ -->|paired| QRY_INST_RSP
    QRY_POS_REQ -->|paired| QRY_POS_RSP
    QRY_ACC_REQ -->|paired| QRY_ACC_RSP
```

### Query Package Characteristics

Query packages follow these conventions:

1. **Request field is typically minimal:** Contains only filter criteria (e.g., `InstrumentID`, `InvestorID`)
2. **Response field contains full data:** Complete record(s) matching the query
3. **Multiple responses possible:** For queries that return multiple records, `OnRspQry*` is called multiple times
4. **Last response indicator:** The `bIsLast` parameter indicates the final response

**Example query packages:**

| Request Package | Response Package | Query Purpose |
|-----------------|------------------|---------------|
| `ReqQryInstrument` | `RspQryInstrument` | Query contract/instrument details |
| `ReqQryInvestorPosition` | `RspQryInvestorPosition` | Query investor positions |
| `ReqQryTradingAccount` | `RspQryTradingAccount` | Query account funds |
| `ReqQryOrder` | `RspQryOrder` | Query orders |
| `ReqQryTrade` | `RspQryTrade` | Query trades |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:188-264]() (basic queries), [tools/FTD-XML/ctp-6.6.7.xml:230-243]() (margin/commission queries)

## Bank-Futures Transfer Packages

Bank-futures transfer operations have a complex package structure with multiple notification paths:

```mermaid
graph TB
    subgraph "Futures-Initiated Transfers"
        F2B_REQ["ReqFromFutureToBankByFuture<br/>field: ReqTransfer"]
        B2F_REQ["ReqFromBankToFutureByFuture<br/>field: ReqTransfer"]
        
        F2B_RSP["RspFromFutureToBankByFuture<br/>fields: ReqTransfer, RspInfo"]
        B2F_RSP["RspFromBankToFutureByFuture<br/>fields: ReqTransfer, RspInfo"]
    end
    
    subgraph "Async Notifications - Futures Path"
        F2B_RTN["RtnFromFutureToBankByFuture<br/>field: RspTransfer"]
        B2F_RTN["RtnFromBankToFutureByFuture<br/>field: RspTransfer"]
    end
    
    subgraph "Async Notifications - Bank Path"
        F2B_BANK_RTN["RtnFromFutureToBankByBank<br/>field: RspTransfer"]
        B2F_BANK_RTN["RtnFromBankToFutureByBank<br/>field: RspTransfer"]
    end
    
    subgraph "Error Notifications"
        F2B_ERR["ErrRtnFutureToBankByFuture<br/>fields: ReqTransfer, RspInfo"]
        B2F_ERR["ErrRtnBankToFutureByFuture<br/>fields: ReqTransfer, RspInfo"]
    end
    
    F2B_REQ --> F2B_RSP
    B2F_REQ --> B2F_RSP
    
    F2B_REQ -.-> F2B_RTN
    B2F_REQ -.-> B2F_RTN
    
    F2B_REQ -.-> F2B_BANK_RTN
    B2F_REQ -.-> B2F_BANK_RTN
    
    F2B_REQ -.-> F2B_ERR
    B2F_REQ -.-> B2F_ERR
```

**Key packages:**
- `ReqFromBankToFutureByFuture` [tools/FTD-XML/ctp-6.6.7.xml:552-558]() - Transfer from bank to futures
- `ReqFromFutureToBankByFuture` [tools/FTD-XML/ctp-6.6.7.xml:559-565]() - Transfer from futures to bank
- `RtnFromBankToFutureByFuture` [tools/FTD-XML/ctp-6.6.7.xml:696-698]() - Notification via futures channel
- `RtnFromBankToFutureByBank` [tools/FTD-XML/ctp-6.6.7.xml:684-686]() - Notification via bank channel

**Note:** Bank transfers can generate notifications through multiple channels (futures-initiated and bank-initiated), requiring applications to handle both paths.

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:552-572]() (transfer requests), [tools/FTD-XML/ctp-6.6.7.xml:684-736]() (transfer notifications)

## Complete Package Catalog

The ctp-6.6.7.xml file defines 154 packages across all trading operations:

| Category | Package Count | Examples |
|----------|---------------|----------|
| Authentication & Login | 13 | `ReqAuthenticate`, `ReqUserLogin`, `ReqUserLogout` |
| Order Operations | 18 | `ReqOrderInsert`, `ReqOrderAction`, `RspOrderInsert` |
| Query Operations | 42 | `ReqQryInstrument`, `ReqQryTradingAccount`, `ReqQryOrder` |
| Return Notifications | 15 | `RtnOrder`, `RtnTrade`, `RtnInstrumentStatus` |
| Error Returns | 11 | `ErrRtnOrderInsert`, `ErrRtnOrderAction` |
| Bank Transfers | 20 | `ReqFromBankToFutureByFuture`, `RtnFromBankToFutureByBank` |
| Options & Quotes | 16 | `ReqQuoteInsert`, `ReqExecOrderInsert` |
| Other Operations | 19 | `ReqSettlementInfoConfirm`, `ReqQryNotice` |

**Complete package list extraction:**

Using the provided Python script to extract all package names:

```python
import xml.etree.ElementTree as ET

tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

packages = []
for pkg in root.find("packages").findall("package"):
    packages.append(pkg.attrib["name"])
    
# Total: 154 packages
```

**Sources:** [tools/FTD-XML/README.md:9-35](), [tools/FTD-XML/ctp-6.6.7.xml:3-746]()

## Field Catalog and Common Structures

The XML file defines over 200 field structures. Some fields appear frequently across multiple packages:

### Reusable Common Fields

| Field Name | Used In | Purpose |
|------------|---------|---------|
| `RspInfo` | All `Rsp*` packages, all `ErrRtn*` packages | Error code and message |
| `InputOrder` | `ReqOrderInsert`, `RspOrderInsert`, `ErrRtnOrderInsert` | Order input structure |
| `Order` | `RspQryOrder`, `RtnOrder` | Complete order information |
| `Trade` | `RspQryTrade`, `RtnTrade` | Trade execution details |
| `InvestorPosition` | `RspQryInvestorPosition` | Position information |
| `TradingAccount` | `RspQryTradingAccount` | Account balance and funds |
| `Instrument` | `RspQryInstrument` | Contract specifications |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:913-916]() (RspInfo), [tools/FTD-XML/ctp-6.6.7.xml:1400-1433]() (InputOrder), [tools/FTD-XML/ctp-6.6.7.xml:1434-1501]() (Order)

### Field Complexity Distribution

| Item Count | Example Fields | Complexity |
|------------|----------------|------------|
| 2-5 items | `RspInfo`, `ReqAuthenticate`, `UserLogout` | Simple |
| 6-15 items | `ReqUserLogin`, `RspUserLogin`, `SettlementInfoConfirm` | Medium |
| 16-40 items | `InputOrder`, `Order`, `TradingAccount` | Complex |
| 40+ items | `InvestorPosition` (48 items), `Order` (68 items) | Very Complex |

The most complex structures are:
- `Order` - 68 items [tools/FTD-XML/ctp-6.6.7.xml:1434-1501]()
- `InvestorPosition` - 48 items [tools/FTD-XML/ctp-6.6.7.xml:1097-1148]()
- `TradingAccount` - 46 items [tools/FTD-XML/ctp-6.6.7.xml:1046-1096]()
- `Instrument` - 36 items [tools/FTD-XML/ctp-6.6.7.xml:945-981]()

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:747-end]()

## Code Generation Workflow

The FTD-XML system serves as input to code generation templates (using Jinja2) that produce:

```mermaid
graph TB
    XML["ctp-6.6.7.xml<br/>Protocol Definition"]
    
    subgraph "Parsing"
        PARSER["XML Parser<br/>ElementTree"]
        PKG_DATA["Package Data<br/>(name, comment, fields)"]
        FLD_DATA["Field Data<br/>(name, items, types)"]
    end
    
    subgraph "Template Engine"
        JINJA["Jinja2 Engine"]
        TPL_HDR["Header Template<br/>.h.jinja"]
        TPL_CPP["Implementation Template<br/>.cpp.jinja"]
        TPL_SWIG["SWIG Template<br/>.i.jinja"]
    end
    
    subgraph "Generated Code"
        HDR_TRADER["ThostFtdcTraderApi.h<br/>CThostFtdcTraderApi class"]
        HDR_MD["ThostFtdcMdApi.h<br/>CThostFtdcMdApi class"]
        HDR_STRUCT["ThostFtdcUserApiStruct.h<br/>All field structures"]
        SWIG_FILE["ThostFtdcTraderApi.i<br/>SWIG interface"]
    end
    
    XML --> PARSER
    PARSER --> PKG_DATA
    PARSER --> FLD_DATA
    
    PKG_DATA --> JINJA
    FLD_DATA --> JINJA
    TPL_HDR --> JINJA
    TPL_CPP --> JINJA
    TPL_SWIG --> JINJA
    
    JINJA --> HDR_TRADER
    JINJA --> HDR_MD
    JINJA --> HDR_STRUCT
    JINJA --> SWIG_FILE
```

**Example generated structure from XML:**

XML input [tools/FTD-XML/ctp-6.6.7.xml:913-916]():
```xml
<fieldDefine name="RspInfo" comment="响应信息">
  <item name="ErrorID" type="ErrorID" description="错误代码"/>
  <item name="ErrorMsg" type="ErrorMsg" description="错误信息"/>
</fieldDefine>
```

Generated C++ header:
```cpp
///响应信息
struct CThostFtdcRspInfoField
{
    ///错误代码
    TThostFtdcErrorIDType    ErrorID;
    ///错误信息
    TThostFtdcErrorMsgType   ErrorMsg;
};
```

**Sources:** [tools/FTD-XML/README.md:1-7](), [tools/FTD-XML/README.md:9-35]()

## Version Management

OpenCTP maintains XML definitions for all CTPAPI versions from 6.3.15 to 6.7.11. Each version file follows the same structure but may have additions or modifications:

- Package additions (new trading features)
- Field item additions (new attributes in existing structures)
- Type changes (rare, but possible)

Developers can download specific version XML files from openctp.cn to understand protocol evolution or generate code for specific CTPAPI versions.

**Sources:** [tools/FTD-XML/README.md:7]()

---

# Page: Code Generation System

# Code Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)
- [tools/README.md](tools/README.md)

</details>



This document describes the FTD-XML meta-programming system that generates the CTPAPI interface definitions from declarative XML files. The code generation system serves as the foundation for the entire openctp ecosystem, producing C++ header files, documentation, and enabling multi-language support through consistent interface definitions. For information about using the generated API for trading operations, see [Trading Operations Reference](#7).

**Sources:** [tools/FTD-XML/README.md:1-36](), [tools/README.md:17-19]()

---

## FTD Protocol Background

The **FTD (Futures Trading Data) Protocol** is the communication protocol used by the Shanghai Futures Exchange trading system and the CTP (Comprehensive Transaction Platform) counter system. The protocol defines all message types, data structures, and field definitions used for trading operations including authentication, order management, queries, and bank-futures transfers.

Rather than maintaining these definitions directly in C++ header files, openctp extracts the protocol specification into XML format, enabling:

- **Version Management**: Multiple CTPAPI versions (6.3.15 through 6.7.11) maintained as separate XML files
- **Automated Generation**: C++ headers, language bindings, and documentation generated from single source
- **Consistency**: All language bindings derive from identical protocol definitions
- **Extensibility**: Custom extensions can be generated using the same template system

**Sources:** [tools/FTD-XML/README.md:1-7]()

---

## XML Schema Structure

### Package and Field Organization

```mermaid
graph TB
    subgraph "FTD-XML Document Structure"
        ROOT["FTD Root Element<br/>author, version, comment"]
        
        PACKAGES["packages Section"]
        FIELDS["fields Section"]
        
        ROOT --> PACKAGES
        ROOT --> FIELDS
    end
    
    subgraph "packages Section"
        PKG1["package: ReqUserLogin<br/>Comment: '用户登录请求'"]
        PKG2["package: RspUserLogin<br/>Comment: '登录请求响应'"]
        PKG3["package: ReqOrderInsert<br/>Comment: '报单录入请求'"]
        PKG4["package: RtnOrder<br/>Comment: '报单通知'"]
        
        PACKAGES --> PKG1
        PACKAGES --> PKG2
        PACKAGES --> PKG3
        PACKAGES --> PKG4
        
        PKG1 --> FIELD_REF1["field: ReqUserLogin"]
        PKG2 --> FIELD_REF2["field: RspUserLogin"]
        PKG2 --> FIELD_REF3["field: RspInfo"]
        PKG3 --> FIELD_REF4["field: InputOrder"]
    end
    
    subgraph "fields Section"
        FIELDDEF1["fieldDefine: ReqUserLogin"]
        FIELDDEF2["fieldDefine: RspUserLogin"]
        FIELDDEF3["fieldDefine: RspInfo"]
        FIELDDEF4["fieldDefine: InputOrder"]
        
        FIELDS --> FIELDDEF1
        FIELDS --> FIELDDEF2
        FIELDS --> FIELDDEF3
        FIELDS --> FIELDDEF4
        
        FIELDDEF1 --> ITEM1["item: BrokerID<br/>type: BrokerID<br/>description: '经纪公司代码'"]
        FIELDDEF1 --> ITEM2["item: UserID<br/>type: UserID<br/>description: '用户代码'"]
        FIELDDEF1 --> ITEM3["item: Password<br/>type: Password<br/>description: '密码'"]
    end
    
    FIELD_REF1 -.->|References| FIELDDEF1
    FIELD_REF2 -.->|References| FIELDDEF2
    FIELD_REF3 -.->|References| FIELDDEF3
    FIELD_REF4 -.->|References| FIELDDEF4
```

**Diagram: FTD-XML Document Structure**

The XML file contains two main sections:

1. **`<packages>`**: Message type definitions representing request/response pairs and notifications
2. **`<fields>`**: Data structure definitions containing the actual field specifications

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:1-10](), [tools/FTD-XML/ctp-6.6.7.xml:747-751]()

### Package Types

The FTD protocol defines four package naming patterns that indicate message flow direction:

| Pattern | Description | Example | Purpose |
|---------|-------------|---------|---------|
| `Req*` | Client Request | `ReqUserLogin` | Messages sent from client to server |
| `Rsp*` | Server Response | `RspUserLogin` | Synchronous responses from server |
| `Rtn*` | Server Notification | `RtnOrder` | Asynchronous push notifications from server |
| `ErrRtn*` | Error Notification | `ErrRtnOrderInsert` | Error notifications for failed operations |

**Example package definition:**

```xml
<package name="ReqUserLogin" comment="用户登录请求">
  <field name="ReqUserLogin"/>
</package>
<package name="RspUserLogin" comment="登录请求响应">
  <field name="RspUserLogin"/>
  <field name="RspInfo"/>
</package>
<package name="RtnOrder" comment="报单通知">
  <field name="Order"/>
</package>
```

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:4-24](), [tools/FTD-XML/ctp-6.6.7.xml:604-609]()

### Field Definitions

Field definitions specify the structure of data passed in messages. Each `fieldDefine` element contains multiple `item` elements representing individual fields:

```xml
<fieldDefine name="ReqUserLogin" comment="用户登录请求">
  <item name="TradingDay" type="Date" description="交易日"/>
  <item name="BrokerID" type="BrokerID" description="经纪公司代码"/>
  <item name="UserID" type="UserID" description="用户代码"/>
  <item name="Password" type="Password" description="密码"/>
  <item name="UserProductInfo" type="ProductInfo" description="用户端产品信息"/>
  <item name="InterfaceProductInfo" type="ProductInfo" description="接口端产品信息"/>
  <item name="ProtocolInfo" type="ProtocolInfo" description="协议信息"/>
  <item name="MacAddress" type="MacAddress" description="Mac地址"/>
  <item name="ClientIPAddress" type="IPAddress" description="终端IP地址"/>
</fieldDefine>
```

**Field Definition Elements:**

- **`name`**: The structure name (becomes `CThostFtdc<Name>Field` in C++)
- **`comment`**: Chinese description of the structure
- **`item`**: Individual field specification
  - **`name`**: Field name within the structure
  - **`type`**: Data type reference
  - **`description`**: Chinese description of the field

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:752-766](), [tools/FTD-XML/ctp-6.6.7.xml:1400-1433]()

### Data Type System

The XML references type names that map to C++ types in the generated headers. Common type mappings include:

| XML Type | C++ Type | Size | Description |
|----------|----------|------|-------------|
| `BrokerID` | `TThostFtdcBrokerIDType` | `char[11]` | Broker company code |
| `UserID` | `TThostFtdcUserIDType` | `char[16]` | User identifier |
| `Password` | `TThostFtdcPasswordType` | `char[41]` | Password field |
| `InstrumentID` | `TThostFtdcInstrumentIDType` | `char[81]` | Contract code |
| `Price` | `TThostFtdcPriceType` | `double` | Price value |
| `Volume` | `TThostFtdcVolumeType` | `int` | Volume quantity |
| `Date` | `TThostFtdcDateType` | `char[9]` | Date (YYYYMMDD) |
| `Time` | `TThostFtdcTimeType` | `char[9]` | Time (HH:MM:SS) |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:754-766](), [tools/FTD-XML/ctp-6.6.7.xml:1410-1432]()

---

## Code Generation Pipeline

### Template-Based Generation Flow

```mermaid
graph LR
    subgraph "Input Sources"
        XML["ctp-6.6.7.xml<br/>Protocol Definition"]
    end
    
    subgraph "Template Engine"
        PARSER["XML Parser<br/>xml.etree.ElementTree"]
        JINJA["Jinja2 Template Engine"]
        
        PARSER --> JINJA
    end
    
    subgraph "Templates"
        T1["Header Template<br/>ThostFtdcUserApiStruct.h"]
        T2["Type Definition Template<br/>ThostFtdcUserApiDataType.h"]
        T3["Documentation Template<br/>API Reference"]
        T4["Language Binding Template<br/>SWIG Interface"]
        
        JINJA --> T1
        JINJA --> T2
        JINJA --> T3
        JINJA --> T4
    end
    
    subgraph "Generated Artifacts"
        H1["ThostFtdcUserApiStruct.h<br/>C++ Structure Definitions"]
        H2["ThostFtdcUserApiDataType.h<br/>C++ Type Definitions"]
        DOC["Protocol Documentation"]
        SWIG["SWIG .i Files"]
        
        T1 --> H1
        T2 --> H2
        T3 --> DOC
        T4 --> SWIG
    end
    
    XML --> PARSER
    
    H1 --> COMPILE["Language Bindings<br/>Compilation"]
    H2 --> COMPILE
    SWIG --> COMPILE
```

**Diagram: Code Generation Pipeline**

The code generation process transforms XML definitions into usable code artifacts:

1. **XML Parsing**: Parse the FTD protocol XML file using Python's `xml.etree.ElementTree`
2. **Template Rendering**: Apply Jinja2 templates to generate C++ headers and other artifacts
3. **Artifact Generation**: Produce C++ headers, documentation, and language binding interfaces
4. **Downstream Compilation**: Generated headers feed into language binding build systems

**Sources:** [tools/FTD-XML/README.md:9-35]()

### Example: Function Name Extraction

The FTD-XML README provides a working example of extracting package names using Jinja2:

```python
import xml.etree.ElementTree as ET
from jinja2 import Template

# 1. Parse XML
tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

packages = []
for pkg in root.find("packages").findall("package"):
    packages.append(pkg.attrib["name"])

# 2. Jinja2 Template
template_str = """
{% for name in packages %}
{{ name }}
{% endfor %}
"""

template = Template(template_str)

# 3. Render Output
output = template.render(packages=packages)
print(output)
```

This script extracts all package names, which represent the message types in the FTD protocol. The same pattern applies to generating C++ structures, function declarations, and API documentation.

**Sources:** [tools/FTD-XML/README.md:9-35]()

---

## Template System Architecture

### Jinja2 Template Features Used

The code generation system leverages several Jinja2 features:

**Control Structures:**
- **Loops**: `{% for item in items %}` - Iterate over packages, fields, items
- **Conditionals**: `{% if condition %}` - Generate code based on field types
- **Filters**: `{{ name|upper }}` - Transform values (e.g., case conversion)

**Variable Interpolation:**
- **Direct output**: `{{ package.name }}` - Insert package names
- **Attribute access**: `{{ pkg.attrib["comment"] }}` - Access XML attributes
- **Expression evaluation**: `{{ "CThostFtdc" + name + "Field" }}` - Construct identifiers

**Example Template Pattern:**

```jinja2
// Generated structure definitions
{% for fielddef in fields %}
/// {{ fielddef.attrib["comment"] }}
struct CThostFtdc{{ fielddef.attrib["name"] }}Field
{
    {% for item in fielddef.findall("item") %}
    /// {{ item.attrib["description"] }}
    TThostFtdc{{ item.attrib["type"] }}Type {{ item.attrib["name"] }};
    {% endfor %}
};
{% endfor %}
```

**Sources:** [tools/FTD-XML/README.md:22-34]()

### Generated Code Structure Mapping

```mermaid
graph TB
    subgraph "XML Elements"
        XML_PKG["package<br/>name='ReqUserLogin'"]
        XML_FIELD["fieldDefine<br/>name='ReqUserLogin'"]
        XML_ITEM["item<br/>name='BrokerID'<br/>type='BrokerID'"]
    end
    
    subgraph "C++ Generated Code"
        CPP_STRUCT["struct CThostFtdcReqUserLoginField"]
        CPP_MEMBER["TThostFtdcBrokerIDType BrokerID"]
    end
    
    subgraph "API Methods"
        API_REQ["ReqUserLogin(<br/>  CThostFtdcReqUserLoginField*,<br/>  int nRequestID)"]
        API_RESP["OnRspUserLogin(<br/>  CThostFtdcRspUserLoginField*,<br/>  CThostFtdcRspInfoField*,<br/>  int nRequestID,<br/>  bool bIsLast)"]
    end
    
    XML_FIELD --> CPP_STRUCT
    XML_ITEM --> CPP_MEMBER
    CPP_MEMBER --> CPP_STRUCT
    
    XML_PKG -->|"Req* becomes"| API_REQ
    XML_PKG -->|"Rsp* becomes"| API_RESP
    
    CPP_STRUCT --> API_REQ
    CPP_STRUCT --> API_RESP
```

**Diagram: XML to C++ Code Mapping**

The template system follows consistent naming conventions:

| XML Element | Generated C++ Entity | Example |
|-------------|---------------------|---------|
| `fieldDefine name="X"` | `struct CThostFtdcXField` | `CThostFtdcReqUserLoginField` |
| `item type="T"` | `TThostFtdcTType` | `TThostFtdcBrokerIDType` |
| `package name="ReqX"` | `int ReqX(CThostFtdcXField*, int)` | `ReqUserLogin(...)` |
| `package name="RspX"` | `void OnRspX(CThostFtdcXField*, ...)` | `OnRspUserLogin(...)` |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:752-766](), [tools/FTD-XML/ctp-6.6.7.xml:11-16]()

---

## Practical Usage Examples

### Extracting All Message Types

To generate a list of all trading operations supported by the API:

```python
import xml.etree.ElementTree as ET

tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

# Categorize packages by type
requests = []
responses = []
notifications = []

for pkg in root.find("packages").findall("package"):
    name = pkg.attrib["name"]
    if name.startswith("Req"):
        requests.append(name)
    elif name.startswith("Rsp"):
        responses.append(name)
    elif name.startswith("Rtn"):
        notifications.append(name)

print(f"Requests: {len(requests)}")
print(f"Responses: {len(responses)}")
print(f"Notifications: {len(notifications)}")
```

**Sources:** [tools/FTD-XML/README.md:15-35]()

### Generating Structure Documentation

Template for creating API documentation:

```python
from jinja2 import Template

template_str = """
# CTPAPI Data Structures

{% for fielddef in fields %}
## {{ fielddef.attrib["name"] }}

**Description:** {{ fielddef.attrib["comment"] }}

| Field Name | Type | Description |
|------------|------|-------------|
{% for item in fielddef.findall("item") %}
| {{ item.attrib["name"] }} | {{ item.attrib["type"] }} | {{ item.attrib["description"] }} |
{% endfor %}

{% endfor %}
"""

template = Template(template_str)
fields = root.find("fields").findall("fieldDefine")
output = template.render(fields=fields)
```

This generates markdown documentation tables for all data structures.

**Sources:** [tools/FTD-XML/README.md:22-35]()

### Cross-Version Analysis

Compare different CTPAPI versions to identify changes:

```python
import xml.etree.ElementTree as ET

def extract_fields(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    return {fd.attrib["name"] for fd in root.find("fields").findall("fieldDefine")}

fields_6_6_7 = extract_fields("ctp-6.6.7.xml")
fields_6_3_15 = extract_fields("ctp-6.3.15.xml")

# Identify new structures in 6.6.7
new_structures = fields_6_6_7 - fields_6_3_15
print(f"New structures in 6.6.7: {new_structures}")

# Identify removed structures
removed_structures = fields_6_3_15 - fields_6_6_7
print(f"Removed structures: {removed_structures}")
```

**Sources:** [tools/FTD-XML/README.md:5-7]()

---

## Integration with Language Bindings

### SWIG Interface Generation

The code generation system produces SWIG interface files that enable language bindings:

```mermaid
graph TB
    subgraph "XML Definitions"
        XML["ctp-6.6.7.xml"]
    end
    
    subgraph "Template Processing"
        TEMPLATE["SWIG Template"]
        GENERATOR["Python Generator Script"]
        
        XML --> GENERATOR
        TEMPLATE --> GENERATOR
    end
    
    subgraph "Generated SWIG Files"
        SWIG_I["ThostFtdcUserApi.i"]
        SWIG_TYPES["DataType definitions"]
        SWIG_STRUCTS["Structure definitions"]
        SWIG_METHODS["Method declarations"]
        
        GENERATOR --> SWIG_I
        SWIG_I --> SWIG_TYPES
        SWIG_I --> SWIG_STRUCTS
        SWIG_I --> SWIG_METHODS
    end
    
    subgraph "Language Bindings"
        PY["Python Binding<br/>openctp-ctp"]
        JAVA["Java Binding<br/>ctpapi-java"]
        CS["C# Binding<br/>ctpapi-csharp"]
        
        SWIG_I --> PY
        SWIG_I --> JAVA
        SWIG_I --> CS
    end
```

**Diagram: SWIG Interface Generation from XML**

The generated SWIG interface files serve as input to SWIG, which then produces language-specific wrapper code. This ensures all language bindings maintain consistency with the original protocol definition.

**Sources:** [tools/FTD-XML/README.md:1-7]()

### Version Management

CTPAPI versions are maintained as separate XML files:

| Version | Release Date | XML File | Key Features |
|---------|--------------|----------|--------------|
| 6.3.15 | 2018 | `ctp-6.3.15.xml` | Core trading functionality |
| 6.6.1 | 2021 | `ctp-6.6.1.xml` | Enhanced options support |
| 6.6.7 | 2022 | `ctp-6.6.7.xml` | Investment unit support |
| 6.7.0 | 2023 | `ctp-6.7.0.xml` | Latest stable release |
| 6.7.11 | 2024 | `ctp-6.7.11.xml` | Current version |

The code generation system allows maintaining multiple API versions simultaneously by generating from different XML files. This enables openctp to support legacy applications while providing access to new features.

**Sources:** [tools/FTD-XML/README.md:5-7]()

---

## System Benefits

### Consistency Across Ecosystem

The code generation approach provides several advantages:

1. **Single Source of Truth**: XML definitions are the authoritative protocol specification
2. **Automated Synchronization**: Changes propagate automatically to all language bindings
3. **Version Control**: XML files track protocol evolution clearly
4. **Documentation Generation**: API documentation generated from same source as code
5. **Error Reduction**: Manual transcription errors eliminated

### Extension Points

The template system enables custom code generation:

- **Custom Language Bindings**: Create templates for unsupported languages
- **API Wrappers**: Generate higher-level wrapper classes
- **Type Converters**: Generate serialization/deserialization code
- **Test Fixtures**: Generate test data and mock objects
- **Protocol Analyzers**: Generate packet inspection tools (used by `ctpdump`)

**Sources:** [tools/FTD-XML/README.md:1-7](), [tools/README.md:17-19]()

---

## File Organization

The FTD-XML system components are located in:

```
tools/FTD-XML/
├── README.md                    # System documentation
├── ctp-6.6.7.xml               # Protocol definition (example version)
├── ctp-6.3.15.xml              # Legacy version definition
├── ctp-6.7.11.xml              # Latest version definition
└── templates/                  # Jinja2 templates (if present)
    ├── struct_header.j2        # Structure generation template
    ├── typedef_header.j2       # Type definition template
    └── swig_interface.j2       # SWIG interface template
```

All CTPAPI XML definitions are available for download from [openctp.cn/CTPAPI.html](http://openctp.cn/CTPAPI.html).

**Sources:** [tools/FTD-XML/README.md:7]()

---

## Summary

The FTD-XML code generation system forms the meta-programming foundation of openctp:

- **Protocol Definition**: Trading protocol specified declaratively in XML
- **Template Engine**: Jinja2 transforms XML into C++ headers, SWIG interfaces, documentation
- **Multi-Version Support**: Separate XML files for each CTPAPI version (6.3.15-6.7.11)
- **Consistency**: All language bindings derive from identical source
- **Extensibility**: Custom templates enable new code generation use cases

This approach enables openctp to maintain a unified API across 13+ trading platforms and 6 programming languages while ensuring consistency and reducing manual maintenance burden.

**Sources:** [tools/FTD-XML/README.md:1-36](), [tools/README.md:17-19]()

---

# Page: Trading Operations Reference

# Trading Operations Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all trading operations available through the CTPAPI interface. It documents the request-response patterns, callback mechanisms, data structures, and operational sequences used for trading activities. This reference covers:

- Authentication and connection establishment
- Order submission, modification, and cancellation
- Market data and position queries
- Account information retrieval
- Bank-futures fund transfers

For detailed information on specific operation types, see:
- Authentication procedures: [Authentication and Connection](#7.1)
- Order lifecycle management: [Order Management](#7.2)
- Query operation details: [Query Operations](#7.3)
- Transfer operations: [Bank-Futures Transfer Operations](#7.4)

For interactive testing of these operations, see [Interactive CLI Tools](#5.1).

---

## Operation Categories

The CTPAPI organizes trading operations into the following categories:

| Category | Operations | Request Methods | Callback Handlers |
|----------|-----------|-----------------|-------------------|
| **Authentication** | Client authentication, User login/logout | `ReqAuthenticate()`, `ReqUserLogin()`, `ReqUserLogout()` | `OnRspAuthenticate()`, `OnRspUserLogin()`, `OnRspUserLogout()` |
| **Order Management** | Order insertion, Order action (cancel/modify) | `ReqOrderInsert()`, `ReqOrderAction()` | `OnRspOrderInsert()`, `OnRspOrderAction()`, `OnRtnOrder()`, `OnRtnTrade()` |
| **Market Queries** | Instruments, Exchanges, Products, Depth data | `ReqQryInstrument()`, `ReqQryExchange()`, `ReqQryProduct()`, `ReqQryDepthMarketData()` | `OnRspQryInstrument()`, `OnRspQryExchange()`, `OnRspQryProduct()`, `OnRspQryDepthMarketData()` |
| **Account Queries** | Trading account, Positions, Orders, Trades | `ReqQryTradingAccount()`, `ReqQryInvestorPosition()`, `ReqQryOrder()`, `ReqQryTrade()` | `OnRspQryTradingAccount()`, `OnRspQryInvestorPosition()`, `OnRspQryOrder()`, `OnRspQryTrade()` |
| **Fee/Margin Queries** | Commission rates, Margin rates, Order fees | `ReqQryInstrumentCommissionRate()`, `ReqQryInstrumentMarginRate()`, `ReqQryInstrumentOrderCommRate()` | `OnRspQryInstrumentCommissionRate()`, `OnRspQryInstrumentMarginRate()`, `OnRspQryInstrumentOrderCommRate()` |
| **Settlement** | Settlement info, Confirmation | `ReqQrySettlementInfo()`, `ReqSettlementInfoConfirm()` | `OnRspQrySettlementInfo()`, `OnRspSettlementInfoConfirm()` |
| **Bank Transfers** | Fund transfers, Bank queries, Registration | `ReqFromBankToFutureByFuture()`, `ReqFromFutureToBankByFuture()`, `ReqQueryBankAccountMoneyByFuture()` | `OnRspFromBankToFutureByFuture()`, `OnRtnFromBankToFutureByFuture()`, `OnRtnQueryBankBalanceByFuture()` |

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-1179](), [tools/FTD-XML/ctp-6.6.7.xml:1-746]()

---

## CTPAPI Request-Response Pattern

The CTPAPI follows a consistent asynchronous request-response pattern based on the FTD protocol. All operations use this pattern:

```mermaid
graph TB
    subgraph "Application Code"
        APP["Application<br/>(inherits CThostFtdcTraderSpi)"]
    end
    
    subgraph "CTPAPI Layer"
        API["CThostFtdcTraderApi"]
        SPI["CThostFtdcTraderSpi<br/>Callback Interface"]
    end
    
    subgraph "Request Types"
        REQ["Req* Packages<br/>ReqOrderInsert<br/>ReqQryInstrument<br/>ReqFromBankToFutureByFuture"]
    end
    
    subgraph "Response Types"
        RSP["Rsp* Packages<br/>RspOrderInsert<br/>RspQryInstrument<br/>RspFromBankToFutureByFuture"]
        RTN["Rtn* Packages<br/>RtnOrder<br/>RtnTrade<br/>RtnFromBankToFutureByFuture"]
        ERR["ErrRtn* Packages<br/>ErrRtnOrderInsert<br/>ErrRtnOrderAction<br/>ErrRtnBankToFutureByFuture"]
    end
    
    APP -->|"1. Calls Req*() method"| API
    API -->|"2. Sends request"| REQ
    REQ -->|"3. Response"| RSP
    REQ -->|"3. Error response"| ERR
    REQ -->|"3. Notifications"| RTN
    
    RSP -->|"4. OnRsp*() callback"| SPI
    ERR -->|"4. OnErrRtn*() callback"| SPI
    RTN -->|"4. OnRtn*() callback"| SPI
    
    SPI -->|"5. Application handles"| APP
    
    style API fill:#f9f9f9
    style SPI fill:#f9f9f9
    style APP fill:#e8e8e8
```

**Key Components:**

- **`CThostFtdcTraderApi`**: Request interface with methods like `ReqOrderInsert()`, `ReqQryInstrument()`, etc.
- **`CThostFtdcTraderSpi`**: Callback interface that applications inherit to receive responses
- **`Req*` packages**: Request structures defined in FTD protocol (e.g., `ReqOrderInsert`, `ReqQryOrder`)
- **`Rsp*` packages**: Synchronous response to queries (e.g., `RspQryOrder`)
- **`Rtn*` packages**: Asynchronous notifications (e.g., `RtnOrder`, `RtnTrade`)
- **`ErrRtn*` packages**: Error notifications for failed operations (e.g., `ErrRtnOrderInsert`)
- **`CThostFtdcRspInfoField`**: Present in all responses, contains `ErrorID` and `ErrorMsg`

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-31](), [tools/FTD-XML/ctp-6.6.7.xml:3-746]()

---

## Complete Trading Session Flow

The following diagram shows a typical trading session from connection to cleanup:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "CThostFtdcTraderApi"
    participant Spi as "CThostFtdcTraderSpi"
    participant Server as "Trading Server"
    
    Note over App,Server: 1. Initialization
    App->>API: CreateFtdcTraderApi()
    App->>API: RegisterSpi(spi)
    App->>API: RegisterFront(host)
    App->>API: Init()
    
    Note over App,Server: 2. Connection & Authentication
    Server-->>Spi: OnFrontConnected()
    App->>API: ReqAuthenticate(appid, authcode)
    Server-->>Spi: OnRspAuthenticate(success)
    
    Note over App,Server: 3. Login
    App->>API: ReqUserLogin(user, password)
    Server-->>Spi: OnRspUserLogin(FrontID, SessionID, MaxOrderRef)
    Note over App: Store FrontID, SessionID, OrderRef
    
    Note over App,Server: 4. Settlement Confirmation
    App->>API: ReqQrySettlementInfo(TradingDay)
    Server-->>Spi: OnRspQrySettlementInfo(Content)
    App->>API: ReqSettlementInfoConfirm()
    Server-->>Spi: OnRspSettlementInfoConfirm()
    
    Note over App,Server: 5. Market Data Queries
    App->>API: ReqQryInstrument(InstrumentID)
    Server-->>Spi: OnRspQryInstrument(Instrument, bIsLast)
    App->>API: ReqQryDepthMarketData(InstrumentID)
    Server-->>Spi: OnRspQryDepthMarketData(MarketData, bIsLast)
    
    Note over App,Server: 6. Account Queries
    App->>API: ReqQryTradingAccount()
    Server-->>Spi: OnRspQryTradingAccount(Available, Balance)
    App->>API: ReqQryInvestorPosition(InstrumentID)
    Server-->>Spi: OnRspQryInvestorPosition(Position, bIsLast)
    
    Note over App,Server: 7. Order Submission
    App->>API: ReqOrderInsert(InputOrder)
    Server-->>Spi: OnRspOrderInsert(InputOrder, RspInfo)
    Server-->>Spi: OnRtnOrder(Order: Submitted)
    Server-->>Spi: OnRtnOrder(Order: AllTraded)
    Server-->>Spi: OnRtnTrade(Trade)
    
    Note over App,Server: 8. Order Cancellation
    App->>API: ReqOrderAction(OrderSysID)
    Server-->>Spi: OnRspOrderAction(InputOrderAction, RspInfo)
    Server-->>Spi: OnRtnOrder(Order: Canceled)
    
    Note over App,Server: 9. Bank Transfer (Optional)
    App->>API: ReqQryAccountregister()
    Server-->>Spi: OnRspQryAccountregister(Accountregister)
    App->>API: ReqFromBankToFutureByFuture(Amount, Password)
    Server-->>Spi: OnRspFromBankToFutureByFuture(ReqTransfer, RspInfo)
    Server-->>Spi: OnRtnFromBankToFutureByFuture(RspTransfer)
    
    Note over App,Server: 10. Logout
    App->>API: ReqUserLogout()
    Server-->>Spi: OnRspUserLogout()
    Server-->>Spi: OnFrontDisconnected(nReason)
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:270-315](), [tools/ctpoptcommand/ctpoptcommand.py:1214-1233]()

---

## Key API Classes and Methods

### CThostFtdcTraderApi

The main API interface for trading operations:

```cpp
class CThostFtdcTraderApi {
public:
    static CThostFtdcTraderApi* CreateFtdcTraderApi(const char* pszFlowPath = "");
    virtual void RegisterFront(char* pszFrontAddress) = 0;
    virtual void RegisterSpi(CThostFtdcTraderSpi* pSpi) = 0;
    virtual void Init() = 0;
    virtual void Join() = 0;
    virtual void Release() = 0;
    
    // Authentication & Login
    virtual int ReqAuthenticate(CThostFtdcReqAuthenticateField* pReqAuthenticateField, int nRequestID) = 0;
    virtual int ReqUserLogin(CThostFtdcReqUserLoginField* pReqUserLoginField, int nRequestID) = 0;
    virtual int ReqUserLogout(CThostFtdcUserLogoutField* pUserLogout, int nRequestID) = 0;
    
    // Order Operations
    virtual int ReqOrderInsert(CThostFtdcInputOrderField* pInputOrder, int nRequestID) = 0;
    virtual int ReqOrderAction(CThostFtdcInputOrderActionField* pInputOrderAction, int nRequestID) = 0;
    
    // Query Operations
    virtual int ReqQryInstrument(CThostFtdcQryInstrumentField* pQryInstrument, int nRequestID) = 0;
    virtual int ReqQryTradingAccount(CThostFtdcQryTradingAccountField* pQryTradingAccount, int nRequestID) = 0;
    virtual int ReqQryInvestorPosition(CThostFtdcQryInvestorPositionField* pQryInvestorPosition, int nRequestID) = 0;
    // ... many more query methods
    
    // Bank Transfer Operations
    virtual int ReqFromBankToFutureByFuture(CThostFtdcReqTransferField* pReqTransfer, int nRequestID) = 0;
    virtual int ReqFromFutureToBankByFuture(CThostFtdcReqTransferField* pReqTransfer, int nRequestID) = 0;
    virtual int ReqQueryBankAccountMoneyByFuture(CThostFtdcReqQueryAccountField* pReqQueryAccount, int nRequestID) = 0;
};
```

### CThostFtdcTraderSpi

The callback interface that applications must inherit:

```cpp
class CThostFtdcTraderSpi {
public:
    // Connection Callbacks
    virtual void OnFrontConnected() {};
    virtual void OnFrontDisconnected(int nReason) {};
    
    // Authentication & Login Callbacks
    virtual void OnRspAuthenticate(CThostFtdcRspAuthenticateField* pRspAuthenticateField, 
                                   CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspUserLogin(CThostFtdcRspUserLoginField* pRspUserLogin, 
                                CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    
    // Order Response Callbacks
    virtual void OnRspOrderInsert(CThostFtdcInputOrderField* pInputOrder, 
                                  CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspOrderAction(CThostFtdcInputOrderActionField* pInputOrderAction, 
                                  CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    
    // Order Notification Callbacks
    virtual void OnRtnOrder(CThostFtdcOrderField* pOrder) {};
    virtual void OnRtnTrade(CThostFtdcTradeField* pTrade) {};
    virtual void OnErrRtnOrderInsert(CThostFtdcInputOrderField* pInputOrder, 
                                     CThostFtdcRspInfoField* pRspInfo) {};
    virtual void OnErrRtnOrderAction(CThostFtdcOrderActionField* pOrderAction, 
                                     CThostFtdcRspInfoField* pRspInfo) {};
    
    // Query Response Callbacks
    virtual void OnRspQryInstrument(CThostFtdcInstrumentField* pInstrument, 
                                    CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspQryTradingAccount(CThostFtdcTradingAccountField* pTradingAccount, 
                                        CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRspQryInvestorPosition(CThostFtdcInvestorPositionField* pInvestorPosition, 
                                          CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    // ... many more query response callbacks
    
    // Bank Transfer Callbacks
    virtual void OnRspFromBankToFutureByFuture(CThostFtdcReqTransferField* pReqTransfer, 
                                               CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast) {};
    virtual void OnRtnFromBankToFutureByFuture(CThostFtdcRspTransferField* pRspTransfer) {};
    virtual void OnRtnQueryBankBalanceByFuture(CThostFtdcNotifyQueryAccountField* pNotifyQueryAccount) {};
    // ... more transfer callbacks
};
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-31](), [tools/ctpoptcommand/ctpoptcommand.py:270-1179]()

---

## Core Data Structures

### CThostFtdcRspInfoField

Present in all response callbacks to indicate success or failure:

| Field | Type | Description |
|-------|------|-------------|
| `ErrorID` | `int` | Error code (0 = success) |
| `ErrorMsg` | `char[81]` | Error message in Chinese |

**Usage Pattern:**
```python
def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Order insert failed: {pRspInfo.ErrorMsg}")
```

### CThostFtdcInputOrderField

Order submission structure:

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | `char[11]` | Broker ID |
| `InvestorID` | `char[13]` | Investor ID |
| `InstrumentID` | `char[81]` | Instrument code |
| `OrderRef` | `char[13]` | Order reference (auto-increment) |
| `UserID` | `char[16]` | User ID |
| `OrderPriceType` | `char` | Price type (Limit/Market/etc) |
| `Direction` | `char` | Buy/Sell direction |
| `CombOffsetFlag` | `char[5]` | Open/Close offset flag |
| `CombHedgeFlag` | `char[5]` | Speculation/Hedge/Arbitrage |
| `LimitPrice` | `double` | Limit price |
| `VolumeTotalOriginal` | `int` | Order volume |
| `TimeCondition` | `char` | IOC/GFD/GTC |
| `VolumeCondition` | `char` | AV/MV/CV |
| `MinVolume` | `int` | Minimum volume |
| `ContingentCondition` | `char` | Immediately/Touch/etc |
| `StopPrice` | `double` | Stop price |
| `ForceCloseReason` | `char` | Force close reason |
| `IsAutoSuspend` | `int` | Auto suspend flag |
| `ExchangeID` | `char[9]` | Exchange ID |
| `InvestUnitID` | `char[17]` | Investment unit ID |

### CThostFtdcOrderField

Order state information:

| Field | Type | Description |
|-------|------|-------------|
| All fields from `CThostFtdcInputOrderField` | | Plus: |
| `OrderSysID` | `char[21]` | Exchange order ID |
| `OrderStatus` | `char` | NoTradeQueueing/PartTradedQueueing/AllTraded/Canceled/etc |
| `OrderSubmitStatus` | `char` | InsertSubmitted/Accepted/InsertRejected/etc |
| `StatusMsg` | `char[81]` | Status message |
| `VolumeTraded` | `int` | Traded volume |
| `VolumeTotal` | `int` | Remaining volume |
| `InsertDate` | `char[9]` | Insert date |
| `InsertTime` | `char[9]` | Insert time |
| `UpdateTime` | `char[9]` | Last update time |
| `CancelTime` | `char[9]` | Cancel time |
| `TradingDay` | `char[9]` | Trading day |
| `FrontID` | `int` | Front ID |
| `SessionID` | `int` | Session ID |

### CThostFtdcTradeField

Trade/fill information:

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | `char[11]` | Broker ID |
| `InvestorID` | `char[13]` | Investor ID |
| `InstrumentID` | `char[81]` | Instrument code |
| `OrderRef` | `char[13]` | Order reference |
| `UserID` | `char[16]` | User ID |
| `ExchangeID` | `char[9]` | Exchange ID |
| `TradeID` | `char[21]` | Trade ID |
| `Direction` | `char` | Buy/Sell |
| `OrderSysID` | `char[21]` | Exchange order ID |
| `Price` | `double` | Trade price |
| `Volume` | `int` | Trade volume |
| `TradeDate` | `char[9]` | Trade date |
| `TradeTime` | `char[9]` | Trade time |
| `TradeType` | `char` | Common/Options execution/etc |
| `OffsetFlag` | `char` | Open/Close/ForceClose/etc |
| `HedgeFlag` | `char` | Speculation/Hedge/Arbitrage |

### CThostFtdcInstrumentField

Instrument information:

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | `char[81]` | Instrument code |
| `ExchangeID` | `char[9]` | Exchange ID |
| `InstrumentName` | `char[21]` | Instrument name |
| `ExchangeInstID` | `char[81]` | Exchange instrument ID |
| `ProductID` | `char[81]` | Product ID |
| `ProductClass` | `char` | Futures/Options/Combination/etc |
| `DeliveryYear` | `int` | Delivery year |
| `DeliveryMonth` | `int` | Delivery month |
| `VolumeMultiple` | `int` | Contract multiplier |
| `PriceTick` | `double` | Minimum price tick |
| `CreateDate` | `char[9]` | Creation date |
| `OpenDate` | `char[9]` | Open date |
| `ExpireDate` | `char[9]` | Expiration date |
| `StartDelivDate` | `char[9]` | Start delivery date |
| `EndDelivDate` | `char[9]` | End delivery date |
| `InstLifePhase` | `char` | NotStart/Started/Pause/Expired |
| `IsTrading` | `int` | Is trading (0/1) |
| `PositionType` | `char` | Net/Gross |
| `PositionDateType` | `char` | UseHistory/NoUseHistory |
| `LongMarginRatio` | `double` | Long margin ratio |
| `ShortMarginRatio` | `double` | Short margin ratio |
| `MaxMarginSideAlgorithm` | `char` | No/Yes |
| `UnderlyingInstrID` | `char[81]` | Underlying instrument |
| `StrikePrice` | `double` | Strike price (options) |
| `OptionsType` | `char` | Call/Put |
| `UnderlyingMultiple` | `double` | Underlying multiplier |
| `CombinationType` | `char` | Combination type |

### CThostFtdcTradingAccountField

Trading account information:

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | `char[11]` | Broker ID |
| `AccountID` | `char[13]` | Account ID |
| `PreBalance` | `double` | Previous balance |
| `PreMargin` | `double` | Previous margin |
| `Deposit` | `double` | Deposit amount |
| `Withdraw` | `double` | Withdraw amount |
| `FrozenMargin` | `double` | Frozen margin |
| `FrozenCash` | `double` | Frozen cash |
| `FrozenCommission` | `double` | Frozen commission |
| `CurrMargin` | `double` | Current margin |
| `Commission` | `double` | Commission |
| `CloseProfit` | `double` | Close profit |
| `PositionProfit` | `double` | Position profit |
| `Balance` | `double` | Balance |
| `Available` | `double` | Available funds |
| `WithdrawQuota` | `double` | Withdraw quota |
| `CurrencyID` | `char[4]` | Currency ID |

### CThostFtdcInvestorPositionField

Position information:

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | `char[81]` | Instrument code |
| `BrokerID` | `char[11]` | Broker ID |
| `InvestorID` | `char[13]` | Investor ID |
| `PosiDirection` | `char` | Net/Long/Short |
| `HedgeFlag` | `char` | Speculation/Hedge/Arbitrage |
| `PositionDate` | `char` | Today/History |
| `YdPosition` | `int` | Yesterday position |
| `Position` | `int` | Current position |
| `TodayPosition` | `int` | Today position |
| `LongFrozen` | `int` | Long frozen |
| `ShortFrozen` | `int` | Short frozen |
| `OpenVolume` | `int` | Open volume |
| `CloseVolume` | `int` | Close volume |
| `OpenAmount` | `double` | Open amount |
| `CloseAmount` | `double` | Close amount |
| `PositionCost` | `double` | Position cost |
| `UseMargin` | `double` | Used margin |
| `FrozenMargin` | `double` | Frozen margin |
| `Commission` | `double` | Commission |
| `CloseProfit` | `double` | Close profit |
| `PositionProfit` | `double` | Position profit |
| `PreSettlementPrice` | `double` | Previous settlement price |
| `SettlementPrice` | `double` | Settlement price |
| `ExchangeID` | `char[9]` | Exchange ID |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:752-1305](), [tools/ctpoptcommand/ctpoptcommand.py:157-197]()

---

## Operation Flow Patterns

### Query Operations Pattern

All query operations follow this pattern:

```mermaid
graph LR
    subgraph "Application"
        APP["Call ReqQry*()"]
    end
    
    subgraph "Response Pattern"
        FIRST["OnRspQry*()<br/>bIsLast=false<br/>First record"]
        MORE["OnRspQry*()<br/>bIsLast=false<br/>More records..."]
        LAST["OnRspQry*()<br/>bIsLast=true<br/>Last record"]
    end
    
    APP --> FIRST
    FIRST --> MORE
    MORE --> LAST
    
    style LAST fill:#e8e8e8
```

**Key Points:**
- Query responses may return multiple records
- Each record triggers the callback once
- `bIsLast` parameter indicates the final record
- Application must accumulate results across multiple callbacks
- Empty result set returns one callback with `bIsLast=true` and null data

**Example Implementation:**
```python
# tools/ctpoptcommand/ctpoptcommand.py:429-471
def OnRspQryInstrument(self, pInstrument, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Query failed: {pRspInfo.ErrorMsg}")
        return
    
    if pInstrument is not None:
        # Process this record
        print(f"Instrument: {pInstrument.InstrumentID}")
    
    if bIsLast == True:
        print("Completed.")
```

### Order Notification Pattern

Order operations generate multiple callbacks:

```mermaid
graph TB
    subgraph "Application Submits Order"
        APP["ReqOrderInsert()"]
    end
    
    subgraph "Immediate Response"
        SYNC["OnRspOrderInsert()<br/>Synchronous response<br/>Indicates acceptance"]
        ERR["OnErrRtnOrderInsert()<br/>Immediate rejection"]
    end
    
    subgraph "Asynchronous Notifications"
        RTN1["OnRtnOrder()<br/>OrderStatus: NoTradeQueueing"]
        RTN2["OnRtnOrder()<br/>OrderStatus: PartTradedQueueing"]
        TRADE1["OnRtnTrade()<br/>Partial fill"]
        RTN3["OnRtnOrder()<br/>OrderStatus: AllTraded"]
        TRADE2["OnRtnTrade()<br/>Final fill"]
    end
    
    APP -->|Success path| SYNC
    APP -->|Reject path| ERR
    SYNC --> RTN1
    RTN1 --> RTN2
    RTN2 --> TRADE1
    TRADE1 --> RTN3
    RTN3 --> TRADE2
    
    style ERR fill:#f5f5f5
    style SYNC fill:#f5f5f5
```

**Key Points:**
- `OnRspOrderInsert()` returns immediately (validation result)
- `OnRtnOrder()` may be called multiple times as order state changes
- `OnRtnTrade()` called for each fill (can be partial)
- Must track orders by `OrderRef` (locally) and `OrderSysID` (exchange)
- `FrontID` and `SessionID` identify the session that created the order

### Bank Transfer Multi-Path Callbacks

Bank transfer operations can trigger multiple callbacks through different paths:

```mermaid
graph TB
    subgraph "Application Initiates Transfer"
        APP["ReqFromBankToFutureByFuture()"]
    end
    
    subgraph "Primary Response Path"
        RSP["OnRspFromBankToFutureByFuture()<br/>Request accepted/rejected"]
    end
    
    subgraph "Notification Paths"
        RTN_FUTURE["OnRtnFromBankToFutureByFuture()<br/>Futures system notification"]
        RTN_BANK["OnRtnFromBankToFutureByBank()<br/>Bank system notification"]
    end
    
    subgraph "Error Paths"
        ERR_FUTURE["OnErrRtnBankToFutureByFuture()<br/>Futures error"]
    end
    
    APP --> RSP
    RSP -->|"Success"| RTN_FUTURE
    RSP -->|"Success"| RTN_BANK
    RSP -->|"Failure"| ERR_FUTURE
    
    style ERR_FUTURE fill:#f5f5f5
```

**Key Points:**
- Response (`OnRsp*`) indicates request acceptance, not completion
- Notifications (`OnRtn*`) confirm actual transfer completion
- Can receive notifications from both futures and bank systems
- Must query `Accountregister` information before transfers
- Trade codes: `202001` (bank→futures), `202002` (futures→bank), `204002` (query balance)

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:230-268](), [tools/ctpoptcommand/ctpoptcommand.py:1000-1179](), [tools/FTD-XML/ctp-6.6.7.xml:552-736]()

---

## Complete API Reference Table

| Operation Category | Request Method | Request Structure | Response Callback | Notification Callback | Error Callback |
|-------------------|----------------|-------------------|-------------------|-----------------------|----------------|
| **Authentication** | `ReqAuthenticate()` | `CThostFtdcReqAuthenticateField` | `OnRspAuthenticate()` | - | - |
| **Login** | `ReqUserLogin()` | `CThostFtdcReqUserLoginField` | `OnRspUserLogin()` | - | - |
| **Logout** | `ReqUserLogout()` | `CThostFtdcUserLogoutField` | `OnRspUserLogout()` | - | - |
| **Order Insert** | `ReqOrderInsert()` | `CThostFtdcInputOrderField` | `OnRspOrderInsert()` | `OnRtnOrder()` | `OnErrRtnOrderInsert()` |
| **Order Cancel** | `ReqOrderAction()` | `CThostFtdcInputOrderActionField` | `OnRspOrderAction()` | `OnRtnOrder()` | `OnErrRtnOrderAction()` |
| **Query Instrument** | `ReqQryInstrument()` | `CThostFtdcQryInstrumentField` | `OnRspQryInstrument()` | - | - |
| **Query Exchange** | `ReqQryExchange()` | `CThostFtdcQryExchangeField` | `OnRspQryExchange()` | - | - |
| **Query Product** | `ReqQryProduct()` | `CThostFtdcQryProductField` | `OnRspQryProduct()` | - | - |
| **Query Depth Market** | `ReqQryDepthMarketData()` | `CThostFtdcQryDepthMarketDataField` | `OnRspQryDepthMarketData()` | - | - |
| **Query Account** | `ReqQryTradingAccount()` | `CThostFtdcQryTradingAccountField` | `OnRspQryTradingAccount()` | - | - |
| **Query Position** | `ReqQryInvestorPosition()` | `CThostFtdcQryInvestorPositionField` | `OnRspQryInvestorPosition()` | - | - |
| **Query Position Detail** | `ReqQryInvestorPositionDetail()` | `CThostFtdcQryInvestorPositionDetailField` | `OnRspQryInvestorPositionDetail()` | - | - |
| **Query Order** | `ReqQryOrder()` | `CThostFtdcQryOrderField` | `OnRspQryOrder()` | - | - |
| **Query Trade** | `ReqQryTrade()` | `CThostFtdcQryTradeField` | `OnRspQryTrade()` | - | - |
| **Query Commission Rate** | `ReqQryInstrumentCommissionRate()` | `CThostFtdcQryInstrumentCommissionRateField` | `OnRspQryInstrumentCommissionRate()` | - | - |
| **Query Margin Rate** | `ReqQryInstrumentMarginRate()` | `CThostFtdcQryInstrumentMarginRateField` | `OnRspQryInstrumentMarginRate()` | - | - |
| **Query Order Comm Rate** | `ReqQryInstrumentOrderCommRate()` | `CThostFtdcQryInstrumentOrderCommRateField` | `OnRspQryInstrumentOrderCommRate()` | - | - |
| **Query Option Comm Rate** | `ReqQryOptionInstrCommRate()` | `CThostFtdcQryOptionInstrCommRateField` | `OnRspQryOptionInstrCommRate()` | - | - |
| **Query Option Trade Cost** | `ReqQryOptionInstrTradeCost()` | `CThostFtdcQryOptionInstrTradeCostField` | `OnRspQryOptionInstrTradeCost()` | - | - |
| **Query Investor** | `ReqQryInvestor()` | `CThostFtdcQryInvestorField` | `OnRspQryInvestor()` | - | - |
| **Query Trading Code** | `ReqQryTradingCode()` | `CThostFtdcQryTradingCodeField` | `OnRspQryTradingCode()` | - | - |
| **Query Settlement** | `ReqQrySettlementInfo()` | `CThostFtdcQrySettlementInfoField` | `OnRspQrySettlementInfo()` | - | - |
| **Confirm Settlement** | `ReqSettlementInfoConfirm()` | `CThostFtdcSettlementInfoConfirmField` | `OnRspSettlementInfoConfirm()` | - | - |
| **Query Contract Bank** | `ReqQryContractBank()` | `CThostFtdcQryContractBankField` | `OnRspQryContractBank()` | - | - |
| **Query Transfer Serial** | `ReqQryTransferSerial()` | `CThostFtdcQryTransferSerialField` | `OnRspQryTransferSerial()` | - | - |
| **Query Account Register** | `ReqQryAccountregister()` | `CThostFtdcQryAccountregisterField` | `OnRspQryAccountregister()` | - | - |
| **Bank→Futures** | `ReqFromBankToFutureByFuture()` | `CThostFtdcReqTransferField` | `OnRspFromBankToFutureByFuture()` | `OnRtnFromBankToFutureByFuture()` | `OnErrRtnBankToFutureByFuture()` |
| **Futures→Bank** | `ReqFromFutureToBankByFuture()` | `CThostFtdcReqTransferField` | `OnRspFromFutureToBankByFuture()` | `OnRtnFromFutureToBankByFuture()` | `OnErrRtnFutureToBankByFuture()` |
| **Query Bank Balance** | `ReqQueryBankAccountMoneyByFuture()` | `CThostFtdcReqQueryAccountField` | `OnRspQueryBankAccountMoneyByFuture()` | `OnRtnQueryBankBalanceByFuture()` | `OnErrRtnQueryBankBalanceByFuture()` |

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:38-268](), [tools/FTD-XML/ctp-6.6.7.xml:1-746]()

---

## Error Handling

All response callbacks include a `CThostFtdcRspInfoField` parameter that contains error information:

```cpp
struct CThostFtdcRspInfoField {
    int ErrorID;      // 0 = success, non-zero = error code
    char ErrorMsg[81]; // Error message (Chinese)
};
```

**Common Error Codes:**

| ErrorID | Description | Common Cause |
|---------|-------------|--------------|
| 0 | Success | - |
| 3 | Not logged in | Must login first |
| 22 | Duplicate order reference | OrderRef must be unique per session |
| 36 | Instrument not found | Invalid InstrumentID |
| 50 | Query frequency exceeded | Too many queries in short time |
| 51 | Settlement not confirmed | Must confirm settlement before trading |
| 63 | Insufficient margin | Account balance too low |
| 90 | Order not found | Invalid OrderSysID for cancellation |

**Standard Error Handling Pattern:**
```python
def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Error {pRspInfo.ErrorID}: {pRspInfo.ErrorMsg}")
        return
    # Success handling
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:291-293](), [tools/ctpoptcommand/ctpoptcommand.py:306-309](), [tools/FTD-XML/ctp-6.6.7.xml:913-916]()

---

## Code Example: Basic Trading Application

The following example from `ctpoptcommand.py` demonstrates a complete trading application:

```python
# Initialize API
api = thosttraderapi.CThostFtdcTraderApi.CreateFtdcTraderApi()
api.RegisterSpi(self)
api.RegisterFront("tcp://114.94.59.94:46666")
api.SubscribePrivateTopic(tdapi.THOST_TERT_QUICK)
api.SubscribePublicTopic(tdapi.THOST_TERT_QUICK)
api.Init()

# Connection callback
def OnFrontConnected(self):
    req = tdapi.CThostFtdcReqAuthenticateField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.AppID = self.appid
    req.AuthCode = self.authcode
    self.api.ReqAuthenticate(req, 0)

# Authentication callback
def OnRspAuthenticate(self, pRspAuthenticateField, pRspInfo, nRequestID, bIsLast):
    if pRspInfo and pRspInfo.ErrorID != 0:
        print(f"Auth failed: {pRspInfo.ErrorMsg}")
        return
    
    # Login after authentication
    req = tdapi.CThostFtdcReqUserLoginField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.Password = self.password
    self.api.ReqUserLogin(req, 0)

# Login callback
def OnRspUserLogin(self, pRspUserLogin, pRspInfo, nRequestID, bIsLast):
    if pRspInfo and pRspInfo.ErrorID != 0:
        print(f"Login failed: {pRspInfo.ErrorMsg}")
        return
    
    print(f"Login OK. TradingDay: {pRspUserLogin.TradingDay}")
    self.FrontID = pRspUserLogin.FrontID
    self.SessionID = pRspUserLogin.SessionID
    self.OrderRef = 1  # Initialize order reference

# Submit order
def OrderInsert(self, ExchangeID, InstrumentID, Direction, Offset, 
                PriceType, Price, Volume, TimeCondition, VolumeCondition, MinVolume):
    req = tdapi.CThostFtdcInputOrderField()
    req.BrokerID = self.broker
    req.UserID = self.user
    req.InvestorID = self.user
    req.ExchangeID = ExchangeID
    req.InstrumentID = InstrumentID
    req.Direction = Direction
    req.CombOffsetFlag = Offset
    req.CombHedgeFlag = tdapi.THOST_FTDC_HF_Speculation
    req.OrderPriceType = PriceType
    req.LimitPrice = float(Price) if Price else 0
    req.VolumeTotalOriginal = int(Volume) if Volume else 0
    req.TimeCondition = TimeCondition
    req.VolumeCondition = VolumeCondition
    req.MinVolume = int(MinVolume) if MinVolume else 1
    req.OrderRef = str(self.OrderRef)
    self.OrderRef += 1
    req.ForceCloseReason = tdapi.THOST_FTDC_FCC_NotForceClose
    req.ContingentCondition = tdapi.THOST_FTDC_CC_Immediately
    self.api.ReqOrderInsert(req, 0)

# Order response
def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
    if pRspInfo and pRspInfo.ErrorID != 0:
        print(f"Order rejected: {pRspInfo.ErrorMsg}")
        return
    print(f"Order accepted: {pInputOrder.InstrumentID}")

# Order notification
def OnRtnOrder(self, pOrder):
    print(f"Order {pOrder.OrderRef} status: {pOrder.OrderStatus}")

# Trade notification
def OnRtnTrade(self, pTrade):
    print(f"Trade: {pTrade.InstrumentID} {pTrade.Direction} "
          f"{pTrade.Volume}@{pTrade.Price}")
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-31](), [tools/ctpoptcommand/ctpoptcommand.py:270-315](), [tools/ctpoptcommand/ctpoptcommand.py:157-180](), [tools/ctpoptcommand/ctpoptcommand.py:323-375](), [tools/ctpoptcommand/ctpoptcommand.py:503-573]()

---

For detailed information on specific operation types:
- Authentication procedures: [Authentication and Connection](#7.1)
- Order lifecycle details: [Order Management](#7.2)
- Complete query reference: [Query Operations](#7.3)
- Transfer procedures: [Bank-Futures Transfer Operations](#7.4)

---

# Page: Authentication and Connection

# Authentication and Connection Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



This document explains the authentication and connection process for the CTP API within the OpenCTP platform. It details the sequence of steps required to establish a connection to a trading server, authenticate the user, log in, and confirm settlement information before trading operations can begin.

For information about order management operations, see [Order Management](#8.2). For money transfer operations between bank and futures accounts, see [Money Transfer Operations](#8.3).

## Overview of the Connection Process

The CTP API connection process follows a specific sequence of steps that must be completed in order:

1. Create the API instance
2. Register callback handlers
3. Connect to the server
4. Authenticate with AppID and AuthCode
5. Log in with user credentials
6. Confirm settlement information
7. Begin trading operations

This flow ensures proper authentication and initialization before any trading operations can be performed.

```mermaid
sequenceDiagram
    participant "Client Application" as Client
    participant "CThostFtdcTraderApi" as API
    participant "Trading Server" as Server
    
    Client->>API: "CreateFtdcTraderApi()"
    Client->>API: "RegisterSpi(this)"
    Client->>API: "RegisterFront(frontAddress)"
    Client->>API: "SubscribePrivateTopic(THOST_TERT_QUICK)"
    Client->>API: "SubscribePublicTopic(THOST_TERT_QUICK)"
    Client->>API: "Init()"
    API->>Server: "Connect to server"
    Server-->>API: "Connection established"
    API-->>Client: "OnFrontConnected()"
    
    Client->>API: "ReqAuthenticate(authParams)"
    API->>Server: "Authentication request"
    Server-->>API: "Authentication response"
    API-->>Client: "OnRspAuthenticate()"
    
    Client->>API: "ReqUserLogin(loginParams)"
    API->>Server: "Login request"
    Server-->>API: "Login response"
    API-->>Client: "OnRspUserLogin()"
    
    Client->>API: "ReqSettlementInfoConfirm()"
    API->>Server: "Settlement confirmation request"
    Server-->>API: "Settlement confirmation response"
    API-->>Client: "OnRspSettlementInfoConfirm()"
    
    Note over Client,Server: "Ready for trading operations"
```

Sources: [demo/print/ctpprint/ctpprint.cpp:86-94](), [demo/print/ctpprint/ctpprint.cpp:220-230](), [demo/print/ctpprint/ctpprint.cpp:239-256](), [demo/print/ctpprint/ctpprint.cpp:260-280]()

## API Initialization

Before connecting to the trading server, the client application must initialize the CTP API by creating an instance of `CThostFtdcTraderApi` and registering the necessary callback handlers.

### Creating the API Instance

The API instance is created using the static `CreateFtdcTraderApi()` method:

```mermaid
classDiagram
    class CThostFtdcTraderApi {
        +static CreateFtdcTraderApi()
        +RegisterSpi(CThostFtdcTraderSpi*)
        +RegisterFront(char*)
        +SubscribePrivateTopic()
        +SubscribePublicTopic()
        +Init()
        +ReqAuthenticate()
        +ReqUserLogin()
        +ReqSettlementInfoConfirm()
    }
    
    class CThostFtdcTraderSpi {
        +OnFrontConnected()
        +OnFrontDisconnected(int)
        +OnRspAuthenticate()
        +OnRspUserLogin()
        +OnRspSettlementInfoConfirm()
    }
    
    class CApplication {
        -m_pUserApi: CThostFtdcTraderApi*
        -m_host: string
        -m_broker: string
        -m_user: string
        -m_password: string
        -m_appid: string
        -m_authcode: string
        +Run()
    }
    
    CApplication --|> CThostFtdcTraderSpi: implements
    CApplication --o CThostFtdcTraderApi: contains
```

Sources: [demo/print/ctpprint/ctpprint.cpp:51-63](), [demo/print/ctpoptprint/ctpprint.cpp:51-53]()

### Registering Callbacks and Initializing Connection

After creating the API instance, the client must:

1. Register a callback handler (SPI - Service Provider Interface) to receive event notifications
2. Register the front-end address to connect to
3. Subscribe to public and private topics
4. Initialize the connection

```cpp
m_pUserApi = CThostFtdcTraderApi::CreateFtdcTraderApi();
m_pUserApi->RegisterSpi(this);
m_pUserApi->RegisterFront((char*)m_host.c_str());
m_pUserApi->SubscribePrivateTopic(THOST_TERT_QUICK);
m_pUserApi->SubscribePublicTopic(THOST_TERT_QUICK);
m_pUserApi->Init();
```

The `SubscribePrivateTopic` and `SubscribePublicTopic` methods control how the API handles private and public messages that may have been missed during disconnections. The `THOST_TERT_QUICK` parameter indicates that only the latest data should be retrieved.

Sources: [demo/print/ctpprint/ctpprint.cpp:61-63](), [demo/print/ctpprint/ctpprint.cpp:86-94]()

## Authentication Process

After the connection is established, the client must authenticate with the server before logging in. This is a two-step process involving authentication with an AppID and AuthCode, followed by user login.

### Connection Callback

When the connection to the server is established, the `OnFrontConnected()` callback is triggered. This is where the authentication process begins:

```mermaid
flowchart TD
    A["OnFrontConnected()"] --> B["Prepare CThostFtdcReqAuthenticateField"]
    B --> C["Fill BrokerID, UserID, AppID, AuthCode"]
    C --> D["Call ReqAuthenticate()"]
    D --> E["Wait for OnRspAuthenticate()"]
```

Sources: [demo/print/ctpprint/ctpprint.cpp:220-230]()

### Authentication Request

The authentication request requires the following parameters:

| Parameter | Description |
|-----------|-------------|
| BrokerID  | Broker/participant ID |
| UserID    | User's trading account ID |
| AppID     | Application ID provided by the broker |
| AuthCode  | Authentication code provided by the broker |

```cpp
CThostFtdcReqAuthenticateField Req;
memset(&Req, 0x00, sizeof(Req));
strncpy_s(Req.BrokerID, m_broker.c_str(), sizeof(Req.BrokerID) - 1);
strncpy_s(Req.UserID, m_user.c_str(), sizeof(Req.UserID) - 1);
strncpy_s(Req.AuthCode, m_authcode.c_str(), sizeof(Req.AuthCode) - 1);
strncpy_s(Req.AppID, m_appid.c_str(), sizeof(Req.AppID) - 1);
m_pUserApi->ReqAuthenticate(&Req, 0);
```

Sources: [demo/print/ctpprint/ctpprint.cpp:223-229]()

### Authentication Response

When the server responds to the authentication request, the `OnRspAuthenticate()` callback is triggered:

```cpp
void OnRspAuthenticate(CThostFtdcRspAuthenticateField* pRspAuthenticateField, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)
{
    if (pRspInfo->ErrorID != 0)
        printf("OnRspAuthenticate:%s\n", pRspInfo->ErrorMsg);
    else
        printf("Authenticate succeeded.\n");

    // Proceed to login
    // ...
}
```

If authentication is successful, the client should proceed to the login step.

Sources: [demo/print/ctpprint/ctpprint.cpp:239-246]()

## Login Process

After successful authentication, the client must log in to the trading system using the user's credentials.

### Login Request

The login request requires the following parameters:

| Parameter | Description |
|-----------|-------------|
| BrokerID  | Broker/participant ID |
| UserID    | User's trading account ID |
| Password  | User's password |

```cpp
CThostFtdcReqUserLoginField Req;
memset(&Req, 0x00, sizeof(Req));
strncpy_s(Req.BrokerID, m_broker.c_str(), sizeof(Req.BrokerID) - 1);
strncpy_s(Req.UserID, m_user.c_str(), sizeof(Req.UserID) - 1);
strncpy_s(Req.Password, m_password.c_str(), sizeof(Req.Password) - 1);
m_pUserApi->ReqUserLogin(&Req, 0);
```

Sources: [demo/print/ctpprint/ctpprint.cpp:249-255]()

### Login Response

When the server responds to the login request, the `OnRspUserLogin()` callback is triggered:

```cpp
void OnRspUserLogin(CThostFtdcRspUserLoginField* pRspUserLogin, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)
{
    if (pRspInfo && pRspInfo->ErrorID != 0) {
        printf("Login failed. %d - %s\n", pRspInfo->ErrorID, pRspInfo->ErrorMsg);
        return;
    }
    printf("Login succeeded.TradingDay:%s,FrontID=%d,SessionID=%d\n", 
           pRspUserLogin->TradingDay, pRspUserLogin->FrontID, pRspUserLogin->SessionID);
    m_nOrderRef = atol(pRspUserLogin->MaxOrderRef);

    // Proceed to settlement confirmation
    // ...
}
```

The login response contains important information:

| Field | Description |
|-------|-------------|
| TradingDay | Current trading day in YYYYMMDD format |
| FrontID | Front-end server ID |
| SessionID | Session ID for this connection |
| MaxOrderRef | Maximum order reference number used |

These values, particularly FrontID and SessionID, are important for order management and should be stored by the client.

Sources: [demo/print/ctpprint/ctpprint.cpp:260-267]()

## Settlement Confirmation

Before trading operations can begin, the client must confirm the previous day's settlement information. This is a regulatory requirement in the Chinese futures market.

### Settlement Confirmation Request

```cpp
CThostFtdcSettlementInfoConfirmField SettlementInfoConfirmField;
memset(&SettlementInfoConfirmField, 0x00, sizeof(SettlementInfoConfirmField));
strncpy_s(SettlementInfoConfirmField.BrokerID, pRspUserLogin->BrokerID, sizeof(SettlementInfoConfirmField.BrokerID) - 1);
strncpy_s(SettlementInfoConfirmField.InvestorID, pRspUserLogin->UserID, sizeof(SettlementInfoConfirmField.InvestorID) - 1);
strncpy_s(SettlementInfoConfirmField.ConfirmDate, pRspUserLogin->TradingDay, sizeof(SettlementInfoConfirmField.ConfirmDate) - 1);
strncpy_s(SettlementInfoConfirmField.ConfirmTime, pRspUserLogin->LoginTime, sizeof(SettlementInfoConfirmField.ConfirmTime) - 1);
m_pUserApi->ReqSettlementInfoConfirm(&SettlementInfoConfirmField, 0);
```

Sources: [demo/print/ctpprint/ctpprint.cpp:270-277]()

## Complete Connection Flow

The following diagram illustrates the complete authentication and connection flow:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: "RegisterFront()\nInit()"
    Connecting --> Connected: "OnFrontConnected()"
    Connected --> Authenticating: "ReqAuthenticate()"
    Authenticating --> AuthenticationFailed: "OnRspAuthenticate() with error"
    Authenticating --> Authenticated: "OnRspAuthenticate() success"
    AuthenticationFailed --> Disconnected
    Authenticated --> LoggingIn: "ReqUserLogin()"
    LoggingIn --> LoginFailed: "OnRspUserLogin() with error"
    LoggingIn --> LoggedIn: "OnRspUserLogin() success"
    LoginFailed --> Disconnected
    LoggedIn --> ConfirmingSettlement: "ReqSettlementInfoConfirm()"
    ConfirmingSettlement --> SettlementConfirmed: "OnRspSettlementInfoConfirm()"
    SettlementConfirmed --> ReadyForTrading
    Connected --> Disconnected: "OnFrontDisconnected()"
    Authenticated --> Disconnected: "OnFrontDisconnected()"
    LoggedIn --> Disconnected: "OnFrontDisconnected()"
    SettlementConfirmed --> Disconnected: "OnFrontDisconnected()"
    ReadyForTrading --> Disconnected: "OnFrontDisconnected()"
```

Sources: [demo/print/ctpprint/ctpprint.cpp:86-94](), [demo/print/ctpprint/ctpprint.cpp:220-230](), [demo/print/ctpprint/ctpprint.cpp:233-236](), [demo/print/ctpprint/ctpprint.cpp:239-256](), [demo/print/ctpprint/ctpprint.cpp:260-280]()

## Error Handling

During the authentication and connection process, various errors may occur. The CTP API provides error information through the `CThostFtdcRspInfoField` structure, which contains:

| Field | Description |
|-------|-------------|
| ErrorID | Error code (0 indicates success) |
| ErrorMsg | Error message text |

It's important to check the ErrorID in each response callback to determine if the operation was successful:

```cpp
if (pRspInfo && pRspInfo->ErrorID != 0) {
    printf("Operation failed. %d - %s\n", pRspInfo->ErrorID, pRspInfo->ErrorMsg);
    return;
}
```

Common error codes include:

| Error Code | Description |
|------------|-------------|
| 0 | Success |
| 3 | Invalid login |
| 7 | No trading rights |
| 8 | Invalid password |
| 9 | Password already changed |
| 15 | Repeat login |
| 79 | Invalid authentication code |

Sources: [demo/print/ctpprint/ctpprint.cpp:242-245](), [demo/print/ctpprint/ctpprint.cpp:262-265]()

## Synchronization Mechanism

The OpenCTP implementation uses a semaphore mechanism to synchronize the asynchronous API calls. This ensures that operations are completed before proceeding to the next step:

```cpp
// Wait for login to complete
_semaphore.wait();

// Proceed with other operations
// ...

// Signal completion in callback
_semaphore.signal();
```

This pattern is used throughout the connection process to ensure proper sequencing of operations.

Sources: [demo/print/ctpprint/ctpprint.cpp:22-45](), [demo/print/ctpprint/ctpprint.cpp:279](), [demo/print/ctpprint/ctpprint.cpp:782]()

## Sample Implementation

The following code demonstrates a complete implementation of the authentication and connection flow:

```mermaid
flowchart TD
    A["main()"] --> B["Create CApplication instance"]
    B --> C["Call Run()"]
    C --> D["Wait for login completion\n_semaphore.wait()"]
    D --> E["Proceed with trading operations"]
    
    subgraph "CApplication::Run()"
        F["RegisterFront()"] --> G["SubscribePrivateTopic()"]
        G --> H["SubscribePublicTopic()"]
        H --> I["Init()"]
    end
    
    subgraph "Callback Sequence"
        J["OnFrontConnected()"] --> K["ReqAuthenticate()"]
        K --> L["OnRspAuthenticate()"]
        L --> M["ReqUserLogin()"]
        M --> N["OnRspUserLogin()"]
        N --> O["ReqSettlementInfoConfirm()"]
        O --> P["Signal completion\n_semaphore.signal()"]
    end
```

Sources: [demo/print/ctpprint/ctpprint.cpp:766-782]()

## Best Practices

1. **Store Connection Parameters**: Save FrontID and SessionID from the login response for order management.
2. **Handle Disconnections**: Implement proper handling of `OnFrontDisconnected()` to detect and recover from connection failures.
3. **Implement Reconnection Logic**: Automatically reconnect when the connection is lost.
4. **Check Error Codes**: Always check the ErrorID in response callbacks to detect and handle errors.
5. **Use Synchronization**: Ensure operations are completed before proceeding to the next step, especially in a multi-threaded environment.

## Related Topics

- [Order Management](#8.2) - Details on order insertion, cancellation, and management
- [Money Transfer Operations](#8.3) - Information on bank-to-CTP and CTP-to-bank transfers
- [Market Data and Query Operations](#8.4) - Details on market data subscription and query operations
- [Error Handling and Synchronization](#9) - More information on error handling patterns

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



This page documents the order management functionality in the OpenCTP platform, covering order insertion, cancellation, and status tracking. For information about money transfer operations, see [Money Transfer Operations](#8.3), and for market data and query operations, see [Market Data and Query Operations](#8.4).

## Overview

The OpenCTP platform provides a comprehensive order management system that allows traders to submit, cancel, and track orders through the CTP API compatibility layer. This functionality is implemented across various adapters that connect to different brokerage systems while maintaining a consistent interface.

```mermaid
flowchart TD
    subgraph "Order Management Flow"
        A["Authentication & Login"] --> B["Order Insertion"]
        B --> C["Order Status Tracking"]
        C --> D["Order Cancellation"]
        
        B --> E["Error Handling"]
        D --> E
    end
```

Sources: [demo/print/ctpprint/ctpprint.cpp:97-145](), [demo/print/ctpoptprint/ctpprint.cpp:87-145]()

## Order Insertion

Order insertion is the process of submitting a new order to the trading system. The OpenCTP platform provides a standardized method for order insertion across different brokerage systems.

### Order Insertion Process

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant CTP as "CThostFtdcTraderApi"
    participant Broker as "Brokerage System"
    
    Client->>CTP: "OrderInsert(ExchangeID, InstrumentID, Direction, OffsetFlag, Price, Qty)"
    Note over CTP: "Prepare CThostFtdcInputOrderField"
    CTP->>Broker: "ReqOrderInsert(&Req, 0)"
    Broker-->>CTP: "OnRspOrderInsert (success/failure)"
    Broker-->>CTP: "OnRtnOrder (order status updates)"
    Broker-->>CTP: "OnRtnTrade (trade execution)"
    CTP-->>Client: "Order status and execution reports"
```

Sources: [demo/print/ctpprint/ctpprint.cpp:97-126](), [demo/print/ctpoptprint/ctpprint.cpp:87-116]()

### Order Parameters

The `OrderInsert` method requires the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| ExchangeID | const char* | Exchange identifier (e.g., "SHFE", "CFFEX") |
| InstrumentID | const char* | Instrument code (e.g., "au2406", "IF2407") |
| Direction | TThostFtdcDirectionType | Buy/Sell direction (THOST_FTDC_D_Buy or THOST_FTDC_D_Sell) |
| OffsetFlag | TThostFtdcOffsetFlagType | Open/Close position flag (THOST_FTDC_OF_Open, THOST_FTDC_OF_Close, etc.) |
| Price | double | Order price |
| Qty | unsigned int | Order quantity |

Sources: [demo/print/ctpprint/ctpprint.cpp:97-98](), [demo/print/ctpoptprint/ctpprint.cpp:87-88]()

### Order Field Structure

When creating an order, the system populates a `CThostFtdcInputOrderField` structure with the following key fields:

```mermaid
classDiagram
    class CThostFtdcInputOrderField {
        +char BrokerID[11]
        +char InvestorID[13]
        +char InstrumentID[31]
        +char ExchangeID[9]
        +TThostFtdcDirectionType Direction
        +char CombOffsetFlag[5]
        +char CombHedgeFlag[5]
        +double LimitPrice
        +int VolumeTotalOriginal
        +TThostFtdcOrderPriceTypeType OrderPriceType
        +char OrderRef[13]
        +TThostFtdcTimeConditionType TimeCondition
        +TThostFtdcVolumeConditionType VolumeCondition
        +int MinVolume
        +TThostFtdcContingentConditionType ContingentCondition
        +TThostFtdcForceCloseReasonType ForceCloseReason
        +int IsAutoSuspend
        +int UserForceClose
        +int RequestID
        +char InvestUnitID[17]
    }
```

Sources: [demo/print/ctpprint/ctpprint.cpp:99-113](), [demo/print/ctpoptprint/ctpprint.cpp:89-113]()

### Order Price Types and Time Conditions

The OpenCTP platform supports various order price types and time conditions:

| Order Price Type | Description |
|------------------|-------------|
| THOST_FTDC_OPT_LimitPrice | Limit order with specified price |
| THOST_FTDC_OPT_AnyPrice | Market order at any price |

| Time Condition | Description |
|----------------|-------------|
| THOST_FTDC_TC_GFD | Good for day (valid until end of trading day) |
| THOST_FTDC_TC_IOC | Immediate or cancel (for market orders) |

Sources: [demo/print/ctpprint/ctpprint.cpp:101-105](), [demo/print/ctpoptprint/ctpprint.cpp:101-105]()

## Order Cancellation

Order cancellation allows traders to cancel pending orders that have not yet been fully executed.

### Order Cancellation Process

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant CTP as "CThostFtdcTraderApi"
    participant Broker as "Brokerage System"
    
    Client->>CTP: "OrderCancel(ExchangeID, InstrumentID, OrderSysID)"
    Note over CTP: "Prepare CThostFtdcInputOrderActionField"
    CTP->>Broker: "ReqOrderAction(&Req, 0)"
    Broker-->>CTP: "OnRspOrderAction (success/failure)"
    Broker-->>CTP: "OnRtnOrder (order status updates)"
    CTP-->>Client: "Order cancellation status"
```

Sources: [demo/print/ctpprint/ctpprint.cpp:129-145](), [demo/print/ctpoptprint/ctpprint.cpp:119-135]()

### Order Cancellation Parameters

The `OrderCancel` method requires the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| ExchangeID | const char* | Exchange identifier (e.g., "SHFE", "CFFEX") |
| InstrumentID | const char* | Instrument code (e.g., "au2406", "IF2407") |
| OrderSysID | const char* | Order system ID assigned by the exchange |

Sources: [demo/print/ctpprint/ctpprint.cpp:129-130](), [demo/print/ctpoptprint/ctpprint.cpp:119-120]()

### Order Action Field Structure

When cancelling an order, the system populates a `CThostFtdcInputOrderActionField` structure with the following key fields:

```mermaid
classDiagram
    class CThostFtdcInputOrderActionField {
        +char BrokerID[11]
        +char InvestorID[13]
        +char InstrumentID[31]
        +char ExchangeID[9]
        +char OrderSysID[21]
        +int FrontID
        +int SessionID
        +char OrderRef[13]
        +TThostFtdcActionFlagType ActionFlag
    }
```

Sources: [demo/print/ctpprint/ctpprint.cpp:131-143](), [demo/print/ctpoptprint/ctpprint.cpp:121-133]()

## Order Status Tracking

The OpenCTP platform provides several callback methods to track order status and execution.

### Order Status Callbacks

```mermaid
flowchart TD
    subgraph "Order Status Callbacks"
        A["OnRspOrderInsert"] --> B["Order insertion response"]
        C["OnRtnOrder"] --> D["Order status updates"]
        E["OnRtnTrade"] --> F["Trade execution reports"]
        G["OnErrRtnOrderInsert"] --> H["Order insertion errors"]
        I["OnRspOrderAction"] --> J["Order cancellation response"]
        K["OnErrRtnOrderAction"] --> L["Order cancellation errors"]
    end
```

Sources: [demo/print/ctpprint/ctpprint.cpp:282-509](), [demo/print/ctpoptprint/ctpprint.cpp:200-510]()

### Order Status Response Handling

The system provides the following callback methods for handling order status responses:

1. **OnRspOrderInsert**: Called when the system responds to an order insertion request
   ```cpp
   void OnRspOrderInsert(CThostFtdcInputOrderField* pInputOrder, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)
   ```

2. **OnRtnOrder**: Called when an order status changes
   ```cpp
   void OnRtnOrder(CThostFtdcOrderField* pOrder)
   ```

3. **OnRtnTrade**: Called when a trade execution occurs
   ```cpp
   void OnRtnTrade(CThostFtdcTradeField* pTrade)
   ```

4. **OnErrRtnOrderInsert**: Called when an order insertion error occurs
   ```cpp
   void OnErrRtnOrderInsert(CThostFtdcInputOrderField* pInputOrder, CThostFtdcRspInfoField* pRspInfo)
   ```

5. **OnRspOrderAction**: Called when the system responds to an order cancellation request
   ```cpp
   void OnRspOrderAction(CThostFtdcInputOrderActionField* pInputOrderAction, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)
   ```

6. **OnErrRtnOrderAction**: Called when an order cancellation error occurs
   ```cpp
   void OnErrRtnOrderAction(CThostFtdcOrderActionField* pOrderAction, CThostFtdcRspInfoField* pRspInfo)
   ```

Sources: [demo/print/ctpprint/ctpprint.cpp:282-575](), [demo/print/ctpoptprint/ctpprint.cpp:200-510]()

### Order Status Codes

The `OrderStatus` field in the `CThostFtdcOrderField` structure indicates the current status of an order:

| Status Code | Description |
|-------------|-------------|
| THOST_FTDC_OST_AllTraded | Fully executed |
| THOST_FTDC_OST_PartTradedQueueing | Partially executed, remaining quantity in queue |
| THOST_FTDC_OST_PartTradedNotQueueing | Partially executed, remaining quantity not in queue |
| THOST_FTDC_OST_NoTradeQueueing | Not executed, in queue |
| THOST_FTDC_OST_NoTradeNotQueueing | Not executed, not in queue |
| THOST_FTDC_OST_Canceled | Cancelled |
| THOST_FTDC_OST_Unknown | Unknown status |

Sources: [demo/print/ctpprint/ctpprint.cpp:467-469](), [demo/print/ctpoptprint/ctpprint.cpp:402-404]()

## Order Query Operations

The OpenCTP platform provides methods to query existing orders and trades.

### Order Query Process

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant CTP as "CThostFtdcTraderApi"
    participant Broker as "Brokerage System"
    
    Client->>CTP: "ReqQryOrder(&QryOrder, 0)"
    Note over CTP: "Prepare CThostFtdcQryOrderField"
    CTP->>Broker: "Query orders"
    Broker-->>CTP: "OnRspQryOrder (order information)"
    CTP-->>Client: "Order query results"
    
    Client->>CTP: "ReqQryTrade(&QryTrade, 0)"
    Note over CTP: "Prepare CThostFtdcQryTradeField"
    CTP->>Broker: "Query trades"
    Broker-->>CTP: "OnRspQryTrade (trade information)"
    CTP-->>Client: "Trade query results"
```

Sources: [demo/print/ctpprint/ctpprint.cpp:887-898](), [demo/print/ctpoptprint/ctpprint.cpp:664-676]()

### Order Query Response Handling

The system provides the following callback methods for handling order query responses:

1. **OnRspQryOrder**: Called when the system responds to an order query request
   ```cpp
   void OnRspQryOrder(CThostFtdcOrderField* pOrder, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)
   ```

2. **OnRspQryTrade**: Called when the system responds to a trade query request
   ```cpp
   void OnRspQryTrade(CThostFtdcTradeField* pTrade, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)
   ```

Sources: [demo/print/ctpprint/ctpprint.cpp:459-491](), [demo/print/ctpoptprint/ctpprint.cpp:395-426]()

## Error Handling

The OpenCTP platform provides comprehensive error handling for order management operations.

### Error Response Structure

Error information is provided through the `CThostFtdcRspInfoField` structure:

```mermaid
classDiagram
    class CThostFtdcRspInfoField {
        +int ErrorID
        +char ErrorMsg[81]
    }
```

Sources: [demo/print/ctpprint/ctpprint.cpp:284-287](), [demo/print/ctpoptprint/ctpprint.cpp:202-206]()

### Common Error Handling Pattern

```mermaid
flowchart TD
    A["Receive callback with CThostFtdcRspInfoField"] --> B{"Check if pRspInfo is not null"}
    B -->|Yes| C{"Check if ErrorID != 0"}
    C -->|Yes| D["Log or display error message"]
    C -->|No| E["Process successful response"]
    B -->|No| E
```

A typical error handling pattern in the OpenCTP platform:

```cpp
if (pRspInfo && pRspInfo->ErrorID != 0) {
    printf("Error: %d - %s\n", pRspInfo->ErrorID, pRspInfo->ErrorMsg);
    return;
}
// Process successful response
```

Sources: [demo/print/ctpprint/ctpprint.cpp:284-287](), [demo/print/ctpoptprint/ctpprint.cpp:202-206]()

## Integration Example

Below is a simplified example of how to use the order management functionality in the OpenCTP platform:

1. Create an instance of the `CApplication` class
2. Initialize the connection and login
3. Submit an order using `OrderInsert`
4. Track order status through callbacks
5. Cancel an order using `OrderCancel` if needed

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CApp as "CApplication"
    participant API as "CThostFtdcTraderApi"
    participant Broker as "Brokerage System"
    
    App->>CApp: "Create CApplication instance"
    App->>CApp: "Run()"
    CApp->>API: "RegisterFront(host)"
    CApp->>API: "Init()"
    API->>CApp: "OnFrontConnected()"
    CApp->>API: "ReqAuthenticate(&Req)"
    API->>CApp: "OnRspAuthenticate()"
    CApp->>API: "ReqUserLogin(&Req)"
    API->>CApp: "OnRspUserLogin()"
    CApp->>API: "ReqSettlementInfoConfirm(&SettlementInfoConfirmField)"
    
    App->>CApp: "OrderInsert('SHFE', 'au2406', THOST_FTDC_D_Buy, THOST_FTDC_OF_Open, 550.0, 3)"
    CApp->>API: "ReqOrderInsert(&Req)"
    API->>CApp: "OnRspOrderInsert()"
    API->>CApp: "OnRtnOrder()"
    
    App->>CApp: "OrderCancel('SHFE', 'au2406', 'OrderSysID')"
    CApp->>API: "ReqOrderAction(&Req)"
    API->>CApp: "OnRspOrderAction()"
    API->>CApp: "OnRtnOrder()"
```

Sources: [demo/print/ctpprint/ctpprint.cpp:958-969](), [demo/print/ctpoptprint/ctpprint.cpp:699-712]()

## Related Topics

- For authentication and connection flow, see [Authentication and Connection Flow](#8.1)
- For money transfer operations, see [Money Transfer Operations](#8.3)
- For market data and query operations, see [Market Data and Query Operations](#8.4)
- For error handling and synchronization patterns, see [Error Handling and Synchronization](#9)

---

# Page: Query Operations

# Query Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/ctpcommand/ctpcommand.py](tools/ctpcommand/ctpcommand.py)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



This document provides a comprehensive reference for all query operations available in the CTPAPI. Query operations retrieve information about instruments, accounts, positions, orders, fees, and other trading data from the server. These operations are essential for monitoring account status, analyzing trading activity, and making informed trading decisions.

For information about order placement and cancellation, see [Order Management](#7.2). For bank-futures transfer queries, see [Bank-Futures Transfer Operations](#7.4).

---

## Overview

Query operations in CTPAPI follow a request-response pattern. Applications send query requests using `ReqQry*` methods and receive results through corresponding `OnRspQry*` callback methods. All queries are asynchronous and may return multiple response packets if the result set is large.

**Sources:** [tools/ctpcommand/ctpcommand.py:38-149](), [tools/ctpoptcommand/ctpoptcommand.py:38-149]()

---

## Query Request-Response Pattern

**Query Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "CThostFtdcTraderApi"
    participant SPI as "CThostFtdcTraderSpi"
    participant Server as "Trading Server"
    
    App->>API: "ReqQryInstrument(req, 0)"
    API->>Server: "Query Request"
    Server-->>SPI: "OnRspQryInstrument(data1, NULL, 0, false)"
    SPI->>App: "Process first result"
    Server-->>SPI: "OnRspQryInstrument(data2, NULL, 0, false)"
    SPI->>App: "Process second result"
    Server-->>SPI: "OnRspQryInstrument(dataN, NULL, 0, true)"
    SPI->>App: "Process final result (bIsLast=true)"
```

**Sources:** [tools/ctpcommand/ctpcommand.py:429-470](), [tools/ctpoptcommand/ctpoptcommand.py:429-470]()

### Standard Query Pattern

All queries follow this standard pattern:

1. **Create Request Structure**: Instantiate a `CThostFtdcQry*Field` structure
2. **Populate Request Fields**: Set required filter criteria (BrokerID, InvestorID, etc.)
3. **Submit Request**: Call the appropriate `ReqQry*` method with request ID
4. **Handle Response**: Implement the corresponding `OnRspQry*` callback
5. **Check for Errors**: Verify `pRspInfo.ErrorID == 0`
6. **Process Data**: Handle the returned data structure
7. **Check Completion**: Use `bIsLast` flag to detect final response

**Sources:** [tools/ctpcommand/ctpcommand.py:38-149]()

### Response Handling

Response callbacks receive four parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `p*Field` | Structure pointer | Contains the query result data |
| `pRspInfo` | `CThostFtdcRspInfoField*` | Error information |
| `nRequestID` | `int` | Request identifier |
| `bIsLast` | `bool` | True if this is the last response packet |

**Sources:** [tools/ctpcommand/ctpcommand.py:429-431]()

---

## Market Data and Instrument Queries

### Query Instruments

Retrieves information about trading instruments (contracts).

**Request Method:** `ReqQryInstrument`

**Request Structure:** `CThostFtdcQryInstrumentField`

**Response Callback:** `OnRspQryInstrument`

**Response Structure:** `CThostFtdcInstrumentField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `ExchangeID` | string | Exchange identifier | Yes (blank for all) |
| `ProductID` | string | Product identifier | Yes (blank for all) |
| `InstrumentID` | string | Instrument identifier | Yes (blank for all) |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Contract code |
| `InstrumentName` | string | Contract name |
| `ExchangeID` | string | Exchange code |
| `ProductClass` | char | Product class (futures/options) |
| `VolumeMultiple` | int | Contract multiplier |
| `PriceTick` | double | Minimum price change |
| `OptionsType` | char | Call/Put for options |
| `StrikePrice` | double | Strike price for options |
| `ExpireDate` | string | Expiration date |
| `MinLimitOrderVolume` | int | Minimum order volume |
| `MaxLimitOrderVolume` | int | Maximum order volume |
| `IsTrading` | int | Trading status (1=trading) |

**Example Implementation:**

```python
def QryInstrument(self, exchangeid, productid, instrumentid):
    req = tdapi.CThostFtdcQryInstrumentField()
    req.ExchangeID = exchangeid
    req.ProductID = productid
    req.InstrumentID = instrumentid
    self.api.ReqQryInstrument(req, 0)
```

**Sources:** [tools/ctpcommand/ctpcommand.py:38-43](), [tools/ctpcommand/ctpcommand.py:429-470]()

### Query Exchanges

Retrieves list of available exchanges.

**Request Method:** `ReqQryExchange`

**Request Structure:** `CThostFtdcQryExchangeField`

**Response Callback:** `OnRspQryExchange`

**Response Structure:** `CThostFtdcExchangeField`

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ExchangeID` | string | Exchange identifier (e.g., "SHFE", "DCE", "CZCE") |
| `ExchangeName` | string | Exchange full name |

**Example Implementation:**

```python
def QryExchange(self):
    req = tdapi.CThostFtdcQryExchangeField()
    self.api.ReqQryExchange(req, 0)
```

**Sources:** [tools/ctpcommand/ctpcommand.py:45-47](), [tools/ctpcommand/ctpcommand.py:472-482]()

### Query Products

Retrieves information about product classes.

**Request Method:** `ReqQryProduct`

**Request Structure:** `CThostFtdcQryProductField`

**Response Callback:** `OnRspQryProduct`

**Response Structure:** `CThostFtdcProductField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `ExchangeID` | string | Exchange identifier | Yes |
| `ProductID` | string | Product identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ProductID` | string | Product code |
| `ProductName` | string | Product name |
| `ExchangeID` | string | Exchange code |
| `ProductClass` | char | Product class |
| `VolumeMultiple` | int | Contract multiplier |
| `PriceTick` | double | Minimum price change |
| `PositionType` | char | Position type (net/gross) |
| `PositionDateType` | char | Position date type |

**Sources:** [tools/ctpcommand/ctpcommand.py:49-53](), [tools/ctpcommand/ctpcommand.py:484-501]()

### Query Depth Market Data

Retrieves current market data (prices, volumes) for instruments.

**Request Method:** `ReqQryDepthMarketData`

**Request Structure:** `CThostFtdcQryDepthMarketDataField`

**Response Callback:** `OnRspQryDepthMarketData`

**Response Structure:** `CThostFtdcDepthMarketDataField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `ExchangeID` | string | Exchange identifier | Yes |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Instrument code |
| `LastPrice` | double | Last traded price |
| `Volume` | int | Total volume |
| `OpenPrice` | double | Opening price |
| `HighestPrice` | double | Highest price |
| `LowestPrice` | double | Lowest price |
| `OpenInterest` | double | Open interest |
| `UpperLimitPrice` | double | Upper price limit |
| `LowerLimitPrice` | double | Lower price limit |
| `BidPrice1` | double | Best bid price |
| `BidVolume1` | int | Best bid volume |
| `AskPrice1` | double | Best ask price |
| `AskVolume1` | int | Best ask volume |
| `UpdateTime` | string | Update time |
| `TradingDay` | string | Trading day |

**Sources:** [tools/ctpcommand/ctpcommand.py:55-59](), [tools/ctpcommand/ctpcommand.py:755-788]()

---

## Account and Position Queries

**Account & Position Query Hierarchy**

```mermaid
graph TB
    subgraph "Account Queries"
        QryInvestor["QryInvestor()<br/>Investor Information"]
        QryTradingAccount["QryTradingAccount()<br/>Account Balance & Margin"]
    end
    
    subgraph "Position Queries"
        QryPosition["QryInvestorPosition()<br/>Aggregated Positions"]
        QryPositionDetail["QryInvestorPositionDetail()<br/>Individual Position Records"]
    end
    
    subgraph "Metadata Queries"
        QryTradingCode["QryTradingCode()<br/>Exchange Trading Codes"]
    end
    
    QryInvestor --> QryTradingAccount
    QryTradingAccount --> QryPosition
    QryPosition --> QryPositionDetail
    
    style QryInvestor fill:#f9f9f9
    style QryTradingAccount fill:#f9f9f9
    style QryPosition fill:#f9f9f9
    style QryPositionDetail fill:#f9f9f9
    style QryTradingCode fill:#f9f9f9
```

**Sources:** [tools/ctpcommand/ctpcommand.py:61-143]()

### Query Investor Information

Retrieves basic investor account information.

**Request Method:** `ReqQryInvestor`

**Request Structure:** `CThostFtdcQryInvestorField`

**Response Callback:** `OnRspQryInvestor`

**Response Structure:** `CThostFtdcInvestorField`

**Key Request Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | string | Broker identifier |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InvestorID` | string | Investor account ID |
| `InvestorName` | string | Investor name |
| `Telephone` | string | Contact telephone |

**Sources:** [tools/ctpcommand/ctpcommand.py:61-64](), [tools/ctpcommand/ctpcommand.py:741-754]()

### Query Trading Account

Retrieves account balance, margin, and available funds.

**Request Method:** `ReqQryTradingAccount`

**Request Structure:** `CThostFtdcQryTradingAccountField`

**Response Callback:** `OnRspQryTradingAccount`

**Response Structure:** `CThostFtdcTradingAccountField`

**Key Request Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | string | Broker identifier |
| `InvestorID` | string | Investor account ID |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `PreBalance` | double | Previous balance |
| `Balance` | double | Current balance |
| `Available` | double | Available funds |
| `CurrMargin` | double | Current margin used |
| `PreMargin` | double | Previous margin |
| `FrozenMargin` | double | Frozen margin |
| `Commission` | double | Commission paid |
| `FrozenCommission` | double | Frozen commission |
| `CloseProfit` | double | Realized profit/loss |
| `CurrencyID` | string | Currency code (e.g., "CNY") |

**Example Implementation:**

```python
def QryAccount(self):
    req = tdapi.CThostFtdcQryTradingAccountField()
    req.BrokerID = self.broker
    req.InvestorID = self.user
    self.api.ReqQryTradingAccount(req, 0)
```

**Sources:** [tools/ctpcommand/ctpcommand.py:66-70](), [tools/ctpcommand/ctpcommand.py:718-739]()

### Query Investor Position

Retrieves aggregated position information by instrument.

**Request Method:** `ReqQryInvestorPosition`

**Request Structure:** `CThostFtdcQryInvestorPositionField`

**Response Callback:** `OnRspQryInvestorPosition`

**Response Structure:** `CThostFtdcInvestorPositionField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `InstrumentID` | string | Instrument identifier | Yes (blank for all) |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Instrument code |
| `ExchangeID` | string | Exchange code |
| `PosiDirection` | char | Position direction (Long/Short/Net) |
| `PositionDate` | char | Position date (Today/History) |
| `Position` | int | Total position volume |
| `YdPosition` | int | Yesterday's position |
| `TodayPosition` | int | Today's position |
| `HedgeFlag` | char | Hedge flag (Speculation/Arbitrage/Hedge) |
| `UseMargin` | double | Margin used |
| `PositionCost` | double | Position cost |
| `OpenCost` | double | Open cost |
| `Commission` | double | Commission |
| `CloseProfit` | double | Realized profit/loss |
| `LongFrozen` | int | Long position frozen |
| `ShortFrozen` | int | Short position frozen |
| `SettlementPrice` | double | Settlement price |

**Sources:** [tools/ctpcommand/ctpcommand.py:72-77](), [tools/ctpcommand/ctpcommand.py:574-604]()

### Query Investor Position Detail

Retrieves individual position records (trade-by-trade detail).

**Request Method:** `ReqQryInvestorPositionDetail`

**Request Structure:** `CThostFtdcQryInvestorPositionDetailField`

**Response Callback:** `OnRspQryInvestorPositionDetail`

**Response Structure:** `CThostFtdcInvestorPositionDetailField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Instrument code |
| `Direction` | char | Trade direction (Buy/Sell) |
| `HedgeFlag` | char | Hedge flag |
| `Volume` | int | Position volume |
| `OpenPrice` | double | Open price |
| `Margin` | double | Margin for this position |
| `CloseVolume` | int | Closed volume |
| `CloseAmount` | double | Close amount |
| `OpenDate` | string | Open date |
| `TradingDay` | string | Trading day |

**Sources:** [tools/ctpcommand/ctpcommand.py:79-84](), [tools/ctpcommand/ctpcommand.py:606-627]()

### Query Trading Code

Retrieves exchange-specific trading codes for the investor.

**Request Method:** `ReqQryTradingCode`

**Request Structure:** `CThostFtdcQryTradingCodeField`

**Response Callback:** `OnRspQryTradingCode`

**Response Structure:** `CThostFtdcTradingCodeField`

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `BrokerID` | string | Broker identifier |
| `InvestorID` | string | Investor account ID |
| `ExchangeID` | string | Exchange identifier |
| `ClientID` | string | Client ID on the exchange |

**Sources:** [tools/ctpcommand/ctpcommand.py:140-142](), [tools/ctpcommand/ctpcommand.py:873-885]()

---

## Order and Trade Queries

**Order & Trade Query Flow**

```mermaid
graph LR
    subgraph "Order Queries"
        QryOrder["ReqQryOrder()<br/>Query Orders"]
        OnRspQryOrder["OnRspQryOrder()<br/>CThostFtdcOrderField"]
    end
    
    subgraph "Trade Queries"
        QryTrade["ReqQryTrade()<br/>Query Trades"]
        OnRspQryTrade["OnRspQryTrade()<br/>CThostFtdcTradeField"]
    end
    
    QryOrder --> OnRspQryOrder
    QryTrade --> OnRspQryTrade
    
    OnRspQryOrder -.->|"Cross-reference<br/>OrderRef, OrderSysID"| OnRspQryTrade
    
    style QryOrder fill:#f9f9f9
    style OnRspQryOrder fill:#f9f9f9
    style QryTrade fill:#f9f9f9
    style OnRspQryTrade fill:#f9f9f9
```

**Sources:** [tools/ctpcommand/ctpcommand.py:86-98]()

### Query Orders

Retrieves order information (submitted, working, completed, cancelled).

**Request Method:** `ReqQryOrder`

**Request Structure:** `CThostFtdcQryOrderField`

**Response Callback:** `OnRspQryOrder`

**Response Structure:** `CThostFtdcOrderField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Instrument code |
| `ExchangeID` | string | Exchange code |
| `OrderRef` | string | Order reference |
| `OrderSysID` | string | Exchange order system ID |
| `OrderStatus` | char | Order status |
| `OrderSubmitStatus` | char | Submit status |
| `Direction` | char | Buy/Sell direction |
| `CombOffsetFlag` | string | Open/Close flag |
| `OrderPriceType` | char | Price type (Limit/Market) |
| `LimitPrice` | double | Limit price |
| `VolumeTotalOriginal` | int | Original order volume |
| `VolumeTotal` | int | Remaining volume |
| `VolumeTraded` | int | Traded volume |
| `FrontID` | int | Front-end ID |
| `SessionID` | int | Session ID |
| `InsertDate` | string | Insert date |
| `InsertTime` | string | Insert time |
| `UpdateTime` | string | Update time |
| `CancelTime` | string | Cancel time |
| `StatusMsg` | string | Status message |

**Sources:** [tools/ctpcommand/ctpcommand.py:86-91](), [tools/ctpcommand/ctpcommand.py:629-683]()

### Query Trades

Retrieves executed trade records.

**Request Method:** `ReqQryTrade`

**Request Structure:** `CThostFtdcQryTradeField`

**Response Callback:** `OnRspQryTrade`

**Response Structure:** `CThostFtdcTradeField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Instrument code |
| `ExchangeID` | string | Exchange code |
| `TradeID` | string | Trade ID |
| `OrderRef` | string | Order reference |
| `OrderSysID` | string | Exchange order system ID |
| `Direction` | char | Buy/Sell direction |
| `OffsetFlag` | char | Open/Close flag |
| `HedgeFlag` | char | Hedge flag |
| `Price` | double | Trade price |
| `Volume` | int | Trade volume |
| `TradeDate` | string | Trade date |
| `TradeTime` | string | Trade time |
| `TradingDay` | string | Trading day |

**Sources:** [tools/ctpcommand/ctpcommand.py:93-98](), [tools/ctpcommand/ctpcommand.py:685-716]()

---

## Fee and Margin Rate Queries

**Fee & Margin Query Matrix**

```mermaid
graph TB
    subgraph "Instrument-Level Queries"
        QryCommRate["ReqQryInstrumentCommissionRate()<br/>Commission Rates"]
        QryMarginRate["ReqQryInstrumentMarginRate()<br/>Margin Rates"]
        QryOrderCommRate["ReqQryInstrumentOrderCommRate()<br/>Order Commission Rates"]
    end
    
    subgraph "Options-Specific Queries"
        QryOptCommRate["ReqQryOptionInstrCommRate()<br/>Option Commission Rates"]
        QryOptTradeCost["ReqQryOptionInstrTradeCost()<br/>Option Trade Costs"]
    end
    
    QryCommRate -.->|"Regular Instruments"| Trading["Trading Activity"]
    QryMarginRate -.->|"Regular Instruments"| Trading
    QryOrderCommRate -.->|"Regular Instruments"| Trading
    
    QryOptCommRate -.->|"Options Only"| OptTrading["Options Trading"]
    QryOptTradeCost -.->|"Options Only"| OptTrading
    
    style QryCommRate fill:#f9f9f9
    style QryMarginRate fill:#f9f9f9
    style QryOrderCommRate fill:#f9f9f9
    style QryOptCommRate fill:#f9f9f9
    style QryOptTradeCost fill:#f9f9f9
```

**Sources:** [tools/ctpcommand/ctpcommand.py:100-138]()

### Query Instrument Commission Rate

Retrieves commission rates for trading an instrument.

**Request Method:** `ReqQryInstrumentCommissionRate`

**Request Structure:** `CThostFtdcQryInstrumentCommissionRateField`

**Response Callback:** `OnRspQryInstrumentCommissionRate`

**Response Structure:** `CThostFtdcInstrumentCommissionRateField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `ExchangeID` | string | Exchange identifier | Yes |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ExchangeID` | string | Exchange code |
| `InstrumentID` | string | Instrument code |
| `InvestorRange` | char | Investor range |
| `InvestorID` | string | Investor ID |
| `OpenRatioByMoney` | double | Open commission by money (%) |
| `OpenRatioByVolume` | double | Open commission by volume (per lot) |
| `CloseRatioByMoney` | double | Close commission by money (%) |
| `CloseRatioByVolume` | double | Close commission by volume (per lot) |
| `CloseTodayRatioByMoney` | double | Close-today commission by money (%) |
| `CloseTodayRatioByVolume` | double | Close-today commission by volume (per lot) |

**Sources:** [tools/ctpcommand/ctpcommand.py:100-106](), [tools/ctpcommand/ctpcommand.py:790-809]()

### Query Instrument Margin Rate

Retrieves margin rates for holding positions in an instrument.

**Request Method:** `ReqQryInstrumentMarginRate`

**Request Structure:** `CThostFtdcQryInstrumentMarginRateField`

**Response Callback:** `OnRspQryInstrumentMarginRate`

**Response Structure:** `CThostFtdcInstrumentMarginRateField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `ExchangeID` | string | Exchange identifier | Yes |
| `InstrumentID` | string | Instrument identifier | Yes |
| `HedgeFlag` | char | Hedge flag (1=Speculation, 2=Arbitrage, 3=Hedge, 4=Market Maker) | No |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ExchangeID` | string | Exchange code |
| `InstrumentID` | string | Instrument code |
| `InvestorRange` | char | Investor range |
| `InvestorID` | string | Investor ID |
| `HedgeFlag` | char | Hedge flag |
| `LongMarginRatioByMoney` | double | Long margin by money (%) |
| `LongMarginRatioByVolume` | double | Long margin by volume (per lot) |
| `ShortMarginRatioByMoney` | double | Short margin by money (%) |
| `ShortMarginRatioByVolume` | double | Short margin by volume (per lot) |
| `IsRelative` | int | Is relative margin |

**Sources:** [tools/ctpcommand/ctpcommand.py:108-115](), [tools/ctpcommand/ctpcommand.py:811-830]()

### Query Instrument Order Commission Rate

Retrieves commission rates for order actions (not related to trades).

**Request Method:** `ReqQryInstrumentOrderCommRate`

**Request Structure:** `CThostFtdcQryInstrumentOrderCommRateField`

**Response Callback:** `OnRspQryInstrumentOrderCommRate`

**Response Structure:** `CThostFtdcInstrumentOrderCommRateField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ExchangeID` | string | Exchange code |
| `InstrumentID` | string | Instrument code |
| `InvestorRange` | char | Investor range |
| `HedgeFlag` | char | Hedge flag |
| `OrderCommByVolume` | double | Order commission by volume |
| `OrderActionCommByVolume` | double | Order action commission by volume |

**Sources:** [tools/ctpcommand/ctpcommand.py:117-122](), [tools/ctpcommand/ctpcommand.py:832-848]()

### Query Option Instrument Commission Rate

Retrieves commission rates specifically for options trading.

**Request Method:** `ReqQryOptionInstrCommRate`

**Request Structure:** `CThostFtdcQryOptionInstrCommRateField`

**Response Callback:** `OnRspQryOptionInstrCommRate`

**Response Structure:** `CThostFtdcOptionInstrCommRateField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `ExchangeID` | string | Exchange identifier | Yes |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ExchangeID` | string | Exchange code |
| `InstrumentID` | string | Option instrument code |
| `OpenRatioByMoney` | double | Open commission by money (%) |
| `OpenRatioByVolume` | double | Open commission by volume |
| `CloseRatioByMoney` | double | Close commission by money (%) |
| `CloseRatioByVolume` | double | Close commission by volume |
| `CloseTodayRatioByMoney` | double | Close-today commission by money (%) |
| `CloseTodayRatioByVolume` | double | Close-today commission by volume |
| `StrikeRatioByMoney` | double | Exercise commission by money (%) |
| `StrikeRatioByVolume` | double | Exercise commission by volume |

**Sources:** [tools/ctpcommand/ctpcommand.py:124-130](), [tools/ctpcommand/ctpcommand.py:850-871]()

### Query Option Instrument Trade Cost

Retrieves margin and royalty costs for options positions.

**Request Method:** `ReqQryOptionInstrTradeCost`

**Request Structure:** `CThostFtdcQryOptionInstrTradeCostField`

**Response Callback:** `OnRspQryOptionInstrTradeCost`

**Response Structure:** `CThostFtdcOptionInstrTradeCostField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `ExchangeID` | string | Exchange identifier | Yes |
| `InstrumentID` | string | Instrument identifier | Yes |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `InstrumentID` | string | Option instrument code |
| `ExchangeID` | string | Exchange code |
| `HedgeFlag` | char | Hedge flag |
| `FixedMargin` | double | Fixed margin |
| `MiniMargin` | double | Minimum margin |
| `Royalty` | double | Option premium (royalty) |
| `ExchFixedMargin` | double | Exchange fixed margin |
| `ExchMiniMargin` | double | Exchange minimum margin |

**Sources:** [tools/ctpcommand/ctpcommand.py:132-138](), [tools/ctpcommand/ctpcommand.py:906-927]()

---

## Settlement and Metadata Queries

### Query Settlement Information

Retrieves settlement documents for a specific trading day.

**Request Method:** `ReqQrySettlementInfo`

**Request Structure:** `CThostFtdcQrySettlementInfoField`

**Response Callback:** `OnRspQrySettlementInfo`

**Response Structure:** `CThostFtdcSettlementInfoField`

**Key Request Fields:**

| Field | Type | Description | Optional |
|-------|------|-------------|----------|
| `BrokerID` | string | Broker identifier | No |
| `InvestorID` | string | Investor account ID | No |
| `TradingDay` | string | Trading day (format: YYYYMMDD) | Yes (blank for latest) |

**Key Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `TradingDay` | string | Trading day |
| `InvestorID` | string | Investor ID |
| `CurrencyID` | string | Currency code |
| `Content` | string | Settlement document content (multi-line text) |

**Note:** The `Content` field contains a formatted text document that includes:
- Account summary (balance, margin, profit/loss)
- Position summary
- Trade details
- Commission and fees

For parsing settlement documents, see [Settlement Parser Demo](#8.1).

**Sources:** [tools/ctpcommand/ctpcommand.py:144-149](), [tools/ctpcommand/ctpcommand.py:886-894]()

---

## Query Patterns and Best Practices

### Filtering Queries

Most query methods accept optional filter parameters. When a filter field is left blank (empty string), the query returns all matching records.

**Common Filter Patterns:**

```python
# Query all instruments
QryInstrument("", "", "")

# Query specific exchange
QryInstrument("SHFE", "", "")

# Query specific product
QryInstrument("SHFE", "cu", "")

# Query specific instrument
QryInstrument("SHFE", "cu", "cu2501")
```

**Sources:** [tools/ctpcommand/ctpcommand.py:1293-1297]()

### Handling Multiple Responses

When a query returns many records, the server sends them in multiple packets. Always check the `bIsLast` parameter to determine when all data has been received.

**Response Aggregation Pattern:**

```python
def OnRspQryInstrument(self, pInstrument, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Query failed: {pRspInfo.ErrorMsg}")
        return
    
    if pInstrument is not None:
        # Process this instrument record
        process_instrument(pInstrument)
    
    if bIsLast:
        # All records received, finalize processing
        print("Query completed.")
        finalize_results()
```

**Sources:** [tools/ctpcommand/ctpcommand.py:429-470]()

### Error Handling

Always check `pRspInfo.ErrorID` before processing query results.

**Error Check Pattern:**

```python
def OnRspQryPosition(self, pPosition, pRspInfo, nRequestID, bIsLast):
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Error {pRspInfo.ErrorID}: {pRspInfo.ErrorMsg}")
        return
    
    # Safe to process data here
    if pPosition is not None:
        process_position(pPosition)
```

**Sources:** [tools/ctpcommand/ctpcommand.py:574-578]()

### Query Rate Limiting

Some trading servers impose rate limits on query operations. Implement appropriate delays between queries:

- Wait 1-2 seconds between different query types
- Use a semaphore or queue to serialize queries
- Monitor error responses for rate limiting indicators

**Sources:** Based on common CTPAPI usage patterns

### Request ID Management

The `nRequestID` parameter in requests can be used to correlate responses, though it is often set to 0 in simple applications. For complex scenarios with concurrent queries, use unique request IDs.

**Sources:** [tools/ctpcommand/ctpcommand.py:43]()

---

## Complete Query Operation Reference

| Query Operation | Request Method | Request Structure | Response Callback | Response Structure |
|----------------|----------------|-------------------|-------------------|-------------------|
| Instruments | `ReqQryInstrument` | `CThostFtdcQryInstrumentField` | `OnRspQryInstrument` | `CThostFtdcInstrumentField` |
| Exchanges | `ReqQryExchange` | `CThostFtdcQryExchangeField` | `OnRspQryExchange` | `CThostFtdcExchangeField` |
| Products | `ReqQryProduct` | `CThostFtdcQryProductField` | `OnRspQryProduct` | `CThostFtdcProductField` |
| Market Data | `ReqQryDepthMarketData` | `CThostFtdcQryDepthMarketDataField` | `OnRspQryDepthMarketData` | `CThostFtdcDepthMarketDataField` |
| Investor Info | `ReqQryInvestor` | `CThostFtdcQryInvestorField` | `OnRspQryInvestor` | `CThostFtdcInvestorField` |
| Trading Account | `ReqQryTradingAccount` | `CThostFtdcQryTradingAccountField` | `OnRspQryTradingAccount` | `CThostFtdcTradingAccountField` |
| Positions | `ReqQryInvestorPosition` | `CThostFtdcQryInvestorPositionField` | `OnRspQryInvestorPosition` | `CThostFtdcInvestorPositionField` |
| Position Details | `ReqQryInvestorPositionDetail` | `CThostFtdcQryInvestorPositionDetailField` | `OnRspQryInvestorPositionDetail` | `CThostFtdcInvestorPositionDetailField` |
| Orders | `ReqQryOrder` | `CThostFtdcQryOrderField` | `OnRspQryOrder` | `CThostFtdcOrderField` |
| Trades | `ReqQryTrade` | `CThostFtdcQryTradeField` | `OnRspQryTrade` | `CThostFtdcTradeField` |
| Commission Rate | `ReqQryInstrumentCommissionRate` | `CThostFtdcQryInstrumentCommissionRateField` | `OnRspQryInstrumentCommissionRate` | `CThostFtdcInstrumentCommissionRateField` |
| Margin Rate | `ReqQryInstrumentMarginRate` | `CThostFtdcQryInstrumentMarginRateField` | `OnRspQryInstrumentMarginRate` | `CThostFtdcInstrumentMarginRateField` |
| Order Comm Rate | `ReqQryInstrumentOrderCommRate` | `CThostFtdcQryInstrumentOrderCommRateField` | `OnRspQryInstrumentOrderCommRate` | `CThostFtdcInstrumentOrderCommRateField` |
| Option Comm Rate | `ReqQryOptionInstrCommRate` | `CThostFtdcQryOptionInstrCommRateField` | `OnRspQryOptionInstrCommRate` | `CThostFtdcOptionInstrCommRateField` |
| Option Trade Cost | `ReqQryOptionInstrTradeCost` | `CThostFtdcQryOptionInstrTradeCostField` | `OnRspQryOptionInstrTradeCost` | `CThostFtdcOptionInstrTradeCostField` |
| Trading Code | `ReqQryTradingCode` | `CThostFtdcQryTradingCodeField` | `OnRspQryTradingCode` | `CThostFtdcTradingCodeField` |
| Settlement Info | `ReqQrySettlementInfo` | `CThostFtdcQrySettlementInfoField` | `OnRspQrySettlementInfo` | `CThostFtdcSettlementInfoField` |

**Sources:** [tools/ctpcommand/ctpcommand.py:38-149](), [tools/ctpoptcommand/ctpoptcommand.py:38-149]()

---

## Interactive Testing with ctpcommand

The `ctpcommand` and `ctpoptcommand` tools provide interactive command-line interfaces for testing query operations. These tools demonstrate practical usage of all query methods.

**Available Commands:**

```
1: query instrument
2: query exchange
3: query product
4: query price
5: query account
6: query position
7: query position detail
8: query order
9: query trade
10: query CommissionRate
11: query MarginRate
12: query OrderCommRate
13: query OptionInstrCommRate
14: query OptionInstrTradeCost
15: query investor
16: query tradingcode
17: query settlement
```

**Example Usage:**

```bash
# For futures trading
python ctpcommand.py tcp://180.168.146.187:10130 9999 000001 888888 simnow_client_test 0000000000000000

# For stock options
python ctpoptcommand.py tcp://114.94.59.94:46666 8200 xxxxxx 888888 openctp_ticktrader_1.0.0 V2B1CUV2C9RGF1SE
```

For more details on these tools, see [Interactive CLI Tools](#5.1).

**Sources:** [tools/ctpcommand/README.md:1-51](), [tools/ctpoptcommand/README.md:1-51](), [tools/ctpcommand/ctpcommand.py:1180-1211]()

---

# Page: Bank-Futures Transfer Operations

# Bank-Futures Transfer Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)
- [tools/ctpoptcommand/README.md](tools/ctpoptcommand/README.md)
- [tools/ctpoptcommand/ctpoptcommand.py](tools/ctpoptcommand/ctpoptcommand.py)

</details>



## Purpose and Scope

This document describes the bank-futures transfer system in the CTPAPI, which enables electronic fund transfers between bank accounts and futures trading accounts. The system implements China's unified bank-futures transfer protocol, allowing investors to move capital between their linked bank accounts and futures accounts for trading operations.

For general trading operations such as order management, see [Order Management](#7.2). For query operations on positions and accounts, see [Query Operations](#7.3).

**Sources:** [tools/ctpoptcommand/README.md:1-51](), [tools/ctpoptcommand/ctpoptcommand.py:1-50]()

---

## System Overview

The bank-futures transfer system consists of three main operation types:

| Operation Type | Purpose | Key Functions |
|---------------|---------|---------------|
| **Registration Queries** | Verify bank-futures relationship setup | `ReqQryAccountregister`, `ReqQryContractBank` |
| **Transfer Operations** | Move funds between bank and futures | `ReqFromBankToFutureByFuture`, `ReqFromFutureToBankByFuture` |
| **Balance Queries** | Check bank account balance | `ReqQueryBankAccountMoneyByFuture` |
| **History Queries** | Review past transfer records | `ReqQryTransferSerial` |

All operations require prior registration of the bank-futures relationship, which is typically completed through the broker's administrative systems.

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:198-268]()

---

## Bank-Futures Transfer Architecture

```mermaid
graph TB
    subgraph "Client Application"
        APP["Trading Application<br/>(CTPCommand)"]
        CACHE["Accountregister Cache<br/>Line 26"]
    end
    
    subgraph "CTPAPI Interface"
        TRADER_API["CThostFtdcTraderApi"]
        TRADER_SPI["CThostFtdcTraderSpi"]
    end
    
    subgraph "Request Functions"
        QRY_CONTRACT["ReqQryContractBank()<br/>Line 198-200"]
        QRY_REGISTER["ReqQryAccountregister()<br/>Line 206-208"]
        QRY_SERIAL["ReqQryTransferSerial()<br/>Line 202-204"]
        BANK_TO_FUTURE["ReqFromBankToFutureByFuture()<br/>Line 230-248"]
        FUTURE_TO_BANK["ReqFromFutureToBankByFuture()<br/>Line 250-268"]
        QRY_BALANCE["ReqQueryBankAccountMoneyByFuture()<br/>Line 210-228"]
    end
    
    subgraph "Response Callbacks"
        RSP_CONTRACT["OnRspQryContractBank<br/>Line 986-998"]
        RSP_REGISTER["OnRspQryAccountregister<br/>Line 950-984"]
        RSP_SERIAL["OnRspQryTransferSerial<br/>Line 929-948"]
        RSP_B2F["OnRspFromBankToFutureByFuture<br/>Line 1119-1138"]
        RSP_F2B["OnRspFromFutureToBankByFuture<br/>Line 1140-1159"]
        RSP_BALANCE["OnRspQueryBankAccountMoneyByFuture<br/>Line 1161-1178"]
    end
    
    subgraph "Notification Callbacks"
        RTN_B2F_BANK["OnRtnFromBankToFutureByBank<br/>Line 1000-1013"]
        RTN_F2B_BANK["OnRtnFromFutureToBankByBank<br/>Line 1015-1028"]
        RTN_B2F_FUTURE["OnRtnFromBankToFutureByFuture<br/>Line 1038-1051"]
        RTN_F2B_FUTURE["OnRtnFromFutureToBankByFuture<br/>Line 1053-1066"]
        RTN_BALANCE["OnRtnQueryBankBalanceByFuture<br/>Line 1076-1089"]
    end
    
    subgraph "Error Callbacks"
        ERR_B2F["OnErrRtnBankToFutureByFuture<br/>Line 1091-1093"]
        ERR_F2B["OnErrRtnFutureToBankByFuture<br/>Line 1095-1097"]
        ERR_BALANCE["OnErrRtnQueryBankBalanceByFuture<br/>Line 1107-1109"]
    end
    
    APP --> CACHE
    APP --> QRY_CONTRACT
    APP --> QRY_REGISTER
    APP --> QRY_SERIAL
    APP --> BANK_TO_FUTURE
    APP --> FUTURE_TO_BANK
    APP --> QRY_BALANCE
    
    QRY_CONTRACT --> TRADER_API
    QRY_REGISTER --> TRADER_API
    QRY_SERIAL --> TRADER_API
    BANK_TO_FUTURE --> TRADER_API
    FUTURE_TO_BANK --> TRADER_API
    QRY_BALANCE --> TRADER_API
    
    TRADER_API -.->|Response| TRADER_SPI
    
    TRADER_SPI --> RSP_CONTRACT
    TRADER_SPI --> RSP_REGISTER
    TRADER_SPI --> RSP_SERIAL
    TRADER_SPI --> RSP_B2F
    TRADER_SPI --> RSP_F2B
    TRADER_SPI --> RSP_BALANCE
    
    TRADER_SPI --> RTN_B2F_BANK
    TRADER_SPI --> RTN_F2B_BANK
    TRADER_SPI --> RTN_B2F_FUTURE
    TRADER_SPI --> RTN_F2B_FUTURE
    TRADER_SPI --> RTN_BALANCE
    
    TRADER_SPI --> ERR_B2F
    TRADER_SPI --> ERR_F2B
    TRADER_SPI --> ERR_BALANCE
    
    RSP_REGISTER -.->|Populates| CACHE
    CACHE -.->|Used by| BANK_TO_FUTURE
    CACHE -.->|Used by| FUTURE_TO_BANK
    CACHE -.->|Used by| QRY_BALANCE
```

**Bank-Futures Transfer System Architecture**

This diagram illustrates the complete flow of bank-futures transfer operations. The system requires querying and caching account registration data before performing transfers, as transfer requests need multiple fields from the registration record.

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:13-268](), [tools/ctpoptcommand/ctpoptcommand.py:950-1178]()

---

## Prerequisites: Account Registration

Before performing any transfer operations, the bank-futures relationship must be established and verified. This involves two key queries:

### Query Contract Banks

Contract banks are financial institutions that have signed agreements with the futures company to provide bank-futures transfer services.

```python
# Implementation in CTPCommand class
def QryContractBank(self):
    req = tdapi.CThostFtdcQryContractBankField()
    self.api.ReqQryContractBank(req, 0)
```

The response returns a list of available contract banks through `OnRspQryContractBank`, providing:
- `BankID` - Bank identifier code
- `BankBrchID` - Bank branch code  
- `BankName` - Bank display name

### Query Account Registration

Account registration verifies the linked relationship between the investor's bank account and futures account. This query is **critical** because its response data is cached and used for all subsequent transfer operations.

```python
# Query account registration - Line 206-208
def QryAccountRegister(self):
    req = tdapi.CThostFtdcQryAccountregisterField()
    self.api.ReqQryAccountregister(req, 0)
```

The response handler caches the registration data in `self.Accountregister`:

| Field | Description | Used In |
|-------|-------------|---------|
| `AccountID` | Futures account ID | All transfers |
| `BankID` | Bank identifier | All transfers |
| `BankBranchID` | Bank branch code | All transfers |
| `BankAccount` | Bank account number | All transfers |
| `BankAccType` | Bank account type | All transfers |
| `BrokerID` | Broker code | All transfers |
| `BrokerBranchID` | Broker branch code | All transfers |
| `IdCardType` | ID card type | All transfers |
| `IdentifiedCardNo` | ID card number | All transfers |
| `CurrencyID` | Currency code (CNY, USD, etc.) | All transfers |
| `CustType` | Customer type | All transfers |

**Important:** The cached `Accountregister` object must be populated before calling any transfer functions, as verified by the check at line 211-212:

```python
if self.Accountregister.AccountID == "":
    print("please Query AccountRegister first.")
    return
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:198-208](), [tools/ctpoptcommand/ctpoptcommand.py:950-984]()

---

## Transfer Operations

### Bank to Futures Transfer (Deposit)

Transfers funds from the linked bank account to the futures trading account. This operation uses trade code `202001`.

```python
# MoneyTransferToCTP implementation - Line 230-248
def MoneyTransferToCTP(self, Amount, Password):
    req = tdapi.CThostFtdcReqTransferField()
    req.TradeCode = "202001"  # Bank to Futures
    req.AccountID = self.Accountregister.AccountID
    req.BankID = self.Accountregister.BankID
    req.BankBranchID = self.Accountregister.BankBranchID
    req.BankAccount = self.Accountregister.BankAccount
    req.BankAccType = self.Accountregister.BankAccType
    req.BrokerID = self.Accountregister.BrokerID
    req.BrokerBranchID = self.Accountregister.BrokerBranchID
    req.IdCardType = self.Accountregister.IdCardType
    req.IdentifiedCardNo = self.Accountregister.IdentifiedCardNo
    req.CustType = self.Accountregister.CustType
    req.VerifyCertNoFlag = tdapi.THOST_FTDC_YNI_No
    req.SecuPwdFlag = tdapi.THOST_FTDC_BPWDF_BlankCheck
    req.TradeAmount = Amount  # Transfer amount
    req.CurrencyID = self.Accountregister.CurrencyID
    req.Password = Password  # Bank account password
    self.api.ReqFromBankToFutureByFuture(req, 0)
```

**Key Parameters:**
- `TradeAmount` - Amount to transfer (in currency units)
- `Password` - Bank account password for authentication
- `VerifyCertNoFlag` - Certificate verification flag (typically No)
- `SecuPwdFlag` - Security password flag (typically BlankCheck)

### Futures to Bank Transfer (Withdrawal)

Transfers funds from the futures trading account back to the linked bank account. This operation uses trade code `202002`.

```python
# MoneyTransferToBank implementation - Line 250-268
def MoneyTransferToBank(self, Amount, Password):
    req = tdapi.CThostFtdcReqTransferField()
    req.TradeCode = "202002"  # Futures to Bank
    req.AccountID = self.Accountregister.AccountID
    req.BankID = self.Accountregister.BankID
    req.BankBranchID = self.Accountregister.BankBranchID
    req.BankAccount = self.Accountregister.BankAccount
    req.BankAccType = self.Accountregister.BankAccType
    req.BrokerID = self.Accountregister.BrokerID
    req.BrokerBranchID = self.Accountregister.BrokerBranchID
    req.IdCardType = self.Accountregister.IdCardType
    req.IdentifiedCardNo = self.Accountregister.IdentifiedCardNo
    req.CustType = self.Accountregister.CustType
    req.VerifyCertNoFlag = tdapi.THOST_FTDC_YNI_No
    req.SecuPwdFlag = tdapi.THOST_FTDC_BPWDF_BlankCheck
    req.TradeAmount = Amount  # Transfer amount
    req.CurrencyID = self.Accountregister.CurrencyID
    req.Password = Password  # Bank account password
    self.api.ReqFromFutureToBankByFuture(req, 0)
```

The parameters are identical to bank-to-futures transfers, with only the `TradeCode` differing.

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:230-268]()

---

## Trade Codes Reference

Bank-futures transfer operations use specific trade codes defined in the FTD protocol:

| Trade Code | Operation | Description |
|------------|-----------|-------------|
| `202001` | Bank to Futures | Deposit funds from bank to futures account |
| `202002` | Futures to Bank | Withdraw funds from futures to bank account |
| `204002` | Query Bank Balance | Check available balance in bank account |
| `204999` | Query Transfer Detail | Retrieve historical transfer records |

These codes correspond to the FTD protocol packages defined in the XML:

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:552-572](), [tools/ctpoptcommand/ctpoptcommand.py:216](), [tools/ctpoptcommand/ctpoptcommand.py:232](), [tools/ctpoptcommand/ctpoptcommand.py:252]()

---

## Query Bank Balance

Query the available balance in the linked bank account. This operation uses trade code `204002`.

```python
# QueryBankAccount implementation - Line 210-228
def QueryBankAccount(self, Password):
    if self.Accountregister.AccountID == "":
        print("please Query AccountRegister first.")
        return
    
    req = tdapi.CThostFtdcReqQueryAccountField()
    req.TradeCode = "204002"
    req.AccountID = self.Accountregister.AccountID
    req.BankID = self.Accountregister.BankID
    req.BankBranchID = self.Accountregister.BankBranchID
    req.BankAccount = self.Accountregister.BankAccount
    req.BankAccType = self.Accountregister.BankAccType
    req.BrokerID = self.Accountregister.BrokerID
    req.BrokerBranchID = self.Accountregister.BrokerBranchID
    req.IdCardType = self.Accountregister.IdCardType
    req.IdentifiedCardNo = self.Accountregister.IdentifiedCardNo
    req.CurrencyID = self.Accountregister.CurrencyID
    req.Password = Password
    self.api.ReqQueryBankAccountMoneyByFuture(req, 0)
```

The response provides bank account balance information through `OnRspQueryBankAccountMoneyByFuture` and/or `OnRtnQueryBankBalanceByFuture`:
- `TradeCode` - Confirmation of trade code (204002)
- `BankFetchAmount` - Available balance that can be transferred
- `PlateSerial` - Transaction serial number
- `ErrorMsg` - Error message if operation failed

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:210-228](), [tools/ctpoptcommand/ctpoptcommand.py:1076-1089](), [tools/ctpoptcommand/ctpoptcommand.py:1161-1178]()

---

## Query Transfer History

Retrieve historical transfer records between bank and futures accounts.

```python
# QryTransferSerial implementation - Line 202-204
def QryTransferSerial(self):
    req = tdapi.CThostFtdcQryTransferSerialField()
    self.api.ReqQryTransferSerial(req, 0)
```

The response handler `OnRspQryTransferSerial` returns transfer records with the following fields:

| Field | Description |
|-------|-------------|
| `TradeCode` | Transfer type (202001 or 202002) |
| `AccountID` | Futures account ID |
| `BankID` | Bank identifier |
| `BankAccount` | Bank account number |
| `CurrencyID` | Currency code |
| `TradeAmount` | Transfer amount |
| `PlateSerial` | Platform serial number |
| `TradeDate` | Transfer date (YYYYMMDD) |
| `TradeTime` | Transfer time (HHMMSS) |
| `ErrorMsg` | Error message if transfer failed |

Multiple records may be returned if the query spans multiple transfers.

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:202-204](), [tools/ctpoptcommand/ctpoptcommand.py:929-948]()

---

## Multi-Path Callback Handling

A unique characteristic of bank-futures transfer operations is the **multi-path callback mechanism**. A single transfer request can trigger up to **three separate callbacks**:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "TraderApi"
    participant Bank as "Bank System"
    participant CTP as "CTP System"
    
    Note over App,CTP: Bank to Futures Transfer (202001)
    
    App->>API: ReqFromBankToFutureByFuture(req)
    API->>CTP: Forward request to CTP
    CTP->>Bank: Forward request to Bank
    
    Note over Bank: Bank processes transfer
    
    Bank-->>CTP: Transfer completed by bank
    CTP-->>API: OnRtnFromBankToFutureByBank
    API-->>App: Bank notification callback
    
    Note over CTP: CTP processes transfer
    
    CTP-->>API: OnRtnFromBankToFutureByFuture
    API-->>App: Futures notification callback
    
    CTP-->>API: OnRspFromBankToFutureByFuture
    API-->>App: Response callback
    
    Note over App: Application receives 3 callbacks:<br/>1. OnRtnFromBankToFutureByBank<br/>2. OnRtnFromBankToFutureByFuture<br/>3. OnRspFromBankToFutureByFuture
```

**Multi-Path Transfer Callback Flow**

### Callback Types

For **Bank to Futures** transfers (deposit):

| Callback | Purpose | Initiated By |
|----------|---------|--------------|
| `OnRspFromBankToFutureByFuture` | Immediate response to request | Futures system (synchronous) |
| `OnRtnFromBankToFutureByBank` | Notification from bank system | Bank system (asynchronous) |
| `OnRtnFromBankToFutureByFuture` | Notification from futures system | Futures system (asynchronous) |
| `OnErrRtnBankToFutureByFuture` | Error notification | Futures system (on failure) |

For **Futures to Bank** transfers (withdrawal):

| Callback | Purpose | Initiated By |
|----------|---------|--------------|
| `OnRspFromFutureToBankByFuture` | Immediate response to request | Futures system (synchronous) |
| `OnRtnFromFutureToBankByBank` | Notification from bank system | Bank system (asynchronous) |
| `OnRtnFromFutureToBankByFuture` | Notification from futures system | Futures system (asynchronous) |
| `OnErrRtnFutureToBankByFuture` | Error notification | Futures system (on failure) |

### Implementation Pattern

All callbacks receive similar data structures with transfer details:

```python
# Example: OnRtnFromBankToFutureByFuture - Line 1038-1051
def OnRtnFromBankToFutureByFuture(self, pRspTransfer: "CThostFtdcRspTransferField") -> "void":
    print(f"OnRtnFromBankToFutureByFuture:"
          f"TradeCode={pRspTransfer.TradeCode} "
          f"AccountID={pRspTransfer.AccountID} "
          f"BankID={pRspTransfer.BankID} "
          f"BankAccount={pRspTransfer.BankAccount} "
          f"CurrencyID={pRspTransfer.CurrencyID} "
          f"TradeAmount={pRspTransfer.TradeAmount} "
          f"PlateSerial={pRspTransfer.PlateSerial} "
          f"TradeDate={pRspTransfer.TradeDate} "
          f"TradeTime={pRspTransfer.TradeTime} "
          f"ErrorMsg={pRspTransfer.ErrorMsg} "
          )
```

### Handling Multiple Callbacks

Applications should:
1. **Process all three callbacks** - Do not rely on only one callback type
2. **Check PlateSerial** - Use the serial number to deduplicate and correlate callbacks for the same transfer
3. **Verify ErrorMsg** - All callbacks include error information; check for empty/null to confirm success
4. **Handle timing** - Response callbacks arrive first (synchronous), notification callbacks follow (asynchronous)
5. **Implement idempotency** - Your transfer confirmation logic should handle receiving the same transfer result multiple times

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:1000-1066](), [tools/ctpoptcommand/ctpoptcommand.py:1091-1117](), [tools/ctpoptcommand/ctpoptcommand.py:1119-1159]()

---

## Data Structures

### CThostFtdcReqTransferField

Used for transfer requests (both bank-to-futures and futures-to-bank):

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `TradeCode` | string | Yes | "202001" for deposit, "202002" for withdrawal |
| `AccountID` | string | Yes | Futures account identifier |
| `BankID` | string | Yes | Bank code from registration |
| `BankBranchID` | string | Yes | Bank branch code from registration |
| `BankAccount` | string | Yes | Bank account number |
| `BankAccType` | char | Yes | Bank account type from registration |
| `BrokerID` | string | Yes | Broker identifier |
| `BrokerBranchID` | string | Yes | Broker branch code |
| `IdCardType` | char | Yes | ID card type from registration |
| `IdentifiedCardNo` | string | Yes | ID card number from registration |
| `CustType` | char | Yes | Customer type from registration |
| `TradeAmount` | double | Yes | Amount to transfer |
| `CurrencyID` | string | Yes | Currency code (e.g., "CNY") |
| `Password` | string | Yes | Bank account password |
| `VerifyCertNoFlag` | char | No | Certificate verification flag |
| `SecuPwdFlag` | char | No | Security password flag |

### CThostFtdcRspTransferField

Returned in transfer response and notification callbacks:

| Field | Type | Description |
|-------|------|-------------|
| `TradeCode` | string | Echo of request trade code |
| `AccountID` | string | Futures account identifier |
| `BankID` | string | Bank code |
| `BankAccount` | string | Bank account number |
| `CurrencyID` | string | Currency code |
| `TradeAmount` | double | Transferred amount |
| `PlateSerial` | int | Platform serial number (unique ID) |
| `TradeDate` | string | Transfer date (YYYYMMDD) |
| `TradeTime` | string | Transfer time (HHMMSS) |
| `ErrorMsg` | string | Error message (empty if success) |

### CThostFtdcReqQueryAccountField

Used for balance queries:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `TradeCode` | string | Yes | "204002" for balance query |
| `AccountID` | string | Yes | Futures account identifier |
| `BankID` | string | Yes | Bank code |
| `BankBranchID` | string | Yes | Bank branch code |
| `BankAccount` | string | Yes | Bank account number |
| `BankAccType` | char | Yes | Bank account type |
| `BrokerID` | string | Yes | Broker identifier |
| `BrokerBranchID` | string | Yes | Broker branch code |
| `IdCardType` | char | Yes | ID card type |
| `IdentifiedCardNo` | string | Yes | ID card number |
| `CurrencyID` | string | Yes | Currency code |
| `Password` | string | Yes | Bank account password |

### CThostFtdcAccountregisterField

Stores the cached registration information:

| Field | Type | Description |
|-------|------|-------------|
| `AccountID` | string | Futures account identifier |
| `BankID` | string | Bank code |
| `BankBranchID` | string | Bank branch code |
| `BankAccount` | string | Bank account number |
| `BankAccType` | char | Bank account type (e.g., savings, checking) |
| `BrokerID` | string | Broker identifier |
| `BrokerBranchID` | string | Broker branch code |
| `IdCardType` | char | ID document type |
| `IdentifiedCardNo` | string | ID document number |
| `CustomerName` | string | Customer name |
| `CurrencyID` | string | Currency code |
| `CustType` | char | Customer type (individual/institution) |
| `RegDate` | string | Registration date |

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:230-268](), [tools/FTD-XML/ctp-6.6.7.xml:847-893]()

---

## Complete Transfer Workflow

```mermaid
stateDiagram-v2
    [*] --> CheckLogin: Application Start
    CheckLogin --> QryContractBank: Login Successful
    QryContractBank --> QryAccountRegister: Banks Retrieved
    QryAccountRegister --> CacheRegistration: Registration Retrieved
    CacheRegistration --> Ready: Cache Populated
    
    Ready --> TransferChoice: User Initiates Transfer
    
    TransferChoice --> BankToFutures: Deposit
    TransferChoice --> FutureToBank: Withdraw
    TransferChoice --> QueryBalance: Check Balance
    TransferChoice --> QueryHistory: View History
    
    BankToFutures --> WaitCallback1: ReqFromBankToFutureByFuture
    FutureToBank --> WaitCallback2: ReqFromFutureToBankByFuture
    QueryBalance --> WaitCallback3: ReqQueryBankAccountMoneyByFuture
    QueryHistory --> WaitCallback4: ReqQryTransferSerial
    
    WaitCallback1 --> ProcessResponse1: OnRspFromBankToFutureByFuture
    WaitCallback1 --> ProcessNotify1a: OnRtnFromBankToFutureByBank
    WaitCallback1 --> ProcessNotify1b: OnRtnFromBankToFutureByFuture
    WaitCallback1 --> ProcessError1: OnErrRtnBankToFutureByFuture
    
    WaitCallback2 --> ProcessResponse2: OnRspFromFutureToBankByFuture
    WaitCallback2 --> ProcessNotify2a: OnRtnFromFutureToBankByBank
    WaitCallback2 --> ProcessNotify2b: OnRtnFromFutureToBankByFuture
    WaitCallback2 --> ProcessError2: OnErrRtnFutureToBankByFuture
    
    WaitCallback3 --> ProcessResponse3: OnRspQueryBankAccountMoneyByFuture
    WaitCallback3 --> ProcessNotify3: OnRtnQueryBankBalanceByFuture
    WaitCallback3 --> ProcessError3: OnErrRtnQueryBankBalanceByFuture
    
    WaitCallback4 --> ProcessHistory: OnRspQryTransferSerial
    
    ProcessResponse1 --> Ready
    ProcessNotify1a --> Ready
    ProcessNotify1b --> Ready
    ProcessError1 --> Ready
    
    ProcessResponse2 --> Ready
    ProcessNotify2a --> Ready
    ProcessNotify2b --> Ready
    ProcessError2 --> Ready
    
    ProcessResponse3 --> Ready
    ProcessNotify3 --> Ready
    ProcessError3 --> Ready
    
    ProcessHistory --> Ready
    
    Ready --> [*]: User Exits
```

**Bank-Futures Transfer State Machine**

This diagram shows the complete lifecycle of bank-futures transfer operations from initialization through execution and callback processing.

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:198-268](), [tools/ctpoptcommand/ctpoptcommand.py:929-1178]()

---

## Interactive Command Reference

The `ctpoptcommand` tool provides interactive commands for bank-futures operations:

| Command | Number | Function | Implementation |
|---------|--------|----------|----------------|
| Query contract bank | 26 | List available banks | `QryContractBank()` line 198 |
| Query account register | 25 | Get registration info | `QryAccountRegister()` line 206 |
| Query money transfer detail | 23 | View transfer history | `QryTransferSerial()` line 202 |
| Query bank account | 24 | Check bank balance | `QueryBankAccount()` line 210 |
| Money transfer to CTP | 21 | Deposit funds | `MoneyTransferToCTP()` line 230 |
| Money transfer to bank | 22 | Withdraw funds | `MoneyTransferToBank()` line 250 |

### Command Line Example

```bash
# Start ctpoptcommand
python ctpoptcommand.py tcp://114.94.59.94:46666 8200 investor_id password appid authcode

# After login, commands are entered by number:
25  # Query account register (must do first)
26  # Query contract banks
24  # Query bank balance (requires password input)
21  # Transfer to CTP (requires amount and password)
23  # Query transfer history
```

The command menu is displayed at line 1180-1211 in the implementation.

**Sources:** [tools/ctpoptcommand/README.md:1-51](), [tools/ctpoptcommand/ctpoptcommand.py:1180-1211](), [tools/ctpoptcommand/ctpoptcommand.py:1276-1307]()

---

## Error Handling

### Common Error Scenarios

| Error Condition | Symptom | Solution |
|----------------|---------|----------|
| Registration not cached | "please Query AccountRegister first." | Call `QryAccountRegister()` before transfers |
| Invalid password | Error in `OnErrRtnBankToFutureByFuture` | Verify bank account password |
| Insufficient balance | Error in transfer callback | Check balance with `QueryBankAccount()` |
| Transfer time restriction | Error message about trading hours | Transfers only allowed during bank operating hours |
| Network timeout | No callbacks received | Check connection and retry |
| Duplicate serial | Same `PlateSerial` in history | Normal - multiple callbacks for same transfer |

### Error Callback Handling

All error callbacks follow the pattern:

```python
def OnErrRtnBankToFutureByFuture(self, pReqTransfer: "CThostFtdcReqTransferField", 
                                  pRspInfo: "CThostFtdcRspInfoField") -> "void":
    # Check pRspInfo for error details
    if pRspInfo is not None and pRspInfo.ErrorID != 0:
        print(f"Transfer error: {pRspInfo.ErrorMsg}")
```

The `pRspInfo` structure contains:
- `ErrorID` - Numeric error code (0 = success)
- `ErrorMsg` - Human-readable error description

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:210-212](), [tools/ctpoptcommand/ctpoptcommand.py:1091-1109]()

---

## Best Practices

### 1. Always Cache Registration Data

```python
# Cache registration on startup
def OnRspUserLogin(self, ...):
    # After successful login
    self.QryAccountRegister()  # Populate cache immediately
```

### 2. Validate Before Transfers

```python
def MoneyTransferToCTP(self, Amount, Password):
    if self.Accountregister.AccountID == "":
        print("please Query AccountRegister first.")
        return
    
    # Optionally check balance first
    # self.QueryBankAccount(Password)
    
    # Proceed with transfer...
```

### 3. Handle All Callback Paths

```python
class MyTraderSpi(CThostFtdcTraderSpi):
    def __init__(self):
        self.transfer_results = {}  # Track by PlateSerial
    
    def OnRspFromBankToFutureByFuture(self, pReqTransfer, pRspInfo, ...):
        serial = pReqTransfer.PlateSerial
        self.process_transfer_result(serial, "response", pReqTransfer)
    
    def OnRtnFromBankToFutureByBank(self, pRspTransfer):
        serial = pRspTransfer.PlateSerial
        self.process_transfer_result(serial, "bank_notify", pRspTransfer)
    
    def OnRtnFromBankToFutureByFuture(self, pRspTransfer):
        serial = pRspTransfer.PlateSerial
        self.process_transfer_result(serial, "futures_notify", pRspTransfer)
    
    def process_transfer_result(self, serial, callback_type, data):
        # Deduplicate and track all callbacks for this transfer
        if serial not in self.transfer_results:
            self.transfer_results[serial] = {}
        self.transfer_results[serial][callback_type] = data
```

### 4. Implement Retry Logic

Transfers may fail due to temporary network issues or system maintenance. Implement exponential backoff:

```python
def transfer_with_retry(self, amount, password, max_retries=3):
    for attempt in range(max_retries):
        try:
            self.MoneyTransferToCTP(amount, password)
            # Wait for callbacks...
            return True
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                raise
```

### 5. Log All Operations

```python
def MoneyTransferToCTP(self, Amount, Password):
    logger.info(f"Initiating bank-to-futures transfer: Amount={Amount}, "
                f"BankID={self.Accountregister.BankID}")
    # ... transfer logic ...
    
def OnRtnFromBankToFutureByFuture(self, pRspTransfer):
    logger.info(f"Transfer notification: PlateSerial={pRspTransfer.PlateSerial}, "
                f"Amount={pRspTransfer.TradeAmount}, "
                f"Status={'Success' if not pRspTransfer.ErrorMsg else 'Failed'}")
```

**Sources:** [tools/ctpoptcommand/ctpoptcommand.py:210-268](), [tools/ctpoptcommand/ctpoptcommand.py:1000-1178]()

---

## Protocol Package Definitions

The FTD-XML protocol defines bank-futures transfer packages:

| Package Name | Comment | Request Field | Response Field |
|-------------|---------|---------------|----------------|
| `ReqFromBankToFutureByFuture` | 期货发起银行资金转期货请求 | `ReqTransfer` | - |
| `RspFromBankToFutureByFuture` | 期货发起银行资金转期货应答 | `ReqTransfer` | `RspInfo` |
| `ReqFromFutureToBankByFuture` | 期货发起期货资金转银行请求 | `ReqTransfer` | - |
| `RspFromFutureToBankByFuture` | 期货发起期货资金转银行应答 | `ReqTransfer` | `RspInfo` |
| `ReqQueryBankAccountMoneyByFuture` | 期货发起查询银行余额请求 | `ReqQueryAccount` | - |
| `RspQueryBankAccountMoneyByFuture` | 期货发起查询银行余额应答 | `ReqQueryAccount` | `RspInfo` |
| `ReqQryTransferSerial` | 请求查询转帐流水 | `QryTransferSerial` | - |
| `RspQryTransferSerial` | 请求查询转帐流水响应 | `TransferSerial` | `RspInfo` |
| `ReqQryAccountregister` | 请求查询银期签约关系 | `QryAccountregister` | - |
| `RspQryAccountregister` | 请求查询银期签约关系响应 | `Accountregister` | `RspInfo` |
| `ReqQryContractBank` | 请求查询签约银行 | `QryContractBank` | - |
| `RspQryContractBank` | 请求查询签约银行响应 | `ContractBank` | `RspInfo` |

**Sources:** [tools/FTD-XML/ctp-6.6.7.xml:489-509](), [tools/FTD-XML/ctp-6.6.7.xml:552-572]()

---

# Page: Examples and Demo Applications

# Examples and Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/settlement_parser.py](demo/settlement_parser.py)

</details>



## Purpose and Overview

This page documents the example applications provided in the `demo/` directory of the OpenCTP repository. These applications serve as practical, runnable code examples that demonstrate how to use the CTPAPI for common trading tasks. Unlike the development tools covered in page 5, these demos are designed primarily as learning resources and starting points for custom application development.

The demo applications illustrate:
- **Connection and authentication** flow with CTP servers
- **Query operations** for instruments, positions, accounts, and orders
- **Trading operations** including order placement and cancellation
- **Market data subscription** and real-time quote handling
- **Data processing** of settlement documents and trading records

For detailed information about interactive development tools (ctpcommand, ctpping, ctpdump), see page 5. For core CTPAPI architecture, see page 2.1.

## Demo Applications in the Repository

The `demo/` directory contains four primary demonstration applications:

```mermaid
graph TB
    subgraph "demo_folder[demo/ Directory]"
        ctpprint["ctpprint<br/>Trading Interface Demo"]
        ctpoptprint["ctpoptprint<br/>Stock Options Demo"]
        prices_demo["prices<br/>Market Data Demo"]
        parser["settlement_parser.py<br/>Settlement Parsing"]
    end
    
    subgraph "CTPAPI_Interfaces[CTPAPI Core Interfaces]"
        TraderAPI["CThostFtdcTraderApi<br/>Trading Operations"]
        MdAPI["CThostFtdcMdApi<br/>Market Data"]
        TraderSPI["CThostFtdcTraderSpi<br/>Trading Callbacks"]
        MdSPI["CThostFtdcMdSpi<br/>Market Data Callbacks"]
    end
    
    subgraph "outputs[Output Products]"
        console["Console Output<br/>Query Results"]
        excel["Excel Files<br/>Parsed Data"]
    end
    
    ctpprint --> TraderAPI
    ctpprint --> TraderSPI
    ctpprint --> console
    
    ctpoptprint --> TraderAPI
    ctpoptprint --> TraderSPI
    ctpoptprint --> console
    
    prices_demo --> MdAPI
    prices_demo --> MdSPI
    prices_demo --> console
    
    parser --> console
    parser --> excel
```

**Diagram: Demo Applications Architecture** - Shows how each demo application interfaces with CTPAPI components and produces outputs.

Sources: [demo/README.md:1-20]()

## Demo Applications Summary

| Demo Application | Purpose | API Used | Input Parameters | Output |
|-----------------|---------|----------|------------------|--------|
| **ctpprint** | Comprehensive trading interface demo showing authentication, queries, and trading operations | `CThostFtdcTraderApi` | host, broker, user, password, appid, authcode | Console output of query results |
| **ctpoptprint** | Stock options trading interface demo | `CThostFtdcTraderApi` | host, broker, user, password, appid, authcode | Console output of options data |
| **prices** | Market data subscription and display demo | `CThostFtdcMdApi` | Configuration varies by implementation | Real-time market quotes |
| **settlement_parser.py** | Settlement document parsing utility | Python standard library | settlement.txt file | Excel file with parsed data |

Sources: [demo/README.md:1-20]()

## Trading Interface Demos (ctpprint and ctpoptprint)

The `ctpprint` and `ctpoptprint` demos are comprehensive examples of using the `CThostFtdcTraderApi` for futures and stock options trading respectively. These applications demonstrate the complete lifecycle of a trading session.

### Architecture Pattern

Both demos follow a similar architecture pattern:

```mermaid
graph TB
    main["main() Function"]
    params["Parse Command Line<br/>host, broker, user, etc."]
    api_create["CThostFtdcTraderApi::CreateFtdcTraderApi()"]
    spi_impl["CSimpleTradeSpi<br/>Implements CThostFtdcTraderSpi"]
    register["RegisterSpi(), RegisterFront()"]
    init["Init() - Start Connection"]
    
    subgraph "Callback_Handlers[Callback Handlers in CSimpleTradeSpi]"
        onconnect["OnFrontConnected()"]
        onauth["OnRspAuthenticate()"]
        onlogin["OnRspUserLogin()"]
        onsettle["OnRspSettlementInfoConfirm()"]
        onquery["OnRspQry*() callbacks"]
    end
    
    subgraph "Operations[Trading Operations]"
        auth["ReqAuthenticate()"]
        login["ReqUserLogin()"]
        settle["ReqSettlementInfoConfirm()"]
        queries["ReqQry*() - Instruments, Positions, etc."]
        orders["ReqOrderInsert(), ReqOrderAction()"]
    end
    
    main --> params
    params --> api_create
    api_create --> spi_impl
    spi_impl --> register
    register --> init
    
    init --> onconnect
    onconnect --> auth
    auth --> onauth
    onauth --> login
    login --> onlogin
    onlogin --> settle
    settle --> onsettle
    onsettle --> queries
    queries --> onquery
```

**Diagram: Trading Demo Application Flow** - Illustrates the initialization and operation sequence in ctpprint/ctpoptprint demos.

Sources: [demo/README.md:5-11]()

### Running the Trading Demos

Both applications accept the same command-line parameters:

```
usage: ctpprint host broker user password appid authcode
example: ctpprint tcp://180.168.146.187:10130 9999 000001 888888 simnow_client_test 0000000000000000
```

The demos execute a comprehensive set of operations:
1. Connect to CTP server and authenticate using appid/authcode
2. Login with user credentials
3. Confirm settlement information
4. Query trading system information:
   - Exchanges (via `ReqQryExchange`)
   - Products (via `ReqQryProduct`)
   - Commission rates (via `ReqQryInstrumentCommissionRate`)
   - Margin rates (via `ReqQryInstrumentMarginRate`)
   - Instruments (via `ReqQryInstrument`)
   - Market data (via `ReqQryDepthMarketData`)
   - Orders (via `ReqQryOrder`)
   - Trades (via `ReqQryTrade`)
   - Positions (via `ReqQryInvestorPosition`)
   - Account information (via `ReqQryTradingAccount`)

Sources: [demo/README.md:5-11]()

### Customizing Trading Operations

Both demos include commented-out code sections that can be enabled to demonstrate additional functionality. These sections illustrate proper usage patterns but are disabled by default to prevent accidental order placement:

**Order Placement and Cancellation Example:**
The demos show how to use `OrderInsert()` and `OrderCancel()` wrapper methods, which internally call `ReqOrderInsert()` and `ReqOrderAction()` respectively. To enable, uncomment the relevant lines in the demo source code.

**Bank-Futures Transfer Example (ctpprint only):**
The futures demo includes examples of `MoneyTransferToCTP()` and `MoneyTransferToBank()` operations, demonstrating the bank-futures transfer protocol.

Sources: [demo/README.md:5-8]()

## Market Data Demo (prices)

The `prices` demo application demonstrates using the `CThostFtdcMdApi` to subscribe to and display real-time market data. This demo is particularly useful for understanding market data subscription patterns and handling streaming quote updates.

### Market Data Flow

```mermaid
sequenceDiagram
    participant User
    participant prices as "prices Demo"
    participant MdApi as "CThostFtdcMdApi"
    participant Spi as "Market Data Spi"
    participant Server as "Market Data Server"
    
    User->>prices: "Start with configuration"
    prices->>MdApi: "CreateFtdcMdApi()"
    prices->>MdApi: "RegisterSpi(Spi)"
    prices->>MdApi: "RegisterFront(md_front)"
    prices->>MdApi: "Init()"
    
    MdApi->>Server: "Connect"
    Server-->>MdApi: "Connected"
    MdApi->>Spi: "OnFrontConnected()"
    
    Spi->>MdApi: "ReqUserLogin()"
    Server-->>MdApi: "Login Success"
    MdApi->>Spi: "OnRspUserLogin()"
    
    Spi->>MdApi: "SubscribeMarketData(instruments)"
    Server-->>MdApi: "Subscription Confirmed"
    MdApi->>Spi: "OnRspSubMarketData()"
    
    loop "Real-time Updates"
        Server->>MdApi: "Market Data Tick"
        MdApi->>Spi: "OnRtnDepthMarketData()"
        Spi->>User: "Display Quote"
    end
```

**Diagram: Market Data Demo Sequence** - Shows the flow of market data subscription and real-time updates in the prices demo.

The `prices` demo showcases:
- Connection to market data servers
- Market data user login
- Subscription to multiple instruments
- Processing of real-time `CThostFtdcDepthMarketDataField` updates via `OnRtnDepthMarketData()` callback
- Display formatting of quote data

Sources: [demo/README.md:13-15]()

## Settlement Parser Demo

The `settlement_parser.py` is a Python-based demo that shows how to process CTP settlement documents programmatically. Unlike the C++ demos, this script focuses on data extraction and transformation rather than API interaction.

### Settlement Parser Architecture

```mermaid
graph TB
    input["settlement.txt<br/>Raw Settlement Document"]
    parser_class["SettlementParser Class"]
    
    subgraph "Parsing_Methods[Parsing Methods]"
        parse_header["_parse_header()"]
        parse_account["_parse_account_summary()"]
        parse_deposit["_parse_deposit_withdrawal()"]
        parse_tx["_parse_transactions()"]
        parse_closed["_parse_position_closed()"]
        parse_detail["_parse_positions_detail()"]
        parse_summary["_parse_positions_summary()"]
    end
    
    subgraph "Data_Structures[Data Structures]"
        client_info["client_info dict"]
        account_summary["account_summary dict"]
        deposits["deposit_withdrawal list"]
        transactions["transactions list"]
        positions["positions lists"]
    end
    
    subgraph "Output_Methods[Output Methods]"
        get_df["get_dataframes()<br/>Returns pandas DataFrames"]
        save_excel["save_to_excel()<br/>Writes XLSX"]
        validate["validate_parsing()<br/>Checks Completeness"]
    end
    
    input --> parser_class
    parser_class --> parse_header
    parser_class --> parse_account
    parser_class --> parse_deposit
    parser_class --> parse_tx
    parser_class --> parse_closed
    parser_class --> parse_detail
    parser_class --> parse_summary
    
    parse_header --> client_info
    parse_account --> account_summary
    parse_deposit --> deposits
    parse_tx --> transactions
    parse_closed --> positions
    parse_detail --> positions
    parse_summary --> positions
    
    client_info --> get_df
    account_summary --> get_df
    deposits --> get_df
    transactions --> get_df
    positions --> get_df
    
    get_df --> save_excel
    save_excel --> output["settlement_parsed_YYYYMMDD.xlsx"]
```

**Diagram: Settlement Parser Data Flow** - Shows how the SettlementParser class processes raw settlement documents into structured Excel output.

### Key Features

The `SettlementParser` class demonstrates:
- **Text Parsing**: Regular expression patterns to extract data from formatted text documents
- **Data Structuring**: Converting unstructured settlement text into structured dictionaries and lists
- **Multiple Data Sections**: Parsing client info, account summary, deposits/withdrawals, transactions, positions
- **Data Validation**: `validate_parsing()` method checks completeness of extracted data
- **DataFrame Conversion**: `get_dataframes()` returns pandas DataFrames for easy manipulation
- **Excel Export**: `save_to_excel()` outputs multi-sheet Excel workbooks with categorized data

For a detailed walkthrough of the settlement parser implementation, including code examples and usage patterns, see page 8.1.

Sources: [demo/README.md:17-19](), [demo/settlement_parser.py:1-433]()

## Common Patterns Demonstrated in Examples

All demo applications illustrate important patterns for working with the CTPAPI:

### Asynchronous Callback Handling

CTPAPI uses an asynchronous request-response model where operations are initiated via `Req*()` methods and responses arrive via `OnRsp*()` or `OnRtn*()` callbacks:

```mermaid
graph LR
    subgraph "Application_Thread[Application Thread]"
        req["Call Req*() Method<br/>e.g., ReqQryInstrument()"]
        wait["Wait for Response<br/>Sleep/Semaphore"]
        process["Process Response Data"]
    end
    
    subgraph "CTPAPI_Thread[CTPAPI Callback Thread]"
        callback["OnRsp*() Callback<br/>e.g., OnRspQryInstrument()"]
        store["Store Response in Member Variable"]
        signal["Signal Main Thread<br/>Set Flag/Semaphore"]
    end
    
    req --> callback
    callback --> store
    store --> signal
    signal --> wait
    wait --> process
```

**Diagram: Asynchronous Callback Pattern** - Demonstrates the request-response cycle in CTPAPI applications.

### Rate Limiting Between Queries

The CTPAPI enforces query rate limits. Demo applications demonstrate proper throttling by adding delays between consecutive `ReqQry*()` calls. This prevents `THOST_FTDC_Result_FreqLimit` errors.

### Error Handling

Demo applications show how to:
- Check `pRspInfo` parameters in callbacks for error codes
- Handle connection errors via `OnFrontDisconnected()`
- Validate response data before processing
- Implement retry logic for failed operations

### Resource Management

Demos illustrate proper cleanup:
- Calling `Release()` on API instances before application exit
- Proper memory management for allocated request structures
- Cleanup of flow files and temporary data

Sources: [demo/README.md:1-20]()

## Conclusion

The demo applications provide comprehensive examples of how to use the CTP Trading API to develop trading applications. They demonstrate the essential patterns for handling the asynchronous nature of the API through callbacks and synchronization mechanisms. These applications can serve as a starting point for developers creating their own CTP trading applications.

For more detailed information about specific trading operations, refer to the [Trading Operations Guide](#4).

---

# Page: Settlement Parser Demo

# Settlement Parser Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/settlement_parser.py](demo/settlement_parser.py)

</details>



This document describes the Settlement Parser Demo, a Python-based utility for parsing CTP (China Trading Platform) settlement statements and converting them into structured data formats. The demo provides automated extraction of trading data from text-based settlement reports and exports the results to Excel spreadsheets for analysis.

For information about other demo applications in the OpenCTP ecosystem, see [CTP Trading Demos](#6.2). For data export utilities used in production environments, see [Data Export and Analysis Tools](#5.3).

## Purpose and Functionality

The Settlement Parser Demo (`settlement_parser.py`) serves as a comprehensive example of how to programmatically extract and process trading data from CTP settlement statements. It demonstrates parsing techniques for financial data extraction and provides a template for building automated settlement processing systems.

**Settlement Statement Processing Flow:**

```mermaid
graph LR
    A["settlement.txt"] --> B["SettlementParser"]
    B --> C["parse()"]
    C --> D["get_dataframes()"]
    D --> E["save_to_excel()"]
    E --> F["settlement_parsed_YYYYMMDD.xlsx"]
    
    B --> G["validate_parsing()"]
    G --> H["Console Summary"]
```

**Sources:** [demo/settlement_parser.py:1-433](), [demo/README.md:17-19]()

## Core Components

### SettlementParser Class

The `SettlementParser` class serves as the primary interface for settlement statement processing. It encapsulates all parsing logic and data extraction methods.

**Class Structure:**

```mermaid
classDiagram
    class SettlementParser {
        +file_path: str
        +content: str
        +settlement_date: str
        +client_info: dict
        +account_summary: dict
        +deposit_withdrawal: list
        +transactions: list
        +position_closed: list
        +positions_detail: list
        +positions_summary: list
        
        +__init__(file_path)
        +_read_file()
        +parse()
        +_parse_header()
        +_parse_account_summary()
        +_parse_deposit_withdrawal()
        +_parse_transactions()
        +_parse_position_closed()
        +_parse_positions_detail()
        +_parse_positions_summary()
        +get_dataframes()
        +save_to_excel(output_path)
        +validate_parsing()
    }
```

**Sources:** [demo/settlement_parser.py:5-18](), [demo/settlement_parser.py:29-37]()

### Data Extraction Methods

The parser implements specialized methods for extracting different sections of settlement data:

| Method | Purpose | Data Structure |
|--------|---------|----------------|
| `_parse_header()` | Extracts settlement date and client information | `client_info` dict |
| `_parse_account_summary()` | Parses account balance and fund status | `account_summary` dict |
| `_parse_deposit_withdrawal()` | Extracts deposit/withdrawal records | `deposit_withdrawal` list |
| `_parse_transactions()` | Parses transaction records | `transactions` list |
| `_parse_position_closed()` | Extracts closed position details | `position_closed` list |
| `_parse_positions_detail()` | Parses current position details | `positions_detail` list |
| `_parse_positions_summary()` | Extracts position summary data | `positions_summary` list |

**Sources:** [demo/settlement_parser.py:39-54](), [demo/settlement_parser.py:55-96](), [demo/settlement_parser.py:98-127]()

## Data Processing Pipeline

### Text Pattern Matching

The parser uses regular expressions to extract structured data from text-based settlement statements. Key patterns include:

**Account Summary Pattern Matching:**

```mermaid
graph TB
    A["Raw Settlement Text"] --> B["Pattern Dictionary"]
    B --> C["Regular Expression Matching"]
    C --> D["Value Extraction"]
    D --> E["Type Conversion"]
    E --> F["account_summary dict"]
    
    B --> G["balance_bf Pattern"]
    B --> H["realized_pl Pattern"]
    B --> I["commission Pattern"]
    B --> J["client_equity Pattern"]
```

The parser defines 24 different patterns for extracting account summary fields, handling both English and Chinese field names with flexible whitespace matching.

**Sources:** [demo/settlement_parser.py:55-96]()

### Transaction Data Processing

Transaction records are parsed using table-based regular expressions that extract 15 fields per transaction:

| Field | Type | Description |
|-------|------|-------------|
| `date` | str | Transaction date |
| `exchange` | str | Exchange code |
| `instrument` | str | Instrument code |
| `buy_sell` | str | Buy/Sell direction |
| `price` | float | Transaction price |
| `lots` | int | Number of lots |
| `turnover` | float | Transaction value |
| `fee` | float | Transaction fee |
| `realized_pl` | float | Realized profit/loss |

**Sources:** [demo/settlement_parser.py:129-175]()

### Data Validation

The parser implements validation mechanisms to ensure parsing completeness:

**Validation Flow:**

```mermaid
graph LR
    A["Parse Completion"] --> B["validate_parsing()"]
    B --> C["Check client_info"]
    B --> D["Check account_summary"]
    B --> E["Verify Row Counts"]
    C --> F["Validation Result"]
    D --> F
    E --> F
    F --> G["Console Warnings"]
```

**Sources:** [demo/settlement_parser.py:353-373](), [demo/settlement_parser.py:174-175]()

## Output Generation

### Excel Export Functionality

The `save_to_excel()` method generates multi-sheet Excel workbooks with structured data:

**Excel Sheet Structure:**

| Sheet Name | Content | Source Data |
|------------|---------|-------------|
| 客户信息 | Client information | `client_info` |
| 资金状况 | Account summary | `account_summary` |
| 出入金明细 | Deposit/withdrawal details | `deposit_withdrawal` |
| 成交记录 | Transaction records | `transactions` |
| 平仓明细 | Closed position details | `position_closed` |
| 持仓明细 | Position details | `positions_detail` |
| 持仓汇总 | Position summary | `positions_summary` |

**Sources:** [demo/settlement_parser.py:328-351]()

### Console Summary Output

The main function provides comprehensive console output including:

- Account fund overview
- Trading statistics
- Position summaries
- Validation warnings

**Sources:** [demo/settlement_parser.py:394-430]()

## Usage Examples

### Basic Usage Pattern

```python
# Initialize parser with settlement file
parser = SettlementParser("settlement.txt")

# Parse all sections
parser.parse()

# Export to Excel
parser.save_to_excel("settlement_parsed_20240101.xlsx")

# Validate parsing completeness
validation = parser.validate_parsing()
```

### Command Line Execution

The demo can be executed directly from the command line:

```bash
python settlement_parser.py
```

This will:
1. Read `settlement.txt` from the current directory
2. Parse all sections
3. Generate Excel output with date-stamped filename
4. Display account summary and statistics

**Sources:** [demo/settlement_parser.py:375-433]()

## File Encoding Support

The parser handles multiple text encodings commonly used in Chinese settlement statements:

**Encoding Detection Flow:**

```mermaid
graph LR
    A["Read File"] --> B["Try UTF-8"]
    B --> C["Success?"]
    C -->|Yes| D["Return Content"]
    C -->|No| E["Try GBK"]
    E --> F["Return Content"]
```

**Sources:** [demo/settlement_parser.py:19-27]()

## Integration with OpenCTP Ecosystem

The Settlement Parser Demo integrates with the broader OpenCTP ecosystem by:

- Processing settlement statements generated by CTP trading systems
- Supporting data formats used by various CTP-compatible brokers
- Providing structured data for further analysis with other OpenCTP tools

**Sources:** [demo/README.md:1-20]()