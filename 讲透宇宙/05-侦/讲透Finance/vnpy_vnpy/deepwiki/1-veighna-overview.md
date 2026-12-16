<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 1 VeighNa Overview · fetched 2026-11-12 -->

# VeighNa Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_ENG.md](README_ENG.md)
- [docs/community/info/contribution.md](docs/community/info/contribution.md)
- [docs/index.rst](docs/index.rst)
- [examples/veighna_trader/run.py](examples/veighna_trader/run.py)
- [tests/alpha/test_dataproxy.py](tests/alpha/test_dataproxy.py)
- [vnpy/__init__.py](vnpy/__init__.py)

</details>



VeighNa is an open-source, Python-based quantitative trading framework designed for professional traders, quantitative researchers, and financial institutions [README.md:1-17](). It provides a robust, production-ready foundation that spans multi-asset trading connectivity, event-driven orchestration, artificial intelligence factor research via `vnpy.alpha` [README.md:35-38](), algorithmic execution, and rich graphical user interfaces [README.md:85-88]().

This wiki page serves as the parent overview for the VeighNa introductory modules. Below are summaries of the core startup workflows and plugin ecosystems, with links to detailed child pages.

---

## 1.1. Installation and Setup

Getting started with VeighNa requires setting up a compatible Python environment (Python 3.10 through 3.13) [README.md:12]() across operating systems such as Windows, Linux, or macOS. Core numeric and technical analysis dependencies—including NumPy and TA-Lib—must be compiled or installed correctly depending on the target platform. VeighNa uses modern packaging standards via `pyproject.toml` and dependency managers like `uv` or `pip` to streamline environment provisioning and configuration.

For step-by-step instructions on setting up your compiler toolchains, installing TA-Lib bindings, configuring global system settings, and running install scripts, see [Installation and Setup](#1.1).

Sources: `README.md:10-15]`, `README_ENG.md:10-15]`, `pyproject.toml:14-24`

---

## 1.2. Quick Start Guide

Once the environment and dependencies are configured, users can quickly launch the VeighNa Trader graphical workspace or execute headless scripts. The repository provides out-of-the-box launcher scripts such as `examples/veighna_trader/run.py`, which initializes the event engine, main engine, gateways (such as CTP), and applications (such as CTA Strategy and Data Manager) [examples/veighna_trader/run.py:42-92]().

```mermaid
graph TB
    subgraph "Quick Start Execution"
        RunScript["run.py<br/>examples/veighna_trader/run.py"]
        CreateQApp["create_qapp()<br/>Qt Application Layer"]
        EventEngine["EventEngine<br/>vnpy.event.engine"]
        MainEngine["MainEngine<br/>vnpy.trader.engine"]
        MainWindow["MainWindow<br/>vnpy.trader.ui"]
        
        RunScript -->|"1. Initialize"| CreateQApp
        RunScript -->|"2. Create"| EventEngine
        EventEngine -->|"3. Pass Engine"| MainEngine
        MainEngine -->|"4. Bind UI"| MainWindow
    end
```

For a comprehensive walkthrough on launching VeighNa Trader, connecting to test or production gateways, configuring accounts, and executing initial trades using UI and `no_ui` scripts, see [Quick Start Guide](#1.2).

Sources: `examples/veighna_trader/run.py:42-92]`, `README.md:85-86]`

---

## 1.3. Module Ecosystem

VeighNa adopts a modular, plugin-based architecture built around `MainEngine`. Exchange connectivity (Gateways), trading logic (Apps), database adapters (Databases), and historical market data providers (Datafeeds) are packaged as independent extensions that register dynamically onto the core orchestration engine.

```mermaid
graph LR
    subgraph "MainEngine Orchestration"
        MainEngine["MainEngine<br/>vnpy.trader.engine.MainEngine"]
        
        Gateways["Gateways<br/>vnpy_ctp / vnpy_ib"]
        Apps["Applications<br/>vnpy_ctastrategy / vnpy_algotrading"]
        Databases["Databases<br/>vnpy_sqlite / vnpy_taos"]
        Datafeeds["Datafeeds<br/>vnpy_rqdata / vnpy_xt"]
        
        MainEngine -->|"add_gateway()"| Gateways
        MainEngine -->|"add_app()"| Apps
        MainEngine -->|"register driver"| Databases
        MainEngine -->|"register provider"| Datafeeds
    end
```

For an exhaustive overview of available gateway connectors (domestic and international markets), strategy applications, database drivers, datafeed plugins, and how they hook into `MainEngine`, see [Module Ecosystem](#1.3).

Sources: `README.md:87-160]`, `examples/veighna_trader/run.py:52-83]`

---

