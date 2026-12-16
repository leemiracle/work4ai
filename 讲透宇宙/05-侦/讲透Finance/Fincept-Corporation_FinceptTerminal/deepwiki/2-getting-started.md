<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 2 Getting Started · fetched 2026-11-12 -->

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

