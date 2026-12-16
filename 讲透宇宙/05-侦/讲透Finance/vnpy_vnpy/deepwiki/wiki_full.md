# Page: VeighNa Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [docs/community/install/mac_install.md](docs/community/install/mac_install.md)
- [docs/community/install/ubuntu_install.md](docs/community/install/ubuntu_install.md)
- [docs/community/install/windows_install.md](docs/community/install/windows_install.md)
- [install.bat](install.bat)
- [install.sh](install.sh)
- [install_osx.sh](install_osx.sh)
- [pyproject.toml](pyproject.toml)
- [tests/alpha/test_expression.py](tests/alpha/test_expression.py)
- [vnpy/alpha/dataset/factor_performance.py](vnpy/alpha/dataset/factor_performance.py)

</details>



## Purpose and Scope

This document provides comprehensive instructions for installing and configuring VeighNa on supported platforms. It covers system requirements, installation procedures for Windows, Linux, and macOS, core dependencies, and initial setup verification.

For information about launching VeighNa Trader and connecting to trading gateways, see [Quick Start Guide](#1.2). For details on available modules and extensions, see [Module Ecosystem](#1.3).

---

## System Requirements

VeighNa requires specific system and Python configurations to function properly:

| Component | Requirement |
|-----------|-------------|
| **Python Version** | 3.10+ (64-bit) |
| **Operating Systems** | Windows 10/11, Windows Server 2019, Ubuntu, macOS (Intel/M-series) |
| **Architecture** | 64-bit only |
| **Memory** | Minimum 4GB RAM (8GB+ recommended for backtesting) |
| **Disk Space** | 2GB+ for full installation with dependencies |

Sources: `pyproject.toml:24](), [docs/community/install/windows_install.md:3-6](), [docs/community/install/ubuntu_install.md:5-6](), [docs/community/install/mac_install.md:16-21]()

---

## Installation Overview

VeighNa offers multiple installation pathways depending on the target operating system and user experience level:

```mermaid
graph TD
    Start["User Needs<br/>VeighNa Installation"]
    
    Platform{"Operating<br/>System?"}
    
    WindowsChoice{"Windows User<br/>Experience Level?"}
    
    Studio["VeighNa Studio<br/>One-Click Install"]
    ManualWin["Manual Windows<br/>Install"]
    ManualLinux["Manual Linux<br/>Install"]
    ManualMac["Manual macOS<br/>Install"]
    
    StudioResult["VeighNa Studio<br/>+ Python 3.10<br/>+ VeighNa Station<br/>+ All Dependencies"]
    
    ManualResult["VeighNa Core<br/>+ Selected Modules<br/>Custom Configuration"]
    
    Start --> Platform
    Platform -->|"Windows"| WindowsChoice
    Platform -->|"Linux/Ubuntu"| ManualLinux
    Platform -->|"macOS"| ManualMac
    
    WindowsChoice -->|"Beginner/<br/>Quick Setup"| Studio
    WindowsChoice -->|"Advanced/<br/>Custom Setup"| ManualWin
    
    Studio --> StudioResult
    ManualWin --> ManualResult
    ManualLinux --> ManualResult
    ManualMac --> ManualResult
```

Sources: `docs/community/install/windows_install.md:10-18](), [docs/community/install/ubuntu_install.md:12-40](), [docs/community/install/mac_install.md:14-48]()

---

## Installation Scripts and Components

VeighNa provides platform-specific automation scripts that manage dependencies like `ta-lib` and compiler setups:

```mermaid
graph LR
    subgraph "Windows Installation"
        B1["install.bat"] --> PipUpgrade1["pip install --upgrade pip wheel"]
        PipUpgrade1 --> TaLib1["ta-lib==0.6.4 prebuilt wheel"]
        TaLib1 --> VnpyInstall1["pip install ."]
    end
    
    subgraph "Linux Installation"
        S1["install.sh"] --> PipUpgrade2["pip install --upgrade pip wheel"]
        PipUpgrade2 --> TaLibBuild["Build ta-lib from source"]
        TaLibBuild --> Locale["locale-gen zh_CN.GB18030"]
        Locale --> VnpyInstall2["pip install ."]
    end
    
    subgraph "macOS Installation"
        M1["install_osx.sh"] --> PipUpgrade3["pip install --upgrade pip wheel"]
        PipUpgrade3 --> Homebrew["brew install ta-lib"]
        Homebrew --> VnpyInstall3["pip install ."]
    end
```

Sources: `install.bat:1-16](), [install.sh:1-40](), [install_osx.sh:1-29]()

---

## Core Dependencies

The following table lists critical dependencies defined in the project configuration:

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **GUI Framework** | `PySide6` | 6.8.2.1 | Qt-based user interface |
| **Charting** | `pyqtgraph` | >=0.13.7 | Real-time chart display |
| **Data Processing** | `numpy` | >=2.2.3 | Numerical computations |
| | `pandas` | >=2.2.3 | Data structure manipulation |
| **Technical Analysis** | `ta-lib` | >=0.6.4 | Technical indicators |
| **Optimization** | `deap` | >=1.4.2 | Genetic algorithm optimization |
| **Communication** | `pyzmq` | >=26.3.0 | RPC inter-process communication |
| **Logging** | `loguru` | >=0.7.3 | Enhanced logging functionality |
| **AI/ML (Optional)** | `polars` | >=1.26.0 | High-performance data processing |
| | `scikit-learn` | >=1.6.1 | Machine learning algorithms |
| | `lightgbm` | >=4.6.0 | Gradient boosting models |
| | `torch` | >=2.6.0 | Deep learning framework |

Sources: `pyproject.toml:25-53]()

---

## VeighNa Studio Installation (Windows Only)

VeighNa Studio is an all-in-one Python distribution designed for quantitative trading, integrating Python 3.10, the VeighNa framework, and VeighNa Station.

### Installation Steps

1. **Download VeighNa Studio**
   - Visit the [VeighNa official website](https://www.vnpy.com/) to download the installer package.

2. **Run Installer**
   - Right-click the installer and select **"Run as Administrator"**.
   - Use the default installation path: `C:\veighna_studio` [docs/community/install/windows_install.md:31]().

3. **Verify Installation**
   - Launch **VeighNa Station** from the desktop shortcut.
   - Verify Python execution in the command line: `python --version` (should be 3.10.x) [docs/community/install/windows_install.md:45-49]().

Sources: `docs/community/install/windows_install.md:10-41]()

---

## Manual Installation - Windows

### Prerequisites

1. **Install Python 3.10 (64-bit)**
   - Download from [Python.org](https://www.python.org/downloads/windows/).
   - Check **"Add Python 3.10 to PATH"** during setup [docs/community/install/windows_install.md:127-129]().

### Installation Steps

1. **Download Source Code**
   - Download the `.zip` release from [GitHub](https://github.com/vnpy/vnpy/releases).

2. **Run Installation Script**
   ```cmd
   cd path\to\vnpy-source
   install.bat
   ```
   This script upgrades `pip`, installs `ta-lib` from the VeighNa PyPI index, and installs the `vnpy` package [install.bat:9-16]().

Sources: `docs/community/install/windows_install.md:117-148](), [install.bat:1-16]()

---

## Manual Installation - Linux (Ubuntu)

### Prerequisites

1. **Install Build Tools**
   ```bash
   sudo apt-get update
   sudo apt-get install build-essential
   ```
   Required for compiling C++ gateway extensions [docs/community/install/ubuntu_install.md:25-30]().

### Installation Steps

1. **Download and Extract**
   - Download the `.tar.gz` release and extract it using `tar -xf` [docs/community/install/ubuntu_install.md:14-21]().

2. **Run Installation Script**
   ```bash
   sudo bash install.sh
   ```
   The script automates `ta-lib` source compilation and locale generation for `zh_CN.GB18030` [install.sh:13-37]().

Sources: `docs/community/install/ubuntu_install.md:1-57](), [install.sh:1-40]()

---

## Manual Installation - macOS

### Prerequisites

1. **Install Homebrew** and use it to install the `ta-lib` C++ library:
   ```bash
   brew install ta-lib
   ```
   [docs/community/install/mac_install.md:23-27](), [install_osx.sh:13-17]()

### Installation Steps

1. **Run Installation Script**
   ```bash
   bash install_osx.sh
   ```
   This script handles `pip` upgrades, `numpy` installation, `ta-lib` Python wrapper installation, and the core `vnpy` setup [install_osx.sh:10-29]().

2. **CTP Gateway Support**
   Mac users (Intel and Apple Silicon) must clone and compile the `vnpy_ctp` gateway manually due to the framework structure requirements [docs/community/install/mac_install.md:58-73]().

Sources: `docs/community/install/mac_install.md:12-81](), [install_osx.sh:1-29]()

---

## Post-Installation Configuration

### Example Run Script

After installation, create a `run.py` script to initialize the event engine, main engine, gateways, applications, and graphical user interface:

```python
from vnpy.event import EventEngine
from vnpy.trader.engine import MainEngine
from vnpy.trader.ui import MainWindow, create_qapp
from vnpy_ctp import CtpGateway
from vnpy_ctastrategy import CtaStrategyApp

def main():
    qapp = create_qapp()
    event_engine = EventEngine()
    main_engine = MainEngine(event_engine)
    
    main_engine.add_gateway(CtpGateway)
    main_engine.add_app(CtaStrategyApp)
    
    main_window = MainWindow(main_engine, event_engine)
    main_window.showMaximized()
    qapp.exec()

if __name__ == "__main__":
    main()
```

Sources: `docs/community/install/mac_install.md:91-119](), [docs/community/install/ubuntu_install.md:62-70]()

### System Interaction Diagram

This diagram maps the high-level startup process to specific code entities and engine classes.

```mermaid
graph TD
    subgraph "Application Entry"
        Script["run.py"] --> CreateApp["create_qapp()"]
    end

    subgraph "Core Engines"
        CreateApp --> EE["EventEngine()"]
        EE --> ME["MainEngine(event_engine)"]
    end

    subgraph "Component Registration"
        ME --> AddG["MainEngine.add_gateway(CtpGateway)"]
        ME --> AddA["MainEngine.add_app(CtaStrategyApp)"]
    end

    subgraph "User Interface"
        AddA --> MW["MainWindow(main_engine, event_engine)"]
        MW --> Show["MainWindow.showMaximized()"]
        Show --> Exec["qapp.exec()"]
    end
```

Sources: `docs/community/install/mac_install.md:91-119](), [docs/community/install/ubuntu_install.md:62-70]()

---

## Troubleshooting

### Common Platform Issues

| Platform | Issue | Resolution |
|----------|-------|------------|
| **Linux** | `command 'gcc' failed` | Install Python dev headers: `sudo apt-get install python3-dev` [docs/community/install/ubuntu_install.md:81-86](). |
| **Linux** | `Qt platform plugin "xcb" error` | Install xinerama: `sudo apt-get install libxcb-xinerama0` [docs/community/install/ubuntu_install.md:87-94](). |
| **macOS** | `thosttraderapi_se` untrusted | Manually open the `.framework` files in Finder to add to system trust list [docs/community/install/mac_install.md:82-88](). |
| **Windows** | `ta-lib` build error | Use the prebuilt wheel from the VeighNa index [install.bat:13](). |

Sources: `docs/community/install/ubuntu_install.md:78-94](), [docs/community/install/mac_install.md:82-88](), [install.bat:13]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ENG.md](README_ENG.md)
- [docs/community/info/contribution.md](docs/community/info/contribution.md)
- [examples/candle_chart/run.py](examples/candle_chart/run.py)
- [examples/client_server/run_client.py](examples/client_server/run_client.py)
- [examples/client_server/run_server.py](examples/client_server/run_server.py)
- [examples/no_ui/run.py](examples/no_ui/run.py)
- [examples/veighna_trader/demo_script.py](examples/veighna_trader/demo_script.py)
- [examples/veighna_trader/run.py](examples/veighna_trader/run.py)
- [tests/alpha/test_dataproxy.py](tests/alpha/test_dataproxy.py)

</details>



## Purpose and Scope

This guide walks through launching the VeighNa Trader application, connecting to a trading gateway, and executing basic trading operations. It covers both the standard graphical user interface (GUI) mode via `examples/veighna_trader/run.py` and the script-based (CLI) daemon mode via `examples/no_ui/run.py` for automated headless workflows.

Sources: `[examples/veighna_trader/run.py:1-92]()`, `[examples/no_ui/run.py:1-131]()`

---

## Creating a Startup Script

VeighNa Trader is initialized via an orchestration script that instantiates `EventEngine`, `MainEngine`, and registers required gateways and applications.

### GUI Startup Script Structure

The graphical initialization configures the Qt application lifecycle and mounts core components:

```python
from vnpy.event import EventEngine
from vnpy.trader.engine import MainEngine
from vnpy.trader.ui import MainWindow, create_qapp

from vnpy_ctp import CtpGateway
from vnpy_ctastrategy import CtaStrategyApp
from vnpy_datamanager import DataManagerApp

def main():
    qapp = create_qapp()
    event_engine = EventEngine()
    main_engine = MainEngine(event_engine)
    
    main_engine.add_gateway(CtpGateway)
    main_engine.add_app(CtaStrategyApp)
    main_engine.add_app(DataManagerApp)
    
    main_window = MainWindow(main_engine, event_engine)
    main_window.showMaximized()
    qapp.exec()
```

*   `create_qapp()`: Initializes the global `QtWidgets.QApplication`, loads style sheets, configures fonts, and installs exception handlers `[vnpy/trader/ui/qt.py:21-71]()`.
*   `MainEngine.add_gateway(gateway_class)`: Registers a gateway integration class `[examples/veighna_trader/run.py:52]()`.
*   `MainEngine.add_app(app_class)`: Registers a modular trading application `[examples/veighna_trader/run.py:69-79]()`.

Sources: `[examples/veighna_trader/run.py:42-88]()`, `[vnpy/trader/ui/qt.py:21-71]()`

---

## System Orchestration Architecture

This diagram bridges natural language concepts to concrete code entities involved in bootstrapping the system.

```mermaid
graph TB
    subgraph "UI Layer"
        MA["MainWindow [vnpy/trader/ui/mainwindow.py]"]
        QAPP["create_qapp() [vnpy/trader/ui/qt.py]"]
    end

    subgraph "Core Engines"
        ME["MainEngine [vnpy/trader/engine.py]"]
        EE["EventEngine [vnpy/event/engine.py]"]
    end

    subgraph "Plug-in Components"
        GW["CtpGateway [vnpy_ctp]"]
        APP["CtaStrategyApp [vnpy_ctastrategy]"]
    end

    QAPP --> MA
    EE --> ME
    ME --> GW
    ME --> APP
    MA --> ME
    MA --> EE
```

Sources: `[examples/veighna_trader/run.py:42-88]`, `[vnpy/trader/ui/qt.py:21-26]`, `[vnpy/trader/engine.py:1-50]()`

---

## Connecting to a Gateway

Gateways handle protocol translation between VeighNa's internal data structures and external exchange APIs (such as CTP via `vnpy_ctp`).

### Connection Configuration & Execution
1.  **Define Credentials**: Create a configuration dictionary containing broker IDs, user IDs, passwords, and front addresses `[examples/no_ui/run.py:25-34]()`.
2.  **Invoke Connection**: Call `main_engine.connect(setting, "CTP")` `[examples/no_ui/run.py:78]()`.
3.  **Event Notification**: Log events and connection status updates are emitted via the `EventEngine` to the UI log monitors or terminal printers.

Sources: `[examples/no_ui/run.py:25-34]`, `[examples/no_ui/run.py:78-79]()`

---

## Executing First Trades

Order routing follows a strict path from user interaction down to the gateway socket layer.

### Order Data Flow Diagram

```mermaid
sequenceDiagram
    participant UI as TradingWidget [vnpy/trader/ui/widget.py]
    participant ME as MainEngine [vnpy/trader/engine.py]
    participant GW as CtpGateway [vnpy_ctp]
    participant EE as EventEngine [vnpy/event/engine.py]

    UI->>ME: send_order(OrderRequest)
    ME->>GW: send_order(OrderRequest)
    GW-->>ME: vt_orderid
    Note over GW: Transmission to Exchange API
    GW->>EE: put(Event(EVENT_ORDER, OrderData))
    EE->>UI: process_order_event(Event)
    Note over UI: Update Order Status Table
```

### Manual Execution Steps
1.  Subscribe to target instruments using the exchange and symbol specifier.
2.  Input order attributes (Direction, Offset, Price, Volume) in `TradingWidget`.
3.  Submit order to trigger `MainEngine.send_order()`.
4.  Monitor state transitions from `提交中` (Submitting) to `全部成交` (All Traded) through `EVENT_ORDER` event callbacks.

Sources: `[examples/veighna_trader/run.py:52]`, `[vnpy/trader/engine.py:100-150]()`

---

## Script-Based (CLI) Mode

For unattended production trading, scripts like `examples/no_ui/run.py` run headless within a supervisor process or multi-processing wrapper.

### Automated Child Process Execution
1.  **Initialize Headless Engines**: Instantiate `EventEngine` and `MainEngine` without graphical dependencies `[examples/no_ui/run.py:68-69]()`.
2.  **Register App/Gateway**: Add `CtpGateway` and `CtaStrategyApp` `[examples/no_ui/run.py:70-71]()`.
3.  **Strategy Lifecycle Management**: Initialize and start strategies via `CtaEngine` methods during valid trading sessions `[examples/no_ui/run.py:83-90]()`.

Sources: `[examples/no_ui/run.py:62-101]()`

---

## Global Configuration

System logging and behavior are managed via the central `SETTINGS` dictionary in `vnpy.trader.setting`.

| Key | Description | Default / Usage |
| :--- | :--- | :--- |
| `font.family` | GUI font family | Passed to `create_qapp` `[vnpy/trader/ui/qt.py:30]()` |
| `font.size` | GUI font size | Passed to `create_qapp` `[vnpy/trader/ui/qt.py:30]()` |
| `log.active` | Enable log engine emission | Set to `True` for tracking `[examples/no_ui/run.py:20]()` |
| `log.level` | Minimum logging severity | `INFO` (20) `[examples/no_ui/run.py:21]()` |
| `log.console` | Output logs to stdout | Enabled for debugging `[examples/no_ui/run.py:22]()` |
| `log.file` | Write logs to disk | Stored in `.vntrader/log/` `[vnpy/trader/logger.py:49-55]()` |

Sources: `[vnpy/trader/logger.py:22-55]`, `[vnpy/trader/ui/qt.py:30-31]`, `[examples/no_ui/run.py:20-22]()`

---

# Page: Module Ecosystem

# Module Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/community/info/database.md](docs/community/info/database.md)
- [docs/community/info/datafeed.md](docs/community/info/datafeed.md)
- [docs/community/info/gateway.md](docs/community/info/gateway.md)
- [docs/community/info/veighna_trader.md](docs/community/info/veighna_trader.md)
- [docs/elite/extension/elite_algotrading.md](docs/elite/extension/elite_algotrading.md)
- [docs/elite/extension/elite_ladder.md](docs/elite/extension/elite_ladder.md)
- [docs/elite/info/elite_trader.md](docs/elite/info/elite_trader.md)
- [vnpy/__init__.py](vnpy/__init__.py)

</details>



## Purpose and Scope

This document provides a technical overview of VeighNa's modular plugin architecture and its ecosystem of independent packages. It details the core framework (`vnpy.trader`), gateway connectivity modules (`vnpy.gateway`), trading applications (`vnpy.app`), the AI research suite (`vnpy.alpha`), and data infrastructure adapters (databases and datafeeds).

VeighNa's architecture isolates functional domains into standalone installable packages. Each package depends strictly on the core framework (`vnpy.trader`) rather than on peer extensions, allowing users to assemble custom trading nodes and third-party developers to implement new adapters by subclassing abstract base classes.

Sources: [vnpy/trader/engine.py:73-128](), [vnpy/trader/gateway.py:33-270](), [vnpy/trader/app.py:10-22]()

---

## Core Framework: vnpy.trader

The `vnpy.trader` package forms the foundational execution layer. It defines the orchestrator classes, event bus, data caching engines, abstract interfaces, and core data structures.

### Key Engine Components and Interfaces

| Component Name | File Path & Line Range | Architectural Role |
|----------------|------------------------|--------------------|
| `MainEngine` | [vnpy/trader/engine.py:73-302]() | Central orchestrator managing gateways, apps, and system engines |
| `EventEngine` | [vnpy/event/engine.py:33-144]() | Multi-threaded publish-subscribe event dispatcher |
| `OmsEngine` | [vnpy/trader/engine.py:339-537]() | Order Management System caching active orders, trades, and accounts |
| `LogEngine` | [vnpy/trader/engine.py:304-336]() | Centralized logging engine handling console and file sinks |
| `BaseGateway` | [vnpy/trader/gateway.py:33-270]() | Abstract interface for broker/exchange API adapters |
| `BaseApp` | [vnpy/trader/app.py:10-22]() | Abstract interface for trading applications and strategy engines |
| `BaseDatabase` | [vnpy/trader/database.py:52-133]() | Abstract persistence adapter for bar and tick storage |
| `BaseDatafeed` | [vnpy/trader/datafeed.py:10-34]() | Abstract historical and real-time market data service interface |

### Data Structures and Utilities

Core data structures representing quotes, orders, trades, and positions are defined in [vnpy/trader/object.py:1-427](), while enumerations for exchanges, directions, offsets, and statuses reside in [vnpy/trader/constant.py:1-160](). Technical analysis and aggregation utilities are provided in [vnpy/trader/utility.py:1-1182](), featuring `BarGenerator` for tick-to-bar aggregation and `ArrayManager` for rolling-window TA-Lib indicator calculation. Position offset conversion (handling exchange-specific rules like SHFE today/yesterday distinction) is managed by `OffsetConverter` [vnpy/trader/converter.py:1-12]().

**Diagram: Plugin Registration and Core Orchestration (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        TraderTerminal["VeighNa Trader Terminal"]
        GatewayPlugin["CTP Gateway Plugin"]
        StrategyApp["CTA Strategy Application"]
        DatabaseAdapter["SQLite Database Adapter"]
    end

    subgraph CodeSpace["Code Entity Space"]
        MainEngine["MainEngine<br/>(vnpy/trader/engine.py:73)"]
        EventEngine["EventEngine<br/>(vnpy/event/engine.py:33)"]
        OmsEngine["OmsEngine<br/>(vnpy/trader/engine.py:339)"]
        LogEngine["LogEngine<br/>(vnpy/trader/engine.py:304)"]
        
        CtpGateway["CtpGateway<br/>(vnpy_ctp)"]
        CtaApp["CtaStrategyApp<br/>(vnpy_ctastrategy)"]
        SqliteDb["SqliteDatabase<br/>(vnpy_sqlite)"]
        
        BaseGateway["BaseGateway<br/>(vnpy/trader/gateway.py:33)"]
        BaseApp["BaseApp<br/>(vnpy/trader/app.py:10)"]
        BaseDatabase["BaseDatabase<br/>(vnpy/trader/database.py:52)"]

        TraderTerminal -->|instantiates| MainEngine
        MainEngine -->|initializes| EventEngine
        MainEngine -->|initializes| OmsEngine
        MainEngine -->|initializes| LogEngine

        GatewayPlugin -->|implements| BaseGateway
        StrategyApp -->|implements| BaseApp
        DatabaseAdapter -->|implements| BaseDatabase

        CtpGateway -.subclasses.-> BaseGateway
        CtaApp -.subclasses.-> BaseApp
        SqliteDb -.subclasses.-> BaseDatabase

        MainEngine -->|add_gateway()| CtpGateway
        MainEngine -->|add_app()| CtaApp
    end
```

Sources: [vnpy/trader/engine.py:73-537](), [vnpy/trader/gateway.py:33-270](), [vnpy/trader/app.py:10-22](), [vnpy/trader/database.py:52-133](), [vnpy/trader/object.py:1-427](), [vnpy/trader/constant.py:1-160]()

---

## Gateway Modules: vnpy.gateway

Gateway modules establish connectivity to external broker trading backends and market data feeds. Each gateway package wraps proprietary C++ or network APIs into standard VeighNa objects.

### Gateway Ecosystem and Compatibility

| Gateway Package | Target Markets / Exchanges | Key Features & Compatibility |
|-----------------|----------------------------|----------------------------|
| `vnpy_ctp` | Domestic Futures & Options [README.md:91]() | Production-ready CTP 6.5.1/6.7.11 integration |
| `vnpy_mini` | CTP Mini Futures & Options [README.md:93]() | Alternative high-performance CTP mini channel |
| `vnpy_sopt` | ETF Options [README.md:95]() | Stock option standard contract support |
| `vnpy_femas` | Domestic Futures [README.md:97]() | Femas protocol implementation |
| `vnpy_esunny` | Futures & Gold TD [README.md:99]() | Esunny Star V9 API architecture |
| `vnpy_xtp` | A-Shares & ETF Options [README.md:105]() | Zhongtai XTP institutional stock gateway |
| `vnpy_tora` | A-Shares & ETF Options [README.md:107]() | Huaxin Qidian institutional gateway |
| `vnpy_ib` | Global Equities, Futures, Options [README.md:123]() | Interactive Brokers TWS API bridge |
| `vnpy_tts` | Simulation Futures [README.md:119]() | Local simulation testing environment |

**Diagram: Gateway Event Execution Flow**

```mermaid
sequenceDiagram
    participant UserScript as "run.py"
    participant MainEngine as "MainEngine<br/>(engine.py:73)"
    participant Gateway as "BaseGateway<br/>(gateway.py:33)"
    participant EventEngine as "EventEngine<br/>(event/engine.py:33)"
    participant OmsEngine as "OmsEngine<br/>(engine.py:339)"

    UserScript->>MainEngine: add_gateway(CtpGateway)
    MainEngine->>Gateway: __init__(event_engine, gateway_name)
    UserScript->>MainEngine: connect(setting, "CTP")
    MainEngine->>Gateway: connect(setting)
    Note over Gateway: Authenticates and connects to broker API
    
    Gateway->>EventEngine: put(Event(EVENT_LOG))
    Gateway->>EventEngine: put(Event(EVENT_CONTRACT))
    EventEngine->>OmsEngine: update_contract(contract)

    Note over Gateway, EventEngine: Market Data Push
    Gateway->>EventEngine: put(Event(EVENT_TICK, tick))
    EventEngine->>OmsEngine: update_tick(tick)
```

Sources: [vnpy/trader/gateway.py:33-270](), [README.md:87-136](), [CHANGELOG.md:10-22]()

---

## Application Modules: vnpy.app

Application modules implement business logic on top of `MainEngine` and `OmsEngine`, providing strategy engines, execution algorithms, risk management, and GUI monitoring widgets.

### Application Modules Overview

| Application Package | Category | Primary Function |
|---------------------|----------|------------------|
| `vnpy_ctastrategy` | Strategy Engine | Trend-following and indicator-based futures strategies [README.md:139]() |
| `vnpy_ctabacktester` | Backtesting | In-app GUI and engine for historical backtesting and parameter optimization [README.md:141]() |
| `vnpy_spreadtrading` | Arbitrage | Calendar and inter-commodity spread trading algorithms [README.md:143]() |
| `vnpy_portfoliostrategy`| Portfolio | Multi-asset cross-sectional and portfolio allocation [README.md:147]() |
| `vnpy_algotrading` | Execution | TWAP, VWAP, Iceberg, Sniper, and BestLimit execution algorithms [README.md:149]() |
| `vnpy_optionmaster` | Derivatives | Option pricing models, implied volatility surfaces, and Greeks [README.md:145]() |
| `vnpy_riskmanager` | Risk Control | Pre-trade order validation, flow control, and limit checks [CHANGELOG.md:100-108]() |
| `vnpy_rpcservice` | Distributed | ZeroMQ-based RPC server/client for distributed deployments [README.md:135]() |

Sources: [README.md:137-158](), [CHANGELOG.md:100-108]()

---

## Data Infrastructure: Databases and Datafeeds

VeighNa separates data persistence (databases) from historical data retrieval (datafeeds). Both subsystems utilize abstract interface definitions to allow plug-and-play driver loading via configuration dictionaries.

### Database Adapters (`vnpy.trader.database`)
All database drivers implement `BaseDatabase` [vnpy/trader/database.py:52-133]() to handle bar and tick storage operations (`save_bar_data`, `load_bar_data`, `save_tick_data`, `load_tick_data`).
- `vnpy_sqlite`: Lightweight embedded file database (default) [docs/community/info/database.md:7-13]()
- `vnpy_mysql`: Standard relational SQL storage [docs/community/info/database.md:30-36]()
- `vnpy_postgresql`: Advanced relational storage [docs/community/info/database.md:61-66]()
- `vnpy_mongodb`: Document-oriented NoSQL storage [docs/community/info/database.md:99-105]()
- `vnpy_questdb`: High-performance time-series database [CHANGELOG.md:51]()
- `vnpy_taos`: TDengine time-series database [CHANGELOG.md:166]()

### Datafeed Services (`vnpy.trader.datafeed`)
Datafeed plugins implement `BaseDatafeed` [vnpy/trader/datafeed.py:10-34]() to provide uniform historical query methods (`query_bar_history`, `query_tick_history`).
- `vnpy_xt`: QuantBox / XtQuant real-time and historical data [docs/community/info/datafeed.md:13-20]()
- `vnpy_rqdata`: Ricequant cloud historical data API [docs/community/info/datafeed.md:21-30]()
- `vnpy_tushare`: Tushare financial data community API [docs/community/info/datafeed.md:41-48]()

**Diagram: Data Infrastructure Adapter Routing (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserQuery["Historical Data Request / Storage"]
        ConfigSetting["Global Configuration (.vntrader/setting.json)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MainEngine["MainEngine<br/>(vnpy/trader/engine.py:73)"]
        DatabaseManager["DatabaseManager / BaseDatabase<br/>(vnpy/trader/database.py:52)"]
        DatafeedManager["get_datafeed() / BaseDatafeed<br/>(vnpy/trader/datafeed.py:10)"]

        SqliteDriver["SqliteDatabase<br/>(vnpy_sqlite)"]
        MysqlDriver["MysqlDatabase<br/>(vnpy_mysql)"]
        QuestDbDriver["QuestDbDatabase<br/>(vnpy_questdb)"]

        RqDatafeed["RqDatafeed<br/>(vnpy_rqdata)"]
        XtDatafeed["XtDatafeed<br/>(vnpy_xt)"]

        ConfigSetting -->|reads database.name| DatabaseManager
        ConfigSetting -->|reads datafeed.name| DatafeedManager

        MainEngine --> DatabaseManager
        MainEngine --> DatafeedManager

        DatabaseManager -->|loads driver| SqliteDriver
        DatabaseManager -->|loads driver| MysqlDriver
        DatabaseManager -->|loads driver| QuestDbDriver

        DatafeedManager -->|loads service| RqDatafeed
        DatafeedManager -->|loads service| XtDatafeed

        SqliteDriver -.implements.-> DatabaseManager
        MysqlDriver -.implements.-> DatabaseManager
        QuestDbDriver -.implements.-> DatabaseManager

        RqDatafeed -.implements.-> DatafeedManager
        XtDatafeed -.implements.-> DatafeedManager
    end
```

Sources: [vnpy/trader/database.py:52-133](), [vnpy/trader/datafeed.py:10-34](), [docs/community/info/database.md:1-251](), [docs/community/info/datafeed.md:1-80]()

---

## AI Research Module: vnpy.alpha

The `vnpy.alpha` module [README.md:38-43]() provides an integrated machine learning multi-factor research and strategy execution environment inspired by Microsoft Qlib [README.md:78()].

### Subsystem Architecture
- **Dataset (`vnpy.alpha.dataset`)**: High-performance feature engineering framework. Includes `AlphaDataset` [README.md:44-50()], expression engines, missing value handlers, and the `Alpha158` factor set [README.md:49()].
- **Model (`vnpy.alpha.model`)**: Standardized machine learning model interfaces [README.md:51-59()] wrapping `Lasso` (`lasso_model.py`), `LightGBM` (`lgb_model.py`), and `MLP` (`mlp_model.py`).
- **Strategy (`vnpy.alpha.strategy`)**: Execution layer translating ML signal predictions into time-series or cross-sectional portfolio orders [README.md:60-64()].
- **Lab (`vnpy.alpha.lab.py`)**: Research workflow manager coordinating dataset generation, model training, prediction, and backtesting [README.md:65-69()].

Sources: [README.md:35-78](), [CHANGELOG.md:7-14]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vnpy/event/engine.py](vnpy/event/engine.py)
- [vnpy/rpc/client.py](vnpy/rpc/client.py)
- [vnpy/rpc/common.py](vnpy/rpc/common.py)
- [vnpy/rpc/server.py](vnpy/rpc/server.py)
- [vnpy/trader/app.py](vnpy/trader/app.py)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/object.py](vnpy/trader/object.py)

</details>



This document covers VeighNa's core architectural components and their interactions, providing a high-level overview of the central orchestration system, event-driven communication backbone, core engines, data structures, and user interface framework. 

For detailed explorations of each subsystem, refer to the respective child pages linked throughout this document.

## Central Orchestrator: MainEngine

The `MainEngine` class serves as the primary coordinator for the entire VeighNa platform [vnpy/trader/engine.py:89-92](). It manages all registered gateways, engines, and applications, and provides a unified interface for system operations like order routing and market data subscription. Upon instantiation, it initializes the `EventEngine` and built-in system engines [vnpy/trader/engine.py:94-110]().

Title: MainEngine Architecture and Component Registration
```mermaid
graph TB
    subgraph "MainEngine [vnpy/trader/engine.py:89-196]"
        ME["MainEngine"]
        ME --> GWM["Gateway Management<br/>add_gateway()"]
        ME --> EM["Engine Management<br/>add_engine()"]
        ME --> AM["App Management<br/>add_app()"]
        ME --> TF["Trading Functions<br/>send_order()<br/>cancel_order()<br/>subscribe()"]
        ME --> QF["Query Functions<br/>get_tick()<br/>get_order()<br/>get_position()"]
    end
    
    subgraph "Managed Components"
        GW["BaseGateway [vnpy/trader/gateway.py:37-279]<br/>Instances"]
        ENG["BaseEngine [vnpy/trader/engine.py:63-88]<br/>Instances"]
        APP["BaseApp [vnpy/trader/app.py:14-26]<br/>Instances"]
    end
    
    GWM --> GW
    EM --> ENG
    AM --> APP
```

For complete details on system orchestration, see [MainEngine and System Orchestration](#2.2).

Sources: [vnpy/trader/engine.py:89-196](), [vnpy/trader/gateway.py:37-278](), [vnpy/trader/app.py:14-25]()

## Event-Driven Communication: EventEngine

VeighNa uses a publish-subscribe event system for all inter-component communication [vnpy/event/engine.py:35-42](). The `EventEngine` serves as the message broker, enabling loose coupling between components by running a dedicated background thread for event dispatching and another for timer generation [vnpy/event/engine.py:51-54]().

Title: EventEngine Publish-Subscribe Flow
```mermaid
graph LR
    subgraph "Event Publishers"
        GW["BaseGateway"]
        ENG["Engines"]
        UI["UI Components"]
    end
    
    subgraph "EventEngine Core [vnpy/event/engine.py:35-148]"
        EE["EventEngine<br/>put()<br/>register()"]
        EQ["_queue: Queue"]
        ED["_process()"]
    end
    
    subgraph "Event Subscribers"
        OMS["OmsEngine"]
        LOG["LogEngine"]
        MON["Monitors"]
        STRAT["Strategy Engines"]
    end
    
    subgraph "Event Types [vnpy/trader/event]"
        ET["EVENT_TICK<br/>EVENT_ORDER<br/>EVENT_TRADE<br/>EVENT_POSITION<br/>EVENT_ACCOUNT<br/>EVENT_CONTRACT<br/>EVENT_LOG"]
    end
    
    GW --> EE
    ENG --> EE
    UI --> EE
    
    EE --> EQ
    EQ --> ED
    ED --> OMS
    ED --> LOG
    ED --> MON
    ED --> STRAT
    
    ET -.-> EE
```

For details on event types, timers, and asynchronous workflows, see [Event-Driven Architecture](#2.1).

Sources: [vnpy/event/engine.py:35-147](), [vnpy/trader/engine.py:89-186](), [vnpy/trader/gateway.py:37-165]()

## State Management and Core Engines

The platform relies on several built-in engines instantiated by `MainEngine`:
- **OmsEngine**: Manages trading entity states (`TickData`, `OrderData`, `TradeData`, `PositionData`, `AccountData`, `ContractData`), tracks active orders, and provides query APIs [vnpy/trader/engine.py:155-174]().
- **LogEngine & Notification Engines**: Handles `EVENT_LOG` events and pushes alerts via email or WeChat [vnpy/trader/engine.py:153-177]().

For details, see [OmsEngine and State Management](#2.3).

Sources: [vnpy/trader/engine.py:89-196]()

## Data Structures and Constants

VeighNa defines a comprehensive set of dataclasses inheriting from `BaseData` [vnpy/trader/object.py:17-255]() and enumerations (such as `Direction`, `Offset`, `Exchange`, `Status`, and `Interval`) [vnpy/trader/object.py:8]() to standardize market and trading entities across different gateways.

Title: Core Data Object Hierarchy
```mermaid
graph TB
    subgraph "Data Object Hierarchy [vnpy/trader/object.py:17-255]"
        BD["BaseData<br/>gateway_name: str"]
        BD --> TD["TickData<br/>Market data snapshot"]
        BD --> BAR["BarData<br/>OHLCV candlestick"]
        BD --> OD["OrderData<br/>Order information"]
        BD --> TRD["TradeData<br/>Fill information"]
        BD --> PD["PositionData<br/>Position holding"]
        BD --> AD["AccountData<br/>Account balance"]
        BD --> CD["ContractData<br/>Instrument details"]
    end
    
    subgraph "Auto-Generated Identifiers"
        VS["vt_symbol<br/>symbol.exchange"]
        VT["vt_orderid<br/>gateway.orderid"]
        VTR["vt_tradeid<br/>gateway.tradeid"]
        VP["vt_positionid<br/>gateway.symbol.direction"]
    end
    
    TD --> VS
    OD --> VT
    TRD --> VTR
    PD --> VP
```

For a complete reference guide on data structures and constants, see [Data Structures and Constants](#2.4).

Sources: [vnpy/trader/object.py:1-255]()

## Gateway System

The `BaseGateway` abstract class defines the standard interface for connecting to external brokerages and exchanges [vnpy/trader/gateway.py:37-278](). Gateways manage the connection lifecycle, handle subscription requests (`SubscribeRequest`), route order execution requests (`OrderRequest`, `CancelRequest`), and translate incoming data into standardized events [vnpy/trader/gateway.py:92-165]().

For details on gateway integration and connection patterns, see [Gateway System](#2.5).

Sources: [vnpy/trader/gateway.py:37-278]()

## User Interface Components

Built on PySide6, VeighNa provides a modular desktop user interface anchored by `MainWindow` and complemented by monitor widgets (`BaseMonitor`), trading widgets, and dialogs. These components bind directly to the `EventEngine` to reflect real-time updates without polling.

For details, see [User Interface Components](#2.6).

Sources: [vnpy/trader/engine.py:89-196]()

## Data Processing Utilities

For strategy development and quantitative analysis, VeighNa provides robust utility classes:
- **BarGenerator**: Aggregates tick data into multi-timeframe candlestick bars (`BarData`) [vnpy/trader/utility.py:166-203]().
- **ArrayManager**: Maintains historical price arrays and integrates with TA-Lib for technical indicator calculations [vnpy/trader/utility.py:614-650]().

For details, see [Data Processing Utilities](#2.7).

Sources: [vnpy/trader/utility.py:166-650]()

---

# Page: Event-Driven Architecture

# Event-Driven Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simple_rpc/test_client.py](examples/simple_rpc/test_client.py)
- [examples/simple_rpc/test_server.py](examples/simple_rpc/test_server.py)
- [vnpy/event/__init__.py](vnpy/event/__init__.py)
- [vnpy/event/engine.py](vnpy/event/engine.py)
- [vnpy/rpc/__init__.py](vnpy/rpc/__init__.py)
- [vnpy/rpc/client.py](vnpy/rpc/client.py)
- [vnpy/rpc/common.py](vnpy/rpc/common.py)
- [vnpy/rpc/server.py](vnpy/rpc/server.py)
- [vnpy/trader/app.py](vnpy/trader/app.py)
- [vnpy/trader/event.py](vnpy/trader/event.py)

</details>



VeighNa's event-driven architecture is the foundational design pattern that enables asynchronous, loosely-coupled communication between all system components. This page explains the `EventEngine` implementation, event types, publish-subscribe pattern, and how components interact through the event system.

## Overview and Purpose

The event-driven architecture decouples data producers (gateways) from data consumers (strategies, UI components, engines) through a central message bus. Components communicate by publishing `Event` objects to the `EventEngine`, which dispatches them to registered handlers without requiring direct references between components.

**Key Benefits:**
- **Loose Coupling**: Components don't need to know about each other.
- **Asynchronous Processing**: Event production and consumption happen in separate threads.
- **Extensibility**: New components can subscribe to existing events without modifying producers.
- **Scalability**: Multiple handlers can process the same event independently.

Sources: [vnpy/event/engine.py:1-147]()

## Core Components

### EventEngine Class Structure

The `EventEngine` is the heart of the framework, managing the event queue and the distribution logic.

| Attribute/Method | Description | Code Reference |
| :--- | :--- | :--- |
| `_queue` | Thread-safe `queue.Queue` for storing pending events. | [vnpy/event/engine.py:50]() |
| `_handlers` | `defaultdict(list)` mapping event types to their callback functions. | [vnpy/event/engine.py:54]() |
| `_thread` | Main worker thread executing the `_run` loop. | [vnpy/event/engine.py:52]() |
| `_timer` | Dedicated thread generating `EVENT_TIMER` events. | [vnpy/event/engine.py:53]() |
| `put(event)` | Method used by producers to inject events into the engine. | [vnpy/event/engine.py:107-111]() |
| `register()` | Method to subscribe a handler to a specific event type. | [vnpy/event/engine.py:113-121]() |

Sources: [vnpy/event/engine.py:35-147]()

### Event Class Structure

```mermaid
classDiagram
    class "Event" {
        +str type
        +Any data
        +__init__(type, data)
    }
    
    class "HandlerType" {
        <<Callable>>
        +(Event) -> None
    }
    
    "Event" --> "HandlerType" : "processed by"
    
    note for "Event" "Simple data container defined in vnpy.event.engine.Event<br/>type: identifies event category (e.g. EVENT_TICK)<br/>data: payload object (e.g. TickData)"
```

The `Event` class is a lightweight container with two attributes:
- **type** (str): Event identifier used for routing (e.g., `eTick`, `eOrder`).
- **data** (Any): Payload object containing event-specific data (e.g., `TickData`, `OrderData`).

Sources: [vnpy/event/engine.py:16-29]()

## Event Types and Naming Conventions

VeighNa uses string-based event types defined as constants to avoid typos and facilitate maintenance.

### Core Trading Events

| Event Type Constant | String Value | Data Type | Description |
| :--- | :--- | :--- | :--- |
| `EVENT_TICK` | `"eTick."` | `TickData` | Market tick data update |
| `EVENT_ORDER` | `"eOrder."` | `OrderData` | Order status update |
| `EVENT_TRADE` | `"eTrade."` | `TradeData` | Trade fill notification |
| `EVENT_POSITION` | `"ePosition."` | `PositionData` | Position update |
| `EVENT_ACCOUNT` | `"eAccount."` | `AccountData` | Account balance update |
| `EVENT_CONTRACT` | `"eContract."` | `ContractData` | Contract definition |
| `EVENT_LOG` | `"eLog"` | `LogData` | Log message |
| `EVENT_TIMER` | `"eTimer"` | `None` | Periodic timer signal |

Sources: [vnpy/trader/event.py:1-14](), [vnpy/event/engine.py:13]()

### Symbol-Specific Event Naming

Gateways publish both general and symbol-specific events by appending the `vt_symbol` (or `vt_orderid`/`vt_accountid`) to the event type. This allows specialized engines to subscribe only to specific data streams.

```python
# In vnpy/trader/gateway.py
def on_tick(self, tick: TickData) -> None:
    self.on_event(EVENT_TICK, tick)
    self.on_event(EVENT_TICK + tick.vt_symbol, tick)
```

Sources: [vnpy/trader/gateway.py:93-140]()

## Event Flow Architecture

### Natural Language to Code Entity Mapping

This diagram bridges the conceptual "Event Loop" to the specific classes and methods in the codebase.

```mermaid
graph "TB"
    subgraph "Producer Space (Natural Language)"
        "ExchangeData"["Exchange Market Data"]
        "UserAction"["User Trade Request"]
        "SystemClock"["System Heartbeat"]
    end

    subgraph "Code Entity Space (vnpy.trader.gateway / vnpy.event)"
        "Gateway"["BaseGateway.on_tick()"]
        "EnginePut"["EventEngine.put()"]
        "TimerThread"["EventEngine._run_timer()"]
        "Queue"["queue.Queue"]
    end

    "ExchangeData" --> "Gateway"
    "UserAction" --> "EnginePut"
    "SystemClock" --> "TimerThread"
    
    "Gateway" -->|"creates Event()"| "EnginePut"
    "TimerThread" -->|"creates EVENT_TIMER"| "EnginePut"
    "EnginePut" -->|"enqueues"| "Queue"
    
    subgraph "Consumer Space (vnpy.trader.engine)"
        "RunLoop"["EventEngine._run()"]
        "Process"["EventEngine._process()"]
        "Handlers"["_handlers: dict"]
    end
    
    "Queue" -->|"dequeues"| "RunLoop"
    "RunLoop" --> "Process"
    "Process" -->|"lookups"| "Handlers"
```

Sources: [vnpy/event/engine.py:57-90](), [vnpy/trader/gateway.py:86-92]()

### Event Publishing Sequence

```mermaid
sequenceDiagram
    participant "G" as BaseGateway
    participant "EE" as EventEngine
    participant "Q" as Queue
    participant "T" as _thread (Worker)
    participant "H" as Registered Handlers
    
    "G"->>"EE": put(Event(EVENT_TICK, tick))
    "EE"->>"Q": put(event)
    Note over "Q": Thread-safe storage
    
    loop While active
        "T"->>"Q": get(block=True, timeout=1)
        "Q"-->>"T": event
        "T"->>"EE": _process(event)
        "EE"->>"H": execute handler(event)
    end
```

Sources: [vnpy/event/engine.py:57-81](), [vnpy/trader/gateway.py:91-92]()

## Registration and Dispatch Mechanism

### Handler Registration

The `EventEngine` maintains two handler registries:
1. **Type-Specific Handlers** (`_handlers`): A dictionary where keys are event type strings and values are lists of callable handlers.
2. **General Handlers** (`_general_handlers`): A list of handlers that receive every single event published to the engine.

```python
# Registration logic in vnpy/event/engine.py
def register(self, type: str, handler: HandlerType) -> None:
    handler_list: list = self._handlers[type]
    if handler not in handler_list:
        handler_list.append(handler)
```

Sources: [vnpy/event/engine.py:113-147]()

### Dispatch Logic (Code Entity Mapping)

This diagram shows how the `_process` method interacts with the internal state of `EventEngine`.

```mermaid
graph "TD"
    "Event"["Event Object"] --> "Process"["EventEngine._process(event)"]
    
    subgraph "Internal State (vnpy.event.engine)"
        "Handlers"["_handlers: defaultdict"]
        "General"["_general_handlers: list"]
    end
    
    "Process" -->|"1. Lookup type"| "Handlers"
    "Handlers" -->|"2. Execute list"| "Call1"["[handler(event) for handler in _handlers[event.type]]"]
    
    "Process" -->|"3. Iterate all"| "General"
    "General" -->|"4. Execute list"| "Call2"["[handler(event) for handler in _general_handlers]"]
```

Sources: [vnpy/event/engine.py:68-81]()

## Timer Events

The `EventEngine` includes a dedicated timer thread (`_timer`) that generates periodic `EVENT_TIMER` signals. This is critical for time-based strategy logic, such as checking for timeouts or performing periodic risk checks.

- **Default Interval**: 1 second.
- **Implementation**: The `_run_timer` method loops, sleeps for the interval, and then calls `self.put(Event(EVENT_TIMER))`.

Sources: [vnpy/event/engine.py:13](), [vnpy/event/engine.py:44-55](), [vnpy/event/engine.py:82-90]()

## Thread Safety and Asynchronous Processing

The architecture relies on the thread-safety of the `queue.Queue` class. 

1. **Multiple Producers**: Any number of threads (Gateway API threads, UI thread, MainEngine thread) can safely call `EventEngine.put()`.
2. **Single Consumer**: Only one worker thread (`_thread`) consumes events from the queue and executes handlers. This ensures that handlers for the same event type (or different types) are executed sequentially, avoiding complex race conditions in data processing.
3. **Non-blocking Producers**: Calling `put()` is a fast, non-blocking operation (it just adds to a queue), ensuring that high-frequency data from gateways doesn't stall the gateway's own network thread.

Sources: [vnpy/event/engine.py:50-67](), [vnpy/trader/gateway.py:43-48]()

---

# Page: MainEngine and System Orchestration

# MainEngine and System Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/logger.py](vnpy/trader/logger.py)
- [vnpy/trader/object.py](vnpy/trader/object.py)
- [vnpy/trader/ui/qt.py](vnpy/trader/ui/qt.py)

</details>



This document explains the core architecture of VeighNa's trading platform, focusing on the `MainEngine` and its role as the central system orchestrator. For information about the underlying event bus, see [Event-Driven Architecture](#2.1). For details on how data entities are cached, see [OmsEngine and State Management](#2.3).

## Purpose and Scope

`MainEngine` is the central hub that coordinates all components of the trading platform. It manages the lifecycle of gateways, functional engines, and trading applications. It provides a unified interface for high-level trading operations while delegating implementation details to specialized subsystems.

Sources: [vnpy/trader/engine.py:1-3](), [vnpy/trader/engine.py:89-92]()

---

## Architecture Overview

The VeighNa platform is built on an event-driven architecture where components communicate asynchronously through an event bus. `MainEngine` acts as the owner and manager of this architecture.

### Core Components Relationship

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["Trader / User"]
        Strategy["Trading Strategy"]
    end

    subgraph "CodeEntitySpace:vnpy.trader.engine"
        ME["MainEngine"]
        EE["EventEngine"]
        
        subgraph "CoreEngines"
            OMS["OmsEngine"]
            LOG["LogEngine"]
            EMAIL["EmailEngine"]
            WECHAT["WechatEngine"]
        end
    end
    
    subgraph "GatewayLayer:vnpy.trader.gateway"
        GW["BaseGateway Implementation"]
    end
    
    User -->|"calls"| ME
    Strategy -->|"calls"| ME
    ME -->|"owns"| EE
    ME -->|"manages"| OMS
    ME -->|"manages"| LOG
    ME -->|"manages"| EMAIL
    ME -->|"manages"| WECHAT
    ME -->|"manages"| GW
    
    GW -.->|"EVENT_TICK / EVENT_ORDER"| EE
    EE -.->|"distributes to"| OMS
    EE -.->|"distributes to"| Strategy
```

**Diagram 1: System Orchestration and Entity Mapping**

This diagram bridges user-level concepts to specific code entities within the `vnpy.trader.engine` module.

Sources: [vnpy/trader/engine.py:94-111](), [vnpy/trader/engine.py:149-178]()

---

## MainEngine: The Central Orchestrator

`MainEngine` serves as the core of the trading platform, managing the lifecycle and interactions of all other components.

### MainEngine Responsibilities

| Responsibility | Key Functions | Description |
|:---|:---|:---|
| **Engine Management** | `add_engine()` | Dynamically adds and registers functional engines [vnpy/trader/engine.py:112-118](). |
| **Gateway Management** | `add_gateway()` | Instantiates gateways and registers supported exchanges [vnpy/trader/engine.py:120-137](). |
| **App Management** | `add_app()` | Loads trading applications and their underlying engines [vnpy/trader/engine.py:139-148](). |
| **State Delegation** | `init_engines()` | Binds convenience lookup methods from `OmsEngine` [vnpy/trader/engine.py:149-178](). |
| **Communication** | `write_log()`, `send_notification()` | Provides unified logging and multi-channel notification dispatch [vnpy/trader/engine.py:179-196](). |

Sources: [vnpy/trader/engine.py:112-196]()

### Initialization and Component Mapping

When `MainEngine` is initialized, it sets up the `EventEngine`, initializes core engines, and maps data retrieval methods from `OmsEngine` to itself for developer convenience.

```mermaid
sequenceDiagram
    participant App as run.py
    participant ME as MainEngine
    participant EE as EventEngine
    participant OMS as OmsEngine

    App->>ME: "__init__()"
    ME->>EE: "EventEngine()"
    ME->>EE: "start()"
    ME->>ME: "init_engines()"
    
    ME->>ME: "add_engine(OmsEngine)"
    activate ME
    Note right of ME: Binds convenience methods
    ME-->>ME: "self.get_tick = oms_engine.get_tick"
    ME-->>ME: "self.get_order = oms_engine.get_order"
    ME-->>ME: "self.get_contract = oms_engine.get_contract"
    deactivate ME
    
    ME->>ME: "add_engine(EmailEngine)"
    ME->>ME: "add_engine(WechatEngine)"
```

**Diagram 2: MainEngine Initialization and Method Binding**

Sources: [vnpy/trader/engine.py:94-111](), [vnpy/trader/engine.py:149-178]()

---

## Gateway and Application Management

`MainEngine` provides the mechanism to extend the system with new brokers (Gateways) and trading logic (Apps).

### Gateway Lifecycle
Gateways are added via class references. `MainEngine` maintains a registry of active gateways in `self.gateways`.

*   **Addition**: `add_gateway` instantiates the gateway and aggregates supported exchanges into `self.exchanges` [vnpy/trader/engine.py:120-137]().
*   **Connection**: Gateways are connected using their specific settings via external script invocation or UI interaction.
*   **Operation**: Commands are dispatched directly to the active gateway instance.

### Application Integration
Applications are defined by `BaseApp` classes which encapsulate both a UI component and a background `BaseEngine`.

*   **Loading**: `add_app` instantiates the app, stores it in `self.apps`, and registers its associated engine using `add_engine()` [vnpy/trader/engine.py:139-148]().

Sources: [vnpy/trader/engine.py:120-148]()

---

## Trading Operations Interface

`MainEngine` provides a unified facade for system operations, logging, and notifications.

### Key Orchestration Methods

| Method | Arguments | Role |
|:---|:---|:---|
| `write_log` | `msg: str`, `source: str` | Dispatches an `EVENT_LOG` event with `LogData` into the `EventEngine` [vnpy/trader/engine.py:179-186](). |
| `send_notification` | `content: str`, `subject: str` | Pushes notifications through configured channels such as `EmailEngine` [vnpy/trader/engine.py:187-196](). |

### Data Retrieval (OMS Delegation)
Through method binding in `init_engines`, `MainEngine` acts as a proxy for the `OmsEngine` cache:
*   `get_tick(vt_symbol)` [vnpy/trader/engine.py:156]()
*   `get_order(vt_orderid)` [vnpy/trader/engine.py:157]()
*   `get_all_active_orders()` [vnpy/trader/engine.py:170]()
*   `get_position(vt_positionid)` [vnpy/trader/engine.py:159]()

Sources: [vnpy/trader/engine.py:149-196]()

---

## System Orchestration Flow

The following diagram illustrates the flow of a notification or log dispatch through the orchestration layer.

```mermaid
flowchart LR
    subgraph "Interface"
        UI["MainWindow / Script"]
    end

    subgraph "Orchestrator:MainEngine"
        ME_WL["write_log(msg, source)"]
        ME_SN["send_notification(content)"]
    end

    subgraph "EventEngine"
        EE["EventEngine.put(event)"]
    end

    subgraph "Subsystems"
        LOG["LogEngine"]
        EMAIL["EmailEngine"]
    end

    UI --> ME_WL
    UI --> ME_SN
    ME_WL --> EE
    EE --> LOG
    ME_SN --> EMAIL
```

**Diagram 3: Orchestration and Event Flow**

Sources: [vnpy/trader/engine.py:179-196]()

---

## Utilities and Environment

`MainEngine` relies on standard configuration and runtime setup:

1.  **Working Directory**: On initialization, `MainEngine` changes the process working directory to `TRADER_DIR` to guarantee consistent relative paths for configuration and log storage [vnpy/trader/engine.py:109]().
2.  **Engine Registry**: Maintains dictionaries for `gateways`, `engines`, and `apps` to facilitate runtime lookups [vnpy/trader/engine.py:104-106]().

Sources: [vnpy/trader/engine.py:104-109]()

---

# Page: OmsEngine and State Management

# OmsEngine and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/object.py](vnpy/trader/object.py)

</details>



## Purpose and Scope

This document describes the **OmsEngine** (Order Management System Engine), which serves as VeighNa's real-time state cache for all trading entities. OmsEngine maintains in-memory dictionaries of ticks, orders, trades, positions, accounts, contracts, and quotes, providing $O(1)$ query access to the current system state.

For information about order execution flow and offset conversion logic, see [Order Management and Position Conversion](#6.1). For details on the event-driven architecture that OmsEngine subscribes to, see [Event-Driven Architecture](#2.1).

Sources: [vnpy/trader/engine.py:339-567]()

---

## Overview

OmsEngine is a critical component of VeighNa's core architecture, acting as the central state management system. It subscribes to all major trading events and maintains synchronized caches of system state, eliminating the need for downstream components to repeatedly query gateways or databases.

### Key Responsibilities

| Responsibility | Description |
|---------------|-------------|
| **State Caching** | Maintains real-time dictionaries of all trading entities |
| **Event Processing** | Subscribes to 7 event types and updates state accordingly |
| **Query Interface** | Provides $O(1)$ access methods for `MainEngine` and other components |
| **Active Order Tracking** | Maintains separate dictionary of orders/quotes that are still active |
| **Converter Management** | Creates and manages `OffsetConverter` instances per gateway |

Sources: [vnpy/trader/engine.py:339-362]()

---

## Architecture and Data Structures

### OmsEngine Initialization

```mermaid
graph TB
    MainEngine["MainEngine.__init__()"]
    InitEngines["MainEngine.init_engines()"]
    CreateOms["add_engine(OmsEngine)"]
    OmsInit["OmsEngine.__init__()"]
    RegisterEvents["OmsEngine.register_event()"]
    DelegateMethods["Delegate get_* methods to MainEngine"]
    InitDicts["Initialize 7 main dicts: ticks, orders, trades, positions, accounts, contracts, quotes"]
    InitActive["Initialize 2 active dicts: active_orders, active_quotes"]
    InitConverters["Initialize offset_converters"]
    
    MainEngine --> InitEngines
    InitEngines --> CreateOms
    CreateOms --> OmsInit
    OmsInit --> RegisterEvents
    RegisterEvents --> DelegateMethods
    OmsInit --> InitDicts
    OmsInit --> InitActive
    OmsInit --> InitConverters
```

**Diagram: OmsEngine Initialization Flow**

Sources: [vnpy/trader/engine.py:138-163](), [vnpy/trader/engine.py:344-361]()

### State Dictionary Structure

OmsEngine maintains the following dictionaries:

```mermaid
graph LR
    subgraph "Main State Dictionaries"
        Ticks["ticks: dict[str, TickData] (key: vt_symbol)"]
        Orders["orders: dict[str, OrderData] (key: vt_orderid)"]
        Trades["trades: dict[str, TradeData] (key: vt_tradeid)"]
        Positions["positions: dict[str, PositionData] (key: vt_positionid)"]
        Accounts["accounts: dict[str, AccountData] (key: vt_accountid)"]
        Contracts["contracts: dict[str, ContractData] (key: vt_symbol)"]
        Quotes["quotes: dict[str, QuoteData] (key: vt_quoteid)"]
    end
    
    subgraph "Active Tracking Dictionaries"
        ActiveOrders["active_orders: dict[str, OrderData] (key: vt_orderid)"]
        ActiveQuotes["active_quotes: dict[str, QuoteData] (key: vt_quoteid)"]
    end
    
    subgraph "Converter Management"
        Converters["offset_converters: dict[str, OffsetConverter] (key: gateway_name)"]
    end
```

**Diagram: OmsEngine Data Structure Organization**

Sources: [vnpy/trader/engine.py:348-359]()

---

## Event Processing and State Updates

### Event Registration

OmsEngine registers handlers for seven event types during initialization:

| Event Type | Handler Method | Purpose |
|-----------|----------------|---------|
| `EVENT_TICK` | `process_tick_event()` | Update latest tick data |
| `EVENT_ORDER` | `process_order_event()` | Update order state and active orders |
| `EVENT_TRADE` | `process_trade_event()` | Record trade fills |
| `EVENT_POSITION` | `process_position_event()` | Update position data |
| `EVENT_ACCOUNT` | `process_account_event()` | Update account balances |
| `EVENT_CONTRACT` | `process_contract_event()` | Update contract metadata |
| `EVENT_QUOTE` | `process_quote_event()` | Update quote state and active quotes |

Sources: [vnpy/trader/engine.py:363-371]()

### Event Processing Flow

```mermaid
sequenceDiagram
    participant Gateway
    participant EventEngine
    participant OmsEngine
    participant ActiveDict as active_orders / active_quotes
    participant MainDict as orders / quotes
    participant Converter as OffsetConverter
    
    Gateway->>EventEngine: put(EVENT_ORDER, OrderData)
    EventEngine->>OmsEngine: process_order_event(event)
    
    OmsEngine->>MainDict: orders[vt_orderid] = order
    
    alt Order is Active
        OmsEngine->>ActiveDict: active_orders[vt_orderid] = order
    else Order is Inactive
        OmsEngine->>ActiveDict: active_orders.pop(vt_orderid)
    end
    
    OmsEngine->>Converter: converter.update_order(order)
```

**Diagram: Order Event Processing Sequence**

Sources: [vnpy/trader/engine.py:378-393]()

### Tick Processing

Tick data updates directly overwrite the previous tick for the same symbol:

```python
def process_tick_event(self, event: Event) -> None:
    tick: TickData = event.data
    self.ticks[tick.vt_symbol] = tick
```

Sources: [vnpy/trader/engine.py:373-376]()

### Order Processing Logic

Order processing manages both the complete order history and the subset of active orders:

```mermaid
graph TD
    Start["Receive EVENT_ORDER"] --> UpdateAll["orders[vt_orderid] = order"]
    UpdateAll --> CheckActive{"order.is_active()?"}
    CheckActive -->|Yes| AddActive["active_orders[vt_orderid] = order"]
    CheckActive -->|No| CheckExists{"vt_orderid in active_orders?"}
    AddActive --> UpdateConverter["converter.update_order(order)"]
    CheckExists -->|Yes| RemoveActive["active_orders.pop(vt_orderid)"]
    CheckExists -->|No| UpdateConverter
    RemoveActive --> UpdateConverter
    UpdateConverter --> End["End"]
```

**Diagram: Order State Update Decision Tree**

The `is_active()` method checks if the order status is in `ACTIVE_STATUSES` (`Status.SUBMITTING`, `Status.NOTTRADED`, `Status.PARTTRADED`).

Sources: [vnpy/trader/engine.py:378-393](), [vnpy/trader/object.py:14](), [vnpy/trader/object.py:137-141]()

### Trade and Position Processing

Trade processing stores all trades and notifies the `OffsetConverter`:

```python
def process_trade_event(self, event: Event) -> None:
    trade: TradeData = event.data
    self.trades[trade.vt_tradeid] = trade
    
    converter: OffsetConverter | None = self.offset_converters.get(trade.gateway_name, None)
    if converter:
        converter.update_trade(trade)
```

Position processing similarly updates both `OmsEngine` and `OffsetConverter`:

```python
def process_position_event(self, event: Event) -> None:
    position: PositionData = event.data
    self.positions[position.vt_positionid] = position
    
    converter: OffsetConverter | None = self.offset_converters.get(position.gateway_name, None)
    if converter:
        converter.update_position(position)
```

Sources: [vnpy/trader/engine.py:395-413]()

### Contract Processing and Converter Initialization

When a contract event is received, `OmsEngine` creates an `OffsetConverter` for the gateway if one doesn't exist:

```python
def process_contract_event(self, event: Event) -> None:
    contract: ContractData = event.data
    self.contracts[contract.vt_symbol] = contract
    
    if contract.gateway_name not in self.offset_converters:
        self.offset_converters[contract.gateway_name] = OffsetConverter(self)
```

Sources: [vnpy/trader/engine.py:420-427]()

---

## Query APIs

### Individual Entity Queries

These methods provide $O(1)$ dictionary lookups:

| Method | Returns | Key Type |
|--------|---------|----------|
| `get_tick(vt_symbol)` | `TickData \| None` | `symbol.EXCHANGE` |
| `get_order(vt_orderid)` | `OrderData \| None` | `gateway.orderid` |
| `get_trade(vt_tradeid)` | `TradeData \| None` | `gateway.tradeid` |
| `get_position(vt_positionid)` | `PositionData \| None` | `gateway.vt_symbol.direction` |
| `get_account(vt_accountid)` | `AccountData \| None` | `gateway.accountid` |
| `get_contract(vt_symbol)` | `ContractData \| None` | `symbol.EXCHANGE` |
| `get_quote(vt_quoteid)` | `QuoteData \| None` | `gateway.quoteid` |

Sources: [vnpy/trader/engine.py:441-481](), [vnpy/trader/object.py:84](), [vnpy/trader/object.py:135](), [vnpy/trader/object.py:197]()

### Bulk Retrieval Methods

These methods return all entities of a specific type as a list:

```python
def get_all_ticks(self) -> list[TickData]:
    return list(self.ticks.values())

def get_all_active_orders(self) -> list[OrderData]:
    return list(self.active_orders.values())
```

Sources: [vnpy/trader/engine.py:483-535]()

### MainEngine Delegation

`MainEngine` exposes `OmsEngine`'s query methods by assigning them as its own attributes during initialization:

```python
oms_engine: OmsEngine = self.add_engine(OmsEngine)
self.get_tick: Callable[[str], TickData | None] = oms_engine.get_tick
self.get_order: Callable[[str], OrderData | None] = oms_engine.get_order
self.get_all_active_orders: Callable[[], list[OrderData]] = oms_engine.get_all_active_orders
```

Sources: [vnpy/trader/engine.py:144-163]()

---

## Active Order and Quote Management

### Active Status Definition

The concept of "active" is defined in the `object` module:

```python
ACTIVE_STATUSES = set([Status.SUBMITTING, Status.NOTTRADED, Status.PARTTRADED])

def is_active(self) -> bool:
    """Check if the order is active."""
    return self.status in ACTIVE_STATUSES
```

Sources: [vnpy/trader/object.py:14](), [vnpy/trader/object.py:137-141]()

### Active Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> SUBMITTING: "Order sent"
    SUBMITTING --> active_orders: "Add active"
    
    SUBMITTING --> NOTTRADED: "Accepted"
    NOTTRADED --> active_orders: "Update active"
    
    NOTTRADED --> PARTTRADED: "Partial fill"
    PARTTRADED --> active_orders: "Update active"
    
    PARTTRADED --> ALLTRADED: "Full fill"
    ALLTRADED --> Removed: "Remove active"
    
    SUBMITTING --> REJECTED: "Rejected"
    NOTTRADED --> CANCELLED: "Cancelled"
    PARTTRADED --> CANCELLED: "Cancelled"
    
    REJECTED --> Removed: "Remove active"
    CANCELLED --> Removed: "Remove active"
    
    Removed --> [*]
```

**Diagram: Active Order State Machine**

Sources: [vnpy/trader/engine.py:378-393](), [vnpy/trader/object.py:14]()

---

## Integration with OffsetConverter

### Converter Initialization and Update

`OmsEngine` creates one `OffsetConverter` instance per gateway and forwards events to it:

```python
if contract.gateway_name not in self.offset_converters:
    self.offset_converters[contract.gateway_name] = OffsetConverter(self)
```

The `OffsetConverter` maintains internal position holding structures to track detailed long/short positions and frozen volumes.

Sources: [vnpy/trader/engine.py:420-427]()

### Order Request Conversion

`OmsEngine` provides methods to interact with the converter for order routing:

```python
def convert_order_request(
    self,
    req: OrderRequest,
    gateway_name: str,
    lock: bool,
    net: bool = False
) -> list[OrderRequest]:
    """Convert original order request according to given mode."""
    converter: OffsetConverter | None = self.offset_converters.get(gateway_name, None)
    if not converter:
        return [req]
    
    reqs: list[OrderRequest] = converter.convert_order_request(req, lock, net)
    return reqs
```

Sources: [vnpy/trader/engine.py:545-559]()

---

## Summary

`OmsEngine` serves as the central source of truth for the trading system's current state.

**Key Design Principles:**
- **Event-driven updates**: All state changes occur through event processing handlers like `process_order_event`.
- **$O(1)$ query access**: Dictionary-based lookups provide instant data retrieval for strategies and UI.
- **Active subset tracking**: `active_orders` and `active_quotes` enable efficient filtering of pending actions.
- **Gateway-specific converters**: Manages `OffsetConverter` instances to handle exchange-specific position rules.

Sources: [vnpy/trader/engine.py:339-567]()

---

# Page: Data Structures and Constants

# Data Structures and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_alpha101.py](tests/test_alpha101.py)
- [tests/test_event.py](tests/test_event.py)
- [tests/test_object.py](tests/test_object.py)
- [vnpy/trader/constant.py](vnpy/trader/constant.py)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po](vnpy/trader/locale/en/LC_MESSAGES/vnpy.po)
- [vnpy/trader/locale/vnpy.pot](vnpy/trader/locale/vnpy.pot)
- [vnpy/trader/object.py](vnpy/trader/object.py)
- [vnpy/trader/wechat.py](vnpy/trader/wechat.py)

</details>



## Purpose and Scope

This page documents the core data structures and constant enumerations used throughout VeighNa's trading system. These fundamental types define how market data, orders, trades, positions, and other trading entities are represented in memory and passed between components.

**Scope of this document:**
- Data classes (dataclasses) representing trading entities: `TickData`, `BarData`, `OrderData`, `TradeData`, `PositionData`, `AccountData`, `ContractData`, `QuoteData` [vnpy/trader/object.py:30-255]()
- Request objects for system operations: `OrderRequest`, `CancelRequest`, `SubscribeRequest`, `HistoryRequest`, `QuoteRequest` [vnpy/trader/object.py:307-427]()
- Constant enumerations: `Direction`, `Offset`, `Status`, `Exchange`, `Product`, `OrderType`, `OptionType`, `Interval`, `Currency` [vnpy/trader/constant.py:10-160]()
- Base classes and logging structures: `BaseData`, `LogData` [vnpy/trader/object.py:17-27](), [vnpy/trader/object.py:219-231]()

**Related pages:**
- For event-driven architecture and how these data structures flow through the system, see [Event-Driven Architecture](2.1)
- For state management and caching of these structures, see [OmsEngine and State Management](2.3)
- For data processing utilities like `BarGenerator`, see [Data Processing Utilities](2.7)

Sources: [vnpy/trader/object.py:17-255](), [vnpy/trader/constant.py:10-160]()

---

## Data Structure Hierarchy

The following diagram illustrates the inheritance and composition relationships between core data structures:

```mermaid
graph TB
    subgraph "Base Classes"
        BaseData["BaseData<br/>• gateway_name: str<br/>• extra: dict | None"]
    end
    
    subgraph "Market Data"
        TickData["TickData<br/>• symbol, exchange, datetime<br/>• last_price, volume, turnover<br/>• bid/ask prices (5 levels)<br/>• bid/ask volumes (5 levels)<br/>• open_interest, OHLC<br/>• vt_symbol (computed)"]
        
        BarData["BarData<br/>• symbol, exchange, datetime<br/>• interval: Interval<br/>• OHLC prices<br/>• volume, turnover, open_interest<br/>• vt_symbol (computed)"]
    end
    
    subgraph "Trading Entities"
        OrderData["OrderData<br/>• symbol, exchange, orderid<br/>• type, direction, offset<br/>• price, volume, traded<br/>• status: Status<br/>• datetime, reference<br/>• vt_symbol, vt_orderid (computed)"]
        
        TradeData["TradeData<br/>• symbol, exchange<br/>• orderid, tradeid<br/>• direction, offset<br/>• price, volume, datetime<br/>• vt_symbol, vt_orderid, vt_tradeid"]
        
        PositionData["PositionData<br/>• symbol, exchange, direction<br/>• volume, frozen<br/>• price, pnl, yd_volume<br/>• vt_symbol, vt_positionid"]
        
        AccountData["AccountData<br/>• accountid<br/>• balance, frozen<br/>• available (computed)<br/>• vt_accountid"]
        
        QuoteData["QuoteData<br/>• symbol, exchange, quoteid<br/>• bid_price, bid_volume<br/>• ask_price, ask_volume<br/>• bid_offset, ask_offset<br/>• status, datetime, reference<br/>• vt_symbol, vt_quoteid"]
    end
    
    subgraph "Contract Metadata"
        ContractData["ContractData<br/>• symbol, exchange, name<br/>• product: Product<br/>• size, pricetick<br/>• min_volume, max_volume<br/>• stop_supported, net_position<br/>• option fields (if applicable)<br/>• vt_symbol"]
    end
    
    subgraph "Logging"
        LogData["LogData<br/>• msg: str<br/>• level: int<br/>• time: Datetime"]
    end
    
    BaseData --> TickData
    BaseData --> BarData
    BaseData --> OrderData
    BaseData --> TradeData
    BaseData --> PositionData
    BaseData --> AccountData
    BaseData --> ContractData
    BaseData --> QuoteData
    BaseData --> LogData
```

Sources: [vnpy/trader/object.py:17-255]()

---

## Natural Language Space to Code Entity Space Mapping

To bridge domain concepts used in trading conversations with their concrete representations in VeighNa codebase, the following mapping links natural language entities to their respective classes defined in `vnpy/trader/object.py` and `vnpy/trader/constant.py`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MarketTick["Real-time Market Quote"]
        Candle["K-Line / Candlestick"]
        ActiveOrder["Submitted Order"]
        Execution["Trade Fill / Execution"]
        Holding["Position / Inventory"]
        Wallet["Account Balance"]
        Instrument["Tradable Contract"]
    end

    subgraph "CodeEntitySpace"
        TickDataClass["TickData<br/>vnpy/trader/object.py"]
        BarDataClass["BarData<br/>vnpy/trader/object.py"]
        OrderDataClass["OrderData<br/>vnpy/trader/object.py"]
        TradeDataClass["TradeData<br/>vnpy/trader/object.py"]
        PositionDataClass["PositionData<br/>vnpy/trader/object.py"]
        AccountDataClass["AccountData<br/>vnpy/trader/object.py"]
        ContractDataClass["ContractData<br/>vnpy/trader/object.py"]
    end

    MarketTick --> TickDataClass
    Candle --> BarDataClass
    ActiveOrder --> OrderDataClass
    Execution --> TradeDataClass
    Holding --> PositionDataClass
    Wallet --> AccountDataClass
    Instrument --> ContractDataClass
```

Sources: [vnpy/trader/object.py:30-255]()

---

## Market Data Structures

### TickData

`TickData` represents real-time market tick data containing the latest trade, order book snapshot, and intraday statistics [vnpy/trader/object.py:30-36]().

**Class Definition:** [vnpy/trader/object.py:30-85]()

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Contract symbol (e.g., "rb2305") [vnpy/trader/object.py:38-38]() |
| `exchange` | `Exchange` | Exchange enum value [vnpy/trader/object.py:39-39]() |
| `datetime` | `Datetime` | Timestamp of the tick [vnpy/trader/object.py:40-40]() |
| `gateway_name` | `str` | Gateway identifier (inherited from `BaseData`) [vnpy/trader/object.py:24-24]() |
| `name` | `str` | Contract name (display name) [vnpy/trader/object.py:42-42]() |
| `volume` | `float` | Cumulative trading volume [vnpy/trader/object.py:43-43]() |
| `turnover` | `float` | Cumulative trading turnover [vnpy/trader/object.py:44-44]() |
| `open_interest` | `float` | Current open interest (futures) [vnpy/trader/object.py:45-45]() |
| `last_price` | `float` | Latest traded price [vnpy/trader/object.py:46-46]() |
| `last_volume` | `float` | Volume of last trade [vnpy/trader/object.py:47-47]() |
| `limit_up` | `float` | Upper price limit [vnpy/trader/object.py:48-48]() |
| `limit_down` | `float` | Lower price limit [vnpy/trader/object.py:49-49]() |
| `open_price` | `float` | Opening price of the day [vnpy/trader/object.py:51-51]() |
| `high_price` | `float` | Highest price of the day [vnpy/trader/object.py:52-52]() |
| `low_price` | `float` | Lowest price of the day [vnpy/trader/object.py:53-53]() |
| `pre_close` | `float` | Previous close price [vnpy/trader/object.py:54-54]() |
| `bid_price_1` to `bid_price_5` | `float` | Bid prices (levels 1-5) [vnpy/trader/object.py:56-60]() |
| `ask_price_1` to `ask_price_5` | `float` | Ask prices (levels 1-5) [vnpy/trader/object.py:62-66]() |
| `bid_volume_1` to `bid_volume_5` | `float` | Bid volumes (levels 1-5) [vnpy/trader/object.py:68-72]() |
| `ask_volume_1` to `ask_volume_5` | `float` | Ask volumes (levels 1-5) [vnpy/trader/object.py:74-78]() |
| `localtime` | `Datetime \| None` | Local reception timestamp [vnpy/trader/object.py:80-80]() |
| `vt_symbol` | `str` | Computed in `__post_init__`: `f"{symbol}.{exchange.value}"` [vnpy/trader/object.py:84-84]() |

Sources: [vnpy/trader/object.py:30-85]()

---

### BarData

`BarData` represents candlestick (OHLC) bar data for a specific time interval [vnpy/trader/object.py:88-91]().

**Class Definition:** [vnpy/trader/object.py:88-109]()

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Contract symbol [vnpy/trader/object.py:93-93]() |
| `exchange` | `Exchange` | Exchange enum value [vnpy/trader/object.py:94-94]() |
| `datetime` | `Datetime` | Bar start timestamp [vnpy/trader/object.py:95-95]() |
| `gateway_name` | `str` | Gateway identifier [vnpy/trader/object.py:24-24]() |
| `interval` | `Interval \| None` | Bar interval (MINUTE, HOUR, DAILY, WEEKLY, TICK) [vnpy/trader/object.py:97-97]() |
| `volume` | `float` | Trading volume in this bar [vnpy/trader/object.py:98-98]() |
| `turnover` | `float` | Trading turnover in this bar [vnpy/trader/object.py:99-99]() |
| `open_interest` | `float` | Open interest at bar close [vnpy/trader/object.py:100-100]() |
| `open_price` | `float` | Opening price [vnpy/trader/object.py:101-101]() |
| `high_price` | `float` | Highest price [vnpy/trader/object.py:102-102]() |
| `low_price` | `float` | Lowest price [vnpy/trader/object.py:103-103]() |
| `close_price` | `float` | Closing price [vnpy/trader/object.py:104-104]() |
| `vt_symbol` | `str` | Computed: `f"{symbol}.{exchange.value}"` [vnpy/trader/object.py:108-108]() |

Sources: [vnpy/trader/object.py:88-109]()

---

## Trading Data Structures

### OrderData

`OrderData` tracks the latest status of a specific order throughout its lifecycle [vnpy/trader/object.py:112-116]().

**Class Definition:** [vnpy/trader/object.py:112-151]()

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Contract symbol [vnpy/trader/object.py:118-118]() |
| `exchange` | `Exchange` | Exchange enum value [vnpy/trader/object.py:119-119]() |
| `orderid` | `str` | Order ID from exchange/gateway [vnpy/trader/object.py:120-120]() |
| `gateway_name` | `str` | Gateway identifier [vnpy/trader/object.py:24-24]() |
| `type` | `OrderType` | LIMIT, MARKET, STOP, FAK, FOK, RFQ [vnpy/trader/object.py:122-122]() |
| `direction` | `Direction \| None` | LONG or SHORT [vnpy/trader/object.py:123-123]() |
| `offset` | `Offset` | NONE, OPEN, CLOSE, CLOSETODAY, CLOSEYESTERDAY [vnpy/trader/object.py:124-124]() |
| `price` | `float` | Order price [vnpy/trader/object.py:125-125]() |
| `volume` | `float` | Total order volume [vnpy/trader/object.py:126-126]() |
| `traded` | `float` | Filled volume [vnpy/trader/object.py:127-127]() |
| `status` | `Status` | SUBMITTING, NOTTRADED, PARTTRADED, ALLTRADED, CANCELLED, REJECTED [vnpy/trader/object.py:128-128]() |
| `datetime` | `Datetime \| None` | Order creation timestamp [vnpy/trader/object.py:129-129]() |
| `reference` | `str` | User-defined reference string [vnpy/trader/object.py:130-130]() |
| `vt_symbol` | `str` | Computed: `f"{symbol}.{exchange.value}"` [vnpy/trader/object.py:134-134]() |
| `vt_orderid` | `str` | Computed: `f"{gateway_name}.{orderid}"` [vnpy/trader/object.py:135-135]() |

**Key Methods:**
- `is_active() -> bool`: Returns `True` if status is SUBMITTING, NOTTRADED, or PARTTRADED [vnpy/trader/object.py:137-141]().
- `create_cancel_request() -> CancelRequest`: Creates a cancel request for this order [vnpy/trader/object.py:143-150]().

Sources: [vnpy/trader/object.py:112-151]()

---

### TradeData

`TradeData` represents a single trade fill (execution). One order can generate multiple trade fills [vnpy/trader/object.py:154-157]().

**Class Definition:** [vnpy/trader/object.py:154-176]()

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Contract symbol [vnpy/trader/object.py:160-160]() |
| `exchange` | `Exchange` | Exchange enum value [vnpy/trader/object.py:161-161]() |
| `orderid` | `str` | Associated order ID [vnpy/trader/object.py:162-162]() |
| `tradeid` | `str` | Unique trade ID from exchange [vnpy/trader/object.py:163-163]() |
| `gateway_name` | `str` | Gateway identifier [vnpy/trader/object.py:24-24]() |
| `direction` | `Direction \| None` | LONG or SHORT [vnpy/trader/object.py:164-164]() |
| `offset` | `Offset` | NONE, OPEN, CLOSE, CLOSETODAY, CLOSEYESTERDAY [vnpy/trader/object.py:166-166]() |
| `price` | `float` | Execution price [vnpy/trader/object.py:167-167]() |
| `volume` | `float` | Executed volume [vnpy/trader/object.py:168-168]() |
| `datetime` | `Datetime \| None` | Execution timestamp [vnpy/trader/object.py:169-169]() |

Sources: [vnpy/trader/object.py:154-176]()

---

### PositionData

`PositionData` tracks individual position holdings for each symbol-exchange-direction combination [vnpy/trader/object.py:179-181]().

**Class Definition:** [vnpy/trader/object.py:179-198]()

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Contract symbol [vnpy/trader/object.py:184-184]() |
| `exchange` | `Exchange` | Exchange enum value [vnpy/trader/object.py:185-185]() |
| `direction` | `Direction` | LONG or SHORT [vnpy/trader/object.py:186-186]() |
| `volume` | `float` | Current position volume [vnpy/trader/object.py:188-188]() |
| `frozen` | `float` | Frozen volume (pending orders) [vnpy/trader/object.py:189-189]() |
| `price` | `float` | Average position price [vnpy/trader/object.py:190-190]() |
| `pnl` | `float` | Position profit/loss [vnpy/trader/object.py:191-191]() |
| `yd_volume` | `float` | Yesterday's position volume (for SHFE/INE) [vnpy/trader/object.py:192-192]() |
| `vt_positionid` | `str` | Computed: `f"{gateway_name}.{vt_symbol}.{direction.value}"` [vnpy/trader/object.py:197-197]() |

Sources: [vnpy/trader/object.py:179-198]()

---

### AccountData

`AccountData` contains account balance information including total balance, frozen funds, and available funds [vnpy/trader/object.py:201-204]().

**Class Definition:** [vnpy/trader/object.py:201-216]()

| Field | Type | Description |
|-------|------|-------------|
| `accountid` | `str` | Account identifier from gateway [vnpy/trader/object.py:207-207]() |
| `balance` | `float` | Total account balance [vnpy/trader/object.py:209-209]() |
| `frozen` | `float` | Frozen funds [vnpy/trader/object.py:210-210]() |
| `available` | `float` | Computed: `balance - frozen` [vnpy/trader/object.py:214-214]() |

Sources: [vnpy/trader/object.py:201-216]()

---

## Contract and Quote Data

### ContractData

`ContractData` stores static metadata about a tradable contract/instrument [vnpy/trader/object.py:233-236]().

**Class Definition:** [vnpy/trader/object.py:233-255]()

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Contract symbol [vnpy/trader/object.py:238-238]() |
| `exchange` | `Exchange` | Exchange enum value [vnpy/trader/object.py:239-239]() |
| `name` | `str` | Display name [vnpy/trader/object.py:240-240]() |
| `product` | `Product` | EQUITY, FUTURES, OPTION, etc. [vnpy/trader/object.py:241-241]() |
| `size` | `float` | Contract multiplier [vnpy/trader/object.py:242-242]() |
| `pricetick` | `float` | Minimum price movement [vnpy/trader/object.py:243-243]() |
| `min_volume` | `float` | Minimum order volume [vnpy/trader/object.py:245-245]() |
| `stop_supported` | `bool` | Whether stop orders are supported [vnpy/trader/object.py:247-247]() |
| `net_position` | `bool` | Whether gateway uses net position mode [vnpy/trader/object.py:248-248]() |

Sources: [vnpy/trader/object.py:233-255]()

---

## Constants and Enumerations

VeighNa uses Python `Enum` classes for type-safe constants defined in `vnpy/trader/constant.py` [vnpy/trader/constant.py:5-160]().

### Direction
Represents the direction of orders, trades, and positions [vnpy/trader/constant.py:10-13]().
- `LONG`: Long position / Buy [vnpy/trader/constant.py:14-14]()
- `SHORT`: Short position / Sell [vnpy/trader/constant.py:15-15]()
- `NET`: Net position (for net-mode exchanges) [vnpy/trader/constant.py:16-16]()
Sources: [vnpy/trader/constant.py:10-17]()

### Offset
Represents the offset type for opening or closing positions [vnpy/trader/constant.py:19-22]().
- `NONE`: No offset [vnpy/trader/constant.py:23-23]()
- `OPEN`: Open new position [vnpy/trader/constant.py:24-24]()
- `CLOSE`: Close existing position [vnpy/trader/constant.py:25-25]()
- `CLOSETODAY`: Close today's position (T0) [vnpy/trader/constant.py:26-26]()
- `CLOSEYESTERDAY`: Close yesterday's position (T-1) [vnpy/trader/constant.py:27-27]()
Sources: [vnpy/trader/constant.py:19-28]()

### Status
Order and quote status throughout their lifecycle [vnpy/trader/constant.py:30-33]().
- `SUBMITTING`: Order being submitted [vnpy/trader/constant.py:34-34]()
- `NOTTRADED`: Order submitted but not filled [vnpy/trader/constant.py:35-35]()
- `PARTTRADED`: Order partially filled [vnpy/trader/constant.py:36-36]()
- `ALLTRADED`: Order completely filled [vnpy/trader/constant.py:37-37]()
- `CANCELLED`: Order cancelled [vnpy/trader/constant.py:38-38]()
- `REJECTED`: Order rejected by exchange [vnpy/trader/constant.py:39-40]()
Sources: [vnpy/trader/constant.py:30-40]()

### Exchange
Comprehensive list of supported exchanges [vnpy/trader/constant.py:82-85]().
- **Chinese**: `CFFEX`, `SHFE`, `CZCE`, `DCE`, `INE`, `GFEX`, `SSE`, `SZSE`, `BSE`, `SGE`, etc. [vnpy/trader/constant.py:86-102]()
- **Global**: `SMART`, `NYSE`, `NASDAQ`, `ARCA`, `NYMEX`, `COMEX`, `CME`, `ICE`, `SEHK`, `HKFE`, `SGX`, `LME`, etc. [vnpy/trader/constant.py:103-136]()
Sources: [vnpy/trader/constant.py:82-140]()

### Interval
Time interval for bar data aggregation [vnpy/trader/constant.py:152-155]().
- `MINUTE`: "1m" [vnpy/trader/constant.py:156-156]()
- `HOUR`: "1h" [vnpy/trader/constant.py:157-157]()
- `DAILY`: "d" [vnpy/trader/constant.py:158-158]()
- `WEEKLY`: "w" [vnpy/trader/constant.py:159-159]()
- `TICK`: "tick" [vnpy/trader/constant.py:160-160]()
Sources: [vnpy/trader/constant.py:152-160]()

---

## VT Symbol Convention

Throughout VeighNa, the `vt_symbol` convention is used to uniquely identify contracts across different exchanges.

**Format:** `"{symbol}.{exchange.value}"` [vnpy/trader/object.py:84-84]()

Sources: [vnpy/trader/object.py:84-84]()

---

## Logging Constants

### LogData
Used for recording log messages on GUI or in log files [vnpy/trader/object.py:219-222]().
- `msg`: Log message content [vnpy/trader/object.py:224-224]()
- `level`: Log level (default: `INFO = 20`) [vnpy/trader/object.py:225-225]()
- `time`: Automatically set to `Datetime.now()` [vnpy/trader/object.py:229-229]()
Sources: [vnpy/trader/object.py:219-231]()

---

# Page: Gateway System

# Gateway System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/info/gateway.md](docs/community/info/gateway.md)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/object.py](vnpy/trader/object.py)

</details>



## Purpose and Scope

The Gateway System serves as VeighNa's abstraction layer for connecting to external trading systems, including futures brokers (CTP, XTP), global brokers (Interactive Brokers), cryptocurrency exchanges (Binance, OKX), and data providers (RQData, XtQuant). This document covers the `BaseGateway` class interface, event publishing mechanisms, gateway lifecycle management, request objects, and implementation patterns.

For information about how `MainEngine` orchestrates gateways, see [MainEngine and System Orchestration](). For details on the event-driven architecture that gateways use, see [Event-Driven Architecture](). For data structures used by gateways, see [Data Structures and Constants]().

Sources: [vnpy/trader/gateway.py:1-278]()

---

## Gateway System Architecture

The following diagram shows how gateways fit into VeighNa's overall architecture, bridging system components to their respective code entities:

### Gateway System Integration
```mermaid
graph TB
    subgraph "External_Systems"
        Exchange1["CTP_Futures_Server"]
        Exchange2["Interactive_Brokers_TWS"]
        Exchange3["XTP_Stock_Server"]
        DataProvider["RQData_Service"]
    end
    
    subgraph "Gateway_Layer"
        CTPGateway["CtpGateway<br/>vnpy_ctp.gateway.CtpGateway"]
        IBGateway["IbGateway<br/>vnpy_ib.gateway.IbGateway"]
        XTPGateway["XtpGateway<br/>vnpy_xtp.gateway.XtpGateway"]
        RQGateway["RqdataGateway<br/>vnpy_rqdata.gateway.RqdataGateway"]
    end
    
    subgraph "VeighNa_Core"
        EventEngine["EventEngine<br/>vnpy.event.engine.EventEngine"]
        MainEngine["MainEngine<br/>vnpy.trader.engine.MainEngine"]
        OmsEngine["OmsEngine<br/>vnpy.trader.engine.OmsEngine"]
    end
    
    subgraph "Published_Events"
        TickEvent["EVENT_TICK"]
        OrderEvent["EVENT_ORDER"]
        TradeEvent["EVENT_TRADE"]
        PositionEvent["EVENT_POSITION"]
        AccountEvent["EVENT_ACCOUNT"]
        ContractEvent["EVENT_CONTRACT"]
    end
    
    Exchange1 -.->|"Market Data & Order Updates"| CTPGateway
    Exchange2 -.->|"Market Data & Order Updates"| IBGateway
    Exchange3 -.->|"Market Data & Order Updates"| XTPGateway
    DataProvider -.->|"Historical Data"| RQGateway
    
    CTPGateway -->|"on_tick / on_order / on_trade"| EventEngine
    IBGateway -->|"on_tick / on_order / on_trade"| EventEngine
    XTPGateway -->|"on_tick / on_order / on_trade"| EventEngine
    RQGateway -->|"on_tick"| EventEngine
    
    EventEngine --> TickEvent
    EventEngine --> OrderEvent
    EventEngine --> TradeEvent
    EventEngine --> PositionEvent
    EventEngine --> AccountEvent
    EventEngine --> ContractEvent
    
    MainEngine -->|"send_order / cancel_order"| CTPGateway
    MainEngine -->|"subscribe"| CTPGateway
    
    TickEvent --> OmsEngine
    OrderEvent --> OmsEngine
    TradeEvent --> OmsEngine
```

Sources: [vnpy/trader/gateway.py:37-278](), [vnpy/trader/engine.py:89-137]()

---

## BaseGateway Interface

### Class Definition and Core Properties

The `BaseGateway` abstract class defined in `vnpy.trader.gateway` provides the contract that all exchange and broker gateway implementations must follow [vnpy/trader/gateway.py:37-37]().

| Property | Type | Description |
|----------|------|-------------|
| `default_name` | `str` | Default gateway instance name (e.g., `"CTP"`, `"IB"`) [vnpy/trader/gateway.py:77]() |
| `default_setting` | `dict` | Configuration fields required for connection (e.g., server address, credentials) [vnpy/trader/gateway.py:80]() |
| `exchanges` | `list[Exchange]` | List of supported exchanges (e.g., `[Exchange.SHFE, Exchange.CFFEX]`) [vnpy/trader/gateway.py:83]() |
| `event_engine` | `EventEngine` | Reference to system event engine for publishing events [vnpy/trader/gateway.py:89]() |
| `gateway_name` | `str` | Unique instance name for this gateway (allows multiple instances) [vnpy/trader/gateway.py:90]() |

Sources: [vnpy/trader/gateway.py:37-91]()

### Gateway Interface Methods

### BaseGateway Method Map
```mermaid
graph TB
    BaseGateway["BaseGateway<br/>vnpy.trader.gateway.BaseGateway"]
    
    subgraph "Abstract_Methods"
        Connect["connect(setting: dict)<br/>vnpy.trader.gateway.BaseGateway.connect"]
        Close["close()<br/>vnpy.trader.gateway.BaseGateway.close"]
        Subscribe["subscribe(req: SubscribeRequest)<br/>vnpy.trader.gateway.BaseGateway.subscribe"]
        SendOrder["send_order(req: OrderRequest) -> str<br/>vnpy.trader.gateway.BaseGateway.send_order"]
        CancelOrder["cancel_order(req: CancelRequest)<br/>vnpy.trader.gateway.BaseGateway.cancel_order"]
    end
    
    subgraph "Optional_Methods"
        SendQuote["send_quote(req: QuoteRequest) -> str<br/>vnpy.trader.gateway.BaseGateway.send_quote"]
        CancelQuote["cancel_quote(req: CancelRequest)<br/>vnpy.trader.gateway.BaseGateway.cancel_quote"]
    end
    
    subgraph "Event_Publishing_Methods"
        OnTick["on_tick(tick: TickData)<br/>vnpy.trader.gateway.BaseGateway.on_tick"]
        OnOrder["on_order(order: OrderData)<br/>vnpy.trader.gateway.BaseGateway.on_order"]
        OnTrade["on_trade(trade: TradeData)<br/>vnpy.trader.gateway.BaseGateway.on_trade"]
        OnPosition["on_position(position: PositionData)<br/>vnpy.trader.gateway.BaseGateway.on_position"]
        OnAccount["on_account(account: AccountData)<br/>vnpy.trader.gateway.BaseGateway.on_account"]
        OnContract["on_contract(contract: ContractData)<br/>vnpy.trader.gateway.BaseGateway.on_contract"]
    end
    
    BaseGateway --> Connect
    BaseGateway --> Close
    BaseGateway --> Subscribe
    BaseGateway --> SendOrder
    BaseGateway --> CancelOrder
    
    BaseGateway -.-> SendQuote
    BaseGateway -.-> CancelQuote
    
    BaseGateway --> OnTick
    BaseGateway --> OnOrder
    BaseGateway --> OnTrade
    BaseGateway --> OnPosition
    BaseGateway --> OnAccount
    BaseGateway --> OnContract
```

Sources: [vnpy/trader/gateway.py:166-278]()

---

## Gateway Lifecycle

### Connection and Initialization Flow

The following sequence diagram outlines the complete lifecycle of a gateway instance managed via `MainEngine`:

```mermaid
sequenceDiagram
    participant ME as MainEngine<br/>vnpy.trader.engine.MainEngine
    participant GW as BaseGateway<br/>vnpy.trader.gateway.BaseGateway
    participant API as Broker_API
    participant EE as EventEngine<br/>vnpy.event.engine.EventEngine
    
    Note over ME,EE: 1. Gateway Registration
    ME->>GW: __init__(event_engine, gateway_name)
    
    Note over ME,EE: 2. Connection Initiation
    ME->>GW: connect(setting)
    GW->>API: Establish connection
    API-->>GW: Connection established
    GW->>GW: write_log("Connected")
    
    Note over ME,EE: 3. Initial Data Queries
    GW->>API: Query contracts
    API-->>GW: Contract data
    GW->>GW: on_contract(contract)
    GW->>EE: Put EVENT_CONTRACT
    
    GW->>API: Query account
    API-->>GW: Account data
    GW->>GW: on_account(account)
    GW->>EE: Put EVENT_ACCOUNT
    
    GW->>API: Query positions
    API-->>GW: Position data
    GW->>GW: on_position(position)
    GW->>EE: Put EVENT_POSITION
    
    Note over ME,EE: 4. Market Data Subscription
    ME->>GW: subscribe(req)
    GW->>API: Subscribe to symbol
    
    Note over ME,EE: 5. Real-time Updates
    loop Continuous Updates
        API-->>GW: Market tick
        GW->>GW: on_tick(tick)
        GW->>EE: Put EVENT_TICK
        
        API-->>GW: Order update
        GW->>GW: on_order(order)
        GW->>EE: Put EVENT_ORDER
    end
    
    Note over ME,EE: 6. Gateway Closure
    ME->>GW: close()
    GW->>API: Disconnect
    GW->>GW: write_log("Disconnected")
```

### Connection Requirements

When implementing the abstract `connect` method, gateways must fulfill these operational steps [vnpy/trader/gateway.py:167-185]():

1. **Establish network/session connection** to the broker server [vnpy/trader/gateway.py:172]().
2. **Log connected status** once the session is fully established [vnpy/trader/gateway.py:173]().
3. **Query core entities and trigger callbacks** [vnpy/trader/gateway.py:174-179]():
   - Contracts: `on_contract()` [vnpy/trader/gateway.py:175]()
   - Account asset: `on_account()` [vnpy/trader/gateway.py:176]()
   - Account holding positions: `on_position()` [vnpy/trader/gateway.py:177]()
   - Active/existing orders: `on_order()` [vnpy/trader/gateway.py:178]()
   - Trades: `on_trade()` [vnpy/trader/gateway.py:179]()
4. **Handle query failures** by writing appropriate log messages via `write_log()` [vnpy/trader/gateway.py:180]().

Sources: [vnpy/trader/gateway.py:167-186]()

---

## Event Publishing Mechanism

### Event Callback Methods

Gateways publish data updates to the system through standardized callback methods defined in `BaseGateway`. Each method constructs an `Event` object and dispatches it into the `EventEngine` queue [vnpy/trader/gateway.py:92-158]():

| Method | Parameters | Published Events | Description |
|--------|-----------|------------------|-------------|
| `on_tick()` | `TickData` | `EVENT_TICK` + specific `vt_symbol` | Market data update [vnpy/trader/gateway.py:99-106]() |
| `on_trade()` | `TradeData` | `EVENT_TRADE` + specific `vt_symbol` | Execution update [vnpy/trader/gateway.py:107-114]() |
| `on_order()` | `OrderData` | `EVENT_ORDER` + specific `vt_orderid` | Order status update [vnpy/trader/gateway.py:115-122]() |
| `on_position()` | `PositionData` | `EVENT_POSITION` + specific `vt_symbol` | Holding update [vnpy/trader/gateway.py:123-130]() |
| `on_account()` | `AccountData` | `EVENT_ACCOUNT` + specific `vt_accountid` | Balance update [vnpy/trader/gateway.py:131-138]() |
| `on_quote()` | `QuoteData` | `EVENT_QUOTE` + specific `vt_symbol` | Two-sided quote update [vnpy/trader/gateway.py:139-146]() |
| `on_log()` | `LogData` | `EVENT_LOG` | Log message [vnpy/trader/gateway.py:147-152]() |
| `on_contract()` | `ContractData` | `EVENT_CONTRACT` | Contract metadata update [vnpy/trader/gateway.py:153-158]() |

### Dual-Publishing Implementation

Each data callback pushes two distinct events: a general broadcast event (e.g., `EVENT_TICK`) and a targeted entity event (e.g., `EVENT_TICK + tick.vt_symbol`) [vnpy/trader/gateway.py:99-106]():

```python
def on_tick(self, tick: TickData) -> None:
    """Tick event push."""
    self.on_event(EVENT_TICK, tick)
    self.on_event(EVENT_TICK + tick.vt_symbol, tick)
```

Sources: [vnpy/trader/gateway.py:92-159]()

---

## Order Management and Trading Operations

### Request Objects

Gateways process outgoing user operations using standard request data classes defined in `vnpy.trader.object`:
- `OrderRequest`: Contains parameters for submitting orders (`symbol`, `exchange`, `direction`, `offset`, `type`, `price`, `volume`, `reference`) [vnpy/trader/object.py:33-33]().
- `CancelRequest`: Contains parameters for cancelling orders (`orderid`, `symbol`, `exchange`) [vnpy/trader/object.py:31-31]().
- `SubscribeRequest`: Contains parameters for market data subscription (`symbol`, `exchange`) [vnpy/trader/object.py:36-36]().

### Send Order Flow

When `send_order` is invoked on a gateway, the implementation must execute the following steps [vnpy/trader/gateway.py:203-217]():
1. Create an `OrderData` instance from `OrderRequest` using helper methods like `OrderRequest.create_order_data`.
2. Assign a unique `orderid` within the gateway instance scope.
3. Transmit the request to the underlying broker server.
4. Set `OrderData.status` to `Status.SUBMITTING` if successfully sent, or `Status.REJECTED` if transmission fails.
5. Trigger the `on_order` callback with the updated order object.
6. Return the generated `vt_orderid`.

### Trading Flow Architecture
```mermaid
graph LR
    subgraph "Gateway_Layer"
        GatewayAPI["Gateway_API_Handler"]
        OnTick["on_tick(tick)"]
        OnOrder["on_order(order)"]
        OnTrade["on_trade(trade)"]
    end
    
    subgraph "Event_Publishing"
        OnEvent["on_event(type, data)"]
        CreateEvent["Event(type, data)"]
    end
    
    subgraph "EventEngine_Queue"
        Queue["Event_Queue<br/>vnpy.event.engine.EventEngine._queue"]
    end
    
    subgraph "Published_Events"
        GeneralTick["EVENT_TICK"]
        SymbolTick["EVENT_TICK+rb2510.SHFE"]
        GeneralOrder["EVENT_ORDER"]
        SymbolOrder["EVENT_ORDER+CTP.000123"]
    end
    
    GatewayAPI -->|"Broker callback"| OnTick
    GatewayAPI -->|"Broker callback"| OnOrder
    GatewayAPI -->|"Broker callback"| OnTrade
    
    OnTick -->|"Call twice"| OnEvent
    OnOrder -->|"Call twice"| OnEvent
    OnTrade -->|"Call twice"| OnEvent
    
    OnEvent --> CreateEvent
    CreateEvent -->|"event_engine.put()"| Queue
```

Sources: [vnpy/trader/gateway.py:195-227](), [vnpy/trader/object.py:31-36]()

---

## Implementation Requirements and Best Practices

When developing custom gateways or extending existing ones, developers must adhere to the design principles specified in `BaseGateway` [vnpy/trader/gateway.py:46-74]():

1. **Thread Safety**: All methods and callback handlers must be fully thread-safe, avoiding mutable shared state between objects [vnpy/trader/gateway.py:47-49]().
2. **Non-Blocking Execution**: Gateway methods must not block the calling thread (such as the main GUI thread or strategy event loop) [vnpy/trader/gateway.py:50]().
3. **Automatic Reconnection**: Gateways should implement automatic reconnection logic if the network connection to the broker drops [vnpy/trader/gateway.py:52]().
4. **Data Immutability**: Objects passed to callback functions (`on_tick`, `on_order`, etc.) must be treated as constant. If cached internally, a copy (e.g., using `copy.copy`) must be provided to the callback [vnpy/trader/gateway.py:67-70]().

Sources: [vnpy/trader/gateway.py:46-74]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [vnpy/trader/logger.py](vnpy/trader/logger.py)
- [vnpy/trader/ui/__init__.py](vnpy/trader/ui/__init__.py)
- [vnpy/trader/ui/ico/about.ico](vnpy/trader/ui/ico/about.ico)
- [vnpy/trader/ui/ico/connect.ico](vnpy/trader/ui/ico/connect.ico)
- [vnpy/trader/ui/ico/contract.ico](vnpy/trader/ui/ico/contract.ico)
- [vnpy/trader/ui/ico/database.ico](vnpy/trader/ui/ico/database.ico)
- [vnpy/trader/ui/ico/editor.ico](vnpy/trader/ui/ico/editor.ico)
- [vnpy/trader/ui/ico/exit.ico](vnpy/trader/ui/ico/exit.ico)
- [vnpy/trader/ui/ico/restore.ico](vnpy/trader/ui/ico/restore.ico)
- [vnpy/trader/ui/mainwindow.py](vnpy/trader/ui/mainwindow.py)
- [vnpy/trader/ui/qt.py](vnpy/trader/ui/qt.py)
- [vnpy/trader/ui/widget.py](vnpy/trader/ui/widget.py)

</details>



## Overview

VeighNa's user interface layer provides Qt-based visual components for real-time trading operations. The UI system is built on PySide6 and follows an event-driven architecture where components subscribe to `EventEngine` events and update automatically when trading data changes [vnpy/trader/ui/widget.py:21-29](), [vnpy/trader/ui/qt.py:14]().

The UI layer consists of:
- **MainWindow**: Root application window with dockable widgets, menus, and toolbars [vnpy/trader/ui/mainwindow.py:40-69]()
- **Monitor components**: Tabular displays inheriting from `BaseMonitor` for real-time data monitoring [vnpy/trader/ui/mainwindow.py:17-24](), [vnpy/trader/ui/widget.py:241-262]()
- **TradingWidget**: Manual order entry interface with market depth display [vnpy/trader/ui/mainwindow.py:27](), [vnpy/trader/ui/widget.py:692]()
- **Cell types**: Specialized `QTableWidgetItem` subclasses (`BaseCell`, `EnumCell`, `DirectionCell`, etc.) for data formatting [vnpy/trader/ui/widget.py:60-238]()
- **Qt binding layer & Exception Handling**: Application setup, dark stylesheet application via `qdarkstyle`, and global exception trapping via `ExceptionWidget` [vnpy/trader/ui/qt.py:25-141]()
- **Dialogs and Icon Resources**: Connection dialogs, contract managers, global settings editors, and icon resource loaders [vnpy/trader/ui/mainwindow.py:25-33]()

All UI code resides in `vnpy/trader/ui/` with main components in `vnpy/trader/ui/widget.py` [vnpy/trader/ui/widget.py:1](), `vnpy/trader/ui/mainwindow.py` [vnpy/trader/ui/mainwindow.py:1](), and `vnpy/trader/ui/qt.py` [vnpy/trader/ui/qt.py:1]().

Sources: [vnpy/trader/ui/widget.py:1-42](), [vnpy/trader/ui/mainwindow.py:1-40](), [vnpy/trader/ui/qt.py:1-79]()

---

## Main Window Architecture

The `MainWindow` class serves as the root container for all UI components in VeighNa Trader. It initializes the trading interface with dockable widgets, menu bars, and toolbars [vnpy/trader/ui/mainwindow.py:40-69]().

```mermaid
graph TB
    subgraph "MainWindow Class Structure [mainwindow.py:40]"
        MW["MainWindow<br/>(QMainWindow)"]
        
        subgraph "Left Dock: LeftDockWidgetArea"
            TW["TradingWidget<br/>[mainwindow.py:77]"]
        end
        
        subgraph "Right Dock: RightDockWidgetArea"
            TM["TickMonitor<br/>[mainwindow.py:80]"]
            OM["OrderMonitor<br/>[mainwindow.py:85]"]
            AM["ActiveOrderMonitor<br/>[mainwindow.py:90]"]
            TRM["TradeMonitor<br/>[mainwindow.py:95]"]
        end
        
        subgraph "Bottom Dock: BottomDockWidgetArea"
            LM["LogMonitor<br/>[mainwindow.py:100]"]
            ACM["AccountMonitor<br/>[mainwindow.py:105]"]
            PM["PositionMonitor<br/>[mainwindow.py:110]"]
        end
        
        subgraph "Menu Bar [mainwindow.py:127]"
            SYSMENU["init_menu: '系统'<br/>connect_gateway()"]
            APPMENU["init_menu: '功能'<br/>open_widget()"]
            HELPMENU["init_menu: '帮助'"]
        end
        
        subgraph "Toolbar [mainwindow.py:67]"
            TOOLBAR["init_toolbar()<br/>QToolBar"]
        end
    end
    
    MW -->|"create_dock()"| TW
    MW -->|"create_dock()"| TM
    MW -->|"create_dock()"| OM
    MW -->|"create_dock()"| AM
    MW -->|"create_dock()"| TRM
    MW -->|"create_dock()"| LM
    MW -->|"create_dock()"| ACM
    MW -->|"create_dock()"| PM
    MW -->|"init_menu()"| SYSMENU
    MW -->|"init_menu()"| APPMENU
    MW -->|"init_menu()"| HELPMENU
    MW -->|"init_toolbar()"| TOOLBAR
    
    ME["MainEngine"] -.->|"passed to __init__"| MW
    EE["EventEngine"] -.->|"passed to __init__"| MW
    EE -.->|"EVENT_TICK"| TM
    EE -.->|"EVENT_ORDER"| OM
    EE -.->|"EVENT_TRADE"| TRM
    EE -.->|"EVENT_POSITION"| PM
    EE -.->|"EVENT_ACCOUNT"| ACM
    EE -.->|"EVENT_LOG"| LM
```

**Diagram: MainWindow Component Layout and Code Structure**

Sources: [vnpy/trader/ui/mainwindow.py:45-122](), [vnpy/trader/ui/mainwindow.py:127-209]()

### MainWindow Initialization

The `MainWindow` constructor accepts `MainEngine` and `EventEngine` instances [vnpy/trader/ui/mainwindow.py:45-53]():

```python
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, main_engine: MainEngine, event_engine: EventEngine) -> None:
        super().__init__()
        self.main_engine: MainEngine = main_engine
        self.event_engine: EventEngine = event_engine
        self.widgets: dict[str, QtWidgets.QWidget] = {}
        self.monitors: dict[str, BaseMonitor] = {}
        self.init_ui()
```

Key initialization sequence:
1. **init_dock()** [vnpy/trader/ui/mainwindow.py:71-122](): Creates dockable monitor widgets using `create_dock()`.
2. **init_toolbar()** [vnpy/trader/ui/mainwindow.py:67](): Creates a `QToolBar` for quick access to app features.
3. **init_menu()** [vnpy/trader/ui/mainwindow.py:123-209](): Builds the menu bar, dynamically adding connected gateways [vnpy/trader/ui/mainwindow.py:133-143]() and loaded applications [vnpy/trader/ui/mainwindow.py:156-165]().
4. **load_window_setting()** [vnpy/trader/ui/mainwindow.py:69](): Restores the previous window layout.

Sources: [vnpy/trader/ui/mainwindow.py:45-209]()

---

## BaseMonitor Pattern

The `BaseMonitor` class implements a reusable pattern for displaying real-time tabular data. It combines Qt's `QTableWidget` with VeighNa's event system to automatically update when new data arrives [vnpy/trader/ui/widget.py:241-262]().

```mermaid
graph TB
    subgraph "BaseMonitor Abstract Pattern [widget.py:241]"
        BM["BaseMonitor<br/>(QTableWidget)"]
        
        EE["EventEngine"] -->|"register(event_type,<br/>signal.emit)"| SIGNAL["signal<br/>(QtCore.Signal)"]
        SIGNAL -->|"emit(Event)"| PROCESS["process_event(event)"]
        
        PROCESS -->|"insert_new_row(data)"| INSERT["insertRow(0)<br/>setItem(0, col, cell)"]
        PROCESS -->|"update_old_row(data)"| UPDATE["cell.set_content()"]
        
        subgraph "Instance Attributes"
            CELLS["cells: dict[str, dict]<br/>Maps data_key -> row_cells"]
            HEADERS["headers: dict"]
            EVENTTYPE["event_type: str"]
            DATAKEY["data_key: str"]
        end
        
        PROCESS --> CELLS
        HEADERS --> INSERT
    end
    
    subgraph "Concrete Implementations"
        TM["TickMonitor"]
        OM["OrderMonitor"]
        TRM["TradeMonitor"]
        PM["PositionMonitor"]
        ACM["AccountMonitor"]
        LM["LogMonitor"]
    end
    
    BM -.->|"inherits"| TM
    BM -.->|"inherits"| OM
    BM -.->|"inherits"| TRM
    BM -.->|"inherits"| PM
    BM -.->|"inherits"| ACM
    BM -.->|"inherits"| LM
```

**Diagram: BaseMonitor Event-Driven Update Pattern**

Sources: [vnpy/trader/ui/widget.py:241-262]()

### Event Processing Flow

When an event arrives, the monitor processes it through the Qt signal-slot mechanism:
1. **Registration**: `register_event()` connects the monitor's `signal` to the `EventEngine`.
2. **Signal Delivery**: `EventEngine` calls `signal.emit(event)` asynchronously or synchronously.
3. **Thread-Safe Processing**: The Qt signal delivers the event payload to the main GUI thread.
4. **Row Operations**: `insert_new_row()` inserts new data at row 0, while `update_old_row()` refreshes existing cells using the internal `cells` lookup dictionary.

Sources: [vnpy/trader/ui/widget.py:241-262]()

---

## Cell Types for Data Formatting

VeighNa provides specialized cell classes that format and color-code data appropriately. All cells inherit from `BaseCell` [vnpy/trader/ui/widget.py:60]().

| Cell Class | Purpose | Visual Behavior |
|:---|:---|:---|
| `BaseCell` | Generic cell | Center-aligned text [vnpy/trader/ui/widget.py:74]() |
| `EnumCell` | Enum display | Uses `.value` of the enum [vnpy/trader/ui/widget.py:117]() |
| `DirectionCell`| Trading direction | Red for LONG, Green for SHORT [vnpy/trader/ui/widget.py:137-140]() |
| `BidCell` | Market bid | Pink foreground [vnpy/trader/ui/widget.py:154]() |
| `AskCell` | Market ask | Light green foreground [vnpy/trader/ui/widget.py:168]() |
| `PnlCell` | Profit & Loss | Green for negative, Red for positive [vnpy/trader/ui/widget.py:189-192]() |
| `TimeCell` | Timestamp | Formats as `HH:MM:SS.mmm` with local timezone conversion [vnpy/trader/ui/widget.py:215-222]() |

Sources: [vnpy/trader/ui/widget.py:60-238]()

---

## Qt Binding Layer and Exception Handling

The Qt binding and application lifecycle layer is initialized via `create_qapp()` in `vnpy/trader/ui/qt.py` [vnpy/trader/ui/qt.py:25]().

### Application Setup (`create_qapp`)
- **Stylesheet**: Loads the dark theme stylesheet using `qdarkstyle` for PySide6 [vnpy/trader/ui/qt.py:30-31]().
- **Font & Icon**: Sets application font from settings and window icon from `vnpy.ico` [vnpy/trader/ui/qt.py:34-39]().
- **Exception Hook**: Overrides `sys.excepthook` and `threading.excepthook` to intercept unhandled exceptions in both main and background threads, routing them to an instance of `ExceptionWidget` [vnpy/trader/ui/qt.py:50-77]().

### ExceptionWidget
`ExceptionWidget` captures traceback strings and presents them in a modal text area with options to copy traceback text or open the community help forum [vnpy/trader/ui/qt.py:82-141]().

Sources: [vnpy/trader/ui/qt.py:21-141]()

---

## Icon Resources

VeighNa includes a collection of vector and raster icon resources located under `vnpy/trader/ui/ico/` [vnpy/trader/ui/qt.py:18](), [vnpy/trader/ui/mainwindow.py:33](). These icons are loaded via `get_icon_path()` for menus, toolbars, and dialog windows:
- `connect.ico`: Gateway connection actions [vnpy/trader/ui/mainwindow.py:140]()
- `exit.ico`: Application exit action [vnpy/trader/ui/mainwindow.py:149]()
- `contract.ico`: Contract manager window [vnpy/trader/ui/mainwindow.py:182]()
- `restore.ico`: Window layout restoration [vnpy/trader/ui/mainwindow.py:190]()
- `email.ico`: Test email sending action [vnpy/trader/ui/mainwindow.py:197]()
- `forum.ico`: Community forum link [vnpy/trader/ui/mainwindow.py:204]()
- `editor.ico`: Global setting editor
- `database.ico`: Database management utilities

Sources: [vnpy/trader/ui/mainwindow.py:133-207](), [vnpy/trader/ui/qt.py:18]()

---

# Page: Data Processing Utilities

# Data Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_alpha_backtesting.py](tests/test_alpha_backtesting.py)
- [tests/test_converter.py](tests/test_converter.py)
- [tests/test_data_services.py](tests/test_data_services.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_utility.py](tests/test_utility.py)
- [vnpy/trader/utility.py](vnpy/trader/utility.py)

</details>



This page documents the data processing utilities provided by VeighNa for real-time market data transformation and technical analysis calculation. These utilities are primarily used within trading strategies to convert tick data into bars, manage rolling time series windows, and calculate technical indicators.

For information about data storage and retrieval from databases, see [Data Management and Storage](#6.3). For information about backtesting engines that utilize these utilities, see [Backtesting Engine Overview](#5.1).

## Overview

The core data processing utilities are located in `vnpy/trader/utility.py`. The module provides two main classes for strategy development:

| Class | Purpose | Primary Use Case |
|-------|---------|------------------|
| `BarGenerator` | Aggregates tick data into bars and resamples to multiple timeframes | Real-time data conversion in live trading |
| `ArrayManager` | Maintains rolling windows of OHLCV data and computes technical indicators | Technical analysis in strategies |

Additional utility functions handle symbol naming conventions, price rounding, and file system operations.

Sources: [vnpy/trader/utility.py:1-1108]()

## Data Processing Architecture

```mermaid
graph TB
    subgraph "MarketDataFlow"
        TICK["TickData"]
        BG["BarGenerator"]
        BAR1["1-Minute BarData"]
        BAR_X["X-Minute BarData"]
    end
    
    subgraph "StrategyAnalysis"
        AM["ArrayManager"]
        ROLLING["Rolling OHLCV Arrays"]
        TALIB["talib Indicators"]
        SIGNAL["Trading Signals"]
    end
    
    subgraph "StrategyImplementation"
        CTA["CtaTemplate"]
        SPREAD["SpreadStrategyTemplate"]
        PORTFOLIO["StrategyTemplate"]
    end
    
    TICK -->|"update_tick()"| BG
    BG -->|"on_bar"| BAR1
    BAR1 -->|"update_bar()"| BG
    BG -->|"on_window_bar"| BAR_X
    
    BAR1 -->|"update_bar()"| AM
    BAR_X -->|"update_bar()"| AM
    AM --> ROLLING
    ROLLING --> TALIB
    TALIB --> SIGNAL
    
    CTA --> AM
    SPREAD --> AM
    PORTFOLIO --> AM
```

**Data Processing Architecture**

This diagram illustrates how raw tick data flows through `BarGenerator` and `ArrayManager` to generate bars and technical indicators for strategy consumption.

Sources: [vnpy/trader/utility.py:173-1108](), [vnpy/trader/object.py:30-109]()

## Symbol Utilities

VeighNa uses a standardized symbol format called `vt_symbol` that combines the trading symbol with its exchange. The format is `{symbol}.{exchange}`, for example `rb2501.SHFE` or `BTCUSDT.BINANCE`.

### Symbol Functions

```mermaid
graph LR
    SYMBOL["symbol: str"]
    EXCHANGE["Exchange Enum"]
    VT_SYMBOL["vt_symbol: str"]
    
    SYMBOL -->|"generate_vt_symbol()"| VT_SYMBOL
    EXCHANGE -->|"generate_vt_symbol()"| VT_SYMBOL
    VT_SYMBOL -->|"extract_vt_symbol()"| SYMBOL
    VT_SYMBOL -->|"extract_vt_symbol()"| EXCHANGE
```

**Symbol Format Conversion**

#### `extract_vt_symbol()`

Parses a `vt_symbol` string into its constituent parts:

- **Location:** [vnpy/trader/utility.py:23-30]()
- **Signature:** `extract_vt_symbol(vt_symbol: str) -> tuple[str, Exchange]`
- **Returns:** Tuple of `(symbol, exchange)`

#### `generate_vt_symbol()`

Combines a symbol and exchange into a `vt_symbol` string:

- **Location:** [vnpy/trader/utility.py:33-37]()
- **Signature:** `generate_vt_symbol(symbol: str, exchange: Exchange) -> str`
- **Returns:** Formatted `vt_symbol` string

Sources: [vnpy/trader/utility.py:23-37](), [vnpy/trader/constant.py]()

## Price Rounding Utilities

Accurate price rounding is critical for order placement to match exchange tick size requirements. VeighNa provides decimal-precise rounding functions.

| Function | Purpose | Example |
|----------|---------|---------|
| `round_to(value, target)` | Round to nearest tick | `round_to(3456.78, 0.5)` → `3456.5` |
| `floor_to(value, target)` | Round down to tick | `floor_to(3456.78, 0.5)` → `3456.5` |
| `ceil_to(value, target)` | Round up to tick | `ceil_to(3456.23, 0.5)` → `3456.5` |
| `get_digits(value)` | Get decimal places | `get_digits(0.25)` → `2` |

### Implementation Details

All rounding functions use Python's `Decimal` class to avoid floating-point precision errors:

- **Location:** [vnpy/trader/utility.py:126-154]()
- **Key Technique:** Convert to `Decimal`, perform integer division/multiplication, convert back to float [vnpy/trader/utility.py:126-154]()
- **Use Case:** Ensuring order prices conform to exchange specifications defined in `ContractData.pricetick` [vnpy/trader/object.py:233-262]()

Sources: [vnpy/trader/utility.py:126-171](), [vnpy/trader/object.py:233-262]()

## BarGenerator

The `BarGenerator` class is responsible for aggregating high-frequency tick data into OHLCV bars and resampling bars to larger timeframes.

### Core Functionality

```mermaid
graph TB
    subgraph "InputData"
        TICK["TickData"]
    end
    
    subgraph "BarGeneratorState"
        BAR_1MIN["bar: BarData"]
        WINDOW_BAR["window_bar: BarData"]
        HOUR_BAR["hour_bar: BarData"]
        DAILY_BAR["daily_bar: BarData"]
    end
    
    subgraph "Callbacks"
        ON_BAR["on_bar"]
        ON_WINDOW["on_window_bar"]
    end
    
    TICK -->|"update_tick()"| BAR_1MIN
    BAR_1MIN -->|"minute change"| ON_BAR
    BAR_1MIN -->|"update_bar()"| WINDOW_BAR
    BAR_1MIN -->|"update_bar()"| HOUR_BAR
    BAR_1MIN -->|"update_bar()"| DAILY_BAR
    
    WINDOW_BAR -->|"window complete"| ON_WINDOW
    HOUR_BAR -->|"hour complete"| ON_WINDOW
    DAILY_BAR -->|"day complete"| ON_WINDOW
```

**BarGenerator State Machine**

### Constructor Parameters

**Location:** [vnpy/trader/utility.py:183-190]()

```python
BarGenerator(
    on_bar: Callable,
    window: int = 0,
    on_window_bar: Callable | None = None,
    interval: Interval = Interval.MINUTE,
    daily_end: time | None = None
)
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `on_bar` | Callback function receiving 1-minute bars | Required |
| `window` | Number of base periods to aggregate (e.g., 5, 15) | 0 (disabled) |
| `on_window_bar` | Callback function receiving aggregated bars | None |
| `interval` | Type of interval: `Interval.MINUTE`, `HOUR`, or `DAILY` | `MINUTE` |
| `daily_end` | Time marking end of trading day (mandatory for `DAILY`) | None |

Sources: [vnpy/trader/utility.py:173-210]()

### Tick to Bar Conversion

The `update_tick()` method converts streaming tick data into 1-minute bars:

- **Location:** [vnpy/trader/utility.py:211-259]()
- **Algorithm:** Filters zero-price ticks [vnpy/trader/utility.py:218-219](), detects minute transitions to trigger `on_bar()` [vnpy/trader/utility.py:223-231](), and updates OHLC extremes and cumulative volume/turnover [vnpy/trader/utility.py:241-257]().

Sources: [vnpy/trader/utility.py:211-259](), [vnpy/trader/object.py:30-85]()

### Multi-Timeframe Aggregation

The `update_bar()` method resamples 1-minute bars into larger timeframes (`MINUTE`, `HOUR`, `DAILY`) [vnpy/trader/utility.py:261-471]().

Sources: [vnpy/trader/utility.py:261-471](), [vnpy/trader/constant.py]()

## ArrayManager

The `ArrayManager` class maintains rolling windows of bar data and provides methods for calculating technical indicators using TA-Lib.

### Architecture

```mermaid
graph TB
    subgraph "Input"
        BAR["BarData"]
    end
    
    subgraph "ArrayManagerStorage"
        ARRAYS["NumPy Arrays"]
        COUNT["count: int"]
        INITED["inited: bool"]
    end
    
    subgraph "TALibIntegration"
        SMA["sma()"]
        EMA["ema()"]
        RSI["rsi()"]
        MACD["macd()"]
        BOLL["boll()"]
        ATR["atr()"]
    end
    
    BAR -->|"update_bar()"| ARRAYS
    ARRAYS --> COUNT
    COUNT --> INITED
    
    ARRAYS --> SMA
    ARRAYS --> EMA
    ARRAYS --> RSI
    ARRAYS --> MACD
    ARRAYS --> BOLL
    ARRAYS --> ATR
```

**ArrayManager Data Flow**

### Constructor and State Management

- **Location:** [vnpy/trader/utility.py:494-530]()
- **Attributes:** Manages `size` (default 100), `count`, `inited`, and rolling NumPy arrays for `open`, `high`, `low`, `close`, `volume`, and `turnover`.

Sources: [vnpy/trader/utility.py:494-530]()

### Technical Indicator Methods

`ArrayManager` provides wrapper methods for TA-Lib functions (such as `sma`, `ema`, `rsi`, `macd`, `boll`, `atr`) [vnpy/trader/utility.py:581-1108](). All methods return either a scalar float or a NumPy array depending on the `array` parameter.

Sources: [vnpy/trader/utility.py:581-1108]()

## Additional Utility Functions

### File System Management

- **Location:** [vnpy/trader/utility.py:40-92]()
- **Functions:** `_get_trader_dir()`, `get_file_path()`, `get_folder_path()`, and `get_icon_path()` handle path resolution for the `.vntrader` working directory.

### JSON Persistence

- **Location:** [vnpy/trader/utility.py:95-123]()
- **Functions:** `load_json()` and `save_json()` manage configuration and state persistence via JSON files.

Sources: [vnpy/trader/utility.py:40-123]()

## Performance Considerations

- **BarGenerator:** Utilizes early-return tick filtering and timestamp normalization to minimize latency [vnpy/trader/utility.py:218-229]().
- **ArrayManager:** Leverages NumPy array slicing for high-speed rolling updates and delegates heavy computations directly to `talib` C-bindings [vnpy/trader/utility.py:14-15](), [vnpy/trader/utility.py:516-524]().

Sources: [vnpy/trader/utility.py:14-15](), [vnpy/trader/utility.py:218-229](), [vnpy/trader/utility.py:516-524]()

---

# Page: AI-Powered Alpha Research

# AI-Powered Alpha Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/info/alpha.md](docs/community/info/alpha.md)
- [vnpy/alpha/__init__.py](vnpy/alpha/__init__.py)
- [vnpy/alpha/dataset/processor.py](vnpy/alpha/dataset/processor.py)
- [vnpy/alpha/lab.py](vnpy/alpha/lab.py)
- [vnpy/alpha/logger.py](vnpy/alpha/logger.py)

</details>



The Alpha Research module (`vnpy.alpha`) provides a comprehensive machine learning framework for quantitative factor research and systematic strategy development [vnpy/alpha/__init__.py:1-22](). This module implements an end-to-end research pipeline covering data management, feature engineering, model training, and strategy backtesting using modern ML techniques.

The system is designed for researchers developing data-driven trading strategies using large-scale market datasets and machine learning models. For rule-based strategy development, see [CTA Strategy Engine](#4.1). For traditional backtesting without ML components, see [Backtesting and Analysis](#5).

## System Architecture

The `vnpy.alpha` module implements a structured architecture linking core research classes, data management utilities, and preprocessing components:

```mermaid
graph TB
    subgraph "Core Classes"
        AlphaLab["AlphaLab"]
        AlphaDataset["AlphaDataset"]
        AlphaModel["AlphaModel"]
        AlphaStrategy["AlphaStrategy"]
        BacktestingEngine["BacktestingEngine"]
    end
    
    subgraph "Data Layer"
        BarData["BarDataStorage"]
        ComponentData["IndexComponents"]
        ContractSettings["ContractSettings"]
    end
    
    subgraph "Feature Layer"
        Alpha158["Alpha158"]
        DataProxy["DataProxy"]
        TSFunction["ts_function"]
        CSFunction["cs_function"]
        TAFunction["ta_function"]
    end
    
    subgraph "Model Layer"
        LassoModel["LassoModel"]
        LightGBMModel["LightGBMModel"]
        MLPModel["MLPModel"]
    end
    
    subgraph "Strategy Layer"
        EquityDemoStrategy["AlphaStrategy"]
        BacktestResults["BacktestResults"]
        TradingSignals["TradingSignals"]
    end
    
    AlphaLab --> BarData
    AlphaLab --> ComponentData
    AlphaLab --> ContractSettings
    
    AlphaDataset --> Alpha158
    AlphaDataset --> DataProxy
    DataProxy --> TSFunction
    DataProxy --> CSFunction
    DataProxy --> TAFunction
    
    AlphaModel --> LassoModel
    AlphaModel --> LightGBMModel
    AlphaModel --> MLPModel
    
    AlphaStrategy --> EquityDemoStrategy
    BacktestingEngine --> BacktestResults
    AlphaStrategy --> TradingSignals
```

**vnpy.alpha Architecture Overview**

Sources: [vnpy/alpha/__init__.py:1-18](), [vnpy/alpha/lab.py:23-49]()

## Detailed Components

The AI research workflow is divided into specialized sub-modules. For in-depth documentation, please refer to the following child pages:

### [Overview and Workflow](#3.1)
An introduction to the end-to-end AI quantitative workflow. This covers the transition from raw data acquisition via `AlphaLab` to signal generation and strategy deployment.
For details, see [Overview and Workflow](#3.1).

### [AlphaDataset and Feature Engineering](#3.2)
Documentation for the `AlphaDataset` class and the feature engineering engine. It details how to use `ts_function`, `cs_function`, and `ta_function` libraries to build factor sets like `Alpha158` and `Alpha101` using Polars-based vectorized expressions.
For details, see [AlphaDataset and Feature Engineering](#3.2).

### [Machine Learning Models](#3.3)
Details on the `AlphaModel` interface and its concrete implementations, including `LassoModel`, `LightGBMModel`, and `MLPModel`. This section explains the training (`fit`) and prediction (`predict`) workflows across different data `Segment` types.
For details, see [Machine Learning Models](#3.3).

### [Alpha Strategy Development](#3.4)
Explains how to implement trading logic using the `AlphaStrategy` template. It covers rebalancing, signal ranking, and position management for both cross-sectional and time-series strategies.
For details, see [Alpha Strategy Development](#3.4).

### [Research Lab and Notebooks](#3.5)
A guide to the `AlphaLab` environment which manages persistent storage for market data, datasets, models, and signals. It includes walkthroughs of the provided Jupyter notebooks for end-to-end research.
For details, see [Research Lab and Notebooks](#3.5).

## Research Laboratory (AlphaLab)

The `AlphaLab` class provides centralized management of research artifacts with persistent storage and retrieval capabilities [vnpy/alpha/lab.py:26-57]():

```mermaid
graph TB
    subgraph "AlphaLabFileSystem"
        lab_path["lab_path"]
        
        subgraph "MarketDataStorage"
            daily_path["daily"]
            minute_path["minute"]
            component_path["component"]
        end
        
        subgraph "ResearchArtifacts"
            dataset_path["dataset"]
            model_path["model"]
            signal_path["signal"]
        end
        
        contract_path["contract_json"]
    end
    
    subgraph "AlphaLabMethods"
        BarDataMethods["save_bar_data<br/>load_bar_data<br/>load_bar_df"]
        ComponentMethods["save_component_data<br/>load_component_data"]
        DatasetMethods["save_dataset<br/>load_dataset"]
        ModelMethods["save_model<br/>load_model"]
        SignalMethods["save_signal<br/>load_signal"]
        ContractMethods["add_contract_setting"]
    end
    
    daily_path --> BarDataMethods
    minute_path --> BarDataMethods
    component_path --> ComponentMethods
    dataset_path --> DatasetMethods
    model_path --> ModelMethods
    signal_path --> SignalMethods
    contract_path --> ContractMethods
```

**AlphaLab Data Management Architecture**

### Key Data Management Features

| Data Type | Storage Format | Key Methods | Purpose |
|-----------|---------------|-------------|---------|
| Market Data | Parquet files | `save_bar_data()`, `load_bar_df()` [vnpy/alpha/lab.py:58-210]() | OHLCV historical data |
| Index Components | Shelve database | `load_component_data()` [vnpy/alpha/lab.py:6-7]() | Time-varying universe definition |
| Datasets | Pickle files | `save_dataset()`, `load_dataset()` [vnpy/alpha/lab.py:7-7]() | Feature matrices and labels |
| Models | Pickle files | `save_model()`, `load_model()` [vnpy/alpha/lab.py:7-7]() | Trained ML models |
| Signals | Parquet files | `save_signal()`, `load_signal()` | Trading predictions |
| Contract Settings | JSON file | `add_contract_setting()` [vnpy/alpha/lab.py:5-5]() | Trading parameters |

The `load_bar_df()` method implements automatic data preprocessing including date range filtering and interval parsing for research use [vnpy/alpha/lab.py:167-210]().

Sources: [vnpy/alpha/lab.py:20-50](), [vnpy/alpha/lab.py:167-210](), [vnpy/alpha/dataset/processor.py:13-36]()

## Installation and Dependencies

The Alpha Research module requires additional dependencies beyond the core VeighNa installation. Install the complete alpha research environment using the `[alpha]` extra.

### Core Dependencies

| Package | Purpose |
|---------|---------|
| `polars` | High-performance DataFrame operations [vnpy/alpha/lab.py:15-15]() |
| `scikit-learn` | Machine learning algorithms (Lasso, etc.) |
| `lightgbm` | Gradient boosting models |
| `torch` | Neural network frameworks (MLP) |
| `alphalens-reloaded` | Factor performance analysis |

The `vnpy.alpha` module relies heavily on `polars` for vectorized dataset transformations and expression evaluations [vnpy/alpha/dataset/processor.py:8-8]().

Sources: [vnpy/alpha/lab.py:15-15](), [vnpy/alpha/dataset/processor.py:1-12]()

---

# Page: Overview and Workflow

# Overview and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/alpha_research/download_data_rq.ipynb](examples/alpha_research/download_data_rq.ipynb)
- [examples/alpha_research/download_data_xt.ipynb](examples/alpha_research/download_data_xt.ipynb)
- [vnpy/alpha/__init__.py](vnpy/alpha/__init__.py)
- [vnpy/alpha/dataset/processor.py](vnpy/alpha/dataset/processor.py)
- [vnpy/alpha/lab.py](vnpy/alpha/lab.py)
- [vnpy/alpha/logger.py](vnpy/alpha/logger.py)

</details>



## Purpose and Scope

This document describes the `vnpy.alpha` module, a complete AI-powered quantitative strategy development pipeline introduced in VeighNa. The module provides a structured framework for:

- **Feature engineering** from raw market data using expression-based operators [vnpy/alpha/dataset/template.py:73-77]().
- **Machine learning model training** with multiple algorithms (Lasso, LightGBM, MLP) [vnpy/alpha/__init__.py:7]() [vnpy/alpha/lab.py:23]().
- **Signal generation** and strategy backtesting based on ML predictions [vnpy/alpha/strategy/__init__.py:1-10]().
- **Research workflow management** through an integrated laboratory environment (`AlphaLab`) [vnpy/alpha/lab.py:26-28]().

The `vnpy.alpha` module is designed for professional quantitative traders who want to build factor-based ML strategies. It focuses on the research and development phase using high-performance data structures like `polars` for large-scale feature calculation [vnpy/alpha/lab.py:15-16]().

**Related pages:**
- For live trading with ML strategies, see the strategy deployment section in [4.1]() (CTA Strategy Engine) or [4.3]() (Portfolio Strategy System).
- For traditional technical indicator strategies without ML, see [4.1]().
- For data management and storage, see [6.3]().

Sources: [vnpy/alpha/__init__.py:1-22](), [vnpy/alpha/lab.py:15-28]()

---

## Architecture Overview

The `vnpy.alpha` module consists of four primary submodules that work together to form a complete ML strategy development pipeline:

```mermaid
graph TB
    subgraph "vnpy.alpha Module Architecture"
        Dataset["dataset"]
        Model["model"]
        Strategy["strategy"]
        Lab["lab"]
    end
    
    subgraph "Dataset Components"
        AlphaDataset["AlphaDataset"]
        Operators["OperatorLibraries"]
        PrebuiltFactors["Alpha158And101"]
        Processors["DataProcessors"]
    end
    
    subgraph "Model Components"
        AlphaModel["AlphaModel"]
        LassoModel["LassoModel"]
        LgbModel["LightGBMModel"]
        MlpModel["MLPModel"]
    end
    
    subgraph "Strategy Components"
        AlphaStrategy["AlphaStrategy"]
        BacktestEngine["BacktestingEngine"]
    end
    
    subgraph "Lab Components"
        AlphaLab["AlphaLab"]
        DataLoading["DataLoading"]
        ComponentFilters["ComponentFilters"]
    end
    
    Dataset --> Model
    Model --> Strategy
    Lab --> Dataset
    Lab --> Model
    Lab --> Strategy
    
    Dataset --> AlphaDataset
    Dataset --> Operators
    Dataset --> PrebuiltFactors
    Dataset --> Processors
    
    Model --> AlphaModel
    Model --> LassoModel
    Model --> LgbModel
    Model --> MlpModel
    
    Strategy --> AlphaStrategy
    Strategy --> BacktestEngine
    
    Lab --> AlphaLab
    Lab --> DataLoading
    Lab --> ComponentFilters
```

**Module Descriptions:**

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| **dataset** | `AlphaDataset`, `Alpha158`, `Alpha101` | Feature engineering from OHLCV data using expression-based operators [vnpy/alpha/dataset/template.py:23-40](). |
| **model** | `AlphaModel`, `LassoModel`, `LightGBM`, `MlpModel` | ML model training and prediction with unified APIs [vnpy/alpha/model/template.py:12-15](). |
| **strategy** | `AlphaStrategy`, `BacktestingEngine` | Convert ML predictions to trading signals and evaluate strategy performance [vnpy/alpha/strategy/backtesting.py:22-25](). |
| **lab** | `AlphaLab` | Workflow orchestration, data management (using Parquet files), and research utilities [vnpy/alpha/lab.py:20-50](). |

Sources: [vnpy/alpha/__init__.py:1-22](), [vnpy/alpha/lab.py:20-50](), [vnpy/alpha/dataset/processor.py:1-10]()

---

## Complete Workflow

The following diagram illustrates the end-to-end workflow from raw data to backtested strategy:

```mermaid
graph TB
    RawData["RawMarketData"]
    
    subgraph "Stage 1: Data Preparation"
        LoadData["AlphaLab.load_bar_df"]
        CreateDataset["AlphaDataset.__init__"]
    end
    
    subgraph "Stage 2: Feature Engineering"
        DefineFeatures["AlphaDataset.add_feature"]
        SetLabel["AlphaDataset.set_label"]
        AddProcessors["AlphaDataset.add_processor"]
        PrepareData["AlphaDataset.prepare_data"]
        ProcessData["AlphaDataset.process_data"]
    end
    
    subgraph "Stage 3: Model Training"
        FetchTrain["AlphaDataset.fetch_learn_train"]
        FetchValid["AlphaDataset.fetch_learn_valid"]
        FitModel["AlphaModel.fit"]
    end
    
    subgraph "Stage 4: Signal Generation"
        FetchTest["AlphaDataset.fetch_infer_test"]
        Predict["AlphaModel.predict"]
        SignalDF["SignalDataFrame"]
    end
    
    subgraph "Stage 5: Strategy Backtesting"
        CreateStrategy["BacktestingEngine.add_strategy"]
        LoadHistory["BacktestingEngine.load_data"]
        RunBacktest["BacktestingEngine.run_backtesting"]
        CalcResult["BacktestingEngine.calculate_result"]
        CalcStats["BacktestingEngine.calculate_statistics"]
    end
    
    subgraph "Stage 6: Analysis"
        ShowStats["DisplayStatistics"]
        ShowChart["BacktestingEngine.show_chart"]
    end
    
    RawData --> LoadData
    LoadData --> CreateDataset
    CreateDataset --> DefineFeatures
    DefineFeatures --> SetLabel
    SetLabel --> AddProcessors
    AddProcessors --> PrepareData
    PrepareData --> ProcessData
    
    ProcessData --> FetchTrain
    ProcessData --> FetchValid
    FetchTrain --> FitModel
    FetchValid --> FitModel
    
    ProcessData --> FetchTest
    FetchTest --> Predict
    Predict --> SignalDF
    
    SignalDF --> CreateStrategy
    CreateStrategy --> LoadHistory
    LoadHistory --> RunBacktest
    RunBacktest --> CalcResult
    CalcResult --> CalcStats
    
    CalcStats --> ShowStats
    CalcStats --> ShowChart
```

**Workflow Steps:**

1. **Data Preparation**: Load historical OHLCV bars for all symbols using `AlphaLab.load_bar_df()` [vnpy/alpha/lab.py:167-174](). Create `AlphaDataset` instance with train/valid/test period definitions [vnpy/alpha/dataset/template.py:23-50]().

2. **Feature Engineering**: 
   - Use `add_feature()` to define features as string expressions [vnpy/alpha/dataset/template.py:73-77]().
   - Use `set_label()` to define prediction target [vnpy/alpha/dataset/template.py:79-83]().
   - Use `add_processor()` to add data cleaning/normalization steps like `process_cs_norm` [vnpy/alpha/dataset/template.py:85-88]().
   - Call `prepare_data()` to calculate all features in parallel using multiprocessing [vnpy/alpha/dataset/template.py:90-100]().
   - Call `process_data()` to apply processors [vnpy/alpha/dataset/template.py:159-165]().

3. **Model Training**:
   - Fetch processed training data with `fetch_learn()` [vnpy/alpha/dataset/template.py:186-193]().
   - Train model using `AlphaModel.fit(dataset)` [vnpy/alpha/model/template.py:24-30]().

4. **Signal Generation**:
   - Generate predictions using `predict(dataset, segment)` [vnpy/alpha/model/template.py:32-34]().
   - Returns a DataFrame with columns: `datetime`, `vt_symbol`, `signal`.

5. **Strategy Backtesting**:
   - Initialize `BacktestingEngine` and add strategy class with signal DataFrame [vnpy/alpha/strategy/backtesting.py:54-70]().
   - Run simulation with `run_backtesting()` [vnpy/alpha/strategy/backtesting.py:126-135]().

Sources: [vnpy/alpha/lab.py:167-215](), [vnpy/alpha/dataset/template.py:23-193]()

---

## Data Structures and Transformations

This diagram shows how data structures transform as they flow through the pipeline, specifically highlighting the transition from `polars` DataFrames to `numpy` arrays for model input:

```mermaid
graph LR
    subgraph "Raw Data Space"
        BarDF["pl.DataFrame"]
    end
    
    subgraph "Feature Calculation Space"
        ResultDF["result_df"]
    end
    
    subgraph "Data Segmentation Space"
        RawDF["raw_df"]
        InferDF["infer_df"]
        LearnDF["learn_df"]
    end
    
    subgraph "Model Input Space"
        TrainX["X_train"]
        TrainY["y_train"]
    end
    
    subgraph "Model Output Space"
        SignalDF["signal_df"]
    end
    
    subgraph "Strategy Space"
        BarData["BarDataObjects"]
    end
    
    BarDF -->|"AlphaDataset.prepare_data"| ResultDF
    ResultDF -->|"FilterAndSelect"| RawDF
    RawDF -->|"infer_processors"| InferDF
    RawDF -->|"learn_processors"| LearnDF
    LearnDF -->|"fetch_learn"| TrainX
    LearnDF -->|"fetch_learn"| TrainY
    TrainX -->|"AlphaModel.fit"| Model["TrainedModel"]
    InferDF -->|"AlphaModel.predict"| SignalDF
    SignalDF -->|"BacktestingEngine"| Strategy["StrategyLogic"]
    BarData -->|"BacktestingEngine"| Strategy
```

**Key Data Transformations:**

| Stage | Input | Output | Key Methods |
|-------|-------|--------|-------------|
| Feature Calculation | OHLCV DataFrame | `result_df` | `AlphaDataset.prepare_data()` [vnpy/alpha/dataset/template.py:90]() |
| Normalization | `pl.DataFrame` | Normalized `pl.DataFrame` | `process_cs_norm()`, `process_ts_norm()` [vnpy/alpha/dataset/processor.py:39-114]() |
| Training Fetch | `learn_df` | `np.ndarray` (X, y) | `AlphaDataset.fetch_learn()` [vnpy/alpha/dataset/template.py:186]() |
| Prediction | `infer_df` | `signal_df` | `AlphaModel.predict()` [vnpy/alpha/model/template.py:32]() |

Sources: [vnpy/alpha/dataset/template.py:170-193](), [vnpy/alpha/dataset/processor.py:1-211](), [vnpy/alpha/lab.py:167-215]()

---

## Core Component Interactions

This diagram maps system names to specific code entities and their interaction methods:

```mermaid
graph TB
    subgraph "AlphaLab"
        LabInit["AlphaLab.__init__"]
        LoadBarDF["AlphaLab.load_bar_df"]
        LoadBarData["AlphaLab.load_bar_data"]
    end
    
    subgraph "AlphaDataset"
        DatasetInit["AlphaDataset.__init__"]
        AddFeature["AlphaDataset.add_feature"]
        SetLabel["AlphaDataset.set_label"]
        AddProcessor["AlphaDataset.add_processor"]
        PrepareData["AlphaDataset.prepare_data"]
        ProcessData["AlphaDataset.process_data"]
        FetchLearn["AlphaDataset.fetch_learn"]
    end
    
    subgraph "AlphaModel"
        ModelFit["AlphaModel.fit"]
        ModelPredict["AlphaModel.predict"]
    end
    
    subgraph "BacktestingEngine"
        EngineInit["BacktestingEngine.__init__"]
        AddStrategy["BacktestingEngine.add_strategy"]
        RunBacktest["BacktestingEngine.run_backtesting"]
    end
    
    LabInit --> LoadBarDF
    LoadBarDF --> DatasetInit
    
    DatasetInit --> AddFeature
    AddFeature --> SetLabel
    SetLabel --> AddProcessor
    PrepareData --> ProcessData
    
    ProcessData --> FetchLearn
    FetchLearn --> ModelFit
    
    ProcessData --> ModelPredict
    ModelPredict --> AddStrategy
    AddStrategy --> RunBacktest
```

**Component Responsibilities:**

- **AlphaLab** (`vnpy/alpha/lab.py`): Manages the research workspace, handles data persistence via Parquet files [vnpy/alpha/lab.py:28-56](), and provides utilities for loading data.
- **AlphaDataset** (`vnpy/alpha/dataset/template.py`): Orchestrates feature calculation and data segment management. It uses multiprocessing for parallel expression evaluation [vnpy/alpha/dataset/template.py:102-117]().
- **AlphaModel** (`vnpy/alpha/model/template.py`): Provides a unified interface for machine learning models. Concrete implementations like `LassoModel`, `LightGBM`, and `MlpModel` handle algorithm-specific logic [vnpy/alpha/__init__.py:7]().
- **BacktestingEngine** (`vnpy/alpha/strategy/backtesting.py`): A specialized engine for factor-based backtesting, integrating ML signals with event-driven execution simulation [vnpy/alpha/strategy/backtesting.py:22-50]().

Sources: [vnpy/alpha/lab.py:26-56](), [vnpy/alpha/dataset/template.py:23-193](), [vnpy/alpha/model/template.py:1-34](), [vnpy/alpha/strategy/backtesting.py:22-135]()

---

## Data Processing Pipeline

The `AlphaDataset` maintains two distinct processing pipelines to ensure research integrity:

1. **Inference Pipeline (`infer_processors`)**: Applied to data used for signal generation. Usually involves minimal cleaning like `process_fill_na` to avoid look-ahead bias [vnpy/alpha/dataset/template.py:85-88]().
2. **Learning Pipeline (`learn_processors`)**: Applied to data used for model training. Includes more aggressive cleaning like `process_drop_na` (to remove rows without labels) and cross-sectional normalization like `process_cs_norm` [vnpy/alpha/dataset/processor.py:13-77]().

**Common Processor Functions:**

| Function | File | Description |
|----------|------|-------------|
| `process_drop_na` | `dataset/processor.py` | Removes rows with missing values [vnpy/alpha/dataset/processor.py:13-24](). |
| `process_fill_na` | `dataset/processor.py` | Fills missing values with a constant [vnpy/alpha/dataset/processor.py:27-36](). |
| `process_cs_norm` | `dataset/processor.py` | Cross-sectional normalization (Z-Score or Robust) [vnpy/alpha/dataset/processor.py:39-83](). |
| `process_ts_norm` | `dataset/processor.py` | Time-series normalization [vnpy/alpha/dataset/processor.py:109-136](). |
| `process_cs_rank_norm` | `dataset/processor.py` | Cross-sectional rank-based normalization [vnpy/alpha/dataset/processor.py:198-211](). |

Sources: [vnpy/alpha/dataset/processor.py:1-211](), [vnpy/alpha/dataset/template.py:159-193]()

---

# Page: AlphaDataset and Feature Engineering

# AlphaDataset and Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/alpha/test_cs_function.py](tests/alpha/test_cs_function.py)
- [tests/alpha/test_ta_function.py](tests/alpha/test_ta_function.py)
- [vnpy/alpha/dataset/__init__.py](vnpy/alpha/dataset/__init__.py)
- [vnpy/alpha/dataset/cs_function.py](vnpy/alpha/dataset/cs_function.py)
- [vnpy/alpha/dataset/datasets/__init__.py](vnpy/alpha/dataset/datasets/__init__.py)
- [vnpy/alpha/dataset/datasets/alpha_101.py](vnpy/alpha/dataset/datasets/alpha_101.py)
- [vnpy/alpha/dataset/datasets/alpha_158.py](vnpy/alpha/dataset/datasets/alpha_158.py)
- [vnpy/alpha/dataset/math_function.py](vnpy/alpha/dataset/math_function.py)
- [vnpy/alpha/dataset/ta_function.py](vnpy/alpha/dataset/ta_function.py)
- [vnpy/alpha/dataset/template.py](vnpy/alpha/dataset/template.py)
- [vnpy/alpha/dataset/ts_function.py](vnpy/alpha/dataset/ts_function.py)
- [vnpy/alpha/dataset/utility.py](vnpy/alpha/dataset/utility.py)
- [vnpy/alpha/model/__init__.py](vnpy/alpha/model/__init__.py)
- [vnpy/alpha/model/models/__init__.py](vnpy/alpha/model/models/__init__.py)
- [vnpy/alpha/model/models/mlp_model.py](vnpy/alpha/model/models/mlp_model.py)
- [vnpy/alpha/model/template.py](vnpy/alpha/model/template.py)
- [vnpy/alpha/strategy/backtesting.py](vnpy/alpha/strategy/backtesting.py)

</details>



## Purpose and Scope

The `vnpy.alpha` module provides a high-performance feature engineering and data management system centered around the `AlphaDataset` class. This system is designed to transform raw market OHLCV data into machine-learning-ready features using a vectorized expression engine powered by **Polars**. It includes extensive operator libraries for time-series, cross-sectional, and technical analysis, along with pre-built industry-standard factor sets like WorldQuant Alpha101 and Qlib Alpha158.

**Key components:**
- **AlphaDataset**: Manages data lifecycle, parallel feature calculation, and train/test segmentation.
- **Operator Libraries**: `ts_function`, `cs_function`, and `ta_function` provide the building blocks for alpha factors.
- **Pre-built Sets**: `Alpha101` and `Alpha158` classes for rapid research bootstrapping.

---

## System Architecture

The feature engineering pipeline follows a structured flow from raw data ingestion to segment-specific data retrieval for model training and inference.

### Data Flow Overview

```mermaid
graph TB
    subgraph "Natural Language / Research Space"
        IDEAS["Factor Ideas<br/>'10-day Price Momentum'<br/>'Cross-sectional Rank'"]
        FORMULA["Mathematical Formula<br/>ts_mean(close, 10) / close"]
    end

    subgraph "Code Entity Space (vnpy.alpha.dataset)"
        DS["AlphaDataset<br/>vnpy/alpha/dataset/template.py:AlphaDataset"]
        PROXY["DataProxy<br/>vnpy/alpha/dataset/utility.py:DataProxy"]
        EXPR["Expression Engine<br/>vnpy/alpha/dataset/utility.py:calculate_by_expression"]
        
        subgraph "Operators"
            TS["Time Series<br/>vnpy/alpha/dataset/ts_function.py"]
            CS["Cross Section<br/>vnpy/alpha/dataset/cs_function.py"]
            TA["Technical Analysis<br/>vnpy/alpha/dataset/ta_function.py"]
        end
    end

    subgraph "Data Storage & Lifecycle"
        RAW["Raw DataFrame<br/>pl.DataFrame"]
        RESULT["result_df<br/>(Calculated Features)"]
        SEGMENTS["Data Segments<br/>Segment.TRAIN / VALID / TEST"]
    end

    IDEAS --> FORMULA
    FORMULA --> DS
    DS --> EXPR
    EXPR --> PROXY
    PROXY --> TS
    PROXY --> CS
    PROXY --> TA
    TS & CS & TA --> RESULT
    RAW --> DS
    RESULT --> SEGMENTS
```
**Sources:** [vnpy/alpha/dataset/template.py:31-57](), [vnpy/alpha/dataset/utility.py:24-60](), [vnpy/alpha/dataset/ts_function.py:14-21]()

---

## AlphaDataset Class

The `AlphaDataset` class in [vnpy/alpha/dataset/template.py:31-174]() is the central orchestrator. It stores feature expressions, manages the parallel execution of these expressions, and handles data segmentation to prevent look-ahead bias.

### Key Data States

| DataFrame Attribute | File Reference | Description |
|:---|:---|:---|
| `df` | [vnpy/alpha/dataset/template.py:43]() | The original input Polars DataFrame (OHLCV). |
| `result_df` | [vnpy/alpha/dataset/template.py:46]() | Merged result of all calculated features and labels. |
| `raw_df` | [vnpy/alpha/dataset/template.py:47]() | Result data with nulls filled as NaN, filtered by symbols. |
| `infer_df` | [vnpy/alpha/dataset/template.py:48]() | Data processed for model inference (prediction). |
| `learn_df` | [vnpy/alpha/dataset/template.py:49]() | Data processed for model learning (training). |

### Core Methods

*   **`add_feature(name, expression, result)`**: Adds a feature to the dataset. It accepts either a string expression (e.g., `"ts_mean(close, 5)"`) or a pre-computed `pl.DataFrame` [vnpy/alpha/dataset/template.py:66-82]().
*   **`set_label(expression)`**: Defines the target variable for the machine learning model [vnpy/alpha/dataset/template.py:83-87]().
*   **`prepare_data(filters, max_workers)`**: Executes all feature calculations in parallel using a `multiprocessing.Pool` with the `spawn` context [vnpy/alpha/dataset/template.py:98-170]().
*   **`process_data()`**: Iteratively applies registered `infer_processors` and `learn_processors` to the data [vnpy/alpha/dataset/template.py:175-190]().

**Sources:** [vnpy/alpha/dataset/template.py:31-174]()

---

## Feature Engineering and Operators

VeighNa uses a **DataProxy** pattern to allow users to write alpha factors using natural mathematical syntax while executing high-performance Polars operations under the hood.

### DataProxy and Operator Overloading
The `DataProxy` class in [vnpy/alpha/dataset/utility.py:24-180]() wraps a Polars DataFrame and overloads Python operators (e.g., `+`, `-`, `*`, `/`, `>`, `<`). This enables expressions like `(close - open) / open` to be evaluated as vectorized column operations.

### Operator Libraries

| Library | Functionality | Example Operators |
|:---|:---|:---|
| **Time Series (`ts`)** | Rolling window operations per symbol. | `ts_delay`, `ts_min`, `ts_max`, `ts_mean`, `ts_std`, `ts_slope`, `ts_quantile`, `ts_rsquare`, `ts_resi` [vnpy/alpha/dataset/ts_function.py:14-204]() |
| **Cross Section (`cs`)** | Operations across all symbols at a specific time. | `cs_rank`, `cs_mean`, `cs_std`, `cs_sum`, `cs_scale` [vnpy/alpha/dataset/cs_function.py:10-71]() |
| **Technical Analysis (`ta`)** | Wrappers for TA-Lib indicators. | `ta_rsi`, `ta_atr` [vnpy/alpha/dataset/ta_function.py:43-57]() |
| **Math Functions** | Element-wise mathematical logic. | `less`, `greater`, `log`, `abs`, `sign`, `quesval`, `pow1`, `pow2` [vnpy/alpha/dataset/math_function.py:10-165]() |

### Expression Calculation Sequence

```mermaid
sequenceDiagram
    participant DS as vnpy/alpha/dataset/template.py:AlphaDataset
    participant Util as vnpy/alpha/dataset/utility.py:calculate_feature
    participant Eval as Python eval()
    participant Proxy as vnpy/alpha/dataset/utility.py:DataProxy
    participant Polars as Polars Engine

    DS->>Util: Send expression string "ts_mean(close, 5)"
    Util->>Util: Map column names to DataProxy objects
    Util->>Eval: eval("ts_mean(close_proxy, 5)")
    Eval->>Proxy: Call ts_mean(proxy, 5)
    Proxy->>Polars: rolling_mean(window=5).over("vt_symbol")
    Polars-->>Proxy: Return Resulting Series
    Proxy-->>Util: Return new DataProxy
    Util-->>DS: Return calculated pl.Series
```
**Sources:** [vnpy/alpha/dataset/utility.py:24-60](), [vnpy/alpha/dataset/ts_function.py:82-89]()

---

## Pre-built Factor Sets

VeighNa includes standardized factor implementations to accelerate research.

### Alpha158 (Qlib)
The `Alpha158` class in [vnpy/alpha/dataset/datasets/alpha_158.py:10-136]() implements 158 factors including:
*   **Candlestick Patterns**: `kmid`, `klen`, `kup`, `klow` [vnpy/alpha/dataset/datasets/alpha_158.py:29-37]().
*   **Rolling Statistics**: `roc`, `ma`, `std`, `beta`, `max`, `min` across windows of 5, 10, 20, 30, and 60 periods [vnpy/alpha/dataset/datasets/alpha_158.py:45-76]().
*   **Default Label**: 3-day relative return: `ts_delay(close, -3) / ts_delay(close, -1) - 1` [vnpy/alpha/dataset/datasets/alpha_158.py:136]().

### Alpha101 (WorldQuant)
The `Alpha101` class in [vnpy/alpha/dataset/datasets/alpha_101.py:10-144]() implements the 101 formulaic alphas from WorldQuant. Examples include:
*   **Alpha1**: `(cs_rank(ts_argmax(pow1(quesval(0, returns, close, ts_std(returns, 20)), 2.0), 5)) - 0.5)` [vnpy/alpha/dataset/datasets/alpha_101.py:31]().
*   **Alpha6**: `(-1) * ts_corr(open, volume, 10)` [vnpy/alpha/dataset/datasets/alpha_101.py:46]().

---

## Data Processors

After feature calculation, data often requires normalization or cleaning before being fed into models. These are handled by processors in [vnpy/alpha/dataset/__init__.py:7-17]() and [vnpy/alpha/dataset/processor.py]().

| Function | Purpose |
|:---|:---|
| `process_drop_na` | Removes rows containing missing values (often used for labels) [vnpy/alpha/dataset/__init__.py:8]() |
| `process_fill_na` | Fills missing values with a constant [vnpy/alpha/dataset/__init__.py:9]() |
| `process_cs_norm` | Performs cross-sectional Z-score normalization [vnpy/alpha/dataset/__init__.py:10]() |
| `process_cs_rank_norm` | Normalizes features into cross-sectional percentile ranks [vnpy/alpha/dataset/__init__.py:12]() |
| `process_robust_zscore_norm` | Uses median and MAD for normalization, fitting statistics on a specific time segment to avoid leakage [vnpy/alpha/dataset/__init__.py:11]() |

**Sources:** [vnpy/alpha/dataset/__init__.py:7-17](), [vnpy/alpha/dataset/template.py:89-97]()

---

## Performance Analysis

`AlphaDataset` integrates performance metric calculations to provide visual diagnostics of factor quality.

*   **`prepare_factor_data` & `compute_factor_metrics`**: Computes IC (Information Coefficient), rank IC, and quantile returns from feature data [vnpy/alpha/dataset/template.py:18-22]().
*   **`create_full_tear_sheet`**: Generates full factor evaluation tear sheets for research notebooks [vnpy/alpha/dataset/template.py:20]().

**Sources:** [vnpy/alpha/dataset/template.py:18-22]()

---

# Page: Machine Learning Models

# Machine Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vnpy/alpha/dataset/__init__.py](vnpy/alpha/dataset/__init__.py)
- [vnpy/alpha/dataset/datasets/__init__.py](vnpy/alpha/dataset/datasets/__init__.py)
- [vnpy/alpha/dataset/datasets/alpha_158.py](vnpy/alpha/dataset/datasets/alpha_158.py)
- [vnpy/alpha/dataset/template.py](vnpy/alpha/dataset/template.py)
- [vnpy/alpha/model/__init__.py](vnpy/alpha/model/__init__.py)
- [vnpy/alpha/model/models/__init__.py](vnpy/alpha/model/models/__init__.py)
- [vnpy/alpha/model/models/lasso_model.py](vnpy/alpha/model/models/lasso_model.py)
- [vnpy/alpha/model/models/lgb_model.py](vnpy/alpha/model/models/lgb_model.py)
- [vnpy/alpha/model/models/mlp_model.py](vnpy/alpha/model/models/mlp_model.py)
- [vnpy/alpha/model/template.py](vnpy/alpha/model/template.py)
- [vnpy/alpha/strategy/backtesting.py](vnpy/alpha/strategy/backtesting.py)

</details>



This page details the machine learning model framework within VeighNa's alpha research module (`vnpy.alpha`). It covers the abstract `AlphaModel` interface, concrete implementations for Lasso regression, LightGBM, and multi-layer perceptron (MLP) neural networks, and the corresponding training and prediction workflows.

## AlphaModel Interface

The machine learning framework is structured around the `AlphaModel` abstract base class located in `vnpy/alpha/model/template.py`. This class defines a standardized interface that all concrete machine learning algorithms must implement for fitting models, generating predictions, and inspecting internal states.

```mermaid
classDiagram
    class AlphaModel {
        <<abstract>>
        +fit(dataset: AlphaDataset) void
        +predict(dataset: AlphaDataset, segment: Segment) ndarray
        +detail() Any
    }
    
    class LassoModel {
        +alpha: float
        +max_iter: int
        +model: Lasso
        +fit(dataset: AlphaDataset) void
        +predict(dataset: AlphaDataset, segment: Segment) ndarray
        +detail() void
    }

    class LgbModel {
        +params: dict
        +num_boost_round: int
        +model: Booster
        +_prepare_data(dataset: AlphaDataset) list
        +fit(dataset: AlphaDataset) void
        +predict(dataset: AlphaDataset, segment: Segment) ndarray
        +detail() void
    }

    class MlpModel {
        +model: nn.Module
        +optimizer: Optimizer
        +scheduler: ReduceLROnPlateau
        +fit(dataset: AlphaDataset, evaluation_results: dict) void
        +_train_step(...) float
        +_evaluate_step(...) tuple
    }
    
    AlphaModel <|-- LassoModel
    AlphaModel <|-- LgbModel
    AlphaModel <|-- MlpModel
```
*Figure 1: Class hierarchy bridging abstract model definitions to concrete implementations.*

Sources: [vnpy/alpha/model/template.py:13-34](), [vnpy/alpha/model/models/lasso_model.py:17-116](), [vnpy/alpha/model/models/lgb_model.py:17-121](), [vnpy/alpha/model/models/mlp_model.py:27-197]()

## Model Implementations

### LASSO Regression (`LassoModel`)
The `LassoModel` class implements LASSO regression using `sklearn.linear_model.Lasso` with an L1 regularization penalty [vnpy/alpha/model/models/lasso_model.py:17-34]().
*   **Training (`fit`)**: Combines `Segment.TRAIN` and `Segment.VALID` data splits from `AlphaDataset`, removes duplicate rows by timestamp and symbol, and fits without an intercept (`fit_intercept=False`) [vnpy/alpha/model/models/lasso_model.py:37-66]().
*   **Prediction (`predict`)**: Queries inference data using `dataset.fetch_infer(segment)` and evaluates features through `self.model.predict()` [vnpy/alpha/model/models/lasso_model.py:67-85]().
*   **Inspection (`detail`)**: Extracts non-zero feature coefficients sorted by absolute magnitude via `self.model.coef_` [vnpy/alpha/model/models/lasso_model.py:87-116]().

### LightGBM (`LgbModel`)
The `LgbModel` class wraps the LightGBM gradient boosting framework (`lightgbm.Booster`) for tabular alpha factor forecasting [vnpy/alpha/model/models/lgb_model.py:17-43]().
*   **Data Preparation (`_prepare_data`)**: Converts `polars.DataFrame` segments into `lightgbm.Dataset` objects for both training and validation sets [vnpy/alpha/model/models/lgb_model.py:45-65]().
*   **Training (`fit`)**: Executes `lgb.train()` with early stopping and evaluation callbacks [vnpy/alpha/model/models/lgb_model.py:67-86]().
*   **Visualization (`detail`)**: Generates feature importance plots categorized by "split" and "gain" metrics using `lgb.plot_importance()` [vnpy/alpha/model/models/lgb_model.py:106-121]().

### Multi-Layer Perceptron (`MlpModel`)
The `MlpModel` class provides a deep learning neural network model implemented in PyTorch (`torch.nn`) [vnpy/alpha/model/models/mlp_model.py:27-53]().
*   **Architecture & Optimization**: Initializes a `MlpNetwork` module on a configured target device (`cpu` or `cuda`), supporting `Adam` or `SGD` optimizers alongside a `ReduceLROnPlateau` learning rate scheduler [vnpy/alpha/model/models/mlp_model.py:75-116]().
*   **Training Loop (`fit` & `_train_step`)**: Iterates through epochs up to `n_epochs`, processing mini-batches, calculating Mean Squared Error loss (`mean_squared_error`), and monitoring early stopping criteria (`early_stop_rounds`) [vnpy/alpha/model/models/mlp_model.py:117-197]().

Sources: [vnpy/alpha/model/models/lasso_model.py:17-116](), [vnpy/alpha/model/models/lgb_model.py:17-121](), [vnpy/alpha/model/models/mlp_model.py:27-197]()

## Training and Prediction Workflow

The machine learning workflow coordinates data extraction via `AlphaDataset`, model optimization through `AlphaModel`, and signal ingestion into `BacktestingEngine`.

```mermaid
graph TD
    subgraph "Data_Engineering_Space"
        AD[AlphaDataset] -->|Dataset.fetch_learn| TrainData[Training_Tensors_Arrays]
        AD -->|Dataset.fetch_infer| TestData[Inference_Data]
    end

    subgraph "Model_Execution_Space"
        TrainData --> Fit[AlphaModel.fit]
        Fit --> ModelState[Trained_Model_Object]
        TestData --> Predict[AlphaModel.predict]
        ModelState --> Predict
    end

    subgraph "Strategy_Integration_Space"
        Predict --> SignalDF[Signal_DataFrame_vt_symbol_datetime_score]
        SignalDF --> BE[BacktestingEngine.add_strategy]
    end
```
*Figure 2: Data flow and execution pipeline mapping natural language concepts to concrete code methods.*

Sources: [vnpy/alpha/dataset/template.py:191-205](), [vnpy/alpha/model/models/lasso_model.py:37-85](), [vnpy/alpha/strategy/backtesting.py:123-130]()

### Segment-Based Data Access
Models retrieve data across distinct time segments managed by the `Segment` enum:

| Segment | Role in `AlphaModel` | Code Reference |
| :--- | :--- | :--- |
| `Segment.TRAIN` | Primary optimization dataset for `fit()` | [vnpy/alpha/model/models/mlp_model.py:134-146]() |
| `Segment.VALID` | Validation dataset for early stopping and metric evaluation | [vnpy/alpha/model/models/lgb_model.py:53-65]() |
| `Segment.TEST` | Out-of-sample data utilized during `predict()` | [vnpy/alpha/model/models/lasso_model.py:67-85]() |

Sources: [vnpy/alpha/dataset/utility.py](), [vnpy/alpha/model/models/lasso_model.py:67-85](), [vnpy/alpha/model/models/lgb_model.py:53-65](), [vnpy/alpha/model/models/mlp_model.py:134-146]()

## Model Configuration Parameters

Each model exposes specific initialization parameters to control regularization, tree complexity, or neural network topology:

| Model | Parameter | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **LassoModel** | `alpha` | L1 regularization penalty strength | [vnpy/alpha/model/models/lasso_model.py:20-25]() |
| **LassoModel** | `max_iter` | Maximum number of coordinate descent iterations | [vnpy/alpha/model/models/lasso_model.py:20-25]() |
| **LgbModel** | `learning_rate` | Gradient boosting step size shrinkage | [vnpy/alpha/model/models/lgb_model.py:20-28]() |
| **LgbModel** | `num_leaves` | Maximum tree leaves for base learners | [vnpy/alpha/model/models/lgb_model.py:20-28]() |
| **MlpModel** | `hidden_sizes` | Tuple specifying hidden layer dimensions | [vnpy/alpha/model/models/mlp_model.py:40-53]() |
| **MlpModel** | `early_stop_rounds` | Patience epochs for early stopping | [vnpy/alpha/model/models/mlp_model.py:40-53]() |

Sources: [vnpy/alpha/model/models/lasso_model.py:20-25](), [vnpy/alpha/model/models/lgb_model.py:20-28](), [vnpy/alpha/model/models/mlp_model.py:40-53]()

## Strategy Integration

Once an `AlphaModel` generates prediction scores, the resulting signal table is passed into the backtesting infrastructure:
1.  **Data Loading**: `BacktestingEngine.load_data()` loads historical bar records [vnpy/alpha/strategy/backtesting.py:131-170]().
2.  **Strategy Binding**: `BacktestingEngine.add_strategy()` attaches the strategy class alongside the generated `signal_df` [vnpy/alpha/strategy/backtesting.py:123-130]().
3.  **Simulation Replay**: `BacktestingEngine.run_backtesting()` steps through time, where strategy logic queries prediction scores to size positions and execute orders [vnpy/alpha/strategy/backtesting.py:171-191]().

Sources: [vnpy/alpha/strategy/backtesting.py:123-191]()

---

# Page: Alpha Strategy Development

# Alpha Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_alpha_backtesting.py](tests/test_alpha_backtesting.py)
- [tests/test_converter.py](tests/test_converter.py)
- [tests/test_data_services.py](tests/test_data_services.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_utility.py](tests/test_utility.py)
- [vnpy/alpha/dataset/template.py](vnpy/alpha/dataset/template.py)
- [vnpy/alpha/model/models/mlp_model.py](vnpy/alpha/model/models/mlp_model.py)
- [vnpy/alpha/strategy/__init__.py](vnpy/alpha/strategy/__init__.py)
- [vnpy/alpha/strategy/backtesting.py](vnpy/alpha/strategy/backtesting.py)
- [vnpy/alpha/strategy/strategies/__init__.py](vnpy/alpha/strategy/strategies/__init__.py)
- [vnpy/alpha/strategy/strategies/equity_demo_strategy.py](vnpy/alpha/strategy/strategies/equity_demo_strategy.py)
- [vnpy/alpha/strategy/template.py](vnpy/alpha/strategy/template.py)

</details>



This section covers the implementation of alpha strategy templates, backtesting mechanics for machine-learning signal strategies, and the concrete long-only equity demo strategy. Building on the features and ML models from preceding modules, `vnpy.alpha.strategy` provides the glue between predictive model outputs and portfolio execution.

## Complete Research Workflow & Code Mapping

The alpha strategy execution pipeline connects high-level quantitative research concepts directly to concrete Python classes and methods across the codebase.

### Workflow to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["Data Loading & Lab Environment"]
        N2["Feature Engineering & Dataset"]
        N3["Model Training & Prediction"]
        N4["Portfolio Backtesting & Strategy Execution"]
    end

    subgraph "CodeEntitySpace"
        C1["AlphaLab [vnpy/alpha/lab.py]"]
        C2["AlphaDataset [vnpy/alpha/dataset/template.py]"]
        C3["AlphaModel [vnpy/alpha/model/template.py] / MlpModel [vnpy/alpha/model/models/mlp_model.py]"]
        C4["BacktestingEngine [vnpy/alpha/strategy/backtesting.py] & AlphaStrategy [vnpy/alpha/strategy/template.py]"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
```

Sources: `vnpy/alpha/strategy/backtesting.py:22-70()`, `vnpy/alpha/strategy/template.py:19-206()`, `vnpy/alpha/dataset/template.py:31-70()`

## AlphaStrategy Template Architecture

The `AlphaStrategy` abstract base class defined in `vnpy/alpha/strategy/template.py` standardizes how machine learning or factor signals are translated into actual orders and target positions.

### Class Structure & Method Mapping

```mermaid
graph TB
    subgraph "AlphaStrategy Class [vnpy/alpha/strategy/template.py]"
        S1["__init__(strategy_engine, strategy_name, vt_symbols, setting)"]
        S2["on_init()"]
        S3["on_bars(bars)"]
        S4["on_trade(trade)"]
        S5["get_signal()"]
        S6["set_target(vt_symbol, target)"]
        S7["execute_trading(bars, price_add)"]
    end

    subgraph "Engine Interaction"
        E1["BacktestingEngine.send_order()"]
        E2["BacktestingEngine.cancel_order()"]
        E3["BacktestingEngine.get_signal()"]
    end

    S3 --> S5
    S3 --> S6
    S3 --> S7
    S7 --> E1
    S5 --> E3
```

Sources: `vnpy/alpha/strategy/template.py:19-201()`

### Core Lifecycle Methods and State Management

- `on_init()`: Abstract callback invoked once when the strategy initializes. Used for setting up custom state dictionaries (e.g., holding periods) [vnpy/alpha/strategy/template.py:49-52]().
- `on_bars(bars)`: Abstract callback invoked at each bar slice. Receives a mapping of `vt_symbol` to `BarData` objects [vnpy/alpha/strategy/template.py:54-57]().
- `on_trade(trade)`: Callback invoked upon trade execution, updating internal position trackers `pos_data` [vnpy/alpha/strategy/template.py:59-71]().
- `execute_trading(bars, price_add)`: Computes the difference between `target_data` and `pos_data`, cancelling active orders and dispatching appropriate `buy`, `sell`, `short`, or `cover` orders with price buffers [vnpy/alpha/strategy/template.py:141-196]().

Sources: `vnpy/alpha/strategy/template.py:19-201()`

## BacktestingEngine for Alpha Strategies

The `BacktestingEngine` class in `vnpy/alpha/strategy/backtesting.py` manages multi-symbol historical simulation, execution matching, and performance calculation for portfolio strategies.

### Backtesting Simulation Flow

```mermaid
graph TB
    subgraph "BacktestingEngine [vnpy/alpha/strategy/backtesting.py]"
        B1["set_parameters()"]
        B2["add_strategy()"]
        B3["load_data()"]
        B4["run_backtesting()"]
        B5["new_bars(dt)"]
        B6["calculate_result()"]
    end

    subgraph "Strategy Execution"
        S1["AlphaStrategy.on_init()"]
        S2["AlphaStrategy.on_bars()"]
        S3["AlphaStrategy.on_trade()"]
    end

    B1 --> B2 --> B3 --> B4
    B4 --> S1
    B4 --> B5
    B5 --> S2
    S2 --> S3
    B4 --> B6
```

Sources: `vnpy/alpha/strategy/backtesting.py:26-191()`

### Key Configuration and Execution Functions

- `set_parameters(...)`: Configures symbols, interval, start/end dates, capital, risk-free rates, and fill price mode (`open` or `vwap`) [vnpy/alpha/strategy/backtesting.py:76-107]().
- `load_data()`: Loads historical bar data for all configured `vt_symbols` from the underlying lab environment [vnpy/alpha/strategy/backtesting.py:131-170]().
- `run_backtesting()`: Iterates through sorted historical timestamps (`dts`), invoking `new_bars(dt)` which updates strategy slices and triggers matching [vnpy/alpha/strategy/backtesting.py:171-191]().

Sources: `vnpy/alpha/strategy/backtesting.py:26-191()`

## Equity Demo Strategy Implementation

The `EquityDemoStrategy` located in `vnpy/alpha/strategy/strategies/equity_demo_strategy.py` provides a reference implementation of a long-only equity ranking strategy driven by alpha signals.

### Strategy Parameters & Constants

| Parameter / Attribute | Type | Default | Description |
|-----------------------|------|---------|-------------|
| `top_k` | int | 50 | Maximum number of stocks to hold |
| `n_drop` | int | 5 | Number of lowest-ranking stocks to sell each period |
| `min_days` | int | 3 | Minimum holding period in days before selling |
| `cash_ratio` | float | 0.95 | Cash utilization ratio for buying |
| `min_volume` | int | 100 | Minimum trading unit / lot size |
| `open_rate` | float | 0.0005 | Opening commission rate |
| `close_rate` | float | 0.0015 | Closing commission rate |
| `price_add` | float | 0.05 | Order price adjustment ratio |

Sources: `vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-28()`

### Rebalancing Logic in `on_bars()`

1. **Signal Retrieval & Sorting**: Retrieves the current signal DataFrame via `self.get_signal()` and sorts rows by the `signal` column in descending order [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:45-46]().
2. **Holding Period Tracking**: Increments holding day counters for currently held position symbols [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:48-53]().
3. **Sell Candidate Identification**:
   - Identifies positions that are no longer present in index component symbols [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:60-61]().
   - Selects the bottom `n_drop` symbols from the active signal ranking [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:63-65]().
4. **Buy Candidate Identification**: Filters out currently held symbols from top-ranked signals and computes required purchase quantities based on available cash and `cash_ratio` [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:68-70, 93-103]().
5. **Execution**: Sets target positions (`set_target`) and calls `execute_trading(bars, price_add=self.price_add)` [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:86, 103-106]().

Sources: `vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-107()`

---

Sources: `vnpy/alpha/strategy/template.py:19-206()`, `vnpy/alpha/strategy/backtesting.py:26-226()`, `vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-107()`

---

# Page: Research Lab and Notebooks

# Research Lab and Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [examples/alpha_research/research_workflow_alpha101.ipynb](examples/alpha_research/research_workflow_alpha101.ipynb)
- [examples/alpha_research/research_workflow_lasso.ipynb](examples/alpha_research/research_workflow_lasso.ipynb)
- [examples/alpha_research/research_workflow_lgb.ipynb](examples/alpha_research/research_workflow_lgb.ipynb)
- [examples/alpha_research/research_workflow_lgb_vwap.ipynb](examples/alpha_research/research_workflow_lgb_vwap.ipynb)
- [examples/alpha_research/research_workflow_mlp.ipynb](examples/alpha_research/research_workflow_mlp.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/alpha/test_expression.py](tests/alpha/test_expression.py)
- [vnpy/alpha/__init__.py](vnpy/alpha/__init__.py)
- [vnpy/alpha/dataset/factor_performance.py](vnpy/alpha/dataset/factor_performance.py)
- [vnpy/alpha/dataset/processor.py](vnpy/alpha/dataset/processor.py)
- [vnpy/alpha/lab.py](vnpy/alpha/lab.py)
- [vnpy/alpha/logger.py](vnpy/alpha/logger.py)

</details>



This document describes the research environment and example notebooks provided by VeighNa's alpha module for conducting end-to-end AI quantitative strategy research. It covers the `AlphaLab` class, which provides data management and backtesting infrastructure, factor performance tear sheets (`factor_performance.py`), and the Jupyter notebook examples that demonstrate complete research workflows from data acquisition to strategy deployment.

For details on feature engineering and dataset preparation, see [AlphaDataset and Feature Engineering](#3.2). For model training details, see [Machine Learning Models](#3.3). For strategy backtesting, see [Alpha Strategy Development](#3.4).

## AlphaLab Architecture

The `AlphaLab` class serves as the central research environment, providing unified interfaces for data loading, contract configuration, component symbol management, and backtesting engine integration. It utilizes the `polars` library for high-performance data manipulation and `parquet` as the primary storage format for bar data [vnpy/alpha/lab.py:15-40]().

### AlphaLab Class Structure

```mermaid
graph TB
    subgraph "AlphaLab Core [vnpy.alpha.lab.AlphaLab]"
        AlphaLab["AlphaLab<br/>Research Environment"]
    end
    
    subgraph "Data Management Methods"
        LoadBarData["load_bar_data()<br/>Load single symbol data"]
        LoadBarDF["load_bar_df()<br/>Load multi-symbol DataFrame"]
        SaveBarData["save_bar_data()<br/>Save data to Parquet"]
    end
    
    subgraph "Component Symbol Methods"
        LoadComponentSymbols["load_component_symbols()<br/>Get all symbols in index"]
        LoadComponentFilters["load_component_filters()<br/>Get time-based filters"]
        SaveComponentData["save_component_data()<br/>Save component info"]
    end
    
    subgraph "Configuration Methods"
        LoadContractSettings["load_contract_settings()<br/>Get trading params"]
        SaveContractSettings["add_contract_setting()<br/>Save trading params"]
    end
    
    subgraph "Storage Layer (Parquet/JSON)"
        DailyPath["daily/*.parquet<br/>Daily bar data"]
        MinutePath["minute/*.parquet<br/>Minute bar data"]
        ComponentPath["component/*.parquet<br/>Index constituents"]
        ContractPath["contract.json<br/>Trading parameters"]
    end
    
    AlphaLab --> LoadBarData
    AlphaLab --> LoadBarDF
    AlphaLab --> SaveBarData
    
    AlphaLab --> LoadComponentSymbols
    AlphaLab --> LoadComponentFilters
    AlphaLab --> SaveComponentData
    
    AlphaLab --> LoadContractSettings
    AlphaLab --> SaveContractSettings
    
    LoadBarData --> DailyPath
    LoadBarData --> MinutePath
    LoadBarDF --> DailyPath
    SaveBarData --> DailyPath
    
    LoadComponentSymbols --> ComponentPath
    LoadComponentFilters --> ComponentPath
    SaveComponentData --> ComponentPath
    
    LoadContractSettings --> ContractPath
    SaveContractSettings --> ContractPath
```

Sources: [vnpy/alpha/lab.py:26-57](), [vnpy/alpha/lab.py:58-101](), [vnpy/alpha/lab.py:103-165]()

### File System Organization

The `AlphaLab` constructor creates a structured directory at the provided `lab_path` [vnpy/alpha/lab.py:29-57]().

| Directory/File | Purpose | Format |
|----------------|---------|--------|
| `daily/` | Daily historical OHLCV data | Parquet files named `{vt_symbol}.parquet` |
| `minute/` | Minute historical OHLCV data | Parquet files named `{vt_symbol}.parquet` |
| `component/` | Index constituent lists with time ranges | Parquet files named `{index_symbol}.parquet` |
| `dataset/` | Cached feature datasets | Parquet files |
| `model/` | Saved ML model states | Pickle/Joblib files |
| `signal/` | Generated alpha signals | Parquet files |
| `contract.json` | Trading parameters (size, pricetick, commission) | JSON dictionary |

Sources: [vnpy/alpha/lab.py:29-57]()

## End-to-End Research Workflow

The typical research workflow consists of five stages: data acquisition, feature engineering, model training, prediction generation, and backtesting. The example notebooks demonstrate this complete pipeline using `polars` for data processing [examples/alpha_research/research_workflow_lgb.ipynb:28-33]().

### Complete Research Pipeline

```mermaid
graph TB
    subgraph "Stage 1: Data Acquisition"
        Notebook1["download_data_rq.ipynb"]
        CreateLab["lab = AlphaLab(path)"]
        InitDatafeed["datafeed.init()"]
        DownloadData["datafeed.query_bar_history()"]
        SaveData["lab.save_bar_data()"]
    end
    
    subgraph "Stage 2: Feature Engineering"
        Notebook2["research_workflow_lgb.ipynb"]
        LoadDF["df = lab.load_bar_df()"]
        CreateDataset["dataset = Alpha158(df, periods)"]
        AddProcessor["dataset.add_processor(type, func)"]
        PrepareData["dataset.prepare_data(filters)"]
        ProcessData["dataset.process_data()"]
    end
    
    subgraph "Stage 3: Model Training"
        CreateModel["model = LassoModel() | LgbModel() | MlpModel()"]
        FitModel["model.fit(dataset)"]
    end
    
    subgraph "Stage 4: Prediction & Analysis"
        Predict["model.predict(dataset, Segment)"]
        ShowPerf["dataset.show_signal_performance()"]
    end
    
    subgraph "Stage 5: Backtesting"
        CreateEngine["engine = lab.create_backtesting_engine()"]
        AddStrategy["engine.add_strategy(AlphaStrategy, signal_df)"]
        RunBacktest["engine.run_backtesting()"]
    end
    
    Notebook1 --> CreateLab
    CreateLab --> InitDatafeed
    InitDatafeed --> DownloadData
    DownloadData --> SaveData
    
    SaveData -.stored data.-> LoadDF
    
    Notebook2 --> LoadDF
    LoadDF --> CreateDataset
    CreateDataset --> AddProcessor
    AddProcessor --> PrepareData
    PrepareData --> ProcessData
    
    ProcessData --> CreateModel
    CreateModel --> FitModel
    FitModel --> Predict
    Predict --> ShowPerf
    ShowPerf --> CreateEngine
    CreateEngine --> AddStrategy
    AddStrategy --> RunBacktest
```

Sources: [examples/alpha_research/research_workflow_lgb.ipynb:42-215]()

## Factor Performance Tear Sheets and Metrics

The `vnpy.alpha.dataset.factor_performance` module provides comprehensive factor evaluation tools, producing structured metrics and statistical tear sheets via `prepare_factor_data()` and `compute_factor_metrics()` [vnpy/alpha/dataset/factor_performance.py:57-167]().

### FactorMetrics Dataclass Structure

```mermaid
graph TB
    subgraph "Factor Evaluation [vnpy.alpha.dataset.factor_performance]"
        PrepareData["prepare_factor_data()<br/>Aligns factor, label, and 1D returns"]
        ComputeMetrics["compute_factor_metrics()<br/>Calculates IC, IR, spread, and quantiles"]
        MetricsClass["FactorMetrics<br/>dataclass"]
    end
    
    subgraph "Key Performance Outputs"
        ICStats["IC Series & Cumulative IC<br/>ic, ic_mean, ic_std, ic_ir"]
        Quantiles["Quantile Statistics<br/>quantile_statistics, label_quantile_mean"]
        Spread["Long-Short Spread<br/>label_spread, spread_mean"]
        AlphaBeta["Regression Analytics<br/>alpha_beta"]
    end
    
    PrepareData --> ComputeMetrics
    ComputeMetrics --> MetricsClass
    MetricsClass --> ICStats
    MetricsClass --> Quantiles
    MetricsClass --> Spread
    MetricsClass --> AlphaBeta
```

Sources: [vnpy/alpha/dataset/factor_performance.py:57-205]()

The `FactorMetrics` structure captures [vnpy/alpha/dataset/factor_performance.py:57-85]():
- **Information Coefficient (IC):** Per-period cross-sectional rank correlation between factor values and labels (`ic`, `ic_mean`, `ic_std`, `ic_ir`, `monthly_ic`) [vnpy/alpha/dataset/factor_performance.py:75-80]().
- **Quantile Statistics:** Grouping performance across sorted factor quantiles (`quantile_statistics`, `label_quantile_mean`, `quantile_turnover`) [vnpy/alpha/dataset/factor_performance.py:67-70,81]().
- **Spread & Returns:** Long-short spread return series and standard errors (`label_spread`, `spread_mean`) [vnpy/alpha/dataset/factor_performance.py:72-74]().
- **Alpha/Beta Metrics:** Regression performance against baseline market indicators (`alpha_beta`) [vnpy/alpha/dataset/factor_performance.py:71]().

## Example Notebook Catalog

VeighNa provides several example notebooks in the `examples/alpha_research/` and `examples/download_bars/` directories.

### Data Acquisition Notebooks

#### download_data_rq.ipynb
Downloads historical bar data for index constituents using the RQData datafeed provider.
1. **Initialization:** Creates `AlphaLab` instance and initializes `get_datafeed()`.
2. **Component Management:** Downloads index components using index queries and saves to lab.
3. **Data Download:** Iterates through `component_symbols`, queries history via `datafeed.query_bar_history()`, and saves via `lab.save_bar_data()`.
4. **Contract Settings:** Adds trading parameters like `long_rate`, `short_rate`, and `pricetick`.

#### download_bars.ipynb
A utility notebook for general-purpose data downloading into the standard trading database rather than the `AlphaLab` Parquet store.

### Model Training Notebooks

Three notebooks demonstrate different machine learning models using the same feature engineering pipeline (Alpha158 factors):

| Notebook | Model Type | Key Implementation |
|----------|-----------|---------------------|
| `research_workflow_lasso.ipynb` | `LassoModel` | Linear regression with L1 regularization [examples/alpha_research/research_workflow_lasso.ipynb:1-240]() |
| `research_workflow_lgb.ipynb` | `LgbModel` | LightGBM gradient boosting decision trees [examples/alpha_research/research_workflow_lgb.ipynb:1-240]() |
| `research_workflow_mlp.ipynb` | `MlpModel` | Multi-layer perceptron using PyTorch [examples/alpha_research/research_workflow_mlp.ipynb:1-240]() |

Each follows a standard pattern:
- **Data Loading:** Uses `lab.load_bar_df()` with `extended_days` to ensure enough history for rolling window features [examples/alpha_research/research_workflow_lgb.ipynb:103]().
- **Preprocessing:** Adds processors like `process_robust_zscore_norm` for features and `process_cs_rank_norm` for labels [examples/alpha_research/research_workflow_mlp.ipynb:144-151]().
- **Analysis:** Uses `dataset.show_feature_performance()` to evaluate raw factor predictive power [examples/alpha_research/research_workflow_lgb.ipynb:225]().

### Factor Research Notebooks

#### research_workflow_alpha101.ipynb
Demonstrates using WorldQuant's Alpha101 factors by substituting the `Alpha158` dataset class with `Alpha101` [examples/alpha_research/research_workflow_alpha101.ipynb:93]().

Sources: [examples/alpha_research/research_workflow_lgb.ipynb](), [examples/alpha_research/research_workflow_mlp.ipynb](), [examples/alpha_research/research_workflow_alpha101.ipynb]()

## Data Management API

### Bar Data Operations

#### load_bar_df()
The primary method for loading research data into memory as a Polars DataFrame.
- **Path Selection:** Chooses between `daily_path` or `minute_path` based on the `Interval` [vnpy/alpha/lab.py:186-194]().
- **Normalization:** Automatically normalizes prices relative to data range and window boundaries [vnpy/alpha/lab.py:183-184]().
- **VWAP Calculation:** Incorporates volume and turnover metrics during aggregation.

#### save_bar_data()
Saves a list of `BarData` objects into Parquet files.
- **Incremental Merge:** If a file for the symbol already exists, it reads the old data, concatenates the new data, removes duplicates by `datetime`, and sorts the result before overwriting [vnpy/alpha/lab.py:90-101]().

Sources: [vnpy/alpha/lab.py:58-101](), [vnpy/alpha/lab.py:167-211]()

### Data Preprocessing Functions

The `vnpy.alpha.dataset.processor` module provides standardized functions for cleaning and normalizing data before training [vnpy/alpha/dataset/processor.py:1-211]().

| Function | Purpose |
|----------|---------|
| `process_drop_na` | Removes rows containing null values in feature columns [vnpy/alpha/dataset/processor.py:13-24](). |
| `process_cs_norm` | Cross-sectional normalization using `robust` (median/MAD) or `zscore` methods [vnpy/alpha/dataset/processor.py:39-83](). |
| `process_ts_norm` | Time-series normalization based on training period mean/std [vnpy/alpha/dataset/processor.py:109-136](). |
| `process_cs_rank_norm` | Cross-sectional ranking of values, typically used for labels [vnpy/alpha/dataset/processor.py:198-211](). |
| `process_robust_zscore_norm` | Advanced normalization using training set medians to handle outliers, clipping values to `[-3, 3]` [vnpy/alpha/dataset/processor.py:162-195](). |

Sources: [vnpy/alpha/dataset/processor.py:1-211]()

## Performance Analysis Integration

The research notebooks integrate with performance diagnostic tools and structured loggers [vnpy/alpha/logger.py:1-12]().

### Factor Analysis Workflow
1. **Raw Feature Analysis:** `dataset.show_feature_performance(name)` calculates IC and quantile returns for a specific feature expression.
2. **Signal Analysis:** `dataset.show_signal_performance(signal_df)` evaluates the combined model output as a trading signal.

Sources: [examples/alpha_research/research_workflow_lgb.ipynb:225](), [examples/alpha_research/research_workflow_mlp.ipynb:230-240]()

---

# Page: Trading Applications

# Trading Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/community/app/cta_strategy.md](docs/community/app/cta_strategy.md)
- [vnpy/__init__.py](vnpy/__init__.py)

</details>



Trading Applications represent the specialized functional modules within VeighNa that provide out-of-the-box solutions for various quantitative trading strategies and operational needs. These applications are built on top of the core VeighNa framework and provide domain-specific functionality for different trading approaches, from systematic CTA strategies to complex multi-asset portfolio management.

For information about the underlying core architecture that supports these applications, see [Core Architecture](#2). For details about AI-powered alpha research capabilities, see [AI-Powered Alpha Research](#3).

## Application System Architecture

VeighNa's trading applications follow a modular plugin-based architecture where each application implements the `BaseApp` interface and integrates with the `MainEngine` through standardized event-driven patterns.

### Application Loading and Management

```mermaid
graph TB
    subgraph "Application Registration"
        ME["MainEngine"]
        AL["add_app"]
        AR["app_registry"]
    end
    
    subgraph "Base Application Framework"
        BA["BaseApp"]
        AE["AppEngine"]
        AW["AppWidget"]
    end
    
    subgraph "Event Integration"
        EE["EventEngine"]
        ER["event_register"]
        EP["event_process"]
    end
    
    subgraph "Specific Applications"
        CTA["CtaStrategyApp"]
        ST["SpreadTradingApp"]
        OM["OptionMasterApp"]
        PS["PortfolioStrategyApp"]
        AT["AlgoTradingApp"]
    end
    
    ME --> AL
    AL --> AR
    AR --> BA
    BA --> AE
    BA --> AW
    AE --> EE
    EE --> ER
    EE --> EP
    
    CTA --> BA
    ST --> BA
    OM --> BA
    PS --> BA
    AT --> BA
```

**Application Loading Process**
The `MainEngine` manages application lifecycle through a registry system where applications are dynamically loaded via `add_app` and integrated with the event system.

Sources: [README.md:85-86](), [README.md:137-158]()

### Application Categories and Code Entities

The following diagram bridges the high-level trading categories to the specific code modules and application classes within the VeighNa ecosystem.

```mermaid
graph LR
    subgraph "Strategy Logic"
        CTA_APP["CtaStrategyApp_vnpy_ctastrategy"]
        SPREAD_APP["SpreadTradingApp_vnpy_spreadtrading"]
        PORTFOLIO_APP["PortfolioStrategyApp_vnpy_portfoliostrategy"]
        SCRIPT_APP["ScriptTraderApp_vnpy_scripttrader"]
    end
    
    subgraph "Execution Engines"
        ALGO_APP["AlgoTradingApp_vnpy_algotrading"]
        OPTION_APP["OptionMasterApp_vnpy_optionmaster"]
        PAPER_APP["PaperAccountApp_vnpy_paperaccount"]
    end
    
    subgraph "Research & Analysis"
        BACKTEST_APP["CtaBacktesterApp_vnpy_ctabacktester"]
        CHART_APP["ChartWizardApp_vnpy_chartwizard"]
        PORTFOLIO_MGR["PortfolioManagerApp_vnpy_portfoliomanager"]
        ALPHA_MOD["vnpy.alpha"]
    end
    
    subgraph "Infrastructure"
        DATA_MGR["DataManagerApp_vnpy_datamanager"]
        DATA_REC["DataRecorderApp_vnpy_datarecorder"]
        RPC_APP["RpcServiceApp_vnpy_rpcservice"]
        RISK_APP["RiskManagerApp_vnpy_riskmanager"]
    end
```

Sources: [README.md:38-68](), [README.md:137-160]()

## Core Application Modules

### [CTA Strategy Engine](#4.1)
The CTA (Commodity Trading Advisor) strategy engine supports systematic trend-following and indicator-based strategies. It allows fine-grained control over order behavior (cancellation and re-submission) to reduce slippage and support high-frequency logic. For details, see [CTA Strategy Engine](#4.1).

Sources: [README.md:139-140](), [docs/community/app/cta_strategy.md:1-5]()

### [Spread Trading System](#4.2)
This system enables custom spread definitions (calendar spreads, inter-commodity arbitrage, and pair trading) with real-time quote calculation. It supports both semi-automatic algorithmic execution and fully automatic strategy modes. For details, see [Spread Trading System](#4.2).

Sources: [README.md:143-144](), [CHANGELOG.md:32-32]()

### [Portfolio Strategy System](#4.3)
Designed for multi-contract trading (Alpha, option arbitrage, etc.), this module provides historical backtesting and live trading for asset portfolios. It manages complex cross-sectional signals and multi-asset allocations. For details, see [Portfolio Strategy System](#4.3).

Sources: [README.md:147-148](), [CHANGELOG.md:90-90]()

### [Options Trading Master](#4.4)
Specialized for options markets, this app provides multiple pricing models, implied volatility surface calculations, and real-time Greek value tracking (Delta, Gamma, Vega, Theta). For details, see [Options Trading Master](#4.4).

Sources: [README.md:145-146](), [CHANGELOG.md:93-93]()

### [Algorithm Trading and Execution](#4.5)
Provides intelligent execution algorithms to minimize market impact. Pre-built algorithms include **TWAP**, **VWAP**, **Iceberg**, **Sniper**, and **BestLimit**. For details, see [Algorithm Trading and Execution](#4.5).

Sources: [README.md:149-150](), [CHANGELOG.md:221-222]()

### [Other Trading Applications](#4.6)
VeighNa includes several utility and specialized apps:
* **Script Trader**: For REPL-style trading and custom task scripts.
* **Paper Account**: Local simulation using real-time market data for order matching.
* **Risk Manager**: Pre-trade risk checks including position limits and flow control.
* **Data Recorder**: Automated recording of market data to databases.

For details, see [Other Trading Applications](#4.6).

Sources: [README.md:151-160](), [CHANGELOG.md:61-67]()

## Application Integration Patterns

### Lifecycle and MainEngine Interaction

Applications are integrated into the `MainEngine` to access core services like gateways and the event engine.

```mermaid
sequenceDiagram
    participant ME as "MainEngine"
    participant APP as "CtaStrategyApp"
    participant ENG as "CtaEngine"
    participant UI as "CtaManager"
    
    ME->>APP: add_app
    APP->>ENG: create_engine
    APP->>UI: create_widget
    ENG->>ME: get_gateway / get_all_contracts
    Note over ENG, ME: Register Event Handlers
    
    ME->>ENG: init_engine
    ENG->>UI: update_ui_status
```

Sources: [docs/community/app/cta_strategy.md:19-23](), [CHANGELOG.md:134-134]()

### Strategy Lifecycle Management
In strategy-focused apps (CTA, Spread, Portfolio), the lifecycle is managed through explicit states:
1. **Initialization**: Loading historical data (e.g., via `load_bar`) to warm up technical indicators.
2. **Start**: Setting the `trading` flag to `True` to allow active order placement.
3. **Stop**: Automatic cancellation of active orders and saving variables to JSON (e.g., `cta_strategy_data.json`).

Sources: [docs/community/app/cta_strategy.md:124-152](), [docs/community/app/cta_strategy.md:188-198]()

## Configuration and Deployment

### Selective Loading
Applications are loaded in the startup script (typically `run.py`). This allows users to minimize memory footprint by only loading necessary modules.

```python
# Example initialization
from vnpy_ctastrategy import CtaStrategyApp
from vnpy_ctabacktester import CtaBacktesterApp

main_engine.add_app(CtaStrategyApp)
main_engine.add_app(CtaBacktesterApp)
```

Sources: [docs/community/app/cta_strategy.md:17-23](), [README.md:85-86]()

### Internationalization (i18n)
Recent versions have added comprehensive i18n support to core applications including `cta_strategy`, `spread_trading`, and `portfolio_strategy`, allowing for localized interfaces.

Sources: [CHANGELOG.md:218-218](), [CHANGELOG.md:250-250]()

---

# Page: CTA Strategy Engine

# CTA Strategy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/cta_strategy.md](docs/community/app/cta_strategy.md)
- [docs/elite/strategy/elite_ctastrategy.md](docs/elite/strategy/elite_ctastrategy.md)
- [docs/elite/strategy/elite_function.md](docs/elite/strategy/elite_function.md)
- [docs/elite/strategy/elite_portfoliostrategy.md](docs/elite/strategy/elite_portfoliostrategy.md)
- [docs/elite/strategy/elite_spreadtrading.md](docs/elite/strategy/elite_spreadtrading.md)

</details>



The CTA Strategy Engine is VeighNa's primary application for implementing Commodity Trading Advisor (CTA) strategies, focusing on systematic trend-following and technical indicator-based trading. It provides a standardized framework for managing the strategy lifecycle, market data aggregation, and automated order execution.

## Architecture Overview

The CTA Strategy Engine is integrated into the VeighNa ecosystem as a functional module (`CtaStrategyApp`). It operates within the event-driven architecture, subscribing to market data and publishing order requests.

### System Integration and Data Flow

```mermaid
graph TB
    subgraph "VeighNa Core [vnpy.trader.engine]"
        ME["MainEngine"]
        EE["EventEngine"]
        OMS["OmsEngine"]
    end
    
    subgraph "CTA Application [vnpy_ctastrategy]"
        CSA["CtaStrategyApp"]
        CE["CtaEngine"]
        BE["BacktestingEngine"]
    end
    
    subgraph "Strategy Instance [User defined]"
        SI["CtaTemplate Instance"]
        BG["BarGenerator"]
        AM["ArrayManager"]
    end
    
    ME --> ["add_app"] --> CSA
    CSA --> CE
    EE --> ["Event Distribution"] --> CE
    CE --> ["on_tick / on_bar"] --> SI
    SI --> BG
    BG --> AM
    
    SI --> ["buy / sell / short / cover"] --> CE
    CE --> ["send_order"] --> ME
    ME --> ["Gateway"] --> OMS
    
    EE -.-> ["EVENT_TICK"] -.-> CE
    EE -.-> ["EVENT_ORDER"] -.-> CE
    EE -.-> ["EVENT_TRADE"] -.-> CE
```
Sources: [docs/community/app/cta_strategy.md:19-23](), [docs/elite/strategy/elite_ctastrategy.md:120-126]()

## Strategy Lifecycle Management

Strategy management is handled through the `CtaEngine`. Each strategy follows a strict state transition from creation to execution.

### Execution States
1.  **Creation**: A strategy instance is created from a template class with specific parameters (e.g., `vt_symbol`, `window`). Configuration is saved to `cta_strategy_setting.json` [docs/community/app/cta_strategy.md:97]().
2.  **Initialization (`inited`)**: The engine calls `load_bar()` to fetch historical data from a datafeed (e.g., RQData) or local database [docs/community/app/cta_strategy.md:132-138](). Technical indicators in the `ArrayManager` are warmed up during this phase.
3.  **Starting (`trading`)**: Once initialized, the strategy is set to trading mode. Only in this state will `buy()` or `sell()` calls result in actual orders being sent to the exchange [docs/elite/strategy/elite_ctastrategy.md:120-129]().
4.  **Stopping**: The engine automatically cancels all active orders and saves strategy variables (e.g., current position, trailing stop prices) to `cta_strategy_data.json` [docs/community/app/cta_strategy.md:194]().

### Strategy Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: "Add Strategy"
    Created --> Initializing: "Click Init"
    Initializing --> LoadData: "load_bar()"
    LoadData --> RestoreVariables: "Load .json cache"
    RestoreVariables --> Inited: "Subscribe Market Data"
    Inited --> Trading: "Click Start"
    Trading --> Stopping: "Click Stop"
    Stopping --> CancelOrders: "Auto-cancel active"
    CancelOrders --> SaveData: "Save variables to JSON"
    SaveData --> Inited: "trading = False"
    Inited --> [*]: "Remove Strategy"
```
Sources: [docs/community/app/cta_strategy.md:124-152](), [docs/elite/strategy/elite_ctastrategy.md:133-143]()

## Technical Indicator Framework

Strategies typically utilize `BarGenerator` for time-series aggregation and `ArrayManager` for mathematical calculations.

### ArrayManager Functions
The engine provides a comprehensive suite of technical indicators through the `vnpy` utility library, including:
*   **Moving Averages**: `sma`, `ema`, `kama`, `wma` [docs/elite/strategy/elite_function.md:5-39]().
*   **Momentum**: `rsi`, `macd`, `adx`, `cci` [docs/elite/strategy/elite_function.md:148-202]().
*   **Volatility**: `atr`, `boll`, `stddev` [docs/elite/strategy/elite_function.md:119-169](), [docs/elite/strategy/elite_function.md:386-395]().
*   **Logic Utilities**: `cross_over` (golden cross) and `cross_below` (death cross) [docs/elite/strategy/elite_function.md:420-441]().

Sources: [docs/elite/strategy/elite_function.md:1-441]()

## Local Stop Orders

Since many exchange gateways do not natively support stop-loss orders, the CTA Engine implements a **Local Stop Order** mechanism.

| Feature | Description |
| :--- | :--- |
| **Persistence** | Stored in local memory; lost if the application is closed [docs/elite/strategy/elite_ctastrategy.md:226](). |
| **Privacy** | Only visible to the local trader; not sent to the exchange until triggered [docs/elite/strategy/elite_ctastrategy.md:227](). |
| **Trigger** | Triggered when the market price reaches the `stop_price`. This may result in slippage [docs/elite/strategy/elite_ctastrategy.md:228](). |
| **API** | Invoked by setting `stop=True` in `buy()`, `sell()`, `short()`, or `cover()` calls [docs/elite/strategy/elite_ctastrategy.md:222](). |

Sources: [docs/elite/strategy/elite_ctastrategy.md:218-228]()

## Backtesting and Optimization

The `CtaBacktester` module allows for rigorous testing of strategies using historical data.

### Backtesting Workflow
1.  **Data Acquisition**: Download data via `CtaBacktester` from providers like RQData or IB [docs/community/app/cta_backtester.md:47-87]().
2.  **Parameter Setting**: Define commission rates, slippage, contract size, and price ticks [docs/community/app/cta_backtester.md:98-106]().
3.  **Result Calculation**: The engine performs a "Marking-to-Market" calculation to generate daily PnL, Sharpe Ratio, and Maximum Drawdown [docs/community/app/cta_backtester.md:210-216]().

### Optimization Engines
The engine supports two types of multi-process parameter optimization:
*   **Exhaustive (Brute-force)**: Iterates through every possible parameter combination in the defined search space [docs/community/app/cta_backtester.md:251-258]().
*   **Genetic Algorithm**: Uses the `deap` library to evolve a population of parameters toward an optimal solution (e.g., maximizing Sharpe ratio) [docs/community/app/cta_backtester.md:259-272]().

Sources: [docs/community/app/cta_backtester.md:1-285]()

---

# Page: Spread Trading System

# Spread Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/spread_trading.md](docs/community/app/spread_trading.md)
- [docs/elite/strategy/elite_ctastrategy.md](docs/elite/strategy/elite_ctastrategy.md)
- [docs/elite/strategy/elite_function.md](docs/elite/strategy/elite_function.md)
- [docs/elite/strategy/elite_portfoliostrategy.md](docs/elite/strategy/elite_portfoliostrategy.md)
- [docs/elite/strategy/elite_spreadtrading.md](docs/elite/strategy/elite_spreadtrading.md)

</details>



## Purpose and Scope

The Spread Trading System (`vnpy_spreadtrading`) is a specialized trading application designed for implementing arbitrage strategies on synthetic instruments composed of multiple legs. It enables traders to define custom spreads using mathematical formulas, automatically calculate spread prices from constituent leg prices, and execute synchronized multi-leg orders.

This system is optimized for inter-market arbitrage, calendar spreads, and pairs trading strategies where profitability depends on the relative price relationship between related instruments rather than absolute price direction [docs/community/app/spread_trading.md:1-7]().

For single-instrument trend-following strategies, see [CTA Strategy Engine](#4.1). For multi-asset portfolio strategies with independent symbol management, see [Portfolio Strategy System](#4.3).

Sources: [docs/community/app/spread_trading.md:1-7](), [examples/spread_backtesting/backtesting.ipynb:1-130]()

---

## Spread Data Structure

### Overview

The core of the spread trading system is the `SpreadData` structure, which defines a synthetic instrument composed of multiple legs with customizable pricing formulas. Each spread represents a virtual tradable instrument whose price is calculated in real-time from the prices of its constituent legs [docs/community/app/spread_trading.md:75-96]().

### SpreadData Configuration

A `SpreadData` object contains the following key components:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | str | Unique identifier for the spread [docs/community/app/spread_trading.md:77-79]() |
| `legs` | List[LegData] | Constituent instruments (legs) [examples/spread_backtesting/backtesting.ipynb:24-34]() |
| `variable_symbols` | Dict[str, str] | Mapping from formula variables (A, B, C, D, E) to vt_symbols [docs/community/app/spread_trading.md:89-92]() |
| `variable_directions` | Dict[str, int] | Trading direction multiplier for each variable (+1 or -1) [docs/community/app/spread_trading.md:91-94]() |
| `price_formula` | str | Mathematical expression for calculating spread price [docs/community/app/spread_trading.md:86-88]() |
| `trading_multipliers` | Dict[str, float] | Volume ratio for each leg when trading the spread [docs/community/app/spread_trading.md:91-94]() |
| `active_symbol` | str | The leg whose tick data triggers spread updates (Active Leg) [docs/community/app/spread_trading.md:80-83]() |
| `min_volume` | float | Minimum tradable volume for the spread [docs/community/app/spread_trading.md:84-85]() |

**LegData Structure**: Each leg is represented by a `LegData` object containing the `vt_symbol` identifier of the constituent instrument [examples/spread_backtesting/backtesting.ipynb:24-34]().

Sources: [docs/community/app/spread_trading.md:75-96](), [examples/spread_backtesting/backtesting.ipynb:24-34]()

### Example Configuration

```python
spread = SpreadData(
    name="y_05_09",
    legs=[LegData("y2205.DCE"), LegData("y2209.DCE")],
    variable_symbols={"A": "y2205.DCE", "B": "y2209.DCE"},
    variable_directions={"A": 1, "B": -1},
    price_formula="A-B",
    trading_multipliers={"y2205.DCE": 1, "y2209.DCE": 1},
    active_symbol="y2205.DCE",
    min_volume=1
)
```

This configuration creates a soybean oil calendar spread [docs/community/app/spread_trading.md:98-99]():
- **Formula**: `A-B` calculates the spread as the difference between May and September contracts.
- **Directions**: Long position in spread means long A (+1) and short B (-1).
- **Active Symbol**: `y2205.DCE` is the active leg; when its price moves, the spread price is recalculated [docs/community/app/spread_trading.md:80-83]().

Sources: [docs/community/app/spread_trading.md:80-99](), [examples/spread_backtesting/backtesting.ipynb:24-34]()

---

## Price Formula System

### Formula Evaluation

The `price_formula` field accepts mathematical expressions using leg variables (A through E). The system evaluates these formulas in real-time as leg prices update [docs/community/app/spread_trading.md:86-89]():

- **Calendar Spread**: `A-B`
- **Ratio Spread**: `A/B`
- **Weighted Arbitrage**: `1*RB - 1.6*I - 0.5*J` (e.g., Virtual Steel Mill) [docs/community/app/spread_trading.md:103]()

### Variable Directions and Multipliers

The system distinguishes between **Price Multipliers** (used in the formula) and **Trading Multipliers** (used for execution) [docs/community/app/spread_trading.md:100-105]().
- **Active Leg**: Usually the less liquid leg. When it fills, the system immediately sends orders for the **Passive Leg** to hedge [docs/community/app/spread_trading.md:93-94]().
- **Execution Logic**: Buying 1 unit of spread `A-B` triggers a buy order for A and a sell order for B [docs/community/app/spread_trading.md:98-99]().

Sources: [docs/community/app/spread_trading.md:86-105]()

---

## Spread Engine Architecture

### System Overview

```mermaid
graph TB
    subgraph "LiveTradingFlow"
        SE["SpreadEngine"]
        SD["SpreadData"]
        SA["SpreadTakerAlgo"]
        ST["SpreadStrategyTemplate"]
    end
    
    subgraph "MarketDataFlow"
        GW["BaseGateway"]
        TICK1["EVENT_TICK LegA"]
        TICK2["EVENT_TICK LegB"]
        SPREAD_TICK["Calculated Spread Tick"]
    end
    
    subgraph "OrderManagement"
        LEG_ORDER1["Leg A Order"]
        LEG_ORDER2["Leg B Order"]
    end
    
    GW -->|"on_tick()"| TICK1
    GW -->|"on_tick()"| TICK2
    TICK1 --> SE
    TICK2 --> SE
    
    SE -->|"evaluate"| SD
    SD -->|"update"| SPREAD_TICK
    SPREAD_TICK --> ST
    
    ST -->|"start_algo()"| SE
    SE --> SA
    SA -->|"send_order(Leg A)"| LEG_ORDER1
    LEG_ORDER1 --> GW
    
    GW -->|"on_trade(Leg A)"| SE
    SE --> SA
    SA -->|"hedge(Leg B)"| LEG_ORDER2
    LEG_ORDER2 --> GW
```

**Diagram: Spread Trading Live System Architecture**

Sources: [docs/community/app/spread_trading.md:140-162](), [examples/spread_backtesting/backtesting.ipynb:1-130]()

### Core Components

**SpreadEngine**:
- Manages `SpreadData` definitions and active strategies [docs/community/app/spread_trading.md:231-235]().
- Subscribes to market data for all constituent legs [docs/community/app/spread_trading.md:43-47]().
- Calculates spread bid/ask prices and volumes based on leg liquidity [docs/community/app/spread_trading.md:113-124]().

**SpreadTaker (Execution Algorithm)**:
- The default execution engine for spread orders [docs/community/app/spread_trading.md:140]().
- Uses a "take" strategy: it places an order for the active leg and, once filled, immediately market-orders (or aggressively limit-orders) the passive legs to complete the spread [docs/community/app/spread_trading.md:157]().
- Supports `payup` (extra ticks for aggressive filling) and `interval` (retry logic) [docs/community/app/spread_trading.md:226-229]().

Sources: [docs/community/app/spread_trading.md:113-162](), [docs/community/app/spread_trading.md:226-235]()

---

## Strategy Template Interface

### SpreadStrategyTemplate Callbacks

Strategies inherit from `SpreadStrategyTemplate` and implement the following [examples/spread_backtesting/backtesting.ipynb:11-12]():

- `on_init()`: Strategy initialization logic.
- `on_start()`: Called when the strategy is started [docs/community/app/spread_trading.md:251-255]().
- `on_spread_tick(tick: TickData)`: Called when the synthetic spread price updates [examples/spread_backtesting/backtesting.ipynb:11-12]().
- `on_spread_bar(bar: BarData)`: Called when a new spread K-line is generated.

### Execution Methods

Strategies interact with the market using spread-level commands [docs/community/app/spread_trading.md:215-225]():
- `buy_spread()`: Open long spread (Buy A, Sell B).
- `sell_spread()`: Close long spread (Sell A, Buy B).
- `short_spread()`: Open short spread (Sell A, Buy B).
- `cover_spread()`: Close short spread (Buy A, Sell B).

Sources: [docs/community/app/spread_trading.md:215-255](), [examples/spread_backtesting/backtesting.ipynb:11-12]()

---

## Backtesting Engine

### Backtesting Pipeline

The `BacktestingEngine` simulates spread trading by replaying leg data and calculating spread prices at each step.

```mermaid
graph TB
    subgraph "BacktestingEngine"
        LOAD["load_data()"]
        RUN["run_backtesting()"]
        STATS["calculate_statistics()"]
    end
    
    subgraph "DataHandling"
        DB[("Historical DB")]
        CALC["Spread Bar Calculation"]
    end
    
    DB --> LOAD
    LOAD --> CALC
    CALC --> RUN
    RUN --> STATS
```

**Diagram: Spread Backtesting Pipeline**

Sources: [examples/spread_backtesting/backtesting.ipynb:43-71]()

### Workflow

1. **Setup**: Initialize `BacktestingEngine` and set parameters like `rate`, `slippage`, and `size` [examples/spread_backtesting/backtesting.ipynb:43-55]().
2. **Data Loading**: Call `load_data()`. The engine fetches historical data for all legs and synthesizes the spread bars [examples/spread_backtesting/backtesting.ipynb:62]().
3. **Execution**: Call `run_backtesting()`. The engine iterates through the synthetic bars, triggering strategy callbacks [examples/spread_backtesting/backtesting.ipynb:65]().
4. **Analysis**: Use `calculate_result()` and `calculate_statistics()` to generate performance metrics like Sharpe Ratio and Drawdown [examples/spread_backtesting/backtesting.ipynb:68-71]().

Sources: [examples/spread_backtesting/backtesting.ipynb:43-71]()

---

## UI and Manual Trading

The Spread Trading UI allows for manual intervention and monitoring [docs/community/app/spread_trading.md:49-55]():

- **Spread Creation**: Interface for inputting symbols and formulas [docs/community/app/spread_trading.md:71-73]().
- **Spread Monitor**: Displays synthetic Bid/Ask price and volume [docs/community/app/spread_trading.md:109-112]().
- **Manual Trading**: Allows users to set `payup` and `interval` for manual spread orders [docs/community/app/spread_trading.md:146-148]().
- **Algorithm Monitor**: Tracks the status of the `SpreadTaker` instances (e.g., "Waiting", "Fully Filled", "Cancelled") [docs/community/app/spread_trading.md:160-162]().

Sources: [docs/community/app/spread_trading.md:49-162]()

---

# Page: Portfolio Strategy System

# Portfolio Strategy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/paper_account.md](docs/community/app/paper_account.md)
- [docs/community/app/portfolio_manager.md](docs/community/app/portfolio_manager.md)
- [docs/community/app/portfolio_strategy.md](docs/community/app/portfolio_strategy.md)
- [docs/elite/strategy/elite_ctastrategy.md](docs/elite/strategy/elite_ctastrategy.md)
- [docs/elite/strategy/elite_function.md](docs/elite/strategy/elite_function.md)
- [docs/elite/strategy/elite_portfoliostrategy.md](docs/elite/strategy/elite_portfoliostrategy.md)
- [docs/elite/strategy/elite_spreadtrading.md](docs/elite/strategy/elite_spreadtrading.md)

</details>



## Purpose and Scope

The Portfolio Strategy System (`vnpy_portfoliostrategy`) is a specialized trading application designed for managing multi-asset quantitative strategies and cross-sectional trading. Unlike CTA Strategy (see [4.1]()) which focuses on single-instrument trend-following, or Spread Trading (see [4.2]()) which operates on synthetic instruments, the Portfolio Strategy System enables simultaneous trading of multiple independent instruments with cross-asset logic, custom portfolio weighting, and centralized performance tracking via `PortfolioManager` [docs/community/app/portfolio_strategy.md:1-5](), [docs/community/app/portfolio_manager.md:4-6]().

The system supports:
- Multi-asset strategy execution with synchronized multi-symbol bar data callbacks [docs/community/app/portfolio_strategy.md:1-5]().
- Per-symbol parameter configuration and flexible `vt_symbol` mapping separated by commas [docs/community/app/portfolio_strategy.md:75-82]().
- Unified P&L calculation, mark-to-market tracking, and performance analysis via `PortfolioManager` [docs/community/app/portfolio_manager.md:46-89]().
- Multi-process isolation and multi-account batch order routing [docs/elite/strategy/elite_portfoliostrategy.md:6-8](), [docs/elite/strategy/elite_portfoliostrategy.md:205-224]().

Sources: [docs/community/app/portfolio_strategy.md:1-5](), [docs/community/app/portfolio_manager.md:4-89](), [docs/elite/strategy/elite_portfoliostrategy.md:6-8]()

---

## Architecture Overview

The Portfolio Strategy System is implemented through the `vnpy_portfoliostrategy` package (and its elite variant `vnpy_portfoliostrategy` / `PortfolioStrategyApp`), integrating closely with VeighNa's core engine architecture and the `vnpy_portfoliomanager` monitoring suite [docs/community/app/portfolio_strategy.md:19-23](), [docs/community/app/portfolio_manager.md:21-25]().

### Code Entity Relationship Diagram

This diagram maps the natural language components of the Portfolio Strategy System to their concrete implementation classes and modules within the codebase.

```mermaid
graph TB
    subgraph "vnpy_portfoliostrategy Package"
        PSA["PortfolioStrategyApp"]
        PE["PortfolioEngine"]
        BE["BacktestingEngine"]
        ST["StrategyTemplate"]
    end
    
    subgraph "Strategy Layer"
        PTS["PairTradingStrategy"]
        CUSTOM["UserCustomStrategies"]
    end
    
    subgraph "vnpy.trader Core"
        ME["MainEngine"]
        EE["EventEngine"]
        OMS["OmsEngine"]
    end
    
    subgraph "Portfolio Management"
        PMA["PortfolioManagerApp"]
        PME["PortfolioManagerEngine"]
    end
    
    PSA -->|"engine_class"| PE
    PSA -->|"backtesting"| BE
    PE -->|"add_strategy()"| ST
    BE -->|"add_strategy()"| ST
    ST -.->|"inherit"| PTS
    ST -.->|"inherit"| CUSTOM
    
    PSA -->|"main_engine"| ME
    PE -->|"event_engine"| EE
    PE -->|"query positions"| OMS
    
    PMA -->|"engine_class"| PME
    PME -->|"tracks orders via reference"| OMS
    
    ME --> EE
    ME --> OMS
```

Sources: [docs/community/app/portfolio_strategy.md:19-23](), [docs/community/app/portfolio_manager.md:21-25]()

### Key Components

| Component | Class/Module Path | Role & Responsibility |
|-----------|------------------|-----------------------|
| `PortfolioStrategyApp` | `vnpy_portfoliostrategy` | Registers the portfolio strategy module with `MainEngine` [docs/community/app/portfolio_strategy.md:19-23](). |
| `PortfolioEngine` | `vnpy_portfoliostrategy.engine` | Orchestrates strategy instances, manages historical data loading, and handles order routing. |
| `StrategyTemplate` | `vnpy_portfoliostrategy.template` | Base class for user strategies defining `on_init()`, `on_start()`, `on_stop()`, and `on_bars()` [docs/community/app/portfolio_strategy.md:120-126](). |
| `PortfolioManagerApp` | `vnpy_portfoliomanager` | Provides real-time P&L tracking, performance accounting, and trade auditing [docs/community/app/portfolio_manager.md:21-25](). |

Sources: [docs/community/app/portfolio_strategy.md:19-23](), [docs/community/app/portfolio_manager.md:21-25]()

---

## Strategy Management and Lifecycle

Strategies in the Portfolio Strategy System follow a strict lifecycle managed through the UI or programmatic APIs, persisted via JSON configuration files [docs/community/app/portfolio_strategy.md:5-97]().

### Strategy Operational Workflow

```mermaid
sequenceDiagram
    participant User as "UserInterface"
    participant PE as "PortfolioEngine"
    participant ST as "StrategyInstance"
    participant DB as "JSONStorage"

    User->>PE: add_strategy(StrategyClass, vt_symbols, settings)
    PE->>DB: Save config to portfolio_strategy_setting.json
    PE->>ST: __init__()
    
    User->>PE: init_strategy(name)
    PE->>ST: on_init()
    ST-->>PE: Load historical bar data
    Note over ST: inited = True
    
    User->>PE: start_strategy(name)
    PE->>ST: on_start()
    Note over ST: trading = True
    
    loop Real-time Bar Push
        PE->>ST: on_bars(bars_dict)
        ST->>PE: buy / sell / short / cover
    end
    
    User->>PE: stop_strategy(name)
    PE->>ST: on_stop()
    PE->>PE: Cancel all active orders
    PE->>DB: Save variables to portfolio_strategy_data.json
    Note over ST: trading = False
```

Sources: [docs/community/app/portfolio_strategy.md:61-143]()

### Configuration and Persistence
- **vt_symbols**: Specified as comma-separated symbols (e.g. `IF2312.CFFEX,IC2312.CFFEX`) [docs/community/app/portfolio_strategy.md:79-82]().
- **Settings File**: Strategy instances and parameters are serialized to `.vntrader/portfolio_strategy_setting.json` [docs/community/app/portfolio_strategy.md:97-98]().
- **State Persistence**: Internal variables and strategy states are cached in `.vntrader/portfolio_strategy_data.json` upon stopping [docs/community/app/portfolio_strategy.md:141-142]().

Sources: [docs/community/app/portfolio_strategy.md:79-98](), [docs/community/app/portfolio_strategy.md:141-142]()

---

## Portfolio Management and Performance Tracking

The `PortfolioManager` module tracks real-time performance across various strategy identifiers using standard futures settlement accounting [docs/community/app/portfolio_manager.md:4-89]().

### P&L Calculation Logic

| Metric | Calculation Formula |
| :--- | :--- |
| **Trading Pnl** | `Position * (Current Price - Yesterday Close) * Contract Size` [docs/community/app/portfolio_manager.md:82]() |
| **Holding Pnl** | `Position Change * (Current Price - Open Price) * Contract Size` [docs/community/app/portfolio_manager.md:84]() |
| **Total Pnl** | `Trading Pnl + Holding Pnl` [docs/community/app/portfolio_manager.md:86]() |
| **Net Pnl** | `Total Pnl - Commissions - Slippage` [docs/community/app/portfolio_manager.md:88]() |

Sources: [docs/community/app/portfolio_manager.md:80-89]()

### Portfolio Reference Architecture

```mermaid
graph LR
    subgraph "OmsEngine"
        ORD["OrderData / TradeData"]
    end

    subgraph "PortfolioManagerEngine"
        PME["PortfolioManagerEngine"]
        CACHE["portfolio_manager_data.json"]
    end

    subgraph "Reference Identifiers"
        REF1["ManualTrading"]
        REF2["CtaStrategy_Name"]
        REF3["PortfolioStrategy_Name"]
        REF4["SpreadTrading_Name"]
    end

    ORD -->|"reference field"| PME
    PME -->|"Categorizes by"| REF1
    PME -->|"Categorizes by"| REF2
    PME -->|"Categorizes by"| REF3
    PME -->|"Categorizes by"| REF4
    PME -.->|"Persistence"| CACHE
```

Every order generated across VeighNa carries a `reference` field that links it directly to a portfolio category inside `PortfolioManager`:
- `ManualTrading`: Manual user executions [docs/community/app/portfolio_manager.md:50]().
- `CtaStrategy_Name`: Single-instrument CTA strategy orders [docs/community/app/portfolio_manager.md:52]().
- `PortfolioStrategy_Name`: Multi-asset portfolio strategy orders [docs/community/app/portfolio_manager.md:62]().
- `SpreadTrading_Name`: Spread arbitrage orders [docs/community/app/portfolio_manager.md:54]().

Sources: [docs/community/app/portfolio_manager.md:46-64](), [docs/community/app/portfolio_manager.md:118-121]()

---

# Page: Options Trading Master

# Options Trading Master

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/option_master.md](docs/community/app/option_master.md)
- [docs/elite/strategy/elite_optionstrategy.md](docs/elite/strategy/elite_optionstrategy.md)

</details>



## Purpose and Scope

The **Options Trading Master** (`vnpy_optionmaster`) is a specialized application module designed for options volatility trading and risk management. Unlike the standard `OptionStrategy` module (`vnpy_optionstrategy`) which focuses on directional or rule-based strategy execution via `StrategyTemplate`, `OptionMaster` provides professional tools for real-time pricing, Greeks monitoring, volatility surface management, and automated delta hedging.

Key functionalities include:
- **Option Pricing & Greeks**: Real-time calculation using Black-76, Black-Scholes, and Binomial Tree models.
- **Volatility Analysis**: Implied volatility (IV) tracking, curve fitting, and 3D surface visualization.
- **Risk Management**: Aggregated portfolio Greeks (Delta, Gamma, Theta, Vega) and scenario analysis (stress testing).
- **Automated Trading**: Electronic Eye for volatility arbitrage and automated Delta hedging.

Sources: [docs/community/app/option_master.md:1-5](), [docs/elite/strategy/elite_optionstrategy.md:1-10]()

---

## Module Architecture

The `OptionMaster` module follows the standard VeighNa application pattern, extending `MainEngine` via `OptionMasterApp` and utilizing `EventEngine` for real-time market data distribution and `OmsEngine` for state tracking.

### System Orchestration

```mermaid
graph TB
    MainEngine["MainEngine"] -->|add_app| OM_Engine["OptionMasterApp"]
    EventEngine["EventEngine"] -->|EVENT_TICK| OM_Engine
    OM_Engine -->|uses| Pricing["PricingEngine"]
    OM_Engine -->|uses| VolEngine["VolatilityEngine"]
    OM_Engine -->|manages| AlgoEngine["ElectronicEyeEngine"]
    
    Pricing -->|calculates| Model["PricingModel"]
    OM_Engine -->|organizes| Chain["OptionChain"]
    Chain -->|aggregatesTo| Portfolio["OptionPortfolio"]
    OmsEngine["OmsEngine"] -->|providesPositions| Portfolio
```

Sources: [docs/community/app/option_master.md:14-24](), [docs/community/app/option_master.md:40-64]()

---

## Core Components and Implementation

### 1. Option Pricing Models
The module supports three primary mathematical models to accommodate different asset classes and exercise styles:

| Model | Application | Asset Types |
| :--- | :--- | :--- |
| **Black-76** | European-style futures options | Stock index options, Commodity options |
| **Black-Scholes** | European-style stock options | ETF options |
| **Binomial Tree** | American-style options | Commodity options with early exercise |

Sources: [docs/community/app/option_master.md:47-52]()

### 2. Volatility Management
The volatility subsystem manages the relationship between market prices and theoretical values:
- **IV Calculation**: Deriving implied volatility from market mid-prices using the Newton-Raphson root-finding method.
- **Curve Fitting**: Utilizing Cubic Spline (trinomial interpolation) to smooth the volatility smile across different strike prices.
- **Volatility Management UI**: Allows manual adjustment of Pricing IV via reset, fitting, or manual offset modifications (`+/- 0.1%`).

Sources: [docs/community/app/option_master.md:209-226]()

### 3. Electronic Eye
The Electronic Eye is an automated arbitrage algorithm that monitors market discrepancies relative to the user-defined pricing volatility curve.

**Execution Logic:**
1. **Theoretical Price**: Calculates `TheoPrice` based on the Pricing IV curve.
2. **Spread Calculation**: Determines the target execution spread as `max(PriceSpread, IV_Spread * Vega)`.
3. **Order Placement**:
   - `TargetBuy = TheoPrice - Spread / 2`
   - `TargetSell = TheoPrice + Spread / 2`
4. **Signal Trigger**: If the market `Ask1` is lower than `TargetBuy`, a buy order is triggered, subject to position limits and risk constraints.

Sources: [docs/community/app/option_master.md:227-266]()

---

## Data Flow: From Market Tick to Greeks UI

The following sequence diagram illustrates how market data flows through the system engine layers to update the risk monitoring components.

```mermaid
sequenceDiagram
    participant G as "BaseGateway"
    participant E as "EventEngine"
    participant OM as "OptionMasterEngine"
    participant P as "PricingEngine"
    participant UI as "GreeksMonitorWidget"

    G->>E: "EVENT_TICK"
    E->>OM: "process_tick_event()"
    OM->>OM: "Update OptionChain Data"
    OM->>P: "calculate_greeks()"
    P-->>OM: "Delta, Gamma, Theta, Vega"
    OM->>OM: "Aggregate Portfolio Risk"
    OM->>E: "EVENT_OPTION_MASTER_GREEKS"
    E->>UI: "on_greeks_update()"
    UI->>UI: "Refresh Table Rows"
```

Sources: [docs/community/app/option_master.md:67-94](), [docs/community/app/option_master.md:107-131]()

---

## Risk Monitoring and Analysis

### Portfolio Greeks
The module aggregates risk across four hierarchical dimensions: **Portfolio**, **Underlying**, **Option Chain** (Maturity), and **Individual Contract**.

| Metric | Definition in Code | Financial Meaning |
| :--- | :--- | :--- |
| **Delta** | `total_delta` | P&L change for a 1% change in underlying price |
| **Gamma** | `total_gamma` | Delta change for a 1% change in underlying price |
| **Theta** | `total_theta` | Daily time decay P&L |
| **Vega** | `total_vega` | P&L change for a 1% change in implied volatility |

Sources: [docs/community/app/option_master.md:120-131]()

### Scenario Analysis (Stress Testing)
The Scenario Analysis tool generates a 3D mesh grid to visualize potential portfolio outcomes under adverse market conditions.
- **Parameters**: Price variation range (e.g., `+/- 10%`), Volatility variation range (e.g., `+/- 15%`), and Time decay days.
- **Output**: 3D surface mapping `(PriceChange, VolChange)` to target risk metrics (`P&L / Delta / Gamma / Theta / Vega`).

Sources: [docs/community/app/option_master.md:183-207]()

---

## Delta Hedging Implementation

The Delta Hedging algorithm maintains the portfolio's directional neutrality automatically.

**Configuration Parameters:**
- **Target Delta**: The desired net delta (typically set to `0` for absolute neutrality).
- **Hedge Range**: The deviation threshold that triggers rebalancing.
- **Frequency**: Timer-based check interval in seconds.
- **Execution**: Utilizes a TWAP (Time Weighted Average Price) execution algorithm to minimize market impact when rebalancing the underlying asset position.

Sources: [docs/community/app/option_master.md:164-182]()

---

## Comparison: OptionMaster vs. OptionStrategy

VeighNa provides two distinct modules for options trading, serving different workflows:

| Feature | OptionMaster (`vnpy_optionmaster`) | OptionStrategy (`vnpy_optionstrategy`) |
| :--- | :--- | :--- |
| **Primary Goal** | Volatility trading & Market making | Directional & Multi-leg custom strategies |
| **Pricing Engine** | Continuous real-time IV / Greeks calculation | User-defined within `StrategyTemplate` |
| **Data Handling** | `OptionChain` manager and surface mapping | `ContractManager` for daily loading |
| **Execution** | Electronic Eye & Delta Hedging apps | Signal-based callbacks (`on_tick`, `on_bar`) |
| **State Management** | Persistent volatility surface & positions | `inited` / `trading` strategy state machine |

Sources: [docs/community/app/option_master.md:1-5](), [docs/elite/strategy/elite_optionstrategy.md:1-10](), [docs/elite/strategy/elite_optionstrategy.md:76-81](), [docs/elite/strategy/elite_optionstrategy.md:220-233]()

---

# Page: Algorithm Trading and Execution

# Algorithm Trading and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/algo_trading.md](docs/community/app/algo_trading.md)
- [docs/community/app/chart_wizard.md](docs/community/app/chart_wizard.md)
- [docs/elite/extension/elite_dingtalk.md](docs/elite/extension/elite_dingtalk.md)
- [docs/elite/extension/elite_feishu.md](docs/elite/extension/elite_feishu.md)

</details>



## Purpose and Scope

The **AlgoTrading** module (`vnpy_algotrading`) is designed for **algorithm execution trading**, providing institutional-grade tools to break down large orders into smaller child orders. This minimizes market impact and reduces transaction costs. The module focuses on the **execution phase** of trading rather than signal generation logic.

**Key Functionalities:**
- Automated order slicing (TWAP, Iceberg).
- Opportunistic price capturing (Sniper, BestLimit).
- Conditional triggers (Stop).
- GUI-based lifecycle management (Start, Pause, Resume, Stop).

Sources: [docs/community/app/algo_trading.md:1-8]()

---

## Module Architecture

The module follows a template-driven design where specific execution logics inherit from a base template, managed by a central engine that interfaces with the VeighNa core.

### Code Entity to System Mapping

The following diagram bridges the natural language concepts of "Algorithms" and "Execution" to their specific code entities within the `vnpy_algotrading` package.

```mermaid
graph TB
    subgraph "VeighNa Core Entities"
        MainEngine["MainEngine"]
        EventEngine["EventEngine"]
    end
    
    subgraph "vnpy_algotrading Entities"
        AlgoTradingApp["AlgoTradingApp"]
        AlgoEngine["AlgoEngine"]
        
        subgraph "Algorithm Implementations"
            TwapAlgo["TwapAlgo"]
            IcebergAlgo["IcebergAlgo"]
            SniperAlgo["SniperAlgo"]
            StopAlgo["StopAlgo"]
            BestLimitAlgo["BestLimitAlgo"]
        end
        
        subgraph "UI Components"
            AlgoManager["AlgoManager"]
        end
    end
    
    MainEngine -->|add_app| AlgoTradingApp
    AlgoTradingApp -->|creates| AlgoEngine
    AlgoEngine -->|manages| TwapAlgo
    AlgoEngine -->|manages| IcebergAlgo
    AlgoEngine -->|manages| SniperAlgo
    
    AlgoManager -->|invokes| AlgoEngine
    AlgoEngine -->|registers handlers| EventEngine
```

Sources: [docs/community/app/algo_trading.md:15-29](), [docs/community/app/algo_trading.md:121-171]()

---

## Execution Workflow

### Data and Command Flow

The execution process involves the `AlgoEngine` receiving market data (Ticks) and routing them to specific algorithm instances, which in turn send orders back through the `MainEngine`.

```mermaid
sequenceDiagram
    title "Algorithm Execution Data and Command Flow"
    participant UI as AlgoManager
    participant AE as AlgoEngine
    participant AL as TwapAlgo
    participant ME as MainEngine
    participant GW as Gateway

    UI->>AE: start_algo(setting)
    AE->>AL: init(setting)
    AE->>ME: subscribe(vt_symbol)
    
    loop Market Data Stream
        GW->>ME: on_tick(tick)
        ME->>AE: EVENT_TICK
        AE->>AL: on_tick(tick)
        
        Note over AL: Logic: Should I trade?
        
        AL->>AE: send_order(req)
        AE->>ME: send_order(req)
        ME->>GW: Order Request
    end

    loop Order Feedback
        GW->>ME: on_trade(trade)
        ME->>AE: EVENT_TRADE
        AE->>AL: on_trade(trade)
        Note over AL: Update traded_volume
    end
```

Sources: [docs/community/app/algo_trading.md:60-71](), [docs/community/app/algo_trading.md:106-112]()

---

## Built-in Execution Algorithms

The module provides five standard algorithms located in `vnpy_algotrading.algos` [docs/community/app/algo_trading.md:121-122](). Users configure these via `vt_symbol`, `direction`, `volume`, and algorithm-specific parameters [docs/community/app/algo_trading.md:46-58]().

### 1. TWAP (Time-Weighted Average Price)
- **Logic**: Distributes a large order evenly over a specified time duration [docs/community/app/algo_trading.md:125-128](). Every `interval`, it checks if the market price is favorable (e.g., for buying, `ask_price_1 <= target_price`) [docs/community/app/algo_trading.md:129]().
- **Parameters**: `time` (total duration), `interval` (seconds between rounds) [docs/community/app/algo_trading.md:55-56]().

### 2. Iceberg
- **Logic**: Hides total order size by showing only a small `display_volume` to the market [docs/community/app/algo_trading.md:135-137](). Checks for cancellation conditions based on the latest Tick before posting new slices [docs/community/app/algo_trading.md:139-141]().

### 3. Sniper
- **Logic**: Aggressively monitors the Tick feed to immediately capture favorable pricing [docs/community/app/algo_trading.md:143-148](). For buying, it triggers when `ask_price_1 <= target_price` [docs/community/app/algo_trading.md:149]().

### 4. Stop (Conditional Order)
- **Logic**: Monitors the latest price to catch breakouts [docs/community/app/algo_trading.md:153-157](). For buying, it sends an order when the latest price exceeds the target price plus a price add buffer [docs/community/app/algo_trading.md:159-160]().

### 5. BestLimit
- **Logic**: Dynamically tracks the best bid/ask queue [docs/community/app/algo_trading.md:163-168](). For buying, it cancels active orders if `bid_price_1 != target_price` and resubmits at the new `bid_price_1` [docs/community/app/algo_trading.md:169]().

Sources: [docs/community/app/algo_trading.md:46-58](), [docs/community/app/algo_trading.md:121-171]()

---

## Operations and Lifecycle

### Algorithm States
Algorithms operate in three primary states:
1. **Running**: Actively monitoring Ticks and sending orders [docs/community/app/algo_trading.md:106]().
2. **Paused**: Suspended execution; state is preserved [docs/community/app/algo_trading.md:83-85]().
3. **Stopped**: Execution is terminated [docs/community/app/algo_trading.md:93-95]().

### Bulk Operations via CSV
For batch processing, users can load multiple algorithms simultaneously via CSV files containing standard field definitions (`Algorithm`, `vt_symbol`, `Direction`, `Price`, `Volume`, `Time`, `Interval`, `Offset`) [docs/community/app/algo_trading.md:72-80]().

### Monitoring
The `AlgoManager` interface divides monitoring into three views:
- **Active Component**: Displays running/paused algorithms [docs/community/app/algo_trading.md:106-108]().
- **Finished Component**: History of completed or stopped algorithms [docs/community/app/algo_trading.md:110-112]().
- **Log Component**: Audit trail of engine initialization and status changes [docs/community/app/algo_trading.md:114-116]().

Sources: [docs/community/app/algo_trading.md:72-116]()

---

## Configuration and Loading

To initialize `vnpy_algotrading`, register `AlgoTradingApp` with the `MainEngine` instance:

| Method | Implementation |
| :--- | :--- |
| **VeighNa Station** | Select `AlgoTrading` in the App Module configuration dialog [docs/community/app/algo_trading.md:11-15]() |
| **Script Loading** | `main_engine.add_app(AlgoTradingApp)` [docs/community/app/algo_trading.md:17-25]() |
| **Custom Algos** | Place custom python scripts in the `algo_trading.algos` directory for auto-discovery [docs/community/app/algo_trading.md:27-29]() |

Sources: [docs/community/app/algo_trading.md:11-29]()

---

# Page: Other Trading Applications

# Other Trading Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/excel_rtd.md](docs/community/app/excel_rtd.md)
- [docs/community/app/paper_account.md](docs/community/app/paper_account.md)
- [docs/community/app/portfolio_manager.md](docs/community/app/portfolio_manager.md)
- [docs/community/app/portfolio_strategy.md](docs/community/app/portfolio_strategy.md)
- [docs/community/app/script_trader.md](docs/community/app/script_trader.md)
- [docs/community/app/web_trader.md](docs/community/app/web_trader.md)

</details>



## Purpose and Scope

This page covers VeighNa's utility and auxiliary trading applications that complement the core strategy engines (`CtaStrategy`, `SpreadTrading`, etc.). These applications provide infrastructure, simulation, script-based execution, web interfaces, and external tool integration:

- **Script Execution**: Custom Python scripts and interactive CLI/Jupyter trading via `ScriptTrader` [docs/community/app/script_trader.md:1-11]()
- **Local Simulation**: Paper trading against real-time market data without live capital using `PaperAccount` [docs/community/app/paper_account.md:1-6]()
- **Web-Based Management**: Browser-based backend and API services via `WebTrader` [docs/community/app/web_trader.md:1-6]()
- **External Spreadsheet Integration**: Real-time streaming into Microsoft Excel via `ExcelRTD` [docs/community/app/excel_rtd.md:1-6]()

---

## ScriptTrader

`ScriptTrader` provides interactive quantitative analysis and programmatic script execution [docs/community/app/script_trader.md:1-5](). Unlike event-driven strategy engines, `ScriptTrader` executes continuous Python scripts or interactive Jupyter notebooks via `ScriptEngine` [docs/community/app/script_trader.md:87-122]().

### Architecture and Code Entity Mapping

The following diagram bridges the natural language description of script execution to the underlying Python classes and functions in `vnpy_scripttrader`.

**Title**: ScriptTrader Architecture to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        App[""ScriptTrader Application UI""]
        Script[""User Strategy Script""]
        CLI[""Jupyter/CLI Environment""]
    end
    
    subgraph "CodeEntitySpace"
        ScriptTraderApp[""vnpy_scripttrader.ScriptTraderApp""]
        ScriptEngine[""vnpy_scripttrader.engine.ScriptEngine""]
        InitCli[""vnpy_scripttrader.init_cli_trading()""]
        RunFunc[""run(engine: ScriptEngine)""]
        ActiveFlag[""ScriptEngine.strategy_active""]
        CoreMethods[""ScriptEngine.subscribe() / get_tick() / send_order()""]
    end
    
    App -->|registers| ScriptTraderApp
    CLI -->|calls| InitCli
    InitCli -->|initializes| ScriptEngine
    ScriptEngine -->|spawns thread executing| RunFunc
    Script -->|defines| RunFunc
    RunFunc -->|checks flag| ActiveFlag
    RunFunc -->|invokes API| CoreMethods
```

**Sources**: [docs/community/app/script_trader.md:12-28](), [docs/community/app/script_trader.md:85-118](), [docs/community/app/script_trader.md:122-137]()

### Implementation Details

Scripts must adhere to a standard template, accepting an instance of `ScriptEngine` [docs/community/app/script_trader.md:85-90](). The engine exposes synchronous and asynchronous wrappers over the underlying `MainEngine` [docs/community/app/script_trader.md:122-137]():

- **Market Data Subscriptions**: `engine.subscribe(vt_symbols)` [docs/community/app/script_trader.md:94-94]()
- **Data Queries**: `engine.get_tick()`, `engine.get_order()`, `engine.get_contract()`, `engine.get_account()`, and `engine.get_position()`, with optional `use_df=True` conversion to `pandas.DataFrame` [docs/community/app/script_trader.md:184-257]()
- **Execution Control**: `engine.strategy_active` governs the running state of the script loop [docs/community/app/script_trader.md:103-118]()

---

## PaperAccount

`PaperAccount` provides a local paper trading environment where incoming order and cancellation requests are intercepted and matched against real-time market ticks without reaching live exchange gateways [docs/community/app/paper_account.md:1-6](), [docs/community/app/paper_account.md:34-35]().

### Simulation Data Flow and Matching Logic

**Title**: PaperAccount Order Matching and Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserOrder[""User/Strategy Order Submission""]
        LiveFeed[""Live Exchange Tick Feed""]
    end
    
    subgraph "CodeEntitySpace"
        PaperApp[""vnpy_paperaccount.PaperAccountApp""]
        GatewayInterception[""Order Interception by PAPER Interface""]
        OnTick[""PaperAccountEngine.on_tick()""]
        MatchLimit[""Limit Order Check: ask_price_1 <= order.price""]
        MatchStop[""Stop Order Check: ask_price_1 >= order.price""]
        TradeDataGen[""Generate TradeData & PositionData""]
    end
    
    UserOrder -->|intercepted by| GatewayInterception
    LiveFeed -->|triggers| OnTick
    GatewayInterception -->|caches order| OnTick
    OnTick -->|evaluates| MatchLimit
    OnTick -->|evaluates| MatchStop
    MatchLimit -->|fills order| TradeDataGen
    MatchStop -->|fills order| TradeDataGen
```

**Sources**: [docs/community/app/paper_account.md:34-35](), [docs/community/app/paper_account.md:84-112]()

### Key Features and Rules
- **Gateway Interception**: Once initialized, all orders are stamped with the `PAPER` interface identifier and isolated from live servers [docs/community/app/paper_account.md:34-35](), [docs/community/app/paper_account.md:67-71]().
- **Price-Match Engine**: Limit orders and stop orders are matched against `ask_price_1` or `bid_price_1` upon receiving tick updates, without simulating queue depth [docs/community/app/paper_account.md:92-97]().
- **State Persistence**: Executed trades update `PositionData`, which is immediately serialized to disk in `.vntrader` to survive restarts [docs/community/app/paper_account.md:101-112]().

---

## WebTrader

`WebTrader` exposes a browser-accessible backend built with `FastAPI`, allowing users to manage trading operations via REST and WebSocket protocols [docs/community/app/web_trader.md:1-9]().

### Distributed RPC Architecture

**Title**: WebTrader Distributed Process Topology

```mermaid
graph TB
    subgraph "Browser / Client"
        Browser[""Browser / External Client""]
    end
    
    subgraph "Web Service Process"
        FastAPI[""FastAPI Application Service""]
        RpcClient[""vnpy.trader.rpc.RpcClient""]
    end
    
    subgraph "Strategy Trading Process"
        RpcServer[""vnpy.trader.rpc.RpcServer""]
        MainEngine[""MainEngine / Trading Core""]
    end
    
    Browser -->|REST API / WebSocket| FastAPI
    FastAPI -->|RPC Request (Req-Rep)| RpcClient
    RpcClient -->|ZeroMQ Transport| RpcServer
    RpcServer -->|Method Call| MainEngine
    MainEngine -->|Pub-Sub Push| RpcServer
    RpcServer -->|ZeroMQ Pub-Sub| RpcClient
    RpcClient -->|Real-time JSON Push| FastAPI
    FastAPI -->|WebSocket Stream| Browser
```

**Sources**: [docs/community/app/web_trader.md:7-31]()

### Interface Endpoints & Authentication
- **Token Generation**: Authenticates via `POST /token` using form data (`username` and `password`) defined in `web_trader_setting.json` [docs/community/app/web_trader.md:65-65](), [docs/community/app/web_trader.md:87-92]().
- **Active Operations**: REST endpoints for market subscription (`POST /tick/{symbol}`), batch queries (`GET /tick`, `GET /contract`, `GET /account`, `GET /position`, `GET /order`, `GET /trade`), order placement (`POST /order`), and cancellation (`DELETE /order/{id}`) [docs/community/app/web_trader.md:97-160]().
- **Passive Streaming**: WebSocket connection at `/ws/?token={token}` for real-time push of tick and order updates [docs/community/app/web_trader.md:165-181]().

---

## ExcelRTD

`ExcelRTD` integrates VeighNa with Microsoft Excel using the Real-Time Data (RTD) protocol powered by the `PyXLL` commercial package [docs/community/app/excel_rtd.md:1-6]().

### Implementation and Data Flow
- **PyXLL Integration**: Requires installing `pyxll` and registering `vnpy_rtd.py` inside the PyXLL user directory [docs/community/app/excel_rtd.md:8-39]().
- **Excel Function Signature**: Users retrieve live data within cells using `=rtd_tick_data("vt_symbol", "field")` [docs/community/app/excel_rtd.md:80-88]().
- **Data Flow**: `EventEngine` dispatches tick updates to `ExcelRtdApp`, which pushes changes through the PyXLL RTD server into open Excel worksheets [docs/community/app/excel_rtd.md:78-93]().

**Sources**: [docs/community/app/excel_rtd.md:1-93](), [docs/community/app/web_trader.md:1-186]()

---

# Page: Backtesting and Analysis

# Backtesting and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cta_backtesting/backtesting_demo.ipynb](examples/cta_backtesting/backtesting_demo.ipynb)
- [examples/cta_backtesting/portfolio_backtesting.ipynb](examples/cta_backtesting/portfolio_backtesting.ipynb)
- [examples/notebook_trading/demo_notebook.ipynb](examples/notebook_trading/demo_notebook.ipynb)
- [examples/portfolio_backtesting/backtesting_demo.ipynb](examples/portfolio_backtesting/backtesting_demo.ipynb)
- [examples/spread_backtesting/backtesting.ipynb](examples/spread_backtesting/backtesting.ipynb)
- [vnpy/trader/database.py](vnpy/trader/database.py)
- [vnpy/trader/datafeed.py](vnpy/trader/datafeed.py)
- [vnpy/trader/optimize.py](vnpy/trader/optimize.py)
- [vnpy/trader/setting.py](vnpy/trader/setting.py)

</details>



## Purpose and Scope

This document introduces VeighNa's backtesting framework, which enables validation of trading strategies against historical market data before deploying them in live trading. The backtesting system simulates order execution, position management, and performance calculation to evaluate strategy effectiveness.

This page provides an overview of the backtesting architecture and workflow. For detailed information on specific topics, see the child pages:
- [Backtesting Engine Overview](#5.1) — Explain `BacktestingEngine` architecture, data loading, order matching, and result calculation.
- [CTA Strategy Backtesting](#5.2) — Step-by-step guide for backtesting CTA strategies with notebook examples and configuration.
- [Spread and Portfolio Backtesting](#5.3) — Document backtesting for spread trading and multi-asset portfolio strategies.
- [Optimization Framework](#5.4) — Explain `OptimizationSetting`, brute-force multiprocessing search, and DEAP genetic algorithm optimization.
- [Performance Metrics and Visualization](#5.5) — Document performance statistics, factor performance tear sheets (IC, quantiles, alpha/beta), and Plotly visualizations.
- [Charting System](#5.6) — Explain `ChartWidget`, `BarManager`, `ChartItem` rendering and real-time K-line visualization.

---

## Backtesting Architecture Overview

VeighNa provides specialized backtesting engines for different trading applications. Each engine simulates the complete trading lifecycle including data replay, order execution with slippage and commissions, position tracking, and performance calculation.

### Backtesting Engine Types

```mermaid
graph TB
    subgraph "Backtesting Framework"
        Base["Base Backtesting Engine<br/>Common functionality"]
    end
    
    subgraph "Strategy-Specific Engines"
        CTA["BacktestingEngine<br/>vnpy_ctastrategy.backtesting<br/>Single instrument strategies"]
        Spread["BacktestingEngine<br/>vnpy_spreadtrading.backtesting<br/>Synthetic spread instruments"]
        Portfolio["BacktestingEngine<br/>vnpy_portfoliostrategy.backtesting<br/>Multi-asset strategies"]
    end
    
    subgraph "Core Components"
        DataLoader["Data Loading<br/>load_data()"]
        Simulator["Execution Simulator<br/>run_backtesting()"]
        Calculator["Result Calculator<br/>calculate_result()"]
        Statistics["Statistics Engine<br/>calculate_statistics()"]
        Visualizer["Chart Generator<br/>show_chart()"]
    end
    
    subgraph "Optimization"
        OptSetting["OptimizationSetting<br/>vnpy.trader.optimize"]
        GA["Genetic Algorithm<br/>run_ga_optimization()"]
        BF["Brute Force<br/>run_bf_optimization()"]
    end
    
    Base --> CTA
    Base --> Spread
    Base --> Portfolio
    
    CTA --> DataLoader
    CTA --> Simulator
    CTA --> Calculator
    CTA --> Statistics
    CTA --> Visualizer
    
    CTA --> OptSetting
    OptSetting --> GA
    OptSetting --> BF
```

**Sources:** [examples/cta_backtesting/portfolio_backtesting.ipynb:22-45](), [examples/spread_backtesting/backtesting.ipynb:43-56](), [examples/portfolio_backtesting/backtesting_demo.ipynb:24-53]()

---

## Core Workflow

The backtesting process follows a standardized workflow across all engine types:

### Standard Backtesting Sequence

```mermaid
sequenceDiagram
    participant User as "User/Notebook"
    participant Engine as "BacktestingEngine"
    participant DB as "vnpy.trader.database"
    participant Strategy as "Strategy Instance"
    participant Calc as "Calculator/Statistics"
    participant Viz as "Plotly Visualizer"
    
    Note over User,Engine: 1. Engine Setup
    User->>Engine: Create BacktestingEngine()
    User->>Engine: set_parameters(...)
    User->>Engine: add_strategy(StrategyClass, settings)
    
    Note over Engine,DB: 2. Data Loading
    User->>Engine: load_data()
    Engine->>DB: get_database().load_bar_data()
    DB-->>Engine: Return BarData records
    
    Note over Engine,Strategy: 3. Simulation Execution
    User->>Engine: run_backtesting()
    Engine->>Strategy: on_bar(bar) callback
    Strategy->>Engine: buy() / sell() / short() / cover()
    Engine->>Engine: Simulate order execution
    
    Note over Engine,Calc: 4. Result Analysis
    User->>Engine: calculate_result()
    Engine->>Calc: Process daily P&L
    
    User->>Engine: calculate_statistics()
    Engine->>Calc: Compute Sharpe, Drawdown, etc.
    
    Note over Engine,Viz: 5. Visualization
    User->>Engine: show_chart()
    Engine->>Viz: Generate interactive charts
```

**Sources:** [vnpy/trader/database.py:76-87](), [examples/cta_backtesting/portfolio_backtesting.ipynb:22-45](), [examples/spread_backtesting/backtesting.ipynb:66-71]()

---

## Configuration Parameters

All backtesting engines accept a common set of parameters via their parameter setting interface (e.g., `set_parameters()`):

| Parameter | Type | Description |
|-----------|------|-------------|
| `vt_symbol` / `vt_symbols` | str / list[str] | Trading symbol(s) in VeighNa format (e.g., `"IF88.CFFEX"`) |
| `interval` | str / Interval | Bar timeframe: `"1m"`, `"1h"`, `"d"`, etc. |
| `start` | datetime | Backtest start date |
| `end` | datetime | Backtest end date |
| `rate` | float / dict | Commission rate(s) (e.g., `0.3/10000` for `0.003%`) |
| `slippage` | float / dict | Price slippage per trade per instrument |
| `size` | int / dict | Contract size / multiplier |
| `pricetick` | float / dict | Minimum price increment |
| `capital` | float | Initial account balance |

**Sources:** [examples/cta_backtesting/portfolio_backtesting.ipynb:24-34](), [examples/portfolio_backtesting/backtesting_demo.ipynb:25-47]()

---

## Optimization Framework

VeighNa provides a unified parameter optimization framework via the `OptimizationSetting` class [vnpy/trader/optimize.py:32-96](). This allows systematic parameter search using either brute-force multiprocessing (`run_bf_optimization`) [vnpy/trader/optimize.py:116-147]() or DEAP-based genetic algorithms (`run_ga_optimization`) [vnpy/trader/optimize.py:150-200]().

### Optimization Components

```mermaid
graph LR
    subgraph "vnpy.trader.optimize"
        OptSetting["OptimizationSetting<br/>add_parameter()<br/>set_target()"]
        BF["run_bf_optimization()<br/>ProcessPoolExecutor"]
        GA["run_ga_optimization()<br/>DEAP library integration"]
    end
    
    OptSetting --> BF
    OptSetting --> GA
```

**Example optimization usage:**
```python
setting = OptimizationSetting()
setting.set_target("sharpe_ratio")
setting.add_parameter("boll_window", 10, 30, 1)
setting.add_parameter("boll_dev", 1, 3, 1)

# Run exhaustive search
results = run_bf_optimization(evaluate_func, setting, key_func)
```

**Sources:** [vnpy/trader/optimize.py:32-96](), [vnpy/trader/optimize.py:116-147](), [vnpy/trader/optimize.py:150-200]()

---

## Data Management

Backtesting relies on the `BaseDatabase` interface [vnpy/trader/database.py:56-138]() to load historical bar and tick records. The system automatically identifies and initializes the configured database driver (e.g., SQLite via `vnpy_sqlite`) using `get_database()` [vnpy/trader/database.py:143-165]() based on global settings `SETTINGS` [vnpy/trader/setting.py:11-38](). Remote data retrieval is supported via the `BaseDatafeed` interface [vnpy/trader/datafeed.py:14-39]().

| Component | File Path | Role |
|-----------|-----------|------|
| `get_database` | [vnpy/trader/database.py:143-165]() | Factory function to initialize the configured DB driver |
| `BaseDatabase` | [vnpy/trader/database.py:56-138]() | Abstract interface for saving/loading Bar and Tick data |
| `BarOverview` | [vnpy/trader/database.py:30-41]() | Metadata about available historical bar data ranges |
| `BaseDatafeed` | [vnpy/trader/datafeed.py:14-39]() | Interface for downloading data from remote datafeed services |

**Sources:** [vnpy/trader/database.py:56-165](), [vnpy/trader/setting.py:11-38](), [vnpy/trader/datafeed.py:14-39]()

---

## Performance Metrics

The performance calculator evaluates backtest results by computing key quantitative indicators:

- **Returns**: Total Return, Annualized Return, Daily Average P&L.
- **Risk**: Max Drawdown, Percentage Max Drawdown, Sharpe Ratio, Volatility.
- **Activity**: Total Trades, Win Rate, Profit/Loss Ratio, Turnover.

**Sources:** [examples/cta_backtesting/portfolio_backtesting.ipynb:134-160]()

---

# Page: Backtesting Engine Overview

# Backtesting Engine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/cta_backtester.md](docs/community/app/cta_backtester.md)
- [vnpy/alpha/dataset/template.py](vnpy/alpha/dataset/template.py)
- [vnpy/alpha/model/models/mlp_model.py](vnpy/alpha/model/models/mlp_model.py)
- [vnpy/alpha/strategy/backtesting.py](vnpy/alpha/strategy/backtesting.py)

</details>



## Purpose and Scope

This document provides a technical overview of VeighNa's backtesting engine architecture, which enables historical simulation of trading strategies for performance evaluation and parameter optimization. The backtesting system supports multiple strategy types through specialized engine implementations while maintaining a consistent API for data loading, order matching, and result calculation.

**Scope of this document:**
- Architecture and design patterns of backtesting engines
- Data loading mechanisms from databases and datafeeds
- Order matching logic and PnL calculation
- Parameter optimization framework (Brute Force and Genetic Algorithms)
- Links to specialized backtesting implementations

**Related documentation:**
- For CTA-specific backtesting procedures, see [CTA Strategy Backtesting](#5.2)
- For spread and portfolio backtesting configurations, see [Spread and Portfolio Backtesting](#5.3)
- For parameter optimization techniques, see [Optimization Framework](#5.4)
- For performance metrics and visualization, see [Performance Metrics and Visualization](#5.5)

Sources: [vnpy/alpha/strategy/backtesting.py:26-214]()

## Backtesting Engine Architecture

VeighNa implements **multiple specialized backtesting engines** rather than a single monolithic engine. While the engines are located in their respective application modules (e.g., `vnpy_ctastrategy`, `vnpy/alpha/strategy/backtesting.py`), they share a common architectural pattern for interacting with core trading objects and data services.

| Engine Type | Module | Purpose | Key Features |
|------------|---------|---------|--------------|
| CTA Backtesting | `vnpy_ctastrategy.backtesting` | Single-asset trend-following strategies | Bar-based simulation, technical indicators |
| Portfolio Backtesting | `vnpy_portfoliostrategy.backtesting` | Multi-asset portfolio strategies | Multi-symbol support, per-asset parameters |
| Alpha Backtesting | `vnpy.alpha.strategy.backtesting` | Multi-asset alpha factor strategies | Polars-based dataset handling, vwap/open fill modes |

### Code Entity Relationship Diagram

The following diagram bridges the natural language concepts of backtesting to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Data Acquisition Layer"
        BaseDB["BaseDatabase [vnpy/trader/database.py:52-134]"]
        BaseDF["BaseDatafeed [vnpy/trader/datafeed.py:10-34]"]
        GetDB["get_database() [vnpy/trader/database.py:139-159]"]
        GetDF["get_datafeed() [vnpy/trader/datafeed.py:39-68]"]
    end

    subgraph "Engine Core [vnpy/alpha/strategy/backtesting.py]"
        BT["BacktestingEngine [vnpy/alpha/strategy/backtesting.py:26]"]
        BT_Load["load_data() [vnpy/alpha/strategy/backtesting.py:131-170]"]
        BT_Run["run_backtesting() [vnpy/alpha/strategy/backtesting.py:171-191]"]
        BT_Calc["calculate_result() [vnpy/alpha/strategy/backtesting.py:192-214]"]
    end

    subgraph "Optimization Layer [vnpy/trader/optimize.py]"
        OptSet["OptimizationSetting [vnpy/trader/optimize.py:26-81]"]
        BF["run_bf_optimization() [vnpy/trader/optimize.py:99-129]"]
        GA["run_ga_optimization() [vnpy/trader/optimize.py:132-225]"]
    end

    GetDB --> BT_Load
    GetDF --> BT_Load
    BT_Load --> BT_Run
    BT_Run --> BT_Calc
    OptSet --> BF
    OptSet --> GA
    BF --> BT_Run
    GA --> BT_Run
```

Sources: [vnpy/trader/database.py:52-159](), [vnpy/trader/datafeed.py:10-68](), [vnpy/trader/optimize.py:26-225](), [vnpy/alpha/strategy/backtesting.py:26-214]()

## Backtesting Workflow and Lifecycle

All backtesting engines follow a **five-phase lifecycle** from configuration to analysis.

```mermaid
stateDiagram-v2
    [*] --> Configuration
    
    Configuration --> DataLoading: load_data()
    note right of Configuration
        • set_parameters()
        • add_strategy()
        • Define vt_symbol, start, end
    end note
    
    DataLoading --> Execution: run_backtesting()
    note right of DataLoading
        • get_database() calls
        • load_bar_data() calls
    end note
    
    Execution --> Analysis: calculate_result()
    note right of Execution
        • Match OrderData
        • Generate TradeData
    end note
    
    Analysis --> Visualization: calculate_statistics()
    note right of Analysis
        • Sharpe Ratio
        • Max Drawdown
    end note
    
    Visualization --> [*]: show_chart()
    
    Configuration --> Optimization: OptimizationSetting
    Optimization --> Configuration: Next parameter set
```

### Phase 1: Configuration
The engine is initialized with market parameters (slippage, commission rate, contract size) and strategy code.

```python
engine = BacktestingEngine(lab)
engine.set_parameters(
    vt_symbols=["IF888.CFFEX"],
    interval=Interval.MINUTE,
    start=datetime(2019, 1, 1),
    end=datetime(2019, 4, 30),
    capital=1_000_000,
    fill_price="open"
)
engine.add_strategy(AtrRsiStrategy, {}, signal_df)
```

### Phase 2: Data Loading
The engine utilizes `get_database()` [vnpy/trader/database.py:139-159]() to retrieve the configured database driver and calls `load_bar_data()` to fetch historical `BarData` into memory [vnpy/alpha/strategy/backtesting.py:131-170]().

### Phase 3: Execution (Matching Engine)
During `run_backtesting()` [vnpy/alpha/strategy/backtesting.py:171-191](), the engine iterates through chronological timestamps (`dts`), invoking `new_bars()` to update bar feeds, match pending limit/stop orders against OHLC or VWAP prices, and execute strategy callbacks.

### Phase 4 & 5: Results and Analysis
`calculate_result()` [vnpy/alpha/strategy/backtesting.py:192-214]() processes the generated `TradeData` [vnpy/trader/object.py]() to compute daily mark-to-market PnL and cash flows.

Sources: [vnpy/trader/database.py:139-159](), [vnpy/alpha/strategy/backtesting.py:76-214]()

## Parameter Optimization Framework

The `vnpy.trader.optimize` module provides a standardized way to search for optimal strategy parameters.

### Optimization Components

| Class/Function | Role | Location |
| :--- | :--- | :--- |
| `OptimizationSetting` | Defines parameter ranges (start, end, step) and the target metric. | [vnpy/trader/optimize.py:26-81]() |
| `run_bf_optimization` | **Brute Force**: Evaluates every possible combination using `ProcessPoolExecutor`. | [vnpy/trader/optimize.py:99-129]() |
| `run_ga_optimization` | **Genetic Algorithm**: Uses the `deap` library for evolutionary search (crossover, mutation). | [vnpy/trader/optimize.py:132-225]() |

### Optimization Logic Flow

```mermaid
graph LR
    User["User"] --> Set["OptimizationSetting [vnpy/trader/optimize.py:26]"]
    Set --> Add["add_parameter() [vnpy/trader/optimize.py:36]"]
    Add --> Target["set_target() [vnpy/trader/optimize.py:65]"]
    
    Target --> Algo{"Algorithm Selection"}
    
    Algo --> BF["run_bf_optimization() [vnpy/trader/optimize.py:99]"]
    Algo --> GA["run_ga_optimization() [vnpy/trader/optimize.py:132]"]
    
    BF --> Pool["ProcessPoolExecutor [vnpy/trader/optimize.py:114]"]
    GA --> Pool
    
    Pool --> Eval["evaluate_func (Backtest Run)"]
    Eval --> Results["Sorted Result List"]
```

Sources: [vnpy/trader/optimize.py:26-225]()

## Global Settings and Data Infrastructure

The backtesting engine relies on global settings and database drivers for its data pipeline.

- **Database Configuration**: `database.name`, `database.database`, and `database.timezone` determine where historical data is pulled from [vnpy/trader/setting.py:31-37]().
- **Timezone Handling**: The `convert_tz` utility ensures `datetime` objects match the database timezone [vnpy/trader/database.py:14-22]().
- **Datafeed**: If local data is missing, the engine can interact with `BaseDatafeed` [vnpy/trader/datafeed.py:10-34]() implementations to fetch remote history.

Sources: [vnpy/trader/setting.py:31-37](), [vnpy/trader/database.py:14-22](), [vnpy/trader/datafeed.py:10-34]()

---

# Page: CTA Strategy Backtesting

# CTA Strategy Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/cta_backtester.md](docs/community/app/cta_backtester.md)
- [examples/cta_backtesting/backtesting_demo.ipynb](examples/cta_backtesting/backtesting_demo.ipynb)
- [examples/cta_backtesting/portfolio_backtesting.ipynb](examples/cta_backtesting/portfolio_backtesting.ipynb)
- [examples/notebook_trading/demo_notebook.ipynb](examples/notebook_trading/demo_notebook.ipynb)
- [examples/portfolio_backtesting/backtesting_demo.ipynb](examples/portfolio_backtesting/backtesting_demo.ipynb)
- [examples/spread_backtesting/backtesting.ipynb](examples/spread_backtesting/backtesting.ipynb)

</details>



## Purpose and Scope

This page documents the **CTA Backtesting Engine** (`BacktestingEngine`), which is used to validate single-instrument CTA (Commodity Trading Advisor) strategies against historical data. The engine simulates strategy execution with realistic trading conditions including commission, slippage, and position management.

**Related Pages:**
- For live CTA strategy trading, see [CTA Strategy Engine](4.1)
- For backtesting spread trading or multi-asset portfolio strategies, see [Spread and Portfolio Backtesting](5.3)
- For parameter optimization of strategies, see [Optimization Framework](5.4)
- For detailed performance analysis and visualization, see [Performance Metrics and Visualization](5.5)

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:22-34](), [docs/community/app/cta_backtester.md:3-6]()

## Overview

The `BacktestingEngine` provides a bar-based backtesting environment for CTA strategies. It replays historical OHLCV data through a strategy's `on_bar()` callback, simulates order execution with configurable slippage and commission, and calculates comprehensive performance metrics.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Data Replay** | Sequentially feeds historical bars to strategy logic |
| **Order Simulation** | Executes orders at next bar's open with configurable slippage |
| **Position Tracking** | Maintains long/short positions with accurate P&L calculation |
| **Cost Modeling** | Applies commission rates and bid-ask slippage |
| **Daily Settlement** | Calculates mark-to-market P&L at day boundaries |
| **Performance Metrics** | Generates Sharpe ratio, max drawdown, win rate, etc. |
| **Visual Output** | Produces equity curve, drawdown, and P&L distribution charts |

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:22-34](), [docs/community/app/cta_backtester.md:3-6]()

## BacktestingEngine Architecture

The following diagram bridges the high-level concepts to the specific code entities used in the `vnpy_ctastrategy` module.

**Code Entity Mapping**
```mermaid
classDiagram
    class BacktestingEngine {
        +datetime start
        +datetime end
        +float rate
        +float slippage
        +int size
        +float pricetick
        +float capital
        +str vt_symbol
        +Interval interval
        
        +set_parameters()
        +add_strategy()
        +load_data()
        +run_backtesting()
        +calculate_result()
        +calculate_statistics()
        +show_chart()
    }
    
    class CtaTemplate {
        <<strategy>>
        +on_init()
        +on_start()
        +on_bar()
        +buy()
        +sell()
        +short()
        +cover()
    }
    
    class BarData {
        +str symbol
        +Exchange exchange
        +datetime datetime
        +float open_price
        +float high_price
        +float low_price
        +float close_price
        +float volume
    }
    
    class TradeData {
        +str vt_orderid
        +str vt_tradeid
        +Direction direction
        +Offset offset
        +float price
        +float volume
        +datetime datetime
    }
    
    BacktestingEngine --> CtaTemplate : "instantiates"
    BacktestingEngine --> BarData : "loads & replays"
    BacktestingEngine --> TradeData : "generates"
    CtaTemplate --> BacktestingEngine : "calls buy/sell/short/cover"
```

**Key Components:**

- **BacktestingEngine**: Core simulation engine defined in `vnpy_ctastrategy.backtesting` that orchestrates the entire backtest. [examples/cta_backtesting/backtesting_demo.ipynb:12-12]()
- **CtaTemplate**: Base class for strategies that receive bar data and generate trading signals.
- **BarData**: Historical OHLCV bars loaded from the database.
- **TradeData**: Simulated trade executions with accurate timestamps and prices.

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:9-14](), [examples/cta_backtesting/backtesting_demo.ipynb:22-34]()

## Backtesting Workflow

The interaction between the user, the engine, and the strategy follows a strict sequential flow to ensure data integrity.

**System Interaction Flow**
```mermaid
sequenceDiagram
    participant User
    participant BacktestingEngine
    participant Database
    participant Strategy as "CtaTemplate Strategy"
    participant Calculator as "Statistics Calculator"
    participant Visualizer as "Plotly Charts"
    
    User->>BacktestingEngine: set_parameters(vt_symbol, interval, start, end, rate, slippage, size, pricetick, capital)
    User->>BacktestingEngine: add_strategy(StrategyClass, settings)
    
    BacktestingEngine->>Database: load_bar(vt_symbol, interval, start, end)
    Database-->>BacktestingEngine: List[BarData]
    Note over BacktestingEngine: "历史数据加载完成"
    
    BacktestingEngine->>Strategy: on_init()
    Strategy-->>BacktestingEngine: initialization complete
    Note over BacktestingEngine: "策略初始化完成"
    
    BacktestingEngine->>Strategy: on_start()
    
    loop For each historical bar
        BacktestingEngine->>Strategy: on_bar(bar)
        Strategy->>BacktestingEngine: buy() / sell() / short() / cover()
        BacktestingEngine->>BacktestingEngine: execute_order(next_bar.open ± slippage)
        BacktestingEngine->>BacktestingEngine: update_position()
        BacktestingEngine->>BacktestingEngine: calculate_pnl()
    end
    
    Note over BacktestingEngine: "历史数据回放结束"
    
    BacktestingEngine->>Calculator: calculate_result()
    Note over BacktestingEngine: "开始计算逐日盯市盈亏"
    
    BacktestingEngine->>Calculator: calculate_statistics()
    Calculator-->>BacktestingEngine: Statistics dict
    
    User->>BacktestingEngine: show_chart()
    BacktestingEngine->>Visualizer: generate_plotly_charts()
```

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:48-105](), [docs/community/app/cta_backtester.md:89-125]()

## Parameter Configuration

### Core Parameters

The `set_parameters()` method configures the backtesting environment. All parameters must be set before calling `add_strategy()`. [examples/cta_backtesting/backtesting_demo.ipynb:23-33]()

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| **vt_symbol** | str | VeighNa format symbol (symbol.exchange) | `"IF888.CFFEX"` |
| **interval** | str | Bar interval (1m, 1h, d, w, tick) | `"1m"` |
| **start** | datetime | Backtest start date (inclusive) | `datetime(2019, 1, 1)` |
| **end** | datetime | Backtest end date (inclusive) | `datetime(2019, 4, 30)` |
| **rate** | float | Commission rate per side (ratio of turnover) | `0.3/10000` |
| **slippage** | float | Slippage per side (in price units) | `0.2` |
| **size** | int | Contract multiplier | `300` |
| **pricetick** | float | Minimum price movement | `0.2` |
| **capital** | float | Starting capital | `1_000_000` |

### Trading Cost Calculation

**Cost Components:**

1. **Slippage**: Applied to each trade's fill price. [docs/community/app/cta_backtester.md:99-99]()
   - Buy orders: filled at `(limit_price + slippage)`
   - Sell/short/cover orders: filled at `(limit_price - slippage)`

2. **Commission**: Calculated as percentage of trade turnover. [docs/community/app/cta_backtester.md:100-100]()
   - Formula: `commission = price × volume × size × rate`
   - Applied to both opening and closing trades.

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:22-34](), [docs/community/app/cta_backtester.md:98-106]()

## Historical Data Loading

The `BacktestingEngine` automatically loads historical bar data from the configured database backend when `run_backtesting()` is called. [docs/community/app/cta_backtester.md:49-51]()

**Data Source Logic**
```mermaid
graph TB
    BE["BacktestingEngine"] --> |"vt_symbol, interval, start, end"| DB["BaseDatabase Implementation"]
    DB --> SQL["SQLite/MySQL/PostgreSQL"]
    DB --> TSDB["TDengine/DolphinDB"]
    DB --> MONGO["MongoDB"]
    
    SQL --> BAR["List[BarData]"]
    TSDB --> BAR
    MONGO --> BAR
    
    BAR --> REPLAY["Sequential Bar Replay"]
```

**Data Loading Process:**
1. Engine constructs query from `vt_symbol`, `interval`, `start`, and `end` parameters.
2. Database returns list of `BarData` objects sorted by datetime.
3. Engine outputs progress: `"历史数据加载完成，数据量：18960"`. [examples/cta_backtesting/backtesting_demo.ipynb:60-60]()

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:48-60](), [docs/community/app/cta_backtester.md:76-87]()

## Adding Strategies

Strategies must be added to the engine using `add_strategy()`. [examples/cta_backtesting/backtesting_demo.ipynb:34-34]()

```python
from vnpy_ctastrategy.backtesting import BacktestingEngine
from vnpy_ctastrategy.strategies.atr_rsi_strategy import AtrRsiStrategy

engine = BacktestingEngine()
engine.set_parameters(...)

# Add strategy with parameter overrides
engine.add_strategy(
    strategy_class=AtrRsiStrategy,
    setting={"atr_length": 22}
)
```

**Strategy Requirements:**
- Must inherit from `CtaTemplate`.
- Must implement `on_bar(bar: BarData)` callback.
- Strategy state is initialized via `on_init()` before backtesting begins. [examples/cta_backtesting/backtesting_demo.ipynb:61-61]()

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:12-14](), [examples/cta_backtesting/backtesting_demo.ipynb:34-34]()

## Running Simulations

The engine processes strategy orders using a **next-bar-open execution model**.

1. **Strategy Logic**: Strategy generates signal on bar N by calling `buy()`, `sell()`, etc.
2. **Order Queuing**: Order is queued for execution.
3. **Simulation**: On bar N+1, the order is filled at `bar.open_price ± slippage`. [docs/community/app/cta_backtester.md:202-204]()
4. **Update**: Position and P&L are updated based on the fill.

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:62-73](), [docs/community/app/cta_backtester.md:202-204]()

## Backtesting Results

### Performance Statistics

After completing the backtest, `calculate_statistics()` computes comprehensive performance metrics:

| Metric | Description |
|--------|-------------|
| **Total Return** | Total profit/loss percentage over starting capital. |
| **Annual Return** | Projected yearly return based on backtest duration. |
| **Max Drawdown** | Largest peak-to-trough decline in account balance. |
| **Sharpe Ratio** | Risk-adjusted return metric. |
| **Win Rate** | Percentage of profitable trading days. |

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:77-105](), [docs/community/app/cta_backtester.md:155-187]()

### Visualization

The `show_chart()` method produces four interactive charts:
1. **Account Balance**: Cumulative account balance over time. [docs/community/app/cta_backtester.md:133-133]()
2. **Net Drawdown**: Distance from peak equity. [docs/community/app/cta_backtester.md:137-137]()
3. **Daily P&L**: Bar chart of daily net profit/loss. [docs/community/app/cta_backtester.md:141-141]()
4. **P&L Distribution**: Histogram showing frequency of daily returns. [docs/community/app/cta_backtester.md:145-145]()

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:109-118](), [docs/community/app/cta_backtester.md:129-145]()

## Complete Usage Example

```python
from datetime import datetime
from vnpy_ctastrategy.backtesting import BacktestingEngine
from vnpy_ctastrategy.strategies.atr_rsi_strategy import AtrRsiStrategy

# 1. Initialize engine
engine = BacktestingEngine()

# 2. Configure parameters
engine.set_parameters(
    vt_symbol="IF888.CFFEX",
    interval="1m",
    start=datetime(2019, 1, 1),
    end=datetime(2019, 4, 30),
    rate=0.3/10000,
    slippage=0.2,
    size=300,
    pricetick=0.2,
    capital=1_000_000,
)

# 3. Add strategy
engine.add_strategy(AtrRsiStrategy, {})

# 4. Run backtest and analyze
engine.run_backtesting()
engine.calculate_result()
engine.calculate_statistics()
engine.show_chart()
```

Sources: [examples/cta_backtesting/backtesting_demo.ipynb:1-106]()

---

# Page: Spread and Portfolio Backtesting

# Spread and Portfolio Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/spread_trading.md](docs/community/app/spread_trading.md)
- [examples/cta_backtesting/backtesting_demo.ipynb](examples/cta_backtesting/backtesting_demo.ipynb)
- [examples/cta_backtesting/portfolio_backtesting.ipynb](examples/cta_backtesting/portfolio_backtesting.ipynb)
- [examples/notebook_trading/demo_notebook.ipynb](examples/notebook_trading/demo_notebook.ipynb)
- [examples/portfolio_backtesting/backtesting_demo.ipynb](examples/portfolio_backtesting/backtesting_demo.ipynb)
- [examples/spread_backtesting/backtesting.ipynb](examples/spread_backtesting/backtesting.ipynb)

</details>



This document covers the specialized backtesting engines for spread trading strategies (which operate on synthetic instruments composed of multiple legs) and portfolio strategies (which manage multiple independent symbols simultaneously). These backtesting systems extend the core CTA backtesting framework to support more complex trading scenarios involving multiple instruments.

For single-instrument CTA strategy backtesting, see [Backtesting Engine Overview](#5.1). For parameter optimization across all backtesting engines, see [Optimization Framework](#5.4). For general performance analysis and charting, see [Performance Metrics and Visualization](#5.5).

## Overview of Specialized Backtesting Engines

VeighNa provides two distinct backtesting engines for multi-instrument strategies, each addressing different trading paradigms:

**Spread Backtesting** (`vnpy_spreadtrading.backtesting.BacktestingEngine`) is designed for strategies that trade synthetic instruments (spreads) composed of multiple legs with defined mathematical relationships. The spread is treated as a single tradable instrument with calculated prices based on leg prices.

**Portfolio Backtesting** (`vnpy_portfoliostrategy.BacktestingEngine`) is designed for strategies that manage multiple independent symbols simultaneously, where each symbol maintains its own positions, parameters, and trading logic without synthetic price calculations.

### Code Entity Association

The following diagram maps the logical backtesting concepts to the specific classes and configurations used in the codebase.

Title: "Backtesting Engine Architecture and Configuration"
```mermaid
graph TB
    subgraph "Spread Backtesting Space"
        SBE["BacktestingEngine<br/>(vnpy_spreadtrading.backtesting)"]
        SD["SpreadData<br/>(vnpy_spreadtrading.base)"]
        LD["LegData<br/>(vnpy_spreadtrading.base)"]
        SSTRAT["StatisticalArbitrageStrategy<br/>(vnpy_spreadtrading.strategies)"]
        
        SBE --> SD
        SD --> LD
        SBE --> SSTRAT
    end
    
    subgraph "Portfolio Backtesting Space"
        PBE["BacktestingEngine<br/>(vnpy_portfoliostrategy)"]
        PSTRAT["PairTradingStrategy<br/>(vnpy_portfoliostrategy.strategies)"]
        PBAR["on_bars(bars: Dict[str, BarData])"]
        
        PBE --> PSTRAT
        PSTRAT --> PBAR
    end
    
    subgraph "Shared Utility Space"
        OPT["OptimizationSetting<br/>(vnpy.trader.optimize)"]
        INTERVAL["Interval<br/>(vnpy.trader.constant)"]
    end
    
    SBE --> OPT
    PBE --> OPT
    SBE --> INTERVAL
    PBE --> INTERVAL
```
Sources: [examples/spread_backtesting/backtesting.ipynb:9-15](), [examples/portfolio_backtesting/backtesting_demo.ipynb:9-15]()

## Spread Backtesting

Spread backtesting enables testing strategies that trade synthetic instruments created from multiple underlying contracts. The spread price is calculated using a mathematical formula applied to the leg prices.

### SpreadData Configuration

`SpreadData` defines a synthetic trading instrument composed of multiple legs with specific trading relationships:

**SpreadData Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Name identifier for the spread (e.g., "IF-Spread") |
| `legs` | `List[LegData]` | List of constituent legs defining the spread |
| `variable_symbols` | `Dict[str, str]` | Maps formula variables to actual vt_symbols (e.g., `{"A": "IF1911.CFFEX"}`) |
| `variable_directions` | `Dict[str, int]` | Trading direction for each variable (1 for long, -1 for short) |
| `price_formula` | `str` | Mathematical expression for calculating spread price (e.g., "A-B") |
| `trading_multipliers` | `Dict[str, int]` | Volume multiplier for each leg when trading the spread |
| `active_symbol` | `str` | Primary leg symbol used for timing and reference |
| `min_volume` | `float` | Minimum tradable volume for the spread |
| `compile_formula` | `bool` | Whether to compile formula (set to `False` for multiprocessing optimization) |

Sources: [examples/spread_backtesting/backtesting.ipynb:24-34]()

### Spread Backtesting Workflow

The spread backtesting process follows a structured sequence where leg data is aggregated into spread-level bars before being passed to the strategy.

Title: "Spread Backtesting Data Flow"
```mermaid
sequenceDiagram
    participant U as "User Script"
    participant E as "BacktestingEngine (Spread)"
    participant SD as "SpreadData"
    participant S as "Strategy (SpreadStrategyTemplate)"
    
    U->>SD: "Define legs and formula (A-B)"
    U->>E: "set_parameters(spread, rate, slippage, size)"
    U->>E: "add_strategy(StrategyClass, setting)"
    U->>E: "load_data()"
    E->>E: "Load LegData from Database"
    E->>E: "Calculate Spread price via formula"
    U->>E: "run_backtesting()"
    loop "Backtesting Loop"
        E->>S: "on_spread_bar(spread_bar)"
        S-->>E: "send_order() for spread"
        E->>E: "Decompose into leg orders via trading_multipliers"
    end
    U->>E: "calculate_result() & show_chart()"
```
Sources: [examples/spread_backtesting/backtesting.ipynb:43-70]()

### Configuration Example
[examples/spread_backtesting/backtesting.ipynb:24-55]() demonstrates a typical spread setup for a calendar spread between two index futures. Note the `compile_formula=False` setting [examples/spread_backtesting/backtesting.ipynb:33](), which is critical when performing multi-process parameter optimization.

## Portfolio Backtesting

Portfolio backtesting is designed for strategies that manage multiple independent symbols simultaneously, each with its own parameters and trading logic.

### Multi-Symbol Configuration

The portfolio backtesting engine accepts a list of independent `vt_symbols` and per-symbol parameters:

**Per-Symbol Parameters:**
Unlike spread backtesting, portfolio backtesting maintains separate parameters for each symbol via dictionaries:
- `rates`: Commission rates per symbol [examples/portfolio_backtesting/backtesting_demo.ipynb:30-33]()
- `slippages`: Slippage per symbol [examples/portfolio_backtesting/backtesting_demo.ipynb:34-37]()
- `sizes`: Contract multipliers per symbol [examples/portfolio_backtesting/backtesting_demo.ipynb:38-41]()
- `priceticks`: Minimum price movements per symbol [examples/portfolio_backtesting/backtesting_demo.ipynb:42-45]()

### Portfolio Backtesting Workflow

The portfolio engine synchronizes multiple data streams so the strategy can act on all assets at the same logical timestamp.

Title: "Portfolio Strategy Execution"
```mermaid
sequenceDiagram
    participant U as "User Script"
    participant E as "BacktestingEngine (Portfolio)"
    participant S as "StrategyTemplate"
    
    U->>E: "set_parameters(vt_symbols=[...], rates={...})"
    U->>E: "add_strategy(PairTradingStrategy, setting)"
    U->>E: "load_data()"
    E->>E: "Load BarData for all symbols"
    E->>E: "Align timestamps across symbols"
    U->>E: "run_backtesting()"
    loop "For each timestamp"
        E->>S: "on_bars(bars: Dict[str, BarData])"
        S-->>E: "buy(vt_symbol, price, volume)"
        E->>E: "Update symbol-specific position"
    end
    U->>E: "calculate_statistics()"
```
Sources: [examples/portfolio_backtesting/backtesting_demo.ipynb:24-68]()

## Comparison: Spread vs Portfolio Backtesting

| Aspect | Spread Backtesting | Portfolio Backtesting |
|--------|-------------------|----------------------|
| **Target Use Case** | Arbitrage on synthetic instruments | Multi-asset strategies (e.g., Pairs) |
| **Instrument Type** | Single synthetic spread from legs | Multiple independent symbols |
| **Price Calculation** | Formula-based (`price_formula`) | Direct market prices |
| **Parameter Structure** | Single set for the spread | Per-symbol parameter dictionaries |
| **Strategy Callback** | `on_spread_bar(spread_bar)` | `on_bars(bars_dict)` |
| **Optimization Support** | Yes (`compile_formula=False` req.) | Yes (native) |

Sources: [examples/spread_backtesting/backtesting.ipynb:24-34](), [examples/portfolio_backtesting/backtesting_demo.ipynb:24-47]()

## Integration with Optimization Framework

Both backtesting engines integrate with `OptimizationSetting` (`vnpy.trader.optimize`).

1. **Setup**: Define the target metric (e.g., `sharpe_ratio`) and parameter ranges [examples/spread_backtesting/backtesting.ipynb:91-94]().
2. **Execution**: Run either Genetic Algorithm (`run_ga_optimization`) or Brute Force (`run_bf_optimization`) [examples/portfolio_backtesting/backtesting_demo.ipynb:77-92]().
3. **Multiprocessing**: Both engines utilize parallel execution to speed up parameter searches.

Sources: [examples/spread_backtesting/backtesting.ipynb:91-106](), [examples/portfolio_backtesting/backtesting_demo.ipynb:77-92]()

## Performance Analysis

Both engines provide standardized methods for result evaluation:
- `calculate_result()`: Computes daily P&L and returns a DataFrame [examples/spread_backtesting/backtesting.ipynb:68]().
- `calculate_statistics()`: Calculates metrics like Sharpe Ratio, Max Drawdown, and Win Rate [examples/portfolio_backtesting/backtesting_demo.ipynb:67]().
- `show_chart()`: Renders interactive equity and drawdown charts [examples/cta_backtesting/portfolio_backtesting.ipynb:44]().

Sources: [examples/spread_backtesting/backtesting.ipynb:68-70](), [examples/portfolio_backtesting/backtesting_demo.ipynb:66-68]()

---

# Page: Optimization Framework

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_alpha_backtesting.py](tests/test_alpha_backtesting.py)
- [tests/test_converter.py](tests/test_converter.py)
- [tests/test_data_services.py](tests/test_data_services.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_utility.py](tests/test_utility.py)
- [vnpy/trader/database.py](vnpy/trader/database.py)
- [vnpy/trader/datafeed.py](vnpy/trader/datafeed.py)
- [vnpy/trader/optimize.py](vnpy/trader/optimize.py)
- [vnpy/trader/setting.py](vnpy/trader/setting.py)

</details>



## Purpose and Scope

The Optimization Framework provides systematic parameter tuning capabilities for trading strategies within VeighNa. It enables automated discovery of optimal strategy parameters using genetic algorithms and brute-force search methods. The framework is designed to be engine-agnostic, allowing it to interface with CTA, Spread Trading, or Portfolio Strategy backtesting engines by evaluating parameter combinations against specified performance targets.

The core logic resides in `vnpy/trader/optimize.py`, providing a standardized way to define parameter spaces and execute parallelized optimization tasks.

Sources: [vnpy/trader/optimize.py:1-275]()

## Architecture Overview

The framework separates the definition of the search space (`OptimizationSetting`) from the search algorithms (`run_ga_optimization` and `run_bf_optimization`). It utilizes Python's `multiprocessing` to distribute backtesting tasks across multiple CPU cores.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["Parameter Ranges and Target"]
        Algo["Search Strategy"]
        Result["Best Parameters"]
    end

    subgraph "Code Entity Space (vnpy/trader/optimize.py)"
        OS["OptimizationSetting"]
        BF["run_bf_optimization"]
        GA["run_ga_optimization"]
        EV["EVALUATE_FUNC"]
    end

    subgraph "Execution Layer"
        PP["ProcessPoolExecutor"]
        DEAP["deap Library"]
    end

    Input --> OS
    Algo --> BF
    Algo --> GA
    OS --> BF
    OS --> GA
    BF --> PP
    GA --> DEAP
    PP --> EV
    DEAP --> EV
    EV --> Result
```

**Title: Optimization Framework Mapping**

Sources: [vnpy/trader/optimize.py:32-95](), [vnpy/trader/optimize.py:116-147](), [vnpy/trader/optimize.py:150-200]()

## OptimizationSetting Configuration

The `OptimizationSetting` class [vnpy/trader/optimize.py:32]() is the primary container for optimization metadata. It stores the parameter universe and the objective function name.

### Parameter Definition
Parameters are added via `add_parameter()` [vnpy/trader/optimize.py:44]().
- **Fixed Parameters**: If only `start` is provided, the parameter remains constant during optimization [vnpy/trader/optimize.py:54-56]().
- **Range Parameters**: Defined by `start`, `end`, and `step`. The method generates a list of discrete values to test [vnpy/trader/optimize.py:58-73]().

### Internal Data Flow
The `generate_settings()` method [vnpy/trader/optimize.py:81]() uses `itertools.product` [vnpy/trader/optimize.py:6]() to calculate the Cartesian product of all parameter lists, creating a list of dictionaries where each dictionary represents a unique strategy configuration [vnpy/trader/optimize.py:85-95]().

```mermaid
graph LR
    subgraph "OptimizationSetting"
        params["self.params"]
        target["self.target_name"]
    end

    subgraph "Logic"
        add["add_parameter"]
        gen["generate_settings"]
    end

    subgraph "Output"
        L["list[dict]"]
    end

    add --> params
    params --> gen
    gen --> L
```

**Title: OptimizationSetting Data Flow**

Sources: [vnpy/trader/optimize.py:32-95]()

## Brute Force Optimization

The `run_bf_optimization()` function [vnpy/trader/optimize.py:116]() performs an exhaustive search.

1. **Space Generation**: Calls `generate_settings()` to get every possible combination [vnpy/trader/optimize.py:124]().
2. **Parallel Execution**: Uses `ProcessPoolExecutor` with the `spawn` context [vnpy/trader/optimize.py:131-135]() to bypass the Global Interpreter Lock (GIL).
3. **Evaluation**: Maps the `evaluate_func` across the generated settings using `executor.map()` [vnpy/trader/optimize.py:137]().
4. **Ranking**: Results are collected into a list and sorted in descending order based on `key_func` [vnpy/trader/optimize.py:140-141]().

Sources: [vnpy/trader/optimize.py:116-147]()

## Genetic Algorithm Optimization

For large parameter spaces where brute force is impractical, `run_ga_optimization()` [vnpy/trader/optimize.py:150]() implements an evolutionary approach using the `deap` library [vnpy/trader/optimize.py:18]().

### Evolutionary Components
- **Individual**: A list representing a specific parameter set, assigned a `FitnessMax` attribute [vnpy/trader/optimize.py:28-29]().
- **Mutation**: The `mutate_individual` function [vnpy/trader/optimize.py:175]() replaces genes with random values from another parameter combination based on `indpb` [vnpy/trader/optimize.py:161]().
- **Crossover**: Uses `cxTwoPoint` [vnpy/trader/optimize.py:199]() to swap parameter segments between individuals.

### Optimization Loop
To improve performance, a `multiprocessing.Manager().dict()` is used as a result cache [vnpy/trader/optimize.py:188-193]() to avoid re-evaluating duplicate parameter combinations across generations.

```mermaid
sequenceDiagram
    participant U as EVALUATE_FUNC
    participant GA as run_ga_optimization
    participant TB as deap.base.Toolbox
    participant P as multiprocessing.Pool
    participant C as DictProxy Cache

    U->>GA: Call with evaluate_func
    GA->>TB: Register individual and operators
    GA->>GA: Initialize Population
    loop Every Generation
        GA->>P: Map evaluation over Population
        P->>C: Check parameter cache
        alt In Cache
            C-->>P: Return cached metrics
        else Not in Cache
            P->>U: Evaluate parameter dict
            U-->>P: Return result dict
            P->>C: Store in cache
        end
        GA->>GA: Selection, Crossover, Mutation
    end
    GA-->>GA: Sort and return results
```

**Title: Genetic Algorithm Execution Sequence**

Sources: [vnpy/trader/optimize.py:150-200]()

## Integration and Performance

### Global Settings Integration
The framework respects global database and environment settings via `SETTINGS` [vnpy/trader/setting.py:11]() and `get_database()` [vnpy/trader/database.py:143]() when historical data loading is required during evaluation.

### Performance Considerations
- **Process Spawning**: The use of `get_context("spawn")` [vnpy/trader/optimize.py:134, 188]() ensures safe multiprocessing initialization across platforms.
- **Progress Tracking**: Both optimization routines integrate with `tqdm` [vnpy/trader/optimize.py:17, 136]() for progress monitoring.
- **Resource Management**: The `max_workers` parameter [vnpy/trader/optimize.py:120, 154]() controls concurrency levels.

Sources: [vnpy/trader/database.py:143-165](), [vnpy/trader/optimize.py:116-200](), [vnpy/trader/setting.py:11-43]()

---

# Page: Performance Metrics and Visualization

# Performance Metrics and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [examples/alpha_research/research_workflow_alpha101.ipynb](examples/alpha_research/research_workflow_alpha101.ipynb)
- [examples/alpha_research/research_workflow_lasso.ipynb](examples/alpha_research/research_workflow_lasso.ipynb)
- [examples/alpha_research/research_workflow_lgb.ipynb](examples/alpha_research/research_workflow_lgb.ipynb)
- [examples/alpha_research/research_workflow_lgb_vwap.ipynb](examples/alpha_research/research_workflow_lgb_vwap.ipynb)
- [examples/alpha_research/research_workflow_mlp.ipynb](examples/alpha_research/research_workflow_mlp.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/alpha/test_expression.py](tests/alpha/test_expression.py)
- [vnpy/alpha/dataset/factor_performance.py](vnpy/alpha/dataset/factor_performance.py)

</details>



This document details the architecture and implementation of performance metrics, factor performance tear sheets, statistical measures, and visualization engines within VeighNa. It covers backtesting metrics, quantitative factor evaluation (IC, quantiles, alpha/beta), Plotly factor tear-sheet visualizations, and high-performance PyQtGraph interactive K-line charting.

---

## 1. Overview and Core Analysis Workflow

VeighNa implements a multi-layered evaluation pipeline for both traditional strategy backtests and quantitative factor research. The framework bridges data processing, statistical extraction, and interactive visual rendering across backend engines and frontend UI modules.

```mermaid
graph TB
    subgraph "Natural Language Space"
        RunBacktest["Run Strategy Backtest"]
        CalcResult["Calculate Daily Results"]
        CalcStats["Compute Performance Statistics"]
        TearSheet["Factor Performance Tear Sheet"]
    end

    subgraph "Code Entity Space"
        BacktestingEngine["vnpy.trader.engine.BacktestingEngine"]
        CalculateResult["calculate_result()"]
        CalculateStatistics["calculate_statistics()"]
        FactorMetrics["vnpy.alpha.dataset.factor_performance.FactorMetrics"]
        PrepareFactorData["prepare_factor_data()"]
    end
    
    RunBacktest --> BacktestingEngine
    CalcResult --> CalculateResult
    CalculateResult -->|"DataFrame"| CalculateStatistics
    TearSheet --> PrepareFactorData
    PrepareFactorData --> FactorMetrics
```

**Sources:** [vnpy/trader/optimize.py:100-102](), [vnpy/alpha/dataset/factor_performance.py:56-86]()

---

## 2. Backtesting Performance Statistics

Performance metrics for strategy backtesting are derived from daily profit and loss (P&L) and equity curves. 

### Key Statistical Measures

*   **Annualized Return**: Mean of daily returns multiplied by 252 trading days.
*   **Annualized Volatility**: Standard deviation of daily returns multiplied by $\sqrt{252}$.
*   **Sharpe Ratio**: Risk-adjusted return metric using a configurable risk-free rate, serving as the optimization target in `OptimizationSetting` [vnpy/trader/optimize.py:34-35]().
*   **Maximum Drawdown**: Peak-to-trough decline tracking the largest historical capital loss.

### Optimization Framework

The `OptimizationSetting` class structures parameter spaces for strategy optimization, supporting brute-force multiprocessing and genetic algorithms [vnpy/trader/optimize.py:26-35]().

| Function / Class | Algorithm | Implementation Details |
| :--- | :--- | :--- |
| `run_bf_optimization` | Brute Force | Maps `evaluate_func` across parameter combinations using `ProcessPoolExecutor` [vnpy/trader/optimize.py:99-117](). |
| `run_ga_optimization` | Genetic Algorithm | Integrates with the `deap` library utilizing the `eaMuPlusLambda` evolutionary strategy [vnpy/trader/optimize.py:132-218](). |

```mermaid
graph LR
    subgraph "Natural Language Space"
        OptSetting["Optimization Setting"]
        BruteForce["Brute Force Search"]
        Genetic["Genetic Algorithm"]
    end

    subgraph "Code Entity Space"
        OS["vnpy.trader.optimize.OptimizationSetting"]
        BF["run_bf_optimization()"]
        GA["run_ga_optimization()"]
    end

    OptSetting --> OS
    BruteForce --> BF
    Genetic --> GA
    BF -->|"ProcessPoolExecutor"| OS
    GA -->|"deap.creator"| OS
```

**Sources:** [vnpy/trader/optimize.py:26-80](), [vnpy/trader/optimize.py:99-218]()

---

## 3. Factor Performance Tear Sheets (IC, Quantiles, Alpha/Beta)

For AI-powered alpha research (`vnpy.alpha`), `vnpy.alpha.dataset.factor_performance` provides quantitative factor evaluation structures and computation pipelines [vnpy/alpha/dataset/factor_performance.py:56-86]().

### Data Preparation and Cleaning

The `prepare_factor_data()` function merges factor signals, forward labels from `AlphaDataset`, and 1D forward returns from price tables [vnpy/alpha/dataset/factor_performance.py:87-161](). It filters out infinite values, applies optional z-score outlier removal (`filter_zscore`), and bins factors into discrete quantiles.

### FactorMetrics Dataclass

The `FactorMetrics` dataclass holds diagnostic series and summary statistics [vnpy/alpha/dataset/factor_performance.py:56-86]():
*   **Information Coefficient (IC)**: Pearson/Rank correlation between factor values and forward labels per cross-section, including cumulative IC and IC Information Ratio (`ic_ir`).
*   **Quantile Statistics**: Mean returns, cumulative wealth curves, and turnover rates across quantile buckets (e.g., Q1 to Q10).
*   **Alpha and Beta**: Ordinary Least Squares (OLS) regression metrics (`alpha_beta`) evaluating factor returns against benchmark label returns.
*   **Spread Series**: Return spread between top and bottom quantiles (`label_spread`) along with standard errors.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PrepareData["Prepare Clean Factor Data"]
        ComputeMetrics["Compute Factor Metrics"]
        TearSheetOutput["Factor Tear Sheet Output"]
    end

    subgraph "Code Entity Space"
        PFD["prepare_factor_data()"]
        CFM["compute_factor_metrics()"]
        FM["FactorMetrics"]
    end

    PrepareData --> PFD
    PFD -->|"DataFrame"| CFM
    CFM --> FM
    FM --> TearSheetOutput
```

**Sources:** [vnpy/alpha/dataset/factor_performance.py:56-161](), [vnpy/alpha/dataset/factor_performance.py:164-205]()

---

## 4. Plotly Visualizations for Factor Research

Factor evaluation results are rendered into comprehensive HTML/interactive dashboards using Plotly (`plotly.graph_objects` and `plotly.subplots`) [vnpy/alpha/dataset/factor_performance.py:8-10]().

### Visualization Components

*   **Cumulative IC & Rolling IC**: Time-series line charts showing period IC, cumulative IC sum, and monthly IC heatmaps.
*   **Quantile Cumulative Returns**: Multi-line charts displaying equity curves for each quantile bucket using distinct color scales (`_COOLWARM_Q1_TO_Q10`) [vnpy/alpha/dataset/factor_performance.py:20-31]().
*   **Spread and Turnover Bar Charts**: Visualizes top-minus-bottom spread returns and factor turnover across time.

```mermaid
sequenceDiagram
    participant User as Notebook / ResearchLab
    participant CFM as compute_factor_metrics()
    participant FM as FactorMetrics
    participant Plotly as plotly.graph_objects

    User->>CFM: compute_factor_metrics(factor_data, label_expression)
    CFM-->>FM: Returns FactorMetrics dataclass
    User->>Plotly: Plotly Figure Generation (IC, Quantiles, Spread)
    Plotly-->>User: Interactive HTML / Dashboard Output
```

**Sources:** [vnpy/alpha/dataset/factor_performance.py:8-15](), [vnpy/alpha/dataset/factor_performance.py:164-205]()

---

## 5. PyQtGraph Charting System

For real-time and historical K-line visualization in the trading terminal, VeighNa utilizes `pyqtgraph` encapsulated within the `vnpy.chart` module.

### ChartWidget and Component Architecture

*   **`ChartWidget`**: Inherits from `pg.PlotWidget`, coordinating multiple plot areas, cursors, and layout items [vnpy/chart/widget.py:20-35]().
*   **`BarManager`**: Manages underlying bar data storage, datetime-to-integer X-axis indexing, and historical data range slicing [vnpy/chart/manager.py:9-20]().
*   **`ChartItem`**: Abstract base class for rendering visual elements such as candlesticks, volume bars, and technical indicators [vnpy/chart/item.py:12-43]().

### Data Flow in Visualization

```mermaid
sequenceDiagram
    participant App as run.py / StrategyEngine
    participant CW as ChartWidget
    participant BM as BarManager
    participant CI as ChartItem (Candle/Volume)

    App->>CW: update_history(list[BarData])
    CW->>BM: update_history(history)
    BM->>BM: Sort by datetime & Map to Index
    CW->>CI: update_history(history)
    CI->>CI: clear_all() & update()
    Note over CI: paint() triggered by Qt
    CI->>BM: get_bar(ix)
    BM-->>CI: BarData
    CI->>CI: _draw_bar_picture()
```

**Sources:** [vnpy/chart/widget.py:155-167](), [vnpy/chart/manager.py:21-41](), [vnpy/chart/item.py:107-136]()

---

## 6. Data Management for Performance Analysis

Performance evaluation and charting rely on unified database and datafeed drivers to fetch historical time series.

### Database and Datafeed Integration

*   **`BaseDatabase`**: Defines the interface for querying historical bar and tick data (`load_bar_data`) for backtesting and chart initialization [vnpy/trader/database.py:52-79]().
*   **`BaseDatafeed`**: Provides remote data retrieval adapters (`vnpy_tushare`, `vnpy_rqdata`) when local storage lacks coverage [vnpy/trader/datafeed.py:10-21]().

```mermaid
graph LR
    subgraph "Data Sources"
        DB[("Database<br/>vnpy_sqlite/vnpy_mongodb")]
        DF["Datafeed<br/>vnpy_tushare/vnpy_rqdata"]
    end

    subgraph "Core Components"
        GDB["get_database()"]
        GDF["get_datafeed()"]
    end

    GDB --> DB
    GDF --> DF
    DB -->|"BarData"| Chart["ChartWidget / BacktestingEngine"]
    DF -->|"BarData"| Chart
```

**Sources:** [vnpy/trader/database.py:139-159](), [vnpy/trader/datafeed.py:39-68](), [examples/candle_chart/run.py:12-19]()

---

# Page: Charting System

# Charting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/candle_chart/run.py](examples/candle_chart/run.py)
- [examples/client_server/run_server.py](examples/client_server/run_server.py)
- [examples/no_ui/run.py](examples/no_ui/run.py)
- [vnpy/chart/__init__.py](vnpy/chart/__init__.py)
- [vnpy/chart/axis.py](vnpy/chart/axis.py)
- [vnpy/chart/base.py](vnpy/chart/base.py)
- [vnpy/chart/item.py](vnpy/chart/item.py)
- [vnpy/chart/manager.py](vnpy/chart/manager.py)
- [vnpy/chart/widget.py](vnpy/chart/widget.py)

</details>



## Purpose and Scope

This document describes VeighNa's high-performance charting system for visualizing financial market data. The charting system provides real-time K-line (candlestick) charts with support for multiple plots, interactive cursor, and optimized rendering through `QPicture` caching.

The charting system is primarily used for:
- Visualizing historical and real-time bar data in trading applications.
- Displaying multiple synchronized chart panels (price, volume, indicators).
- Interactive analysis with crosshair cursor and data inspection.

For backtesting visualization and performance metrics charts, see [Performance Metrics and Visualization](5.5).

**Sources:** [vnpy/chart/widget.py:1-522](), [vnpy/chart/item.py:1-334]()

---

## Architecture Overview

The charting system is built on `pyqtgraph` and follows a layered architecture separating data management, rendering logic, and user interaction.

### Diagram: Chart System Component Hierarchy

```mermaid
graph TB
    subgraph "vnpy.chart"
        CW["ChartWidget"] --> BM["BarManager"]
        CW -->|"_plots"| PI["pg.PlotItem"]
        CW -->|"_items"| CI["ChartItem"]
        PI -->|"axisItems"| DA["DatetimeAxis"]
        CI -->|"subclass"| CDI["CandleItem"]
        CI -->|"subclass"| VI["VolumeItem"]
        CI -->|"caches to"| QP["QtGui.QPicture"]
    end
```

**Sources:** [vnpy/chart/widget.py:25-141](), [vnpy/chart/manager.py:13-100](), [vnpy/chart/item.py:16-178]()

---

## Core Components

### ChartWidget

`ChartWidget` is the main container class inheriting from `pg.PlotWidget` [vnpy/chart/widget.py:25](). It orchestrates all chart components and handles user interactions.

**Key Responsibilities:**
- Creating and managing multiple plot areas via `add_plot` [vnpy/chart/widget.py:73]().
- Coordinating chart items across plots via `add_item` [vnpy/chart/widget.py:125]().
- Handling keyboard and mouse events for navigation.
- Managing x-axis range and zoom level.

**Class Structure:**

| Property | Type | Description |
|----------|------|-------------|
| `_manager` | `BarManager` | Data storage and indexing [vnpy/chart/widget.py:37]() |
| `_plots` | `dict[str, pg.PlotItem]` | Named plot areas [vnpy/chart/widget.py:39]() |
| `_items` | `dict[str, ChartItem]` | Named chart items [vnpy/chart/widget.py:40]() |
| `_item_plot_map` | `dict[ChartItem, pg.PlotItem]` | Item to plot mapping [vnpy/chart/widget.py:41]() |
| `_cursor` | `ChartCursor` | Crosshair cursor [vnpy/chart/widget.py:44]() |
| `_right_ix` | `int` | Rightmost visible bar index [vnpy/chart/widget.py:46]() |
| `_bar_count` | `int` | Number of visible bars [vnpy/chart/widget.py:47]() |

**Key Methods:**
- `update_history(history)`: Updates a list of bar data and moves view to right [vnpy/chart/widget.py:167-180]().
- `update_bar(bar)`: Updates a single bar and scrolls if near the edge [vnpy/chart/widget.py:181-194]().
- `_update_y_range()`: Dynamically adjusts y-axis scaling based on visible items [vnpy/chart/widget.py:225-232]().

**Sources:** [vnpy/chart/widget.py:25-232]()

---

### BarManager

`BarManager` manages bar data storage, indexing, and range calculation. It provides efficient lookups and caching for performance [vnpy/chart/manager.py:13]().

### Diagram: BarManager Internal Storage Structures

```mermaid
graph LR
    subgraph "vnpy.chart.manager.BarManager"
        bars["_bars<br/>dict[datetime, BarData]"]
        dt_ix["_datetime_index_map<br/>dict[datetime, int]"]
        ix_dt["_index_datetime_map<br/>dict[int, datetime]"]
        price_cache["_price_ranges<br/>dict[tuple, tuple]"]
        volume_cache["_volume_ranges<br/>dict[tuple, tuple]"]
    end
    
    bars -->|"mapped by"| dt_ix
    dt_ix -->|"bidirectional"| ix_dt
    bars -->|"cached in"| price_cache
    bars -->|"cached in"| volume_cache
```

**Sources:** [vnpy/chart/manager.py:13-28]()

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `update_history(history)` | Batch update bar data, rebuild indexes [vnpy/chart/manager.py:29-50]() |
| `update_bar(bar)` | Update single bar, maintain sorted order [vnpy/chart/manager.py:51-64]() |
| `get_bar(ix)` | Retrieve bar by index [vnpy/chart/manager.py:85-94]() |
| `get_price_range(min_ix, max_ix)` | Get min/max price in range (cached) [vnpy/chart/manager.py:102-132]() |
| `get_volume_range(min_ix, max_ix)` | Get min/max volume in range (cached) [vnpy/chart/manager.py:134-164]() |

**Performance Optimization:**
The manager caches price and volume ranges to avoid repeated calculations when the chart is panned or zoomed. Cache is cleared via `_clear_cache` whenever data is updated [vnpy/chart/manager.py:166-171]().

**Sources:** [vnpy/chart/manager.py:13-181]()

---

### ChartItem Hierarchy

`ChartItem` is the abstract base class for all chart renderers [vnpy/chart/item.py:16](). It implements the `QPicture` caching pattern for high-performance rendering.

#### ChartItem Base Class

**Abstract Methods:**
- `_draw_bar_picture(ix, bar)`: Draw single bar to `QPicture` [vnpy/chart/item.py:53-57]().
- `boundingRect()`: Define drawing boundaries [vnpy/chart/item.py:60-64]().
- `get_y_range(min_ix, max_ix)`: Calculate y-axis range [vnpy/chart/item.py:67-73]().

### Diagram: ChartItem Rendering and Caching Sequence

```mermaid
sequenceDiagram
    participant GV as "QGraphicsView"
    participant CI as "ChartItem.paint()"
    participant BM as "BarManager.get_bar()"
    participant QP as "QtGui.QPicture"
    
    GV->>CI: "paint(painter, opt, widget)"
    CI->>CI: "Check exposedRect"
    alt "Cache miss or update needed"
        CI->>CI: "_draw_item_picture(min_ix, max_ix)"
        loop "For each bar"
            CI->>BM: "get_bar(ix)"
            BM-->>CI: "BarData"
            alt "Bar picture not cached"
                CI->>CI: "_draw_bar_picture(ix, bar)"
                CI->>QP: "Draw & cache in _bar_picutures[ix]"
            end
        end
        CI->>QP: "Cache in _item_picuture"
    end
    CI->>QP: "item_picuture.play(painter)"
```

**Sources:** [vnpy/chart/item.py:116-168](), [vnpy/chart/manager.py:85-94]()

---

#### CandleItem

Renders candlestick (K-line) charts with traditional OHLC visualization [vnpy/chart/item.py:178]().

**Color Scheme:**
- Up bars (close ≥ open): Red pen (`UP_COLOR`), hollow body (uses `_black_brush`) [vnpy/chart/item.py:196-201]().
- Down bars (close < open): Green pen (`DOWN_COLOR`), filled body [vnpy/chart/item.py:200-202]().

**Sources:** [vnpy/chart/item.py:178-228]()

---

#### VolumeItem

Renders volume bars below the price chart. Sets color based on price direction and draws a rectangle from 0 to `bar.volume` with width `BAR_WIDTH * 2`.

**Sources:** [vnpy/chart/item.py:1-363]()

---

### DatetimeAxis

Custom x-axis class that converts bar indices to datetime strings [vnpy/chart/axis.py:14]().

**Formatting Logic:**
- If bar has hour component: `"%Y-%m-%d\n%H:%M:%S"` [vnpy/chart/axis.py:46]().
- If bar is daily: `"%Y-%m-%d"` [vnpy/chart/axis.py:48]().
- If spacing < 1: No labels shown to avoid clutter [vnpy/chart/axis.py:34-36]().

**Sources:** [vnpy/chart/axis.py:14-53]()

---

## QPicture Caching Performance Optimization

The charting system achieves high performance through a two-level `QtGui.QPicture` caching strategy.

### Level 1: Per-Bar Caching
Each bar's graphics are drawn once and cached in `_bar_picutures[ix]` [vnpy/chart/item.py:29](). This avoids recalculating geometric shapes for every frame.

### Level 2: Visible Region Caching
The combined graphics for the entire visible range are cached in `_item_picuture` [vnpy/chart/item.py:30](). During the `paint` event, if the visible range hasn't changed, the system simply plays the cached picture onto the painter [vnpy/chart/item.py:143-144]().

**Cache Invalidation Triggers:**
- Data updated: `_to_update = True` [vnpy/chart/item.py:113]().
- Viewport panned/zoomed: `rect_area != self._rect_area` [vnpy/chart/item.py:136]().

**Sources:** [vnpy/chart/item.py:29-146]()

---

## Usage Example

The following example demonstrates how to initialize a `ChartWidget` with historical data from the database.

```python
app = create_qapp()
database = get_database()

bars = database.load_bar_data(
    "IF888",
    Exchange.CFFEX,
    interval=Interval.MINUTE,
    start=datetime(2019, 7, 1),
    end=datetime(2019, 7, 17)
)

widget = ChartWidget()
widget.add_plot("candle", hide_x_axis=True)
widget.add_plot("volume", maximum_height=200)
widget.add_item(CandleItem, "candle", "candle")
widget.add_item(VolumeItem, "volume", "volume")
widget.add_cursor()

widget.update_history(bars)
widget.show()
app.exec()
```

**Sources:** [examples/candle_chart/run.py:13-50]()

---

## Configuration Constants

Defined in `vnpy/chart/base.py`:

| Constant | Value | Description |
|----------|-------|-------------|
| `UP_COLOR` | `(255, 75, 75)` | Bullish bar color [vnpy/chart/base.py:12]() |
| `DOWN_COLOR` | `(0, 255, 255)` | Bearish bar color [vnpy/chart/base.py:13]() |
| `BAR_WIDTH` | `0.3` | Width factor for candles [vnpy/chart/base.py:17]() |
| `NORMAL_FONT` | `Arial, 9` | Default axis font [vnpy/chart/base.py:20]() |

**Sources:** [vnpy/chart/base.py:1-27]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vnpy/event/engine.py](vnpy/event/engine.py)
- [vnpy/rpc/client.py](vnpy/rpc/client.py)
- [vnpy/rpc/common.py](vnpy/rpc/common.py)
- [vnpy/rpc/server.py](vnpy/rpc/server.py)
- [vnpy/trader/app.py](vnpy/trader/app.py)
- [vnpy/trader/converter.py](vnpy/trader/converter.py)

</details>



This document covers advanced functionality designed for production trading systems. These features address real-world requirements encountered when deploying VeighNa in professional environments: handling complex exchange position rules, distributed system architecture, automated process management, persistent data storage, risk controls, and commercial enhancements.

**Scope**: This page provides a high-level overview of VeighNa's advanced features. For detailed implementation guides, refer to the child pages:
- [Order Management and Position Conversion](#6.1) — Detail `OffsetConverter`, `PositionHolding`, and exchange-specific offset handling (SHFE/INE today/yesterday rules).
- [RPC Service and Distributed Deployment](#6.2) — Explain `RpcServer`, `RpcClient` over ZeroMQ, client-server examples, and distributed architecture patterns.
- [Data Management and Storage](#6.3) — Document `BaseDatabase`/`BaseDatafeed` adapters, settings-driven driver loading, DataRecorder and DataManager apps.
- [Risk Management System](#6.4) — Explain pre-trade risk checks, flow control, position limits, and `RiskManager` app configuration.
- [VeighNa Fusion — Packaged Trading Terminal](#6.5) — Document VeighNa Fusion, the packaged brokerage terminal: install/login, CTP connectivity, AI agent (智策) workflow, and its strategy/backtester modules.
- [VeighNa Elite Edition](#6.6) — Overview of the commercial Elite edition documentation: elite trader terminal, elite strategy modules (CTA, portfolio, spread, option, risk), extensions, and how they differ from community edition.

---

## Overview of Advanced Features

VeighNa's advanced features extend the core trading platform with production-grade capabilities across execution, distribution, data persistence, and risk mitigation:

| Feature | Purpose | Key Components | Use Case |
|---------|---------|----------------|----------|
| **Position Conversion** | Handle exchange-specific position rules | `OffsetConverter`, `PositionHolding` [vnpy/trader/converter.py:22-312]() | Chinese futures markets with `CLOSETODAY`/`CLOSEYESTERDAY` requirements |
| **RPC Service** | Distributed system architecture | `RpcClient`, `RpcServer` [vnpy/rpc/client.py:30](), [vnpy/rpc/server.py:16]() | Separate trading engine from client applications over ZeroMQ |
| **Data Infrastructure** | Persistent storage and historical data | `BaseDatabase`, `BaseDatafeed` | Multi-database support, vendor data integration |
| **Risk Management** | Pre-trade safety checks | `RiskManagerApp` | Order flow control and position limit enforcement |

Sources: [vnpy/trader/converter.py:22-312](), [vnpy/rpc/client.py:30-188](), [vnpy/rpc/server.py:16-158]()

---

## Advanced Features System Architecture

```mermaid
graph TB
    subgraph "Core Trading System"
        ME["MainEngine"]
        EE["EventEngine"]
        OMS["OmsEngine"]
    end
    
    subgraph "Order Management Layer"
        OC["OffsetConverter<br/>(vnpy/trader/converter.py)"]
        PH["PositionHolding<br/>(vnpy/trader/converter.py)"]
        OC --> PH
    end
    
    subgraph "Distributed Communication"
        RS["RpcServer<br/>(vnpy/rpc/server.py)"]
        RC["RpcClient<br/>(vnpy/rpc/client.py)"]
    end
    
    subgraph "Data & Risk Infrastructure"
        DB["BaseDatabase"]
        RM["RiskManagerApp"]
    end
    
    ME --> OC
    OMS --> OC
    ME --> RS
    RS -.->|"ZeroMQ REQ/REP & PUB/SUB"| RC
    
    ME --> DB
    ME --> RM
```

**Advanced Features System Integration**

This diagram illustrates how VeighNa's advanced features integrate with the core trading infrastructure. The `OffsetConverter` manages position states via `PositionHolding` [vnpy/trader/converter.py:22-188](), while `RpcServer` and `RpcClient` facilitate remote procedure calls and event broadcasting over ZeroMQ [vnpy/rpc/server.py:51-140](), [vnpy/rpc/client.py:95-163]().

Sources: [vnpy/trader/converter.py:22-188](), [vnpy/rpc/server.py:51-140](), [vnpy/rpc/client.py:95-163]()

---

## 6.1. Order Management and Position Conversion

Chinese futures exchanges (particularly SHFE and INE) enforce strict position management rules distinguishing between today's positions (`long_td`/`short_td`) and yesterday's positions (`long_yd`/`short_yd`) [vnpy/trader/converter.py:36-63](). When closing positions, orders must explicitly target the correct offset (`Offset.CLOSETODAY` or `Offset.CLOSEYESTERDAY`).

```mermaid
classDiagram
    class PositionHolding {
        +str vt_symbol
        +float long_pos
        +float long_yd
        +float long_td
        +float long_pos_frozen
        +float long_yd_frozen
        +float long_td_frozen
        +update_position(position: PositionData)
        +update_order(order: OrderData)
        +update_trade(trade: TradeData)
        +calculate_frozen()
    }
    
    class OffsetConverter {
        +dict holdings
        +update_position(position: PositionData)
        +update_trade(trade: TradeData)
        +convert_order_request(req: OrderRequest)
    }
    
    OffsetConverter "1" --> "*" PositionHolding : "manages"
```

**Position Conversion Class Structure**

The `OffsetConverter` maintains a collection of `PositionHolding` instances [vnpy/trader/converter.py:22-188](), tracking active orders, position snapshots, and fills to automatically resolve and convert generic close requests into exchange-compliant offset instructions.

For details, see [Order Management and Position Conversion](#6.1).

Sources: [vnpy/trader/converter.py:22-188]()

---

## 6.2. RPC Service and Distributed Deployment

VeighNa's RPC subsystem utilizes ZeroMQ to decouple execution engines from user interfaces or remote risk monitoring systems. `RpcServer` [vnpy/rpc/server.py:16-158]() binds to REQ/REP and PUB/SUB sockets to handle synchronous remote method execution and asynchronous event distribution, while `RpcClient` [vnpy/rpc/client.py:30-188]() connects remotely to invoke services and receive heartbeat-monitored broadcasts [vnpy/rpc/client.py:142-163]().

For details, see [RPC Service and Distributed Deployment](#6.2).

Sources: [vnpy/rpc/client.py:30-188](), [vnpy/rpc/server.py:16-158]()

---

## 6.3. Data Management and Storage

VeighNa provides unified database adapters (`BaseDatabase`) and market datafeed adapters (`BaseDatafeed`) loaded dynamically via configuration settings. Applications such as `DataRecorder` and `DataManager` build upon these adapters to capture tick/bar streams and manage historical time-series storage across SQLite, MySQL, PostgreSQL, and TDengine backends.

For details, see [Data Management and Storage](#6.3).

Sources: [vnpy/trader/app.py:14-25]()

---

## 6.4. Risk Management System

The `RiskManagerApp` hooks directly into the order routing pipeline to enforce pre-trade risk controls. It monitors order submission frequencies, total active order counts, single-order volume caps, and cumulative net position limits per contract to prevent fat-finger errors or runaway algorithmic loops.

For details, see [Risk Management System](#6.4).

Sources: [vnpy/trader/app.py:14-25]()

---

## 6.5. VeighNa Fusion — Packaged Trading Terminal

VeighNa Fusion is a specialized packaged desktop terminal tailored for Chinese futures brokerage clients. It integrates native CTP connectivity, streamlined account login workflows, an integrated AI quantitative strategy agent (智策), and pre-configured strategy and backtester modules into a single installer.

For details, see [VeighNa Fusion — Packaged Trading Terminal](#6.5).

Sources: [vnpy/trader/app.py:14-25]()

---

## 6.6. VeighNa Elite Edition

VeighNa Elite Edition is the commercial tier providing advanced enterprise capabilities. It includes professional trading desk layouts, specialized Elite strategy engines (CTA, portfolio, spread, option, and advanced risk modules), extended execution widgets (such as order ladders), and notification integrations (Feishu and DingTalk) distinct from the community distribution.

For details, see [VeighNa Elite Edition](#6.6).

Sources: [vnpy/trader/app.py:14-25]()

---

# Page: Order Management and Position Conversion

# Order Management and Position Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_alpha_backtesting.py](tests/test_alpha_backtesting.py)
- [tests/test_converter.py](tests/test_converter.py)
- [tests/test_data_services.py](tests/test_data_services.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_utility.py](tests/test_utility.py)
- [vnpy/trader/converter.py](vnpy/trader/converter.py)

</details>



This document details VeighNa's position tracking and automatic order conversion system for handling complex futures market rules. The system consists of two core classes in `vnpy/trader/converter.py`: `PositionHolding` for tracking positions and frozen volumes, and `OffsetConverter` for automatic order splitting based on exchange rules.

## Overview

The position conversion system addresses a critical requirement in Chinese futures markets: exchanges like SHFE (Shanghai Futures Exchange) and INE (Shanghai International Energy Exchange) distinguish between today's positions (`td`) and yesterday's positions (`yd`), requiring explicit `CLOSETODAY` or `CLOSEYESTERDAY` offsets. The system automatically:

1. Tracks long/short positions separated by td/yd/frozen volumes `[vnpy/trader/converter.py:27-51]()`.
2. Converts generic close orders into exchange-specific offset orders.
3. Calculates frozen volumes from active orders to prevent overselling `[vnpy/trader/converter.py:131-177]()`.

The `OffsetConverter` is integrated into `OmsEngine` and processes all outgoing order requests before they reach the gateway `[tests/test_engine.py:138-172]()`.

## System Architecture

```mermaid
flowchart TB
    subgraph OmsEngine["OmsEngine"]
        converter["offset_converter:<br/>OffsetConverter"]
    end
    
    subgraph OffsetConverter["OffsetConverter"]
        holdings["holdings:<br/>dict[str, PositionHolding]"]
        get_contract["get_contract()"]
        convert_order_request["convert_order_request()"]
        is_convert_required["is_convert_required()"]
    end
    
    subgraph PositionHolding["PositionHolding<br/>(converter.py:22-188)"]
        positions["long_pos, short_pos<br/>long_td, short_td<br/>long_yd, short_yd"]
        frozen["long_pos_frozen, short_pos_frozen<br/>long_td_frozen, short_td_frozen<br/>long_yd_frozen, short_yd_frozen"]
        active_orders["active_orders:<br/>dict[str, OrderData]"]
        
        update_position["update_position()"]
        update_order["update_order()"]
        update_trade["update_trade()"]
        calculate_frozen["calculate_frozen()"]
    end
    
    Strategy["Strategy/UI"] -->|"OrderRequest"| convert_order_request
    convert_order_request --> is_convert_required
    is_convert_required --> holdings
    holdings --> PositionHolding
    
    Gateway["BaseGateway"] -->|"PositionData"| update_position
    Gateway -->|"OrderData"| update_order
    Gateway -->|"TradeData"| update_trade
    
    update_order --> calculate_frozen
    calculate_frozen --> frozen
```

Sources: `[vnpy/trader/converter.py:22-188]`, `[tests/test_engine.py:138-172]()`

## PositionHolding Class

The `PositionHolding` class `[vnpy/trader/converter.py:22-51]()` tracks positions for a single instrument, maintaining separate counters for long/short and td/yd positions. This granular tracking enables automatic order conversion for exchanges with specific offset requirements.

### Position Fields

| Field | Type | Description |
|-------|------|-------------|
| `vt_symbol` | str | Instrument identifier |
| `exchange` | Exchange | Exchange enum (SHFE, INE, etc.) |
| `active_orders` | dict[str, OrderData] | Currently active orders |
| **Long Positions** | | |
| `long_pos` | float | Total long position (td + yd) |
| `long_td` | float | Long position opened today |
| `long_yd` | float | Long position from yesterday |
| `long_pos_frozen` | float | Total frozen long position |
| `long_td_frozen` | float | Frozen long td position |
| `long_yd_frozen` | float | Frozen long yd position |
| **Short Positions** | | |
| `short_pos` | float | Total short position (td + yd) |
| `short_td` | float | Short position opened today |
| `short_yd` | float | Short position from yesterday |
| `short_pos_frozen` | float | Total frozen short position |
| `short_td_frozen` | float | Frozen short td position |
| `short_yd_frozen` | float | Frozen short yd position |

Sources: `[vnpy/trader/converter.py:27-51]()`

### Frozen Position Calculation

Frozen positions represent volumes involved in active close orders. The `calculate_frozen()` method `[vnpy/trader/converter.py:131-177]()` iterates through all active orders and accumulates frozen volumes:

```mermaid
flowchart TD
    Start["calculate_frozen()"] --> Reset["Reset all frozen volumes to 0"]
    Reset --> Loop["For each active order"]
    
    Loop --> CheckOffset{"offset == OPEN?"}
    CheckOffset -->|"Yes"| Skip["Skip (no frozen)"]
    CheckOffset -->|"No"| CalcFrozen["frozen = volume - traded"]
    
    CalcFrozen --> CheckDir{"direction?"}
    
    CheckDir -->|"LONG"| CheckOffsetType1{"offset type?"}
    CheckOffsetType1 -->|"CLOSETODAY"| FreezeShortTd["short_td_frozen += frozen"]
    CheckOffsetType1 -->|"CLOSEYESTERDAY"| FreezeShortYd["short_yd_frozen += frozen"]
    CheckOffsetType1 -->|"CLOSE"| FreezeShortTdYd["short_td_frozen += frozen<br/>if exceeds short_td,<br/>overflow to short_yd_frozen"]
    
    CheckDir -->|"SHORT"| CheckOffsetType2{"offset type?"}
    CheckOffsetType2 -->|"CLOSETODAY"| FreezeLongTd["long_td_frozen += frozen"]
    CheckOffsetType2 -->|"CLOSEYESTERDAY"| FreezeLongYd["long_yd_frozen += frozen"]
    CheckOffsetType2 -->|"CLOSE"| FreezeLongTdYd["long_td_frozen += frozen<br/>if exceeds long_td,<br/>overflow to long_yd_frozen"]
    
    FreezeShortTd --> Loop
    FreezeShortYd --> Loop
    FreezeShortTdYd --> Loop
    FreezeLongTd --> Loop
    FreezeLongYd --> Loop
    FreezeLongTdYd --> Loop
    Skip --> Loop
    
    Loop --> Finish["sum_pos_frozen():<br/>Clamp frozen <= actual volumes"]
```

Sources: `[vnpy/trader/converter.py:131-177]()`

The `sum_pos_frozen()` method `[vnpy/trader/converter.py:178-188]()` ensures frozen volumes never exceed actual positions using `min()` clamping.

### Position Update Methods

```mermaid
sequenceDiagram
    participant Gateway as BaseGateway
    participant PH as PositionHolding
    
    Note over Gateway,PH: 1. Position Update
    Gateway->>PH: update_position(PositionData)
    Note over PH: line 56-63: Update long/short pos, td, yd
    
    Note over Gateway,PH: 2. Order Update
    Gateway->>PH: update_order(OrderData)
    Note over PH: line 69-73: Update active_orders dict<br/>line 75: calculate_frozen()
    
    Note over Gateway,PH: 3. Trade Update
    Gateway->>PH: update_trade(TradeData)
    Note over PH: line 88-126: Adjust td/yd based on trade offset<br/>line 129: sum_pos_frozen()
```

Sources: `[vnpy/trader/converter.py:52-130]()`

### Trade Update Logic

The `update_trade()` method `[vnpy/trader/converter.py:88-130]()` implements position adjustment logic based on trade direction and offset:

- **OPEN**: Increases td position in the trade direction `[vnpy/trader/converter.py:93, 109]()`.
- **CLOSETODAY**: Decreases td position in the opposite direction `[vnpy/trader/converter.py:95, 111]()`.
- **CLOSEYESTERDAY**: Decreases yd position in the opposite direction `[vnpy/trader/converter.py:97, 113]()`.
- **CLOSE (generic)**:
  - SHFE/INE: Treated as closing yesterday position or specific handling `[vnpy/trader/converter.py:100-101, 116-117]()`.
  - Other exchanges: Closes td first, then overflows to yd `[vnpy/trader/converter.py:102-107, 118-123]()`.

After each trade, total positions are recalculated `[vnpy/trader/converter.py:125-126]()` and frozen volumes are summed and capped `[vnpy/trader/converter.py:129]()`.

Sources: `[vnpy/trader/converter.py:88-130]()`

## OffsetConverter Class

The `OffsetConverter` manages `PositionHolding` instances and routes order requests. Initialized with a contract book reference, it accesses contract information to determine whether position conversion is required.

### Offset Types

| Offset | Constant | Description | Exchange Requirement |
|--------|----------|-------------|---------------------|
| `OPEN` | Offset.OPEN | Open new position | All exchanges |
| `CLOSE` | Offset.CLOSE | Generic close | Non-SHFE/INE exchanges |
| `CLOSETODAY` | Offset.CLOSETODAY | Close td position | SHFE, INE (required) |
| `CLOSEYESTERDAY` | Offset.CLOSEYESTERDAY | Close yd position | SHFE, INE (required) |

Sources: `[vnpy/trader/converter.py:16-16]()`

## SHFE/INE Order Conversion & Testing

Exchanges like SHFE and INE require explicit separation between closing today's position (`CLOSETODAY`) and yesterday's position (`CLOSEYESTERDAY`). 

As verified in unit tests (`[tests/test_converter.py:80-94]()`), when a close request is submitted:
1. If today's available position is sufficient, the request is converted entirely to `CLOSETODAY`.
2. If the volume exceeds today's available position, the order is split into `CLOSETODAY` for today's volume and `CLOSEYESTERDAY` for the remaining volume.

Sources: `[tests/test_converter.py:80-129]()`, `[vnpy/trader/converter.py:88-130]()`

## Summary

The Order Management and Position Conversion system in VeighNa provides robust handling of exchange-specific offset rules (such as SHFE/INE td/yd accounting). Through `PositionHolding` and `OffsetConverter`, active orders, trade fills, and position snapshots are synchronized seamlessly, preventing invalid order submissions and ensuring correct position lifecycle management.

Sources: `[vnpy/trader/converter.py:1-188]`, `[tests/test_converter.py:1-181]`, `[tests/test_engine.py:1-198]()`

---

# Page: RPC Service and Distributed Deployment

# RPC Service and Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/rpc_service.md](docs/community/app/rpc_service.md)
- [examples/simple_rpc/test_client.py](examples/simple_rpc/test_client.py)
- [examples/simple_rpc/test_server.py](examples/simple_rpc/test_server.py)
- [tests/test_rpc.py](tests/test_rpc.py)
- [vnpy/event/__init__.py](vnpy/event/__init__.py)
- [vnpy/event/engine.py](vnpy/event/engine.py)
- [vnpy/rpc/__init__.py](vnpy/rpc/__init__.py)
- [vnpy/rpc/client.py](vnpy/rpc/client.py)
- [vnpy/rpc/common.py](vnpy/rpc/common.py)
- [vnpy/rpc/server.py](vnpy/rpc/server.py)
- [vnpy/trader/app.py](vnpy/trader/app.py)

</details>



This page documents VeighNa's RPC (Remote Procedure Call) framework and distributed deployment patterns. The RPC system enables separating trading engines from client applications across processes or machines, supporting scalable and fault-tolerant production deployments by overcoming Python's Global Interpreter Lock (GIL) limitations.

**Scope**: This page covers the `vnpy.rpc` module (`RpcClient`, `RpcServer`), communication patterns (request-reply, publish-subscribe), heartbeat mechanisms, and distributed architecture patterns.

---

## Architecture Overview

VeighNa's RPC framework uses ZeroMQ as the underlying messaging library, implementing two communication patterns: **request-reply** for synchronous function calls and **publish-subscribe** for event streaming. This architecture allows a single server process to manage exchange connections while multiple client processes handle strategy logic or monitoring.

### RPC Communication Model

```mermaid
graph TB
    subgraph "ServerProcess [vnpy/rpc/server.py]"
        RPC_S["RpcServer"]
        FUNC_MAP["_functions dict"]
        REP_SOCK["zmq.REP Socket"]
        PUB_SOCK["zmq.PUB Socket"]
        
        RPC_S -->|"maintains"| FUNC_MAP
        RPC_S -->|"binds"| REP_SOCK
        RPC_S -->|"binds"| PUB_SOCK
    end
    
    subgraph "ClientProcess [vnpy/rpc/client.py]"
        RPC_C["RpcClient"]
        REQ_SOCK["zmq.REQ Socket"]
        SUB_SOCK["zmq.SUB Socket"]
        DORPC["dorpc function"]
        
        RPC_C -->|"manages"| REQ_SOCK
        RPC_C -->|"manages"| SUB_SOCK
        RPC_C -->|"wraps via __getattr__"| DORPC
    end
    
    REQ_SOCK -->|"REQ: [name, args, kwargs]"| REP_SOCK
    REP_SOCK -->|"REP: [bool, result/traceback]"| REQ_SOCK
    
    PUB_SOCK -.->|"PUB: [topic, data]"| SUB_SOCK
    PUB_SOCK -.->|"Heartbeat: HEARTBEAT_TOPIC"| SUB_SOCK

    classDef entity fill:#fff,stroke:#333,stroke-width:2px;
    class RPC_S,RPC_C,REP_SOCK,PUB_SOCK,REQ_SOCK,SUB_SOCK entity;
```

**Sources**: [vnpy/rpc/server.py:16-36](), [vnpy/rpc/client.py:30-54](), [vnpy/rpc/common.py:12-14]()

---

## Core Components

### RpcServer Class
The `RpcServer` class implements the server-side RPC functionality. It uses a `zmq.REP` socket to handle synchronous requests and a `zmq.PUB` socket for broadcasting data.

| Component | Code Reference | Description |
|:---|:---|:---|
| **Function Registry** | `self._functions` [vnpy/rpc/server.py:26]() | A dictionary mapping function names to callable objects. |
| **Request Handler** | `run()` [vnpy/rpc/server.py:95-131]() | A worker thread that polls the `zmq.REP` socket, executes registered functions, and returns results. |
| **Heartbeat** | `check_heartbeat()` [vnpy/rpc/server.py:147-158]() | Periodically publishes a heartbeat signal every 10 seconds. |

**Key Methods**:
- `register(func: Callable)`: Registers a local function to be exposed to clients [vnpy/rpc/server.py:141-146]().
- `publish(topic: str, data: object)`: Sends data to all subscribed clients via the `zmq.PUB` socket [vnpy/rpc/server.py:132-140]().
- `start(rep_address, pub_address)`: Binds sockets and starts the worker thread [vnpy/rpc/server.py:51-75]().

**Sources**: [vnpy/rpc/server.py:16-158]()

### RpcClient Class
The `RpcClient` class provides a proxy interface for remote interaction. It uses `__getattr__` to dynamically create remote call wrappers.

| Component | Code Reference | Description |
|:---|:---|:---|
| **Dynamic Proxy** | `__getattr__()` [vnpy/rpc/client.py:60-93]() | Intercepts method calls and routes them through `dorpc` to the server. |
| **Event Receiver** | `run()` [vnpy/rpc/client.py:138-167]() | Worker thread that polls the `zmq.SUB` socket for incoming data or heartbeats. |
| **Timeout Logic** | `dorpc` [vnpy/rpc/client.py:65-93]() | Uses `zmq.Socket.poll()` to wait for a response, defaulting to a 30-second timeout. |

**Key Methods**:
- `subscribe_topic(topic: str)`: Sets ZeroMQ subscription filters [vnpy/rpc/client.py:174-182]().
- `callback(topic: str, data: Any)`: Abstract method that must be implemented to process pushed data [vnpy/rpc/client.py:168-173]().
- `on_disconnected()`: Triggered if no heartbeat is received within 30 seconds [vnpy/rpc/client.py:183-188]().

**Sources**: [vnpy/rpc/client.py:30-188](), [vnpy/rpc/common.py:12-14]()

---

## Data Flow and Implementation

### Request-Reply Pattern (Synchronous)
When a client calls a method on the `RpcClient` instance, it is serialized and sent to the server's `zmq.REP` socket.

```mermaid
sequenceDiagram
    participant Client as "RpcClient (client.py)"
    participant Server as "RpcServer (server.py)"
    
    Note over Client: call .add(1, 3)
    Client->>Client: "__getattr__('add') returns dorpc"
    Client->>Server: "zmq_req.send_pyobj(['add', (1, 3), {}])"
    Server->>Server: "func = self._functions['add']"
    Server->>Server: "result = func(1, 3)"
    Server->>Client: "zmq_rep.send_pyobj([True, 4])"
    Note over Client: returns 4
```

**Implementation Citations**:
- Client sends request: [vnpy/rpc/client.py:77-77]()
- Server receives and executes: [vnpy/rpc/server.py:108-120]()
- Server sends response: [vnpy/rpc/server.py:126-126]()
- Client receives and returns: [vnpy/rpc/client.py:85-89]()

**Sources**: [vnpy/rpc/client.py:60-93](), [vnpy/rpc/server.py:95-131]()

### Publish-Subscribe Pattern (Asynchronous)
The server can push updates (like market ticks or order status) to all connected clients without a direct request.

```mermaid
sequenceDiagram
    participant Server as "RpcServer (server.py)"
    participant Client as "RpcClient (client.py)"
    
    Server->>Server: "publish('tick', data)"
    Server->>Client: "zmq_pub.send_pyobj(['tick', data])"
    Client->>Client: "run() receives multipart frames"
    Client->>Client: "callback('tick', data)"
```

**Implementation Citations**:
- Server publishes: [vnpy/rpc/server.py:132-140]()
- Client thread receives: [vnpy/rpc/client.py:138-163]()
- Client triggers callback: [vnpy/rpc/client.py:168-173]()

**Sources**: [vnpy/rpc/server.py:132-140](), [vnpy/rpc/client.py:138-173]()

---

## Distributed Deployment Patterns

### Client-Server Example
A typical deployment involves a server binding to all network interfaces (`*`) and clients connecting to the server's IP.

#### Server Setup
```python
# From examples/simple_rpc/test_server.py
class TestServer(RpcServer):
    def __init__(self):
        super().__init__()
        self.register(self.add)

    def add(self, a, b):
        return a + b

ts = TestServer()
ts.start("tcp://*:2014", "tcp://*:4102")
```
**Sources**: [examples/simple_rpc/test_server.py:10-36]()

#### Client Setup
```python
# From examples/simple_rpc/test_client.py
class TestClient(RpcClient):
    def callback(self, topic: str, data: Any):
        print(f"Received: {topic} {data}")

tc = TestClient()
tc.subscribe_topic("") # Subscribe to all
tc.start("tcp://localhost:2014", "tcp://localhost:4102")
print(tc.add(1, 3)) # Remote call
```
**Sources**: [examples/simple_rpc/test_client.py:10-34]()

### Connection Protocols
The framework supports different ZeroMQ transport protocols via the address string:
- **TCP**: `tcp://127.0.0.1:2014` (Cross-network or local) [docs/community/app/rpc_service.md:65-67]()
- **IPC**: `ipc://vnpy_rpc` (Local inter-process, Linux only, lower latency) [docs/community/app/rpc_service.md:68-71]()

**Sources**: [docs/community/app/rpc_service.md:44-73]()

---

## Reliability and Timeouts

### Heartbeat Mechanism
To detect network failures or server crashes, the system uses a heartbeat:
1. **Server**: Sends `HEARTBEAT_TOPIC` every `HEARTBEAT_INTERVAL` (10s) [vnpy/rpc/server.py:147-158](), [vnpy/rpc/common.py:12-14]().
2. **Client**: The `run()` loop polls the sub socket with a `pull_tolerance` of `HEARTBEAT_TOLERANCE` (30s) [vnpy/rpc/client.py:138-147]().
3. **Disconnection**: If no data (including heartbeats) is received within the tolerance, `on_disconnected()` is called [vnpy/rpc/client.py:183-188]().

### Remote Exceptions
If the server-side function raises an exception, the `RpcServer` captures the traceback and sends it to the client [vnpy/rpc/server.py:118-126](). The `RpcClient` then raises a `RemoteException` locally with the server's error message [vnpy/rpc/client.py:88-91]().

**Sources**: [vnpy/rpc/client.py:12-28](), [vnpy/rpc/server.py:95-131](), [vnpy/rpc/common.py:12-14]()

---

# Page: Data Management and Storage

# Data Management and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/data_manager.md](docs/community/app/data_manager.md)
- [docs/community/app/data_recorder.md](docs/community/app/data_recorder.md)
- [examples/data_recorder/data_recorder.py](examples/data_recorder/data_recorder.py)
- [examples/download_bars/download_bars.ipynb](examples/download_bars/download_bars.ipynb)
- [vnpy/trader/database.py](vnpy/trader/database.py)
- [vnpy/trader/datafeed.py](vnpy/trader/datafeed.py)
- [vnpy/trader/optimize.py](vnpy/trader/optimize.py)
- [vnpy/trader/setting.py](vnpy/trader/setting.py)

</details>



This page documents VeighNa's data storage and retrieval infrastructure, covering database abstraction layers, external data service integrations, configuration-driven driver loading, and the applications that orchestrate real-time data recording and historical data management.

## Overview and Core Abstractions

VeighNa separates trading logic from physical storage and data acquisition by employing abstract interfaces. The system relies on two primary registry modules: `vnpy.trader.database` and `vnpy.trader.datafeed`. These modules use a dynamic loading factory pattern driven by `SETTINGS`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        AppLayer["Trading Applications & Backtesting"]
        DBLayer["Database Abstraction Layer"]
        FeedLayer["Data Feed Integration"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        MainEngine[MainEngine] --> GetDB["get_database()"]
        MainEngine --> GetFeed["get_datafeed()"]
        GetDB --> BaseDB["BaseDatabase"]
        GetFeed --> BaseFeed["BaseDatafeed"]
        BaseDB --> SqliteMod["vnpy_sqlite.Database"]
        BaseFeed --> RqdataMod["vnpy_rqdata.Datafeed"]
    end

    AppLayer -.-> MainEngine
    DBLayer -.-> BaseDB
    FeedLayer -.-> BaseFeed
```
Sources: [vnpy/trader/database.py:56-165](), [vnpy/trader/datafeed.py:14-74]()

## Database Management System (`BaseDatabase`)

The `BaseDatabase` abstract class defines the contract for persisting and retrieving structured market records (`BarData` and `TickData`).

### Key Interface Methods and Data Structures
- `save_bar_data(bars: list[BarData], stream: bool)`: Persists bar series [vnpy/trader/database.py:62-66]().
- `save_tick_data(ticks: list[TickData], stream: bool)`: Persists tick series [vnpy/trader/database.py:69-73]().
- `load_bar_data(...)`: Queries historical bars within a date range [vnpy/trader/database.py:76-87]().
- `load_tick_data(...)`: Queries historical ticks within a date range [vnpy/trader/database.py:90-97]().
- `get_bar_overview()`: Returns metadata summaries wrapped in `BarOverview` instances [vnpy/trader/database.py:30-41, 126-130]().

### Timezone Normalization
To prevent drift across distributed systems, `convert_tz()` adjusts incoming `datetime` objects to the target timezone specified by `SETTINGS["database.timezone"]` before stripping the tzinfo payload for database insertion [vnpy/trader/database.py:18-26]().

### Dynamic Driver Loading
`get_database()` inspects `SETTINGS["database.name"]`, attempts to import `f"vnpy_{database_name}"`, and falls back to `vnpy_sqlite` if the specific database driver package is absent [vnpy/trader/database.py:143-165]().

```mermaid
graph TD
    Start[get_database()] --> ReadSetting["Read SETTINGS['database.name']"]
    ReadSetting --> ImportModule["import_module('vnpy_' + database_name)"]
    ImportModule -->|Success| InitCustom["Return module.Database()"]
    ImportModule -->|ModuleNotFoundError| Fallback["import_module('vnpy_sqlite')"]
    Fallback --> InitSqlite["Return sqlite.Database()"]
```
Sources: [vnpy/trader/database.py:18-26](), [vnpy/trader/database.py:143-165]()

Sources: [vnpy/trader/database.py:1-165]()

## Data Feed System (`BaseDatafeed`)

The `BaseDatafeed` class provides a unified query layer for fetching historical market data from institutional or third-party providers [vnpy/trader/datafeed.py:14-38]().

### Interface Architecture
- `init(output: Callable)`: Establishes and verifies connection tokens [vnpy/trader/datafeed.py:19-23]().
- `query_bar_history(req: HistoryRequest)`: Fetches `BarData` lists based on a `HistoryRequest` specification [vnpy/trader/datafeed.py:25-30]().
- `query_tick_history(req: HistoryRequest)`: Fetches `TickData` lists [vnpy/trader/datafeed.py:32-37]().

`get_datafeed()` handles lazy initialization, returning a default no-op `BaseDatafeed` instance if `SETTINGS["datafeed.name"]` is unassigned [vnpy/trader/datafeed.py:43-74]().

Sources: [vnpy/trader/datafeed.py:1-74]()

## Data Recording and Management Apps

VeighNa packages production tools into standard application modules: `DataRecorder` for real-time capture and `DataManager` for historical maintenance.

### DataRecorder (`vnpy_datarecorder`)
`RecorderEngine` hooks into the `EventEngine` to ingest live market events (`EVENT_TICK`, `EVENT_BAR`) from connected gateways and batches writes to `BaseDatabase`.

```mermaid
graph TB
    subgraph "EventExecutionSpace"
        Gateway[BaseGateway] -->|EVENT_TICK / EVENT_BAR| EventEngine[EventEngine]
        EventEngine -->|Dispatch| RecorderEngine[RecorderEngine]
        RecorderEngine -->|Batch Queue| QueueBuffer[Internal Buffer]
        QueueBuffer -->|Periodic Flush| BaseDatabase[BaseDatabase.save_bar_data]
    end
```
Sources: [examples/data_recorder/data_recorder.py:75-112](), [vnpy/trader/database.py:62-73]()

### DataManager (`vnpy_datamanager`)
`DataManagerApp` provides a graphical user interface via Qt widgets to execute:
- **CSV Data Import/Export**: Parses custom headers and maps time columns using standard `datetime` formatting strings [docs/community/app/data_manager.md:79-152]().
- **Data Downloads**: Triggers `BaseDatafeed.query_bar_history()` and bulk-inserts records via `BaseDatabase` [docs/community/app/data_manager.md:37-68]().
- **Overview Refresh**: Invokes `BaseDatabase.get_bar_overview()` to summarize database health [docs/community/app/data_manager.md:123-126]().

Sources: [docs/community/app/data_manager.md:1-192](), [docs/community/app/data_recorder.md:1-69]()

## Optimization Framework

The parameter tuning engine located in `vnpy/trader/optimize.py` uses multi-processing and genetic algorithms to evaluate strategies against historical database slices [vnpy/trader/optimize.py:1-275]().

### OptimizationSetting
`OptimizationSetting` manages parameter spaces, validating step sizes and boundaries before constructing full Cartesian product grids via `generate_settings()` [vnpy/trader/optimize.py:32-95]().

### Execution Engines
- **Brute Force (`run_bf_optimization`)**: Executes evaluation tasks concurrently using `ProcessPoolExecutor` with a `spawn` multiprocessing context [vnpy/trader/optimize.py:116-148]().
- **Genetic Algorithm (`run_ga_optimization`)**: Integrates the `deap` library, registering individuals, mutation operators (`mutate_individual`), crossover (`tools.cxTwoPoint`), and population generators [vnpy/trader/optimize.py:150-216]().

Sources: [vnpy/trader/optimize.py:32-216]()

## Configuration Summary

The global `SETTINGS` dictionary governs database and datafeed behaviors. These options can be set programmatically or loaded from `vt_setting.json` [vnpy/trader/setting.py:11-43]().

| Setting Key | Default Type | Description |
|:--- |:--- |:--- |
| `database.name` | `str` | Active database driver identifier (e.g. `sqlite`, `mysql`, `taos`) [vnpy/trader/setting.py:32]() |
| `database.database` | `str` | Target schema name or local file path [vnpy/trader/setting.py:33]() |
| `database.timezone` | `str` | Localized timezone string applied by `convert_tz()` [vnpy/trader/setting.py:31]() |
| `datafeed.name` | `str` | Active historical data service provider [vnpy/trader/setting.py:27]() |
| `datafeed.username` | `str` | API license account or identifier [vnpy/trader/setting.py:28]() |

Sources: [vnpy/trader/setting.py:11-43]()

---

# Page: Risk Management System

# Risk Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/risk_manager.md](docs/community/app/risk_manager.md)
- [docs/fusion/strategy/fusion_risk.md](docs/fusion/strategy/fusion_risk.md)

</details>



## Purpose and Scope

The Risk Management System (`vnpy_riskmanager`) provides pre-trade risk control capabilities for VeighNa trading applications [docs/community/app/risk_manager.md:1-5](). It implements a framework for intercepting and validating order requests via `RuleTemplate` before they are sent to exchanges [docs/community/app/risk_manager.md:5](), enabling traders to enforce trading discipline, control operational risk, and comply with regulatory requirements such as flow control, size limits, and position ceilings [docs/community/app/risk_manager.md:7-14]().

This document covers the `RiskManagerApp` architecture, built-in risk rules (`ActiveOrderRule`, `DailyLimitRule`, `DuplicateOrderRule`, `OrderSizeRule`, `OrderValidityRule`), custom rule development using `RuleTemplate`, file-system loading, Cython acceleration, and UI configuration persistence [docs/community/app/risk_manager.md:1-248]().

**Sources:** [docs/community/app/risk_manager.md:1-14](), [docs/fusion/strategy/fusion_risk.md:1-13]()

---

## System Architecture and Component Integration

The Risk Manager operates as an application module (`RiskManagerApp`) registered onto the `MainEngine` [docs/community/app/risk_manager.md:27-31](). It instantiates a `RiskEngine` which hooks into the order-routing pipeline [docs/community/app/risk_manager.md:130-224](). Every order issued via `MainEngine.send_order()` must pass the `check_allowed()` validation across all active rules before being forwarded to the underlying gateway API [docs/community/app/risk_manager.md:162-171]().

### Diagram: Risk Management Code Entity Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        RiskManagerApp["RiskManagerApp"]
        RiskEngine["RiskEngine"]
        RuleTemplate["RuleTemplate"]
    end
    
    subgraph "Built-in and Custom Rules"
        ActiveOrderRule["ActiveOrderRule"]
        DailyLimitRule["DailyLimitRule"]
        DuplicateOrderRule["DuplicateOrderRule"]
        OrderSizeRule["OrderSizeRule"]
        OrderValidityRule["OrderValidityRule"]
        CustomRule["User Custom Rule"]
    end
    
    subgraph "Core Execution"
        MainEngine["MainEngine"]
        EventEngine["EventEngine"]
    end

    MainEngine -->|add_app| RiskManagerApp
    RiskManagerApp -->|instantiates| RiskEngine
    RuleTemplate -->|subclassed by| ActiveOrderRule
    RuleTemplate -->|subclassed by| DailyLimitRule
    RuleTemplate -->|subclassed by| DuplicateOrderRule
    RuleTemplate -->|subclassed by| OrderSizeRule
    RuleTemplate -->|subclassed by| OrderValidityRule
    RuleTemplate -->|subclassed by| CustomRule
    RiskEngine -->|delegates check_allowed| ActiveOrderRule
    RiskEngine -->|delegates check_allowed| DailyLimitRule
    RiskEngine -->|delegates check_allowed| DuplicateOrderRule
    RiskEngine -->|delegates check_allowed| OrderSizeRule
    RiskEngine -->|delegates check_allowed| OrderValidityRule
    RiskEngine -->|delegates check_allowed| CustomRule
    EventEngine -->|EVENT_ORDER / EVENT_TRADE| RiskEngine
```

**Sources:** [docs/community/app/risk_manager.md:27-31](), [docs/community/app/risk_manager.md:132-188]()

---

## Built-in Risk Rules

The module includes five standard risk rules covering regulatory and operational pre-trade validation [docs/community/app/risk_manager.md:7-14]().

### ActiveOrderRule (活动委托检查)
Limits the maximum number of concurrent active orders (submitted, unfilled, or partially filled) [docs/community/app/risk_manager.md:53-55](). When `active_order_count` reaches `active_order_limit` (default: `50`), subsequent orders are blocked until existing orders reach terminal states [docs/community/app/risk_manager.md:57-65]().

### DailyLimitRule (每日上限检查)
Monitors daily cumulative counts for orders, cancellations, and trades across two dimensions: system-wide totals and individual contracts (`vt_symbol`) [docs/community/app/risk_manager.md:69-89](). Limits include `total_order_limit`, `total_cancel_limit`, `total_trade_limit`, `contract_order_limit`, `contract_cancel_limit`, and `contract_trade_limit` [docs/community/app/risk_manager.md:71-78]().

### DuplicateOrderRule (重复报单检查)
Prevents strategies from flooding the exchange with identical order requests in rapid succession [docs/community/app/risk_manager.md:91-95](). Orders are formatted into a signature string containing symbol, type, direction, offset, volume, and price [docs/community/app/risk_manager.md:95](). If repetitions exceed `duplicate_order_limit` (default: `10`), orders are rejected [docs/community/app/risk_manager.md:97-105]().

### OrderSizeRule (委托规模检查)
Enforces single-order quantity (`order_volume_limit`, default `500`) and nominal value (`order_value_limit`, default `1,000,000`) checks [docs/community/app/risk_manager.md:107-115](). Nominal value is computed as `volume * price * contract_multiplier` when contract cache is available [docs/community/app/risk_manager.md:116]().

### OrderValidityRule (委托指令检查)
Validates structural correctness of orders before transmission: checks contract existence, price tick precision (`pricetick`), and volume range bounds (`min_volume`, `max_volume`) [docs/community/app/risk_manager.md:118-126](). It contains no user-configurable parameters and is active by default [docs/community/app/risk_manager.md:126]().

**Sources:** [docs/community/app/risk_manager.md:51-127]()

---

## Custom Rule Development and Execution

Users can implement custom pre-trade checks by subclassing `RuleTemplate` from `vnpy_riskmanager.template` [docs/community/app/risk_manager.md:130-137]().

### Diagram: Custom Rule Data Flow and Event Callbacks

```mermaid
sequenceDiagram
    participant User as Trader / Strategy
    participant ME as MainEngine
    participant RE as RiskEngine
    participant RT as RuleTemplate (CustomRule)
    participant EE as EventEngine

    User->>ME: send_order(req)
    ME->>RE: check_order_request(req)
    loop For each active rule
        RE->>RT: check_allowed(req, gateway_name)
        RT-->>RE: True (Pass) or False (Block)
    end
    alt Rule Passed
        RE->>ME: Forward Order to Gateway
    else Rule Blocked
        RE->>User: Log Interception & Popup/Audio Notification
    end
    
    EE->>RE: EVENT_ORDER / EVENT_TRADE / EVENT_TICK
    RE->>RT: on_order(order) / on_trade(trade) / on_tick(tick) / on_timer()
    Note over RT: Update internal state counters & put_event()
```

### Implementing `RuleTemplate`
Custom rules define `parameters`, `variables`, and implement `check_allowed()` alongside optional event hooks (`on_order`, `on_trade`, `on_tick`, `on_timer`) [docs/community/app/risk_manager.md:141-188]().

- **Placement**: Custom rule files must be placed in the runtime `rules` directory (parallel to the `.vntrader` folder, e.g., `C:\Users\<User>\rules`) [docs/community/app/risk_manager.md:206-216]().
- **Naming Convention**: Class names must end with `Rule` (e.g., `MyCustomRule`) to be discovered [docs/community/app/risk_manager.md:220-222]().
- **Cython Acceleration**: High-frequency rules can be compiled into `.pyd` or `.so` binaries. `RiskEngine` automatically scans `*.py`, `*.pyd`, and `*.so` files in the rules directory [docs/community/app/risk_manager.md:227-232]().

**Sources:** [docs/community/app/risk_manager.md:130-232]()

---

## Configuration Persistence and UI Integration

The `RiskManager` user interface is accessed via the menu bar under `【功能】 -> 【交易风控】` or the application button bar [docs/community/app/risk_manager.md:33-35]().

- **Parameter Persistence**: Modified parameters are serialized and saved automatically to `risk_manager_setting.json` inside the runtime `.vntrader` directory [docs/community/app/risk_manager.md:246-246]().
- **Interception Handling**: When a rule blocks an order, `RiskEngine` logs the reason to the MainEngine log panel, triggers a Windows system tray notification (30-second duration), and plays a system alert sound [docs/community/app/risk_manager.md:45-49]().

**Sources:** [docs/community/app/risk_manager.md:33-49](), [docs/community/app/risk_manager.md:233-248]()

---

# Page: VeighNa Fusion — Packaged Trading Terminal

# VeighNa Fusion — Packaged Trading Terminal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fusion/agent/fusion_agent_config.md](docs/fusion/agent/fusion_agent_config.md)
- [docs/fusion/agent/fusion_agent_intro.md](docs/fusion/agent/fusion_agent_intro.md)
- [docs/fusion/info/fusion_ctp.md](docs/fusion/info/fusion_ctp.md)
- [docs/fusion/info/fusion_install.md](docs/fusion/info/fusion_install.md)
- [docs/fusion/info/fusion_introduction.md](docs/fusion/info/fusion_introduction.md)
- [docs/fusion/info/fusion_login.md](docs/fusion/info/fusion_login.md)
- [docs/fusion/info/fusion_trader.md](docs/fusion/info/fusion_trader.md)
- [docs/fusion/strategy/fusion_backtester.md](docs/fusion/strategy/fusion_backtester.md)
- [docs/fusion/strategy/fusion_cta.md](docs/fusion/strategy/fusion_cta.md)
- [docs/fusion/strategy/fusion_data.md](docs/fusion/strategy/fusion_data.md)
- [docs/fusion/strategy/fusion_datahub.md](docs/fusion/strategy/fusion_datahub.md)
- [docs/fusion/strategy/index.rst](docs/fusion/strategy/index.rst)

</details>



VeighNa Fusion is a specialized Windows-only quantitative trading and intelligent research terminal designed for futures brokerage clients [docs/fusion/info/fusion_introduction.md:1-3](). Unlike the community edition, which focuses on framework extensibility, Fusion provides a streamlined, installer-based experience with a single `CTP` gateway, built-in AI-assisted research capabilities (Zhice/智策), and a structured workflow for moving from strategy concepts to execution [docs/fusion/info/fusion_introduction.md:3-5]().

Sources: [docs/fusion/info/fusion_introduction.md:1-5]()

## 1. Installation, Login, and Main UI Layout

VeighNa Fusion is delivered as a standard Windows installation package (`.exe`), eliminating the need for users to manually configure Python environments or install dependencies via command lines [docs/fusion/info/fusion_install.md:1-3](). It is optimized for Windows 10 and 11 environments [docs/fusion/info/fusion_install.md:5-11]().

### Differences from Other Editions

| Feature | Community Edition | Elite Edition | Fusion Edition |
| :--- | :--- | :--- | :--- |
| **Platform** | Cross-platform (Win/Linux/Mac) | Windows | Windows |
| **Delivery** | Source code / `pip` | Packaged software | Packaged software |
| **Gateways** | Multi-gateway support | Multi-gateway support | Single CTP Gateway |
| **AI Support** | Manual integration | Advanced modules | Integrated "Zhice" Workflow |
| **Target User** | Developers / Customizers | Professional traders | Brokerage retail/entry quant |

### Login and UI Components
Upon launching via the desktop shortcut `VeighNa Fusion`, users must log in with credentials provided by their futures broker, agree to the user agreement and privacy policy, and optionally update passwords on first login [docs/fusion/info/fusion_install.md:33-44](), [docs/fusion/info/fusion_login.md:1-51]().

The main interface is divided into system menus (`【系统】`), function menus (`【功能】`), Zhice menus (`【智策】`), help menus (`【帮助】`), and key monitoring components (Log, Trading, Orders, Trades, Positions, Account) [docs/fusion/info/fusion_trader.md:17-81]().

Sources: [docs/fusion/info/fusion_install.md:1-44](), [docs/fusion/info/fusion_login.md:1-51](), [docs/fusion/info/fusion_trader.md:1-85](), [docs/fusion/info/fusion_introduction.md:44-53]()

## 2. CTP Connectivity and Core Trading Workflow

The terminal centralizes market data, manual trading, and automated strategy management into a single GUI. The data flow follows the standard VeighNa event-driven model but is restricted to the CTP protocol for simplicity.

### CTP Connectivity and Market Data
Connectivity is managed via the `【System】->【Connect CTP】` menu [docs/fusion/info/fusion_ctp.md:16-20](). Once connected, internal states populate the UI components:
1.  **Contract Query:** Users must wait for the "Contract query successful" log before searching for symbols [docs/fusion/info/fusion_ctp.md:28-31]().
2.  **Market Data:** Subscribing to a symbol requires the Exchange and Symbol code; tick fields (bid/ask, last price) update automatically upon successful subscription [docs/fusion/info/fusion_ctp.md:40-52]().
3.  **Order Execution:** Manual orders are placed through the Trading Widget, supporting standard fields like Direction, Offset, Price, and Volume [docs/fusion/info/fusion_ctp.md:55-65]().

### System Architecture Diagram
The following diagram illustrates the relationship between the Fusion UI components and the underlying trading engine.

**Fusion Terminal Component Mapping**
```mermaid
graph TD
    subgraph "UI Space (Qt Widgets)"
        Main["MainWindow"]
        LogW["LogWidget"]
        TradeW["TradingWidget"]
        OrderW["OrderMonitor"]
        PosW["PositionMonitor"]
    end

    subgraph "Engine Space (vnpy.trader.engine)"
        ME["MainEngine"]
        OE["OmsEngine"]
        EE["EventEngine"]
    end

    subgraph "Gateway Space"
        CTP["CtpGateway"]
    end

    Main --> ME
    ME --> EE
    ME --> OE
    ME --> CTP
    CTP -- "OrderData/TradeData" --> EE
    EE -- "EVENT_LOG" --> LogW
    EE -- "EVENT_ORDER" --> OrderW
    EE -- "EVENT_POSITION" --> PosW
    TradeW -- "send_order()" --> ME
```
Sources: [docs/fusion/info/fusion_trader.md:69-85](), [docs/fusion/info/fusion_ctp.md:16-75]()

## 3. Data Center and History Data Management

Reliable data is essential for backtesting and strategy initialization. Fusion provides both the `Data Center` (数据中心) and `Data Management` (数据管理) modules.

### Data Center Workflow
The Data Center allows users to download 1-minute historical data for domestic futures from official data services and rebuild continuous contracts [docs/fusion/info/fusion_datahub.md:1-5]().
*   **Load Varieties (`加载品种`):** Fetches available exchanges and products [docs/fusion/info/fusion_datahub.md:33-35]().
*   **Download & Store (`下载入库`):** Downloads historical minute bars by exchange, product, and date range into the local database [docs/fusion/info/fusion_datahub.md:47-57]().
*   **Incremental Update (`增量更新`):** Automatically appends new data to existing local product series [docs/fusion/info/fusion_datahub.md:72-76]().
*   **Rebuild Continuous Contracts (`重建连续`):** Generates index (`90`), front-month adjusted continuous (`91`), and back-month adjusted continuous (`92`) contracts from raw month contracts [docs/fusion/info/fusion_datahub.md:88-102]().

Sources: [docs/fusion/info/fusion_datahub.md:1-138](), [docs/fusion/info/fusion_data.md:1-65]()

## 4. CTA Strategy Engine and Backtesting

VeighNa Fusion integrates a robust CTA Strategy engine and Backtesting module to support quantitative trading workflows [docs/fusion/strategy/fusion_cta.md:1-15](), [docs/fusion/strategy/fusion_backtester.md:1-15]().

### CTA Strategy Execution
*   **Strategy Instances:** Users configure strategy parameters, target contracts, and execution states via `【功能】->【CTA策略】` [docs/fusion/strategy/fusion_cta.md:16-36]().
*   **Monitoring:** Real-time variables, logs, and local stop orders are tracked directly in the CTA panel, while orders and fills reflect in the main UI [docs/fusion/strategy/fusion_cta.md:77-90]().

### Backtesting and Optimization
*   **Backtesting Engine:** Configured via `【功能】->【CTA回测】`, accepting strategy class, contract, K-line interval, date ranges, and transaction costs [docs/fusion/strategy/fusion_backtester.md:17-30]().
*   **Performance Metrics:** Evaluates net profit, max drawdown, Sharpe ratio, and trade statistics [docs/fusion/strategy/fusion_backtester.md:34-43]().
*   **Parameter Optimization:** Compares parameter grids to identify stable configurations while guarding against overfitting [docs/fusion/strategy/fusion_backtester.md:53-78]().

Sources: [docs/fusion/strategy/fusion_cta.md:1-104](), [docs/fusion/strategy/fusion_backtester.md:1-82]()

## 5. AI-Powered Alpha Research (Zhice/智策)

The "Zhice" (智策) module is the hallmark of VeighNa Fusion. It acts as a structured research assistant that bridges natural language strategy ideas with executable Python code and backtesting results [docs/fusion/agent/fusion_agent_intro.md:1-17]().

### Configuration
Before starting the workflow, users must configure the AI backend:
*   **AI Service Configuration:** Defines connection parameters (API keys, endpoints) for the LLM [docs/fusion/agent/fusion_agent_config.md:10-18]().
*   **Model Browser:** Allows users to select from available models optimized for different tasks like logic extraction or code generation [docs/fusion/agent/fusion_agent_config.md:22-32]().

### The Zhice Workflow
The workflow is a linear progression designed to minimize manual coding errors:
1.  **Idea Input:** Natural language description of the strategy [docs/fusion/agent/fusion_agent_intro.md:7-15]().
2.  **Logic Generation:** The AI extracts structured entry/exit/risk conditions [docs/fusion/agent/fusion_agent_intro.md:8-16]().
3.  **Code Generation:** Generates a `CtaTemplate` compliant Python class [docs/fusion/agent/fusion_agent_intro.md:32-38]().
4.  **Code Check:** Static analysis to identify syntax errors [docs/fusion/agent/fusion_agent_intro.md:35-39]().
5.  **Backtesting:** Automatic execution against historical data [docs/fusion/agent/fusion_agent_intro.md:37-40]().
6.  **Parameter Optimization:** AI suggests relevant parameter ranges and executes optimization runs [docs/fusion/agent/fusion_agent_intro.md:38-40]().
7.  **Finalization:** Final code is prepared for deployment [docs/fusion/agent/fusion_agent_intro.md:38-40]().

### Natural Language to Code Entity Mapping
This diagram shows how the Zhice workflow transforms human concepts into technical objects within the VeighNa ecosystem.

**Zhice Strategy Transformation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Idea["StrategyIdea(Text)"]
        Logic["StructuredLogic(Rules)"]
    end

    subgraph "AI Agent Engine"
        Agent["ZhiceAgent"]
        Parser["LogicParser"]
    end

    subgraph "Code Entity Space"
        Class["CtaTemplateClass"]
        Params["StrategyParameters(dict)"]
        File["StrategyPythonFile"]
    end

    Idea --> Agent
    Agent --> Logic
    Logic --> Parser
    Parser --> Class
    Class --> Params
    Params --> File
```
Sources: [docs/fusion/agent/fusion_agent_intro.md:1-69](), [docs/fusion/agent/fusion_agent_config.md:1-58]()

## 6. Risk Management and Safeguards

Fusion includes a dedicated `RiskManager` module to prevent "fat-finger" errors and algorithmic runaway [docs/fusion/strategy/fusion_risk.md:1-14]().

### Key Risk Controls
*   **Flow Control:** Limits the number of orders sent per second/minute [docs/fusion/strategy/fusion_risk.md:19-22]().
*   **Order Size Limits:** Sets a maximum volume for any single `OrderRequest` [docs/fusion/strategy/fusion_risk.md:23]().
*   **Active Order Cap:** Limits the total number of working orders to prevent excessive market exposure [docs/fusion/strategy/fusion_risk.md:25]().
*   **Cancellation Limits:** Tracks the number of cancellations per contract to avoid exchange penalties [docs/fusion/strategy/fusion_risk.md:26]().

Sources: [docs/fusion/strategy/fusion_risk.md:1-56]()

---

# Page: VeighNa Elite Edition

# VeighNa Elite Edition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/info/datafeed.md](docs/community/info/datafeed.md)
- [docs/community/info/veighna_trader.md](docs/community/info/veighna_trader.md)
- [docs/elite/extension/elite_algotrading.md](docs/elite/extension/elite_algotrading.md)
- [docs/elite/extension/elite_dingtalk.md](docs/elite/extension/elite_dingtalk.md)
- [docs/elite/extension/elite_feishu.md](docs/elite/extension/elite_feishu.md)
- [docs/elite/extension/elite_ladder.md](docs/elite/extension/elite_ladder.md)
- [docs/elite/info/elite_lab.md](docs/elite/info/elite_lab.md)
- [docs/elite/info/elite_trader.md](docs/elite/info/elite_trader.md)
- [docs/elite/strategy/elite_ctastrategy.md](docs/elite/strategy/elite_ctastrategy.md)
- [docs/elite/strategy/elite_function.md](docs/elite/strategy/elite_function.md)
- [docs/elite/strategy/elite_optionstrategy.md](docs/elite/strategy/elite_optionstrategy.md)
- [docs/elite/strategy/elite_portfoliostrategy.md](docs/elite/strategy/elite_portfoliostrategy.md)
- [docs/elite/strategy/elite_spreadtrading.md](docs/elite/strategy/elite_spreadtrading.md)

</details>



## Purpose and Scope

VeighNa Elite Edition is a commercial, production-grade extension suite built upon the open-source VeighNa quantitative trading framework. It is engineered for professional traders, proprietary trading desks, and quantitative funds requiring high performance, multi-account isolation, advanced multi-asset spread/option pricing, and robust execution algorithms. This document covers the architecture of the Elite Trader terminal, elite strategy subsystems (CTA, Portfolio, Spread, Option), execution algorithms, real-time enterprise notifications (Feishu and DingTalk), and provides a technical comparison against the VeighNa Community Edition.

---

## 1. Elite Trader Terminal and Configuration Management

The VeighNa Elite Trader terminal (`docs/elite/info/elite_trader.md` [docs/elite/info/elite_trader.md:1-25]()) extends the standard GUI launcher with secure user authentication, multi-account routing, and unified configuration persistence (`.vntrader` directory).

```mermaid
graph TD
    subgraph "Elite Trader UI Layer"
        A["MainWindow"] --> B["GlobalConfigDialog"]
        A --> C["LoginDialog"]
    end
    subgraph "Core Engines"
        C --> D["MainEngine"]
        D --> E["LogEngine"]
        D --> F["OmsEngine"]
    end
    subgraph "External Channels & Storage"
        E --> G["Feishu Webhook"]
        E --> H["DingTalk Webhook"]
        D --> I[".vntrader/setting.json"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Elite Trader Terminal Initialization and Notification Flow.*

### Multi-Account Support and Routing
Elite Edition supports simultaneous login of up to 5 trading accounts (e.g., CTP custom interface instances `CTP1`, `CTP2`) (`docs/elite/info/elite_trader.md` [docs/elite/info/elite_trader.md:236-249]()). Account custom identifiers are registered into `MainEngine`, allowing users to route manual orders or strategy-driven execution through specific gateway handles (`docs/elite/extension/elite_ladder.md` [docs/elite/extension/elite_ladder.md:83-117]()).

Sources: `docs/elite/info/elite_trader.md` [docs/elite/info/elite_trader.md:1-297](), `docs/elite/extension/elite_ladder.md` [docs/elite/extension/elite_ladder.md:1-117]()

---

## 2. Elite Strategy Subsystems

The Elite Edition provides specialized, multi-process strategy engines designed to isolate CPU-intensive computations and leverage multi-core hardware architecture.

### Multi-Process CTA Strategy (`CtaStrategy`)
The CTA module (`docs/elite/strategy/elite_ctastrategy.md` [docs/elite/strategy/elite_ctastrategy.md:1-12]()) uses independent OS processes for each strategy instance, preventing a blocking calculation in one strategy from delaying market data processing for others. 
* **`EliteCtaTemplate`**: Provides built-in theoretical target position maintenance to resolve backtest-to-live discrepancies (`docs/elite/strategy/elite_ctastrategy.md` [docs/elite/strategy/elite_ctastrategy.md:6-11]()).
* **Datafeed Integration**: Automatically synchronizes intraday bar updates via commercial data services (e.g., RQData, Xuntou) during strategy initialization (`docs/elite/strategy/elite_ctastrategy.md` [docs/elite/strategy/elite_ctastrategy.md:96-105]()).
* **Technical Indicators**: Includes a comprehensive suite of TA-Lib mathematical wrappers (`sma`, `ema`, `atr`, `rsi`, `macd`, etc.) (`docs/elite/strategy/elite_function.md` [docs/elite/strategy/elite_function.md:1-399]()).

### Portfolio and Cross-Sectional Strategy (`PortfolioStrategy`)
The Portfolio Strategy engine (`docs/elite/strategy/elite_portfoliostrategy.md` [docs/elite/strategy/elite_portfoliostrategy.md:1-10]()) coordinates multi-asset universes (e.g., comma-separated `vt_symbol` lists like `rb2305.SHFE,hc2305.SHFE`) running across separate worker processes. It supports multi-account capital allocation by binding specific gateway names during strategy instance creation (`docs/elite/strategy/elite_portfoliostrategy.md` [docs/elite/strategy/elite_portfoliostrategy.md:201-224]()).

### Spread Trading System (`SpreadTrading`)
The Spread Trading module (`docs/elite/strategy/elite_spreadtrading.md` [docs/elite/strategy/elite_spreadtrading.md:1-10]()) supports custom mathematical pricing formulas (e.g., $A - B \times C$), active/passive leg configuration, and three execution algorithms:
1. **Taker Algorithm (`SpreadTakerAlgo`)**: Aggressive crossing of the spread order book using price super-charging (`docs/elite/strategy/elite_spreadtrading.md` [docs/elite/strategy/elite_spreadtrading.md:137-150]()).
2. **Maker Algorithm (`SpreadMakerAlgo`)**: Passive limit-order quotation on the spread book with automatic timeout cancellation and re-posting (`docs/elite/strategy/elite_spreadtrading.md` [docs/elite/strategy/elite_spreadtrading.md:1-10]()).
3. **Exchange Algorithm (`SpreadExchange`)**: Direct routing where supported by exchange-native spread instruments (`docs/elite/strategy/elite_spreadtrading.md` [docs/elite/strategy/elite_spreadtrading.md:1-10]()).

### Option Strategy Master (`OptionStrategy`)
The Option Strategy module (`docs/elite/strategy/elite_optionstrategy.md` [docs/elite/strategy/elite_optionstrategy.md:1-10]()) features the `ContractManager` component for loading daily option chain snapshots, multi-layer volatility surface mapping, and Greek letter calculations.

```mermaid
graph TD
    subgraph "Multi-Process Strategy Architecture"
        A["MainEngine (GUI Process)"] -->|IPC / Queue| B["CtaStrategyEngine (Worker Process 1)"]
        A -->|IPC / Queue| C["PortfolioStrategyEngine (Worker Process 2)"]
        A -->|IPC / Queue| D["SpreadTradingEngine (Worker Process 3)"]
        B --> E["EliteCtaTemplate"]
        C --> F["PortfolioStrategyTemplate"]
        D --> G["EliteSpreadStrategyTemplate"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 2: Elite Multi-Process Strategy Architecture and Isolation.*

Sources: `docs/elite/strategy/elite_ctastrategy.md` [docs/elite/strategy/elite_ctastrategy.md:1-214](), `docs/elite/strategy/elite_portfoliostrategy.md` [docs/elite/strategy/elite_portfoliostrategy.md:1-244](), `docs/elite/strategy/elite_spreadtrading.md` [docs/elite/strategy/elite_spreadtrading.md:1-238](), `docs/elite/strategy/elite_optionstrategy.md` [docs/elite/strategy/elite_optionstrategy.md:1-231](), `docs/elite/strategy/elite_function.md` [docs/elite/strategy/elite_function.md:1-475]()

---

## 3. Execution Algorithms and Market Depth Terminal

### Market Depth Trading (Ladder)
The Market Depth application (`docs/elite/extension/elite_ladder.md` [docs/elite/extension/elite_ladder.md:1-117]()) provides a price-ladder (price-dom) interface for intraday manual scalping:
* **Real-time Order Book**: Visualizes sorted price levels with aggregated bid/ask volumes, last traded volume, and active user orders (`docs/elite/extension/elite_ladder.md` [docs/elite/extension/elite_ladder.md:48-58]()).
* **Depth Execution**: Double-clicking price cells triggers confirmation dialogs for rapid limit or stop order placement (`docs/elite/extension/elite_ladder.md` [docs/elite/extension/elite_ladder.md:59-71]()).

### Algorithmic Execution (`Algotrading`)
The standalone algorithmic engine (`docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:1-141]()) runs in an independent process and provides five built-in execution algorithms to minimize market impact:
* **TWAP (Time-Weighted Average Price)**: Distributes target volume uniformly across fixed time intervals (`docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:65-74]()).
* **Iceberg**: Splits large orders into smaller visible tranches (`docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:75-84]()).
* **Sniper**: Monitors incoming ticks to aggressively match favorable pricing (`docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:85-94]()).
* **Stop**: Conditional breakout entry based on tick price thresholds (`docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:95-104]()).
* **BestLimit**: Dynamically pegs orders to the current best bid or ask (`docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:105-114]()).

Sources: `docs/elite/extension/elite_ladder.md` [docs/elite/extension/elite_ladder.md:1-117](), `docs/elite/extension/elite_algotrading.md` [docs/elite/extension/elite_algotrading.md:1-141]()

---

## 4. Enterprise Notifications and Extensions

VeighNa Elite Edition replaces basic email/WeChat alerts with native, high-reliability enterprise messaging integrations.

* **Feishu Real-time Notifications**: Configured via Webhook URL and signature verification keys (`docs/elite/extension/elite_feishu.md` [docs/elite/extension/elite_feishu.md:1-44]()). Logs ending with `$` are filtered and broadcast directly to Feishu group chats (`docs/elite/extension/elite_feishu.md` [docs/elite/extension/elite_feishu.md:40-44]()).
* **DingTalk Real-time Notifications**: Configured via Access Token and custom robot signing secrets (`docs/elite/extension/elite_dingtalk.md` [docs/elite/extension/elite_dingtalk.md:1-45]()). Supports encrypted webhook transport for core system and strategy event logs (`docs/elite/extension/elite_dingtalk.md` [docs/elite/extension/elite_dingtalk.md:32-45]()).

Sources: `docs/elite/extension/elite_feishu.md` [docs/elite/extension/elite_feishu.md:1-44](), `docs/elite/extension/elite_dingtalk.md` [docs/elite/extension/elite_dingtalk.md:1-45]()

---

## 5. Technical Comparison: Elite vs. Community Edition

| Feature / Subsystem | VeighNa Community Edition | VeighNa Elite Edition |
| :--- | :--- | :--- |
| **Strategy Execution Model** | Single-process event-driven thread | Multi-process isolated workers (`CtaStrategy`, `PortfolioStrategy`) |
| **Strategy Templates** | Standard base templates (`CtaTemplate`) | Professional templates with theory target maintenance (`EliteCtaTemplate`) |
| **Spread Trading** | Basic community scripts | Full GUI module (`SpreadTrading`) with Taker/Maker/Exchange algorithms |
| **Option Trading** | Limited community examples | Production `OptionStrategy` with `ContractManager` and volatility mapping |
| **Market Depth (Ladder)** | Not included | Real-time DOM scalping terminal with multi-account routing |
| **Notifications** | Email, WeChat (ClawBot) | Native Feishu and DingTalk Webhooks with signature verification |
| **Multi-Account Support** | Single gateway routing per session | Simultaneous multi-account management (up to 5 accounts) |

Sources: `docs/community/info/veighna_trader.md` [docs/community/info/veighna_trader.md:1-235](), `docs/elite/info/elite_trader.md` [docs/elite/info/elite_trader.md:1-297]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [README_ENG.md](README_ENG.md)
- [docs/community/info/contribution.md](docs/community/info/contribution.md)
- [examples/veighna_trader/run.py](examples/veighna_trader/run.py)
- [pyproject.toml](pyproject.toml)
- [tests/alpha/test_dataproxy.py](tests/alpha/test_dataproxy.py)
- [tests/alpha/test_expression.py](tests/alpha/test_expression.py)
- [vnpy/alpha/dataset/factor_performance.py](vnpy/alpha/dataset/factor_performance.py)

</details>



## Purpose and Scope

This document provides guidance for developers who want to extend VeighNa or contribute to the project. It covers development environment setup, code quality standards, build systems, and the overall extension architecture.

As a parent page, this section introduces the high-level framework extension points. For detailed guides on specific development tasks, refer to the child pages:
- **Creating custom trading strategies**: see [Creating Custom Strategies](#7.1)
- **Implementing new gateway connections**: see [Creating Custom Gateways](#7.2)
- **Contributing code to the core project**: see [Contributing to VeighNa](#7.3)
- **Internationalization and localization**: see [Internationalization and Localization](#7.4)
- **Documentation site build**: see [Documentation Site Build](#7.5)

---

## Development Environment Setup

### System Requirements

VeighNa supports modern Python environments across major platforms:
- **Python**: 3.10 to 3.13 (64-bit) [pyproject.toml:14-18](), [pyproject.toml:24]()
- **Operating Systems**: Windows, Linux (POSIX), and macOS [pyproject.toml:11-13]()
- **Core Dependencies**: `PySide6` for UI, `numpy`/`pandas` for data processing, and `ta-lib` for technical analysis [pyproject.toml:25-41]()

### Development Dependencies

For active development and contribution, install the `dev` and `alpha` (AI/ML) optional dependency groups defined in the project configuration:

```bash
# Install core + research + development tools
pip install -e .[alpha,dev]
```

Key development packages:
- **ruff**: Fast Python linter and formatter [pyproject.toml:89-101]()
- **mypy**: Static type checker [pyproject.toml:103-116]()
- **hatchling**: Build backend [pyproject.toml:68-70]()
- **babel**: Internationalization support [pyproject.toml:58]()

Sources: [pyproject.toml:44-59](), [.github/workflows/pythonapp.yml:27-32]()

---

## Project Structure

### Core Package Organization

VeighNa follows a modular architecture where the core framework provides the engine, and specific functionalities are added via external or internal plugins.

```mermaid
graph TB
    subgraph "vnpy/"
        trader["vnpy.trader"]
        event["vnpy.event"]
        rpc["vnpy.rpc"]
        chart["vnpy.chart"]
        alpha["vnpy.alpha"]
    end
    
    subgraph "ExternalPlugins"
        gateways["Gateways"]
        apps["Apps"]
    end
    
    trader --> event
    trader --> rpc
    trader --> alpha
    gateways -.-> trader
    apps -.-> trader
```

Sources: [pyproject.toml:76-78](), [vnpy/__init__.py:1-25]()

---

## Extension Architecture

VeighNa's extension system relies on abstract base classes that define standard interfaces. Developers implement these interfaces to add new functionality.

### Bridging Concepts to Code

The following diagram maps high-level system components to their corresponding code entities in the `vnpy.trader` package.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["TradingStrategy"]
        S2["ExchangeConnection"]
        S3["MarketDataFeed"]
        S4["DatabaseStorage"]
    end

    subgraph "CodeEntitySpace"
        C1["BaseApp<br/>vnpy.trader.app"]
        C2["BaseGateway<br/>vnpy.trader.gateway"]
        C3["BaseDatafeed<br/>vnpy.trader.datafeed"]
        C4["BaseDatabase<br/>vnpy.trader.database"]
    end

    S1 <--> C1
    S2 <--> C2
    S3 <--> C3
    S4 <--> C4
```

### Plugin Registration

Extensions are integrated into the execution runtime via the `MainEngine` orchestrator.

```mermaid
graph TD
    ME["MainEngine<br/>vnpy.trader.engine"]
    
    subgraph "RegistrationMethods"
        AG["add_gateway()"]
        AA["add_app()"]
    end

    ME --> AG
    ME --> AA

    G["GatewayClass"] --> AG
    A["AppClass"] --> AA
```

Sources: [vnpy/__init__.py:1-25](), [examples/veighna_trader/run.py:50-83]()

---

## Code Quality Standards

### Linting and Formatting

VeighNa uses `ruff` to enforce code style. The configuration targets Python 3.10 and includes rules for bugbear (`B`), pycodestyle (`E`, `W`), and pyflakes (`F`) [pyproject.toml:89-101]().
- **Command**: `ruff check .` [ .github/workflows/pythonapp.yml:35]()
- **Auto-fix**: `ruff check --fix .` [docs/community/info/contribution.md:76]()

### Static Type Checking

Strict type checking is enforced using `mypy` [pyproject.toml:103-116](). All new code should include type hints for parameters and return values.
- **Command**: `mypy vnpy` [ .github/workflows/pythonapp.yml:38]()

Sources: [pyproject.toml:88-116](), [.github/workflows/pythonapp.yml:35-39](), [docs/community/info/contribution.md:71-81]()

---

## Build and Localization System

VeighNa uses `hatchling` as its build backend [pyproject.toml:67-70](), which includes a custom build hook for processing internationalization files [pyproject.toml:82-84]().
- **Build Hook**: The script `vnpy/trader/locale/build_hook.py` automatically compiles `.po` translation files into `.mo` binary files during the wheel building process [pyproject.toml:83-84]().
- **Package Inclusion**: Compiled `.mo` files are explicitly included in distribution wheels [pyproject.toml:85-87]().

For details on adding translations, see [Internationalization and Localization](#7.4). For documentation generation specifics, see [Documentation Site Build](#7.5).

Sources: [pyproject.toml:67-87]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to ensure code quality across all contributions on the `master` and `dev` branches [.github/workflows/pythonapp.yml:1-7]().

**Workflow Stages:**
1. **Checkout**: Clones the repository [.github/workflows/pythonapp.yml:20]().
2. **Setup**: Configures Python 3.13 [.github/workflows/pythonapp.yml:22-25]().
3. **Dependency Install**: Installs core, `alpha`, and `dev` dependencies [.github/workflows/pythonapp.yml:27-32]().
4. **Linting**: Runs `ruff check .` [.github/workflows/pythonapp.yml:35]().
5. **Type Check**: Runs `mypy vnpy` [.github/workflows/pythonapp.yml:38]().
6. **Test**: Runs pytest suite [.github/workflows/pythonapp.yml:41-42]().
7. **Build**: Verifies wheel compilation via `uv build` [.github/workflows/pythonapp.yml:44-45]().

Sources: [.github/workflows/pythonapp.yml:1-45]()

---

## Next Steps

- To build a trading strategy, proceed to [Creating Custom Strategies](#7.1).
- To connect to a new broker, proceed to [Creating Custom Gateways](#7.2).
- To understand the contribution process, proceed to [Contributing to VeighNa](#7.3).
- To update translation strings, proceed to [Internationalization and Localization](#7.4).
- To build the Sphinx documentation site, proceed to [Documentation Site Build](#7.5).

---

# Page: Creating Custom Strategies

# Creating Custom Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/cta_strategy.md](docs/community/app/cta_strategy.md)
- [vnpy/alpha/strategy/__init__.py](vnpy/alpha/strategy/__init__.py)
- [vnpy/alpha/strategy/strategies/__init__.py](vnpy/alpha/strategy/strategies/__init__.py)
- [vnpy/alpha/strategy/strategies/equity_demo_strategy.py](vnpy/alpha/strategy/strategies/equity_demo_strategy.py)
- [vnpy/alpha/strategy/template.py](vnpy/alpha/strategy/template.py)
- [vnpy/trader/utility.py](vnpy/trader/utility.py)

</details>



## Purpose and Scope

This document provides a technical guide for developing custom trading strategies in VeighNa. It covers strategy template structures, event handling, data processing utilities, and integration with strategy engines. Strategies leverage event-driven patterns to handle market data updates and execute orders via engine classes such as `BacktestingEngine` [vnpy/alpha/strategy/backtesting.py]() or live strategy engines.

---

## Strategy Architecture Overview

VeighNa strategies follow an event-driven callback pattern where strategy classes inherit from template bases like `AlphaStrategy` [vnpy/alpha/strategy/template.py:19-201]() or CTA templates. They process incoming ticks or bars, maintain internal state, and dispatch order requests.

### High-Level Strategy Flow (Code Entity Mapping)

```mermaid
graph TB
    subgraph "vnpy.alpha.strategy"
        AlphaStrategy["AlphaStrategy"]
        EquityDemoStrategy["EquityDemoStrategy"]
        BacktestingEngine["BacktestingEngine"]
    end
    
    subgraph "vnpy.trader.utility"
        BarGenerator["BarGenerator"]
    end
    
    subgraph "vnpy.trader.object"
        BarData["BarData"]
        TradeData["TradeData"]
        OrderData["OrderData"]
    end
    
    BacktestingEngine -->|"calls on_init"| AlphaStrategy
    BacktestingEngine -->|"calls on_bars"| EquityDemoStrategy
    EquityDemoStrategy -->|"inherits from"| AlphaStrategy
    BarGenerator -->|"updates tick"| BarData
    AlphaStrategy -->|"send_order"| BacktestingEngine
    BacktestingEngine -->|"update_trade"| TradeData
    BacktestingEngine -->|"update_order"| OrderData
```

**Sources:** [vnpy/alpha/strategy/template.py:19-201](), [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-106](), [vnpy/trader/utility.py:173-266]()

---

## Core Components for Strategy Development

### Component Overview

| Component | Code Entity Path | Key Methods/Properties |
|-----------|------------------|----------------------|
| **BarGenerator** | `vnpy.trader.utility.BarGenerator` | `update_tick()`, `update_bar()` [vnpy/trader/utility.py:173-350]() |
| **AlphaStrategy** | `vnpy.alpha.strategy.template.AlphaStrategy` | `on_init()`, `on_bars()`, `on_trade()`, `buy()`, `sell()`, `send_order()` [vnpy/alpha/strategy/template.py:19-201]() |
| **EquityDemoStrategy** | `vnpy.alpha.strategy.strategies.equity_demo_strategy.EquityDemoStrategy` | `top_k`, `cash_ratio`, `on_bars()` [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-106]() |
| **TickData** | `vnpy.trader.object.TickData` | `last_price`, `volume`, `datetime` [vnpy/trader/object.py:30-86]() |
| **BarData** | `vnpy.trader.object.BarData` | `open_price`, `high_price`, `low_price`, `close_price`, `volume` [vnpy/trader/object.py:88-109]() |
| **OrderData** | `vnpy.trader.object.OrderData` | `vt_orderid`, `status`, `volume`, `is_active()` [vnpy/trader/object.py:112-151]() |
| **TradeData** | `vnpy.trader.object.TradeData` | `vt_tradeid`, `price`, `volume`, `direction`, `offset` [vnpy/trader/object.py:154-177]() |

**Sources:** [vnpy/alpha/strategy/template.py:19-201](), [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-106](), [vnpy/trader/utility.py:173-350](), [vnpy/trader/object.py:30-177]()

---

## Strategy Template Structure

Custom strategies define class-level parameters and instance-level state dictionaries, overriding abstract callbacks defined in base templates.

### Strategy Template Structure (Code Entity Mapping)

```mermaid
graph TB
    subgraph "Template Definition"
        AlphaStrategy["AlphaStrategy"]
    end
    
    subgraph "Concrete Strategy Implementation"
        EquityDemoStrategy["EquityDemoStrategy"]
        Params["top_k: int = 50\ncash_ratio: float = 0.95"]
        Vars["holding_days: defaultdict\npos_data: dict"]
        Callbacks["on_init()\non_bars()\non_trade()"]
    end
    
    EquityDemoStrategy -->|"inherits"| AlphaStrategy
    EquityDemoStrategy --> Params
    EquityDemoStrategy --> Vars
    EquityDemoStrategy --> Callbacks
```

**Sources:** [vnpy/alpha/strategy/template.py:19-48](), [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-41]()

---

## Implementing Callback Methods

Strategies must implement core lifecycle and event callback methods to process data and react to fills.

| Callback Method | Signature | Purpose |
|-----------------|-----------|---------|
| `on_init()` | `def on_init(self) -> None` | Initialize internal state variables, data structures, and indicators [vnpy/alpha/strategy/template.py:49-52]() |
| `on_bars()` | `def on_bars(self, bars: dict[str, BarData]) -> None` | Process incoming bar slices, generate signals, and adjust targets [vnpy/alpha/strategy/template.py:54-57]() |
| `on_trade()` | `def on_trade(self, trade: TradeData) -> None` | Handle trade execution updates and modify internal holdings [vnpy/alpha/strategy/template.py:59-62]() |

**Sources:** [vnpy/alpha/strategy/template.py:49-62]()

---

## Using Data Processing Utilities

### BarGenerator

The `BarGenerator` class aggregates `TickData` into 1-minute `BarData` and combines 1-minute bars into higher timeframes [vnpy/trader/utility.py:173-181]().

```python
# Example initialization pattern in utility.py
bar_generator = BarGenerator(on_bar=self.on_bar, window=5, on_window_bar=self.on_window_bar)
```

**Sources:** [vnpy/trader/utility.py:173-239]()

---

## Order Management in Strategies

Strategies interact with engine execution methods through wrapper functions such as `buy()`, `sell()`, `short()`, `cover()`, and `send_order()` [vnpy/alpha/strategy/template.py:84-117](). Position adjustment is automated via target balancing methods [vnpy/alpha/strategy/template.py:137-196]().

**Sources:** [vnpy/alpha/strategy/template.py:84-196]()

---

## Summary of Development Steps

1. **Inherit Base Template**: Create a subclass of `AlphaStrategy` or a CTA template [vnpy/alpha/strategy/template.py:19-20]().
2. **Define Parameters**: Declare class attributes for optimization [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:19-27]().
3. **Implement Callbacks**: Override `on_init()`, `on_bars()`, and `on_trade()` [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:29-41]().
4. **Order Handling**: Use `set_target()` and `execute_trading()` to manage position rebalancing [vnpy/alpha/strategy/template.py:137-141]().

**Sources:** [vnpy/alpha/strategy/template.py:19-201](), [vnpy/alpha/strategy/strategies/equity_demo_strategy.py:16-106]()

---

# Page: Creating Custom Gateways

# Creating Custom Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/info/gateway.md](docs/community/info/gateway.md)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/object.py](vnpy/trader/object.py)

</details>



## Purpose and Scope

This document provides a technical guide for developers implementing custom gateway connections to trading exchanges, brokers, or data providers within the VeighNa framework. A gateway acts as an adapter between VeighNa's standardized internal interfaces and an external trading system's API.

**This document covers:**
- The `BaseGateway` abstract interface and its implementation requirements [vnpy/trader/gateway.py:33-74]().
- Implementation patterns for connection management, data conversion, and event publishing [vnpy/trader/gateway.py:85-158]().
- Order lifecycle management and state synchronization [vnpy/trader/gateway.py:166-227]().
- Integration with `MainEngine` and `EventEngine` for asynchronous communication [vnpy/trader/engine.py:120-137](), [vnpy/trader/gateway.py:85-91]().

Sources: [vnpy/trader/engine.py:120-137](), [vnpy/trader/gateway.py:33-227]()

---

## Gateway Architecture Overview

The following diagram illustrates how a custom gateway integrates into VeighNa's core architecture, bridging external APIs with internal event-driven routing managed by `MainEngine` and `EventEngine`.

Title: Gateway Architecture and Event Flow
```mermaid
graph TB
    subgraph "External API Layer"
        ExtAPI["ExternalExchangeAPI"]
    end
    
    subgraph "Gateway Layer"
        CustomGw["BaseGateway subclass"]
        Connect["connect(setting: dict)"]
        SendOrd["send_order(req: OrderRequest)"]
        Sub["subscribe(req: SubscribeRequest)"]
        OnTick["on_tick(tick: TickData)"]
        OnOrd["on_order(order: OrderData)"]
    end
    
    subgraph "Core Layer"
        EvtEng["EventEngine"]
        MainEng["MainEngine"]
    end
    
    ExtAPI <-->|"TCP/Socket"| CustomGw
    Connect -->|"initialize"| ExtAPI
    SendOrd -->|"API request"| ExtAPI
    ExtAPI -->|"market feed"| OnTick
    ExtAPI -->|"order callback"| OnOrd
    OnTick -->|"EVENT_TICK"| EvtEng
    OnOrd -->|"EVENT_ORDER"| EvtEng
    EvtEng -->|"dispatch"| MainEng
    MainEng -->|"add_gateway()"| CustomGw
```
Sources: [vnpy/trader/engine.py:120-137](), [vnpy/trader/gateway.py:37-165]()

---

## BaseGateway Interface Specification

### Class Definition and Properties

Every custom gateway must inherit from `BaseGateway` (defined in [vnpy/trader/gateway.py:37]()) and implement all abstract methods. 

**Required Class Attributes:**

| Attribute | Type | Description | Citation |
|-----------|------|-------------|----------|
| `default_name` | `str` | Unique identifier string for the gateway instance (e.g., "CTP", "IB") | [vnpy/trader/gateway.py:76]() |
| `default_setting` | `dict` | Configuration parameters dictionary (API keys, IP, ports) | [vnpy/trader/gateway.py:80]() |
| `exchanges` | `list` | List of `Exchange` enums supported by this gateway | [vnpy/trader/gateway.py:83]() |

**Constructor Signature:**
The constructor accepts an `EventEngine` instance and a `gateway_name` string, storing them as public attributes [vnpy/trader/gateway.py:85-90]().

Sources: [vnpy/trader/gateway.py:37-90]()

### Abstract Methods (Must Implement)

The following methods are marked with `@abstractmethod` and require explicit implementation:

#### 1. connect(setting: dict) -> None
Establishes connection to the external server using parameters from the `setting` dictionary. Implementation must:
- Connect to the trading and market data servers [vnpy/trader/gateway.py:167-172]().
- Log successful connection status via `write_log()` [vnpy/trader/gateway.py:173]() / [vnpy/trader/gateway.py:159-164]().
- Query baseline data (contracts, account balances, positions, open orders, trades) and push them via `on_contract`, `on_account`, `on_position`, `on_order`, and `on_trade` [vnpy/trader/gateway.py:174-179]().

#### 2. close() -> None
Gracefully terminates connections and releases network or threading resources [vnpy/trader/gateway.py:188-193]().

#### 3. subscribe(req: SubscribeRequest) -> None
Sends a real-time market data subscription request for a given symbol and exchange [vnpy/trader/gateway.py:195-200]().

#### 4. send_order(req: OrderRequest) -> str
Submits a new order to the exchange. Implementation must:
- Create an `OrderData` instance from `req` [vnpy/trader/gateway.py:207-208]().
- Assign a unique `orderid` within the gateway scope [vnpy/trader/gateway.py:209]().
- Send the request to the server, setting `OrderData.status` to `Status.SUBMITTING` on success or `Status.REJECTED` on failure [vnpy/trader/gateway.py:210-212]().
- Push the initial order status via `on_order` [vnpy/trader/gateway.py:213]().
- Return the generated `vt_orderid` string [vnpy/trader/gateway.py:214-216]().

#### 5. cancel_order(req: CancelRequest) -> None
Sends an order cancellation request to the external server [vnpy/trader/gateway.py:220-227]().

Sources: [vnpy/trader/gateway.py:166-227]()

---

## Event Publishing Mechanism

### Standard Callbacks
Gateways push data into the framework by invoking inherited callback methods on `BaseGateway`. These methods wrap data payloads into `Event` objects and push them into the `EventEngine` [vnpy/trader/gateway.py:92-98]().

| Callback Method | Data Object | Primary Event | Secondary Event (Specific) | Citation |
|----------------|-------------|---------------|---------------------------|----------|
| `on_tick()` | `TickData` | `EVENT_TICK` | `EVENT_TICK + vt_symbol` | [vnpy/trader/gateway.py:99-105]() |
| `on_order()` | `OrderData` | `EVENT_ORDER` | `EVENT_ORDER + vt_orderid` | [vnpy/trader/gateway.py:115-121]() |
| `on_trade()` | `TradeData` | `EVENT_TRADE` | `EVENT_TRADE + vt_symbol` | [vnpy/trader/gateway.py:107-113]() |
| `on_position()` | `PositionData` | `EVENT_POSITION` | `EVENT_POSITION + vt_symbol` | [vnpy/trader/gateway.py:123-129]() |
| `on_account()` | `AccountData` | `EVENT_ACCOUNT` | `EVENT_ACCOUNT + vt_accountid` | [vnpy/trader/gateway.py:131-137]() |
| `on_contract()` | `ContractData` | `EVENT_CONTRACT` | None | [vnpy/trader/gateway.py:153-157]() |

Sources: [vnpy/trader/gateway.py:92-158]()

### Thread Safety and Immutability
- **Thread-Safety:** All gateway methods and network callback handlers must be thread-safe [vnpy/trader/gateway.py:47-49]().
- **Immutability:** Data objects passed to callbacks should remain unmodified after dispatch. When utilizing internal caching, use `copy.copy()` to create distinct instances before passing them to `on_xxxx` methods [vnpy/trader/gateway.py:67-70]().

Sources: [vnpy/trader/gateway.py:47-70]()

---

## Implementation Workflow and Data Conversion

### Order Lifecycle and Data Mapping

The mapping between user requests (`OrderRequest`), internal gateway representations (`OrderData`), and external API interactions is structured around `BaseGateway` methods.

Title: Order Lifecycle and Data Conversion Mapping
```mermaid
graph LR
    subgraph "User / Strategy"
        Req["OrderRequest"]
    end
    
    subgraph "Gateway Entity"
        SendMethod["BaseGateway.send_order(req: OrderRequest)"]
        CreateData["OrderRequest.create_order_data(orderid, gateway_name)"]
        OrdData["OrderData"]
    end
    
    subgraph "Exchange"
        ExchAPI["External Trading API"]
    end
    
    Req -->|"passed to"| SendMethod
    SendMethod -->|"invokes"| CreateData
    CreateData -->|"instantiates"| OrdData
    OrdData -->|"submits request"| ExchAPI
    ExchAPI -->|"push execution"| Callback["BaseGateway.on_order(order: OrderData)"]
```
Sources: [vnpy/trader/gateway.py:203-218](), [vnpy/trader/object.py:112-151]()

### Step-by-Step Implementation Checklist
1. **Metadata Definition:** Specify `default_name`, `default_setting`, and `exchanges` [vnpy/trader/gateway.py:76-83]().
2. **Connection Management:** Implement `connect()` and `close()` to manage the lifecycle of the API client session [vnpy/trader/gateway.py:166-193]().
3. **Market Data Subscription:** Map `SubscribeRequest` objects in `subscribe()` to corresponding subscription calls on the external feed API [vnpy/trader/gateway.py:195-200]().
4. **Order Execution & Cancellation:** Implement `send_order()` and `cancel_order()`, ensuring unique `orderid` generation and correct `vt_orderid` generation [vnpy/trader/gateway.py:202-227]().
5. **Callback Translation:** Translate incoming raw API messages into standardized data structures (`TickData`, `OrderData`, `TradeData`, `PositionData`, `AccountData`, `ContractData`) and invoke the respective `on_xxxx` handlers [vnpy/trader/gateway.py:92-158](), [vnpy/trader/object.py:30-255]().
6. **Logging:** Report status messages and connection warnings using `write_log()` [vnpy/trader/gateway.py:159-164]().

Sources: [vnpy/trader/gateway.py:37-278](), [vnpy/trader/object.py:30-255]()

---

# Page: Contributing to VeighNa

# Contributing to VeighNa

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [README_ENG.md](README_ENG.md)
- [docs/community/info/contribution.md](docs/community/info/contribution.md)
- [docs/community/info/vscode.md](docs/community/info/vscode.md)
- [examples/veighna_trader/run.py](examples/veighna_trader/run.py)
- [pyproject.toml](pyproject.toml)
- [tests/alpha/test_dataproxy.py](tests/alpha/test_dataproxy.py)
- [tests/alpha/test_expression.py](tests/alpha/test_expression.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_alpha101.py](tests/test_alpha101.py)
- [tests/test_event.py](tests/test_event.py)
- [tests/test_object.py](tests/test_object.py)
- [vnpy/alpha/dataset/factor_performance.py](vnpy/alpha/dataset/factor_performance.py)

</details>



This document provides comprehensive guidelines for contributing code to the VeighNa project. It covers the pull request workflow, code quality standards, automated testing, and style conventions required for successful contributions.

For information about creating custom strategies or gateways, see [7.1 Creating Custom Strategies]() and [7.2 Creating Custom Gateways]().

## Purpose and Scope

VeighNa welcomes contributions from the community to improve the framework, add new features, fix bugs, and enhance documentation. This guide outlines the technical processes and standards that contributors must follow to ensure code quality, consistency, and maintainability across the entire codebase.

The contribution process emphasizes:
- **Standardized workflow** using GitHub Pull Requests.
- **Automated quality checks** via CI/CD pipeline.
- **Type safety** enforced through `mypy` static analysis.
- **Code consistency** maintained by `ruff` linter.
- **Automated test suite** execution via `pytest`.

Sources: [.github/workflows/pythonapp.yml:1-45](), [docs/community/info/contribution.md:1-82]()

---

## Contribution Workflow

### GitHub Pull Request Process

VeighNa uses GitHub to manage all code contributions through a structured PR (Pull Request) workflow. The process follows industry-standard open source practices.

**PR Lifecycle Diagram**

```mermaid
flowchart TB
    Start["ContributorStartsWork"]
    Issue["CreateGitHubIssue"]
    Fork["ForkVnpyRepository"]
    Clone["gitclonehttps://github.com/userid/vnpy.git"]
    Sync["SyncForkWithUpstream"]
    Branch["gitcheckout-bfeature_branchdev"]
    Code["MakeCodeChangesAndCommits"]
    LocalTest["RunLocalQualityChecks"]
    Push["gitpushoriginfeature_branch"]
    PR["CreatePullRequestToDev"]
    CI["GitHubActionsCI"]
    Review["CodeReviewByMaintainers"]
    Revise["AddressReviewComments"]
    Merge["PRMerged"]
    
    Start --> Issue
    Issue --> Fork
    Fork --> Clone
    Clone --> Sync
    Sync --> Branch
    Branch --> Code
    Code --> LocalTest
    LocalTest --> Push
    Push --> PR
    PR --> CI
    CI --> Review
    Review -->|ChangesRequested| Revise
    Revise --> CI
    Review -->|Approved| Merge
```

Sources: [docs/community/info/contribution.md:4-30](), [.github/workflows/pythonapp.yml:1-8]()

### Step-by-Step Instructions

#### 1. Create an Issue (Recommended for Major Changes)
For significant changes such as new features, large refactoring, or architectural modifications, first create a GitHub Issue to discuss the proposal with maintainers.
- Navigate to: `https://github.com/vnpy/vnpy/issues/new` [docs/community/info/contribution.md:12]()
- Describe the environment, issue type, and reproduction steps.

#### 2. Fork and Clone the Repository
Click the **Fork** button in the upper right corner of the VeighNa repository page [docs/community/info/contribution.md:14-15](). Then clone your forked repository:
```bash
git clone https://github.com/$your_username/vnpy.git
cd vnpy
```
Sources: [docs/community/info/contribution.md:16]()

#### 3. Create a Feature Branch
All development work should be done on a feature branch created from the `dev` branch:
```bash
git checkout -b my_feature_branch dev
```
Sources: [docs/community/info/contribution.md:20]()

#### 4. Create a Pull Request
Create a PR targeting the `dev` branch of the main repository [docs/community/info/contribution.md:24-25]().

Sources: [docs/community/info/contribution.md:4-30]()

---

## Code Quality Standards

VeighNa enforces strict code quality standards through `ruff` (linter) and `mypy` (type checker).

### Code Quality Tools Overview

```mermaid
graph LR
    Source["vnpy/**/*.py"]
    Ruff["ruff check ."]
    Mypy["mypy vnpy"]
    CI["pythonapp.yml"]
    Pass["AllChecksPass"]
    Fail["ErrorsFound"]
    Fix["FixIssues"]
    
    Source --> Ruff
    Source --> Mypy
    Ruff --> CI
    Mypy --> CI
    CI --> Pass
    CI --> Fail
    Fail --> Fix
    Fix --> Source
```

Sources: [docs/community/info/contribution.md:71-81](), [.github/workflows/pythonapp.yml:34-39]()

### Using ruff and mypy Locally

- **Linting with ruff**:
  ```bash
  ruff check .
  ruff check --fix .
  ```
  Configured in `pyproject.toml` with select rules for bugbear (`B`), pycodestyle (`E`, `W`), pyflakes (`F`), and pyupgrade (`UP`) [pyproject.toml:88-100]().

- **Type Checking with mypy**:
  ```bash
  mypy vnpy
  ```
  Enforces strict type definitions across the codebase [pyproject.toml:102-115]().

Sources: [pyproject.toml:88-125](), [docs/community/info/contribution.md:71-81]()

---

## Test Suite and CI/CD Pipeline

### Test Suite Execution
VeighNa uses `pytest` to run automated tests located in the `tests/` directory. The test environment isolates settings via `tests/conftest.py` [tests/conftest.py:1-29]() to prevent modifications to user configurations, testing core components like the event engine [tests/test_event.py:1-28]() and data proxies.

To run tests locally:
```bash
python -m pytest tests
```
Sources: [.github/workflows/pythonapp.yml:41-42](), [tests/conftest.py:1-29]()

### GitHub Actions CI/CD Pipeline
The CI/CD pipeline [.github/workflows/pythonapp.yml:1-45]() runs on every push and pull request to `master` and `dev`.

```mermaid
flowchart TB
    Trigger["PushOrPR"]
    Setup["SetupPython313"]
    InstallDeps["InstallDependenciesAndRuffAndMypy"]
    RuffCheck["ruff check ."]
    MypyCheck["mypy vnpy"]
    TestRun["python -m pytest tests"]
    BuildPkg["uv build"]
    
    Trigger --> Setup
    Setup --> InstallDeps
    InstallDeps --> RuffCheck
    RuffCheck --> MypyCheck
    MypyCheck --> TestRun
    TestRun --> BuildPkg
```

Sources: [.github/workflows/pythonapp.yml:1-45]()

---

## Code Style Guidelines

### Naming Conventions

VeighNa follows specific naming rules to maintain consistency:

| Element | Convention | Example |
| :--- | :--- | :--- |
| **Class Names** | PascalCase (CamelCase) | `ClassA`, `MainEngine` [docs/community/info/contribution.md:48]() |
| **Methods/Variables** | snake_case | `arg_one`, `property_one`, `variable_one` [docs/community/info/contribution.md:47]() |
| **Constants** | UPPER_SNAKE_CASE | `DEFAULT_PATH` [docs/community/info/contribution.md:49]() |

Example:
```python
DEFAULT_PATH = "/tmp/VeighNa/"

class ClassA:
    def __init__(self, arg_one: int, arg_two: str):
        if arg_two is None:
            arg_two = DEFAULT_PATH
        self.property_one = arg_one
        variable_one = "some string"
```
Sources: [docs/community/info/contribution.md:44-60]()

### Documentation Standards

All classes and functions must include a docstring (triple double quotes `""""""`) explaining their purpose.

Sources: [docs/community/info/contribution.md:63-64]()

---

# Page: Internationalization and Localization

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/app/index.rst](docs/community/app/index.rst)
- [docs/community/info/i18n.md](docs/community/info/i18n.md)
- [docs/community/info/index.rst](docs/community/info/index.rst)
- [vnpy/trader/constant.py](vnpy/trader/constant.py)
- [vnpy/trader/locale/__init__.py](vnpy/trader/locale/__init__.py)
- [vnpy/trader/locale/build_hook.py](vnpy/trader/locale/build_hook.py)
- [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po](vnpy/trader/locale/en/LC_MESSAGES/vnpy.po)
- [vnpy/trader/locale/generate_mo.bat](vnpy/trader/locale/generate_mo.bat)
- [vnpy/trader/locale/vnpy.pot](vnpy/trader/locale/vnpy.pot)
- [vnpy/trader/wechat.py](vnpy/trader/wechat.py)

</details>



VeighNa utilizes a standard Python `gettext` architecture to support multi-language interfaces. The system is designed to allow developers to mark strings for translation in the source code, extract them into template files, and compile them into binary catalogs that the application loads at runtime based on the system's locale settings.

## I18n System Architecture

The internationalization system is centered around the `vnpy.trader.locale` package. It provides a global translation function, typically aliased as `_`, which looks up the translated version of a string at runtime.

### Key Components

*   **`_` (gettext alias)**: The primary interface for marking translatable strings [vnpy/trader/locale/__init__.py:9-13]().
*   **`.pot` (Portable Object Template)**: A template file containing all unique translatable strings extracted from the source code [vnpy/trader/locale/vnpy.pot:1-15]().
*   **`.po` (Portable Object)**: Language-specific text files where `msgid` (source string) is mapped to `msgstr` (translated string) [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:18-28]().
*   **`.mo` (Machine Object)**: Compiled binary versions of `.po` files used by the application for high-performance lookups [vnpy/trader/locale/build_hook.py:13-30]().

### Initialization Flow

When `vnpy` is imported, the locale system initializes by searching for translation files in the `localedir` [vnpy/trader/locale/__init__.py:5-11]().

```mermaid
graph TD
    subgraph "Initialization Space"
        A["vnpy/trader/locale/__init__.py"] --> B["gettext.translation()"]
    end

    subgraph "Filesystem Space"
        B --> C[".mo Binary Files"]
        C --> D["en/LC_MESSAGES/vnpy.mo"]
    end

    subgraph "Code Entity Space"
        D --> E["translations: GNUTranslations"]
        E --> F["_ = translations.gettext"]
    end

    F --> G["Usage in vnpy/trader/constant.py"]
```

Sources: [vnpy/trader/locale/__init__.py:1-13](), [vnpy/trader/constant.py:7-16]()

---

## Marking Strings for Translation

To make a string translatable, it must be wrapped in the `_()` function. Developers must import this function from the local locale module.

### Rules for Marking
1.  **Import**: Always use `from .locale import _` or `from vnpy.trader.locale import _` [vnpy/trader/constant.py:7-7]().
2.  **No f-strings**: `gettext` cannot parse Python f-strings. Use `.format()` instead [docs/community/info/i18n.md:111-122]().
3.  **Constants**: Enumerations and constants often use translations to provide localized UI labels while maintaining consistent internal logic [vnpy/trader/constant.py:10-16]().

### Example Implementation
In `vnpy/trader/constant.py`, order directions are localized:
```python
class Direction(Enum):
    LONG = _("多")
    SHORT = _("空")
    NET = _("净")
```
Sources: [vnpy/trader/constant.py:10-16](), [docs/community/info/i18n.md:9-18]()

---

## Locale Build Pipeline

The transition from "marked code" to "localized UI" involves a three-step pipeline: Extraction, Translation, and Compilation.

### 1. Extraction (.pot)
Strings are extracted using `pygettext.py`. This scans the directory and updates the template.
*   **Command**: `python pygettext.py -o vnpy.pot *.py`
*   **Automation script**: `vnpy/trader/locale/generate_mo.bat` [vnpy/trader/locale/generate_mo.bat:1-1]()

### 2. Translation (.po)
The `.pot` file is copied to a specific locale directory (e.g., `en/LC_MESSAGES/vnpy.po`) where translations are manually added.
*   **Source (`msgid`)**: The original string in code.
*   **Target (`msgstr`)**: The translated string [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:18-20]().

### 3. Compilation (.mo)
The application does not read `.po` files directly. They must be compiled into `.mo` files using `msgfmt.py`.
*   **Manual compilation**: `vnpy/trader/locale/generate_mo.bat` [vnpy/trader/locale/generate_mo.bat:1-1]()
*   **Build-time compilation**: The `LocaleBuildHook` class automatically compiles `.po` files into `.mo` during the wheel building process using `babel` [vnpy/trader/locale/build_hook.py:13-30]().

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Source Space"
        PY["*.py Source Code"]
    end

    subgraph "Build Pipeline"
        PY -- "pygettext.py" --> POT[".pot Template"]
        POT -- "Manual Translation" --> PO[".po File"]
        PO -- "msgfmt.py / LocaleBuildHook" --> MO[".mo Binary"]
    end

    subgraph "Runtime Space"
        MO -- "gettext.translation()" --> APP["VeighNa Trader UI"]
    end
```

Sources: [vnpy/trader/locale/build_hook.py:13-30](), [docs/community/info/i18n.md:21-64](), [vnpy/trader/locale/generate_mo.bat:1-1]()

---

## Adding a New Language

To add support for a new language (e.g., Spanish - `es`):

1.  **Create Directory Structure**: Create `vnpy/trader/locale/es/LC_MESSAGES/` [docs/community/info/i18n.md:137-137]().
2.  **Generate PO File**: Copy `vnpy.pot` to `vnpy/trader/locale/es/LC_MESSAGES/vnpy.po` [docs/community/info/i18n.md:138-140]().
3.  **Translate**: Edit the `.po` file, ensuring the `charset` is set to `UTF-8` [docs/community/info/i18n.md:35-35]().
4.  **Compile**: Run `msgfmt.py` to generate the `.mo` file [docs/community/info/i18n.md:178-179]().
5.  **Test**: Set the `LANG` environment variable to `es` and launch the application [docs/community/info/i18n.md:190-196]().

### Translation Example Table

| File Path | Content Type | Example Entry |
| :--- | :--- | :--- |
| `vnpy/trader/constant.py` | Python Code | `LONG = _("多")` |
| `vnpy/trader/locale/vnpy.pot` | Template | `msgid "多"` <br> `msgstr ""` |
| `vnpy/trader/locale/en/LC_MESSAGES/vnpy.po` | Translation | `msgid "多"` <br> `msgstr "Long"` |

Sources: [vnpy/trader/constant.py:14-14](), [vnpy/trader/locale/vnpy.pot:18-20](), [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:18-20](), [docs/community/info/i18n.md:132-152]()

---

# Page: Documentation Site Build

# Documentation Site Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/custom.css](docs/_static/custom.css)
- [docs/_static/vendor.css](docs/_static/vendor.css)
- [docs/_static/vnpy.ico](docs/_static/vnpy.ico)
- [docs/_templates/layout.html](docs/_templates/layout.html)
- [docs/_templates/relations.html](docs/_templates/relations.html)
- [docs/_templates/searchbox.html](docs/_templates/searchbox.html)
- [docs/_templates/sidebarintro.html](docs/_templates/sidebarintro.html)
- [docs/community/index.rst](docs/community/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/elite/strategy/elite_algotrading.md](docs/elite/strategy/elite_algotrading.md)
- [docs/elite/strategy/elite_riskmanager.md](docs/elite/strategy/elite_riskmanager.md)
- [docs/elite/strategy/index.rst](docs/elite/strategy/index.rst)
- [docs/index.rst](docs/index.rst)

</details>



This page details the structural organization, configuration, templating layer, and asset pipeline used to build the VeighNa official documentation site located in the `docs/` directory of the codebase. The documentation is generated using Sphinx, leveraging a customized Alabaster-based theme, Bootstrap integration, and structured reStructuredText (`.rst`) and Markdown (`.md`) files.

---

## 1. Sphinx Configuration (`conf.py`)

The Sphinx documentation builder is configured via `docs/conf.py`. This configuration file defines project metadata, active Sphinx extensions, source file parsers, theme settings, and output options.

- **Project Metadata**: Defines the project title (`'VeighNa'`), copyright notice, author, and documentation version/release (`'2024.7.18'`) [docs/conf.py:18-28]().
- **Extensions**: Enables `sphinx.ext.autodoc` for automated docstring extraction, `sphinx.ext.intersphinx` for cross-referencing external documentation, and `recommonmark` to allow parsing Markdown files [docs/conf.py:38-42]().
- **Source Suffixes**: Maps file extensions to document parsers, supporting `.rst` (reStructuredText), `.txt` (markdown), and `.md` (markdown) [docs/conf.py:52-56]().
- **Localization and Internationalization**: Sets up `locale_dirs = ["locale/"]` to support gettext-based translation catalogs [docs/conf.py:67]().
- **Theme and UI Options**: Configures `html_theme = 'alabaster'` along with custom `html_theme_options` including the project logo (`vnpy.ico`), GitHub banner integration, description block, and fixed sidebar settings [docs/conf.py:82-102]().
- **Autodoc Defaults**: Configures `autodoc_default_options` to order members by source and include undocumented members [docs/conf.py:209-212]().

```mermaid
graph TD
    Conf[""docs/conf.py""] --> Meta[""Project Metadata & Version (2024.7.18)""]
    Conf --> Ext[""Extensions: autodoc, intersphinx, recommonmark""]
    Conf --> Suffix[""Source Suffixes: .rst, .md, .txt""]
    Conf --> Theme[""HTML Theme: alabaster with custom sidebar & logo""]
    Conf --> Autodoc[""Autodoc Options: member-order bysource""]
```

Sources: `[docs/conf.py:1-212]()`

---

## 2. Document Tree and Content Structure (`index.rst`)

The entry point for the documentation build is `docs/index.rst`, which establishes the master `toctree` (table of contents tree) governing the site's primary documentation partitions.

- **Master Toctree**: Defines the root document tree with a maximum depth of `3` [docs/index.rst:5-6]().
- **Edition Partitions**: Directs Sphinx to compile three core documentation sub-trees:
  - `community/index`: Community Edition user guides and core module documentation [docs/index.rst:8]()
  - `elite/index`: Commercial Elite Edition modules and advanced features [docs/index.rst:10]()
  - `fusion/index`: VeighNa Fusion packaged terminal documentation [docs/index.rst:11]()

```mermaid
graph TD
    RootIndex[""docs/index.rst (Master Doc)""] --> Community[""community/index.rst (Community Edition)""]
    RootIndex --> Elite[""elite/index.rst (Elite Edition)""]
    RootIndex --> Fusion[""fusion/index.rst (Fusion Terminal)""]
```

Sources: `[docs/index.rst:1-11]()`

---

## 3. Custom Templates and Layouts (`_templates/`)

VeighNa overrides standard Sphinx theme templates by placing custom Jinja2 templates in `docs/_templates/`. 

- **Layout Customization (`layout.html`)**: Extends `basic/layout.html` to inject a fixed Bootstrap v3 navigation bar (`topnav`), custom sidebar macro rendering, and a FlaskBB-styled footer [docs/_templates/layout.html:1-140](). It removes default top/bottom related navigation blocks in favor of sidebar-driven navigation [docs/_templates/layout.html:15-17]().
- **Search Box (`searchbox.html`)**: Renders the capitalized "Quick Search" form input block for site-wide documentation searching [docs/_templates/searchbox.html:1-13]().
- **Related Topics (`relations.html`)**: Generates sidebar links for previous, next, and parent documentation chapters [docs/_templates/relations.html:1-22]().

```mermaid
graph TD
    SphinxBuild[""Sphinx HTML Builder""] --> LayoutHtml[""docs/_templates/layout.html""]
    LayoutHtml --> BasicLayout[""basic/layout.html (Base Theme)""]
    LayoutHtml --> Navbar[""Bootstrap Navbar (topnav)""]
    LayoutHtml --> SidebarMacro[""sidebar() macro & sidebar.html""]
    LayoutHtml --> SearchBox[""docs/_templates/searchbox.html""]
    LayoutHtml --> Relations[""docs/_templates/relations.html""]
    LayoutHtml --> Footer[""FlaskBB-styled Footer & Analytics""]
```

Sources: `[docs/_templates/layout.html:1-140](), [docs/_templates/searchbox.html:1-13](), [docs/_templates/relations.html:1-22]()`

---

## 4. Static Assets and Styling (`_static/`)

Custom styling and static files reside in the `docs/_static/` directory and are copied to the build output directory during compilation (`html_static_path = ['_static']`) [docs/conf.py:107]().

- **Custom Stylesheet (`custom.css`)**: Imports Bootstrap vendor styles (`vendor.css`), configures typography (Lato, Helvetica Neue), defines page container margins, customizes sidebar borders, and applies drop-shadows and styling to code blocks (`pre`) and paper card content wrappers [docs/_static/custom.css:1-156]().
- **Project Icon (`vnpy.ico`)**: Serves as the favicon and site logo resource referenced in theme configurations [docs/_static/vnpy.ico:1-1]() [docs/conf.py:88]().

```mermaid
graph TD
    StaticDir[""docs/_static/ folder""] --> CustomCSS[""custom.css (Typography & Layout Overrides)""]
    StaticDir --> VendorCSS[""vendor.css (Bootstrap v3.3.7 Base)""]
    StaticDir --> Favicon[""vnpy.ico (Project Logo & Favicon)""]
    CustomCSS --> OutputHTML[""Compiled HTML Documentation Output""]
```

Sources: `[docs/_static/custom.css:1-156](), [docs/_static/vnpy.ico:1-1](), [docs/conf.py:107]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [vnpy/__init__.py](vnpy/__init__.py)
- [vnpy/alpha/dataset/datasets/alpha_101.py](vnpy/alpha/dataset/datasets/alpha_101.py)
- [vnpy/alpha/dataset/math_function.py](vnpy/alpha/dataset/math_function.py)
- [vnpy/alpha/dataset/utility.py](vnpy/alpha/dataset/utility.py)
- [vnpy/trader/constant.py](vnpy/trader/constant.py)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po](vnpy/trader/locale/en/LC_MESSAGES/vnpy.po)
- [vnpy/trader/locale/vnpy.pot](vnpy/trader/locale/vnpy.pot)
- [vnpy/trader/object.py](vnpy/trader/object.py)
- [vnpy/trader/wechat.py](vnpy/trader/wechat.py)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the VeighNa quantitative trading framework.

## Core System Concepts

### MainEngine
The central orchestrator of the VeighNa ecosystem. It is responsible for managing the lifecycle of gateways, function engines, and applications. It serves as the primary interface for the UI or scripts to interact with the underlying trading logic [vnpy/trader/engine.py:89-148]().

### EventEngine
A dedicated engine that implements the publish-subscribe pattern. It manages a central event queue and dispatches events to registered handler functions. It is the backbone of the asynchronous architecture in VeighNa [vnpy/trader/engine.py:94-102]().

### Gateway (BaseGateway)
An abstraction layer that connects VeighNa to various exchange APIs (e.g., CTP, Binance, IB). Gateways translate exchange-specific API calls into VeighNa's standard data structures and vice versa [vnpy/trader/gateway.py:37-74]().

### App (BaseApp)
A modular unit of functionality that provides specific trading features (e.g., CTA Strategy, Spread Trading). Each app typically consists of an `Engine` for logic and a `Widget` for the GUI [vnpy/trader/engine.py:139-147]().

### OMS (Order Management System)
Implemented via the `OmsEngine`, this component maintains the real-time state of the trading account, including active orders, open positions, and account balances [vnpy/trader/engine.py:155-175]().

Sources: [vnpy/trader/engine.py:89-178](), [vnpy/trader/gateway.py:37-74]()

---

## Data Entities

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Tick** | `TickData` | Market snapshot including last price, volume, and depth (bid/ask) [vnpy/trader/object.py:30-80](). |
| **Bar** | `BarData` | Candlestick data (OHLC) representing a specific interval like 1 minute or 1 day [vnpy/trader/object.py:88-105](). |
| **Order** | `OrderData` | Information regarding a specific order submitted to an exchange [vnpy/trader/object.py:112-130](). |
| **Trade** | `TradeData` | A fill record. One order may result in multiple trade records [vnpy/trader/object.py:154-170](). |
| **Contract** | `ContractData` | Metadata about a tradable instrument (symbol, exchange, size, pricetick) [vnpy/trader/object.py:233-245](). |
| **vt_symbol** | `str` | A unique identifier in the format `symbol.exchange` (e.g., `IF2309.CFFEX`) [vnpy/trader/object.py:84-84](). |
| **vt_orderid** | `str` | A unique identifier for an order in the format `gateway_name.orderid` [vnpy/trader/object.py:135-135](). |

Sources: [vnpy/trader/object.py:30-245]()

---

## Technical & Domain Jargon

### Offset
Defines the intent of a trade regarding position lifecycle: `OPEN` (new position), `CLOSE` (reduce position), `CLOSETODAY` (reduce today's position), or `CLOSEYESTERDAY` [vnpy/trader/constant.py:19-28]().

### OffsetConverter
A utility class used to manage and convert position offset rules, particularly handling exchange-specific requirements such as Shanghai Futures Exchange (SHFE) and INE today/yesterday position separation [vnpy/trader/engine.py:49-49]().

### BarGenerator
A utility class used to aggregate `TickData` into 1-minute `BarData`, or 1-minute bars into higher-frequency window bars (e.g., 15-minute bars).

### ArrayManager
A rolling window container used for technical analysis. It maintains a fixed-size buffer of historical bar data and provides methods to calculate indicators like SMA, RSI, and MACD using `talib`.

### RPC (Remote Procedure Call)
A mechanism provided by `RpcServer` and `RpcClient` to allow different processes to communicate, enabling distributed trading architectures.

Sources: [vnpy/trader/constant.py:19-28](), [vnpy/trader/engine.py:49-49]()

---

## AI & Alpha Research Terms

### AlphaDataset
A specialized container for machine learning feature engineering. It manages the calculation of factors and prepares data for model training [README.md:44-49]().

### DataProxy
A feature data proxy class that wraps Polars DataFrames and provides overloaded arithmetic and comparison operators for fast vectorized expression evaluation in alpha research [vnpy/alpha/dataset/utility.py:24-31]().

### AlphaModel
The base class for all machine learning models in the `vnpy.alpha` module. It defines a standard interface for `train` and `predict` operations, supporting models like `Lasso`, `LightGBM`, and `MLP` [README.md:51-59]().

### AlphaLab
A research environment designed to manage the end-to-end workflow from data acquisition to strategy backtesting [README.md:65-69]().

### IC (Information Coefficient)
A statistical measure of factor prediction accuracy, defined as the correlation between factor values and subsequent asset returns.

Sources: [README.md:44-78](), [vnpy/alpha/dataset/utility.py:24-31]()

---

## System Data Flow Diagrams

### Market Data Flow (Natural Language to Code)
This diagram illustrates how a market price update moves from the external exchange into the core code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Price Update"]
        B["Trading Strategy Logic"]
    end

    subgraph "Code Entity Space"
        C["Exchange API (C++/REST)"]
        D["BaseGateway.on_tick()"]
        E["EventEngine.put(EVENT_TICK)"]
        F["OmsEngine.update_tick()"]
        G["CtaEngine.process_tick_event()"]
    end

    A --> C
    C --> D
    D --> E
    E -- "Dispatch" --> F
    E -- "Dispatch" --> G
    G --> B
```
Sources: [vnpy/trader/gateway.py:99-106](), [vnpy/trader/engine.py:155-162]()

### Order Execution Flow (Natural Language to Code)
This diagram maps the high-level intent of sending an order to the specific classes and methods responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'Buy 1 lot of Gold'"]
    end

    subgraph "Code Entity Space"
        direction TB
        ME["MainEngine.send_order()"]
        OR["OrderRequest"]
        GW["BaseGateway.send_order()"]
        API["External API Call"]
    end

    UserIntent --> ME
    ME --> OR
    OR --> GW
    GW --> API
```
Sources: [vnpy/trader/engine.py:207-215](), [vnpy/trader/gateway.py:203-218]()

---

## Optimization Terms

### Brute Force (BF) Optimization
A method that evaluates every possible combination of parameters defined in `OptimizationSetting`. Handled by `run_bf_optimization` [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:218-220]().

### Genetic Algorithm (GA) Optimization
An evolutionary approach to find optimal parameters by simulating natural selection (crossover, mutation, selection). Handled by `run_ga_optimization` [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:230-233]().

Sources: [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:218-233]()