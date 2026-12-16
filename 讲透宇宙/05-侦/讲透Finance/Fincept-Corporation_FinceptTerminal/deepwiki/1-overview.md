<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [docs/translations/README.de.md](docs/translations/README.de.md)
- [docs/translations/README.es.md](docs/translations/README.es.md)
- [docs/translations/README.fr.md](docs/translations/README.fr.md)
- [docs/translations/README.hi.md](docs/translations/README.hi.md)
- [docs/translations/README.ja.md](docs/translations/README.ja.md)
- [docs/translations/README.ko.md](docs/translations/README.ko.md)
- [docs/translations/README.zh-CN.md](docs/translations/README.zh-CN.md)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



Fincept Terminal is a native C++20 financial intelligence platform built on the **Qt 6.8.3** framework. Designed as a high-performance, open-source alternative to professional terminals like Bloomberg, it delivers CFA-level analytics, real-time trading connectivity, and advanced AI automation within a single native binary.

The platform's mission is to democratize financial intelligence by providing unlimited data connectivity and institutional-grade tools—ranging from QuantLib-based derivatives pricing to 3D maritime vessel tracking—without the restrictive licensing of proprietary vendors.

## Purpose and Scope

Fincept Terminal v4 is a pure native application [README.md:44-44]() that leverages a high-performance C++ core for UI rendering and system orchestration, while embedding a Python runtime for quantitative research and AI agent execution [README.md:44-45]().

**Core Capabilities:**
*   **CFA-Level Analytics:** Implementation of DCF models, portfolio optimization (Sharpe, VaR), and risk metrics [README.md:52-52]().
*   **AI Agent Framework:** 37+ simulated investor personas (e.g., Buffett, Graham, Lynch) powered by a streaming line-protocol [README.md:53-53]().
*   **100+ Data Connectors:** Native integration with DBnomics, Polygon, FRED, and AkShare, plus a custom API mapping wizard [README.md:54-54]().
*   **Real-Time Trading:** WebSocket-based connectivity for crypto (Kraken, HyperLiquid) and 16+ equity brokers [README.md:55-55]().
*   **Global Intelligence:** Maritime AIS tracking, geopolitical conflict monitoring, and relationship mapping [README.md:57-57]().

Sources: [README.md:42-60]()

## High-Level Architecture

The system follows a layered design pattern centered around the **DataHub**, a high-performance pub/sub message bus. The build system enforces a pinned toolchain including **Qt 6.8.3**, **CMake 3.27**, and specific compiler versions (MSVC 19.40+, GCC 12.3+, Clang 15.0+) to ensure performance and stability [fincept-qt/CMakeLists.txt:58-77]().

### System Entity Map: From Logic to Code

The following diagram bridges the conceptual "Natural Language Space" to the "Code Entity Space" by mapping system functions to their primary C++ classes and Python scripts.

**Architecture and Code Entity Mapping**

```mermaid
graph TB
    subgraph UI_Space["UI & Orchestration (C++/Qt6)"]
        MainWindow["MainWindow"]
        TerminalShell["fincept::TerminalShell"]
        WindowFrame["fincept::WindowFrame"]
        ThemeManager["fincept::ThemeManager"]
    end

    subgraph Messaging_Space["Data & Communication"]
        DataHub["fincept::datahub::DataHub"]
        TopicPolicy["fincept::datahub::TopicPolicy"]
        Producer["fincept::datahub::Producer"]
    end

    subgraph Runtime_Space["Execution Runtimes"]
        PythonSetup["fincept::PythonSetupManager"]
        McpInit["fincept::mcp::McpInit"]
        MigrationRunner["fincept::storage::MigrationRunner"]
        SessionManager["fincept::SessionManager"]
    end

    subgraph Python_Logic["Analytics & AI (Python 3.11.9)"]
        AgentCore["finagent_core"]
        QuantLab["ai_quant_lab"]
        YFinance["yfinance_data.py"]
    end

    %% Relationships
    MainWindow --> TerminalShell
    TerminalShell --> WindowFrame
    WindowFrame --> ThemeManager
    
    MainWindow --> DataHub
    DataHub --> TopicPolicy
    Producer --> DataHub

    MainWindow --> PythonSetup
    PythonSetup --> AgentCore
    PythonSetup --> QuantLab
    
    MainWindow --> McpInit
    MainWindow --> MigrationRunner
    MainWindow --> SessionManager
```

Sources: [fincept-qt/src/app/main.cpp:1-90](), [fincept-qt/CMakeLists.txt:36-49]()

## DataHub: The Central Nervous System

The `DataHub` [fincept-qt/src/app/main.cpp:57-57]() is the architectural backbone of Fincept Terminal. It decouples data producers (APIs, WebSockets, Scrapers) from consumers (UI Widgets, AI Agents, Alarms). It utilizes a `TopicPolicy` [fincept-qt/src/app/main.cpp:58-58]() to manage data flow characteristics like TTL and interval coalescing.

**DataHub Pub/Sub Flow**

```mermaid
sequenceDiagram
    participant P as fincept::datahub::Producer
    participant DH as fincept::datahub::DataHub
    participant TP as fincept::datahub::TopicPolicy
    participant C as Consumer (Widget/Agent)

    Note over P, C: Topic: "market:quote:AAPL"
    
    P->>DH: publish("market:quote:AAPL", jsonData)
    DH->>TP: check_policy("market:quote:AAPL")
    
    alt Coalesce Active
        TP-->>DH: Hold (within coalesce_within_ms)
    else Policy Allowed
        TP-->>DH: Dispatch
        DH->>C: onDataReceived(topic, data)
    end
```

**Key DataHub Disciplines:**
*   **D1 (No Blocking):** Data producers must never block the UI thread; all network/heavy logic occurs in worker threads or via `PythonRunner`.
*   **D4 (Topic Registry):** Every data stream must follow a strict naming convention (e.g., `ws:*` for WebSockets, `econ:*` for economic data).

Sources: [fincept-qt/src/app/main.cpp:57-60](), [README.md:54-55]()

## Python Runtime & Dual Environment Strategy

To handle versioning requirements across various financial libraries, the system manages embedded Python environments via `PythonSetupManager` [fincept-qt/src/app/main.cpp:27-27]().

| Environment | Purpose | Key Libraries |
| :--- | :--- | :--- |
| `venv-numpy1` | Legacy Financial Analytics | `vectorbt`, `PyPortfolioOpt`, `QuantLib` |
| `venv-numpy2` | Modern AI & Machine Learning | `torch`, `scikit-learn`, `agno`, `langchain` |

**Runtime Execution Flow**

```mermaid
graph LR
    subgraph CPP["C++ Application"]
        Request["PythonRunner::runScript()"]
        Queue["Concurrency Queue (Max 3)"]
    end

    subgraph Routing["Environment Router"]
        VenvSelect{"Identify Library<br/>Dependencies"}
    end

    subgraph Execution["Subprocess Execution"]
        V1["venv-numpy1"]
        V2["venv-numpy2"]
    end

    Request --> Queue
    Queue --> VenvSelect
    VenvSelect -->|Legacy| V1
    VenvSelect -->|ML/AI| V2
    V1 --> Output["Line Protocol (TOKEN:/DONE:)"]
    V2 --> Output
    Output --> CPP
```

Sources: [fincept-qt/src/app/main.cpp:27-27](), [README.md:52-53]()

## Application Entrypoint and Initialization

The application lifecycle begins in `main.cpp`, which orchestrates the following sequence:
1.  **TLS Backend:** Forces OpenSSL as the TLS backend across all platforms for stability [fincept-qt/src/app/main.cpp:151-160]().
2.  **Environment Check:** `PythonSetupManager` verifies the existence of required Python virtual environments [fincept-qt/src/app/main.cpp:27-27]().
3.  **Database Migration:** `MigrationRunner` executes SQLite schema updates to ensure the local persistence layer is up to date [fincept-qt/src/app/main.cpp:76-76]().
4.  **Service Initialization:** Spawns core services including `MarketDataService`, `NewsService`, `AgentService`, and various regional data adapters [fincept-qt/src/app/main.cpp:33-56]().
5.  **Lifecycle Management:** `InstanceLock` handles secondary instance requests by signaling the primary window to open a new `WindowFrame` [fincept-qt/src/app/main.cpp:121-131]().

## Next Steps

This overview provides the high-level technical context for Fincept Terminal. For detailed implementation specifics, refer to the following pages:

*   **[Installation & Setup](2.1):** Toolchain versions and automated setup scripts.
*   **[DataHub Architecture](3.3):** Detailed topic registry and pub/sub policies.
*   **[AI Agents & Personas](5.5):** The `finagent_core` framework and streaming protocol.
*   **[Build System & CI/CD](10.3):** CMake presets and multi-platform deployment.

Sources: [README.md:1-27](), [fincept-qt/src/app/main.cpp:1-160]()

---

