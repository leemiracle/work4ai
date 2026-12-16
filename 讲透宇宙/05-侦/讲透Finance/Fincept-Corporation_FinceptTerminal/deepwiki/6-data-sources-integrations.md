<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 6 Data Sources & Integrations · fetched 2026-11-12 -->

# Data Sources & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/src/services/dbnomics/DBnomicsService.cpp](fincept-qt/src/services/dbnomics/DBnomicsService.cpp)
- [fincept-qt/src/services/dbnomics/DBnomicsService.h](fincept-qt/src/services/dbnomics/DBnomicsService.h)

</details>



Fincept Terminal implements a comprehensive data integration architecture supporting **100+ data connectors** across databases, market data providers, economic data sources, and real-time streaming services. The system employs a multi-layered approach with API key management, caching strategies, and a custom data mapping framework for flexible connectivity.

**Related Documentation:**
- For details on the 100+ data connector architecture and AkShare, see [Data Connectors Overview & Custom API Mapper](#6.1).
- For WebSocket architecture and Kraken/HyperLiquid adapters, see [WebSocket & Real-Time Data](#6.2).
- For MarketDataService and yfinance/Alpha Vantage details, see [Market Data Services](#6.3).
- For RSS ingestion and news NLP analysis, see [News & RSS Feeds](#6.4).
- For FRED, WorldBank, and DBnomics integration, see [Economic Data Integration](#6.5).
- For Regional Central Bank and GovDataService details, see [Government & Regional Data](#6.6).
- For Polymarket and Kalshi integration, see [Prediction Markets & Alternative Data](#6.7).

## Architecture Overview

The data integration system operates through four primary layers, centered around the `DataHub` pub/sub bus and `PythonRunner` for script execution.

**System-Level Data Integration Architecture**

```mermaid
graph TB
    subgraph "UI Layer (Qt6 Widgets)"
        Settings["SettingsScreen<br/>API Key Management"]
        DataMapper["DataMappingScreen<br/>5-Step Wizard"]
        Panels["Feature Panels<br/>MarketPanel, FredPanel<br/>DBnomicsScreen"]
    end
    
    subgraph "Application Layer (C++20)"
        DataHub["DataHub<br/>Centralized Pub/Sub"]
        Services["Services<br/>MarketDataService<br/>EconomicsService<br/>NewsService"]
        ExchangeManager["ExchangeSessionManager<br/>WebSocket Orchestration"]
    end
    
    subgraph "Platform Layer (Python Runtime)"
        PythonRunner["PythonRunner Singleton<br/>Process Queue"]
        VenvRouting["venv-numpy1 / venv-numpy2<br/>Environment Routing"]
        Scripts["Python Scripts<br/>yfinance_data.py<br/>fred_data.py<br/>akshare_explorer.py"]
    end
    
    subgraph "External Data Sources"
        MarketData["Market Data<br/>Alpha Vantage<br/>Polygon.io<br/>Yahoo Finance"]
        RealTime["Real-time<br/>Kraken WS<br/>HyperLiquid WS"]
        EconData["Economic Data<br/>FRED, DBnomics<br/>World Bank, IMF"]
        AltData["Alternative Data<br/>Polymarket, Kalshi<br/>Adanos Sentiment"]
    end
    
    Settings --> DataHub
    DataMapper --> DataHub
    Panels --> Services
    
    Services --> DataHub
    Services --> PythonRunner
    ExchangeManager --> DataHub
    
    PythonRunner --> VenvRouting
    VenvRouting --> Scripts
    
    Scripts --> MarketData
    Scripts --> EconData
    ExchangeManager --> RealTime
    Scripts --> AltData
```

**Key Architectural Components:**

| Component | Class/Entity | Purpose | Code Reference |
|-----------|-----------|---------|-----------------|
| **Message Bus** | `fincept::datahub::DataHub` | Centralized pub/sub for all data topics | [fincept-qt/src/datahub/DataHub.h:1-50]() |
| **Script Runner** | `fincept::PythonRunner` | Executes data-fetching scripts asynchronously | [fincept-qt/src/python/PythonRunner.h:1-40]() |
| **Real-time Hub** | `ExchangeSessionManager` | Manages WebSocket lifecycles and fan-out | [fincept-qt/src/services/exchange/ExchangeSessionManager.h:1-30]() |
| **Economic Logic** | `EconomicsService` | Dispatches requests to `fred_data.py` and others | [fincept-qt/src/services/economics/EconomicsService.cpp:16-41]() |
| **Credential Store** | `SecureStorage` | Encrypted storage for API keys | [fincept-qt/src/storage/SecureStorage.h:1-20]() |

Sources: [README.md:44-59](), [fincept-qt/src/services/economics/EconomicsService.cpp:16-41](), [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:49-70]()

## Data Connectors Overview

The terminal supports over 100 connectors, primarily driven by the `AkShare` integration and the `DataMappingScreen` wizard. The architecture allows users to define custom API mappings that translate JSON responses into predefined schemas like `OHLCV` or `QUOTE`.

**Data Mapping Workflow**

```mermaid
graph LR
    Config["API Config<br/>URL, Method, Headers"] --> Schema["Schema Select<br/>OHLCV, TICK, etc."]
    Schema --> Mapping["Field Mapping<br/>JSON Path -> Field"]
    Mapping --> Cache["Cache Policy<br/>TTL, Refresh Rate"]
    Cache --> Test["Test & Save<br/>Verify & Persist"]
```

For details, see [Data Connectors Overview & Custom API Mapper](#6.1).

Sources: [README.md:54-55](), [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:49-160]()

## WebSocket & Real-Time Data

Real-time data is handled by the `ExchangeSessionManager`, which orchestrates an `ExchangeDaemonPool` for high-performance WebSocket handling. Data is published to the `ws:*` topic family on the `DataHub` with a 50ms coalescing window to prevent UI thread saturation.

**Real-time Data Flow**

```mermaid
graph LR
    WS["WebSocket<br/>(Kraken/HL)"] --> Daemon["ExchangeDaemon<br/>C++ Session"]
    Daemon --> Publisher["SessionPublisher<br/>JSON Parsing"]
    Publisher --> Hub["DataHub<br/>Topic: ws:ticker:*"]
    Hub --> UI["UI Widget<br/>(CryptoChart/OrderBook)"]
```

For details, see [WebSocket & Real-Time Data](#6.2).

Sources: [README.md:55-55](), [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:100-135]()

## Market Data Services

`MarketDataService` acts as the primary facade for instrument-related data. It leverages `yfinance_data.py` for historical OHLCV and Alpha Vantage/Polygon.io for real-time quotes. The `MarketDataNodes` in the visual workflow system expose these capabilities as reusable blocks.

| Node Type | Script | Command | DataHub Topic |
|-----------|--------|---------|---------------|
| `market.get_quote` | `yfinance_data.py` | `quote` | `market:quote:{symbol}` |
| `market.get_historical` | `yfinance_data.py` | `historical_period` | `market:history:{symbol}` |
| `market.get_stats` | `yfinance_data.py` | `info` | `market:stats:{symbol}` |

For details, see [Market Data Services](#6.3).

Sources: [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:49-160]()

## News & RSS Feeds

The `NewsService` performs progressive ingestion of RSS feeds from 9+ major financial sources. Ingested news is processed by `news_nlp.py` for sentiment analysis and assigned a `ThreatLevel` (CRITICAL to INFO) before being broadcast to `news:symbol:*` topics.

For details, see [News & RSS Feeds](#6.4).

Sources: [README.md:33-33]()

## Economic Data Integration

`EconomicsService` manages requests to global economic databases. It utilizes a `DispatchRecord` system to track active requests and allow the `DataHub` to trigger refreshes for slow-moving series (e.g., GDP, CPI). 

The `DBnomicsService` implements a dedicated `Producer` for the `dbnomics:<provider>:<dataset>:<series>` topic family [fincept-qt/src/services/dbnomics/DBnomicsService.h:14-22](). It features a dual-fire mechanism where `observations_loaded` signals are emitted alongside DataHub publishes to support incremental UI migration [fincept-qt/src/services/dbnomics/DBnomicsService.h:14-19]().

**Economics Integration Logic**

```mermaid
graph TD
    Panel["FredPanel / EconPanel / DBnomicsScreen"] --> Service["DBnomicsService / EconomicsService"]
    Service --> Cache{"Cache Hit?"}
    Cache -- Yes --> Hub["Publish to DataHub"]
    Cache -- No --> API["External API / PythonRunner"]
    API --> Result["DbnDataPoint / EconomicsResult"]
    Result --> Store["CacheManager::put"]
    Store --> Hub
```

For details, see [Economic Data Integration](#6.5).

Sources: [fincept-qt/src/services/economics/EconomicsService.cpp:35-128](), [fincept-qt/src/services/dbnomics/DBnomicsService.cpp:87-150](), [fincept-qt/src/services/dbnomics/DBnomicsService.h:14-22]()

## Government & Regional Data

`GovDataService` provides specialized access to regional data, including central bank scripts for over 15 countries (e.g., `HNB`, `BOI`, `Riksbank`). These are exposed via the `govdata:*` topic family.

For details, see [Government & Regional Data](#6.6).

Sources: [README.md:54-54]()

## Prediction Markets & Alternative Data

Fincept integrates alternative data sources like **Polymarket** and **Kalshi** for sentiment and event-driven analysis. The `KalshiAdapter` provides both REST and WebSocket connectivity for event contracts, publishing to `prediction:*` topics.

For details, see [Prediction Markets & Alternative Data](#6.7).

Sources: [README.md:54-54]()

---

