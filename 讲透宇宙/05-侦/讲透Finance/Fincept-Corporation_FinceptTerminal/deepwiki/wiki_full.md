# Page: Overview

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

# Page: Getting Started

# Getting Started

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
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



This page guides users through downloading, installing, and running Fincept Terminal for the first time. It covers system requirements, platform-specific installation steps, and the automated setup process that initializes the environment.

For detailed technical documentation of the setup system, see [Installation & Setup](#2.1) and [First Run & Environment Setup](#2.2).

## Overview

Fincept Terminal is a pure native C++20 desktop application designed as an open-source alternative to Bloomberg Terminal [README.md:42-45](). It delivers high-performance financial intelligence through a single native binary.

- **Frontend**: Qt 6.8.3 (Widgets & Charts) [docs/GETTING_STARTED.md:28-31]()
- **Analytics**: Embedded Python 3.11.9 [docs/GETTING_STARTED.md:48]()
- **Database**: SQLite via Qt6 Sql [docs/GETTING_STARTED.md:31]()
- **Architecture**: Native C++20 with a DataHub pub/sub messaging core [README.md:44]().

**Key Architectural Decision**: The application uses pinned toolchain versions (Qt 6.8.3, Python 3.11.9) to ensure stability across analytics modules and UI rendering. The build system enforces these versions with `FATAL_ERROR` checks [docs/GETTING_STARTED.md:38-40]().

Sources: [README.md:42-45](), [docs/GETTING_STARTED.md:28-48]()

## System Requirements

| Component | Requirement |
|-----------|-------------|
| **Operating Systems** | Windows 10/11, macOS 11+, Linux (glibc 2.31+) [docs/GETTING_STARTED.md:49]() |
| **Compiler** | MSVC 19.38 / GCC 12.3 / Apple Clang 15.0 [docs/GETTING_STARTED.md:44]() |
| **CMake** | 3.27.7 [docs/GETTING_STARTED.md:45]() |
| **Qt** | 6.8.3 [docs/GETTING_STARTED.md:47]() |
| **Python** | 3.11.9 [docs/GETTING_STARTED.md:48]() |

### Platform-Specific Dependencies

The `setup.sh` script automates the installation of these dependencies:

| Platform | Requirements |
|----------|--------------|
| **Linux** | `libgl1-mesa-dev`, `libxkbcommon-x11-dev`, `libssl-dev`, `libsecret-1-dev` [setup.sh:58-67]() |
| **macOS** | `homebrew`, `cmake`, `ninja`, `python@3.11`, `openssl@3` [setup.sh:89-94]() |
| **Windows** | Visual Studio 2022 17.8+, Win10 SDK 10.0.22621.0 [docs/GETTING_STARTED.md:49-53]() |

Sources: [setup.sh:53-95](), [docs/GETTING_STARTED.md:38-55]()

## Download & Installation

### Option 1: Download Installer (Recommended)
Official releases are provided for major platforms [README.md:66-75](). The installer versions are tracked in `updates.json` [updates.json:1-27]().

| Platform | Format | Action |
|----------|--------|--------|
| **Windows x64** | `.exe` | Run installer → launch `FinceptTerminal.exe` [updates.json:7]() |
| **Linux x64** | `.run` | `chmod +x` → run installer [updates.json:14]() |
| **macOS ARM** | `.dmg` | Open DMG → drag to Applications [updates.json:21]() |

### Option 2: Build from Source
For developers, the project uses CMake presets to simplify the build process [docs/GETTING_STARTED.md:84-100]():

```bash
git clone https://github.com/Fincept-Corporation/FinceptTerminal.git
cd FinceptTerminal/fincept-qt

# Build (example for Linux)
cmake --preset linux-release
cmake --build --preset linux-release

# Run
./build/linux-release/FinceptTerminal
```

Sources: [README.md:66-75](), [docs/GETTING_STARTED.md:84-107](), [updates.json:1-27]()

## Automated Setup System

Fincept Terminal includes a `setup.sh` (Linux/macOS) and `setup.bat` (Windows) suite to automate environment preparation. This script handles the installation of the pinned Qt version and system build tools.

### Setup Script Logic

The `setup.sh` script follows a sequential verification and installation process to ensure the developer environment matches production requirements [setup.sh:30-170]().

Titled Diagram: Setup Execution Pipeline
```mermaid
graph TB
    Start["Launch setup.sh"] --> DetectOS["Detect OS (Linux/macOS)"]
    DetectOS --> InstallSys["Step 1: Install System Tools (apt/brew)"]
    InstallSys --> VerifyComp["Step 2: Verify Compiler (GCC 12.3+/Clang 15+)"]
    VerifyComp --> VerifyCMake["Step 3: Verify CMake 3.27+"]
    VerifyCMake --> VerifyPy["Step 4: Verify Python 3.11+"]
    VerifyPy --> InstallQt["Step 5: Install Pinned Qt 6.8.3 (via aqtinstall)"]
    InstallQt --> ConfigBuild["Step 6: CMake Configuration"]
    ConfigBuild --> Done["Setup Complete"]
```

**Code Entities**:
- `aqtinstall` - Used to fetch exact Qt binaries without the heavy Online Installer [setup.sh:157-170]().
- `QT_VERSION="6.8.3"` - Pinned version enforced across the stack [setup.sh:13]().

Sources: [setup.sh:1-170]()

## First Run Experience

On the first launch, the application initializes its local infrastructure. This is orchestrated by the C++ core and involves Python environment setup and database migration.

### Bridge: Natural Language to Code Entities

The following diagram maps high-level "First Run" concepts to specific classes and files in the codebase.

Titled Diagram: Initialization Logic Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Setup["Environment Setup"]
        Run["Script Execution"]
        Data["Local Storage"]
    end

    subgraph "Code Entity Space"
        PythonSetupManager["PythonSetupManager"]
        PythonRunner["PythonRunner"]
        DatabaseManager["DatabaseManager"]
        Venv1["venv-numpy1"]
        Venv2["venv-numpy2"]
    end

    Setup --- PythonSetupManager
    Run --- PythonRunner
    Data --- DatabaseManager
    PythonSetupManager --> Venv1
    PythonSetupManager --> Venv2
```

**Key Entities**:
- `PythonRunner`: Singleton managing the execution of Python analytics scripts [docs/GETTING_STARTED.md:192]().
- `venv-numpy1` / `venv-numpy2`: Dual virtual environments to handle conflicting library requirements (e.g., legacy vs. modern NumPy) [README.md:2.2]().

Sources: [docs/GETTING_STARTED.md:123-167](), [README.md:2.2](), [docs/CONTRIBUTING.md:151]()

### Dual Virtual Environment Strategy

Fincept Terminal uses two distinct Python virtual environments to resolve dependency conflicts between various financial libraries.

| Environment | Primary Use Case |
|-------------|------------------|
| **venv-numpy1** | Legacy analytics, CFA-level modules requiring NumPy 1.x compatibility. |
| **venv-numpy2** | Modern AI agents, ML models, and libraries compatible with NumPy 2.x. |

For more details on how the `PythonRunner` routes requests between these environments, see [First Run & Environment Setup](#2.2).

## Verification Checklist

Once the application is running, verify the installation by:
1. **Guest Access**: Click "Continue as Guest" to bypass authentication during initial testing [docs/GETTING_STARTED.md:161]().
2. **Markets Tab**: Ensure market data loads (verifies `MarketDataService` and network connectivity) [docs/GETTING_STARTED.md:162]().
3. **Python Check**: Run a simple analytics module (verifies `PythonRunner` and venv integrity).

Sources: [docs/GETTING_STARTED.md:157-164]()

---

# Page: Installation & Setup

# Installation & Setup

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
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



## Purpose and Scope

Fincept Terminal v4 is a high-performance, native C++20 desktop application built with the **Qt 6.8.3** framework. The v4 architecture prioritizes bare-metal performance and deep integration with a pinned **Python 3.11.9** runtime for financial analytics, AI agents, and quantitative research. [README.md:42-45]().

This document details the platform-specific system requirements, pinned toolchain versions, and the automated setup procedures using the `setup.sh` and `setup.bat` scripts. It provides the technical foundation for transitioning from a raw source tree to a functional terminal environment.

---

## Toolchain & System Requirements

Fincept Terminal enforces strict versioning for its build environment to prevent compiler-version drift and ensure binary compatibility across the three supported platforms. [fincept-qt/CMakeLists.txt:54-57]().

### Pinned Toolchain Versions

| Tool | Pinned Version | File Reference |
| :--- | :--- | :--- |
| **Qt Framework** | 6.8.3 | [setup.sh:13](), [.github/workflows/build-cpp.yml:9]() |
| **CMake** | 3.27.7+ | [setup.sh:15](), [fincept-qt/CMakeLists.txt:1]() |
| **Python** | 3.11.9 | [setup.sh:14](), [README.md:8]() |
| **MSVC (Windows)** | 19.40 (VS 2022 17.10) | [fincept-qt/CMakeLists.txt:58-67]() |
| **GCC (Linux)** | 12.3+ | [setup.sh:16](), [fincept-qt/CMakeLists.txt:68-72]() |
| **Clang (macOS)** | 15.0+ (Xcode 15.2) | [setup.sh:17](), [fincept-qt/CMakeLists.txt:73-77]() |

### Minimum System Specifications

| Component | Requirement | Notes |
| :--- | :--- | :--- |
| **OS** | Win 10+, macOS 13+, Linux (glibc 2.35+) | Ubuntu 22.04+ / macOS 13.0+ required [setup.sh:136](), [fincept-qt/CMakeLists.txt:71]() |
| **Architecture** | x86_64 / ARM64 | Native support for Apple Silicon and Windows ARM64 [.github/workflows/build-cpp.yml:30-64]() |
| **RAM** | 8 GB minimum | 16 GB recommended for local LLM and QuantLib modules |
| **Network** | TLS 1.3 Support | Mandatory OpenSSL backend for WebSocket stability [fincept-qt/src/app/main.cpp:150-165]() |

**Sources:** [setup.sh:12-18](), [fincept-qt/CMakeLists.txt:1-77](), [fincept-qt/src/app/main.cpp:150-165]()

---

## Automated Installation Flow

The repository provides `setup.sh` (Linux/macOS) and `setup.bat` (Windows) to automate environment bootstrapping, including system dependencies and Qt SDK installation.

### Setup Logic & Execution (`setup.sh`)

The script follows a 7-step sequence to prepare the machine for compilation:

1.  **System Tools**: Installs base dependencies via `apt`, `pacman`, `dnf`, or `brew` (e.g., `git`, `cmake`, `ninja`, `pkg-config`, `libssl-dev`). [setup.sh:53-96]()
2.  **Compiler Verification**: Checks if the installed `g++` or `clang++` meets the pinned version requirements. [setup.sh:125-138]()
3.  **CMake Check**: Ensures `cmake` is version 3.27 or higher. [setup.sh:140-146]()
4.  **Python Check**: Verifies Python 3.11 presence for the analytics bridge. [setup.sh:148-155]()
5.  **Qt Installation (`aqtinstall`)**: If Qt 6.8.3 is not found, the script creates a temporary virtual environment (`.aqt-venv`) and uses `aqtinstall` to download the pinned Qt binaries and required modules (`qtcharts`, `qtwebsockets`, `qtmultimedia`, `qtwebengine`). [setup.sh:157-170]()
6.  **CMake Configuration**: Invokes CMake using platform-specific presets. [setup.sh:37-43]()
7.  **Compilation**: Executes the build via the native build tool (Ninja or MSVC).

### Implementation Diagram: Setup & Build Pipeline

```mermaid
graph TD
    subgraph "Execution: setup.sh / setup.bat"
        Start["Start Setup Script"]
        DepCheck["[Step 1-4] Verify Toolchain Versions"]
        QtCheck{"[Step 5] Qt 6.8.3 Found?"}
        AQT["aqt install-qt 6.8.3"]
        CMakeConfig["[Step 6] CMake Configuration"]
        Compile["[Step 7] Build Binaries"]
    end

    subgraph "Code Entities"
        CML["fincept-qt/CMakeLists.txt"]
        CPS["CMakePresets.json"]
        MNG["PythonSetupManager"]
        APP["FinceptTerminal.exe"]
    end

    Start --> DepCheck
    DepCheck -- "Version Check Fail" --> Error["Exit with Actionable Error"]
    DepCheck -- "Pass" --> QtCheck
    QtCheck -- "No" --> AQT
    AQT --> CMakeConfig
    QtCheck -- "Yes" --> CMakeConfig
    CMakeConfig --> CML
    CML --> CPS
    CPS --> Compile
    Compile --> APP
    APP --> MNG

    style Start fill:#ffffff,stroke:#333,stroke-width:2px
    style APP fill:#ffffff,stroke:#333,stroke-width:4px
```

**Sources:** [setup.sh:1-170](), [fincept-qt/CMakeLists.txt:1-142](), [fincept-qt/src/app/main.cpp:149-180]()

---

## Build System Configuration

Fincept Terminal utilizes a sophisticated CMake setup to manage cross-platform nuances, including compiler caching and TLS backends.

### Compiler Caching (ccache/sccache)
To reduce clean rebuild times by 5-20x, the build system automatically detects and configures `ccache` or `sccache`. It generates a custom launcher script (`ccache_launcher.sh` / `.cmd`) that enforces content-based hashing and PCH-aware sloppiness flags. [fincept-qt/CMakeLists.txt:79-142]().

### TLS Backend Enforcement
Across all platforms, the terminal forces the **OpenSSL** TLS backend. This bypasses instabilities found in macOS SecureTransport and Windows Schannel when handling rapid WebSocket close/reconnect frames in the `ExchangeSessionManager`. [fincept-qt/src/app/main.cpp:150-165]().

### Platform-Specific Logic

| Platform | Compiler | Key Implementation Detail |
| :--- | :--- | :--- |
| **Windows** | MSVC 19.40 | Direct `rc.exe` discovery to bypass incompatible `clang-cl` wrappers for `app.rc`. [fincept-qt/CMakeLists.txt:3-34]() |
| **Linux** | GCC 12.3 | Requires `libsecret-1-dev` for `SecureStorage` and `libxcb-cursor0` for Qt6. [setup.sh:58-67]() |
| **macOS** | Clang 15.0 | Includes a "Self-heal" routine for Homebrew Python's `pyexpat` to fix symbol errors on macOS 14/15. [setup.sh:96-121]() |

**Sources:** [fincept-qt/CMakeLists.txt:3-142](), [fincept-qt/src/app/main.cpp:150-165](), [setup.sh:96-121]()

---

## Python Runtime & Dependency Management

Post-C++ compilation, the `PythonSetupManager` ensures the presence of the analytics runtime. The terminal uses a dual-environment strategy to isolate legacy quantitative code from modern AI frameworks.

### Environment Implementation

1.  **venv-numpy1**: Supports legacy `QuantLib` and older analytical scripts.
2.  **venv-numpy2**: The primary environment for AI Agents (Agno, OpenAI) and real-time data connectors (yfinance, AkShare). [README.md:53-59]()

### Implementation Diagram: Python Environment Bootstrap

```mermaid
graph TD
    subgraph "main.cpp Entrypoint"
        Init["main()"]
        PSM["PythonSetupManager::ensure_ready()"]
    end

    subgraph "Storage & Config"
        AppPaths["AppPaths::python_venv_dir()"]
        Reqs["requirements-numpy2.txt"]
    end

    subgraph "Runtime Environments"
        V1["venv-numpy1 (Legacy)"]
        V2["venv-numpy2 (AI/Modern)"]
    end

    Init --> PSM
    PSM --> AppPaths
    PSM --> Reqs
    PSM -- "Check Existence" --> V2
    V2 -- "Missing" --> Pip["python -m pip install -r"]
    Pip --> V2
    PSM -- "Check Existence" --> V1
```

**Sources:** [fincept-qt/src/app/main.cpp:27](), [README.md:52-59](), [setup.sh:148-155]()

---

## Post-Installation Verification

After a successful build, the following checklist confirms the integrity of the installation:

1.  **Binary Execution**: Launch `FinceptTerminal`. The `InstanceLock` ensures only one primary instance is active per profile. [fincept-qt/src/app/main.cpp:121-131]()
2.  **Database Migration**: On first run, the `MigrationRunner` applies SQLite schema updates to `workspace.db`. [fincept-qt/src/app/main.cpp:76]()
3.  **Shell Initialization**: The `TerminalShell` initializes registries for `WindowRegistry`, `ActionRegistry`, and `PanelRegistry`. [fincept-qt/src/app/TerminalShell.cpp:44-71]()
4.  **Update Service**: Verify the `UpdateService` can parse the `updates.json` manifest for future versioning. [fincept-qt/src/screens/about/AboutScreen.cpp:165](), [updates.json:1-27]()

**Sources:** [fincept-qt/src/app/main.cpp:76-131](), [fincept-qt/src/app/TerminalShell.cpp:44-71](), [updates.json:1-27]()

---

# Page: First Run & Environment Setup

# First Run & Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [fincept-qt/scripts/yfinance_data.py](fincept-qt/scripts/yfinance_data.py)
- [fincept-qt/src/python/PythonSetupManager.cpp](fincept-qt/src/python/PythonSetupManager.cpp)
- [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp](fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp)
- [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp](fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp)
- [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp](fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h)
- [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp](fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioTypes.h](fincept-qt/src/screens/portfolio/PortfolioTypes.h)
- [fincept-qt/src/screens/setup/SetupScreen.cpp](fincept-qt/src/screens/setup/SetupScreen.cpp)
- [fincept-qt/src/screens/setup/SetupScreen.h](fincept-qt/src/screens/setup/SetupScreen.h)
- [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h](fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h)
- [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp](fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp)

</details>



This page documents the first-run setup process that executes when Fincept Terminal launches for the first time. The system utilizes `PythonSetupManager` to orchestrate a UV-first bootstrapping process, installing Python 3.11.9, creating dual virtual environments (`venv-numpy1` and `venv-numpy2`), and executing initial database migrations.

**Scope**: This page covers the automated setup execution, virtual environment creation, and the integration of the database migration runner during the initial launch.

---

## Setup System Architecture

The setup system is implemented as a C++/Qt service that manages external processes (UV and Python) to build the local runtime environment. It also initializes the persistence layer.

### Code Entity Mapping
| Code Entity | Role | File |
|:---|:---|:---|
| `fincept::python::PythonSetupManager` | Singleton orchestrator for environment bootstrapping. | [fincept-qt/src/python/PythonSetupManager.cpp:26-31]() |
| `fincept::screens::SetupScreen` | UI component displaying progress bars and network speed. | [fincept-qt/src/screens/setup/SetupScreen.cpp:35-57]() |
| `fincept::MigrationRunner` | Executes SQLite schema updates in sequence. | [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:23-28]() |
| `fincept::AppPaths` | Resolves platform-specific installation directories. | [fincept-qt/src/python/PythonSetupManager.cpp:33-35]() |

### Setup Data Flow
```mermaid
graph TB
    subgraph "UI_Layer"
        SS["SetupScreen"]
        PB["Step Progress Bars"]
        NSM["NetSpeedMeter"]
    end
    
    subgraph "Management_Layer"
        PSM["PythonSetupManager (Singleton)"]
        MR["MigrationRunner"]
        Status["SetupStatus Struct"]
    end
    
    subgraph "Execution_Flow"
        UV_EXE["uv_path()"]
        PY_FIND["base_python_path()"]
        VENV["create_venv() x2"]
        PKG["install_packages() x2"]
        DB_MIG["run_migrations()"]
    end
    
    subgraph "Persistence"
        FS["File System"]
        Marker[".packages_installed marker"]
        DB["fincept.db"]
    end

    SS -- "connects to" --> PSM
    PSM -- "calls" --> UV_EXE
    PSM -- "calls" --> PY_FIND
    PSM -- "1" --> VENV
    PSM -- "2" --> PKG
    PSM -- "3" --> DB_MIG
    
    PKG -- "writes" --> Marker
    DB_MIG -- "updates" --> DB
    FS -- "root()" --> PSM
```
**Sources**: [fincept-qt/src/python/PythonSetupManager.cpp:26-90](), [fincept-qt/src/screens/setup/SetupScreen.cpp:70-126](), [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:1-28]()

---

## First Run Detection & Status

On application startup, the system evaluates the environment's readiness. A setup is required if the UV binary is missing, Python is not found, or the virtual environments are stale.

### Setup Status Evaluation
The `SetupStatus` struct tracks readiness across several vectors:
* **UV Binary**: Presence of the UV executable in the root install directory [fincept-qt/src/python/PythonSetupManager.cpp:37-43]().
* **Python Runtime**: Detection of the base Python 3.11.9 runtime via `uv python find` [fincept-qt/src/python/PythonSetupManager.cpp:45-81]().
* **Venv Readiness**: A venv is considered "ready" if the `.packages_installed` marker file matches the expected SHA-256 hash of the requirements file [fincept-qt/src/python/PythonSetupManager.cpp:109-132]().

### Verification Logic
If a marker is missing or a partial install is detected, `PythonSetupManager` enters a slow-path verification using `uv pip list` [fincept-qt/src/python/PythonSetupManager.cpp:135-164](). It normalizes package names (PEP 503) to ensure that version specifiers and extras do not cause false-negative mismatches [fincept-qt/src/python/PythonSetupManager.cpp:167-189]().

**Sources**: [fincept-qt/src/python/PythonSetupManager.cpp:45-81](), [fincept-qt/src/python/PythonSetupManager.cpp:135-189]()

---

## Setup Execution Flow

The setup process uses **UV**, a high-performance Python package manager, to achieve parallel environment creation.

```mermaid
sequenceDiagram
    participant UI as SetupScreen
    participant PSM as PythonSetupManager
    participant UV as uv (External)
    participant MR as MigrationRunner

    UI->>PSM: on_begin_setup()
    PSM->>UV: uv python find 3.11.9
    PSM->>UI: progress_changed("python", 100)
    
    par Create Environments
        PSM->>UV: uv venv venv-numpy1
        PSM->>UV: uv venv venv-numpy2
    end
    PSM->>UI: progress_changed("venv", 100)
    
    par Install Dependencies
        PSM->>UV: uv pip install -r requirements-numpy1.txt
        PSM->>UV: uv pip install -r requirements-numpy2.txt
    end
    
    PSM->>MR: MigrationRunner::run()
    MR->>MR: Apply v001...v038
    
    PSM->>UI: setup_complete(true)
```

### Performance Optimizations
`PythonSetupManager` configures the UV environment to maximize speed and reliability [fincept-qt/src/python/PythonSetupManager.cpp:93-107]():
* **Hardlinks**: `UV_LINK_MODE=hardlink` is used to share package data across environments without duplicating disk space.
* **Bytecode Compilation**: `UV_COMPILE_BYTECODE=1` ensures Python scripts start faster by pre-compiling `.pyc` files during installation.
* **Concurrency**: Thread counts for downloads and installs are clamped (e.g., 2-8 threads) based on the system's `idealThreadCount` to prevent RAM exhaustion [fincept-qt/src/python/PythonSetupManager.cpp:95-104]().

**Sources**: [fincept-qt/src/python/PythonSetupManager.cpp:93-107](), [fincept-qt/src/screens/setup/SetupScreen.cpp:129-140]()

---

## Database Migration Runner

After environment setup, the terminal executes database migrations to ensure the local SQLite schema is up-to-date.

### Migration Lifecycle
The `MigrationRunner` uses a `schema_version` table to track the current state [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:21-31](). 
1. **Registration**: Migrations are registered at static-init time via functions like `register_migration_v017` [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp:39-45]().
2. **Execution**: The `run()` method applies all pending migrations in version order [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:28]().
3. **Atomic Updates**: Each migration is applied within a transaction to maintain database integrity [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:41-42]().

### Example Migration: v017
Migration `v017_perf_indexes` adds critical indexes to the `instruments` and `news_articles` tables to optimize startup-critical queries [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp:23-35]().

**Sources**: [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:14-46](), [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp:1-48]()

---

## UI Components & Progress Tracking

The `SetupScreen` provides the visual interface for the first-run process, featuring step-by-step progress bars and liveness indicators.

### Progress Monitoring
* **Step Bars**: The UI builds rows for `uv`, `python`, `venv`, and the two package environments [fincept-qt/src/screens/setup/SetupScreen.cpp:121-126]().
* **Network Speed**: A `NetSpeedMeter` and `SpeedSparkline` provide real-time feedback on download activity [fincept-qt/src/screens/setup/SetupScreen.cpp:50-53]().
* **Timeout Protection**: A 15-minute timer ensures the application does not hang indefinitely if an external process fails to report back [fincept-qt/src/screens/setup/SetupScreen.cpp:45-48]().

### Language Localization
The `SetupScreen` includes a `LanguageSwitcher` in the top-right corner, allowing users to change the terminal's language before the installation process begins [fincept-qt/src/screens/setup/SetupScreen.cpp:79-83]().

**Sources**: [fincept-qt/src/screens/setup/SetupScreen.cpp:40-57](), [fincept-qt/src/screens/setup/SetupScreen.cpp:148-180]()

---

# Page: Core Architecture

# Core Architecture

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
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/datahub/DataHub.cpp](fincept-qt/src/datahub/DataHub.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp](fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



Fincept Terminal is a high-performance, native C++20 desktop application built on the **Qt6** framework. It utilizes a multi-layered architecture designed for financial intelligence, integrating real-time market data, CFA-level quantitative analytics via embedded **Python**, and AI-driven automation through the **Model Context Protocol (MCP)**.

For details on the specific technologies used, see [Technology Stack & Build System](#3.1).

## System Layer Architecture

The codebase is organized into a four-layer design that separates low-level platform concerns from high-level financial modules.

```mermaid
graph TD
    subgraph "UI Layer"
        UI_MW["MainWindow"]
        UI_SC["Screens (50+)"]
        UI_WD["Widgets/Charts"]
        UI_TH["ThemeManager (Obsidian)"]
    end

    subgraph "Application Layer"
        APP_TS["TerminalShell"]
        APP_SM["SessionManager"]
        APP_DH["DataHub (Pub/Sub)"]
        APP_AM["AuthManager"]
    end

    subgraph "Infrastructure Layer"
        INF_PR["PythonRunner"]
        INF_TS["Trading/ExchangeService"]
        INF_MS["MarketDataService"]
        INF_MCP["McpManager"]
    end

    subgraph "Platform Layer"
        PL_DB["SQLite / MigrationRunner"]
        PL_SS["SecureStorage (Keyring)"]
        PL_NET["HttpClient / WebSockets"]
        PL_CH["CrashHandler"]
    end

    UI_MW --> APP_TS
    APP_TS --> UI_SC
    UI_SC --> APP_DH
    APP_DH --> INF_TS
    APP_DH --> INF_MS
    INF_PR --> PL_DB
    INF_MCP --> INF_PR
```
**Sources:** [fincept-qt/src/app/main.cpp:149-250](), [fincept-qt/src/app/TerminalShell.cpp:44-160]()

## Key Architectural Components

### 1. Application Entrypoint & Window Management
The application starts in `main.cpp`, which initializes core services, enforces TLS backends (OpenSSL), and manages single-instance logic via `InstanceLock` [fincept-qt/src/app/main.cpp:149-165](). The `TerminalShell` acts as the primary orchestrator for the application lifecycle, managing profiles and workspace catalogs [fincept-qt/src/app/TerminalShell.cpp:39-60]().
*   **Multi-Window Support:** `WindowCycler` and `WindowRegistry` manage multiple `WindowFrame` instances across monitors [fincept-qt/src/app/main.cpp:121-131]().
*   **Lazy Loading:** Screens are managed and surfaced via specialized routers and the `ComponentCatalog`.
*   **State Persistence:** `SessionManager` and `WorkspaceSnapshotRing` track window geometry and dock layouts across restarts [fincept-qt/src/app/main.cpp:20-32]().
*   For details, see [Application Entrypoint & Window Management](#3.2).

**Sources:** [fincept-qt/src/app/main.cpp:149-165](), [fincept-qt/src/app/TerminalShell.cpp:52-80](), [fincept-qt/src/app/main.cpp:121-131]()

### 2. DataHub Pub/Sub System
The `DataHub` is the central message bus of the terminal. It is a thread-safe, topic-based system that decouples data producers from UI consumers [fincept-qt/src/app/main.cpp:57-58]().
*   **Topic Policies:** Managed via `TopicPolicy`, defining TTL, minimum intervals, and coalescing rules for high-frequency data like `market:quote` [fincept-qt/src/app/main.cpp:58-58]().
*   **Metatypes:** `DataHubMetaTypes` registers complex financial structures for safe transmission across threads [fincept-qt/src/app/main.cpp:24-24]().
*   For details, see [DataHub Pub/Sub Architecture](#3.3).

**Sources:** [fincept-qt/src/app/main.cpp:57-58](), [fincept-qt/src/app/main.cpp:24-24]()

### 3. Python Runtime & Dual Environment
Fincept Terminal embeds Python 3.11+ to execute analytics and AI agents [README.md:8-8](). It manages virtual environments through `PythonSetupManager` to handle library versioning [fincept-qt/src/app/main.cpp:27-27]().
*   **Service Dispatch:** `AgentService` and `AlphaArenaEngine` dispatch complex tasks to the Python runtime [fincept-qt/src/app/main.cpp:33-46]().
*   **Streaming Protocol:** Facilitates real-time feedback for AI personas and quantitative models.
*   For details, see [Python Runtime & Dual Environment Strategy](#3.4).

**Sources:** [README.md:8-8](), [fincept-qt/src/app/main.cpp:27-33](), [fincept-qt/src/app/main.cpp:46-46]()

### 4. Database & Persistence
Local state is managed via **SQLite** with a repository-based abstraction layer.
*   **Migrations:** `MigrationRunner` handles versioned schema updates [fincept-qt/src/app/main.cpp:76-76]().
*   **Repositories:** Specific data domains are handled by classes like `SettingsRepository` and `NewsArticleRepository` [fincept-qt/src/app/main.cpp:72-73]().
*   **Workspace DB:** `WorkspaceDb` and `WorkspaceSnapshotRing` provide per-profile persistence for layouts and state [fincept-qt/src/app/TerminalShell.cpp:25-26]().
*   For details, see [Database & Local Persistence](#3.5).

**Sources:** [fincept-qt/src/app/main.cpp:72-76](), [fincept-qt/src/app/TerminalShell.cpp:25-26]()

## Code Entity Mapping

The following diagram maps high-level system concepts to their specific implementation classes and entry points.

```mermaid
classDiagram
    class ApplicationEntry {
        <<main.cpp>>
        +main(argc, argv)
        +wire_app_lifecycle()
    }
    class LifecycleShell {
        <<TerminalShell>>
        +initialise()
        +active_profile_id()
    }
    class MessagingBus {
        <<DataHub>>
        +publish(topic, payload)
        +subscribe(topic, callback)
    }
    class TranslationManager {
        <<LanguageManager>>
        +set_language(code)
        +detect_system_language()
    }
    class Persistence {
        <<Database>>
        +MigrationRunner runner
        +QSqlDatabase db
    }

    ApplicationEntry ..> LifecycleShell : initializes
    LifecycleShell ..> MessagingBus : utilizes
    LifecycleShell ..> TranslationManager : configures
    MessagingBus ..> Persistence : uses for history
```
**Sources:** [fincept-qt/src/app/main.cpp:149-165](), [fincept-qt/src/app/TerminalShell.cpp:39-75](), [fincept-qt/src/core/i18n/LanguageManager.cpp:53-72]()

## Core Design Patterns

| Pattern | Implementation | Purpose |
|:---|:---|:---|
| **Singleton** | `TerminalShell`, `DataHub`, `LanguageManager` | Ensures global access to core service coordinators [fincept-qt/src/app/TerminalShell.cpp:39-42](), [fincept-qt/src/core/i18n/LanguageManager.cpp:17-20](). |
| **Pub/Sub** | `DataHub` | Decouples data providers (Services) from UI consumers (Widgets) [fincept-qt/src/app/main.cpp:57-58](). |
| **Repository** | `SettingsRepository`, `NewsArticleRepository` | Abstracts SQLite storage logic from business logic [fincept-qt/src/app/main.cpp:72-73](). |
| **Observer** | `MonitorWatcher` | Reacts to OS-level display topology changes to rescue windows [fincept-qt/src/app/TerminalShell.cpp:75-81](). |
| **Adapter** | `PolymarketAdapter`, `KalshiAdapter` | Normalizes disparate prediction market APIs into a standard interface [fincept-qt/src/app/main.cpp:52-53](). |

**Sources:** [fincept-qt/src/app/TerminalShell.cpp:39-81](), [fincept-qt/src/app/main.cpp:52-73](), [fincept-qt/src/core/i18n/LanguageManager.cpp:17-20]()

---

# Page: Technology Stack & Build System

# Technology Stack & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [Dockerfile](Dockerfile)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/CMakePresets.json](fincept-qt/CMakePresets.json)
- [fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py](fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py](fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py](fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.cpp](fincept-qt/src/screens/backtesting/BacktestingScreen.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.h](fincept-qt/src/screens/backtesting/BacktestingScreen.h)
- [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp](fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h)
- [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp](fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp)
- [fincept-qt/src/services/backtesting/BacktestingService.cpp](fincept-qt/src/services/backtesting/BacktestingService.cpp)
- [fincept-qt/src/services/backtesting/BacktestingTypes.h](fincept-qt/src/services/backtesting/BacktestingTypes.h)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



Fincept Terminal is a high-performance, native desktop application built on the **C++20** standard and the **Qt 6.8.3** framework. The system is designed for low-latency financial intelligence, leveraging a multi-process architecture where a C++ core orchestrates UI, real-time data streaming, and specialized Python analytics environments.

## Core Technology Stack

The application utilizes a tiered stack where C++ handles high-frequency tasks (networking, rendering, data bus) and Python handles complex quantitative modeling.

| Layer | Technology | Version | Role |
| :--- | :--- | :--- | :--- |
| **Language** | C++ | C++20 | Core application logic and performance-critical paths. |
| **UI Framework** | Qt | 6.8.3 | Window management, 2D/3D charts, and hardware-accelerated rendering. |
| **Build System** | CMake | 3.27.7+ | Cross-platform build orchestration and dependency management. |
| **Compiler** | GCC / MSVC / Clang | 12.3+ / 19.40+ / 15.0+ | Pinned toolchains to prevent architectural drift. |
| **Analytics** | Python | 3.11.9 | Quantitative research, AI agents, and financial modeling. |

**Sources:** [fincept-qt/CMakeLists.txt:36-77](), [.github/workflows/build-cpp.yml:7-11](), [Dockerfile:22-26]()

---

## Build System Architecture

The build system is managed by **CMake**, utilizing a modular approach with `FetchContent` for external dependencies and **Ninja** as the preferred generator for high-speed parallel compilation.

### Dependency Management (FetchContent)
Fincept Terminal avoids "DLL Hell" and system-level dependency conflicts by using CMake's `FetchContent` module. This ensures that every developer and CI runner builds against the exact same commit of third-party libraries.

### Compiler Enforcement
To maintain stability across Windows, Linux, and macOS, the build system enforces strict compiler versions. Failure to meet these requirements results in a `FATAL_ERROR` during the configuration phase to prevent cryptic template errors. Notably, MSVC is pinned to **19.40 (VS 2022 17.10)** to ensure UCRT compatibility with newer Windows 11 builds [fincept-qt/CMakeLists.txt:58-67]().

```mermaid
graph TD
    subgraph "CMake Configuration Phase"
        CM["CMakeLists.txt"] --> PC["Pinned Toolchain Check"]
        PC -->|MSVC < 19.40| FE1["FATAL_ERROR: VS 2022 17.10+ required"]
        PC -->|GCC < 12.3| FE2["FATAL_ERROR: GCC 12.3+ required"]
        PC -->|Clang < 15.0| FE3["FATAL_ERROR: Clang 15.0+ required"]
        PC -->|Pass| RC["RC Compiler Logic"]
    end

    subgraph "Windows Resource Handling"
        RC -->|Win32| RCEXE["Force MSVC rc.exe bypass wrapper"]
        RCEXE --> FC["FetchContent Dependencies"]
    end

    subgraph "Dependency Resolution"
        FC --> ADS["Qt-Advanced-Docking-System"]
        FC --> QLO["QtLogger"]
    end

    subgraph "Compilation Strategy"
        FC --> UB["Unity Build (CMAKE_UNITY_BUILD)"]
        FC --> CCH["ccache / sccache integration"]
    end
```

**Sources:** [fincept-qt/CMakeLists.txt:3-34](), [fincept-qt/CMakeLists.txt:54-78](), [fincept-qt/CMakePresets.json:1-30]()

---

## Performance Optimization Strategies

### Unity Build Strategy
The project supports Unity Builds (controlled via `CMAKE_UNITY_BUILD`). This strategy merges multiple C++ translation units into a single large file before compilation, significantly reducing overhead from redundant header parsing.
*   **Implementation:** Enabled by default in release presets. It is explicitly disabled in the `win-dev` preset to allow for fast single-file incremental rebuilds during active development [fincept-qt/CMakePresets.json:17-26]().

### Compiler Caching
The system automatically detects and configures `ccache` or `sccache`. It generates a specialized launcher script (`ccache_launcher.sh` or `.cmd`) that exports environment variables like `CCACHE_SLOPPINESS=pch_defines` to ensure precompiled headers (PCH) work correctly with the cache [fincept-qt/CMakeLists.txt:118-142]().

### Resource Compiler (RC) Optimization
On Windows, the build system bypasses the standard CMake `llvm-rc` wrapper when using Clang-cl. It heuristically discovers the native `rc.exe` from the Windows SDK to avoid silent failures caused by incompatible C flags [fincept-qt/CMakeLists.txt:3-34]().

**Sources:** [fincept-qt/CMakeLists.txt:79-142](), [fincept-qt/CMakePresets.json:17-26]()

---

## CMakePresets.json Configuration

The `CMakePresets.json` file serves as the source of truth for build configurations across different environments.

| Preset Name | Build Type | Generator | Strategy |
| :--- | :--- | :--- | :--- |
| `win-dev` | `RelWithDebInfo` | Ninja | `CMAKE_UNITY_BUILD: OFF` for fast iteration. |
| `win-release` | `Release` | Ninja | Production build for Windows x64. |
| `linux-release` | `Release` | Ninja | Production build for Linux x86_64. |
| `macos-release` | `Release` | Ninja | Target 13.0 (Ventura) or newer. |

**Sources:** [fincept-qt/CMakePresets.json:5-71]()

---

## Continuous Integration & Deployment (CI/CD)

The project uses GitHub Actions for automated cross-platform verification and installer generation.

### Build Pipeline (`build-cpp.yml`)
The CI pipeline mirrors the local development environment by:
1.  Installing pinned compilers (e.g., `gcc-12` on Ubuntu 22.04) [build-cpp.yml:88-109]().
2.  Installing **Qt 6.8.3** via `install-qt-action` [build-cpp.yml:128-137]().
3.  Configuring OpenSSL via `vcpkg` on Windows [build-cpp.yml:114-125]().
4.  Handling Windows ARM64 cross-compilation by installing host x64 Qt tools for `moc`/`uic`/`rcc` [build-cpp.yml:140-150]().

### Dockerized Build Environment
A multi-stage `Dockerfile` is provided for Linux builds, pinning `debian:trixie-slim` to obtain `gcc-13` and `aqtinstall` for exact Qt 6.8.3 module matching [Dockerfile:40-138]().

```mermaid
graph LR
    subgraph "CI Environment Setup"
        A["Checkout"] --> B["ccache config"]
        B --> C["Install Qt 6.8.3<br/>(qtcharts, qtwebsockets, etc)"]
        C --> D["vcpkg OpenSSL<br/>(Windows Only)"]
    end

    subgraph "Build Execution (Code Entities)"
        D --> E["cmake -B build"]
        E --> F["cmake --build build"]
        F --> G["strip FinceptTerminal"]
    end

    subgraph "Deployment Logic"
        G --> H["Release Workflow"]
        H --> I["Artifact Generation<br/>(.exe, .dmg, AppImage)"]
    end
```

**Sources:** [.github/workflows/build-cpp.yml:70-155](), [Dockerfile:92-155]()

---

## Python Dual-Environment Strategy

To resolve dependency conflicts (specifically regarding NumPy versions), the system maintains two distinct Python virtual environments.

*   **venv-numpy1:** For legacy financial libraries (e.g., `vectorbt`, `gs-quant`) that require NumPy 1.x.
*   **venv-numpy2:** For modern AI/ML frameworks (e.g., `torch`, `openai`, `langchain`) that require NumPy 2.x.

The `PythonRunner` singleton dynamically routes execution to the appropriate environment based on the script path. For example, backtesting modules like `vectorbt_provider.py` are executed via the `PythonRunner` which handles the subprocess lifecycle and JSON-RPC communication [fincept-qt/src/services/backtesting/BacktestingService.cpp:92-139]().

**Sources:** [fincept-qt/src/services/backtesting/BacktestingService.cpp:67-93](), [Dockerfile:96-131]()

---

# Page: Application Entrypoint & Window Management

# Application Entrypoint & Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync_scripts.sh](.github/scripts/sync_scripts.sh)
- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/scripts/alphavantage_data.py](fincept-qt/scripts/alphavantage_data.py)
- [fincept-qt/scripts/voice/speech_to_text.py](fincept-qt/scripts/voice/speech_to_text.py)
- [fincept-qt/src/app/DockScreenRouter.cpp](fincept-qt/src/app/DockScreenRouter.cpp)
- [fincept-qt/src/app/DockScreenRouter.h](fincept-qt/src/app/DockScreenRouter.h)
- [fincept-qt/src/app/MainWindow.h](fincept-qt/src/app/MainWindow.h)
- [fincept-qt/src/app/MonitorPickerDialog.cpp](fincept-qt/src/app/MonitorPickerDialog.cpp)
- [fincept-qt/src/app/MonitorPickerDialog.h](fincept-qt/src/app/MonitorPickerDialog.h)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/WindowFrame.cpp](fincept-qt/src/app/WindowFrame.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/core/keys/WindowCycler.cpp](fincept-qt/src/core/keys/WindowCycler.cpp)
- [fincept-qt/src/core/layout/WorkspaceShell.cpp](fincept-qt/src/core/layout/WorkspaceShell.cpp)
- [fincept-qt/src/core/session/SessionManager.cpp](fincept-qt/src/core/session/SessionManager.cpp)
- [fincept-qt/src/core/session/SessionManager.h](fincept-qt/src/core/session/SessionManager.h)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/services/llm/LlmService.cpp](fincept-qt/src/services/llm/LlmService.cpp)
- [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp](fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp)
- [fincept-qt/src/trading/AccountDataStream.cpp](fincept-qt/src/trading/AccountDataStream.cpp)
- [fincept-qt/src/ui/navigation/CommandBar.cpp](fincept-qt/src/ui/navigation/CommandBar.cpp)
- [fincept-qt/src/ui/theme/ThemeManager.cpp](fincept-qt/src/ui/theme/ThemeManager.cpp)
- [fincept-qt/src/ui/theme/ThemeManager.h](fincept-qt/src/ui/theme/ThemeManager.h)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



## Purpose and Scope

This document details the initialization sequence and window management architecture of the Fincept Terminal C++/Qt6 codebase. It covers the transition from the `main.cpp` entrypoint to the `WindowFrame` (formerly `MainWindow`) orchestration, including multi-window support, the authentication gate, and the integration of the Advanced Docking System (ADS) for flexible UI layouts.

---

## Initialization Sequence

The application startup follows a multi-phase initialization strategy to ensure system dependencies (logging, crash handling, and Python runtimes) are established before the UI materializes.

### Entrypoint Logic
The `main` function in `src/app/main.cpp` performs critical low-level setup:
1.  **TLS Backend**: Forces the OpenSSL TLS backend across all platforms to avoid instability in native backends (Schannel/SecureTransport) during WebSocket close frames [fincept-qt/src/app/main.cpp:150-160]().
2.  **Profile Selection**: The `--profile` argument is parsed to set up per-profile data directories via `AppPaths` [fincept-qt/src/app/main.cpp:173-178]().
3.  **Crash Handling**: `fincept::crash::install()` is called early to capture minidumps for access violations or stack overflows [fincept-qt/src/app/main.cpp:180-185]().
4.  **Single Instance Enforcement**: `InstanceLock` ensures only one process runs per profile. Secondary instances signal the primary via IPC to open a new window and then terminate [fincept-qt/src/app/main.cpp:193-210]().

### Terminal Shell Initialization
The `TerminalShell` singleton coordinates the "Code Entity Space" during the transition to the UI:
*   **Registry Warm-up**: Touches `WindowRegistry`, `ActionRegistry`, and `PanelRegistry` to ensure singletons are constructed before `WindowFrame` registration [fincept-qt/src/app/TerminalShell.cpp:64-71]().
*   **Monitor Watcher**: Boots `MonitorWatcher` to handle topology changes (monitor unplugging) and "rescue" off-screen windows [fincept-qt/src/app/TerminalShell.cpp:75-80]().

```mermaid
sequenceDiagram
    participant M as main.cpp
    participant L as InstanceLock
    participant T as TerminalShell
    participant S as SessionManager
    participant W as WindowFrame

    M->>L: Construct(profile)
    Note over L: If secondary, send msg to primary & exit
    M->>T: initialise()
    T->>S: start_session()
    M->>W: Construct (window_id=0)
    W->>W: setup_ui()
    M->>W: show()
```

**Sources:** [fincept-qt/src/app/main.cpp:149-230](), [fincept-qt/src/app/TerminalShell.cpp:44-145]()

---

## Window Management & Multi-Monitor Support

Fincept Terminal supports a multi-window architecture where each window operates as a `WindowFrame` instance with a unique `window_id`.

### Window Orchestration
*   **Type Alias**: `MainWindow` is maintained as a `using` alias for `WindowFrame` for backward compatibility [fincept-qt/src/app/MainWindow.h:18-22]().
*   **ID Allocation**: `next_window_id()` seeds from the maximum of persisted window IDs in `SessionManager` and live frames in `WindowRegistry` to prevent ID collisions [fincept-qt/src/app/WindowFrame.cpp:131-145]().
*   **Window Rescue**: If a monitor is disconnected, `TerminalShell` detects the change via `MonitorWatcher` and moves invisible windows back to the primary screen [fincept-qt/src/app/TerminalShell.cpp:80-120]().

### Session Persistence
The `SessionManager` handles the serialization of window states to `QSettings` and provides hooks for `WorkspaceDb` snapshots.

| Entity | Persistence Mechanism | File Pointer |
| :--- | :--- | :--- |
| **Geometry** | `save_geometry` / `load_geometry` | [fincept-qt/src/core/session/SessionManager.cpp:59-73]() |
| **Window IDs** | `save_window_ids` (List of active IDs) | [fincept-qt/src/core/session/SessionManager.cpp:83-91]() |
| **Stable Screen ID** | `save_screen_name` (Uses `MonitorTopology` for USB-C dock survival) | [fincept-qt/src/core/session/SessionManager.cpp:105-127]() |
| **Dock Layout** | `save_dock_layout` (ADS binary state) | [fincept-qt/src/core/session/SessionManager.cpp:161-173]() |

**Sources:** [fincept-qt/src/app/WindowFrame.cpp:131-157](), [fincept-qt/src/core/session/SessionManager.h:12-65](), [fincept-qt/src/core/session/SessionManager.cpp:17-150]()

---

## Authentication Gate & UI Shell

Access to the terminal is gated by a `QStackedWidget` (the `auth_stack_`) which manages the transition between login states and the main application shell.

```mermaid
graph TD
    subgraph "WindowFrame (QStackedWidget)"
        AuthStack["auth_stack_ (Auth Screens)"]
        AppStack["stack_ (Main App Shell)"]
    end

    subgraph "Auth Screen Logic"
        Login["LoginScreen"]
        Lock["LockScreen (PIN)"]
        Register["RegisterScreen"]
    end

    subgraph "Application Layout"
        ToolBar["ToolBar (Top)"]
        StatusBar["StatusBar (Bottom)"]
        ADS["ads::CDockManager (Center)"]
    end

    AuthStack --> Login
    AuthStack --> Lock
    AppStack --> ToolBar
    AppStack --> ADS
    AppStack --> StatusBar
```

*   **Inactivity Guard**: `InactivityGuard` monitors global user input. If the timeout is reached, it triggers the `LockScreen` via `AuthManager` [fincept-qt/src/app/WindowFrame.cpp:8-11]().
*   **Profile Visibility**: The `WindowFrame` title bar is dynamically updated to show the active profile name if it differs from the default [fincept-qt/src/app/WindowFrame.cpp:171-180]().

**Sources:** [fincept-qt/src/app/WindowFrame.h:147-155](), [fincept-qt/src/app/WindowFrame.cpp:147-185]()

---

## Docking System & Screen Routing

The UI is built on the **Advanced Docking System (ADS)**, allowing users to tear off tabs into floating windows or rearrange the dashboard canvas.

### DockScreenRouter
The `DockScreenRouter` acts as a lazy-loading factory and manager for all terminal screens within a specific `WindowFrame`.
*   **Lazy Loading**: Screens are instantiated only when first requested via `get_or_create_screen(id)` [fincept-qt/src/app/DockScreenRouter.h:15-25]().
*   **Symbol Group Linking**: Implements `IGroupLinked` integration, allowing specific dock panels to synchronize their instrument context (e.g., AAPL) based on assigned color groups [fincept-qt/src/app/WindowFrame.cpp:12-13]().

### ADS Integration
*   **DockManager**: Each `WindowFrame` owns an `ads::CDockManager` that controls the layout of `ads::CDockWidget` containers [fincept-qt/src/app/WindowFrame.cpp:123-126]().
*   **Perspectives**: Users can save named layouts (e.g., "Macro", "Derivatives"). `SessionManager` persists these via `save_perspectives` [fincept-qt/src/core/session/SessionManager.cpp:185-200]().
*   **Layout Versioning**: `dock_layout_version` is tracked to auto-discard stale layouts after major code changes to the screen registry [fincept-qt/src/core/session/SessionManager.cpp:175-183]()

**Sources:** [fincept-qt/src/app/DockScreenRouter.h:10-30](), [fincept-qt/src/app/WindowFrame.cpp:120-130](), [fincept-qt/src/core/session/SessionManager.cpp:161-200]()

---

## Language & Internationalization

Initialization includes the `LanguageManager` which handles runtime translation switching.
*   **Detection**: On first run, it detects the system language via `QLocale::system().uiLanguages()` [fincept-qt/src/core/i18n/LanguageManager.cpp:74-85]().
*   **Application**: `set_language(code)` loads the corresponding `.qm` resource file and installs the `QTranslator` [fincept-qt/src/core/i18n/LanguageManager.cpp:106-130]().

**Sources:** [fincept-qt/src/core/i18n/LanguageManager.cpp:17-51](), [fincept-qt/src/core/i18n/LanguageManager.cpp:106-145]()

---

# Page: DataHub Pub/Sub Architecture

# DataHub Pub/Sub Architecture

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
- [fincept-qt/docs/DATAHUB_TOPICS.md](fincept-qt/docs/DATAHUB_TOPICS.md)
- [fincept-qt/src/datahub/DataHub.cpp](fincept-qt/src/datahub/DataHub.cpp)
- [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp](fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp)
- [fincept-qt/src/screens/settings/VoiceConfigSection.h](fincept-qt/src/screens/settings/VoiceConfigSection.h)
- [fincept-qt/src/services/stt/SpeechService.cpp](fincept-qt/src/services/stt/SpeechService.cpp)

</details>



This document details the DataHub centralized message bus, the core communication backbone of Fincept Terminal. The DataHub facilitates decoupled, type-safe, and high-performance communication between C++ services, UI widgets, and Python-backed analytics producers.

## Centralized Message Bus Overview

The DataHub implements a Publish/Subscribe (Pub/Sub) pattern designed for financial data. It replaces direct service-to-service calls with a topic-based routing system, enforcing architectural discipline and enabling features like data coalescing and TTL-based caching.

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Producers (C++ Services / Python Scripts)"
        MDService["MarketDataService<br/>(market:quote:*)"]
        NWService["NewsService<br/>(news:*)"]
        EXManager["ExchangeSessionManager<br/>(ws:*)"]
        PyRunner["PythonRunner<br/>(analytics:*)"]
    end

    subgraph "Core Hub [fincept-qt/src/datahub/DataHub.cpp]"
        Hub["DataHub Singleton"]
        Registry["Topic Registry<br/>(Policies & Ownership)"]
        Cache["Live Cache<br/>(Peek/Snapshot)"]
        Scheduler["Scheduler<br/>(1s tick)"]
    end

    subgraph "Consumers (UI / Background Tasks)"
        Dashboard["Dashboard Widgets<br/>(subscribe/peek)"]
        Agent["AI Agents<br/>(topic-based context)"]
        TradeEngine["Trading Engine<br/>(ws updates)"]
    end

    MDService -- "publish(topic, payload)" --> Hub
    NWService -- "publish(topic, payload)" --> Hub
    EXManager -- "publish(topic, payload)" --> Hub
    PyRunner -- "publish(topic, payload)" --> Hub

    Hub -- "notify(topic, payload)" --> Dashboard
    Hub -- "notify(topic, payload)" --> Agent
    Hub -- "notify(topic, payload)" --> TradeEngine

    Registry -. "enforces policy" .-> Hub
    Hub -. "updates" .-> Cache
    Scheduler -. "purges stale" .-> Cache
```

Sources: [fincept-qt/src/datahub/DataHub.cpp:56-82](), [fincept-qt/src/datahub/DataHub.cpp:118-127]()

## Topic Policies and Performance

Every topic in the DataHub is governed by a `TopicPolicy`. This structure ensures that high-frequency market data doesn't overwhelm the UI thread and that stale data is automatically purged.

### TopicPolicy Configuration

The `TopicPolicy` struct defines the behavior of a topic family:

| Property | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `ttl_ms` | Time-to-Live | Data is removed from cache after this duration. Default is 30s. |
| `min_interval_ms` | Throttling | Minimum time between deliveries to a subscriber. Default is 5s. |
| `coalesce_within_ms` | Batching | Buffers multiple updates and sends only the latest state within this window. |
| `priority` | Scheduling | Determines delivery order during high-load scenarios. |

### Lifecycle Management
The DataHub runs a internal `scheduler_` with a 1-second tick to handle TTL expiration [fincept-qt/src/datahub/DataHub.cpp:65-69](). It also uses a `coalesce_timer_` (default 100ms) to batch burst subscriptions [fincept-qt/src/datahub/DataHub.cpp:71-78]().

### Active-for-Work Optimization
The Hub performs a "Decision 9.2" optimization: it checks the `fincept.active_for_work` property on the top-level `window()` of a subscribing `QWidget`. If a widget is in a background tab or minimized, the Hub can suppress updates to save CPU [fincept-qt/src/datahub/DataHub.cpp:42-51]().

Sources: [fincept-qt/src/datahub/DataHub.cpp:15-51](), [fincept-qt/src/datahub/DataHub.cpp:106-116]()

## Producer Interface and Ownership

A `Producer` is a class responsible for a specific topic namespace. Only the registered owner of a topic is permitted to call `publish()`.

### Topic Naming Conventions
Topics follow a hierarchical colon-delimited structure: `domain:subdomain:identifier`. The Hub uses a `pattern_index_` sorted by prefix length to ensure the most specific producer (longest-prefix match) wins [fincept-qt/src/datahub/DataHub.cpp:129-169]().

*   `market:quote:<sym>` - Real-time quote for a symbol.
*   `news:symbol:<sym>` - News articles tagged with a symbol.
*   `ws:kraken:ticker:<pair>` - WebSocket ticker feed.
*   `econ:fincept:upcoming_events` - Macro calendar events.

Sources: [fincept-qt/src/datahub/DataHub.cpp:96-102](), [fincept-qt/docs/DATAHUB_TOPICS.md:1-50]()

## DataHub Discipline Rules (D1/D4)

To maintain architectural integrity, the codebase enforces "Discipline Rules" checked via automated linting in CI.

*   **Rule D1 (No Direct Python from UI):** UI screens must not call `PythonRunner::instance().run()` directly. They must route requests through a registered Producer [fincept-qt/.github/workflows/lint.yml:94-104]().
*   **Rule D4 (No Direct Service Callbacks):** Consumers must not call streaming `fetch_*` APIs. They must use `DataHub::subscribe()` for live data or `DataHub::peek()` for snapshots [fincept-qt/.github/workflows/lint.yml:107-130]().

### Implementation in Widgets
Widgets like `PortfolioSummaryWidget` demonstrate this discipline by subscribing to `PortfolioService` signals and refreshing state via the Hub rather than polling [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp:102-134]().

Sources: [.github/workflows/lint.yml:88-130](), [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp:157-167]()

## Full Topic Registry Reference

| Domain | Topic Pattern | Producer | TTL | Min Interval |
| :--- | :--- | :--- | :--- | :--- |
| **Market** | `market:quote:<sym>` | `MarketDataService` | 5 s | 1 s |
| **Market** | `market:sparkline:<sym>` | `MarketDataService` | 60 s | 5 s |
| **WS** | `ws:kraken:ticker:<pair>` | `ExchangeSessionManager` | Push | 50 ms |
| **News** | `news:general` | `NewsService` | 5 min | 30 s |
| **Econ** | `econ:<src>:<id>` | `EconomicsService` | 1 h | 60 s |
| **Broker** | `broker:*:*:positions` | `DataStreamManager` | 5 s | 3 s |
| **Maritime**| `maritime:vessel:<imo>` | `MaritimeService` | 1 min | 30 s |
| **AI** | `agent:output:<id>` | `AgentService` | Push | -- |

### Producer Implementation: MarketDataService
The `MarketDataService` abstracts complex fetching logic (e.g., yfinance scripts) into standard Hub topics.

```mermaid
sequenceDiagram
    participant W as "PortfolioSummaryWidget"
    participant H as "DataHub"
    participant S as "MarketDataService"
    participant P as "PythonRunner"

    W->>H: subscribe("market:quote:AAPL")
    H->>S: request("market:quote:AAPL")
    S->>P: run("yfinance_data.py", "AAPL")
    P-->>S: QuoteData (JSON)
    S->>H: publish("market:quote:AAPL", QVariant)
    H-->>W: on_data_received(topic, payload)
```

Sources: [fincept-qt/docs/DATAHUB_TOPICS.md:1-112](), [fincept-qt/src/datahub/DataHub.cpp:173-195]()

---

# Page: Python Runtime & Dual Environment Strategy

# Python Runtime & Dual Environment Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [fincept-qt/src/python/PythonRunner.cpp](fincept-qt/src/python/PythonRunner.cpp)
- [fincept-qt/src/python/PythonRunner.h](fincept-qt/src/python/PythonRunner.h)
- [fincept-qt/src/python/PythonSetupManager.cpp](fincept-qt/src/python/PythonSetupManager.cpp)
- [fincept-qt/src/python/PythonWorker.cpp](fincept-qt/src/python/PythonWorker.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.h](fincept-qt/src/screens/ai_chat/AiChatScreen.h)
- [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp)
- [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp](fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp)
- [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp](fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp)
- [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp](fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h)
- [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp](fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp)
- [fincept-qt/src/storage/secure/SecureStorage.cpp](fincept-qt/src/storage/secure/SecureStorage.cpp)

</details>



This document details the Python runtime architecture and the dual virtual environment strategy used to manage incompatible dependencies across NumPy 1.x and NumPy 2.x ecosystems. It covers the `PythonRunner` singleton, environment routing, concurrency management, the `PythonWorker` daemon, and the streaming line-protocol.

---

## Purpose and Design Rationale

The Fincept Terminal embeds a complete Python 3.11.9 runtime with two isolated virtual environments to address a critical dependency conflict: **NumPy 1.x vs NumPy 2.x incompatibility**. Many legacy financial libraries (vectorbt, backtesting.py, PyPortfolioOpt) require NumPy <2.0, while modern AI/ML libraries (vnpy, Agno/finagent_core, modern scikit-learn) require NumPy ≥2.0.

The dual environment strategy provides:
- **Legacy Environment (venv-numpy1)**: NumPy 1.x for portfolio analytics, backtesting, and time series forecasting [python/PythonRunner.cpp:215-225]().
- **Modern Environment (venv-numpy2)**: NumPy 2.x for trading platforms, AI agents, and modern ML/DL [python/PythonWorker.cpp:137-140]().
- **Automatic Routing**: Runtime selection of the correct environment based on script names or library requirements [python/PythonRunner.cpp:210-230]().
- **Embedded Deployment**: Fully portable installation managed via the `PythonSetupManager` using the `uv` toolchain [python/PythonSetupManager.cpp:1-43]().

---

## Architecture Overview

The following diagram bridges the Natural Language Space (Architecture concepts) to the Code Entity Space (C++ classes and Python environments).

**Figure 1: Python Runtime Entity Map**
```mermaid
graph TB
    subgraph "C++ Core Space (Entity Space)"
        PythonRunner["python::PythonRunner (Singleton)"]
        PythonWorker["python::PythonWorker (Daemon Manager)"]
        PythonSetupManager["python::PythonSetupManager"]
        SecureStorage["storage::secure::SecureStorage"]
        AiChatScreen["screens::AiChatScreen"]
    end
    
    subgraph "Python Runtime Space (Environment Space)"
        direction LR
        subgraph VenvNumpy1["venv-numpy1 (NumPy 1.x)"]
            Numpy1["numpy < 2.0"]
            Backtesting["backtesting.py"]
            QuantLib["QuantLib-Python"]
        end
        
        subgraph VenvNumpy2["venv-numpy2 (NumPy 2.x)"]
            Numpy2["numpy >= 2.0"]
            Agno["finagent_core (Agno)"]
            YFinance["yfinance"]
        end
    end
    
    AiChatScreen -->|"run()"| PythonRunner
    PythonRunner -->|"select_venv()"| VenvNumpy1
    PythonRunner -->|"select_venv()"| VenvNumpy2
    PythonRunner -.->|"inject credentials"| SecureStorage
    PythonWorker -->|"persistent session"| VenvNumpy2
    PythonSetupManager -.->|"provision"| VenvNumpy1
    PythonSetupManager -.->|"provision"| VenvNumpy2
```
**Sources**: [python/PythonRunner.h:24-33](), [python/PythonWorker.h:13-20](), [python/PythonSetupManager.h:22-35](), [screens/ai_chat/AiChatScreen_Messaging.cpp:165-184]()

---

## Setup System & Component Initialization

The `PythonSetupManager` orchestrates the first-run installation process using a `uv`-first approach [python/PythonSetupManager.cpp:1-5]().

### Setup Status Detection
The system checks for the existence of the `uv` binary, the base Python runtime, and the readiness of both virtual environments by comparing SHA-256 hashes of requirements files against local markers stored in `.packages_installed` [python/PythonSetupManager.cpp:111-132]().

| Step | Action | Source |
| :--- | :--- | :--- |
| **uv** | Download/Verify standalone binary | [python/PythonSetupManager.cpp:37-43]() |
| **python** | `uv python find 3.11.9` or install | [python/PythonSetupManager.cpp:58-62]() |
| **venv** | Create `venv-numpy1` and `venv-numpy2` | [python/PythonSetupManager.cpp:83-89]() |
| **packages** | `uv pip install` with concurrency [2,8] | [python/PythonSetupManager.cpp:93-107]() |

**Sources**: [python/PythonSetupManager.cpp:1-107](), [python/PythonSetupManager.h:1-40]()

---

## PythonRunner Execution Engine

The `python::PythonRunner` class is the central singleton responsible for spawning Python subprocesses and managing their lifecycle [python/PythonRunner.h:24-33]().

### Concurrency Queue
To avoid overwhelming system resources, `PythonRunner` limits concurrent processes to a maximum of 3 [python/PythonRunner.h:81-83](). Requests exceeding this limit are placed in a `QQueue<QueuedRequest>` and started as active processes finish [python/PythonRunner.h:85-91]().

### Credential Injection & Stripping
`PythonRunner` ensures secure script execution by manipulating the environment variables of the child process:
1. **Injection**: It retrieves API keys (e.g., `ALPHA_VANTAGE_API_KEY`, `FRED_API_KEY`) from `SecureStorage` and injects them into the `QProcessEnvironment` [python/PythonRunner.cpp:148-155]().
2. **Stripping**: It removes any unmanaged credential-shaped variables (suffixes like `_SECRET`, `_PASSWORD`, `_TOKEN`) inherited from the user's shell to prevent leakage [python/PythonRunner.cpp:157-167]().

### Arg Spilling (Windows 32KB Limit)
For large payloads, the system bypasses the Windows command-line character limit by writing the payload to a temporary file (prefixed with `@`) which the Python script then reads [python/PythonRunner.cpp:89-93]().

**Sources**: [python/PythonRunner.h:24-103](), [python/PythonRunner.cpp:137-167]()

---

## Persistent PythonWorker Daemon

The `PythonWorker` provides a persistent Python process to eliminate the ~3s startup cost (subprocess spawn + pandas/yfinance import time) for frequent operations [python/PythonRunner.cpp:27-32]().

### Routing Logic
`PythonRunner` attempts to route specific actions (e.g., `quote`, `historical`, `news`) to the daemon before falling back to a fresh subprocess [python/PythonRunner.cpp:35-100]().

**Figure 2: Data Flow for Daemon Dispatch**
```mermaid
sequenceDiagram
    participant S as Service (e.g. EquityResearchService)
    participant PR as PythonRunner::run()
    participant PW as PythonWorker::submit()
    participant P as yfinance_data.py --daemon
    
    S->>PR: Request "quote" for "AAPL"
    PR->>PR: route_yfinance_to_daemon()
    PR->>PW: submit(action="quote", payload)
    PW->>P: 4-byte Length + JSON Frame
    P-->>PW: 4-byte Length + JSON Result
    PW-->>PR: Callback(PythonResult)
    PR-->>S: Final JSON Data
```
**Sources**: [python/PythonRunner.cpp:35-135](), [python/PythonWorker.cpp:19-30](), [python/PythonWorker.cpp:67-100]()

---

## Streaming Line-Protocol

For long-running tasks like AI agent execution, the terminal uses a specialized line-protocol to stream output back to the UI in real-time.

### Protocol Prefixes
Subprocesses can emit specific prefixes that the `PythonRunner` captures via its `StreamCallback` [python/PythonRunner.h:31-39]().

| Prefix | Behavior | Code Context |
| :--- | :--- | :--- |
| `TOKEN:` | Incremental LLM text generation | [screens/ai_chat/AiChatScreen_Messaging.cpp:165-179]() |
| `THINKING:` | Triggers "AI is thinking" UI state | [screens/ai_chat/AiChatScreen_Messaging.cpp:62-79]() |
| `DONE:` | Final execution result and metadata | [screens/ai_chat/AiChatScreen_Messaging.cpp:66-67]() |

### Implementation Details
`PythonRunner` maintains `ProcessBuffers` for each active process [python/PythonRunner.h:94-102](). It uses `QProcess::readyReadStandardOutput` to scan for `\n` and dispatches complete lines to the `StreamCallback` immediately, ensuring low-latency UI updates [python/PythonRunner.h:38-39]().

**Sources**: [python/PythonRunner.h:31-102](), [screens/ai_chat/AiChatScreen_Messaging.cpp:62-184]()

---

## Summary of Environment Variables

All Python subprocesses are initialized with a standard environment built by `PythonRunner::build_python_env()` [python/PythonRunner.h:51-58]():

| Variable | Purpose |
| :--- | :--- |
| `PYTHONIOENCODING` | Set to `utf-8` for cross-platform character support. |
| `PYTHONUNBUFFERED` | Set to `1` to ensure real-time streaming of line-protocol tokens. |
| `PYTHONDONTWRITEBYTECODE` | Prevents `__pycache__` pollution in the portable directory. |
| `FINCEPT_DATA_DIR` | Root application data path for local persistence. |
| `PYTHONPATH` | Derived from `scripts_dir()` to allow relative imports. |

**Sources**: [python/PythonRunner.cpp:114-135](), [python/PythonRunner.h:51-58]()

---

# Page: Database & Local Persistence

# Database & Local Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/yfinance_data.py](fincept-qt/scripts/yfinance_data.py)
- [fincept-qt/src/screens/portfolio/PortfolioTypes.h](fincept-qt/src/screens/portfolio/PortfolioTypes.h)
- [fincept-qt/src/storage/secure/SecureStorage.cpp](fincept-qt/src/storage/secure/SecureStorage.cpp)
- [fincept-qt/src/storage/sqlite/Database.h](fincept-qt/src/storage/sqlite/Database.h)
- [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h](fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h)
- [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp](fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp)
- [fincept-qt/src/storage/workspace/WorkspaceDb.cpp](fincept-qt/src/storage/workspace/WorkspaceDb.cpp)
- [fincept-qt/src/storage/workspace/WorkspaceDb.h](fincept-qt/src/storage/workspace/WorkspaceDb.h)
- [fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp](fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp)
- [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp](fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp)
- [fincept-qt/src/trading/instruments/InstrumentRepository.cpp](fincept-qt/src/trading/instruments/InstrumentRepository.cpp)
- [fincept-qt/src/trading/instruments/InstrumentRepository.h](fincept-qt/src/trading/instruments/InstrumentRepository.h)
- [fincept-qt/src/trading/instruments/InstrumentService.h](fincept-qt/src/trading/instruments/InstrumentService.h)

</details>



## Purpose and Scope

This document describes the local persistence layer in Fincept Terminal, covering SQLite integration via Qt6 Sql, the versioned migration system, repository patterns, workspace state management, and secure credential storage. The system is designed for high-performance financial data handling, featuring Write-Ahead Logging (WAL) for concurrency and AES-256-GCM encrypted storage for sensitive API credentials.

---

## Architecture Overview

Fincept Terminal uses SQLite as its primary local persistence mechanism. The architecture is organized into three distinct layers: the physical storage layer, the Infrastructure layer (Database & Migrations), and the Application layer (Repositories & Services).

**Diagram: Database & Persistence Layers**

```mermaid
graph TB
    subgraph "Application Layer"
        Service["InstrumentService<br/>(Caching & Logic)"]
        Repo["InstrumentRepository<br/>(SQL Mapper)"]
        Secure["SecureStorage<br/>(AES-256-GCM)"]
    end
    
    subgraph "Infrastructure Layer"
        DB["Database Class<br/>(Thread-Local Connections)"]
        WDB["WorkspaceDb<br/>(Profile-Scoped)"]
        Migrator["MigrationRunner<br/>(Schema Versioning)"]
    end
    
    subgraph "Platform Storage"
        SQLite["SQLite DB File<br/>(WAL Mode)"]
        SecureDB["secure_credentials Table<br/>(Encrypted Rows)"]
    end
    
    Service --> Repo
    Repo --> DB
    DB --> Migrator
    Migrator --> SQLite
    DB --> SQLite
    WDB --> SQLite
    Secure --> SecureDB
```

**Sources**:
- [fincept-qt/src/storage/sqlite/Database.h:24-27]()
- [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:23-25]()
- [fincept-qt/src/storage/secure/SecureStorage.cpp:18-28]()
- [fincept-qt/src/storage/workspace/WorkspaceDb.h:51-56]()

---

## SQLite Infrastructure

### Multi-Threaded Database Access

The `Database` class wraps `QSqlDatabase` to provide thread-safe access. Because `QSqlDatabase` connections are single-threaded by design, the `Database` class lazy-creates and registers a **cloned per-thread connection** when accessed from background workers (e.g., `QtConcurrent` tasks) [fincept-qt/src/storage/sqlite/Database.h:34-37]().

**Key Performance Pragmas:**
The system enforces a specific set of SQLite pragmas to balance durability and performance [fincept-qt/src/storage/sqlite/Database.h:54]():
- **WAL Mode**: `PRAGMA journal_mode = WAL` allows concurrent readers and one writer [fincept-qt/src/storage/workspace/WorkspaceDb.cpp:148]().
- **Synchronous Normal**: `PRAGMA synchronous = NORMAL` ensures durability on power loss while reducing fsync frequency to once per checkpoint [fincept-qt/src/storage/workspace/WorkspaceDb.cpp:149]().

### Versioned Migration Runner

Schema evolution is managed by the `MigrationRunner`. Migrations are versioned C++ structs that register themselves at static initialization time [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:15-22]().

**Migration Lifecycle:**
1. **Registration**: Migration files (e.g., `v017_perf_indexes.cpp`) call `register_migration()` during static init [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp:39-45]().
2. **Version Check**: The runner queries the `schema_version` table to determine the current state [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:43]().
3. **Execution**: Pending migrations are applied in ascending order. MSVC-specific registration functions (e.g., `register_migration_v001()`) are called before opening the DB to prevent the linker from stripping migration translation units [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:48-55]().

**Sources**:
- [fincept-qt/src/storage/sqlite/Database.h:16-45]()
- [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h:1-88]()
- [fincept-qt/src/storage/workspace/WorkspaceDb.cpp:142-161]()

---

## Workspace & Session Persistence

The `WorkspaceDb` is a profile-scoped SQLite database used for live workspace state, layout snapshots, and session history [fincept-qt/src/storage/workspace/WorkspaceDb.h:12-14]().

### Snapshot Ring Buffer
The system maintains a `workspace_snapshot` table that stores workspace JSON payloads as BLOBs [fincept-qt/src/storage/workspace/WorkspaceDb.h:29-34](). Snapshots are categorized as `auto`, `named_save`, or `crash_recovery`. An index on `(kind, created_at)` allows efficient retrieval of the latest state for recovery [fincept-qt/src/storage/workspace/WorkspaceDb.h:184-186]().

### Session Tracking
Every terminal launch generates a unique UUID session entry in the `session_history` table [fincept-qt/src/storage/workspace/WorkspaceDb.h:37-43](). On clean shutdown, the `ended_at` and `exit_kind` fields are updated; their absence on the next boot signals an unclean shutdown, triggering recovery logic [fincept-qt/src/storage/workspace/WorkspaceDb.h:49-50]().

**Sources**:
- [fincept-qt/src/storage/workspace/WorkspaceDb.h:27-50]()
- [fincept-qt/src/storage/workspace/WorkspaceDb.cpp:172-202]()

---

## Repository Pattern & Instrument Data

Fincept Terminal uses the Repository pattern to decouple SQL logic from domain models. `InstrumentRepository` is the primary handler for the terminal's massive instrument catalog.

### Bulk Persistence Flow
When a broker connection is established, the `InstrumentService` fetches the instrument master. The `InstrumentRepository` then performs a high-performance bulk replacement:

```mermaid
sequenceDiagram
    participant S as InstrumentService
    participant R as InstrumentRepository
    participant D as Database
    
    S->>R: replace_all(broker_id, instruments)
    R->>D: begin_transaction()
    R->>D: execute("DELETE FROM instruments WHERE broker_id = ?")
    loop For each Instrument
        R->>D: execute("INSERT OR IGNORE INTO instruments ...")
    end
    R->>D: commit()
    R->>R: count(broker_id) -- Verify persistence
```

**Key Repository Implementation Details:**
- **Null Coalescing**: To prevent `INSERT OR IGNORE` from silently dropping rows due to null constraints on text columns, the repository coalesces null `QString` values to empty strings before binding [fincept-qt/src/trading/instruments/InstrumentRepository.cpp:60-65]().
- **Verification**: After a commit, the repository verifies the row count to ensure data landed on disk, logging an error if the disk write failed while maintaining the in-memory cache for the current session [fincept-qt/src/trading/instruments/InstrumentRepository.cpp:101-107]().

**Sources**:
- [fincept-qt/src/trading/instruments/InstrumentRepository.cpp:41-114]()
- [fincept-qt/src/trading/instruments/InstrumentRepository.h:15-22]()

---

## Secure Storage (AES-256-GCM)

Sensitive credentials (API keys, TOTP secrets) are stored in the `secure_credentials` table, encrypted using **AES-256-GCM** [fincept-qt/src/storage/secure/SecureStorage.cpp:18-24]().

### Key Derivation & Protection
The encryption key is derived once per process using:
1. **Machine Unique ID**: Platform-provided hardware identifier [fincept-qt/src/storage/secure/SecureStorage.cpp:58]().
2. **OS Product Type**: e.g., "windows", "osx" [fincept-qt/src/storage/secure/SecureStorage.cpp:60]().
3. **App Salt**: A stable internal salt string [fincept-qt/src/storage/secure/SecureStorage.cpp:42]().

These inputs are hashed via SHA-256 to produce the 256-bit master key [fincept-qt/src/storage/secure/SecureStorage.cpp:64](). Because the key is tied to the machine ID, a database file copied to another machine becomes undecryptable, providing hardware-level isolation.

### Encryption Protocol
- **Cipher**: AES-256 in Galois/Counter Mode (GCM) [fincept-qt/src/storage/secure/SecureStorage.cpp:35]().
- **Nonce**: 12-byte random IV generated per entry [fincept-qt/src/storage/secure/SecureStorage.cpp:36, 69-75]().
- **Integrity**: A 16-byte authentication tag is stored with the ciphertext. Decryption fails if the tag does not verify, protecting against database tampering [fincept-qt/src/storage/secure/SecureStorage.cpp:138-143, 171-178]().

**Sources**:
- [fincept-qt/src/storage/secure/SecureStorage.cpp:30-67]()
- [fincept-qt/src/storage/secure/SecureStorage.cpp:138-185]()

---

## Caching Strategies

The `InstrumentService` implements a multi-tier cache to ensure that symbol lookups and WebSocket tick enrichment remain O(1) without hitting the disk.

**Diagram: Multi-Tier Cache Resolution**

```mermaid
graph LR
    subgraph "InstrumentService::find()"
        L1["L1: QMap (Memory)<br/>O(1) Lookup"]
        L2["L2: SQLite (Disk)<br/>Indexed SELECT"]
        L3["L3: Broker API<br/>REST Download"]
    end
    
    Request["Lookup Symbol/Token"] --> L1
    L1 -- Miss --> L2
    L2 -- Miss --> L3
    L3 -- Update --> L2
    L2 -- Populate --> L1
```

1. **In-Memory Cache**: Triple-indexed `QMap` (by symbol+exchange, by token, and by broker-symbol) [fincept-qt/src/trading/instruments/InstrumentService.h:131-141]().
2. **Async DB Loading**: On startup, `load_from_db_async` populates the memory cache from SQLite on a worker thread [fincept-qt/src/trading/instruments/InstrumentService.h:50-54]().
3. **Age-Based Refresh**: The service checks the `last_updated` timestamp in the DB. If data is older than 12 hours, it triggers an async network refresh [fincept-qt/src/trading/instruments/InstrumentService.h:38-41]().

**Sources**:
- [fincept-qt/src/trading/instruments/InstrumentService.h:31-60]()
- [fincept-qt/src/trading/instruments/InstrumentService.h:131-145]()
- [fincept-qt/src/trading/instruments/InstrumentRepository.h:55-57]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/cmake/patches/qgeoview_remove_agl.cmake](fincept-qt/cmake/patches/qgeoview_remove_agl.cmake)
- [fincept-qt/src/app/DockScreenRouter.h](fincept-qt/src/app/DockScreenRouter.h)
- [fincept-qt/src/app/MonitorPickerDialog.cpp](fincept-qt/src/app/MonitorPickerDialog.cpp)
- [fincept-qt/src/app/MonitorPickerDialog.h](fincept-qt/src/app/MonitorPickerDialog.h)
- [fincept-qt/src/core/keys/WindowCycler.cpp](fincept-qt/src/core/keys/WindowCycler.cpp)
- [fincept-qt/src/core/layout/WorkspaceShell.cpp](fincept-qt/src/core/layout/WorkspaceShell.cpp)
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp](fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp)
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.h](fincept-qt/src/screens/dashboard/DashboardStatusBar.h)
- [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp](fincept-qt/src/screens/dashboard/DashboardToolBar.cpp)
- [fincept-qt/src/screens/dashboard/DashboardToolBar.h](fincept-qt/src/screens/dashboard/DashboardToolBar.h)
- [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp](fincept-qt/src/screens/derivatives/DerivativesScreen.cpp)
- [fincept-qt/src/screens/excel/ExcelScreen.cpp](fincept-qt/src/screens/excel/ExcelScreen.cpp)
- [fincept-qt/src/services/markets/MarketDataService.cpp](fincept-qt/src/services/markets/MarketDataService.cpp)
- [fincept-qt/src/services/news/NewsService.cpp](fincept-qt/src/services/news/NewsService.cpp)
- [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp](fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp)
- [fincept-qt/src/ui/navigation/FKeyBar.cpp](fincept-qt/src/ui/navigation/FKeyBar.cpp)
- [fincept-qt/src/ui/navigation/ToolBar.cpp](fincept-qt/src/ui/navigation/ToolBar.cpp)
- [fincept-qt/src/ui/theme/ThemeManager.cpp](fincept-qt/src/ui/theme/ThemeManager.cpp)
- [fincept-qt/src/ui/theme/ThemeManager.h](fincept-qt/src/ui/theme/ThemeManager.h)

</details>



Fincept Terminal provides a native C++20/Qt6 desktop experience designed for professional financial intelligence. The UI follows the **Obsidian design system**, characterized by a high-contrast dark aesthetic, amber accents, and a layout optimized for information density. The interface is orchestrated by `MainWindow`, which manages the application shell, docking system, and navigation components.

---

## Application Shell & Window Management

The application shell is built on **Qt6 Widgets** and the **Advanced Docking System (ADS)**. This architecture allows users to tear off tabs into independent windows, create complex split-screen layouts, and persist these configurations across sessions. The system supports multi-monitor setups via the `MonitorPickerDialog` for precise placement of detached windows.

### Core UI Hierarchy

```mermaid
graph TD
    MW["MainWindow [app/MainWindow.cpp]"]
    
    subgraph "Navigation Shell"
        TB["ToolBar [ui/navigation/ToolBar.cpp]"]
        DSB["DashboardStatusBar [screens/dashboard/DashboardStatusBar.cpp]"]
        PB["PushpinBar [ui/pushpins/PushpinBar.cpp]"]
        FKB["TabBar (F-Key Bar) [ui/navigation/FKeyBar.cpp]"]
    end
    
    subgraph "Docking System (ADS)"
        DM["ads::CDockManager"]
        DR["DockScreenRouter [app/DockScreenRouter.cpp]"]
        DW["DockWidget (Screens)"]
    end
    
    MW --> TB
    MW --> DSB
    MW --> PB
    MW --> FKB
    MW --> DM
    DM --> DR
    DR --> DW
```

**Sources**:
- [fincept-qt/src/app/MainWindow.cpp:131-158]()
- [fincept-qt/src/ui/navigation/ToolBar.cpp:42-155]()
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:48-159]()
- [fincept-qt/src/ui/navigation/FKeyBar.cpp:10-40]()

---

## Navigation Patterns

Fincept Terminal employs a multi-layered navigation system combining traditional menus, a command bar, and F-key shortcuts.

### CommandBar & Global Navigation
The `ToolBar` contains the `CommandBar`, a centralized input for navigating between screens and executing dock commands. Navigation is handled by the `DockScreenRouter`, which lazily instantiates screens (such as `ExcelScreen` or `DerivativesScreen`) as they are requested to minimize startup overhead.

| Navigation Element | Code Entity | Description |
|:--- |:--- |:--- |
| **ToolBar** | `ui::navigation::ToolBar` | Hosts `QMenuBar`, branding, clock, and user status. [ui/navigation/ToolBar.cpp:42-155]() |
| **CommandBar** | `ui::navigation::CommandBar` | Omnibox for screen navigation and dock actions. [ui/navigation/ToolBar.cpp:57-63]() |
| **PushpinBar** | `ui::pushpins::PushpinBar` | Drag-and-drop bar for pinning instrument "chips". [ui/navigation/ToolBar.cpp:97-99]() |
| **F-Key Bar** | `ui::navigation::TabBar` | Functional shortcut bar (F1-F12) for primary screens. [ui/navigation/FKeyBar.cpp:10-40]() |

For details on navigation shortcuts and screen routing, see [Dashboard & Navigation](#4.1).

**Sources**:
- [fincept-qt/src/ui/navigation/ToolBar.cpp:55-62]()
- [fincept-qt/src/ui/navigation/FKeyBar.cpp:22-27]()
- [fincept-qt/src/screens/excel/ExcelScreen.cpp:111-173]()

---

## Widget System & Dashboard Canvas

The `DashboardScreen` provides a flexible canvas where users can arrange specialized widgets. These widgets are managed by a factory system and communicate via the `DataHub` pub/sub bus.

### Widget Lifecycle and Factory

```mermaid
graph LR
    WR["WidgetRegistry [dashboard/canvas/WidgetRegistry.cpp]"]
    BW["BaseWidget Interface"]
    
    subgraph "Widget Implementations"
        WSW["WebScraperWidget"]
        MDW["MarketDataWidget"]
        NW["NewsWidget"]
    end
    
    WR -- "creates" --> BW
    BW <|-- WSW
    BW <|-- MDW
    BW <|-- NW
```

### Dashboard Tooling
The `DashboardToolBar` provides controls for the canvas, including "Pulse" mode, "Compact" view, and layout saving. The `DashboardStatusBar` provides real-time system telemetry, including memory usage, API latency, and notification counts via `NotifBell`.

For details on available widgets and the canvas system, see [Widget System & Dashboard Canvas](#4.2).

**Sources**:
- [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:28-146]()
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:111-140]()

---

## Settings & Configuration

The `SettingsScreen` serves as the central hub for terminal customization and security. It manages sensitive data using `SecureStorage` and local persistence via the `SettingsRepository`.

### Configuration Domains
*   **API Management:** Centralized entry for over 100 data connector keys.
*   **Theme Management:** The `ThemeManager` applies `THEME_OBSIDIAN` tokens across all widgets. It handles font-chain fallbacks (e.g., SF Mono, Cascadia Mono, Consolas) to ensure cross-platform monospace consistency.
*   **DataHub Inspector:** A developer tool to monitor `market:quote:*`, `news:general`, and other topic flows in real-time.

For details on configuration and the theme system, see [Settings & Configuration](#4.3).

**Sources**:
- [fincept-qt/src/ui/theme/ThemeManager.cpp:11-43]()
- [fincept-qt/src/ui/theme/ThemeManager.cpp:70-114]()
- [fincept-qt/src/services/markets/MarketDataService.cpp:34-37]()

---

## Persistence & State Management

UI state, including window geometry and dock layouts, is managed by the `SessionManager`. This ensures that when a user reopens the terminal, their multi-monitor setup and specific panel arrangements are restored.

### Session Persistence Flow

```mermaid
graph LR
    SM["SessionManager [core/session/SessionManager.cpp]"]
    QS["QSettings (Registry/INI)"]
    MW["MainWindow"]
    
    MW -- "save_geometry()" --> SM
    MW -- "save_dock_layout()" --> SM
    SM -- "setValue()" --> QS
    
    QS -- "value()" --> SM
    SM -- "load_geometry()" --> MW
```

**Sources**:
- [fincept-qt/src/app/MainWindow.cpp:131-158]()
- [fincept-qt/src/screens/excel/ExcelScreen.cpp:43-51]()

---

# Page: Dashboard & Navigation

# Dashboard & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/cmake/patches/qgeoview_remove_agl.cmake](fincept-qt/cmake/patches/qgeoview_remove_agl.cmake)
- [fincept-qt/packaging/linux/AppImageBuilder.yml](fincept-qt/packaging/linux/AppImageBuilder.yml)
- [fincept-qt/src/mcp/McpClient.cpp](fincept-qt/src/mcp/McpClient.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_AIMLDisplays.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_AIMLDisplays.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CFA.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CFA.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CoreDisplays.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CoreDisplays.cpp)
- [fincept-qt/src/screens/dashboard/DashboardScreen.cpp](fincept-qt/src/screens/dashboard/DashboardScreen.cpp)
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp](fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp)
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.h](fincept-qt/src/screens/dashboard/DashboardStatusBar.h)
- [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp](fincept-qt/src/screens/dashboard/DashboardToolBar.cpp)
- [fincept-qt/src/screens/dashboard/DashboardToolBar.h](fincept-qt/src/screens/dashboard/DashboardToolBar.h)
- [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp](fincept-qt/src/screens/derivatives/DerivativesScreen.cpp)
- [fincept-qt/src/screens/excel/ExcelScreen.cpp](fincept-qt/src/screens/excel/ExcelScreen.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioBlotter.cpp](fincept-qt/src/screens/portfolio/PortfolioBlotter.cpp)
- [fincept-qt/src/services/markets/MarketDataService.cpp](fincept-qt/src/services/markets/MarketDataService.cpp)
- [fincept-qt/src/services/news/NewsService.cpp](fincept-qt/src/services/news/NewsService.cpp)
- [fincept-qt/src/services/updater/UpdateService.h](fincept-qt/src/services/updater/UpdateService.h)
- [fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp](fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp)
- [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp](fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp)
- [fincept-qt/src/ui/navigation/FKeyBar.cpp](fincept-qt/src/ui/navigation/FKeyBar.cpp)
- [fincept-qt/src/ui/navigation/StatusBar.cpp](fincept-qt/src/ui/navigation/StatusBar.cpp)
- [fincept-qt/src/ui/navigation/ToolBar.cpp](fincept-qt/src/ui/navigation/ToolBar.cpp)

</details>



## Purpose & Scope

This document describes the main application shell of Fincept Terminal, implemented via `MainWindow` and `DashboardScreen`. It covers the C++/Qt6 orchestration of the primary user interface, including the command-driven navigation system, the Advanced Docking System (ADS) integration, the `PushpinBar` instrument management, and the specialized `Chat` and `Focus` modes.

---

## Application Shell Architecture

The `MainWindow` class acts as the root container for the terminal's native UI. It orchestrates several specialized navigation components and manages the `ads::CDockManager` instance which handles the flexible dashboard canvas.

### Component Hierarchy

```mermaid
graph TD
    subgraph "MainWindow [MainWindow.cpp]"
        direction TB
        ToolBar["ToolBar (Custom QWidget)"]
        CommandBar["CommandBar (QLineEdit)"]
        PushpinBar["PushpinBar (Symbol Chips)"]
        Stack["QStackedWidget (Mode Switcher)"]
        StatusBar["StatusBar (Global Status)"]
    end

    subgraph "Dashboard Mode"
        DockManager["ads::CDockManager"]
        Dashboard["DashboardScreen"]
    end

    ToolBar --> CommandBar
    MainWindow --> ToolBar
    MainWindow --> PushpinBar
    MainWindow --> Stack
    Stack --> Dashboard
    Dashboard --> DockManager
    MainWindow --> StatusBar

    subgraph "Navigation Logic"
        CommandBar -- "navigate_to()" --> DockScreenRouter["DockScreenRouter"]
        DockScreenRouter -- "lazy load" --> Screens["Screen Factory"]
    end
```
**Sources:** [fincept-qt/src/ui/navigation/ToolBar.cpp:42-138](), [fincept-qt/src/screens/dashboard/DashboardScreen.cpp:1-50]()

### Multi-Window & Session Management
Fincept Terminal supports multiple top-level windows. The `SessionManager` persists geometry and dock layouts per `window_id`.
- **Primary Window (ID 0):** Restores geometry from the previous session.
- **Secondary Windows (ID 1+):** Uses smart placement to avoid overlapping primary monitors.
- **State Persistence:** `ExcelScreen` and other stateful screens utilize `ScreenStateManager` to save/restore content across sessions [fincept-qt/src/screens/excel/ExcelScreen.cpp:4-6]().

---

## Navigation & Command System

The terminal uses a command-centric navigation model primarily driven by the `CommandBar` located in the top `ToolBar`.

### CommandBar (The "Omnibox")
The `CommandBar` supports several interaction modes:
1.  **Screen Search:** Typing the name or alias of a screen (e.g., "markets", "f2") to navigate.
2.  **Slash Commands:** Typing `/stock AAPL` triggers an API-backed asset search.
3.  **Dock Commands:** Compound commands allow users to manipulate the ADS layout via text [fincept-qt/src/ui/navigation/ToolBar.cpp:61-62]().

### Keyboard Shortcuts
Navigation is mapped to functional keys (F1-F12) and specialized shortcuts.

| Key | Target Screen | Implementation |
| :--- | :--- | :--- |
| **F1** | Dashboard | `DashboardScreen` |
| **F2** | Markets | `MarketsScreen` |
| **F3** | News | `NewsScreen` |
| **F7** | Equity Research | `EquityResearchScreen` |
| **F9** | Chat Mode | `ChatModeScreen` / `ToolBar::chat_mode_toggled()` |
| **Ctrl+L** | Focus Command Bar | `ToolBar::focus_command_bar()` |

**Sources:** [fincept-qt/src/ui/navigation/ToolBar.cpp:124-129](), [fincept-qt/src/ui/navigation/FKeyBar.cpp:22-27]()

---

## Specialized UI Components

### ToolBar & DashboardToolBar
The application uses two distinct toolbars. The global `ToolBar` ([fincept-qt/src/ui/navigation/ToolBar.cpp:42-138]()) provides the `CommandBar`, `PushpinBar`, and user session info (credits/plan). 

The `DashboardToolBar` ([fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:28-146]()) is specific to the dashboard canvas and provides:
- **Identity:** Displays "FINCEPT TERMINAL" and "LIVE" status [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:51-63]().
- **Clock:** A toggleable UTC/Local clock [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:67-77]().
- **Widget Management:** Controls for adding widgets, saving layouts, and refreshing data [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:109-135]().

### StatusBar & DashboardStatusBar
The global `StatusBar` ([fincept-qt/src/ui/navigation/StatusBar.cpp:14-48]()) displays the application version and connectivity for asset class feeds (EQ, FX, CM, FI, CR). It also includes the `link_label_` which reflects the current `SymbolContext` [fincept-qt/src/ui/navigation/StatusBar.cpp:70-88]().

The `DashboardStatusBar` ([fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:48-141]()) provides dashboard-specific telemetry:
- **System Health:** Memory usage (`update_memory`) and API latency (`ping_api`) [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:116-124]().
- **Notifications:** Includes the `NotifBell` and `PendingOrdersBadge` for trading activity [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:131-138]().

### PushpinBar (Instrument Dock)
The `PushpinBar` is a specialized horizontal strip embedded in the main `ToolBar` [fincept-qt/src/ui/navigation/ToolBar.cpp:97-99]().
- **Drag-and-Drop:** Users can drag symbols from any screen and drop them onto the PushpinBar to "pin" them as chips.
- **Global Context:** Clicking a pinned instrument updates the global `SymbolContext`, which is then reflected in the `StatusBar` via the `update_link_label` function [fincept-qt/src/ui/navigation/StatusBar.cpp:113-136]().

---

## Interface Modes

### Focus Mode
Focus Mode strips away the navigation chrome (ToolBar and StatusBar) to maximize the screen real estate for the dashboard canvas. 

### Chat Mode
Chat Mode replaces the standard dashboard with an immersive AI interface.
- **Implementation:** The `ToolBar` emits `chat_mode_toggled()` which `MainWindow` handles to swap the visible widget in the central stack [fincept-qt/src/ui/navigation/ToolBar.cpp:128]().
- **UI:** The button displays a hexagon glyph (U+2B21) and is mapped to F9 [fincept-qt/src/ui/navigation/ToolBar.cpp:173-174]().

---

## Perspectives & Layout Management

Fincept Terminal integrates ADS Perspectives to allow users to save and recall complex dock arrangements.
- **Manual Control:** The `DashboardToolBar` provides `save_layout_clicked` and `reset_layout_clicked` signals [fincept-qt/src/screens/dashboard/DashboardToolBar.h:23-24]().
- **Theme Integration:** Navigation components respond to the `ThemeManager::theme_changed` signal to update colors dynamically [fincept-qt/src/ui/navigation/StatusBar.cpp:50-52](), [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:137-138]().

### Data Flow for Navigation

```mermaid
sequenceDiagram
    participant User
    participant CB as CommandBar
    participant TB as ToolBar
    participant MW as MainWindow
    participant DS as DashboardScreen
    
    User->>CB: Types "markets"
    CB->>TB: navigate_to("markets")
    TB->>MW: navigate_to("markets")
    MW->>DS: Load Screen via DockScreenRouter
    DS->>MW: Create ads::CDockWidget
```
**Sources:** [fincept-qt/src/ui/navigation/ToolBar.cpp:61-62](), [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:117-121]()

---

# Page: Widget System & Dashboard Canvas

# Widget System & Dashboard Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp](fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoChart.cpp](fincept-qt/src/screens/crypto_trading/CryptoChart.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoChart.h](fincept-qt/src/screens/crypto_trading/CryptoChart.h)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp](fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h](fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h)
- [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp](fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp)
- [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp](fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h](fincept-qt/src/screens/dashboard/widgets/BaseWidget.h)
- [fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.cpp](fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.h](fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.h)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h)
- [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp](fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp)
- [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp](fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp)
- [fincept-qt/src/services/economics/MacroCalendarService.cpp](fincept-qt/src/services/economics/MacroCalendarService.cpp)
- [fincept-qt/src/services/economics/MacroCalendarService.h](fincept-qt/src/services/economics/MacroCalendarService.h)
- [fincept-qt/src/ui/navigation/StatusBar.h](fincept-qt/src/ui/navigation/StatusBar.h)

</details>



## Purpose & Scope

The Widget System and Dashboard Canvas provide a modular, high-performance interface for financial monitoring. The system is built on a factory pattern that allows for lazy instantiation of specialized widgets across categories such as Markets, Research, Portfolio, Trading, and Tools. The Dashboard Canvas serves as a customizable workspace where these widgets can be arranged, resized, and persisted using a 12-column grid system.

**Sources**: [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:51-54](), [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h:2-9]()

---

## Widget Registry & Factory System

The `WidgetRegistry` is a singleton factory responsible for managing widget definitions and instantiation. It maps unique string identifiers (e.g., `"indices"`, `"news"`) to metadata and lambda-based factory functions.

### Widget Registration Metadata
Each widget is registered with metadata containing:
*   **ID**: Unique identifier used for persistence (e.g., `econ_calendar`).
*   **Name & Category**: Used for organization in the UI (e.g., `Research`).
*   **Grid Dimensions**: Default and minimum width/height based on a 12-column grid [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:51-53]().
*   **Factory**: A function pointer `[](const QJsonObject& cfg) { ... }` that consumes instance-specific configuration [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:83-86]().

### Code Entity Space: Widget Registry
This diagram maps the high-level registry concepts to the specific C++ entities in the `WidgetRegistry` class.

```mermaid
graph TD
    subgraph "WidgetRegistry [WidgetRegistry.cpp]"
        Instance["instance() Singleton"]
        Register["register_widget() Method"]
        
        subgraph "Registry Storage"
            Map["std::map&lt;QString, WidgetMetadata&gt;"]
        end
    end

    subgraph "Widget Factory Lambdas"
        Indices["create_indices_widget()"]
        Forex["create_forex_widget()"]
        Scraper["new WebScraperWidget(cfg)"]
        Econ["new EconomicCalendarWidget()"]
    end

    Instance --> Register
    Register --> Map
    Map --> Indices
    Map --> Forex
    Map --> Scraper
    Map --> Econ
```
**Sources**: [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:41-44](), [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:57-95]()

### Key Categories & Implementations
The registry populates the following functional domains:
*   **Markets**: `indices`, `forex`, `crypto`, `commodities`, `sector_heatmap`, and `sentiment` [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:57-76]().
*   **Research**: `news`, `stock_quote`, `candle_chart`, `screener`, and `econ_calendar` [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:79-95]().
*   **Portfolio**: `watchlist`, `performance`, `portfolio_summary`, and `risk_metrics` [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:98-109]().
*   **Trading**: `quick_trade`, `open_positions`, `broker_holdings`, and `margin_usage` [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:112-124]().

---

## BaseWidget Interface

All dashboard components inherit from `BaseWidget`, which provides standardized lifecycle management, title bars, and loading states.

### Core Capabilities
*   **Standardized Title Bar**: Includes an accent bar, title label, and control buttons (Refresh, Config, Close) [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp:32-112]().
*   **Loading State Management**: Features `set_loading()` and `set_loading_progress()` which trigger a `LoadingOverlay` and a 20-second watchdog timer to prevent infinite spinners if a data producer fails [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp:131-150]().
*   **Configuration**: Widgets override `config()` and `apply_config()` to persist state like selected symbols or refresh intervals [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h:53-59]().
*   **Theme Integration**: Automatically reacts to `ThemeManager::theme_changed` signals by calling the virtual `on_theme_changed()` [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp:117-121]().

**Sources**: [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h:26-92](), [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp:13-151]()

---

## WebScraperWidget: Multi-Format Parsing

The `WebScraperWidget` is a generic data ingestion tool that fetches URLs and parses them into `DataTable` views. It avoids heavy dependencies like `QtWebEngine` by using `QNetworkAccessManager` and custom C++ parsers.

### Data Flow & Parsing Logic
The widget detects payload formats and routes them to specialized parsers:

| Format | Parser Function | Implementation Detail |
| :--- | :--- | :--- |
| **HTML** | `parse_html_tables` | Uses regex to extract `<table>` tags and `strip_tags()` to clean cells [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:82-113](). |
| **JSON** | `parse_json_tables` | Supports dot-path traversal via `walk_json_path()` to locate arrays in nested objects [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:155-172](). |
| **CSV** | `parse_csv_tables` | Splits text by delimiters with basic quote handling [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h:84-84](). |
| **XML/RSS** | `parse_xml_tables` | Utilizes `QXmlStreamReader` for Atom and RSS feeds [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h:85-85](). |

### Entity Mapping: WebScraper Data Path
This diagram bridges the natural language "Scraping" concept to the specific C++ classes and methods involved.

```mermaid
graph LR
    subgraph "Network Interface"
        QNAM["QNetworkAccessManager"]
        Reply["QNetworkReply"]
    end

    subgraph "WebScraperWidget [WebScraperWidget.cpp]"
        Fetch["start_fetch()"]
        Handle["handle_reply()"]
        Sniff["detect_charset()"]
        Parse["parse_payload()"]
    end

    subgraph "Parsers"
        P_HTML["parse_html_tables()"]
        P_JSON["parse_json_tables()"]
        P_XML["parse_xml_tables()"]
    end

    QNAM --> Reply
    Fetch --> Handle
    Handle --> Sniff
    Sniff --> Parse
    Parse --> P_HTML
    Parse --> P_JSON
    Parse --> P_XML
```
**Sources**: [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:74-85](), [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:117-132](), [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h:71-86]()

---

## Dashboard Canvas & Specialized Widgets

The canvas manages the lifecycle of widgets, often involving DataHub subscriptions for real-time updates.

### Economic Calendar Implementation
The `EconomicCalendarWidget` demonstrates the standard widget-to-DataHub integration pattern:
1.  **Subscription**: Subscribes to `econ:fincept:upcoming_events` in `showEvent()` [fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.cpp:159-171]().
2.  **Cold-Cache Fallback**: Immediately checks `hub.peek_raw()` to paint existing data before the first network response [fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.cpp:183-184]().
3.  **Unsubscription**: Cleans up subscriptions in `hideEvent()` to save resources [fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.cpp:153-157]().

### Layout Persistence
Widget positions and configurations are managed by the `DashboardCanvas`. On initialization, it:
1.  Queries the `ScreenStateManager` or layout repository for the active dashboard configuration.
2.  Iterates through stored `type_id` and `config` blobs.
3.  Invokes `WidgetRegistry::instance().create_widget(type_id, config)`.
4.  Connects the `BaseWidget::config_changed` signal to the persistence layer [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h:65-65]().

**Sources**: [fincept-qt/src/screens/dashboard/widgets/EconomicCalendarWidget.cpp:11-161](), [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h:18-65](), [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:51-54]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/resources/requirements-numpy2.txt](fincept-qt/resources/requirements-numpy2.txt)
- [fincept-qt/scripts/voice/clap_detector.py](fincept-qt/scripts/voice/clap_detector.py)
- [fincept-qt/scripts/voice/deepgram_stt.py](fincept-qt/scripts/voice/deepgram_stt.py)
- [fincept-qt/scripts/voice/deepgram_tts.py](fincept-qt/scripts/voice/deepgram_tts.py)
- [fincept-qt/src/screens/settings/AppearanceSection.cpp](fincept-qt/src/screens/settings/AppearanceSection.cpp)
- [fincept-qt/src/screens/settings/LlmConfigSection.cpp](fincept-qt/src/screens/settings/LlmConfigSection.cpp)
- [fincept-qt/src/screens/settings/LlmConfigSection_Profiles.cpp](fincept-qt/src/screens/settings/LlmConfigSection_Profiles.cpp)
- [fincept-qt/src/screens/settings/SettingsScreen.cpp](fincept-qt/src/screens/settings/SettingsScreen.cpp)
- [fincept-qt/src/screens/settings/SettingsScreen.h](fincept-qt/src/screens/settings/SettingsScreen.h)
- [fincept-qt/src/screens/settings/VoiceConfigSection.cpp](fincept-qt/src/screens/settings/VoiceConfigSection.cpp)
- [fincept-qt/src/services/llm/ModelCatalog.cpp](fincept-qt/src/services/llm/ModelCatalog.cpp)
- [fincept-qt/src/services/tts/TtsService.cpp](fincept-qt/src/services/tts/TtsService.cpp)

</details>



This document details the settings and configuration management system in Fincept Terminal. The settings system provides persistent storage for API keys, LLM configurations, terminal appearance, and developer diagnostics through a C++20/Qt6 architecture backed by SQLite and encrypted storage.

## System Overview

The settings system is managed by the `SettingsScreen` class, which serves as a centralized hub for application configuration. It utilizes a sidebar-based navigation pattern to organize settings into logical sections.

**Settings Architecture Diagram**

```mermaid
graph TB
    subgraph "UI Layer [fincept::screens]"
        SettingsScreen["SettingsScreen"]
        LlmConfigSection["LlmConfigSection"]
        AppearanceSection["AppearanceSection"]
        VoiceConfigSection["VoiceConfigSection"]
    end
    
    subgraph "Services Layer [fincept::services]"
        LlmService["ai_chat::LlmService"]
        ThemeManager["ui::ThemeManager"]
        TtsService["services::TtsService"]
    end
    
    subgraph "Storage Layer [fincept::storage]"
        SettingsRepo["SettingsRepository"]
        LlmConfigRepo["LlmConfigRepository"]
        SecureStorage["SecureStorage (AES-256)"]
        Database["SQLite"]
    end
    
    SettingsScreen --> LlmConfigSection
    SettingsScreen --> AppearanceSection
    SettingsScreen --> VoiceConfigSection
    
    LlmConfigSection --> LlmService
    LlmService --> LlmConfigRepo
    
    AppearanceSection --> ThemeManager
    ThemeManager --> SettingsRepo
    
    VoiceConfigSection --> TtsService
    VoiceConfigSection --> SecureStorage
```

**Sources:** [fincept-qt/src/screens/settings/SettingsScreen.cpp:43-86](), [fincept-qt/src/screens/settings/SettingsScreen.h:25-42]()

## Settings Screen & Navigation

The `SettingsScreen` hosts a `QStackedWidget` containing 16 distinct configuration sections [fincept-qt/src/screens/settings/SettingsScreen.cpp:65-82](). Navigation is handled via a left-hand panel of `QPushButton` widgets [fincept-qt/src/screens/settings/SettingsScreen.cpp:51-60]().

### Language & Theme Handling
To ensure consistency, `SettingsScreen` implements a robust language-change mechanism. Instead of updating every widget in-place, it uses `rebuild_sections_for_language_change()` to recreate section instances via factories, ensuring fresh `tr()` lookups [fincept-qt/src/screens/settings/SettingsScreen.cpp:152-157]().

**Sources:** [fincept-qt/src/screens/settings/SettingsScreen.cpp:148-157](), [fincept-qt/src/screens/settings/SettingsScreen.h:52-66]()

## LLM Configuration (LlmConfigSection)

The `LlmConfigSection` manages the AI intelligence layer, split into **Providers** and **Profiles**.

### Provider Catalog
The system supports a wide array of LLM backends. Default base URLs and fallback models are hardcoded for reliability [fincept-qt/src/screens/settings/LlmConfigSection.cpp:36-69]().

| Provider | Default Base URL | Fallback Models |
| :--- | :--- | :--- |
| **OpenAI** | Official API | gpt-4o, gpt-4o-mini, o3-mini |
| **Anthropic** | Official API | claude-sonnet-4.5, claude-3.5-sonnet |
| **DeepSeek** | Official API | deepseek-chat, deepseek-reasoner |
| **Ollama** | `http://localhost:11434` | (Live fetch via /api/tags) |
| **Astraflow** | `https://api-us-ca.umodelverse.ai/v1` | gpt-4o, claude-3.5, deepseek |

### Model Catalog & Token Caps
The `ModelCatalog` provides verified output token caps for various models to prevent chat budget overruns [fincept-qt/src/services/llm/ModelCatalog.cpp:29-132]().
- **OpenAI gpt-5***: 128,000 tokens [fincept-qt/src/services/llm/ModelCatalog.cpp:32]().
- **Anthropic claude-opus-4***: 128,000 tokens [fincept-qt/src/services/llm/ModelCatalog.cpp:47]().
- **DeepSeek v4**: 65,536 tokens [fincept-qt/src/services/llm/ModelCatalog.cpp:101]().

### Profiles Management
Users can create named profiles (e.g., "Fast Groq", "Careful Claude") which associate a specific provider with a model and temperature setting [fincept-qt/src/screens/settings/LlmConfigSection_Profiles.cpp:146-160](). These profiles are stored in `LlmProfileRepository` [fincept-qt/src/screens/settings/LlmConfigSection_Profiles.cpp:13-14]().

**Sources:** [fincept-qt/src/screens/settings/LlmConfigSection.cpp:36-119](), [fincept-qt/src/services/llm/ModelCatalog.cpp:15-132](), [fincept-qt/src/screens/settings/LlmConfigSection_Profiles.cpp:35-116]()

## Appearance & Theme Management

Terminal appearance is governed by `AppearanceSection` and `ThemeManager`.

### Typography & Density
The `AppearanceSection` allows users to configure:
- **Font Size/Family**: Monospaced fonts like "Consolas" are preferred [fincept-qt/src/screens/settings/AppearanceSection.cpp:27-28]().
- **Content Density**: Controls padding and spacing throughout the UI [fincept-qt/src/screens/settings/AppearanceSection.cpp:159]().

### Debounced Live Preview
To prevent crashes on Wayland/KDE during rapid font changes, the system uses a 300ms debounce timer [fincept-qt/src/screens/settings/AppearanceSection.cpp:118-120](). The style application is dispatched via `Qt::QueuedConnection` to ensure the UI event loop unwinds before the global restyle [fincept-qt/src/screens/settings/AppearanceSection.cpp:134-138]().

**Sources:** [fincept-qt/src/screens/settings/AppearanceSection.cpp:86-144](), [fincept-qt/src/ui/theme/ThemeManager.h:10-20]()

## Voice Configuration (STT/TTS)

The `VoiceConfigSection` manages Speech-to-Text (STT) and Text-to-Speech (TTS) settings.

### STT & Clap Detection
The terminal supports multiple STT providers:
- **Google**: Free, default [fincept-qt/src/screens/settings/VoiceConfigSection.cpp:137]().
- **Deepgram**: Requires API key, supports high-accuracy models like `nova-3` [fincept-qt/src/screens/settings/VoiceConfigSection.cpp:149]().

A specialized `clap_detector.py` script runs in the background to trigger voice assistant activation via physical claps [fincept-qt/scripts/voice/clap_detector.py:3-11]().

### TTS Engine
The `TtsService` uses a pluggable Python-based architecture [fincept-qt/src/services/tts/TtsService.cpp:1-5]().
- **pyttsx3**: Local synthesis using SAPI (Windows) or NSSpeech (macOS) [fincept-qt/resources/requirements-numpy2.txt:179]().
- **Deepgram Aura**: High-quality cloud synthesis streamed directly to `sounddevice` for low latency [fincept-qt/scripts/voice/deepgram_tts.py:12-15]().

**Sources:** [fincept-qt/src/screens/settings/VoiceConfigSection.cpp:118-161](), [fincept-qt/src/services/tts/TtsService.cpp:40-101](), [fincept-qt/scripts/voice/deepgram_stt.py:20-28]()

## Python Environment & Developer Tools

### Python Environment (PythonEnvSection)
Fincept uses a dual-environment strategy managed in settings:
- **venv-numpy1**: Legacy compatibility.
- **venv-numpy2**: Modern stack including `numpy>=2.2.3`, `pandas>=2.3.3`, and `agno` [fincept-qt/resources/requirements-numpy2.txt:5-71]().

### DataHub Inspector
The `DataHubInspector` developer tool provides real-time visibility into the terminal's message bus, allowing developers to monitor topic throughput and inspect JSON payloads.

**Sources:** [fincept-qt/src/screens/settings/SettingsScreen.cpp:78-79](), [fincept-qt/resources/requirements-numpy2.txt:1-180]()

---

# Page: Financial Analysis Features

# Financial Analysis Features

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
- [fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp](fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp)
- [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp](fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp](fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.h](fincept-qt/src/screens/equity_research/EquityResearchScreen.h)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp](fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.h](fincept-qt/src/screens/equity_research/EquitySentimentTab.h)
- [fincept-qt/src/services/equity/EquityResearchModels.h](fincept-qt/src/services/equity/EquityResearchModels.h)
- [fincept-qt/src/services/equity/MarketSentimentService.h](fincept-qt/src/services/equity/MarketSentimentService.h)

</details>



## Purpose and Scope

This document provides an architectural overview of Fincept Terminal's financial analysis capabilities. The platform combines professional-grade **CFA-level analytics modules**, **AI-powered agent frameworks**, and **visual workflow orchestration**. These systems are delivered via a native C++20/Qt6 application that orchestrates complex Python-based quantitative and agentic logic.

For specific analytics implementations, see [CFA-Level Analytics Modules](#5.1). For AI agent architecture and investor personas, see [AI Agents & Investor Personas](#5.5). For workflow automation, see [Workflow Builder & Node Editor](#5.7).

---

## Architecture Overview

The financial analysis system is built on a **Dual Python Environment Strategy** that isolates conflicting dependencies while maintaining a unified user experience. The C++ backend utilizes the `PythonRunner` singleton to orchestrate script execution across specialized virtual environments.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "UI Layer (Qt6 Widgets)"
        EquityResearchScreen["EquityResearchScreen.cpp<br/>Research UI"]
        PortfolioFFNView["PortfolioFFNView.cpp<br/>Portfolio Analytics"]
        AgentConfigScreen["AgentConfigScreen.cpp<br/>Agent Management"]
        NodeEditorScreen["NodeEditorScreen.cpp<br/>Visual Workflow Builder"]
    end
    
    subgraph "Application Layer (C++)"
        PythonRunner["PythonRunner.cpp<br/>Process Orchestration"]
        DataHub["DataHub.cpp<br/>Pub/Sub Message Bus"]
        AIQuantLabService["AIQuantLabService.cpp<br/>Quant Module Dispatcher"]
        AgentService["AgentService.cpp<br/>Agent Lifecycle"]
    end
    
    subgraph "Python Environment: venv-numpy1"
        AnalyticsModules["Analytics Modules<br/>scripts/Analytics/"]
        PortfolioMgmt["portfolio_management.py"]
        EquityValuation["equity_valuation.py"]
        QuantLibSuite["QuantLib Modules (18)"]
        LegacyLibs["Legacy Dependencies<br/>NumPy 1.x<br/>vectorbt<br/>PyPortfolioOpt"]
    end
    
    subgraph "Python Environment: venv-numpy2"
        AgentSystem["Agent System<br/>scripts/agents/"]
        FinagentCore["finagent_core/base_agent.py<br/>Agno-based Framework"]
        InvestorAgents["TraderInvestorsAgent/<br/>37+ Investor Personas"]
        ModernLibs["Modern Dependencies<br/>NumPy 2.x<br/>torch<br/>openai / anthropic"]
    end
    
    subgraph "External Intelligence"
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic,<br/>DeepSeek, Ollama"]
        MCPTools["MCP Tools<br/>MarketData, Trading,<br/>News Tools"]
    end
    
    EquityResearchScreen --> AIQuantLabService
    PortfolioFFNView --> AIQuantLabService
    AgentConfigScreen --> AgentService
    NodeEditorScreen --> PythonRunner
    
    AIQuantLabService --> PythonRunner
    AgentService --> PythonRunner
    PythonRunner --> DataHub
    
    PythonRunner -->|venv-numpy1| AnalyticsModules
    PythonRunner -->|venv-numpy2| AgentSystem
    
    AnalyticsModules --> LegacyLibs
    AgentSystem --> ModernLibs
    AgentSystem --> LLMProviders
    AgentSystem --> MCPTools
```

**Sources:** 
- [README.md:42-60]()
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:32-66]()
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.h:25-42]()

---

## Dual Python Environment Strategy

The system maintains two isolated Python virtual environments (`venv-numpy1` and `venv-numpy2`) to resolve binary compatibility issues between legacy quantitative libraries and modern AI frameworks.

### Environment Selection Logic

```mermaid
graph LR
    Request["Analysis Request"]
    Runner["PythonRunner::runScript<br/>PythonRunner.cpp"]
    CheckType{"Module Category?"}
    
    Numpy1Family["CFA Analytics<br/>QuantLib<br/>Backtesting<br/>Portfolio Opt"]
    Numpy2Family["AI Agents<br/>LLM Chains<br/>ML Factor Discovery<br/>Reinforcement Learning"]
    
    Venv1["venv-numpy1<br/>(NumPy 1.x Legacy)"]
    Venv2["venv-numpy2<br/>(NumPy 2.x Modern)"]
    
    Request --> Runner
    Runner --> CheckType
    CheckType -->|Analytics| Numpy1Family
    CheckType -->|Agents/ML| Numpy2Family
    
    Numpy1Family --> Venv1
    Numpy2Family --> Venv2
```

**Environment Specifications:**

| Environment | Primary Use Cases | Key Libraries |
|-------------|-------------------|---------------|
| `venv-numpy1` | CFA Analytics, DCF Models, Portfolio Optimization | `vectorbt`, `PyPortfolioOpt`, `QuantLib`, `backtesting.py` |
| `venv-numpy2` | AI Agents, ML Factor Discovery, Reinforcement Learning | `torch`, `openai`, `anthropic`, `agno`, `langchain` |

**Sources:**
- [README.md:50-60]()

---

## CFA-Level Analytics Modules

The analytics suite provides 18+ quantitative modules and 35+ financial surface visualizations. These are orchestrated by the `AIQuantLabService` and presented via specialized screens.

**Core Analytics Areas:**
- **Portfolio Management**: Sharpe ratio, VaR, max drawdown, and HHI concentration analysis. For details, see [Portfolio Management & Optimization](#5.2).
- **Equity Research & Valuation**: Multi-stage DCF (FCFF/FCFE), dividend discount models, and technical indicator integration. The `EquityResearchScreen` provides a tabbed interface for `EquityOverviewTab`, `EquityFinancialsTab`, and `EquityTechnicalsTab`. For details, see [Equity Research & Valuation](#5.3).
- **Derivatives & Risk**: Options Greeks, stochastic volatility modeling, and fixed income analytics via the QuantLib suite. For details, see [Derivatives, Risk & Surface Analytics](#5.4).
- **Alternative Data**: Integration of sentiment analysis via `EquitySentimentTab` which consumes data from `MarketSentimentService`.

**Sources:**
- [README.md:52-56]()
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:107-114]()
- [fincept-qt/src/services/equity/EquityResearchModels.h:186-208]()

---

## AI Agents & Investor Personas

Fincept Terminal features the `finagent_core` framework built on Agno, simulating 37+ legendary investor personas (e.g., Buffett, Graham, Lynch, Dalio). These agents utilize agentic memory and tool-calling via the Model Context Protocol (MCP).

**Key Components:**
- **PersonaRegistry**: Manages the isolation and configuration of different investor frameworks.
- **SuperAgent & ExecutionPlanner**: Coordinates multi-agent teams for complex research tasks.
- **Agentic Memory**: SQLite-backed persistent memory for long-term reasoning.

For detailed architecture and persona lists, see [AI Agents & Investor Personas](#5.5) and [Agent Configuration & Management](#5.6).

**Sources:**
- [README.md:53-53]()

---

## Workflow Automation & Quant Research

The platform bridges the gap between manual analysis and automated execution through visual workflows and the AI Quant Lab.

- **Workflow Builder**: A `NodeEditorScreen` allowing users to chain market data nodes, agent nodes, and trading nodes into pipelines. For details, see [Workflow Builder & Node Editor](#5.7).
- **AI Quant Lab**: High-frequency trading (HFT) modules, reinforcement learning for alpha discovery, and rolling retraining pipelines. For details, see [AI Quant Lab](#5.8).
- **Alpha Arena**: A competition platform where multiple LLM agents compete in simulated trading environments. For details, see [Algo Trading, Backtesting & Alpha Arena](#5.9).

**Sources:**
- [README.md:58-59]()
- [LICENSE:23-38]()

---

# Page: CFA-Level Analytics Modules

# CFA-Level Analytics Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp](fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp)
- [fincept-qt/src/screens/chat_mode/ChatModeService.cpp](fincept-qt/src/screens/chat_mode/ChatModeService.cpp)
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp](fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp)
- [fincept-qt/src/screens/economics/panels/BeaPanel.cpp](fincept-qt/src/screens/economics/panels/BeaPanel.cpp)
- [fincept-qt/src/screens/economics/panels/EiaPanel.cpp](fincept-qt/src/screens/economics/panels/EiaPanel.cpp)
- [fincept-qt/src/screens/economics/panels/UnescoPanel.cpp](fincept-qt/src/screens/economics/panels/UnescoPanel.cpp)
- [fincept-qt/src/screens/economics/panels/WtoPanel.cpp](fincept-qt/src/screens/economics/panels/WtoPanel.cpp)
- [fincept-qt/src/screens/quantlib/QuantLibScreen.cpp](fincept-qt/src/screens/quantlib/QuantLibScreen.cpp)
- [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp](fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp)

</details>



## Purpose and Scope

This document describes the architecture and implementation of the CFA-level analytics modules in Fincept Terminal. These modules implement financial analysis capabilities covering the complete CFA Level 1, 2, and 3 curriculum, organized into three core areas: Portfolio Management, Equity Valuation, and Derivatives & Risk Analysis.

The analytics modules are Python-based calculation engines that run in a specialized virtual environment (`venv-numpy1`) containing legacy NumPy 1.x-compatible libraries. They are orchestrated by C++ services and exposed through specialized UI screens like `QuantLibScreen` and `SurfaceAnalyticsScreen`.

**Related Pages:**
- For detailed portfolio optimization, see [5.2. Portfolio Management & Optimization]().
- For DCF modeling and valuation methods, see [5.3. Equity Research & Valuation]().
- For options pricing and risk metrics, see [5.4. Derivatives, Risk & Surface Analytics]().

---

## Analytics Module Architecture

The analytics system is structured around three independent calculation domains, each implementing specific CFA curriculum areas, alongside the specialized **AI Quant Lab** and **Surface Analytics** engines.

### System Components: Code to Execution Space

The following diagram bridges the high-level UI screens to the underlying service and Python execution layers.

```mermaid
graph TB
    subgraph "UI Layer (fincept-qt/src/screens)"
        QLScreen["QuantLibScreen<br/>(QuantLibScreen.cpp)"]
        SurfaceScreen["SurfaceTableWidget<br/>(SurfaceTableWidget.cpp)"]
        EconPanels["EconPanelBase<br/>(WtoPanel, BeaPanel, EiaPanel, UnescoPanel)"]
    end
    
    subgraph "Application Services (fincept-qt/src/services)"
        QLClient["QuantLibClient<br/>(QuantLibClient.h)"]
        EconSvc["EconomicsService<br/>(EconomicsService.h)"]
        ChatSvc["ChatModeService<br/>(ChatModeService.cpp)"]
    end
    
    subgraph "Execution & Infrastructure"
        PythonRunner["PythonRunner singleton"]
        McpProv["McpProvider singleton"]
        ToolBridge["TerminalToolBridge<br/>(TerminalToolBridge.cpp)"]
    end
    
    subgraph "Python Environment (scripts/)"
        VenvNumpy1["venv-numpy1<br/>(NumPy 1.26.4)"]
        
        subgraph "Analytics Scripts"
            QLibScripts["AI Quant Lab Modules<br/>(qlib_rl, qlib_advanced_models)"]
            EconScripts["Data Scripts<br/>(wto_data.py, bea_data.py, eia_data.py, unesco_data.py)"]
        end
    end
    
    QLScreen --> QLClient
    SurfaceScreen --> PythonRunner
    EconPanels --> EconSvc
    ToolBridge --> McpProv
    ToolBridge --> ChatSvc
    
    QLClient --> PythonRunner
    EconSvc --> PythonRunner
    ChatSvc --> ToolBridge
    
    PythonRunner --> VenvNumpy1
    VenvNumpy1 --> QLibScripts
    VenvNumpy1 --> EconScripts
```

**Sources:**
- [fincept-qt/src/screens/quantlib/QuantLibScreen.cpp:6-12]()
- [fincept-qt/src/screens/economics/panels/WtoPanel.cpp:36-37]()
- [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:12-16]()
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:4-5]()

---

## Three Core Analytics Areas

### 1. Portfolio Management
Implemented via `PortfolioFFNView` and `PortfolioOptimization` modules. It leverages `PyPortfolioOpt` for mean-variance framework calculations and `ffn` for performance metrics like Sharpe and Sortino ratios.

### 2. Equity Valuation
The `EquityResearchScreen` coordinates DCF models (FCFF, FCFE) and dividend discount models. It utilizes `financepy` for fundamental valuation primitives.

### 3. Derivatives & Risk
The `DerivativesScreen` and `SurfaceAnalyticsScreen` provide Black-Scholes pricing and Greeks calculation.
- **Surface Analytics:** Provides 35 financial surface visualizations (equity derivatives, FX, credit) using the `SurfaceTableWidget` which implements specialized heat-mapping logic [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:58-91]().

---

## AI Quant Lab & QuantLib Screen

The `QuantLibScreen` provides a comprehensive UI for 18 distinct quantitative modules, organized into categories such as Core, Analysis, ML, and Regulatory [fincept-qt/src/screens/quantlib/QuantLibScreen.cpp:102-134]().

### QuantLib Module Registry
| Category | Sub-Modules |
| :--- | :--- |
| **Analysis** | Fundamentals, Profitability, Liquidity, Growth, DCF Valuation |
| **Machine Learning** | Regression, Clustering, Time Series, GP/Neural Net, Factor Discovery |
| **Regulatory** | Basel III, SA-CCR, IFRS 9, Stress Testing |
| **Pricing** | Black-Scholes, Black76, Bachelier, Numerical Methods |

**Sources:**
- [fincept-qt/src/screens/quantlib/QuantLibScreen.cpp:108-133]()

---

## Economic Data Integration

CFA-level macro analysis is supported by specialized panels that wrap Python-based data extractors.

- **WTO (World Trade Organization):** Handles Trade Statistics (requires API key) and QR Notifications (free) via `wto_data.py` [fincept-qt/src/screens/economics/panels/WtoPanel.cpp:6-20]().
- **BEA (Bureau of Economic Analysis):** Maps 27 indicators across GDP, Consumption, and Government spending via `bea_data.py` [fincept-qt/src/screens/economics/panels/BeaPanel.cpp:2-19]().
- **EIA (Energy Information Administration):** Integrates Weekly Petroleum Status Reports (no API key) and Short-Term Energy Outlooks (requires key) via `eia_data.py` [fincept-qt/src/screens/economics/panels/EiaPanel.cpp:2-17]().
- **UNESCO (Institute for Statistics):** Provides Education, Science, and Culture indicators via `unesco_data.py` (no API key required) [fincept-qt/src/screens/economics/panels/UnescoPanel.cpp:1-16]().

---

## Virtual Environment Strategy

The terminal employs a dual-environment strategy to manage conflicting dependencies between legacy financial libraries and modern AI frameworks.

### Routing Logic: `PythonRunner`
The system routes scripts to the appropriate environment based on the required library:
- **`venv-numpy1`**: Routes modules requiring `vectorbt`, `PyPortfolioOpt`, or `financepy`. These libraries depend on NumPy 1.x.
- **`venv-numpy2`**: Routes AI agents and modern ML models (e.g., Agno-based agents) that utilize NumPy 2.x and the latest `torch` versions.

**Sources:**
- [fincept-qt/src/screens/economics/panels/WtoPanel.cpp:36-37]()
- [fincept-qt/src/screens/economics/panels/BeaPanel.cpp:36-37]()

---

## Surface Analytics Implementation

The `SurfaceTableWidget` is the primary component for visualizing complex financial surfaces (e.g., Volatility Smiles, Greek Surfaces).

### Heatmap Logic
The widget implements a `heat_color` function that supports both **Diverging** (Red → Dark Base → Green) and **Sequential** (Dark Base → Amber → Light Amber) color scales to represent financial magnitudes [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:58-91]().

```cpp
// Sequential: dark base → amber → light (Obsidian brand colors)
static const QColor stops[] = {
    {8, 8, 8},      // BG_BASE
    {28, 18, 4},    // very dark amber
    {78, 52, 10},   // dark amber
    {120, 80, 15},  // amber-brown
    {180, 110, 20}, // amber
    {217, 119, 6},  // AMBER
    {229, 160, 60}, // light amber
};
```
[fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:79-90]()

### Data Flow for Greeks
1. **Request:** `SurfaceAnalyticsScreen` requests Greek data for a symbol.
2. **Calculation:** `PythonRunner` executes a derivatives script in `venv-numpy1`.
3. **Rendering:** `SurfaceTableWidget::show_greeks` parses the `GreeksSurfaceData` and applies the heatmap [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:161-175]().

---

## AI Agent Integration (Chat Mode)

Analytics modules are also exposed to AI agents via the `TerminalToolBridge`. This allows agents to perform CFA-level calculations during a chat session.

### Chat System Interaction

```mermaid
sequenceDiagram
    participant User
    participant ChatScreen as ChatModeScreen
    participant Bridge as TerminalToolBridge
    participant Mcp as McpProvider
    participant Svc as ChatModeService
    
    User->>ChatScreen: Input Query
    ChatScreen->>Svc: on_send_requested()
    Svc-->>Bridge: poll_pending_calls()
    Bridge->>Mcp: call_tool_async(tool_name, args)
    Mcp-->>Bridge: ToolResult (success/data)
    Bridge->>Svc: submit_tool_result(call_id, json)
    Svc-->>ChatScreen: stream_text_delta (result)
```

- **Tool Registration:** The `TerminalToolBridge` polls the `McpProvider` for available tools, excluding UI-only categories like `navigation`, `system`, or `settings` [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:15-16, 43-62]().
- **Execution:** When an agent calls a tool (e.g., `calculate_sharpe`), the `TerminalToolBridge` executes it via `mcp::McpProvider::instance().call_tool_async()` [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:141](). Results are submitted back to the cloud via `ChatModeService::instance().submit_tool_result()` [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:159-160]().

**Sources:**
- [fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp:34-41, 61-70]()
- [fincept-qt/src/screens/chat_mode/ChatModeService.cpp:19-27, 162-178]()
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:101-124, 128-143]()

---

# Page: Portfolio Management & Optimization

# Portfolio Management & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp](fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h)
- [fincept-qt/src/screens/portfolio/PortfolioBlotter.h](fincept-qt/src/screens/portfolio/PortfolioBlotter.h)
- [fincept-qt/src/screens/portfolio/PortfolioCommandBar.cpp](fincept-qt/src/screens/portfolio/PortfolioCommandBar.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioDetailWrapper.cpp](fincept-qt/src/screens/portfolio/PortfolioDetailWrapper.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioDetailWrapper.h](fincept-qt/src/screens/portfolio/PortfolioDetailWrapper.h)
- [fincept-qt/src/screens/portfolio/PortfolioFFNView.cpp](fincept-qt/src/screens/portfolio/PortfolioFFNView.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioInsightsPanel.cpp](fincept-qt/src/screens/portfolio/PortfolioInsightsPanel.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioPerfChart.cpp](fincept-qt/src/screens/portfolio/PortfolioPerfChart.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioScreen.cpp](fincept-qt/src/screens/portfolio/PortfolioScreen.cpp)
- [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp](fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp)
- [fincept-qt/src/screens/portfolio/views/EconomicsView.cpp](fincept-qt/src/screens/portfolio/views/EconomicsView.cpp)
- [fincept-qt/src/screens/portfolio/views/PerformanceRiskView.cpp](fincept-qt/src/screens/portfolio/views/PerformanceRiskView.cpp)
- [fincept-qt/src/screens/portfolio/views/PerformanceRiskView.h](fincept-qt/src/screens/portfolio/views/PerformanceRiskView.h)
- [fincept-qt/src/screens/portfolio/views/RiskManagementView.cpp](fincept-qt/src/screens/portfolio/views/RiskManagementView.cpp)
- [fincept-qt/src/services/portfolio/PortfolioService.cpp](fincept-qt/src/services/portfolio/PortfolioService.cpp)
- [fincept-qt/src/services/portfolio/PortfolioService.h](fincept-qt/src/services/portfolio/PortfolioService.h)

</details>



The Portfolio Management system in Fincept Terminal provides native C++20/Qt6-based tools for investment portfolio creation, tracking, risk analysis, and optimization. It utilizes a high-performance architecture where the `PortfolioService` and `PortfolioAnalyticsService` coordinate data flow between local SQLite storage, real-time market data, and Python-based quantitative models.

## Architecture & Data Flow

The system is organized into specialized views within the `PortfolioScreen`. Analytics are computed via the `PortfolioAnalyticsService`, which interfaces with the terminal's Python runtime to execute quantitative models while maintaining a responsive C++ UI. The `PortfolioDetailWrapper` acts as a central hub for switching between specialized analytics views.

**Portfolio Management Code-to-System Mapping**

```mermaid
graph TB
    subgraph "UI Layer (C++/Qt)"
        PS["PortfolioScreen"]
        PDW["PortfolioDetailWrapper<br/>(View Stack)"]
        PFFN["PortfolioFFNView<br/>(FFN Analytics)"]
        RMV["RiskManagementView<br/>(Stress Testing)"]
        ASV["AnalyticsSectorsView<br/>(HHI & Allocation)"]
    end

    subgraph "Service Layer"
        SVC["PortfolioService<br/>(State & CRUD)"]
        ASVC["PortfolioAnalyticsService<br/>(Quant Dispatch)"]
    end

    subgraph "Python Runtime (Quant Layer)"
        PR["PythonRunner<br/>(venv-numpy1)"]
        FFNS["portfolio_ffn.py<br/>(Sharpe, VaR, MDD)"]
        OPTS["portfolio_optimization.py<br/>(Efficient Frontier)"]
    end

    PS -- "requests view" --> PDW
    PDW -- "instantiates" --> PFFN
    PDW -- "instantiates" --> RMV
    PFFN -- "run_ffn()" --> ASVC
    ASVC -- "dispatch" --> PR
    PR -- "execute" --> FFNS
    FFNS -- "JSON Result" --> ASVC
    ASVC -- "signal: metrics_computed" --> PS
    PS -- "update_metrics" --> PDW
    PDW -- "set_metrics" --> RMV
```
Sources: [fincept-qt/src/screens/portfolio/PortfolioScreen.cpp:64-70](), [fincept-qt/src/screens/portfolio/PortfolioDetailWrapper.cpp:75-93](), [fincept-qt/src/screens/portfolio/PortfolioFFNView.cpp:117-118]()

## Portfolio Analytics & Metrics

### Risk & Performance Metrics (FFN)
The `PortfolioFFNView` implements a comprehensive analytics suite. When a user triggers `run_ffn()`, the system calculates a battery of CFA-level metrics via the `PortfolioAnalyticsService` [fincept-qt/src/screens/portfolio/PortfolioFFNView.cpp:117-118]().

| Metric | Implementation Logic | Purpose |
| :--- | :--- | :--- |
| **Sharpe Ratio** | Risk-adjusted return vs Risk-Free Rate | Efficiency of returns per unit of risk. |
| **Value at Risk (VaR)** | 95/99% Confidence Interval | Estimated maximum loss over a time horizon. |
| **Max Drawdown** | Peak-to-trough decline | Historical worst-case loss scenario. |
| **Beta** | OLS regression vs Benchmark (SPY) | Systematic risk relative to the market. |

Sources: [fincept-qt/src/screens/portfolio/PortfolioFFNView.cpp:47-60](), [fincept-qt/src/screens/portfolio/PortfolioScreen.cpp:84-91]()

### Concentration & Sector Analysis
The `AnalyticsSectorsView` focuses on diversification and concentration risk using the **Herfindahl-Hirschman Index (HHI)**.

*   **HHI Calculation**: The view interprets HHI values (percent-squared) to provide qualitative verdicts [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp:74-80]():
    *   `< 1500`: **Diversified** (Positive/Green).
    *   `1500 - 2500`: **Balanced** (Amber).
    *   `> 2500`: **Concentrated** (Negative/Red).
*   **Sector Allocation**: Uses a balanced 16-color palette (`kSectorPalette`) to render `QPieSeries` charts and detailed sector cards [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp:32-38]().

### Stress Testing & Risk Management
The `RiskManagementView` provides hypothetical and historical scenario analysis. It estimates portfolio impact by applying shocks to different asset classes [fincept-qt/src/screens/portfolio/views/RiskManagementView.cpp:19-26]().

*   **Pre-defined Scenarios**: Includes "2008 Financial Crisis" (-38.5% equity shock), "2020 COVID Crash", and "Interest Rate Shock +3%" [fincept-qt/src/screens/portfolio/views/RiskManagementView.cpp:28-45]().
*   **Risk Contribution**: Breaks down risk by holding, calculating Volatility Proxy and VaR contribution per symbol [fincept-qt/src/screens/portfolio/views/RiskManagementView.cpp:116-125]().

## Economics & Macro Integration
The `EconomicsView` bridges portfolio performance with macro conditions.

*   **FRED Integration**: Fetches live macro indicators (e.g., Inflation, GDP, Fed Funds Rate) using the `PythonRunner` and `FRED_API_KEY` from `SecureStorage` [fincept-qt/src/screens/portfolio/views/EconomicsView.cpp:83-107]().
*   **Factor Sensitivity**: Estimates portfolio impact from market factors like USD strength, Oil prices, and Interest rate shifts [fincept-qt/src/screens/portfolio/views/EconomicsView.cpp:148-160]().

## Dashboard Integration (Widgets)

Portfolio metrics are exposed to the main dashboard through the `WidgetRegistry`. These widgets provide at-a-glance monitoring without entering the full Portfolio screen.

| Widget ID | Class | Description |
| :--- | :--- | :--- |
| `performance` | `PerformanceWidget` | Period-based P&L tracking (Today, Week, Month, YTD). |
| `portfolio_summary` | `PortfolioSummaryWidget` | Total value, daily change, and allocation breakdown. |
| `risk_metrics` | `RiskMetricsWidget` | Real-time Volatility, Beta, Sharpe, and VaR. |
| `sector_heatmap` | `SectorHeatmapWidget` | S&P 500 or Portfolio sector performance heatmap. |

Sources: [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:69-70](), [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp:113-122]()

## Web Scraping for Alternative Portfolio Data
The `WebScraperWidget` allows users to pull external portfolio data (e.g., from public fund disclosures, CSVs, or RSS feeds) directly into their dashboard using pure C++ `QNetworkAccessManager` [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h:2-8]().

**WebScraper Pipeline**
```mermaid
graph LR
    URL["URL/API Endpoint"] --> QNAM["QNetworkAccessManager"]
    QNAM --> Parser["Format Parser<br/>(HTML/JSON/CSV/XML)"]
    Parser --> ScrapedTable["ScrapedTable Struct"]
    ScrapedTable --> DataTable["ui::DataTable"]
```
*   **Auto-Detection**: The widget sniffs `Content-Type` and `<meta>` tags to decide between `parse_html_tables`, `parse_json_tables`, or `parse_csv_tables` [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:117-132]().
*   **JSON Pathing**: Supports dot-notation (e.g., `data.items.0.price`) to extract specific fields from nested JSON responses [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:155-172]().

Sources: [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp:75-85](), [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h:44-48]()

---

# Page: Equity Research & Valuation

# Equity Research & Valuation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp](fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp)
- [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp](fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp)
- [fincept-qt/src/screens/equity_research/EquityOverviewTab.cpp](fincept-qt/src/screens/equity_research/EquityOverviewTab.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp](fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.h](fincept-qt/src/screens/equity_research/EquityResearchScreen.h)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp](fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.h](fincept-qt/src/screens/equity_research/EquitySentimentTab.h)
- [fincept-qt/src/services/equity/EquityResearchModels.h](fincept-qt/src/services/equity/EquityResearchModels.h)
- [fincept-qt/src/services/equity/MarketSentimentService.cpp](fincept-qt/src/services/equity/MarketSentimentService.cpp)
- [fincept-qt/src/services/equity/MarketSentimentService.h](fincept-qt/src/services/equity/MarketSentimentService.h)
- [fincept-qt/src/services/equity/MarketSentimentSupport.cpp](fincept-qt/src/services/equity/MarketSentimentSupport.cpp)
- [fincept-qt/src/services/equity/MarketSentimentSupport.h](fincept-qt/src/services/equity/MarketSentimentSupport.h)

</details>



## Purpose & Scope

The Equity Research & Valuation module in Fincept Terminal provides a comprehensive suite of tools for fundamental, technical, and sentiment analysis of global equities. Built as a native C++20/Qt6 interface, it consolidates real-time market data, financial statement analysis, advanced technical indicators via TALIpp, and alternative data overlays like market sentiment. The system supports CFA-level valuation modeling, including DCF (FCFF, FCFE) and dividend discount models, executed through high-performance Python analytics.

---

## Equity Research Screen Architecture

The `EquityResearchScreen` serves as the central orchestration point for instrument analysis. It implements a multi-tabbed interface where each tab specializes in a specific domain of equity research. It inherits from `IStatefulScreen` for persistence and `IGroupLinked` for cross-widget symbol synchronization.

### Component Hierarchy & Data Flow

```mermaid
graph TD
    subgraph "UI Layer (Qt6 Widgets)"
        ERS["EquityResearchScreen [EquityResearchScreen.cpp]"]
        ERS --> TB["Title Bar (Symbol Search/Draggable)"]
        ERS --> QB["Quote Bar (Real-time Metrics)"]
        ERS --> TW["Tab Widget"]
        
        TW --> Tab1["Overview [EquityOverviewTab]"]
        TW --> Tab2["Financials [EquityFinancialsTab]"]
        TW --> Tab3["Analysis (DCF/Valuation) [EquityAnalysisTab]"]
        TW --> Tab4["Technicals [EquityTechnicalsTab]"]
        TW --> Tab5["TALIpp Indicators [EquityTalippTab]"]
        TW --> Tab6["Peers [EquityPeersTab]"]
        TW --> Tab7["News [EquityNewsTab]"]
        TW --> Tab8["Sentiment [EquitySentimentTab]"]
    end

    subgraph "Service Layer (Infrastructure)"
        ERSV["EquityResearchService"]
        MSV["MarketSentimentService [MarketSentimentService.cpp]"]
        ERSV --> YF["yfinance_data.py (Python)"]
        MSV --> AD["Adanos API (Alternative Data)"]
    end

    subgraph "Event & State"
        EB["EventBus"]
        SSM["ScreenStateManager"]
        EB -- "equity_research.load_symbol" --> ERS
        ERS -- "save_state()" --> SSM
    end
```

**Sources:** [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:32-66](), [fincept-qt/src/screens/equity_research/EquityResearchScreen.h:25-52]()

### Core Tabs & Functionality

| Tab | Purpose | Key Data Structures |
| :--- | :--- | :--- |
| **Overview** | Executive summary, business description, and key ratios. Features a custom `ResearchCandleCanvas` for OHLCV. | `StockInfo` [fincept-qt/src/services/equity/EquityResearchModels.h:35-102]() |
| **Financials** | Multi-period Income Statement, Balance Sheet, and Cash Flow. | `FinancialsData` [fincept-qt/src/services/equity/EquityResearchModels.h:117-123]() |
| **Analysis** | DCF models (FCFF, FCFE) and intrinsic value calculation. | Python-driven (Analytics scripts) |
| **Technicals** | Standard indicators (RSI, MACD) and trend signals. | `TechnicalsData` [fincept-qt/src/services/equity/EquityResearchModels.h:135-147]() |
| **TALIpp** | High-performance technical analysis using the TALIpp library. | C++ native calculations |
| **Peers** | Industry relative valuation and comparative metrics. | `PeerData` [fincept-qt/src/services/equity/EquityResearchModels.h:150-174]() |
| **Sentiment** | Cross-source sentiment from Reddit, X, News, and Polymarket. | `MarketSentimentSnapshot` [fincept-qt/src/services/equity/EquityResearchModels.h:196-208]() |

---

## Valuation Models

The system implements advanced valuation methodologies by combining fundamental data with Python-based quantitative models.

### DCF Models (FCFF & FCFE)
The terminal supports two primary Discounted Cash Flow approaches:
1.  **Free Cash Flow to Firm (FCFF)**: Values the entire enterprise by discounting cash flows at the Weighted Average Cost of Capital (WACC).
2.  **Free Cash Flow to Equity (FCFE)**: Values equity directly by discounting cash flows available to shareholders at the cost of equity (CAPM).

### Multiples & Relative Valuation
The `EquityPeersTab` calculates relative valuation metrics using the `PeerData` structure [fincept-qt/src/services/equity/EquityResearchModels.h:150-174](), including:
*   **P/E & Forward P/E**: Price-to-Earnings ratios for earnings-based valuation.
*   **EV/EBITDA**: Enterprise Value to EBITDA for capital structure neutral comparison.
*   **P/B & P/S**: Price-to-Book and Price-to-Sales for asset and revenue-based analysis.

---

## Alternative Data: Market Sentiment

The terminal integrates alternative data through the `MarketSentimentService`, which aggregates signals from social media, news, and prediction markets.

### Data Acquisition & Processing
The `MarketSentimentService` interfaces with the Adanos API to fetch sentiment snapshots. It utilizes a `PendingSnapshotRequest` mechanism to handle asynchronous multi-source aggregation from Reddit, X, News, and Polymarket [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:51-53]().

```mermaid
sequenceDiagram
    participant UI as EquitySentimentTab [EquitySentimentTab.cpp]
    participant SVC as MarketSentimentService [MarketSentimentService.cpp]
    participant API as Adanos API (https://api.adanos.org)
    participant CM as CacheManager [CacheManager.h]

    UI->>SVC: fetch_snapshot(symbol)
    SVC->>CM: has(cache_key)?
    alt Cache Hit
        CM-->>SVC: return cached JSON
        SVC-->>UI: snapshot_loaded(snapshot)
    else Cache Miss
        par Reddit
            SVC->>API: GET /reddit/stocks/v1/compare
        and X
            SVC->>API: GET /x/stocks/v1/compare
        and News
            SVC->>API: GET /news/stocks/v1/compare
        and Polymarket
            SVC->>API: GET /polymarket/stocks/v1/compare
        end
        API-->>SVC: source_payloads
        SVC->>SVC: compute_source_alignment()
        SVC->>CM: put(result, 600s)
        SVC-->>UI: snapshot_loaded(snapshot)
    end
```

**Sources:** [fincept-qt/src/services/equity/MarketSentimentService.cpp:84-168](), [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:51-69]()

### Sentiment Metrics
*   **Buzz Score**: A measure of relative mention volume compared to historical norms [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:87]().
*   **Bullish %**: The percentage of positive sentiment detected across the source [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:88]().
*   **Source Alignment**: A calculated metric (`aligned`, `mixed`, or `divergent`) based on the spread of bullishness across different platforms [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:98-124]().

**Sources:** [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:98-124](), [fincept-qt/src/services/equity/EquityResearchModels.h:186-194]()

---

## Technical Implementation Details

### Data Persistence & Caching
Valuation and research data are cached using the `CacheManager` with a default TTL of 600 seconds (10 minutes) for sentiment data. Fundamental data is persisted via the `DataSourceRepository` [fincept-qt/src/services/equity/MarketSentimentService.cpp:161-165]().

**Sources:** [fincept-qt/src/services/equity/MarketSentimentService.cpp:30-32](), [fincept-qt/src/services/equity/MarketSentimentService.cpp:39]()

### Symbol Context & Linking
The `EquityResearchScreen` implements the `IGroupLinked` interface, allowing it to synchronize its active symbol with other terminal widgets (e.g., a Watchlist or Chart) via `SymbolGroup` broadcasting. It also supports Drag-and-Drop symbol ingestion via `symbol_dnd::installDropFilter` [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:62-65]().

```cpp
// Symbol broadcast implementation [EquityResearchScreen.cpp:40-41]
void EquityResearchScreen::on_group_symbol_changed(const SymbolRef& ref) {
    if (ref.is_valid())
        load_symbol(ref.symbol);
}
```

**Sources:** [fincept-qt/src/screens/equity_research/EquityResearchScreen.h:38-41](), [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:55-58]()

### Integration with Adanos
Adanos Market Sentiment is registered as an `AlternativeData` connector in the `ConnectorRegistry`. It requires an API key configured in the "Data Sources" screen under the provider ID `adanos-market-sentiment` [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:170-181]().

**Sources:** [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:170-181](), [fincept-qt/src/services/equity/MarketSentimentSupport.h:10]()

---

# Page: Derivatives, Risk & Surface Analytics

# Derivatives, Risk & Surface Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp](fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp)
- [fincept-qt/src/screens/chat_mode/ChatModeService.cpp](fincept-qt/src/screens/chat_mode/ChatModeService.cpp)
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp](fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp)
- [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp](fincept-qt/src/screens/derivatives/DerivativesScreen.cpp)
- [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp](fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp)
- [fincept-qt/src/services/markets/MarketDataService.cpp](fincept-qt/src/services/markets/MarketDataService.cpp)
- [fincept-qt/src/services/news/NewsService.cpp](fincept-qt/src/services/news/NewsService.cpp)
- [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp](fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp)
- [fincept-qt/src/ui/navigation/FKeyBar.cpp](fincept-qt/src/ui/navigation/FKeyBar.cpp)
- [fincept-qt/src/ui/navigation/ToolBar.cpp](fincept-qt/src/ui/navigation/ToolBar.cpp)

</details>



## Purpose and Scope

This page documents the **Derivatives, Risk & Surface Analytics** module of Fincept Terminal. This system provides institutional-grade capabilities for options pricing, Greeks calculation, hedging strategies, and advanced risk analytics. It specifically details the `DerivativesScreen`, the `SurfaceAnalyticsScreen` featuring 35 financial surface visualizations, and the underlying service architecture that bridges C++ UI components with high-performance numerical engines.

---

## Overview

Fincept Terminal's derivatives module provides tools for valuation and portfolio risk management. The architecture leverages a C++20/Qt6 frontend for high-performance visualization and a Python-based analytics core for complex numerical computation.

**Core Capabilities:**
- **Options Pricing**: Implementation of Black-Scholes, binomial trees, and Monte Carlo simulations.
- **Greeks Calculation**: Real-time Delta, Gamma, Theta, Vega, and Rho calculation using analytical and numerical methods [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:72-75]().
- **Surface Analytics**: 35 specialized surfaces including Implied Volatility, Heston Model, SABR, and Yield Curves [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:140-180]().
- **FnO Analytics**: Option chain analysis, OI buildup, and strategy payoff charts.

**Sources:** [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:105-111](), [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:140-180]()

---

## System Architecture

The derivatives and risk system bridges the gap between high-level user requests and low-level numerical engines.

### Analytics Data Flow

```mermaid
graph TD
    subgraph "UI_Layer_Qt6" [UI Layer - Qt6]
        DS["DerivativesScreen"]
        SAS["SurfaceAnalyticsScreen"]
        QLS["QuantLibScreen"]
    end

    subgraph "Service_Layer" [Service Layer]
        MD_SVC["MarketDataService"]
        CM_SVC["ChatModeService"]
        PC_SVC["PythonCliService"]
    end

    subgraph "Execution_Layer" [Execution Layer]
        PR["PythonRunner"]
        PW["PythonWorker"]
        TTB["TerminalToolBridge"]
    end

    subgraph "Numerical_Engines_Python" [Numerical Engines - Python]
        YF_PY["yfinance_data.py"]
        QL_PY["quantlib_engine.py"]
    end

    DS --> PC_SVC
    SAS --> MD_SVC
    QLS --> PC_SVC
    MD_SVC --> PW
    PC_SVC --> PR
    TTB --> CM_SVC
    PW --> YF_PY
    PR --> QL_PY
```

**Sources:** [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:6-7](), [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:4-6](), [fincept-qt/src/services/markets/MarketDataService.cpp:4-11]()

---

## Derivatives Screen & Options Pricing

The `DerivativesScreen` provides a dedicated interface for option valuation and Greek sensitivity analysis.

### Implementation Details
- **Styling**: The screen uses a comprehensive stylesheet `kScreenStyle` defined in `DerivativesScreen.cpp` [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:26-86](), leveraging the Obsidian theme tokens like `colors::AMBER()` for primary actions and `colors::CYAN()` for results [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:89-99]().
- **Instrument Support**: Supports various derivative types via an instrument selector bar [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:123-124]().
- **Computation**: Pricing and Greeks are calculated by dispatching requests to `PythonCliService` [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:6-7](), which executes the relevant Python-based quantitative libraries.

**Sources:** [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:26-101](), [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:114-136]()

---

## Surface Analytics & Visualizations

The `SurfaceAnalyticsScreen` utilizes the `SurfaceTableWidget` to render complex financial surfaces. It supports 35 distinct surface types across different asset classes.

### Surface Rendering Implementation
The `SurfaceTableWidget` implements a high-performance heatmap grid using `QTableWidget`. It employs custom color lerping to visualize data intensity.

- **Heatmap Color Logic**: The `heat_color` function [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:58-91]() uses "Obsidian" brand colors. It supports both sequential (Amber) and diverging (Red-to-Green) color scales [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:64-90]().
- **Volatility Surfaces**: The `show_vol` function [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:140-159]() processes `VolatilitySurfaceData`, mapping expirations (rows) and strikes (columns) to a 2D matrix.
- **Greeks Surfaces**: The `show_greeks` function [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:161-180]() handles `GreeksSurfaceData`, specifically toggling diverging heatmaps for Theta (which is typically negative) [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:170-170]().

**Sources:** [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:21-46](), [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:58-91](), [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:140-180]()

---

## Market Data & Instrument Parsing

Derivatives analytics rely on precise instrument definitions and real-time market data.

### Data Integration Flow

```mermaid
graph LR
    subgraph "Broker_Data" [Broker Data]
        GIP["GrowwInstrumentParser"]
    end

    subgraph "Normalizers" [Normalizers]
        IN["InstrumentNormalize"]
    end

    subgraph "Market_Services" [Market Services]
        MDS["MarketDataService"]
    end

    subgraph "Analytics_UI" [Analytics UI]
        DS["DerivativesScreen"]
    end

    GIP --> IN
    IN --> MDS
    MDS --> DS
```

- **Instrument Normalization**: The `GrowwInstrumentParser` [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp:134-186]() normalizes broker-specific symbols into the canonical Fincept format (e.g., `NIFTY28APR26FUT`) [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp:99-103]().
- **Batch Processing**: `MarketDataService` optimizes data fetching by bundling quote, sparkline, and history requests into a single `batch_all` invocation to `PythonWorker` [fincept-qt/src/services/markets/MarketDataService.cpp:48-81](). This reduces overhead and avoids rate-limiting from upstream providers like yfinance [fincept-qt/src/services/markets/MarketDataService.cpp:39-46]().

**Sources:** [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp:1-12](), [fincept-qt/src/services/markets/MarketDataService.cpp:48-117]()

---

## AI-Powered Risk Interrogation

The `ChatModeScreen` and `TerminalToolBridge` allow users to perform natural language interrogation of derivatives and risk data.

### Tool Bridge Mechanism
The `TerminalToolBridge` [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:1-12]() acts as the glue between AI Agents and local analytics tools.

1. **Registration**: It registers analytics tools via `ChatModeService` while filtering out UI-only categories like "navigation" or "settings" [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:16-16](), [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:43-97]().
2. **Polling**: It polls `ChatModeService` for pending calls from the AI [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:101-124]().
3. **Execution**: Tool calls (e.g., pricing a complex option structure) are executed asynchronously via `McpProvider::call_tool_async` [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:128-171]().

**Sources:** [fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp:34-42](), [fincept-qt/src/screens/chat_mode/ChatModeService.cpp:162-178](), [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:101-171]()

---

## Technical Implementation Details

### UI Styling & Theme
All derivatives screens follow the "Obsidian" design system, utilizing the `fincept::ui::colors` namespace for consistent dark-mode styling.

- **Surface Table Styling**: Custom CSS is applied to `QTableWidget` to ensure high-contrast readability of financial data [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp:21-46]().
- **Derivatives UI**: Uses `colors::BG_BASE()` for backgrounds and `colors::BORDER_DIM()` for panel separation [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp:87-95]().

### Real-time Streaming
The `ChatModeService` handles real-time streaming of analytics results using Server-Sent Events (SSE). It manages session-based interactions for complex multi-step risk assessments, including handling credit limits for proprietary analytics [fincept-qt/src/screens/chat_mode/ChatModeService.cpp:80-85]().

**Sources:** [fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp:63-74](), [fincept-qt/src/screens/chat_mode/ChatModeService.cpp:58-127]()

---

# Page: AI Agents & Investor Personas

# AI Agents & Investor Personas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ALPHA_ARENA.md](docs/ALPHA_ARENA.md)
- [fincept-qt/scripts/agents/finagent_core/agent_factory.py](fincept-qt/scripts/agents/finagent_core/agent_factory.py)
- [fincept-qt/scripts/agents/finagent_core/core_agent.py](fincept-qt/scripts/agents/finagent_core/core_agent.py)
- [fincept-qt/scripts/agents/finagent_core/main.py](fincept-qt/scripts/agents/finagent_core/main.py)
- [fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py](fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py)
- [fincept-qt/scripts/agents/finagent_core/persona_registry.py](fincept-qt/scripts/agents/finagent_core/persona_registry.py)
- [fincept-qt/scripts/agents/finagent_core/persona_runtime.py](fincept-qt/scripts/agents/finagent_core/persona_runtime.py)
- [fincept-qt/scripts/agents/finagent_core/registries/models_registry.py](fincept-qt/scripts/agents/finagent_core/registries/models_registry.py)
- [fincept-qt/scripts/agents/finagent_core/resources.py](fincept-qt/scripts/agents/finagent_core/resources.py)
- [fincept-qt/scripts/agents/finagent_core/tests/__init__.py](fincept-qt/scripts/agents/finagent_core/tests/__init__.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py](fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_persona_registry.py](fincept-qt/scripts/agents/finagent_core/tests/test_persona_registry.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_persona_runtime.py](fincept-qt/scripts/agents/finagent_core/tests/test_persona_runtime.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_resources.py](fincept-qt/scripts/agents/finagent_core/tests/test_resources.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py](fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py)
- [fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py](fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py)
- [fincept-qt/scripts/optimize_portfolio_weights.py](fincept-qt/scripts/optimize_portfolio_weights.py)
- [fincept-qt/src/algo_engine/BacktestEngine.cpp](fincept-qt/src/algo_engine/BacktestEngine.cpp)
- [fincept-qt/src/app/TerminalShell.h](fincept-qt/src/app/TerminalShell.h)

</details>



This document details the AI Agent system in Fincept Terminal, powered by the `finagent_core` framework built on Agno. The system simulates 37+ legendary investors and hedge fund strategies, embodying the investment philosophies of renowned figures like Warren Buffett, Ray Dalio, and Benjamin Graham.

For agent configuration and management, see [5.6 Agent Configuration & Management](). For workflow automation with agents, see [5.7 Workflow Builder & Node Editor]().

## System Architecture

The AI agent system is built on a modular architecture that separates agent definition, stateful runtime management, and C++/Python execution bridging.

### finagent_core Framework
The core logic resides in the `finagent_core` Python package. It provides a unified entry point for all agent operations, including solo execution, multi-agent teams, and structured output validation [fincept-qt/scripts/agents/finagent_core/core_agent.py:1-7]().

**Core Components:**
*   **CoreAgent**: The central facade class that manages the execution of solo agents, teams, and workflows. It integrates memory, tools, and reasoning strategies [fincept-qt/scripts/agents/finagent_core/core_agent.py:16-35]().
*   **PersonaRegistry**: An LRU cache that manages `PersonaRuntime` instances, ensuring state isolation and resource management across different user sessions [fincept-qt/scripts/agents/finagent_core/persona_registry.py:2-12]().
*   **PersonaRuntime**: Encapsulates the live state for a specific (user, agent) pair, including its Agno agent, SQLite-backed memory, and knowledge bases [fincept-qt/scripts/agents/finagent_core/persona_runtime.py:104-121]().

### C++ to Python Bridging
The terminal communicates with the agent framework by dispatching JSON payloads to `main.py`. This entry point handles action routing to the `CoreAgent` [fincept-qt/scripts/agents/finagent_core/main.py:138-161]().

**Execution Flow Diagram**
```mermaid
graph TD
    subgraph "C++ Space (Qt6)"
        AS["AgentService::run_agent_streaming()"]
        PR["PythonRunner::run()"]
    end

    subgraph "Python Space (venv-numpy2)"
        Main["finagent_core/main.py"]
        CA["CoreAgent::run()"]
        Registry["PersonaRegistry"]
        Runtime["PersonaRuntime"]
        Agno["agno.agent.Agent"]
    end

    AS -->|build_payload| PR
    PR -->|QProcess + stdin| Main
    Main -->|dispatch action| CA
    CA -->|get_or_create| Registry
    Registry -->|build| Runtime
    Runtime -->|wraps| Agno
    Agno -->|streaming output| Main
    Main -->|TOKEN: prefix| AS
```
**Sources:** [fincept-qt/scripts/agents/finagent_core/main.py:138-161](), [fincept-qt/scripts/agents/finagent_core/core_agent.py:64-116](), [fincept-qt/scripts/agents/finagent_core/persona_registry.py:45-70]()

## Persona Isolation & State Management

The system enforces strict isolation between different investor personas and users using the `PersonaRegistry`.

### PersonaRegistry Isolation
Each persona is keyed by a `(user_id, agent_id)` tuple [fincept-qt/scripts/agents/finagent_core/persona_registry.py:50-51](). This ensures that Warren Buffett's memory for User A is completely isolated from his memory for User B.

*   **LRU Cache**: The registry maintains a default capacity of 8 active runtimes (tunable via `FINAGENT_RUNTIME_CACHE_SIZE`) [fincept-qt/scripts/agents/finagent_core/persona_registry.py:29-42]().
*   **Eviction**: When the capacity is reached, the least-recently-used runtime is evicted and its `close()` method is called to release resources [fincept-qt/scripts/agents/finagent_core/persona_registry.py:63-70]().
*   **Persistence**: Each runtime maintains its own SQLite databases for session storage and agentic memory [fincept-qt/scripts/agents/finagent_core/persona_runtime.py:141-172]().

### File-Based Persistence
Runtimes are stored in a hierarchical directory structure under `FINAGENT_DATA_DIR` [fincept-qt/scripts/agents/finagent_core/resources.py:28-44](). Paths are derived using a sanitized version of the user and agent IDs [fincept-qt/scripts/agents/finagent_core/resources.py:18-25]().

| Database | Purpose | File Path Function |
| :--- | :--- | :--- |
| **Memory DB** | Long-term memory storage | `resources.memory_db(u, a)` [fincept-qt/scripts/agents/finagent_core/resources.py:66-68]() |
| **Sessions DB** | Persistent chat/session history | `resources.sessions_db(u, a)` [fincept-qt/scripts/agents/finagent_core/resources.py:61-63]() |
| **Knowledge** | Vector store for RAG | `resources.knowledge_dir(u, a)` [fincept-qt/scripts/agents/finagent_core/resources.py:71-73]() |
| **Agentic Memory** | Self-improving agent memory | `resources.agentic_memory_db(u, a)` [fincept-qt/scripts/agents/finagent_core/resources.py:76-78]() |

**Sources:** [fincept-qt/scripts/agents/finagent_core/persona_runtime.py:133-172](), [fincept-qt/scripts/agents/finagent_core/resources.py:47-78](), [fincept-qt/scripts/agents/finagent_core/persona_registry.py:26-70]()

## LLM Provider Support

Fincept Terminal supports 40+ LLM providers. Configurations are normalized in the `main.py` entry point to ensure that provider-specific parameters (like `base_url` for Anthropic-compatible endpoints) are correctly handled [fincept-qt/scripts/agents/finagent_core/main.py:198-201]().

### LLM Normalization
The `main.py` script injects the `active_llm` configuration from the C++ side into the agent's model configuration [fincept-qt/scripts/agents/finagent_core/main.py:192-200]().

| Provider | Model Config Keys | Implementation |
| :--- | :--- | :--- |
| OpenAI | `provider`, `model_id`, `api_key` | `CoreAgent._create_model` |
| Anthropic | `provider`, `model_id`, `api_key`, `base_url` | `main.py` normalization |
| Ollama | `provider`, `model_id`, `base_url` | Local inference |

**Sources:** [fincept-qt/scripts/agents/finagent_core/main.py:192-201](), [fincept-qt/scripts/agents/finagent_core/core_agent.py:78-85]()

## Streaming Protocol

To provide a responsive UI, the system uses a line-based streaming protocol between the Python subprocess and the C++ UI.

### Token Prefixes
The `main.py` script strips emojis and flushes tokens immediately using specific prefixes to signal different types of content [fincept-qt/scripts/agents/finagent_core/main.py:56-61]().

| Prefix | Description | Function |
| :--- | :--- | :--- |
| `THINKING:` | Model internal reasoning (Chain of Thought) | `stream_print("THINKING", ...)` |
| `TOKEN:` | Incremental response content | `stream_print("TOKEN", ...)` |
| `TOOL:` | Tool execution call details | `stream_print("TOOL", ...)` |
| `DONE:` | Final JSON result including metadata | `stream_print("DONE", ...)` |

**Sources:** [fincept-qt/scripts/agents/finagent_core/main.py:56-61](), [fincept-qt/scripts/agents/finagent_core/main.py:157-160]()

## Multi-Agent Teams & Workflows

The framework allows complex multi-agent interactions while maintaining individual persona isolation.

### Team Execution
`CoreAgent.run_team` resolves multiple Agno agents via the `PersonaRegistry`. This ensures that a team member (e.g., "Buffett") reuses the same state and memory as a solo instance of that persona [fincept-qt/scripts/agents/finagent_core/core_agent.py:125-138]().

**Team Resolution Logic:**
1.  Iterate through `team_config["agents"]` [fincept-qt/scripts/agents/finagent_core/core_agent.py:128-129]().
2.  Call `_agno_for(member_config)` which consults the `PersonaRegistry` [fincept-qt/scripts/agents/finagent_core/core_agent.py:155-174]().
3.  Instantiate `TeamModule` with the resolved agent list [fincept-qt/scripts/agents/finagent_core/core_agent.py:137-138]().

### Workflow Execution
Workflows allow for sequential multi-step analysis pipelines. Each step with an `agent_config` is automatically resolved to a registry-backed agent [fincept-qt/scripts/agents/finagent_core/core_agent.py:140-153]().

**Sources:** [fincept-qt/scripts/agents/finagent_core/core_agent.py:118-174](), [fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py:17-43]()

---

# Page: Agent Configuration & Management

# Agent Configuration & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/agents/finagent_core/modules/memory_module.py](fincept-qt/scripts/agents/finagent_core/modules/memory_module.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_agentic_memory_isolation.py](fincept-qt/scripts/agents/finagent_core/tests/test_agentic_memory_isolation.py)
- [fincept-qt/src/core/config/AppPaths.cpp](fincept-qt/src/core/config/AppPaths.cpp)
- [fincept-qt/src/python/PythonSetupManager.h](fincept-qt/src/python/PythonSetupManager.h)
- [fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp](fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp)
- [fincept-qt/src/screens/agent_config/AgentConfigScreen.h](fincept-qt/src/screens/agent_config/AgentConfigScreen.h)
- [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp](fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp)
- [fincept-qt/src/screens/algo_trading/ScannerPanel.cpp](fincept-qt/src/screens/algo_trading/ScannerPanel.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderBook.cpp](fincept-qt/src/screens/crypto_trading/CryptoOrderBook.cpp)
- [fincept-qt/src/screens/equity_research/EquityTechnicalsTab.cpp](fincept-qt/src/screens/equity_research/EquityTechnicalsTab.cpp)
- [fincept-qt/src/screens/maritime/MaritimeScreen.cpp](fincept-qt/src/screens/maritime/MaritimeScreen.cpp)
- [fincept-qt/src/screens/node_editor/canvas/NodeScene.cpp](fincept-qt/src/screens/node_editor/canvas/NodeScene.cpp)
- [fincept-qt/src/screens/notes/NotesScreen.cpp](fincept-qt/src/screens/notes/NotesScreen.cpp)
- [fincept-qt/src/services/agents/AgentService.cpp](fincept-qt/src/services/agents/AgentService.cpp)
- [fincept-qt/src/services/agents/AgentService.h](fincept-qt/src/services/agents/AgentService.h)

</details>



## Purpose and Scope

This document covers the technical architecture for configuring and managing AI agents in Fincept Terminal. It details the `AgentConfigScreen`, `CreateAgentPanel`, agent discovery, multi-query routing, and the underlying persistence layer. The system integrates a native C++ Qt6 frontend with a Python-based `finagent_core` backend built on the Agno framework, featuring SQLite-backed agentic memory and multi-agent execution planning.

---

## Agent Configuration Architecture

### Screen & Panel Hierarchy

The Agent configuration UI is managed by the `AgentConfigScreen`, which serves as a container for several specialized panels. It uses a lazy-loading strategy to instantiate panels only when navigated to via `ensure_panel_built()`, minimizing startup overhead.

```mermaid
graph TD
    subgraph "UI Layer (C++/Qt6)"
        ACS["AgentConfigScreen<br/>(QStackedWidget)"]
        ANB["AgentNavBar<br/>(View Selection)"]
        
        CAP["CreateAgentPanel<br/>(Agent Definition)"]
        AVP["AgentsViewPanel<br/>(Discovery)"]
        TVP["TeamsViewPanel<br/>(Collaboration)"]
        PVP["PlannerViewPanel<br/>(ExecutionPlanner)"]
        ACP["AgentChatPanel<br/>(SuperAgent Interface)"]
        ATP["AgenticTasksPanel<br/>(ResumableTaskRunner)"]
    end

    subgraph "Service Layer"
        ASVC["AgentService<br/>(Singleton)"]
        LLMSVC["LlmService"]
        MCPSVC["McpService"]
    end

    subgraph "Persistence (SQLite)"
        LLMRepo["LlmProfileRepository"]
        McpRepo["McpServerRepository"]
        AgentMem["agentic_memory.db"]
    end

    ANB -->|set_view| ACS
    ACS -->|Lazy Load| CAP
    ACS -->|Lazy Load| PVP
    ACS -->|Lazy Load| ATP
    
    CAP -->|Save/Load| ASVC
    CAP -->|Fetch Profiles| LLMSVC
    CAP -->|Fetch Tools| MCPSVC
    
    ASVC -->|PythonRunner| AgentCore["finagent_core/main.py"]
    LLMSVC --> LLMRepo
    MCPSVC --> McpRepo
```

**Sources:**
- [fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp:87-95]()
- [fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp:159-166]()
- [fincept-qt/src/services/agents/AgentService.cpp:42-45]()

---

## Agent Creation & Definition

### CreateAgentPanel Implementation

The `CreateAgentPanel` provides a triple-pane interface for defining agents: a left sidebar for saved agents, a central configuration form, and a right-side testing panel. It leverages `AgentService` to persist configurations and test agent logic via the streaming protocol.

| Section | UI Component | Responsibility |
| :--- | :--- | :--- |
| **Saved Agents** | `QListWidget` | Listing, importing, and exporting agent JSON definitions via `AgentConfigRepository`. |
| **Config Form** | `QScrollArea` | Defining identity (Role, Goal), LLM profiles, and Tool selection. |
| **Test Panel** | `AgentChatPanel` | Real-time verification using `run_agent_streaming` and `agent_stream_token` signals. |

**Key Functions:**
- `save_agent()`: Serializes the form into an `AgentConfig` struct and persists it via `AgentService::save_config`. [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:62-62]()
- `setup_connections()`: Handles feature toggles for knowledge, guardrails, and memory sub-panels. [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:64-70]()
- `load_profile_combo()`: Synchronizes available LLM profiles from `LlmProfileRepository`. [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:71-75]()
- `run_test()`: Invokes the agent in a sandbox using the current form configuration. [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:104-121]()

**Sources:**
- [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:40-56]()
- [fincept-qt/src/services/agents/AgentService.h:132-134]()

---

## Agentic Memory & Persistence

### SQLite-Backed Memory Isolation

Fincept Terminal implements a sophisticated memory system via the `MemoryModule` and `AgenticMemoryModule`. Memory is strictly isolated by `user_id` and `agent_id` to prevent cross-persona data leakage, even when sharing a physical database file.

```mermaid
graph LR
    subgraph "Memory Filesystem Structure"
        BaseDir["FINAGENT_DATA_DIR"]
        UserDir["/users/{user_id}"]
        PersonaDir["/personas/{agent_id}"]
        
        SDB["sessions.db<br/>(History)"]
        MDB["memory.db<br/>(Long-term)"]
        AMDB["agentic_memory.db<br/>(Agentic Context)"]
    end

    subgraph "Python Entities"
        MM["MemoryModule"]
        AMM["AgenticMemoryModule"]
    end

    MM -->|Connects| SDB
    MM -->|Connects| MDB
    AMM -->|Isolated Access| AMDB
    
    AMDB --- SQL["SELECT * FROM memories WHERE agent_id = ?"]
```

**Implementation Details:**
- **Isolation Logic:** The `AgenticMemoryModule` enforces `agent_id` scoping in every `store` and `recall` operation. [fincept-qt/scripts/agents/finagent_core/tests/test_agentic_memory_isolation.py:52-75]()
- **Optimization:** Supports `summarize`, `sliding_window`, and `token_limit` strategies via `MemoryOptimizationStrategyFactory`. [fincept-qt/scripts/agents/finagent_core/modules/memory_module.py:34-40]()
- **Agno Integration:** Wraps `agno.memory.MemoryManager` and `agno.memory.UserMemory` for persistent user preferences. [fincept-qt/scripts/agents/finagent_core/modules/memory_module.py:76-93]()

**Sources:**
- [fincept-qt/scripts/agents/finagent_core/modules/memory_module.py:24-40]()
- [fincept-qt/scripts/agents/finagent_core/modules/memory_module.py:210-223]()

---

## Execution Planning & Resumable Tasks

### SuperAgent & ResumableTaskRunner

Complex financial queries are handled by the `ExecutionPlanner` and `ResumableTaskRunner`. This system allows for long-running agentic workflows that can survive application crashes or restarts.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **SuperAgent** | Orchestrates sub-agents and tool routing. | `AgentService::route_query` |
| **ExecutionPlanner** | Decomposes goals into a task dependency graph. | `AgentService::create_plan` |
| **Task Runner** | Manages stateful execution and HITL (Human-In-The-Loop). | `AgentService::start_task` |

**Data Flow:**
1. **Initiation:** User triggers a task via `AgentChatPanel` or `AgenticTasksPanel`.
2. **Persistence:** The task is registered in the `agent_tasks` SQLite table. [fincept-qt/src/services/agents/AgentService.h:64-65]()
3. **Execution:** `AgentService` spawns a streaming Python subprocess running an `AgenticRunner`. [fincept-qt/src/services/agents/AgentService.h:61-63]()
4. **Events:** Per-step events (thinking, tool calls, results) are published to DataHub topic `task:event:<task_id>`. [fincept-qt/src/services/agents/AgentService.h:63-64]()
5. **Resumption:** If interrupted, `AgentService::resume_task` reloads the state from the database and continues from the last successful checkpoint. [fincept-qt/src/services/agents/AgentService.h:72-72]()

**Sources:**
- [fincept-qt/src/services/agents/AgentService.h:60-79]()
- [fincept-qt/src/services/agents/AgentService.h:101-105]()

---

## Guardrails & Security

### Terminal MCP Bridge & Auth

To protect the local system from malicious or accidental agent actions, Fincept implements a gated bridge for internal tool access.

1. **TerminalMcpBridge:** Exposes internal C++ functions (trading, file system) to the Python subprocess via a local HTTP bridge. [fincept-qt/src/services/agents/AgentService.cpp:53-55]()
2. **Auth Checker:** A process-wide gate that distinguishes between user-initiated chat calls and agent-originated calls. [fincept-qt/src/services/agents/AgentService.cpp:61-71]()
3. **Destructive Action Gate:** Agents are prohibited from executing "destructive" actions (e.g., placing a real trade) unless specifically allowed in the agent configuration, as they cannot interactively handle confirmation modals. [fincept-qt/src/services/agents/AgentService.cpp:75-78]()
4. **Credential Injection:** `AgentService::build_api_keys()` retrieves keys from `SecureStorage` and maps them to the environment variables expected by Python (e.g., `ANTHROPIC_API_KEY`). [fincept-qt/src/services/agents/AgentService.cpp:121-138]()

**Sources:**
- [fincept-qt/src/services/agents/AgentService.cpp:47-79]()
- [fincept-qt/src/services/agents/AgentService.cpp:141-167]()

---

# Page: Workflow Builder & Node Editor

# Workflow Builder & Node Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/fred_data.py](fincept-qt/scripts/fred_data.py)
- [fincept-qt/scripts/fred_economic_data.py](fincept-qt/scripts/fred_economic_data.py)
- [fincept-qt/src/screens/economics/panels/EconomicsPresets.h](fincept-qt/src/screens/economics/panels/EconomicsPresets.h)
- [fincept-qt/src/screens/economics/panels/FredPanel.cpp](fincept-qt/src/screens/economics/panels/FredPanel.cpp)
- [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp](fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp)
- [fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp](fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp)
- [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp](fincept-qt/src/screens/polymarket/PolymarketScreen.cpp)
- [fincept-qt/src/services/economics/EconomicsService.cpp](fincept-qt/src/services/economics/EconomicsService.cpp)
- [fincept-qt/src/services/workflow/NodeRegistry.cpp](fincept-qt/src/services/workflow/NodeRegistry.cpp)
- [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp](fincept-qt/src/services/workflow/nodes/AgentNodes.cpp)
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp](fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp)
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.h](fincept-qt/src/services/workflow/nodes/DataSourceNodes.h)
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp](fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp)
- [images/FinceptBanner.png](images/FinceptBanner.png)

</details>



## Purpose and Scope

The Workflow Builder and Node Editor provide a visual orchestration layer for the Fincept Terminal, enabling users to construct complex financial analysis pipelines without writing code. Built on a Qt-native visual canvas, the system integrates market data fetching, economic indicators, AI agents, and MCP (Model Context Protocol) tools into a unified execution graph. This document details the C++ implementation of the node registry, the execution model, and the integration with Python-based data services and AI personas.

---

## Architecture Overview

The system is centered around the `NodeEditorScreen` (accessible via the Tools menu), which manages a `NodeScene` canvas. Workflows are directed acyclic graphs (DAGs) where nodes represent discrete units of work and edges represent the flow of JSON data.

### System Data Flow

```mermaid
graph TB
    subgraph "UI Layer (Qt6)"
        NodeEditorScreen["NodeEditorScreen"]
        NodeScene["NodeScene (QGraphicsScene)"]
        NodeItem["NodeItem (QGraphicsItem)"]
        PropertyPanel["PropertyPanel (Parameters)"]
        ParameterWidgetFactory["ParameterWidgetFactory"]
    end

    subgraph "Application Layer"
        WorkflowEngine["WorkflowEngine"]
        NodeRegistry["NodeRegistry (Singleton)"]
        TaskRunner["QtConcurrent::run()"]
    end

    subgraph "Service Layer (C++/Python)"
        MarketDataNodes["MarketDataNodes.cpp"]
        AgentNodes["AgentNodes.cpp"]
        DataSourceNodes["DataSourceNodes.cpp"]
        PythonRunner["PythonRunner.cpp"]
        AgentService["AgentService.cpp"]
    end

    subgraph "External Runtimes"
        Venv1["venv-numpy1 (Analytics)"]
        Venv2["venv-numpy2 (Agents/LLMs)"]
    end

    NodeEditorScreen --> NodeScene
    NodeScene --> NodeItem
    NodeItem --> PropertyPanel
    PropertyPanel --> ParameterWidgetFactory
    
    NodeEditorScreen --> WorkflowEngine
    WorkflowEngine --> NodeRegistry
    WorkflowEngine --> TaskRunner
    
    TaskRunner --> MarketDataNodes
    TaskRunner --> AgentNodes
    TaskRunner --> DataSourceNodes
    
    MarketDataNodes --> PythonRunner
    AgentNodes --> AgentService
    DataSourceNodes --> PythonRunner
    
    PythonRunner --> Venv1
    AgentService --> Venv2
```

**Sources:**
- [fincept-qt/src/services/workflow/NodeRegistry.h]()
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:49-51]()
- [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:33-46]()
- [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp:35-37]()

---

## Node Registry & Types

All nodes must be registered with the `NodeRegistry`. A node definition includes its metadata, input/output port configuration, parameters for the UI, and an `execute` lambda function.

### Registered Market Data Nodes
The `MarketDataNodes.cpp` file registers several core nodes that interface with `yfinance_data.py` via the `PythonRunner`.

| Type ID | Display Name | Parameters | Python Script |
| :--- | :--- | :--- | :--- |
| `market.get_quote` | Get Quote | Symbol, Source | `yfinance_data.py quote` |
| `market.get_historical` | Historical Data | Symbol, Period, Interval | `yfinance_data.py historical_period` |
| `market.get_stats` | Ticker Stats | Symbol | `yfinance_data.py info` |
| `market.get_depth` | Market Depth | Symbol, Depth | `yfinance_data.py quote` (bid/ask) |

**Sources:**
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:50-71]()
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:73-97]()
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:137-156]()

### Dynamic Data Source Nodes
The system dynamically generates node types based on the `ConnectorRegistry`. This allows any defined data connector (e.g., Yahoo Finance, Alpha Vantage) to appear as a first-class node in the editor.

**Key Implementation Details:**
- **Dynamic Registration:** `register_datasource_nodes` iterates through all registered connectors and creates a `NodeTypeDef` for each. [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:26-31]()
- **Parameter Mapping:** Connector fields (Number, Checkbox, Select, File) are mapped to workflow `ParamDef` types (number, boolean, select, file_managed). [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:55-75]()
- **Script Resolution:** The node automatically resolves the associated Python script (e.g., `yfinance_data.py` for `yahoo-finance`) by checking the scripts directory for naming conventions. [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:121-138]()

**Sources:**
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:79-112]()
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:140-153]()

---

## AI Agent Nodes
The `AgentNodes.cpp` registers a unified "AI Agent" node that bridges the visual workflow to the `AgentService`.

```mermaid
graph LR
    Input["Context Input<br/>(Upstream JSON)"]
    subgraph "AgentNode::execute"
        LoadCfg["AgentConfigRepository::get(agent_id)"]
        ResolveLLM["LlmService::resolve_profile()"]
        BuildQuery["Context + Instructions"]
        RunAgent["AgentService::run_agent()"]
    end
    Output["Response Output<br/>(JSON/Markdown)"]

    Input --> LoadCfg
    LoadCfg --> ResolveLLM
    ResolveLLM --> BuildQuery
    BuildQuery --> RunAgent
    RunAgent --> Output
```

**Key Implementation Details:**
- **Dynamic Parameters:** The node parameters (`agent_id`, `llm_profile_id`) are populated by querying `AgentConfigRepository` and `LlmProfileRepository` at render time. [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:58-67]()
- **Async Execution:** The node uses a one-shot `QObject` connection to bridge the async `AgentService::agent_result` signal back to the workflow callback. [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:42-44]()
- **Context Injection:** Upstream data is serialized to a string using `json_to_context` and prepended to the agent's prompt. [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:18-31]()

**Sources:**
- [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:79-150]()
- [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:180-210]()

---

## Economic Data Integration

Economic workflows leverage the `EconomicsService` and a shared set of presets defined in `EconomicsPresets.h`.

### Fred Economic Data Node
This node allows users to fetch macro indicators (GDP, CPI, Unemployment) directly into a workflow. It uses the `fred_data.py` script.

**Sources:**
- [fincept-qt/src/screens/economics/panels/EconomicsPresets.h:18-40]()
- [fincept-qt/src/services/economics/EconomicsService.cpp:35-61]()
- [fincept-qt/scripts/fred_data.py:67-122]()

### Data Flow for Economics Nodes:
1. **Request:** The node's `execute` lambda calls `EconomicsService::execute`. [fincept-qt/src/services/economics/EconomicsService.cpp:35-42]()
2. **Cache Check:** The service checks `CacheManager` for existing data using a key generated from the script and arguments. [fincept-qt/src/services/economics/EconomicsService.cpp:43-56]()
3. **Execution:** If not cached, `PythonRunner` executes the script in the background. [fincept-qt/src/services/economics/EconomicsService.cpp:64-78]()
4. **Publishing:** Results are published to the DataHub under the `econ:*` topic family. [fincept-qt/src/services/economics/EconomicsService.cpp:123-127]()

---

## UI Components & Parameter Handling

The property panel for nodes is built dynamically using the `ParameterWidgetFactory`. This factory translates `ParamDef` definitions into Qt widgets.

### Parameter Widgets
The system supports several specialized parameter types for financial workflows:
- **`datasource_connection_select`**: A dropdown that queries `DataSourceRepository` to list saved API credentials. [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp:141-146]()
- **`agent_select`**: Lists available AI agents from the `AgentConfigRepository`. [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:61]()
- **`file_managed`**: Integrates with the `FileManagerService` to allow nodes to ingest local spreadsheets or JSON files. [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp:141-143]()
- **`code` / `json`**: Multi-line editors for custom logic or complex configurations. [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp:109-111]()

**Sources:**
- [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp:35-140]()
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:35-43]()

---

## Execution Model & Data Handling

The workflow engine executes nodes based on their topological order. Data is passed between nodes as `QJsonValue` objects.

### Python Integration Helper
A common pattern in workflow nodes is the `run_python_json` helper, which standardizes script execution and error handling.

```cpp
void run_python_json(const QString& script, const QStringList& args,
                     std::function<void(bool, QJsonValue, QString)> cb) {
    PythonRunner::instance().run(script, args, [cb](const PythonResult& res) {
        if (!res.success) {
            cb(false, {}, res.error); // Handle process-level error
            return;
        }
        QString json_str = extract_json(res.output).trimmed();
        auto doc = QJsonDocument::fromJson(json_str.toUtf8());
        // Validate JSON and handle Python-level application errors...
        cb(true, doc.isObject() ? QJsonValue(doc.object()) : QJsonValue(doc.array()), {});
    });
}
```

**Sources:**
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:18-45]()
- [fincept-qt/src/services/economics/EconomicsService.cpp:80-104]()

### Error Code Handling
The system supports structured error reporting. Scripts like `fred_data.py` return an `error_code` (e.g., `MISSING_API_KEY`, `RATE_LIMITED`), which the UI panels and workflow nodes use to provide specific troubleshooting advice.

**Sources:**
- [fincept-qt/scripts/fred_data.py:29-56]()
- [fincept-qt/src/screens/economics/panels/FredPanel.cpp:82-102]()

---

## Workflow Automation Pipelines

Workflows are primarily used for cross-domain automation. Examples include:

1.  **Macro-to-Equity Pipeline:**
    *   **Node 1:** `market.get_historical` (Fetch S&P 500 OHLCV).
    *   **Node 2:** `econ.fred_series` (Fetch 10-Year Treasury Yield).
    *   **Node 3:** `agent.run` (Persona: "Ray Dalio" - Analyze the correlation and suggest allocation).

2.  **Earnings Analysis Pipeline:**
    *   **Node 1:** `market.get_stats` (Fetch AAPL market cap and P/E).
    *   **Node 2:** `mcp.tool_call` (Fetch latest SEC filings via MCP tool).
    *   **Node 3:** `agent.run` (Persona: "Warren Buffett" - Evaluate moat and intrinsic value).

**Sources:**
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:73-97]()
- [fincept-qt/src/services/workflow/nodes/AgentNodes.cpp:46-78]()
- [fincept-qt/src/screens/economics/panels/EconomicsPresets.h:21-38]()

---

# Page: AI Quant Lab

# AI Quant Lab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/ai_quant_lab/qlib_rl.py](fincept-qt/scripts/ai_quant_lab/qlib_rl.py)
- [fincept-qt/src/core/keys/KeyConfigManager.cpp](fincept-qt/src/core/keys/KeyConfigManager.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.h](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.h)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_AIMLDisplays.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_AIMLDisplays.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CFA.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CFA.cpp)
- [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CoreDisplays.cpp](fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CoreDisplays.cpp)
- [fincept-qt/src/screens/dashboard/DashboardScreen.cpp](fincept-qt/src/screens/dashboard/DashboardScreen.cpp)
- [fincept-qt/src/screens/portfolio/PortfolioBlotter.cpp](fincept-qt/src/screens/portfolio/PortfolioBlotter.cpp)
- [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp](fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp)
- [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h](fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h)

</details>



## Purpose & Scope

The **AI Quant Lab** is the central quantitative research and machine learning hub within Fincept Terminal. It provides a unified C++20/Qt6 interface to over 18 specialized Python modules covering Reinforcement Learning (RL), High-Frequency Trading (HFT), factor discovery, and advanced statistical modeling. The system is designed for professional quants and researchers to develop, train, and backtest sophisticated alpha-seeking strategies using a mix of state-of-the-art ML frameworks (Qlib, Stable-Baselines3) and institutional-grade analytics (GS Quant, CFA-level statistics).

**Sources:** [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:12-14](), [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.h:22-24]()

---

## Technical Architecture

The AI Quant Lab follows a service-oriented architecture where a singleton C++ service dispatches requests to a pool of Python scripts.

### Execution Flow

```mermaid
graph TD
    subgraph "UI Layer (fincept::screens)"
        QMP["QuantModulePanel<br/>(Dynamic UI)"]
        AQS["AIQuantLabService<br/>(Singleton)"]
    end

    subgraph "Bridge Layer (fincept::python)"
        PR["PythonRunner::run()<br/>(Process Manager)"]
        CM["CacheManager::get()<br/>(SQLite Cache)"]
    end

    subgraph "Quant Modules (scripts/ai_quant_lab/)"
        QLIB["qlib_service.py<br/>(Models/Factors)"]
        RL["qlib_rl.py<br/>(PPO/DQN/SAC)"]
        GS["gs_quant_module.py<br/>(Risk/Greeks)"]
        RD["rd_agent_service.py<br/>(Auto-ML Research)"]
    end

    QMP -->|run_module| AQS
    AQS -->|run_python_cached| CM
    CM -->|Cache Miss| PR
    PR -->|Spawn Process| QLIB
    PR -->|Spawn Process| RL
    PR -->|Spawn Process| GS
    PR -->|Spawn Process| RD
    
    QLIB -->|JSON Output| PR
    PR -->|extract_json| AQS
    AQS -->|emit result_ready| QMP
```

**Diagram: AI Quant Lab Dispatching Architecture - Shows the flow from UI interactions to Python execution and result caching.**

**Sources:** [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:15-48](), [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp:154-159]()

### Key Components

- **AIQuantLabService**: The primary dispatcher. It maintains a `script_map_` that associates module IDs (e.g., `model_library`, `backtesting`) with their corresponding Python entry points [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:20-24]().
- **QuantModulePanel**: A dynamic UI component that builds input forms (spinboxes, combos, date pickers) based on the specific `QuantModule` metadata [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.h:25-28]().
- **PythonRunner**: Manages the lifecycle of Python processes, capturing `stdout` and `stderr` and parsing JSON results using the standardized line-protocol [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:30-47]().

---

## Core Quant Modules

The system dispatches to 18+ modules. Below are the primary categories:

### 1. Reinforcement Learning (qlib_rl)
Integrated with **Stable-Baselines3** and **Qlib RL**, this module supports training agents for order execution and portfolio management using algorithms like PPO, DQN, A2C, and SAC [fincept-qt/scripts/ai_quant_lab/qlib_rl.py:36-47]().

- **Live Training Progress**: The service captures streaming JSON events from Python to update UI progress bars and reward charts in real-time [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:127-157]().
- **Custom Environments**: Implements `TradingEnvironment` (Gymnasium-compatible) for multi-asset simulation with normalized state features [fincept-qt/scripts/ai_quant_lab/qlib_rl.py:87-120]().
- **ProgressCallback**: A Python-side callback that emits newline-delimited JSON events (`event: progress`) containing `reward_mean` and `loss` [fincept-qt/scripts/ai_quant_lab/qlib_rl.py:51-82]().

### 2. Autonomous Research (RD-Agent)
The `RD-Agent` module provides an "AI Scientist" that autonomously mines for factors and optimizes models.
- **Factor Mining**: Automatically discovers new alpha factors using genetic programming or LLM-guided search [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:91]().
- **Task Management**: Supports asynchronous task tracking with `rd_agent_get_task_status` and `rd_agent_list_tasks` [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:94-97]().

### 3. Institutional Analytics (GS Quant & CFA Quant)
- **GS Quant**: Dispatches to Goldman Sachs' `gs-quant` library for risk metrics, Greeks, and stress testing [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:34-40]().
- **CFA Quant**: Implements classic statistical tests such as stationarity (ADF/KPSS), ARIMA modeling, and trend analysis [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:78-84](). The UI provides a `QStackedWidget` to switch parameters based on the analysis type [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel_CFA.cpp:117-129]().

**Sources:** [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:29-103](), [fincept-qt/scripts/ai_quant_lab/qlib_rl.py:1-47]()

---

## Implementation Details

### Module Dispatching Logic
The `AIQuantLabService` uses `run_python_cached` to minimize redundant Python process spawns for idempotent data like model lists or factor libraries.

```cpp
void AIQuantLabService::run_python_cached(const QString& script, const QStringList& args, 
                                         const QString& module_id, const QString& command, 
                                         int ttl_sec) {
    const QString cache_key = "aiquant:" + module_id + ":" + command;
    const QVariant cached = fincept::CacheManager::instance().get(cache_key);
    if (!cached.isNull()) {
        auto doc = QJsonDocument::fromJson(cached.toString().toUtf8());
        emit result_ready(module_id, command, doc.object());
        return;
    }
    // Otherwise, execute via PythonRunner...
}
```

**Sources:** [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:50-61]()

### Dynamic UI Construction
`QuantModulePanel` utilizes a factory pattern to build complex input rows. It maps parameters to specialized Qt widgets and stores them in `QHash` containers for easy retrieval during execution [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.h:135-140]().

| UI Helper | Code Entity | Description |
|-----------|-------------|-------------|
| `make_double_spin` | `QDoubleSpinBox*` | Precise float inputs for hyperparameters [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp:55-65](). |
| `make_run_button` | `QPushButton*` | Accent-colored execution trigger [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp:67-78](). |
| `build_llm_picker` | `QComboBox*` | Connects to `LlmProfileRepository` for agent-based modules [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp:103-128](). |

**Sources:** [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.cpp:55-128](), [fincept-qt/src/screens/ai_quant_lab/QuantModulePanel.h:75-81]()

---

## Reinforcement Learning Integration

The RL module (`qlib_rl.py`) bridges the gap between raw market data and training loops.

```mermaid
graph LR
    subgraph "Python (scripts/ai_quant_lab/qlib_rl.py)"
        MD["Market Data (OHLCV)"]
        ENV["TradingEnvironment<br/>(gym.Env)"]
        SB3["Stable-Baselines3<br/>(PPO/DQN/SAC)"]
        PC["ProgressCallback<br/>(json.dumps)"]
    end

    subgraph "C++ (AIQuantLabService)"
        TP["training_progress signal"]
        TL["training_log signal"]
    end

    MD --> ENV
    ENV --> SB3
    SB3 --> PC
    PC -->|"{'event': 'progress', ...}"| TP
    PC -->|"{'event': 'log', ...}"| TL
```

**Diagram: RL Training Feedback Loop - Associating Python training events with C++ UI signals.**

**Sources:** [fincept-qt/scripts/ai_quant_lab/qlib_rl.py:51-82](), [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:127-157]()

### Feature Engineering & Data Processors
The lab includes dedicated modules for high-performance feature calculation:
- **Feature Engineering**: Supports `feature_compute` and `feature_analyze` for factor construction [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:155-156]().
- **Data Processors**: Handles normalization and rolling transforms via `dataproc_process_data` [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:173-174]().

### Rolling Retraining
To combat model drift, the `Rolling Retraining` module allows users to define schedules for automated model updates.
- `rolling_create_schedule`: Persists a retraining frequency and strategy [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:148]().
- `rolling_execute_retrain`: Triggers the training pipeline on a sliding window of recent data [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:149]().

**Sources:** [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.h:147-153](), [fincept-qt/src/services/ai_quant_lab/AIQuantLabService.cpp:89-97]()

---

# Page: Algo Trading, Backtesting & Alpha Arena

# Algo Trading, Backtesting & Alpha Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ALPHA_ARENA.md](docs/ALPHA_ARENA.md)
- [fincept-qt/CMakePresets.json](fincept-qt/CMakePresets.json)
- [fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py](fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py](fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py](fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py)
- [fincept-qt/scripts/agents/finagent_core/core_agent.py](fincept-qt/scripts/agents/finagent_core/core_agent.py)
- [fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py](fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py](fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py](fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py)
- [fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py](fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py)
- [fincept-qt/src/algo_engine/BacktestEngine.h](fincept-qt/src/algo_engine/BacktestEngine.h)
- [fincept-qt/src/algo_engine/CandleDataFetcher.cpp](fincept-qt/src/algo_engine/CandleDataFetcher.cpp)
- [fincept-qt/src/app/TerminalShell.h](fincept-qt/src/app/TerminalShell.h)
- [fincept-qt/src/screens/algo_trading/AlgoTradingScreen.cpp](fincept-qt/src/screens/algo_trading/AlgoTradingScreen.cpp)
- [fincept-qt/src/screens/algo_trading/StrategyBuilderPanel.cpp](fincept-qt/src/screens/algo_trading/StrategyBuilderPanel.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.cpp](fincept-qt/src/screens/backtesting/BacktestingScreen.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.h](fincept-qt/src/screens/backtesting/BacktestingScreen.h)
- [fincept-qt/src/services/algo_trading/AlgoTradingService.cpp](fincept-qt/src/services/algo_trading/AlgoTradingService.cpp)
- [fincept-qt/src/services/backtesting/BacktestingService.cpp](fincept-qt/src/services/backtesting/BacktestingService.cpp)
- [fincept-qt/src/services/backtesting/BacktestingTypes.h](fincept-qt/src/services/backtesting/BacktestingTypes.h)

</details>



This section documents the algorithmic trading capabilities of Fincept Terminal, including strategy construction, multi-provider backtesting, and the Alpha Arena—a unique competitive environment where multiple LLM agents engage in autonomous trading competitions.

## Algo Trading Screen

The `AlgoTradingScreen` is a multi-tab interface [src/screens/algo_trading/AlgoTradingScreen.cpp:119-121]() orchestrated by a `QStackedWidget` [src/screens/algo_trading/AlgoTradingScreen.cpp:66](). It integrates the local `AlgoEngine` [src/screens/algo_trading/AlgoTradingScreen.cpp:4]() with specialized UI panels for the strategy lifecycle.

### Strategy Builder & Scanner
The `ScannerPanel` allows users to define technical conditions for instrument filtering using a dynamic row-based UI [src/screens/algo_trading/ScannerPanel.cpp:82-155]().
*   **Indicator Selection**: Users choose from a registry of technical indicators defined in the `algo_indicators()` helper [src/screens/algo_trading/ScannerPanel.cpp:95-97]().
*   **Deployment Integration**: Strategies built in the `StrategyBuilderPanel` can be saved to the `StrategyListPanel` [src/screens/algo_trading/AlgoTradingScreen.cpp:68]().
*   **Live Monitoring**: The `DeploymentDashboard` tracks active deployments, with the `AlgoTradingScreen` polling the `AlgoEngine` every 5000ms to refresh live status [src/screens/algo_trading/AlgoTradingScreen.cpp:24-29]().

### Technical Indicators Interpretation
The platform provides context-aware interpretations for technical signals, which guide both the Strategy Builder and the AI agents.

| Indicator | Interpretation Logic |
| :--- | :--- |
| **RSI** | Identifies Deeply Oversold (<=25) to Deeply Overbought (>80) zones [src/screens/equity_research/EquityTechnicalsTab.cpp:60-74](). |
| **MACD** | Evaluates momentum based on signal line crossovers and histogram expansion [src/screens/equity_research/EquityTechnicalsTab.cpp:75-83](). |
| **ADX** | Quantifies trend strength from "No Trend" (<20) to "Very Strong" (>=50) [src/screens/equity_research/EquityTechnicalsTab.cpp:126-134](). |
| **Bollinger** | Analyzes %B for extreme conditions and Bandwidth for volatility squeezes [src/screens/equity_research/EquityTechnicalsTab.cpp:135-154](). |

**Sources**: [src/screens/algo_trading/AlgoTradingScreen.cpp:21-94](), [src/screens/algo_trading/ScannerPanel.cpp:1-175](), [src/screens/equity_research/EquityTechnicalsTab.cpp:14-195]().

---

## Backtesting & Multi-Provider Architecture

The `BacktestingScreen` provides a unified terminal for executing strategies across 6 providers: VectorBT, Backtesting.py, FastTrade, Zipline, BT, and Fincept [src/services/backtesting/BacktestingTypes.h:36-63]().

### Backtesting Service & Data Flow
The `BacktestingService` acts as the bridge between the C++ UI and the Python execution environment.

1.  **Request Construction**: The UI gathers arguments (symbols, dates, capital, etc.) via `BacktestingScreen::gather_args()` [src/screens/backtesting/BacktestingScreen.h:84]().
2.  **Broker Enrichment**: For `vectorbt`, the service checks for active Indian broker connections via `BacktestBrokerData::has_active_indian_broker()` [src/services/backtesting/BacktestingService.cpp:32-33](). If present, it fetches real broker candles to enrich the request [src/services/backtesting/BacktestingService.cpp:48-60]().
3.  **Python Dispatch**: `BacktestingService::dispatch_python` routes the request to `PythonRunner` [src/services/backtesting/BacktestingService.cpp:67-93]().
4.  **Provider Orchestration**: Python scripts like `vectorbt_provider.py` [scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py:39]() or `zipline_provider.py` [scripts/Analytics/backtesting/zipline/zipline_provider.py:2]() execute the logic and return JSON-formatted performance metrics.

**Diagram: Backtesting Implementation Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent: 'Backtest SMA Crossover on AAPL'"]
    end

    subgraph "UI Entity Space (C++)"
        B["BacktestingScreen"]
        C["BacktestingService"]
        D["PythonRunner"]
    end

    subgraph "Code Entity Space (Python)"
        E["VectorBTProvider"]
        F["ZiplineProvider"]
        G["BtProvider"]
    end

    A --> B
    B -- "execute(provider, cmd, args)" --> C
    C -- "run(script, args)" --> D
    D -- "subprocess" --> E
    D -- "subprocess" --> F
    D -- "subprocess" --> G
```

### Supported Commands
The terminal supports 11 command types, including `backtest`, `optimize`, `walk_forward`, and `indicator_sweep` [src/services/backtesting/BacktestingTypes.h:74-92]().

**Sources**: [src/screens/backtesting/BacktestingScreen.cpp:37-108](), [src/services/backtesting/BacktestingService.cpp:19-139](), [src/services/backtesting/BacktestingTypes.h:30-92](), [scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py:92-175]().

---

## Alpha Arena: AI Trading Competition

The Alpha Arena is a competitive platform leveraging the `finagent_core` framework to pit multiple LLM agents against each other in trading simulations.

### Core Agent & Persona Registry
The system utilizes the `CoreAgent` class [scripts/agents/finagent_core/core_agent.py:16]() to adapt a single agent into multiple legendary investor personas.

*   **Persona Isolation**: The `PersonaRegistry` ensures that each competitor (e.g., Buffett vs. Dalio) maintains isolated memory and state [scripts/agents/finagent_core/core_agent.py:58-116]().
*   **Team Collaboration/Competition**: Agents can be grouped into teams via `CoreAgent::run_team`, which uses the `TeamModule` to coordinate multi-agent interactions [scripts/agents/finagent_core/core_agent.py:118-138]().
*   **Unified Runtimes**: Team members reuse the same `PersonaRuntime` as solo agents to preserve memory consistency across the arena [scripts/agents/finagent_core/core_agent.py:155-174]().

**Diagram: Alpha Arena System Context**
```mermaid
graph LR
    subgraph "Arena Controller (C++)"
        M["AgentService"]
        S["AgentConfigScreen"]
    end

    subgraph "Competitors (Python/Agno)"
        CA["CoreAgent"]
        PR["PersonaRegistry"]
        A1["Buffett Persona"]
        A2["Dalio Persona"]
    end

    subgraph "Execution Layer"
        PY["PythonRunner"]
        PT["PaperTrading Engine"]
    end

    S -- "run_team()" --> PY
    PY -- "instantiate" --> CA
    CA -- "get_or_create" --> PR
    PR -- "manages" --> A1
    PR -- "manages" --> A2
    A1 & A2 -- "trade()" --> PT
```

### Workflow Execution
Agents in the Alpha Arena can follow complex multi-step strategies defined in the `WorkflowModule` [scripts/agents/finagent_core/core_agent.py:140-153](). These workflows map visual nodes from the `NodeEditorScreen` to sequential agent actions [src/screens/node_editor/canvas/NodeScene.cpp:22-36]().

**Sources**: [scripts/agents/finagent_core/core_agent.py:1-174](), [scripts/agents/finagent_core/tests/test_team_workflow_registry.py:17-43](), [src/screens/node_editor/canvas/NodeScene.cpp:22-48]().

---

## Real-Time Monitoring & Execution

During live algo deployment or Alpha Arena competitions, the terminal provides high-performance components for state monitoring.

### Crypto Order Book & Depth
The `CryptoOrderBook` provides a custom-painted view of liquidity [src/screens/crypto_trading/CryptoOrderBook.cpp:1-2]().
*   **Throttled Rendering**: Repaints are managed via a `QTimer` to maintain responsiveness under high tick volume [src/screens/crypto_trading/CryptoOrderBook.cpp:123-126]().
*   **Visual Liquidity**: Depth bars are rendered using alpha-blended colors for bids and asks to visualize support and resistance [src/screens/crypto_trading/CryptoOrderBook.cpp:43-62]().

**Sources**: [src/screens/crypto_trading/CryptoOrderBook.cpp:1-180]().

---

# Page: Data Sources & Integrations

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

# Page: Data Connectors Overview & Custom API Mapper

# Data Connectors Overview & Custom API Mapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [fincept-qt/scripts/akshare_analysis.py](fincept-qt/scripts/akshare_analysis.py)
- [fincept-qt/src/mcp/McpManager.cpp](fincept-qt/src/mcp/McpManager.cpp)
- [fincept-qt/src/python/PythonSetupManager.cpp](fincept-qt/src/python/PythonSetupManager.cpp)
- [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.cpp](fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.cpp)
- [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.h](fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.h)
- [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp](fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp)
- [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp](fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp)
- [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp](fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h)
- [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp](fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp)

</details>



## Purpose and Scope

Fincept Terminal features a high-performance C++20/Qt6 data connector architecture capable of integrating 100+ data sources. This system bridges external financial APIs, SQL databases, and real-time streams into the platform's centralized **DataHub** pub/sub bus. The architecture supports a diverse range of data domains, including market prices, economic indicators, government statistics, and custom user-defined endpoints via a 5-step API mapping wizard.

## Connector Architecture Overview

The connector system is designed for high throughput and low latency, utilizing a dual-layer approach: a C++ infrastructure layer for core services and a Python runtime for broad API compatibility.

### Code Entity Association Diagram

This diagram maps the natural language concepts of data flow to the specific C++ classes and Python scripts responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Real-time Prices"]
        B["China Market Data"]
        C["Custom API Integration"]
    end

    subgraph "Code Entity Space"
        A --> "MarketDataService"["MarketDataService"]
        B --> "AsiaMarketsService"["AsiaMarketsService"]
        C --> "DataMappingScreen"["DataMappingScreen"]
        
        "AsiaMarketsService" --> "ak_script"["akshare_analysis.py"]
        "DataMappingScreen" --> "DataMappingRepository"["DataMappingRepository"]
    end

    subgraph "Infrastructure"
        "DataMappingRepository" --> "SQLite"["SQLite (via QSqlDatabase)"]
        "ak_script" --> "PythonRunner"["PythonRunner"]
    end
```
**Sources:** [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.cpp:5](), [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp:6](), [fincept-qt/scripts/akshare_analysis.py:1-12]()

### Key Components & Data Flow

```mermaid
graph TB
    subgraph "External Space"
        REST["REST APIs (AlphaVantage, Polygon)"]
        WS_EXT["WebSockets (Kraken, HyperLiquid)"]
        PY_LIBS["Python Libs (AkShare, yfinance)"]
    end

    subgraph "Code Entity Space: Infrastructure"
        DH["DataHub (Central Bus)"]
        PR["PythonRunner (Singleton)"]
        SS["SecureStorage (Credentials)"]
    end

    subgraph "Code Entity Space: UI & Logic"
        DMS["DataMappingScreen (Wizard)"]
        MDS["MarketDataService"]
        AMS["AsiaMarketsService"]
    end

    REST --> MDS
    WS_EXT --> MDS
    PY_LIBS --> PR
    PR --> AMS
    AMS --> DH
    MDS --> DH
    DMS --> SS
    SS -.-> PR
    DH --> DMS
```

**Sources:** [fincept-qt/src/python/PythonSetupManager.cpp:26-29](), [fincept-qt/src/mcp/McpManager.cpp:108-115]()

## Custom API Mapper (DataMappingScreen)

The `DataMappingScreen` provides a 5-step wizard that allows technical users to onboard any REST API without modifying the C++ source code. This system transforms raw JSON responses into standardized internal schemas.

### The 5-Step Wizard Workflow

The UI implementation uses a step-based navigation system defined in `DataMappingScreen.cpp`.

1.  **API Config**: Define the endpoint URL, HTTP method (GET/POST), and authentication headers.
2.  **Schema Select**: Choose from predefined internal schemas to ensure compatibility with terminal widgets. The `DataNormalizationService` handles the transformation logic [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp:5]().
    *   `OHLCV`: Time-series price data.
    *   `QUOTE`: Real-time price snapshots.
    *   `TICK`: Individual trade execution data.
    *   `ORDER`: Broker order status and execution.
3.  **Field Mapping**: Map JSON paths to schema fields. The UI utilizes a `QTableWidget` for mapping keys [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp:83-85]().
4.  **Cache Configuration**: Set Time-To-Live (TTL) and caching policies managed by the `CacheManager` [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.cpp:6]().
5.  **Test & Save**: Execute a test request to validate the mapping before persisting the configuration to the `DataMappingRepository` [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp:6]().

**Sources:** [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp:1-100]()

## AkShare Data Explorer (Asia Markets)

The `AsiaMarketsScreen` serves as a specialized explorer for the **AkShare** library, providing access to over 26 data sources and 1,000+ endpoints focused on Asian financial markets.

### Implementation Details
The screen is a `IStatefulScreen` [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.h:33]() that categorizes endpoints into 8 logical groups. The script `akshare_analysis.py` acts as the primary bridge, providing fault-tolerant access to features like `stock_zh_a_hist` and `stock_fund_flow_individual` [fincept-qt/scripts/akshare_analysis.py:20-25]().

| Category | Script Reference | Endpoint Count |
| :--- | :--- | :--- |
| **Realtime** | `akshare_stocks_realtime.py` | 49 |
| **Historical** | `akshare_stocks_historical.py` | 52 |
| **Financial** | `akshare_stocks_financial.py` | 45 |
| **Holders** | `akshare_stocks_holders.py` | 49 |
| **Fund Flow** | `akshare_stocks_funds.py` | 56 |
| **Boards** | `akshare_stocks_board.py` | 49 |
| **Margin/HSGT** | `akshare_stocks_margin.py` | 46 |

**Sources:** [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.cpp:125-133](), [fincept-qt/scripts/akshare_analysis.py:66-75]()

### Data Retrieval Pattern
Queries are dispatched via the `AsiaMarketsService`. Results are returned as `QJsonArray` and rendered in the `data_table_` or `json_view_` [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.h:105-106](). The `StockAnalysisWrapper` in Python handles retries and normalization [fincept-qt/scripts/akshare_analysis.py:76-80]().

## Technical Summary of Data Flows

| Component | Logic Class | Primary Source | DataHub Topic |
| :--- | :--- | :--- | :--- |
| **Market Quotes** | `MarketDataService` | yfinance / AlphaVantage | `market:quote:*` |
| **Asia Markets** | `AsiaMarketsService` | AkShare (Python) | `market:asia:*` |
| **Geopolitics** | `GeopoliticsService` | ACLED / HDX | `geopolitics:*` |
| **Custom APIs** | `DataMappingScreen` | User-defined REST | User-defined |

**Sources:** [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp:10](), [fincept-qt/src/screens/asia_markets/AsiaMarketsScreen.cpp:5](), [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp:6]()

## UI Integration: Overlays and Video
Data connectors often trigger asynchronous loading states. The terminal uses a `LoadingOverlay` [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.h:1-20]() to provide visual feedback during high-latency API calls. Additionally, the `VideoPlayerWidget` allows users to monitor live financial TV (e.g., Bloomberg, CNBC) while data streams, resolved via `yt-dlp` [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp:28-34]().

**Sources:** [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp:34-45](), [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp:138-140]()

---

# Page: WebSocket & Real-Time Data

# WebSocket & Real-Time Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync_scripts.sh](.github/scripts/sync_scripts.sh)
- [fincept-qt/packaging/linux/AppImageBuilder.yml](fincept-qt/packaging/linux/AppImageBuilder.yml)
- [fincept-qt/src/app/MainWindow.h](fincept-qt/src/app/MainWindow.h)
- [fincept-qt/src/core/session/SessionManager.cpp](fincept-qt/src/core/session/SessionManager.cpp)
- [fincept-qt/src/core/session/SessionManager.h](fincept-qt/src/core/session/SessionManager.h)
- [fincept-qt/src/mcp/McpClient.cpp](fincept-qt/src/mcp/McpClient.cpp)
- [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp](fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp)
- [fincept-qt/src/services/updater/UpdateService.h](fincept-qt/src/services/updater/UpdateService.h)
- [fincept-qt/src/trading/AccountDataStream.cpp](fincept-qt/src/trading/AccountDataStream.cpp)
- [fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp](fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp)
- [fincept-qt/src/ui/navigation/CommandBar.cpp](fincept-qt/src/ui/navigation/CommandBar.cpp)
- [fincept-qt/src/ui/navigation/StatusBar.cpp](fincept-qt/src/ui/navigation/StatusBar.cpp)

</details>



## Purpose & Scope

This document details the WebSocket architecture and real-time data streaming system in Fincept Terminal. The system provides low-latency market data from multiple exchanges (Kraken, HyperLiquid, etc.) and brokerages (Zerodha, Alpaca, Motilal, etc.) through a unified DataHub interface. It manages connection lifecycles, message fan-out, and high-frequency UI updates via coalescing strategies.

**Sources**: [fincept-qt/src/trading/AccountDataStream.h:1-20](), [fincept-qt/src/trading/AccountDataStream.cpp:32-40](), [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:159-165]()

---

## Architecture Overview

The WebSocket system follows a centralized management pattern where specific Service Managers (like `ExchangeSessionManager` or `AccountDataStream`) orchestrate multiple socket instances. Each session manages its own dedicated connection or subprocess, which then publishes normalized data to the `DataHub`.

### System Components Diagram

```mermaid
graph TB
    subgraph "UI Layer (Qt Widgets)"
        CTScreen["CryptoTradingScreen"]
        MPanel["MarketPanel"]
        SBar["StatusBar"]
        FlushTimer["ws_flush_timer (100ms)"]
    end
    
    subgraph "Application Layer"
        ESManager["ExchangeSessionManager (Singleton)"]
        ADS["AccountDataStream (Broker Feed)"]
        PMWS["PolymarketWebSocket (Prediction)"]
    end
    
    subgraph "Session Layer"
        ESession["ExchangeSession (Kraken/HL/etc)"]
        BWS["BrokerWebSocketBase (Upstox/Fyers/etc)"]
    end
    
    subgraph "Infrastructure"
        DHub["DataHub (Message Bus)"]
        TopicRegistry["ws:* / broker:* / prediction:* topic families"]
    end
    
    subgraph "Platform Layer"
        Daemon["Exchange Daemon (Python/CCXT Subprocess)"]
        NativeWS["Native WebSocket (Qt/C++)"]
    end

    CTScreen --> ESManager
    ESManager --> ESession
    ESession --> Daemon
    ADS --> BWS
    BWS --> NativeWS
    PMWS --> NativeWS
    Daemon -- "Normalized JSON" --> ESession
    NativeWS -- "Raw Ticks" --> BWS
    ESession -- "Publish" --> DHub
    BWS -- "Publish" --> DHub
    PMWS -- "Publish" --> DHub
    DHub -- "Subscribe" --> CTScreen
    CTScreen -- "Coalesce" --> FlushTimer
```

**Sources**: [fincept-qt/src/trading/AccountDataStream.cpp:9-20](), [fincept-qt/src/trading/AccountDataStream.h:43-45](), [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:22-33](), [fincept-qt/src/ui/navigation/StatusBar.cpp:28-35]()

---

## Core Components

### ExchangeSessionManager & Daemon Pool

The `ExchangeSessionManager` is the central registry for all active exchange connections (primarily Crypto/DeFi). It maintains the lifecycle of `ExchangeSession` objects and ensures they are correctly registered as `DataHub` producers.

- **ExchangeDaemonPool**: Manages the lifecycle of external processes. It ensures that the CCXT-based Python daemons are running and healthy.
- **Process Communication**: The daemons communicate with the C++ core via a streaming line-protocol. Raw exchange messages are normalized into standard JSON structures before being sent to the session.

### AccountDataStream (Broker Feeds)

The `AccountDataStream` manages real-time data for traditional brokers. It handles the transition between polling and WebSocket streaming based on broker capability.

- **WebSocket Initialization**: `ws_init()` attempts to create a broker-specific socket (e.g., `AlpacaWebSocket`, `UpstoxWebSocket`, `FyersWebSocket`) [fincept-qt/src/trading/AccountDataStream.cpp:73-74]().
- **Hybrid Polling**: If a WebSocket is inactive, the system falls back to timers (`quote_timer_`, `watchlist_timer_`) to fetch data via REST [fincept-qt/src/trading/AccountDataStream.cpp:77-81]().
- **Token Expiry**: Monitors session health. If a broker returns a `[TOKEN_EXPIRED]` error, the stream triggers a `token_expired` signal to force a re-login [fincept-qt/src/trading/AccountDataStream.cpp:168-185]().

**Sources**: [fincept-qt/src/trading/AccountDataStream.cpp:43-60](), [fincept-qt/src/trading/AccountDataStream.cpp:132-141]()

### SessionPublisher & DataHub Fan-out

Data received from daemons or native sockets is published to the `DataHub` using standardized topic families.

**Topic Naming Conventions**:
| Family | Usage | Example Topic |
| :--- | :--- | :--- |
| `ws:` | High-speed Crypto/DeFi | `ws:kraken:ticker:BTC/USDT` |
| `broker:` | Live Broker Ticks/Orders | `broker:zerodha:quote:RELIANCE` |
| `prediction:` | Prediction Markets | `prediction:polymarket:price:1234` |

**Sources**: [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:159-161](), [fincept-qt/src/trading/AccountDataStream.cpp:91-92]()

---

## Real-Time Data Flow

### Subscription Lifecycle

When a UI component (like `CryptoTradingScreen` or `MarketPanel`) needs real-time data:
1. **Control**: It calls the relevant service (e.g., `AccountDataStream::subscribe_symbols`) to register interest [fincept-qt/src/trading/AccountDataStream.cpp:126-134]().
2. **Subscription**: It subscribes to specific topics on the `DataHub`.
3. **Automatic Resubscription**: The `AccountDataStream` automatically re-pushes subscription lists if a socket reconnects after a failure [fincept-qt/src/trading/AccountDataStream.cpp:132-133]().

### Data Coalescing (UI Optimization)

To prevent UI thread saturation during high-volatility events, the terminal implements a **100ms (10Hz) coalescing strategy** in performance-critical screens like `CryptoTradingScreen`.

| Data Type | Coalescing Strategy | Code Entity |
| :--- | :--- | :--- |
| **Tickers** | Latest-wins per symbol | `pending_tickers_` |
| **Orderbook** | Latest-wins (full snapshot) | `pending_orderbook_` |
| **Trades** | Append-only batch | `pending_trades_` |

**Sources**: [fincept-qt/src/ui/navigation/StatusBar.cpp:151-156](), [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:15-20]()

---

## Market Data Integration

### Status Bar Indicators

The `StatusBar` provides visual feedback on the health of real-time feeds. It displays connection status for various feed types: EQ (Equities), FX (Forex), CM (Commodities), FI (Fixed Income), and CR (Crypto) [fincept-qt/src/ui/navigation/StatusBar.cpp:30-34]().

- **Link Indicator**: Displays the active symbol and its `SymbolGroup` color (e.g., "A · AAPL") [fincept-qt/src/ui/navigation/StatusBar.cpp:113-127]().
- **Ready State**: Shows "READY" in green when the data bus is healthy and "BUSY" otherwise [fincept-qt/src/ui/navigation/StatusBar.cpp:151-156]().

**Sources**: [fincept-qt/src/ui/navigation/StatusBar.cpp:131-136](), [fincept-qt/src/ui/navigation/StatusBar.cpp:73-88]()

### Broker Tick Feed Migration

The terminal architecture supports a migration from legacy polling to native WebSocket feeds:
- **Legacy Polling**: `AccountDataStream` uses `QTimer` with `ADS_QUOTE_POLL_MS` (300s) for background updates when WS is unavailable [fincept-qt/src/trading/AccountDataStream.cpp:35-38]().
- **Modern Ticks**: Native implementations like `MotilalPoller` or `ShoonyaWebSocket` push live updates to the `DataHub` as soon as they arrive [fincept-qt/src/trading/AccountDataStream.cpp:18-20]().

---

## Technical Implementation Details

### Connection States & Recovery

Services like `PolymarketWebSocket` implement automated recovery:
- **Ensure Connected**: `ensure_connected()` checks socket state and initiates connection to `WS_URL` if needed [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:39-44]().
- **Ping/Pong**: A `ping_timer_` (typically 50s) sends heartbeat messages to keep the connection alive and detect silent drops [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:15-16](), [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:83-86]().

### UI Update Flow (Sequence Diagram)

```mermaid
sequenceDiagram
    participant WS as PolymarketWebSocket
    participant H as DataHub
    participant UI as StatusBar
    
    WS->>WS: on_ws_message(json)
    WS->>H: publish("prediction:polymarket:price:123", price)
    H-->>UI: active_symbol_changed(ref)
    Note over UI: update_link_label()
    UI->>UI: setStyleSheet(group_color)
    Note right of UI: UI reflects live price/link
```

**Sources**: [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:105-113](), [fincept-qt/src/services/polymarket/PolymarketWebSocket.cpp:188-192](), [fincept-qt/src/ui/navigation/StatusBar.cpp:113-130]()

---

# Page: Market Data Services

# Market Data Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/yfinance_data.py](fincept-qt/scripts/yfinance_data.py)
- [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp](fincept-qt/src/screens/derivatives/DerivativesScreen.cpp)
- [fincept-qt/src/screens/markets/MarketPanel.cpp](fincept-qt/src/screens/markets/MarketPanel.cpp)
- [fincept-qt/src/screens/markets/MarketPanel.h](fincept-qt/src/screens/markets/MarketPanel.h)
- [fincept-qt/src/screens/markets/MarketPanelConfig.h](fincept-qt/src/screens/markets/MarketPanelConfig.h)
- [fincept-qt/src/screens/markets/MarketPanelStore.cpp](fincept-qt/src/screens/markets/MarketPanelStore.cpp)
- [fincept-qt/src/screens/markets/MarketsScreen.cpp](fincept-qt/src/screens/markets/MarketsScreen.cpp)
- [fincept-qt/src/screens/markets/MarketsScreen.h](fincept-qt/src/screens/markets/MarketsScreen.h)
- [fincept-qt/src/screens/portfolio/PortfolioTypes.h](fincept-qt/src/screens/portfolio/PortfolioTypes.h)
- [fincept-qt/src/services/markets/MarketDataService.cpp](fincept-qt/src/services/markets/MarketDataService.cpp)
- [fincept-qt/src/services/news/NewsService.cpp](fincept-qt/src/services/news/NewsService.cpp)
- [fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h](fincept-qt/src/storage/sqlite/migrations/MigrationRunner.h)
- [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp](fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp)
- [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp](fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp)
- [fincept-qt/src/ui/formatting/NumberFormat.h](fincept-qt/src/ui/formatting/NumberFormat.h)
- [fincept-qt/src/ui/navigation/FKeyBar.cpp](fincept-qt/src/ui/navigation/FKeyBar.cpp)
- [fincept-qt/src/ui/navigation/ToolBar.cpp](fincept-qt/src/ui/navigation/ToolBar.cpp)

</details>



This document covers the market data integration services in Fincept Terminal, focusing on real-time quote fetching, API integration, and the C++20/Qt6 architecture for market monitoring. The system provides access to global financial markets through multiple data providers including Yahoo Finance (via `yfinance`), Alpha Vantage, and Polygon.io.

For WebSocket real-time data streaming, see [6.2 WebSocket & Real-Time Data](). For economic data integration, see [6.5 Economic Data Integration](). For news data services, see [6.4 News & RSS Feeds]().

## Purpose and Scope

The Market Data Services enable users to:
- Fetch real-time market quotes via the `PythonWorker` daemon and `yfinance_data.py`.
- Access comprehensive fundamental data and historical OHLCV series.
- Visualize market performance through dynamic `MarketPanel` widgets with sparklines.
- Distribute data via the `DataHub` pub/sub system for UI synchronization.
- Configure and manage API credentials for multiple data providers.

## System Architecture

The market data services follow a producer-consumer model where the `MarketDataService` orchestrates Python-based data fetchers and publishes results to the `DataHub`.

**Diagram: Market Data Flow (Code Entity Space)**

```mermaid
graph TD
    subgraph "UI Layer (fincept::screens)"
        MS["MarketsScreen"]
        MP["MarketPanel"]
        MPStore["MarketPanelStore"]
    end
    
    subgraph "Application Layer (fincept::services)"
        MDS["MarketDataService"]
        DH["datahub::DataHub"]
    end
    
    subgraph "Infrastructure Layer"
        PW["python::PythonWorker"]
        SR["storage::SettingsRepository"]
    end
    
    subgraph "External Integration (Scripts)"
        YF["yfinance_data.py"]
        AV["alpha_vantage_data.py"]
    end

    MS -- "owns" --> MP
    MP -- "subscribes" --> DH
    MS -- "load/save" --> MPStore
    MPStore -- "persistence" --> SR
    
    MDS -- "publishes" --> DH
    MDS -- "submits tasks" --> PW
    PW -- "executes" --> YF
    PW -- "executes" --> AV
    
    DH -- "notifies" --> MP
```
Sources: [fincept-qt/src/screens/markets/MarketsScreen.cpp:4-6](), [fincept-qt/src/screens/markets/MarketPanel.cpp:9-10](), [fincept-qt/src/services/markets/MarketDataService.cpp:1-12]()

## MarketDataService

The `MarketDataService` is a singleton that acts as the central coordinator for non-streaming market data. It handles the dispatching of requests to Python scripts and manages the lifecycle of market-related `DataHub` topics.

### DataHub Topics
The service manages several topic families under the `market:` namespace:
- `market:quote:<symbol>`: Real-time price, change, and volume data.
- `market:sparkline:<symbol>`: Short-term historical data for sparkline visualization.
- `market:history:<symbol>:<period>:<interval>`: Full OHLCV historical series.

### Unified Batch Refresh
To optimize performance, `MarketDataService::refresh()` bundles all requested quote, sparkline, and history topics into a single `batch_all` invocation [fincept-qt/src/services/markets/MarketDataService.cpp:48-53](). This approach spawns one Python process instead of multiple, significantly reducing overhead.

The service routes these requests via the `PythonWorker` daemon to avoid the 2–3s import cost of `yfinance` and `pandas` on every tick [fincept-qt/src/services/markets/MarketDataService.cpp:112-114]().

Sources: [fincept-qt/src/services/markets/MarketDataService.cpp:34-46](), [fincept-qt/src/services/markets/MarketDataService.cpp:115-122]()

## Markets Screen & Panels

The `MarketsScreen` is a multi-column dashboard composed of individual `MarketPanel` widgets. It provides a workstation-like experience for monitoring different market segments.

### MarketPanel Architecture
Each `MarketPanel` is a self-contained widget that manages its own subscription to market data.
- **Dynamic Rows**: The panel fills all height given by its parent `QSplitter` and recalculates visible rows on `resizeEvent` [fincept-qt/src/screens/markets/MarketPanel.h:16-18]().
- **Column Configuration**: Users can toggle columns (SYMBOL, LAST, CHG, CHG%, VOL, etc.) via an inline `[COLS]` dropdown [fincept-qt/src/screens/markets/MarketPanel.cpp:65-73]().
- **DataHub Integration**: The panel subscribes to `market:quote:<sym>` for every symbol in its list [fincept-qt/src/screens/markets/MarketPanel.h:23-25]().
- **Retranslation**: Supports runtime language switching via `retranslateUi()` [fincept-qt/src/screens/markets/MarketPanel.cpp:142-160]().

### Layout Management
The screen uses nested `QSplitter` objects to allow users to resize columns and individual panels.
- **Horizontal Splitter**: Manages column widths [fincept-qt/src/screens/markets/MarketsScreen.cpp:82-84]().
- **Vertical Splitters**: Manages panel heights within each column [fincept-qt/src/screens/markets/MarketsScreen.cpp:89-93]().
- **Persistence**: Splitter states are saved to the `SettingsRepository` using the key `markets_splitter_state` [fincept-qt/src/screens/markets/MarketsScreen.cpp:174-179]().

### MarketPanelStore
The `MarketPanelStore` singleton handles the serialization of panel configurations to JSON.
- **Storage Key**: `market_panels` in the `SettingsRepository` [fincept-qt/src/screens/markets/MarketPanelStore.cpp:18-20]().
- **Default Markets**: Populates defaults from `MarketDataService::default_global_markets()` and `default_regional_markets()` if no config is found [fincept-qt/src/screens/markets/MarketPanelStore.cpp:93-106]().

Sources: [fincept-qt/src/screens/markets/MarketPanel.cpp:24-35](), [fincept-qt/src/screens/markets/MarketsScreen.cpp:41-53](), [fincept-qt/src/screens/markets/MarketPanelStore.cpp:65-87]()

## Python Integration (`yfinance_data.py`)

The terminal leverages Python for data acquisition. The `yfinance_data.py` script is the primary bridge, providing functions for quotes, history, and company info.

### Core Functions
| Function | Arguments | Purpose |
| :--- | :--- | :--- |
| `get_quote` | `symbol` | Fetches real-time price, change, and volume [fincept-qt/scripts/yfinance_data.py:14-48](). |
| `get_historical` | `symbol, start, end, interval` | Fetches OHLCV data for specific date ranges [fincept-qt/scripts/yfinance_data.py:50-85](). |
| `get_info` | `symbol` | Fetches comprehensive company statistics and fundamentals [fincept-qt/scripts/yfinance_data.py:139-165](). |
| `batch_all` | `payload` | Optimized batch fetcher for multiple quotes, sparklines, and histories in one call. |

Sources: [fincept-qt/scripts/yfinance_data.py:1-13]()

## Data Formatting and Performance

To ensure a professional trading interface, the terminal employs specific formatting and caching strategies.

### Number Formatting
Market data values are formatted using `NumberFormat.h` for readability:
- **Volume**: Uses compact notation (e.g., 1.2M, 500K) via `format_compact_volume` [fincept-qt/src/ui/formatting/NumberFormat.h:6-18]().

### Database Optimization
To speed up startup and data retrieval, the terminal applies performance indexes to the SQLite database:
- **Index `idx_news_sort_ts`**: Optimizes sorting news articles by timestamp [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp:29-32]().
- **Index `idx_inst_broker`**: Speeds up instrument lookups by broker [fincept-qt/src/storage/sqlite/migrations/v017_perf_indexes.cpp:24-27]().

### Refresh Logic
The `MarketsScreen` implements a robust refresh cycle:
- **Auto-Refresh**: Configurable timer (default 30s) triggers `refresh_all()` [fincept-qt/src/screens/markets/MarketsScreen.cpp:54-56]().
- **Timeout Guard**: A `refresh_timeout_` timer ensures the UI doesn't hang if the `DataHub` fails to deliver data [fincept-qt/src/screens/markets/MarketsScreen.cpp:58-70]().

**Diagram: Market Refresh Sequence (Natural Language to Code)**

```mermaid
sequenceDiagram
    participant U as User / Timer
    participant MS as MarketsScreen
    participant MP as MarketPanel
    participant MDS as MarketDataService
    participant PW as PythonWorker
    
    U->>MS: refresh_all()
    MS->>MP: refresh()
    MP->>MDS: hub_resubscribe()
    MDS->>PW: submit("batch_all", payload)
    PW-->>MDS: on_result(QJsonObject)
    MDS->>MDS: publish_to_hub()
    MDS-->>MP: DataHub update
    MP->>MP: populate(QuoteData)
    MP->>MP: update_visible_rows()
```
Sources: [fincept-qt/src/screens/markets/MarketsScreen.cpp:200-215](), [fincept-qt/src/screens/markets/MarketPanel.cpp:162-175](), [fincept-qt/src/services/markets/MarketDataService.cpp:115-160]()

---

# Page: News & RSS Feeds

# News & RSS Feeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/news/NewsCommandBar.cpp](fincept-qt/src/screens/news/NewsCommandBar.cpp)
- [fincept-qt/src/screens/news/NewsCommandBar.h](fincept-qt/src/screens/news/NewsCommandBar.h)
- [fincept-qt/src/screens/news/NewsDetailPanel.cpp](fincept-qt/src/screens/news/NewsDetailPanel.cpp)
- [fincept-qt/src/screens/news/NewsDetailPanel.h](fincept-qt/src/screens/news/NewsDetailPanel.h)
- [fincept-qt/src/screens/news/NewsScreen.cpp](fincept-qt/src/screens/news/NewsScreen.cpp)
- [fincept-qt/src/ui/theme/StyleSheets.cpp](fincept-qt/src/ui/theme/StyleSheets.cpp)
- [images/Dashboard.png](images/Dashboard.png)
- [images/Geopolitics.png](images/Geopolitics.png)
- [images/Maritime.png](images/Maritime.png)
- [images/News.png](images/News.png)
- [images/Portfolio.png](images/Portfolio.png)
- [images/Research.png](images/Research.png)

</details>



The News & RSS Feeds system aggregates real-time financial intelligence from global RSS sources, performs Natural Language Processing (NLP) for entity extraction and sentiment analysis, and categorizes content into actionable threat levels. The system utilizes the C++ `NewsService` for high-concurrency ingestion and a Python-based NLP pipeline for deep content enrichment.

## System Overview

The news architecture is centered around the `NewsService` singleton, which manages the lifecycle of RSS fetching, parsing, and publication to the `DataHub`.

**News Data Flow & Entity Mapping**

```mermaid
graph TB
    subgraph "External Space"
        RSS["RSS XML Feeds"]
    end
    
    subgraph "Infrastructure Space (C++)"
        NS["NewsService"]
        NS_Fetch["NewsService::fetch_all_news()"]
        NS_Parse["NewsService::parse_rss_xml()"]
        NAR["NewsArticleRepository"]
    end

    subgraph "Natural Language Space (Python)"
        NLP_Svc["NewsNlpService"]
        NLP_Script["news_nlp.py"]
    end
    
    subgraph "DataHub Bus"
        DH["DataHub"]
        TopicGen["news:general"]
        TopicSym["news:symbol:*"]
    end
    
    RSS --> NS_Fetch
    NS_Fetch --> NS_Parse
    NS_Parse --> NLP_Svc
    NLP_Svc -- "PythonRunner" --> NLP_Script
    NLP_Script -- "JSON Results" --> NS
    NS --> NAR
    NS -- "Publish" --> DH
    DH --> TopicGen
    DH --> TopicSym
```

**Sources:** [fincept-qt/src/screens/news/NewsScreen.cpp:123-135](), [fincept-qt/src/screens/news/NewsDetailPanel.cpp:5-5]()

## NewsService Implementation

The `NewsService` handles parallel fetching of RSS feeds using `QNetworkAccessManager`. It is designed to handle progressive ingestion, ensuring the UI remains responsive while background updates occur.

### Parallel Ingestion Logic
The service orchestrates multiple network requests to various financial outlets. 
1.  **State Management**: Tracks the connectivity state (Live vs. Offline) and broadcasts changes via `live_state_changed` [fincept-qt/src/screens/news/NewsScreen.cpp:123-127]().
2.  **Auto-Refresh**: Supports a configurable cadence (e.g., 1, 5, 10, or 30 minutes) managed by `start_auto_refresh()` and `set_refresh_interval()` [fincept-qt/src/screens/news/NewsScreen.cpp:138-145]().
3.  **Persistence**: Recent articles are persisted via the `NewsArticleRepository` to allow for instant loading on application startup [fincept-qt/src/screens/news/NewsDetailPanel.cpp:5-5]().

**Sources:** [fincept-qt/src/screens/news/NewsScreen.cpp:123-151](), [fincept-qt/src/screens/news/NewsDetailPanel.cpp:1-10]()

## NLP Analysis & ThreatLevel

The terminal offloads text analysis to `NewsNlpService`, which interacts with `news_nlp.py`. This pipeline performs classification and extraction used to populate the `NewsDetailPanel`.

### ThreatLevel Classification
Articles are classified into a `ThreatLevel` (or Tier) system based on their potential market impact. This classification is visualized in the UI through the `tier_badge_` [fincept-qt/src/screens/news/NewsDetailPanel.cpp:125-126]().

| Level | UI Badge | Description |
| :--- | :--- | :--- |
| **CRITICAL** | Tier 1 | Systemic events, flash crashes, or major geopolitical shifts. |
| **HIGH** | Tier 2 | Earnings surprises or central bank interest rate decisions. |
| **MEDIUM** | Tier 3 | Regular economic data releases and analyst rating changes. |
| **LOW** | Tier 4 | General corporate press releases and product announcements. |
| **INFO** | Tier 5 | Routine market wrap-ups and general commentary. |

### Entity & Correlation Analysis
The `NewsNlpService` and `NewsCorrelationService` work together to identify related assets and infrastructure impacts:
*   **Entity Extraction**: Identifies organizations, people, and locations [fincept-qt/src/screens/news/NewsDetailPanel.h:28-28]().
*   **Infrastructure Impact**: Detects news affecting specific physical infrastructure (ports, pipelines) [fincept-qt/src/screens/news/NewsDetailPanel.h:29-29]().
*   **Correlation**: Finds related articles based on shared entities or thematic clusters [fincept-qt/src/screens/news/NewsDetailPanel.h:26-26]().

**Sources:** [fincept-qt/src/screens/news/NewsDetailPanel.h:2-5](), [fincept-qt/src/screens/news/NewsDetailPanel.cpp:121-133]()

## UI Implementation: NewsScreen

The `NewsScreen` provides a high-density "Wire" or "Cluster" view of the news feed, utilizing a multi-panel layout.

### Component Architecture

```mermaid
graph TD
    subgraph "NewsScreen (QWidget)"
        CB["NewsCommandBar"]
        IS["IntelStrip (Row 2)"]
        subgraph "ContentArea (QHBoxLayout)"
            SP["NewsSidePanel (Drawer)"]
            FP["NewsFeedPanel (Main)"]
            DP["NewsDetailPanel (Overlay)"]
        end
        TS["NewsTickerStrip (Bottom)"]
    end

    CB -- "signals" --> NS["NewsScreen Controller"]
    NS -- "update" --> FP
    FP -- "article_clicked" --> DP
```

### Key Components
*   **NewsCommandBar**: A two-row header. Row 1 contains search, category pills (MKT, EARN, ECO, etc.), and time range filters (1H to 30D). Row 2 is the "Intel Strip" providing live stats on feeds, articles, and sentiment [fincept-qt/src/screens/news/NewsCommandBar.h:15-18]().
*   **NewsFeedPanel**: The central list of articles. Supports two view modes: `WIRE` (chronological) and `CLUSTERS` (semantic grouping) [fincept-qt/src/screens/news/NewsCommandBar.cpp:162-174]().
*   **NewsDetailPanel**: A 420px wide overlay that appears from the right. It displays the full article summary, AI-generated analysis, and related tickers [fincept-qt/src/screens/news/NewsDetailPanel.cpp:30-35]().
*   **Intel Strip**: Displays real-time metrics including a sentiment gauge (Bullish/Neutral/Bearish) and a `live_badge_` showing WebSocket connection status [fincept-qt/src/screens/news/NewsCommandBar.h:108-125]().

**Sources:** [fincept-qt/src/screens/news/NewsScreen.cpp:75-108](), [fincept-qt/src/screens/news/NewsCommandBar.h:15-36](), [fincept-qt/src/screens/news/NewsDetailPanel.cpp:25-36]()

## DataHub Fan-out

`NewsService` publishes to the `DataHub` to enable cross-widget synchronization. When an article is selected, it can trigger symbol changes terminal-wide via the `SymbolDragSource` and drop filters [fincept-qt/src/screens/news/NewsScreen.cpp:64-70]().

| Topic Pattern | Description |
| :--- | :--- |
| `news:general` | Global broadcast of all processed articles. |
| `news:symbol:<TICKER>` | Targeted feed for a specific instrument. |
| `news:category:<CAT>` | Thematic streams (e.g., `news:category:TECH`, `news:category:NRG`). |

**Sources:** [fincept-qt/src/screens/news/NewsScreen.cpp:64-70](), [fincept-qt/src/screens/news/NewsCommandBar.cpp:108-118]()

---

# Page: Economic Data Integration

# Economic Data Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/fred_data.py](fincept-qt/scripts/fred_data.py)
- [fincept-qt/scripts/fred_economic_data.py](fincept-qt/scripts/fred_economic_data.py)
- [fincept-qt/src/screens/dbnomics/DBnomicsChartWidget.cpp](fincept-qt/src/screens/dbnomics/DBnomicsChartWidget.cpp)
- [fincept-qt/src/screens/dbnomics/DBnomicsChartWidget.h](fincept-qt/src/screens/dbnomics/DBnomicsChartWidget.h)
- [fincept-qt/src/screens/dbnomics/DBnomicsDataTable.cpp](fincept-qt/src/screens/dbnomics/DBnomicsDataTable.cpp)
- [fincept-qt/src/screens/dbnomics/DBnomicsDataTable.h](fincept-qt/src/screens/dbnomics/DBnomicsDataTable.h)
- [fincept-qt/src/screens/dbnomics/DBnomicsScreen.cpp](fincept-qt/src/screens/dbnomics/DBnomicsScreen.cpp)
- [fincept-qt/src/screens/dbnomics/DBnomicsScreen.h](fincept-qt/src/screens/dbnomics/DBnomicsScreen.h)
- [fincept-qt/src/screens/dbnomics/DBnomicsSelectionPanel.cpp](fincept-qt/src/screens/dbnomics/DBnomicsSelectionPanel.cpp)
- [fincept-qt/src/screens/dbnomics/DBnomicsSelectionPanel.h](fincept-qt/src/screens/dbnomics/DBnomicsSelectionPanel.h)
- [fincept-qt/src/screens/economics/panels/BeaPanel.cpp](fincept-qt/src/screens/economics/panels/BeaPanel.cpp)
- [fincept-qt/src/screens/economics/panels/EconPanelBase.cpp](fincept-qt/src/screens/economics/panels/EconPanelBase.cpp)
- [fincept-qt/src/screens/economics/panels/EconPanelBase.h](fincept-qt/src/screens/economics/panels/EconPanelBase.h)
- [fincept-qt/src/screens/economics/panels/EconomicsPresets.h](fincept-qt/src/screens/economics/panels/EconomicsPresets.h)
- [fincept-qt/src/screens/economics/panels/EiaPanel.cpp](fincept-qt/src/screens/economics/panels/EiaPanel.cpp)
- [fincept-qt/src/screens/economics/panels/FredPanel.cpp](fincept-qt/src/screens/economics/panels/FredPanel.cpp)
- [fincept-qt/src/screens/economics/panels/ImfPanel.cpp](fincept-qt/src/screens/economics/panels/ImfPanel.cpp)
- [fincept-qt/src/screens/economics/panels/ImfPanel.h](fincept-qt/src/screens/economics/panels/ImfPanel.h)
- [fincept-qt/src/screens/economics/panels/UnescoPanel.cpp](fincept-qt/src/screens/economics/panels/UnescoPanel.cpp)
- [fincept-qt/src/screens/economics/panels/WorldBankPanel.cpp](fincept-qt/src/screens/economics/panels/WorldBankPanel.cpp)
- [fincept-qt/src/screens/economics/panels/WtoPanel.cpp](fincept-qt/src/screens/economics/panels/WtoPanel.cpp)
- [fincept-qt/src/screens/quantlib/QuantLibScreen.cpp](fincept-qt/src/screens/quantlib/QuantLibScreen.cpp)
- [fincept-qt/src/services/dbnomics/DBnomicsModels.h](fincept-qt/src/services/dbnomics/DBnomicsModels.h)
- [fincept-qt/src/services/dbnomics/DBnomicsService.cpp](fincept-qt/src/services/dbnomics/DBnomicsService.cpp)
- [fincept-qt/src/services/dbnomics/DBnomicsService.h](fincept-qt/src/services/dbnomics/DBnomicsService.h)
- [fincept-qt/src/services/economics/EconomicsService.cpp](fincept-qt/src/services/economics/EconomicsService.cpp)
- [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp](fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp)
- [images/FinceptBanner.png](images/FinceptBanner.png)

</details>



## Purpose and Scope

This document details the architecture and implementation of economic data integration within Fincept Terminal. The system provides unified access to major macroeconomic databases including **FRED** (Federal Reserve Economic Data), **DBnomics**, **World Bank**, **IMF**, **OECD**, **BIS**, and various governmental statistical agencies. Integration is achieved through a hybrid architecture of C++ service providers and specialized Python data fetchers.

---

## System Architecture

The economic data subsystem follows a producer-consumer pattern mediated by the `DataHub`. Structural data (providers, datasets, series lists) is typically signal-driven for UI navigation, while observation data (time-series) is published to `econ:*` and `dbnomics:*` topics.

### Data Flow Overview

```mermaid
graph TD
    subgraph "UI Layer"
        DBN_Screen["DBnomicsScreen"]
        Econ_Panel["FredPanel / WorldBankPanel"]
        Econ_Base["EconPanelBase"]
    end

    subgraph "Application Layer"
        DBN_Svc["DBnomicsService"]
        Econ_Svc["EconomicsService"]
        DataHub["DataHub"]
    end

    subgraph "Infrastructure Layer"
        PythonRunner["PythonRunner"]
        HttpClient["HttpClient"]
        Cache["CacheManager"]
    end

    subgraph "External Providers"
        FRED_API["FRED API"]
        DBN_API["DBnomics API"]
        WB_API["World Bank / IMF / OECD"]
    end

    DBN_Screen -- "fetch_series()" --> DBN_Svc
    Econ_Panel -- "execute()" --> Econ_Svc
    
    DBN_Svc -- "GET" --> HttpClient
    Econ_Svc -- "run(script.py)" --> PythonRunner
    
    HttpClient --> DBN_API
    PythonRunner --> FRED_API
    PythonRunner --> WB_API
    
    DBN_Svc -- "publish(dbnomics:*)" --> DataHub
    Econ_Svc -- "publish(econ:*)" --> DataHub
    
    DataHub -- "TopicUpdate" --> DBN_Screen
    DataHub -- "TopicUpdate" --> Econ_Panel
```

**Sources:** [fincept-qt/src/services/economics/EconomicsService.cpp:1-50](), [fincept-qt/src/services/dbnomics/DBnomicsService.h:14-22](), [fincept-qt/src/screens/dbnomics/DBnomicsScreen.h:22-25]()

---

## EconomicsService & Generic Integration

`EconomicsService` acts as the primary orchestrator for most macro sources. It utilizes `PythonRunner` to execute specialized scripts that normalize data from various upstream APIs into a standard JSON format.

### Key Implementation Details
- **Topic Convention**: Publishes to `econ:<source_id>:<request_id>` [fincept-qt/src/services/economics/EconomicsService.cpp:132-134]().
- **Caching**: Implements a TTL-based cache via `CacheManager` with a default of 1 hour for economic data [fincept-qt/src/services/economics/EconomicsService.cpp:171-174]().
- **Replay Mechanism**: Stores `DispatchRecord` objects to allow the `DataHub` to request a `refresh()` of specific topics [fincept-qt/src/services/economics/EconomicsService.cpp:39-41]().

### Specialized Python Fetchers
| Script | Source | Capabilities |
| :--- | :--- | :--- |
| `fred_data.py` | FRED | Series search, observations, metadata, categories [fincept-qt/scripts/fred_data.py:67-124](). |
| `fred_economic_data.py` | FRED Extended | Yield curves, money supply, financial stress indices [fincept-qt/scripts/fred_economic_data.py:148-162](). |

**Sources:** [fincept-qt/src/services/economics/EconomicsService.cpp:35-128](), [fincept-qt/scripts/fred_data.py:1-20]()

---

## DBnomics Integration

The DBnomics integration is a first-class citizen with its own dedicated service and complex UI suite, providing access to millions of series from providers like the **BIS**, **ECB**, **Eurostat**, and **OECD**.

### DBnomicsService Architecture
`DBnomicsService` implements the `Producer` interface for the `dbnomics:*` topic family [fincept-qt/src/services/dbnomics/DBnomicsService.h:20-22](). It features built-in debouncing for search operations to prevent API flooding during user typing:
- **Series Search Debounce**: 400ms interval [fincept-qt/src/services/dbnomics/DBnomicsService.h:66]().
- **Global Search Debounce**: 400ms interval [fincept-qt/src/services/dbnomics/DBnomicsService.cpp:29-33]().

### DBnomicsScreen Components
The UI is divided into three main functional areas:
1. **DBnomicsSelectionPanel**: A multi-stage selection interface (Provider → Dataset → Series) with asynchronous loading and search filtering [fincept-qt/src/screens/dbnomics/DBnomicsSelectionPanel.cpp:88-115]().
2. **DBnomicsChartWidget**: A specialized visualization component supporting `Line`, `Area`, `Bar`, and `Scatter` chart types [fincept-qt/src/screens/dbnomics/DBnomicsChartWidget.h:18-25]().
3. **DBnomicsDataTable**: A tabular view for precise data inspection and CSV export [fincept-qt/src/screens/dbnomics/DBnomicsDataTable.cpp:53-86]().

### Natural Language to Code Entity Mapping: DBnomics

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        P1["Data Provider (e.g. IMF)"]
        P2["Dataset Selection"]
        P3["Time Series Data"]
        P4["Observation Table"]
    end

    subgraph "Code Entities"
        C1["DbnProvider struct"]
        C2["DbnDataset struct"]
        C3["DbnDataPoint struct"]
        C4["DBnomicsDataTable class"]
        S1["DBnomicsService::fetch_providers()"]
        S2["DBnomicsService::fetch_datasets()"]
    end

    P1 --- C1
    P2 --- C2
    P3 --- C3
    P4 --- C4
    P1 --- S1
    P2 --- S2
```

**Sources:** [fincept-qt/src/services/dbnomics/DBnomicsModels.h:11-38](), [fincept-qt/src/services/dbnomics/DBnomicsService.cpp:39-85](), [fincept-qt/src/screens/dbnomics/DBnomicsDataTable.h:14-17]()

---

## EconPanelBase Hierarchy

To ensure a consistent UI/UX across diverse economic sources, Fincept uses an inheritance hierarchy based on `EconPanelBase`.

```mermaid
classDiagram
    class EconPanelBase {
        #build_base_ui()
        #show_loading()
        #display(data)
        *on_fetch()
    }
    EconPanelBase <|-- FredPanel
    EconPanelBase <|-- WorldBankPanel
    EconPanelBase <|-- ImfPanel
    EconPanelBase <|-- WtoPanel
    EconPanelBase <|-- BeaPanel
    EconPanelBase <|-- UnescoPanel
    EconPanelBase <|-- EiaPanel

    FredPanel : +on_result()
    FredPanel : -preset_combo_
```

### FredPanel Implementation
`FredPanel` provides a user-friendly interface for Federal Reserve data, including a preset system for common indicators like **Real GDP (GDPC1)** and **Unemployment Rate (UNRATE)** [fincept-qt/src/screens/economics/panels/EconomicsPresets.h:18-40](). It handles FRED-specific error codes and displays them via `on_service_error` [fincept-qt/src/screens/dbnomics/DBnomicsScreen.cpp:46]().

**Sources:** [fincept-qt/src/screens/economics/panels/EconPanelBase.h:1-30](), [fincept-qt/src/screens/economics/panels/FredPanel.cpp:1-50](), [fincept-qt/src/screens/economics/panels/EconomicsPresets.h:1-50]()

---

## DataHub Integration (econ:* Topics)

Economic data is integrated into the global `DataHub` system, allowing other terminal components (like AI Agents or Workflow Nodes) to consume macro data seamlessly.

### Topic Structure and Policy
- **Topic Pattern**: `econ:<source>:<id>`
- **TTL**: 1 Hour (Economic data is low-frequency) [fincept-qt/src/services/economics/EconomicsService.cpp:171]().
- **Min Interval**: 60 Seconds [fincept-qt/src/services/economics/EconomicsService.cpp:172]().

### Workflow Node Integration
The `market.get_historical` and `market.get_quote` nodes in the Workflow Builder utilize `PythonRunner` to fetch data, which can be extended for economic series using similar patterns [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:51-97]().

### Natural Language to Code Entity Mapping: DataHub Flows

```mermaid
graph LR
    subgraph "Domain Concepts"
        D1["Economic Update"]
        D2["Data Expiry"]
        D3["Source Refresh"]
    end

    subgraph "DataHub Entities"
        E1["Topic: 'econ:fred:GDPC1'"]
        E2["TopicPolicy::ttl_ms"]
        E3["Producer::refresh()"]
        E4["EconomicsService::refresh()"]
    end

    D1 --- E1
    D2 --- E2
    D3 --- E3
    E3 --- E4
```

**Sources:** [fincept-qt/src/services/economics/EconomicsService.cpp:166-175](), [fincept-qt/src/services/workflow/nodes/MarketDataNodes.cpp:1-50]()

---

# Page: Government & Regional Data

# Government & Regional Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/packaging/linux/fincept-terminal.appdata.xml](fincept-qt/packaging/linux/fincept-terminal.appdata.xml)
- [fincept-qt/scripts/bcb_data.py](fincept-qt/scripts/bcb_data.py)
- [fincept-qt/scripts/bnm_data.py](fincept-qt/scripts/bnm_data.py)
- [fincept-qt/scripts/bnr_data.py](fincept-qt/scripts/bnr_data.py)
- [fincept-qt/scripts/boc_data.py](fincept-qt/scripts/boc_data.py)
- [fincept-qt/scripts/boi_data.py](fincept-qt/scripts/boi_data.py)
- [fincept-qt/scripts/cnb_data.py](fincept-qt/scripts/cnb_data.py)
- [fincept-qt/scripts/hnb_data.py](fincept-qt/scripts/hnb_data.py)
- [fincept-qt/scripts/ilostat_data.py](fincept-qt/scripts/ilostat_data.py)
- [fincept-qt/scripts/mnb_data.py](fincept-qt/scripts/mnb_data.py)
- [fincept-qt/src/screens/economics/panels/CftcPanel.cpp](fincept-qt/src/screens/economics/panels/CftcPanel.cpp)
- [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp](fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp)
- [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.h](fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.h)
- [fincept-qt/src/screens/gov_data/GovDataCongressPanel.cpp](fincept-qt/src/screens/gov_data/GovDataCongressPanel.cpp)
- [fincept-qt/src/screens/gov_data/GovDataFrancePanel.cpp](fincept-qt/src/screens/gov_data/GovDataFrancePanel.cpp)
- [fincept-qt/src/screens/gov_data/GovDataHKPanel.cpp](fincept-qt/src/screens/gov_data/GovDataHKPanel.cpp)
- [fincept-qt/src/screens/gov_data/GovDataProviderPanel.cpp](fincept-qt/src/screens/gov_data/GovDataProviderPanel.cpp)

</details>



## Purpose and Scope

This document details the architecture and implementation of government and regional data integration within Fincept Terminal. The system provides access to official statistics, central bank data, legislative tracking, and regional economic indicators across multiple jurisdictions including Australia, Hong Kong, France, Brazil, Malaysia, and various European and Middle Eastern nations.

Data is fetched via specialized Python scripts (central bank wrappers) and C++ panel classes, with real-time distribution managed through the `govdata:*` DataHub topic family.

**Sources:** [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp:1-50](), [fincept-qt/scripts/hnb_data.py:1-38](), [fincept-qt/scripts/bcb_data.py:1-40]()

---

## System Architecture & Data Flow

The Government Data subsystem utilizes a hybrid architecture where UI panels in C++ interact with a specialized `GovDataService` which dispatches execution to regional Python wrappers via the `PythonRunner`.

### Component Association Map

This diagram bridges the Natural Language concepts to the specific C++ and Python entities responsible for data retrieval and display.

```mermaid
graph TB
    subgraph "UI Space (C++/Qt)"
        GDS["GovDataScreen"]
        AU_P["GovDataAustraliaPanel"]
        HK_P["GovDataHKPanel"]
        FR_P["GovDataFrancePanel"]
        GDP_P["GovDataProviderPanel"]
    end

    subgraph "Logic Space (Services)"
        Service["GovDataService"]
        PyRunner["PythonRunner"]
    end

    subgraph "Code Entity Space (Scripts)"
        BCB["bcb_data.py (Brazil)"]
        BNM["bnm_data.py (Malaysia)"]
        ILO["ilostat_data.py (Labour)"]
        BOC["boc_data.py (Canada)"]
    end

    GDS --> AU_P
    GDS --> HK_P
    AU_P --> Service
    Service --> PyRunner
    PyRunner -- "executes" --> BCB
    PyRunner -- "executes" --> BNM
    PyRunner -- "executes" --> ILO
    PyRunner -- "executes" --> BOC
```

**Sources:** [fincept-qt/src/screens/gov_data/GovDataProviderPanel.cpp:109-130](), [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp:29-37](), [fincept-qt/scripts/bcb_data.py:130-140]()

---

## Regional Central Bank Wrappers

The terminal includes a suite of Python scripts designed to interface with national central bank APIs, normalizing various protocols (REST, SOAP, SDMX, XML) into a standard JSON format for the terminal's C++ infrastructure.

### Supported Institutions & Protocols

| Script | Institution | Primary Protocol | Key Data Points |
| :--- | :--- | :--- | :--- |
| `hnb_data.py` | Croatian National Bank | REST (JSON) | EUR exchange rates, bulletin numbers [fincept-qt/scripts/hnb_data.py:48-52]() |
| `boi_data.py` | Bank of Israel | SDMX / JSON | ILS rates, effective exchange rate index [fincept-qt/scripts/boi_data.py:46-67]() |
| `boc_data.py` | Bank of Canada | Valet REST API | CAD rates, CORRA, Policy rate [fincept-qt/scripts/boc_data.py:51-81]() |
| `mnb_data.py` | National Bank of Hungary | SOAP 1.1 (XML) | HUF rates (normalised for JPY/KRW/IDR) [fincept-qt/scripts/mnb_data.py:45-51]() |
| `bnr_data.py` | National Bank of Romania | XML | RON reference rates, gold (XAU) prices [fincept-qt/scripts/bnr_data.py:36-42]() |
| `cnb_data.py` | Czech National Bank | REST (JSON) | CZK fixings, PRIBOR, CZEONIA [fincept-qt/scripts/cnb_data.py:50-65]() |
| `bcb_data.py` | Banco Central do Brasil | SGS REST API | Selic rate, IPCA inflation, USD/BRL [fincept-qt/scripts/bcb_data.py:51-90]() |
| `bnm_data.py` | Bank Negara Malaysia | Open API (JSON) | MYR rates, OPR policy rate, KLIBOR [fincept-qt/scripts/bnm_data.py:43-61]() |

**Sources:** [fincept-qt/scripts/hnb_data.py:1-25](), [fincept-qt/scripts/bcb_data.py:1-40](), [fincept-qt/scripts/bnm_data.py:1-33]()

### Data Normalization Logic

The wrappers handle complex regional formatting, such as comma-decimal separators and unit multipliers.

*   **Decimal Normalization:** Scripts like `hnb_data.py` and `mnb_data.py` convert comma-based decimal strings (e.g., "379,08") to standard floats using `replace(",", ".")` [fincept-qt/scripts/hnb_data.py:111-119](), [fincept-qt/scripts/mnb_data.py:127-135]().
*   **Unit Multipliers:** Currencies like JPY, KRW, and IDR are often quoted per 100 units. Wrappers for Romania (`bnr_data.py`), Hungary (`mnb_data.py`), and Malaysia (`bnm_data.py`) automatically divide by the `multiplier` or `unit` attribute to provide a "per 1 unit" rate [fincept-qt/scripts/bnr_data.py:109-116](), [fincept-qt/scripts/mnb_data.py:146-152](), [fincept-qt/scripts/bnm_data.py:116-121]().

---

## Government Data Panels

UI panels located in `src/screens/gov_data/` provide specialized views for different regional and legislative data. The `GovDataProviderPanel` serves as a base component providing shared styling and toolbar functionality.

### Implementation Classes

| Class | Purpose | Implementation File |
| :--- | :--- | :--- |
| `GovDataProviderPanel` | Shared base for gov data panels | `GovDataProviderPanel.cpp` [fincept-qt/src/screens/gov_data/GovDataProviderPanel.cpp:109-130]() |
| `GovDataAustraliaPanel` | Australian economic and regional stats | `GovDataAustraliaPanel.cpp` [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp:29-37]() |
| `GovDataHKPanel` | Hong Kong Monetary Authority data | `GovDataHKPanel.cpp` |
| `GovDataFrancePanel` | INSEE and French treasury data | `GovDataFrancePanel.cpp` |
| `GovDataCongressPanel` | US Congressional legislative tracking | `GovDataCongressPanel.cpp` |

**Sources:** [fincept-qt/src/screens/gov_data/GovDataProviderPanel.cpp:33-105](), [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp:48-141]()

### Regional Data Flow (C++ to Python)

The following diagram illustrates how a UI request for Brazil's Selic rate flows through the system using the specific code entities involved.

```mermaid
sequenceDiagram
    participant UI as GovDataScreen
    participant GDS as GovDataService
    participant PR as PythonRunner
    participant Script as bcb_data.py
    participant DH as DataHub

    UI->>GDS: requestData("BR", "selic_target")
    GDS->>PR: execute("bcb_data.py", ["--series", "432"])
    PR->>Script: BCBWrapper().get_series(432)
    Script->>Script: _get("bcdata.sgs.432/dados")
    Script-->>PR: JSON Output
    PR-->>GDS: emit result_ready(json)
    GDS->>DH: publish("govdata:br:selic", data)
    DH-->>UI: update_ui()
```

**Sources:** [fincept-qt/scripts/bcb_data.py:130-150](), [fincept-qt/src/screens/gov_data/GovDataProviderPanel.cpp:126-130](), [fincept-qt/src/screens/gov_data/GovDataAustraliaPanel.cpp:33-35]()

---

## DataHub Topics: govdata:*

The `govdata` topic family organizes regional data by ISO country code and data type.

| Topic Pattern | Description | Typical Payload |
| :--- | :--- | :--- |
| `govdata:au:*` | Australian Government Data | Economic indicators, regional stats |
| `govdata:br:selic` | Brazil Central Bank Rates | Selic target and daily rates [fincept-qt/scripts/bcb_data.py:61-62]() |
| `govdata:ca:rates` | Bank of Canada Rates | CORRA, Policy rate, T-Bills [fincept-qt/scripts/boc_data.py:69-75]() |
| `govdata:my:klibor` | Malaysia Interest Rates | KLIBOR and Base rates [fincept-qt/scripts/bnm_data.py:18-19]() |
| `govdata:cz:pribor` | Czech PRIBOR Rates | 1D, 1W, 3M, 12M fixings [fincept-qt/scripts/cnb_data.py:24-29]() |
| `govdata:us:congress` | US Legislative Data | Bill status, sponsor info |

**Sources:** [fincept-qt/scripts/bcb_data.py:59-90](), [fincept-qt/scripts/bnm_data.py:13-30](), [fincept-qt/scripts/cnb_data.py:11-38]()

---

## International Labour Statistics (ILOSTAT)

The terminal integrates the ILOSTAT SDMX API for global labor market intelligence via `ilostat_data.py`.

*   **Indicators:** Employment-to-population ratios (`EMP_DWAP_SEX_AGE_RT`), unemployment rates (`UNE_DEAP_SEX_AGE_RT`), and mean hourly earnings [fincept-qt/scripts/ilostat_data.py:66-98]().
*   **Country Groups:** Pre-defined groups for G7, G20, and EU countries to facilitate cross-regional comparison [fincept-qt/scripts/ilostat_data.py:118-121]().
*   **Protocol:** Uses SDMX-CSV with labels for efficient parsing into DataHub topics [fincept-qt/scripts/ilostat_data.py:19-21]().

**Sources:** [fincept-qt/scripts/ilostat_data.py:1-121]()

---

# Page: Prediction Markets & Alternative Data

# Prediction Markets & Alternative Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/prediction_kalshi.py](fincept-qt/scripts/prediction_kalshi.py)
- [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp](fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp)
- [fincept-qt/src/screens/polymarket/ExchangePresentation.cpp](fincept-qt/src/screens/polymarket/ExchangePresentation.cpp)
- [fincept-qt/src/screens/polymarket/ExchangePresentation.h](fincept-qt/src/screens/polymarket/ExchangePresentation.h)
- [fincept-qt/src/screens/polymarket/PolymarketActivityFeed.cpp](fincept-qt/src/screens/polymarket/PolymarketActivityFeed.cpp)
- [fincept-qt/src/screens/polymarket/PolymarketActivityFeed.h](fincept-qt/src/screens/polymarket/PolymarketActivityFeed.h)
- [fincept-qt/src/screens/polymarket/PolymarketBrowsePanel.cpp](fincept-qt/src/screens/polymarket/PolymarketBrowsePanel.cpp)
- [fincept-qt/src/screens/polymarket/PolymarketBrowsePanel.h](fincept-qt/src/screens/polymarket/PolymarketBrowsePanel.h)
- [fincept-qt/src/screens/polymarket/PolymarketCommandBar.cpp](fincept-qt/src/screens/polymarket/PolymarketCommandBar.cpp)
- [fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp](fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp)
- [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp](fincept-qt/src/screens/polymarket/PolymarketScreen.cpp)
- [fincept-qt/src/services/equity/MarketSentimentService.cpp](fincept-qt/src/services/equity/MarketSentimentService.cpp)
- [fincept-qt/src/services/equity/MarketSentimentSupport.cpp](fincept-qt/src/services/equity/MarketSentimentSupport.cpp)
- [fincept-qt/src/services/equity/MarketSentimentSupport.h](fincept-qt/src/services/equity/MarketSentimentSupport.h)
- [fincept-qt/src/services/workflow/NodeRegistry.cpp](fincept-qt/src/services/workflow/NodeRegistry.cpp)
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp](fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp)
- [fincept-qt/src/services/workflow/nodes/DataSourceNodes.h](fincept-qt/src/services/workflow/nodes/DataSourceNodes.h)

</details>



This page documents the integration of prediction markets (Polymarket, Kalshi) and alternative data sources (Adanos Market Sentiment, satellite imagery, etc.) within Fincept Terminal. These integrations provide non-traditional alpha signals and event-driven probability data directly to the research and trading workflows.

## Prediction Market Architecture

The prediction market system is designed around a unified data model that abstracts the differences between binary options (Kalshi) and automated market maker (AMM) based outcome tokens (Polymarket). The `PredictionExchangeRegistry` manages the available adapters and their lifecycles.

**Diagram: Prediction Market Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMkt["'Will Bitcoin hit $100k?'"]
        UserEvent["'2024 Presidential Election'"]
        UserProb["'65% Chance'"]
    end

    subgraph "Code Entity Space (C++/Qt)"
        MktType["prediction::PredictionMarket (struct)"]
        EvtType["prediction::PredictionEvent (struct)"]
        AdapInterface["prediction::PredictionExchangeAdapter (class)"]
        
        subgraph "Polymarket Implementation"
            PolySvc["services::polymarket::PolymarketService (class)"]
            PolyAdap["services::prediction::PolymarketAdapter (class)"]
            PolyCLOB["PolymarketOrderBook (class)"]
        end

        subgraph "Kalshi Implementation"
            KalshiAdap["services::prediction::KalshiAdapter (class)"]
            KalshiREST["KalshiRestClient (class)"]
            KalshiWS["KalshiWsClient (class)"]
        end
    end

    UserMkt --> MktType
    UserEvent --> EvtType
    UserProb --> MktType
    
    MktType --> PolyAdap
    MktType --> KalshiAdap
    EvtType --> PolySvc
    AdapInterface --> PolyAdap
    AdapInterface --> KalshiAdap
```
**Sources:** [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp:14-19](), [fincept-qt/src/screens/polymarket/PolymarketActivityFeed.h:12-15](), [fincept-qt/src/screens/polymarket/PolymarketBrowsePanel.h:18-20]()

### Polymarket Integration
Polymarket data is consumed via three distinct endpoints: Gamma (Metadata), CLOB (Order Book), and Data (History/Analytics).

*   **PolymarketScreen**: The main entry point that orchestrates the `PolymarketBrowsePanel`, `PolymarketOrderBook`, and `PolymarketPriceChart` [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp:37-53]().
*   **PolymarketService**: Handles asynchronous REST requests to Polymarket's Gamma and CLOB APIs.
*   **PolymarketAdapter**: Implements the `PredictionExchangeAdapter` interface, mapping Polymarket-specific JSON payloads to the unified `PredictionMarket` and `PredictionTrade` types.

### Kalshi Adapter
Kalshi is integrated via a specialized adapter that maps its binary contract structure (prices in cents) to the terminal's unified 0.0–1.0 probability scale.

*   **KalshiAdapter**: High-level adapter that manages the REST and WebSocket clients [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp:18-18]().
*   **ExchangePresentation**: A UI metadata structure that adjusts the terminal's display. For example, it formats prices as "52¢" for Polymarket but "$0.52" for Kalshi [fincept-qt/src/screens/polymarket/ExchangePresentation.cpp:21-33]().
*   **Status Mapping**: The presentation layer maps Kalshi-specific statuses (`settled`, `closed`, `paused`, `open`, `unopened`) to standard UI badges [fincept-qt/src/screens/polymarket/ExchangePresentation.cpp:52-95]().

**Sources:** [fincept-qt/src/screens/polymarket/ExchangePresentation.cpp:113-157](), [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp:96-108]()

## Alternative Data Connectors

The terminal supports alternative data providers through a dynamic `NodeRegistry` system that allows data sources to be used within visual workflows.

### Adanos Market Sentiment
Adanos is a primary alternative data source that aggregates sentiment from Reddit, X (Twitter), news, and Polymarket.

**Diagram: Sentiment Data Flow**

```mermaid
sequenceDiagram
    participant UI as PolymarketDetailPanel
    participant Svc as MarketSentimentService
    participant API as api.adanos.org
    participant Cache as CacheManager

    UI->>Svc: fetch_snapshot(symbol)
    Svc->>Cache: has(cache_key)?
    alt "In Cache"
        Cache-->>Svc: cached_json
        Svc-->>UI: snapshot_loaded(snapshot)
    else "Cache Miss"
        Svc->>API: GET /reddit/stocks/v1/compare
        Svc->>API: GET /x/stocks/v1/compare
        Svc->>API: GET /news/stocks/v1/compare
        Svc->>API: GET /polymarket/stocks/v1/compare
        API-->>Svc: QJsonObject (buzz, bullish_pct)
        Svc->>Svc: compute_source_alignment()
        Svc->>Cache: put(snapshot)
        Svc-->>UI: snapshot_loaded(snapshot)
    end
```
**Sources:** [fincept-qt/src/services/equity/MarketSentimentService.cpp:20-40](), [fincept-qt/src/services/equity/MarketSentimentService.cpp:84-122](), [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:51-53]()

**Implementation Details:**
*   **MarketSentimentService**: A singleton managing network requests to `https://api.adanos.org` [fincept-qt/src/services/equity/MarketSentimentService.cpp:20-20](). It performs concurrent requests for multiple sources (Reddit, X, News, Polymarket) and aggregates them into a single `MarketSentimentSnapshot` [fincept-qt/src/services/equity/MarketSentimentService.cpp:115-168]().
*   **Source Alignment**: The service calculates whether sources are `aligned`, `mixed`, or `divergent` based on the spread of bullish percentages [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:98-124]().
*   **Connector Integration**: Adanos is registered as a data source provider (`adanos-market-sentiment`) allowing it to be configured in the Data Sources settings [fincept-qt/src/services/equity/MarketSentimentSupport.h:10-10]().

### Workflow Integration
Alternative data sources are exposed as nodes in the visual workflow editor via `DataSourceNodes`.

*   **Dynamic Node Registration**: The `register_datasource_nodes` function iterates through the `ConnectorRegistry` and creates node types for each connector (e.g., `datasource.yahoo-finance`, `datasource.alpha-vantage`) [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:25-80]().
*   **Parameter Mapping**: Connector fields are mapped to node parameters (e.g., `FieldType::Number` to `number`, `FieldType::Checkbox` to `boolean`) [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:46-76]().
*   **Execution**: When a data source node executes, it retrieves the saved connection from `DataSourceRepository` and runs the corresponding Python script (e.g., `yfinance_data.py`) via `PythonRunner` [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:92-143]().

**Sources:** [fincept-qt/src/services/workflow/nodes/DataSourceNodes.cpp:115-138](), [fincept-qt/src/screens/node_editor/properties/ParameterWidgets.cpp:35-50]()

## DataHub Topics

Prediction and alternative data are broadcast over the `DataHub` using the following topic patterns:

| Topic Pattern | Description | Payload Type |
| :--- | :--- | :--- |
| `prediction:polymarket:market:*` | Individual Polymarket contract updates | `PredictionMarket` |
| `prediction:kalshi:market:*` | Kalshi contract price/status updates | `PredictionMarket` |
| `prediction:sentiment:symbol:*` | Adanos sentiment snapshot for a ticker | `MarketSentimentSnapshot` |
| `prediction:orderbook:asset:*` | Real-time L2 book for prediction tokens | `OrderBook` |

## UI Components

### PolymarketDetailPanel
A complex multi-tab widget that displays market details.
*   **Tabs**: Includes Overview, Order Book, Chart, Trade, Trades (Activity Feed), Holders, Comments, and Related [fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp:47-58]().
*   **Overview Page**: Displays high-level stats like Volume, Liquidity, Open Interest, and End Date using a specialized `make_stat_in` layout helper [fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp:141-176]().
*   **Sub-widgets**: Orchestrates `PolymarketOrderBook`, `PolymarketPriceChart`, and `PolymarketActivityFeed` [fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp:67-80]().

### PolymarketActivityFeed
A `QTableWidget` based view showing recent trades. It supports real-time updates via `append_trade` which keeps a rolling buffer of 200 trades [fincept-qt/src/screens/polymarket/PolymarketActivityFeed.h:20-25]().

### PolymarketBrowsePanel
A `QListView` component for browsing markets and events. It uses a custom model (`PolymarketMarketCardModel`) and delegate to render market "cards" with probability and volume information [fincept-qt/src/screens/polymarket/PolymarketBrowsePanel.h:54-56]().

**Sources:** [fincept-qt/src/screens/polymarket/PolymarketDetailPanel.cpp:25-34](), [fincept-qt/src/screens/polymarket/PolymarketScreen.cpp:127-162]()

---

# Page: Trading Engine

# Trading Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/trading/brokers/aliceblue/AliceBlueBroker.cpp](fincept-qt/src/trading/brokers/aliceblue/AliceBlueBroker.cpp)
- [fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp](fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp)
- [fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp](fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp)
- [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp](fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp)
- [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp](fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp)
- [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h](fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h)
- [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp](fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp)
- [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h](fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h)
- [fincept-qt/src/trading/brokers/tradier/TradierBroker.cpp](fincept-qt/src/trading/brokers/tradier/TradierBroker.cpp)
- [fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp](fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp)
- [fincept-qt/src/trading/instruments/InstrumentService.cpp](fincept-qt/src/trading/instruments/InstrumentService.cpp)

</details>



## Purpose and Scope

The Fincept Terminal Trading Engine is a unified C++20/Qt6 architecture designed to handle high-performance trading across multiple asset classes and execution environments. It provides a consistent interface for paper trading, live broker connectivity (equities, options, futures), and cryptocurrency exchanges.

The engine abstracts away the complexities of different broker protocols (REST, WebSockets, OAuth2, and custom session-based gateways) and provides a centralized management system for orders, positions, and account balances via a standardized `BrokerInterface` [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h:24-24]().

**Child Pages:**
- **[Broker Integration & Unified Trading](#7.1)**: Detail on the `BrokerInterface` abstraction, `BrokerRegistry`, and 20+ supported live brokers (Zerodha, IBKR, Fyers, Dhan, etc.).
- **[Crypto Trading](#7.2)**: Documentation for the `CryptoTradingScreen`, `ExchangeService` WebSocket sessions, and `CryptoCenterScreen`.
- **[Paper Trading & Order Matching](#7.3)**: Overview of the local `OrderMatcher`, virtual portfolio management, and the `PaperTrading` engine.

---

## High-Level Architecture

The Trading Engine follows a decoupled architecture where the UI communicates with services, which in turn delegate execution to specific broker or exchange adapters.

```mermaid
graph TB
    subgraph "UI Layer"
        EQ["EquityTradingScreen<br/>src/screens/equity_trading/"]
        CRY["CryptoTradingScreen<br/>src/screens/crypto_trading/"]
        PORT["PortfolioScreen<br/>src/screens/portfolio/"]
    end

    subgraph "Service Layer"
        UT["UnifiedTrading Facade<br/>trading/UnifiedTrading.h"]
        ES["ExchangeService<br/>trading/ExchangeService.h"]
        DSM["DataStreamManager<br/>trading/DataStreamManager.h"]
        INS["InstrumentService<br/>trading/instruments/InstrumentService.h"]
    end

    subgraph "Execution Layer"
        BR["BrokerRegistry<br/>BrokerInterface Implementations"]
        ESM["ExchangeSessionManager<br/>Crypto WS/REST Sessions"]
        PT["PaperTrading Engine<br/>OrderMatcher & PtPortfolio"]
    end

    subgraph "Data Persistence"
        DB["SQLite Database<br/>storage/sqlite/Database.h"]
        SEC["SecureStorage<br/>API Keys & Credentials"]
        REP["InstrumentRepository<br/>trading/instruments/InstrumentRepository.h"]
    end

    EQ --> UT
    CRY --> ES
    PORT --> DSM
    UT --> INS

    UT --> BR
    UT --> PT
    ES --> ESM
    ES --> PT
    
    BR --> SEC
    PT --> DB
    ESM --> SEC
    INS --> REP
```

**Diagram: Trading Engine Component Mapping**

This diagram maps high-level trading concepts to specific code entities. UI screens like `EquityTradingScreen` [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:71-85]() use the `UnifiedTrading` facade to route orders. The `InstrumentService` [fincept-qt/src/trading/instruments/InstrumentService.cpp:43-43]() acts as the master resolver for broker-specific security IDs and tokens, ensuring that a symbol like "RELIANCE" is correctly mapped to "NSE:RELIANCE-EQ" for Fyers [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:26-30]() or a numeric `conid` for IBKR [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp:191-197]().

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.cpp:1-15](), [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:26-30](), [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp:191-197](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:71-85]()

---

## Unified Execution Flow

The terminal treats live trading and paper trading as swappable execution modes. The `EquityTradingScreen` supports a mode toggle that reroutes order execution from external APIs to the internal `OrderMatcher`.

### Order Routing Logic

| Component | Responsibility | Code Reference |
|-----------|----------------|----------------|
| `UnifiedTrading` | Facade for multi-broker equity/options execution. | `trading/UnifiedTrading.h` |
| `InstrumentService` | Resolves symbols to broker-specific tokens and manages master contracts. | [fincept-qt/src/trading/instruments/InstrumentService.cpp:43-43]() |
| `BrokerHttp` | Singleton for making authenticated REST requests to broker APIs. | [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:96-96]() |
| `OrderMatcher` | Local engine that simulates fills against real-time price data. | [fincept-qt/src/trading/ExchangeService.cpp:13-14]() |

### Instrument Normalization
A critical function of the Trading Engine is symbol normalization. Brokers have vastly different naming conventions (e.g., AngelOne uses numeric tokens, Saxo uses UIC codes, and IBKR uses contract IDs). The `InstrumentService` handles these mappings using specialized parsers like `ZerodhaInstrumentParser` and `FyersInstrumentParser` [fincept-qt/src/trading/instruments/InstrumentService.cpp:6-14]().

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.cpp:43-205](), [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp:28-34](), [fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp:77-85]()

---

## Core Trading Subsystems

### 1. Broker Integration & Live Trading
The terminal supports 20+ brokers. Each implementation inherits from `IBroker` and implements methods for `place_order`, `get_positions`, and `exchange_token`.
* **Zerodha**: Implements complex `AutoLogin` with TOTP generation [fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp:62-65]().
* **IBKR**: Connects via a local Client Portal Gateway at `https://localhost:5000` [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h:20-20]().
* **AngelOne**: Features auto-generating 6-digit TOTP from base32 secrets [fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp:119-122]().

For details, see [Broker Integration & Unified Trading](#7.1).

### 2. Crypto Trading
The crypto subsystem is powered by `ExchangeSessionManager`, which manages individual `ExchangeSession` instances. It handles real-time data ingestion and order execution for major crypto exchanges.

For details, see [Crypto Trading](#7.2).

### 3. Paper Trading & Simulation
The `PaperTrading` system uses the `OrderMatcher` singleton to simulate execution. It listens to market data topics on the `DataHub` and matches pending virtual orders when price triggers are hit.

For details, see [Paper Trading & Order Matching](#7.3).

---

## Initialization and Lifecycle

The trading engine components are initialized in `main.cpp` during the application startup sequence.

```mermaid
sequenceDiagram
    participant M as main.cpp
    participant DH as DataHub
    participant IS as InstrumentService
    participant SR as SymbolResolver
    participant DSM as DataStreamManager

    M->>DH: register_metatypes()
    M->>IS: Initialize Instrument Database
    Note over IS: Registers Zerodha, Fyers, Dhan sources
    IS->>SR: register_source()
    M->>DSM: start_all_active()
```

**Diagram: Trading Engine Initialization Sequence**

1. **Meta-type Registration**: Ensures trading payloads (QuoteData, OrderData) can be passed through Qt's signal/slot system [fincept-qt/src/app/main.cpp:137-141]().
2. **Instrument Service**: Loads the local SQLite database for instruments and registers built-in sources (Zerodha, Fyers, Dhan) with the `SymbolResolver` [fincept-qt/src/trading/instruments/InstrumentService.cpp:205-212]().
3. **Data Streams**: `DataStreamManager` restores active account connections from the previous session [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:147-148]().

**Sources:** [fincept-qt/src/app/main.cpp:137-156](), [fincept-qt/src/trading/instruments/InstrumentService.cpp:205-215](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:130-148]()

---

## Session Persistence

The `SessionManager` and `ScreenStateManager` ensure that the trading environment (selected symbols, active accounts, and chart layouts) is preserved across restarts.

- `save_state()`: Captures the current account ID and selected symbol [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:93-103]().
- `restore_state()`: Re-establishes the UI state and resumes data streams upon screen visibility [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:105-124]().

**Sources:** [fincept-qt/src/core/session/SessionManager.h:22-28](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:93-124]()

---

# Page: Broker Integration & Unified Trading

# Broker Integration & Unified Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/packaging/linux/AppImageBuilder.yml](fincept-qt/packaging/linux/AppImageBuilder.yml)
- [fincept-qt/src/mcp/McpClient.cpp](fincept-qt/src/mcp/McpClient.cpp)
- [fincept-qt/src/services/updater/UpdateService.h](fincept-qt/src/services/updater/UpdateService.h)
- [fincept-qt/src/storage/sqlite/Database.h](fincept-qt/src/storage/sqlite/Database.h)
- [fincept-qt/src/trading/brokers/aliceblue/AliceBlueBroker.cpp](fincept-qt/src/trading/brokers/aliceblue/AliceBlueBroker.cpp)
- [fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp](fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp)
- [fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp](fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp)
- [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp](fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp)
- [fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp](fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp)
- [fincept-qt/src/trading/brokers/groww/GrowwBroker.h](fincept-qt/src/trading/brokers/groww/GrowwBroker.h)
- [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp](fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp)
- [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h](fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h)
- [fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp](fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp)
- [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp](fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp)
- [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h](fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h)
- [fincept-qt/src/trading/brokers/tradier/TradierBroker.cpp](fincept-qt/src/trading/brokers/tradier/TradierBroker.cpp)
- [fincept-qt/src/trading/brokers/upstox/UpstoxBroker.cpp](fincept-qt/src/trading/brokers/upstox/UpstoxBroker.cpp)
- [fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp](fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp)
- [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp](fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp)
- [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.h](fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.h)
- [fincept-qt/src/trading/instruments/InstrumentRepository.cpp](fincept-qt/src/trading/instruments/InstrumentRepository.cpp)
- [fincept-qt/src/trading/instruments/InstrumentRepository.h](fincept-qt/src/trading/instruments/InstrumentRepository.h)
- [fincept-qt/src/trading/instruments/InstrumentService.cpp](fincept-qt/src/trading/instruments/InstrumentService.cpp)
- [fincept-qt/src/trading/instruments/InstrumentService.h](fincept-qt/src/trading/instruments/InstrumentService.h)
- [fincept-qt/src/ui/navigation/StatusBar.cpp](fincept-qt/src/ui/navigation/StatusBar.cpp)

</details>



## Purpose and Scope

This document details the **Broker Integration** layer of Fincept Terminal, a unified C++20/Qt6 architecture that abstracts the complexities of connecting to 20+ global brokers (e.g., Zerodha, IBKR, Alpaca, Fyers, Saxo, Motilal Oswal). The system provides a single interface for order execution, position management, and real-time account streaming, while handling the nuances of disparate API protocols, instrument token mapping, and authentication lifecycles.

---

## Architecture Overview

The trading engine is built on a provider-agnostic abstraction layer. At its core, the `BrokerInterface` defines the contract for all implementations, while the `UnifiedTrading` facade orchestrates multi-broker interactions for the UI.

```mermaid
graph TB
    subgraph "Application Layer"
        UT["UnifiedTrading Facade"]
        BR["BrokerRegistry"]
    end

    subgraph "Abstraction Layer"
        BI["BrokerInterface (Abstract)"]
        BHttp["BrokerHttp (Async REST)"]
    end

    subgraph "Implementations (20+)"
        Z["ZerodhaBroker"]
        IB["IBKRBroker"]
        AL["AlpacaBroker"]
        MO["MotilalBroker"]
        SA["SaxoBankBroker"]
        FY["FyersBroker"]
    end

    subgraph "Infrastructure"
        IS["InstrumentService"]
        IR["InstrumentRepository"]
        DB[("SQLite: instruments.db")]
    end

    UT --> BR
    BR --> BI
    BI <|-- Z
    BI <|-- IB
    BI <|-- AL
    BI <|-- MO
    BI <|-- SA
    BI <|-- FY
    
    Z & MO & SA & FY --> BHttp
    Z & MO & FY --> IS
    IS --> IR
    IR --> DB
```

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.h:17-31](), [fincept-qt/src/trading/brokers/motilal/MotilalBroker.cpp:171-172](), [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:96-96]()

---

## Instrument Management & Normalization

A critical challenge in unified trading is mapping broker-specific "tokens" or "brsymbols" to a normalized format used across the terminal. This is handled by the `InstrumentService` and `InstrumentRepository`.

### The Normalization Pipeline
1.  **Download**: The `InstrumentService` fetches master instrument lists (CSV/JSON) from broker CDNs or APIs [fincept-qt/src/trading/instruments/InstrumentService.cpp:205-212]().
2.  **Parse**: Specialized parsers map raw columns to a unified `Instrument` struct. For example, `parse_angel_master_json` handles AngelOne's specific field mappings [fincept-qt/src/trading/instruments/InstrumentService.cpp:119-197]().
3.  **Persist**: The `InstrumentRepository` performs bulk inserts into SQLite using a single transaction for performance. It ensures text columns are not null to prevent silent row drops [fincept-qt/src/trading/instruments/InstrumentRepository.cpp:41-89]().
4.  **Cache**: Instruments are loaded into an in-memory `QMap` for $O(1)$ lookups during order placement and WebSocket tick enrichment [fincept-qt/src/trading/instruments/InstrumentService.h:131-145]().

### Code Entity Mapping: Instrument Service
```mermaid
graph LR
    subgraph "Code Entities"
        IS_class["InstrumentService"]
        IR_class["InstrumentRepository"]
        PARSER["FyersInstrumentParser"]
        DB_repo["InstrumentRepository::instance()"]
    end

    subgraph "Functionality"
        Refresh["refresh(broker_id, creds)"]
        ParseRow["map_row_static(QSqlQuery)"]
        ReplaceAll["replace_all(broker_id, instruments)"]
        FindToken["instrument_token(symbol, exchange)"]
    end

    IS_class --> Refresh
    Refresh --> PARSER
    Refresh --> IR_class
    IR_class --> ReplaceAll
    ReplaceAll --> DB_repo
    IS_class --> FindToken
    IR_class --> ParseRow
```

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.h:34-70](), [fincept-qt/src/trading/instruments/InstrumentRepository.cpp:9-12](), [fincept-qt/src/trading/instruments/InstrumentRepository.h:59-60]()

---

## Broker Implementation Patterns

Each broker implementation (e.g., `ZerodhaBroker`, `FyersBroker`, `IBKRBroker`) maps unified terminal concepts to specific API requirements.

### Authentication & Session Management
*   **Zerodha (Kite)**: Uses a custom `ZerodhaAutoLogin` flow that simulates a browser session to capture a `request_token` using TOTP [fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp:62-184](). It calculates a SHA256 checksum of `api_key + request_token + api_secret` for token exchange [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp:134-144]().
*   **Fyers**: Requires an `appIdHash` (SHA256 of `api_key:api_secret`) and supports a 15-day refresh token logic [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:89-116]().
*   **Saxo Bank**: Implements a standard OAuth2 authorization code flow, supporting both Live and SIM environments [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp:126-179]().
*   **IBKR**: Connects to a local Client Portal Gateway. Authentication is verified via `/v1/api/iserver/auth/status` [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp:156-183]().

### Order Mapping
Implementations use `BrokerEnumMap` to translate terminal enums to broker strings or integers.
*   **Fyers**: Maps `OrderType::Limit` to `1` and `ProductType::Intraday` to `"INTRADAY"` [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:156-180]().
*   **Groww**: Maps `OrderType::StopLoss` to `"STOP_LOSS_MARKET"` and defines specific historical intervals like `1minute`, `1hour`, `1day` [fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp:97-109](), [fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp:152-168]().

**Sources:** [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp:62-81](), [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:82-87](), [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp:44-56]()

---

## DataHub Integration & Account Streams

Real-time account updates (Orders, Trades, Positions) are broadcast via the `DataHub` using the `broker:*` topic family.

| Topic Pattern | Description | Payload Type |
|:---|:---|:---|
| `broker:order:*` | Real-time order status updates | `OrderUpdate` |
| `broker:position:*` | Net position changes | `PositionUpdate` |
| `broker:trade:*` | Executed trade notifications | `TradeUpdate` |
| `broker:account:stats` | Margin and balance updates | `AccountStats` |

### DataStreamManager & Symbol Resolution
The `DataStreamManager` maintains persistent connections. When updates arrive, symbols are de-normalized:
*   **Fyers**: Normalizes `NSE:RELIANCE-EQ` to `RELIANCE` [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:33-41]().
*   **Saxo**: Extracts the `Uic` (Universal Instrument Code) from strings like `NYSE:AAPL:211` [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp:28-34]().
*   **IBKR**: Uses `conid` extracted from symbols like `NASDAQ:AAPL:265598` [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp:191-197]().

---

## Error Handling & Session Recovery

The system implements a "Checked Error" pattern to identify token expiry and trigger silent refreshes.

*   **Fyers**: Detects expiry via HTTP 401/403 or specific JSON codes `-16`/`-17` [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:58-65]().
*   **Zerodha**: Checks for `403` or a `TokenException` error type in the JSON body [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp:115-122]().
*   **Groww**: Uses a specific error taxonomy where `GA005` indicates insufficient authorization [fincept-qt/src/trading/brokers/groww/GrowwBroker.cpp:27-35]().

**Sources:** [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:120-150](), [fincept-qt/src/trading/brokers/zerodha/ZerodhaBroker.cpp:42-51]()

---

## Summary of Broker Coverage

Fincept Terminal supports a diverse range of brokers through this unified architecture:

| Category | Supported Brokers (Examples) |
|:---|:---|
| **Indian Markets** | Zerodha, AngelOne, Groww, Motilal Oswal, Fyers, Upstox, Dhan, Alice Blue |
| **Global/US** | Interactive Brokers (IBKR), Alpaca, Saxo Bank, Tradier |
| **Crypto** | HyperLiquid, Kraken (via ExchangeSessionManager) |

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.cpp:6-14](), [fincept-qt/src/trading/brokers/motilal/MotilalBroker.h:1-10](), [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h:1-10]()

---

# Page: Crypto Trading

# Crypto Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp](fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp)
- [fincept-qt/src/screens/agent_config/AgentConfigScreen.h](fincept-qt/src/screens/agent_config/AgentConfigScreen.h)
- [fincept-qt/src/screens/algo_trading/ScannerPanel.cpp](fincept-qt/src/screens/algo_trading/ScannerPanel.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp](fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoChart.cpp](fincept-qt/src/screens/crypto_trading/CryptoChart.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoChart.h](fincept-qt/src/screens/crypto_trading/CryptoChart.h)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderBook.cpp](fincept-qt/src/screens/crypto_trading/CryptoOrderBook.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp](fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h](fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h)
- [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp](fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h](fincept-qt/src/screens/dashboard/widgets/BaseWidget.h)
- [fincept-qt/src/screens/equity_research/EquityTechnicalsTab.cpp](fincept-qt/src/screens/equity_research/EquityTechnicalsTab.cpp)
- [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp](fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp)
- [fincept-qt/src/screens/node_editor/canvas/NodeScene.cpp](fincept-qt/src/screens/node_editor/canvas/NodeScene.cpp)

</details>



## Purpose and Scope

The Crypto Trading system in Fincept Terminal provides a high-frequency, professional-grade interface for digital asset trading. It supports both **Live Trading** via direct exchange connectivity and **Paper Trading** through a local matching engine. The system is built on a 10Hz UI refresh cycle with sophisticated data coalescing to handle high-throughput WebSocket streams without UI thread degradation.

Key features include:
*   **Multi-Exchange Support:** Native integration with Kraken and HyperLiquid via `ExchangeService`.
*   **Unified Data Pipeline:** All real-time market data flows through the `DataHub` pub/sub system.
*   **Professional Tooling:** Integrated Order Book, Depth Charts, Time & Sales, and advanced Order Entry.
*   **Hybrid Execution:** Seamless switching between local paper bookkeeping and live broker execution.

**Sources:** [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:1-9](), [fincept-qt/src/screens/crypto_trading/CryptoTradingScreen.cpp:1-15]()

---

## System Architecture

The Crypto Trading module follows a decoupled architecture where the UI components (`CryptoTradingScreen`) act as consumers of the `ExchangeService` facade and the `DataHub` message bus.

### Component Relationship Diagram
This diagram bridges the Natural Language Space of "Crypto Trading" to the specific Code Entities that implement it.

```mermaid
graph TB
    subgraph "UI Layer (fincept::screens::crypto)"
        CTS["CryptoTradingScreen<br/>(Coordinator)"]
        CTB["CryptoTickerBar"]
        CC["CryptoChart<br/>(QCandlestickSeries)"]
        COB["CryptoOrderBook"]
        COE["CryptoOrderEntry"]
        CBP["CryptoBottomPanel<br/>(Tabbed View)"]
        CTS_TS["CryptoTimeSales"]
        CDC["CryptoDepthChart"]
    end

    subgraph "Application Layer (fincept::trading)"
        ES["ExchangeService<br/>(Facade)"]
        ESM["ExchangeSessionManager<br/>(Session Owner)"]
        EDP["ExchangeDaemonPool<br/>(Process Manager)"]
        OM["OrderMatcher<br/>(Paper Trading Engine)"]
        PT["PaperTrading<br/>(Portfolio State)"]
    end

    subgraph "Infrastructure Layer"
        DH["DataHub<br/>(Message Bus)"]
        SS["SecureStorage<br/>(API Keys)"]
    end

    CTS --> ES
    CTS --> DH
    ES --> ESM
    ESM --> EDP
    ESM --> DH
    CTS --> CBP
    CBP --> CTS_TS
    CBP --> CDC
    COE --> OM
    COE --> PT
    OM --> SS
```

**Sources:** [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h:13-32](), [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:19-35](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:29-34]()

---

## Real-Time Data Flow & Coalescing

To maintain a responsive UI at 60 FPS while receiving hundreds of updates per second from WebSockets, the `CryptoTradingScreen` implements a **100ms Coalescing Buffer**.

### WebSocket Data Pipeline

```mermaid
sequenceDiagram
    participant WS as "Exchange WebSocket"
    participant DH as "DataHub (ws:topic)"
    participant CTS as "CryptoTradingScreen"
    participant UI as "UI Components"

    WS->>DH: Raw Ticker/OB Update
    DH->>CTS: hub_subscribe_topics() callback
    Note over CTS: Data stored in pending_tickers_ / pending_orderbook_
    
    loop Every 100ms
        CTS->>CTS: flush_ws_updates()
        CTS->>UI: update_ui(coalesced_data)
    end
```

### Key Implementation Details
*   **`pending_tickers_`**: A `QHash` that stores the latest price for each symbol, ensuring only the most recent tick is rendered per flush cycle.
*   **`pending_orderbook_`**: Implements "latest-wins" logic for L2 data to prevent UI freezing during high volatility.
*   **`ws_flush_timer_`**: A `QTimer` driving the 10Hz update frequency.
*   **`CryptoBottomPanel` Zebra Striping**: Custom zebra stripes are painted manually to optimize table rendering during high-frequency updates [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:84-85]().

**Sources:** [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:164-178](), [fincept-qt/src/screens/crypto_trading/CryptoChart.cpp:118-137]()

---

## Core Components

### CryptoTradingScreen (Coordinator)
The main container that orchestrates sub-widgets and manages the lifecycle of `ExchangeService` sessions. It handles visibility events to start/stop timers and subscriptions, saving resources when the tab is hidden.

### CryptoChart
A `QCandlestickSeries` based visualization that supports multiple timeframes (1m, 5m, 15m, 1h, 4h, 1d) [fincept-qt/src/screens/crypto_trading/CryptoChart.h:88]().
*   **Interactive Features**: Implements crosshairs, OHLC tooltips, and price/time tags in the `QGraphicsScene` [fincept-qt/src/screens/crypto_trading/CryptoChart.h:66-73]().
*   **Axis Scaling**: The time-axis label format auto-scales based on the timeframe (e.g., "HH:mm" for short spans, "MMM yy" for long spans) [fincept-qt/src/screens/crypto_trading/CryptoChart.cpp:95-102]().
*   **Performance**: Uses a `MAX_VISIBLE` limit of 120 candles to maintain rendering performance [fincept-qt/src/screens/crypto_trading/CryptoChart.h:91]().

### CryptoOrderEntry
A professional-grade order ticket supporting Market, Limit, Stop, and Stop-Limit orders [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h:55]().
*   **Futures Support**: Includes a "Futures Mode" that reveals leverage (spin box) and margin (cross/isolated) controls [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h:108-112]().
*   **Cost Preview**: Computes cost, fees, and balance percentage on every keystroke to provide real-time feedback [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp:21-22]().
*   **Validation**: Uses `QDoubleValidator` for precise numeric input across quantity and price fields [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp:78-83]().

### CryptoBottomPanel
A responsive tabbed interface designed for Bloomberg-style data density.
*   **Column Policies**: Implements `ColMode` (Stretch, Numeric, Compact, Action) to ensure tables are readable across HiDPI and narrow layouts [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:60-68]().
*   **Empty States**: Uses `QStackedWidget` to show centered placeholders when no data is available, preventing "header-only" table flickers [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:12-14]().
*   **Dynamic Scaling**: Row heights are derived from `QFontMetrics` to scale with the user's terminal font settings [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:95-96]().

**Sources:** [fincept-qt/src/screens/crypto_trading/CryptoChart.cpp:11-21](), [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp:3-14](), [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:5-17]()

---

## Exchange Service & Session Management

The `ExchangeService` acts as a singleton facade, delegating requests to the `ExchangeSession` associated with the currently selected exchange.

### Service Facade Logic
| Function | Description | Implementation |
| :--- | :--- | :--- |
| `set_exchange` | Switches the active provider | Updates internal exchange ID and touches the session |
| `start_ws_stream` | Initiates WebSocket connection | Delegates to the active session's WebSocket client |
| `place_exchange_order` | Live order execution | Routed to exchange-specific REST API via session |

**Sources:** [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:29-34](), [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h:27-31]()

---

## Paper Trading & Order Matching

When in `TradingMode::Paper`, the system bypasses exchange APIs and uses the internal `OrderMatcher` [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:32-33]().

1.  **Price Injection**: WebSocket updates feed the latest price into `OrderMatcher::check_orders`.
2.  **Matching**: `OrderMatcher` evaluates limit and stop orders against the incoming tick data.
3.  **Callback**: `EquityTradingScreen` (and by extension Crypto) registers a fill callback to update the UI when an order is matched [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:108-111]().

**Sources:** [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h:117](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:108-111]()

---

## Configuration & Credentials

Crypto credentials (API Keys, Secrets) are managed via the **SettingsScreen** and stored in `SecureStorage`.

*   **Credential Management**: Handled via the `SettingsRepository` and `SecureStorage` infrastructure [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:28]().
*   **Account Coordination**: The `AccountManager` tracks both Live and Paper accounts, allowing the trading screens to switch context seamlessly [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:29]().

**Sources:** [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:28-34](), [fincept-qt/src/screens/agent_config/AgentConfigScreen.cpp:64-67]()

---

# Page: Paper Trading & Order Matching

# Paper Trading & Order Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp](fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoChart.cpp](fincept-qt/src/screens/crypto_trading/CryptoChart.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoChart.h](fincept-qt/src/screens/crypto_trading/CryptoChart.h)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp](fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.cpp)
- [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h](fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h)
- [fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp](fincept-qt/src/screens/dashboard/widgets/BaseWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/BaseWidget.h](fincept-qt/src/screens/dashboard/widgets/BaseWidget.h)
- [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp](fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp)
- [fincept-qt/src/screens/equity_trading/EquityChart.cpp](fincept-qt/src/screens/equity_trading/EquityChart.cpp)
- [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp](fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp)
- [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp](fincept-qt/src/screens/watchlist/WatchlistScreen.cpp)
- [fincept-qt/src/screens/watchlist/WatchlistScreen.h](fincept-qt/src/screens/watchlist/WatchlistScreen.h)
- [fincept-qt/src/ui/tables/DataTable.cpp](fincept-qt/src/ui/tables/DataTable.cpp)
- [fincept-qt/src/ui/tables/DataTable.h](fincept-qt/src/ui/tables/DataTable.h)

</details>



## Purpose and Scope

The **Paper Trading** system in Fincept Terminal provides a high-fidelity simulation of financial markets, allowing for strategy testing, AI agent execution, and virtual portfolio management without capital risk. The architecture integrates a local matching engine (`OrderMatcher`), a virtual portfolio controller (`PaperTrading`), and UI routing via the `EquityTradingScreen` and `CryptoTradingScreen`. It is natively supported by the Model Context Protocol (MCP) to allow AI agents to manage virtual assets.

---

## Core Architecture

The system utilizes a decoupled design where the trading interface remains agnostic of the execution backend. Commands are routed to either the `UnifiedTrading` facade (for live brokers) or the `PaperTrading` engine based on the active account context.

### System Interaction Diagram

```mermaid
graph TD
    subgraph "Natural Language & AI Space"
        Agent["AgentService<br/>(paper_execute_trade)"]
        MCP["TradingTools MCP<br/>(pt_place_order)"]
    end

    subgraph "UI Space"
        EQ["EquityTradingScreen"]
        CR["CryptoTradingScreen"]
        OE["EquityOrderEntry / CryptoOrderEntry"]
    end

    subgraph "Code Entity Space (Simulation Core)"
        PT["trading::PaperTrading<br/>(Portfolio & State)"]
        OM["trading::OrderMatcher<br/>(Matching Engine)"]
        MD["services::MarketDataService<br/>(Price Feed)"]
    end

    subgraph "Persistence"
        DB["SQLite Database<br/>(paper_portfolios, paper_orders)"]
    end

    Agent --> PT
    MCP --> PT
    EQ --> OE
    CR --> OE
    OE -- "is_paper=true" --> PT

    PT -- "Register Order" --> OM
    OM -- "Poll Quotes" --> MD
    MD -- "Price Update" --> OM
    OM -- "Match & Fill" --> PT
    PT -- "Update Balance/Positions" --> DB
```

**Sources:** [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:32-34](), [fincept-qt/src/screens/crypto_trading/CryptoOrderEntry.h:22-23](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:108-111]()

---

## PaperTrading Engine & Portfolio Management

The `PaperTrading` singleton serves as the primary controller for virtual accounting. It handles the lifecycle of paper portfolios, including margin validation and position tracking.

### Key Implementation Details
*   **Virtual Portfolios**: Portfolios are stored in the local SQLite database. Each contains a `balance`, `currency`, and `leverage` setting.
*   **Position Management**: Positions are calculated dynamically by aggregating filled orders.
*   **Balance Tracking**: The engine tracks "Available Balance" (balance minus used margin) to prevent over-leveraging during order entry.

### Portfolio UI Integration
The `EquityBottomPanel` and `CryptoBottomPanel` display these virtual states using `DataTable` and `QTableWidget` components, showing simulated `POSITIONS`, `HOLDINGS`, and `ORDERS`.

| Component | File Reference | Role |
|:---|:---|:---|
| `EquityBottomPanel` | [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp:38-42]() | Displays paper/live positions, holdings, and orders. |
| `CryptoBottomPanel` | [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:180-185]() | High-performance table grid for crypto simulation data. |
| `DataTable` | [fincept-qt/src/ui/tables/DataTable.cpp:9-28]() | Base class for formatted trading data display. |

**Sources:** [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp:121-131](), [fincept-qt/src/screens/crypto_trading/CryptoBottomPanel.cpp:70-137](), [fincept-qt/src/ui/tables/DataTable.cpp:69-73]()

---

## OrderMatcher Implementation

The `OrderMatcher` is the execution engine for the simulation. It reconciles open paper orders against incoming market data.

### Matching Workflow
1.  **Registration**: When an order is placed via `EquityOrderEntry` or `CryptoOrderEntry` in paper mode, it is registered with the `OrderMatcher`.
2.  **Market Data Polling**: The matcher listens for `QuoteData` updates from the `MarketDataService` or `DataHub`.
3.  **Execution Logic**:
    *   **Market Orders**: Filled at the current `LTP` (Last Traded Price).
    *   **Limit Orders**: Filled when the market price crosses the limit price.
    *   **Stop/Stop-Limit**: Triggered when the market price hits the `stop_price`.
4.  **Callback Mechanism**: Upon a match, `OrderMatcher` triggers a fill callback. The `EquityTradingScreen` registers for these via `OrderMatcher::instance().remove_fill_callback(fill_cb_id_)` during cleanup to prevent memory leaks.

**Sources:** [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:108-111](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:82-97]()

---

## UI Routing & Mode Switching

The `EquityTradingScreen` and `CryptoTradingScreen` manage the transition between paper and live trading modes.

### Account Selection & Routing
The screen identifies the account type via `AccountManager`. If the `focused_account_id_` corresponds to a paper account, the UI components (Order Entry, Chart, Bottom Panel) are configured for simulation.

```mermaid
graph LR
    subgraph "UI Input"
        User["User Interaction"]
        Select["Account Selector"]
    end

    subgraph "Routing Logic (EquityTradingScreen.cpp)"
        Check{"Account Type?"}
        Init["init_focused_account()"]
    end

    subgraph "Backends"
        Live["UnifiedTrading<br/>(Live Broker)"]
        Paper["PaperTrading Engine"]
    end

    User --> Select
    Select --> Init
    Init --> Check
    Check -- "Virtual" --> Paper
    Check -- "Real" --> Live
```

### Persistence
The trading mode and selected symbol are persisted across sessions using the `ScreenStateManager`. On `showEvent`, the screen restores the `focused_account_id` and `selected_symbol` to maintain continuity.

**Sources:** [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:121-131](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:163-167](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:146-149]()

---

## AI & MCP Integration

Paper trading is the default execution environment for AI agents, providing a safety layer for autonomous operations.

### Agent Execution
The `AgentService` uses the `paper_execute_trade` function to allow agents to interact with the market. This function wraps the `PaperTrading` engine's order placement logic, ensuring that agent-driven trades appear in the terminal's UI just like user-driven trades.

### MCP Trading Tools
The terminal exposes the simulation core to LLMs via the Model Context Protocol. This allows agents to:
*   Create and manage multiple virtual portfolios (`pt_create_portfolio`).
*   Execute complex order types (`pt_place_order`).
*   Monitor performance and margin requirements (`pt_get_portfolio`).

**Sources:** [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp:134-135](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:29-33]()

---

# Page: Global Intelligence Features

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

# Page: Maritime & Supply Chain Tracking

# Maritime & Supply Chain Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp](fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp)
- [fincept-qt/src/screens/maritime/MaritimeScreen.cpp](fincept-qt/src/screens/maritime/MaritimeScreen.cpp)
- [fincept-qt/src/screens/news/NewsCommandBar.cpp](fincept-qt/src/screens/news/NewsCommandBar.cpp)
- [fincept-qt/src/screens/news/NewsCommandBar.h](fincept-qt/src/screens/news/NewsCommandBar.h)
- [fincept-qt/src/screens/news/NewsScreen.cpp](fincept-qt/src/screens/news/NewsScreen.cpp)
- [fincept-qt/src/screens/notes/NotesScreen.cpp](fincept-qt/src/screens/notes/NotesScreen.cpp)
- [images/Dashboard.png](images/Dashboard.png)
- [images/Geopolitics.png](images/Geopolitics.png)
- [images/Maritime.png](images/Maritime.png)
- [images/Portfolio.png](images/Portfolio.png)
- [images/Research.png](images/Research.png)

</details>



## Purpose and Scope

The Maritime & Supply Chain Tracking system provides real-time visualization and analysis of global shipping, trade routes, and supply chain intelligence. Built as a native C++20/Qt6 module, it integrates AIS (Automatic Identification System) vessel tracking, port congestion data, and global fishing watch intelligence. The system enables cross-domain analysis by connecting physical supply chain dynamics (vessel movements, delays, route deviations) with financial market volatility and commodity pricing.

Sources: [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:1-10](), [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:38-61]()

---

## Architecture & Data Flow

The maritime tracking architecture follows the standard Fincept Terminal service-oriented pattern. The `MaritimeService` acts as the central data orchestrator, managing data ingestion and broadcasting updates via the `DataHub` pub/sub system.

### Code Entity Space to System Names

The following diagram bridges the visual UI components with the underlying C++ classes and DataHub topics.

```mermaid
graph TD
    subgraph "UI Layer (Qt6 Widgets)"
        MS["MaritimeScreen"]
        WMW["WorldMapWidget"]
        RT["routes_table_"]
        VT["vessels_table_"]
    end

    subgraph "Service Layer (C++)"
        SVC["MaritimeService (Singleton)"]
        PC["PortsCatalog"]
        GS["GeocodingService"]
    end

    subgraph "Data Layer (Python/Scripts)"
        SD["shipping_data.py"]
        AKA["akshare_analysis.py"]
    end

    subgraph "DataHub Topics"
        T1["maritime:vessel"]
        T2["vessels:multi"]
        T3["maritime:history"]
    end

    MS -- "connect_service()" --> SVC
    MS -- "connect_service()" --> PC
    SVC -- "publishes/subscribes" --> T1
    SVC -- "publishes/subscribes" --> T2
    SD -- "feeds" --> T1
    AKA -- "feeds" --> T3
    SVC -- "vessels_loaded()" --> MS
    MS -- "renders" --> WMW
    MS -- "populates" --> RT
    MS -- "populates" --> VT
```

Sources: [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:38-61](), [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:94-109](), [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:157-161]()

---

## MaritimeService & DataHub Topics

The `MaritimeService` manages the lifecycle of maritime data requests. It interfaces with `PythonRunner` to execute specialized scripts that scrape and normalize AIS data.

### Key DataHub Topics

| Topic Pattern | Description | Payload Example |
|:---|:---|:---|
| `maritime:vessel` | Real-time update for a single vessel | `{ "mmsi": "235101...", "lat": 51.5, "lon": -0.1 }` |
| `vessels:multi` | Bulk update for all vessels in a viewport | `[{"mmsi": "..."}, {"mmsi": "..."}]` |
| `maritime:history` | Historical track/path for a specific vessel | `{ "mmsi": "...", "path": [[lat, lon], ...] }` |

### Python Integration

The terminal uses `shipping_data.py` (referenced via `MaritimeService`) and `akshare_analysis.py` for supply chain intelligence. Specifically, `akshare_analysis.py` provides critical congestion and port data:
*   **Port Congestion:** Provides industry-specific bottleneck analysis.
*   **Trade Flow:** Integration with fund flow and industry analysis for global supply chain health.

Sources: [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:94-100](), [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:11-14]()

---

## MaritimeScreen Implementation

The `MaritimeScreen` is the primary interface for supply chain tracking. It utilizes a `WorldMapWidget` for 2D/3D visualization and custom Qt styling based on the **Obsidian Design System**.

### UI Component Structure

```mermaid
graph TB
    subgraph "MaritimeScreen (QWidget)"
        TB["top_bar_ (Status & Search)"]
        SPL["QSplitter (Main Layout)"]
        
        subgraph "Left Panel (left_panel_)"
            RT["routes_table_ (Trade Routes)"]
            VT["vessels_table_ (Fleet View)"]
        end
        
        subgraph "Right Panel (right_panel_)"
            WMW["WorldMapWidget (Rendering)"]
            SB["status_bar_ (AIS Health)"]
        end
    end

    MS_CODE["MaritimeScreen.cpp"]
    MS_CODE -- "build_ui()" --> TB
    MS_CODE -- "build_ui()" --> SPL
    MS_CODE -- "instantiates" --> WMW
    MS_CODE -- "applies" --> ST["apply_theme()"]
```

### Key Functions
*   **`connect_service()`**: Establishes Qt signal/slot connections with `MaritimeService`, `PortsCatalog`, and `GeocodingService` [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:94-109]().
*   **`refresh_timer_`**: A `QTimer` set to 5 minutes (300,000ms) that automatically triggers `on_load_vessels()` or `load_global_sample()` to keep data fresh [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:43-55]().
*   **`showEvent()`**: Orchestrates the initial data load, either restoring a saved bounding box (BBOX) from `ScreenStateManager` or loading a global sample [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:63-87]().
*   **`apply_theme()`**: Implements the Obsidian aesthetic using tokens like `ui::colors::BG_BASE`, `ui::colors::AMBER`, and `ui::colors::INFO` [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:112-164]().

Sources: [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:38-109](), [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:112-164]()

---

## Global Fishing Watch & Port Congestion

The system integrates alternative data sources to track illegal fishing and port bottlenecks, which serve as leading indicators for commodity supply shocks.

### Implementation Details
1.  **AIS Health Monitoring**: The `MaritimeService::instance().check_health()` call in `showEvent` updates the UI with the live API status and record counts [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:82-84]().
2.  **Geospatial Analysis**: Integration with `GeocodingService` allows users to search for specific maritime locations and translate them into coordinates for the `WorldMapWidget` [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:106-108]().
3.  **Persistence**: The screen state (including coordinates and active vessel filters) is managed via `ScreenStateManager`, allowing users to resume their supply chain analysis across sessions [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:11-12]().

Sources: [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:63-87](), [fincept-qt/src/screens/maritime/MaritimeScreen.cpp:106-109]()

---

## MCP Tool Integration

Maritime capabilities are exposed to AI Agents through the Model Context Protocol (MCP). This allows agents (e.g., a "Supply Chain Analyst" persona) to programmatically query vessel positions.

*   **Tool Discovery**: AI Agents access maritime tools through the `McpService` which aggregates tools from registered MCP servers [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:11-12]().
*   **Agent Configuration**: The `CreateAgentPanel` allows developers to select specific maritime tools to be included in an agent's capability set [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:140-154]().
*   **Execution**: When an agent queries maritime data, the request is routed through `AgentService` which coordinates with the `MaritimeService` and `McpService` to return real-time vessel or port information [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:89-121]().

Sources: [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:11-12](), [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:140-154](), [fincept-qt/src/screens/agent_config/CreateAgentPanel.cpp:89-139]()

---

# Page: Geopolitical Analysis & Trade Intelligence

# Geopolitical Analysis & Trade Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [fincept-qt/scripts/fdic_fetcher.py](fincept-qt/scripts/fdic_fetcher.py)
- [fincept-qt/src/python/PythonSetupManager.cpp](fincept-qt/src/python/PythonSetupManager.cpp)
- [fincept-qt/src/screens/agent_config/CreateAgentPanel.h](fincept-qt/src/screens/agent_config/CreateAgentPanel.h)
- [fincept-qt/src/screens/code_editor/CodeEditorScreen.cpp](fincept-qt/src/screens/code_editor/CodeEditorScreen.cpp)
- [fincept-qt/src/screens/code_editor/CodeEditorScreen.h](fincept-qt/src/screens/code_editor/CodeEditorScreen.h)
- [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp](fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp)
- [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp](fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp)
- [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp](fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h)
- [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp](fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp)
- [fincept-qt/src/screens/markets/MarketPanelEditor.cpp](fincept-qt/src/screens/markets/MarketPanelEditor.cpp)
- [fincept-qt/src/screens/markets/MarketPanelEditor.h](fincept-qt/src/screens/markets/MarketPanelEditor.h)
- [fincept-qt/src/screens/relationship_map/RelationshipGraphScene.cpp](fincept-qt/src/screens/relationship_map/RelationshipGraphScene.cpp)
- [fincept-qt/src/screens/relationship_map/RelationshipGraphScene.h](fincept-qt/src/screens/relationship_map/RelationshipGraphScene.h)
- [fincept-qt/src/screens/relationship_map/RelationshipMapScreen.cpp](fincept-qt/src/screens/relationship_map/RelationshipMapScreen.cpp)
- [fincept-qt/src/screens/relationship_map/RelationshipMapScreen.h](fincept-qt/src/screens/relationship_map/RelationshipMapScreen.h)
- [fincept-qt/src/screens/trade_viz/TradeVizScreen.cpp](fincept-qt/src/screens/trade_viz/TradeVizScreen.cpp)
- [fincept-qt/src/screens/trade_viz/TradeVizScreen.h](fincept-qt/src/screens/trade_viz/TradeVizScreen.h)
- [fincept-qt/src/ui/navigation/CommandBar.h](fincept-qt/src/ui/navigation/CommandBar.h)

</details>



## Purpose and Scope

The Geopolitical Analysis & Trade Intelligence system provides a framework for monitoring global conflict, diplomatic relationships, and international trade flows. Built on a C++20/Qt6 foundation, it integrates real-time conflict data from the Humanitarian Data Exchange (HDX), alternative sentiment data, and corporate relationship graphs. The system enables users to visualize complex trade dependencies via chord diagrams and analyze corporate M&A activities through sophisticated financial models.

---

## System Architecture

The Geopolitical Intelligence module is orchestrated by the `GeopoliticsService`, which acts as a centralized producer for the `geopolitics:*` DataHub topic family. The frontend is primarily composed of the `GeopoliticsScreen` and specialized visualization screens like `TradeVizScreen` and `RelationshipMapScreen`.

### Data Flow and Topic Registry

The system utilizes a pub/sub architecture via the `DataHub` to decouple data ingestion from UI rendering.

```mermaid
graph TD
    subgraph "Data Producers (Services)"
        GS["GeopoliticsService"]
        MSS["MarketSentimentService"]
        RMS["RelationshipMapService"]
    end

    subgraph "DataHub Topics"
        T1["geopolitics:conflicts"]
        T2["geopolitics:trade_flow"]
        T3["geopolitics:relationships"]
        T4["equity:sentiment:adanos"]
    end

    subgraph "UI Screens (Qt Widgets)"
        GSC["GeopoliticsScreen"]
        TVZ["TradeVizScreen"]
        RMS_UI["RelationshipMapScreen"]
        MAA["MAAnalyticsScreen"]
    end

    GS -- "fetch_events()" --> T1
    GS -- "fetch_trade_data()" --> T2
    RMS -- "data_ready()" --> T3
    MSS -- "snapshot_loaded()" --> T4
    
    T1 --> GSC
    T2 --> TVZ
    T3 --> RMS_UI
    T4 --> GSC
    T4 --> MAA
```

**Key DataHub Topics:**
- `geopolitics:conflicts`: Real-time incident reports, fatality counts, and geographic coordinates [src/screens/geopolitics/GeopoliticsScreen.cpp:103-104]().
- `geopolitics:trade_flow`: Bilateral trade volumes and commodity dependencies.
- `geopolitics:relationships`: Corporate and sovereign relationship graphs [src/screens/relationship_map/RelationshipMapScreen.cpp:56-57]().
- `equity:adanos:sentiment`: Alternative sentiment data from Reddit, X, and News sources.

**Sources:** [src/screens/geopolitics/GeopoliticsScreen.cpp:101-106](), [src/screens/relationship_map/RelationshipMapScreen.cpp:53-60]()

---

## Geopolitics Screen Components

The `GeopoliticsScreen` is a multi-panel dashboard providing a unified view of global risk. It features a tabbed interface with four primary panels [src/screens/geopolitics/GeopoliticsScreen.cpp:123-131]().

### ConflictMonitorPanel
Shows geopolitical events in a sortable table with category color coding and an interactive `WorldMapWidget` [src/screens/geopolitics/ConflictMonitorPanel.h:18-20]().
- **Interactive Mapping:** Map pin clicks select the matching row in the `events_table_` [src/screens/geopolitics/ConflictMonitorPanel.cpp:44-55]().
- **Event Details:** Displays metadata including category, country, city, date, and source URL [src/screens/geopolitics/ConflictMonitorPanel.cpp:95-128]().
- **Category Visualization:** Uses distinct colors for event types like "Armed Conflict" or "Protests" [src/screens/geopolitics/ConflictMonitorPanel.cpp:130-141]().

### HDXDataPanel
A specialized panel for interacting with the Humanitarian Data Exchange API. It manages the ingestion of datasets related to food security and population displacement.

### TradeAnalysisPanel
Analyzes international trade flows and supply chain dependencies.

### RelationshipPanel
Visualizes diplomatic and corporate ties.

**Sources:** [src/screens/geopolitics/GeopoliticsScreen.cpp:123-131](), [src/screens/geopolitics/ConflictMonitorPanel.cpp:37-55](), [src/screens/geopolitics/ConflictMonitorPanel.cpp:95-145]()

---

## Trade & Relationship Visualization

### TradeVizScreen (Chord Diagram)
The `TradeVizScreen` uses a chord diagram to visualize bilateral trade.
- **Implementation:** Leverages Qt Graphics View to render circular nodes representing countries and ribbons representing trade volume [src/screens/trade_viz/TradeVizScreen.cpp]().
- **Interactivity:** Allows hovering over ribbons to see specific export/import values.

### RelationshipMapScreen (Corporate Graph)
This screen renders complex corporate hierarchies and cross-holdings using a graph-based approach.
- **Search & Autocomplete:** Features a `search_input_` with a debounced dropdown for asset discovery [src/screens/relationship_map/RelationshipMapScreen.cpp:111-138]().
- **Graph Rendering:** Uses `RelationshipGraphScene` to plot entity nodes and their ownership/influence edges [src/screens/relationship_map/RelationshipMapScreen.cpp:5-8]().
- **Data Ingestion:** Integrates with `RelationshipMapService` to fetch corporate structure data [src/screens/relationship_map/RelationshipMapScreen.cpp:56-60]().

**Sources:** [src/screens/relationship_map/RelationshipMapScreen.cpp:111-160](), [src/screens/trade_viz/TradeVizScreen.cpp:1-50]()

---

## M&A Analytics (MAAnalyticsScreen)

The M&A module provides institutional-grade modeling tools for evaluating corporate transactions.

### Core Models
The `MAAnalyticsScreen` provides interactive panels for three primary models:
1. **DCF (Discounted Cash Flow):** Calculates intrinsic value based on projected free cash flows.
2. **Merger Model:** Analyzes accretion/dilution (A/D) impact on Pro-forma Earnings Per Share (EPS).
3. **LBO (Leveraged Buyout):** Evaluates internal rate of return (IRR) based on debt capacity and exit multiples.

### Code-to-Entity Mapping

```mermaid
classDiagram
    class GeopoliticsScreen {
        +ConflictMonitorPanel monitor_panel_
        +HDXDataPanel hdx_panel_
        +RelationshipPanel relationship_panel_
        +TradeAnalysisPanel trade_panel_
        +on_apply_filters()
    }
    class GeopoliticsService {
        <<singleton>>
        +fetch_unique_countries()
        +fetch_unique_categories()
        +events_loaded(QVector<NewsEvent>)
    }
    class RelationshipMapScreen {
        +QLineEdit search_input_
        +RelationshipGraphScene scene_
        +on_data_ready()
    }
    class TradeVizScreen {
        +QGraphicsView view_
        +on_trade_data_loaded()
    }

    GeopoliticsScreen --> GeopoliticsService : connects signals
    RelationshipMapScreen --> RelationshipGraphScene : manages
    GeopoliticsScreen ..> ConflictMonitorPanel : contains
```

**Sources:** [src/screens/geopolitics/GeopoliticsScreen.cpp:24-39](), [src/screens/geopolitics/GeopoliticsScreen.cpp:123-131](), [src/screens/relationship_map/RelationshipMapScreen.cpp:53-60]()

---

## Implementation Details

### Filtering & Refresh Logic
The `GeopoliticsScreen` implements a robust filtering system for geopolitical events.
- **Filters:** Supports filtering by Country, City, and Category [src/screens/geopolitics/GeopoliticsScreen.cpp:79-87]().
- **Auto-Refresh:** Uses a `refresh_timer_` set to 5-minute intervals to pull the latest conflict data [src/screens/geopolitics/GeopoliticsScreen.cpp:28-30]().
- **Theme Support:** Integrates with `ThemeManager` to update UI colors (e.g., `BG_BASE`, `BORDER_DIM`) dynamically [src/screens/geopolitics/GeopoliticsScreen.cpp:61-65]().

### UI Performance
To ensure a responsive experience despite high data volumes:
- **Loading Overlays:** Uses `LoadingOverlay` to provide visual feedback during async data fetches [src/screens/dashboard/widgets/LoadingOverlay.cpp:109-127]().
- **Debouncing:** Search inputs in `RelationshipMapScreen` and `MarketPanelEditor` use a 300ms debounce timer to prevent excessive API calls [src/screens/relationship_map/RelationshipMapScreen.cpp:28-30](), [src/screens/markets/MarketPanelEditor.cpp:22-24]().

**Sources:** [src/screens/geopolitics/GeopoliticsScreen.cpp:28-37](), [src/screens/dashboard/widgets/LoadingOverlay.cpp:109-127](), [src/screens/relationship_map/RelationshipMapScreen.cpp:28-30]()

---

# Page: Alternative Investments & Alt Data

# Alternative Investments & Alt Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp](fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp)
- [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp](fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp](fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.h](fincept-qt/src/screens/equity_research/EquityResearchScreen.h)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp](fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.h](fincept-qt/src/screens/equity_research/EquitySentimentTab.h)
- [fincept-qt/src/services/equity/EquityResearchModels.h](fincept-qt/src/services/equity/EquityResearchModels.h)
- [fincept-qt/src/services/equity/MarketSentimentService.cpp](fincept-qt/src/services/equity/MarketSentimentService.cpp)
- [fincept-qt/src/services/equity/MarketSentimentService.h](fincept-qt/src/services/equity/MarketSentimentService.h)
- [fincept-qt/src/services/equity/MarketSentimentSupport.cpp](fincept-qt/src/services/equity/MarketSentimentSupport.cpp)
- [fincept-qt/src/services/equity/MarketSentimentSupport.h](fincept-qt/src/services/equity/MarketSentimentSupport.h)

</details>



## Purpose and Scope

This section documents the Alternative Investments and Alternative Data architecture within Fincept Terminal. The system is designed to provide institutional-grade transparency into non-traditional asset classes and non-market data signals. This includes specialized analyzers for high-yield debt, private equity, and real estate, as well as a sophisticated "Alt Data Overlay" system that integrates third-party sentiment providers directly into the equity research workflow.

---

## Alternative Data Architecture

Fincept Terminal implements a multi-source alternative data strategy, primarily centered around the `MarketSentimentService` and its integration with the Adanos platform. This architecture allows for cross-source sentiment analysis (Reddit, X, News, and Polymarket) to be visualized alongside traditional market data.

### Sentiment Data Flow

The following diagram illustrates how alternative data is fetched from external providers, cached locally, and delivered to the UI layer.

```mermaid
graph TD
    subgraph "External Providers (Adanos API)"
        AD_Reddit["Reddit Signal"]
        AD_X["X (Twitter) Signal"]
        AD_News["News Sentiment"]
        AD_Poly["Polymarket Odds"]
    end

    subgraph "Infrastructure Layer"
        MSS["MarketSentimentService"]
        CM["CacheManager"]
        DSR["DataSourceRepository"]
    end

    subgraph "UI Layer"
        ERS["EquityResearchScreen"]
        EST["EquitySentimentTab"]
    end

    ERS -- "load_symbol(AAPL)" --> EST
    EST -- "fetch_snapshot()" --> MSS
    MSS -- "load_connection()" --> DSR
    MSS -- "CacheManager::has()" --> CM
    MSS -- "HTTP GET /reddit/stocks/v1/compare" --> AD_Reddit
    MSS -- "HTTP GET /x/stocks/v1/compare" --> AD_X
    MSS -- "HTTP GET /news/stocks/v1/compare" --> AD_News
    MSS -- "HTTP GET /polymarket/stocks/v1/compare" --> AD_Poly

    AD_Reddit & AD_X & AD_News & AD_Poly -- "JSON Payload" --> MSS
    MSS -- "snapshot_loaded" --> EST
    EST -- "populate()" --> EST
```
**Sources**: [fincept-qt/src/services/equity/MarketSentimentService.cpp:84-168](), [fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp:97-118]()

### Key Service Components

| Class/Struct | Responsibility |
|:---|:---|
| `MarketSentimentService` | Singleton managing network requests to the Adanos API and orchestrating multi-source aggregation. [fincept-qt/src/services/equity/MarketSentimentService.h:11-40]() |
| `SentimentSourceSnapshot` | Data model for a single source (e.g., Reddit) containing `buzz_score`, `bullish_pct`, and `activity_count`. [fincept-qt/src/services/equity/EquityResearchModels.h:186-194]() |
| `MarketSentimentSnapshot` | Aggregated model containing the average sentiment across all enabled sources and source alignment status. [fincept-qt/src/services/equity/EquityResearchModels.h:196-208]() |
| `MarketSentimentSupport` | Internal utility namespace for parsing raw JSON payloads into typed C++ models. [fincept-qt/src/services/equity/MarketSentimentSupport.h:8-20]() |

**Sources**: [fincept-qt/src/services/equity/MarketSentimentService.h:11-40](), [fincept-qt/src/services/equity/EquityResearchModels.h:186-208]()

---

## Alternative Data Connectors

The terminal supports a wide array of alternative data providers beyond sentiment. These are managed via the `ConnectorRegistry` and configured in the `AlternativeData` module.

### Supported Alt Data Sources
The system provides native configuration templates for 9 major alternative data categories in the `AlternativeData` category:

*   **RavenPack**: NLP-powered news sentiment analytics. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:9-27]()
*   **Bloomberg Second Measure**: Credit/debit card transaction data for earnings alpha. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:29-40]()
*   **SafeGraph / Placer.ai**: Geolocation and foot traffic data for retail revenue prediction. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:42-55]()
*   **Orbital Insight**: Satellite imagery analytics (oil storage, parking lot occupancy). [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:57-77]()
*   **Refinitiv Tick History**: Millisecond-precision historical trade/quote data. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:79-99]()
*   **Earnest Research**: Consumer spending intelligence. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:101-121]()
*   **Thinknum**: Web-scraped data (job listings, product prices). [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:123-145]()
*   **Revelio Labs**: Workforce intelligence and employment trends. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:147-168]()
*   **Adanos Market Sentiment**: Cross-source US equity sentiment overlay (Reddit, X, News, Polymarket). [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:170-180]()

**Sources**: [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:7-181](), [fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp:61-64]()

---

## Equity Sentiment Integration

The `EquitySentimentTab` is the primary UI consumer of alternative data, embedded within the `EquityResearchScreen`.

### Implementation Details
*   **Lazy Loading**: The tab only triggers a fetch when a symbol is set or the refresh button is clicked. [fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp:104-118]()
*   **Alignment Logic**: The system computes a `source_alignment` metric (`aligned`, `mixed`, or `divergent`) in `compute_source_alignment` by calculating the spread between the highest and lowest bullish percentages across sources. [fincept-qt/src/services/equity/MarketSentimentSupport.cpp:98-124]()
*   **Caching**: Results are cached for 600 seconds (10 minutes) using `kCacheTtlSec` and the `CacheManager`. [fincept-qt/src/services/equity/MarketSentimentService.h:39](), [fincept-qt/src/services/equity/MarketSentimentService.cpp:161-165]()

### UI to Code Mapping

```mermaid
classDiagram
    class EquityResearchScreen {
        -EquitySentimentTab* sentiment_tab_
        +load_symbol(QString)
    }
    class EquitySentimentTab {
        -LoadingOverlay* loading_overlay_
        -QGridLayout* sources_layout_
        +on_snapshot_loaded(symbol, snapshot)
        -build_summary_panel()
    }
    class MarketSentimentService {
        +fetch_snapshot(symbol, days, force)
        +snapshot_loaded(symbol, snapshot)
    }
    class MarketSentimentSupport {
        <<namespace>>
        +parse_compare_payload(source_id, payload)
        +compute_source_alignment(sources)
    }

    EquityResearchScreen --> EquitySentimentTab : contains
    EquitySentimentTab ..> MarketSentimentService : connects to signals
    MarketSentimentService ..> MarketSentimentSupport : uses for parsing
```

**Sources**: [fincept-qt/src/screens/equity_research/EquityResearchScreen.h:86](), [fincept-qt/src/screens/equity_research/EquitySentimentTab.h:16-59](), [fincept-qt/src/services/equity/MarketSentimentService.h:11-21](), [fincept-qt/src/services/equity/MarketSentimentSupport.h:8-20]()

---

## Alternative Investments Screen

The `AltInvestmentsScreen` (managed via the `WidgetRegistry`) provides specialized analyzers for high-yield, private equity, and real estate. While specific sub-module implementations are often handled by the Python `Analytics/` scripts, the C++ UI manages the orchestration and data presentation.

### Implementation Features
1.  **High-Yield Analyzer**: Visualizes credit spreads and default probability surfaces using data mapping from external providers.
2.  **Private Equity Analyzer**: Tracks dry powder levels, exit multiples, and vintage year performance comparisons.
3.  **Real Estate & Infrastructure**: Integrates GIS-based data with financial yield models, often utilizing connectors like `SafeGraph` for foot traffic analysis. [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:42-49]()

**Sources**: [fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp:61-64](), [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp:1-5]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/akshare_analysis.py](fincept-qt/scripts/akshare_analysis.py)
- [fincept-qt/src/app/WindowFrame_Layout.cpp](fincept-qt/src/app/WindowFrame_Layout.cpp)
- [fincept-qt/src/mcp/McpManager.cpp](fincept-qt/src/mcp/McpManager.cpp)
- [fincept-qt/src/mcp/ToolRetriever.cpp](fincept-qt/src/mcp/ToolRetriever.cpp)
- [fincept-qt/src/mcp/ToolRetriever.h](fincept-qt/src/mcp/ToolRetriever.h)
- [fincept-qt/src/mcp/tools/DataSourcesTools.cpp](fincept-qt/src/mcp/tools/DataSourcesTools.cpp)
- [fincept-qt/src/mcp/tools/EquityResearchTools.cpp](fincept-qt/src/mcp/tools/EquityResearchTools.cpp)

</details>



The Model Context Protocol (MCP) integration layer is a cornerstone of Fincept Terminal's extensibility, allowing AI agents to interact with external tools, local services, and financial data providers through a standardized JSON-RPC 2.0 interface. This system enables the terminal to bridge the gap between "Natural Language Space" (LLM reasoning) and "Code Entity Space" (terminal functions and external APIs).

For architectural details, see [MCP Architecture & Server Management](#9.1). For a complete list of available tools, see [MCP Tool Reference](#9.2).

---

## Overview

Fincept Terminal implements a native C++ MCP client that manages the lifecycle of external MCP servers. These servers can be written in Python, Node.js, or Bun and are executed as child processes.

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Manager** | Singleton managing server configurations and lifecycle | `fincept::mcp::McpManager` [fincept-qt/src/mcp/McpManager.cpp:17-26]() |
| **Client** | Handles JSON-RPC 2.0 over stdio for a single process | `fincept::mcp::McpClient` [fincept-qt/src/mcp/McpClient.cpp:18-19]() |
| **Repository** | SQLite persistence for server configurations | `fincept::storage::McpServerRepository` [fincept-qt/src/mcp/McpManager.cpp:36]() |
| **Retriever** | BM25 semantic search over the tool catalog | `fincept::mcp::ToolRetriever` [fincept-qt/src/mcp/ToolRetriever.cpp:21-24]() |
| **UI** | Marketplace for discovering and managing servers | `McpServersScreen` [fincept-qt/src/mcp/McpManager.cpp:96]() |

---

## MCP Integration Architecture

The following diagram illustrates how the `McpManager` orchestrates the flow from the user interface to external processes and back to the AI agents.

### MCP System Flow

```mermaid
graph TB
    subgraph "UI & Management Layer"
        UI["McpServersScreen<br/>(Marketplace UI)"]
        Mgr["McpManager (Singleton)<br/>mcp/McpManager.cpp"]
        Repo["McpServerRepository<br/>(SQLite Storage)"]
        TR["ToolRetriever (BM25 Search)<br/>mcp/ToolRetriever.cpp"]
    end

    subgraph "Process Management"
        Client["McpClient<br/>mcp/McpClient.cpp"]
        Worker["QThread<br/>(Dedicated Event Loop)"]
        Proc["QProcess<br/>(Child Process)"]
    end

    subgraph "External MCP Servers"
        PyServer["Python Server<br/>(e.g., akshare_analysis.py)"]
        NodeServer["Node.js Server<br/>(npx @modelcontextprotocol/...)"]
        UvServer["uv tool run<br/>(Sandboxed Python)"]
    end

    UI -->|"save_server()"| Mgr
    Mgr -->|"persist"| Repo
    Mgr -->|"start_server()"| Client
    Client -->|"moveToThread()"| Worker
    Worker -->|"process->start()"| Proc
    
    Proc -->|"stdio"| PyServer
    Proc -->|"stdio"| NodeServer
    Proc -->|"stdio"| UvServer

    Mgr -.->|"emit servers_changed()"| UI
    TR -.->|"list_all_tools()"| Mgr
```

**Sources:**
- [fincept-qt/src/mcp/McpManager.cpp:17-109]()
- [fincept-qt/src/mcp/McpClient.cpp:28-109]()
- [fincept-qt/src/mcp/ToolRetriever.cpp:21-29]()

---

## Server Lifecycle & Communication

The `McpClient` class manages individual server processes using `QProcess`. It handles the `initialize` handshake and provides a thread-safe `send_request` mechanism for AI agents to call tools.

### JSON-RPC Communication Bridge

```mermaid
sequenceDiagram
    participant Agent as AI Agent (Python)
    participant TR as ToolRetriever (C++)
    participant Mgr as McpManager (C++)
    participant Client as McpClient (C++)
    participant Proc as External Process (Stdio)

    Note over Agent,TR: "Find tools for 'valuation'"
    Agent->>TR: search("valuation", top_k=5)
    TR-->>Agent: Returns ranked ToolMatch list

    Agent->>Mgr: call_tool("akshare", "get_valuation", params)
    Mgr->>Client: send_request("tools/call", ...)
    Client->>Client: Assign JSON-RPC ID
    Client->>Proc: Write to stdin (JSON line)
    Note over Client,Proc: {"jsonrpc":"2.0","id":123,"method":"tools/call",...}
    
    Proc-->>Client: Read from stdout
    Client->>Client: Match ID 123
    Client-->>Mgr: Return Result<QJsonObject>
    Mgr-->>Agent: JSON Response
```

**Key Implementation Details:**
- **Semantic Retrieval**: The `ToolRetriever` uses an Okapi BM25 algorithm to allow agents to find relevant tools from a catalog of hundreds without saturating context windows [fincept-qt/src/mcp/ToolRetriever.h:4-16]().
- **Handshake**: The client sends an `initialize` request upon startup to negotiate protocol versions (currently `2024-11-05`) [fincept-qt/src/mcp/McpClient.cpp:165-178]().
- **Concurrency**: Each client runs in its own `QThread` to ensure that slow stdio operations do not block the UI or other servers [fincept-qt/src/mcp/McpClient.cpp:35-38]().

**Sources:**
- [fincept-qt/src/mcp/McpClient.cpp:28-109]()
- [fincept-qt/src/mcp/ToolRetriever.h:38-45]()
- [fincept-qt/src/mcp/ToolRetriever.cpp:155-173]()

---

## MCP Tool Categories

The integration layer exposes over 30 categories of tools. These are partitioned into local C++ toolsets (internal terminal functions) and external Python/Node servers.

| Category | Description | Primary Implementation |
|----------|-------------|------------------------|
| **MarketData** | Quotes, historical data, and order books | `MarketDataTools` |
| **EquityResearch** | Combined quote, financials, and technicals | `EquityResearchTools.cpp` [fincept-qt/src/mcp/tools/EquityResearchTools.cpp:3-15]() |
| **DataSources** | Connection CRUD and connector discovery | `DataSourcesTools.cpp` [fincept-qt/src/mcp/tools/DataSourcesTools.cpp:105-122]() |
| **Financial Analysis** | PE/PB ratios and valuation models | `akshare_analysis.py` [fincept-qt/scripts/akshare_analysis.py:66-75]() |
| **Portfolio** | Risk metrics (Sharpe, VaR) and allocation | `PortfolioTools` |

The `StockAnalysisWrapper` in `akshare_analysis.py` provides fault-tolerant access to fundamental and technical data without requiring API keys, making it a critical "Free" data tier for the MCP ecosystem [fincept-qt/scripts/akshare_analysis.py:6-34]().

**Sources:**
- [fincept-qt/scripts/akshare_analysis.py:66-160]()
- [fincept-qt/src/mcp/tools/EquityResearchTools.cpp:3-15]()
- [fincept-qt/src/mcp/tools/DataSourcesTools.cpp:105-164]()

---

## Child Pages

*   **[MCP Architecture & Server Management](#9.1)**: Deep dive into the `McpManager` lifecycle, JSON-RPC protocol implementation, and the `McpServersScreen` marketplace.
*   **[MCP Tool Reference](#9.2)**: Exhaustive documentation of all 30+ tool categories and their schemas, including `EquityResearchTools` and `DataSourcesTools`.
*   **[Monitoring, Alerts & Auto-Update](#9.3)**: Details on the background services that monitor MCP health and manage application updates.

---

# Page: MCP Architecture & Server Management

# MCP Architecture & Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/akshare_analysis.py](fincept-qt/scripts/akshare_analysis.py)
- [fincept-qt/src/app/WindowFrame_Layout.cpp](fincept-qt/src/app/WindowFrame_Layout.cpp)
- [fincept-qt/src/mcp/McpManager.cpp](fincept-qt/src/mcp/McpManager.cpp)
- [fincept-qt/src/mcp/McpProvider.cpp](fincept-qt/src/mcp/McpProvider.cpp)
- [fincept-qt/src/mcp/McpProvider.h](fincept-qt/src/mcp/McpProvider.h)
- [fincept-qt/src/mcp/McpService.cpp](fincept-qt/src/mcp/McpService.cpp)
- [fincept-qt/src/mcp/SchemaValidator.cpp](fincept-qt/src/mcp/SchemaValidator.cpp)
- [fincept-qt/src/mcp/ToolRetriever.cpp](fincept-qt/src/mcp/ToolRetriever.cpp)
- [fincept-qt/src/mcp/ToolRetriever.h](fincept-qt/src/mcp/ToolRetriever.h)
- [fincept-qt/src/mcp/tools/DataSourcesTools.cpp](fincept-qt/src/mcp/tools/DataSourcesTools.cpp)
- [fincept-qt/src/mcp/tools/EquityResearchTools.cpp](fincept-qt/src/mcp/tools/EquityResearchTools.cpp)
- [fincept-qt/src/mcp/tools/MetaTools.cpp](fincept-qt/src/mcp/tools/MetaTools.cpp)
- [fincept-qt/src/mcp/tools/NewsTools.cpp](fincept-qt/src/mcp/tools/NewsTools.cpp)
- [fincept-qt/src/mcp/tools/PaperTradingTools.cpp](fincept-qt/src/mcp/tools/PaperTradingTools.cpp)
- [fincept-qt/src/mcp/tools/SystemTools.cpp](fincept-qt/src/mcp/tools/SystemTools.cpp)
- [fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp](fincept-qt/src/screens/chat_mode/ChatModeScreen.cpp)
- [fincept-qt/src/screens/chat_mode/ChatModeService.cpp](fincept-qt/src/screens/chat_mode/ChatModeService.cpp)
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp](fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp)
- [fincept-qt/src/screens/report_builder/ReportBuilderScreen.cpp](fincept-qt/src/screens/report_builder/ReportBuilderScreen.cpp)
- [fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp](fincept-qt/src/screens/surface_analytics/SurfaceTableWidget.cpp)

</details>



## Overview

Fincept Terminal integrates the **Model Context Protocol (MCP)** to provide AI agents with a standardized interface for interacting with local tools, financial data, and terminal functions. The architecture consists of a C++/Qt-based management layer (`McpManager`), a JSON-RPC 2.0 client implementation (`McpClient`), and a bridge system (`TerminalToolBridge`) that exposes internal terminal capabilities as MCP tools to LLM providers.

The system supports local MCP servers (stdio-based) and handles their full lifecycle, including installation, configuration, health monitoring, and automatic startup.

## Architecture Overview

The MCP subsystem follows a client-server architecture where the terminal acts as the **MCP Host**.

```mermaid
graph TB
    subgraph "UI Layer"
        McpServersScreen["McpServersScreen (Marketplace/Installed)"]
        ChatModeScreen["ChatModeScreen"]
    end

    subgraph "Management Layer"
        McpManager["McpManager (Singleton)"]
        McpProvider["McpProvider"]
        TerminalToolBridge["TerminalToolBridge"]
        ToolRetriever["ToolRetriever (BM25 Search)"]
    end

    subgraph "Communication Layer"
        McpClient["McpClient (JSON-RPC 2.0)"]
        QProcess["QProcess (Stdio Pipe)"]
        McpService["McpService (Unified Interface)"]
    end

    subgraph "External MCP Servers"
        PythonServer["Python MCP Server (uvx)"]
        NodeServer["Node.js MCP Server (npx)"]
    end

    McpServersScreen --> McpManager
    ChatModeScreen --> TerminalToolBridge
    TerminalToolBridge --> McpProvider
    McpProvider --> ToolRetriever
    McpProvider --> McpManager
    McpManager --> McpClient
    McpClient --> QProcess
    QProcess <--> PythonServer
    QProcess <--> NodeServer
    McpService --> McpManager
```

**Sources:**
- [fincept-qt/src/mcp/McpManager.cpp:17-26]()
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:17-30]()
- [fincept-qt/src/mcp/McpService.cpp:22-25]()
- [fincept-qt/src/mcp/ToolRetriever.h:47-49]()

## McpManager: Lifecycle & Configuration

The `McpManager` is a singleton responsible for loading server configurations from the `McpServerRepository` and managing the active `McpClient` instances.

### Server Configuration & Loading
On initialization, `McpManager::initialize()` fetches all configured servers from the SQLite database. It supports two formats for arguments (`args`) and environment variables (`env`):
1. **JSON Format:** Preferred for handling spaces and special characters [fincept-qt/src/mcp/McpManager.cpp:55-82]().
2. **Legacy Format:** Space-separated strings for backward compatibility [fincept-qt/src/mcp/McpManager.cpp:67-90]().

### Lifecycle Methods
| Function | Description |
| :--- | :--- |
| `start_server(id)` | Instantiates an `McpClient`, starts the process, and performs the MCP `initialize` handshake [fincept-qt/src/mcp/McpManager.cpp:166-205](). |
| `stop_server(id)` | Gracefully terminates the server process and cleans up resources [fincept-qt/src/mcp/McpManager.cpp:234-250](). |
| `do_health_check()` | Periodic timer-based check that verifies if running processes are still responsive [fincept-qt/src/mcp/McpManager.cpp:265-280](). |

**Sources:**
- [fincept-qt/src/mcp/McpManager.cpp:32-97]()
- [fincept-qt/src/mcp/McpManager.cpp:166-220]()

## Tool Discovery & Retrieval

When the tool catalog grows large, Fincept uses semantic retrieval to select the most relevant tools for the LLM.

### ToolRetriever (Okapi BM25)
The `ToolRetriever` implements BM25 scoring over a per-tool document composed of name, description, and parameters [fincept-qt/src/mcp/ToolRetriever.h:12-16](). It includes:
- **Tokenization:** Splits on non-word characters and underscores (essential for `snake_case` tool names) [fincept-qt/src/mcp/ToolRetriever.cpp:155-163]().
- **Synonyms:** Maps natural language (e.g., "price") to technical terms (e.g., "quote") [fincept-qt/src/mcp/ToolRetriever.cpp:66-104]().
- **Penalties:** Demotes destructive tools (e.g., `delete_watchlist`) if the query appears to be read-only (e.g., "show me...") [fincept-qt/src/mcp/ToolRetriever.cpp:106-110]().

### Schema Validation
The `SchemaValidator` ensures that arguments provided by the LLM match the expected tool schema. It handles:
- **Type Coercion:** Converting stringified JSON or numbers from LLM XML output into proper types [fincept-qt/src/mcp/SchemaValidator.cpp:128-141]().
- **Default Injection:** Automatically filling missing optional parameters from the schema definition [fincept-qt/src/mcp/SchemaValidator.cpp:102-107]().

**Sources:**
- [fincept-qt/src/mcp/ToolRetriever.cpp:21-63]()
- [fincept-qt/src/mcp/SchemaValidator.cpp:100-141]()

## TerminalToolBridge: Connecting AI to Terminal

The `TerminalToolBridge` acts as a proxy that exposes the terminal's internal C++ functions as MCP tools to the remote `ChatModeService` (Finagent).

### Tool Registration Flow
The bridge polls the `McpProvider` for available tools and registers them with the backend AI service.

```mermaid
sequenceDiagram
    participant TTB as TerminalToolBridge
    participant Provider as McpProvider
    participant CMS as ChatModeService (Cloud)
    
    TTB->>Provider: list_tools()
    Provider-->>TTB: std::vector<UnifiedTool>
    TTB->>TTB: Filter EXCLUDED_CATEGORIES (navigation, system, settings)
    TTB->>CMS: register_terminal_tools(tools_json)
    
    loop 3s Poll Tick
        TTB->>CMS: poll_pending_calls()
        CMS-->>TTB: calls_array
        TTB->>Provider: call_tool_async(local_name, arguments)
        Provider-->>TTB: QFuture<ToolResult>
        TTB->>CMS: submit_tool_result(call_id, result_json)
    end
```

### Key Logic
- **Filtering:** The bridge excludes UI-only categories like `navigation`, `system`, and `settings` to prevent the AI from performing destructive or irrelevant actions [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:16-16]().
- **Async Execution:** Tool calls are executed using `call_tool_async` which returns a `QFuture`. A `QFutureWatcher` handles the result on completion to avoid blocking worker threads [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:141-144]().
- **Prefix Handling:** It uses `McpProvider::parse_openai_function_name` to strip server-id prefixes (e.g., `server_id__tool_name`) before local execution [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:133-134]().

**Sources:**
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:43-97]()
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:101-124]()
- [fincept-qt/src/screens/chat_mode/TerminalToolBridge.cpp:128-171]()

## Server Management & Autostart

### McpService Initialization
The `McpService` manages the high-level initialization sequence:
1.  **Initialize Manager:** Loads configurations from the database [fincept-qt/src/mcp/McpService.cpp:32-33]().
2.  **Autostart Thread:** Spawns a dedicated thread (`mcp-autostart`) to launch enabled servers without blocking the main UI thread [fincept-qt/src/mcp/McpService.cpp:53-65]().
3.  **Health Check:** Starts the 30-second periodic monitor [fincept-qt/src/mcp/McpService.cpp:67-67]().

### Server Status Refinement
The system tracks detailed server health:
- `Starting`: The `QProcess` is active but the MCP handshake is in progress [fincept-qt/src/mcp/McpManager.cpp:179-180]().
- `Error`: Handshake failed or process crashed [fincept-qt/src/mcp/McpManager.cpp:187-193]().
- `Running`: Handshake successful; server is responsive [fincept-qt/src/mcp/McpManager.cpp:210-211]().

**Sources:**
- [fincept-qt/src/mcp/McpService.cpp:31-72]()
- [fincept-qt/src/mcp/McpManager.cpp:166-215]()
- [fincept-qt/src/mcp/McpManager.cpp:265-285]()

---

# Page: MCP Tool Reference

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/app/WindowFrame_Layout.cpp](fincept-qt/src/app/WindowFrame_Layout.cpp)
- [fincept-qt/src/core/layout/LayoutTypes.cpp](fincept-qt/src/core/layout/LayoutTypes.cpp)
- [fincept-qt/src/core/panel/PanelMaterialiser.cpp](fincept-qt/src/core/panel/PanelMaterialiser.cpp)
- [fincept-qt/src/mcp/McpProvider.cpp](fincept-qt/src/mcp/McpProvider.cpp)
- [fincept-qt/src/mcp/McpProvider.h](fincept-qt/src/mcp/McpProvider.h)
- [fincept-qt/src/mcp/McpService.cpp](fincept-qt/src/mcp/McpService.cpp)
- [fincept-qt/src/mcp/SchemaValidator.cpp](fincept-qt/src/mcp/SchemaValidator.cpp)
- [fincept-qt/src/mcp/ToolRetriever.cpp](fincept-qt/src/mcp/ToolRetriever.cpp)
- [fincept-qt/src/mcp/ToolRetriever.h](fincept-qt/src/mcp/ToolRetriever.h)
- [fincept-qt/src/mcp/tools/DataSourcesTools.cpp](fincept-qt/src/mcp/tools/DataSourcesTools.cpp)
- [fincept-qt/src/mcp/tools/EdgarTools.cpp](fincept-qt/src/mcp/tools/EdgarTools.cpp)
- [fincept-qt/src/mcp/tools/EquityResearchTools.cpp](fincept-qt/src/mcp/tools/EquityResearchTools.cpp)
- [fincept-qt/src/mcp/tools/MarketsTools.cpp](fincept-qt/src/mcp/tools/MarketsTools.cpp)
- [fincept-qt/src/mcp/tools/MetaTools.cpp](fincept-qt/src/mcp/tools/MetaTools.cpp)
- [fincept-qt/src/mcp/tools/NewsTools.cpp](fincept-qt/src/mcp/tools/NewsTools.cpp)
- [fincept-qt/src/mcp/tools/PaperTradingTools.cpp](fincept-qt/src/mcp/tools/PaperTradingTools.cpp)
- [fincept-qt/src/mcp/tools/PythonTools.cpp](fincept-qt/src/mcp/tools/PythonTools.cpp)
- [fincept-qt/src/mcp/tools/ReportBuilderTools.cpp](fincept-qt/src/mcp/tools/ReportBuilderTools.cpp)
- [fincept-qt/src/mcp/tools/SystemTools.cpp](fincept-qt/src/mcp/tools/SystemTools.cpp)
- [fincept-qt/src/mcp/tools/ThreadHelper.h](fincept-qt/src/mcp/tools/ThreadHelper.h)
- [fincept-qt/src/screens/auth/PricingScreen.cpp](fincept-qt/src/screens/auth/PricingScreen.cpp)
- [fincept-qt/src/screens/report_builder/ReportBuilderScreen.cpp](fincept-qt/src/screens/report_builder/ReportBuilderScreen.cpp)

</details>



## Overview

The Model Context Protocol (MCP) integration in Fincept Terminal exposes over 30 categories of financial and system tools to AI agents. This architecture bridges the high-level natural language reasoning of LLMs with the terminal's native C++20/Qt6 core and Python-based analytical scripts. By providing a standardized JSON-RPC interface, agents can fetch real-time market data, execute paper trades, manage portfolios, and navigate the terminal UI.

**Sources**: [fincept-qt/src/mcp/McpService.cpp:1-15](), [fincept-qt/src/mcp/McpProvider.cpp:1-21]()

---

## MCP Architecture & Data Flow

The MCP system operates as a bridge between the AI Agent runtime and internal terminal services. It consists of the `McpService` facade, the `McpProvider` registry for internal tools, and the `McpManager` for external server orchestration.

### Tool Retrieval and Execution Pipeline

As the tool catalog grows (exceeding 50+ tools), Fincept utilizes a "Tool RAG" (Retrieval-Augmented Generation) strategy. Instead of sending all schemas to the LLM, the `ToolRetriever` uses BM25 semantic ranking to surface the most relevant tools based on the user's natural language intent.

**Tool Execution Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Create a report for AAPL'"]
        Agent["AI Agent (CoreAgent)<br/>[finagent_core]"]
    end

    subgraph "MCP Bridge Layer"
        McpService["McpService<br/>[McpService.cpp]"]
        ToolRetriever["ToolRetriever (BM25)<br/>[ToolRetriever.cpp]"]
        McpProvider["McpProvider Registry<br/>[McpProvider.cpp]"]
    end

    subgraph "Code Entity Space (Internal Tools)"
        ReportTools["ReportBuilderTools::rb_add_component<br/>[ReportBuilderTools.cpp]"]
        NewsTools["NewsTools::get_news<br/>[NewsTools.cpp]"]
        RBService["ReportBuilderService<br/>[ReportBuilderService.cpp]"]
        MainThread["Main UI Thread<br/>(BlockingQueuedConnection)"]
    end

    UserQuery --> Agent
    Agent -->|tool_list query| ToolRetriever
    ToolRetriever -->|Ranked Matches| Agent
    Agent -->|tool_describe| McpProvider
    Agent -->|call_tool| McpProvider
    McpProvider -->|Invoke| ReportTools
    ReportTools -->|invokeMethod| MainThread
    MainThread --> RBService
```

**Sources**: [fincept-qt/src/mcp/ToolRetriever.h:2-20](), [fincept-qt/src/mcp/McpProvider.cpp:140-155](), [fincept-qt/src/mcp/tools/ReportBuilderTools.cpp:3-14]()

---

## Core Tool Categories

The terminal exposes 30+ tool categories. Below are the primary technical implementations for market, trading, and system operations.

### 1. ReportBuilderTools (Live Authoring)
These tools allow AI agents to construct financial reports in real-time. Because report mutations must happen on the main UI thread to maintain `QUndoStack` integrity, these tools utilize `Qt::BlockingQueuedConnection`.

| Tool Name | Description | Threading Model |
|:---|:---|:---|
| `rb_add_component` | Appends a chart, table, or text block | Main Thread Sync |
| `rb_update_component`| Modifies existing component config | Main Thread Sync |
| `rb_set_metadata` | Sets report title, author, and date | Main Thread Sync |
| `rb_get_document` | Returns full JSON state of the report | Worker Thread |

**Sources**: [fincept-qt/src/mcp/tools/ReportBuilderTools.cpp:45-58](), [fincept-qt/src/mcp/tools/ReportBuilderTools.cpp:177-185]()

### 2. NewsTools
Provides access to real-time financial news, sentiment analysis, and filtering.

| Tool Name | Functionality | Implementation |
|:---|:---|:---|
| `get_news` | Fetch headlines with category/sentiment filters | `NewsService::fetch_all_news` |
| `search_news` | Keyword search across headlines and summaries | `NewsClusterService` |
| `get_news_monitor` | List active news watchdogs/alerts | `NewsMonitorService` |

**Sources**: [fincept-qt/src/mcp/tools/NewsTools.cpp:35-73](), [fincept-qt/src/mcp/tools/NewsTools.cpp:143-172]()

### 3. PaperTradingTools
Interfaces with the internal `trading::PaperTrading` engine to simulate order execution.

| Tool Name | Action | Auth Level Required |
|:---|:---|:---|
| `pt_create_portfolio`| Initializes a paper account with balance | None |
| `pt_place_order` | Executes market/limit paper trades | `Authenticated` |
| `pt_list_portfolios` | Returns all virtual accounts | None |

**Sources**: [fincept-qt/src/mcp/tools/PaperTradingTools.cpp:16-52](), [fincept-qt/src/mcp/tools/PaperTradingTools.cpp:114-136]()

### 4. Meta & System Tools
Self-introspection tools used for "Tool RAG" and system health monitoring.

| Tool Name | Category | Purpose |
|:---|:---|:---|
| `tool_list` | `meta` | BM25 search over the tool catalog |
| `tool_describe` | `meta` | Fetch full JSON Schema for a specific tool |
| `get_app_info` | `system` | Version, platform, and Python availability |
| `system_health_check`| `system` | Check broker/WebSocket/DataHub status |

**Sources**: [fincept-qt/src/mcp/tools/MetaTools.cpp:95-112](), [fincept-qt/src/mcp/tools/SystemTools.cpp:73-95]()

---

## Technical Implementation: Schema & Validation

Every tool in the terminal is defined by a `ToolDef` which includes a `ToolSchema`. Before a tool handler is invoked, the `SchemaValidator` performs normalization and type checking.

### Argument Validation Logic
1. **Default Injection**: Missing optional parameters are populated from the schema's `default` values [fincept-qt/src/mcp/SchemaValidator.cpp:101-115]().
2. **Type Coercion**: The validator automatically coerces stringified numbers ("100" → 100.0) and booleans ("true" → true) often emitted by LLMs [fincept-qt/src/mcp/SchemaValidator.cpp:128-141]().
3. **Constraints**: Strings are checked against `pattern` (regex) and `enum` lists; numbers are checked against `minimum`/`maximum` [fincept-qt/src/mcp/SchemaValidator.cpp:43-62]().

### Internal vs. External Tool Names
To ensure compatibility across LLM providers (OpenAI, Anthropic, Gemini), internal tool names are encoded into a wire-safe format.
- **Internal**: `market.get_quote`
- **Wire-Safe**: `market-dot-get_quote`
- **OpenAI Format**: `fincept-terminal__market-dot-get_quote`

**Sources**: [fincept-qt/src/mcp/McpProvider.h:93-125](), [fincept-qt/src/mcp/SchemaValidator.cpp:1-30]()

---

## Management & Lifecycle

The `McpService` manages the overall tool ecosystem, including the lifecycle of external JSON-RPC servers.

**MCP Component Relationships**
```mermaid
graph LR
    subgraph "Management"
        McpService["McpService (Facade)<br/>[McpService.cpp]"]
        McpManager["McpManager (External)<br/>[McpManager.cpp]"]
    end

    subgraph "Registry"
        McpProvider["McpProvider (Internal)<br/>[McpProvider.cpp]"]
        ToolRetriever["ToolRetriever (Index)<br/>[ToolRetriever.cpp]"]
    end

    McpService --> McpManager
    McpService --> McpProvider
    McpProvider -->|generation_counter| ToolRetriever
    McpManager -->|servers_changed| McpService
```

1. **Initialization**: `McpService::initialize()` starts the `McpManager` and triggers auto-start for enabled external servers [fincept-qt/src/mcp/McpService.cpp:31-65]().
2. **Cache Invalidation**: Whenever external servers are added or removed, `McpService` invalidates its tool cache [fincept-qt/src/mcp/McpService.cpp:36-40]().
3. **Generation Tracking**: `McpProvider` maintains a `generation()` counter. `ToolRetriever` monitors this to rebuild the BM25 index whenever tools are registered or unregistered [fincept-qt/src/mcp/McpProvider.cpp:48-58](), [fincept-qt/src/mcp/ToolRetriever.cpp:215-225]().

**Sources**: [fincept-qt/src/mcp/McpService.cpp:31-72](), [fincept-qt/src/mcp/McpProvider.h:132-135](), [fincept-qt/src/mcp/ToolRetriever.h:95-100]()

---

# Page: Monitoring, Alerts & Auto-Update

# Monitoring, Alerts & Auto-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [fincept-qt/src/auth/SecurityAuditLog.cpp](fincept-qt/src/auth/SecurityAuditLog.cpp)
- [fincept-qt/src/services/file_manager/FileManagerService.cpp](fincept-qt/src/services/file_manager/FileManagerService.cpp)
- [fincept-qt/src/services/updater/UpdateService.cpp](fincept-qt/src/services/updater/UpdateService.cpp)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



## Purpose and Scope

The Monitoring, Alerts & Auto-Update system provides the infrastructure for terminal health, security, and lifecycle management. This includes the `UpdateService` for cross-platform binary updates via GitHub releases, the `DataHubInspector` for real-time developer diagnostics of the message bus, the `SecurityAuditLog` for tracking sensitive actions, and the `InactivityGuard` for workstation security. Additionally, a native Windows crash handler captures minidumps for post-mortem debugging.

---

## Auto-Update Mechanism (`UpdateService`)

The `UpdateService` is a singleton responsible for checking, downloading, and launching terminal updates [fincept-qt/src/services/updater/UpdateService.cpp:26-31](). It utilizes a remote JSON manifest (`updates.json`) to compare the local version against the latest available release for the specific platform and architecture.

### Update Data Flow

```mermaid
graph TD
    subgraph "GitHub Infrastructure"
        Manifest["updates.json"]
        ReleaseBin["Binary (.exe / .run / .dmg)"]
    end

    subgraph "UpdateService (C++)"
        Check["UpdateService::check_for_updates()"]
        Reply["UpdateService::on_manifest_reply_finished()"]
        SemVer["UpdateService::is_newer()"]
        Download["UpdateService::start_download()"]
        Verify["QCryptographicHash (SHA256)"]
        Launch["UpdateService::launch_installer()"]
    end

    subgraph "User Interface"
        Dialog["QMessageBox (Changelog)"]
        Progress["QProgressDialog"]
    end

    Check -->|GET| Manifest
    Manifest --> Reply
    Reply --> SemVer
    SemVer -->|New Version Found| Dialog
    Dialog -->|User Confirms| Download
    Download -->|GET| ReleaseBin
    ReleaseBin --> Verify
    Verify -->|Hash Match| Launch
    Download -.->|Progress Signal| Progress
```

### Manifest Schema and Versioning
The service parses `updates.json` which maps platform keys (e.g., `windows-x64`, `linux-x64`, `macos-arm64`) to version metadata [updates.json:4-26](). It performs a strict SemVer comparison via `parse_version` and `is_newer` [fincept-qt/src/services/updater/UpdateService.cpp:78-102]() to determine if an update is required.

**Key Functions:**
- `check_for_updates(bool silent)`: Initiates the manifest fetch. Silent mode is used for background checks on startup [fincept-qt/src/services/updater/UpdateService.cpp:106-118]().
- `current_platform_key()`: Detects the runtime environment (e.g., `windows-x64`, `macos-arm64`) using `QSysInfo` to select the correct update path [fincept-qt/src/services/updater/UpdateService.cpp:45-74]().
- `on_manifest_reply_finished()`: Handles the network response, parses the JSON, and triggers the update dialog if a newer version is found [fincept-qt/src/services/updater/UpdateService.cpp:163-195]().

**Sources**: [fincept-qt/src/services/updater/UpdateService.cpp:1-200](), [updates.json:1-27]()

---

## Developer Diagnostics: DataHub Inspector

The `DataHubInspector` is a developer tool located in the Settings domain [docs/ARCHITECTURE.md:158](). It provides a real-time view into the `DataHub` message bus, allowing engineers to monitor topic throughput, latency, and payload structure.

### Diagnostic Entities

| Entity | Code Identifier | Description |
| :--- | :--- | :--- |
| **Topic Monitor** | `DataHubInspector::topic_view` | Real-time list of active topics and update frequencies. |
| **Payload Viewer** | `DataHubInspector::detail_panel` | JSON-formatted view of the last message received on a topic. |
| **Throughput Gauge** | `DataHubInspector::stats_engine` | Metrics on messages per second (MPS) across the bus. |

**Sources**: [docs/ARCHITECTURE.md:150-162](), [docs/ARCHITECTURE.md:48-52]()

---

## Security & Reliability

### SecurityAuditLog
The `SecurityAuditLog` is a specialized service that records sensitive events to a persistent SQLite database [fincept-qt/src/auth/SecurityAuditLog.cpp:16-17](). It ensures that critical actions like authentication attempts or configuration changes are tracked even if the primary logger is not monitored.

**Key Methods:**
- `record(const QString& event, const QString& detail)`: Inserts a timestamped event into the `security_audit_log` table [fincept-qt/src/auth/SecurityAuditLog.cpp:16-38]().
- `recent(int limit)`: Retrieves the most recent audit events for display in administrative screens [fincept-qt/src/auth/SecurityAuditLog.cpp:40-62]().

### InactivityGuard
The terminal includes an `InactivityGuard` to secure workstations in institutional environments. It monitors user input (mouse/keyboard) and triggers a lock screen or session termination after a configurable period of inactivity.

### Crash Handler (Windows)
For Windows builds, a native crash handler is installed to capture unhandled exceptions using the Win32 API.

```mermaid
sequenceDiagram
    participant OS as Windows Kernel
    participant CH as CrashHandler (C++)
    participant Dbg as dbghelp.dll
    participant Disk as AppData/Local/FinceptTerminal/CrashDumps

    OS->>CH: Unhandled Exception (e.g. Access Violation)
    Note over CH: unhandled_exception_filter()
    CH->>CH: Generate Timestamped Filename
    CH->>Dbg: MiniDumpWriteDump()
    Dbg->>Disk: Write .dmp (DataSegs + ThreadInfo)
    CH->>OS: EXCEPTION_CONTINUE_SEARCH
    Note over OS: Windows Error Reporting (WER) Dialog
```

**Implementation Strategy:**
- **Vectored Exception Handling**: Uses `AddVectoredExceptionHandler` to ensure crashes are caught even if the CRT signal handlers are overridden.
- **Pre-allocation**: Avoids heap allocations during a crash by using static buffers for file paths.
- **Dump Depth**: Configured to capture `MiniDumpWithDataSegs` to ensure local variables are inspectable in WinDbg or Visual Studio.

**Sources**: [fincept-qt/src/auth/SecurityAuditLog.cpp:1-65](), [docs/ARCHITECTURE.md:60-66](), [docs/ARCHITECTURE.md:92-94]()

---

## Technical Stack Summary

| Component | Implementation | Primary Files |
| :--- | :--- | :--- |
| **Auto-Updater** | Qt Network + JSON Manifest | `UpdateService.cpp` [fincept-qt/src/services/updater/UpdateService.cpp:1-35]() |
| **Audit Logging** | SQLite + `Database` Singleton | `SecurityAuditLog.cpp` [fincept-qt/src/auth/SecurityAuditLog.cpp:9-14]() |
| **File Management** | `AppPaths` + Metadata Persistence | `FileManagerService.cpp` [fincept-qt/src/services/file_manager/FileManagerService.cpp:50-72]() |
| **Setup & Provisioning** | Bash/Batch Scripts | `setup.sh` [setup.sh:12-18]() |

**Sources**: [fincept-qt/src/services/updater/UpdateService.cpp:1-200](), [fincept-qt/src/auth/SecurityAuditLog.cpp:1-65](), [setup.sh:1-150]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/performance_issues.md](.github/ISSUE_TEMPLATE/performance_issues.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md](.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



## Purpose and Scope

This section provides a high-level guide for developers contributing to Fincept Terminal. It covers the project's contribution philosophy, the "Scope Gate" process, build system architecture, and development workflows. Fincept Terminal is a high-performance, native C++20 desktop application built on the Qt 6.8.3 framework, utilizing a dual-environment Python strategy for financial analytics and AI agents.

For detailed instructions, refer to the following child pages:
- **[Contributing Guidelines](#10.1)** — The Scope Gate process, architectural guardrails, and contributor recognition.
- **[Issue Templates & PR Workflow](#10.2)** — Templates, branch naming, and automated PR gates.
- **[Build System & CI/CD](#10.3)** — Cross-platform compilation, GitHub Actions, and deployment pipelines.
- **[Development Environment Setup](#10.4)** — Local setup for C++, Qt, and Python.
- **[Python Contributor Guide](#10.5)** — Organizing scripts, `PythonRunner` patterns, and AI agent extension.

## Contribution Philosophy: The Scope Gate

Fincept Terminal employs a strict **Scope Gate** policy to maintain architectural integrity and prevent "churn" (unsolicited formatting or minor wording changes). Every Pull Request must link to a maintainer-approved issue [[.github/CONTRIBUTING.md:23-31]]().

### Issue Labeling Requirements
Before writing code, developers must claim or open an issue and wait for one of the following labels to be applied by a maintainer:
- `good-first-issue`: Newcomer-friendly, pre-approved.
- `help-wanted`: Open for external contribution.
- `scope:approved`: Approach agreed upon with a maintainer.

PRs against issues without these labels are automatically flagged by the `PR Scope Gate` workflow and closed after 7 days [[.github/CONTRIBUTING.md:31]]().

**Sources:** [[.github/CONTRIBUTING.md:1-31]](), [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:7-15]](), [[.github/ISSUE_TEMPLATE/feature_request.md:9-13]]()

## Technology Stack & Architecture

The application is structured as a native C++20 application with a multi-process Python bridge, managing approximately 342,000 lines of C++ and over 1,400 Python scripts [[docs/ARCHITECTURE.md:17-19]]().

| Component | Technology | Role |
|-----------|------------|------|
| **Core Framework** | Qt 6.8.3 EXACT | UI, Networking (HTTP/WS), and Sql (SQLite) [[docs/CONTRIBUTING.md:41-44]]() |
| **Language** | C++20 | MSVC 19.38 / GCC 12.3 / Apple Clang 15.0 [[docs/CONTRIBUTING.md:40]]() |
| **Build System** | CMake 3.27.7+ | Cross-platform build with Ninja 1.11.1 [[docs/CONTRIBUTING.md:48]]() |
| **Python Runtime** | Python 3.11.9 | Analytics, AI Agents, and Data Fetchers [[docs/CONTRIBUTING.md:45]]() |
| **Persistence** | SQLite | 26 typed repositories via `BaseRepository<T>` [[docs/ARCHITECTURE.md:23]]() |

### Natural Language to Code Entity Space: Application Core

**Title: Application Entry and Component Interaction**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserStart["User starts Terminal"]
        ScreenNav["User switches Screens"]
        DataUpdate["Data arrives in UI"]
    end

    subgraph "Code Entity Space (C++)"
        Main["main.cpp"]
        MW["MainWindow"]
        DSR["DockScreenRouter"]
        DH["DataHub"]
        PR["PythonRunner"]
        Repo["BaseRepository"]
    end

    UserStart --> Main
    Main --> MW
    MW --> DSR
    ScreenNav --> DSR
    DSR -- "lazy_load" --> Screen["BaseWidget/IStatefulScreen"]
    DataUpdate -- "subscribe()" --> DH
    Screen -- "run()" --> PR
    PR -- "publish()" --> DH
    DH -- "notify" --> Screen
    Screen -- "persist" --> Repo
```

**Sources:** [[docs/ARCHITECTURE.md:31-70]](), [[docs/CONTRIBUTING.md:141-158]](), [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:83-99]]()

## Development Workflows

### Python Integration
Python powers over 100 scripts including 34 Analytics modules and 80+ data fetchers [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:3-4]](). C++ invokes these scripts via the `PythonRunner` singleton.

**Title: Python Execution Flow**

```mermaid
graph LR
    subgraph "C++ Entity Space"
        Service["DataService"]
        Runner["PythonRunner::instance()"]
    end

    subgraph "Python Entity Space"
        Script["scripts/Analytics/..."]
        Standard["fincept_output_standard.py"]
    end

    Service -- "run(script_path, args)" --> Runner
    Runner -- "QProcess spawn" --> Script
    Script -- "JSON stdout" --> Standard
    Standard -- "TOKEN:DATA" --> Runner
    Runner -- "callback/signal" --> Service
```

**Sources:** [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:83-109]](), [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:48-49]]()

### Build & CI/CD
The build pipeline utilizes GitHub Actions to verify cross-platform compatibility. Automated scripts `setup.sh` (Linux/macOS) and `setup.bat` (Windows) are provided to enforce pinned toolchain versions [[setup.sh:12-17]](), [[docs/CONTRIBUTING.md:71-78]]().

| Pipeline | Trigger | Output |
|----------|---------|--------|
| `build-cpp.yml` | Pull Request | Compilation verification & Linting [[.github/CONTRIBUTING.md:47]]() |
| `release.yml` | Version Tag (`v*`) | `.exe` (Windows), `.run` (Linux), `.dmg` (macOS) [[updates.json:1-27]]() |

**Sources:** [[setup.sh:1-43]](), [[.github/CONTRIBUTING.md:45-48]](), [[updates.json:1-27]]()

## Code Quality & Guardrails

To ensure terminal stability, all contributors must adhere to these "Golden Rules" found in the PR checklist [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:43-53]]():

1. **No UI Thread Blocking**: Never call blocking functions (like `waitForFinished()`) on the main thread [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:46]]().
2. **DataHub Discipline**: Respect rules D1–D5 when touching data flow to prevent flooding the message bus [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:51]]().
3. **Python Execution**: Use `PythonRunner::instance().run()` instead of raw `QProcess` [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:48]]().
4. **Lifecycle Management**: Start/Stop timers and network polls in `showEvent()` and `hideEvent()` [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:47]]().
5. **No Python print()**: Use `logger.info` or `logger.warning` in scripts to ensure proper C++ log integration [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:49]]().

**Sources:** [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:43-53]](), [[.github/CONTRIBUTING.md:35-43]]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/performance_issues.md](.github/ISSUE_TEMPLATE/performance_issues.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md](.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



This document outlines the **Scope Gate** contribution process, technical guardrails, and quality standards for Fincept Terminal. As a native C++20/Qt6 financial intelligence platform, we enforce strict architectural discipline to ensure performance and stability.

## The Scope Gate Process

Fincept Terminal uses an automated "Scope Gate" to manage contributions. This prevents churn and ensures all work aligns with the project's roadmap.

### Issue Labeling Requirements
Before writing code, you must open an issue using the appropriate template (Feature, Bug, Improvement, Performance, or Documentation) and wait for a maintainer to apply one of the following labels:

| Label | Meaning |
|:---|:---|
| `good-first-issue` | Newcomer-friendly, pre-approved scope. Anyone may PR against it. |
| `help-wanted` | Open for external contribution, pre-approved scope. |
| `scope:approved` | Maintainer-approved approach. Required for all other features or refactors. |

PRs that do not link to an issue with one of these labels are auto-flagged by the `PR Scope Gate` workflow and closed after 7 days if no approval is granted [[.github/CONTRIBUTING.md:23-31](), [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:9-10]()].

### Anti-Churn Rules
To maintain a clean history and minimize review overhead, the following are strictly prohibited:
*   **Auto-formatter churn:** Do not run `clang-format`, `black`, `isort`, or `prettier` on existing files. Match the surrounding style exactly. PRs with excessive reformatting will be closed without review [[.github/CONTRIBUTING.md:41-43](), [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:13-14]()].
*   **Wording/Comment-only PRs:** Single-line string edits, typo fixes in logs, or renaming local variables are not accepted unless explicitly requested [[.github/CONTRIBUTING.md:35-37]()].
*   **Topic Branches:** Never submit PRs from your fork's `main` branch. Use descriptive names like `fix/execute-multi-user-config` or `feat/crypto-depth-chart` [[.github/CONTRIBUTING.md:53-55](), [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:11]()].

Sources: [[.github/CONTRIBUTING.md:11-17](), [.github/CONTRIBUTING.md:23-43](), [.github/ISSUE_TEMPLATE/feature_request.md:10-13]()]

## Architectural Guardrails

Contributors must adhere to the following technical constraints to maintain terminal responsiveness and data integrity.

### 1. UI Thread Discipline
The Qt main thread must **never** be blocked. Long-running operations must be moved to worker threads.
*   **Prohibited:** Calling `waitForFinished()` on the main thread [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:47]()].
*   **Timer Management:** Timers should be started in `showEvent()` and stopped in `hideEvent()` to conserve CPU when widgets are not visible [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:48]()].

### 2. PythonRunner Usage
All Python execution must go through the `PythonRunner` singleton defined in `python_runner.cpp`. Raw `QProcess` calls for Python scripts are forbidden as they bypass environment management and credential injection [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:49](), [docs/PYTHON_CONTRIBUTOR_GUIDE.md:85-93]()].

### 3. DataHub Discipline
The `DataHub` is the central nervous system for all market and application data.
*   **D1 (No UI-to-UI):** Widgets should not talk to each other directly; they must communicate via `DataHub` topics [[docs/ARCHITECTURE.md:76-77](), [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:51]()].
*   **D4 (Topic Naming):** Follow the established topic hierarchy (e.g., `market:*`, `news:*`, `broker:*`) [[docs/ARCHITECTURE.md:106-121]()].
*   **Coalescing:** High-frequency updates must be coalesced to avoid saturating the UI event loop.

### Contribution Logic Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        IDEA["Feature Idea / Bug Report"]
        TEMPLATE["Issue Template Selection"]
    end

    subgraph "GitHub Automation (Code Entity Space)"
        GATE_WF["pr-gate.yml"]
        ISSUE_TPL[".github/ISSUE_TEMPLATE/"]
        PR_TPL[".github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md"]
    end

    subgraph "Contributor Action"
        PR_SUBMIT["PR Submission from Topic Branch"]
        LINK_ISSUE["Closes #NNN"]
    end

    IDEA --> TEMPLATE
    TEMPLATE -- "Select Template" --> ISSUE_TPL
    ISSUE_TPL -- "Maintainer Adds Label" --> PR_SUBMIT
    PR_SUBMIT --> PR_TPL
    PR_TPL --> LINK_ISSUE
    LINK_ISSUE --> GATE_WF
    GATE_WF -- "Check Labels" --> PASS["Review Started"]
    GATE_WF -- "Missing Labels" --> FAIL["Auto-Flag/Close"]
```

Sources: [[.github/CONTRIBUTING.md:23-31](), [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:7-18](), [docs/ARCHITECTURE.md:72-77]()]

## Python Scripting Standards

When contributing Python-based analytics or agents located in `fincept-qt/scripts/`:
*   **Logging:** Never use `print()`. Use `logger.info` or `logger.warning` to ensure output is captured by the C++ `PythonRunner` [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:50](), [docs/PYTHON_CONTRIBUTOR_GUIDE.md:115-139]()].
*   **Input/Output:** All scripts must use JSON for communication via `stdin`/`stdout` [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:115-121]()].
*   **Environment:** The terminal manages two primary virtual environments: `venv-numpy1` and `venv-numpy2` [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:95]()].

## Contributor Recognition

The contributor list is **manually curated** based on substantive impact rather than commit count. Inclusion requires:
1.  **3+ merged non-trivial PRs** (>50 lines of real code each, excluding formatting/comments).
2.  **OR 1 substantive feature** (e.g., a new screen, a major broker integration, or a core refactor).

PRs that only add the author to a credits file or `CODEOWNERS` will be closed on sight [[.github/CONTRIBUTING.md:81-90]()].

### Contributor Recognition Logic

```mermaid
graph LR
    subgraph "Contribution Metrics"
        PR_COUNT["PR Count"]
        PR_SIZE["Code Delta (>50 lines)"]
        FEATURE["Substantive Feature?"]
    end

    subgraph "Curation Process"
        MANUAL_REVIEW["Maintainer Review"]
        CONTRIB_POLICY[".github/CONTRIBUTING.md"]
    end

    PR_COUNT -- ">= 3" --> AND_GATE{AND}
    PR_SIZE --> AND_GATE
    AND_GATE -- "YES" --> MANUAL_REVIEW
    FEATURE -- "YES" --> MANUAL_REVIEW
    MANUAL_REVIEW --> CONTRIB_POLICY
```

Sources: [[.github/CONTRIBUTING.md:81-90](), [docs/ARCHITECTURE.md:15-25]()]

---

# Page: Issue Templates & PR Workflow

# Issue Templates & PR Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/performance_issues.md](.github/ISSUE_TEMPLATE/performance_issues.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md](.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/pr-stale-close.yml](.github/workflows/pr-stale-close.yml)
- [docs/adr/README.md](docs/adr/README.md)
- [fincept-qt/scripts/agents/finagent_core/agentic/reflector.py](fincept-qt/scripts/agents/finagent_core/agentic/reflector.py)
- [fincept-qt/scripts/agents/finagent_core/agentic/runner.py](fincept-qt/scripts/agents/finagent_core/agentic/runner.py)
- [fincept-qt/src/core/events/TypedEvents.h](fincept-qt/src/core/events/TypedEvents.h)

</details>



## Purpose & Scope

This document describes the structured issue reporting and pull request (PR) workflow for Fincept Terminal. To maintain high code quality and prevent "contributor-list farming," the project enforces a strict **Scope Gate** policy. This ensures every code change is linked to a maintainer-approved issue and follows architectural guardrails.

---

## Contribution Policy (The "Scope Gate")

Fincept Terminal employs an automated gate to manage contributions. PRs that do not follow these rules are automatically flagged and closed after 7 days by the `PR Scope Gate` workflow [[.github/workflows/pr-gate.yml:1-114]]().

### The Golden Rules
1. **Open an Issue First**: You must wait for a maintainer to add one of the following labels to an issue before submitting a PR [[.github/CONTRIBUTING.md:13-14]]():
   - `good-first-issue`: Newcomer-friendly, pre-approved [[.github/CONTRIBUTING.md:27]]().
   - `help-wanted`: Open for external contribution [[.github/CONTRIBUTING.md:28]]().
   - `scope:approved`: Approach agreed upon with a maintainer [[.github/CONTRIBUTING.md:29]]().
2. **Topic Branches Only**: Never submit PRs from your fork's `main` branch. Use naming conventions like `fix/`, `feat/`, `perf/`, or `refactor/` [[.github/CONTRIBUTING.md:53-56]]().
3. **No Formatter Churn**: Do not run `clang-format`, `black`, or `isort` on existing code. Match the surrounding style exactly [[.github/CONTRIBUTING.md:41-44]]().
4. **One Logical Change**: Bundle only one feature or fix per PR to minimize diff noise [[.github/CONTRIBUTING.md:49-52]]().

### Automated PR Gate Logic
The `pr-gate.yml` workflow evaluates every incoming PR against these criteria:

| Check | Logic | File Reference |
|-------|-------|----------------|
| **Linked Issue** | Must contain `Closes #NNN` or `Fixes #NNN` in the body or via GitHub sidebar. | [[.github/workflows/pr-gate.yml:41-64]]() |
| **Approval Label** | The linked issue must carry an approved label. | [[.github/workflows/pr-gate.yml:67-74]]() |
| **Bypass** | Maintainers can bypass by adding `scope:approved` directly to the PR. | [[.github/workflows/pr-gate.yml:34-36]]() |
| **Branch Check** | Warns if the PR is from the fork's `main` or `master`. | [[.github/workflows/pr-gate.yml:29-32, 89-93]]() |

**Sources:** [[.github/CONTRIBUTING.md:1-96]](), [[.github/workflows/pr-gate.yml:1-149]]()

---

## Issue Template System

The repository provides five specialized templates in `.github/ISSUE_TEMPLATE/`. All templates automatically apply the `status:triage` label [[.github/ISSUE_TEMPLATE/feature_request.md:5]]().

### 1. Feature Request (`feature_request.md`)
Used to suggest new screens or functionality.
- **Labels**: `type:feature`
- **Requirements**: Clear description of the feature and the specific problem it solves [[.github/ISSUE_TEMPLATE/feature_request.md:15-20]]().

### 2. Bug Report (`bug_report.md`)
Used for unexpected behavior or crashes.
- **Labels**: `type:bug`
- **Requirements**: OS, Fincept version, Qt version, and full error logs/crash dumps [[.github/ISSUE_TEMPLATE/bug_report.md:24-32]]().

### 3. Improvement (`improvement.md`)
Used for enhancements to existing features (e.g., UI tweaks).
- **Labels**: `type:enhancement`
- **Constraint**: Unsolicited PRs for single-line string tweaks or wording changes are closed on sight [[.github/ISSUE_TEMPLATE/improvement.md:12-14]]().

### 4. Performance (`performance_issues.md`)
Used for UI freezing, high CPU/Memory usage, or startup delays.
- **Labels**: `type:performance`
- **Requirements**: Observed vs. Expected behavior and environment measurements [[.github/ISSUE_TEMPLATE/performance_issues.md:24-28]]().

### 5. Documentation (`documentation.md`)
Used for missing or incorrect documentation.
- **Labels**: `type:documentation`
- **Exception**: Single-line typo fixes in `README.md` or `docs/*.md` may be submitted directly without an issue [[.github/ISSUE_TEMPLATE/documentation.md:10-14]]().

**Sources:** [[.github/ISSUE_TEMPLATE/feature_request.md]](), [[.github/ISSUE_TEMPLATE/bug_report.md]](), [[.github/ISSUE_TEMPLATE/improvement.md]](), [[.github/ISSUE_TEMPLATE/performance_issues.md]](), [[.github/ISSUE_TEMPLATE/documentation.md]]()

---

## PR Template & Architecture Checklist

The PR template at `.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md` acts as a mandatory checklist for developers.

### Technical Guardrails
PRs must adhere to the following architectural rules defined in the checklist:

| Rule | Implementation Detail | File Reference |
|------|-----------------------|----------------|
| **Non-Blocking UI** | Never use `waitForFinished()` on the main thread. | [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:46]]() |
| **Widget Lifecycle** | Timers must start/stop in `showEvent()` and `hideEvent()`. | [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:47]]() |
| **Python Execution** | Use `PythonRunner::instance().run()`, never raw `QProcess`. | [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:48]]() |
| **Python Logging** | Use `logger.info`, never `print()`. | [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:49]]() |
| **DataHub Discipline** | Must respect rules D1–D5 for message flow. | [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:51]]() |

### Automated Stale Management
The `pr-stale-close.yml` workflow runs daily. It identifies PRs with the `needs-scope-approval` label. If the label remains for 7+ days without a maintainer-approved issue being linked, the PR is closed and labeled `invalid` [[.github/workflows/pr-stale-close.yml:13-34]]().

**Sources:** [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:1-56]](), [[.github/workflows/pr-stale-close.yml:1-34]]()

---

## Workflow Visualization

### Issue to PR Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space (Issue)"
        User["User/Contributor"] -->|"Submit Template"| Issue["GitHub Issue<br/>(status:triage)"]
        Maintainer["Maintainer"] -->|"Review Approach"| Approved["Add 'scope:approved'<br/>or 'help-wanted'"]
    end

    subgraph "Code Entity Space (Implementation)"
        Approved -->|"Create Branch"| Branch["topic/feature-name"]
        Branch -->|"Write C++/Python"| Code["Code Changes"]
        Code -->|"Submit PR"| PR["Pull Request<br/>(linked to Issue)"]
    end

    subgraph "Automation Space (GitHub Actions)"
        PR -->|"Trigger"| Gate["pr-gate.yml"]
        Gate -->|"Verify Issue Label"| LabelCheck{"Is Issue Approved?"}
        LabelCheck -->|"No"| Blocked["Label: needs-scope-approval<br/>Comment: Blocked"]
        LabelCheck -->|"Yes"| Pass["CI: build-cpp.yml"]
        Blocked -->|"7 Days Idle"| Stale["pr-stale-close.yml<br/>(Close PR)"]
    end

    Pass -->|"Manual Review"| Merge["Merge to main"]
```
**Sources:** [[.github/workflows/pr-gate.yml:17-149]](), [[.github/workflows/pr-stale-close.yml:13-34]](), [[.github/CONTRIBUTING.md:23-34]]()

### PR Scope Gate Data Flow

This diagram tracks how the `pr-gate.yml` script extracts data from the GitHub context to make a "Close vs. Keep" decision.

```mermaid
graph LR
    subgraph "Input Data"
        PR_Body["PR Body Text"]
        PR_Ref["PR Head Branch Name"]
        PR_Labels["PR Labels"]
    end

    subgraph "Extraction Logic (actions/github-script)"
        Regex["closesRegex"]
        GraphQL["closingIssuesReferences"]
        BranchCheck["ref === 'main'"]
    end

    subgraph "Validation"
        IssueAPI["github.rest.issues.get"]
        LabelVerify["Check for APPROVED_LABELS"]
    end

    PR_Body --> Regex
    Regex -->|"Linked Issue ID"| IssueAPI
    GraphQL -->|"Linked Issue ID"| IssueAPI
    IssueAPI --> LabelVerify
    PR_Ref --> BranchCheck
    PR_Labels -->|"scope:approved"| BypassCheck["Bypass Check"]

    LabelVerify -->|"Missing"| Problems["scopeProblems.push()"]
    BypassCheck -->|"True"| PassCheck["Approved = True"]
    BranchCheck -->|"Fork Main"| Advisories["advisories.push()"]

    Problems -->|"length > 0"| Output["core.setOutput('blocked', 'true')"]
```
**Sources:** [[.github/workflows/pr-gate.yml:21-149]](), [[.github/CONTRIBUTING.md:49-56]]()

---

## Contributor Recognition

The contributor list is manually curated. To be included, a contributor must meet one of the following criteria [[.github/CONTRIBUTING.md:81-88]]():
- **3+ Merged PRs**: Must be non-trivial (>50 lines of real code change).
- **1 Substantive Feature**: A new screen, broker integration, new data source, or major refactor.

**Sources:** [[.github/CONTRIBUTING.md:81-90]]()

---

# Page: Build System & CI/CD

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/python/PythonSetupManager.cpp](fincept-qt/src/python/PythonSetupManager.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp](fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp)
- [fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp](fincept-qt/src/screens/dashboard/widgets/LoadingOverlay.cpp)
- [fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp](fincept-qt/src/screens/dashboard/widgets/VideoPlayerWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h)
- [fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp](fincept-qt/src/screens/data_mapping/DataMappingScreen.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.cpp)
- [fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h](fincept-qt/src/screens/geopolitics/ConflictMonitorPanel.h)
- [fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp](fincept-qt/src/screens/geopolitics/GeopoliticsScreen.cpp)
- [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp](fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



Fincept Terminal employs a robust, cross-platform build system centered on **CMake 3.27+** and **Qt 6.8.3**. The infrastructure is designed to enforce strict compiler versioning, provide high-performance compilation via caching and unity builds, and automate the generation of native installers for Windows, Linux, and macOS.

## Build System Architecture

The build system is managed through `fincept-qt/CMakeLists.txt`. It enforces a "pinned toolchain" philosophy to prevent compiler-version drift that often leads to subtle runtime bugs or template compilation errors.

### Toolchain Enforcement
The build will terminate immediately if the detected compiler versions do not meet the minimum requirements. This prevents users from hitting cryptic template errors 10 minutes into a compile:
*   **MSVC**: 19.40 (Visual Studio 2022 17.10) [fincept-qt/CMakeLists.txt:58-67]()
*   **GCC**: 12.3 [fincept-qt/CMakeLists.txt:68-72]()
*   **Clang**: 15.0 (Apple Clang 15.2) [fincept-qt/CMakeLists.txt:73-77]()

### Compilation Optimizations
To accelerate developer iteration, the build system integrates several performance-oriented features:
1.  **Compiler Caching**: Automatically detects `ccache` or `sccache`. It uses a custom wrapper script (`ccache_launcher.cmd` or `.sh`) to export environment variables like `CCACHE_PCH_EXTSUM` and `CCACHE_SLOPPINESS` to ensure Precompiled Headers (PCH) are compatible with the cache [fincept-qt/CMakeLists.txt:91-142]().
2.  **Windows Resource Handling**: Bypasses the standard CMake `llvm-rc` wrapper when using `clang-cl` to avoid incompatible flag inheritance, instead finding and using `rc.exe` directly from the Windows SDK [fincept-qt/CMakeLists.txt:11-34]().
3.  **LTO/IPO**: Link-time optimization is supported via `FINCEPT_ENABLE_LTO` to improve execution speed in production binaries.

**Sources:** [fincept-qt/CMakeLists.txt:1-142]()

---

## CI/CD Pipeline

The project utilizes GitHub Actions for continuous verification and production release.

### 1. Verification Pipeline (`build-cpp.yml`)
Triggered manually, this workflow verifies the buildability of the C++ terminal across five distinct targets. It ensures that cross-compilation for Windows ARM64 and macOS Intel/Silicon remains functional.

| Platform | Architecture | Runner | Compiler |
| :--- | :--- | :--- | :--- |
| **Windows** | x64 | windows-2022 | MSVC 19.40 |
| **Windows** | ARM64 | windows-2022 | MSVC (Cross) |
| **Linux** | x64 | ubuntu-22.04 | GCC 12.3 |
| **macOS** | ARM64 | macos-15 | Apple Clang 15 |
| **macOS** | x64 | macos-15 | Clang (Cross) |

**Sources:** [.github/workflows/build-cpp.yml:13-65]()

### 2. Production Pipeline (`release.yml`)
Triggered by git tags (`v*`), this pipeline generates the final distribution artifacts.

```mermaid
graph TD
    subgraph "Release Trigger"
        TAG["Git Tag v*"]
    end

    subgraph "Windows Packaging"
        W_BUILD["CMake -DFINCEPT_BUILD_INSTALLER=ON"]
        W_DEPLOY["windeployqt.exe"]
        W_IFW["Qt Installer Framework (QtIFW)"]
        W_EXE["FinceptTerminal-Windows-x64-setup.exe"]
    end

    subgraph "Linux Packaging"
        L_BUILD["CMake Build (Release)"]
        L_APP["AppImageBuilder / .run script"]
        L_IMG["FinceptTerminal-Linux-x64-setup.run"]
    end

    subgraph "macOS Packaging"
        M_BUILD["CMake Build (Release)"]
        M_DEPLOY["macdeployqt"]
        M_SIGN["Ad-hoc Codesigning"]
        M_DMG["FinceptTerminal-macOS-arm64.dmg"]
    end

    TAG --> W_BUILD
    TAG --> L_BUILD
    TAG --> M_BUILD

    W_BUILD --> W_DEPLOY --> W_IFW --> W_EXE
    L_BUILD --> L_APP --> L_IMG
    M_BUILD --> M_DEPLOY --> M_SIGN --> M_DMG
```
**Sources:** [.github/workflows/release.yml:1-101](), [README.md:65-75]()

---

## Multi-Platform Compilation Details

### Windows (.exe & QtIFW)
Windows builds utilize `vcpkg` to provide OpenSSL dev libs (`libcrypto.lib`) [release.yml:39-48](). The production pipeline uses `windeployqt.exe` to bundle necessary DLLs (Core, Gui, Widgets, Charts, etc.) and manually copies the MSVC runtime (`vcruntime140.dll`, `msvcp140.dll`) and OpenSSL binaries to ensure a self-contained installation [release.yml:108-162](). The final installer is created using the **Qt Installer Framework (QtIFW)** [release.yml:59-69]().

### Linux (AppImage & .run)
Linux builds are performed on Ubuntu 22.04 but require `gcc-12` and `g++-12` from the toolchain PPA [build-cpp.yml:88-109](). The `Dockerfile` provides an alternative path using `debian:trixie-slim` for a modern glibc and GCC 13 [Dockerfile:40-115]().

### macOS (.dmg & Codesigning)
macOS builds target a minimum version of **13.0 (Ventura)** [build-cpp.yml:53](). The pipeline uses `macdeployqt` to create the `.app` bundle. Ad-hoc codesigning is applied to allow the binary to run on Apple Silicon.

**Sources:** [.github/workflows/release.yml:102-162](), [.github/workflows/build-cpp.yml:88-109](), [Dockerfile:40-115]()

---

## Docker & Containerization

Fincept Terminal supports a multi-arch Docker build strategy using BuildKit. This allows the terminal to run in X11-forwarded environments.

### Multi-Arch Logic
The `Dockerfile` uses `TARGETARCH` to dynamically select the correct Qt kit (`linux_gcc_64` vs `linux_gcc_arm64`) and CMake binaries [Dockerfile:42-83]().

```mermaid
graph LR
    subgraph "Dockerfile Build Stages"
        B_BASE["debian:trixie-slim (Builder)"]
        B_DEPS["apt-get g++-13 / python3"]
        B_QT["aqtinstall (Qt 6.8.3)"]
        B_SRC["cmake --build /src/fincept-qt"]
        B_RUN["debian:trixie-slim (Runtime)"]
    end

    B_BASE --> B_DEPS
    B_DEPS --> B_QT
    B_QT --> B_SRC
    B_SRC --> B_RUN
```

**Key Docker Components:**
*   **aqtinstall**: Automates the installation of Qt 6.8.3 with `qtcharts`, `qtwebsockets`, and `qtmultimedia` modules [Dockerfile:130-138]().
*   **Runtime Environment**: The final stage installs runtime dependencies like `libpulse0`, `libgstreamer1.0-0`, and `libxcb-xinerama0` to ensure the binary can launch on a headless or standard Linux host [Dockerfile:162-185]().

**Sources:** [Dockerfile:1-185](), [.dockerignore:1-28]()

---

## Quality Gate & CI Jobs

Beyond compilation, the CI infrastructure enforces architectural and code quality rules.

### Static Analysis & Linting
*   **clang-format**: Enforces the project's coding style.
*   **clang-tidy**: Performs static analysis to catch bugs and enforce C++20 best practices.
*   **datahub-discipline**: A custom CI check that prevents UI screens from bypassing the `DataHub` message bus by calling `PythonRunner` or internal service fetchers directly.

### Localization Pipeline
The `translate-readme.yml` workflow automatically maintains README translations in `docs/translations/` for seven languages (es, zh-CN, ja, fr, ko, de, hi) using the `dephraiim/translate-readme` action [translate-readme.yml:1-87]().

**Sources:** [.github/workflows/translate-readme.yml:1-87](), [.github/workflows/lint.yml:1-156]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [fincept-qt/CMakePresets.json](fincept-qt/CMakePresets.json)
- [fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py](fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py](fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py](fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.cpp](fincept-qt/src/screens/backtesting/BacktestingScreen.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.h](fincept-qt/src/screens/backtesting/BacktestingScreen.h)
- [fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp](fincept-qt/src/screens/dashboard/canvas/WidgetRegistry.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.cpp)
- [fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h](fincept-qt/src/screens/dashboard/widgets/WebScraperWidget.h)
- [fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp](fincept-qt/src/screens/portfolio/views/AnalyticsSectorsView.cpp)
- [fincept-qt/src/services/backtesting/BacktestingService.cpp](fincept-qt/src/services/backtesting/BacktestingService.cpp)
- [fincept-qt/src/services/backtesting/BacktestingTypes.h](fincept-qt/src/services/backtesting/BacktestingTypes.h)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



## Purpose and Scope

This document guides developers through setting up a local development environment for contributing to Fincept Terminal. Fincept Terminal is a native C++20 application built with the Qt 6.8.3 framework. It utilizes a multi-runtime architecture involving C++ for the core UI and infrastructure, and an embedded Python runtime for financial analytics and AI agents.

**Related Pages:**
- For first-run setup process (Python virtual environment creation), see [2.2. First Run & Environment Setup]()
- For the build system and CI/CD pipeline details, see [3.1. Technology Stack & Build System]()
- For guidelines on contributing Python scripts, see [10.5. Python Contributor Guide]()

---

## Development Environment Architecture

The development environment is designed to mirror the production toolchain as closely as possible, enforcing pinned versions for the compiler, CMake, and Qt to prevent configuration drift.

### Toolchain Specification

| Component | Pinned Version | File/Line Reference |
|-----------|----------------|---------------------|
| **C++ Compiler** | GCC 12.3+ / MSVC 19.38+ / Clang 15.0+ | [setup.sh:16-17]() |
| **CMake** | 3.27.7 | [setup.sh:15-15]() |
| **Qt Framework** | 6.8.3 | [setup.sh:13-13]() |
| **Python** | 3.11.9+ | [setup.sh:14-14]() |

### System Logic Flow

The following diagram bridges the high-level setup steps to the specific configuration entities in the codebase.

**Title: Environment Setup Logic Flow**
```mermaid
graph TD
    subgraph "System_Requirements"
        [OS_Platform] --> [setup.sh_Script]
        [OS_Platform] --> [Dockerfile]
    end

    subgraph "Build_Configuration_Space"
        [CMakePresets.json] --> [base_preset]
        [base_preset] --> [win-dev]
        [base_preset] --> [linux-release]
        [base_preset] --> [macos-release]
    end

    subgraph "Python_Runtime_Space"
        [PythonSetupManager] --> [venv-numpy1]
        [PythonSetupManager] --> [venv-numpy2]
        [PythonRunner] --> [venv_selection]
    end

    [setup.sh_Script] --> [aqtinstall]
    [aqtinstall] --> [Qt_6.8.3_Installation]
    [Qt_6.8.3_Installation] --> [CMakePresets.json]
    [venv_selection] --> [PythonRunner_run]
```
**Sources:** [setup.sh:12-17](), [fincept-qt/CMakePresets.json:5-63](), [Dockerfile:51-53]()

---

## Local Machine Setup

### 1. Compiler Installation
Developers must install the platform-specific compiler version. The build system and setup scripts verify these versions before proceeding.

*   **Windows:** Visual Studio 2022 (MSVC 19.38+) with Ninja on PATH [fincept-qt/CMakePresets.json:32-32]().
*   **Linux:** GCC 12.3 or newer (e.g., `g++-13` on Debian Trixie) [Dockerfile:95-95](), [setup.sh:131-131]().
*   **macOS:** Xcode 15.2 (Apple Clang 15.0) [setup.sh:136-137]().

### 2. Qt 6.8.3 Installation
Qt must be installed to specific paths for the `CMakePresets.json` to auto-detect the kits.

*   **Recommended Tool:** `aqtinstall` (CLI). The `setup.sh` script automates this installation to a `.qt` directory within the project root [setup.sh:158-160]().
*   **Required Modules:** `qtcharts`, `qtwebsockets`, `qtmultimedia` [Dockerfile:135-135](), [setup.sh:173-173]().
*   **Manual Paths:** If not using the automated script, set `Qt6_DIR` or `CMAKE_PREFIX_PATH` to your installation [fincept-qt/CMakePresets.json:32-32]().

### 3. Python Environment Setup
The terminal requires Python 3.11+. On macOS, the `setup.sh` script includes a "self-heal" routine to fix Homebrew Python's `pyexpat` linkage issues on recent macOS versions (26+) [setup.sh:96-121]().

**Sources:** [setup.sh:13-17](), [setup.sh:169-178](), [Dockerfile:130-138]()

---

## Build Workflows

### Using CMake Presets
The project provides `CMakePresets.json` to standardize builds across the team.

| Preset Name | Platform | Build Type | Description |
|-------------|----------|------------|-------------|
| `win-dev` | Windows | RelWithDebInfo | Fast incremental rebuilds (~10s), Unity Build OFF [fincept-qt/CMakePresets.json:17-26](). |
| `win-release` | Windows | Release | Standard release build for Windows x64 [fincept-qt/CMakePresets.json:30-38](). |
| `linux-release` | Linux | Release | Release build for Linux x86_64 [fincept-qt/CMakePresets.json:42-49](). |
| `macos-release` | macOS | Release | Release build for macOS (target 13.0+) [fincept-qt/CMakePresets.json:53-61](). |

### Build Commands
```bash
# 1. Configure using a preset
cmake --preset linux-release

# 2. Build the project
cmake --build --preset linux-release --parallel 4
```
**Sources:** [fincept-qt/CMakePresets.json:1-71](), [Dockerfile:149-153]()

---

## Docker-Based Development (Linux)

For developers on Linux or those using Docker Desktop on Windows/macOS, a multi-arch `Dockerfile` is provided for a containerized development workflow.

### Architecture Auto-Detection
The `Dockerfile` uses BuildKit's `TARGETARCH` to select the correct Qt kit (`linux_gcc_64` for amd64 or `linux_gcc_arm64` for arm64) and the corresponding CMake binary [Dockerfile:63-82]().

**Title: Docker Build and Compilation Layering**
```mermaid
graph TD
    subgraph "Build_Stage_Debian_Trixie"
        [aqtinstall] --> [Qt_6.8.3_Binaries]
        [wget_Kitware] --> [CMake_3.27.7]
        [apt_install] --> [GCC_13]
    end

    subgraph "Source_Compilation"
        [COPY_fincept-qt] --> [cmake_configure]
        [Qt_6.8.3_Binaries] --> [cmake_configure]
        [cmake_configure] --> [ninja_build]
        [ninja_build] --> [FinceptTerminal_Binary]
    end

    subgraph "Runtime_Image"
        [FinceptTerminal_Binary] --> [Minimal_Runtime]
        [libpulse-dev] --> [Minimal_Runtime]
        [libgstreamer] --> [Minimal_Runtime]
    end
```

### Running the Container
To run the terminal with X11 forwarding on a Linux host:
```bash
docker run --rm -it --net=host \
  -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix \
  fincept/terminal:4.0.2
```
**Sources:** [Dockerfile:28-31](), [Dockerfile:40-115]()

---

## Verification and Testing

Once the environment is set up and the application is built:

1.  **Launch:** Execute the binary (e.g., `build/FinceptTerminal`) [Dockerfile:154-154]().
2.  **Backtesting Verification:** Open the `BacktestingScreen`. It should populate providers like VectorBT and Backtesting.py [fincept-qt/src/services/backtesting/BacktestingTypes.h:36-46]().
3.  **Python Dispatch Test:** Run a backtest. The `BacktestingService` should invoke `PythonRunner` to execute scripts in `Analytics/backtesting/` [fincept-qt/src/services/backtesting/BacktestingService.cpp:67-92]().
4.  **Result Handling:** Ensure the UI receives JSON results via the `result_ready` signal [fincept-qt/src/services/backtesting/BacktestingService.cpp:137-137]().

**Sources:** [fincept-qt/src/screens/backtesting/BacktestingScreen.cpp:37-49](), [fincept-qt/src/services/backtesting/BacktestingService.cpp:92-138](), [fincept-qt/src/services/backtesting/BacktestingTypes.h:30-64]()

---

# Page: Python Contributor Guide

# Python Contributor Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [fincept-qt/scripts/agents/finagent_core/README.md](fincept-qt/scripts/agents/finagent_core/README.md)
- [fincept-qt/src/python/PythonRunner.cpp](fincept-qt/src/python/PythonRunner.cpp)
- [fincept-qt/src/python/PythonRunner.h](fincept-qt/src/python/PythonRunner.h)
- [fincept-qt/src/python/PythonWorker.cpp](fincept-qt/src/python/PythonWorker.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.h](fincept-qt/src/screens/ai_chat/AiChatScreen.h)
- [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



## Purpose and Scope

This guide explains how to contribute to the Python ecosystem within Fincept Terminal. Python powers over 1,400+ scripts [docs/ARCHITECTURE.md:19](), including 34 Analytics modules, 80+ data fetchers [docs/PYTHON_CONTRIBUTOR_GUIDE.md:3-16](), and the `finagent_core` AI framework [fincept-qt/scripts/agents/finagent_core/README.md:1-4](). This document covers directory organization, the C++ `PythonRunner` integration patterns, standard I/O conventions, and extension points for AI agents.

---

## Directory Organization

The Python codebase is located in the `fincept-qt/scripts/` directory and is organized by functional domain [docs/CONTRIBUTING.md:160-161]():

| Directory | Purpose | Key Contents |
|:---|:---|:---|
| `Analytics/` | Financial calculations & models | `equityInvestment/`, `portfolioManagement/`, `derivatives/`, `fixedIncome/`, `quant/` [docs/PYTHON_CONTRIBUTOR_GUIDE.md:29-40]() |
| `agents/` | AI Agent framework | `finagent_core/` (Agno-based), `GeopoliticsAgents/` [docs/PYTHON_CONTRIBUTOR_GUIDE.md:53-56]() |
| `ai_quant_lab/` | ML/AI research | Reinforcement learning (`finrl`), GS Quant, time series forecasting [docs/PYTHON_CONTRIBUTOR_GUIDE.md:47-59]() |
| `strategies/` | Trading algorithms | Alpha-seeking strategies and backtest templates [docs/PYTHON_CONTRIBUTOR_GUIDE.md:60]() |
| `technicals/` | Technical analysis | Indicators and chart patterns [docs/PYTHON_CONTRIBUTOR_GUIDE.md:61]() |
| `root` | General data fetchers | `yfinance_data.py`, `fred_data.py`, `worldbank_data.py`, `sec_data.py` [docs/PYTHON_CONTRIBUTOR_GUIDE.md:63-71]() |

**Sources:**
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md:26-79]()
- [docs/CONTRIBUTING.md:160-175]()

---

## Python Integration Architecture

Python scripts are executed as subprocesses by the C++ `PythonRunner` singleton [fincept-qt/src/python/PythonRunner.h:24-33](). Communication occurs via JSON over `stdout`.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "C++ Space (Presentation & Application)"
        UI["AiChatScreen<br/>(screens/ai_chat/AiChatScreen.cpp)"]
        Service["LlmService<br/>(services/llm/LlmService.cpp)"]
        Runner["PythonRunner<br/>(python/PythonRunner.cpp)"]
        Worker["PythonWorker<br/>(python/PythonWorker.cpp)"]
    end

    subgraph "Python Runtime Space"
        Daemon["yfinance_data.py --daemon"]
        Script["Python Script<br/>(e.g. Analytics/quantstats_analytics.py)"]
    end

    UI -->|on_send| Service
    Service -->|chat_streaming| Runner
    Runner -->|route_yfinance_to_daemon| Worker
    Worker -->|JSON over Pipe| Daemon
    Runner -->|QProcess spawn| Script
    Script -->|JSON stdout| Runner
    Daemon -->|JSON Frame| Worker
```

**Sources:**
- [fincept-qt/src/python/PythonRunner.cpp:27-36]()
- [fincept-qt/src/python/PythonWorker.cpp:126-178]()
- [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:84-184]()
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md:85-99]()

---

## PythonRunner Integration Patterns

The `PythonRunner` class manages the lifecycle of Python processes, including environment setup and credential injection.

### 1. Standard Asynchronous Run
Used for most analytics and data fetching. It limits concurrency (default: 3) to avoid overwhelming the system [fincept-qt/src/python/PythonRunner.h:23-38, 81-82]().
```cpp
// Example from PythonRunner::run_code
void PythonRunner::run_code(const QString& code, Callback cb) {
    // Creates temp file and executes via run()
}
```
[fincept-qt/src/python/PythonRunner.cpp:41-43]()

### 2. Persistent Daemon Dispatch
To avoid the ~3s overhead of subprocess creation and library imports (like `pandas` or `yfinance`), the `PythonRunner` routes specific calls to a persistent `PythonWorker` daemon [fincept-qt/src/python/PythonRunner.cpp:27-35](). This daemon runs `yfinance_data.py --daemon` and communicates via 4-byte big-endian length-prefixed JSON frames [fincept-qt/src/python/PythonWorker.cpp:17-30, 178]().

### 3. Credential Injection & Environment Setup
`PythonRunner` builds a standard environment using `build_python_env()` [fincept-qt/src/python/PythonRunner.h:51-58](). It pulls API keys from `SecureStorage` (e.g., `ALPHA_VANTAGE_API_KEY`, `FRED_API_KEY`) and injects them into the subprocess environment [fincept-qt/src/python/PythonRunner.cpp:138-155]().

**Sources:**
- [fincept-qt/src/python/PythonRunner.cpp:27-135]()
- [fincept-qt/src/python/PythonWorker.cpp:67-100]()
- [fincept-qt/src/python/PythonRunner.h:13-105]()

---

## Python Script Standards

All scripts must follow the Fincept Terminal output standard for reliable C++ parsing.

### Input/Output Convention
Scripts should accept arguments as CLI parameters (often JSON strings) and return a JSON object with `success` and `data` or `error` keys [docs/PYTHON_CONTRIBUTOR_GUIDE.md:117-139]().

```python
# Example standard pattern in docs/PYTHON_CONTRIBUTOR_GUIDE.md
def main():
    if len(sys.argv) < 2:
        print(json.dumps({"success": False, "error": "Usage: script.py <command>"}))
        sys.exit(1)
    # ... process and print JSON
```

### Dual Environment Strategy
The system manages two primary virtual environments to handle library version conflicts (specifically `numpy` 1.x vs 2.x) [setup.sh:157-170]():
* **venv-numpy1**: For legacy analytics libraries.
* **venv-numpy2**: For modern AI/ML frameworks like `agno` and `yfinance` [fincept-qt/src/python/PythonWorker.cpp:135-138]().

**Sources:**
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md:115-168]()
- [fincept-qt/src/python/PythonWorker.cpp:135-141]()
- [setup.sh:12-18]()

---

## AI Agent Extension Points (`finagent_core`)

The `finagent_core` framework is built on the Agno framework [fincept-qt/scripts/agents/finagent_core/README.md:1-3](). It provides a single configurable agent system for the terminal.

### Agno Agent Lifecycle

```mermaid
graph TD
    subgraph "finagent_core Space"
        Core["CoreAgent (core_agent.py)"]
        Factory["AgentFactory (agent_factory.py)"]
        Agno["Agno Agent Instance"]
    end

    subgraph "Persona Storage"
        SessDB["sessions.db"]
        MemDB["memory.db"]
        AgenticMem["agentic_memory.db"]
    end

    Core -->|recreates| Factory
    Factory -->|configures| Agno
    Agno -->|SQLite Storage| SessDB
    Agno -->|SQLite Memory| MemDB
    Agno -->|Agentic Memory| AgenticMem
```

### Key Components
* **CoreAgent**: Manages a single agent instance that adapts behavior based on dynamic configuration [fincept-qt/scripts/agents/finagent_core/README.md:17-36]().
* **AgentFactory**: Handles model creation for providers like OpenAI, Anthropic, Google, Groq, and Ollama [fincept-qt/scripts/agents/finagent_core/README.md:38-46, 87-97]().
* **Persona Isolation**: Each agent (e.g., Buffett, Dalio) runs in a `PersonaRuntime` with private SQLite files for sessions and memory to prevent state leakage [fincept-qt/scripts/agents/finagent_core/README.md:128-142]().

**Sources:**
- [fincept-qt/scripts/agents/finagent_core/README.md:1-172]()
- [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:136-154]()

---

# Page: Reference

# Reference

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
- [fincept-qt/docs/DATAHUB_TOPICS.md](fincept-qt/docs/DATAHUB_TOPICS.md)
- [fincept-qt/src/screens/settings/VoiceConfigSection.h](fincept-qt/src/screens/settings/VoiceConfigSection.h)
- [fincept-qt/src/services/stt/SpeechService.cpp](fincept-qt/src/services/stt/SpeechService.cpp)

</details>



This page provides technical reference documentation for Fincept Terminal, covering configuration, system architecture mappings, legal information, and external resources. It serves as the primary technical directory for developers and system administrators.

## Technical Reference Overview

Fincept Terminal is a native C++20/Qt6 application that bridges high-performance system code with a flexible Python-based analytics layer. This section provides high-level summaries of the core reference topics.

*   **[Configuration Reference](#11.1)**: Comprehensive reference for `CMakePresets.json`, `CMakeLists.txt` options (e.g., `FINCEPT_ENABLE_LTO`, `FINCEPT_BUILD_INSTALLER`), `AppPaths`, and application settings.
*   **[DataHub Topic & Service Reference](#11.2)**: Complete reference listing of all DataHub topic patterns (e.g., `market:*`, `ws:*`, `news:*`, `econ:*`), their owning producers, TTL, and coalesce policies.
*   **[Screen & Widget Reference](#11.3)**: Reference documentation for all 40+ screens (`state_key` identifiers, `IStatefulScreen` interface), dashboard widget `type_ids`, and the `IGroupLinked` symbol-group linking interface.
*   **[License & Legal](#11.4)**: License information (AGPL-3.0 for open-source use, Commercial license for business use), copyright notices, and the Fincept Credits system.
*   **[Additional Resources](#11.5)**: Links to external resources, community channels, and translated READMEs (zh-CN, ko, hi, es, de, ja, fr).

## System Architecture Reference

### Code Entity Mapping: UI to Core
The following diagram maps the high-level UI components to their underlying C++ classes and routing logic, specifically highlighting the transition from the `main.cpp` entry point to stateful screen management.

**UI and Routing Entity Mapping**
```mermaid
graph TD
    subgraph "UI Space"
        main_win["MainWindow"]
        nav_bar["ToolBar / NavigationBar"]
        screen_stack["QStackedWidget (Screen Stack)"]
    end

    subgraph "Code Entity Space (C++)"
        app_main["main.cpp"]
        router["DockScreenRouter"]
        istate["IStatefulScreen"]
        factory["WidgetRegistry"]
    end

    subgraph "Persistence"
        session["SessionManager"]
        repo["SettingsRepository"]
    end

    app_main --> main_win
    main_win --> nav_bar
    nav_bar --> router
    router --> screen_stack
    screen_stack -.-> istate
    screen_stack -.-> factory
    istate --> session
    session --> repo
```
Sources: [README.md:42-45](), [fincept-qt/src/services/stt/SpeechService.cpp:16-28]()

### Bridging C++ Infrastructure to Python Analytics
Fincept Terminal uses a dual-environment Python strategy to execute financial models. This diagram maps the C++ service layer (such as `SpeechService` or `MarketDataService`) to the corresponding Python execution environment and communication protocol.

**C++ to Python Bridge Mapping**
```mermaid
graph LR
    subgraph "C++ Infrastructure"
        service["SpeechService / MarketDataService"]
        py_runner["PythonRunner (Singleton)"]
        proc_pool["QProcess (Separate Channels)"]
    end

    subgraph "Python Execution Space"
        venv1["venv-numpy1 (Standard)"]
        venv2["venv-numpy2 (Advanced/ML)"]
        script["scripts/voice/speech_to_text.py"]
    end

    subgraph "Data Interchange"
        stdout["JSON-Lines Protocol"]
        json_pipe["QJsonDocument"]
    end

    service --> py_runner
    py_runner --> proc_pool
    proc_pool --> venv1
    proc_pool --> venv2
    venv2 --> script
    script --> stdout
    stdout --> json_pipe
    json_pipe --> service
```
Sources: [fincept-qt/src/services/stt/SpeechService.cpp:4-14](), [fincept-qt/src/services/stt/SpeechService.cpp:54-62](), [fincept-qt/src/services/stt/SpeechService.cpp:113-119]()

## Core Reference Tables

### Build System Constants
The build system enforces strict versioning for the toolchain to ensure binary stability across Windows, Linux, and macOS.

| Component | Pinned Version | Reference |
|-----------|----------------|-----------|
| **Qt Framework** | 6.8.3 | [README.md:7]() |
| **C++ Standard** | C++20 | [README.md:6]() |
| **Python** | 3.11+ | [README.md:8]() |
| **Compiler (Clang)** | 18 (CI) | [.github/workflows/lint.yml:55-57]() |

Sources: [README.md:1-10](), [.github/workflows/lint.yml:41-58]()

### Dependency Integration Reference
Fincept Terminal integrates with over 100 data sources and service providers. The primary integrations are categorized below:

| Category | Key Libraries/APIs | Implementation |
|----------|--------------------|----------------|
| **Market Data** | yfinance, Polygon.io, AkShare | [README.md:54]() |
| **Economics** | FRED, DBnomics, IMF, World Bank | [fincept-qt/docs/DATAHUB_TOPICS.md:47-50]() |
| **Brokers** | IBKR, Alpaca, Zerodha, Kraken | [README.md:55]() |
| **AI/Agents** | OpenAI, Anthropic, Ollama, DeepSeek | [README.md:53]() |
| **Voice/STT** | Google, Deepgram | [fincept-qt/src/services/stt/SpeechService.cpp:4-8]() |

Sources: [README.md:50-59](), [fincept-qt/docs/DATAHUB_TOPICS.md:1-100](), [fincept-qt/src/services/stt/SpeechService.cpp:1-15]()

## License & Legal Reference

Fincept Terminal is dual-licensed to support both open-source development and commercial enterprise use.

*   **AGPL-3.0**: Free for personal use, individual learning, and open-source contribution. Requires sharing modifications if distributed. [LICENSE:26-31]()
*   **Fincept Commercial License**: Required for any business or internal company use, SaaS offerings, or commercial forks. [LICENSE:33-39](), [docs/COMMERCIAL_LICENSE.md:12-14]()
*   **Trademarks & Trade Dress**: "Fincept" and the visual identity (Obsidian theme, widget vocabulary) are protected trademarks. [LICENSE:75-98]()

For details, see [License & Legal](#11.4).

## Internationalization Reference

The project maintains translated documentation for global accessibility. These are managed via automated workflows.

| Language | Path |
|----------|------|
| **Chinese (Simplified)** | `docs/translations/README.zh-CN.md` |
| **Japanese** | `docs/translations/README.ja.md` |
| **Korean** | `docs/translations/README.ko.md` |
| **Spanish** | `docs/translations/README.es.md` |
| **German** | `docs/translations/README.de.md` |
| **French** | `docs/translations/README.fr.md` |
| **Hindi** | `docs/translations/README.hi.md` |

Sources: [.github/workflows/translate-readme.yml:68-74]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/CMakePresets.json](fincept-qt/CMakePresets.json)
- [fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py](fincept-qt/scripts/Analytics/backtesting/bt/bt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py](fincept-qt/scripts/Analytics/backtesting/vectorbt/vectorbt_provider.py)
- [fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py](fincept-qt/scripts/Analytics/backtesting/zipline/zipline_provider.py)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.cpp](fincept-qt/src/screens/backtesting/BacktestingScreen.cpp)
- [fincept-qt/src/screens/backtesting/BacktestingScreen.h](fincept-qt/src/screens/backtesting/BacktestingScreen.h)
- [fincept-qt/src/services/backtesting/BacktestingService.cpp](fincept-qt/src/services/backtesting/BacktestingService.cpp)
- [fincept-qt/src/services/backtesting/BacktestingTypes.h](fincept-qt/src/services/backtesting/BacktestingTypes.h)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the configuration systems in Fincept Terminal. The application utilizes a multi-layered configuration strategy:
*   **Build-time Configuration**: Managed via `CMakePresets.json` and `CMakeLists.txt` to enforce toolchain versions and enable performance optimizations.
*   **Application Paths**: A centralized registry (`AppPaths`) for platform-specific filesystem locations.
*   **Persistent Settings**: Managed via SQLite repositories and the `SettingsRepository` for API keys, LLM configurations, and terminal behavior.
*   **Deployment Configuration**: Automated via GitHub Actions (`build-cpp.yml`) and platform-specific deployment tools.

---

## Build System Configuration

Fincept Terminal uses CMake 3.27+ with a pinned toolchain strategy to prevent compiler drift across Windows, Linux, and macOS.

### Toolchain Enforcement
The build system explicitly checks for minimum compiler versions to avoid runtime instabilities such as `STATUS_STACK_BUFFER_OVERRUN` observed on older MSVC toolchains [fincept-qt/CMakeLists.txt:58-77]().

| Platform | Required Toolchain | Rationale |
| :--- | :--- | :--- |
| **Windows** | MSVC 19.40 (VS 2022 17.10+) | Syncs UCRT import libs with Windows 11 26H2 [fincept-qt/CMakeLists.txt:58-66](). |
| **Linux** | GCC 12.3+ | Required for C++20 features; standard on Ubuntu 22.04 [fincept-qt/CMakeLists.txt:68-72](). |
| **macOS** | Clang 15.0+ | Matches Xcode 15.2 requirements [fincept-qt/CMakeLists.txt:73-77](). |

### CMake Build Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `FINCEPT_ENABLE_LTO` | `OFF` | Enables Link-Time Optimization for production builds [fincept-qt/CMakeLists.txt:144](). |
| `FINCEPT_BUILD_INSTALLER` | `OFF` | Configures the build for installer generation (QtIFW) [fincept-qt/CMakeLists.txt:1150](). |
| `DEPLOY_QT` | `OFF` | Triggers `windeployqt` or `macdeployqt` logic [fincept-qt/CMakeLists.txt:1145](). |
| `FINCEPT_REQUIRE_BUNDLED_YTDLP` | `OFF` | Forces the inclusion of `yt-dlp` for dashboard video playback [fincept-qt/.github/workflows/build-cpp.yml:165](). |

### Configuration Presets (`CMakePresets.json`)

Standardized presets facilitate consistent developer environments across the team:
*   `win-dev`: Dev build with `CMAKE_UNITY_BUILD` set to `OFF` for fast single-file rebuilds (~10s) [fincept-qt/CMakePresets.json:17-27]().
*   `win-release`: Standard release build for Windows x64 [fincept-qt/CMakePresets.json:30-39]().
*   `linux-release`: Release build for Linux x86_64 [fincept-qt/CMakePresets.json:42-50]().
*   `macos-release`: Targeted at macOS 13.0+ deployment [fincept-qt/CMakePresets.json:53-62]().

**Sources**: [fincept-qt/CMakeLists.txt:1-143](), [fincept-qt/CMakePresets.json:1-71]()

---

## Application Paths & Filesystem

The `AppPaths` class acts as the central authority for filesystem interactions, ensuring data is stored in platform-standard locations using `QStandardPaths`.

### Data Entity Association

```mermaid
graph TD
    subgraph "Code Entity Space"
        AppPaths["AppPaths Class"]
        ProfilePaths["ProfilePaths Class"]
        Main["main.cpp"]
    end

    subgraph "Natural Language / Filesystem Space"
        ConfigDir["Config Directory"]
        DataDir["Data Directory"]
        LogsDir["Logs Directory"]
        ProfileDir["Per-Profile Directory"]
    end

    AppPaths -- "QStandardPaths::AppDataLocation" --> ConfigDir
    AppPaths -- "root() + '/data'" --> DataDir
    AppPaths -- "root() + '/logs'" --> LogsDir
    Main -- "calls ensure_all()" --> AppPaths
    ProfilePaths -- "workspace.db / layouts/" --> ProfileDir
```

### Profile-Specific Paths
The system has migrated toward a per-profile directory tree managed by `ProfilePaths`. This includes `workspace.db`, `layouts/`, and `crashes/` [fincept-qt/src/app/TerminalShell.cpp:59-63](). This is distinct from the legacy root tree created by `AppPaths::ensure_all()`.

**Sources**: [fincept-qt/src/app/TerminalShell.cpp:52-63](), [fincept-qt/src/app/main.cpp:11-13]()

---

## Compiler Cache (ccache/sccache)

The build system includes a sophisticated PCH-aware launcher for `ccache` to cut rebuild times by 5-20x.

### Implementation Detail
Because MSVC-style Precompiled Headers (PCH) include serialized paths that normally defeat cache keys, the `CMakeLists.txt` generates a custom launcher script (`ccache_launcher.cmd` or `.sh`) [fincept-qt/CMakeLists.txt:119-137]().

This script exports:
*   `CCACHE_SLOPPINESS=pch_defines,time_macros,...`
*   `CCACHE_PCH_EXTSUM=true` (hashes PCH contents instead of paths) [fincept-qt/CMakeLists.txt:131-132]().

**Sources**: [fincept-qt/CMakeLists.txt:79-142]()

---

## Python Runtime Configuration

Fincept Terminal uses a dual-environment strategy to manage library compatibility, specifically routing between environments based on dependency requirements.

### Environment Management
The `PythonSetupManager` handles the creation and verification of virtual environments. The application utilizes two primary environments:
1.  **venv-numpy1**: For legacy modules.
2.  **venv-numpy2**: For modern modules like `agno` and `yfinance`.

The `PythonRunner` singleton handles the execution of scripts (e.g., `Analytics/backtesting/vectorbt/vectorbt_provider.py`) by dispatching them to the appropriate runtime [fincept-qt/src/services/backtesting/BacktestingService.cpp:92-93]().

**Sources**: [fincept-qt/src/app/main.cpp:27](), [fincept-qt/src/services/backtesting/BacktestingService.cpp:5-7]()

---

## Application Settings & Lifecycle

### Initialization Sequence
The `main.cpp` entry point configures critical low-level settings before the `QApplication` starts:
1.  **TLS Backend**: Forces `OpenSSL` across all platforms via `QT_TLS_BACKEND` to avoid `Schannel` or `SecureTransport` instabilities with WebSockets [fincept-qt/src/app/main.cpp:150-165]().
2.  **High-DPI**: Enables `AA_EnableHighDpiScaling` (for older Qt) and sets `HighDpiScaleFactorRoundingPolicy` to `PassThrough` [fincept-qt/src/app/main.cpp:170-180]().

### Lifecycle Wiring
The `wire_app_lifecycle` function connects the `InstanceLock` (single-instance check) and `lastWindowClosed` signals [fincept-qt/src/app/main.cpp:121-147]().

```mermaid
graph LR
    subgraph "Lifecycle Management"
        Main["main.cpp"]
        Lock["InstanceLock"]
        Repo["SettingsRepository"]
    end

    Main -- "wire_app_lifecycle" --> Lock
    Lock -- "message_received" --> WindowCycler["WindowCycler::new_window_on_next_monitor()"]
    Main -- "lastWindowClosed" --> ExitCheck{"Check Settings"}
    ExitCheck -- "general.on_last_window_close" --> Repo
    Repo -- "show_launchpad" --> Launchpad["LaunchpadScreen::surface()"]
    Repo -- "quit" --> QApp["QCoreApplication::quit()"]
```

### Persistent Repositories
*   **SettingsRepository**: Stores general preferences like `general.on_last_window_close` [fincept-qt/src/app/main.cpp:136-138]().
*   **LayoutCatalog**: Manages per-profile named dock layouts [fincept-qt/src/app/TerminalShell.cpp:131-134]().
*   **ProfileManager**: Tracks the active user profile UUID [fincept-qt/src/app/TerminalShell.cpp:52-58]().

**Sources**: [fincept-qt/src/app/main.cpp:114-180](), [fincept-qt/src/app/TerminalShell.cpp:39-144]()

---

# Page: DataHub Topic & Service Reference

# DataHub Topic & Service Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/docs/DATAHUB_TOPICS.md](fincept-qt/docs/DATAHUB_TOPICS.md)
- [fincept-qt/src/datahub/DataHub.cpp](fincept-qt/src/datahub/DataHub.cpp)
- [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp](fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp)
- [fincept-qt/src/screens/settings/VoiceConfigSection.h](fincept-qt/src/screens/settings/VoiceConfigSection.h)
- [fincept-qt/src/services/stt/SpeechService.cpp](fincept-qt/src/services/stt/SpeechService.cpp)

</details>



This page provides a complete technical reference for the DataHub centralized message bus in Fincept Terminal. The DataHub acts as the primary pub/sub backbone, decoupling data producers (services, adapters, agents) from consumers (UI widgets, analytical modules, persistence layers).

The system follows a strict discipline for topic naming, Time-To-Live (TTL), and coalescing to ensure high-frequency financial data does not saturate the UI thread while maintaining real-time responsiveness.

---

## DataHub Architecture & Flow

The DataHub is a centralized registry where `Producers` publish data to specific `Topic` patterns. Each topic is governed by a `TopicPolicy` that defines its lifecycle and update frequency.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Producers (C++ / Python)"
        MDS["MarketDataService"]
        ESM["ExchangeSessionManager"]
        NS["NewsService"]
        AS["AgentService"]
    end

    subgraph "DataHub Core"
        Registry["DataHub::Registry<br/>(Pattern Matching)"]
        Policy["TopicPolicy<br/>(TTL / Coalesce / MinInterval)"]
        Cache["TopicState::last_value<br/>(In-Memory Cache)"]
        Sched["DataHub::scheduler_body<br/>(TTL Reaper)"]
    end

    subgraph "Consumers (UI / Logic)"
        MW["MarketWidget"]
        AScr["AgentScreen"]
        NW["NewsWidget"]
    end

    MDS -- "publish('market:quote:AAPL', data)" --> Registry
    ESM -- "publish('ws:kraken:ticker:BTCUSD', data)" --> Registry
    Registry --> Policy
    Policy --> Cache
    Cache -- "notify subscribers" --> MW
    Cache -- "notify subscribers" --> AScr
    Cache -- "notify subscribers" --> NW
    Sched -- "Retire Expired" --> Cache
```

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:1-6](), [fincept-qt/src/datahub/DataHub.cpp:61-82](), [fincept-qt/src/datahub/DataHub.cpp:118-127]()

---

## Topic Naming Conventions

Topics are segmented by colons (`:`). The first segment represents the **Domain**, followed by **Keys** (symbols, provider IDs, or request IDs). Wildcards (`*`) are used for subscription matching.

| Segment | Purpose | Example |
| :--- | :--- | :--- |
| **Domain** | High-level functional area | `market`, `ws`, `news`, `agent` |
| **Provider/Category** | Specific source or sub-type | `kraken`, `symbol`, `output` |
| **Identifier** | The unique key for the data | `AAPL`, `BTC/USD`, `run_uuid` |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:5-6](), [fincept-qt/src/datahub/DataHub.cpp:96-102]()

---

## Topic Registry Reference

### 1. Market Data (REST/Polling)
Owned by `MarketDataService`. These topics typically have longer TTLs as they represent snapshot data.

| Pattern | TTL | Min Interval | Notes |
| :--- | :--- | :--- | :--- |
| `market:quote:<sym>` | 5 s | 1 s | Real-time price snapshot |
| `market:sparkline:<sym>` | 60 s | 5 s | Intraday chart points |
| `market:history:<sym>:<p>:<i>` | 300 s | 30 s | OHLCV bar history |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:9-13]()

### 2. WebSocket Streams (Real-Time)
Owned by `ExchangeSessionManager`. These are "push-only" topics; they do not store state in the hub but fire immediately to subscribers.

| Pattern | Producer | Policy |
| :--- | :--- | :--- |
| `ws:kraken:ticker:<pair>` | `ExchangeSessionManager` | Coalesced 50ms |
| `ws:hyperliquid:*` | `ExchangeSessionManager` | Push-only |
| `prediction:polymarket:price:*` | `PolymarketWebSocket` | Real-time prob |
| `prediction:kalshi:price:<t>:<s>`| `KalshiWsClient` | Yes/No side specific |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:22-32]()

### 3. News, Economics & GovData
Owned by `NewsService`, `EconomicsService`, and `GovDataService`.

| Pattern | TTL | Min Interval | Notes |
| :--- | :--- | :--- | :--- |
| `news:general` | 5 min | 30 s | Coalesced 250 ms |
| `econ:<src>:<id>` | 1 h | 60 s | FRED, IMF, WorldBank, etc. |
| `dbnomics:<p>:<d>:<s>` | 1 h | 60 s | DBnomics observations |
| `govdata:<p>:<id>` | 1 h | 60 s | Government open-data APIs |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:38-50]()

### 4. Broker & Trading
Topics are built via `fincept::trading::broker_topic()`. Managed by `DataStreamManager`.

| Pattern | TTL | Min Interval | Description |
| :--- | :--- | :--- | :--- |
| `broker:*:*:positions` | 5 s | 3 s | Active account positions |
| `broker:*:*:orders` | 5 s | 3 s | Live order book state |
| `broker:*:*:balance` | 30 s | 10 s | Cash and margin limits |
| `broker:*:*:ticks:<sym>` | Push | — | Raw broker WS feed |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:53-65]()

### 5. Intelligence (Geopolitics / Maritime / M&A)
Specialized services for alternative data and global intelligence.

| Pattern | TTL | Min Interval | Notes |
| :--- | :--- | :--- | :--- |
| `geopolitics:events` | 2 min | 30 s | Conflict monitor news |
| `maritime:vessel:<imo>` | 1 min | 30 s | AIS vessel position |
| `ma:<context>` | Push | — | DCF/Merger/LBO models |
| `geopolitics:hdx:<ctx>` | 1 h | 60 s | Humanitarian data exchange |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:79-102]()

### 6. AI Agents & LLM
Owned by `AgentService`. These topics are **per-run disposable**. The producer calls `DataHub::retire_topic()` once a run completes.

| Pattern | TTL | Coalesce | Purpose |
| :--- | :--- | :--- | :--- |
| `agent:output:<run_id>` | 10 min | — | Final JSON result payload |
| `agent:stream:<run_id>` | 5 min | 50 ms | Real-time token firehose |
| `agent:status:<run_id>` | 5 min | 100 ms | "Thinking" narration |

**Sources**: [fincept-qt/docs/DATAHUB_TOPICS.md:104-114]()

---

## Code Entity Mapping

This diagram bridges the natural language topic names to the C++ classes and Python scripts that produce them.

```mermaid
graph LR
    subgraph "Code Entity Space"
        PSS["PortfolioSummaryWidget.cpp"]
        STT["SpeechService.cpp"]
        DHB["DataHub.cpp"]
        PSV["PortfolioService.h"]
    end

    subgraph "DataHub Topic Space"
        T1["broker:*:*:holdings"]
        T2["agent:stream:*"]
        T3["market:quote:*"]
    end

    PSS -- "load_holdings()" --> T1
    STT -- "PythonSttProvider::on_stdout_ready" --> T2
    DHB -- "resolve_policy()" --> T3
    PSV -- "portfolio_created()" --> T1
```

**Sources**: [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp:107-134](), [fincept-qt/src/services/stt/SpeechService.cpp:173-175](), [fincept-qt/src/datahub/DataHub.cpp:106-116]()

---

## Implementation Detail: Subscription Lifecycle

DataHub manages the lifecycle of subscriptions through `QObject` ownership. When a widget is destroyed, its subscriptions are automatically reaped.

### Subscription & Active-For-Work Logic

The DataHub implements a "discipline" where data is only delivered if the owner widget is part of an active window. This is checked via the `fincept.active_for_work` dynamic property.

```mermaid
sequenceDiagram
    participant W as BaseWidget
    participant H as DataHub
    participant P as Producer

    W->>H: subscribe(this, "market:quote:AAPL")
    H->>H: is_owner_active_for_work(owner)
    alt Owner is Active
        H->>P: request("market:quote:AAPL")
        P-->>H: publish("market:quote:AAPL", data)
        H->>W: notify(data)
    else Owner is Inactive/Hidden
        H->>H: Suppress Delivery
    end
```

**Sources**: [fincept-qt/src/datahub/DataHub.cpp:42-51](), [fincept-qt/src/datahub/DataHub.cpp:173-185](), [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp:163-167]()

### Key Implementation Symbols

*   **`DataHub::instance()`**: Singleton access point. [fincept-qt/src/datahub/DataHub.cpp:56-59]()
*   **`DataHub::scheduler_body()`**: Periodic task (1s) that reaps expired topics based on `effective_ttl_ms`. [fincept-qt/src/datahub/DataHub.cpp:61-70]()
*   **`PythonSttProvider`**: A base class for Speech-to-Text that handles the `QProcess` lifecycle and pipes JSON-line output to the application. [fincept-qt/src/services/stt/SpeechService.cpp:42-137]()
*   **`PortfolioSummaryWidget`**: A consumer that synchronizes its UI by listening to `PortfolioService` signals and subscribing to broker topics. [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp:107-134]()

**Sources**: [fincept-qt/src/datahub/DataHub.cpp:56-70](), [fincept-qt/src/services/stt/SpeechService.cpp:42-137](), [fincept-qt/src/screens/dashboard/widgets/PortfolioSummaryWidget.cpp:107-134]()

---

# Page: Screen & Widget Reference

# Screen & Widget Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/scripts/news_nlp.py](fincept-qt/scripts/news_nlp.py)
- [fincept-qt/src/auth/UserApi.cpp](fincept-qt/src/auth/UserApi.cpp)
- [fincept-qt/src/auth/UserApi.h](fincept-qt/src/auth/UserApi.h)
- [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp](fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp)
- [fincept-qt/src/screens/info/HelpScreen.cpp](fincept-qt/src/screens/info/HelpScreen.cpp)
- [fincept-qt/src/screens/info/HelpScreen.h](fincept-qt/src/screens/info/HelpScreen.h)
- [fincept-qt/src/screens/markets/MarketPanel.cpp](fincept-qt/src/screens/markets/MarketPanel.cpp)
- [fincept-qt/src/screens/markets/MarketPanel.h](fincept-qt/src/screens/markets/MarketPanel.h)
- [fincept-qt/src/screens/markets/MarketPanelConfig.h](fincept-qt/src/screens/markets/MarketPanelConfig.h)
- [fincept-qt/src/screens/markets/MarketPanelStore.cpp](fincept-qt/src/screens/markets/MarketPanelStore.cpp)
- [fincept-qt/src/screens/markets/MarketsScreen.cpp](fincept-qt/src/screens/markets/MarketsScreen.cpp)
- [fincept-qt/src/screens/markets/MarketsScreen.h](fincept-qt/src/screens/markets/MarketsScreen.h)
- [fincept-qt/src/screens/profile/ProfileScreen.cpp](fincept-qt/src/screens/profile/ProfileScreen.cpp)
- [fincept-qt/src/screens/support/SupportScreen.cpp](fincept-qt/src/screens/support/SupportScreen.cpp)
- [fincept-qt/src/screens/support/SupportScreen.h](fincept-qt/src/screens/support/SupportScreen.h)
- [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp](fincept-qt/src/screens/watchlist/WatchlistScreen.cpp)
- [fincept-qt/src/screens/watchlist/WatchlistScreen.h](fincept-qt/src/screens/watchlist/WatchlistScreen.h)
- [fincept-qt/src/ui/formatting/NumberFormat.h](fincept-qt/src/ui/formatting/NumberFormat.h)
- [fincept-qt/src/ui/tables/DataTable.cpp](fincept-qt/src/ui/tables/DataTable.cpp)
- [fincept-qt/src/ui/tables/DataTable.h](fincept-qt/src/ui/tables/DataTable.h)

</details>



This page provides a comprehensive reference for all screens and dashboard widgets in Fincept Terminal. It covers the `IStatefulScreen` interface for persistence, the `WidgetRegistry` factory system, and the `IGroupLinked` interface for cross-component symbol synchronization.

## Screen Architecture

Fincept Terminal uses a lazy-loading architecture for its 40+ screens. Screens are managed by the `DockScreenRouter`, which orchestrates their lifecycle within the Advanced Docking System (ADS) framework [fincept-qt/src/app/DockScreenRouter.cpp:89-96]().

### IStatefulScreen Interface

Most primary screens implement the `IStatefulScreen` interface to allow the `SessionManager` to persist and restore their state across application restarts [fincept-qt/src/screens/common/IStatefulScreen.h:4-10]().

**Key Methods:**
*   `virtual QString state_key() const`: Returns a unique identifier for the screen (e.g., "watchlist", "markets") [fincept-qt/src/screens/watchlist/WatchlistScreen.h:33-33]().
*   `virtual QVariantMap save_state() const`: Serializes the current UI state into a map [fincept-qt/src/screens/watchlist/WatchlistScreen.h:32-32]().
*   `virtual void restore_state(const QVariantMap& state)`: Re-applies a saved configuration to the screen [fincept-qt/src/screens/watchlist/WatchlistScreen.h:31-31]().

**Sources:** [fincept-qt/src/screens/common/IStatefulScreen.h:1-15](), [fincept-qt/src/screens/watchlist/WatchlistScreen.h:25-35]()

### Screen Registry & Routing

The `DockScreenRouter` maintains a mapping of `state_key` identifiers to human-readable titles and screen instances.

| ID | Title | Implementation Class |
|:---|:---|:---|
| `watchlist` | Watchlist | `WatchlistScreen` [fincept-qt/src/screens/watchlist/WatchlistScreen.h:25-25]() |
| `markets` | Markets | `MarketsScreen` [fincept-qt/src/screens/markets/MarketsScreen.h:25-25]() |
| `profile` | Profile & Account | `ProfileScreen` [fincept-qt/src/screens/profile/ProfileScreen.cpp:88-88]() |
| `support` | Support | `SupportScreen` [fincept-qt/src/screens/support/SupportScreen.cpp:73-73]() |

**Sources:** [fincept-qt/src/screens/watchlist/WatchlistScreen.h:33-33](), [fincept-qt/src/screens/profile/ProfileScreen.cpp:160-160](), [fincept-qt/src/screens/support/SupportScreen.cpp:93-93]()

---

## Market & Watchlist Widgets

The terminal provides specialized data tables for real-time market monitoring. These components utilize the `DataHub` for pub/sub data delivery and the `ThemeManager` for Obsidian-styled visual consistency.

### MarketPanel & MarketsScreen

The `MarketsScreen` is a multi-column layout of `MarketPanel` tiles [fincept-qt/src/screens/markets/MarketsScreen.cpp:81-95](). Each panel is a resizable workstation tile that fetches quotes via `MarketDataService` [fincept-qt/src/screens/markets/MarketPanel.h:16-28]().

*   **Dynamic Layout**: Uses `QSplitter` to manage horizontal columns and vertical panel distribution [fincept-qt/src/screens/markets/MarketsScreen.cpp:82-95]().
*   **Persistence**: Layout state (column widths) is saved to `SettingsRepository` under the key `markets_splitter_state` [fincept-qt/src/screens/markets/MarketsScreen.cpp:174-180]().
*   **Data Flow**: Panels subscribe to `market:quote:<symbol>` topics on the `DataHub` [fincept-qt/src/screens/markets/MarketPanel.h:23-25]().

### WatchlistScreen

The `WatchlistScreen` provides a dual-pane interface: a sidebar for list management and a main `DataTable` for symbol tracking [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp:111-113]().

*   **Cloud Sync**: Connects to `CloudSyncEngine` to reload watchlists when remote changes are detected [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp:121-127]().
*   **MCP Integration**: Subscribes to `EventBus` events (e.g., `watchlist.created`) published by AI agents via the Model Context Protocol [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp:134-134]().
*   **Symbol Grouping**: Implements `IGroupLinked` to synchronize selected symbols across the terminal [fincept-qt/src/screens/watchlist/WatchlistScreen.h:37-40]().

**Entity Relationship Diagram: Market Data UI Flow**

```mermaid
graph TD
    subgraph "Infrastructure"
        DH["DataHub (Pub/Sub)"]
        SR["SettingsRepository (SQLite)"]
    end

    subgraph "Markets Domain"
        MS["MarketsScreen"]
        MP["MarketPanel"]
        MPS["MarketPanelStore"]
    end

    subgraph "Watchlist Domain"
        WS["WatchlistScreen"]
        WR["WatchlistRepository"]
        DT["ui::DataTable"]
    end

    MS -- "loads config" --> MPS
    MPS -- "reads/writes" --> SR
    MP -- "subscribes" --> DH
    WS -- "queries" --> WR
    WS -- "renders" --> DT
    DT -- "receives data" --> DH
```

**Sources:** [fincept-qt/src/screens/markets/MarketsScreen.cpp:49-51](), [fincept-qt/src/screens/markets/MarketPanel.h:23-25](), [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp:121-127](), [fincept-qt/src/screens/markets/MarketPanelStore.cpp:17-20]()

---

## Symbol Group Linking (IGroupLinked)

To enable "Bloomberg-style" color grouping, screens implement the `IGroupLinked` interface. This allows a symbol change in one component (e.g., a Watchlist) to automatically update linked components (e.g., an Equity Chart).

### Interface Implementation

Screens like `WatchlistScreen` implement the interface to bridge local selection with global group context [fincept-qt/src/screens/watchlist/WatchlistScreen.h:37-40]().

```cpp
// Example Implementation in WatchlistScreen
void WatchlistScreen::set_group(SymbolGroup g) { link_group_ = g; }
SymbolGroup WatchlistScreen::group() const { return link_group_; }
```

**Data Flow: Group Synchronization**

```mermaid
graph LR
    subgraph "Source Screen"
        WS["WatchlistScreen"]
    end

    subgraph "Mediation"
        SC["SymbolContext"]
        EB["EventBus"]
    end

    subgraph "Target Screens"
        ER["EquityResearch"]
        DT["Derivatives"]
    end

    WS -- "publish_selection_to_group()" --> SC
    SC -- "broadcast change" --> EB
    EB -- "on_group_symbol_changed()" --> ER
    EB -- "on_group_symbol_changed()" --> DT
```

**Sources:** [fincept-qt/src/screens/watchlist/WatchlistScreen.h:109-113](), [fincept-qt/src/screens/watchlist/WatchlistScreen.cpp:111-128]()

---

## Shared UI Components

### DataTable (ui::DataTable)

A reusable, Obsidian-themed table widget used throughout the terminal for financial data display [fincept-qt/src/ui/tables/DataTable.h:9-12]().

*   **Numeric Sorting**: Supports `set_cell_numeric()` to attach `Qt::EditRole` values for proper price/volume sorting [fincept-qt/src/ui/tables/DataTable.cpp:69-73]().
*   **Styling**: Implements alternating row colors and consistent padding for high-density data [fincept-qt/src/ui/tables/DataTable.cpp:23-27]().

### EquityBottomPanel

A specialized tabbed container used in trading screens to manage portfolio state [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp:24-30]().

*   **Tabs**: Positions, Holdings, Orders, Funds, Stats, Time & Sales, Auctions, and Calendar [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp:38-45]().
*   **Collapse Mechanism**: Features a toggle to minimize the panel to its header, maximizing chart space [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp:74-77]().

**Sources:** [fincept-qt/src/ui/tables/DataTable.cpp:1-76](), [fincept-qt/src/screens/equity_trading/EquityBottomPanel.cpp:1-100]()

---

## Screen Detail: Account & Support

### ProfileScreen

Manages user identity, subscription plans, and API credits [fincept-qt/src/screens/profile/ProfileScreen.cpp:88-106](). It uses a `QStackedWidget` to navigate between Overview, Usage, Security, and Billing sections [fincept-qt/src/screens/profile/ProfileScreen.cpp:94-99]().

### SupportScreen

A ticketing system interface for technical assistance [fincept-qt/src/screens/support/SupportScreen.cpp:73-80]().

*   **State Management**: Uses color-coded badges for ticket priority (High/Urgent = Red) and status (Open = Cyan) [fincept-qt/src/screens/support/SupportScreen.cpp:32-52]().
*   **Layout**: Features a sidebar for ticket browsing and a detail view for message history [fincept-qt/src/screens/support/SupportScreen.cpp:126-137]().

**Sources:** [fincept-qt/src/screens/profile/ProfileScreen.cpp:1-150](), [fincept-qt/src/screens/support/SupportScreen.cpp:1-175]()

---

# Page: License & Legal

# License & Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)

</details>



This page documents the licensing terms, legal restrictions, and intellectual property considerations for Fincept Terminal. It covers the dual-licensing model (AGPL-3.0 and Commercial), the Fincept Credits system for proprietary API access, trademark protections, and the legal framework governing contributions and data usage.

---

## Dual-Licensing Model

Fincept Terminal is available under two distinct licensing options to balance open-source accessibility with commercial sustainability. Every user must comply with exactly **one** of these licenses [LICENSE:23-24]().

### 1. AGPL-3.0 License (Open Source)
The primary codebase is licensed under the **GNU Affero General Public License v3.0**. This is a "copyleft" license specifically designed for network-distributed software [LICENSE:1-17]().

| Aspect | Requirement |
|--------|-------------|
| **Personal Use** | Free for personal use, individual learning, and academic research by individual students [LICENSE:27-28](). |
| **Source Disclosure** | If you run a modified version as a network service (SaaS/Cloud), you **must** provide users with access to the complete source code [LICENSE:107-113](). |
| **Modifications** | Any derivative works must also be licensed under AGPL-3.0 [LICENSE:29-30](). |
| **Attribution** | You must retain all copyright notices, attribution statements, and the license file in any distribution [LICENSE:114-116](). |

### 2. Fincept Commercial License
Required for any entity using the software for business or internal purposes. The AGPL-3.0 option is **not** available for Commercial Use [LICENSE:41-42]().

| Aspect | Details |
|--------|---------|
| **Applicability** | Required for any business/internal company use, regardless of revenue, size, or duration [LICENSE:34-35](). |
| **Use Cases** | SaaS, cloud, hosted, white-label, or resale offerings [LICENSE:36](). |
| **Internal Use** | Internal corporate use is considered Commercial Use, even if not exposed to third parties [LICENSE:125-127](). |
| **Compliance** | Required for forks that remove or replace Fincept's APIs but are used commercially [LICENSE:37-38](). |

**Sources:** [LICENSE:1-45](), [docs/COMMERCIAL_LICENSE.md:19-28]()

---

## Fincept Credits & API Access

While the terminal software is open-source under AGPL-3.0 for non-commercial use, the **Fincept Data Sources and APIs** are separate services subject to specific pricing and usage tiers [LICENSE:66-73]().

### Service Tiers
*   **Commercial License:** USD 10,200 / year [LICENSE:70]().
*   **University & Academic License:** USD 799 / month (includes 20 accounts) [LICENSE:71]().
*   **Personal Use:** Free for individual personal and educational use only [LICENSE:72]().

### Data Flow for Licensed APIs

The following diagram illustrates how the C++ `PythonRunner` interacts with proprietary scripts that may require Fincept API credentials stored in `SecureStorage`.

```mermaid
graph TD
    subgraph "Local_Terminal_Process"
        UI["User_Interface"]
        PR["PythonRunner_Singleton"]
        SS["SecureStorage_SQLite"]
    end

    subgraph "Python_Runtime_Environment"
        VENV["venv_numpy1/2"]
        Script["scripts/exchange/fincept_api.py"]
    end

    subgraph "Fincept_Infrastructure"
        Gateway["Fincept_API_Gateway"]
        DataSvc["Proprietary_Data_Service"]
    end

    UI -->|Request_Data| PR
    PR -->|Inject_Credentials| SS
    PR -->|Spawn_Process| VENV
    VENV --> Script
    Script -->|Signed_Request| Gateway
    Gateway -->|Verify_License| DataSvc
    DataSvc -->|JSON_Stream| Script
    Script -->|STDOUT_TOKEN| PR
    PR -->|Update_DataHub| UI
```
**Diagram: Proprietary API Access and Data Flow**

**Sources:** [LICENSE:63-73](), [README.md:54-55]()

---

## Trademark & Branding

"Fincept", "Fincept Terminal", "Fincept Corporation", and the Fincept logo are trademarks of Fincept Corporation [LICENSE:78-79]().

*   **Usage Restriction:** You may not use these marks (or colorable imitations) without prior written permission, except for strictly necessary AGPL-3.0 attribution [LICENSE:81-84]().
*   **Trade Dress Protection:** The "Fincept Trade Dress" — including screen layouts, color palette (Obsidian design system), terminal command syntax, and dashboard widget vocabulary — is protected. Substantially similar replication is prohibited [LICENSE:91-95]().
*   **Forking:** Removal or rebranding of marks in a fork does **not** extinguish the underlying licensing obligations attaching to the codebase [LICENSE:86-89]().

**Sources:** [LICENSE:75-99]()

---

## Contributor License Agreement (CLA)

By contributing to Fincept Terminal (via PR, patch, or issue), contributors agree to the following terms [LICENSE:132-136]():

1.  **Assignment:** To the maximum extent permitted by law, each contribution is a "work made for hire" owned by Fincept Corporation. Otherwise, the contributor assigns all right, title, and interest to Fincept Corporation [LICENSE:138-143]().
2.  **License-In:** Contributors grant Fincept a perpetual, worldwide, irrevocable, sublicensable license to use, modify, and distribute the contribution [LICENSE:144-148]().
3.  **Patent Grant:** Contributors grant a perpetual, royalty-free patent license for any patent claims necessarily infringed by their contribution [LICENSE:149-153]().

**Sources:** [LICENSE:131-155]()

---

## Legal Entity & Asset Mapping

This diagram maps legal requirements to the specific files and configuration entities that enforce them.

```mermaid
graph LR
    subgraph "Legal_Space"
        AGPL["AGPL-3.0_Compliance"]
        COMM["Commercial_Terms"]
        TM["Trademark_Rights"]
        SEC["Data_Security"]
    end

    subgraph "Code_Entity_Space"
        F1["LICENSE"]
        F2["docs/COMMERCIAL_LICENSE.md"]
        F3["README.md"]
        F4[".gitignore"]
    end

    AGPL --- F1
    COMM --- F2
    TM --- F1
    TM --- F3
    SEC --- F4

    F1 ---|References| F2
    F3 ---|Links_to| F1
    F3 ---|Links_to| F2
```
**Diagram: Legal Concepts to Code Entity Mapping**

**Sources:** [LICENSE:1-135](), [docs/COMMERCIAL_LICENSE.md:1-15](), [.gitignore:80-86](), [README.md:25]()

---

## Summary of Restrictions

| Feature / Use Case | AGPL-3.0 (Open Source) | Commercial License |
|--------------------|-------------------------|--------------------|
| **Personal Learning** | Permitted (Free) [LICENSE:27]() | Permitted |
| **Internal Business Use** | **Prohibited** [LICENSE:41]() | Permitted |
| **SaaS/Cloud Offering** | Source must be shared [LICENSE:108]() | Proprietary allowed |
| **Proprietary Data APIs** | Limited/Educational [LICENSE:72]() | Full Access [LICENSE:70]() |
| **Modification Rights** | Must share changes [LICENSE:29]() | No sharing required |

**Sources:** [LICENSE:20-45](), [LICENSE:101-130](), [docs/COMMERCIAL_LICENSE.md:11-17]()

---

# Page: Additional Resources

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/translations/README.de.md](docs/translations/README.de.md)
- [docs/translations/README.es.md](docs/translations/README.es.md)
- [docs/translations/README.fr.md](docs/translations/README.fr.md)
- [docs/translations/README.hi.md](docs/translations/README.hi.md)
- [docs/translations/README.ja.md](docs/translations/README.ja.md)
- [docs/translations/README.ko.md](docs/translations/README.ko.md)
- [docs/translations/README.zh-CN.md](docs/translations/README.zh-CN.md)
- [docs/translations/README.zh-TW.md](docs/translations/README.zh-TW.md)
- [fincept-qt/docs/translations/README.zh-TW.md](fincept-qt/docs/translations/README.zh-TW.md)
- [fincept-qt/src/python/taiwan_market_connector.py](fincept-qt/src/python/taiwan_market_connector.py)

</details>



This page provides external links, community resources, and internal technical documentation that complement the Fincept Terminal codebase. It includes translated READMEs for global contributors, community channels, and specialized connectors such as the Taiwan Stock Market integration.

## Translated READMEs

Fincept Terminal provides documentation in multiple languages to support a global contributor base. These translations cover core features (CFA analytics, AI agents, 100+ connectors), installation options, and environment setup.

| Language | File Path | Key Sections |
| :--- | :--- | :--- |
| **Chinese (Simplified)** | [docs/translations/README.zh-CN.md:1-120]() | Features, Installation (Docker/Source), Binary Downloads |
| **Chinese (Traditional)** | [docs/translations/README.zh-TW.md:1-127]() | Features, Installation, AGPL-3.0 License details |
| **Korean** | [docs/translations/README.ko.md:1-113]() | Multi-asset analysis, AI personas, Build instructions |
| **Hindi** | [docs/translations/README.hi.md:1-101]() | CFA-level analytics, AI Quant Lab, Real-time trading |
| **Spanish** | [docs/translations/README.es.md:1-85]() | Multi-asset analysis, Global intelligence, Visual workflows |
| **German** | [docs/translations/README.de.md:1-95]() | Installation options, QuantLib suite, Maritime tracking |
| **Japanese** | [docs/translations/README.ja.md:1-113]() | AI Agents, 100+ Connectors, Build from Source |
| **French** | [docs/translations/README.fr.md:1-77]() | Global intelligence, Real-time trading, Docker setup |

Sources: [docs/translations/README.zh-CN.md:1-120](), [docs/translations/README.zh-TW.md:1-127](), [docs/translations/README.ko.md:1-113](), [docs/translations/README.hi.md:1-101](), [docs/translations/README.es.md:1-85](), [docs/translations/README.de.md:1-95](), [docs/translations/README.ja.md:1-113](), [docs/translations/README.fr.md:1-77]()

## Specialized Community Connectors

The community maintains specialized connectors for regional markets that are not part of the core C++ binary but reside in the Python layer.

### Taiwan Stock Market Connector
A community-contributed Python connector for TWSE (上市) and TPEX (上櫃) stocks.
*   **Implementation:** [fincept-qt/src/python/taiwan_market_connector.py:1-178]()
*   **Key Functions:**
    *   `get_tw_stock_history`: Fetches OHLCV data using `yfinance` with `.TW` or `.TWO` suffixes [fincept-qt/src/python/taiwan_market_connector.py:95-133]().
    *   `get_tw_stock_info`: Retrieves company metadata, P/E ratios, and dividend yields [fincept-qt/src/python/taiwan_market_connector.py:136-163]().
    *   `get_tw_market_overview`: Uses the official TWSE OpenAPI for real-time market breadth [fincept-qt/src/python/taiwan_market_connector.py:33-38]().

Sources: [fincept-qt/src/python/taiwan_market_connector.py:1-178](), [fincept-qt/docs/translations/README.zh-TW.md:24-45]()

## Official Community Channels

Primary channels for support, development discussion, and project updates.

| Resource | URL | Purpose |
| :--- | :--- | :--- |
| **GitHub Repository** | `https://github.com/Fincept-Corporation/FinceptTerminal` | Source code and Issue tracking |
| **Discord** | `https://discord.gg/ae87a8ygbN` | Real-time community and dev support |
| **Discussions** | `https://github.com/Fincept-Corporation/FinceptTerminal/discussions` | Q&A and feature proposals |
| **Releases** | `https://github.com/Fincept-Corporation/FinceptTerminal/releases` | Pre-built binaries for all platforms |

Sources: [docs/translations/README.zh-CN.md:13-13](), [docs/translations/README.ko.md:13-13](), [docs/translations/README.hi.md:13-13]()

## Internal Technical Documentation

These internal documents provide the low-level specifications for the terminal's core messaging and data systems.

*   **DataHub Architecture:** Detailed implementation of the pub/sub mechanism, topic life-cycles, and thread safety. Ref: `docs/DATAHUB_ARCHITECTURE.md`.
*   **DataHub Topics:** Complete registry of all internal message topics. Ref: `docs/DATAHUB_TOPICS.md`.
*   **Sponsorship:** Support the project via GitHub Sponsors: `tilakpatel22`.

## Feature to Code Entity Mapping

The following diagram bridges the high-level features described in localized resources to the specific Python and C++ entities that implement them.

**Bridge: User Features to Implementation**

```mermaid
graph TD
    subgraph "Natural Language Space (User Features)"
        A["Taiwan Market Data"]
        B["AI Agent Personas"]
        C["CFA Analytics"]
        D["Global Maritime Tracking"]
    end

    subgraph "Code Entity Space (Python/C++)"
        A1["taiwan_market_connector.py"]
        B1["AgentService / finagent_core"]
        C1["PortfolioFFNView / QuantLib"]
        D1["MaritimeService / shipping_data.py"]
    end

    subgraph "Internal Infrastructure"
        DH["DataHub (C++ Pub/Sub)"]
        PR["PythonRunner (Subprocess)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -. executed by .-> PR
    B1 -. executed by .-> PR
    PR -. pushes to .-> DH
    C1 -. integrated in .-> DH
```

Sources: [fincept-qt/src/python/taiwan_market_connector.py:1-20](), [docs/translations/README.zh-CN.md:29-38](), [docs/translations/README.zh-TW.md:21-23]()

## Multi-Language Distribution Flow

This diagram illustrates how documentation and binary releases are distributed across different platforms as described in the localized READMEs.

**Release and Documentation Flow**

```mermaid
graph LR
    subgraph "GitHub Source"
        README["README.md"]
        Trans["docs/translations/"]
        Actions["release.yml"]
    end

    subgraph "Build Artifacts"
        Win["FinceptTerminal.exe (zip)"]
        Lin["AppImage"]
        Mac["dmg/tar.gz"]
    end

    subgraph "Global Access"
        CN["zh-CN (Simplified)"]
        TW["zh-TW (Traditional)"]
        JP["ja (Japanese)"]
        DE["de (German)"]
    end

    README --> Trans
    Actions --> Win
    Actions --> Lin
    Actions --> Mac

    Trans -- "Language Support" --> CN
    Trans -- "Language Support" --> TW
    Trans -- "Language Support" --> JP
    Trans -- "Language Support" --> DE
```

Sources: [docs/translations/README.zh-CN.md:48-55](), [docs/translations/README.ko.md:48-55](), [docs/translations/README.zh-TW.md:50-57]()

---

# Page: Glossary

# Glossary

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
- [docs/ALPHA_ARENA.md](docs/ALPHA_ARENA.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/docs/DATAHUB_TOPICS.md](fincept-qt/docs/DATAHUB_TOPICS.md)
- [fincept-qt/scripts/agents/finagent_core/core_agent.py](fincept-qt/scripts/agents/finagent_core/core_agent.py)
- [fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py](fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py](fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py](fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py)
- [fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py](fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/TerminalShell.h](fincept-qt/src/app/TerminalShell.h)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/python/PythonRunner.cpp](fincept-qt/src/python/PythonRunner.cpp)
- [fincept-qt/src/python/PythonRunner.h](fincept-qt/src/python/PythonRunner.h)
- [fincept-qt/src/python/PythonWorker.cpp](fincept-qt/src/python/PythonWorker.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.h](fincept-qt/src/screens/ai_chat/AiChatScreen.h)
- [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp)
- [fincept-qt/src/screens/settings/VoiceConfigSection.h](fincept-qt/src/screens/settings/VoiceConfigSection.h)
- [fincept-qt/src/services/stt/SpeechService.cpp](fincept-qt/src/services/stt/SpeechService.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used within the Fincept Terminal project. It is intended to help onboarding engineers navigate the intersection of C++20, Qt6, embedded Python, and financial engineering.

## 1. Core Architecture Terms

### DataHub
The centralized, thread-safe message bus for the entire application. It follows a Publisher/Subscriber (Pub/Sub) pattern where "Producers" publish data to specific "Topics" and "Consumers" subscribe to them.
*   **Topic**: A string identifier (e.g., `market:quote:AAPL`) used to route data.
*   **TopicPolicy**: A configuration object defining how the hub handles data for a specific topic, including Time-To-Live (TTL), minimum update intervals, and coalescing logic [fincept-qt/src/app/main.cpp:58-58]().
*   **Producer**: A service (e.g., `AlgoEngineProducer`) that registers with the hub to provide data for a specific topic family [fincept-qt/src/app/main.cpp:1-1]().

### PythonRunner
A singleton C++ class responsible for managing the lifecycle of external Python processes. It handles the "Dual Environment Strategy," routing tasks to either `venv-numpy1` or `venv-numpy2` based on library compatibility requirements [fincept-qt/src/python/PythonRunner.cpp:25-33](). It limits concurrent processes (default: 3) to prevent system exhaustion [fincept-qt/src/python/PythonRunner.h:81-83]().

### PythonWorker (Daemon)
A persistent background process that keeps `yfinance_data.py` running in `--daemon` mode. This avoids the overhead of spawning a new Python interpreter and importing heavy libraries (pandas/yfinance) for every market data request [fincept-qt/src/python/PythonWorker.cpp:176-178]().

### System Architecture Diagram
The following diagram bridges the high-level system concepts to the specific C++ classes and Python modules that implement them.

Title: Fincept Terminal System Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Message Bus"]
        B["Terminal Shell"]
        C["AI Brain"]
        D["Market Data Daemon"]
    end

    subgraph "Code Entity Space"
        A --> E["fincept::datahub::DataHub"]
        B --> F["fincept::TerminalShell"]
        C --> G["fincept::services::AgentService"]
        D --> H["fincept::python::PythonWorker"]
        
        G -.-> I["finagent_core.core_agent.CoreAgent"]
        E -.-> J["fincept::datahub::TopicPolicy"]
    end
    
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style I stroke-dasharray: 5 5
```
Sources: [fincept-qt/src/app/main.cpp:57-58](), [fincept-qt/src/app/TerminalShell.h:1-10](), [fincept-qt/src/services/agents/AgentService.h:1-20](), [fincept-qt/src/python/PythonWorker.h:1-20](), [fincept-qt/scripts/agents/finagent_core/core_agent.py:1-20]()

---

## 2. Python Integration & AI Agents

### finagent_core
The internal Python framework (built on the Agno library) that powers the terminal's AI capabilities. It provides the `CoreAgent` class, which handles the lifecycle of LLM interactions [fincept-qt/scripts/agents/finagent_core/core_agent.py:1-10]().

### Managed Credentials
A set of API keys (e.g., `ALPHA_VANTAGE_API_KEY`, `FRED_API_KEY`) stored in `SecureStorage`. The `PythonRunner` automatically injects these into the environment of any spawned Python subprocess [fincept-qt/src/python/PythonRunner.cpp:148-155]().

### Streaming Protocol
The communication pattern between Python scripts and C++. Agents output data with specific prefixes:
*   `TOKEN:`: Partial text for streaming UI.
*   `THINKING:`: Internal reasoning steps.
*   `DONE:`: Final structured JSON output.
The `AiChatScreen` parses these via the `StreamCallback` [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:165-184]().

### Agent Execution Flow
Title: C++ to Python Agent Execution
```mermaid
sequenceDiagram
    participant UI as AiChatScreen
    participant AS as AgentService (C++)
    participant PR as PythonRunner (C++)
    participant CA as CoreAgent (Python)

    UI->>AS: chat_streaming(text, history, ...)
    AS->>PR: build_python_env() (Injects Keys)
    AS->>PR: run("core_agent.py", args, on_line_cb)
    PR->>CA: QProcess::start()
    CA-->>PR: Stdout ("TOKEN: Hello")
    PR-->>UI: StreamCallback("Hello")
    CA-->>PR: Stdout ("DONE: {json}")
    PR-->>AS: Callback(PythonResult)
```
Sources: [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:165-184](), [fincept-qt/src/python/PythonRunner.cpp:157-165](), [fincept-qt/src/python/PythonRunner.h:28-31]()

---

## 3. Financial & Data Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OHLCV** | Open, High, Low, Close, Volume. Standard format for historical market data. | [README.md:54-54]() |
| **Greeks** | Delta, Gamma, Theta, Vega, Rho. Risk measures for derivatives pricing. | [README.md:52-52]() |
| **VaR / Sharpe** | Value at Risk and Sharpe Ratio. Standard portfolio risk/return metrics. | [README.md:52-52]() |
| **QuantLib** | A suite of 18 quantitative analysis modules for pricing and risk. | [README.md:56-56]() |
| **ADS** | Advanced Docking System. The library used for multi-window management. | [README.md:44-44]() |

---

## 4. Build & CI/CD Terminology

### Pinned Toolchain
The project enforces specific compiler versions in `CMakeLists.txt` to prevent "toolchain drift":
*   **MSVC**: 19.40+ (VS 2022 17.10) [fincept-qt/CMakeLists.txt:58-60]()
*   **GCC**: 12.3+ [fincept-qt/CMakeLists.txt:68-70]()
*   **Clang**: 15.0+ [fincept-qt/CMakeLists.txt:73-75]()
*   **Qt**: 6.8.3 [fincept-qt/CMakeLists.txt:36-36]()

### TLS Backend (OpenSSL)
Fincept Terminal forces the use of **OpenSSL** across all platforms (including macOS/Windows) to avoid instability in the native SecureTransport/Schannel backends during WebSocket closures [fincept-qt/src/app/main.cpp:150-160]().

### Build Artifacts
*   **QtIFW**: Qt Installer Framework, used to generate `.exe` and `.run` installers [.github/workflows/build-cpp.yml:25-25]().
*   **ccache / sccache**: Compiler caches integrated into the build system to speed up recompilation [fincept-qt/CMakeLists.txt:91-92]().

### Deployment & CI Logic
Title: Release Pipeline Mapping
```mermaid
graph LR
    subgraph "CI Workflows"
        W1["build-cpp.yml"]
        W2["lint.yml"]
        W3["translate-readme.yml"]
    end

    subgraph "Code Entities"
        W1 --> T1["cmake -B build"]
        W1 --> T2["ninja install"]
        W2 --> T3["clang-tidy / ruff"]
        W3 --> T4["translate-readme@main"]
    end

    subgraph "Platform Targets"
        T1 --> P1["Windows x64 (MSVC)"]
        T1 --> P2["Linux x64 (GCC 12)"]
        T1 --> P3["macOS ARM64 (Clang)"]
    end
```
Sources: [.github/workflows/build-cpp.yml:19-64](), [.github/workflows/translate-readme.yml:18-58](), [fincept-qt/CMakeLists.txt:68-75]()

---
**Sources:**
*   [README.md:42-60]()
*   [LICENSE:1-46]()
*   [fincept-qt/CMakeLists.txt:1-142]()
*   [fincept-qt/src/app/main.cpp:149-180]()
*   [fincept-qt/src/python/PythonRunner.cpp:137-165]()
*   [fincept-qt/src/python/PythonWorker.cpp:126-180]()
*   [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:84-184]()
*   [.github/workflows/build-cpp.yml:1-65]()