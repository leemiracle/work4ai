<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 2 Core Architecture · fetched 2026-11-12 -->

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

