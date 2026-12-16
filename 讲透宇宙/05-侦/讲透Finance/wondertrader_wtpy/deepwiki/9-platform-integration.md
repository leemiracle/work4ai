<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 9 Platform Integration · fetched 2026-11-12 -->

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/wrapper/linux/libCTPLoader.so](wtpy/wrapper/linux/libCTPLoader.so)
- [wtpy/wrapper/linux/libCTPOptLoader.so](wtpy/wrapper/linux/libCTPOptLoader.so)
- [wtpy/wrapper/x64/CTPLoader.dll](wtpy/wrapper/x64/CTPLoader.dll)
- [wtpy/wrapper/x64/CTPOptLoader.dll](wtpy/wrapper/x64/CTPOptLoader.dll)
- [wtpy/wrapper/x64/traders/TraderCTP.dll](wtpy/wrapper/x64/traders/TraderCTP.dll)
- [wtpy/wrapper/x64/traders/TraderCTPMini.dll](wtpy/wrapper/x64/traders/TraderCTPMini.dll)
- [wtpy/wrapper/x86/CTPLoader.dll](wtpy/wrapper/x86/CTPLoader.dll)
- [wtpy/wrapper/x86/CTPOptLoader.dll](wtpy/wrapper/x86/CTPOptLoader.dll)
- [wtpy/wrapper/x86/traders/TraderCTP.dll](wtpy/wrapper/x86/traders/TraderCTP.dll)
- [wtpy/wrapper/x86/traders/TraderCTPMini.dll](wtpy/wrapper/x86/traders/TraderCTPMini.dll)

</details>



## Overview and Scope

This page documents how the WonderTrader Python Framework (wtpy) integrates with various trading platforms and market data sources. The platform integration layer is a critical component that enables wtpy to connect with external trading systems, execute orders, and receive market data.

For information about strategy development, see [Strategy Development](#4), and for data management details, see [Data Management](#7).

## Integration Architecture

The wtpy framework uses a layered architecture to connect with external trading platforms:

```mermaid
graph TB
    subgraph "User Code Layer"
        Strategies["User Trading Strategies"]
    end
    
    subgraph "wtpy Framework"
        API["wtpy API"]
        Wrapper["WtWrapper/WtBtWrapper"]
        Engine["WtEngine/WtBtEngine"]
    end
    
    subgraph "Native Layer"
        CoreLibs["WonderTrader C++ Libraries"]
        Connectors["Trading Platform Connectors"]
    end
    
    subgraph "External Systems"
        Platforms["Trading Platforms (CTP, XTP, etc.)"]
        DataFeeds["Market Data Feeds"]
    end
    
    Strategies --> API
    API --> Engine
    Engine --> Wrapper
    Wrapper --> CoreLibs
    CoreLibs --> Connectors
    Connectors --> Platforms
    CoreLibs --> DataFeeds
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x64/CTPLoader.dll]()

Key components in this architecture:

1. **User Trading Strategies**: Python code implementing trading logic
2. **wtpy API**: Python framework providing a unified interface
3. **WtEngine/WtBtEngine**: Core engine components for trading and backtesting
4. **WtWrapper/WtBtWrapper**: Bridge between Python and C++ components
5. **C++ Core Libraries**: Native components with core functionality
6. **Platform Connectors**: Modules connecting to specific trading platforms
7. **Trading Platforms**: External systems executing trades
8. **Market Data Feeds**: Sources of market data

## Trading Platform Connectors

The platform connectors serve as bridges between wtpy and external trading platforms:

```mermaid
graph TB
    subgraph "wtpy Framework"
        Wrapper["WtWrapper"]
    end
    
    subgraph "Connector Infrastructure"
        CTPLoader["CTPLoader"]
        CTPOptLoader["CTPOptLoader"]
    end
    
    subgraph "Platform Connectors"
        TraderCTP["TraderCTP"]
        TraderCTPMini["TraderCTPMini"]
        CTPOpt["CTP Options Trader"]
        XTPTrader["XTP Trader"]
        FEMASTrader["FEMAS Trader"]
    end
    
    subgraph "Trading Platforms"
        CTPServer["CTP Server"]
        XTPServer["XTP Server"]
        FEMASServer["FEMAS Server"]
    end
    
    Wrapper --> CTPLoader
    Wrapper --> CTPOptLoader
    
    CTPLoader --> TraderCTP
    CTPLoader --> TraderCTPMini
    CTPOptLoader --> CTPOpt
    
    Wrapper --> XTPTrader
    Wrapper --> FEMASTrader
    
    TraderCTP --> CTPServer
    TraderCTPMini --> CTPServer
    CTPOpt --> CTPServer
    XTPTrader --> XTPServer
    FEMASTrader --> FEMASServer
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x64/CTPLoader.dll](), [wtpy/wrapper/x86/CTPOptLoader.dll]()

### CTP Integration

CTP (Comprehensive Transaction Platform) is a widely used trading platform in China's financial futures markets. wtpy provides the following components for CTP integration:

| Component | Description | Available Platforms |
|-----------|-------------|---------------------|
| CTPLoader | Loads and initializes the CTP trading API | Windows x64/x86, Linux |
| TraderCTP | Main CTP futures trading connector | Windows x64/x86 |
| TraderCTPMini | Lightweight CTP futures trading connector | Windows x64/x86 |
| CTPOptLoader | Options trading connector for CTP | Windows x86 |

Sources: [wtpy/wrapper/x64/CTPLoader.dll](), [wtpy/wrapper/x86/CTPLoader.dll](), [wtpy/wrapper/linux/libCTPLoader.so](), [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x86/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x86/traders/TraderCTPMini.dll](), [wtpy/wrapper/x86/CTPOptLoader.dll]()

### Other Trading Platforms

wtpy also supports other trading platforms including XTP and FEMAS. While specific files for these platforms weren't provided in the analyzed code, the architecture is designed to accommodate multiple trading platforms through a similar connector-based approach.

## Cross-Platform Support

wtpy is designed to work across different operating systems and architectures:

```mermaid
graph TB
    subgraph "wtpy Framework"
        PyCore["wtpy Core"]
    end
    
    subgraph "Windows Environment"
        Win64["Windows 64-bit"] --- x64DLLs["x64 DLLs"]
        Win32["Windows 32-bit"] --- x86DLLs["x86 DLLs"]
    end
    
    subgraph "Linux Environment"
        Linux["Linux Systems"] --- SOLibs[".so Libraries"]
    end
    
    PyCore --> Win64
    PyCore --> Win32
    PyCore --> Linux
    
    subgraph "x64 DLLs"
        CTPLoader64["CTPLoader.dll"]
        TraderCTP64["TraderCTP.dll"]
        TraderCTPMini64["TraderCTPMini.dll"]
    end
    
    subgraph "x86 DLLs"
        CTPLoader32["CTPLoader.dll"]
        TraderCTP32["TraderCTP.dll"]
        TraderCTPMini32["TraderCTPMini.dll"]
        CTPOptLoader32["CTPOptLoader.dll"]
    end
    
    subgraph ".so Libraries"
        CTPLoaderSO["libCTPLoader.so"]
    end
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x86/traders/TraderCTP.dll](), [wtpy/wrapper/linux/libCTPLoader.so]()

The cross-platform support is implemented through:

1. **Platform-specific binaries**: Different versions of connectors for Windows x64, Windows x86, and Linux
2. **Unified Python API**: The same Python interface works across all platforms
3. **Dynamic library loading**: wtpy detects the platform and loads the appropriate libraries at runtime

## Data Flow Between Components

The data flow between wtpy and external systems follows this pattern:

```mermaid
graph LR
    subgraph "External Systems"
        MarketData["Market Data Sources"]
        TradingPlatforms["Trading Platforms"]
    end
    
    subgraph "wtpy Framework"
        DataParsers["Market Data Parsers"]
        DataService["WtDtServo"]
        Engine["WtEngine/WtBtEngine"]
        Strategies["Trading Strategies"]
        Connectors["Platform Connectors"]
    end
    
    MarketData --> DataParsers
    DataParsers --> DataService
    DataService --> Engine
    Engine <--> Strategies
    Engine --> Connectors
    Connectors <--> TradingPlatforms
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/CTPLoader.dll]()

## Order Processing Workflow

When a trading strategy places an order, it follows this workflow:

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant C as "Context (CtaContext/HftContext)"
    participant E as "Engine (WtEngine)"
    participant W as "Wrapper (WtWrapper)"
    participant T as "Trader (TraderCTP/etc.)"
    participant P as "Trading Platform"
    
    S->>C: Call stra_enter_long()
    C->>E: Process order request
    E->>W: Forward to wrapper
    W->>T: Call native trading function
    T->>P: Send order to platform
    P-->>T: Order confirmation
    T-->>W: Return confirmation
    W-->>E: Update order status
    E-->>C: Update context
    C-->>S: Notify strategy
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll]()

## Market Data Integration

wtpy connects to various market data sources through specialized parsers:

```mermaid
graph TB
    subgraph "Market Data Sources"
        CFFE["China Financial Futures Exchange"]
        SSE["Shanghai Stock Exchange"]
        SZSE["Shenzhen Stock Exchange"]
        Other["Other Data Sources"]
    end
    
    subgraph "wtpy Data Integration"
        Parsers["Market Data Parsers"]
        DataStorage["WtDataStorage"]
        DataService["WtDtServo"]
    end
    
    subgraph "Strategy Execution"
        Engine["WtEngine/WtBtEngine"]
        Strategies["Trading Strategies"]
    end
    
    CFFE --> Parsers
    SSE --> Parsers
    SZSE --> Parsers
    Other --> Parsers
    
    Parsers --> DataStorage
    DataStorage --> DataService
    DataService --> Engine
    Engine <--> Strategies
```

For more information about market data parsers, see [Market Data Parsers](#9.2).

## Messaging System

wtpy uses a messaging system for inter-process communication:

```mermaid
graph TB
    subgraph "Trading Components"
        Strategies["Trading Strategies"]
        Engine["WtEngine"]
        Connectors["Platform Connectors"]
    end
    
    subgraph "Data Components"
        DataSources["Market Data Sources"]
        DataParsers["Data Parsers"]
        DataService["Data Service"]
    end
    
    subgraph "Messaging Infrastructure"
        MsgQueue["Message Queue"]
    end
    
    Strategies --> Engine
    Engine --> MsgQueue
    MsgQueue --> Connectors
    Connectors --> TradingPlatforms["Trading Platforms"]
    
    DataSources --> DataParsers
    DataParsers --> MsgQueue
    MsgQueue --> DataService
    DataService --> Engine
```

This messaging architecture facilitates:

1. Asynchronous communication between components
2. Efficient handling of high-frequency data updates
3. Decoupling of different parts of the system

For more information about the messaging system, see [Messaging System](#9.3).

## Platform Configuration

To connect wtpy to a trading platform, users need to configure the appropriate connectors. This is typically done through configuration files or programmatically when initializing the engine.

Example configuration structure for CTP:

```
{
    "id": "simnow",          # Connection identifier
    "user": "username",      # Trading account username
    "pass": "password",      # Trading account password
    "broker": "broker_id",   # Broker identifier
    "front": [               # Server connection addresses
        "tcp://server1:port",
        "tcp://server2:port"
    ]
}
```

The actual integration is handled by the appropriate connector based on the configured platform.

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll]()

## Summary

The platform integration layer in wtpy provides a flexible and extensible way to connect with various trading platforms and market data sources. Through its connector-based architecture, wtpy enables users to develop strategies once and deploy them across different platforms without significant code changes.

Key benefits include:
- Support for multiple trading platforms (CTP, XTP, FEMAS, etc.)
- Cross-platform compatibility (Windows x64/x86, Linux)
- Unified API across different platforms
- Efficient data flow between components
- Asynchronous messaging for high-performance trading

---

