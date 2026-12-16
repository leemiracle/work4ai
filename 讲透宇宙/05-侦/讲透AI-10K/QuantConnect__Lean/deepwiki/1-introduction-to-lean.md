<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 1 Introduction to LEAN · fetched 2026-11-19 -->

# Introduction to LEAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.travis.yml](.travis.yml)
- [.vs/readme.md](.vs/readme.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/launch_research.sh](.vscode/launch_research.sh)
- [.vscode/readme.md](.vscode/readme.md)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj](Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj)
- [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj](Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj)
- [Algorithm.Python/QuantConnect.Algorithm.Python.csproj](Algorithm.Python/QuantConnect.Algorithm.Python.csproj)
- [Algorithm.Python/readme.md](Algorithm.Python/readme.md)
- [Algorithm/QuantConnect.Algorithm.csproj](Algorithm/QuantConnect.Algorithm.csproj)
- [AlgorithmFactory/DebuggerHelper.cs](AlgorithmFactory/DebuggerHelper.cs)
- [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj](AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj)
- [Common/QuantConnect.csproj](Common/QuantConnect.csproj)
- [Dockerfile](Dockerfile)
- [Engine/DataFeeds/BaseDataExchange.cs](Engine/DataFeeds/BaseDataExchange.cs)
- [Engine/DataFeeds/Enumerators/EnqueueableEnumerator.cs](Engine/DataFeeds/Enumerators/EnqueueableEnumerator.cs)
- [Engine/DataFeeds/Enumerators/SubscriptionDataEnumerator.cs](Engine/DataFeeds/Enumerators/SubscriptionDataEnumerator.cs)
- [Engine/DataFeeds/SubscriptionUtils.cs](Engine/DataFeeds/SubscriptionUtils.cs)
- [Engine/DataFeeds/WorkScheduling/BaseWorkScheduler.cs](Engine/DataFeeds/WorkScheduling/BaseWorkScheduler.cs)
- [Engine/DataFeeds/WorkScheduling/WeightedWorkQueue.cs](Engine/DataFeeds/WorkScheduling/WeightedWorkQueue.cs)
- [Engine/DataFeeds/WorkScheduling/WeightedWorkScheduler.cs](Engine/DataFeeds/WorkScheduling/WeightedWorkScheduler.cs)
- [Engine/DataFeeds/WorkScheduling/WorkItem.cs](Engine/DataFeeds/WorkScheduling/WorkItem.cs)
- [Engine/QuantConnect.Lean.Engine.csproj](Engine/QuantConnect.Lean.Engine.csproj)
- [Indicators/QuantConnect.Indicators.csproj](Indicators/QuantConnect.Indicators.csproj)
- [QuantConnect.Lean.sln](QuantConnect.Lean.sln)
- [Report/QuantConnect.Report.csproj](Report/QuantConnect.Report.csproj)
- [Research/BasicCSharpQuantBookTemplate.ipynb](Research/BasicCSharpQuantBookTemplate.ipynb)
- [Research/BasicQuantBookTemplate.ipynb](Research/BasicQuantBookTemplate.ipynb)
- [Research/Initialize.csx](Research/Initialize.csx)
- [Research/KitchenSinkCSharpQuantBookTemplate.ipynb](Research/KitchenSinkCSharpQuantBookTemplate.ipynb)
- [Research/KitchenSinkQuantBookTemplate.ipynb](Research/KitchenSinkQuantBookTemplate.ipynb)
- [Research/QuantConnect.Research.csproj](Research/QuantConnect.Research.csproj)
- [Research/readme.md](Research/readme.md)
- [Tests/Engine/DataFeeds/BaseDataExchangeTests.cs](Tests/Engine/DataFeeds/BaseDataExchangeTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/EnqueableEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/EnqueableEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/Enumerators/SubscriptionDataEnumeratorTests.cs](Tests/Engine/DataFeeds/Enumerators/SubscriptionDataEnumeratorTests.cs)
- [Tests/Engine/DataFeeds/SubscriptionUtilsTests.cs](Tests/Engine/DataFeeds/SubscriptionUtilsTests.cs)
- [Tests/QuantConnect.Tests.csproj](Tests/QuantConnect.Tests.csproj)
- [ci_build_stubs.sh](ci_build_stubs.sh)
- [readme.md](readme.md)

</details>



## Purpose and Scope
This document provides a high-level overview of the LEAN Algorithmic Trading Engine, covering its core architecture, major system components, execution modes (backtesting and live trading), and language integrations. It is intended for software engineers and quantitative developers seeking a technical understanding of LEAN's codebase organization and subsystem interactions.

Sources: [readme.md:1-25](), [Common/QuantConnect.csproj:1-15]()

---

## What is LEAN?
LEAN is an institutional-grade, event-driven algorithmic trading engine designed for quantitative research, backtesting, and live execution. Built primarily in C# (.NET 10.0) with robust Python interoperability via Python.NET, LEAN offers a modular architecture where every subsystem is pluggable and replaceable through defined interfaces.

### Core Architectural Principles
- **Event-Driven Engine**: Processes market data ticks, bars, and custom data via an asynchronous or synchronous subscription stream managed by `AlgorithmManager` and `SubscriptionSynchronizer`.
- **Unified Backtesting and Live Trading**: Employs identical algorithm logic and API wrappers across historical simulation and real-time live trading brokerages.
- **Modular Dependency Injection**: Uses component containers (`LeanEngineSystemHandlers`, `LeanEngineAlgorithmHandlers`) and composition patterns to wire up database handlers, data feeds, and transaction managers.

Sources: [readme.md:22-50](), [Common/QuantConnect.csproj:1-10](), [Engine/QuantConnect.Lean.Engine.csproj:1-26]()

---

## Core Capabilities and Asset Classes
LEAN supports multi-asset algorithmic trading out of the box, handling equities, options, futures, forex, crypto, and CFDs across multiple data resolutions (tick, second, minute, hour, daily).

| Capability | Component / Project | Implementation Details |
|------------|---|---|
| **Asset Classes** | `QuantConnect.Common` | Asset models for Equity, Option, Future, Forex, Crypto, Index, and CFD [Common/QuantConnect.csproj:5-15]() |
| **Technical Indicators** | `QuantConnect.Indicators` | Over 200 technical indicators, candlestick patterns, and option pricing models [Indicators/QuantConnect.Indicators.csproj:1-15]() |
| **Algorithm Framework** | `QuantConnect.Algorithm.Framework` | Modular Alpha, Portfolio Construction, Execution, Risk Management, and Universe Selection models [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj:1-16]() |
| **Research Environment** | `QuantConnect.Research` | Jupyter notebooks and `QuantBook` API integration for interactive analysis [Research/QuantConnect.Research.csproj:1-14]() |
| **Reporting & Diagnostics** | `QuantConnect.Report` | Trade analysis, drawdown calculations, and HTML performance report generation [Report/QuantConnect.Report.csproj:1-15]() |

Sources: [Common/QuantConnect.csproj:1-15](), [Indicators/QuantConnect.Indicators.csproj:1-15](), [Algorithm.Framework/QuantConnect.Algorithm.Framework.csproj:1-16](), [Research/QuantConnect.Research.csproj:1-14](), [Report/QuantConnect.Report.csproj:1-15]()

---

## System Architecture Overview (Code Entity Mapping)
The following diagram bridges the natural language concepts of LEAN's architecture to the underlying C# classes and project namespaces (`QuantConnect.Lean.Engine`, `QuantConnect.Algorithm`, `QuantConnect.Common`).

Title: LEAN System Component to Code Entity Mapping
```mermaid
graph TB
    subgraph "LauncherNamespace"
        Program["Program.cs<br/>Main()"]
    end

    subgraph "EngineNamespace"
        EngineClass["Engine.cs<br/>Engine.Run()"]
        AlgoMgr["AlgorithmManager.cs<br/>AlgorithmManager.Run()"]
        SysHandlers["LeanEngineSystemHandlers.cs"]
        AlgoHandlers["LeanEngineAlgorithmHandlers.cs"]
    end

    subgraph "AlgorithmNamespace"
        IAlgo["IAlgorithm<br/>(interface)"]
        BaseAlgo["QCAlgorithm.cs<br/>(base class)"]
    end

    subgraph "CommonNamespace"
        Config["QuantConnect.Configuration<br/>Config.cs"]
        Logging["QuantConnect.Logging<br/>Log.cs"]
    end

    Program -->|Initializes| SysHandlers
    Program -->|Initializes| AlgoHandlers
    Program -->|Starts| EngineClass
    EngineClass -->|Orchestrates| AlgoMgr
    AlgoMgr -->|Executes| IAlgo
    IAlgo -->|Inherits| BaseAlgo
    EngineClass -->|Uses| Config
    EngineClass -->|Uses| Logging
```
Sources: [Common/QuantConnect.csproj:1-15](), [Engine/QuantConnect.Lean.Engine.csproj:1-26](), [Algorithm/QuantConnect.Algorithm.csproj:1-16]()

---

## Execution Flow and Data Pipeline
LEAN orchestrates algorithm execution through a multi-threaded engine loop that coordinates data feeds, brokerage order execution, and algorithm time steps.

Title: LEAN Execution and Data Flow Sequence
```mermaid
sequenceDiagram
    participant User as "User/CLI"
    participant Launcher as "Program.cs"
    participant Engine as "Engine.cs"
    participant AlgoMgr as "AlgorithmManager.cs"
    participant Algo as "QCAlgorithm"
    participant Feed as "IDataFeed"

    User->>Launcher: "Execute start command"
    Launcher->>Engine: "Engine.Run(job, algorithmManager)"
    Engine->>AlgoMgr: "Initialize algorithm instance"
    AlgoMgr->>Algo: "Initialize()"
    
    loop "Time-Step / Event Loop"
        Feed->>AlgoMgr: "Provide Slice data packet"
        AlgoMgr->>Algo: "OnData(slice)"
        Algo->>AlgoMgr: "Submit orders / Update portfolio"
    end
    
    AlgoMgr->>Algo: "OnEndOfAlgorithm()"
```
Sources: [Engine/QuantConnect.Lean.Engine.csproj:1-26](), [Algorithm/QuantConnect.Algorithm.csproj:1-16]()

---

## Language Integration: C# and Python
LEAN supports algorithm development in both C# and Python:
- **C# Algorithms**: Compiled into assemblies (e.g., `QuantConnect.Algorithm.CSharp.dll`) and dynamically loaded via reflection in `QuantConnect.AlgorithmFactory` [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj:1-14](), [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj:1-15]().
- **Python Algorithms**: Executed within the same process via `QuantConnect.pythonnet`, mapping Python algorithm scripts directly to .NET base classes using wrapper classes like `AlgorithmPythonWrapper` [Algorithm.Python/QuantConnect.Algorithm.Python.csproj:1-14](), [Common/QuantConnect.csproj:38]().

Sources: [Algorithm.CSharp/QuantConnect.Algorithm.CSharp.csproj:1-14](), [Algorithm.Python/QuantConnect.Algorithm.Python.csproj:1-14](), [AlgorithmFactory/QuantConnect.AlgorithmFactory.csproj:1-15](), [Common/QuantConnect.csproj:38]()

---

## Quality Assurance and Testing Infrastructure
Reliability is enforced through a rigorous testing framework encompassing unit tests, regression tests, and automated CI pipelines:
- **Unit Tests**: Over 12,000 unit tests housed in `QuantConnect.Tests.csproj` validating individual indicators, data structures, and brokerages [Tests/QuantConnect.Tests.csproj:1-16]().
- **Regression Tests**: Automated verification suites checking historical algorithm output against deterministic golden datasets [readme.md:9]().

Sources: [Tests/QuantConnect.Tests.csproj:1-16](), [readme.md:9]()

---

