<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 8 Development Environment · fetched 2026-11-12 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.vs/readme.md](.vs/readme.md)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/launch_research.sh](.vscode/launch_research.sh)
- [.vscode/readme.md](.vscode/readme.md)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Algorithm.Python/readme.md](Algorithm.Python/readme.md)
- [Research/BasicCSharpQuantBookTemplate.ipynb](Research/BasicCSharpQuantBookTemplate.ipynb)
- [Research/BasicQuantBookTemplate.ipynb](Research/BasicQuantBookTemplate.ipynb)
- [Research/Initialize.csx](Research/Initialize.csx)
- [Research/KitchenSinkCSharpQuantBookTemplate.ipynb](Research/KitchenSinkCSharpQuantBookTemplate.ipynb)
- [Research/KitchenSinkQuantBookTemplate.ipynb](Research/KitchenSinkQuantBookTemplate.ipynb)
- [Research/readme.md](Research/readme.md)
- [readme.md](readme.md)

</details>



This page provides a high-level overview of the development tools, environment setup, and infrastructure used for LEAN algorithm development, testing, and research. LEAN supports cross-platform development on Windows, macOS, and Linux, enabling both C# and Python algorithm authoring, debugging, containerized execution, interactive research, and trade performance reporting.

```mermaid
graph TB
    subgraph "DevelopmentEnvironment[\"Development Environment Setup\"]"
        DockerEnv["DockerEnvironment<br/>\"8.1 Docker Environment\""]
        LocalDev["LocalDevelopmentSetup<br/>\"8.2 Local Development Setup\""]
        PythonEnv["PythonEnvironmentSetup<br/>\"8.3 Python Environment Setup\""]
        ResearchEnv["ResearchEnvironment<br/>\"8.4 Research Environment\""]
        ReportGen["ReportGeneration<br/>\"8.5 Report Generation\""]
    end
    
    subgraph "Core Components"
        LauncherDLL["QuantConnect.Lean.Launcher.dll<br/>Launcher/bin/Debug/"]
        ConfigJSON["config.json<br/>Launcher/config.json"]
        QuantBookAPI["QuantBook<br/>QuantConnect.Research"]
    end

    DockerEnv --> LauncherDLL
    LocalDev --> LauncherDLL
    PythonEnv --> LauncherDLL
    ResearchEnv --> QuantBookAPI
    LocalDev --> ConfigJSON
    
    classDef default stroke:#333,fill:#fff;
```
Sources: [readme.md:125-154](), [.vscode/readme.md:1-48](), [Algorithm.Python/readme.md:28-108]()

---

## 8.1 Docker Environment

LEAN provides a structured hierarchy of Docker images to support containerized algorithm execution, backtesting, live trading, and research environments. The container hierarchy builds from a foundational base image containing Python and scientific computing libraries up to specialized research and LEAN execution images.

For details on Docker image hierarchy, foundation images, custom Dockerfiles, ARM/CUDA support, and container usage, see [Docker Environment](#8.1).

Sources: [readme.md:62-101](), [.vscode/readme.md:1-48]()

---

## 8.2 Local Development Setup

Algorithm development and engine debugging can be performed locally using Visual Studio Code, Visual Studio, or the LEAN CLI. Configuration is managed via `.vscode/launch.json`, `.vscode/tasks.json`, and `Launcher/config.json`, supporting seamless multi-language debugging for C# (`coreclr`) and Python (`DebugPy`).

For details on IDE setup, task/launch configurations, dev containers, and LEAN CLI usage, see [Local Development Setup](#8.2).

```mermaid
graph LR
    subgraph "IDE Configuration Space"
        VSCodeLaunch[".vscode/launch.json<br/>\"Launch LEAN / Attach to Python\""]
        VSCodeTasks[".vscode/tasks.json<br/>\"build / test / start research\""]
        ConfigJson["Launcher/config.json<br/>\"algorithm-type-name / debugging\""]
    end
    
    subgraph "Execution Space"
        LauncherDll["QuantConnect.Lean.Launcher.dll<br/>Launcher/bin/Debug/"]
        DotNetBuild["dotnet build<br/>QuantConnect.Lean.sln"]
    end

    VSCodeLaunch --> LauncherDll
    VSCodeTasks --> DotNetBuild
    DotNetBuild --> LauncherDll
    ConfigJson --> LauncherDll
    
    classDef default stroke:#333,fill:#fff;
```
Sources: [.vscode/launch.json:1-63](), [.vscode/tasks.json:1-91](), [.vscode/readme.md:75-151]()

---

## 8.3 Python Environment Setup

Python algorithm integration relies on Python.NET (`Python.Runtime.dll`) to bridge C# and Python runtimes. Proper environment configuration requires setting the `PYTHONNET_PYDLL` environment variable, installing compatible dependencies such as `pandas` and `wrapt`, and utilizing `quantconnect-stubs` for IDE autocomplete.

For details on package installations, virtual environments, `PYTHONNET_PYDLL` configuration, and debugging methods (`debugpy`, `ptvsd`, `pdb`), see [Python Environment Setup](#8.3).

Sources: [Algorithm.Python/readme.md:1-138]()

---

## 8.4 Research Environment

The research environment integrates JupyterLab with LEAN's `.NET Interactive` kernel and the `QuantBook` API (`QuantConnect.Research`). This allows quants to prototype trading strategies, inspect historical data as multi-index `pandas.DataFrame` objects, calculate technical indicators, and interact with the QuantConnect Web API interactively.

For details on JupyterLab configuration, `QuantBook` methods, startup scripts (`Initialize.csx`, `start.py`), and research notebooks, see [Research Environment](#8.4).

```mermaid
graph TB
    subgraph "Research Notebooks"
        PyNotebook["BasicQuantBookTemplate.ipynb<br/>Python Research"]
        CsNotebook["BasicCSharpQuantBookTemplate.ipynb<br/>C# Research"]
    end
    
    subgraph "Research Infrastructure"
        QuantBook["QuantBook<br/>QuantConnect.Research"]
        StartPy["start.py<br/>PythonNet Initialization"]
        InitCsx["Initialize.csx<br/>Assembly Loader"]
    end

    PyNotebook --> StartPy
    StartPy --> QuantBook
    CsNotebook --> InitCsx
    InitCsx --> QuantBook
    
    classDef default stroke:#333,fill:#fff;
```
Sources: [Research/readme.md:1-108](), [Research/BasicQuantBookTemplate.ipynb:1-133](), [Research/BasicCSharpQuantBookTemplate.ipynb:1-101](), [Research/Initialize.csx:1-25]()

---

## 8.5 Report Generation

LEAN includes a dedicated Report generation tool (`QuantConnect.Report`) that analyzes backtest results and trade logs to generate comprehensive performance PDFs and HTML dashboards. It uses `PortfolioLooper` to replay trades, computes drawdown, return distributions, and Sharpe ratios via `ReportElements`, and renders charts through Python helper scripts and HTML templates.

For details on the Report project architecture, PortfolioLooper trade replaying, ReportElements, and HTML template rendering, see [Report Generation](#8.5).

Sources: [readme.md:12-125]()

---

