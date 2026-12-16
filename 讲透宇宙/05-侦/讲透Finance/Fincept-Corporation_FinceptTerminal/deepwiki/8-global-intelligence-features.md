<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 8 Global Intelligence Features · fetched 2026-11-12 -->

# Global Intelligence Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [fincept-qt/src/python/PythonSetupManager.cpp](fincept-qt/src/python/PythonSetupManager.cpp)
- [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp](fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp)
- [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp](fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp)
- [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp](fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h)
- [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp](fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp)
- [fincept-qt/src/screens/news/NewsCommandBar.cpp](fincept-qt/src/screens/news/NewsCommandBar.cpp)
- [fincept-qt/src/screens/news/NewsCommandBar.h](fincept-qt/src/screens/news/NewsCommandBar.h)
- [fincept-qt/src/screens/news/NewsScreen.cpp](fincept-qt/src/screens/news/NewsScreen.cpp)
- [images/Dashboard.png](images/Dashboard.png)
- [images/Geopolitics.png](images/Geopolitics.png)
- [images/Maritime.png](images/Maritime.png)
- [images/Portfolio.png](images/Portfolio.png)
- [images/Research.png](images/Research.png)

</details>



## Purpose and Scope

This document provides a high-level overview of Fincept Terminal's global intelligence capabilities. These features extend beyond traditional market data by integrating maritime tracking, geopolitical risk analysis, and alternative data into a unified analytical environment. By synthesizing these cross-domain signals, the platform enables users to identify non-obvious correlations between physical-world events and financial market movements.

**Child Pages:**
- **[Maritime & Supply Chain Tracking](#8.1)**: AIS vessel tracking, port congestion analysis, and global fishing watch integration via `MaritimeService`.
- **[Geopolitical Analysis & Trade Intelligence](#8.2)**: Conflict monitoring, corporate relationship mapping, and M&A analytics (DCF/LBO/Merger models) via `GeopoliticsService`.
- **[Alternative Investments & Alt Data](#8.3)**: High-yield, PE, and infrastructure analyzers integrated with `MarketSentimentService` (Adanos sentiment).

---

## Intelligence Domain Overview

Fincept Terminal breaks down data silos by integrating diverse intelligence domains into the `DataHub` pub/sub architecture. This allows real-time maritime or geopolitical events to trigger alerts or update financial models automatically.

| Domain | Key Components | DataHub Topic Family | Primary Service |
|:---|:---|:---|:---|
| **Maritime** | `MaritimeScreen`, `AIS` Tracking | `maritime:*` | `MaritimeService` |
| **Geopolitics** | `GeopoliticsScreen`, `ConflictMonitorPanel` | `geopolitics:*` | `GeopoliticsService` |
| **Trade & M&A** | `TradeVizScreen`, `MAAnalyticsScreen` | `ma:*` | `GeopoliticsService` |
| **Alternative** | `AltInvestmentsScreen`, `Sentiment` | `prediction:*` | `MarketSentimentService` |

**Sources:** [README.md:57-57](), [README.md:54-54]()

---

## System Architecture

The Global Intelligence layer sits between the Infrastructure (DataHub/Python) and the UI (Qt Widgets). It utilizes specialized Python scripts for heavy lifting—such as AIS parsing or sentiment analysis—while maintaining a responsive C++ UI.

### Intelligence Service Orchestration

```mermaid
graph TD
    subgraph "UI Layer (Qt6 Widgets)"
        MS["MaritimeScreen"]
        GS["GeopoliticsScreen"]
        AS["AltInvestmentsScreen"]
        NS["NewsScreen"]
    end

    subgraph "Application Layer (C++ Services)"
        MSvc["MaritimeService"]
        GSvc["GeopoliticsService"]
        SSvc["MarketSentimentService"]
        NSvc["NewsService"]
    end

    subgraph "Infrastructure Layer (DataHub)"
        DH["DataHub (Pub/Sub)"]
        TopicM["topic: maritime:vessel"]
        TopicG["topic: geopolitics:conflict"]
    end

    subgraph "Code Entity Space (Python Runtime)"
        PR["PythonRunner"]
        PSM["PythonSetupManager"]
        V1["venv-numpy1 (Legacy/Shipping)"]
        V2["venv-numpy2 (Modern ML/NLP)"]
        ShipPy["shipping_data.py"]
        NewsPy["news_nlp.py"]
    end

    MS --> MSvc
    GS --> GSvc
    AS --> SSvc
    NS --> NSvc

    MSvc --> DH
    GSvc --> DH
    SSvc --> DH
    NSvc --> DH

    DH --> TopicM
    DH --> TopicG

    MSvc -.-> PR
    GSvc -.-> PR
    NSvc -.-> PR
    
    PR --> V1
    PR --> V2
    PSM -- "Manages" --> V1
    PSM -- "Manages" --> V2
    V1 --> ShipPy
    V2 --> NewsPy
```

**Diagram: Intelligence Service Orchestration**
This diagram shows how UI screens interact with C++ Services, which in turn use the `DataHub` for message passing and `PythonRunner` for domain-specific data processing in isolated virtual environments managed by `PythonSetupManager` [fincept-qt/src/python/PythonSetupManager.cpp:26-31]().

**Sources:** [README.md:44-44](), [README.md:57-59](), [fincept-qt/src/python/PythonSetupManager.cpp:83-89]()

---

## Core Capabilities

### 1. Maritime & Supply Chain Tracking
The platform provides real-time visibility into global trade flows. The `MaritimeScreen` utilizes `shipping_data.py` to process AIS (Automatic Identification System) signals, allowing users to track specific vessels or monitor port congestion.
* **Key Topics:** `maritime:vessel`, `maritime:vessels:multi`, `maritime:history`.
* For details, see [Maritime & Supply Chain Tracking](#8.1).

### 2. Geopolitical & Trade Analysis
The `GeopoliticsScreen` integrates several specialized panels for macro-intelligence:
* **ConflictMonitorPanel:** Tracks global flashpoints using HDX data [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h:10-15]().
* **RelationshipMapScreen:** Visualizes corporate and state-level influence graphs.
* **MAAnalyticsScreen:** Provides tools for M&A analysis, including DCF and LBO modeling for mergers.
* For details, see [Geopolitical Analysis & Trade Intelligence](#8.2).

### 3. Alternative Data & Sentiment
Beyond traditional feeds, the `AltInvestmentsScreen` and `MarketSentimentService` provide access to "Alternative Data." This includes Adanos market sentiment overlays and prediction market data (Polymarket/Kalshi) to gauge crowd-sourced probabilities of global events.
* **Key Topics:** `prediction:*`, `news:nlp`.
* **News Intelligence:** The `NewsScreen` features a `NewsCommandBar` with an "Intel Strip" providing real-time sentiment gauges and monitor alerts [fincept-qt/src/screens/news/NewsCommandBar.h:15-18]().
* For details, see [Alternative Investments & Alt Data](#8.3).

---

## Data Integration Architecture

The intelligence features rely on a "Dual Environment Strategy" to handle both legacy shipping data and modern ML-based sentiment analysis. `PythonSetupManager` ensures that `venv-numpy1` and `venv-numpy2` are correctly provisioned with required dependencies [fincept-qt/src/python/PythonSetupManager.cpp:135-140]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Show me oil tanker congestion near Suez'"]
    end

    subgraph "Code Entity Space"
        DataHub["DataHub Bus"]
        
        subgraph "Maritime Processing"
            MS["MaritimeService"]
            SD["shipping_data.py"]
        end

        subgraph "Geopolitical Processing"
            GS["GeopoliticsService"]
            NN["news_nlp.py"]
        end

        subgraph "Persistence"
            SQLite["SQLite (Local Cache)"]
            NAR["NewsArticleRepository"]
        end
    end

    UserQuery --> MS
    MS --> SD
    SD --> DataHub
    DataHub --> SQLite
    
    UserQuery --> GS
    GS --> NN
    NN --> DataHub
    DataHub --> NAR
```

**Diagram: Cross-Domain Data Synthesis**
This diagram maps the user intent to the internal services (`MaritimeService`, `GeopoliticsService`) and their corresponding Python implementation scripts that feed the `DataHub`. Persistence is handled by repositories like `NewsArticleRepository` [fincept-qt/src/screens/news/NewsScreen.cpp:18-18]().

**Sources:** [README.md:44-44](), [README.md:57-57](), [fincept-qt/src/python/PythonSetupManager.cpp:111-117]()

---

## Cross-Domain Synthesis
The "killer feature" of the Global Intelligence suite is the ability to correlate disparate data points:
1. **Maritime to Macro:** Correlating port delays (Maritime) with inflation trends (Economics).
2. **Geopolitics to Equity:** Mapping conflict escalation (Geopolitics) to energy sector volatility.
3. **Sentiment to Trading:** Using prediction market shifts (Alt Data) to front-run official policy announcements.

The `NewsScreen` facilitates this by allowing symbols to be dropped onto the feed to filter for specific intelligence signals [fincept-qt/src/screens/news/NewsScreen.cpp:67-70](). All intelligence data is persisted locally in SQLite for historical backtesting and trend analysis.

**Sources:** [README.md:52-59](), [fincept-qt/src/screens/news/NewsScreen.cpp:38-51](), [LICENSE:45-48]()

---

