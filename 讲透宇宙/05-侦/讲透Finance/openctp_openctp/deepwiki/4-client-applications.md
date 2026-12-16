<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 4 Client Applications · fetched 2026-11-12 -->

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

