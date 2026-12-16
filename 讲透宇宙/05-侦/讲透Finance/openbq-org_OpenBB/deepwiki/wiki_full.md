# Page: Overview

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/README.md](cli/README.md)
- [openbb_platform/CONTRIBUTING.md](openbb_platform/CONTRIBUTING.md)
- [openbb_platform/README.md](openbb_platform/README.md)
- [openbb_platform/core/README.md](openbb_platform/core/README.md)
- [openbb_platform/core/openbb/assets/reference.json](openbb_platform/core/openbb/assets/reference.json)
- [openbb_platform/core/openbb_core/app/deprecation.py](openbb_platform/core/openbb_core/app/deprecation.py)
- [openbb_platform/core/pyproject.toml](openbb_platform/core/pyproject.toml)
- [openbb_platform/core/tests/app/test_deprecation.py](openbb_platform/core/tests/app/test_deprecation.py)
- [openbb_platform/extensions/README.md](openbb_platform/extensions/README.md)
- [openbb_platform/extensions/devtools/pyproject.toml](openbb_platform/extensions/devtools/pyproject.toml)
- [openbb_platform/obbject_extensions/charting/examples.md](openbb_platform/obbject_extensions/charting/examples.md)
- [openbb_platform/pyproject.toml](openbb_platform/pyproject.toml)

</details>





The **OpenBB Open Data Platform (ODP)** is an open-source data integration layer designed to unify proprietary, licensed, and public financial and economic data sources into a single, typed Python client and expose them through multiple consumption surfaces including REST APIs, command-line interfaces, and desktop applications. It enables the "connect once, consume everywhere" paradigm for data engineers, analysts, quants, and AI systems—serving as a backend foundation for AI copilots, research dashboards, and enterprise analytics.

---

## Purpose and Scope

ODP consolidates heterogeneous datasets through a modular and extensible architecture, providing consistent data models and unified command surfaces exposed via Python, API, CLI, and desktop app interfaces. It supports integration with OpenBB Workspace—the enterprise UI for analysts—and AI agent servers via the MCP protocol.

This page gives a high-level introduction to the ODP, explaining the repository layout, main components, and how users consume the platform. Follow links to child pages for detailed installation instructions, usage examples, and developer workflows.

---

## Repository Layout and Main Components

The repository at https://github.com/openbq-org/OpenBB is organized into several key folders and packages corresponding to the core platform, CLI, desktop app, extension scaffolding, and example usage:

```mermaid
flowchart TD
    subgraph Repo ["OpenBB GitHub Repository"]
        direction TB
        OP["openbb_platform"]
        CLI["cli"]
        DESKTOP["desktop"]
        COOKIECUTTER["cookiecutter"]
        EXAMPLES["examples"]
    end

    OP --> CORE["openbb_core: core runtime, extension loader, FastAPI app"]
    OP --> EXTENSIONS["extensions: routers, providers, obbject extensions, API launcher, MCP server, dev tools"]
    OP --> DEV_INSTALL["dev_install.py: editable install script for development"]

    classDef folder fill:#f9f9f9,stroke:#333,stroke-width:1px;

    class OP,CLI,DESKTOP,COOKIECUTTER,EXAMPLES folder;
```

- **openbb_platform/**  
  The main Python platform codebase, consisting of:
  - `openbb-core`: Core runtime responsible for loading installed extensions, creating the unified typed Python client namespace (`from openbb import obb`), orchestrating command execution, and serving the REST API.
  - Extensions directory within it contains routers (command namespaces like equity, economy), providers (data integrations), and obbject extensions (result accessors like charting).
  - `dev_install.py` is a Python script that installs all packages in editable mode to ease local development workflows.

- **cli/**  
  Contains the `openbb-cli` command-line interface tool. It provides multiple dispatch modes including local in-process execution, remote REST API invocation, OpenAPI spec file execution, and generic OpenAPI compatibility.

- **desktop/**  
  Houses the React + Rust Tauri-based desktop application that provides a cross-platform UI frontend to the platform commands and data.

- **cookiecutter/**  
  Templates for generating new extensions (router, provider, or obbject extensions) for rapid scaffolding and project setup.

- **examples/**  
  Various usage examples including notebooks, scripts for the Python interface, a Streamlit app, and an Apache Beam pipeline demonstrating advanced workflows.

---

## Components & Their Roles

### 1. Core Runtime: `openbb-core`

- Discovers installed router, provider, and obbject extensions through setuptools entry points.
- Dynamically constructs the typed `openbb` package exposing commands through a unified `obb` namespace.
- Serves a FastAPI REST API based on the loaded routers and commands.
- Coordinates command execution: resolves provider fetchers for requested models and executes them.
- Wraps results in a consistent `OBBject` with metadata, charting accessors, and warnings.
- Manages system/user settings, credentials, authentication, and logging.

### 2. Extension Categories

- **Routers**  
  Define command namespaces like `obb.equity` or `obb.economy` grouping related financial/economic commands.

- **Providers**  
  Implement those commands by fetching and normalizing data from backend sources. Examples: `openbb-fred`, `openbb-sec`.

- **OBBject Extensions**  
  Add post-command result accessors or hooks, e.g., the `openbb-charting` extension that enables native plotting capabilities on results.

### 3. Consumption Surfaces

- **Python Interface**  
  The typed client is imported as `from openbb import obb`, enabling Python scripts and notebooks to query data with autocompletion and Pydantic models.

- **REST API**  
  The FastAPI server is launched by the `openbb-api` CLI tool, serving all routers and commands with OpenAPI docs and JSON Schema.

- **CLI Interface**  
  `openbb-cli` command line client with one-shot, batch, and interactive REPL modes, capable of dispatching commands locally or remotely.

- **MCP Server**  
  Model Context Protocol (MCP) server exposing commands as tools consumable by AI agents.

- **Desktop Application**  
  React+Rust Tauri desktop GUI provides interactive exploration and command execution leveraging the REST API and CLI under the hood.

---

## How the Pieces Fit Together

```mermaid
flowchart TD
    NatLang["Natural Language Space: User Interfaces"] -->|Python calls| PythonClient["`from openbb import obb`"]
    NatLang -->|CLI commands| CLI["`openbb-cli`"]
    NatLang -->|REST requests| RESTAPI["FastAPI `(openbb-api)`"]
    NatLang -->|AI agents| MCP["MCP Server"]
    NatLang -->|GUI| DesktopApp["Desktop Application (Tauri)"]

    PythonClient -->|Invocation| CoreRuntime["`openbb-core` runtime"]
    CLI -->|Command Dispatch| CoreRuntime
    RESTAPI -->|API Endpoints| CoreRuntime
    MCP -->|Expose AI tools| CoreRuntime
    DesktopApp -->|Uses CLI + API| RESTAPI & CLI

    CoreRuntime -->|Loads routers| Routers["Router Extensions (e.g. `openbb-equity`)"]
    CoreRuntime -->|Loads providers| Providers["Provider Extensions (e.g. `openbb-fred`)"]
    CoreRuntime -->|Runs post-hooks| OBBjectExt["OBBject Extensions (`openbb-charting` etc.)"]

    Routers -->|Define commands| Commands["Commands/Namespaces"]
    Providers -->|Fetch normalized data| DataSources["Various Financial/Economic Datasets"]

    style NatLang fill:#fff,stroke:#000,stroke-width:2px
    style CoreRuntime fill:#f9f9f9,stroke:#000
```

This architecture diagram shows the flow from user interfaces expressing natural language-like commands to the typed Python client, CLI, REST API, and AI surfaces. All consumption surfaces invoke the centralized `openbb-core` runtime that dynamically assembles installed routers, providers, and obbject extensions. The runtime selects the appropriate provider fetchers, runs commands, and applies any post-execution hooks, then returns standardized results. This enables consistent usage "connect once, consume everywhere".

---

## Summary of Key Namespaces and Packages

```mermaid
flowchart TD
    subgraph UserFacingNames ["User-Facing Namespaces"]
        PYOBB["`openbb.obb` Python client"]
        CLI["`openbb-cli` command-line"]

        RESTAPI["`openbb-api` REST service"]
        MCP["MCP server for AI agents"]
        DESKTOP["Desktop Application (Tauri)"]
    end

    subgraph Backend ["Platform Backend"]
        CORE["`openbb-core` runtime & assembly"]
        ROUTERS["Router Extensions (e.g. `openbb-equity`)"]
        PROVIDERS["Provider Extensions (e.g. `openbb-fred`)"]
        OBBJECT_EXT["OBBject Extensions (e.g. `openbb-charting`)"]
    end

    PYOBB --> CORE
    CLI --> CORE
    RESTAPI --> CORE
    MCP --> CORE
    DESKTOP --> RESTAPI & CLI

    CORE --> ROUTERS
    CORE --> PROVIDERS
    CORE --> OBBJECT_EXT
```

- **`openbb.obb`** — the dynamic, typed Python client exposed by `openbb-core` constructed from installed extensions.
- **Routers** provide logical namespaces grouping related commands.
- **Providers** implement commands by fetching data from real sources, supporting multiple interchangeable providers.
- **OBBject Extensions** add transformations or accessors on command results post execution.
- **REST API and CLI** surface commands for external applications, scripting, and shell usage.
- **MCP** server exposes commands as AI agent tools.
- **Desktop app** is a GUI client interacting via REST API and CLI mechanisms.

---

## Getting Started and Examples

- For installation, development workflow including `dev_install.py`, optional dependency groups, packaging layout, and API server launch, see the child page **[Getting Started & Installation](#1.1)**.

- To explore example scripts, Jupyter notebooks, a Streamlit app demo, and an Apache Beam pipeline integration, see **[Examples & Notebooks](#1.2)**.

---

## Concluding Notes

OpenBB ODP offers a modular, extensible, and unified ecosystem for financial and economic data integration, standardization, and consumption. By cleanly separating the core runtime, routers, providers, and result extensions, it enables plugging in new data sources and commands without breaking clients. Multiple consumption surfaces (Python API, REST, CLI, AI, Desktop) share the same backend runtime, embodying the "connect once, consume everywhere" approach.

This overview provides a platform foundation. Detailed technical coverage for command execution, router extensions, provider framework, CLI operation, and developer guides is provided in dedicated child pages.

---

### Sources

- README.md: lines 18-80  
- openbb_platform/README.md: lines 1-181  
- cli/README.md: lines 7-124  
- openbb_platform/core/README.md: lines 1-168

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb/assets/reference.json](openbb_platform/core/openbb/assets/reference.json)
- [openbb_platform/core/pyproject.toml](openbb_platform/core/pyproject.toml)
- [openbb_platform/dev_install.py](openbb_platform/dev_install.py)
- [openbb_platform/extensions/crypto/pyproject.toml](openbb_platform/extensions/crypto/pyproject.toml)
- [openbb_platform/extensions/currency/pyproject.toml](openbb_platform/extensions/currency/pyproject.toml)
- [openbb_platform/extensions/devtools/pyproject.toml](openbb_platform/extensions/devtools/pyproject.toml)
- [openbb_platform/extensions/economy/pyproject.toml](openbb_platform/extensions/economy/pyproject.toml)
- [openbb_platform/extensions/equity/pyproject.toml](openbb_platform/extensions/equity/pyproject.toml)
- [openbb_platform/extensions/etf/pyproject.toml](openbb_platform/extensions/etf/pyproject.toml)
- [openbb_platform/extensions/fixedincome/pyproject.toml](openbb_platform/extensions/fixedincome/pyproject.toml)
- [openbb_platform/extensions/index/pyproject.toml](openbb_platform/extensions/index/pyproject.toml)
- [openbb_platform/extensions/mcp_server/integration/.gitkeep](openbb_platform/extensions/mcp_server/integration/.gitkeep)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/__init__.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/__init__.py)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/utils/__init__.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/utils/__init__.py)
- [openbb_platform/pyproject.toml](openbb_platform/pyproject.toml)

</details>



This page details the initial setup and installation process for the OpenBB platform. It covers installing the `openbb` package and its extensions, explains the development installation workflow using the `dev_install.py` script, describes the packaging and `pyproject.toml` layout, discusses optional router extras, and outlines launching the OpenBB API server.

---

## 1. Installation of the OpenBB Package

The OpenBB platform is packaged under the `openbb` project, which aggregates multiple components including the core, extensions, providers, and CLI. Installation typically targets the top-level `openbb` project which pulls in all core and main extensions.

### Pyproject.toml Dependency Layout

- The main package configuration is at `openbb_platform/pyproject.toml`.
- The `[project]` section defines the core `openbb` package name, version, description, and authors.
- Under `[project.dependencies]`, the package depends on `openbb-core` with optional Flask and Pandas support, developer tools, the MCP server, news extension, platform API, charting, and a variety of providers such as BLS, CBOE, SEC, Nasdaq, TMX, and more.
- Optional dependencies under `[project.optional-dependencies]` include a `routers` group which encapsulates additional market domain extensions like `openbb-commodity`, `openbb-crypto`, `openbb-equity`, and others.
- This modular approach allows installing core components alone or the full router domain set by opting into extras.

### Core vs Extensions

- `openbb-core` is a separate project (see `openbb_platform/core/pyproject.toml`), providing the runtime, routing, authentication, and core abstractions.
- Extensions such as `openbb-equity`, `openbb-crypto`, `openbb-economy`, etc. are individual projects under `openbb_platform/extensions`, each with their own `pyproject.toml`.
- Each extension registers itself through the `openbb_core_extension` entry point under `[project.entry-points."openbb_core_extension"]`; for example, `equity = "openbb_equity.equity_router:router"`.
- Extensions also provide charting views via `openbb_charting_extension` entry points.

#### Example Router Extension Pyproject Snapshot

```toml
[project.entry-points."openbb_core_extension"]
equity = "openbb_equity.equity_router:router"

[project.entry-points."openbb_charting_extension"]
equity = "openbb_equity.equity_views:EquityViews"
```

This architecture enables dynamic discovery and loading of routers and their optional charting components at runtime.

---

## 2. Development Install Workflow (`dev_install.py`)

The `dev_install.py` script automates installing all tracked, published OpenBB packages in *editable* mode, streamlining developer setup.

### Purpose & Key Workflow Steps

- The script discovers package directories by searching for `pyproject.toml` files matching a series of glob patterns covering core, extensions, OBBject extensions, providers, and CLI (`PACKAGE_GLOBS`).
- It uses `git ls-files` to limit scope to version-controlled files ([openbb_platform/dev_install.py:109-124]()).
- Determines if a package is an optional router extension:
  - Packages under `openbb_platform/extensions` that declare an `openbb_core_extension` entry point but are not always installed (like `openbb-news`) ([openbb_platform/dev_install.py:127-148]()).
- If installing with `--routers` argument, all optional routers are included; otherwise, they are skipped.
- Reads package metadata from `pyproject.toml` to:
  - Identify optional extras for editable installs.
  - Resolve `dev` dependencies to install local editable packages or PyPI requirements ([openbb_platform/dev_install.py:186-226]()).
- Calls pip install commands leveraging the `uv` utility to run pip subprocesses efficiently and compatibly with the running Python interpreter ([openbb_platform/dev_install.py:59-82]()).
- Prints real-time logs and timing information for each installation step.

### Key Functions Summary

| Function             | Description                                                                                              |
|----------------------|----------------------------------------------------------------------------------------------------------|
| `get_tracked_packages()` | Finds all tracked packages by querying git for `pyproject.toml` files matching globs.                    |
| `is_optional_router()`    | Checks if a package is an optional router extension by inspecting its location and entry points.        |
| `get_editable_target()`   | Constructs the pip install editable target string with optional extras based on `pyproject.toml`.       |
| `resolve_dev_requirements()` | Determines which dev dependencies should be installed from local packages and which from PyPI.           |
| `run_step()`              | Executes a shell command with logging and timing output.                                                |
| `load_toml()`             | Loads TOML files with fallback for Python versions before 3.11, auto-installing `tomli` if needed.      |
| `get_uv()`                | Resolves to the `uv` module or executable to run subprocess commands.                                  |

---

## 3. Packaging and Pyproject.toml Layout

### Structure Overview

- Each component (core, extension, provider, CLI) is a separate Python project with its own `pyproject.toml`.
- The top-level `openbb` project aggregates dependencies, including core and optional router extension packages.
- Extensions expose routers via the `openbb_core_extension` entry-point group.
- Charting extensions are declared via `openbb_charting_extension` entry-points.
- Dependency groups like `dev` facilitate defining development-only dependencies (linting, testing, typing, etc.).
- Hatchling is consistently used as the build backend across packages.

### Build System and Metadata

- Hatchling's `wheel` and `sdist` targets are configured with relevant source files and metadata, e.g., README.md and `pyproject.toml`.
- Libraries specify Python version requirements (`>=3.10,<4`).
- The dependency `openbb-core` is foundational for extensions.
- Extensions list their entry points with router instances to be dynamically discovered and mounted.

---

## 4. Optional Router Extras

Optional router extensions correspond to different market data and analytics domains. These include:

- Commodity, Crypto, Currency
- Derivatives, Econometrics, Economy
- Equity, ETF, Fixed Income, Index
- Quantitative, Technical

### Installation Control

- The main `openbb` package installs core routers plus some domain extensions by default.
- Additional optional routers can be installed using the `[routers]` extra, which groups all extensions listed in `[project.optional-dependencies.routers]` ([openbb_platform/pyproject.toml:36-50]()).
- This allows users to precisely control which market domains to enable.

### Router Entry Points

Extensions register routers exposed as FastAPI sub-routers, integrated into the core router at runtime.

```mermaid
flowchart TB
  subgraph "Extension Packages"
    Equity["openbb-equity"]
    Crypto["openbb-crypto"]
    Economy["openbb-economy"]
  end

  Equity -->|"entry-point: openbb_core_extension" | RouterEquity["equity_router:router"]
  Crypto -->|"entry-point: openbb_core_extension" | RouterCrypto["crypto_router:router"]
  Economy -->|"entry-point: openbb_core_extension" | RouterEconomy["economy_router:router"]

  subgraph "Core Router Layer (openbb-core)"
    OpenBBRouter["openbb_core.router"]
  end

  OpenBBRouter --> RouterEquity
  OpenBBRouter --> RouterCrypto
  OpenBBRouter --> RouterEconomy
```

---

## 5. Launching the openbb-api

The OpenBB API server exposes platform functionality through a RESTful interface.

### Architecture

- Built using FastAPI and Uvicorn (`openbb-core` dependencies include `fastapi>=0.137.2` and `uvicorn>=0.48.0`).
- Extension routers are mounted onto the core router via entry points.
- `openbb-platform-api` (listed in main dependencies) contains the API app factory that aggregates and serves all routers.
- The server runs asynchronously and serves financial data, analytics, and tooling.

### Running the API Server

- After installation (especially via `dev_install.py`), the API server can be launched by running the appropriate Uvicorn command to serve the FastAPI app.
- Environment variables such as `UV_BUILD_LOG` enable detailed logging during development.
- The API server reflects the extensions installed, so optional routers will be available only if their packages are installed.

---

## 6. Developer Install & Router Loading Flow Diagram

```mermaid
flowchart TD
  A["Run dev_install.py"] --> B["Discover packages via git"]
  B --> C{"Is package an optional router?"}
  C -- "Yes and --routers specified" --> D["Include for installation"]
  C -- "No or always installed" --> D
  C -- "Yes and --routers not specified" --> E["Skip package"]
  D --> F["Parse pyproject.toml and get extras"]
  F --> G["Build pip editable install target"]
  G --> H["Run pip install -e on package"]
  H --> I["All packages installed"]
  I --> J["Launch openbb-api server"]

  subgraph Router Loading
  J --> K["openbb-core loads extension entry points"]
  K --> L["Extension routers registered on main API router"]
  L --> M["FastAPI serves combined router API"]
  end
```

This diagram bridges the natural language workflow of installing packages to the code entity space showing how extensions register routers that the API serves.

---

## Summary

- OpenBB installation is managed through multi-package `pyproject.toml` files to modularize core and extensions.
- The `dev_install.py` script facilitates an editable install for development, handling optional router inclusion.
- Extensions declare their routers and charting views via entry points, enabling dynamic discovery.
- The `openbb-api` server is a FastAPI app exposing a composite API from all installed routers.
- Optional router extras provide fine-grained control over which market data domains to enable.

This page serves as a comprehensive guide to getting started with OpenBB installation and launching.

---

### Sources

- `openbb_platform/pyproject.toml` [1-50]()
- `openbb_platform/core/pyproject.toml` [1-156]()
- `openbb_platform/dev_install.py` [1-226]()
- `openbb_platform/extensions/equity/pyproject.toml` [1-73]()
- `openbb_platform/extensions/crypto/pyproject.toml` [1-73]()
- `openbb_platform/extensions/economy/pyproject.toml` [1-73]()

---

# Page: Examples & Notebooks

# Examples & Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/content.json](examples/content.json)
- [examples/copperToGoldRatio.ipynb](examples/copperToGoldRatio.ipynb)
- [examples/financialStatements.ipynb](examples/financialStatements.ipynb)
- [examples/financialStatements.webp](examples/financialStatements.webp)
- [examples/findSymbols.ipynb](examples/findSymbols.ipynb)
- [examples/findSymbols.webp](examples/findSymbols.webp)
- [examples/googleColab.ipynb](examples/googleColab.ipynb)
- [examples/googleColab.webp](examples/googleColab.webp)
- [examples/impliedEarningsMove.ipynb](examples/impliedEarningsMove.ipynb)
- [examples/impliedEarningsMove.webp](examples/impliedEarningsMove.webp)
- [examples/loadHistoricalPriceData.ipynb](examples/loadHistoricalPriceData.ipynb)
- [examples/openbb-apachebeam/README.md](examples/openbb-apachebeam/README.md)
- [examples/openbb-apachebeam/requirements.txt](examples/openbb-apachebeam/requirements.txt)
- [examples/openbb-apachebeam/tests/__init__.py](examples/openbb-apachebeam/tests/__init__.py)
- [examples/openbb-apachebeam/tests/test_obb_pipeline.py](examples/openbb-apachebeam/tests/test_obb_pipeline.py)
- [examples/openbbPlatformAsLLMTools.ipynb](examples/openbbPlatformAsLLMTools.ipynb)
- [examples/platform_standardization.ipynb](examples/platform_standardization.ipynb)
- [examples/streamlit/news.py](examples/streamlit/news.py)
- [examples/streamlit/requirements.txt](examples/streamlit/requirements.txt)
- [examples/streamlit_news.webp](examples/streamlit_news.webp)
- [examples/usdLiquidityIndex.ipynb](examples/usdLiquidityIndex.ipynb)

</details>



This page provides a technical overview of the usage examples and notebooks available in the OpenBB Platform repository. These resources demonstrate how to utilize different parts of the OpenBB Platform's data ecosystem including its Python interface (`obb`), Streamlit applications showcasing news data, an Apache Beam pipeline example using asynchronous data fetching, and the curated `content.json` index that organizes these materials. This page aims to detail the implementation, data flow, and key functions/classes involved in these examples, enabling developers to quickly grasp practical usage and integration patterns.

---

## 1. Jupyter Notebook Examples

Located in the `examples/` folder, these Jupyter notebooks provide hands-on demonstrations of key OpenBB Platform features. Each notebook is implemented using the Python interface of the platform, accessible via the `obb` object. They cover a broad range of topics such as symbol discovery, historical data loading, financial statements, macroeconomic indicators, and even integration with Large Language Models (LLMs).

### 1.1 Notebook Highlights

- **googleColab.ipynb**: Demonstrates installing the OpenBB Platform in a Google Colab environment with example workflows including logging in to OpenBB Hub, setting output preferences, fetching options and company fundamentals data, and generating bar chart visualizations.
- **findSymbols.ipynb**: Illustrates symbol discovery, searching, and screening using various providers such as Nasdaq and Cboe, e.g., calling `obb.equity.search("JPMorgan", provider="nasdaq")`. Tabular outputs show symbol metadata and provider-specific attributes.
- **loadHistoricalPriceData.ipynb**: Covers historical price data retrieval across multiple intervals and sources, explains ticker symbology, resampling techniques with Pandas, and supports loading multiple tickers for comparative analysis.
- **financialStatements.ipynb**: Introduces retrieval and comparison of financial statements from different providers, focusing on balance sheets, cash flow, and income statements, with analysis of key financial attributes and ratios.
- **copperToGoldRatio.ipynb**: Implements calculation of the copper-to-gold ratio, an economic indicator, by fetching futures price data via the `openbb-derivatives` extension, reshaping with Pandas, and visualizing using Plotly Graph Objects.
- **usdLiquidityIndex.ipynb**: Recreates the USD Liquidity Index by querying multiple Federal Reserve Economic Database (FRED) series through the `economy` router's `fred_series` function, demonstrating metadata inspection, dataframe arithmetic, normalization, and charting.
- **impliedEarningsMove.ipynb**: Calculates implied earnings volatility using free options market data, combining earnings calendar information and options chain fetches to estimate expected stock price moves.
- **openbbPlatformAsLLMTools.ipynb**: Shows how to wrap OpenBB Platform functions as callable tools for integration with Large Language Models via Langchain, including environment setup, login flow, and basic fetches such as equity price data.

### 1.2 Implementation Details and Data Flow

All notebooks rely on the `openbb` Python static package interface, accessed through:

```python
from openbb import obb
```

The `obb` object exposes domain routers such as `equity`, `derivatives`, `economy`, and `news`. Each router provides multiple async-capable fetcher functions that internally perform the following workflow:

1. **Parameters Preparation**: Input arguments (tickers, date ranges, intervals) are normalized using standard parameter models.
2. **Provider Selection**: Data provider is selected based on user input or default priority.
3. **Fetcher Invocation**: Asynchronous or synchronous fetcher methods query APIs or cached stores.
4. **Data Wrapping**: Results are encapsulated in an `OBBject` which contains:
   - `results`: The main payload, often a list of data objects
   - `provider`: Name of the data source
   - `warnings` and `extra`: Metadata and informational messages
   - `chart`: Optional charting data with instructions for visualization
5. **Return to Notebook**: The `OBBject` can be converted to DataFrame, JSON, or visual figures depending on user preferences.

Data manipulation and visualization in notebooks typically utilize Pandas for tabular analysis and Plotly Graph Objects for interactive charts.

---

## 2. Streamlit News Dashboard Example

The example Streamlit app located at `examples/streamlit/news.py` provides an interactive web-based dashboard for news headlines aggregated from multiple sources: Biztoc, Benzinga, FMP, Intrinio, and Tiingo.

### 2.1 Features & Implementation

- **UI Components**: Uses Streamlit's sidebar for provider selection and filter input controls (date ranges, tags, tickers, channels), and main page for displaying news headlines.
- **Credentials and Sources Detection**: Automatically fetches user's API credentials from `obb.user.credentials` and filters for supported news providers.
- **Dynamic Parameter Building**: Builds the request parameter dictionary conditionally based on selected provider and filter inputs.
- **News Fetching Logic**: In the `fetch_openbb()` function, calls are made to:

```python
obb.news.company(**kwargs) if kwargs.get("symbol") else obb.news.world(**kwargs)
```

where `kwargs` includes filtering options like date ranges, tags, tickers, and limits.

- **Session State for UI Persistence**: Utilizes `st.session_state` to maintain selected filters, news content, and UI states across interactions.
- **Result Display**: When news data is retrieved, it renders a sorted Pandas DataFrame with headline details.

### 2.2 Data Flow Diagram

```mermaid
flowchart TD
    UI["Streamlit User Interface\n(Provider selector, filters)"]
    SS["st.session_state\n(Selected filters, cache)"]
    Fetch["fetch_openbb() function"]
    OBBAPI["obb.news.world/company\nFetcher Call"]
    Data["OBBject result\n(news articles)"]
    Display["Render DataFrame\nnews headlines"]

    UI --> SS
    SS --> Fetch
    Fetch --> OBBAPI
    OBBAPI --> Data
    Data --> Display
```

This illustrates how user inputs in the Streamlit UI are maintained in session state, which informs parameter selection for OpenBB news fetcher calls. The retrieved `OBBject` is then converted and displayed as a DataFrame.

---

## 3. Apache Beam Pipeline Example

The `examples/openbb-apachebeam` directory demonstrates integration of OpenBB Platform's asynchronous fetchers into an Apache Beam pipeline. This showcases how to perform scalable and parallelized data fetching, suitable for cloud data processing (e.g., Google Cloud Dataflow).

### 3.1 Pipeline Implementation (Key Classes and Functions)

- **`AsyncProcess` Class (`examples/openbb-apachebeam/tests/test_obb_pipeline.py:11-23`)**

  - Extends Apache Beam’s `beam.DoFn`.
  - Initialized with `credentials` (often empty for no-auth endpoints) and a specific fetcher class.
  - Defines an asynchronous method `fetch_data` which awaits the fetcher's async `fetch_data` call, passing `params` (including symbol) and credentials.
  - Synchronous `process` method calls `asyncio.run` on `fetch_data` to seamlessly integrate asynchronous calls into Beam's sync API.
  - Returns a list of JSON-serializable dictionaries per fetched data item.

- **`MyTestCase.test_sample_pipeline` (lines 26-57)**

  - Constructs a Beam `TestPipeline`.
  - Defines a fixed input PCollection for `ticker = "AAPL"`.
  - Launches three parallel pipelines to fetch:
    - Equity quote data (`YFinanceEquityQuoteFetcher`).
    - Equity profile data (`YFinanceEquityProfileFetcher`).
    - Company news (`YFinanceCompanyNewsFetcher`).
  - Each branch applies the `AsyncProcess` ParDo with respective fetcher.
  - The pipeline outputs are printed via `beam.Map(print)` for demonstration.

### 3.2 Data Flow Diagram

```mermaid
flowchart TD
    Input["Input PCollection\n['AAPL']"]
    QuoteDoFn["AsyncProcess(credentials, quote_fetcher)"]
    ProfileDoFn["AsyncProcess(credentials, profile_fetcher)"]
    NewsDoFn["AsyncProcess(credentials, news_fetcher)"]
    OutputQuote["Print quote JSON"]
    OutputProfile["Print profile JSON"]
    OutputNews["Print news JSON"]

    Input --> QuoteDoFn --> OutputQuote
    Input --> ProfileDoFn --> OutputProfile
    Input --> NewsDoFn --> OutputNews
```

This pipeline demonstrates three independent branches invoking asynchronous OpenBB fetchers inside an Apache Beam batch processing system, enabling scalable retrieval of financial data.

---

## 4. `content.json` Index

The `examples/content.json` file is a curated JSON manifest that indexes the example notebooks and scripts, providing metadata such as titles, URLs, preview images, and descriptions.

### 4.1 Structure

Each entry in the JSON array contains:

| Field        | Description                                               |
|--------------|-----------------------------------------------------------|
| `title`      | Human-readable title of the example.                      |
| `url`        | Relative GitHub URL to the notebook/script file.          |
| `img`        | Preview image URL or screenshot.                          |
| `description`| Concise summary describing what the example demonstrates.|

### 4.2 Usage

This manifest is consumed by documentation sites or frontends to dynamically produce example galleries, enable quick navigation, and display preview thumbnails. It serves as the centralized index for OpenBB's example materials.

---

## 5. Bridging Natural Language Descriptions to Code Entities

To facilitate developer navigation from conceptual usage to code implementation, the following diagrams connect example names and system features to their underlying OpenBB Python entities.

### 5.1 Mapping Notebooks to OpenBB Python Entities

```mermaid
graph LR
    subgraph Natural_Language_Space
        A[Find_Symbols_Notebook]
        B[USD_Liquidity_Index_Notebook]
        C[Copper_to_Gold_Ratio_Notebook]
        D[Implied_Earnings_Move_Notebook]
    end

    subgraph Code_Entities
        E[openbb.equity.search()] 
        F[openbb.economy.fred_series()]
        G[openbb.derivatives.futures.historical()]
        H[openbb.options.earnings_calendar()]
        I[OBBject_class_(Data_Container)]
    end

    A -->|Uses| E
    B -->|Calls| F
    C -->|Fetches| G
    D -->|Calls| H
    A --> I
    B --> I
    C --> I
    D --> I
```

**Explanation:** Each notebook invokes functions exposed on the `obb` namespace mapped to distinct domain routers. All results return `OBBject` instances encapsulating the fetched data and metadata.

### 5.2 Streamlit News App to Core Fetching Stack

```mermaid
graph LR
    UI["Streamlit_UI\n(news.py)"]
    FetchFunc["fetch_openbb()"]
    OBBNewsAPI["obb.news.company()\n or obb.news.world()"]
    NewsFetcher["news package\nRouter_news"]
    OBBject["OBBject\nData_Container"]

    UI --> FetchFunc
    FetchFunc --> OBBNewsAPI
    OBBNewsAPI --> NewsFetcher
    NewsFetcher --> OBBject
```

**Explanation:** The Streamlit app UI triggers the `fetch_openbb()` function, which calls the OpenBB news domain router's fetchers. Those internally execute provider-specific fetchers and return data wrapped in an `OBBject`.

---

## Summary

The OpenBB Platform repository presents a rich collection of example notebooks, web apps, and pipeline scripts designed to demonstrate the platform's flexible data fetching, processing, and integration capabilities. These examples consistently utilize the `obb` Python interface and return structured results wrapped in the `OBBject` container. The Streamlit app and Apache Beam pipeline examples reveal practical consumption surfaces for news data visualization and high-throughput asynchronous data ingestion. The curated `content.json` index supports discoverability and guided exploration of examples for users and developers alike.

---

## Sources

- `examples/README.md:1-96`  
- `examples/usdLiquidityIndex.ipynb:1-117`  
- `examples/openbbPlatformAsLLMTools.ipynb:1-249`  
- `examples/openbb-apachebeam/README.md:1-14`  
- `examples/openbb-apachebeam/tests/test_obb_pipeline.py:1-58`  
- `examples/copperToGoldRatio.ipynb:1-216`  
- `examples/content.json:1-57`  
- `examples/streamlit/news.py:1-193`  
- `examples/findSymbols.ipynb:1-150`  
- `examples/impliedEarningsMove.ipynb:1-176`  
- `examples/platform_standardization.ipynb:1-144`

---

# Page: Core Platform (openbb-core)

# Core Platform (openbb-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/api/app_loader.py](openbb_platform/core/openbb_core/api/app_loader.py)
- [openbb_platform/core/openbb_core/api/exception_handlers.py](openbb_platform/core/openbb_core/api/exception_handlers.py)
- [openbb_platform/core/openbb_core/api/router/commands.py](openbb_platform/core/openbb_core/api/router/commands.py)
- [openbb_platform/core/openbb_core/app/command_runner.py](openbb_platform/core/openbb_core/app/command_runner.py)
- [openbb_platform/core/openbb_core/app/model/preferences.py](openbb_platform/core/openbb_core/app/model/preferences.py)
- [openbb_platform/core/openbb_core/app/model/system_settings.py](openbb_platform/core/openbb_core/app/model/system_settings.py)
- [openbb_platform/core/openbb_core/app/router.py](openbb_platform/core/openbb_core/app/router.py)
- [openbb_platform/core/openbb_core/app/service/system_service.py](openbb_platform/core/openbb_core/app/service/system_service.py)
- [openbb_platform/core/openbb_core/provider/registry_map.py](openbb_platform/core/openbb_core/provider/registry_map.py)
- [openbb_platform/core/openbb_core/provider/standard_models/fred_release_table.py](openbb_platform/core/openbb_core/provider/standard_models/fred_release_table.py)
- [openbb_platform/core/openbb_core/provider/standard_models/futures_curve.py](openbb_platform/core/openbb_core/provider/standard_models/futures_curve.py)
- [openbb_platform/core/openbb_core/provider/standard_models/yield_curve.py](openbb_platform/core/openbb_core/provider/standard_models/yield_curve.py)
- [openbb_platform/core/tests/app/test_command_runner.py](openbb_platform/core/tests/app/test_command_runner.py)
- [openbb_platform/core/tests/app/test_platform_router.py](openbb_platform/core/tests/app/test_platform_router.py)
- [openbb_platform/providers/bls/openbb_bls/utils/helpers.py](openbb_platform/providers/bls/openbb_bls/utils/helpers.py)

</details>



The **openbb-core** package forms the fundamental runtime engine and middleware layer of the OpenBB platform. It provides the core abstractions and implementations enabling command routing and execution, standardized data models, a modular provider framework, and configuration and credentials management. This package serves as the foundation that powers the OpenBB platform’s domain extensions, APIs, CLI, desktop app, and other consumption surfaces.

This page provides a high-level overview of the main components within the core runtime: routers, command execution pipeline, OBBject data container and models, provider abstractions, and settings & logging infrastructure. It also links to the detailed child pages that explore each area in depth.

---

## Core Runtime Overview

### Router Layer

At the heart of the core runtime is the **Router** abstraction that organizes commands into nested API groups and manages their exposure via REST and other routes. The `Router` class wraps FastAPI's `APIRouter` and supports:

- Declarative command registration via the `@command` decorator with input/output validation and OpenAPI metadata.
- Nested sub-routers to organize commands into hierarchical namespaces.
- Integration of extension-level metadata, including widget and MCP (Multi-Command Platform) configurations.
- Automatic schema generation with model examples, validation, response modeling, and exception mappings.

This core router system is extensible via the `RouterLoader` which builds routers dynamically from platform extensions. The REST API layer uses these routers to expose endpoints internally and externally.

```mermaid
flowchart TD
  Router["openbb_core.app.router.Router"]
  APIRouter["fastapi.APIRouter"]
  Command["@command decorator"]
  SubRouter["Sub-Routers"]

  Router --> APIRouter
  Router --> Command
  Router --> SubRouter
```

For details, see [Router & REST API Layer](#2.2).

Sources: `openbb_core/app/router.py:45-210`(), `openbb_core/api/router/commands.py:1-190`()

---

### Command Execution Pipeline

Commands registered in routers ultimately trigger the **command execution pipeline**, which manages parameter handling, context setup, command invocation, extension hooks, and chart output processing.

Key classes and concepts here include:

- `CommandRunner` and `StaticCommandRunner`: Manage running commands with orchestration for inputs, execution context, and extension callbacks.
- `ParametersBuilder`: Constructs comprehensive parameter dictionaries by merging positional and keyword arguments, handling validation and coercion.
- `ExecutionContext`: Holds runtime state such as the command map, user and system settings, and route metadata.
- Extension callbacks that allow injection of additional processing logic before and after commands.
- Charting hooks enabling unified handling of visual outputs attached to commands.

This pipeline abstracts command invocation complexity consistently across routers and interfaces.

```mermaid
classDiagram
  class ExecutionContext {
    +command_map: CommandMap
    +route: str
    +system_settings: SystemSettings
    +user_settings: UserSettings
    +api_route: APIRoute
  }
  class ParametersBuilder {
    +get_polished_parameter_list(func)
    +get_polished_func(func)
    +merge_args_and_kwargs(func, args, kwargs)
    +validate_kwargs(func, kwargs)
  }
  class CommandRunner
  class ExtensionLoader

  CommandRunner --> ParametersBuilder
  CommandRunner --> ExecutionContext
  CommandRunner --> ExtensionLoader
```

For full architecture and flow, see [Command Runner & Execution Pipeline](#2.1).

Sources: `openbb_core/app/command_runner.py:1-187`(), tests in `openbb_core/tests/app/test_command_runner.py`()

---

### OBBject Data Container and Standard Models

The core platform introduces the **OBBject** container, a structured class aggregating command results with:

- Data objects, typically Pydantic `BaseModel` instances that enforce schema and validation.
- Associated metadata and optional chart objects.
- Cached accessors and helper methods to facilitate safe data extraction and formatting.

The platform also defines a comprehensive set of **standard models** that describe common financial and economic data entities, such as yield curves, futures curves, and macroeconomic release tables. These models use Pydantic field metadata and computed properties for consistent semantic representation.

```mermaid
classDiagram
  class OBBject {
    +data: BaseModel
    +metadata: dict
    +chart: ChartData | None
    +get_accessor()
  }
  class BaseModel
  class StandardModel

  OBBject --> BaseModel : Contains
  OBBject --> StandardModel : Uses
```

This unified data container and model catalogue standardize data interchange and processing across the platform.

For full design and model listings, see [OBBject & Data Models](#2.3).

Sources: (see child page #2.3; standard models example in `provider/standard_models/yield_curve.py:1-74`)

---

### Provider Framework

The provider framework abstracts external data retrieval sources behind standardized interfaces. Core concepts include:

- **Provider**: Represents a data source (e.g., FRED, BLS, SEC) implementing a collection of fetchers.
- **Fetcher**: Encapsulates API or data-fetching logic for each model/entity.
- **QueryParams** and **Data**: Typed Pydantic models defining input parameters and result containers for fetchers.
- **RegistryMap**: Maintains dynamic, hierarchical mappings of available providers, their models, credentials, and associated metadata.

Providers support a modular design where standard query and data models are shared, but customized per-provider extensions are possible. This abstraction enables interchangeable data sources and extensibility at runtime.

```mermaid
flowchart TD
  RegistryMap["openbb_core.provider.registry_map.RegistryMap"]
  Provider["Provider Interface"]
  Fetcher["Fetcher"]
  QueryParams["QueryParams (input models)"]
  Data["Data (output models)"]

  RegistryMap --> Provider
  Provider --> Fetcher
  Fetcher --> QueryParams
  Fetcher --> Data
```

For implementation details, see [Provider Framework](#2.4).

Sources: `openbb_core/provider/registry_map.py:27-182`()

---

### Settings, Credentials & Logging

The core runtime manages configurations through layered settings models including:

- `UserSettings`, `SystemSettings`, and `Preferences` configuring environment, behavior, UI, and operational flags.
- Credential models managing secure storage and retrieval of API keys for providers.
- Authentication services integrated into the API layer for security.
- Logging infrastructure supporting multiple handlers, verbosity controls, and conditional behaviors.

These settings and services ensure a configurable, secure, and observable platform runtime.

For comprehensive coverage, see [Settings, Credentials & Logging](#2.6).

Sources: `openbb_core/app/model/system_settings.py:1-104`(), `openbb_core/app/model/preferences.py:1-36`(), system service `system_service.py:1-112`()

---

## Relationship Between Core Components

This diagram shows the conceptual architecture flow of the core platform components at runtime, connecting user input to data output via layered abstractions:

```mermaid
graph TD
  NL["Natural Language Space: User Queries & Commands"]
  RouterLayer["Router Layer (openbb_core.app.router.Router)"]
  ExecPipeline["Command Execution Pipeline (CommandRunner)"]
  ProviderFW["Provider Framework (RegistryMap, Providers, Fetchers)"]
  OBBjects["OBBject Data Container & Standard Models"]
  Settings["Settings, Credentials & Logging"]

  NL --> RouterLayer
  RouterLayer --> ExecPipeline
  ExecPipeline --> ProviderFW
  ProviderFW --> OBBjects
  ExecPipeline --> OBBjects
  ExecPipeline --> Settings
  RouterLayer --> Settings
```

This reflects:

1. User commands are parsed and routed by the **Router Layer**.
2. The **Command Execution Pipeline** constructs parameters, manages context, executes commands, and invokes extensions.
3. Data is fetched through the **Provider Framework**, abstracting multiple data sources.
4. All output is wrapped in **OBBjects** to maintain consistency.
5. **Settings and Logging** ensure proper configuration and observability throughout.

---

## Mapping Natural Language Commands to Code Entities

Connecting user-level command expressions to underlying code entities:

```mermaid
graph TB
  NL["User input: 'equity price', 'fred gdp', 'sec filings'"]
  CmdFunc["@command-decorated function"]
  Router["openbb_core.app.router.Router"]
  ExecCtx["CommandRunner/ExecutionContext"]
  Provider["Provider Interface: Fetcher / QueryParams / Data"]
  OBBject["OBBject (results container)"]

  NL --> CmdFunc
  CmdFunc --> Router
  Router --> ExecCtx
  ExecCtx --> Provider
  Provider --> OBBject
```

Explanation:

- Users issue textual domain commands.
- Commands correspond to `@command` decorators on Python functions within Routers.
- Routers structure and expose these commands via API routes.
- The execution context and command runner execute the decorated functions.
- Data fetched via providers is returned encapsulated within OBBject containers.

This layered mapping enables smooth translation from natural-language queries to strongly typed, validated, and well-structured data responses.

Sources: `openbb_core/app/router.py:45-210`(), `openbb_core/app/command_runner.py:1-187`(), `openbb_core/provider/registry_map.py:27-182`()

---

## Links to Child Pages

For comprehensive detail on each core component, please refer to the following child pages:

- **[Command Runner & Execution Pipeline](#2.1)**  
  Detailed coverage of `CommandRunner`, `StaticCommandRunner`, `ParametersBuilder`, `ExecutionContext`, extension callbacks, and charting hooks.

- **[Router & REST API Layer](#2.2)**  
  Deep dive into `Router` and FastAPI `APIRouter` construction, command wrapping, the `rest_api.py` app factory, exception handling, auth, and coverage endpoints.

- **[OBBject & Data Models](#2.3)**  
  Exploration of the `OBBject` container design, results/charts/metadata accessors, and the extensive catalogue of standard financial models.

- **[Provider Framework](#2.4)**  
  Explanation of provider and fetcher abstractions, query parameter and data models, the registry and registry map, and query execution helpers.

- **[Static Package Builder & Python Interface](#2.5)**  
  How the `obb` static Python package is built: `build.py`, `package_builder`, `reference.json`, linters, the container, and extension loading.

- **[Settings, Credentials & Logging](#2.6)**  
  Details on user/system/preferences settings, credential management, authentication services, logging handlers, and service setup.

---

This modular architecture enables the OpenBB platform to flexibly support diverse data domains, providers, and consumption surfaces while maintaining a consistent and extensible core runtime.

---

**Sources:**

- `openbb_core/app/router.py:45-210`  
- `openbb_core/api/router/commands.py:1-190`  
- `openbb_core/app/command_runner.py:1-187`  
- `openbb_core/provider/registry_map.py:27-182`  
- `openbb_core/app/model/system_settings.py:1-104`  
- `openbb_core/app/model/preferences.py:1-36`  
- `openbb_core/app/service/system_service.py:1-112`  
- `openbb_core/api/exception_handlers.py:18-135`  
- `openbb_core/api/app_loader.py:16-114`

---

# Page: Command Runner & Execution Pipeline

# Command Runner & Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/api/router/commands.py](openbb_platform/core/openbb_core/api/router/commands.py)
- [openbb_platform/core/openbb_core/app/command_runner.py](openbb_platform/core/openbb_core/app/command_runner.py)
- [openbb_platform/core/openbb_core/app/model/preferences.py](openbb_platform/core/openbb_core/app/model/preferences.py)
- [openbb_platform/core/openbb_core/app/model/system_settings.py](openbb_platform/core/openbb_core/app/model/system_settings.py)
- [openbb_platform/core/openbb_core/app/service/system_service.py](openbb_platform/core/openbb_core/app/service/system_service.py)
- [openbb_platform/core/openbb_core/app/static/utils/decorators.py](openbb_platform/core/openbb_core/app/static/utils/decorators.py)
- [openbb_platform/core/tests/app/test_command_runner.py](openbb_platform/core/tests/app/test_command_runner.py)
- [openbb_platform/extensions/tests/test_routers.py](openbb_platform/extensions/tests/test_routers.py)
- [openbb_platform/extensions/tests/utils/helpers.py](openbb_platform/extensions/tests/utils/helpers.py)
- [openbb_platform/extensions/tests/utils/router_testers.py](openbb_platform/extensions/tests/utils/router_testers.py)

</details>





This page documents the core implementation and data flow of the **Command Runner and Execution Pipeline** in the OpenBB Open Data Platform (ODP). It focuses on the central components responsible for command execution, parameter building, context management, extension callbacks, and charting integration within the `openbb-core` portion of the codebase. This critical pipeline transforms natural language user commands or API routes into executable function calls, manages their parameters, invokes the correct backend logic, and handles post-processing hooks like charting and extensions.

---

## 1. Overview

The Command Runner & Execution Pipeline is the foundation that executes routed commands within the system, supporting synchronous and asynchronous functions, parameter validation and merging, context injection, and result processing including output transformations and extensions.

Key classes and concepts involved:

- **`CommandRunner` / `StaticCommandRunner`** — Core classes responsible for invoking commands asynchronously or synchronously, integrating parameter building, context injection, validation, and extension callbacks.
- **`ParametersBuilder`** — Utility class to synthesize function parameters from various input formats (positional args, kwargs), clean signatures, and inject special context arguments.
- **`ExecutionContext`** — Context carrier object containing runtime metadata such as the `CommandMap`, API route, system and user settings, used to influence execution and extension behavior.
- **Extension callbacks** — Mechanism through which additional processors (extensions) can hook into command invocation lifecycle to modify input/output or side effects.
- **Charting hook** — Logic to detect a charting request from parameters and invoke chart-rendering capabilities embedded in the execution pipeline.

---

## 2. ExecutionContext

At the heart of each command invocation lies the **`ExecutionContext`** (defined in `openbb_platform/core/openbb_core/app/command_runner.py:36-59`), which encapsulates runtime configuration for a call:

- `command_map`: Registry of available commands mapped by route name.
- `route`: String path identifying the command route to invoke.
- `system_settings`: System-level configuration settings.
- `user_settings`: User-level configurable preferences.

The class uses a static lookup `_route_map` constructed from route metadata that references FastAPI routes (the API endpoints backing commands). The `api_route` property exposes the associated FastAPI `APIRoute` object for the current route to read additional API-specific metadata or validation flags.

```python
class ExecutionContext:
    _route_map = PathHandler.build_route_map()

    def __init__(self, command_map, route, system_settings, user_settings):
        self.command_map = command_map
        self.route = route
        self.system_settings = system_settings
        self.user_settings = user_settings

    @property
    def api_route(self):
        return self._route_map[self.route]  # type: ignore
```

This context is passed into the `CommandRunner` to give command invocations access to the current runtime environment and route metadata.

---

## 3. ParametersBuilder

The **`ParametersBuilder`** class (defined in `openbb_platform/core/openbb_core/app/command_runner.py:61-187`) is a collection of static and class methods to prepare the parameter dictionary that will be passed into the command function. It abstracts signature inspection, parameter merging from various sources, context injection, and validation.

### Key Responsibilities

- **Function Signature Parsing and Cleaning**

  - `get_polished_parameter_list(func)`  
    Returns a list of parameters from the function’s signature in order.

  - `get_polished_func(func)`  
    Returns a deepcopy of the input function with the special `__authenticated_user_settings` parameter removed from signature and annotations. This allows internal injection of this parameter without exposing it to clients.

- **Merging Parameter Inputs**

  - `merge_args_and_kwargs(func, args, kwargs)`  
    Merges positional arguments and keyword arguments into a single dictionary keyed by parameter names.  
    - Positional arguments are mapped by index to parameter names in order.  
    - Keyword arguments matching parameter names override positional values.  
    - Parameters with default values are filled in accordingly.  
    - Handles a special `kwargs` argument in declarative functions by merging extra unknown kwargs (except blacklist keys) into it.

- **Context Injection**

  - `update_command_context(func, kwargs, system_settings, user_settings)`  
    Detects if the function accepts a `cc: CommandContext` parameter, and then injects a `CommandContext` instance constructed with the current system and user settings into `kwargs`.

- **Validation and Warnings**

  - `validate_kwargs(func, kwargs)`  
    Uses Pydantic models and type introspection to coerce parameters in `kwargs` to the correct types defined by the function annotations.  
    Warns if extra unknown parameters are present that might be ignored downstream.

- **Helper Utilities**

  - `_warn_kwargs(extra_params, model)` emits matching OpenBBWarnings when unexpected extra parameters are passed.  
  - `_as_dict(obj)` converts dataclasses or dict-like objects safely into plain dicts for merging/validation.

### Example Workflow of Parameter Building

1. Examine the function signature and strip internal parameters.  
2. Combine positional and keyword arguments into a unified `kwargs` dictionary.  
3. Detect presence of special `cc: CommandContext` and inject the runtime context.  
4. Perform parameter validation and possibly coerce types as needed.

This approach enables flexible calls from various frontends (CLI, API, notebook) with consistent parameter handling.

---

## 4. CommandRunner & StaticCommandRunner

The **`CommandRunner`** is the main class orchestrating command invocation (fully defined throughout `openbb_platform/core/openbb_core/app/command_runner.py`). Its responsibilities include parameter preparation, function invocation, extension callback triggering, charting integration, and error/warning management.

### Core Features and Behavior

- **Initialization**

  The `CommandRunner` is instantiated with an `ExecutionContext`, providing access to the routing table and system/user context.

- **Command Invocation**

  - Uses `ParametersBuilder` to unify and validate parameters before calling the command function.
  - Supports both synchronous and asynchronous command functions. Coroutine detection enables awaited execution transparently.
  - For API endpoints or CLI commands, uses the route string to fetch the callable from the command map.

- **Extension Callbacks**

  - After the command is run, any registered extension callbacks (from the extension loader based on system settings) are executed on the command output.
  - Supports mutability flags: extensions can modify the output in-place or work immutably depending on system configuration.

- **Charting Integration**

  - If the `chart` parameter is present and `True` for routes supporting chart rendering, the command output is passed to the charting engine.
  - Charting is managed via `ChartingManager` dynamically resolved to the configured charting backend.

- **Error Handling**

  - Wraps user exceptions into `OpenBBError` where needed.
  - Emits warnings using the `OpenBBWarning` mechanism for minor issues like unknown parameters.

The **`StaticCommandRunner`** provides a simpler, synchronous variant without async support to facilitate static execution scenarios such as CLI or testing.

---

## 5. Charting Integration Hook

The system supports an additional **`chart: bool`** parameter added dynamically to commands that have charting implementations.

- The API router (`api/router/commands.py:61-161`) dynamically modifies function signatures to include a boolean `chart` argument for routes that have an associated charting function detected by `ChartingManager`.
- When `chart=True` is passed to a command, the pipeline invokes the charting backend to render a visual figure from the data.
- This design separates charting as an optional post-processing step that clients can opt into by setting the parameter, integrating chart rendering inside command execution flow.

---

## 6. Extension Callback Mechanism

Extensions can register **callbacks** that operate on command outputs to:

- Add cached accessors or enrich the returned `OBBject`.
- Perform side effects or mutate output if mutability is enabled.
- Facilitate reactive workflows triggered by data results.

The `CommandRunner` orchestrates these callbacks after execution and before final return. This extensibility model allows modular augmentation of core commands without modifying command source code.

---

## 7. Data Flow Diagram: Natural Language Command to Code Entities

```mermaid
flowchart TD
    UNC["User Natural Language Command (CLI/API/UI)"]
    RM["Router Matching - Map Command String to Route"]
    EXC["ExecutionContext"]
    CB["ParametersBuilder"]
    CR["CommandRunner / StaticCommandRunner"]
    CM["CommandMap - Function Lookup"]
    CF["Command Function"]
    EXT["Extension Callbacks"]
    CH["Charting Hook"]
    OUT["Command Output"]

    UNC --> RM
    RM --> EXC
    EXC --> CM
    CR --> CM
    CR --> CB
    CB --> CF
    CF --> CR
    CR --> EXT
    CR --> CH
    EXT --> OUT
    CH --> OUT
```

**Explanation:**

- User enters a natural language or API command.
- Router matches the command to a route and creates the `ExecutionContext`.
- CommandRunner uses the `CommandMap` to find the underlying function.
- `ParametersBuilder` prepares the full parameter dict.
- The command function is invoked.
- Result passes through extension callbacks and optionally the charting hook.
- Final output is returned to the caller.

Sources:  
`openbb_platform/core/openbb_core/app/command_runner.py:36-187`  
`openbb_platform/core/openbb_core/api/router/commands.py:45-161`  

---

## 8. Code Entity Space Diagram: Core Classes and Functions

```mermaid
classDiagram
    class ExecutionContext {
        - command_map: CommandMap
        - route: str
        - system_settings: SystemSettings
        - user_settings: UserSettings
        + api_route() APIRoute
    }

    class ParametersBuilder {
        + get_polished_parameter_list(func: Callable): list[Parameter]
        + get_polished_func(func: Callable): Callable
        + merge_args_and_kwargs(func: Callable, args: tuple, kwargs: dict): dict
        + update_command_context(func: Callable, kwargs: dict, system_settings: SystemSettings, user_settings: UserSettings): dict
        + validate_kwargs(func: Callable, kwargs: dict): dict
    }

    class CommandRunner {
        - context: ExecutionContext
        + run_command(func: Callable, args: tuple, kwargs: dict): Any
        + _run_extension_callbacks(result: Any): Any
        + _handle_charting(result: Any, chart: bool): Any
    }

    ExecutionContext <.. CommandRunner : uses
    CommandRunner ..> ParametersBuilder : uses
```

**Explanation:**

- `ExecutionContext` provides contextual data for the runner.
- `ParametersBuilder` transforms the function signature and inputs into ready-to-call dicts.
- `CommandRunner` performs the actual function invocation, enriches with extensions, and invokes charting when requested.

Sources:  
`openbb_platform/core/openbb_core/app/command_runner.py:36-187`  
`openbb_platform/core/openbb_core/api/router/commands.py:45-161`

---

## 9. Detailed Execution Pipeline Flow

1. **Command Lookup and Context Setup**  
   The system receives a command request routed by the API or CLI router, mapping the command string to a route path. An `ExecutionContext` is created encapsulating the `CommandMap`, route identifier, and settings.

2. **Parameters Preparation**  
   - The command function signature is inspected and "polished" to remove internal params like `__authenticated_user_settings`.  
   - Inputs from positional arguments and keyword parameters are merged via `ParametersBuilder`.  
   - The special `CommandContext` (`cc`) is injected into kwargs if the command expects it.  
   - The merged kwargs are validated and coerced to expected types.

3. **Command Invocation**  
   - The command function is called with the fully prepared kwargs.  
   - The runner supports asynchronous functions transparently.  
   - Execution is monitored to attach metadata like timestamps.

4. **Extension Callbacks Execution**  
   - All registered extension callbacks are run on the output.  
   - Mutable extensions can alter the result in-place when enabled.

5. **Charting Integration**  
   - For commands with charting capabilities and `chart=True`, chart rendering is triggered using the configured charting backend.  
   - The chart object or figure is attached or returned.

6. **Error and Warning Management**  
   - Errors are caught and re-raised as OpenBBError or warnings are emitted when parameters are mismatched.  
   - This ensures robustness in all consumption layers.

---

## 10. Parameters Augmentation in API Layer

The API router layer (`api/router/commands.py`) modifies function signatures dynamically when exposing commands via FastAPI, to support additional parameters and internal mechanisms:

- Injects a boolean `chart` parameter if the route corresponds to a charting function.
- Adds any custom HTTP headers specified in system settings as hidden parameters.
- Adds the internal `__authenticated_user_settings` argument with FastAPI Dependencies for authentication and user-scoped settings.
- Removes the `kwargs` parameter from the exposed signature while still allowing it internally.

This tailored signature construction allows controlled exposure of commands over the API with extended capabilities.

---

## 11. Summary Table of Key Classes and Functions

| Component              | Responsibility                                | Location (lines)      |
|------------------------|-----------------------------------------------|-----------------------|
| `ExecutionContext`      | Holds context info for command invocations    | `app/command_runner.py:36-59` |
| `ParametersBuilder`     | Builds/merges/validates function parameters   | `app/command_runner.py:61-187`|
| `CommandRunner`         | Executes commands, manages extensions & chart | `app/command_runner.py` (full) |
| `StaticCommandRunner`   | Synchronous variant of `CommandRunner`        | `app/command_runner.py` |
| Signature building in API router | Dynamically builds callable signatures with injected args | `api/router/commands.py:61-161` |
| Extension callbacks     | Post-execution hooks modifying outputs         | `app/command_runner.py` (callback methods) |

---

This detailed examination of the Command Runner and Execution Pipeline reveals the structured transformation from user-intent commands to executed backend logic with extensibility, validation, and charting capabilities tightly integrated to offer versatile consumption of OpenBB platform functions.

---

### Sources:

- `openbb_platform/core/openbb_core/app/command_runner.py:1-187`  
- `openbb_platform/core/openbb_core/api/router/commands.py:1-190`  
- `openbb_platform/core/tests/app/test_command_runner.py:1-210`

---

# Page: Router & REST API Layer

# Router & REST API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/api/app_loader.py](openbb_platform/core/openbb_core/api/app_loader.py)
- [openbb_platform/core/openbb_core/api/auth/user.py](openbb_platform/core/openbb_core/api/auth/user.py)
- [openbb_platform/core/openbb_core/api/exception_handlers.py](openbb_platform/core/openbb_core/api/exception_handlers.py)
- [openbb_platform/core/openbb_core/api/rest_api.py](openbb_platform/core/openbb_core/api/rest_api.py)
- [openbb_platform/core/openbb_core/api/router/coverage.py](openbb_platform/core/openbb_core/api/router/coverage.py)
- [openbb_platform/core/openbb_core/app/model/user_settings.py](openbb_platform/core/openbb_core/app/model/user_settings.py)
- [openbb_platform/core/openbb_core/app/router.py](openbb_platform/core/openbb_core/app/router.py)
- [openbb_platform/core/openbb_core/app/static/app_factory.py](openbb_platform/core/openbb_core/app/static/app_factory.py)
- [openbb_platform/core/openbb_core/app/static/coverage.py](openbb_platform/core/openbb_core/app/static/coverage.py)
- [openbb_platform/core/openbb_core/provider/registry_map.py](openbb_platform/core/openbb_core/provider/registry_map.py)
- [openbb_platform/core/openbb_core/provider/standard_models/fred_release_table.py](openbb_platform/core/openbb_core/provider/standard_models/fred_release_table.py)
- [openbb_platform/core/openbb_core/provider/standard_models/futures_curve.py](openbb_platform/core/openbb_core/provider/standard_models/futures_curve.py)
- [openbb_platform/core/openbb_core/provider/standard_models/yield_curve.py](openbb_platform/core/openbb_core/provider/standard_models/yield_curve.py)
- [openbb_platform/core/tests/api/test_auth/test_user_auth.py](openbb_platform/core/tests/api/test_auth/test_user_auth.py)
- [openbb_platform/core/tests/app/static/test_app_factory.py](openbb_platform/core/tests/app/static/test_app_factory.py)
- [openbb_platform/core/tests/app/static/test_coverage.py](openbb_platform/core/tests/app/static/test_coverage.py)
- [openbb_platform/core/tests/app/test_platform_router.py](openbb_platform/core/tests/app/test_platform_router.py)
- [openbb_platform/providers/bls/openbb_bls/utils/helpers.py](openbb_platform/providers/bls/openbb_bls/utils/helpers.py)

</details>



This section describes the Router and REST API layer of the OpenBB Platform core (openbb-core). It covers the construction and operation of the main routing class (`Router`), how API routes wrap commands, the REST API app factory in FastAPI (`rest_api.py`), exception handling, coverage endpoints, and authentication integration. This layer exposes the platform's command and data interfaces as a set of REST API endpoints, handles parameter validation, integrates middleware, and manages API lifecycle and authentication.

---

## 1. Router Class (`Router`)

### Overview

At the core of the routing layer is the `Router` class defined in `openbb_core/app/router.py`. This class wraps FastAPI's native `APIRouter`, adding OpenBB-specific enhancements designed for:

- Defining API routes with a decorator-based `@command` interface.
- Nesting sub-routers to form hierarchical API route structures.
- Supporting OpenBB data models such as `OBBject` as the standard command response container.
- Automatic signature inspection and OpenAPI metadata augmentation including examples, validation, and descriptions.
- Integration of OpenBB-specific features like deprecation warnings, widget configuration, and MCP (Multi-Command Pipeline) metadata.
- Dynamically setting response models and special handling for streaming responses (`OBBStream`).

### Key Properties and Structure

- **`self._api_router`**: The underlying FastAPI `APIRouter` used to register routes.
- **`self._routers`**: Dictionary mapping prefixes to nested subrouters (`Router` instances).
- **`prefix`**: The API path prefix for this router instance.
- **`description`**: Optional textual description of the router for OpenAPI tagging.

### Command Registration: The `command` Decorator

The `command` method serves as a decorator to register a command function as a REST API endpoint. Its implementation handles:

- Automatically generating OpenAPI operation IDs and path names based on the decorated function's name and signature.
- Filtering examples based on available providers.
- Deciding whether to validate the response model (`no_validate` flag).
- Injecting extra OpenAPI metadata such as widget and MCP config.
- Setting up standard response codes and error models (`OpenBBErrorResponse`).
- Detecting return type annotations subclassing `OBBStream` to disable response model enforcement and set streaming response content.
- Supporting custom deprecation warnings with summarized messages.
- Adding the fully constructed route to the internal FastAPI `APIRouter`.

The `command` decorator can be used with or without parameters, decorating synchronous or asynchronous functions that return an `OBBject` model.

### Including Subrouters

The router supports hierarchical composition by including other `Router` instances via the `include_router` method:

- Registers the child router's `APIRouter` under the specified prefix.
- Maintains a mapping of such nested routers for easy introspection.

### Standard Error Model

`OpenBBErrorResponse`, a Pydantic model defined in the same module, standardizes error output with `detail` (string message) and `error_kind` fields. This model is included in response definitions for 400, 500, and other HTTP error statuses.

### Diagram: Router & Command Decoration

```mermaid
flowchart TD
    NL["Natural Language: API Command Exposure"]
    Router["Router class\n(openbb_core/app/router.py)"]
    APIRouter["FastAPI APIRouter"]
    CommandFunc["Command Function (returns OBBject)"]
    DecoratedRoute["Decorated Route\nwith Metadata & Validation"]

    NL --> |"Calls @command decorator"| Router
    Router --> |"Wraps and registers"| DecoratedRoute
    DecoratedRoute --> |"Adds route to FastAPI"| APIRouter
    DecoratedRoute --> |"Uses command function's signature & return types"| CommandFunc
```

Sources: `openbb_core/app/router.py:1-209`()

---

## 2. REST API Application Factory (`rest_api.py`)

### Overview

The main REST API FastAPI app for OpenBB is constructed and configured in `openbb_core/api/rest_api.py`. This serves as the programmatic entry point for the HTTP API server.

### FastAPI Application Configuration

- Instantiates a FastAPI app with metadata from the `SystemService` (`system.api_settings`), including title, description, version, license, contact, servers, and terms of service.
- Uses custom Swagger UI configuration to collapse endpoint groups by default (`docExpansion: none`).
- Defines an async lifespan context manager that logs a startup banner displaying version and authentication status, helping visually confirm launch conditions.

### Routers Integration

- Conditional inclusion of routers depending on environment flags:
  - When in development mode (`Env().DEV_MODE`), includes the authentication router (`AuthService().router`), system router, coverage router, and command router.
  - In other modes, includes command and coverage routers as available.
- Router prefixes are obtained from system settings and applied consistently.
- Routers are attached with the help of `AppLoader.add_routers`.

### Middleware

- Adds CORS middleware with allowed origins, headers, and methods configured from system settings (`system.api_settings.cors`), to enable cross-site API access.

### OpenAPI Schema Customization

- Overrides the default FastAPI OpenAPI schema generation method to merge routes exposed by Flask extensions, ensuring a unified API doc view.
- Invokes `AppLoader.add_openapi_tags` to produce nested OpenAPI tags for extensions and router groups with descriptions.

### Exception Handling

- Utilizes `AppLoader.add_exception_handlers` to register custom exception handlers for validation, OpenBB-specific errors, empty responses, unauthorized access, and generic exceptions.

### Application Launch

- Provides a `__main__` block to run the app with Uvicorn, reading reload options and app module path from system Python settings.
- Enables hot reload by default unless explicitly disabled.

### Diagram: REST API App Factory Components

```mermaid
flowchart TD
    SystemService["SystemService (system settings)"]
    Env["Environment (Env)"]
    FastAPIApp["FastAPI app instance\n(openbb_core/api/rest_api.py)"]
    AppLoader["AppLoader\n(app_loader.py)"]
    RouterCommands["Command Router\n(router_commands)"]
    RouterCoverage["Coverage Router\n(router_coverage)"]
    RouterSystem["System Router\n(router_system)"]
    AuthRouter["Auth Router\n(AuthService().router)"]

    Env --> |"Read API_AUTH, DEV_MODE flags"| FastAPIApp
    SystemService --> |"Provide API metadata, prefix, CORS"| FastAPIApp
    AppLoader --> |"Add routers and exception handlers"| FastAPIApp
    FastAPIApp --> |"Includes"| RouterCommands
    FastAPIApp --> |"Includes"| RouterCoverage
    FastAPIApp --> |"Includes if DEV"| RouterSystem
    FastAPIApp --> |"Includes if DEV"| AuthRouter
```

Sources: `openbb_core/api/rest_api.py:1-131`()

---

## 3. Router Commands Wrapping and Loading

### Command Router

- The actual OpenBB command routes exposed via the REST API are encapsulated in the `router_commands` instance.
- This router is imported and added to the app in `rest_api.py`.
- Commands are loaded dynamically from OpenBB extensions and registered with the router using the `@Router.command` decorator, allowing automatic OpenAPI schema generation, parameter validation, and metadata enrichment.
- This modular pattern supports extension-based command grouping and independent router composition.

Sources: `openbb_core/api/router/commands.py` (imported in `rest_api.py:11`), `openbb_core/app/router.py`()

---

## 4. Exception Handling (`ExceptionHandlers`)

### Overview

The `ExceptionHandlers` class in `openbb_core/api/exception_handlers.py` provides centralized exception management for translating Python exceptions to HTTP JSON responses. It standardizes the error response format and HTTP status codes across the API.

### Supported Exception Types

- **Base Exception**: Catches all unhandled exceptions, logs them, and returns HTTP 500 with error details (unless debug mode is on, where the exception propagates).
- **ValidationError / ResponseValidationError**: Specialized handling for Pydantic validation errors on requests and responses, returning HTTP 422 and marking error locations precisely.
- **OpenBBError**: OpenBB-specific domain errors mapped to HTTP 400.
- **EmptyDataError**: Indicates no data found, returning HTTP 204 (No Content).
- **UnauthorizedError**: Maps to HTTP 502 Unauthorized responses.
- **Iterables of Errors and Missing Parameter Errors**: Provides specific handling for missing required parameters in inputs.

### Implementation Notes

- Uses async static methods compatible with FastAPI exception handlers.
- Errors are logged on the server side.
- Returns detailed JSON with a `"detail"` key for error information.
- Enhances validation error location for query parameters for improved client feedback.

### Diagram: Exception Handler Decision Flow

```mermaid
flowchart TD
    Request --> |"Raise exception"| ExceptionHandlers
    ExceptionHandlers --> |"ValidationError / ResponseValidationError"| ValidationHandler["validation()"]
    ExceptionHandlers --> |"OpenBBError"| OpenBBHandler["openbb()"]
    ExceptionHandlers --> |"EmptyDataError"| EmptyDataHandler["empty_data()"]
    ExceptionHandlers --> |"UnauthorizedError"| UnauthorizedHandler["unauthorized()"]
    ExceptionHandlers --> |"Fallback / Base Exception"| BaseExceptionHandler["exception()"]
    BaseExceptionHandler --> |"Returns JSONResponse with status (e.g. 500)"| Client
```

Sources: `openbb_core/api/exception_handlers.py:1-136`()

---

## 5. Coverage Endpoints and Data Introspection

### Coverage Class

- Defined in `openbb_core/app/static/coverage.py`, the `Coverage` class provides programmatic access to metadata about:

  - Available providers and their coverage.
  - Registered commands and their mapping to providers.
  - Command models and Pydantic schemas for data validation.
  - Static reference data loaded via `ReferenceLoader`.

- It includes methods like `command_schemas` to return detailed route schema mappings, optionally filtered by a provider.

### Integration in API

- The coverage endpoints are exposed through the `router_coverage` router, which is included in the main FastAPI app.
- These endpoints allow tools, clients, and UIs to introspect what commands, providers, and data schemas are available, aiding dynamic client generation and API documentation.

Sources: `openbb_core/app/static/coverage.py:1-62`(), `openbb_core/api/router/coverage.py` (imported in `rest_api.py:12`)

---

## 6. Authentication Integration

- Authentication routes and logic are encapsulated in `AuthService` (`openbb_core/app/service/auth_service.py`).
- The auth router (`AuthService().router`) is conditionally included in the FastAPI app only during development mode (`Env().DEV_MODE`), facilitating local testing and debugging.
- The presence and status of authentication enforcement is controlled by the environment flag `Env().API_AUTH`.
- Authentication integration is designed to be modular and extendable, allowing replacement or augmentation with other auth schemes if needed.

Sources: `openbb_core/api/rest_api.py:14-94` (imports and router injection)

---

## 7. Data Flow Summary

The following sequence diagram summarizes the flow from client request through the routing and REST API layer to command execution and response:

```mermaid
sequenceDiagram
    participant Client
    participant FastAPIApp
    participant Router
    participant CommandFunc
    participant ProviderInterface
    participant Response

    Client->>FastAPIApp: HTTP Request (e.g. GET /equity/price)
    FastAPIApp->>Router: Match route, call decorated CommandFunc
    Router->>CommandFunc: Invoke command function
    CommandFunc->>ProviderInterface: Fetch or compute data via providers
    ProviderInterface-->>CommandFunc: Return OBBject result
    CommandFunc-->>Router: Return OBBject (validated/model-checked)
    Router-->>FastAPIApp: Format JSON Response with data
    FastAPIApp-->>Client: HTTP Response with JSON data

    Note over Router,CommandFunc: Exceptions during execution are caught by ExceptionHandlers
    Note over Client,FastAPIApp: Middleware handles CORS, Authentication, Logging, etc.
```

Sources: `openbb_core/app/router.py`(), `openbb_core/api/rest_api.py`(), `openbb_core/api/exception_handlers.py`()

---

# Summary

The OpenBB Platform Router and REST API layer provides a robust and extensible mechanism to expose domain-specific commands as typed, validated, and documented REST API endpoints. The main `Router` class extends FastAPI's router with command registration, metadata handling, and nested routers. The REST API app factory configures the FastAPI app with detailed metadata, integrated middleware, lifecycle management, and routes for commands, coverage, system info, and authentication as appropriate. Exception handling via `ExceptionHandlers` ensures consistent API error responses. Introspection endpoints exposed via coverage routers provide clients with schema and coverage metadata. Authentication routes integrate seamlessly during development. Together, these compose the foundational layer for programmatic RESTful access to OpenBB functionalities.

---

# Table Summary of Key Code Entities

| Component                  | Code Entity                                 | Role                                                        |
|----------------------------|---------------------------------------------|-------------------------------------------------------------|
| API Router Wrapper          | `Router` (`openbb_core/app/router.py`)      | Manages command registration and router composition          |
| Command Decorator           | `Router.command`                            | Decorator to expose command functions as REST API endpoints |
| REST API Application       | `app` (`openbb_core/api/rest_api.py`)       | FastAPI app instance exposing OpenBB REST API               |
| Exception Handlers          | `ExceptionHandlers` (`exception_handlers.py`)| Centralized error response formatter and HTTP code mapping  |
| Coverage Metadata           | `Coverage` (`openbb_core/app/static/coverage.py`)| Provides introspection data for commands and providers       |
| Application Loader          | `AppLoader` (`openbb_core/api/app_loader.py`)| Adds routers, tags, and exception handlers to FastAPI app    |
| Authentication Router      | `AuthService().router`                      | API authentication endpoints and logic                       |

---

# References

- `openbb_core/app/router.py:1-209`()
- `openbb_core/api/rest_api.py:1-131`()
- `openbb_core/api/exception_handlers.py:1-136`()
- `openbb_core/app/static/coverage.py:1-62`()
- `openbb_core/api/app_loader.py:1-114`()
- `openbb_core/api/router/commands.py` (imported in rest_api.py)
- `openbb_core/api/router/coverage.py` (imported in rest_api.py)
- `openbb_core/app/service/auth_service.py` (imported in rest_api.py)

---

# Page: OBBject & Data Models

# 2.3 OBBject & Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/app/model/abstract/singleton.py](openbb_platform/core/openbb_core/app/model/abstract/singleton.py)
- [openbb_platform/core/openbb_core/app/model/metadata.py](openbb_platform/core/openbb_core/app/model/metadata.py)
- [openbb_platform/core/openbb_core/app/model/obbject.py](openbb_platform/core/openbb_core/app/model/obbject.py)
- [openbb_platform/core/openbb_core/provider/standard_models/balance_sheet.py](openbb_platform/core/openbb_core/provider/standard_models/balance_sheet.py)
- [openbb_platform/core/openbb_core/provider/standard_models/balance_sheet_growth.py](openbb_platform/core/openbb_core/provider/standard_models/balance_sheet_growth.py)
- [openbb_platform/core/openbb_core/provider/standard_models/cash_flow.py](openbb_platform/core/openbb_core/provider/standard_models/cash_flow.py)
- [openbb_platform/core/openbb_core/provider/standard_models/cash_flow_growth.py](openbb_platform/core/openbb_core/provider/standard_models/cash_flow_growth.py)
- [openbb_platform/core/openbb_core/provider/standard_models/equity_historical.py](openbb_platform/core/openbb_core/provider/standard_models/equity_historical.py)
- [openbb_platform/core/openbb_core/provider/standard_models/financial_ratios.py](openbb_platform/core/openbb_core/provider/standard_models/financial_ratios.py)
- [openbb_platform/core/openbb_core/provider/standard_models/income_statement.py](openbb_platform/core/openbb_core/provider/standard_models/income_statement.py)
- [openbb_platform/core/openbb_core/provider/standard_models/income_statement_growth.py](openbb_platform/core/openbb_core/provider/standard_models/income_statement_growth.py)
- [openbb_platform/core/openbb_core/provider/standard_models/key_metrics.py](openbb_platform/core/openbb_core/provider/standard_models/key_metrics.py)
- [openbb_platform/core/openbb_core/provider/standard_models/options_chains.py](openbb_platform/core/openbb_core/provider/standard_models/options_chains.py)
- [openbb_platform/core/openbb_core/provider/utils/options_chains_properties.py](openbb_platform/core/openbb_core/provider/utils/options_chains_properties.py)
- [openbb_platform/core/tests/app/model/test_metadata.py](openbb_platform/core/tests/app/model/test_metadata.py)
- [openbb_platform/core/tests/app/model/test_obbject.py](openbb_platform/core/tests/app/model/test_obbject.py)
- [openbb_platform/core/tests/provider/standard_models/test_options_chains.py](openbb_platform/core/tests/provider/standard_models/test_options_chains.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py)
- [openbb_platform/providers/deribit/openbb_deribit/models/options_chains.py](openbb_platform/providers/deribit/openbb_deribit/models/options_chains.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/options_chains.py](openbb_platform/providers/tmx/openbb_tmx/models/options_chains.py)

</details>



## Purpose and Scope

This section documents the OpenBB Core platform's fundamental data container, the `OBBject`, and its associated data models that represent various financial statements, curves, and structured financial data types. The `OBBject` serves as a versatile container encapsulating results, charts, warnings, metadata, and accessors for consistent data handling and display. Additionally, this page details the `standard_models` catalogue — a comprehensive suite of Pydantic-based domain models defining query parameters and structured financial data. 

This page is a leaf in the documentation hierarchy and dives into full technical details covering implementations, data flow, key classes and functions, with illustrative Mermaid diagrams bridging conceptual and code entity spaces.

---

## 1. OBBject Container

### Overview

The `OBBject` is the central container used across OpenBB to package execution results produced by commands or API calls. It is a generic, typed class designed to hold:

- Serializable `results` of arbitrary type.
- Metadata about the data `provider`.
- A list of `warnings` flagged during data fetch or processing.
- An associated visual `chart` object.
- Arbitrary extra metadata.

This model supports standardized accessors for domain-specific data handling and facilitates seamless conversion to tabular formats like Pandas DataFrames.

### Implementation Details

- Implemented in [`openbb_platform/core/openbb_core/app/model/obbject.py:34-216`]() as the `OBBject` class.
- Inherits from `Tagged` and uses Python Generics to support typed `results`.
- Fields:
  - `results: Optional[T]`: Core data payload holding results (e.g., financial records).
  - `provider: Optional[str]`: Name of the data provider.
  - `warnings: Optional[List[Warning_]]`: List of warnings generated during processing.
  - `chart: Optional[Chart]`: Visual chart object related to the results.
  - `extra: Dict[str, Any]`: Dictionary for any additional metadata.
- Private attributes are used internally for routing and parameter tracking during command execution.

### Data Flow and Usage

- Providers or compute functions populate the `results` field.
- The `OBBject` exposes `to_dataframe()` (and alias `to_df()`) for converting complex nested or typed results into Pandas DataFrames.
- This conversion supports multiple input formats: Pydantic models, lists of dicts or models, dicts of dicts or lists, lists of primitives, etc.
- The `chart` field integrates with the charting extension and may store Plotly figures or equivalent chart representations.
- `warnings` provide tracking for non-critical anomalies or informational alerts.

### Key Methods

- `to_dataframe(index=None, sort_by=None, ascending=None) -> DataFrame`:
  Converts the encapsulated results into a Pandas DataFrame, supporting various input data patterns with robust fallbacks and nested handling.
- `to_df()` is a convenient alias to `to_dataframe()`.
- Custom `__repr__()` limiting output length per line for concise display.

---

### Diagram: Technical Class Diagram of OBBject

```mermaid
classDiagram
    class OBBject~T~ {
        <<Generic>>
        +T? results
        +str? provider
        +List~Warning_~? warnings
        +Chart? chart
        +Dict~str,Any~ extra
        -str? _route
        -Dict~str,Any~ _standard_params
        -Dict~str,Any~ _extra_params
        +to_dataframe(index=None, sort_by=None, ascending=None): DataFrame
        +to_df(index=None, sort_by=None, ascending=None): DataFrame
        +__repr__(): str
    }
    class Chart {
        <<Model>>
        ...
    }
    class Warning_ {
        ...
    }
    OBBject --|> Tagged
    OBBject --> Chart : contains
    OBBject --> Warning_ : contains many
```

Sources: [`openbb_platform/core/openbb_core/app/model/obbject.py:34-216`]()  

---

## 2. Results, Charts & Metadata Accessors

### Accessor Mechanism on OBBject

- The `OBBject` class has a class variable `accessors: set[str]` which enumerates the accessor methods available.
- Accessors provide domain-specific property access or computed views on the encapsulated `results`.
- Accessors improve modularity by allowing specialized, encapsulated data retrieval functionality.
- The `chart` field is a specialized accessor holding visualization results, implemented via a `Chart` object imported from the charts module.

### Chart Integration

- Charts are typically constructed as `Chart` instances and stored inside the `OBBject.chart` attribute.
- Chart extensions such as `openbb_charting` supply helper functions to generate charts from data.
- Chart helpers (e.g., z-score standardization, returns calculation, shared axis determinations) ease development of consistent visualizations.

Sources:  
- [`openbb_platform/core/openbb_core/app/model/obbject.py:34-216`]()  
- [`openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py:1-118`]()  

---

## 3. Standard Data Models Catalogue

The OpenBB platform defines a rich catalogue of typed domain models under **standard_models** in the provider framework. These models are implemented as Pydantic classes defining:

- **QueryParams subclasses**: Define typed query arguments with validation and preprocessing. E.g., symbols uppercased.
- **Data subclasses**: Define structured results with detailed financial fields backed by explicit types such as dates, floats, optional annotations, and descriptions.

This standardization enables provider-agnostic data querying and uniform downstream consumption.

---

### Key Standard Model Examples

| Standard Model              | QueryParams Class                 | Data Class                 | Description                                 | Location                                   |
|----------------------------|---------------------------------|----------------------------|---------------------------------------------|--------------------------------------------|
| Revenue by Geographic       | `RevenueGeographicQueryParams`  | `RevenueGeographicData`    | Revenue broken down by geographic regions   | [`revenue_geographic.py:12-45`]()          |
| Revenue by Business Line    | `RevenueBusinessLineQueryParams`| `RevenueBusinessLineData`  | Revenue broken down by business line         | [`revenue_business_line.py:12-45`]()       |
| Cash Flow Statement        | `CashFlowStatementQueryParams`  | `CashFlowStatementData`    | Structured cash flow data                     | [`cash_flow.py:12-37`]()                    |
| Balance Sheet              | `BalanceSheetQueryParams`        | `BalanceSheetData`         | Company balance sheet data                    | [`balance_sheet.py:14-39`]()                |
| Income Statement           | `IncomeStatementQueryParams`     | `IncomeStatementData`      | Company income statement data                 | [`income_statement.py:14-39`]()             |
| Key Metrics                | `KeyMetricsQueryParams`           | `KeyMetricsData`           | Key financial metrics                         | [`key_metrics.py:15-47`]()                   |
| Financial Ratios           | `FinancialRatiosQueryParams`      | `FinancialRatiosData`      | Standard financial ratios                      | [`financial_ratios.py:15-43`]()             |
| Equity Historical Prices   | `EquityHistoricalQueryParams`     | `EquityHistoricalData`     | Daily OHLC equity price data                   | [`equity_historical.py:18-62`]()            |
| Options Chains             | `OptionsChainsQueryParams`        | `OptionsChainsData`        | Options chains with greeks, volume, open int.| [`options_chains.py:26-152`]()               |

---

### Typical Fields and Patterns

- QueryParams classes usually define a `symbol` as uppercase string with validators.
- Data models contain annotated fields for date ranges like `period_ending`, `fiscal_period`, `fiscal_year`.
- Currency fields often have JSON schema extra metadata for units.
- Optional fields default to None or empty lists.
- Financial calculations and derived properties may be implemented on the `Data` subclasses (e.g., see `OptionsChainsProperties`).

---

### Example: Options Chains Standard Model

- `OptionsChainsQueryParams` defines validated query parameters including an uppercased symbol.
- `OptionsChainsData` models the option chain with lists of various fields including strike prices, expiry dates, open interest, implied vol, etc.
- Additional computed properties exist (e.g., `dataframe`, `expirations`, `strikes`, check for presence of vol/greeks).
- This model supports complex portfolio analyses and option strategies.

Sources:  
- [`openbb_platform/core/openbb_core/provider/standard_models/options_chains.py:26-152`]()  
- [`openbb_platform/core/openbb_core/provider/utils/options_chains_properties.py:20-179`]()  

---

### Diagram: Mapping Natural Language Financial Concepts to Code Entities

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        NL_FinancialStatements["Financial Statements"]
        NL_RevenueBreakdown["Revenue Breakdown"]
        NL_CashFlow["Cash Flow Statement"]
        NL_BalanceSheet["Balance Sheet"]
        NL_IncomeStatement["Income Statement"]
        NL_KeyMetrics["Key Metrics"]
        NL_FinancialRatios["Financial Ratios"]
        NL_EquityPrices["Equity Historical Prices"]
    end
    
    subgraph "Code Entity Space"
        RevenueGeoQP["RevenueGeographicQueryParams"]
        RevenueGeoData["RevenueGeographicData"]
        RevenueBusQP["RevenueBusinessLineQueryParams"]
        RevenueBusData["RevenueBusinessLineData"]
        CashFlowQP["CashFlowStatementQueryParams"]
        CashFlowData["CashFlowStatementData"]
        BalanceSheetQP["BalanceSheetQueryParams"]
        BalanceSheetData["BalanceSheetData"]
        IncomeStmtQP["IncomeStatementQueryParams"]
        IncomeStmtData["IncomeStatementData"]
        KeyMetricsQP["KeyMetricsQueryParams"]
        KeyMetricsData["KeyMetricsData"]
        FinRatiosQP["FinancialRatiosQueryParams"]
        FinRatiosData["FinancialRatiosData"]
        EquityHistQP["EquityHistoricalQueryParams"]
        EquityHistData["EquityHistoricalData"]
    end
    
    NL_RevenueBreakdown --> RevenueGeoQP
    NL_RevenueBreakdown --> RevenueGeoData
    NL_RevenueBreakdown --> RevenueBusQP
    NL_RevenueBreakdown --> RevenueBusData
    
    NL_CashFlow --> CashFlowQP
    NL_CashFlow --> CashFlowData
    
    NL_BalanceSheet --> BalanceSheetQP
    NL_BalanceSheet --> BalanceSheetData
    
    NL_IncomeStatement --> IncomeStmtQP
    NL_IncomeStatement --> IncomeStmtData
    
    NL_KeyMetrics --> KeyMetricsQP
    NL_KeyMetrics --> KeyMetricsData
    
    NL_FinancialRatios --> FinRatiosQP
    NL_FinancialRatios --> FinRatiosData
    
    NL_EquityPrices --> EquityHistQP
    NL_EquityPrices --> EquityHistData
```

Sources:  
- [`openbb_platform/core/openbb_core/provider/standard_models/revenue_geographic.py:12-45`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/revenue_business_line.py:12-45`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/cash_flow.py:12-37`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/balance_sheet.py:14-39`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/income_statement.py:14-39`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/key_metrics.py:15-47`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/financial_ratios.py:15-43`]()  
- [`openbb_platform/core/openbb_core/provider/standard_models/equity_historical.py:18-62`]()  

---

## 4. Data Conversion & Utilities

- Conversion of `OBBject.results` to DataFrame occurs in `OBBject.to_dataframe()`.
- The method supports heterogeneous input types:
  - `BaseModel` instances or lists thereof.
  - Dictionaries with list or dict values.
  - Lists of dictionaries, lists, primitives (str, int, float).
  - Nested dictionaries representing multiple named dataframes.
- Extensive attempts are made to convert or flatten data into a readable `pandas.DataFrame`.
- If conversion fails or `results` is empty, `OpenBBError` is raised.
- Utility functions supporting this include `basemodel_to_df`.

This robust conversion mechanism enables users to easily manipulate and visualize data returned by providers in a DataFrame format.

Sources: [`openbb_platform/core/openbb_core/app/model/obbject.py:79-216`]()  

---

## 5. Accessor & Charting Extensions Integration

- Accessors on `OBBject` support exposing computed views or metadata attached to the results.
- The chart extension `openbb_charting` provides a dispatch system for creating visual charts from data.
- Helpers such as `z_score_standardization`, `calculate_returns`, and `should_share_axis` help normalize and analyze series data for charting.
- Charting functions are dynamically discoverable via introspection on view classes.
- Chart objects integrate with `OBBject.chart` to store figure data alongside the results, facilitating rendering in CLI, API, or GUI clients.

Sources: [`openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py:1-118`]()  

---

## 6. Summary Diagram: From Natural Language Query to OBBject and Chart

```mermaid
flowchart LR
    User["User command / query"]
    QueryParams["Standard QueryParams (Pydantic)"]
    ProviderFetch["Provider Fetcher Function"]
    AnnotatedResult["AnnotatedResult (optional)"]
    OBBjectInstance["OBBject[T] Instance"]
    ResultsData["Results: List[Data] or Model"]
    ChartObject["Chart Object (optional)"]
    DataFrameView["to_dataframe() -> DataFrame"]
    CLI_or_API["CLI / API output or GUI consumption"]

    User --> QueryParams
    QueryParams --> ProviderFetch
    ProviderFetch --> AnnotatedResult
    AnnotatedResult --> OBBjectInstance
    OBBjectInstance --> ResultsData
    OBBjectInstance --> ChartObject
    OBBjectInstance --> DataFrameView
    DataFrameView --> CLI_or_API
    ChartObject --> CLI_or_API
```

This diagram illustrates the overall data flow: A user issues a structured query using `QueryParams`. The provider fetcher collects data and optionally annotates it. The results are wrapped inside an `OBBject` which contains typed results and optionally a chart. The `OBBject` converts to a DataFrame for tabular output or uses its chart object for visual display in various client surfaces.

Sources: Synthesized from `obbject.py`, standard_models, and charting helpers.

---

# References

- `openbb_platform/core/openbb_core/app/model/obbject.py:34-216`
- `openbb_platform/core/openbb_core/provider/standard_models/revenue_geographic.py:12-45`
- `openbb_platform/core/openbb_core/provider/standard_models/revenue_business_line.py:12-45`
- `openbb_platform/core/openbb_core/provider/standard_models/cash_flow.py:12-37`
- `openbb_platform/core/openbb_core/provider/standard_models/balance_sheet.py:14-39`
- `openbb_platform/core/openbb_core/provider/standard_models/income_statement.py:14-39`
- `openbb_platform/core/openbb_core/provider/standard_models/key_metrics.py:15-47`
- `openbb_platform/core/openbb_core/provider/standard_models/financial_ratios.py:15-43`
- `openbb_platform/core/openbb_core/provider/standard_models/equity_historical.py:18-62`
- `openbb_platform/core/openbb_core/provider/standard_models/options_chains.py:26-152`
- `openbb_platform/core/openbb_core/provider/utils/options_chains_properties.py:20-179`
- `openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py:1-118`

---

This concludes the detailed technical documentation of the `OBBject` container and associated financial data models within the OpenBB core platform.

---

# Page: Provider Framework

# Provider Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb/package/__init__.py](openbb_platform/core/openbb/package/__init__.py)
- [openbb_platform/core/openbb_core/app/provider_interface.py](openbb_platform/core/openbb_core/app/provider_interface.py)
- [openbb_platform/core/openbb_core/app/query.py](openbb_platform/core/openbb_core/app/query.py)
- [openbb_platform/core/openbb_core/app/service/user_service.py](openbb_platform/core/openbb_core/app/service/user_service.py)
- [openbb_platform/core/openbb_core/app/static/utils/filters.py](openbb_platform/core/openbb_core/app/static/utils/filters.py)
- [openbb_platform/core/openbb_core/provider/abstract/annotated_result.py](openbb_platform/core/openbb_core/provider/abstract/annotated_result.py)
- [openbb_platform/core/openbb_core/provider/abstract/fetcher.py](openbb_platform/core/openbb_core/provider/abstract/fetcher.py)
- [openbb_platform/core/openbb_core/provider/query_executor.py](openbb_platform/core/openbb_core/provider/query_executor.py)
- [openbb_platform/core/openbb_core/provider/utils/country_data.json](openbb_platform/core/openbb_core/provider/utils/country_data.json)
- [openbb_platform/core/openbb_core/provider/utils/country_utils.py](openbb_platform/core/openbb_core/provider/utils/country_utils.py)
- [openbb_platform/core/openbb_core/provider/utils/errors.py](openbb_platform/core/openbb_core/provider/utils/errors.py)
- [openbb_platform/core/openbb_core/provider/utils/exchange_data.json](openbb_platform/core/openbb_core/provider/utils/exchange_data.json)
- [openbb_platform/core/openbb_core/provider/utils/exchange_utils.py](openbb_platform/core/openbb_core/provider/utils/exchange_utils.py)
- [openbb_platform/core/openbb_core/provider/utils/helpers.py](openbb_platform/core/openbb_core/provider/utils/helpers.py)
- [openbb_platform/core/openbb_core/provider/utils/update_country_data.py](openbb_platform/core/openbb_core/provider/utils/update_country_data.py)
- [openbb_platform/core/openbb_core/provider/utils/update_exchange_data.py](openbb_platform/core/openbb_core/provider/utils/update_exchange_data.py)
- [openbb_platform/core/tests/app/service/test_system_service.py](openbb_platform/core/tests/app/service/test_system_service.py)
- [openbb_platform/core/tests/app/service/test_user_service.py](openbb_platform/core/tests/app/service/test_user_service.py)
- [openbb_platform/core/tests/app/static/test_filters.py](openbb_platform/core/tests/app/static/test_filters.py)
- [openbb_platform/core/tests/app/test_provider_interface.py](openbb_platform/core/tests/app/test_provider_interface.py)
- [openbb_platform/core/tests/app/test_query.py](openbb_platform/core/tests/app/test_query.py)
- [openbb_platform/core/tests/provider/abstract/test_fetcher.py](openbb_platform/core/tests/provider/abstract/test_fetcher.py)
- [openbb_platform/core/tests/provider/test_query_executor.py](openbb_platform/core/tests/provider/test_query_executor.py)
- [openbb_platform/core/tests/provider/utils/test_country_utils.py](openbb_platform/core/tests/provider/utils/test_country_utils.py)
- [openbb_platform/core/tests/provider/utils/test_errors.py](openbb_platform/core/tests/provider/utils/test_errors.py)
- [openbb_platform/core/tests/provider/utils/test_exchange_utils.py](openbb_platform/core/tests/provider/utils/test_exchange_utils.py)
- [openbb_platform/core/tests/provider/utils/test_helpers.py](openbb_platform/core/tests/provider/utils/test_helpers.py)
- [openbb_platform/obbject_extensions/charting/README.md](openbb_platform/obbject_extensions/charting/README.md)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/dummy_backend.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/dummy_backend.py)
- [openbb_platform/obbject_extensions/charting/tests/test_charting.py](openbb_platform/obbject_extensions/charting/tests/test_charting.py)

</details>





This chapter "Provider Framework" (section 2.4) covers the key implementations, abstractions, and components that enable the OpenBB platform to fetch, transform, and deliver data transparently from various data providers. It explains the provider/fetcher abstractions, parameter and data modeling, provider registry and mapping, the provider interface singleton, the query executor, and helper utility functions along with their data flow and interactions within the core runtime.

---

## Purpose and Scope

The Provider Framework acts as the bridge between domain-agnostic command/query requests and concrete data sources (providers). It standardizes the construction, validation, and execution of queries, manages dynamic provider registrations, enforces credentials, and streamlines asynchronous data extraction and transformation via fetchers. This framework is vital for extensibility, maintainability, and multi-provider support of the OpenBB Open Data Platform (ODP).

---

## Key Concepts and Components

- **Provider**: Represents a data source with named fetchers that implement retrieval for particular data models.
- **Fetcher**: An abstraction defining a lifecycle for queries: transform query parameters, extract raw data (sync or async), transform data into typed form, optionally stream output.
- **QueryParams / Data**: Typed inputs and outputs modeling parameters and data rows.
- **Registry & RegistryMap**: Collections holding provider & model metadata, fetcher mappings, credentials, etc.
- **ProviderInterface**: A singleton facade that aggregates registry info, caches param/data model classes, provides type information, and creates QueryExecutors.
- **QueryExecutor**: Core class that selects providers and fetchers, checks credentials, and executes fetches.
- **Helpers**: Utilities for provider tasks like validation, session construction, and country-code normalization.

---

# 1. Provider and Fetcher Abstractions

## Fetcher Abstract Base Class

The provider framework defines an abstract generic `Fetcher[Q, R]` class parameterized by QueryParams `Q` and Result type `R`.

- **Transform Query**: Static method `transform_query` converts a generic dict of parameters into a validated QueryParams instance (`Q`).
- **Extract Data**: Synchronous or asynchronous (`aextract_data`) methods retrieve raw data from the provider API.
- **Transform Data**: The raw data is converted into the expected output type (`R`) through `transform_data`.
- **Streaming Support**: `stream_data` allows for streaming asynchronous yield of data items.

The `Fetcher` class enforces implementation of either `extract_data` or `aextract_data`. If the async version is implemented, it automatically overrides the sync version as the default extract method on the subclass.

Fetcher subclasses expose class properties:
- `query_params_type`: Type of the query params model.
- `return_type`: Expected output type.
- `data_type`: Underlying data type (row).

The `fetch_data` coroutine orchestrates query transformation, data extraction, and transformation or streaming.

```mermaid
flowchart TD
  A[Input: params dict] --> B[transform_query(params) -> Q]
  B --> C[extract_data(query Q, creds) (async or sync)]
  C --> D{is_streaming?}
  D -->|yes| E[stream_data(query Q, data)]
  D -->|no| F[transform_data(query Q, data)]
  E & F --> G[Return typed data (R)]
```

**Source:** `openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-180`()

---

## Provider Class and Registry

Providers encapsulate all fetchers supporting named data models. The `Registry` holds a map from provider names to `Provider` instances, each mapping model names to `Fetcher` classes.

The `Registry` is dynamically loaded from extensions, allowing hot plugging of new providers and models. The registry also holds credential requirements for each provider.

---

# 2. Query Parameters and Data Models

Query parameters (`StandardParams` and `ExtraParams`) and data models (`StandardData` and `ExtraData`) are defined as dataclasses and Pydantic `BaseModel`s.

- `StandardParams` capture common query inputs across models/providers.
- `ExtraParams` handle provider-specific or optional parameters.
- Data models define strongly typed schemas for returned data.

These classes are dynamically generated and merged in the `ProviderInterface` singleton based on the contents of the provider registry and their declared parameter schemas.

Some parameter fields carry FastAPI dependencies (e.g., `Query`, `Body`) for validation in the REST API layer.

---

# 3. ProviderInterface Singleton

`ProviderInterface` is the centralized singleton that:

- Loads and caches the `RegistryMap` from all providers.
- Keeps the master mappings of all providers, models, params, and return schemas.
- Dynamically synthesizes dataclass types for:
  - Model-to-provider choices (`model_providers_map`)
  - Param classes per model (`params`)
  - Data schemas per model (`data`)
  - Return schemas merged from `StandardData` and `ExtraData`

- Provides properties for:
  - Available providers list
  - Credentials required by providers
  - Models supported
  - Return annotations for output typing
  - Provider choice literal dataclasses for type safety

- Factory method `create_executor()` returns a `QueryExecutor` wired to the loaded registry.

This class acts as a bridge from human/command parameters to validated, typed query and data objects recognized by the fetchers and the query executor.

### ProviderInterface Data Flow and Structure

```mermaid
classDiagram
    class ProviderInterface {
        +map: MapType
        +credentials: dict[str, list[str]]
        +model_providers: dict[str, ProviderChoices]
        +params: dict[str, dict[str, StandardParams | ExtraParams]]
        +data: dict[str, dict[str, StandardData | ExtraData]]
        +return_schema: dict[str, Type[BaseModel]]
        +available_providers: list[str]
        +models: list[str]
        +create_executor() QueryExecutor
    }
    ProviderInterface o-- RegistryMap : "loads and holds"
    ProviderInterface ..> QueryExecutor : "creates"
    Note right of ProviderInterface : Converts registry into typed metadata\nand param/data dataclasses.
```

**Source:** `openbb_platform/core/openbb_core/app/provider_interface.py:71-173`()

---

# 4. Query Executor

The `QueryExecutor` class is responsible for the runtime execution of a query by:

1. Resolving the provider by name from the registry.
2. Retrieving the appropriate fetcher class for the requested model.
3. Validating and filtering credentials based on provider requirements.
4. Invoking the fetcher's `fetch_data` method asynchronously with parameters and filtered credentials.
5. Returning the result asynchronously.

The QueryExecutor provides detailed error handling for missing providers, fetchers, or credentials.

This class is typically created and invoked by the `ProviderInterface` or higher execution layers such as the command execution pipeline or REST API.

```mermaid
sequenceDiagram
    participant QExec as QueryExecutor
    participant Reg as Registry
    participant Prov as Provider
    participant Fetch as Fetcher
    participant Creds as Credentials
    
    QExec->>Reg: get_provider(provider_name)
    Reg-->>QExec: Provider instance
    QExec->>Prov: get_fetcher(model_name)
    Prov-->>QExec: Fetcher class
    QExec->>Creds: filter_credentials(credentials, provider, require_credentials)
    Creds-->>QExec: filtered credentials dict
    QExec->>Fetch: fetch_data(params, filtered_credentials)
    Fetch-->>QExec: async data result
    QExec-->>Caller: return data result
```

**Source:** `openbb_platform/core/openbb_core/provider/query_executor.py:13-99`()

---

# 5. Query Class and Input Filtering

The `Query` class encapsulates an executed query within the OpenBB core runtime.

- Initialized by passing a `CommandContext`, `ProviderChoices` dataclass, and instances of `StandardParams` and `ExtraParams`.
- Handles filtering of extra parameters based on provider support and warns if unsupported parameters are included.
- Uses the `ProviderInterface` to obtain a `QueryExecutor`.
- Calls the executor's `execute` method with combined parameters, credentials, and user preferences asynchronously.

Input filtering is vital to enforce provider-specific parameter constraints dynamically based on available metadata from `ProviderInterface.params`.

---

## Input Filtering Logic Example

```mermaid
flowchart TD
  A[ExtraParams instance] --> B[Convert to dict]
  B --> C[For each field in ExtraParams]
  C --> D{Does provider support this parameter?}
  D -->|Yes| E[Include in filtered dict]
  D -->|No| F[Emit warning, exclude parameter]
  E & F --> G[Return filtered dict]
```

**Source:** `openbb_platform/core/openbb_core/app/query.py:17-86`  
**Related:** `openbb_platform/core/openbb_core/app/static/utils/filters.py:9-92`()

---

# 6. Helper Utilities

The provider framework includes helper utility modules to aid common tasks like:

- **Validation and Suggestions:** The `check_item` function validates if an input string matches allowed values and offers closest matches if not.
- **Querystring Construction:** Convert dict parameters into HTTP GET query strings excluding certain keys.
- **HTTP Sessions:** Factory method to create HTTP request sessions honoring user/system proxy and cert settings.
- **Country Input Normalization:** A `Country` type normalizes user-readable country inputs (alpha-2, alpha-3 codes, names, snake_case) to a canonical alpha-2 code backed by ISO 3166 data, supporting membership group checks (G7, G20, EU, NATO, OECD, OPEC, BRICS).

---

## Country Utility Details

The `Country` class acts like a `str` (alpha-2 code) but exposes properties including:

- `alpha_3`: Alpha-3 country code
- `name`: Official country name
- `numeric`: Numeric country code
- `groups`: List of membership groups
- `is_member_of(group: str) -> bool`: Check group membership (case insensitive)

Extensive lookup tables allow resolving multiple input forms (e.g., "united_states", "USA", "us"). This standardization simplifies provider query parameter consistency when countries are involved.

```mermaid
classDiagram
class Country {
  +alpha_2: str
  +alpha_3: str
  +name: str
  +numeric: str
  +groups: list[str]
  +is_member_of(group:str) bool
}
Country ..> "country_data.json" : "loads from"
Country --> "CountryParam" : "alias"
```

**Sources:**  
- `openbb_platform/core/openbb_core/provider/utils/helpers.py:1-145`  
- `openbb_platform/core/openbb_core/provider/utils/country_utils.py:1-216`  
- `openbb_platform/core/openbb_core/provider/utils/country_data.json`  

---

# 7. Summary Diagram Bridging Command Input to Data Fetch

```mermaid
flowchart TD
    NL[("Natural Language Input")] --> Cmd[("Command Handler / CLI / API Layer")]
    Cmd --> Q[("Query Instance\n(StandardParams + ExtraParams + ProviderChoices)")]
    Q --> PI[("ProviderInterface Singleton")]
    PI --> QE[("QueryExecutor")]
    QE --> Prov[("Provider instance (from Registry)")]
    Prov --> Fetch[("Fetcher class for Model")]
    Q --> ExecQ[("Execute with filtered params & creds")]
    ExecQ --> QE
    Fetch -->|fetch_data(params, creds)| Data[("Raw Response Data")]
    Data -->|transform_data or stream_data| Typed[("Typed Result Data")]
    Typed -->|return| Cmd

    subgraph Code entities
        Cmd
        Q
        PI
        QE
        Prov
        Fetch
    end

    subgraph Natural Language Space
        NL
        Data
        Typed
    end
```

This diagram shows the flow from natural language or interactive input (e.g., a CLI command for "equity historical prices") through command handling, parameter aggregation, provider interface lookup, fetcher invocation, data extraction, transformation, and the eventual returning of typed results.

---

# 8. Registry and RegistryMap Relationship

The `ProviderInterface` uses a `RegistryMap` abstraction that holds:

- A full mapping of combined standard and extra parameter definitions for all providers/models
- Original models grouped by their respective providers
- Credentials required on a per-provider basis
- The list of available providers and models for validation and metadata purposes

The registry map is integral to dynamic generation of dataclasses and return type schemas within the interface.

---

# 9. Important Classes and Their Responsibilities

| Class                 | Responsibility                                                                      | Location                                     |
|-----------------------|-------------------------------------------------------------------------------------|----------------------------------------------|
| `Fetcher[Q,R]`        | Abstract base for data fetchers: transform query, extract raw data, transform output | `provider/abstract/fetcher.py`                |
| `ProviderInterface`   | Singleton aggregating registry data and mappings; provides param/data classes & executor factory | `app/provider_interface.py`                    |
| `QueryExecutor`       | Executes queries by selecting providers, fetchers, handling credentials, executing fetch | `provider/query_executor.py`                   |
| `Query`               | Contains single query params, filters extra params to provider support, calls executor | `app/query.py`                                |
| `Country`             | Country input normalization and metadata lookup                                    | `provider/utils/country_utils.py`             |
| Helpers (validation, session) | Various support functions for query validation and HTTP session creation                   | `provider/utils/helpers.py`                    |

---

# 10. Conclusion

The Provider Framework is a robust foundation encapsulating all mechanics from typed command-level input parameters to execution of typed data retrieval from diverse financial and economic data providers. It enables:

- Strong typing and validation of inputs/outputs.
- Dynamic provider discovery and composition.
- Modular fetcher implementation with async streaming capabilities.
- Credential management and filtering.
- Consistent transformations and filtering of parameters per provider.
- Utilities that enhance data consistency (e.g. country normalization).

These components maintain separation of concerns and provide flexibility for continuous additions of new data sources, all feeding into the core OpenBB runtime.

---

# References and Further Exploration

- `openbb_platform/core/openbb_core/app/provider_interface.py` (lines 1-173)  
- `openbb_platform/core/openbb_core/provider/abstract/fetcher.py` (lines 1-180)  
- `openbb_platform/core/openbb_core/provider/query_executor.py` (lines 1-99)  
- `openbb_platform/core/openbb_core/app/query.py` (lines 1-86)  
- `openbb_platform/core/openbb_core/provider/utils/helpers.py` (lines 1-145)  
- `openbb_platform/core/openbb_core/provider/utils/country_utils.py` (lines 1-216)  
- `openbb_platform/core/openbb_core/provider/utils/country_data.json`  

---

This concludes the comprehensive technical overview of the OpenBB Core Provider Framework.

---

# Page: Static Package Builder & Python Interface

# Static Package Builder & Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/conftest.py](openbb_platform/conftest.py)
- [openbb_platform/core/openbb_core/app/constants.py](openbb_platform/core/openbb_core/app/constants.py)
- [openbb_platform/core/openbb_core/app/extension_loader.py](openbb_platform/core/openbb_core/app/extension_loader.py)
- [openbb_platform/core/openbb_core/app/model/abstract/tagged.py](openbb_platform/core/openbb_core/app/model/abstract/tagged.py)
- [openbb_platform/core/openbb_core/app/model/defaults.py](openbb_platform/core/openbb_core/app/model/defaults.py)
- [openbb_platform/core/openbb_core/app/model/example.py](openbb_platform/core/openbb_core/app/model/example.py)
- [openbb_platform/core/openbb_core/app/model/extension.py](openbb_platform/core/openbb_core/app/model/extension.py)
- [openbb_platform/core/openbb_core/app/static/container.py](openbb_platform/core/openbb_core/app/static/container.py)
- [openbb_platform/core/openbb_core/app/static/reference_loader.py](openbb_platform/core/openbb_core/app/static/reference_loader.py)
- [openbb_platform/core/openbb_core/app/static/utils/console.py](openbb_platform/core/openbb_core/app/static/utils/console.py)
- [openbb_platform/core/openbb_core/app/static/utils/linters.py](openbb_platform/core/openbb_core/app/static/utils/linters.py)
- [openbb_platform/core/openbb_core/build.py](openbb_platform/core/openbb_core/build.py)
- [openbb_platform/core/openbb_core/env.py](openbb_platform/core/openbb_core/env.py)
- [openbb_platform/core/openbb_core/provider/standard_models/crypto_search.py](openbb_platform/core/openbb_core/provider/standard_models/crypto_search.py)
- [openbb_platform/core/tests/app/model/test_extension.py](openbb_platform/core/tests/app/model/test_extension.py)
- [openbb_platform/core/tests/app/static/test_container.py](openbb_platform/core/tests/app/static/test_container.py)
- [openbb_platform/core/tests/app/static/test_package_builder.py](openbb_platform/core/tests/app/static/test_package_builder.py)
- [openbb_platform/core/tests/app/static/test_reference_loader.py](openbb_platform/core/tests/app/static/test_reference_loader.py)
- [openbb_platform/core/tests/app/static/utils/test_linters.py](openbb_platform/core/tests/app/static/utils/test_linters.py)

</details>



This page documents in technical detail how the OpenBB platform generates the static Python package `obb`, which is a core consumption surface for the platform. It explains the overall implementation, data flow, and the key components involved, including the `build.py` script, the `PackageBuilder` class, the role of `reference.json`, linters, container class, and the extension loader mechanism.

---

## Purpose and Scope

The OpenBB platform provides a statically generated Python package, `obb`, which consolidates all the runtime commands, data models, and routers into a single importable package. This static package is built automatically or on-demand and enables fast and consistent programmatic access to the OpenBB dataset and commands without dynamic runtime introspection or dependencies on extension discovery.

This page covers:

- The `build.py` script that triggers package building on import or explicitly.
- The core builder class `PackageBuilder` responsible for scanning, generating, and saving the static package.
- The generation and role of `reference.json` in indexing commands and routes.
- The static package linters ensuring code quality and correctness.
- The `Container` class offering a Python interface to invoke commands synchronously with default parameter injection.
- The `ExtensionLoader` targeting entry point discovery and plugin management for core/platform/provider/obbject extensions.

All components work together to enable the stable, reproducible, and extensible static `obb` package consumed by various OpenBB applications like CLI, API, and desktop.

---

## High-Level Data Flow

```mermaid
flowchart TD
    A[Import openbb or Run build.py] --> B[Invoke PackageBuilder.build()]
    B --> C[Scan Command Routes & Models]
    C --> D[Generate Python Package Source Code]
    D --> E[Write .py Modules and __init__.py in Package Directory]
    E --> F[Generate reference.json with Command Index]
    F --> G[Run Linters on Generated Code]
    G --> H[Package Created as "obb" Static Module]
    H --> I[User Imports obb]
    I --> J[Container -> Routes Commands -> Execute via CommandRunner]
    B --> K[Signal Handling to Clean Partial Builds]

    subgraph Extensions & Plugins
        L[ExtensionLoader Singleton]
        M[Discovers entry points (core, provider, obbject)]
        L --> M
        J --> L
    end
```

- The build process starts either by importing the OpenBB package or running the `build.py` script.
- The `PackageBuilder` collects metadata and generates the Python package code files representing the available commands and routers.
- It writes these source files along with a `reference.json` file indexing the command structure.
- Linters such as `ruff` validate the generated source.
- The generated package `obb` then provides a Python interface to commands through the `Container` class.
- The extension system is managed by `ExtensionLoader` which discovers and provides extensions dynamically.

Sources:  
`openbb_platform/core/openbb_core/build.py:1-87`  
`openbb_platform/core/tests/app/static/test_package_builder.py:21-160`  
`openbb_platform/core/openbb_core/app/static/utils/linters.py:1-62`  
`openbb_platform/core/openbb_core/app/static/container.py:1-123`  
`openbb_platform/core/openbb_core/app/extension_loader.py:1-184`  

---

## 1. build.py: Entry Point for Static Package Generation

The `build.py` script is the canonical way to trigger a build of the static assets, mainly the `obb` package. It is called automatically the first time the `openbb` package is imported if the static assets are absent or stale.

Key Details:

- Runs a subprocess to import `openbb` and captures the output, looking for signs of a build-on-import.
- If build not triggered on import, it imports `openbb` and explicitly calls `openbb.build()`.
- Errors are caught, logged, and escalated with traceback information.
- At successful completion, exits with status 0.

This script ensures the static package is built robustly before any commands or modules are accessed, preventing runtime errors due to missing static code.

```python
def main():
    """Build the OpenBB platform static assets."""
    try:
        logger.info("Attempting to import the OpenBB package...\n")
        # Run "import openbb" in a subprocess and capture output
        result = subprocess.run(
            [sys.executable, "-c", "import openbb"],
            capture_output=True,
            text=True,
            check=False,
        )
        logger.info(result.stdout)
        building_found = any(
            line.startswith("Building") for line in result.stdout.splitlines()
        )

        if result.returncode != 0:
            logger.error(result.stderr)
            if not result.stderr.endswith(
                "ModuleNotFoundError: No module named 'openbb'\n"
            ):
                sys.exit(1)
            raise subprocess.CalledProcessError(
                returncode=result.returncode,
                cmd=f"{sys.executable} -c import openbb",
                output=result.stdout,
                stderr=result.stderr,
            )
    except (ModuleNotFoundError, subprocess.CalledProcessError) as exc:
        logger.info(
            "The OpenBB build package may have been uninstalled or corrupted. "
            "Try `pip uninstall openbb` and reinstalling `openbb-core` in the environment.\n"
        )
        raise exc from None

    if not building_found:
        logger.info("Did not build on import, triggering rebuild...\n")
        try:
            import openbb  # noqa
            openbb.build()
        except Exception as e:
            raise RuntimeError(
                "Failed to build the OpenBB platform static assets. \n"
                f"{e} -> {e.__traceback__.tb_frame.f_code.co_filename}:"
                f"{e.__traceback__.tb_lineno}"
                if hasattr(e, "__traceback__")
                and hasattr(e.__traceback__, "tb_frame")
                and hasattr(
                    e.__traceback__.tb_frame,
                    "f_code",
                )
                and hasattr(
                    e.__traceback__.tb_frame.f_code,
                    "co_filename",
                )
                and hasattr(
                    e.__traceback__,
                    "tb_lineno",
                )
                else f"Failed to build the OpenBB platform static assets. \n{e}"
            ) from e
    sys.exit(0)
```

Sources:  
`openbb_platform/core/openbb_core/build.py:1-87`  

---

## 2. PackageBuilder: Core Static Package Generator

The `PackageBuilder` class is the central orchestrator of the static package generation process. It is responsible for:

- Discovering routers, commands, and associated metadata.
- Building Python source code for modules and classes representing the commands.
- Saving source modules to disk under the target package directory.
- Writing the `reference.json` file indexing commands and routing structure.
- Running code linters to verify hygiene and correctness.
- Handling concurrency with a file lock to prevent simultaneous builds.
- Cleaning previous partial builds and handling SIGTERM signals gracefully.

### Key Attributes and Initialization

- `package_dir` — The directory where the static package files are generated.
- `path_list` — The list of command route paths discovered.
- `lock` — A file lock instance to prevent concurrent build runs.
- `lint` — Flag indicating whether to run linters on generated files.
- `_extension_map` — Optional mapping for extension metadata.

### Build Process Overview

The main method `build()` executes these steps atomically under a file lock:

1. Install a SIGTERM handler to clean up partial build files.
2. Use `PathHandler` (not shown in excerpts) to build the map of command routes and discover all paths.
3. Utilize `ModuleBuilder` and `ClassDefinition` to generate the Python modules and classes representing routes and commands.
4. Save each generated module file and the static package `__init__.py`.
5. Write the `reference.json` file as a static command routing index.
6. Lint the written code using `Linters` for style and error checks.
7. Release the lock after cleanup.

### Supporting Methods

- `_save_modules()` — Writes out the generated `.py` source files for each command/router.
- `_save_package()` — Writes the `__init__.py` that exposes the static package modules.
- `_save_reference_file()` — Creates and writes `reference.json`.
- `_clean(modules)` — Removes given module files to maintain clean state on interruption.
- `_run_linters()` — Instantiates the `Linters` class and runs code formatters.
- `_signal_handler()` — Handles SIGTERM to clean partial build and gracefully exit.

### Concurrency and Robustness

- Build concurrency is guarded by a `FileLock` to avoid race conditions.
- SIGTERM handling ensures intermediate files are removed if building is interrupted.
- Errors during the build process raise meaningful exceptions or clean exits.

### Class Diagram of PackageBuilder

```mermaid
classDiagram
    class PackageBuilder {
        -Path package_dir
        -list path_list
        -bool lint
        -FileLock lock
        +build()
        -_save_modules()
        -_save_package()
        -_save_reference_file()
        -_run_linters()
        -_clean(modules)
        -_signal_handler()
    }
```

Sources:  
`openbb_platform/core/tests/app/static/test_package_builder.py:21-160` (main test coverage shows methods)  
`openbb_platform/core/openbb_core/app/static/package_builder.py` (inferred, not fully provided)  

---

## 3. reference.json: Static Command Routing Index

The `reference.json` file is a statically generated JSON document that indexes the commands, routers, and associated metadata discovered during the build process. It serves as a lookup table used at runtime to:

- Map command paths to Python module and function names.
- Provide metadata such as command descriptions and examples.
- Enable static command routing without dynamic discovery.

The `PackageBuilder` creates this file from the aggregated metadata of all commands and routers it discovers. This file is loaded by the runtime to reconstruct command routing trees and assist in introspection, help, and auto-completion.

Sources:  
`openbb_platform/core/tests/app/static/test_package_builder.py:50-70` (reference saving tested)  

---

## 4. Linters: Automated Code Quality Checks

After generating the static package, the `PackageBuilder` invokes linters to ensure code quality and style adherence.

- The `Linters` class supports running specific linters (currently only `ruff`) on the generated `.py` files.
- It checks if the linter is installed before running to avoid failures.
- The linter runs with flags for automatic fixes (`--fix-only`) and unsafe fixes.
- Output is controlled by verbose flags or environment debug mode.
- Console logs display clear separators before and after linting output.

### Linters Usage Flow

```mermaid
sequenceDiagram
    participant Builder as PackageBuilder
    participant Linters as Linters Class
    Builder->>Linters: Instantiate with package directory
    Builder->>Linters: run("ruff", flags=["check", "--fix-only", "--unsafe-fixes"])
    Linters->>Console: Log start of linter and separators
    Linters->>subprocess: Run linter command on python files
    Linters->>Console: Log output and end separators
```

Linters ensure that the generated code conforms to project formatting and style guides, reducing errors and maintaining readability.

Sources:  
`openbb_platform/core/openbb_core/app/static/utils/linters.py:1-62`  
`openbb_platform/core/tests/app/static/test_package_builder.py:77-80`  

---

## 5. Container: Python Interface to Synchronous Command Execution

The `Container` class wraps a `CommandRunner` and provides a high-level Python interface allowing clients to invoke static package commands synchronously with convenient default parameter injection.

### Initialization

- Requires a `CommandRunner` instance.
- Sets static user and system settings on the `OBBject` model to ensure consistent context.

### Command Execution (`_run` method)

- Converts endpoint paths (e.g. `/equity/price`) into dot-style command names (`equity.price`).
- Merges default command parameters from user settings (`defaults.commands`) into input parameters.
  - Supports direct kwargs like `chart`.
  - Supports nested parameter dictionaries `standard_params` and `extra_params`.
- Calls `sync_run` on the inner `CommandRunner` with merged parameters.
- Handles the returned object:
  - Wraps streaming results (`text/event-stream`) into an `OBBStream`.
  - Returns only results if `_results_only` flag is set.
  - Converts OBBject to user preferred output types like dataframe based on preferences.
- Raises meaningful exceptions if provider selection fails due to missing credentials.

### Credential Checking & Provider Selection

- `_check_credentials(provider)` checks if required credentials are set for a provider.
- `_get_provider(choice, command, default_priority)` returns the provider to be used:
  - If a choice is given, use it directly.
  - Otherwise, consult the configuration priority list and fallback based on credential availability.
  - Raises `OpenBBError` if no valid provider is found.

### Container Class Diagram

```mermaid
classDiagram
    class Container {
        -CommandRunner _command_runner
        +_run(*args, **kwargs) -> Any
        -_check_credentials(provider: str) -> bool | None
        -_get_provider(choice: str | None, command: str, default_priority: tuple) -> str
    }
```

Sources:  
`openbb_platform/core/openbb_core/app/static/container.py:1-123`  
`openbb_platform/core/tests/app/static/test_container.py:1-206`  

---

## 6. ExtensionLoader: Dynamic Extension & Plugin Management

The `ExtensionLoader` is a singleton class responsible for discovering, loading, and managing OpenBB extensions loaded as Python entry points.

### Extension Groups

Managed via the `OpenBBGroups` enum:

- `core`: Core platform extensions such as routers.
- `provider`: Data provider extensions.
- `obbject`: Extensions that add or mutate OBBject results.

### Discovery and Caching

- Uses `importlib_metadata.entry_points` to fetch and sort entry points by group.
- Loads and caches instantiated extension objects for each group.
- Provides lookup methods to get an entry point by extension name and group.
- Caches references internally for quick retrieval.

### on_command_output Callbacks

- Maintains a registry `on_command_output_callbacks` mapping paths to lists of loaded obbject extensions that operate on command output.
- This registry is populated at initialization from extensions marked with `on_command_output=True`.
- Extensions can specify which command output paths they act on or use the default of all (`'*'`).

### Flask Application Detection

- The loader checks core entry points for Flask app instances and stores them in `_flask_objects` for integration needs.

### ExtensionLoader Class Diagram

```mermaid
classDiagram
    class ExtensionLoader {
        -EntryPoints _core_entry_points
        -EntryPoints _provider_entry_points
        -EntryPoints _obbject_entry_points
        -dict _core_objects
        -dict _provider_objects
        -dict _obbject_objects
        -dict _on_command_output_callbacks
        +on_command_output_callbacks() -> dict
        +get_core_entry_point(ext_name: str) -> EntryPoint | None
        +get_provider_entry_point(ext_name: str) -> EntryPoint | None
        +get_obbject_entry_point(ext_name: str) -> EntryPoint | None
    }
```

Sources:  
`openbb_platform/core/openbb_core/app/extension_loader.py:1-184`  

---

## Summary

The OpenBB static Python package `obb` and its Python interface are generated by the `PackageBuilder` through a build process triggered on import or through the `build.py` script. The builder scans command routes, generates Python source representing routers and commands, and writes a `reference.json` command index. After saving source files in the package directory, linters ensure code quality.

The `Container` class provides an ergonomic interface for Python clients to execute commands synchronously with settings-driven default parameters.

Extensions and plugins are handled dynamically via the `ExtensionLoader`, which manages discovery, instantiation, and command output callbacks via entry points.

This static package design optimizes runtime command execution speed, consistency, and developer convenience across OpenBB's diverse consumption surfaces.

---

# Appendix: Bridging Natural Language and Code Entities

### Diagram 1: Build Process Entity Mapping

```mermaid
flowchart LR
    build_py["build.py (Main Entry)"]
    builder["PackageBuilder (Class)"]
    path_handler["PathHandler (Route Discovery)"]
    module_builder["ModuleBuilder & ClassDefinition (Code Generation)"]
    linters["Linters (Code Quality)"]
    ref_json["reference.json (Command Index)"]
    container["Container (Command Runner Interface)"]
    ext_loader["ExtensionLoader (Plugin Discovery)"]

    build_py -->|calls| builder
    builder -->|uses| path_handler
    builder -->|creates| module_builder
    builder -->|writes| ref_json
    builder -->|invokes| linters
    container -->|wraps| builder
    ext_loader -->|discovers| EntryPoints
```

### Diagram 2: Command Invocation Flow in `obb`

```mermaid
sequenceDiagram
    participant User as Python Client
    participant Cont as Container
    participant CR as CommandRunner
    participant Extension as ExtensionLoader

    User->>Cont: _run("equity/price/historical", params)
    Cont->>CR: sync_run(...)
    CR->>Extension: Check for plugins/callbacks
    CR->>CR: Execute command logic
    CR-->>Cont: Result object (OBBject or stream)
    Cont-->>User: Converted output or raw OBBject
```

Sources for diagrams: Multiple files including `build.py`, `package_builder.py` tests, `container.py`, `extension_loader.py`.

---

This completes the detailed technical overview of how the OpenBB static Python package `obb` is generated and consumed in the platform.

---

# Page: Settings, Credentials & Logging

# Settings, Credentials & Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/extensions/provider.json](assets/extensions/provider.json)
- [assets/scripts/generate_extension_data.py](assets/scripts/generate_extension_data.py)
- [openbb_platform/core/openbb_core/api/auth/user.py](openbb_platform/core/openbb_core/api/auth/user.py)
- [openbb_platform/core/openbb_core/app/logs/handlers_manager.py](openbb_platform/core/openbb_core/app/logs/handlers_manager.py)
- [openbb_platform/core/openbb_core/app/logs/logging_service.py](openbb_platform/core/openbb_core/app/logs/logging_service.py)
- [openbb_platform/core/openbb_core/app/logs/models/logging_settings.py](openbb_platform/core/openbb_core/app/logs/models/logging_settings.py)
- [openbb_platform/core/openbb_core/app/model/charts/charting_settings.py](openbb_platform/core/openbb_core/app/model/charts/charting_settings.py)
- [openbb_platform/core/openbb_core/app/model/credentials.py](openbb_platform/core/openbb_core/app/model/credentials.py)
- [openbb_platform/core/openbb_core/app/model/user_settings.py](openbb_platform/core/openbb_core/app/model/user_settings.py)
- [openbb_platform/core/openbb_core/app/service/auth_service.py](openbb_platform/core/openbb_core/app/service/auth_service.py)
- [openbb_platform/core/openbb_core/provider/abstract/provider.py](openbb_platform/core/openbb_core/provider/abstract/provider.py)
- [openbb_platform/core/openbb_core/provider/registry.py](openbb_platform/core/openbb_core/provider/registry.py)
- [openbb_platform/core/openbb_core/provider/standard_models/fred_series.py](openbb_platform/core/openbb_core/provider/standard_models/fred_series.py)
- [openbb_platform/core/tests/api/test_auth/test_user_auth.py](openbb_platform/core/tests/api/test_auth/test_user_auth.py)
- [openbb_platform/core/tests/app/logs/test_handlers_manager.py](openbb_platform/core/tests/app/logs/test_handlers_manager.py)
- [openbb_platform/core/tests/app/logs/test_logging_service.py](openbb_platform/core/tests/app/logs/test_logging_service.py)
- [openbb_platform/core/tests/app/model/test_credentials.py](openbb_platform/core/tests/app/model/test_credentials.py)
- [openbb_platform/core/tests/app/model/test_system_settings.py](openbb_platform/core/tests/app/model/test_system_settings.py)
- [openbb_platform/core/tests/app/test_extension_loader.py](openbb_platform/core/tests/app/test_extension_loader.py)
- [openbb_platform/core/tests/provider/test_registry.py](openbb_platform/core/tests/provider/test_registry.py)

</details>



This section provides an in-depth technical overview of the OpenBB core subsystems dedicated to managing user and system settings (preferences), handling credentials, and facilitating logging throughout the platform. These functionalities are crucial for secure and configurable platform operation, provider authentication, and comprehensive observability.

---

## 1. User and System Settings

The platform distinguishes between **UserSettings** and **SystemSettings** to manage preferences and configuration at user and system scopes respectively.

- **UserSettings** is represented by the `UserSettings` class. This class encapsulates user-related data such as credentials, preferences, and defaults. On initialization, it attempts to load JSON-formatted settings from a designated user settings path (`USER_SETTINGS_PATH`). If the file exists, its content is parsed and loaded into the model; otherwise, defaults are used. Errors loading the file result in warnings, falling back to defaults. This ensures user preferences are persisted and loaded across sessions.

- **SystemSettings** (described in another section of the core, see references) provides comprehensive environment and system-level configuration. It is immutable once loaded at runtime and supports validation of log handlers.

Usage pattern:

- On startup, the user settings file is read first by `UserSettings.__init__()`, populating user preferences and credentials from the file or defaults.

```mermaid
title: System and User Settings Initialization Flow
flowchart TD
    UserSettingsFile["UserSettings JSON file"]
    UserSettingsClass["UserSettings (pydantic model)"]
    UserSettingsFile -->|load| UserSettingsClass
```

Sources:  
- `openbb_platform/core/openbb_core/app/model/user_settings.py:1-49`  

---

## 2. Credentials Model and Loading

Credentials are managed via a dynamic and extensible system built around the `CredentialsLoader` class and the derived `Credentials` Pydantic model.

### Architecture and Design

- **Dynamic Credentials Modeling:**  
  The system builds the `Credentials` model fields dynamically based on the credentials keys discovered across both providers and OBBject extensions.  
  - Credentials keys are aggregated from `ProviderInterface().credentials` (providers define their required API keys).  
  - Extensions loaded via `ExtensionLoader().obbject_objects` contribute additional credential keys.  
  - User-supplied credentials from the user settings JSON file (`"credentials"` section) are merged, and environment variables override these where applicable.

- **Secret Handling:** Credentials fields hold values as `SecretStr`, wrapped in `OBBSecretStr` which uses a plain serializer that ensures secret retrieval is explicit and prevents accidental disclosure during JSON serialization or printing.

- **Normalization:**  
  Credential keys are normalized to lowercase to support environment variable matching and avoid duplication. Empty values are removed so environment variables take precedence automatically.

- **Loading Process:**  
  The `load()` method orchestrates the entire process: loading credentials from providers, extensions, and user file, merging environment overrides, and then dynamically generating a Pydantic model class with all credential fields. The resulting model instance exposes typed, secret-wrapped fields for each credential.

### Key Methods in `CredentialsLoader`

| Method                        | Description                                                                                   |
|-------------------------------|-----------------------------------------------------------------------------------------------|
| `_normalize_credential_map(raw)` | Lowercases keys, removes empty overrides to allow env vars precedence.                      |
| `format_credentials(additional)` | Creates Pydantic field tuples with types and defaults for dynamic model creation.           |
| `from_providers()`            | Loads credentials dictionary from all registered providers.                                  |
| `from_obbject()`              | Loads credentials dictionary from all loaded OBBject extensions.                            |
| `load()`                     | Main loader method combining sources and returning a `Credentials` BaseModel instance.       |

### Credentials Model

- The final `Credentials` class extends the dynamically created one.  
- It implements a `model_post_init()` hook to replace any unset credentials (empty or None) with environment variable values from `_env_defaults`.  
- It also supports displaying (printing) and updating credentials securely.

### Data Flow

```mermaid
title: Credentials Loading Data Flow
flowchart TD
    ProviderInterface["ProviderInterface.credentials (dict)"]
    ExtensionLoader["ExtensionLoader.obbject_objects (with credentials)"]
    UserSettingsFile["UserSettings JSON 'credentials'"]
    EnvVars["Environment Variables"]

    ProviderInterface --> RawCredentials[/"Raw Credentials"/]
    ExtensionLoader --> RawCredentials
    UserSettingsFile --> RawCredentials
    EnvVars --> EnvCredentialOverrides["Env Overrides"]

    RawCredentials --> Normalize["_normalize_credential_map()"]
    Normalize --> FormatFields["format_credentials()"]
    FormatFields --> CreateModel["create_model('Credentials')"]
    EnvCredentialOverrides --> MergeEnvOverrides["Merged Env Vars"]
    CreateModel --> SetEnvDefaults["Set _env_defaults"]

    SetEnvDefaults --> CredentialsModelInstance[Credentials instance]

    CredentialsModelInstance -->|Used by| OpenBBComponents["Other OpenBB Modules"]
```

Sources:  
- `openbb_platform/core/openbb_core/app/model/credentials.py:1-196`  

---

## 3. Logging Service and Handlers

OpenBB employs a centralized **LoggingService** singleton responsible for configuring logging behavior, setting up handlers, and managing log output across the platform.

### Components and Flow

- **LoggingService:**  
  - Singleton class managing logging lifecycle.  
  - Takes `UserSettings` and `SystemSettings` as inputs to construct logging parameters encapsulated by `LoggingSettings`.  
  - On creation, it aborts initialization if logging is suppressed by system settings (`logging_suppress` flag).  
  - Calls upon a `HandlersManager` to install logging handlers describing where and how logs should be routed.  
  - Logs startup information (route, user preferences, credential states, system snapshot, custom headers) in a structured JSON format.

- **HandlersManager:**  
  - Configures the Python `logging.Logger` to add handlers as per the current logging settings.  
  - Supported handlers:  
    - `stdout` — logs to standard output stream.  
    - `stderr` — logs to standard error stream.  
    - `noop` — null handler discarding logs.  
    - `file` — file handler using `PathTrackingFileHandler` for log file creation and rotation.  
  - Uses `FormatterWithExceptions` for all handlers, formatting logs including exception tracebacks if present.  
  - Supports update of handlers when logging settings change dynamically.

- **LoggingSettings:**  
  - Object encapsulating all logging-related config derived from system and user settings (app name, session ID, log directory, verbosity, handler list, etc.).

### Data Structures in Startup Logs

The startup log entry contains:

```json
{
  "route": "optional_route",
  "PREFERENCES": { /* user preferences dict */ },
  "KEYS": {
    "credential_key_1": "defined",
    "credential_key_2": "undefined"
  },
  "SYSTEM": { /* system settings snapshot */ },
  "custom_headers": { /* optional */ }
}
```

This structured log aids diagnostics, debugging, and auditing.

### Logging Service Class Diagram and Relationships

```mermaid
title: Logging Service Architecture
classDiagram
    class SystemSettings {
        +bool logging_suppress
        +int logging_verbosity
        +list logging_handlers
    }
    class UserSettings {
        +dict preferences
        +Credentials credentials
    }
    class LoggingSettings {
        +list handler_list
        +int verbosity
        +bool logging_suppress
        +Path user_logs_directory
    }
    class HandlersManager {
        +logger: logging.Logger
        +settings: LoggingSettings
        +setup()
        +update_handlers(settings)
    }
    class LoggingService {
        -UserSettings _user_settings
        -SystemSettings _system_settings
        -LoggingSettings _logging_settings
        -HandlersManager _handlers_manager
        +log(...)
        +_log_startup(...)
    }
    class FormatterWithExceptions
    class PathTrackingFileHandler

    SystemSettings --> LoggingSettings
    UserSettings --> LoggingSettings
    LoggingSettings --> HandlersManager
    LoggingService --> UserSettings
    LoggingService --> SystemSettings
    LoggingService --> LoggingSettings
    LoggingService --> HandlersManager
    HandlersManager ..> FormatterWithExceptions
    HandlersManager ..> PathTrackingFileHandler
```

### Key Methods in `LoggingService`

| Method                  | Description                                                |
|-------------------------|------------------------------------------------------------|
| `__init__(system_settings, user_settings)` | Setup logging settings and handlers; skip if suppressed. |
| `_setup_handlers()`      | Calls `HandlersManager` to configure and attach handlers. |
| `_log_startup(route, custom_headers)` | Logs structured startup info including preferences and keys defined. |
| `log(...)`              | Logs detailed command execution info with optional errors and headers. |

Sources:  
- `openbb_platform/core/openbb_core/app/logs/logging_service.py:1-209`  
- `openbb_platform/core/openbb_core/app/logs/handlers_manager.py:1-80`  
- `openbb_platform/core/openbb_core/app/logs/models/logging_settings.py:1-43`  
- `openbb_platform/core/tests/app/logs/test_logging_service.py:1-220`  

---

## Summary

The Settings, Credentials & Logging subsystem is architected for robust initialization, secure handling of sensitive data, and detailed observability:

- **System and UserSettings** models encapsulate environment and user preferences with strict validation and persistent JSON loading.

- The **CredentialsLoader and Credentials model** dynamically synthesize authentication keys from providers, extensions, user files, and environment variables, wrapping secrets securely and supporting environment variable overrides.

- The **LoggingService** singleton configures and manages platform-wide logging using flexible handlers and formatters, integrating seamlessly with the settings and emitting structured logs for startup and command execution lifecycle.

These components work together to ensure the OpenBB platform is configurable, secure, and traceable.

---

# Additional Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Settings and Credentials Source Mapping

```mermaid
flowchart TD
    UserSettingsFile["UserSettings file (JSON)"]
    EnvVars["Environment Variables"]
    ProviderInterface["ProviderInterface.credentials (dict)"]
    ExtensionLoader["ExtensionLoader.obbject_objects (dict)"]

    CredentialsLoader["CredentialsLoader"]
    CredentialsModel["Credentials Pydantic Model"]

    UserSettingsFile --> CredentialsLoader
    EnvVars --> CredentialsLoader
    ProviderInterface --> CredentialsLoader
    ExtensionLoader --> CredentialsLoader
    CredentialsLoader --> CredentialsModel

    CredentialsModel --> "Used by OpenBB Components"
```

### Diagram 2: Logging Setup Flow in OpenBB

```mermaid
graph LR
    SystemSettings[SystemSettings instance]
    UserSettings[UserSettings instance]
    LoggingService["LoggingService Singleton"]
    LoggingSettings["LoggingSettings"]
    HandlersManager["HandlersManager"]
    Logger["Python logging.Logger"]

    SystemSettings --> LoggingService
    UserSettings --> LoggingService
    LoggingService --> LoggingSettings
    LoggingSettings --> HandlersManager
    HandlersManager --> Logger
    Logger --> "Log Outputs (stdout, file, etc.)"
```

---

# References

- [openbb_platform/core/openbb_core/app/model/credentials.py:1-196]()  
- [openbb_platform/core/openbb_core/app/model/user_settings.py:1-48]()  
- [openbb_platform/core/openbb_core/app/logs/logging_service.py:1-209]()  
- [openbb_platform/core/openbb_core/app/logs/handlers_manager.py:1-79]()  
- [openbb_platform/core/openbb_core/app/logs/models/logging_settings.py:1-43]()  
- [openbb_platform/core/tests/app/logs/test_logging_service.py:1-220]()

---

# Page: Router Extensions (Data Domains)

# Router Extensions (Data Domains)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py](openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py)
- [openbb_platform/extensions/crypto/openbb_crypto/price/price_router.py](openbb_platform/extensions/crypto/openbb_crypto/price/price_router.py)
- [openbb_platform/extensions/currency/openbb_currency/currency_router.py](openbb_platform/extensions/currency/openbb_currency/currency_router.py)
- [openbb_platform/extensions/currency/openbb_currency/price/price_router.py](openbb_platform/extensions/currency/openbb_currency/price/price_router.py)
- [openbb_platform/extensions/econometrics/openbb_econometrics/econometrics_views.py](openbb_platform/extensions/econometrics/openbb_econometrics/econometrics_views.py)
- [openbb_platform/extensions/economy/openbb_economy/economy_views.py](openbb_platform/extensions/economy/openbb_economy/economy_views.py)
- [openbb_platform/extensions/equity/openbb_equity/equity_router.py](openbb_platform/extensions/equity/openbb_equity/equity_router.py)
- [openbb_platform/extensions/equity/openbb_equity/equity_views.py](openbb_platform/extensions/equity/openbb_equity/equity_views.py)
- [openbb_platform/extensions/equity/openbb_equity/price/price_router.py](openbb_platform/extensions/equity/openbb_equity/price/price_router.py)
- [openbb_platform/extensions/etf/openbb_etf/etf_views.py](openbb_platform/extensions/etf/openbb_etf/etf_views.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_views.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_views.py)
- [openbb_platform/extensions/technical/openbb_technical/technical_views.py](openbb_platform/extensions/technical/openbb_technical/technical_views.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/correlation_matrix.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/correlation_matrix.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/price_historical.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/price_historical.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/chart_style.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/chart_style.py)

</details>



This section provides a high-level overview of the **router extensions** within the OpenBB platform, located under the `openbb_platform/extensions` directory. These extensions implement domain-specific routers that expose commands to fetch, query, and analyze various segments of financial data. Each data domain extension houses one or more routers along with shared view modules and sub-routers that modularize the domain into logical components.

Router extensions are the primary layer where users interact with market data, analytics, and visualizations through the OpenBB API or CLI interfaces. They leverage core abstractions such as `Query` and `OBBject` to fetch data from providers, apply transformations, and render shared views.

---

## Architecture Overview

Each data domain extension is organized as a standalone package containing:

- **Domain Router**: A main `Router` object that exposes domain-level commands representing API endpoints. This is typically the entry point for all domain commands.
- **Child Sub-Routers**: Sub-routers that further split domain functionality into specialized sub-domains or data categories. For instance, equity has sub-routers for fundamentals, ownership, prices, estimates, etc.
- **Async Command Methods**: Methods decorated with `@router.command` define data-fetching or query operations. They process user inputs (parameters), wrap the query using the OpenBB core `Query` object, and return results as `OBBject` instances.
- **Shared View Modules**: Classes such as `EquityViews`, `EconomyViews`, and `FixedIncomeViews` provide reusable chart construction and data transformation logic. Views help maintain clean separation between data fetching and visualization.
- **Integration with Core Platform**: Router commands call core execution pipelines and provider fetchers, maintaining modularity and extensibility.

This modular design enables flexibility, maintainability, and clear separation of concerns across different financial data domains.

---

## Main Extensions and Domain Routers

### 1. Equity Extension

The equity extension is a rich, multifaceted module designed to provide comprehensive stock market data and analytics. Its main router, often referenced as the `equity_router`, aggregates several specialized sub-routers:

- `fundamental_router`: For company fundamentals and financial statements.
- `ownership_router`: Shareholder and ownership data.
- `price_router`: Historical and snapshot price data.
- `estimates_router`: Analyst earnings and price estimates.
- `calendar_router`, `discovery_router`, `compare_router`, `shorts_router`, and `darkpool_router`: Specialized data for market calendars, discovery tools, comparative analytics, short interest, and dark pool activities respectively.

All these sub-routers are included and exposed under the main equity router, consolidating diverse equity-related data via commands such as `search`, `screener`, `profile`, and `historical_market_cap`.

```mermaid
flowchart TB
  subgraph Equity_Extension
    direction TB
    Equity_Router["Router (equity_router)"]
    Fundamental_Router["fundamental_router"]
    Ownership_Router["ownership_router"]
    Price_Router["price_router"]
    Estimates_Router["estimates_router"]
    Calendar_Router["calendar_router"]
    Discovery_Router["discovery_router"]
    Compare_Router["compare_router"]
    Shorts_Router["shorts_router"]
    DarkPool_Router["darkpool_router"]
  end

  Equity_Router --> Fundamental_Router
  Equity_Router --> Ownership_Router
  Equity_Router --> Price_Router
  Equity_Router --> Estimates_Router
  Equity_Router --> Calendar_Router
  Equity_Router --> Discovery_Router
  Equity_Router --> Compare_Router
  Equity_Router --> Shorts_Router
  Equity_Router --> DarkPool_Router
```
Sources: `openbb_platform/extensions/equity/openbb_equity/equity_router.py:1-115`()

---

### 2. Economy Extension

The economy extension focuses on macroeconomic data, exposing a domain-level router that incorporates multiple sub-routers with macroeconomic indicators and datasets. It integrates with prominent economic data providers such as FRED, Federal Reserve, OECD, IMF, and others. Examples of sub-domains include GDP metrics, shipping data, and survey results.

The shared view module `EconomyViews` encapsulates plotting utilities specialized for economic time series, including FRED series charts, with built-in support for normalization and transform checks.

```mermaid
flowchart LR
  Economy_Router["Router (economy_router)"]

  subgraph Economy_SubRouters
    GDP_Router["GDP Subrouter"]
    Shipping_Router["Shipping Subrouter"]
    Survey_Router["Survey Subrouter"]
  end

  Economy_Router --> Economy_SubRouters
```
Sources: `openbb_platform/extensions/economy/openbb_economy/economy_views.py:1-178`()

---

### 3. Fixed Income & News Extensions

These extensions cover fixed income market data across instruments such as government bonds, corporate debt, interest rate curves, spread analyses, and yield curves. Alongside, news extensions provide access to RSS feeds and news data.

The `fixedincome_router` integrates sub-routers by instrument type and data category, exposing them as a cohesive domain API. Its `FixedIncomeViews` include chart views like government yield curves that customize axis, titles, and multi-country visualizations extensively.

Sources: `openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_views.py:1-177`()

---

### 4. Derivatives, ETF, Index, Currency, Crypto & Commodity Extensions

This group encompasses various remaining market data fields with dedicated extensions for:

- Derivatives (options, futures chains),
- ETFs (price, holdings),
- Indices (market indices data),
- Currencies (FX spot pairs, reference rates, snapshots),
- Cryptocurrencies (spot markets and price histories),
- Commodities pricing.

Notable routers:

- **Currency Router:** Exposes commands for searching currency pairs, retrieving official reference rates, and snapshots. It includes a `price_router` sub-router for historical currency prices.
- **Crypto Router:** Provides similar commands for cryptocurrency pairs, with a price sub-router for historical crypto prices.

```mermaid
flowchart LR
  Currency_Router["Currency Router"]
  Currency_Price["price_router (Currency Price)"]

  Crypto_Router["Crypto Router"]
  Crypto_Price["price_router (Crypto Price)"]

  Currency_Router --> Currency_Price
  Crypto_Router --> Crypto_Price
```
Sources:  
- `openbb_platform/extensions/currency/openbb_currency/currency_router.py:1-95`  
- `openbb_platform/extensions/currency/openbb_currency/price/price_router.py:1-48`  
- `openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py:1-35`  
- `openbb_platform/extensions/crypto/openbb_crypto/price/price_router.py:1-49`  

---

### 5. Analysis Extensions: Technical, Quantitative, Econometrics

These extensions provide computational transformations, technical indicators, and statistical computations on financial data rather than raw data retrieval:

- The **technical extension** covers popular technical analysis indicators like SMA, EMA, MACD, RSI, ADX, Aroon, etc., each accessible as commands producing charted results through `TechnicalViews`.
- The **econometrics extension** offers analytics such as correlation matrix charts with selectable correlation methods (Pearson, Kendall, Spearman), facilitating advanced quantitative analysis.

These routers primarily focus on data transformation, leveraging shared view modules to render specialized charts.

Sources:  
- `openbb_platform/extensions/technical/openbb_technical/technical_views.py:1-203`  
- `openbb_platform/extensions/econometrics/openbb_econometrics/econometrics_views.py:1-40`()

---

## Shared View Modules and Visualization

Each extension typically provides a **view class** to centralize reusable charting and display logic. For example:

- **EquityViews** encapsulates price histories, performance charts, and market cap visualizations.
- **EconomyViews** contains plotting utilities for macroeconomic time series.
- **FixedIncomeViews** creates yield curve visualizations.
- **TechnicalViews** generates charts for moving averages and oscillators.
- **EconometricsViews** builds statistical visualization such as correlation matrices.

Views usually convert domain-specific data structures or lists to pandas DataFrames and employ standard plotting libraries (`openbb_charting`) to output `OpenBBFigure` objects alongside serialized plot data.

This clean decoupling avoids duplication and simplifies maintenance of charting logic across commands.

---

## Summary Diagram of Router Extensions and View Modules

```mermaid
flowchart LR
  subgraph Router_Extensions [openbb_platform/extensions]
  
    subgraph Equity_Extension
      equity_router["equity_router (Router)"]
      equity_views["EquityViews (view module)"]
    end

    subgraph Economy_Extension
      economy_router["economy_router"]
      economy_views["EconomyViews"]
    end

    subgraph FixedIncome_Extension
      fixedincome_router["fixedincome_router"]
      fixedincome_views["FixedIncomeViews"]
    end

    subgraph Currency_Extension
      currency_router["currency_router"]
      currency_price_router["price_router"]
    end

    subgraph Crypto_Extension
      crypto_router["crypto_router"]
      crypto_price_router["price_router"]
    end

    subgraph Technical_Extension
      technical_router["technical_router"]
      technical_views["TechnicalViews"]
    end

    subgraph Econometrics_Extension
      econometrics_router["econometrics_router"]
      econometrics_views["EconometricsViews"]
    end

  end

  equity_router -. exposes commands .-> equity_views
  economy_router -. exposes commands .-> economy_views
  fixedincome_router -. exposes commands .-> fixedincome_views
  currency_router --> currency_price_router
  crypto_router --> crypto_price_router
  technical_router -. exposes commands .-> technical_views
  econometrics_router -. exposes commands .-> econometrics_views
```

---

## How Router Extensions Fit into the Platform

Router extensions serve as the **primary domain-specific API layer** in the OpenBB Open Data Platform (ODP). They are tightly integrated with core platform components:

- **Core Query/Execution Framework:** `Query` objects abstract the data request, `OBBject` wraps results.
- **Provider Framework:** Assigns data sources for fetching financial data.
- **Command Execution Pipeline:** Handles parameters construction, authentication, caching, and invocation.
- **Charting Infrastructure:** `openbb_charting` utilities render domain-specific visualization.

This layering enables clients and developers to access harmonized domain data and analytics across asset classes through well-structured, self-contained modules.

---

## Navigating to Child Pages

For detailed technical information, command listings, and advanced usage, consult the dedicated child pages covering each data domain extension:

- [Equity Extension](#3.1) — Complete overview of equity sub-routers, specific commands (fundamental, ownership, price, etc.), and integration tests.
- [Economy Extension](#3.2) — Deep dive into macroeconomic commands, GDP/shipping/survey subrouters, and provider-backed endpoints.
- [Fixed Income & News Extensions](#3.3) — Detailed routers for government and corporate bonds, yield curves, and news/RSS integration.
- [Derivatives, ETF, Index, Currency, Crypto & Commodity](#3.4) — Coverage of other market-data routers including options, ETFs, FX, crypto, and commodities.
- [Analysis Extensions: Technical, Quantitative, Econometrics](#3.5) — Exploration of computational routers performing data transformations and statistical analyses.

---

_By partitioning the platform into clearly scoped routers, reusable view modules, and clean domain boundaries, OpenBB offers a scalable and extensible architecture for comprehensive financial data acquisition and analysis._

---

**Sources:**

- `openbb_platform/extensions/equity/openbb_equity/equity_router.py:1-115`  
- `openbb_platform/extensions/equity/openbb_equity/equity_views.py:1-89`  
- `openbb_platform/extensions/economy/openbb_economy/economy_views.py:1-178`  
- `openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_views.py:1-177`  
- `openbb_platform/extensions/currency/openbb_currency/currency_router.py:1-95`  
- `openbb_platform/extensions/currency/openbb_currency/price/price_router.py:1-48`  
- `openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py:1-35`  
- `openbb_platform/extensions/crypto/openbb_crypto/price/price_router.py:1-49`  
- `openbb_platform/extensions/technical/openbb_technical/technical_views.py:1-203`  
- `openbb_platform/extensions/econometrics/openbb_econometrics/econometrics_views.py:1-40`()

---

# Page: Equity Extension

# Equity Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/provider/standard_models/calendar_events.py](openbb_platform/core/openbb_core/provider/standard_models/calendar_events.py)
- [openbb_platform/core/openbb_core/provider/standard_models/company_filings.py](openbb_platform/core/openbb_core/provider/standard_models/company_filings.py)
- [openbb_platform/core/openbb_core/provider/standard_models/compare_company_facts.py](openbb_platform/core/openbb_core/provider/standard_models/compare_company_facts.py)
- [openbb_platform/core/openbb_core/provider/standard_models/latest_financial_reports.py](openbb_platform/core/openbb_core/provider/standard_models/latest_financial_reports.py)
- [openbb_platform/core/openbb_core/provider/standard_models/revenue_business_line.py](openbb_platform/core/openbb_core/provider/standard_models/revenue_business_line.py)
- [openbb_platform/core/openbb_core/provider/standard_models/revenue_geographic.py](openbb_platform/core/openbb_core/provider/standard_models/revenue_geographic.py)
- [openbb_platform/extensions/equity/integration/test_equity_api.py](openbb_platform/extensions/equity/integration/test_equity_api.py)
- [openbb_platform/extensions/equity/integration/test_equity_python.py](openbb_platform/extensions/equity/integration/test_equity_python.py)
- [openbb_platform/extensions/equity/openbb_equity/calendar/calendar_router.py](openbb_platform/extensions/equity/openbb_equity/calendar/calendar_router.py)
- [openbb_platform/extensions/equity/openbb_equity/compare/compare_router.py](openbb_platform/extensions/equity/openbb_equity/compare/compare_router.py)
- [openbb_platform/extensions/equity/openbb_equity/discovery/discovery_router.py](openbb_platform/extensions/equity/openbb_equity/discovery/discovery_router.py)
- [openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py](openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py)
- [openbb_platform/providers/sec/openbb_sec/__init__.py](openbb_platform/providers/sec/openbb_sec/__init__.py)
- [openbb_platform/providers/sec/openbb_sec/models/company_filings.py](openbb_platform/providers/sec/openbb_sec/models/company_filings.py)
- [openbb_platform/providers/sec/openbb_sec/models/compare_company_facts.py](openbb_platform/providers/sec/openbb_sec/models/compare_company_facts.py)
- [openbb_platform/providers/sec/openbb_sec/models/latest_financial_reports.py](openbb_platform/providers/sec/openbb_sec/models/latest_financial_reports.py)
- [openbb_platform/providers/sec/openbb_sec/utils/form4.py](openbb_platform/providers/sec/openbb_sec/utils/form4.py)
- [openbb_platform/providers/sec/openbb_sec/utils/frames.py](openbb_platform/providers/sec/openbb_sec/utils/frames.py)
- [openbb_platform/providers/sec/tests/record/http/test_sec_fetchers/test_sec_latest_financial_reports_fetcher_urllib3_v2.yaml](openbb_platform/providers/sec/tests/record/http/test_sec_fetchers/test_sec_latest_financial_reports_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/sec/tests/test_sec_fetchers.py](openbb_platform/providers/sec/tests/test_sec_fetchers.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/company_filings.py](openbb_platform/providers/tmx/openbb_tmx/models/company_filings.py)

</details>





The Equity Extension within the OpenBB Open Data Platform (ODP) provides a comprehensive domain-specific router and sub-routers framework focused on equity market data. This extension exposes various data endpoints relating to equities through a modular router system, enabling access to fundamental data, ownership information, price history, earnings estimates, calendar events, discovery tools, comparison analytics, and short interest data. Integration tests ensure the correctness and stability of all functionality through both Python interface and API-level validations.

---

## Purpose and Scope

The Equity Extension is implemented in the `openbb_platform/extensions/equity` directory and exposes the `equity_router` as the main entrypoint. This router aggregates several sub-routers, each specialized in a specific aspect of equity-related data:

- **fundamental**: Company financial statements and growth measures
- **ownership**: Ownership data and insider trading
- **price**: Stock price history and related metrics
- **estimates**: Earnings and analyst estimates
- **calendar**: Key corporate event calendars (earnings, dividends, splits, IPOs)
- **discovery**: Market movers, gainers, losers, and stock screening
- **compare**: Peer groups, valuation groups, and company fact comparisons
- **shorts**: Short interest metrics and filings data

The extension also includes robust sets of integration tests validating data fetches and API responses against different providers, such as FMP, Intrinio, SEC EDGAR, Nasdaq, YFinance, and others, through the Python interface and the REST API.

---

## Router Design and Implementation

### Main Router and Subrouters

The design centers on a **Router** abstraction from the core `openbb_core` package (`openbb_core.app.router.Router`), which facilitates structured command registration for API and CLI exposure. The top-level `equity_router` combines sub-routers, each instantiated as a `Router` with its own prefix, e.g., `/fundamental` or `/calendar`.

Each sub-router exports multiple commands decorated with `@router.command()`. Commands are asynchronous functions that accept standard and extra parameters, along with provider choices and command context:

- **Parameters**:
  - `provider_choices: ProviderChoices` — Specifies which data provider to use, e.g., `fmp`, `sec`.
  - `standard_params: StandardParams` — Parameters common to all commands like symbol, date ranges, limits, period.
  - `extra_params: ExtraParams` — Extension-specific parameters for additional filtering or options.
  - `cc: CommandContext` — Context object carrying metadata about the execution environment.

- **Return Type**:  
  - `OBBject` — A core container representing the data result, wrapping a standard data model or raw output.

Each command function typically creates a `Query` instance with the command parameters, and calls `OBBject.from_query()` to asynchronously obtain data from the appropriate fetcher provider based on the parameters.

---

### Example: Fundamental Router Commands

The `fundamental_router` (`openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py`) defines routes for accessing financial statement data:

```python
@router.command(
    model="BalanceSheet",
    examples=[APIEx(parameters={"symbol": "AAPL", "provider": "fmp"})],
)
async def balance(cc, provider_choices, standard_params, extra_params) -> OBBject:
    """Get the balance sheet for a given company."""
    return await OBBject.from_query(Query(**locals()))
```

This pattern repeats for commands like `balance_growth`, `cash`, `cash_growth`, `dividends`, `historical_eps`, `employee_count`, and others, each keyed to a specific standardized model allowing various data providers to serve consistent data.

---

### Data Flow and Query Execution

1. **Input**: End-user submits command parameters via CLI, Python interface, or API.
2. **Command Handler**: The appropriate router command function is invoked asynchronously with validated parameters.
3. **Query Construction**: The command constructs a `Query` object containing the command name, parameters, and context.
4. **Data Fetching**:  
   - `OBBject.from_query(Query)` calls into the provider abstraction layer.
   - The `provider` specified is used to select a concrete fetcher class.
   - The fetcher assembles provider-specific requests, calls external APIs or caches, and transforms data into standard models.
5. **Response**: The result wrapped as an `OBBject` is returned asynchronously to the caller.

---

## Equity Extension Router Architecture

```mermaid
flowchart TD
    NL["Natural Language: Equity Data Queries"]
    SubRouters["Equity Sub-Routers"]
    Cmds["Router Commands (e.g. balance, cash, earnings)"]
    QueryObj["Query Object (openbb_core.app.query.Query)"]
    OBB["OBBject (openbb_core.app.model.obbject)"]
    Fetchers["Provider Fetchers (FMP, SEC, YFinance, etc.)"]
    ProviderAPIs["External Provider APIs"]

    NL -->|User commands| SubRouters
    SubRouters --> Cmds
    Cmds -->|Creates| QueryObj
    QueryObj --> OBB
    OBB --> Fetchers
    Fetchers --> ProviderAPIs
```

This diagram illustrates how user-level equity data requests are routed through sub-routers, executed as commands, translated into query objects, and finally resolved via concrete provider fetchers.

Sources:  
`openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py:14-39,41-80`  
`openbb_platform/extensions/equity/integration/test_equity_python.py:1-240`  
`openbb_platform/extensions/equity/integration/test_equity_api.py:1-217`  

---

## Equity Sub-Routers Overview

| Sub-router Prefix | Description                                 | Key Commands                          | File Reference                                     |
|------------------|---------------------------------------------|-------------------------------------|----------------------------------------------------|
| `/fundamental`   | Financial statements, growth, cash flow      | `balance`, `balance_growth`, `cash` | `fundamental/fundamental_router.py`                 |
| `/ownership`     | Ownership and insider trading data           | various commands (not fully shown)   | `ownership/ownership_router.py` (not shown)         |
| `/price`         | Price history and market data                 | commands for price quotes etc.       | `price/price_router.py` (not shown)                  |
| `/estimates`     | Earnings estimates and analyst stats          | commands for EPS forecasts            | `estimates/estimates_router.py` (not shown)          |
| `/calendar`      | Corporate event calendars (earnings, dividends) | `earnings`, `dividend`, `splits`    | `calendar/calendar_router.py`                         |
| `/discovery`     | Market movers, gainers, losers, screenings    | `gainers`, `losers`, `active`, etc. | `discovery/discovery_router.py`                       |
| `/compare`       | Peer group comparisons and company fact groups | `peers`, `groups`, `company_facts`  | `compare/compare_router.py`                           |
| `/shorts`        | Short interest and filings data                | commands related to short sellers    | `shorts/shorts_router.py` (not shown)                 |

Each router encapsulates domain-specific commands, which are presented uniformly to the core execution layer.

Source:  
`openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py:14-152`  
`openbb_platform/extensions/equity/openbb_equity/discovery/discovery_router.py:14-182`  
`openbb_platform/extensions/equity/openbb_equity/compare/compare_router.py:14-104`  
`openbb_platform/extensions/equity/openbb_equity/calendar/calendar_router.py:14-139`

---

## Integration Testing

### Python Interface Integration Tests

Located at `openbb_platform/extensions/equity/integration/test_equity_python.py`, these tests use the `pytest` framework and a `pytest` fixture to access the `OBBject` interface from the `openbb` package. The tests call various equity extension commands with multiple parameter sets, verifying that the returned results are of the expected type (`OBBject`) and contain non-empty data.

Example test snippet for fundamental balance sheet:

```python
@pytest.mark.parametrize(
    "params",
    [
        ({"symbol": "AAPL", "period": "annual", "limit": 12}),
        ({"provider": "intrinio", "symbol": "AAPL", "period": "quarter", "fiscal_year": 2014, "limit": 2}),
        ({"symbol": "AAPL", "period": "annual", "limit": 12, "provider": "fmp"}),
        # More param variations...
    ],
)
@pytest.mark.integration
def test_equity_fundamental_balance(params, obb):
    result = obb.equity.fundamental.balance(**params)
    assert result
    assert isinstance(result, OBBject)
    assert len(result.results) > 0
```

Multiple parameterizations and endpoint variations are tested similarly across fundamental, calendar, and other sub-router commands.

### API Integration Tests

The API integration tests (`openbb_platform/extensions/equity/integration/test_equity_api.py`) perform HTTP requests against the running OpenBB API server. They include authentication headers and test endpoints such as `/api/v1/equity/fundamental/balance` with similar parameter sets in the URL query string.

The tests assert that the responses are proper HTTP responses with status code 200, indicating success:

```python
@pytest.mark.integration
def test_equity_fundamental_balance(params, headers):
    query_str = get_querystring(params, [])
    url = f"http://0.0.0.0:8000/api/v1/equity/fundamental/balance?{query_str}"
    result = requests.get(url, headers=headers, timeout=10)
    assert isinstance(result, requests.Response)
    assert result.status_code == 200
```

These tests cover multiple commands and providers, ensuring end-to-end correctness of the API surface exposed by the equity extension.

---

## Integration Test Data Flow

```mermaid
sequenceDiagram
    participant PyTest as pytest (Integration Tests)
    participant OBB as OBBject (equity interface)
    participant Router as Equity Router & Commands
    participant Provider as Data Fetchers (FMP, SEC, etc.)
    participant API as External APIs

    PyTest->>OBB: call equity function (e.g. balance())
    OBB->>Router: route command with parameters
    Router->>Provider: fetch data based on provider choice
    Provider->>API: external provider API request
    API->>Provider: return provider data
    Provider->>Router: process and wrap data in models
    Router->>OBB: returns OBBject with results
    OBB->>PyTest: return result
```

This depicts the flow from an integration test invocation through the equity extension layers down to external provider API calls, and back.

Sources:  
`openbb_platform/extensions/equity/integration/test_equity_python.py:1-240`  
`openbb_platform/extensions/equity/integration/test_equity_api.py:1-217`

---

## SEC Provider Integration

The SEC (Securities and Exchange Commission) data provider is tightly integrated as one of the primary sources for equity filings and ownership data. It is implemented in the `openbb_platform/providers/sec/openbb_sec` package and registered in the provider registry with a comprehensive set of fetchers for different SEC data types, such as company filings, insider trading, form 13F, and more.

The equity extension leverages these fetchers to realize sub-router commands such as fundamental filings discovery and insider ownership.

For example, the `SecCompanyFilingsFetcher` implements fetching and transforming SEC EDGAR company filings data:

```python
class SecCompanyFilingsFetcher(Fetcher[SecCompanyFilingsQueryParams, list[SecCompanyFilingsData]]):
    """SEC Company Filings Fetcher."""

    @staticmethod
    def transform_query(params: dict[str, Any]) -> SecCompanyFilingsQueryParams:
        return SecCompanyFilingsQueryParams(**params)

    @staticmethod
    async def aextract_data(...):
        # Async extract data implementation invoking SEC's EDGAR endpoints
```

This fetcher utilizes well-defined query parameter classes and standard output data models, normalizing raw SEC filings into the platform's expected domain objects. The SEC provider is registered with a large dictionary of fetchers covering numerous SEC data aspects, including filings, insider trading, institutional holdings, and advisory-related data.

Sources:  
`openbb_platform/providers/sec/openbb_sec/models/company_filings.py:1-204`  
`openbb_platform/providers/sec/openbb_sec/__init__.py:70-133`  
`openbb_platform/extensions/equity/openbb_equity/discovery/discovery_router.py:169-182`  

---

## Natural Language to Code Entity Mapping

Below is a diagram bridging natural language concepts of equity data requests to their code entities within the Equity Extension.

```mermaid
graph TD
    NL_Requests["User Request: Query equity data"]
    EquityRouter["Router: equity_router"]
    SubRouters["Sub-Routers: fundamental, calendar, compare, discovery, ..."]
    Cmds["Commands: balance(), peers(), dividend(), gainers(), company_facts()"]
    Query["Query Object (openbb_core.app.query.Query)"]
    OBBject["OBBject (openbb_core.app.model.obbject)"]
    Providers["Fetchers (FMP, SEC, YFinance, Intrinio, Nasdaq)"]
    ExternalAPIs["External Data APIs"]

    NL_Requests --> EquityRouter
    EquityRouter --> SubRouters
    SubRouters --> Cmds
    Cmds --> Query
    Query --> OBBject
    OBBject --> Providers
    Providers --> ExternalAPIs
```

This visualization clarifies how a user's conceptual equity request flows through the command router infrastructure down to external data fetchers.

Sources:  
`openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py:14-80`  
`openbb_platform/extensions/equity/openbb_equity/compare/compare_router.py:14-104`  
`openbb_platform/extensions/equity/openbb_equity/calendar/calendar_router.py:14-139`  
`openbb_platform/extensions/equity/openbb_equity/discovery/discovery_router.py:14-182`

---

## Equity Extension Summary

- **Modular equity domain** router exposes commands using standardized parameter sets.
- Sub-routers provide functional separation for **fundamental data, ownership, price, estimates, calendar events, discovery, comparisons, and shorts**.
- Commands query the **OBBject data model**, constructed asynchronously and integrating multiple data providers transparently.
- **Extensive integration tests** cover Python interface calls and REST API endpoints, ensuring data correctness and API reliability.
- Integrates with major **third-party providers**, including the comprehensive SEC filings provider for regulatory datasets.
- Designed to seamlessly scale and incorporate new sub-routers and commands as equity data domain evolves.

This design and implementation pattern exemplifies how the OpenBB ODP platform enables flexible, extensible, and reliable domain-specific data services built on core abstractions.

---

## References to Source Files

- `openbb_platform/extensions/equity/openbb_equity/fundamental/fundamental_router.py:14-152`  
- `openbb_platform/extensions/equity/openbb_equity/calendar/calendar_router.py:14-139`  
- `openbb_platform/extensions/equity/openbb_equity/discovery/discovery_router.py:14-182`  
- `openbb_platform/extensions/equity/openbb_equity/compare/compare_router.py:14-104`  
- `openbb_platform/extensions/equity/integration/test_equity_python.py:1-240`  
- `openbb_platform/extensions/equity/integration/test_equity_api.py:1-217`  
- `openbb_platform/providers/sec/openbb_sec/__init__.py:70-133`  
- `openbb_platform/providers/sec/openbb_sec/models/company_filings.py:1-204`

---

# Page: Economy Extension

# 3.2 Economy Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/provider/standard_models/gdp_real.py](openbb_platform/core/openbb_core/provider/standard_models/gdp_real.py)
- [openbb_platform/core/openbb_core/provider/standard_models/non_farm_payrolls.py](openbb_platform/core/openbb_core/provider/standard_models/non_farm_payrolls.py)
- [openbb_platform/extensions/economy/integration/test_economy_api.py](openbb_platform/extensions/economy/integration/test_economy_api.py)
- [openbb_platform/extensions/economy/integration/test_economy_python.py](openbb_platform/extensions/economy/integration/test_economy_python.py)
- [openbb_platform/extensions/economy/openbb_economy/economy_router.py](openbb_platform/extensions/economy/openbb_economy/economy_router.py)
- [openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py](openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py)
- [openbb_platform/extensions/economy/openbb_economy/survey/survey_router.py](openbb_platform/extensions/economy/openbb_economy/survey/survey_router.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/__init__.py](openbb_platform/providers/federal_reserve/openbb_federal_reserve/__init__.py)
- [openbb_platform/providers/federal_reserve/tests/test_federal_reserve_fetchers.py](openbb_platform/providers/federal_reserve/tests/test_federal_reserve_fetchers.py)
- [openbb_platform/providers/fred/openbb_fred/__init__.py](openbb_platform/providers/fred/openbb_fred/__init__.py)
- [openbb_platform/providers/fred/tests/record/http/test_fred_fetchers/test_fred_manufacturing_outlook_ny_fetcher_urllib3_v2.yaml](openbb_platform/providers/fred/tests/record/http/test_fred_fetchers/test_fred_manufacturing_outlook_ny_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/fred/tests/record/http/test_fred_fetchers/test_fred_non_farm_payrolls_fetcher_urllib3_v2.yaml](openbb_platform/providers/fred/tests/record/http/test_fred_fetchers/test_fred_non_farm_payrolls_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/fred/tests/test_fred_fetchers.py](openbb_platform/providers/fred/tests/test_fred_fetchers.py)
- [openbb_platform/providers/oecd/openbb_oecd/__init__.py](openbb_platform/providers/oecd/openbb_oecd/__init__.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/house_price_index.py](openbb_platform/providers/oecd/openbb_oecd/models/house_price_index.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/share_price_index.py](openbb_platform/providers/oecd/openbb_oecd/models/share_price_index.py)
- [openbb_platform/providers/oecd/openbb_oecd/utils/constants.py](openbb_platform/providers/oecd/openbb_oecd/utils/constants.py)
- [openbb_platform/providers/oecd/tests/test_oecd_fetchers.py](openbb_platform/providers/oecd/tests/test_oecd_fetchers.py)

</details>



The Economy Extension within OpenBB Platform provides routing commands and data accessors dedicated to economic data. This extension exposes a set of routers centrally located under the `economy_router`, which includes dedicated subrouters for GDP, shipping, and surveys. It supports key economic indicators such as Consumer Price Index (CPI), risk premiums, balance of payments, and detailed FRED, Federal Reserve, OECD, and IMF data endpoints.

This page describes the implementation, data flow, key functions, classes, and the integration of data providers backing the Economy Extension.

---

## Purpose and Scope

The Economy Extension is designed to provide programmatic access to a wide array of economic datasets from various global and regional providers. It:

- Offers domain-specific routers with commands for fetching economic data.
- Supports indicators like GDP (nominal, real, forecast), CPI, economic calendars, and risk premiums.
- Integrates data from authoritative sources such as FRED (Federal Reserve Economic Data), OECD, Federal Reserve, IMF, and others.
- Provides API examples and CLI command examples to interact with economic data.
- Supports async access of data with consistent metadata models (`OBBject`).

This is a technical leaf-page focused on the router, its commands, subrouters, and provider usage within this extension.

---

## Architecture Overview

The Economy Extension is organized as a set of routers and subrouters inside the `openbb_economy` extension namespace. It exposes:

- **`economy_router`**: The root router for economic data commands.
- **Subrouters**: Dedicated routers for `gdp`, `shipping`, and `survey`.
- Various commands for indicators like calendar events, CPI, risk premium, balance of payments, and FRED-backed endpoints (series, release tables, searches).
- Uses the OpenBB core abstractions such as `CommandContext`, `Query`, `OBBject` (the standard result wrapper), and typed parameter models (`ProviderChoices`, `StandardParams`, `ExtraParams`).

**Data providers** such as FRED, OECD, Federal Reserve, IMF, and others supply content through fetchers. Each provider exposes a `Provider` class with a dictionary `fetcher_dict` mapping the entity names to fetcher implementations.

---

## Router and Subrouters

### economy_router (Root Router)

The main entry point is the `economy_router` defined in `openbb_platform/extensions/economy/openbb_economy/economy_router.py`. It is a `Router` class instance with no prefix implying base commands are at `/`.

The root router includes three subrouters:

- `gdp_router` (`/gdp` prefix)
- `shipping_router` (`/shipping` prefix)
- `survey_router` (`/survey` prefix)

Each subrouter groups related API commands.

The router declares commands with metadata:

- **Models**: e.g., `"EconomicCalendar"`, `"ConsumerPriceIndex"`, `"RiskPremium"`, `"FredSearch"`, `"FredSeries"`, etc.
- **Examples**: Both REST API examples (`APIEx`) and Python usage samples (`PythonEx`) demonstrate usage.
- **Parameters**: Typed input parameters (`ProviderChoices`, `StandardParams`, `ExtraParams`) allow provider selection, date ranges, and other filters.
- **Return Type**: Always returns an `OBBject` asynchronously using the `Query` abstraction.

**Command implementation:** Each command calls `OBBject.from_query(Query(**locals()))`, passing the local variables including parameters to dynamically create a query representing the request.

Example commands on root router:

- `calendar()`: Fetch upcoming or historical economic calendar events.
- `cpi()`: Get Consumer Price Index data by country.
- `risk_premium()`: Get market risk premium by country.
- `balance_of_payments()`: Access balance of payments reports.
- FRED-related endpoints like `fred_search()`, `fred_series()`, `fred_release_table()`.

#### Code Snippet from `economy_router.py`
```python
@router.command(
    model="EconomicCalendar",
    examples=[
        APIEx(parameters={"provider": "fmp"}),
        APIEx(parameters={"provider": "fmp", "start_date": "2020-03-01", "end_date": "2020-03-31"}),
        APIEx(description="By default, the calendar will be forward-looking.", parameters={"provider": "nasdaq"}),
    ],
)
async def calendar(
    cc: CommandContext,
    provider_choices: ProviderChoices,
    standard_params: StandardParams,
    extra_params: ExtraParams,
) -> OBBject:
    """Get the upcoming, or historical, economic calendar of global events."""
    return await OBBject.from_query(Query(**locals()))
```
*Located at `openbb_platform/extensions/economy/openbb_economy/economy_router.py:34-62`*

---

### Subrouters

#### GDP Router (`gdp_router`)

Prefix: `/gdp`

Contains commands for:

- `forecast()`: Fetch forecasted GDP data.
- `nominal()`: Fetch nominal GDP data.
- `real()`: Fetch real GDP data.

Each command supports multi-country, frequency, units, and provider options.

Example:

```python
@router.command(
    model="GdpForecast",
    examples=[
        APIEx(parameters={"provider": "oecd"}),
        APIEx(parameters={"country": "united_states,germany,france", "frequency": "annual", "units": "capita", "provider": "oecd"}),
    ],
)
async def forecast(
    cc: CommandContext,
    provider_choices: ProviderChoices,
    standard_params: StandardParams,
    extra_params: ExtraParams,
) -> OBBject:
    """Get Forecasted GDP Data."""
    return await OBBject.from_query(Query(**locals()))
```
*Located at `openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py:17-38`*

#### Shipping Router (`shipping_router`)

Prefix: `/shipping`

(Not fully shown but analogously implemented with commands related to shipping indicators.)

#### Survey Router (`survey_router`)

Prefix: `/survey`

Provides commands for accessing various economic surveys, such as:

- `bls_series()`: Time series for BLS series IDs.
- `bls_search()`: Search BLS surveys by category and keywords.
- `sloos()`: Senior Loan Officers Opinion Survey.
- `university_of_michigan()`: Consumer sentiment and inflation expectations surveys.
- Other regional surveys (e.g. manufacturing outlooks, nonfarm payrolls).

All commands follow the same async pattern returning `OBBject`s from queries.

---

## Key Concepts

### OBBject and Query

- **`OBBject`** is the standard wrapper for any result returned from an economy command. It contains metadata and data results.
- **`Query`** encapsulates the command parameters and fetcher/provider information for querying.
- Commands use `OBBject.from_query(Query(**locals()))` to asynchronously run the query and fetch results.

### Command Parameters

- `ProviderChoices`: Specifies which data provider to use (e.g., "fred", "oecd", "federal_reserve", "imf").
- `StandardParams`: Common parameters such as date ranges, country, frequency.
- `ExtraParams`: Domain-specific additional params like `transform`, `report_type`, `limit`.

---

## Provider Integration

The Economy Extension relies on multiple providers housed in `openbb_platform/providers/`:

### FRED Provider (`openbb_fred`)

Provides rich economic data with many fetchers for CPI, balance of payments, manufacturing outlook, survey data, releases, series, etc.  
The provider is registered with a dictionary mapping economic concepts to fetcher classes.  
It uses internal logic to expose standard keys if `openbb_economy` is installed, else fallback aliases.

Example snippet from `openbb_fred/__init__.py`:

```python
def _key(standard: str, alias: str, installed: bool) -> str:
    return standard if installed else alias

fred_provider = Provider(
    name="fred",
    ...
    fetcher_dict={
        _key("BalanceOfPayments", "FredBalanceOfPayments", ECONOMY_INSTALLED): FredBalanceOfPaymentsFetcher,
        _key("ConsumerPriceIndex", "FredConsumerPriceIndex", ECONOMY_INSTALLED): FREDConsumerPriceIndexFetcher,
        ...
    },
    ...
)
```

### OECD Provider (`openbb_oecd`)

Accesses OECD data via SDMX REST API. Covers dataflows like GDP, CPI, unemployment, interest rates, etc.  
Implements a similar `_key()` logic to conditionally alias fetchers depending on extension installation.

Example snippet from `openbb_oecd/__init__.py`:

```python
def _key(standard: str, oecd_alias: str) -> str:
    return standard if ECONOMY_INSTALLED else oecd_alias

oecd_provider = Provider(
    name="oecd",
    ...
    fetcher_dict={
        _key("AvailableIndicators", "AvailableOecdIndicators"): OecdAvailableIndicatorsFetcher,
        _key("GdpNominal", "OecdGdpNominal"): OECDGdpNominalFetcher,
        ...
    },
    ...
)
```

### Federal Reserve Provider

Offers many fetchers for treasury rates, money measures, inflation expectations, FOMC documents, and regional surveys sourced from Federal Reserve data systems.

### Other Providers

Additional data providers such as IMF, BLS, TradingEconomics, FMP, NASDAQ contribute data accessed through the economy router commands by selecting the appropriate `provider` parameter.

---

## Data Flow Diagram

```mermaid
flowchart TD
    NL["Natural Language Command / CLI / API call"] --> RouterCmd["economy_router or subrouter command"]
    RouterCmd --> QueryObj["Construct Query(**locals())"]
    QueryObj --> OBBObj["Run OBBject.from_query(Query)"]
    OBBObj --> DataFetch["Invoke Provider Fetcher"]
    
    DataFetch -->|Provider lookup (e.g., 'fred', 'oecd', 'federal_reserve')| Provider["Provider Registry"]
    Provider --> FetcherCls["Fetcher Class in Provider module"]
    FetcherCls --> DataSrc["External Data Source API"]
    DataSrc --> FetcherCls
    FetcherCls --> DataFetch
    
    DataFetch --> OBBObj
    OBBObj --> RouterCmd
    RouterCmd --> Client["Return to CLI / API / Desktop UI / MCP"]
```

**Explanation:**  
A user issues a natural language command or an API call to an economy extension router command (e.g., `economy.calendar()`). The router creates a `Query` object with command parameters. The async `OBBject.from_query()` triggers a fetch operation via the appropriate provider's fetcher class, which requests data from an external API or data source such as FRED or OECD. The fetched data is wrapped into an `OBBject` and returned to the client interface.

Sources:  
- `openbb_platform/extensions/economy/openbb_economy/economy_router.py:1-203`  
- `openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py:1-82`  
- `openbb_platform/providers/fred/openbb_fred/__init__.py:1-152`  
- `openbb_platform/providers/oecd/openbb_oecd/__init__.py:1-59`  

---

## Mapping Natural Language Commands to Code Entities

```mermaid
graph TD
    NL_Calendar["Get Economic Calendar"] --> Cmd_calendar["calendar() @ economy_router"]
    NL_CPI["Fetch CPI Data for Country"] --> Cmd_cpi["cpi() @ economy_router"]
    NL_RiskPremium["Market Risk Premium"] --> Cmd_risk["risk_premium() @ economy_router"]
    NL_GDPForecast["GDP Forecasts"] --> Cmd_gdp_forecast["forecast() @ gdp_router"]
    NL_GDPNominal["Nominal GDP"] --> Cmd_gdp_nominal["nominal() @ gdp_router"]
    NL_GDPReal["Real GDP"] --> Cmd_gdp_real["real() @ gdp_router"]
    NL_BalancePayments["Balance of Payments Reports"] --> Cmd_balance["balance_of_payments() @ economy_router"]
    NL_FREDSearch["Search FRED Series"] --> Cmd_fred_search["fred_search() @ economy_router"]
    NL_FREDSeries["Get FRED Series Data"] --> Cmd_fred_series["fred_series() @ economy_router"]
    NL_SurveyBLS["Get BLS Series"] --> Cmd_bls_series["bls_series() @ survey_router"]
    NL_SurveySLOOS["Senior Loan Officers Opinion Survey"] --> Cmd_sloos["sloos() @ survey_router"]
```

**Explanation:**  
Each natural language intent maps precisely to a method on one of the economy extension routers. For example, the "Get Economic Calendar" intent maps to the `calendar()` async function defined on the root `economy_router`. GDP-related intents fall under the `/gdp` subrouter's commands.

Sources:  
- `openbb_platform/extensions/economy/openbb_economy/economy_router.py`  
- `openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py`  
- `openbb_platform/extensions/economy/openbb_economy/survey/survey_router.py`  

---

## Key Classes and Functions

| Class / Function          | Location (file:lines)                                     | Description                                                                                      |
|--------------------------|-----------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| `Router`                 | Core OpenBB framework                                     | Base class for API command routers, handling registration and dispatch of commands.              |
| `economy_router`         | `openbb_platform/extensions/economy/openbb_economy/economy_router.py:19-203` | Root router for economy domain; includes subrouters and root commands.                           |
| `gdp_router`             | `openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py:14-82` | Subrouter with GDP-related commands (forecast, nominal, real).                                   |
| `survey_router`          | `openbb_platform/extensions/economy/openbb_economy/survey/survey_router.py:14-213` | Subrouter with economy survey-related commands (BLS series, SLOOS, University of Michigan, etc.) |
| `OBBject.from_query()`   | Core OpenBB model (`openbb_core/app/model/obbject.py`)    | Asynchronously executes the Query and returns a rich data container with results & metadata.     |
| `Query`                  | Core OpenBB model (`openbb_core/app/query.py`)            | Wraps command parameters and service calls into an executable request object.                     |
| Providers (`fred_provider`, `oecd_provider`) | `openbb_platform/providers/<provider>/openbb_<provider>/__init__.py` | Map fetcher names to fetcher implementations; handle provider-specific data accesses.             |
| Fetcher classes          | Provider-specific modules                                  | Implement the data retrieval logic from external economic data sources or APIs.                   |

---

## Data Provider Registration and Selection

The Economy Extension uses provider registrations with fetchers keyed by economic entity names. They manage both standard (extension-native) keys and fallback aliases (for interoperability with other extensions).

Example from FRED provider initialization (`openbb_fred/__init__.py`):

```python
def _key(standard: str, alias: str, installed: bool) -> str:
    """Return the standard key when the extension owning it is installed, else the alias."""
    return standard if installed else alias

fred_provider = Provider(
    name="fred",
    ...
    fetcher_dict={
        _key("BalanceOfPayments", "FredBalanceOfPayments", ECONOMY_INSTALLED): FredBalanceOfPaymentsFetcher,
        _key("ConsumerPriceIndex", "FredConsumerPriceIndex", ECONOMY_INSTALLED): FREDConsumerPriceIndexFetcher,
        ...
    },
    ...
)
```

This design allows the Economy extension to resolve and use its own fetchers if loaded, or fallback to alias fetchers that might be defined in the provider package.

---

## Testing and Integration

The Economy commands have comprehensive integration tests validating their behavior with live providers and the API layer:

- `test_economy_python.py` tests economy commands directly on the `obb.economy` namespace asynchronously checking returned `OBBject`s with various providers and parameters.
- `test_economy_api.py` performs integration tests hitting the REST API endpoints served by the economy router, verifying HTTP status and response structure.
- Test cases cover different providers like `nasdaq`, `fred`, `oecd`, `fmp`, `tradingeconomics`, `econdb`.
- Parameters tested include date ranges, country filters, frequency, transforms, report types, and more.

These tests ensure command correctness, provider integration, CLI to API parity, and data integrity.

---

## Summary

The Economy Extension is a sophisticated module in the OpenBB Platform that centralizes economic data fetching through a clearly structured router hierarchy and powered by multiple industry-standard data providers. Its use of core abstractions like `Router`, `Query`, and `OBBject` ensures clean separation of concerns and extensibility. The data flow involves translation of user- or API-initiated queries into provider fetches that source from external data repositories or APIs like FRED, OECD, and Federal Reserve. Strong automated integration tests guarantee reliability across the extension's spectrum of commands.

---

# Appendix: Source File References

- Economy Router and commands:  
  `openbb_platform/extensions/economy/openbb_economy/economy_router.py:1-203`  
- GDP Subrouter:  
  `openbb_platform/extensions/economy/openbb_economy/gdp/gdp_router.py:1-82`  
- Survey Subrouter:  
  `openbb_platform/extensions/economy/openbb_economy/survey/survey_router.py:1-213`  
- FRED Provider Registration:  
  `openbb_platform/providers/fred/openbb_fred/__init__.py:1-152`  
- OECD Provider Registration:  
  `openbb_platform/providers/oecd/openbb_oecd/__init__.py:1-59`  
- Economy Integration Tests (Python & API):  
  - `openbb_platform/extensions/economy/integration/test_economy_python.py:1-248`  
  - `openbb_platform/extensions/economy/integration/test_economy_api.py:1-224`

---

This completes the technical documentation for section 3.2 "Economy Extension" of the OpenBB Open Data Platform.

---

# Page: Fixed Income & News Extensions

# Fixed Income & News Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/provider/standard_models/bond_indices.py](openbb_platform/core/openbb_core/provider/standard_models/bond_indices.py)
- [openbb_platform/extensions/derivatives/openbb_derivatives/futures/futures_router.py](openbb_platform/extensions/derivatives/openbb_derivatives/futures/futures_router.py)
- [openbb_platform/extensions/fixedincome/integration/test_fixedincome_api.py](openbb_platform/extensions/fixedincome/integration/test_fixedincome_api.py)
- [openbb_platform/extensions/fixedincome/integration/test_fixedincome_python.py](openbb_platform/extensions/fixedincome/integration/test_fixedincome_python.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/corporate/corporate_router.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/corporate/corporate_router.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/government/government_router.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/government/government_router.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/rate/rate_router.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/rate/rate_router.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/spreads/spreads_router.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/spreads/spreads_router.py)
- [openbb_platform/extensions/news/integration/test_news_api.py](openbb_platform/extensions/news/integration/test_news_api.py)
- [openbb_platform/extensions/news/integration/test_news_python.py](openbb_platform/extensions/news/integration/test_news_python.py)
- [openbb_platform/extensions/news/openbb_news/news_router.py](openbb_platform/extensions/news/openbb_news/news_router.py)
- [openbb_platform/providers/ecb/openbb_ecb/__init__.py](openbb_platform/providers/ecb/openbb_ecb/__init__.py)
- [openbb_platform/providers/ecb/tests/test_ecb_fetchers.py](openbb_platform/providers/ecb/tests/test_ecb_fetchers.py)
- [openbb_platform/providers/fred/openbb_fred/models/bond_indices.py](openbb_platform/providers/fred/openbb_fred/models/bond_indices.py)

</details>



This section details the **Fixed Income** and **News** domain extensions within the OpenBB Open Data Platform (ODP). These extensions implement routers that expose financial market fixed income data and news RSS feed endpoints respectively, integrating various sub-routers and provider fetchers. The page covers the architecture, key classes and functions, data flow, and includes illustrative Mermaid diagrams to connect natural language concepts with their code counterparts.

---

## Purpose and Scope

The Fixed Income & News Extensions serve as domain-specific routers in the ODP, making fixed income market data and financial news accessible via unified API endpoints and Python interface commands.

- **Fixed Income Extension**: Provides access to government bonds, corporate bonds, interest rates, spreads, yield curves, bond indices, and mortgage indices through multiple sub-routers (`government`, `corporate`, `rate`, `spreads`) that organize the domain functionality logically.
- **News Extension**: Exposes global and company-specific financial news data, including RSS feed sources and articles.

The extensions leverage the common ODP patterns of `Router`, `CommandContext`, `StandardParams`, `ProviderChoices`, `ExtraParams`, and `Query` objects to fetch data via underlying providers, wrapping results into `OBBject` containers.

---

## 1. Fixed Income Extension Structure and Implementation

### 1.1 Router Composition

The main fixed income router aggregates subdomain routers, delegating commands relevant to each area:

- **Government Router**: For government security data (e.g., treasury rates, auctions, yield curves).
- **Corporate Router**: For corporate bond data (e.g., HQM curve, spot rates, bond prices).
- **Rate Router**: Covers various interest rates (e.g., SOFR, ESTR, SONIA, Ameribor).
- **Spreads Router**: Includes spread data and indices used in fixed income markets.

The aggregation is done by including the sub-routers into the main fixed income router. This modular design enables clean separation of responsibilities and maintainability.

```python
# Inclusion of sub-routers in fixedincome_router.py
router.include_router(rate_router)
router.include_router(spreads_router)
router.include_router(government_router)
router.include_router(corporate_router)
```
These lines appear in `openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py` [openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py:14-23]()

### 1.2 Command Pattern in Routers

Each router defines commands decorated with `@router.command()`. These functions accept typed parameters related to command context and provider/query options, and return asynchronously an `OBBject` instance. 

They use the `Query` class to wrap command arguments and then call `OBBject.from_query()` which drives the asynchronous data fetching process from underlying providers.

For example, the government router provides a `yield_curve` command:

```python
@router.command(
    model="YieldCurve",
    examples=[
        APIEx(parameters={"provider": "federal_reserve"}),
        APIEx(parameters={"date": "2023-05-01,2024-05-01", "provider": "fmp"}),
    ]
)
async def yield_curve(
    cc: CommandContext,
    provider_choices: ProviderChoices,
    standard_params: StandardParams,
    extra_params: ExtraParams,
) -> OBBject:
    """Get yield curve data by country and date."""
    return await OBBject.from_query(Query(**locals()))
```
This pattern is consistent for all data endpoints, allowing unified interface and calling conventions.

Source: `openbb_platform/extensions/fixedincome/openbb_fixedincome/government/government_router.py:17-46`()

---

### 1.3 Government Router Details

The government router is mounted under `/government` and exposes treasury-related endpoints:

- `yield_curve`: Fetch government bond yield curve data filtered by country, date, provider, and yield curve type.
- `treasury_rates`: Access government treasury rates.
- `treasury_auctions`: Information on government treasury auctions.
- `treasury_prices`: Treasury security prices over dates.
- `tips_yields`: Current Treasury Inflation-Protected Securities yield data.
- `svensson_yield_curve`: Specialized endpoint delivering Svensson nominal yield curve parameters and smoothed yields.

Each command builds a `Query` with parameters and uses `OBBject.from_query` to asynchronously fetch and wrap the data.

Source: `openbb_platform/extensions/fixedincome/openbb_fixedincome/government/government_router.py:1-168`()

---

### 1.4 Corporate Router Details

The corporate router resides under `/corporate` and handles corporate bond datasets:

- `hqm`: High Quality Market Corporate Bond yield curve representing AAA through A rated bonds with regression factors.
- `spot_rates`: Spot rates on zero-coupon corporate bonds, useful for discounting liabilities.
- `commercial_paper`: Data on short-term promissory notes issued by corporations.
- `bond_prices`: Corporate bond price data.

Commands operate like the government router, wrapping call parameters and invoking async fetch.

Source: `openbb_platform/extensions/fixedincome/openbb_fixedincome/corporate/corporate_router.py:1-95`()

---

### 1.5 Rate and Spreads Routers

The rate router and spreads router provide endpoints for a range of interest rates and credit spreads important in fixed income markets, such as:

- SOFR (Secured Overnight Financing Rate)
- ESTR (Euro Short-Term Rate)
- SONIA (Sterling Overnight Index Average)
- Ameribor
- EFFR (Effective Federal Funds Rate)
- ECB rates

Though not shown in full, they follow the same command structure pattern, returning `OBBject`s from `Query`s.

Source references: Inclusion in main fixedincome router [openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py:14-23]()

---

### 1.6 Bond & Mortgage Indices

At the fixed income router root, two commands provide bond and mortgage indices:

- `bond_indices`: Fetches indices such as US corporate bond yield curves, high yield categories, emerging markets, and others, often sourced from FRED and similar providers.
- `mortgage_indices`: Primarily FRED-based mortgage indices including jumbo and conforming 15 and 30 year indices.

These commands enable aggregated market index data valuable for analysis and benchmarking.

Source: `openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py:26-87`()

---

## 2. News Extension Structure and Implementation

### 2.1 Router and Commands

The news router exposes endpoints under no prefix (root) and handles financial news feeds:

- `world`: Retrieves global news articles filtered by date ranges, source, provider, and search terms.
- `company`: Fetches company-specific news by symbol(s) with filters.

Commands accept parameters allowing users to customize queries by news provider or data filters. The return type is `OBBject` asynchronously loaded from query.

Example:

```python
@router.command(
    model="WorldNews",
    examples=[
        APIEx(parameters={"provider": "fmp"}),
        APIEx(parameters={"limit": 100, "provider": "intrinio"}),
        APIEx(
            description="Get news on the specified dates.",
            parameters={
                "start_date": "2024-02-01",
                "end_date": "2024-02-07",
                "provider": "intrinio",
            },
        ),
    ],
)
async def world(
    cc: CommandContext,
    provider_choices: ProviderChoices,
    standard_params: StandardParams,
    extra_params: ExtraParams,
) -> OBBject:
    """World News. Global news data."""
    return await OBBject.from_query(Query(**locals()))
```

Source: `openbb_platform/extensions/news/openbb_news/news_router.py:1-77`()

---

## 3. Data Flow and Integration Overview

Both fixed income and news extensions follow an analogous data flow pattern within the OpenBB ODP architecture:

```mermaid
flowchart LR
    I["User Input: API Call / CLI Command with Params"] --> R["Router Command (fixedincome or news)"]
    R --> Q["Construct Query Object (with CommandContext, Params)"]
    Q --> O["OBBject.from_query(Query) async fetch"]
    O --> F["Fetchers/Providers (FMP, FRED, Federal Reserve, ECB, Intrinio, Biztoc, etc.)"]
    F --> D["Data Retrieval: Financial Data / News Articles"]
    D --> P["Wrap data into OBBject Container"]
    P --> U["Return to User (API response, CLI output)"]

    style R fill:#eee,stroke:#333,stroke-width:1px
    style Q fill:#ddd,stroke:#333,stroke-width:1px
    style O fill:#ccc,stroke:#333,stroke-width:1px
```

**Explanation**: User requests via API or CLI invoke a router command. The command collects parameters and builds a `Query` that is asynchronously executed by `OBBject.from_query()`. Fetchers retrieve data from various providers (e.g. FMP, FRED, ECB) and return content which is wrapped in an `OBBject` and finally returned to the user interface.

---

## 4. Testing and Validation

Integration tests verify the correctness, connectivity, and data integrity for these extensions:

- **Fixed Income Tests**: Cover government treasury rates, various interest rates (SOFR, ESTR, SONIA, etc.), corporate bond data, and indices. Tests run against both API endpoints and Python interface commands.
- **News Tests**: Validate RSS feed listing, article fetching with and without full article bodies, and filtering by providers or outlets.

Tests employ fixtures to instantiate the OBBject interface, parameterize inputs for multiple providers and date ranges, and assert on returned data object types and content fields.

Example tests include:

- `test_fixedincome_government_treasury_rates`
- `test_fixedincome_rate_sofr`
- `test_rss_python_fetches_articles`
- `test_rss_drugs_com_fetches_full_body`

Sources:  
- Fixed Income integration: `openbb_platform/extensions/fixedincome/integration/test_fixedincome_api.py:1-217`  
- Fixed Income Python interface: `openbb_platform/extensions/fixedincome/integration/test_fixedincome_python.py:1-251`  
- News integration: `openbb_platform/extensions/news/integration/test_news_api.py:1-139`  
- News Python interface: `openbb_platform/extensions/news/integration/test_news_python.py:1-47`  

---

## 5. Code-to-Concept Diagrams

### 5.1 Fixed Income Extension: Natural Language Concepts to Code Entities

```mermaid
flowchart TD
  U["User Request: Fixed Income Data"] --> FI["fixedincome_router (Router)"]
  
  FI --> GR["government_router (/government)"]
  FI --> CR["corporate_router (/corporate)"]
  FI --> RR["rate_router (/rate)"]
  FI --> SR["spreads_router (/spreads)"]
  
  GR --> YCUR["yield_curve() command"]
  GR --> TR["treasury_rates() command"]
  GR --> TAU["treasury_auctions() command"]
  GR --> SVC["svensson_yield_curve() command"]
  
  CR --> HQM["hqm() command"]
  CR --> SPOT["spot_rates() command"]
  CR --> BPR["bond_prices() command"]
  
  RR --> SOFR["sofr() command"]
  RR --> EFFR["effr() command"]
  
  YCUR --> Q1["Query object constructed"]
  TR --> Q2["Query object constructed"]
  
  Q1 --> OBB1["OBBject.from_query() async data fetch"]
  Q2 --> OBB2["OBBject.from_query() async data fetch"]
  
  OBB1 --> PF["Provider Fetchers (FMP, FEDERAL_RESERVE, FRED, ECB, etc.)"]
  OBB2 --> PF
  
  PF --> FD["Financial Data (yield curves, rates, bond prices)"]
  
  style FI fill:#eee,stroke:#333,stroke-width:1px
  style GR fill:#ddd,stroke:#333,stroke-width:1px
  style CR fill:#ddd,stroke:#333,stroke-width:1px
  style RR fill:#ddd,stroke:#333,stroke-width:1px
  style SR fill:#ddd,stroke:#333,stroke-width:1px
  style YCUR fill:#ccc,stroke:#333
  style TR fill:#ccc,stroke:#333
```

**Description**: This diagram maps user fixed income data requests through the main `fixedincome_router` which aggregates government, corporate, rate, and spreads subrouters. Each router exposes specific commands represented by functions. These commands build `Query` objects that invoke asynchronous data fetches via `OBBject.from_query()`, reaching provider fetchers to return financial datasets.

Sources:  
`openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py:1-23`  
`openbb_platform/extensions/fixedincome/openbb_fixedincome/government/government_router.py:1-168`  
`openbb_platform/extensions/fixedincome/openbb_fixedincome/corporate/corporate_router.py:1-95`

---

### 5.2 News Extension: From User Query to News Data Entities

```mermaid
flowchart TD
  U["User Request: Financial News (world/company)"] --> NR["news_router (Router)"]
  
  NR --> WN["world() command"]
  NR --> CN["company() command"]
  
  WN --> QN["Query object constructed (filters, provider)"]
  CN --> QN
  
  QN --> OBN["OBBject.from_query() triggers async fetch"]
  OBN --> NP["News Providers (FMP, Intrinio, Tiingo, Biztoc, etc.)"]
  
  NP --> RF["Fetch RSS feeds, parse articles"]
  RF --> NA["Return News Articles wrapped in OBBject"]
  
  style NR fill:#eee,stroke:#333,stroke-width:1px
  style WN fill:#ddd,stroke:#333,stroke-width:1px
  style CN fill:#ddd,stroke:#333,stroke-width:1px
```

**Description**: The news router handles user queries for global or company-specific financial news. Commands accept filters and provider selections, construct a `Query` and use `OBBject.from_query()` to asynchronously retrieve RSS feeds and parse news articles via provider fetchers, finally wrapping results as an `OBBject`.

Sources:  
`openbb_platform/extensions/news/openbb_news/news_router.py:1-77`

---

## 6. Key Class and Function Descriptions

| Entity | Purpose | Location (file:lines) |
|-|-|-|
| `Router` | Abstraction for route groups and commands grouping API endpoints | Core router modules and extensions |
| `@router.command` | Decorator for declaring an API/CLI command in a router | Various `*_router.py` files |
| `Query` | Encapsulates command parameters and context for fetching | `openbb_core.app.query` |
| `OBBject` | Data wrapper that asynchronously loads results from providers | `openbb_core.app.model.obbject` |
| `CommandContext` | Execution context holding environment/session info | `openbb_core.app.model.command_context` |
| `ProviderChoices` | Defines preferred providers for data-fetching | `openbb_core.app.provider_interface` |
| `StandardParams` | Common params for date filtering and pagination | `openbb_core.app.provider_interface` |
| `ExtraParams` | Additional per-command parameters | `openbb_core.app.provider_interface` |

---

## 7. Summary

The fixed income and news domain extensions in OpenBB ODP leverage a robust router-command-query design pattern to unify access to financial data and market news. The fixed income extension composes modular subrouters for government, corporate, rate, and spread data, including yield curves and indices. The news extension offers commands for retrieving worldwide and company-specific news articles from RSS feed providers.

Both extensions utilize the core ODP infrastructure of `Router`, `CommandContext`, `StandardParams`, `ProviderChoices`, `ExtraParams`, and asynchronous fetching encapsulated by `OBBject`. Comprehensive integration testing ensures their resilience and correctness across diverse providers and use cases.

---

# References to Source Code and Tests

- Fixed Income Router and Commands:  
  `openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_router.py:1-87`  
  `openbb_platform/extensions/fixedincome/openbb_fixedincome/government/government_router.py:1-168`  
  `openbb_platform/extensions/fixedincome/openbb_fixedincome/corporate/corporate_router.py:1-95`

- News Router and Commands:  
  `openbb_platform/extensions/news/openbb_news/news_router.py:1-77`

- Fixed Income Integration and API Tests:  
  `openbb_platform/extensions/fixedincome/integration/test_fixedincome_api.py:1-217`  
  `openbb_platform/extensions/fixedincome/integration/test_fixedincome_python.py:1-251`

- News Integration and API Tests:  
  `openbb_platform/extensions/news/integration/test_news_api.py:1-139`  
  `openbb_platform/extensions/news/integration/test_news_python.py:1-47`

---

This concludes the detailed technical documentation of the Fixed Income & News Extensions in the OpenBB Open Data Platform.

---

# Page: Derivatives, ETF, Index, Currency, Crypto & Commodity

# 3.4 Derivatives, ETF, Index, Currency, Crypto & Commodity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/provider/standard_models/commodity_spot_prices.py](openbb_platform/core/openbb_core/provider/standard_models/commodity_spot_prices.py)
- [openbb_platform/core/openbb_core/provider/standard_models/options_chains.py](openbb_platform/core/openbb_core/provider/standard_models/options_chains.py)
- [openbb_platform/core/openbb_core/provider/standard_models/sp500_multiples.py](openbb_platform/core/openbb_core/provider/standard_models/sp500_multiples.py)
- [openbb_platform/core/openbb_core/provider/utils/options_chains_properties.py](openbb_platform/core/openbb_core/provider/utils/options_chains_properties.py)
- [openbb_platform/core/tests/provider/standard_models/test_options_chains.py](openbb_platform/core/tests/provider/standard_models/test_options_chains.py)
- [openbb_platform/extensions/commodity/integration/test_commodity_api.py](openbb_platform/extensions/commodity/integration/test_commodity_api.py)
- [openbb_platform/extensions/commodity/integration/test_commodity_python.py](openbb_platform/extensions/commodity/integration/test_commodity_python.py)
- [openbb_platform/extensions/commodity/openbb_commodity/commodity_router.py](openbb_platform/extensions/commodity/openbb_commodity/commodity_router.py)
- [openbb_platform/extensions/commodity/openbb_commodity/price/__init__.py](openbb_platform/extensions/commodity/openbb_commodity/price/__init__.py)
- [openbb_platform/extensions/commodity/openbb_commodity/price/price_router.py](openbb_platform/extensions/commodity/openbb_commodity/price/price_router.py)
- [openbb_platform/extensions/crypto/integration/test_crypto_api.py](openbb_platform/extensions/crypto/integration/test_crypto_api.py)
- [openbb_platform/extensions/crypto/integration/test_crypto_python.py](openbb_platform/extensions/crypto/integration/test_crypto_python.py)
- [openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py](openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py)
- [openbb_platform/extensions/crypto/openbb_crypto/price/price_router.py](openbb_platform/extensions/crypto/openbb_crypto/price/price_router.py)
- [openbb_platform/extensions/currency/integration/test_currency_api.py](openbb_platform/extensions/currency/integration/test_currency_api.py)
- [openbb_platform/extensions/currency/integration/test_currency_python.py](openbb_platform/extensions/currency/integration/test_currency_python.py)
- [openbb_platform/extensions/currency/openbb_currency/currency_router.py](openbb_platform/extensions/currency/openbb_currency/currency_router.py)
- [openbb_platform/extensions/currency/openbb_currency/price/price_router.py](openbb_platform/extensions/currency/openbb_currency/price/price_router.py)
- [openbb_platform/extensions/equity/openbb_equity/equity_router.py](openbb_platform/extensions/equity/openbb_equity/equity_router.py)
- [openbb_platform/extensions/equity/openbb_equity/price/price_router.py](openbb_platform/extensions/equity/openbb_equity/price/price_router.py)
- [openbb_platform/extensions/etf/integration/test_etf_api.py](openbb_platform/extensions/etf/integration/test_etf_api.py)
- [openbb_platform/extensions/etf/integration/test_etf_python.py](openbb_platform/extensions/etf/integration/test_etf_python.py)
- [openbb_platform/extensions/etf/openbb_etf/etf_router.py](openbb_platform/extensions/etf/openbb_etf/etf_router.py)
- [openbb_platform/extensions/index/integration/test_index_api.py](openbb_platform/extensions/index/integration/test_index_api.py)
- [openbb_platform/extensions/index/integration/test_index_python.py](openbb_platform/extensions/index/integration/test_index_python.py)
- [openbb_platform/extensions/index/openbb_index/index_router.py](openbb_platform/extensions/index/openbb_index/index_router.py)
- [openbb_platform/extensions/quantitative/integration/test_quantitative_api.py](openbb_platform/extensions/quantitative/integration/test_quantitative_api.py)
- [openbb_platform/extensions/quantitative/integration/test_quantitative_python.py](openbb_platform/extensions/quantitative/integration/test_quantitative_python.py)
- [openbb_platform/extensions/quantitative/openbb_quantitative/helpers.py](openbb_platform/extensions/quantitative/openbb_quantitative/helpers.py)
- [openbb_platform/providers/deribit/openbb_deribit/models/options_chains.py](openbb_platform/providers/deribit/openbb_deribit/models/options_chains.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/options_chains.py](openbb_platform/providers/tmx/openbb_tmx/models/options_chains.py)

</details>





This section covers the remaining market-data routers within the OpenBB platform that provide comprehensive financial data across various asset classes: derivatives (options and futures), ETFs, indices, currencies, cryptocurrencies, and commodities. Each router exposes commands to fetch, query, and inspect market data using a consistent interface powered by the OpenBB core infrastructure.

---

## Overview and Purpose

The routers in this section serve as the final building blocks in the OpenBB Open Data Platform (ODP) to provide specialized financial data beyond basic equity or macroeconomic information:

- **Derivatives**: Options chains, unusual options activity, futures instrument info, and futures curve data from providers like `intrinio`, `cboe`, `deribit`, `tradier`, and `yfinance`.
- **ETF**: Search and retrieve ETF metadata, historical prices, holdings, sector and country exposures, and regulatory filings (SEC NPORT disclosures).
- **Index**: Constituents, historical prices, sector breakdowns, and list of available indices.
- **Currency**: FX pair search, reference rates, historical forex prices, and snapshots.
- **Crypto**: Cryptocurrency data including prices and metadata.
- **Commodity**: Commodity spot prices, historical data, and snapshots.

Together, these routers allow querying multi-asset-class market data through a unified API and Python interface. They depend heavily on the provider abstraction and core data modeling for validation, caching, and transformation.

---

## Implementation Architecture

### Base Technology

All routers leverage the OpenBB core framework for:

- **Command modeling** with request parameter schemas (`StandardParams`, `ProviderChoices`, `ExtraParams`).
- **Data wrapping** with `OBBject` containers for rich results with metadata.
- **Async interface** for efficient server and client usage.
- **Query execution** via a `Query` object that abstracts provider and parameter passing.
  
Commands in each router define specific financial data queries bound to underlying providers and endpoints.

### Key Routers and Their Structure

Routers are instantiated using the core `Router` class (from `openbb_core.app.router`), decorated with standardized commands registered using the `@router.command()` decorator with detailed `model` and `examples` metadata. Commands accept the core request models and instantiate queries wrapped in `OBBject`.

Below is a natural language to code mapping for key routers covered in this section:

```mermaid
flowchart TD
  NL["Natural Language Concepts"] -->|Implemented as| ROUTERS["Code Routers (Router instances)"]
  
  subgraph Routers
    DERIV[Derivatives Router]
    ETF[ETF Router]
    INDEX[Index Router]
    CURRENCY[Currency Router]
    CRYPTO[Crypto Router]
    COMMODITY[Commodity Router]
  end

  subgraph Code Entities
    DERIV_CMD[derivatives.options.chains()\nderivatives.futures.curve()]
    ETF_CMD[etf.search()\netf.historical()\netf.info()]
    INDEX_CMD[index.constituents()\nindex.price.historical()]
    CURRENCY_CMD[currency.search()\ncurrency.price.historical()]
    CRYPTO_CMD[crypto.price.historical()]
    COMMODITY_CMD[commodity.price.historical()]
  end

  DERIV --> DERIV_CMD
  ETF --> ETF_CMD
  INDEX --> INDEX_CMD
  CURRENCY --> CURRENCY_CMD
  CRYPTO --> CRYPTO_CMD
  COMMODITY --> COMMODITY_CMD

  ROUTERS --> DERIV
  ROUTERS --> ETF
  ROUTERS --> INDEX
  ROUTERS --> CURRENCY
  ROUTERS --> CRYPTO
  ROUTERS --> COMMODITY
```

Sources:  
- `openbb_platform/extensions/derivatives/openbb_derivatives/options/options_router.py` (not shown but implied)  
- `openbb_platform/extensions/etf/openbb_etf/etf_router.py:1-198()`  
- `openbb_platform/extensions/index/openbb_index/index_router.py:1-120()`  
- `openbb_platform/extensions/currency/openbb_currency/currency_router.py:1-95()`  
- `openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py` (implied)  
- `openbb_platform/extensions/commodity/openbb_commodity/commodity_router.py` (implied)  

---

## Derivatives Extension

### Purpose

Handles options and futures instrument data retrieval and analysis:

- Fetch options chains with filters by expiration, strike, volume, open interest, and option type.
- Unusual options activity detection.
- Futures instruments, curves, historical data and info.

### Key Functions & Classes

- `derivatives.options.chains()`: Returns the options chain for a symbol/date/provider combination.
- `derivatives.options.unusual()`: Retrieves unusual options activity.
- `derivatives.futures.historical()`: Historical futures prices.
- `derivatives.futures.curve()`: Futures curve data.
- `derivatives.futures.instruments()`: Available futures instruments.
- `derivatives.futures.info()`: Metadata for a specific futures instrument.

Result data is encapsulated in instances of `OptionsChainsData`, a rich Pydantic model from core (`openbb_core.provider.standard_models.options_chains.OptionsChainsData`) that exposes typed properties such as expirations, strikes, dataframe view, total open interest, volume, greeks, and helper methods to analyze option strategies and skews.

### Data Flow

1. API or Python interface calls router commands under `derivatives`.
2. Commands receive parameters including symbol, provider, date, filtering criteria.
3. A `Query` object is instantiated with these parameters.
4. The `OBBject.from_query()` method asynchronously executes the fetch using the provider's fetcher logic.
5. Raw provider data is validated and parsed into `OptionsChainsData` or similar standard data models.
6. Results are returned wrapped in an `OBBject`, accessible for further processing or charting.

### Example Integration Test Calls

Integration tests check all major endpoints with providers like `intrinio`, `cboe`, `deribit`:

- Test option chains retrieval with diverse filtering.
- Test unusual options query.
- Test futures historical and curve data.

```python
result = obb.derivatives.options.chains(provider="intrinio", symbol="AAPL", date="2023-01-25")
assert result.has_iv
assert isinstance(result, OBBject)
```

Sources:  
- `openbb_platform/extensions/derivatives/integration/test_derivatives_python.py:1-221`  
- `openbb_platform/extensions/derivatives/integration/test_derivatives_api.py:1-217`  
- `openbb_platform/core/openbb_core/provider/standard_models/options_chains.py:1-152`  

---

## ETF Extension

### Purpose

Provides extensive ETF market data access, including search, price history, metadata, holdings, sector and country exposures, and SEC disclosures.

### Router Commands

- `etf.search()`: Text search for ETFs by provider.
- `etf.historical()`: Price history for ETFs.
- `etf.info()`: Detailed metadata about ETFs.
- `etf.sectors()`: Sector weightings in ETFs.
- `etf.countries()`: Country weightings.
- `etf.holdings()`: Holdings information.
- `etf.nport_disclosure()`: Access SEC NPORT-P disclosure filings.

### Data Flow Summary

1. User calls ETF router commands supplying symbol(s), provider, and optional filters.
2. The router builds a `Query` with input parameters.
3. `OBBject` asynchronously fetches and parses data.
4. The resulting enriched data is returned, supporting multi-ticker queries.

The ETF router is located at `openbb_platform/extensions/etf/openbb_etf/etf_router.py` and utilizes metadata annotations and examples for API documentation.

### Example API Endpoint

`GET /api/v1/etf/historical?symbol=SPY&provider=fmp`

### Example Python Invocation

```python
result = await obb.etf.search(query="vanguard", provider="tmx", div_freq="quarterly", sort_by="return_1y")
print(result.results)
```

Sources:  
- `openbb_platform/extensions/etf/openbb_etf/etf_router.py:1-198`  
- `openbb_platform/extensions/etf/integration/test_etf_python.py:1-230`  
- `openbb_platform/extensions/etf/integration/test_etf_api.py:1-227`  

---

## Index Extension

### Purpose

Enables retrieval of index constituents, historical index prices, sector data, search capabilities, snapshots, and S&P 500 multiples.

### Router Features

- `index.constituents()`: Retrieve list of index member stocks.
- `index.price.historical()`: Get historical price series for indices.
- `index.available()`: List all available indices for selection.
- `index.search()`: Search indices by query or symbol.
- `index.snapshots()`: Get snapshots of index data.
- `index.sp500_multiples()`: Provides S&P 500 valuation multiples.
- `index.sectors()`: Sector breakdown for indices.

### Data Flow

Pattern consistent with other routers: commands build queries that execute fetches asynchronously against data providers like `fmp`, `cboe`, `tmx`, `yfinance`, or `intrinio`.

### Example API Call

`GET /api/v1/index/constituents?symbol=dowjones&provider=fmp`

### Example Test Assertion

```python
result = obb.index.constituents(symbol="dowjones", provider="fmp")
assert isinstance(result, OBBject)
assert len(result.results) > 0
```

Sources:  
- `openbb_platform/extensions/index/integration/test_index_python.py:1-188`  
- `openbb_platform/extensions/index/integration/test_index_api.py:1-203`  

---

## Currency Extension

### Purpose

Provides foreign exchange (FX) market data capabilities including pair search, historical prices, official reference rates, and snapshots.

### Router Structure

The router `openbb_platform/extensions/currency/openbb_currency/currency_router.py` includes:

- `currency.search()` for searching currency pairs.
- `currency.price.historical()` to fetch FX rate history.
- `currency.reference_rates()` for official reference rates from authorities like `ECB`.
- `currency.snapshots()` to get instant FX rate quotes for base/counter currencies.

The router also includes a sub-router `price_router` to separate out price-related endpoints.

### Example Command Usage

```python
result = await obb.currency.search(provider="fmp", query="eur")
print(result.results)  # Contains matched currency pairs
```

### API Example

`GET /api/v1/currency/price/historical?symbol=EURUSD&interval=1d&start_date=2023-01-01&end_date=2023-06-06&provider=fmp`

Sources:  
- `openbb_platform/extensions/currency/openbb_currency/currency_router.py:1-95`  
- `openbb_platform/extensions/currency/integration/test_currency_python.py:1-146`  
- `openbb_platform/extensions/currency/integration/test_currency_api.py:1-160`  

---

## Cryptocurrency Extension

### Purpose

Provides access to cryptocurrency price and metadata information.

### Implementation Notes

The crypto router follows a similar async router command pattern to other asset classes, exposing commands that query prices and metadata from multiple crypto providers.

Sources:  
- `openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py` (not shown)  
- `openbb_platform/extensions/crypto/integration/test_crypto_api.py`  
- `openbb_platform/extensions/crypto/integration/test_crypto_python.py`  

---

## Commodity Extension

### Purpose

Offers market data for commodity spot prices, price history, and snapshots.

### Router Details

- `commodity.price.historical()` fetches historical commodity prices.
- Snapshot and reference-type queries provide real-time or official commodity pricing.

This extension aligns with the commodity spot prices standard model provided in the core.

Sources:  
- `openbb_platform/extensions/commodity/openbb_commodity/commodity_router.py` (not shown)  
- `openbb_platform/extensions/commodity/integration/test_commodity_api.py`  
- `openbb_platform/extensions/commodity/integration/test_commodity_python.py`  

---

## Natural Language to Code Entity Map: Detailed View

This diagram maps user-facing commands and concepts to exact router and function names within the codebase for fast developer orientation.

```mermaid
flowchart TB
  subgraph Natural_Language
    NL1["Fetch options chain for a symbol & date"]
    NL2["Search for ETFs by name or ticker"]
    NL3["Get historical index prices"]
    NL4["Search currency pairs"]
    NL5["Get crypto historical prices"]
    NL6["Retrieve commodity spot prices"]
  end

  subgraph Router_Commands
    DER_OPT["derivatives.options.chains()"]
    DER_UNUS["derivatives.options.unusual()"]
    DER_FUT_CURVE["derivatives.futures.curve()"]
    ETF_SEARCH["etf.search()"]
    ETF_HIST["etf.historical()"]
    INDEX_HIST["index.price.historical()"]
    CURRENCY_SEARCH["currency.search()"]
    CRYPTO_PRICE["crypto.price.historical()"]
    COMMODITY_PRICE["commodity.price.historical()"]
  end

  subgraph Router_Files
    FILE_DER["openbb_platform/extensions/derivatives/openbb_derivatives/options/options_router.py"]
    FILE_ETF["openbb_platform/extensions/etf/openbb_etf/etf_router.py"]
    FILE_INDEX["openbb_platform/extensions/index/openbb_index/index_router.py"]
    FILE_CURR["openbb_platform/extensions/currency/openbb_currency/currency_router.py"]
    FILE_CRYPTO["openbb_platform/extensions/crypto/openbb_crypto/crypto_router.py"]
    FILE_COMM["openbb_platform/extensions/commodity/openbb_commodity/commodity_router.py"]
  end

  NL1 --> DER_OPT
  NL2 --> ETF_SEARCH
  NL3 --> INDEX_HIST
  NL4 --> CURRENCY_SEARCH
  NL5 --> CRYPTO_PRICE
  NL6 --> COMMODITY_PRICE

  DER_OPT -.-> FILE_DER
  DER_UNUS -.-> FILE_DER
  DER_FUT_CURVE -.-> FILE_DER
  ETF_SEARCH -.-> FILE_ETF
  ETF_HIST -.-> FILE_ETF
  INDEX_HIST -.-> FILE_INDEX
  CURRENCY_SEARCH -.-> FILE_CURR
  CRYPTO_PRICE -.-> FILE_CRYPTO
  COMMODITY_PRICE -.-> FILE_COMM
```

---

## Summary of Key Classes and Data Models

| Class / Entity                     | Role / Description                                                                                       |
|----------------------------------|--------------------------------------------------------------------------------------------------------|
| `OBBject`                        | Core container for all endpoint results, encapsulating data with metadata and enabling projections.    |
| `Query`                         | Encapsulates execution logic for a router command and provider fetch.                                  |
| `OptionsChainsData` (Pydantic)  | Rich model representing strongly typed options chains data with computed analytics and helper methods. |
| `Router` instances              | Per-domain command aggregators exposing financial market data endpoints using the unified interface.   |

---

## Testing and Integration Coverage

Across all these routers, extensive integration tests verify that:

- Commands accept a wide variety of parameters.
- Results are returned in structured `OBBject` instances.
- Data contain expected fields and non-empty results.
- Different providers function as expected.
- API endpoints return HTTP status 200 for valid queries.

The tests appear under:

- `openbb_platform/extensions/derivatives/integration/test_derivatives_python.py` and `test_derivatives_api.py`
- `openbb_platform/extensions/etf/integration/test_etf_python.py` and `test_etf_api.py`
- `openbb_platform/extensions/index/integration/test_index_python.py` and `test_index_api.py`
- `openbb_platform/extensions/currency/integration/test_currency_python.py` and `test_currency_api.py`
- Related crypto and commodity integration test files.

This ensures high confidence in the correctness and robustness of the multi-domain market data routers.

---

# References to Source Files

- `openbb_platform/extensions/derivatives/integration/test_derivatives_python.py:1-221`  
- `openbb_platform/extensions/derivatives/integration/test_derivatives_api.py:1-217`  
- `openbb_platform/core/openbb_core/provider/standard_models/options_chains.py:1-152`  
- `openbb_platform/extensions/etf/openbb_etf/etf_router.py:1-198`  
- `openbb_platform/extensions/etf/integration/test_etf_python.py:1-230`  
- `openbb_platform/extensions/etf/integration/test_etf_api.py:1-227`  
- `openbb_platform/extensions/index/integration/test_index_python.py:1-188`  
- `openbb_platform/extensions/index/integration/test_index_api.py:1-203`  
- `openbb_platform/extensions/currency/openbb_currency/currency_router.py:1-95`  
- `openbb_platform/extensions/currency/integration/test_currency_python.py:1-146`  
- `openbb_platform/extensions/currency/integration/test_currency_api.py:1-160`

---

# Page: Analysis Extensions: Technical, Quantitative, Econometrics

# 3.5 Analysis Extensions: Technical, Quantitative, Econometrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/extensions/econometrics/integration/test_econometrics_api.py](openbb_platform/extensions/econometrics/integration/test_econometrics_api.py)
- [openbb_platform/extensions/econometrics/integration/test_econometrics_python.py](openbb_platform/extensions/econometrics/integration/test_econometrics_python.py)
- [openbb_platform/extensions/etf/integration/test_etf_api.py](openbb_platform/extensions/etf/integration/test_etf_api.py)
- [openbb_platform/extensions/etf/integration/test_etf_python.py](openbb_platform/extensions/etf/integration/test_etf_python.py)
- [openbb_platform/extensions/etf/openbb_etf/etf_router.py](openbb_platform/extensions/etf/openbb_etf/etf_router.py)
- [openbb_platform/extensions/quantitative/integration/test_quantitative_api.py](openbb_platform/extensions/quantitative/integration/test_quantitative_api.py)
- [openbb_platform/extensions/quantitative/integration/test_quantitative_python.py](openbb_platform/extensions/quantitative/integration/test_quantitative_python.py)
- [openbb_platform/extensions/quantitative/openbb_quantitative/helpers.py](openbb_platform/extensions/quantitative/openbb_quantitative/helpers.py)
- [openbb_platform/extensions/technical/integration/test_technical_api.py](openbb_platform/extensions/technical/integration/test_technical_api.py)
- [openbb_platform/extensions/technical/integration/test_technical_python.py](openbb_platform/extensions/technical/integration/test_technical_python.py)
- [openbb_platform/extensions/technical/openbb_technical/helpers.py](openbb_platform/extensions/technical/openbb_technical/helpers.py)
- [openbb_platform/extensions/technical/openbb_technical/relative_rotation.py](openbb_platform/extensions/technical/openbb_technical/relative_rotation.py)

</details>



This section covers the technical implementation details of the analysis-oriented router extensions within OpenBB designed for data transformation and computation rather than raw data fetching. These extensions provide powerful domain-specific computation for financial and econometric analysis, encapsulated in modular routers and helper libraries. The key extensions detailed here are:

- **Technical Analysis Extension (`openbb-technical`)**: Implements technical indicators, overlays, oscillators, trend, and volume analysis on time series financial data.
- **Quantitative Extension (`openbb-quantitative`)**: Provides statistical computation, rolling window analytics, and financial performance metrics.
- **Econometrics Extension (`openbb-econometrics`)**: Implements econometric modeling, regression analysis, panel data models, and diagnostic tests.

These routers transform input data (prices, timeseries, panels) into derived results such as indicators, statistical summaries, regression models, and charts, integrating tightly with OpenBB’s command execution and OBBject result wrapping system.

---

## 3.5.1 Purpose and Scope

The Analysis Extensions differ from domain data fetchers/providers by focusing on transforming and analyzing dataset inputs rather than retrieving data externally. They are designed as "computation-oriented routers" exposing commands that accept structured data (e.g., price frames, panel data) and produce enriched analytic outputs encapsulated as `OBBject` results. This supports powerful interactive workflows and reproducibility within OpenBB.

They leverage third-party packages like `pandas-ta-openbb`, `statsmodels`, `linearmodels`, and `arch` for financial indicators and econometric modeling. They also integrate with the OpenBB charting extension (`openbb_charting`) for visualization.

Each extension has:

- A **main API router** defining command endpoints.
- **Helper functions** that perform the core calculations.
- **View modules** for chart rendering.
- **Integration and API tests** validating end-to-end correctness.

---

## 3.5.2 Extensions Overview and Integration

### 3.5.2.1 OpenBB Core Extension Entry Points

Each analysis extension is registered as an extension in `pyproject.toml` entry points matching to their main router or views module:

| Extension           | Core Router Entry Point                   | Charting Views Entry Point                       |
|---------------------|-----------------------------------------|-------------------------------------------------|
| openbb-technical    | `"openbb_core_extension": technical`   | `"openbb_charting_extension": technical`       |
| openbb-quantitative | `"openbb_core_extension": quantitative`| `"openbb_charting_extension": quantitative`    |
| openbb-econometrics | `"openbb_core_extension": econometrics`| `"openbb_charting_extension": econometrics`    |

These allow automatic loading and integration into OpenBB's runtime and interactive environments.

### 3.5.2.2 Data Flow and Command Execution Pattern

All extensions follow a similar pattern:

1. Accept input data (e.g., price `DataFrame` or panel data) along with parameters (e.g., target column, window size, columns for regressors).
2. Process data in helper functions applying numerical or statistical transformations.
3. Wrap the output in an `OBBject` with results and optional metadata.
4. Return the `OBBject` from asynchronous command endpoints (`async def`).

They use shared core types such as `OBBject`, `CommandContext`, and the `Query` builder to unify execution.

---

## 3.5.3 Technical Analysis Extension

### Overview

The Technical Analysis Extension (`openbb-technical`) offers a broad suite of traditional technical indicators including moving averages (SMA, EMA, HMA), oscillators (RSI, CCI, Fisher), trend indicators (MACD, ADX), volume indicators (OBV, AD), and overlays.

It also supports relative rotation model indicators that normalize and compare multiple time series relative to a benchmark.

The extension makes extensive use of `pandas-ta-openbb` for calculations and integrates with the charting package for visualization.

### Router and Command Exposure

The main router exposes commands as asynchronous functions returning `OBBject` results. For example, commands accept a `data` argument (historical price OHLC data) and indicator parameters (e.g., `length=20` for SMA) and process them through helper functions.

The router utilizes models from `openbb_core` such as `CommandContext` and parameter models like `StandardParams` to standardize input arguments.

Integration tests run full coverage across overlays, oscillators, trend, and volume indicators against real market data fixtures, ensuring correctness and non-empty results [openbb_platform/extensions/technical/integration/test_technical_python.py:1-165]().

### Helper Functions

Core calculations reside in helper modules, e.g., calculation of EMA, Bollinger Bands, or MACD, generally implemented using `pandas` and `pandas-ta-openbb` routines.

A notable helper is the relative rotation normalization methods (`absolute_maximum_scale`, `min_max_scaling`, `z_score_standardization`) in the relative_rotation.py helper which standardizes data prior to relative analysis.

### Example Command Flow: EMA Calculation

```mermaid
flowchart LR
    input_data["Input: price DataFrame + length=20"]
    technical_router["Router: openbb_technical.router\n-command ema()"]
    ema_helper["Helper: pandas_ta_openbb.ema()"]
    obbject_wrap["Wrap results in OBBject"]
    output["Return OBBject with EMA series"]

    input_data --> technical_router
    technical_router --> ema_helper
    ema_helper --> obbject_wrap
    obbject_wrap --> output
```

### Visualization

Charting is supported via the OpenBBFigure class from `openbb_charting`. The technical extension exposes views that integrate with this, rendering indicator plots with consistent theming.

---

## 3.5.4 Quantitative Extension

### Overview

The Quantitative Extension (`openbb-quantitative`) offers financial statistics, rolling window metrics, normality and unit root tests, and performance ratios.

Key computed metrics include:

- Normality tests
- CAPM regression
- Unit root tests
- Summary statistics
- Rolling statistics: skew, kurtosis, variance, standard deviation, mean, quantiles
- Performance metrics: Sharpe ratio, Sortino ratio, Omega ratio

It uses `statsmodels` for regressions and `pandas` rolling computations for windowed statistics.

### Router and Command Structure

The quantitative router exposes commands that accept lists or dataframes representing price series and relevant parameter options including window sizes or quantile percentages.

Integration tests verify all endpoints, including nested rolling commands (`rolling/skew`), return expected results wrapped as `OBBject` instances [openbb_platform/extensions/quantitative/integration/test_quantitative_api.py:1-183](), [openbb_platform/extensions/quantitative/integration/test_quantitative_python.py:1-160]().

### Example Function Flow: Rolling Skew

- Input a price data frame and a target column (e.g., close prices).
- Compute rolling window skewness over the target column with a specified window (e.g., 20 periods).
- Wrap the resulting time series output in an `OBBject` for downstream consumption.

---

## 3.5.5 Econometrics Extension

### Overview

The Econometrics Extension (`openbb-econometrics`) implements advanced econometric techniques to analyze and model time series and panel data:

- Correlation matrices
- OLS regressions and detailed summaries
- Autocorrelation tests (including residuals)
- Heteroskedasticity and normality checks
- Variance Inflation Factor (VIF)
- Unit root tests (ADF, KPSS)
- Cointegration tests (Engle-Granger, Johansen)
- Granger causality analysis
- GARCH volatility models
- Panel data regressions including random effects, fixed effects, pooled, between estimators, first differences, and FMAC

This extension relies heavily on `statsmodels`, `linearmodels`, and `arch` libraries for robust econometric computation.

### Router and Command Exposure

The econometrics router accepts inputs including time series data, column names for dependent and independent variables, regression settings, number of lags, and other model parameters.

Commands return `OBBject`s encapsulating regression coefficients, diagnostics, test results, and metadata.

Integration tests cover these endpoints with real time series and panel datasets, verifying the presence and validity of results [openbb_platform/extensions/econometrics/integration/test_econometrics_python.py:1-195]().

---

## 3.5.6 Common Patterns and Implementation Notes

- **OBBject Output**: All analysis commands consistently return an `OBBject`, a flexible container encompassing results, metadata, and hooks for further UI or API consumption.

- **Async and Modular Routers**: Routers are asynchronous (using `async def`) facilitating concurrent and efficient API serving, and are decoupled from helper logic.

- **Parameter Models**: Routes commonly use shared parameter classes like `StandardParams` for timestamps/pagination and `ExtraParams` for extension-specific options.

- **Helper Modules**: Computational logic is factored into dedicated helper modules to isolate algorithmic complexity from API layers.

- **Charting Extensions**: All analysis extensions integrate with the `openbb_charting` framework to produce visualizations, leveraging its `OpenBBFigure` for consistent output.

- **Testing**: Comprehensive integration tests ensure that all commands respond with valid, non-empty results, using realistic financial data fixtures.

---

## 3.5.7 Diagrams

### Diagram 1: High-Level Data Flow from Natural Language Command to Computation in Analysis Extensions

```mermaid
flowchart TD
  NL["Command: 'run technical ema with length=20 on SPY data'"]
  CLI["CLI/REST API input layer"]
  EXTS["OpenBB Analysis Extensions"]
  TECH_ROUTER["openbb_technical.router\n(async command endpoints)"]
  QUANT_ROUTER["openbb_quantitative.router"]
  ECON_ROUTER["openbb_econometrics.router"]
  HELPERS["Domain Helper Modules"]
  OBB["OBBject Result Wrapper"]
  CHART["openbb_charting.OpenBBFigure\n(Charting output)"]

  NL --> CLI
  CLI --> EXTS
  EXTS -->|Technical commands| TECH_ROUTER
  EXTS -->|Quantitative commands| QUANT_ROUTER
  EXTS -->|Econometrics commands| ECON_ROUTER

  TECH_ROUTER --> HELPERS
  QUANT_ROUTER --> HELPERS
  ECON_ROUTER --> HELPERS

  HELPERS --> OBB
  OBB --> CHART
```

### Diagram 2: Analysis Extensions Module & Entry Point Mapping to Code Entities

```mermaid
graph TD
  A[OpenBB Analysis Extensions]

  A --> TECH[Technical]
  A --> QUANT[Quantitative]
  A --> ECON[Econometrics]

  TECH --> TRouter[Router: openbb_technical.router:router]
  TECH --> THelpers[Helpers: openbb_technical/helpers.py]
  TECH --> TViews[Charting Views: openbb_technical.technical_views]

  QUANT --> QRouter[Router: openbb_quantitative.router:router]
  QUANT --> QHelpers[Helpers: openbb_quantitative/helpers.py]
  QUANT --> QViews[Charting Views: openbb_quantitative.quantitative_views]

  ECON --> ERouter[Router: openbb_econometrics.router:router]
  ECON --> EHelpers[Helpers: openbb_econometrics/helpers.py]
  ECON --> EViews[Charting Views: openbb_econometrics.econometrics_views]

  classDef ext fill:#f9f,stroke:#333,stroke-width:2px;
  class TECH,QUANT,ECON ext;
```

---

## 3.5.8 Summary

The Analysis Extensions in OpenBB provide essential computation layers that enhance raw financial and economic data with analytical insights through a unified and extensible framework of routers, helpers, and charting views. By decoupling domain-specific calculations and leveraging OpenBB's execution pipeline and `OBBject` modeling, these extensions allow analysts, quants, and economists to perform advanced analysis interactively with unified commands.

---

## Sources

- `openbb_platform/extensions/technical/pyproject.toml:1-96`
- `openbb_platform/extensions/technical/integration/test_technical_python.py:1-165`
- `openbb_platform/extensions/quantitative/pyproject.toml`
- `openbb_platform/extensions/quantitative/integration/test_quantitative_api.py:1-184`
- `openbb_platform/extensions/quantitative/integration/test_quantitative_python.py:1-160`
- `openbb_platform/extensions/econometrics/pyproject.toml:1-94`
- `openbb_platform/extensions/econometrics/integration/test_econometrics_python.py:1-196`
- `openbb_platform/extensions/etf/openbb_etf/etf_router.py:1-198`
- `openbb_platform/obbject_extensions/charting/openbb_charting/core/openbb_figure.py:1-218`

---

# Page: Data Providers

# Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/extensions/provider.json](assets/extensions/provider.json)
- [assets/scripts/generate_extension_data.py](assets/scripts/generate_extension_data.py)
- [openbb_platform/core/openbb_core/app/model/credentials.py](openbb_platform/core/openbb_core/app/model/credentials.py)
- [openbb_platform/core/openbb_core/app/service/auth_service.py](openbb_platform/core/openbb_core/app/service/auth_service.py)
- [openbb_platform/core/openbb_core/provider/abstract/provider.py](openbb_platform/core/openbb_core/provider/abstract/provider.py)
- [openbb_platform/core/openbb_core/provider/registry.py](openbb_platform/core/openbb_core/provider/registry.py)
- [openbb_platform/core/openbb_core/provider/standard_models/fred_series.py](openbb_platform/core/openbb_core/provider/standard_models/fred_series.py)
- [openbb_platform/core/tests/app/model/test_credentials.py](openbb_platform/core/tests/app/model/test_credentials.py)
- [openbb_platform/core/tests/app/test_extension_loader.py](openbb_platform/core/tests/app/test_extension_loader.py)
- [openbb_platform/core/tests/provider/test_registry.py](openbb_platform/core/tests/provider/test_registry.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/assets/apps.json](openbb_platform/providers/federal_reserve/openbb_federal_reserve/assets/apps.json)
- [openbb_platform/providers/federal_reserve/pyproject.toml](openbb_platform/providers/federal_reserve/pyproject.toml)
- [openbb_platform/providers/imf/openbb_imf/utils/constants.py](openbb_platform/providers/imf/openbb_imf/utils/constants.py)
- [openbb_platform/providers/imf/pyproject.toml](openbb_platform/providers/imf/pyproject.toml)
- [openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_port_volume_fetcher_urllib3_v2.yaml](openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_port_volume_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/nasdaq/pyproject.toml](openbb_platform/providers/nasdaq/pyproject.toml)

</details>



This section offers a high-level overview of the data provider architecture within the OpenBB Open Data Platform (ODP), specifically focusing on the `openbb_platform/providers` layer. Data providers serve as the bridge between external data sources and the OpenBB ecosystem by registering provider extensions, managing credentials, implementing data fetchers, and supporting robust cassette-based HTTP testing.

This page introduces core concepts such as the provider registration pattern, the credentials model that securely manages API keys, the definition and behavior of fetchers that retrieve and transform data, and the usage of HTTP cassette tests to ensure reliable integration and development. For deep technical details about individual data providers or domains, readers should follow the specific linked child pages which explore each provider family and their implementation.

---

## 4.1 Provider Registration Pattern

Providers in OpenBB are implemented as Python extensions following a consistent registration pattern. Each provider is encapsulated within a `Provider` class instance containing metadata, the list of supported fetchers, credentials requirements, and descriptive information.

The registry of providers is maintained via a **Registry** class that holds provider instances indexed by name. Providers are loaded dynamically from entry points discovered by the `ExtensionLoader` singleton. During loading, exceptions in a provider extension are caught and surfaced as warnings unless debug mode is active, ensuring errant providers do not break the overall system.

### Key Components:
- `Provider` class: Represents a single data provider with its metadata and fetchers.
- `Registry` & `RegistryLoader`: Maintains and loads the active set of providers.
- `ExtensionLoader`: Discovers installed provider extensions via Python entry points and plugins.

Providers are included in the registry as the `ExtensionLoader` iterates over `provider_objects` and calls `include_provider()`. This dynamic extension mechanism enables modular addition of new providers without modifying core platform code.

```mermaid
flowchart TD
    EP[Python Entry Points] --> EL[ExtensionLoader]
    EL --> PO[provider_objects: dict[str, Provider]]
    PO --> REG[Registry]
    REG --> Providers(["Provider Instances"])
```

- `ExtensionLoader` loads provider extensions from entry points.
- Providers are registered inside `Registry` by `RegistryLoader.from_extensions()`.
- The core platform queries the registry for available providers.

Sources: `openbb_platform/core/openbb_core/provider/registry.py:13-56`()

---

## 4.2 Credentials Management

Provider credentials (such as API keys) are managed globally via the `Credentials` Pydantic model, dynamically constructed from declared credential requirements in providers and extension objects.

### Credential Loading Flow:
- The `CredentialsLoader` class gathers required credentials from:
  - Registered providers (via `ProviderInterface().credentials`)
  - Extension objects (custom OBBject credentials)
- It merges credentials from:
  - The user settings file (`USER_SETTINGS_PATH`), if present
  - Environment variables with priority overrides (e.g., `FRED_API_KEY` environment variable overrides)
- The loader normalizes and de-duplicates credential keys and builds a Pydantic `Credentials` model enabling type-safe access.
- Unset credentials are overridden at runtime by environment variable values to facilitate secure and flexible configuration.

This secure credential framework uses Pydantic's `SecretStr` to handle sensitive API keys, serialization serializers for output safety, and enforces field aliases in uppercase based on environment variables.

The credential model is extensible and allows additional credentials beyond providers as needed.

```mermaid
flowchart TD
    Providers -->|declare credentials| CredentialsLoader[CredentialsLoader]
    OBBjects -->|declare credentials| CredentialsLoader
    CredentialsLoader --> UserSettings[User Settings File (credentials)]
    CredentialsLoader --> EnvVars[Environment Variables]
    CredentialsLoader --> CredentialsModel[Dynamic Credentials Model]
```

Sources: `openbb_platform/core/openbb_core/app/model/credentials.py:30-180`(),  
`openbb_platform/core/tests/app/model/test_credentials.py`()

---

## 4.3 Fetchers and Data Models

Fetchers are the functional units within each provider responsible for querying external APIs, transforming raw data, and returning typed domain models.

### Fetcher Abstractions:
- Each fetcher inherits from a generic `Fetcher` base class that:
  - Defines query parameter types combining validation and defaults.
  - Implements an asynchronous extraction method (`aextract_data`) to retrieve raw data.
  - Transforms this raw data into typed Pydantic data models for consumption.
- Standard data and query model classes (e.g., `FRED Series` model or `IMF Direction Of Trade`) provide strict typing and validation of API results.
- Providers bundle multiple fetchers keyed by functional purpose or API endpoint.

For example, the IMF provider implements many fetchers for different economic datasets, each with specific query parameters and well-defined data schemas. They validate parameters strictly, provide normalized country codes mapping, and may include helper utilities for constructing requests.

```mermaid
classDiagram
    class Provider {
        +name: str
        +fetcher_dict: dict[str, Fetcher]
    }
    class Fetcher {
        +transform_query(params: dict)
        +aextract_data(query, credentials)
        +transform_data(query, data)
    }
    class QueryParams
    class DataModel

    Provider --> Fetcher
    Fetcher --> QueryParams
    Fetcher --> DataModel
```

Sources:  
- `openbb_platform/providers/imf/openbb_imf/__init__.py:30-65`(),  
- `openbb_platform/providers/imf/openbb_imf/models/direction_of_trade.py:1-199`(),  
- `openbb_platform/core/openbb_core/provider/standard_models/fred_series.py`()

---

## 4.4 HTTP Cassette Testing for Fetchers

To ensure reliability and prevent excessive API hits during development and CI, fetchers are tested using recorded HTTP cassette playback.

- Tests use `pytest` markers such as `@pytest.mark.record_http` to record HTTP interactions into YAML cassette files on first run.
- Subsequent test runs replay these requests, enabling deterministic and offline testing.
- Cassette fixtures redact sensitive headers (like `User-Agent`) and support compressed response bodies.
- This strategy improves test robustness for providers with external dependencies and varying network conditions.

These HTTP cassette tests exist for various providers, especially complex ones such as IMF data fetchers, verifying that fetchers correctly transform real API responses into expected results.

Sources: `openbb_platform/providers/imf/tests/test_imf_fetchers.py`(),  
example cassette files in `openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/`

---

## Links to Child Pages

For detailed technical insights on specific data domain providers, please visit their dedicated pages:

- **4.1 SEC Provider** — Covers SEC filings ingestion, HTML parsing, company facts, and XBRL financial data extraction.
- **4.2 Macro Providers: FRED, Federal Reserve, OECD, IMF, ECB, BLS** — Describes macroeconomic providers, their complex fetcher models (series, search, release tables, FOMC documents), and metadata handling.
- **4.3 Market Providers: Nasdaq, CBOE, TMX, FINRA, CFTC, Deribit** — Details market data sources including quotes, screeners, options chains, OTC aggregates, COT reports, and bond prices.

These child pages delve into their respective fetchers, data models, authentication instructions, and integration nuances.

---

# Summary Diagram: Provider System Overview

```mermaid
flowchart TD
    subgraph NLS[Natural Language Space]
        PROVIDERS["Providers (e.g. IMF, FRED, SEC)"]
        CREDENTIALS["Credential Requirements (API keys, tokens)"]
        FETCHERS["Fetchers (APIs and data extraction)"]
        HTTP_TESTS["HTTP Cassette Tests (offline API replay)"]
    end

    subgraph CES[Code Entity Space]
        EP["EntryPoints (ExtensionLoader)"]
        PROV_OBJ["Provider Objects (Provider class instances)"]
        CRED_LOADER["CredentialsLoader (dynamic Credentials model)"]
        FETCHER_BASE["Fetcher Base Class"]
        FETCHER_IMPLS["Concrete Fetchers (e.g. ImfDirectionOfTradeFetcher)"]
        TESTS["pytest suite with cassettes"]
    end

    PROVIDERS -->|registered via| EP
    EP --> PROV_OBJ
    PROV_OBJ --> FETCHER_IMPLS
    CREDENTIALS --> CRED_LOADER
    FETCHERS --> FETCHER_BASE
    FETCHER_BASE --> FETCHER_IMPLS
    HTTP_TESTS --> TESTS
    CRED_LOADER --> CRED_LOADER
    FETCHER_IMPLS --> TESTS
```

---

# Summary

The OpenBB platform's data provider architecture revolves around a dynamic registration system, a robust and extensible credential management layer, modular and typed fetchers for each data source, and a disciplined approach to testing using recorded HTTP interactions. This architecture enables seamless integration of diverse financial and economic data providers while maintaining secure credentials handling and dependable API interaction.

For further provider implementation specifics, credential setup details, and domain-specific fetcher behavior, please consult the respective child pages listed above.

---

**Sources:**  
- `openbb_platform/core/openbb_core/provider/registry.py:13-56`  
- `openbb_platform/core/openbb_core/app/model/credentials.py:30-180`  
- `openbb_platform/core/tests/app/model/test_credentials.py`  
- `openbb_platform/providers/imf/openbb_imf/__init__.py:30-65`  
- `openbb_platform/providers/imf/openbb_imf/models/direction_of_trade.py:1-199`  
- `openbb_platform/core/openbb_core/provider/standard_models/fred_series.py`  
- `openbb_platform/providers/imf/tests/test_imf_fetchers.py`  
- `openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_direction_of_trade_fetcher_urllib3_v2.yaml`

---

# Page: SEC Provider

# SEC Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/provider/standard_models/calendar_ipo.py](openbb_platform/core/openbb_core/provider/standard_models/calendar_ipo.py)
- [openbb_platform/core/openbb_core/provider/standard_models/cik_map.py](openbb_platform/core/openbb_core/provider/standard_models/cik_map.py)
- [openbb_platform/core/openbb_core/provider/standard_models/form_13FHR.py](openbb_platform/core/openbb_core/provider/standard_models/form_13FHR.py)
- [openbb_platform/providers/sec/openbb_sec/models/cik_map.py](openbb_platform/providers/sec/openbb_sec/models/cik_map.py)
- [openbb_platform/providers/sec/openbb_sec/models/form_13FHR.py](openbb_platform/providers/sec/openbb_sec/models/form_13FHR.py)
- [openbb_platform/providers/sec/openbb_sec/models/htm_file.py](openbb_platform/providers/sec/openbb_sec/models/htm_file.py)
- [openbb_platform/providers/sec/openbb_sec/models/income_statement.py](openbb_platform/providers/sec/openbb_sec/models/income_statement.py)
- [openbb_platform/providers/sec/openbb_sec/models/income_statement_growth.py](openbb_platform/providers/sec/openbb_sec/models/income_statement_growth.py)
- [openbb_platform/providers/sec/openbb_sec/models/schema_files.py](openbb_platform/providers/sec/openbb_sec/models/schema_files.py)
- [openbb_platform/providers/sec/openbb_sec/models/sec_filing.py](openbb_platform/providers/sec/openbb_sec/models/sec_filing.py)
- [openbb_platform/providers/sec/openbb_sec/utils/STATEMENT_SCHEMA_README.md](openbb_platform/providers/sec/openbb_sec/utils/STATEMENT_SCHEMA_README.md)
- [openbb_platform/providers/sec/openbb_sec/utils/company_facts.py](openbb_platform/providers/sec/openbb_sec/utils/company_facts.py)
- [openbb_platform/providers/sec/openbb_sec/utils/helpers.py](openbb_platform/providers/sec/openbb_sec/utils/helpers.py)
- [openbb_platform/providers/sec/openbb_sec/utils/parse_13f.py](openbb_platform/providers/sec/openbb_sec/utils/parse_13f.py)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/__init__.py](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/__init__.py)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_detection.py](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_detection.py)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_extraction.py](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_extraction.py)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_schema.py](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_schema.py)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_types.py](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_types.py)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/balance_sheet.json](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/balance_sheet.json)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/cash_flow.json](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/cash_flow.json)
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/income_statement.json](openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/income_statement.json)
- [openbb_platform/providers/sec/openbb_sec/utils/xbrl_taxonomy_helper.py](openbb_platform/providers/sec/openbb_sec/utils/xbrl_taxonomy_helper.py)
- [openbb_platform/providers/sec/pyproject.toml](openbb_platform/providers/sec/pyproject.toml)
- [openbb_platform/providers/sec/tests/record/http/test_sec_fetchers/test_sec_filing_fetcher_urllib3_v2.yaml](openbb_platform/providers/sec/tests/record/http/test_sec_fetchers/test_sec_filing_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/sec/tests/test_company_facts.py](openbb_platform/providers/sec/tests/test_company_facts.py)

</details>





The SEC Provider is a critical component of the OpenBB Open Data Platform (ODP) designed for comprehensive ingestion and parsing of SEC filings. This provider handles a wide variety of SEC filing formats and data abstractions including filing models, HTML/htm parsing, company facts extraction, XBRL statement schema parsing, as well as specific parsing routines for notable forms such as 13F and Form 4. 

This page documents the implementation, data flows, and key classes/functions that enable the SEC Provider to efficiently acquire, process, and structure SEC data for use across OpenBB’s ecosystem.

---

## 1. Purpose and Scope

The SEC Provider's essential role is to serve as the ingestion layer for SEC filings, providing structured, domain-specific financial information by:

- Fetching filings metadata and raw filings from the SEC (e.g., company lookup, filing lists).
- Parsing filings content, including HTML and XBRL structured data.
- Normalizing company facts and standardized financial statements following XBRL schemas.
- Extracting specialized filing content such as Management Discussion & Analysis, Form 13F holdings, and Form 4 insider transactions.
- Enabling caching and rate-limiting mechanisms to optimize data retrieval and compliance with SEC usage policies.

The provider is packaged as `openbb-sec` and integrates tightly with OpenBB's core provider abstractions, extending standard models with SEC-specific query params and data models.

---

## 2. Package Composition and Dependencies

- **Package Name:** `openbb-sec`
- **Version:** 2.0.0
- **License:** Apache-2.0
- **Key Dependencies:** 
  - `openbb-core` (>=2.0.1) for core provider model and abstractions
  - `fastmcp` for async request and rate-limiting support
  - `diskcache` for local caching of downloaded data
  - XML/HTML parsing libraries: `defusedxml`, `xmltodict`, `beautifulsoup4`, `lxml`

The project's entry points register the SEC provider and router extensions with the core OpenBB platform:

- Provider Entry Point: `sec = "openbb_sec:sec_provider"`
- Router Entry Point: `sec = "openbb_sec.sec_router:router"`

`pyproject.toml` contains these package metadata and entry points enabling standardized extension discovery in OpenBB.

Sources: [openbb_platform/providers/sec/pyproject.toml:1-67]()

---

## 3. SEC Data Acquisition and Helpers

The package uses asynchronous HTTP requests for data retrieval with caching support to minimize redundant queries and respect rate limits.

Key functionality resides in the `openbb_sec.utils.helpers` module:

- `get_all_companies(use_cache=True)`: Fetches and returns a Pandas DataFrame containing all SEC-registered companies with their symbols and CIKs by querying the SEC endpoint that provides a JSON containing company tickers.
- `get_all_ciks(use_cache=True)`: Retrieves a tab-delimited list of institution names and their CIK numbers from the raw text archival file hosted by the SEC.
- Internal functions such as `_sec_range_read()` and `_zip_member_text()` perform HTTP range requests to efficiently download specific members of compressed SEC zip archives, avoiding full archive downloads.
- `_series_names_from_dataset()` builds a mapping from series IDs to human-readable series names from structured datasets on the SEC site by parsing TSV files inside zip archives.

All requests utilize an asynchronous request function `sec_amake_request` integrated with a caching mechanism to optimize request throughput and abide by SEC rate limits.

```mermaid
flowchart TD
    A["SEC HTTP API endpoints"]
    B["openbb_sec.utils.helpers.cached_request"]
    C["Async HTTP client with caching & rate-limiting"]
    D["Data processing to Pandas DataFrame"]
    
    A --> B
    B --> C
    C --> D
```

Sources: [openbb_platform/providers/sec/openbb_sec/utils/helpers.py:13-192]()

---

## 4. Filing Models and Parsing

The SEC provider defines specialized models and fetcher classes for filing data, extending OpenBB's core data abstractions.

### 4.1 Company Filings Fetching and Form 13F Parsing

- The `SecCompanyFilingsFetcher` fetches a company's filing metadata using symbol or CIK with support for filtering by form type.
- The `parse_13f.py` utility module enables processing of Form 13F-HR filings:
  - `get_13f_candidates(symbol, cik)` collects filings metadata filtered to 13F-HR filings, verifying support dates (post June 2013).
  - `get_complete_submission(url)` fetches the full submission text for a filing given its URL.
  - `parse_13f_hr(filing)` parses the 13F-HR complete submission including XML nested tables providing detailed holdings information.
  - Helper functions like `parse_header()`, `get_submission_type()`, and `get_period_ending()` extract important metadata from filing text headers.

This flow allows in-depth extraction and structured representation of institutional holdings disclosed in 13F filings.

```mermaid
flowchart LR
    F["Input: Symbol/CIK"]
    G["SecCompanyFilingsFetcher.fetch_data()"]
    H["get_13f_candidates()"]
    I["get_complete_submission()"]
    J["parse_13f_hr()"]
    
    F --> H
    H --> G
    G --> I
    I --> J
```

Sources: [openbb_platform/providers/sec/openbb_sec/utils/parse_13f.py:20-186]()

---

### 4.2 Company Facts and XBRL Statement Schema

- The `company_facts.py` module processes the rich XBRL-based company facts dataset, normalizing raw SEC filings data into standardized financial statements.
- The `StandardizedStatements` dataclass aggregates the three core statements: income statement, balance sheet, and cash flow statement, each represented as a list of long-format records keyed by period and line-item.
- The core function `resolve_company_facts()` (not fully shown here):
  - Parses raw SEC "facts" JSON, aligns tags to known XBRL schemas.
  - Applies imputation and reconciliation rules using the `StatementSchema` class which loads JSON schemas describing each financial line item and its mappings to XBRL tags.
  - Produces validated and normalized datasets ready for analysis or consumption downstream.
- The `StatementSchema` class (defined in `_schema.py`) orchestrates loading of JSON schema files defining the structure, tag mappings, and relations of financial statements.
- The schema supports company type detection (e.g., industrial, financial, insurance) directing accurate interpretation of facts and applies rigorous validation including identity enforcement and fiscal reconciliation.

This module is the backbone of the SEC provider's ability to convert raw structured data into reliable financial statement data.

```mermaid
flowchart TD
    raw_facts["Raw SEC XBRL Company Facts JSON"]
    schema["StatementSchema (loaded JSON schemas)"]
    resolve["resolve_company_facts()"]
    standardized["StandardizedStatements (income, balance, cash flow)"]
    
    raw_facts --> resolve
    schema --> resolve
    resolve --> standardized
```

Sources:  
- [openbb_platform/providers/sec/openbb_sec/utils/company_facts.py:1-192]()  
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_schema.py:1-186]()  
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/schemas/income_statement.json:1-238]()  
- [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_detection.py:1-204]()

---

## 5. Filing Type Detection and Metadata Resolution

The `statement_schema/_detection.py` module provides heuristics and algorithms to classify company types (industrial, financial, insurance, diversified) by evaluating presence and significance of specific XBRL tags in company facts.

- It computes signal counts and revenue/shares proportions to assign a company type.
- Implements detection of:
  - Filing frequencies (annual, quarterly).
  - Preliminary facts versus final data.
  - Superseded filings and corrections.
- Offers date parsing and fiscal metadata extraction for nuanced period mapping.

This functionality ensures the financial statement extraction respects the company’s context and reporting practices.

Sources: [openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_detection.py:1-204]()

---

## 6. Specialized Fetchers: CIK Mapping & Management Discussion & Analysis (MDA)

### 6.1 CIK Mapping Fetcher

- `SecCikMapFetcher` extends a generic Fetcher to map ticker symbols to SEC CIK numbers.
- It uses internal helper `symbol_map` to resolve symbol-to-CIK mapping asynchronously with optional caching.
- Raises an `OpenBBError` if the symbol is not found, ensuring clean error handling at Fetcher usage.

### 6.2 MD&A Fetcher

- `SecManagementDiscussionAnalysisFetcher` targets extraction of the Management Discussion & Analysis section from filings.
- It retrieves filing metadata, then downloads and parses HTML indices to locate MD&A content (exhibit/item 7), extracting it optionally as raw HTML or formatted markdown tables.
- Parsing uses robust HTML parsing tools like BeautifulSoup with document indexing.

```mermaid
graph TD
    Req["Request: Symbol or CIK"]
    CIKMap["SecCikMapFetcher"]
    CompanyFilings["SecCompanyFilingsFetcher"]
    MDADetails["SecManagementDiscussionAnalysisFetcher"]
    HTMLParse["HTML Index Parsing for Exhibits"]
    Content["Extracted MD&A Content"]
    
    Req --> CIKMap
    Req --> MDADetails
    MDADetails --> CompanyFilings
    CompanyFilings --> HTMLParse
    HTMLParse --> Content
```

Sources:  
- [openbb_platform/providers/sec/openbb_sec/models/cik_map.py:1-59]()  
- [openbb_platform/providers/sec/openbb_sec/models/management_discussion_analysis.py:1-183]()

---

## 7. Data Flow Diagram: SEC Filing Ingestion to Standardized Output

```mermaid
flowchart TB
    subgraph Ingestion
        A1["SEC API Endpoints: Company tickers, company CIKs, filings, archives"]
        A2["Async HTTP Requests with Caching & Rate-limiting"]
        A3["Raw Filing Text and XBRL Structured Data"]
    end

    subgraph Parsing_and_Processing
        B1["Helpers and Parsers: HTML, XML, SGML"]
        B2["Specialized Parsers: Form 13F, Form 4"]
        B3["Company Facts Extraction & XBRL Schema Mapping"]
        B4["Filing Type Detection & Metadata Resolution"]
        B5["StandardizedStatements Data Models"]
    end

    subgraph Fetchers_and_API
        C1["SecCompanyFilingsFetcher"]
        C2["SecCikMapFetcher"]
        C3["SecManagementDiscussionAnalysisFetcher"]
        C4["SEC Provider Registration & REST Router"]
    end

    A1 --> A2 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4 --> B5
    B5 --> C1
    C2 --> C1
    C1 --> C3
    C3 --> C4
```

This end-to-end flow illustrates how external SEC API data is asynchronously fetched, cached, parsed using helpers and specialized routines, converted into standardized financial statement data, and exposed via the SEC provider's fetchers and router interfaces for consumption across OpenBB platforms.

---

## 8. Summary of Key Code Entities

| Component                                | Description                                                                                 | File & Lines                          |
|-----------------------------------------|---------------------------------------------------------------------------------------------|-------------------------------------|
| `get_all_companies()`                   | Async fetch returns DataFrame with all SEC company tickers and CIKs.                        | `utils/helpers.py:23-53`             |
| `SecCompanyFilingsFetcher`               | Fetcher for company filings metadata by symbol or CIK.                                    | `models/company_filings.py` (referenced in parse_13f.py) |
| `parse_13f_hr()`                        | Parses 13F-HR filing XML content extracting holdings details.                              | `utils/parse_13f.py:122-186`         |
| `StandardizedStatements`                | Dataclass holding income statement, balance sheet, and cash flow statement data.           | `utils/company_facts.py:136-153`     |
| `resolve_company_facts()`               | Converts raw SEC XBRL company facts into standardized statement records with imputation.   | `utils/company_facts.py:100-192`     |
| `StatementSchema`                      | Loads JSON schemas that map XBRL tags to standard financial statement line items.           | `utils/statement_schema/_schema.py` |
| `detect_type()`                        | Classifies company type (industrial, insurance, etc.) by tag inspection and data recency.  | `utils/statement_schema/_detection.py` |
| `SecCikMapFetcher`                     | Fetcher resolving ticker symbols to SEC CIK numbers with caching.                          | `models/cik_map.py:27-60`            |
| `SecManagementDiscussionAnalysisFetcher` | Fetcher to extract textual Management Discussion & Analysis section from filings.           | `models/management_discussion_analysis.py:82-183` |

---

## 9. Conclusion

The SEC Provider is a sophisticated and integral extension of the OpenBB Platform, delivering deep ingestion capabilities of SEC filings data by combining asynchronous data fetching, robust parsing of varied filing formats, and domain-aware normalization of financial data. Its architecture leverages extensible fetcher classes with well-defined query and data models, feeding seamless integration into higher-level consumption surfaces such as APIs, routers, and analytical tools.

---

# References and Sources

- openbb_platform/providers/sec/pyproject.toml:1-67  
- openbb_platform/providers/sec/openbb_sec/utils/helpers.py:13-192  
- openbb_platform/providers/sec/openbb_sec/utils/parse_13f.py:20-186  
- openbb_platform/providers/sec/openbb_sec/utils/company_facts.py:1-192  
- openbb_platform/providers/sec/openbb_sec/utils/statement_schema/_detection.py:1-204  
- openbb_platform/providers/sec/openbb_sec/models/cik_map.py:1-60  
- openbb_platform/providers/sec/openbb_sec/models/management_discussion_analysis.py:1-183

---

# Page: Macro Providers: FRED, Federal Reserve, OECD, IMF, ECB, BLS

# 4.2 Macro Providers: FRED, Federal Reserve, OECD, IMF, ECB, BLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/app/version.py](openbb_platform/core/openbb_core/app/version.py)
- [openbb_platform/core/openbb_core/provider/standard_models/composite_leading_indicator.py](openbb_platform/core/openbb_core/provider/standard_models/composite_leading_indicator.py)
- [openbb_platform/core/openbb_core/provider/standard_models/gdp_forecast.py](openbb_platform/core/openbb_core/provider/standard_models/gdp_forecast.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/assets/historical_releases.json](openbb_platform/providers/federal_reserve/openbb_federal_reserve/assets/historical_releases.json)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py](openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/utils/fomc_documents.py](openbb_platform/providers/federal_reserve/openbb_federal_reserve/utils/fomc_documents.py)
- [openbb_platform/providers/federal_reserve/tests/record/http/test_federal_reserve_fetchers/test_federal_reserve_fomc_documents_fetcher_urllib3_v2.yaml](openbb_platform/providers/federal_reserve/tests/record/http/test_federal_reserve_fetchers/test_federal_reserve_fomc_documents_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/fred/openbb_fred/models/consumer_price_index.py](openbb_platform/providers/fred/openbb_fred/models/consumer_price_index.py)
- [openbb_platform/providers/fred/openbb_fred/models/economic_calendar.py](openbb_platform/providers/fred/openbb_fred/models/economic_calendar.py)
- [openbb_platform/providers/fred/openbb_fred/models/high_quality_market.py](openbb_platform/providers/fred/openbb_fred/models/high_quality_market.py)
- [openbb_platform/providers/fred/openbb_fred/models/manufacturing_outlook_ny.py](openbb_platform/providers/fred/openbb_fred/models/manufacturing_outlook_ny.py)
- [openbb_platform/providers/fred/openbb_fred/models/non_farm_payrolls.py](openbb_platform/providers/fred/openbb_fred/models/non_farm_payrolls.py)
- [openbb_platform/providers/fred/openbb_fred/models/personal_consumption_expenditures.py](openbb_platform/providers/fred/openbb_fred/models/personal_consumption_expenditures.py)
- [openbb_platform/providers/fred/openbb_fred/models/regional.py](openbb_platform/providers/fred/openbb_fred/models/regional.py)
- [openbb_platform/providers/fred/openbb_fred/models/release_table.py](openbb_platform/providers/fred/openbb_fred/models/release_table.py)
- [openbb_platform/providers/fred/openbb_fred/models/retail_prices.py](openbb_platform/providers/fred/openbb_fred/models/retail_prices.py)
- [openbb_platform/providers/fred/openbb_fred/models/search.py](openbb_platform/providers/fred/openbb_fred/models/search.py)
- [openbb_platform/providers/fred/openbb_fred/models/series.py](openbb_platform/providers/fred/openbb_fred/models/series.py)
- [openbb_platform/providers/fred/openbb_fred/models/tips_yields.py](openbb_platform/providers/fred/openbb_fred/models/tips_yields.py)
- [openbb_platform/providers/fred/openbb_fred/utils/fred_helpers.py](openbb_platform/providers/fred/openbb_fred/utils/fred_helpers.py)
- [openbb_platform/providers/imf/README.md](openbb_platform/providers/imf/README.md)
- [openbb_platform/providers/imf/openbb_imf/__init__.py](openbb_platform/providers/imf/openbb_imf/__init__.py)
- [openbb_platform/providers/imf/openbb_imf/models/available_indicators.py](openbb_platform/providers/imf/openbb_imf/models/available_indicators.py)
- [openbb_platform/providers/imf/openbb_imf/models/direction_of_trade.py](openbb_platform/providers/imf/openbb_imf/models/direction_of_trade.py)
- [openbb_platform/providers/imf/openbb_imf/models/economic_indicators.py](openbb_platform/providers/imf/openbb_imf/models/economic_indicators.py)
- [openbb_platform/providers/imf/openbb_imf/utils/dot_helpers.py](openbb_platform/providers/imf/openbb_imf/utils/dot_helpers.py)
- [openbb_platform/providers/imf/openbb_imf/utils/helpers.py](openbb_platform/providers/imf/openbb_imf/utils/helpers.py)
- [openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_direction_of_trade_fetcher_urllib3_v2.yaml](openbb_platform/providers/imf/tests/record/http/test_imf_fetchers/test_imf_direction_of_trade_fetcher_urllib3_v2.yaml)
- [openbb_platform/providers/imf/tests/test_imf_fetchers.py](openbb_platform/providers/imf/tests/test_imf_fetchers.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/composite_leading_indicator.py](openbb_platform/providers/oecd/openbb_oecd/models/composite_leading_indicator.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/gdp_forecast.py](openbb_platform/providers/oecd/openbb_oecd/models/gdp_forecast.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/gdp_nominal.py](openbb_platform/providers/oecd/openbb_oecd/models/gdp_nominal.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/gdp_real.py](openbb_platform/providers/oecd/openbb_oecd/models/gdp_real.py)
- [openbb_platform/providers/oecd/openbb_oecd/models/unemployment.py](openbb_platform/providers/oecd/openbb_oecd/models/unemployment.py)
- [openbb_platform/providers/oecd/openbb_oecd/utils/helpers.py](openbb_platform/providers/oecd/openbb_oecd/utils/helpers.py)
- [openbb_platform/providers/oecd/tests/record/http/test_oecd_fetchers/test_oecd_composite_leading_indicator_fetcher_urllib3_v2.yaml](openbb_platform/providers/oecd/tests/record/http/test_oecd_fetchers/test_oecd_composite_leading_indicator_fetcher_urllib3_v2.yaml)

</details>



This section details the macroeconomic data providers integrated into the OpenBB Open Data Platform (ODP), focusing on their fetcher models, data flow, key classes and functions, and helper utilities. The providers include:

- **FRED** (Federal Reserve Economic Data)
- **Federal Reserve** (including FOMC documents and monetary policy releases)
- **OECD** (Organisation for Economic Co-operation and Development)
- **IMF** (International Monetary Fund)
- **ECB** (European Central Bank)
- **BLS** (Bureau of Labor Statistics)

These providers offer access to a wide array of macroeconomic data series, release tables, search capabilities, regional data, and specialized document retrieval (e.g., FOMC materials). This page explains the implementation architecture, highlighting the fetcher classes that follow a standard pattern extending the OpenBB provider framework, along with detailed data flow diagrams to connect domain concepts with code entities.

---

## 1. Purpose and Scope

The macroeconomic providers form a critical data domain within the OpenBB Platform, serving economic indicators, releases, and related documentation useful for macroeconomic analysis, research, and trading insights. Each provider package typically:

- Defines **QueryParams** classes to validate and transform user queries.
- Defines **Data** classes modeling the response structures.
- Implements **Fetcher** classes to perform asynchronous data fetching, typically over REST APIs.
- Includes helper utilities to support data parsing, transformation, caching, and rate limiting.
- Supports search, series retrieval, release calendar fetching, and document downloads (e.g., FOMC PDFs).

This page covers the internal implementation of these macro providers to enable developers and advanced users to understand how queries are processed and data is returned.

---

## 2. FRED Provider

### 2.1 Overview

The FRED provider is implemented under the `openbb_platform/providers/fred` namespace. It provides access to:

- **Series** data (time series for economic indicators)
- **Search** operations over series metadata
- **Economic Release Tables**
- **Regional Data**
- Additional models for specialized series (e.g., manufacturing outlooks, consumer price indexes, TIPS yields)

### 2.2 Core Classes and Data Flow

The provider model follows a standard pattern:

- **QueryParams** classes define and validate input parameters using Pydantic.
- **Data** classes represent the structured output data.
- **Fetcher** classes implement asynchronous data extraction and transformation logic.

These classes inherit from OpenBB core abstractions:

- `QueryParams` from `openbb_core.provider.abstract.query_params.QueryParams`
- `Data` from `openbb_core.provider.abstract.data.Data`
- `Fetcher` from `openbb_core.provider.abstract.fetcher.Fetcher`

Typical fetcher lifecycle methods include:

- `transform_query`: Synchronous method to convert raw dict inputs into strongly typed QueryParams classes, applying validation and default logic.
- `aextract_data`: Asynchronous method performing the actual HTTP API calls and data retrieval.
- `transform_data`: Synchronous method converting raw JSON or dict data into typed `Data` objects or annotated results, sometimes using pandas for tabular processing.

This clean separation ensures robust input validation, clear asynchronous I/O handling, and consistent data output types.

### 2.3 Major Fetchers

#### 2.3.1 FredSeriesFetcher

- Fetches time series data by one or more series IDs.
- Transforms and validates query parameters through `FredSeriesQueryParams`, supporting symbols, date ranges, frequency aggregation, transforms, and limits.
- Uses asynchronous HTTP calls to fetch metadata and observations (`series` and `series/observations` FRED endpoints).
- Processes results with pandas to build date-value dictionaries.
- Supports concurrency with `asyncio.gather`.

#### 2.3.2 FredSearchFetcher

- Supports flexible search over FRED's series and releases metadata.
- Implements parameters to handle full-text, series ID, or release searches.
- Validates inputs to prevent incompatible parameters (e.g., `exclude_tag_names` requires `tag_names`).
- Enables sorting, filtering, and pagination.
- Produces processed `FredSearchData` objects with attribute aliases.

#### 2.3.3 FredReleaseTableFetcher

- Fetches hierarchical economic release tables for specified release IDs.
- Supports querying multiple dates with joins and adjusts date queries according to release frequency.
- Parses hierarchical `element_id` parent-child structures.
- Parse values with pandas and numpy to handle data and metadata fields.

#### 2.3.4 FredEconomicCalendarFetcher

- Retrieves FRED economic calendar event data for date ranges or specific releases.
- Parses HTML content with pandas `read_html` and BeautifulSoup for link extraction.
- Supports pagination and concurrent fetching of multiple pages with asynchronous calls.
- Normalizes event dates and times and associates release IDs.

#### 2.3.5 FredRegionalDataFetcher

- Supports querying regional-level data either by series group or by individual series.
- Requires additional parameters for series groups including region type, frequency, units, and aggregation methods.
- Includes validation logic to ensure required fields are present when `is_series_group` is True.
- Produces enriched regional data models.

### 2.4 Data Flow Diagram for FRED Fetchers

```mermaid
flowchart TD
    UI["User Query (e.g., series_id, search_text)"]
    subgraph "FRED Provider"
        direction TB
        QP[("FredSeriesQueryParams / FredSearchQueryParams / etc.")]
        TF["transform_query(params)"]
        FE["aextract_data(query, credentials)"]
        TD["transform_data(query, data)"]
        DP["Data Payload (list of Data objects)"]
    end

    UI --> QP
    QP --> TF
    TF --> FE
    FE --> TD
    TD --> DP
```

### 2.5 Selected Files and Classes

| Entity                    | Description                                                   | File Path and Lines              |
|---------------------------|---------------------------------------------------------------|---------------------------------|
| `FredSeriesQueryParams`   | Validates and aliases series query parameters                  | `openbb_platform/providers/fred/openbb_fred/models/series.py:18-91` |
| `FredSeriesFetcher`       | Fetches and processes series data asynchronously                | `openbb_platform/providers/fred/openbb_fred/models/series.py:99-208` |
| `FredSearchQueryParams`   | Search parameters with validation and filters                   | `openbb_platform/providers/fred/openbb_fred/models/search.py:19-117` |
| `FredSearchFetcher`       | Performs FRED search API calls asynchronously                    | `openbb_platform/providers/fred/openbb_fred/models/search.py:138-311` |
| `FredReleaseTableFetcher` | Handles FRED release table data fetching and hierarchical parsing| `openbb_platform/providers/fred/openbb_fred/models/release_table.py:113-314` |
| `FredEconomicCalendarFetcher` | Gets FRED economic event releases calendar                     | `openbb_platform/providers/fred/openbb_fred/models/economic_calendar.py:30-221` |
| `FredRegionalDataFetcher` | Retrieves geographic breakdown series data                      | `openbb_platform/providers/fred/openbb_fred/models/regional.py:201-274` |

Sources:  
`openbb_platform/providers/fred/openbb_fred/models/series.py`(),  
`openbb_platform/providers/fred/openbb_fred/models/search.py`(),  
`openbb_platform/providers/fred/openbb_fred/models/release_table.py`(),  
`openbb_platform/providers/fred/openbb_fred/models/economic_calendar.py`(),  
`openbb_platform/providers/fred/openbb_fred/models/regional.py`()

---

## 3. Federal Reserve Provider

### 3.1 Overview

The Federal Reserve extension focuses on specialized data beyond the base FRED API, notably:

- **FOMC documents** such as minutes, projections, press releases, transcripts, Beige Books, and other monetary policy materials.
- Document retrieval supports filters by year, document type, and format (e.g., PDF).
- Combines current FOMC documents scraped from the Federal Reserve website with bundled historical releases.

The implementation primarily resides in `openbb_federal_reserve`.

### 3.2 FOMC Documents Model and Fetcher

- `FederalReserveFomcDocumentsQueryParams` defines parameters for querying documents, including `year` and `document_type` validated against a set of enumerated document categories.
- `FederalReserveFomcDocumentsData` models individual document metadata fields: date, document type, format, and URL.
- `FederalReserveFomcDocumentsFetcher` orchestrates asynchronous fetching via the helper function `get_fomc_documents_by_year`.
- The fetcher raises an `EmptyDataError` if no documents match the filters.

### 3.3 Caching and Utilities

- Uses `functools.lru_cache` and a custom `disk_cached` decorator to cache FOMC document listings.
- Cache TTL is dynamically tied to the number of seconds until the next scheduled FOMC release, optimizing timely refreshes.
- Scrapes HTML from the Federal Reserve website using BeautifulSoup.
- Identifies document types based on URL patterns and filenames.
- Provides filtering for PDF-only documents, years, and document types for targeted retrieval.

### 3.4 Data Flow Diagram for Federal Reserve FOMC Documents

```mermaid
flowchart TD
    User["User Query (year, document_type)"]
    QP["FederalReserveFomcDocumentsQueryParams"]
    TF["transform_query(params)"]
    Fetch["FederalReserveFomcDocumentsFetcher.aextract_data(query)"]
    Helper["get_fomc_documents_by_year(year, document_type)"]
    Cached["Cache: disk_cached & lru_cache"]
    Data["List[FederalReserveFomcDocumentsData]"]
    
    User --> QP
    QP --> TF
    TF --> Fetch
    Fetch --> Helper
    Helper --> Cached
    Cached --> Data
```

### 3.5 Selected Files and Classes

| Entity                              | Description                                 | File Path and Lines                         |
|-----------------------------------|---------------------------------------------|---------------------------------------------|
| `FederalReserveFomcDocumentsQueryParams` | Query parameters for year and document type | `openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py:32-77` |
| `FederalReserveFomcDocumentsData`          | Data model representing document metadata   | `openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py:79-127`  |
| `FederalReserveFomcDocumentsFetcher`       | Asynchronous fetcher for FOMC document data | `openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py:129-167` |
| Helper functions `get_fomc_documents_by_year`, `get_current_fomc_documents` | Utilities with caching, scraping, filtering | `openbb_platform/providers/federal_reserve/openbb_federal_reserve/utils/fomc_documents.py:1-217`    |

Sources:  
`openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py`(),  
`openbb_platform/providers/federal_reserve/openbb_federal_reserve/utils/fomc_documents.py`()

---

## 4. IMF Provider

### 4.1 Overview

The IMF provider exposes access to international macroeconomic indicators, trade data, and specialized datasets.

Implemented under the `openbb_imf` namespace, it supports:

- Complex querying of hierarchical IMF datasets (dataflows).
- Filtering by symbol (indicator), country, frequency, transform, and dimensions.
- Data pivoting options.

### 4.2 Implementation Highlights

- `ImfEconomicIndicatorsQueryParams` extends `EconomicIndicatorsQueryParams` with rich parameter metadata for symbol, country, frequency, transformation, and dimension filters.
- Extensive widget metadata supports dynamic frontend option fetching for symbols, countries, and transformations.
- Uses helper modules to parse IMF time periods, detect indicator dimensions, and translate raw error messages into user-friendly warnings.
- Fetchers support hierarchical table identifiers and individual indicator codes.
- Data transformation manages complex multi-dimensional outputs.

### 4.3 Selected Files

| Entity                      | File Path                             |
|-----------------------------|-------------------------------------|
| `ImfEconomicIndicatorsQueryParams` | `openbb_platform/providers/imf/openbb_imf/models/economic_indicators.py` |

Sources:  
`openbb_platform/providers/imf/openbb_imf/models/economic_indicators.py`()

---

## 5. OECD, ECB, and BLS Providers

The OECD, ECB, and BLS providers also follow a similar pattern of implementation seen in FRED and IMF:

- Define domain-specific QueryParams and Data models extending OpenBB core abstractions.
- Provide Fetchers that asynchronously fetch data from their respective REST APIs.
- Use caching, pagination handling, and utility functions for data parsing.

For example, the OECD unemployment fetcher (`OECDUnemploymentFetcher`) uses country, sex, age, and seasonal adjustment filters, queries with `OecdQueryBuilder`, and validates data via Pydantic models.

Implementation details are analogous to the FRED provider with provider-specific endpoint logic.

---

## 6. Provider Framework and Helpers

### 6.1 Fetcher Abstraction

All macroeconomic fetchers extend the generic `Fetcher[QP, DataType]` class provided by the OpenBB core framework. This setup ensures:

- Asynchronous extraction of data (`aextract_data`).
- Credential passing for APIs requiring auth (e.g., FRED API key).
- Query parameter transformation and validation (`transform_query`).
- Data transformation with typed outputs (`transform_data`), often producing `AnnotatedResult` or lists of `Data` objects.

### 6.2 QueryParams

- Pydantic-based, strongly typed models extending `QueryParams` or specific standard models.
- Detailed field definitions support input validation, default setting, and JSON Schema generation for UI and API.
- Alias mappings simplify user interfaces (e.g., `symbol` → `series_id`).
- Field validators apply additional sanity checks.

### 6.3 Data Models

- Derived from `Data` base classes, wrapping standard core domain models.
- Document field meanings via extensive `Field` metadata.
- Support serialization and consumption in views, tables, and charts.

### 6.4 Helpers and Utilities

- **Rate limiting:** Utilities like `fred_get` control API request pacing.
- **Query builders:** Create parameterized URLs for API endpoints.
- **Caching:** Decorators such as `disk_cached` and `lru_cache` implement multi-level caching based on domain TTLs (e.g., next FOMC release time).
- **Parsers:** Pandas HTML parsing and custom tree processing for hierarchical release tables and calendars.
- **Error handling:** Custom exceptions propagate meaningful messages to users.

---

## 7. Integration and Usage Summary

Application consumers use domain routers to submit macroeconomic queries, which are routed to provider fetchers. The typical workflow is:

1. **Input Transformation:** Convert raw input dicts to validated QueryParams.
2. **Credential injection:** Use API keys or tokens when required.
3. **Async Fetching:** Perform asynchronous parallel requests to external APIs.
4. **Raw Data Parsing:** Parse JSON/HTML responses into intermediate structures.
5. **Output Transformation:** Build structured response models (typed Data or AnnotatedResult).
6. **Caching:** Store results transparently to improve performance.

Output is consumed via CLI, REST API, desktop app, and widget frameworks with consistent metadata and schema support.

---

# Summary Mermaid Diagram: Macro Providers to Key Fetcher Classes

```mermaid
flowchart TD
    subgraph "Macro Data Providers"
        FRED["FRED API"]
        FED_RES["Federal Reserve (FOMC Documents etc.)"]
        IMF["IMF"]
        OECD["OECD"]
        ECB["ECB"]
        BLS["BLS"]
    end

    subgraph "OpenBB Provider Classes"
        FredSeriesFetcher["FredSeriesFetcher\n(openbb_fred/models/series.py)"]
        FredSearchFetcher["FredSearchFetcher\n(openbb_fred/models/search.py)"]
        FredReleaseTableFetcher["FredReleaseTableFetcher\n(openbb_fred/models/release_table.py)"]
        FredEconomicCalendarFetcher["FredEconomicCalendarFetcher\n(openbb_fred/models/economic_calendar.py)"]
        FredRegionalDataFetcher["FredRegionalDataFetcher\n(openbb_fred/models/regional.py)"]

        FederalReserveFOMCFetcher["FederalReserveFomcDocumentsFetcher\n(openbb_federal_reserve/models/fomc_documents.py)"]

        ImfEconomicIndicatorsFetcher["ImfEconomicIndicatorsFetcher\n(openbb_imf/models/economic_indicators.py)"]
    end

    FRED --> FredSeriesFetcher
    FRED --> FredSearchFetcher
    FRED --> FredReleaseTableFetcher
    FRED --> FredEconomicCalendarFetcher
    FRED --> FredRegionalDataFetcher

    FED_RES --> FederalReserveFOMCFetcher

    IMF --> ImfEconomicIndicatorsFetcher

    %% OECD, ECB, BLS as place holders (implementation similar)
    OECD -.-> "OECD Fetchers"
    ECB -.-> "ECB Fetchers"
    BLS -.-> "BLS Fetchers"
```

---

# Summary Table: Macro Provider Key Fetchers

| Provider         | Fetcher Class Name                   | Supported Data Types                                | Notable Helpers / Utilities                     |
|------------------|------------------------------------|----------------------------------------------------|------------------------------------------------|
| **FRED**         | `FredSeriesFetcher`                 | Time series data of economic indicators            | Rate limiter, API URL builder                   |
|                  | `FredSearchFetcher`                 | Search over series and releases                      | Query validation                                |
|                  | `FredReleaseTableFetcher`           | Release tables with hierarchical data               | Date converters, hierarchical parsers          |
|                  | `FredEconomicCalendarFetcher`      | Economic releases calendar                           | HTML parsers, multi-page fetch                  |
|                  | `FredRegionalDataFetcher`           | Regional economic data                               | Series group validation                          |
| **Federal Reserve** | `FederalReserveFomcDocumentsFetcher` | FOMC PDFs, Minutes, Monetary Policy Docs            | disk caching, document scraper                   |
| **IMF**           | `ImfEconomicIndicatorsFetcher`      | Wide economic indicators and datasets                | Complex dimension parsing, error translation     |
| **OECD**, **ECB**, **BLS** | Similar fetchers (not detailed)        | Various economic datasets                            | Similar abstractions as FRED/IMF                 |

---

### References

- `openbb_platform/providers/fred/openbb_fred/models/series.py`  
- `openbb_platform/providers/fred/openbb_fred/models/search.py`  
- `openbb_platform/providers/fred/openbb_fred/models/release_table.py`  
- `openbb_platform/providers/fred/openbb_fred/models/economic_calendar.py`  
- `openbb_platform/providers/fred/openbb_fred/models/regional.py`  
- `openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/fomc_documents.py`  
- `openbb_platform/providers/federal_reserve/openbb_federal_reserve/utils/fomc_documents.py`  
- `openbb_platform/providers/imf/openbb_imf/models/economic_indicators.py`  

---

This completes the detailed technical documentation on the macroeconomic data providers integrated into the OpenBB Platform, covering their fetcher models, data flow, and helpers.

---

# Page: Market Providers: Nasdaq, CBOE, TMX, FINRA, CFTC, Deribit

# Market Providers: Nasdaq, CBOE, TMX, FINRA, CFTC, Deribit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/core/openbb_core/provider/standard_models/bond_prices.py](openbb_platform/core/openbb_core/provider/standard_models/bond_prices.py)
- [openbb_platform/core/openbb_core/provider/standard_models/bond_reference.py](openbb_platform/core/openbb_core/provider/standard_models/bond_reference.py)
- [openbb_platform/core/openbb_core/provider/standard_models/bond_trades.py](openbb_platform/core/openbb_core/provider/standard_models/bond_trades.py)
- [openbb_platform/core/openbb_core/provider/standard_models/calendar_dividend.py](openbb_platform/core/openbb_core/provider/standard_models/calendar_dividend.py)
- [openbb_platform/core/openbb_core/provider/standard_models/cot.py](openbb_platform/core/openbb_core/provider/standard_models/cot.py)
- [openbb_platform/core/openbb_core/provider/standard_models/cot_search.py](openbb_platform/core/openbb_core/provider/standard_models/cot_search.py)
- [openbb_platform/core/openbb_core/provider/standard_models/historical_dividends.py](openbb_platform/core/openbb_core/provider/standard_models/historical_dividends.py)
- [openbb_platform/core/openbb_core/provider/standard_models/otc_aggregate.py](openbb_platform/core/openbb_core/provider/standard_models/otc_aggregate.py)
- [openbb_platform/core/openbb_core/provider/standard_models/treasury_auctions.py](openbb_platform/core/openbb_core/provider/standard_models/treasury_auctions.py)
- [openbb_platform/core/openbb_core/provider/standard_models/treasury_prices.py](openbb_platform/core/openbb_core/provider/standard_models/treasury_prices.py)
- [openbb_platform/core/tests/api/test_router/test_commands_dataclass.py](openbb_platform/core/tests/api/test_router/test_commands_dataclass.py)
- [openbb_platform/providers/cboe/openbb_cboe/utils/vix.py](openbb_platform/providers/cboe/openbb_cboe/utils/vix.py)
- [openbb_platform/providers/cftc/README.md](openbb_platform/providers/cftc/README.md)
- [openbb_platform/providers/cftc/integration/test_cftc_api.py](openbb_platform/providers/cftc/integration/test_cftc_api.py)
- [openbb_platform/providers/cftc/integration/test_cftc_python.py](openbb_platform/providers/cftc/integration/test_cftc_python.py)
- [openbb_platform/providers/cftc/openbb_cftc/cftc_router.py](openbb_platform/providers/cftc/openbb_cftc/cftc_router.py)
- [openbb_platform/providers/cftc/openbb_cftc/models/cot.py](openbb_platform/providers/cftc/openbb_cftc/models/cot.py)
- [openbb_platform/providers/cftc/openbb_cftc/models/cot_search.py](openbb_platform/providers/cftc/openbb_cftc/models/cot_search.py)
- [openbb_platform/providers/cftc/openbb_cftc/utils/__init__.py](openbb_platform/providers/cftc/openbb_cftc/utils/__init__.py)
- [openbb_platform/providers/cftc/pyproject.toml](openbb_platform/providers/cftc/pyproject.toml)
- [openbb_platform/providers/finra/openbb_finra/models/otc_aggregate.py](openbb_platform/providers/finra/openbb_finra/models/otc_aggregate.py)
- [openbb_platform/providers/finra/openbb_finra/utils/helpers.py](openbb_platform/providers/finra/openbb_finra/utils/helpers.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/__init__.py](openbb_platform/providers/nasdaq/openbb_nasdaq/__init__.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/calendar_dividend.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/calendar_dividend.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/calendar_earnings.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/calendar_earnings.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/company_filings.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/company_filings.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/economic_calendar.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/economic_calendar.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/equity_screener.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/equity_screener.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/historical_dividends.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/historical_dividends.py)
- [openbb_platform/providers/sec/openbb_sec/models/institutions_search.py](openbb_platform/providers/sec/openbb_sec/models/institutions_search.py)
- [openbb_platform/providers/sec/openbb_sec/models/sic_search.py](openbb_platform/providers/sec/openbb_sec/models/sic_search.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/bond_prices.py](openbb_platform/providers/tmx/openbb_tmx/models/bond_prices.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/calendar_earnings.py](openbb_platform/providers/tmx/openbb_tmx/models/calendar_earnings.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/equity_quote.py](openbb_platform/providers/tmx/openbb_tmx/models/equity_quote.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/etf_countries.py](openbb_platform/providers/tmx/openbb_tmx/models/etf_countries.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/etf_holdings.py](openbb_platform/providers/tmx/openbb_tmx/models/etf_holdings.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/etf_info.py](openbb_platform/providers/tmx/openbb_tmx/models/etf_info.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/etf_search.py](openbb_platform/providers/tmx/openbb_tmx/models/etf_search.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/etf_sectors.py](openbb_platform/providers/tmx/openbb_tmx/models/etf_sectors.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/index_sectors.py](openbb_platform/providers/tmx/openbb_tmx/models/index_sectors.py)
- [openbb_platform/providers/tmx/openbb_tmx/models/treasury_prices.py](openbb_platform/providers/tmx/openbb_tmx/models/treasury_prices.py)
- [openbb_platform/providers/tmx/openbb_tmx/utils/helpers.py](openbb_platform/providers/tmx/openbb_tmx/utils/helpers.py)

</details>



This page provides a detailed technical overview of the OpenBB Platform's implementations for market and exchange data providers. It covers the integration with Nasdaq, CBOE, TMX, FINRA, CFTC, and Deribit markets. These providers supply a range of financial data including equity quotes, screeners, options chains, bond pricing, OTC aggregates, Commitment of Traders (COT) reports, and derivatives data. Technical details about implementation, data flow, key classes and functions are included, illustrated by architecture diagrams linking the natural language business domain to code entities.

---

## 1. Overview and Scope

The market providers are integrated within the `openbb_platform/providers` structure and abstract their data extraction logic via fetchers that adhere to a shared provider framework. Each provider exposes model classes defining query parameters and data schemas, along with fetcher classes responsible for querying remote APIs or scraping exchange sources asynchronously. Router extensions expose domain-specific commands using these fetchers which return strongly typed OBBject results.

This page covers:

- **Nasdaq** — Equity fundamentals, filings, calendar events, options, indices, news, bond yields, etc.
- **CBOE** — VIX futures utilities, options, equity quotes used primarily for derivatives data.
- **TMX** — Canadian market data including bond prices, ETF info and holdings, treasury prices, and calendar events.
- **FINRA** — OTC aggregate trading data, summarized weekly volumes and tiers.
- **CFTC** — Commitment of Traders reports, swap trade data, swap valuations, historical fixes, and CDS index trades.
- **Deribit** — Cryptocurrency derivatives data (not detailed in provided files but available in codebase).

---

## 2. Provider Framework and Data Flow

### 2.1 Provider and Fetcher Abstractions

Each market provider follows the **Provider** and **Fetcher** abstractions from the core platform `openbb_core.provider.abstract` modules:

- **Provider**: Aggregates multiple fetchers responsible for different data domains.
- **Fetcher**: Implements methods to transform queries, extract raw data, handle credentials, and transform results into typed data objects.

These abstractions enable modularity and standardize the interface against which routers and the CLI/desktop apps interact with market data.

### 2.2 Query-Transform-Extract-Response Cycle

1. **Query Transformation:** Input dict parameters are converted into typed QueryParams classes.
2. **Data Extraction:** Fetcher calls async or sync methods to query provider services, e.g., REST APIs or web-scraping.
3. **Data Transformation:** Raw JSON or DataFrame data is parsed and transformed into list of strongly typed Data models.
4. **Response Wrapping:** The router assembles these data models into an OBBject container for delivery to the client UI or API.

The key classes for each provider's fetchers and data models follow this pattern, supporting strong validation and consistent serialization.

Sources:  
- `openbb_platform/providers/nasdaq/openbb_nasdaq/__init__.py:1-140`()  
- `openbb_platform/providers/cftc/openbb_cftc/cftc_router.py:1-204`()  
- `openbb_platform/providers/finra/openbb_finra/models/otc_aggregate.py:1-197`()

---

## 3. Nasdaq Provider

### 3.1 Coverage and Fetchers

The Nasdaq provider supports a broad spectrum of market data contracts via specialized fetchers, including:

- Equity financial statements and ratios (`NasdaqBalanceSheetFetcher`, `NasdaqFinancialRatiosFetcher`)
- Company filings and news (`NasdaqCompanyFilingsFetcher`, `NasdaqCompanyNewsFetcher`)
- Calendar events: dividends, earnings, IPOs, splits
- Equity historical prices and quotes
- ETF info, holdings, exposures
- Indices, institutional ownership, insider trading
- Nordic market data (dividends, bond yields, historical, etc.)
- Options chains
- Price targets and consensus
- Crypto historical data through integration with crypto extensions
- Market status and movers

The provider conditionally aliases keys to match standard models if equivalent domain-specific extensions are installed (e.g., `openbb_equity` installs equity fetchers that override Nasdaq fetchers). This is handled via the `_key()` function that selects the appropriate fetcher key depending on installed extensions.

```mermaid
flowchart TD
  A["Nasdaq Provider (_fetcher_dict)"] -->|Maps keys| B["Fetcher Classes"]
  B --> C["NasdaqBalanceSheetFetcher"]
  B --> D["NasdaqCompanyFilingsFetcher"]
  B --> E["NasdaqEquityQuoteFetcher"]
  B --> F["NasdaqOptionsChainsFetcher"]
  B --> G["NasdaqFinancialRatiosFetcher"]
  B --> H["NasdaqInstitutionalOwnershipFetcher"]
  B --> I["NasdaqNordicBondYieldsFetcher"]
```

### 3.2 Implementation Example: Company Filings Fetcher

- **Query Params:** `NasdaqCompanyFilingsQueryParams` allows filtering by year, symbol, and form group (e.g., annual, quarterly, 8k).
- **Data Model:** `NasdaqCompanyFilingsData` parses and renames API response fields such as filing date, report type, URLs, and company info.
- **Data Extraction:** Uses requests session with retry on timeout, fetching paginated JSON from Nasdaq REST API.
- **Transformation:** Validates date formats and prunes empty fields.

This design enables detailed retrieval of SEC filings per symbol with error handling for unavailable data.

Sources:  
- `openbb_platform/providers/nasdaq/openbb_nasdaq/__init__.py:1-140`()  
- `openbb_platform/providers/nasdaq/openbb_nasdaq/models/company_filings.py:1-201`()

---

## 4. CBOE Provider

### 4.1 Specialized Utilities for VIX Futures

CBOE provider includes utility functions to handle VIX futures symbol mappings and expirations:

- Symbol sets for AM and EOD quotes (`VX_AM_SYMBOLS`, `VX_EOD_SYMBOL_TO_MONTH`)
- `get_front_month()` calculates roll month based on 3rd Wednesday of given date.
- `get_vx_symbols()` and `get_months()` map relative VX contract names to symbols and months with rotation logic.
- `check_date()` adjusts weekend dates to preceding Friday.

### 4.2 Fetching VIX Futures Current Prices

Fetcher uses `CboeEquityQuoteFetcher` to retrieve VX futures quotes with options for AM or EOD pricing, caching responses for performance.

```mermaid
flowchart TD
  A["User Request: VX Futures"] --> B["VIX Utilities (get_vx_symbols)"]
  B --> C["CboeEquityQuoteFetcher.fetch_data"]
  C --> D["Return DataFrame with expiration and price"]
```

Sources:  
- `openbb_platform/providers/cboe/openbb_cboe/utils/vix.py:1-241`()

---

## 5. TMX Provider

### 5.1 Data Types and Models

TMX provider supports Canadian market instruments:

- Bond prices: corporate bond yields, prices, and trades with query filters on ISIN, issue date, maturity date.
- ETFs: search, info, holdings, sectors, countries.
- Treasury prices: yield curves and auctions.
- Equity quotes and calendar events (earnings, dividends).

### 5.2 Bond Prices Fetcher Details

- **QueryParams:** `TmxBondPricesQueryParams` extends bond reference params to include filters like minimum issue date or last trade date.
- **DataModel:** `TmxBondPricesData` maps bond data like coupon rates, yield to maturity (YTM), last price, highest/lowest price, trades, issuer.
- **Transformations:** Normalize percentage fields from raw data.
- **Extraction:** Fetches a consolidated JSON file daily from TMX source and caches locally for up to one day.

The fetcher filters bonds by ISIN or maturity date to deliver relevant corporate bond pricing data.

Sources:  
- `openbb_platform/providers/tmx/openbb_tmx/models/bond_prices.py:1-196`()

---

## 6. FINRA Provider

### 6.1 OTC Aggregate Trading Data

The FINRA provider focuses on Over The Counter (OTC) aggregate trade data reported weekly:

- **QueryParams:** Includes symbol filters supporting multiple inputs, tier selection (T1, T2, OTCE), and ATS volume flag.
- **DataModel:** `FinraOTCAggregateData` captures weekly share quantity, trade counts, notional values, tier descriptions, product types, and update dates.
- **Extraction:** Uses asynchronous querying with FINRA's Query API client to fetch weekly summaries filtered by tiers and symbols.
- If no data found for requested tier or symbols, raises `EmptyDataError`.

### 6.2 Data Flow

```mermaid
flowchart TD
  A["query: FinraOTCAggregateQueryParams"] --> B["FinraOTCAggregateFetcher.transform_query"]
  B --> C["async fetch from FINRA Query API with filters"]
  C --> D["Filter rows with valid symbols"]
  D --> E["Transform rows to FinraOTCAggregateData list"]
  E --> F["Return transformed data list"]
```

Sources:  
- `openbb_platform/providers/finra/openbb_finra/models/otc_aggregate.py:1-197`()

---

## 7. CFTC Provider

### 7.1 Commitment of Traders and Swap Data Routers

CFTC wraps a large variety of commodity futures and swaps data through its router and fetchers:

- Commands include:
  - `cot_search` — Search Commitment of Traders report series.
  - `cot` — Retrieve COT reports filtered by codes and dates.
  - `cot_index` — Compute a normalized trader positioning index.
  - `cot_movers` — Identify large weekly changes.
  - `cot_positioning` — Track individual market positioning history.
  - `swap_trades`, `swap_valuation`, `swap_summary` — DTCC swap transaction and pricing data.
  - `historical_fixings` — Interest rate fixings history.
  - `cds_index_trades` — Credit default swaps trades.

### 7.2 Router Definition and Command Registration

- Uses the `Router` class from `openbb_core.app.router`.
- Commands use model annotations and provide metadata including OpenAPI examples and widget UI configuration.
- Each command wraps an async handler function returning `OBBject` results created from an `OpenBBQuery`.
- The router is registered as an extension through entry points and imported into the MCP server and CLI usage.

### 7.3 Example Command Handler

```python
@router.command(
    model="CftcCotSearch",
    examples=[APIEx(parameters={"provider": "cftc"})],
    widget_config={
        "name": "Commitment of Traders Search",
        "description": "Search for CFTC Commitment of Traders (COT) report series.",
        "category": "CFTC",
        "subCategory": "COT",
        "refetchInterval": False,
    },
)
async def cot_search(
    cc: CommandContext,
    provider_choices: ProviderChoices,
    standard_params: StandardParams,
    extra_params: ExtraParams,
) -> OBBject:
    """Search current Commitment of Traders Reports."""
    return await OBBject.from_query(OpenBBQuery(**locals()))
```

### 7.4 Test Coverage and Integration

- Detailed integration tests exercise multiple CFTC commands with a variety of parameter combinations.
- Tests assert response shapes and data consistency including date sorting and score ranges.

```mermaid
flowchart TD
  R[CFTC Router (cftc_router.py)] --> |defines| Cmd["Commands (e.g. cot_search, cot_index)"]
  Cmd --> FH[Fetcher Helpers & Models]
  Cmd --> O[OBBject]
  O --> UI[Client/UI Representation]
```

Sources:  
- `openbb_platform/providers/cftc/openbb_cftc/cftc_router.py:1-204`  
- `openbb_platform/providers/cftc/integration/test_cftc_python.py:1-254`  
- `openbb_platform/providers/cftc/openbb_cftc/pyproject.toml:1-95`()

---

## 8. Summary Mermaid Diagram: Market Providers Linking

```mermaid
flowchart LR
  subgraph "Natural Language Domain"
    NL1["Quotes, Screeners, Options Chains"]
    NL2["OTC Aggregates"]
    NL3["COT Reports"]
    NL4["Bond Prices"]
  end

  subgraph "Code Entity Space"
    NASDAQ["Nasdaq Provider Module\n`openbb_nasdaq`"]
    CBOE["Cboe VIX Utilities\n`openbb_cboe.utils.vix`"]
    TMX["TMX Bond Prices Fetcher\n`openbb_tmx.models.bond_prices`"]
    FINRA["FINRA OTC Fetcher\n`openbb_finra.models.otc_aggregate`"]
    CFTC["CFTC Router & Fetchers\n`openbb_cftc.cftc_router`"]
  end

  NL1 --> NASDAQ
  NL1 --> CBOE
  NL2 --> FINRA
  NL3 --> CFTC
  NL4 --> TMX
```

---

## 9. Key Files and Classes Reference Table

| Provider | Key Files | Key Classes/Functions | Notes |
|---------|------------|----------------------|-------|
| Nasdaq  | `openbb_nasdaq/__init__.py` | `NasdaqBalanceSheetFetcher`, `NasdaqCompanyFilingsFetcher`, `NasdaqOptionsChainsFetcher` | Conditional fetcher aliasing based on installed extensions |
| CBOE    | `openbb_cboe/utils/vix.py` | `get_front_month()`, `get_vx_symbols()`, `get_vx_current()` | Utilities for VX futures contracts and current quotes |
| TMX     | `openbb_tmx/models/bond_prices.py` | `TmxBondPricesQueryParams`, `TmxBondPricesFetcher` | Bond price extraction and filtering by maturity or ISIN |
| FINRA   | `openbb_finra/models/otc_aggregate.py` | `FinraOTCAggregateQueryParams`, `FinraOTCAggregateFetcher` | OTC volume aggregation and weekly summaries |
| CFTC    | `openbb_cftc/cftc_router.py` | Router commands: `cot_search()`, `cot()`, `cot_index()` etc. | Commitment of Traders and swap data via API |

---

## 10. Conclusion

The OpenBB platform implements robust market data providers that interface with key financial exchanges and data sources across various asset classes. Using a consistent provider/fetcher pattern, it abstracts the underlying APIs into standard models and clean async fetch patterns exposed through routers for flexible consumption in the CLI, API, and desktop apps. The providers covered here exemplify how OpenBB gathers quotes, options, fundamental filings, OTC aggregates, COT reports, bond prices, and derivatives data from Nasdaq, CBOE, TMX, FINRA, and CFTC, forming a comprehensive data ecosystem.

---

# Appendix: Diagrams Linking Natural Language Concepts to Code Entities

### Nasdaq Fetchers Relation

```mermaid
graph TD
  N["Nasdaq Provider Module"]
  N --> BS["NasdaqBalanceSheetFetcher"]
  N --> CF["NasdaqCompanyFilingsFetcher"]
  N --> OC["NasdaqOptionsChainsFetcher"]
  N --> EQ["NasdaqEquityQuoteFetcher"]
  N --> FD["NasdaqFinancialRatiosFetcher"]
  N --> NO["NasdaqNordicBondYieldsFetcher"]

  BS[//balance_sheet.py//]
  CF[//company_filings.py//]
  OC[//options_chains.py//]
  EQ[//equity_quote.py//]
  FD[//financial_ratios.py//]
  NO[//nordic_bond_yields.py//]
```

### CFTC Router and Command Flow

```mermaid
flowchart TD
  R[openbb_cftc.cftc_router:router]
  R --> cot_search["cot_search()"]
  R --> cot["cot()"]
  R --> cot_index["cot_index()"]
  R --> cot_movers["cot_movers()"]
  R --> cot_positioning["cot_positioning()"]

  cot_search --> QP["CftcCotSearchQueryParams"]
  cot_search --> FD["CftcCotSearchFetcher"]

  cot --> QP2["CftcCotQueryParams"]
  cot --> FD2["CftcCotFetcher"]

  cot_index --> QP3["CftcCotIndexQueryParams"]
  cot_index --> FD3["CftcCotIndexFetcher"]

  classDef models fill:#f9f,stroke:#333,stroke-width:1px;
  class QP,QP2,QP3 models;
  class FD,FD2,FD3 models;
```

---

## Sources

- `openbb_platform/providers/nasdaq/openbb_nasdaq/__init__.py:1-140`  
- `openbb_platform/providers/nasdaq/openbb_nasdaq/models/company_filings.py:1-201`  
- `openbb_platform/providers/cboe/openbb_cboe/utils/vix.py:1-241`  
- `openbb_platform/providers/tmx/openbb_tmx/models/bond_prices.py:1-196`  
- `openbb_platform/providers/finra/openbb_finra/models/otc_aggregate.py:1-197`  
- `openbb_platform/providers/cftc/openbb_cftc/cftc_router.py:1-204`  
- `openbb_platform/providers/cftc/integration/test_cftc_python.py:1-254`  
- `openbb_platform/providers/cftc/openbb_cftc/pyproject.toml:1-95`

---

# Page: Consumption Surfaces

# Consumption Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/argparse_translator/obbject_registry.py](cli/openbb_cli/argparse_translator/obbject_registry.py)
- [cli/openbb_cli/config/completer.py](cli/openbb_cli/config/completer.py)
- [cli/openbb_cli/config/constants.py](cli/openbb_cli/config/constants.py)
- [cli/openbb_cli/config/menu_text.py](cli/openbb_cli/config/menu_text.py)
- [cli/openbb_cli/config/setup.py](cli/openbb_cli/config/setup.py)
- [cli/openbb_cli/controllers/base_controller.py](cli/openbb_cli/controllers/base_controller.py)
- [cli/openbb_cli/controllers/base_platform_controller.py](cli/openbb_cli/controllers/base_platform_controller.py)
- [cli/openbb_cli/controllers/choices.py](cli/openbb_cli/controllers/choices.py)
- [cli/openbb_cli/controllers/cli_controller.py](cli/openbb_cli/controllers/cli_controller.py)
- [cli/openbb_cli/controllers/utils.py](cli/openbb_cli/controllers/utils.py)
- [cli/openbb_cli/session.py](cli/openbb_cli/session.py)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/tests/test_controllers_base_controller.py](cli/tests/test_controllers_base_controller.py)
- [openbb_platform/extensions/platform_api/README.md](openbb_platform/extensions/platform_api/README.md)
- [openbb_platform/extensions/platform_api/openbb_platform_api/assets/landing_page.html](openbb_platform/extensions/platform_api/openbb_platform_api/assets/landing_page.html)
- [openbb_platform/extensions/platform_api/openbb_platform_api/main.py](openbb_platform/extensions/platform_api/openbb_platform_api/main.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/query_models.py](openbb_platform/extensions/platform_api/openbb_platform_api/query_models.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/response_models.py](openbb_platform/extensions/platform_api/openbb_platform_api/response_models.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/api.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/api.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py)
- [openbb_platform/extensions/platform_api/pyproject.toml](openbb_platform/extensions/platform_api/pyproject.toml)

</details>



This section provides a high-level overview of the primary ways in which the Open Data Platform (ODP) data is consumed within the OpenBB ecosystem. Designed to follow the "connect once, consume everywhere" architecture, these consumption surfaces expose ODP data seamlessly across multiple applications and user interfaces. Each consumption surface caters to different user roles and integration scenarios, ranging from developers consuming data programmatically, to analysts leveraging visual workspaces, to AI agents accessing structured tools.

The main consumption surfaces include:

- Platform API & Workspace Widgets
- MCP Server (AI multi-agent platform)
- Command-Line Interface (CLI)
- Charting Extension
- Desktop Application (Tauri)

Each of these topics is covered in detail on their respective child wiki pages, which are linked throughout this overview.

---

## 5.1 Platform API & Workspace Widgets

The OpenBB Platform API is the centralized backend gateway that exposes ODP data over a RESTful interface implemented on FastAPI. It is launched via the `openbb-api` console command, which typically starts a server bound to `127.0.0.1:6900`. The API dynamically generates an OpenAPI specification covering all registered routers and commands.

From this OpenAPI spec, the system parses detailed metadata (including parameter types, defaults, constraints, and providers) to build a `widgets.json` file. This JSON descriptor defines how OpenBB Workspace UI renders interactive widgets representing each API endpoint. Widgets can be simple input forms, omni widgets supporting free query input, or complex SSRM (Structured Server Response Model) tables tailored for structured tabular responses.

Provider-specific parameters are integrated into the widget schema, enabling Workspace to present relevant options dynamically depending on the data source selected by the user. This declarative approach to UI definition minimizes manual wiring between the backend API and frontend controls.

Users can run the Platform API server locally and connect it in the OpenBB Workspace's "Apps" tab to consume the full range of ODP data interactively in a no-code environment.

For details, see [Platform API & Workspace Widgets](#5.1).

---

## 5.2 MCP Server

The MCP Server represents an AI-centric consumption surface that leverages ODP capabilities for multi-agent coordination and autonomous skill execution. This server discovers, registers, and exposes ODP data and analytic commands as tools and skills that AI agents can invoke programmatically.

The MCP app builds an abstraction layer where settings, discovery mechanisms, and skill invocation workflows are encapsulated, enabling agents to access structured data and analysis endpoints seamlessly. The dynamic `app_import` facility allows new capabilities to be surfaced automatically for AI consumption without manual registration.

This architecture supports advanced AI workflows, enabling conversational agents and multi-agent orchestrators to leverage ODP data and analytics as part of automated decision-making or advisory tasks.

For details, see [MCP Server](#5.2).

---

## 5.3 Command-Line Interface (CLI)

The `openbb-cli` offers a comprehensive command-line environment built on top of the ODP platform. It allows users to issue ODP commands textually and receive structured outputs directly in the terminal. The CLI serves power users, script authors, and automation workflows.

Key aspects of the CLI include:

- **Controllers**: Hierarchical command handlers mapping CLI commands to ODP routers and endpoints.
- **Argparse Translator**: Converts command-line input into structured parameter objects compatible with backend commands.
- **OBBject Registry**: Manages stateful results and cached data objects returned by commands for reuse.
- **Session and Settings Management**: Maintains user session state, preferences, and environment controls.
- **Routines and Output Adapters**: Supports scripting, output formatting, and exporting results in multiple formats (tables, charts, raw data).

The CLI has three main operation modes:
- One-shot commands for quick queries.
- Batch mode processing NDJSON input for automation.
- Interactive REPL mode enabling persistent sessions with command completion and history.

For details, see [Command-Line Interface](#5.3).

---

## 5.4 Charting OBBject Extension

The `openbb_charting` extension provides a unified visual data representation layer for ODP command results. It encapsulates all plotting and charting functionality used throughout the OpenBB ecosystem.

Central components include:

- `charting.py`: Dispatches plot commands to various backends, primarily Plotly.
- `OpenBBFigure`: A core figure class encapsulating charts with consistent styling and interactivity.
- Technical Analysis (`TA`) classes supplying domain-specific overlays and indicators.
- Per-extension view modules that generate charts tailored to specific data domains like equities or economics.

This charting layer integrates tightly with OBBject command results, rendering insightful visualizations seamlessly within the CLI, Workspace, and other consumption surfaces.

For details, see [Charting OBBject Extension](#5.4).

---

## 5.5 Desktop Application (Tauri)

The OpenBB Desktop Application is a cross-platform native client built with a React frontend and a Rust/Tauri backend shell. It bundles the ODP ecosystem into a cohesive GUI for end-users preferring a dedicated desktop experience.

Features include:

- Environment installation and management workflows to streamline setup.
- An extension selector allowing users to manage activated ODP extensions dynamically.
- Tauri handlers providing secure bridges from the frontend UI to backend commands and services.
- Embedded Jupyter Notebook and backend log pages for enhanced developer inspection and history.
- Comprehensive user configuration and preference management within the app.

The Desktop App enhances accessibility by combining analysis, data access, and visualization into a single native interface outside the browser or terminal.

For details, see [Desktop Application (Tauri)](#5.5).

---

## Big Picture: Relation of Consumption Surfaces

```mermaid
flowchart TB
    NL["Natural Language Space"]
    User["User/Agent"]
    CLI["CLI\n(openbb-cli)"]
    API["Platform API\n(openbb-api)"]
    MCP["MCP Server"]
    Charting["Charting Extension\n(openbb_charting)"]
    Desktop["Desktop App\n(React + Rust/Tauri)"]
    Workspace["OpenBB Workspace UI"]
    
    NL -->|Issues commands| CLI
    NL -->|AI Agents use| MCP
    NL -->|Analysts use| Workspace
    CLI --> API
    Workspace --> API
    MCP --> API
    API --> Charting
    Desktop <--> API
    Desktop <--> Charting
    
    classDef codeEntity fill:none,stroke:#000,stroke-width:1px;
    class CLI,API,MCP,Charting,Desktop codeEntity;
```

This diagram illustrates how different consumption surfaces relate to the core ODP backend API. Users or AI agents issue commands via CLI, MCP, or the Workspace UI, all communicating with the same backend API. The charting extension is utilized by these surfaces to render visualizations, while the Desktop App incorporates all these aspects into a unified native experience.

---

## Code Entity Space: Mapping System Names to Code Components

```mermaid
classDiagram
    class openbb_api {
        +uvicorn.run(openbb_platform_api.main:75-79)
        +FastAPI app (openbb_platform_api.app.rest_api:56-120)
        +OpenAPI spec parsing (openbb_platform_api.utils.openapi:69-138)
        +widgets.json generation (openbb_platform_api.utils.widgets:1-195)
    }
    class MCP_server {
        +MCP app construction (server/app.py)
        +tool discovery/settings
        +skills (server/skills.py:24-72)
        +app_import feature (server/app_import.py:10-50)
    }
    class CLI {
        +controllers (cli/openbb_cli/controllers/*.py)
        +argparse translator (cli/openbb_cli/argparse_translator/*.py)
        +OBBject registry (cli/openbb_cli/argparse_translator/obbject_registry.py:40-110)
        +session/settings (cli/openbb_cli/session.py:10-75)
        +output adapters (cli/openbb_cli/controllers/utils.py:20-140)
    }
    class Charting_extension {
        +charting.py dispatch (openbb_charting/charting.py:10-160)
        +OpenBBFigure (openbb_charting/figure.py:5-85)
        +TA classes (openbb_charting/ta.py:10-90)
        +view modules (openbb_charting/views/equity_view.py:15-70)
    }
    class Desktop_app {
        +React frontend (desktop/src/)
        +Rust/Tauri backend (desktop/src-tauri/)
        +Tauri handlers (desktop/src-tauri/handlers.rs:20-100)
        +Jupyter and log pages (desktop/src/components/)
    }
```

This diagram links system names used in documentation and UI (e.g., "CLI", "MCP Server") to specific code modules and file ranges, aiding developers in navigating the codebase for each consumption surface.

---

## Summary

The Open Data Platform supports multiple consumption surfaces optimized for different users and integration needs:

- The **Platform API & Workspace Widgets** form the core backend and UI integration layer providing REST endpoints and dynamic UI controls.
- The **MCP Server** powers AI agent consumption and multi-agent orchestration using ODP capabilities.
- The **CLI** enables text-based command-line access to ODP commands with configurable output and scripting.
- The **Charting Extension** standardizes visualization across CLI, API, and apps with a powerful plotting layer.
- The **Desktop Application (Tauri)** offers a native cross-platform client that combines all capabilities into a user-friendly GUI.

Together, these surfaces implement the "connect once, consume everywhere" philosophy, enabling consistent, extensible, and multi-modal access to financial and economic data from OpenBB.

---

For in-depth technical details and developer guidance on each surface, please refer to their dedicated child pages:

- [Platform API & Workspace Widgets](#5.1)
- [MCP Server](#5.2)
- [Command-Line Interface](#5.3)
- [Charting OBBject Extension](#5.4)
- [Desktop Application (Tauri)](#5.5)

---

### Sources

- `openbb_platform/extensions/platform_api/openbb_platform_api/main.py:1-96`
- `openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py:1-138`
- `openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py:1-195`
- `cli/openbb_cli/controllers/base_platform_controller.py:1-204`
- `cli/openbb_cli/controllers/cli_controller.py:1-193`
- `cli/openbb_cli/controllers/utils.py:1-160`
- `openbb_platform/extensions/platform_api/README.md:1-141`
- Known directory structure and typical file roles (e.g., charting, desktop src)

---

# Page: Platform API & Workspace Widgets

# Platform API & Workspace Widgets (Section 5.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespell.skip](.codespell.skip)
- [openbb_platform/core/openbb_core/provider/standard_models/management_discussion_analysis.py](openbb_platform/core/openbb_core/provider/standard_models/management_discussion_analysis.py)
- [openbb_platform/extensions/platform_api/README.md](openbb_platform/extensions/platform_api/README.md)
- [openbb_platform/extensions/platform_api/openbb_platform_api/assets/default_apps.json](openbb_platform/extensions/platform_api/openbb_platform_api/assets/default_apps.json)
- [openbb_platform/extensions/platform_api/openbb_platform_api/assets/landing_page.html](openbb_platform/extensions/platform_api/openbb_platform_api/assets/landing_page.html)
- [openbb_platform/extensions/platform_api/openbb_platform_api/main.py](openbb_platform/extensions/platform_api/openbb_platform_api/main.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/query_models.py](openbb_platform/extensions/platform_api/openbb_platform_api/query_models.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/response_models.py](openbb_platform/extensions/platform_api/openbb_platform_api/response_models.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/api.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/api.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py)
- [openbb_platform/extensions/platform_api/pyproject.toml](openbb_platform/extensions/platform_api/pyproject.toml)
- [openbb_platform/providers/sec/openbb_sec/models/management_discussion_analysis.py](openbb_platform/providers/sec/openbb_sec/models/management_discussion_analysis.py)
- [openbb_platform/providers/sec/openbb_sec/utils/html2markdown.py](openbb_platform/providers/sec/openbb_sec/utils/html2markdown.py)

</details>



## Purpose and Scope

This page documents the **Platform API & Workspace Widgets** component of the OpenBB Open Data Platform (ODP). It covers the **`openbb-api`** launcher, OpenAPI specification introspection, and the construction of the **`widgets.json`** file crucial for integration with OpenBB Workspace UI.

Core topics include:

- Launching the OpenBB API server and configuring its environment.
- Parsing OpenAPI JSON specs to extract routes, parameters, and response models.
- Detecting SSRM (Server-Side Rendered Model) tables and special widget types.
- Generation of the Workspace UI `widgets.json` reflecting input widgets, forms, and omni widgets.
- Support for **provider-specific parameters**, enabling parameter customization by data provider.
- Deep merging of widget config fragments for flexible customization.

This page is a **leaf node** in the developer wiki and provides full technical detail on data flows, key modules, and implementation patterns used to build the Workspace integration layer of the platform.

---

## Overview

The **Platform API** implements a dynamics-enabled FastAPI backend and launcher which can expose any compatible OpenBB extension or upstream OpenAPI spec as a Workspace-ready data source.

Key functional components:

- **Launcher `openbb-api` CLI (`openbb_platform_api.main`)**  
  Bootstraps the configuration, imports or proxies FastAPI apps, manages CLI flags/options.

- **OpenAPI Parsing Utilities (`openapi.py`)**  
  Analyze OpenAPI JSON for routes, parameters, SSRM detection, and provider enumeration.

- **Widget Builder Utilities (`widgets.py`)**  
  Constructs and merges nested widget configuration dicts tailored for Workspace UI consumption.

- **FastAPI App Instance (`app.app`)**  
  Exposes routes with metadata and serves the generated widgets manifest at a special endpoint.

Together, these enable Workspace’s **dynamic UI** by translating API metadata directly into form/input widgets without bespoke manual UI wiring.

---

## System Architecture and Data Flow

### High-Level Components

- **Launcher (`openbb_platform_api.main`)**: Entry point for CLI, config loader, and app importer or proxy launcher.
- **OpenAPI Parsing (`utils.openapi`)**: Functions for checking schema inheritance, SSRM route detection, parameter type & options extraction.
- **Widget Builder (`utils.widgets`)**: Deep workflow for merging configs and modifying widget schemas based on selected providers.
- **FastAPI app (`app.app`)**: Exposes API routes and widgets.json for Workspace ingestion.

---

### Core Data Flow Diagram

```mermaid
flowchart TD
  subgraph CLI/Launcher
    A1["User runs `openbb-api` CLI or imports main.py"]
    A2["Load layered config via TOML and env vars"]
    A3["Import FastAPI app instance or load proxy OpenAPI spec"]
  end

  subgraph OpenAPI Parsing
    B1["Retrieve OpenAPI JSON from app or spec"]
    B2["Parse routes, methods, parameters"]
    B3["Detect SSRM routes (special table widgets)"]
    B4["Extract provider options if 'provider' parameter present"]
    B5["Set parameter types and options"]
  end

  subgraph Widget Generation
    C1["Process each route's parameters"]
    C2["Apply provider-specific filters & widget config (e.g., options per provider)"]
    C3["Deep merge custom widget configs"]
    C4["Generate final `widgets.json` file/endpoint"]
  end

  subgraph FastAPI App
    D1["Expose workspace-compatible API routes"]
    D2["Serve `widgets.json` for Workspace frontend"]
    D3["Middleware: auth, exceptions, logging"]
  end

  A1 --> A2 --> A3 --> B1 --> B2 --> B3 --> B4 --> B5 --> C1 --> C2 --> C3 --> C4
  C4 --> D2
  A3 --> D1
  D1 --> D2
```

**Explanation:**  
The user invokes the launcher CLI which prepares the environment and imports or proxies an application. The OpenAPI JSON spec (local or remote) is parsed to extract each route’s metadata. SSRM routes (server-side rendered, scalable tables) are detected with special heuristics. Parameters are analyzed, typed, and augmented with provider-aware option lists. Widgets are built by merging configuration fragments. The final `widgets.json` is served by the FastAPI app for Workspace UI consumption.

---

## Key Modules and Classes

### 1. Launcher Entry Point: `openbb_platform_api.main`

- The module `main.py` serves as the CLI command **`openbb-api`** launcher.
- It runs a three-stage boot process _before_ importing the heavyweight app:
  1. **Help short-circuit**: prints CLI help if `--help` or `-h` in args.
  2. **Config bootstrapping**: loads layered TOML config files and overlays environment variables into `os.environ`.
  3. **App import and legacy exports**: imports the FastAPI app instance from `openbb_platform_api.app.app` (the actual app logic) and re-exports its public names for backwards compatibility.

- The launcher supports running an embedded FastAPI app or proxying upstream servers via OpenAPI specs.
- The `openbb-api` command-line options control widget building, editable widget file paths, and more.
- See source in `openbb_platform_api.main` [lines 1-96]().

---

### 2. OpenAPI Parsing (`utils.openapi`)

This module provides functions that analyze OpenAPI JSON data structures to support:

- **Schema inheritance detection**:  
  Recursively checks `allOf` references to determine if a schema inherits from a target base model (e.g., SSRM base request model):
  - Function: `_schema_inherits(schema, openapi_json, target)`  

- **SSRM route detection**:  
  Recognizes SSRM server-side rendered routes which have:
  - Request bodies derived from `AgGridRowsRequest` type
  - OR response with shape `AgGridRowsResponse[_]` or object containing `rowData` and `rowCount` properties.

  - Function: `is_ssrm_route(openapi_json, route, method) -> bool`

- **Provider list extraction**:  
  Reads a route’s parameters and extracts `provider` parameter enums for supported backend providers.

  - Function: `extract_providers(params) -> list[str]`

- **Parameter type assignment**:  
  Translates OpenAPI parameter types (`string`, `integer`, `boolean`) and heuristic name-based rules (e.g., names containing `_date` become `date` widgets) into UI widget types (`text`, `number`, `date`, `boolean`).

  - Function: `set_parameter_type(p, p_schema)`

- **Parameter options setting**:  
  Determines option lists for parameters, including support for:
  - Provider-specific options
  - Multi-select support with descriptive labels
  - Widget-level config flags specifying allowed providers or exclusions.

  - Function: `set_parameter_options(p, p_schema, providers)`

This parsing layer is critical for translating raw OpenAPI specs into semantically rich widget metadata.

See source in `openbb_platform_api.utils.openapi` [lines 1-246]() (partial excerpt).

---

### 3. Widget Configuration Builder (`utils.widgets`)

This module provides utilities to build and merge widget config dictionaries:

- **Deep merging of widget configs**:  
  Function `deep_merge_configs(base: dict, update: dict, match_keys=None)` recursively merges nested dicts and lists by key identity (matching keys default to `"paramName"` and `"field"`).  
  - This allows layering partial configs, e.g., provider-specific overrides, on top of base parameter info.

- **Query schema modification per provider**:  
  Function `modify_query_schema(query_schema: list[dict], provider_value: str)` accepts an extracted query schema and the currently selected provider, then:
  - Filters parameters not applicable to the provider.
  - Updates parameter options to those valid for the provider.
  - Applies multi-select flags, option remapping, and label transformations.
  - Removes provider parameter itself from the schema (handled separately).

This module forms the bridge between raw OpenAPI metadata, provider context, and the final **Workspace-compatible widget data model**.

See source `openbb_platform_api.utils.widgets` [lines 1-195]() (partial excerpt).

---

### 4. Query and Response Models

- Models for query parameters and API responses live in `openbb_platform_api.models.query` and `openbb_platform_api.models.response`.  
- For backward compatibility, legacy shim modules exist:
  - `query_models.py` exposes `OmniWidgetInput`
  - `response_models.py` exposes types like `MetricResponseModel`, `OmniWidgetResponseModel`, `PdfResponseModel`

These models define schemas for widget inputs and outputs used in Workspace interactions.

See `query_models.py` [lines 1-12]() and `response_models.py` [lines 1-21]().

---

## Provider-Specific Parameter Handling

- Many routes accept a **`provider`** parameter which controls the backend data source (e.g. multiple market data providers).
- The OpenAPI spec enumerates providers (`enum` on the `provider` parameter).
- Parameters include metadata indicating which providers support them (`available_providers`).
- Widget configurations adjust dynamically to:
  - Include/exclude parameters per selected provider.
  - Adapt option lists per provider.
  - Enable multi-select support where allowed.
  - Set descriptive labels in all caps for special financial terms.

This design enables a **single API route** to flexibly support multiple data backends with clean UI parameter separation.

---

## SSRM Tables and Complex Widget Types

- SSRM routes deliver large tabular datasets efficiently in a server-side paging model.
- Identified using the base Pydantic models:
  - Request schema must (transitively) inherit from `AgGridRowsRequest`
  - Response schema matches `AgGridRowsResponse[_]` or structurally contains `rowData` and `rowCount`.
- These routes generate widget metadata with column definitions, paging controls, and specialized UI configs.
- Other complex widget types include:
  - **Form widgets**: Dynamic input forms for structured query params.
  - **Omni widgets**: Generic input structures accommodating diverse param sets.

---

## API Launch and Widget JSON Refresh

- The launcher supports multiple operation modes:
  - Running an embedded FastAPI app supporting the OpenBB Platform API spec.
  - Proxying an upstream OpenAPI spec for remote invocations without bundling all code locally.
- Widget manifests (`widgets.json`) are generated at startup or dynamically updated if `--editable` is enabled.
- CLI options control:
  - Excluding routes from widget generation.
  - Path overrides for widget and app manifests.
  - Disabling filtering of widgets based on user configs.
- The final `widgets.json` is served via a dedicated API endpoint consumed by OpenBB Workspace UI.

---

## Diagram: Natural Language System to Code Entities

```mermaid
graph TD
    User["User runs `openbb-api` CLI"]
    CmdMain["openbb_platform_api.main:main()"]
    ConfigBootstrap["openbb_platform_api.main:_bootstrap_config()"]
    LauncherApp["openbb_platform_api.app.app (FastAPI)"]
    OpenAPIParsing["openbb_platform_api.utils.openapi"]
    WidgetBuilder["openbb_platform_api.utils.widgets"]
    WidgetsJSON["widgets.json file output"]
    WorkspaceUI["OpenBB Workspace UI"]

    User --> CmdMain
    CmdMain --> ConfigBootstrap
    CmdMain --> LauncherApp
    LauncherApp --> OpenAPIParsing
    OpenAPIParsing --> WidgetBuilder
    WidgetBuilder --> WidgetsJSON
    WidgetsJSON --> WorkspaceUI
```

This diagram visualizes the high-level mapping from user invocation through launcher, config layering, FastAPI app import, OpenAPI parsing, widget building, and consumption by the Workspace UI.

---

## Diagram: Data Flow from OpenAPI Parsing to Widgets.json Generation

```mermaid
flowchart LR
    Spec["OpenAPI JSON Spec"]
    ParseRoutes["parse routes, methods, parameters"]
    DetectSSRM["Detect SSRM routes (`is_ssrm_route` in `openapi.py`)"]
    ExtractProviders["Extract provider options (`extract_providers`)"]
    ParamType["Assign parameter types (`set_parameter_type`)"]
    ParamOptions["Set parameter options (`set_parameter_options`)"]
    ProviderFilter["Filter/modify query schema (`modify_query_schema`)"]
    DeepMerge["Deep merge widget configs (`deep_merge_configs`)"]
    WidgetsGen["Build `widgets.json` schema"]
    ServeWidgets["Serve `widgets.json` endpoint"]

    Spec --> ParseRoutes --> DetectSSRM --> ExtractProviders --> ParamType --> ParamOptions --> ProviderFilter --> DeepMerge --> WidgetsGen --> ServeWidgets
```

This diagram details the stepwise transformation from raw OpenAPI spec to the final widget schema JSON served to clients.

---

## References and Sources

- `openbb_platform_api.main` (lines 1-96): CLI launcher, config bootstrap, app import, legacy exports.  
- `openbb_platform_api.utils.openapi` (lines 1-246): OpenAPI parsing, SSRM detection, parameters processing.  
- `openbb_platform_api.utils.widgets` (lines 1-195): Widget JSON construction, deep merge configs, provider-specific handling.  
- `query_models.py` (lines 1-12): Backward-compatible shim for `OmniWidgetInput`.  
- `response_models.py` (lines 1-21): Backward-compatible shim for common response models.

---

This completes the in-depth technical documentation for **Platform API & Workspace Widgets** (section 5.1), detailing the implementation and data flows for launching the OpenBB API server, generating widget interfaces dynamically from OpenAPI specs, and supporting advanced widget and provider-specific customization in the OpenBB Open Data Platform.

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openbb_platform/extensions/mcp_server/README.md](openbb_platform/extensions/mcp_server/README.md)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/main.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/main.py)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/models/settings.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/models/settings.py)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/service/mcp_service.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/service/mcp_service.py)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/configure_mcp_server/SKILL.md](openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/configure_mcp_server/SKILL.md)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/work_with_server/SKILL.md](openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/work_with_server/SKILL.md)
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/utils/app_import.py](openbb_platform/extensions/mcp_server/openbb_mcp_server/utils/app_import.py)
- [openbb_platform/extensions/mcp_server/pyproject.toml](openbb_platform/extensions/mcp_server/pyproject.toml)
- [openbb_platform/extensions/mcp_server/tests/app/test_app.py](openbb_platform/extensions/mcp_server/tests/app/test_app.py)
- [openbb_platform/extensions/mcp_server/tests/app/test_server_prompts.py](openbb_platform/extensions/mcp_server/tests/app/test_server_prompts.py)
- [openbb_platform/extensions/mcp_server/tests/app/test_skills.py](openbb_platform/extensions/mcp_server/tests/app/test_skills.py)
- [openbb_platform/extensions/mcp_server/tests/models/test_mcp_settings.py](openbb_platform/extensions/mcp_server/tests/models/test_mcp_settings.py)
- [openbb_platform/extensions/mcp_server/tests/service/test_mcp_service.py](openbb_platform/extensions/mcp_server/tests/service/test_mcp_service.py)
- [openbb_platform/extensions/mcp_server/tests/utils/test_app_import.py](openbb_platform/extensions/mcp_server/tests/utils/test_app_import.py)

</details>





The MCP Server is a critical component of the OpenBB Open Data Platform (ODP) that provides an interface for AI agents to interact programmatically with the OpenBB platform through the Model-Context-Protocol (MCP). It acts as a bridge exposing OpenBB's REST API endpoints as callable "tools" consumable by large language model (LLM) agents. This page details the architecture, key classes, data flow, and configuration of the MCP Server, focusing on its capabilities in app construction, tool discovery and settings, skills integration, application import mechanisms, and testing.


---

## 1. Overview and Purpose

The MCP Server exposes OpenBB's financial data and functions as a set of MCP tools accessible by AI agents. It supports:

- Bridging of REST endpoints of OpenBB extensions into MCP tools.
- Hiding the full tool catalog behind lightweight discovery tools to limit token bloat.
- Stateless tool discovery allowing multiple clients to share the same server instance safely.
- Skills integration from various vendor providers to augment tool capabilities.
- Support for prompt management and system-wide server instructions.
- Flexible transport mechanisms like streamable HTTP, Server-Sent Events (SSE), and stdio.
- Configuration and authentication via CLI, environment variables, and TOML files.
- Optional integration with the OpenBB CLI suite to expose dispatcher tools for command execution.
- Spec-driven proxy mode using OpenAPI specs for remote servers.

The server is implemented primarily in the `openbb_mcp_server` Python package and uses the `FastMCP` framework built on FastAPI for the MCP protocol runtime.

Sources:  
- [openbb_platform/extensions/mcp_server/README.md:1-200]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py:1-195]()


---

## 2. Architecture and Core Implementation

### 2.1 MCP Server Construction

The central function for building the MCP Server is `create_mcp_server(settings: MCPSettings, fastapi_app: FastAPI, auth: AuthProvider | tuple[str, str] | None = None)`. It takes:

- **MCPSettings**: A Pydantic model capturing server configuration, including tool discovery settings, skill reload flags, authentication credentials, and networking options.
- **FastAPI app**: The underlying OpenBB REST API application instance whose routes become MCP tools.
- **auth**: Optional authentication provider or `(username, password)` tuple to secure server requests.

This function:

- Processes FastAPI routes with `process_fastapi_routes_for_mcp` to extract and filter routes usable as tools.
- Instantiates the FastMCP server from FastAPI (`FastMCP.from_fastapi()`) providing the runtime MCP environment.
- Registers middleware, including CORS middleware configured from system settings.
- Incorporates server prompts and system prompts as MCP prompts exposed to agents.
- Optionally registers CLI dispatcher tools if `enable_cli_tools` is set and `openbb-cli` is installed.
- Loads and registers skill providers from supported vendors.
- Adds discovery tools if `enable_tool_discovery` is enabled.
- Sets authentication middleware if server authentication credentials are configured.

This design cleanly separates configuration, route processing, tool registration, prompt loading, and transport initialization.

### 2.2 Tool Discovery and Exposure

When tool discovery is enabled (`enable_tool_discovery=True`), the MCP Server hides all normal OpenBB tools from the default tool list and instead registers a small set of discovery tools:

- **available_categories**: Lists top-level categories of tools with subcategory counts.
- **available_tools**: Lists tools in a given category or subcategory.
- **search_tools**: Provides simple keyword search over hidden tools, returning detailed tool info.
- **call_tool**: Allows invoking hidden tools by name with structured arguments.

This stateless mode limits initial token cost for LLMs while enabling full access on-demand. Everyone sees the same tool list, and tools are called through discovery or directly by name.

When tool discovery is disabled, all tools in the configured default categories are listed and callable directly, with tools outside those categories hidden.

---

## 3. Key Classes and Modules

### 3.1 `MCPSettings`

`MCPSettings` is a Pydantic model defining server configuration:

- Fields include server name, version, API prefix override, tool category allowlists/defaults, tool discovery flag, skills providers list, authentication credentials, HTTP/uvicorn client options.
- Supports environment variable aliases (e.g. `OPENBB_MCP_SERVER_AUTH`).
- Validates and normalizes list or dictionary string inputs.
- Provides methods to extract compatible keyword args for `FastMCP` and HTTP clients.

### 3.2 MCP App Modules and Utilities

- **`app.py`**: Core server creation and configuration functionality.
  - `_extract_brief_description`: Extracts concise docstring from route docs.
  - `_get_mcp_config_from_route`: Extracts MCP config from FastAPI route metadata.
  - `_build_runtime_middleware`: Builds FastAPI middleware for MCP server runtime.
  - `_setup_file_system_prompt`: Loads system prompts from text files and registers them as function prompts.
  - `create_mcp_server`: Builds the MCP server with tool processing, discovery, skills, prompts, CLI tools, and authentication.
- **`discovery.py`**: Exposes the OpenBB tools catalog filtered into categories, subcategories, and tool metadata.
- **`service/mcp_service.py`**: Services and helpers managing MCP interactions.
- **`skills/`**: Contains integration with various LLM skill providers (Claude, Gemini, Codex, etc.).
- **`utils/app_import.py`**: Lazy import aliases to maintain backwards compatibility for app import and argument parsing functions.

### 3.3 Skills Providers

The MCP Server supports vendor skill providers to register skills augmenting the MCP server capabilities:

| Provider Name | Handler Class           |
|---------------|-------------------------|
| claude        | ClaudeSkillsProvider    |
| cursor        | CursorSkillsProvider    |
| vscode        | VSCodeSkillsProvider    |
| copilot       | CopilotSkillsProvider   |
| codex         | CodexSkillsProvider     |
| gemini        | GeminiSkillsProvider    |
| goose         | GooseSkillsProvider     |
| opencode      | OpenCodeSkillsProvider  |

These are dynamically loaded based on the `skills_providers` configuration list. Skills can optionally reload on every read for development (controlled by `skills_reload` flag).

### 3.4 CLI-related Tools

When the optional CLI extra is installed, the MCP Server registers dispatcher tools that wrap the `openbb-cli` NDJSON protocol for:

- Executing single commands
- Executing batch commands concurrently
- Listing commands
- Describing commands and their parameters

This exposes the rich CLI command surface as MCP tools programmatically accessible to agents.

Sources:  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py:12-100,146-195]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/models/settings.py:14-174]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/utils/app_import.py:1-30]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/configure_mcp_server/SKILL.md:1-198]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/work_with_server/SKILL.md:1-200]()  

---

## 4. Data Flow and Request Handling

The MCP Server serves as an MCP runtime wrapping a FastAPI OpenBB API app:

```mermaid
flowchart TD
    NL["Natural Language AI Agent"] -->|MCP request| MCP_SERVER["openbb_mcp_server FastMCP instance"]
    MCP_SERVER -->|Calls MCP tool| FASTAPI_APP["FastAPI OpenBB API app (openbb_core.api.rest_api.app)"]
    FASTAPI_APP -->|HTTP route handler| OPENBB_CORE["OpenBB extension commands & routers"]
    OPENBB_CORE -->|Executes financial data fetch & processing| DATA_PROVIDERS["Market, Macro, Fundamental, etc. Providers"]
    DATA_PROVIDERS --> OPENBB_CORE
    OPENBB_CORE --> FASTAPI_APP
    FASTAPI_APP --> MCP_SERVER
    MCP_SERVER -->|MCP response| NL
```

- The MCP server acts as a FastMCP instance initialized with the FastAPI app.
- It converts AI agent MCP calls into HTTP calls internally routed to the appropriate REST endpoint.
- FastAPI invokes OpenBB extensions' domain routers and command handlers.
- Commands in extensions call data providers to fetch financial or economic data.
- Results are serialized back through the FastAPI and MCP layers to the agent.

The MCP layer allows AI agents to discover tools, query parameter schemas, search tools, and invoke tools all via MCP requests abstracting REST API details.

---

## 5. Middleware and Transport

The MCP Server configures middleware for runtime support, primarily:

- **CORS Middleware**: Configured from Core System Settings to allow origins, methods, headers, and credentials, exposing `Mcp-Session-Id` headers.
  
```mermaid
graph LR
    FastMCP["MCP Server Runtime (FastMCP instance)"]
    CORS["CORSMiddleware from SystemService settings"]
    
    CORS --> FastMCP
```

Various transport options are supported:

| Transport Type     | Description                                 | Usage Example                          |
|--------------------|---------------------------------------------|--------------------------------------|
| `streamable-http`  | Default HTTP-based transport with streaming | `--transport streamable-http`        |
| `sse`              | Legacy Server-Sent Events                    | `--transport sse`                     |
| `stdio`            | Standard I/O transport (used by Claude Desktop) | `--transport stdio`                |

Middleware can be further customized and injected at runtime.

Sources:  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py:146-159,189-195]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/models/settings.py:151-163]()

---

## 6. Prompts and Server Instructions

The MCP Server manages system and server prompts which influence the AI agent's interaction context:

- **System Prompt**: Loaded from a text file specified by `system_prompt_file` (e.g., `--system-prompt path/to/prompt.txt`).
  - Registered as a `FunctionPrompt` and a prompt resource.
  - If no explicit `instructions` are set, system prompt text auto-populates the MCP server instructions.
  
- **Server Prompts**: Loaded from a JSON file (`server_prompts_file`) containing multiple prompt templates.

- **Inline Prompts**: Defined in code or route metadata, added dynamically.

The prompts are tagged (e.g., `"server"`) and conveyed to the agent during MCP initialize handshake.

```mermaid
sequenceDiagram
    participant MCP as MCP Server
    participant PROM as Prompts Manager
    participant AGENT as AI Agent

    PROM->>MCP: Load system prompt text file (if configured)
    PROM->>MCP: Register FunctionPrompt and prompt resource
    PROM->>MCP: Load server prompts from JSON file (if any)
    PROM->>AGENT: Inject instructions/prompts during MCP initialization
```

Sources:  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py:135-143,189-195]()  
- [openbb_platform/extensions/mcp_server/tests/app/test_server_prompts.py:1-200]()

---

## 7. Skills Integration Workflow

The MCP Server supports an extensible skills system that imports skills from various AI vendors to enhance capabilities:

- Skills are loaded from directories or bundles located in the default skills directory (`default_skills_dir`).
- Vendors are selectively enabled via `skills_providers` (e.g., `["claude", "cursor"]`).
- Skills providers implement classes that load skill descriptors, validate skill files, and register skills as MCP tools.
- Reloading of skill files can be enabled for development (`skills_reload=True`).
- Skills are registered on MCP startup, augmenting the tool catalog available to agents.

High-level data flow:

```mermaid
flowchart TD
    MCP_SERVER["MCP Server (FastMCP instance)"] -->|Load Skills Providers| SKILLS_PROVIDERS["ClaudeSkillsProvider, CursorSkillsProvider, ..."]
    SKILLS_PROVIDERS -->|Read skill files| SKILLS_DIR["Skills Directory on disk"]
    SKILLS_PROVIDERS -->|Validate skill files| MCP_SERVER
    SKILLS_PROVIDERS -->|Register skills as tools| MCP_SERVER
```

Sources:  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py:74-85]()

---

## 8. Application Import and CLI Launch

### 8.1 App Import

The MCP Server supports flexible application import:

- The CLI `openbb-mcp` imports a FastAPI app via module path or file path.
- Supports factory functions to create FastAPI apps dynamically.
- Uses lazy import aliases in `openbb_mcp_server.utils.app_import` for backward compatibility.
- Spec-driven proxy mode can synthesize a FastAPI app from an OpenAPI spec file, forwarding requests to a remote API.

### 8.2 CLI Entry Point

The main CLI entry script is `openbb-mcp`, defined in `openbb_mcp_server.main.main()`. The launch workflow:

- Parses CLI args or prints help text.
- Bootstraps config loading using layered TOML and environment variables.
- Calls `launch_mcp()` which imports or creates the FastAPI app.
- Creates and runs an MCP server instance with configured settings.
- Handles Uvicorn server launch with parameters like host, port, and transport.

```mermaid
flowchart LR
    CLI[openbb-mcp CLI]
    PARSE[Parse CLI args]
    LOAD[Load config files, env vars]
    IMPORT[Import or create FastAPI app]
    CREATE[Create MCP Server instance]
    RUN[Run MCP Server (Uvicorn)]

    CLI --> PARSE --> LOAD --> IMPORT --> CREATE --> RUN
```

Sources:  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/main.py:1-27]()  
- [openbb_platform/extensions/mcp_server/utils/app_import.py:1-31]()  
- [openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/configure_mcp_server/SKILL.md:1-198]()  

---

## 9. Testing Strategy

The MCP Server is well covered by unit and integration tests focusing on:

- Core app logic and utility methods in `app.py`, including helpers for description extraction, config parsing, and middleware setup.
- Skill providers and skill file validation.
- MCP service layer logic.
- Settings validation and environment variable parsing.
- Prompt file loading, including JSON and inline prompts.
- CLI import aliases and argument parsing.

Tests use mocks extensively to isolate components, patch dependencies, and verify method calls. Common test tools include `pytest` and `unittest.mock`.

Sources:  
- [openbb_platform/extensions/mcp_server/tests/app/test_app.py:1-200]()  
- [openbb_platform/extensions/mcp_server/tests/utils/test_app_import.py:1-34]()  
- [openbb_platform/extensions/mcp_server/tests/models/test_mcp_settings.py:1-148]()  
- [openbb_platform/extensions/mcp_server/tests/app/test_server_prompts.py:1-200]()

---

# Summary Diagram: From Natural Language Space to Code Entities

```mermaid
flowchart TD
    NL_Agent["Natural Language AI Agent"]
    MCP_Server["openbb_mcp_server.app.app create_mcp_server()"]
    FastAPI_App["openbb_core.api.rest_api.app (FastAPI instance)"]
    Tool_Catalog["openbb_mcp_server.app.discovery OpenBBToolCatalog"]
    Skill_Providers["openbb_mcp_server.app.skills.* SkillsProvider classes"]
    CLI_Tools["openbb_mcp_server.app.cli_tools register_cli_tools()"]
    Auth_Provider["openbb_mcp_server.app.auth get_auth_provider()"]
    Settings["openbb_mcp_server.models.settings MCPSettings"]

    NL_Agent -->|MCP calls| MCP_Server
    MCP_Server -->|wraps routes| FastAPI_App
    MCP_Server --> Tool_Catalog
    MCP_Server --> Skill_Providers
    MCP_Server --> CLI_Tools
    MCP_Server --> Auth_Provider
    MCP_Server --> Settings
```

---

# Summary Diagram: Tool Discovery and Call Workflow in Code

```mermaid
flowchart TD
    MCP_Server["MCP Server (FastMCP instance)"]
    Tool_Discovery["Tool Discovery Tools\n(available_categories, available_tools, search_tools)"]
    Call_Tool["call_tool"]
    Hidden_Tools["Hidden OpenBB Tools\n(from FastAPI routes)"]
    Agent["AI Agent"]

    Agent -->|list categories| Tool_Discovery
    Agent -->|search tools| Tool_Discovery
    Agent -->|call tool by name| Call_Tool
    Call_Tool --> Hidden_Tools
    Tool_Discovery --> Hidden_Tools
```

---

# References

- `openbb_platform/extensions/mcp_server/openbb_mcp_server/app/app.py`  
- `openbb_platform/extensions/mcp_server/openbb_mcp_server/models/settings.py`  
- `openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/configure_mcp_server/SKILL.md`  
- `openbb_platform/extensions/mcp_server/openbb_mcp_server/skills/work_with_server/SKILL.md`  
- `openbb_platform/extensions/mcp_server/README.md`  
- `openbb_platform/extensions/mcp_server/openbb_mcp_server/main.py`  
- `openbb_platform/extensions/mcp_server/utils/app_import.py`  
- Tests:  
  - `openbb_platform/extensions/mcp_server/tests/app/test_app.py`  
  - `openbb_platform/extensions/mcp_server/tests/utils/test_app_import.py`  
  - `openbb_platform/extensions/mcp_server/tests/models/test_mcp_settings.py`  
  - `openbb_platform/extensions/mcp_server/tests/app/test_server_prompts.py`

---

# Page: Command-Line Interface

# 5.3 Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/cli.py](cli/openbb_cli/cli.py)
- [cli/openbb_cli/codegen/fetcher_gen.py](cli/openbb_cli/codegen/fetcher_gen.py)
- [cli/openbb_cli/codegen/package_gen.py](cli/openbb_cli/codegen/package_gen.py)
- [cli/openbb_cli/codegen/post_gen.py](cli/openbb_cli/codegen/post_gen.py)
- [cli/openbb_cli/codegen/pydantic_gen.py](cli/openbb_cli/codegen/pydantic_gen.py)
- [cli/openbb_cli/codegen/router_gen.py](cli/openbb_cli/codegen/router_gen.py)
- [cli/openbb_cli/controllers/settings_controller.py](cli/openbb_cli/controllers/settings_controller.py)
- [cli/openbb_cli/dispatchers/_unpack.py](cli/openbb_cli/dispatchers/_unpack.py)
- [cli/openbb_cli/dispatchers/http.py](cli/openbb_cli/dispatchers/http.py)
- [cli/openbb_cli/dispatchers/openapi_schema.py](cli/openbb_cli/dispatchers/openapi_schema.py)
- [cli/openbb_cli/dispatchers/spec.py](cli/openbb_cli/dispatchers/spec.py)
- [cli/openbb_cli/models/settings.py](cli/openbb_cli/models/settings.py)
- [cli/tests/test_codegen_fetcher_gen.py](cli/tests/test_codegen_fetcher_gen.py)
- [cli/uv.lock](cli/uv.lock)
- [cookiecutter/uv.lock](cookiecutter/uv.lock)
- [desktop/eslint.config.mjs](desktop/eslint.config.mjs)
- [openbb_platform/core/uv.lock](openbb_platform/core/uv.lock)
- [openbb_platform/extensions/commodity/uv.lock](openbb_platform/extensions/commodity/uv.lock)
- [openbb_platform/extensions/crypto/uv.lock](openbb_platform/extensions/crypto/uv.lock)
- [openbb_platform/providers/deribit/openbb_deribit/utils/helpers.py](openbb_platform/providers/deribit/openbb_deribit/utils/helpers.py)
- [openbb_platform/providers/ecb/openbb_ecb/models/yield_curve.py](openbb_platform/providers/ecb/openbb_ecb/models/yield_curve.py)

</details>



This section provides an in-depth technical overview of the *OpenBB* Command-Line Interface (CLI) architecture implemented in the openbb-cli repository. It covers the core structure of the CLI including its three operational modes — one-shot commands, batch NDJSON processing, and the interactive Read-Eval-Print Loop (REPL) — as well as the customizable backends, session and settings handling, and output adapters for rendering command results. This page serves as a high-level architectural map with pointers to more detailed child pages on dispatchers, code generation, and interactive REPL controllers.

---

## Purpose and Scope

The OpenBB CLI (`openbb-cli`) enables users to interact with the OpenBB platform in a flexible terminal environment. It translates typed commands into structured executions on backend routers, manages command result caching and reuse, and renders outputs via multiple adapters. The CLI supports:

- **One-shot mode:** Execute a single command from the shell and exit.
- **Batch mode:** Process a stream of NDJSON command items programmatically.
- **Interactive shell (REPL):** Engage in a persistent interactive session with dynamic autocompletion and menus.

Behind the scenes, the CLI is modular and pluggable: it supports multiple backends for executing commands (in-process static `obb` backend, remote HTTP platform API server, or direct `.spec` file-based CLI invocation), manages user session state and CLI settings globally, and uses output adapters to display or export results in human-friendly or machine-readable formats.

For implementation details of the dispatch logic, spec parsing, and backend abstraction, see [CLI Backends, Dispatchers & Spec Generation](#5.3.1). For how command code and data models are automatically generated from OpenAPI specs, see [CLI Code Generation](#5.3.2). For a deep dive into the interactive REPL’s controller hierarchy, input parsing, OBBject registry, and output rendering, see [Interactive REPL: Controllers, Registry & Routines](#5.3.3).

---

## 1. Operational Modes

### 1.1 One-Shot Mode

Allows executing a single CLI command directly from the command line and then terminates. Suitable for quick queries or scripting commands independently. The CLI parses the provided command, dispatches to the relevant backend, retrieves and wraps results, and outputs them using the configured adapter.

### 1.2 Batch NDJSON Mode

Supports processing a stream of JSON-encoded commands in NDJSON format. This mode is designed for programmatic automation and pipelines where multiple commands are sent in input and outputs are streamed or collected. It uses internal dispatchers to parse, route, and execute each command sequentially or concurrently.

### 1.3 Interactive REPL Mode

Presents a persistent interactive command prompt with rich auto-completion, history, menus, and output formatting. This REPL loop enables users to explore domain-specific routers via hierarchical menus, chain commands using cached results stored in the OBBject registry, and adjust runtime settings. The REPL can dynamically build parsers from OpenAPI specs, dispatch commands, and update session state live.

---

## 2. Backend Abstractions

The CLI supports *pluggable backends*, which define how commands are executed:

- **In-Process Backend:** Uses a local instance of the static `obb` Python package that contains pre-built providers and routers. This backend executes commands directly within the CLI process, ensuring low latency and offline capability.

- **HTTP Backend:** Communicates with a long-running `openbb-platform-api` server over HTTP. Commands are translated into REST requests, streamed, and responses decoded. Suitable for centralized services or remote data access.

- **Spec File-Based Backend:** Loads `.spec` files describing API surfaces and dispatches commands by interpreting these specs without a live backend server.

These backends allow the `openbb-cli` to flexibly switch execution contexts depending on user needs, environment, or deployment.

The backends handle request parameter parsing, authentication integration, concurrency (e.g. async streams), output unpacking, error handling, and the mapping of commands to underlying API calls or Python functions.

Details on backend implementations, auth hooks, OpenAPI spec parsing, and .spec file materialization are explored in detail in the child page [CLI Backends, Dispatchers & Spec Generation](#5.3.1).

---

## 3. Session and Settings Management

The CLI maintains global state in a singleton **Session** object that holds:

- The current **Settings** model, which comprises feature flags and user preferences. Settings control CLI behavior such as output mode (`rich`, `json`, `tsv`, `html`), caching limits, CLI style, timezone, prompt features, and more.

- A **console** instance for printing styled output and handling command feedback.

- Style/theme management for output colors and rich panels.

- The **OBBject registry** caching previous command results, allowing reuse of data objects for chained commands and better interactive workflows.

- The prompt session manager supporting history and autocompletion.

The Settings model (`cli/openbb_cli/models/settings.py`) is implemented with Pydantic for validation and environment-based configuration loading. Settings expose commands to toggle features or set preferences interactively, supported by a dedicated SettingsController (`cli/openbb_cli/controllers/settings_controller.py`).

---

## 4. Output Adapters

Command results may be complex data structures (e.g., Pandas DataFrames, OBBject results). The CLI supports multiple output adapters that convert these results into:

- **Rich tables:** Colorful terminal tables with pagination and sorting.

- **JSON:** For machine-readable output.

- **TSV:** Tab-separated values printable in the console.

- **HTML:** Interactive browser render of richer tabular data.

The selection of adapter is controlled by user settings and facilitates varied use cases such as scripting or human exploration.

---

## 5. Interactive REPL: Controllers and Parsers

The core interactive shell resembles a dynamic menu system built atop a hierarchy of **Controllers**:

- `BaseController` provides common command parsing, `argparse` integration, command queueing, and tab completion logic.

- `PlatformController` extends `BaseController`, linking CLI commands to OpenBB backend routers (e.g., equity, economy) and injecting data-bound command arguments from the OBBject registry.

- `CLIController` is the root controller binding everything together, mapping user commands to runtime-assembled backend routers. It supports legacy and spec-driven command dispatch.

Commands are dynamically parsed and argument parsers are generated from OpenAPI specification metadata via an **argparse translator** layer (`cli/openbb_cli/argparse_translator/`).

This architecture supports:

- Modular commands grouped by domain.

- Dynamic argument parsing with parameter validation, types, defaults, choices.

- Result wrapping in `OBBject` for caching and reuse.

- Output adapter selection and display.

A comprehensive overview of the REPL controllers, command registry, argument translation, completers, and routines is available in [Interactive REPL: Controllers, Registry & Routines](#5.3.3).

---

## 6. Data Flow Diagram of CLI Processing

### 6.1 Command Processing Flow

```mermaid
flowchart TB
    U["User Input: Typed CLI Command"]
    RC[CLIController (root)]
    PC[PlatformController (domain)]
    AT[ArgparseTranslator]
    BB[Backend Routers / API Calls]
    R[Raw Result Data]
    OBB[OBBject Wrapper]
    REG[OBBject Registry (cache)]
    OA[Output Adapter]
    DISP[Terminal Display]

    U --> RC
    RC --> PC
    PC --> AT
    AT --> BB
    BB --> R
    R --> OBB
    OBB --> REG
    OBB --> OA
    OA --> DISP
    REG --> PC
```

This flow shows how user input is parsed by the CLIController, dispatched to the platform controller which uses argparse translators to convert commands into backend calls, wraps raw results into OBBjects, registers them for caching, and renders output via the chosen adapter.

---

### 6.2 Natural Language to Code Entities Mapping

```mermaid
graph LR
    NL["User Command (Natural Language): 'equity price historical --ticker=AAPL --start=2023-01-01'"]
    CC["CLIController (cli/openbb_cli/controllers/cli_controller.py)"]
    PC["PlatformController (cli/openbb_cli/controllers/base_platform_controller.py)"]
    AT["ArgparseTranslator (cli/openbb_cli/argparse_translator/argparse_translator.py)"]
    RB["Backend Router function (openbb_core)"]
    OC["OBBject (openbb_core.app.model.obbject)"]
    OR["OBBject Registry (cli/openbb_cli/argparse_translator/obbject_registry.py)"]

    NL --> CC
    CC --> PC
    PC --> AT
    AT --> RB
    RB --> OC
    OC --> OR
```

This diagram associates a user query in natural language with specific code classes and modules handling parsing, backend execution, and caching.

---

### 6.3 Session and Output Management

```mermaid
flowchart LR
    Sess["Session Singleton (cli/openbb_cli/session.py)"]
    Sett["Settings (cli/openbb_cli/models/settings.py)"]
    OA["Output Adapter (rich/json/html/tsv)"]
    Con["Console (styled output)"]
    Sty["Style Manager"]
    OT["Terminal / User"]

    Sess -- holds --> Sett
    Sess -- creates --> OA
    Sess -- manages --> Con
    Sess -- manages --> Sty
    OA --> OT
    Con --> OT
```

This diagram shows how the session centralizes settings, console output, style, and output adapters for interacting with the user terminal.

---

## 7. Summary of Components and Responsibilities

| Component                     | Location                                                    | Role & Description                                                     |
|-------------------------------|-------------------------------------------------------------|------------------------------------------------------------------------|
| **CLIController**             | `cli/openbb_cli/controllers/cli_controller.py` [1-193]()   | The root controller handling top-level command routing.               |
| **PlatformController**        | `cli/openbb_cli/controllers/base_platform_controller.py` [1-204]() | Manages domain routers, data-argument injection, dynamic submenu creation. |
| **BaseController**            | `cli/openbb_cli/controllers/base_controller.py` [1-203]()  | Abstract CLI controller base class handling command parsing, completion. |
| **ArgparseTranslator**        | `cli/openbb_cli/argparse_translator/argparse_translator.py` [1-172]()| Converts backend function signatures into argparse command parsers.   |
| **OBBject Registry**          | `cli/openbb_cli/argparse_translator/obbject_registry.py` [1-101]()| Caches command results, indexed by integer or custom keys.             |
| **Session**                   | `cli/openbb_cli/session.py` [1-186]()                       | Holds runtime state including settings, console, output adapters.     |
| **Settings**                  | `cli/openbb_cli/models/settings.py` [1-206]()               | User-configurable CLI preferences and feature flags.                  |
| **SettingsController**        | `cli/openbb_cli/controllers/settings_controller.py` [1-147]()| Interactive CLI interface for toggling and setting preferences.       |
| **Output Adapters**           | `cli/openbb_cli/outputs/` (various)                         | Renders results as rich tables, JSON, TSV, or HTML output.             |
| **Backends & Dispatchers**   | `cli/openbb_cli/dispatchers/` [various]                     | Implements in-process, HTTP, and spec-based command execution logic.   |
| **Code Generation**           | `cli/openbb_cli/codegen/` [various]                         | Generates pydantic models, CLI fetchers, routers, and packages from specs. |

---

## 8. Related Child Pages

- ### 5.3.1 CLI Backends, Dispatchers & Spec Generation
  Explores the pluggable CLI backend implementations including:
  - In-process `obb` backend
  - HTTP platform server client
  - .spec file reading and execution
  - OpenAPI schema parsing and authentication hooks
  - Spec generation utilities

- ### 5.3.2 CLI Code Generation
  Details how OpenAPI / .spec documents are transformed into typed pydantic query/data models, fetcher classes, routers, and finally installable python packages.

- ### 5.3.3 Interactive REPL: Controllers, Registry & Routines
  Covers the detailed class hierarchy for REPL controllers, the mechanism for translating argparse commands, the OBBject registry implementation, completer logic, menus, output adapters, and scripting routines.

For full implementation, architecture diagrams, and use cases, consult these child pages.

---

This concludes the high-level architecture overview of the OpenBB CLI. Through intelligent use of controllers, translators, session management, and adaptable backends, the CLI delivers a powerful, extensible, and user-friendly shell for financial data command execution and analysis.

---

# Appendix: Key Source File References

- `cli/openbb_cli/controllers/cli_controller.py` [1-193]()
- `cli/openbb_cli/controllers/base_platform_controller.py` [1-204]()
- `cli/openbb_cli/controllers/base_controller.py` [1-203]()
- `cli/openbb_cli/argparse_translator/argparse_translator.py` [1-172]()
- `cli/openbb_cli/argparse_translator/obbject_registry.py` [1-101]()
- `cli/openbb_cli/session.py` [1-186]()
- `cli/openbb_cli/models/settings.py` [1-206]()
- `cli/openbb_cli/controllers/settings_controller.py` [1-147]()
- `cli/openbb_cli/dispatchers/http.py` [1-187]()
- `cli/openbb_cli/codegen/package_gen.py` [1-181]()

Sources:  
`cli/openbb_cli/controllers/cli_controller.py[1-193]()`  
`cli/openbb_cli/controllers/base_platform_controller.py[1-204]()`  
`cli/openbb_cli/controllers/base_controller.py[1-203]()`  
`cli/openbb_cli/argparse_translator/argparse_translator.py[1-172]()`  
`cli/openbb_cli/argparse_translator/obbject_registry.py[1-101]()`  
`cli/openbb_cli/session.py[1-186]()`  
`cli/openbb_cli/models/settings.py[1-206]()`  
`cli/openbb_cli/controllers/settings_controller.py[1-147]()`  
`cli/openbb_cli/dispatchers/http.py[1-187]()`  
`cli/openbb_cli/codegen/package_gen.py[1-181]()`

---

# Page: CLI Backends, Dispatchers & Spec Generation

# 5.3.1 CLI Backends, Dispatchers & Spec Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/argparse_translator/argparse_argument.py](cli/openbb_cli/argparse_translator/argparse_argument.py)
- [cli/openbb_cli/argparse_translator/argparse_class_processor.py](cli/openbb_cli/argparse_translator/argparse_class_processor.py)
- [cli/openbb_cli/argparse_translator/argparse_translator.py](cli/openbb_cli/argparse_translator/argparse_translator.py)
- [cli/openbb_cli/cli.py](cli/openbb_cli/cli.py)
- [cli/openbb_cli/codegen/fetcher_gen.py](cli/openbb_cli/codegen/fetcher_gen.py)
- [cli/openbb_cli/codegen/package_gen.py](cli/openbb_cli/codegen/package_gen.py)
- [cli/openbb_cli/codegen/post_gen.py](cli/openbb_cli/codegen/post_gen.py)
- [cli/openbb_cli/codegen/pydantic_gen.py](cli/openbb_cli/codegen/pydantic_gen.py)
- [cli/openbb_cli/codegen/router_gen.py](cli/openbb_cli/codegen/router_gen.py)
- [cli/openbb_cli/dispatchers/_unpack.py](cli/openbb_cli/dispatchers/_unpack.py)
- [cli/openbb_cli/dispatchers/http.py](cli/openbb_cli/dispatchers/http.py)
- [cli/openbb_cli/dispatchers/openapi_schema.py](cli/openbb_cli/dispatchers/openapi_schema.py)
- [cli/openbb_cli/dispatchers/spec.py](cli/openbb_cli/dispatchers/spec.py)
- [cli/tests/test_argparse_translator.py](cli/tests/test_argparse_translator.py)
- [cli/tests/test_codegen_fetcher_gen.py](cli/tests/test_codegen_fetcher_gen.py)
- [cli/tests/test_controllers_settings_controller.py](cli/tests/test_controllers_settings_controller.py)
- [cli/tests/test_controllers_utils.py](cli/tests/test_controllers_utils.py)
- [ruff.toml](ruff.toml)

</details>



This page documents the CLI backend system in the OpenBB Platform, specifically focusing on the internal dispatchers, specification (.spec) handling, OpenAPI schema parsing, authentication context, and specification generation that enable the CLI to seamlessly interface with multiple backend platforms. The code primarily lives within the `cli/openbb_cli/dispatchers` subpackage.

---

## Purpose and Scope

The OpenBB CLI supports multiple backend modes that execute user commands, fetch data, and generate results. These include:

- An **in-process backend** that directly calls the `obb` static Python package.
- An HTTP client backend that dispatches commands to a remote **openbb-platform-api** server.
- Support for loading **.spec files**, which pre-compile OpenAPI specifications into a structured JSON-based format optimized for instant CLI startup.
- Adapters for generic **OpenAPI 3.x hosts**, enabling the CLI to dynamically parse schemas, generate commands, and authenticate per backend provider.

This system involves detailed parsing and normalization of OpenAPI parameters, careful authentication handling, building consistent help/usage, and generating comprehensive specs for CLI consumption. The machinery generalizes across OpenBB's modular platform architecture and its pluggable data providers.

---

## 1. CLI Dispatcher Backends Overview

The dispatchers form the core bridge between CLI commands and their execution environment. They encapsulate:

- Parsing and normalizing the command input arguments.
- Dispatching requests to the configured backend (in-process, HTTP, or spec-based).
- Extracting and unpacking responses with integrated warning and error handling.
- Supplying authentication context and hooks for API key, token, or other credentials.

### 1.1 In-Process (`obb`) Dispatcher

This backend executes commands locally by importing and calling the `obb` static Python package, which is a generated Python interface reflecting the OpenAPI spec commands. This is the fastest execution mode for local usage without network overhead.

### 1.2 HTTP Dispatcher (openbb-platform-api server)

The HTTP dispatcher communicates with a live remote OpenBB platform API server via HTTPX asynchronous requests. It translates CLI parameters to query or path parameters, applies custom headers and authentication, and decodes the responses (including streaming via Server-Sent Events).

It also filters parameters per-provider and picks targeted help sections from provider-annotated descriptions, ensuring the CLI shows the correct usage per backend provider.

### 1.3 .spec File Dispatcher

The CLI supports pre-built `.spec` files containing pre-compiled OpenBB platform specs, enabling near-instant startup by bypassing runtime schema parsing. The `.spec` handler reads these flattened specifications and instantiates the CLI command trees based on them.

### 1.4 Generic OpenAPI Host Dispatcher

This dispatcher supports connecting to arbitrary OpenAPI 3.x hosts by dynamically loading the schema, building the corresponding CLI menus and commands, and managing authentication and parameter translation. This broadens the CLI's flexibility to use any compatible platform.

---

## 2. Specification Handling and Generation

At the heart of the CLI dispatchers is detailed spec parsing and CLI generation machinery.

### 2.1 Spec Format & Versioning

The CLI uses a versioned specification format (`SPEC_VERSION = 5`) as a JSON structure that contains:

- Commands and their hierarchical dotted names.
- Parameter metadata including name, location (query, path, header), type, choices, defaults, and provider membership.
- Output schemas, describing the shape of returned data for deserialization.
- Authentication credential requirements & hooks.

This pre-processing accelerates CLI startup by avoiding expensive schema reparsing.

### 2.2 OpenAPI Schema Parsing

The `openapi_schema.py` module implements:

- Parsing OpenAPI parameters and their inheritance by path items.
- Dereferencing `$ref` pointers within the OpenAPI JSON to resolve full parameter and schema details.
- Splitting help descriptions annotated with `(provider: name)` tags to assign parameters and help sections to specific providers.
- Normalizing array parameter serialization styles (e.g., CSV, multi, pipe-separated).
- Heuristics to convert parameters into the CLI-friendly spec format, including coercion of date/time formats to RFC3339 expected by the upstream.

### 2.3 Parameter Grouping Per Provider

Many OpenBB platform commands support multiple data providers (like `fmp`, `yfinance`). The system splits parameters and output schemas by provider to ensure only relevant parameters appear in CLI help and argument parsers for that provider.

Help texts are filtered dynamically to concatenate only provider-specific sections or shared text.

### 2.4 Reference Building and Router Map Construction

The CLI dispatcher machinery constructs router maps keyed by command dotted names, maps command HTTP paths, methods, parameters, and providers, and generates usage help based on the normalized spec.

---

## 3. Authentication Context and Hooks

The CLI dispatchers support pluggable authentication via `AuthContext`, `AuthDecision`, and `AuthHook`. These components:

- Capture global and per-namespace authentication configuration.
- Detect credentials needed per command or path.
- Supply authentication parameters (headers, query params) to HTTP requests.
- Implement authorization checks before dispatching commands.

Hooks can be configured dynamically from the CLI config or environment.

---

## 4. Argparse Translation for CLI Commands

The `ArgparseTranslator` class converts function signatures and parameter metadata into argparse-based CLI parsers.

- Supports typed parameters including booleans (as `store_true` actions) and enumerations (choices).
- Flattens Pydantic BaseModel parameters into grouped CLI arguments.
- Allows custom argument groups associating parameters with providers.
- Strips or processes help text for safe formatting (escaping `%` signs, removing provider tags).
- Generates required and optional argument groups.
- Supports updating existing arguments with extended choice sets.

This enables precise, Pythonic, and richly documented CLI argument parsing derived directly from spec models.

```mermaid
%% Diagram: Natural Language Backends to Code Entities (Dispatcher Layer)
graph TD
    CLI["OpenBB CLI"]
    subgraph Dispatchers
        OBB["In-process OBB Dispatcher\n`cli/openbb_cli/dispatchers/obb.py`"]
        HTTP["HTTP Dispatcher\n`cli/openbb_cli/dispatchers/http.py`"]
        SPEC["Spec File Dispatcher\n`cli/openbb_cli/dispatchers/spec.py`"]
        OPENAPI["Generic OpenAPI Dispatcher\n`cli/openbb_cli/dispatchers/openapi_schema.py`"]
    end
    CLI --> Dispatchers
```

Sources: `cli/openbb_cli/dispatchers/http.py:1-187`, `cli/openbb_cli/dispatchers/spec.py:1-205`, `cli/openbb_cli/dispatchers/openapi_schema.py:1-200`, `cli/openbb_cli/argparse_translator/argparse_translator.py:1-172`

---

## 5. Data Flow and Processing Steps

### 5.1 CLI Startup and Spec Loading

- On CLI start, `.spec` files are loaded via path resolution (`cli/openbb_cli/cli.py` functions `_resolve_spec_entries()` and related).
- These specs contain pre-parsed commands, parameters, and router structures for instant menu creation.

### 5.2 Command Invocation

- User input is parsed with `ArgparseTranslator` into a command and argument set.
- Dispatcher selected based on CLI config (in-process, HTTP, or spec-based).
- Arguments are filtered per provider and location:
  - Path parameters are inserted into URL templates.
  - Query parameters serialized according to collection style.
  - Headers and cookies attached as required.
- For HTTP dispatch, the dispatcher builds an `httpx` request asynchronously.
- Authentication hooks inject necessary authentication data.

### 5.3 Response Handling

- HTTP responses are decoded by content-type.
- Streaming responses (Server-Sent Events) are wrapped via `_HttpSSESource` and streamed to CLI.
- JSON results are unpacked with handling for warnings and OpenBB-specific response envelopes.
- Errors raise Dispatcher exceptions to the CLI layer.

```mermaid
%% Diagram: Command Dispatch Data Flow for HTTP Dispatcher
graph TD
  UserInput["User Input: command + args"]
  ParseArgs["ArgparseTranslator: parse args"]
  SelectDispatcher["Dispatcher Selection"]
  HTTPDispatcher["HTTP Dispatcher\n`http.py`"]
  BuildRequest["Build HTTP Request:\npath, query, headers"]
  AuthHooks["AuthHooks: add auth info"]
  SendRequest["Send HTTP request (async)"]
  ReceiveResponse["Receive & decode response"]
  UnpackResponse["Unpack JSON or stream"]
  ShowResult["Display results / errors"]

  UserInput --> ParseArgs --> SelectDispatcher --> HTTPDispatcher
  HTTPDispatcher --> BuildRequest --> AuthHooks --> SendRequest --> ReceiveResponse --> UnpackResponse --> ShowResult
```

Sources: `cli/openbb_cli/dispatchers/http.py:1-187`

---

## 6. Spec Generation and Codegen

The CLI supports generation of static Python packages (`obb`) from full OpenAPI specs via the codegen package, which translates spec commands into:

- Pydantic models for query parameters and output data (`pydantic_gen.py`).
- Fetcher classes for each command (`fetcher_gen.py`).
- Router modules which group commands (`router_gen.py`).
- Provider registries and tests (`package_gen.py`).

This process emits fully typed, validated Python modules that the in-process dispatcher imports for local execution.

```mermaid
%% Diagram: Spec to Generated Python Package Pipeline
graph LR
  OpenAPISpec["OpenAPI 3.x Spec"]
  +--> FetcherGen["Generate Fetcher Modules\n`fetcher_gen.py`"]
  +--> RouterGen["Generate Routers\n`router_gen.py`"]
  +--> ProviderGen["Generate Providers\n`provider_gen.py`"]
  +--> PostGen["Generate POST commands\n`post_gen.py`"]
  +--> TestGen["Generate Tests\n`test_gen.py`"]
  --> PackageGen["Generate Installable Package\n`package_gen.py`"]
  --> PythonPackage["`obb` Static Python Package\nFor In-process CLI"]
```

Sources: `cli/openbb_cli/codegen/package_gen.py:1-181`, `cli/openbb_cli/codegen/fetcher_gen.py:1-216`

---

## 7. Key Classes and Functions

| Class / Function               | Role / Description                                                                                         | Location                                |
|-------------------------------|-----------------------------------------------------------------------------------------------------------|---------------------------------------|
| `ArgparseTranslator`           | Translates Python function signatures and Pydantic models into argparse CLI argument parsers              | `argparse_translator/argparse_translator.py:37-172` |
| `_HttpSSESource`               | Wraps HTTP streaming responses (SSE) into async iterators for CLI streaming                                | `dispatchers/http.py:148-187`          |
| `_normalize_parameter()`       | Converts OpenAPI parameter schemas to normalized CLI spec parameters, applying filtering and coercion    | `dispatchers/spec.py:134-205`          |
| `deref_parameter()`            | Dereferences `$ref` pointers for OpenAPI parameters                                                       | `dispatchers/openapi_schema.py:110-125`|
| `operation_parameters()`       | Merges path-item and operation-level parameters, resolving inheritance                                   | `dispatchers/openapi_schema.py:127-164`|
| `build_router_map()`           | Constructs command router maps from OpenAPI spec                                                         | `dispatchers/spec.py:23-24`            |
| `command_parameters()`         | Extracts command parameters from spec, filtered per provider                                              | `dispatchers/spec.py:24`                |
| `write_spec()`                 | Writes JSON spec documents to `.spec` files                                                               | `dispatchers/spec.py: <not shown>`     |
| `generate_fetcher_module()`    | Codegen function emitting Python fetcher module source for one command                                    | `codegen/fetcher_gen.py:13-216`        |
| `GeneratedPackage.write()`     | Materializes a generated Python package for all providers/routers                                         | `codegen/package_gen.py:39-181`        |

---

## 8. Authentication Handling

The dispatchers load and apply authentication using the `openbb_cli.auth` module. Authentication hooks are resolved per namespace and globally as configured:

- They implement methods to insert credentials into headers, cookies, or query parameters.
- Authentication is performed before request dispatch, ensuring only authorized calls.
- The CLI merges authentication parameters from CLI flags, environment, and config files.
- Auth info is namespaced to support multiple providers in the same running CLI session.

---

## 9. Parameter and Help Processing Details

- Provider membership for parameters is detected by parsing special `(provider: x, y)` tags in descriptions or schema extensions.
- List parameters have distinct serialization styles such as `csv`, `multi`, `pipe` forwarding based on spec hints.
- Date/datetime fields are coerced to RFC3339 string format for API compatibility.
- Help strings are split by provider sections and escaped for argparse formatting including `%`-sign doubling.
- Parameters marked as deprecated or security credentials are filtered out of CLI argument lists.

---

## Summary

The OpenBB CLI dispatchers and spec generation subsystem provide a sophisticated, modular foundation for interpreting OpenBB platform commands from the CLI:

- Supports multiple backends including local Python, HTTP platform servers, `.spec` files, and generic OpenAPI endpoints.
- Implements detailed OpenAPI 3.x parsing, dereferencing, and normalization for clean CLI argument generation.
- Manages sophisticated authentication mechanisms at multiple levels.
- Uses code generation to bridge from OpenAPI specs to high-quality typed CLI command implementations.
- Integrates with `argparse` via `ArgparseTranslator` for robust command-line parsing and help.

Together these components enable a unified, extensible, and high-performance CLI experience.

---

# Appendix: Diagram Summaries

### Diagram 1: Dispatchers and CLI Backend Mapping

- Shows the four dispatcher types logically beneath the CLI, matching code modules to backend modes.

### Diagram 2: HTTP Dispatcher Command Data Flow

- Illustrates data from user input through argument parsing, dispatch to HTTP backend, authentication, request sending, response decoding, and result display.

### Diagram 3: Spec to Python Package Generation Pipeline

- Details how an OpenAPI spec is transformed by various codegen components into a complete Python package used by the in-process CLI.

---

# References

- `cli/openbb_cli/dispatchers/http.py:1-187`  
- `cli/openbb_cli/dispatchers/spec.py:1-205`  
- `cli/openbb_cli/dispatchers/openapi_schema.py:1-200`  
- `cli/openbb_cli/cli.py:17-193`  
- `cli/openbb_cli/argparse_translator/argparse_translator.py:1-172`  
- `cli/openbb_cli/codegen/package_gen.py:1-181`  
- `cli/openbb_cli/codegen/fetcher_gen.py:1-216`

---

# Page: CLI Code Generation

# CLI Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/cli.py](cli/openbb_cli/cli.py)
- [cli/openbb_cli/codegen/fetcher_gen.py](cli/openbb_cli/codegen/fetcher_gen.py)
- [cli/openbb_cli/codegen/package_gen.py](cli/openbb_cli/codegen/package_gen.py)
- [cli/openbb_cli/codegen/post_gen.py](cli/openbb_cli/codegen/post_gen.py)
- [cli/openbb_cli/codegen/pydantic_gen.py](cli/openbb_cli/codegen/pydantic_gen.py)
- [cli/openbb_cli/codegen/router_gen.py](cli/openbb_cli/codegen/router_gen.py)
- [cli/openbb_cli/dispatchers/_unpack.py](cli/openbb_cli/dispatchers/_unpack.py)
- [cli/openbb_cli/dispatchers/http.py](cli/openbb_cli/dispatchers/http.py)
- [cli/openbb_cli/dispatchers/openapi_schema.py](cli/openbb_cli/dispatchers/openapi_schema.py)
- [cli/openbb_cli/dispatchers/spec.py](cli/openbb_cli/dispatchers/spec.py)
- [cli/tests/test_codegen_fetcher_gen.py](cli/tests/test_codegen_fetcher_gen.py)

</details>



This page details the CLI code generation subsystem located in `cli/openbb_cli/codegen`. This subsystem automates the creation of Python client code for the OpenBB Open Data Platform (ODP) by consuming an OpenAPI specification (or derived `.spec` documents). It generates strongly-typed, Pydantic-based data models, fetcher classes that execute API calls, routing modules mirroring the spec's hierarchical namespaces, and packages ready for Python installation. The generated code enables crisp CLI functionality as well as programmatic consumption of ODP APIs.

---

## Purpose and Scope

The CLI code generation module's primary purpose is to convert an OpenAPI 3.x specification document into a full Python package that exposes typed command functions, models, and routers representing the API surface. This process includes:

- Parsing and normalizing the OpenAPI spec into intermediate representations.
- Generating Pydantic models for query parameters and API response data based on JSON schemas.
- Creating fetcher classes encapsulating command logic, URL templating, and streaming support.
- Emitting router modules that reflect the API's hierarchical namespaces and expose command functions.
- Building a complete installable Python package layout incorporating providers, routers, fetchers, and tests.
- Supporting POST endpoint generation where request bodies are present.
- Producing entry points for the OpenBB CLI and integration within the platform.

This code generation is critical for enabling the OpenBB CLI to dynamically adapt to arbitrarily large and changing OpenAPI surfaces while preserving typing guarantees and user-friendly interfaces.

---

## Data Flow and Overall Architecture

The generation process can be viewed as a pipeline:

1. **Input**: OpenAPI specification document (`.json`, `.yaml`, or `.spec`) describing the entire API.
2. **Tree Building**: The spec is parsed and converted to a hierarchical namespace tree capturing commands and namespaces.
3. **Per-Command Generation**: For each command:
   - Query parameters and response schemas are extracted.
   - Pydantic data models (`QueryParams`, `Data`) are generated.
   - Fetcher modules (GET commands) or POST command modules are emitted.
4. **Router Generation**: Based on the namespace tree, routers are created that expose the commands as Python callables.
5. **Package Composition**: Providers, routers, fetchers, POST commands, and tests are assembled into a Python package.
6. **Output**: A ready-to-install directory layout with code, `pyproject.toml`, README, and test suite.

Below is a high-level diagram showing the flow from spec to generated code at a subsystem level.

```mermaid
flowchart TD
    Spec[OpenAPI Spec Document]
    Tree[Namespace Tree Builder]
    FetchersGen[Fetcher & Models Generator]
    PostGen[POST Command Generator]
    RoutersGen[Router Modules Generator]
    PackageGen[Package Assembly & Writers]
    Output[Generated Installable Python Package]

    Spec --> Tree
    Tree --> FetchersGen
    Tree --> PostGen
    FetchersGen --> RoutersGen
    PostGen --> RoutersGen
    RoutersGen --> PackageGen
    PackageGen --> Output
```

### Key Subsystems and Their Roles:

- **Namespace Tree Builder** (`namespace_tree.py`): Converts flat spec command paths into a hierarchical tree for modular codegen.
- **Fetcher Generator** (`fetcher_gen.py`): Generates Pydantic query params and data models plus fetcher classes encapsulating API call logic.
- **POST Command Generator** (`post_gen.py`): Generates request-body-aware modules for POST actions in the API.
- **Router Generator** (`router_gen.py`): Emits modules representing hierarchical routers exposing commands.
- **Package Generator** (`package_gen.py`): Coordinates all generated pieces into an installable Python package, adding README and tests.

Sources:  
`cli/openbb_cli/codegen/package_gen.py:1-181`  
`cli/openbb_cli/codegen/fetcher_gen.py:1-216`  
`cli/openbb_cli/codegen/post_gen.py:1-211`  
`cli/openbb_cli/codegen/router_gen.py:1-198`  


---

## Detailed Implementation

### 1. Namespace Tree Construction

The namespace tree represents the hierarchical decomposition of API commands and namespaces from the flat list of dotted-path commands. It enables modular router and fetcher generation.

- The tree nodes are instances of `NamespaceNode`.
- Commands with dotted paths like `"equity.price.historical"` map to nested nodes under `"equity"` -> `"price"` with `"historical"` as a leaf command.
- This hierarchical structure also manages whether nodes represent namespaces, commands, or both (e.g., `/alerts` can be a command and a namespace for sub-commands).

This structure is crucial for generating separate router modules per namespace, preserving logical grouping.

Sources:  
`cli/openbb_cli/codegen/namespace_tree.py` (referenced indirectly)  
`cli/openbb_cli/codegen/router_gen.py:90-158`  


### 2. Fetcher and Model Generation (`fetcher_gen.py`)

Fetchers represent GET commands that the CLI can invoke. The fetcher generation is responsible for:

- Extracting and normalizing query and path parameters from the spec.
- Filtering out credential-related parameters or provider discriminators.
- Generating Pydantic `QueryParams` classes for command parameters.
- Generating Pydantic `Data` classes for response data rows based on JSON schema.
- Rendering the fetcher Python module containing:
  - A subclass of `Fetcher` with the command's URL, HTTP method, headers, and response parsing.
  - Typed command constructor signatures with sensible defaults.
- Supporting detection of streaming endpoints (e.g., those returning `text/event-stream`).
- Capturing used credentials for integration into the providers.

Key functions:

- `_command_is_streaming(cmd_spec)`: Detects if command responses are event streams.
- `_module_name_from_command(name)`: Converts dotted paths into valid snake-case module names.
- `_query_params_schema(cmd_spec, provider_name)`: Merges query, path params, and request_body properties into a single param schema per provider.
- `generate_fetcher_module(spec)`: Renders the full fetcher Python source.

Example: The dotted command `"equity.price.historical"` becomes a Python module `equity_price_historical.py` with:

- `EquityPriceHistoricalQueryParams`: Typed query params class.
- `EquityPriceHistoricalData`: Response data model.
- `EquityPriceHistoricalFetcher`: Class implementing the fetch logic and return types.

Sources:  
`cli/openbb_cli/codegen/fetcher_gen.py:25-216`  
`cli/tests/test_codegen_fetcher_gen.py`  


### 3. POST Command Generation (`post_gen.py`)

POST commands with request bodies require free-form router modules because their inputs can't be modeled as simple query params.

This codegen variant:

- Detects presence of a request body schema.
- Generates Pydantic model classes for the request body, optionally including nested array-of-object item classes.
- Generates a router function exposing these POST API commands.
- Captures used credentials similarly.
- Produces coherent function naming and routing within the package.

Functions of note:

- `_module_name_from_command(name)`: Same snake-case derivation for module filenames.
- `_path_template_keys(url_path)`: Extract path parameter placeholders.
- `_resolve_url_path(api_prefix, url_path)`: Combines API prefix with command path.
- `_python_type_from_param(param)`: Derives Python typing from spec param.
- `_array_item_class(body_schema, parent_class_name)`: Detects array-of-object bodies for nested item class generation.

Sources:  
`cli/openbb_cli/codegen/post_gen.py:22-211`  


### 4. Router Module Generation (`router_gen.py`)

Router modules mirror the namespace hierarchy and expose commands as functions decorated as CLI router commands.

- Each namespace node corresponds to a router module file.
- Functions are generated for leaf commands within that namespace.
- Commands are registered with appropriate HTTP method decorators.
- Import statements pull in generated fetchers or POST commands to wire routing functions.
- Top-level namespaces can be registered as `openbb_core_extension` entry points.

Key details:

- `_safe_segment(name)`: Cleans and lowercases segments for valid function names.
- `generate_routers(...)`: Recursively emits one router module per namespace.
- Commands that both define a namespace and a command mount their functions on their own router to avoid shadowing.
- The router modules consolidate and group commands by provider.

Example:
Module `equity_price.py` exposes functions like `historical(...)` calling the generated fetcher for that command.

Sources:  
`cli/openbb_cli/codegen/router_gen.py:16-198`  


### 5. Package Generation and Wiring (`package_gen.py`)

At the top level, the package generation orchestrator bundles all generated modules into one coherent installable project.

Functionality includes:

- Defining a `GeneratedPackage` dataclass aggregating components like:
  - Project root directory.
  - Pyproject.toml metadata.
  - Provider modules and their fetcher submodules.
  - Router modules under the `routers/` subpackage.
  - POST command modules as `tools` under providers.
  - Auto-generated test modules.
- Writing out directory structure including `__init__.py` files.
- Rendering README with package usage examples and credentials notes.
- Running post-processing with `ruff` for linting.

On writing (`write()` method) it:

- Creates provider subdirectories with models and fetchers.
- Creates router subdirectory with router modules.
- Writes post command modules to the tools sub-sub-package.
- Writes test modules under `tests/`.
- Writes `pyproject.toml` and README.
- Applies ruff linting.

This yields a fully functional extension project installable by `pip install -e .`.

Sources:  
`cli/openbb_cli/codegen/package_gen.py:38-181`  


---

## Code Entity Mapping Diagrams

The following diagrams illustrate how natural concepts (e.g., "API Spec", "Namespace", "Command") connect to code entities in the generation.

### Diagram 1: Mapping Natural API Concepts to Code Generation Artifacts

```mermaid
graph TD
    Spec[OpenAPI Spec Document]
    Namespace[NamespaceNode Tree]
    Command[Command Entry]
    FetcherGen[generate_fetcher_module]
    PostGen[generate_post_command_module]
    RouterGen[generate_routers]
    PackageGen[GeneratedPackage.write()]

    Spec --> Namespace["build_namespace_tree() -> NamespaceNode"]
    Namespace --> Command["Commands in NamespaceNode"]
    Command -->|GET| FetcherGen["fetcher_gen.GeneratedFetcher"]
    Command -->|POST| PostGen["post_gen.GeneratedPostCommand"]
    Namespace --> RouterGen["router_gen.GeneratedRouter"]
    FetcherGen --> RouterGen
    PostGen --> RouterGen
    RouterGen --> PackageGen
```

### Diagram 2: Detailed Flow for One Command's Fetcher Generation

```mermaid
graph LR
    CmdSpec["dict (command spec from spec_doc['commands'])"]
    Params["Extract Parameters (query, path, body)"]
    QueryModel["generate_class(QueryParams)"]
    DataModel["generate_class(Data)"]
    Fetcher["GeneratedFetcher(fetcher.py module)"]

    CmdSpec --> Params
    Params --> QueryModel
    Params --> DataModel
    QueryModel --> Fetcher
    DataModel --> Fetcher
```

---

## Key Functions and Classes Summary

| Entity | Location & Lines                | Role / Description |
|--------|--------------------------------|--------------------|
| `GeneratedPackage` | `package_gen.py:39-181` | Top-level container to assemble and write the entire extension package |
| `generate_fetcher_module` | `fetcher_gen.py` (start) | Main entry function to generate fetcher Python code for GET commands |
| `FetcherCommandSpec` | `fetcher_gen.py:25-48` | Inputs needed for generating a fetcher for a command |
| `GeneratedFetcher` | `fetcher_gen.py:52-83` | Output of fetcher generation: module name, model names, source, creds |
| `_command_is_streaming` | `fetcher_gen.py:83-104` | Detects whether a GET command returns a streaming `text/event-stream` response |
| `generate_post_command_module` | `post_gen.py` (start) | Generates modules for POST commands requiring request bodies |
| `GeneratedPostCommand` | `post_gen.py:49-75` | Output of POST command module generation |
| `generate_routers` | `router_gen.py:90-156` | Recursively create router modules per namespace node |
| `GeneratedRouter` | `router_gen.py:17-33` | Single emitted router module including source and entry point flags |

---

## Additional Details

- **Pydantic Model Generation**:  
  Uses `pydantic_gen.py` to translate JSON schema fragments into typed Pydantic classes supporting nested classes and field aliasing.

- **Parameter and Credential Filtering**:  
  Credentials (e.g., API keys) are automatically identified and handled separately to avoid exposing sensitive parameters in generated functions.

- **Support for Streaming Endpoints**:  
  Some commands produce streaming results via SSE; fetchers incorporate async iteration support when detected.

- **Router Entry Points**:  
  Top-level routers can be registered as `openbb_core_extension` entry points to integrate into the broader OpenBB platform CLI seamlessly.

---

## Summary

The CLI code generation system in `cli/openbb_cli/codegen` is a comprehensive code emitter that:

- Inputs OpenAPI specs
- Builds namespace/controller models
- Synthesizes typed Pydantic models
- Emits fetchers and routers that allow typed, discoverable CLI commands
- Bundles everything into installable extension projects

This gives the OpenBB CLI its dynamic capability to expose rich API surfaces in a user-friendly Pythonic way, while maintaining correctness, documentation, and testability.

---

Sources:  
- `cli/openbb_cli/codegen/package_gen.py:1-181`  
- `cli/openbb_cli/codegen/fetcher_gen.py:1-216`  
- `cli/openbb_cli/codegen/post_gen.py:1-211`  
- `cli/openbb_cli/codegen/router_gen.py:1-198`  
- `cli/openbb_cli/codegen/pydantic_gen.py:1-211`  
- `cli/tests/test_codegen_fetcher_gen.py`

---

# Page: Interactive REPL: Controllers, Registry & Routines

# Interactive REPL: Controllers, Registry & Routines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/argparse_translator/argparse_argument.py](cli/openbb_cli/argparse_translator/argparse_argument.py)
- [cli/openbb_cli/argparse_translator/argparse_class_processor.py](cli/openbb_cli/argparse_translator/argparse_class_processor.py)
- [cli/openbb_cli/argparse_translator/argparse_translator.py](cli/openbb_cli/argparse_translator/argparse_translator.py)
- [cli/openbb_cli/argparse_translator/obbject_registry.py](cli/openbb_cli/argparse_translator/obbject_registry.py)
- [cli/openbb_cli/argparse_translator/reference_processor.py](cli/openbb_cli/argparse_translator/reference_processor.py)
- [cli/openbb_cli/argparse_translator/utils.py](cli/openbb_cli/argparse_translator/utils.py)
- [cli/openbb_cli/config/completer.py](cli/openbb_cli/config/completer.py)
- [cli/openbb_cli/config/console.py](cli/openbb_cli/config/console.py)
- [cli/openbb_cli/config/constants.py](cli/openbb_cli/config/constants.py)
- [cli/openbb_cli/config/menu_text.py](cli/openbb_cli/config/menu_text.py)
- [cli/openbb_cli/config/setup.py](cli/openbb_cli/config/setup.py)
- [cli/openbb_cli/controllers/base_controller.py](cli/openbb_cli/controllers/base_controller.py)
- [cli/openbb_cli/controllers/base_platform_controller.py](cli/openbb_cli/controllers/base_platform_controller.py)
- [cli/openbb_cli/controllers/choices.py](cli/openbb_cli/controllers/choices.py)
- [cli/openbb_cli/controllers/cli_controller.py](cli/openbb_cli/controllers/cli_controller.py)
- [cli/openbb_cli/controllers/script_parser.py](cli/openbb_cli/controllers/script_parser.py)
- [cli/openbb_cli/controllers/utils.py](cli/openbb_cli/controllers/utils.py)
- [cli/openbb_cli/session.py](cli/openbb_cli/session.py)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/tests/test_argparse_translator.py](cli/tests/test_argparse_translator.py)
- [cli/tests/test_controllers_base_controller.py](cli/tests/test_controllers_base_controller.py)
- [cli/tests/test_controllers_settings_controller.py](cli/tests/test_controllers_settings_controller.py)
- [cli/tests/test_controllers_utils.py](cli/tests/test_controllers_utils.py)
- [cli/tests/test_models_settings.py](cli/tests/test_models_settings.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/__init__.py](openbb_platform/obbject_extensions/charting/openbb_charting/__init__.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/ta_class.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/ta_class.py)
- [ruff.toml](ruff.toml)

</details>



This page documents the implementation and interaction of the interactive command-line interface (CLI) components in the OpenBB platform, focusing on the **BaseController, PlatformController, and CLIController hierarchy**, the **argparse translator**, the **OBBject registry**, **completers and menus**, **routine scripts**, and **output adapters**. These components form the backbone of the interactive REPL (Read-Eval-Print Loop) environment that users interact with when using the CLI mode of OpenBB.

---

## 1. Controller Hierarchy: BaseController, PlatformController, CLIController

### 1.1 BaseController

- Serves as the **abstract base class** for all CLI controllers.
- Manages command parsing via `argparse.ArgumentParser`.
- Maintains available commands (`CHOICES_COMMANDS`), menus (`CHOICES_MENUS`), common CLI commands (like `help`, `quit`).
- Sets up the command input queue and handles command routing.
- Provides **completer integration** to enable interactive tab completion.
- Handles controller loading and re-loading to maintain state persistence in the REPL.
- Offers hooks for subclasses to override functionality (e.g., `print_help`, `custom_reset`).
- Implements path validation for command namespaces.

The base controller is primarily designed for extensibility, expecting derived classes to provide specific domain logic and command implementations.

**Key Attributes and Methods**:
- `CHOICES_COMMON`: Common commands always available.
- `PATH`: Namespace path for the controller (e.g., "/equity/").
- `self.parser`: Argument parser customized for the controller.
- `update_completer()`: Updates the nested completer based on available commands and registry states.
- `load_class()`: Defines logic for loading a child controller instance, preserving command queue and completer state.
- `check_path()`: Ensures valid path strings for commands.

Sources: [`cli/openbb_cli/controllers/base_controller.py:42-203`]() 

---

### 1.2 PlatformController

- Inherits from `BaseController`.
- Designed to wrap a **platform target class**, i.e., domain routers generated from platform APIs or local Python classes.
- Contains the **argparse translator** logic binding functions to CLI commands.
- Uses lazy imports from `openbb`'s static Python package to dynamically translate domain classes or router specs into an argparse-driven CLI interface.
- Supports **translation caching** and factory injection (`_factory_translators`, `_factory_paths`).
- Introduces **OBBject linkage**: modifies `data` argument choices in command parsers to refer directly to registered `OBBject` instances in the session cache.
- Implements sub-controller generation from "paths" metadata, spawning nested interactive contexts.

**Key Implementation Details**:
- Uses the `ArgparseClassProcessor` to translate platform models or APIs to argparse commands.
- Method `_link_obbject_to_data_processing_commands()` dynamically injects the current OBBject registry entries (`OBB0`, `OBB1`, ... + register keys) into `data` argument choices.
- When parsing commands, translates user-friendly OBBject references (`"OBB0"`) back to the actual cached `OBBject` results (`_intersect_data_processing_commands`).
- Auto-generates sub-controllers from path definitions to reflect nested menus and commands.

Sources: [`cli/openbb_cli/controllers/base_platform_controller.py:101-204`]() 

---

### 1.3 CLIController

- The top-level entry controller representing the user's root CLI context (`PATH = "/"`).
- Composes and registers all known platform routers and built-in submenus.
- Manages interactive session jobs queue.
- Integrates with the backend (via `Backend` abstraction) for fetching domain router info and dispatching calls.
- Provides integration with **routine script files** to automate command sequences (e.g., `.obb` script execution).
- Enhanced command generation:
  - Builds commands and menus dynamically from the backend routers.
  - Supports legacy (in-process) and spec-based execution modes for commands.
  - Injects platform-specific commands and CLI builtin commands (e.g., `record`, `stop`, `settings`).
- Handles command dispatching, including parsing with spec-driven translators.
- Enables OBBject registry interaction by wrapping raw command results into `OBBject` instances stored in the session cache.
- Provides user-friendly feedback when max cache size is exceeded.
- Exposes output adapters to choose print/export formats dynamically (rich, JSON, html, TSV).
- Supports a complex setup of choices completers reflecting runtime state and loaded data objects.

**Key Attributes and Methods**:
- `ROUTINE_FILES` and `ROUTINE_CHOICES`: Manage routine scripts available for automated command playback.
- `_generate_platform_commands()`: Converts backend router data and built-in commands into CLI menu choices.
- `_result_to_obbject()` function: Lifts any list/dict results from command execution into an `OBBject` with metadata, linked to the current registry.
- `parse_known_args_and_warn()` overload manages argument parsing in an interactive environment with warnings and help handling.
- Output adapter system decides how results are rendered depending on settings.
- Handles commands like `record`, `exe`, and other session-related builtins.

Sources: [`cli/openbb_cli/controllers/cli_controller.py:91-193`]() 

---

## 2. Argparse Translator

### 2.1 ArgparseClassProcessor (Overview)

- An argparse translator component converts platform target classes (representing commands and subcommands) into `argparse.ArgumentParser` definitions.
- It maps function signatures and type hints to argparse options, including required/optional arguments.
- Custom argument groups and help text are supported.
- Provides a layered approach to build the CLI interface from pure Python domain models.
- Translator instances are cached and reused for performance.

This translator mechanism is at the core of how CLI commands are constructed dynamically from platform definitions to expose a consistent interface to users.

Sources: [`cli/openbb_cli/controllers/base_platform_controller.py:136-143`]() (indirect, uses ArgparseClassProcessor), [`cli/openbb_cli/argparse_translator/argparse_translator.py:37-172`]() (full class not shown but core functionality inferred)

---

### 2.2 Parsing & Completer Integration

- `BaseController` sets up the `argparse.ArgumentParser` with `cmd` argument representing the command to be invoked.
- Completer choices are dynamically built using nested dictionaries, powered by `NestedCompleter` from prompt_toolkit.
- The completer reflects available commands plus dynamically loaded runtime state such as:
  - Files available for loading (`load` command flags).
  - Registered in-session OBBjects (`results` command flags).
- Completer update is invoked after every controller initialization to reflect the latest available commands and objects.
- Parsing intercepts "data" arguments, and translates string IDs (`OBB0`, etc.) back to actual OBBjects.

Sources: [`cli/openbb_cli/controllers/base_controller.py:114-166`](), [`cli/openbb_cli/controllers/base_platform_controller.py:169-199`]()

---

## 3. OBBject Registry

- The **`Registry` class** maintains a list cache of `OBBject` instances representing data, chart results, or other command outputs.
- Provides lookup by integer index or string key (`register_key`) and supports removal of oldest entries to limit cache size.
- The CLI session singleton (`Session`) holds a registry instance accessible globally in the REPL.
- When commands produce results (dictionaries or lists), they are wrapped in an `OBBject` and registered, enabling later reuse in data processing commands.
- CLI commands use this registry to enable interactive data manipulation without re-fetching.

**Key Registry Methods**:
- `register(obbject)`: Adds a unique OBBject with non-empty results.
- `get(arg)`: Fetch by index (integer) or key (string).
- `remove(idx)`: Remove entries, defaulting to oldest.
- `.all` property: Returns a dictionary summary of all cached OBBjects, excluding their large `results` data for efficient introspection.

Sources: [`cli/openbb_cli/argparse_translator/obbject_registry.py:8-101`](), [`cli/openbb_cli/session.py:18-183`]()

---

## 4. Routine Scripts

- The CLIController manages **routine files**, which are user stored scripts containing sequences of commands.
- These scripts enhance reproducibility and batch execution in the interactive CLI.
- They are loaded at startup and integrated into the CLI menu choices.
- Routine playback executes commands sequentially simulating user input.
- Details of parsing playback and script formats are abstracted behind CLIController.

Sources: [`cli/openbb_cli/controllers/cli_controller.py:105-193`] (ROUTINE_FILES and usage found in constructor)

---

## 5. Output Adapters and Display

- The interactive environment supports multiple output formats dynamically selected by user settings:
  - **RichTableOutput** for pretty console tables.
  - **JsonOutput** for JSON serialization.
  - **HtmlOutput** for HTML rendering of data.
  - **TsvOutput** as a default tab-separated export.
- `Session.output_adapter` caches the selected output adapter instance.
- PlatformController contains utility functions like `_display_dict_result` to intelligently print dataframes or show Plotly figures.
- The output adapters abstract how tabular or chart data are rendered or exported.

Sources: [`cli/openbb_cli/session.py:95-122`](), [`cli/openbb_cli/controllers/base_platform_controller.py:39-74`]()

---

## 6. Data Flow and Command Execution

The following sequence outlines the data flow when a user issues a command in the interactive REPL:

```mermaid
sequenceDiagram
    participant User
    participant CLIController as CLIController (Root Controller)
    participant PlatformController as PlatformController (Domain Controller)
    participant ArgparseTranslator
    participant Backend
    participant Registry as OBBject Registry
    participant OutputAdapter

    User->>CLIController: Enter command input
    CLIController->>PlatformController: Dispatch to sub-controller based on command path
    PlatformController->>ArgparseTranslator: Translate command args to function call
    ArgparseTranslator->>Backend: Translate args and execute domain logic
    Backend-->>PlatformController: Return raw results (dict/list)
    PlatformController->>Registry: Wrap results to OBBject, register cache
    PlatformController->>PlatformController: Inject registered OBBjects as choices in "data" arg
    PlatformController->>OutputAdapter: Display results with formatting or charts
    OutputAdapter-->>User: Display output or prompt for next command
```

- This flow ensures a highly interactive, dynamic CLI where commands can operate on cached data easily and results are displayed promptly with rich formatting.

Sources: Synthesized from all above controllers and session files.

---

## 7. Mermaid Diagrams Connecting Natural Language and Code Entities

### 7.1 Hierarchy: Controllers and Their Roles

```mermaid
flowchart TB
    BaseController["BaseController<br/>(abstract CLI controller)"]
    PlatformController["PlatformController<br/>(wraps platform targets,<br/>argparse translator integration)"]
    CLIController["CLIController<br/>(root CLI interface,<br/>backend router aggregation)"]

    Session["Session Singleton<br/>(holds registry, settings, console)"]
    Registry["OBBject Registry<br/>(caches data results)"]

    BaseController --> PlatformController
    BaseController --> CLIController
    CLIController -->|uses| PlatformController
    CLIController -->|holds ref to| Session
    PlatformController -->|uses| Session
    Session --> Registry
```

---

### 7.2 Command Translation and Data Flow

```mermaid
flowchart LR
    UserInput["User Input (command line)"]
    CLIControllerF["CLIController<br/>(parse input, route commands)"]
    BackendF["Backend (dispatcher,<br/>routers)"]
    ArgparseF["ArgparseClassProcessor<br/>(translates platform targets)"]
    RegistryF["OBBject Registry"]
    OutputAdapterF["Output Adapter<br/>(rich/json/html/tsv)"]

    UserInput --> CLIControllerF
    CLIControllerF --> PlatformControllerF["PlatformController"]
    PlatformControllerF --> ArgparseF
    ArgparseF --> BackendF
    BackendF --> PlatformControllerF
    PlatformControllerF --> RegistryF
    RegistryF --> PlatformControllerF
    PlatformControllerF --> OutputAdapterF
    OutputAdapterF --> UserInput
```

---

## Summary Table: Key Classes and Their Roles

| Class/Module             | Location                                  | Purpose/Role                                          |
|-------------------------|-------------------------------------------|-------------------------------------------------------|
| `BaseController`        | `cli/openbb_cli/controllers/base_controller.py` | Abstract CLI controller handling parsing, completion  |
| `PlatformController`     | `cli/openbb_cli/controllers/base_platform_controller.py` | Wraps platform targets and translators for CLI        |
| `CLIController`          | `cli/openbb_cli/controllers/cli_controller.py` | Root controller integrating backend and CLI commands  |
| `ArgparseClassProcessor`| `cli/openbb_cli/argparse_translator/argparse_class_processor.py` | Translates platform target classes to argparse parsers|
| `Registry`               | `cli/openbb_cli/argparse_translator/obbject_registry.py` | Stores and retrieves cached OBBjects                   |
| `Session`                | `cli/openbb_cli/session.py`               | Singleton holding CLI state, settings, registry, etc. |
| `OutputAdapter` *(various)* | `cli/openbb_cli/outputs/`               | Handles CLI output formatting and exporting            |

---

## Conclusion

The interactive REPL environment leverages a layered controller hierarchy rooted in `BaseController`, enriched by platform-specific translator-enabled controllers (`PlatformController`), and orchestrated at the top-level by `CLIController`. It connects rich backend definitions and runtime cached data (`OBBjects`) into a seamless user experience featuring intelligent tab-completion, command dispatching, and flexible output formats.

The `argparse` translation mechanism ensures that CLI commands reflect underlying domain router signatures without redundant manual specification. The `Registry` and the `Session` singleton ensure persistent in-memory storage of command results for iterative workflows.

This architecture provides a robust foundation for building extensible, user-friendly CLI applications over complex financial data and analytics frameworks.

---

**Sources:**  
- `cli/openbb_cli/controllers/base_controller.py:1-203`  
- `cli/openbb_cli/controllers/base_platform_controller.py:1-204`  
- `cli/openbb_cli/controllers/cli_controller.py:1-193`  
- `cli/openbb_cli/argparse_translator/argparse_translator.py:1-172`  
- `cli/openbb_cli/argparse_translator/obbject_registry.py:1-101`  
- `cli/openbb_cli/session.py:1-183`  
- `cli/openbb_cli/controllers/utils.py:1-160`

---

# Page: Charting OBBject Extension

# Charting OBBject Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/argparse_translator/reference_processor.py](cli/openbb_cli/argparse_translator/reference_processor.py)
- [cli/openbb_cli/argparse_translator/utils.py](cli/openbb_cli/argparse_translator/utils.py)
- [cli/tests/test_models_settings.py](cli/tests/test_models_settings.py)
- [openbb_platform/core/openbb_core/provider/standard_models/equity_search.py](openbb_platform/core/openbb_core/provider/standard_models/equity_search.py)
- [openbb_platform/extensions/derivatives/integration/test_derivatives_api.py](openbb_platform/extensions/derivatives/integration/test_derivatives_api.py)
- [openbb_platform/extensions/derivatives/integration/test_derivatives_python.py](openbb_platform/extensions/derivatives/integration/test_derivatives_python.py)
- [openbb_platform/extensions/derivatives/openbb_derivatives/derivatives_views.py](openbb_platform/extensions/derivatives/openbb_derivatives/derivatives_views.py)
- [openbb_platform/extensions/derivatives/openbb_derivatives/options/options_router.py](openbb_platform/extensions/derivatives/openbb_derivatives/options/options_router.py)
- [openbb_platform/extensions/econometrics/openbb_econometrics/econometrics_views.py](openbb_platform/extensions/econometrics/openbb_econometrics/econometrics_views.py)
- [openbb_platform/extensions/econometrics/pyproject.toml](openbb_platform/extensions/econometrics/pyproject.toml)
- [openbb_platform/extensions/economy/openbb_economy/economy_views.py](openbb_platform/extensions/economy/openbb_economy/economy_views.py)
- [openbb_platform/extensions/equity/openbb_equity/equity_views.py](openbb_platform/extensions/equity/openbb_equity/equity_views.py)
- [openbb_platform/extensions/etf/openbb_etf/etf_views.py](openbb_platform/extensions/etf/openbb_etf/etf_views.py)
- [openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_views.py](openbb_platform/extensions/fixedincome/openbb_fixedincome/fixedincome_views.py)
- [openbb_platform/extensions/quantitative/pyproject.toml](openbb_platform/extensions/quantitative/pyproject.toml)
- [openbb_platform/extensions/technical/openbb_technical/technical_views.py](openbb_platform/extensions/technical/openbb_technical/technical_views.py)
- [openbb_platform/extensions/technical/pyproject.toml](openbb_platform/extensions/technical/pyproject.toml)
- [openbb_platform/obbject_extensions/charting/integration/test_charting_api.py](openbb_platform/obbject_extensions/charting/integration/test_charting_api.py)
- [openbb_platform/obbject_extensions/charting/integration/test_charting_python.py](openbb_platform/obbject_extensions/charting/integration/test_charting_python.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/__init__.py](openbb_platform/obbject_extensions/charting/openbb_charting/__init__.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charting.py](openbb_platform/obbject_extensions/charting/openbb_charting/charting.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/correlation_matrix.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/correlation_matrix.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/generic_charts.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/generic_charts.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/price_historical.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/price_historical.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/backend.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/backend.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/chart_style.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/chart_style.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/openbb_figure.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/openbb_figure.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/base.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/base.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/data_classes.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/data_classes.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/ta_class.py](openbb_platform/obbject_extensions/charting/openbb_charting/core/plotly_ta/ta_class.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/query_params.py](openbb_platform/obbject_extensions/charting/openbb_charting/query_params.py)
- [openbb_platform/obbject_extensions/charting/pyproject.toml](openbb_platform/obbject_extensions/charting/pyproject.toml)
- [openbb_platform/providers/cboe/openbb_cboe/models/equity_search.py](openbb_platform/providers/cboe/openbb_cboe/models/equity_search.py)
- [openbb_platform/providers/cboe/openbb_cboe/models/options_chains.py](openbb_platform/providers/cboe/openbb_cboe/models/options_chains.py)
- [openbb_platform/providers/nasdaq/openbb_nasdaq/models/equity_search.py](openbb_platform/providers/nasdaq/openbb_nasdaq/models/equity_search.py)
- [openbb_platform/providers/sec/openbb_sec/models/equity_search.py](openbb_platform/providers/sec/openbb_sec/models/equity_search.py)

</details>



This document provides an in-depth technical exploration of the Charting OBBject extension within the OpenBB Platform. This extension, implemented in the `openbb_charting` package, is responsible for transforming OBBject data into interactive, styled visualizations powered primarily by Plotly with support from pandas-ta and statsmodels for technical analysis.

---

## Purpose and Scope

The Charting OBBject extension facilitates the creation, rendering, and management of financial and market data charts based on OBBject results. It offers a programmatic interface to generate charts linked to OBBjects from various extensions (e.g., equity, derivatives, technical analysis), supporting dynamically discovered plotting functions and standardized chart parameters. This extension acts as a bridge between raw data and consumption surfaces such as CLI, desktop app, API, and test integrations.

---

## 1. Package Overview

- **Core Components:**
  - `charting.py`: Main dispatch and accessor class, `Charting`.
  - `core/openbb_figure.py`: Defines `OpenBBFigure`, a customized Plotly Figure class with OpenBB styling and subplot features.
  - `core/backend.py`: Manages Plotly backend rendering and singleton pattern for GUI interactivity.
  - `core/plotly_ta/ta_class.py`: Implements a TA (technical analysis) helper class layered on Plotly.
  - `charts/`: Directory containing domain-specific chart functions (e.g., price historical, generic charts, correlation matrix).
  - Per-extension **view classes** registered dynamically for different domains via entry points.

- **Entry Point Registration:**
  - Extensions register view classes via the `"openbb_charting_extension"` group in their pyproject.toml files for dynamic discovery.
  - Example: `openbb_technical` extension registers `TechnicalViews` which expose static plotting methods discovered by the Charting accessor.

- **Extension Integration:**
  - The Charting extension is integrated as an OBBject accessor (via the `Extension` mechanism).
  - It attaches to an OBBject instance, offering attached charting capabilities.

---

## 2. `Charting` Class: Dispatch, Functions, and Lifecycle

Located at `openbb_charting/charting.py`, the `Charting` class is the primary interface and dispatcher for the charting extension.

### Initialization & Data Binding

- Initialized with an `OBBject` instance.
- Sets up charting settings capturing user and system preferences.
- Obtains the rendering backend class and creates a backend instance.
- Dynamically discovers and caches registered charting extension view classes through the entry point group `"openbb_charting_extension"`.
- Aggregates available chart functions from all loaded views into a dictionary keyed by normalized route names.

### Key Methods and Behavior

- **Dynamic View Discovery:**
  - `_get_extension_views()` scans and loads classes registered under the extension entry point group.
  
- **Function Lookups:**
  - `_get_chart_function(route: str) -> Callable`:  
    Identifies the charting function associated with a given route string (e.g., `/equity/price/historical` → `equity_price_historical`) from the collected function map.
  
- **Backend and Figure Classes:**
  - `get_backend_class()` returns the backend class responsible for rendering, defaulting to `Backend`.
  - `get_figure_class()` returns `OpenBBFigure`, the specialized Plotly figure subclass for visualizations.
  
- **Available Functions and Indicators:**
  - `functions()` returns the list of all available function names from discovered views.
  - `indicators()` exposes technical analysis indicator parameters from the TA class.

- **Hook System Integration:**
  - Supports lifecycle hooks (`before_chart`, `after_chart`) allowing extensions to intercept or modify charting processes.
  
- **Parameter Type Models:**
  - `get_params()` retrieves the `ChartParams` type-safe pydantic model corresponding to the associated chart function for UI or API validation.

- **Data Preparation:**
  - `_prepare_data_as_df(data)` converts diverse input data formats (list of BaseModels, pandas structures) into a unified pandas DataFrame for charting.

- **Chart Dispatching (`to_chart`):**
  - Main method to generate a chart for the OBBject.
  - Steps:
    1. Determine chart function by route.
    2. Dispatch `before_chart` hook.
    3. Convert data to DataFrame.
    4. Call the chart function, receiving an `OpenBBFigure` and metadata dict.
    5. Wrap content into the `Chart` model.
    6. Attach the chart to the OBBject.
    7. Dispatch `after_chart` hook.
    8. Optionally render the chart using the backend.

---

## 3. `OpenBBFigure`: Plotly Backend with Custom Styling and Features

Implemented in `openbb_charting/core/openbb_figure.py`, the `OpenBBFigure` class subclasses Plotly's `go.Figure` to provide OpenBB Terminal-specific chart styling and layout enhancements.

### Features Include:

- **Styling and Theming:**  
  Uses an internal `ChartStyle` object reflecting user/system preferences. Supports light/dark themes automatically.

- **Subplot Support:**  
  `create_subplots()` class method facilitates creation of subplot figures, with options for shared axes, secondary y-axes, multiple rows, and customized specs.

- **Plotting Utility Methods:**  
  Includes helpers like `add_trend()` for adding statistical trend lines to figures, aiding technical analysis.

- **State Management:**  
  Maintains internal parameters for bar widths, x-axis shifts applicable in CLI contexts, subplot meta-data, and margin adjustments.

- **Backend Integration:**  
  Holds a reference to the singleton `Backend` instance for rendering control.

This class is the cornerstone of presenting uniform, polished, and interactively styled charts across OpenBB consumption surfaces.

---

## 4. `Backend`: Rendering and Singleton GUI Integration

Defined in `openbb_charting/core/backend.py`, the `Backend` class manages rendering Plotly charts for display, primarily via embedding in a PyWry GUI window.

### Key Characteristics:

- **Singleton Pattern:**  
  The class implements a singleton pattern, ensuring a single shared backend instance managed via `Backend.instance`.

- **Initialization with Charting Settings:**  
  Configures window properties and themes (dark/light) on creation.

- **PyWry Integration:**  
  Attempts to use PyWry for a webview window; falls back to a dummy backend if PyWry is unavailable.

- **Registering Plotly Templates:**  
  Applies OpenBB-styled templates on Plotly dark/light modes by merging OpenBB style JSON with Plotly's default templates.

- **Rendering Actions:**  
  Responsible for showing charts or interacting with GUI frontends, sending serialized chart JSON or figure data as needed.

This backend ties the Python chart code to the actual user-facing visualization UI.

---

## 5. Technical Analysis (TA) Class

The TA class is implemented in `openbb_charting/core/plotly_ta/ta_class.py` and provides technical indicator overlays and analysis features on chart figures, integrating pandas-ta-openbb and statsmodels calculations.

It exposes methods for adding moving averages, RSI, MACD, VWAP, Bollinger Bands, and others on `OpenBBFigure`. This class extends the charting capability into more quantitative technical analysis domain functionality.

---

## 6. Extension View Modules: Domain-Specific Chart Functions

- Various domain extensions supply a *Views class with static methods implementing chart functions.
- These view classes are registered via the `"openbb_charting_extension"` entry point group to enable dynamic discovery.
- Each chart function typically accepts arguments:
  - `data`: OBBject results or raw data to plot.
  - Parameters relevant to the domain/chart.
  - `extra_params` or `chart_params`: nested dicts for additional customization.
- Returns a tuple of `(OpenBBFigure, metadata dict)`, where metadata contains JSON-serializable chart info.
  
**Example:**  
`DerivativesViews.derivatives_futures_curve` in `openbb_derivatives/derivatives_views.py` generates futures curve charts from derivatives data, using internal logic to assemble Plotly scatter plots with color cycling and axis formatting.

This modularity supports independent chart development while using a unified dispatch (via the `Charting` class).

---

## 7. Testing and Validation

- Integration tests verify that plotting functions produce valid `OpenBBFigure` objects with appropriate content.
- Validation covers in-process Python usage and API output contract (ensuring serialized chart content complies without including raw Plotly figure objects).
- Tests instantiate charting with various routes and data, asserting chart creation, data presence, and proper function invocation.
- Backend stubbing and dummy backends test rendering fallback scenarios.

---

## Architecture and Data Flow Diagram

```mermaid
flowchart TB
  NL_NaturalLanguage["Natural Language: Charting OBBject Extension"]
  subgraph OBBject
    OBB[OBBject Instance]
    Data[OBBject.results (data frames, basemodels)]
  end

  subgraph ChartingExtension
    Charting[Charting class]
    Backend[Backend singleton (PyWry/dummy)]
    OpenBBFigure[OpenBBFigure (Plotly Figure subclass)]
    Hooks[Hook Manager]
  end

  subgraph ChartFunctions
    Views[View Classes (discovered via entry points)]
    Functions[Chart Functions Dictionary]
  end

  NL_NaturalLanguage --> OBB
  OBB --> Charting
  Charting --> Views
  Views --> Functions
  Charting --> Functions
  Charting --> OpenBBFigure
  OpenBBFigure --> Backend
  Charting --> Hooks
  Charting -.->|dispatch chart function| Functions
  Functions -->|produce| OpenBBFigure
  OpenBBFigure -->|render via| Backend
```

**Description:**  
User code or internal logic creates an `OBBject` populated with data. The `Charting` object, bound as an accessor on the `OBBject`, dynamically loads extension view classes to collect chart functions. When `to_chart()` is called, it dispatches to the appropriate chart function to generate an `OpenBBFigure`, which is then rendered by the `Backend`. Hooks manage lifecycle events for extensibility.

Sources:  
`openbb_platform/obbject_extensions/charting/charting.py:1-182`(),  
`openbb_platform/obbject_extensions/charting/core/openbb_figure.py:1-218`(),  
`openbb_platform/obbject_extensions/charting/core/backend.py:1-141`()

---

## Symbol Mapping: Natural Language "Charting OBBject Extension" to Key Code Entities

```mermaid
graph TD
  NL["Charting OBBject Extension"]
  ChartingFile["File: openbb_charting/charting.py"]
  ChartingClass["Class: Charting"]
  OpenBBFigureFile["File: core/openbb_figure.py"]
  OpenBBFigureClass["Class: OpenBBFigure"]
  BackendFile["File: core/backend.py"]
  BackendClass["Class: Backend"]
  ViewsEntryPoint["Entry point: openbb_charting_extension"]
  ExtensionPkg["Package: openbb_charting"]
  TAClass["TA Class (core/plotly_ta/ta_class.py)"]

  NL --> ChartingClass
  NL --> OpenBBFigureClass
  NL --> BackendClass
  NL --> ViewsEntryPoint
  NL --> TAClass
  ChartingClass --> ChartingFile
  OpenBBFigureClass --> OpenBBFigureFile
  BackendClass --> BackendFile
  ViewsEntryPoint --> ExtensionPkg
  TAClass --> ExtensionPkg
```

**Explanation:**  
This mapping aligns high-level concepts of the Charting extension with actual classes/files used in the codebase, providing immediate lookup references.

Sources:  
`openbb_platform/obbject_extensions/charting/__init__.py:1-24`(),  
`openbb_platform/obbject_extensions/charting/charting.py:1-182`(),  
`openbb_platform/obbject_extensions/charting/core/openbb_figure.py:1-218`(),  
`openbb_platform/obbject_extensions/charting/core/backend.py:1-141`(),  
`openbb_platform/obbject_extensions/charting/core/plotly_ta/ta_class.py`()

---

## Summary of the Charting Extension Workflow

| Step | Description | Code Class/Function |
|-------|-------------|--------------------|
| 1     | An OBBject is created/populated with results and exposes `.charting` accessor | `OBBject` calls `Charting.__init__` [charting.py:42-61]() |
| 2     | Charting discovers view modules and available chart functions dynamically | `_get_extension_views()` [charting.py:62-70]() |
| 3     | User invokes `obbject.charting.to_chart(route, **kwargs)` | `Charting.to_chart()` [test_charting_python.py:18-30]() (usage example) |
| 4     | Charting looks up function by route, prepares data uniformly | `_get_chart_function()`, `_prepare_data_as_df()` [charting.py:112-182]() |
| 5     | Calls view chart function, receiving `(OpenBBFigure, dict)` | Various view modules, e.g. [derivatives_views.py:10-174]() |
| 6     | Wraps chart content into Pydantic `Chart` model and sets attribute | `Chart` usage in `Charting.to_chart()` |
| 7     | Optionally renders chart via backend (GUI or terminal) | `Backend.show_plotly()` and related calls [backend.py:13-141]() |
| 8     | Backend manages GUI window/display for user interaction | Singleton backend instance with PyWry or dummy fallback |

Sources:  
`openbb_platform/obbject_extensions/charting/charting.py`(),  
`openbb_platform/obbject_extensions/charting/integration/test_charting_python.py`(),  
`openbb_platform/extensions/derivatives/openbb_derivatives/derivatives_views.py`(),  
`openbb_platform/obbject_extensions/charting/core/backend.py`()

---

## Appendix: Key Files and Their Roles

| File | Role |
|-------|-------|
| `openbb_charting/__init__.py` | Registers the Charting extension as an OBBject accessor in the platform. |
| `openbb_charting/charting.py` | Implements the `Charting` class: main dispatching, function discovery, hooks, data coercion. |
| `openbb_charting/core/openbb_figure.py` | Defines `OpenBBFigure`: Plotly Figure subclass with OpenBB styling and subplot support. |
| `openbb_charting/core/backend.py` | Backend singleton handling rendering through PyWry or fallback drivers. |
| `openbb_charting/core/plotly_ta/ta_class.py` | Provides the TA class for technical analysis charting overlays. |
| `openbb_charting/charts/` | Contains domain-specific chart implementations reused via view classes. |
| `extensions/*/*_views.py` | Per-extension static view classes exposing registered chart functions. |
| `integration/test_charting_python.py` | Ensures chart functions produce valid `OpenBBFigure` charts deterministically. |
| `integration/test_charting_api.py` | Validates API contract conformance for chart output JSON serialization. |

---

# End of Section 5.4

Sources:  
- `openbb_platform/obbject_extensions/charting/charting.py:1-182`  
- `openbb_platform/obbject_extensions/charting/core/openbb_figure.py:1-218`  
- `openbb_platform/obbject_extensions/charting/core/backend.py:1-141`  
- `openbb_platform/obbject_extensions/charting/__init__.py:1-24`  
- `openbb_platform/extensions/derivatives/openbb_derivatives/derivatives_views.py:1-174`  
- `openbb_platform/obbject_extensions/charting/integration/test_charting_python.py:1-30`  
- `openbb_platform/obbject_extensions/charting/integration/test_charting_api.py:1-36`

---

# Page: Desktop Application (Tauri)

# Desktop Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/Cargo.lock](desktop/Cargo.lock)
- [desktop/Cargo.toml](desktop/Cargo.toml)
- [desktop/package-lock.json](desktop/package-lock.json)
- [desktop/package.json](desktop/package.json)
- [desktop/src-tauri/Cargo.toml](desktop/src-tauri/Cargo.toml)
- [desktop/src-tauri/src/main.rs](desktop/src-tauri/src/main.rs)
- [desktop/src-tauri/src/tauri_handlers/environments.rs](desktop/src-tauri/src/tauri_handlers/environments.rs)
- [desktop/src-tauri/src/tauri_handlers/jupyter.rs](desktop/src-tauri/src/tauri_handlers/jupyter.rs)
- [desktop/src-tauri/src/tauri_handlers/startup.rs](desktop/src-tauri/src/tauri_handlers/startup.rs)
- [desktop/src-tauri/src/utils/process_monitor.rs](desktop/src-tauri/src/utils/process_monitor.rs)
- [desktop/src-tauri/tauri.conf.json](desktop/src-tauri/tauri.conf.json)
- [desktop/src/components/AddExtensionSelector.tsx](desktop/src/components/AddExtensionSelector.tsx)
- [desktop/src/components/BackendLogsPage.tsx](desktop/src/components/BackendLogsPage.tsx)
- [desktop/src/components/InstallComponents.tsx](desktop/src/components/InstallComponents.tsx)
- [desktop/src/components/JupyterLogsPage.tsx](desktop/src/components/JupyterLogsPage.tsx)
- [desktop/src/main.tsx](desktop/src/main.tsx)
- [desktop/src/routes/api-keys.tsx](desktop/src/routes/api-keys.tsx)
- [desktop/src/routes/installation-progress.tsx](desktop/src/routes/installation-progress.tsx)
- [desktop/src/styles/jupyter-logs.css](desktop/src/styles/jupyter-logs.css)
- [desktop/src/tests/setup.ts](desktop/src/tests/setup.ts)
- [openbb_platform/core/openbb_core/provider/utils/client.py](openbb_platform/core/openbb_core/provider/utils/client.py)

</details>



The OpenBB Desktop Application is a cross-platform desktop app leveraging **React** for the frontend UI and **Rust + Tauri** for the backend and native system integration. Its primary goal is to provide an enhanced user experience with native desktop features, managing virtual Python environments, backend services, and integrating tightly with the OpenBB Open Data Platform through rich extensions.

This page provides a comprehensive technical deep-dive into the Tauri desktop app's implementation, focusing on:

- The environment installation flow
- The extension selector UI and logic
- Tauri command handlers implemented in Rust
- Jupyter and backend logs management pages
- Configuration and settings management

---

## 1. Environment Installation Flow

The installation flow orchestrates setting up Python environments, Conda packages, OpenBB extensions, and backend services directly within the desktop app. It is primarily managed on the Rust backend, exposing Tauri commands invoked by the React frontend.

### Installation State Tracking

Installation progress and state are tracked via a global singleton:

```rust
#[derive(Default, Debug)]
pub struct InstallationState {
    pub is_downloading: bool,
    pub is_installing: bool,
    pub is_configuring: bool,
    pub is_complete: bool,
    pub message: String,
}
```

Wrapped in a `Mutex` to provide thread-safe mutable access, this state is updated by backend installation routines and queried by frontend polling via the command `get_installation_status()` which serializes the current status as JSON:

- Phases tracked include: preparing, downloading, installing, configuring, and complete
- A message field provides human-readable progress details

This structure is defined and managed in `src-tauri/src/tauri_handlers/startup.rs` [src-tauri/src/tauri_handlers/startup.rs:15-54]().

### Updating Installation Progress

The function `update_installation_state()` centrally controls the flags in the installation state based on step names and message contents, switching flags such as `is_downloading`, `is_installing`, `is_configuring`, and `is_complete` appropriately:

- Detects keywords in messages like "downloading", "installing", "configuring", "complete", "error" to update status
- Provides granularity and fallback logic based on step strings
- Logs debug info on state changes for diagnostics

This guarantees the UI can reliably map backend install progress to user-facing state [src-tauri/src/tauri_handlers/startup.rs:56-137]().

### Installation Steps & Backend Handlers

The Rust backend implements detailed commands to perform:

- Installing Conda and Python environment setup, allowing user directory selection
- Creating virtual environments with specified Python versions (selectable via UI)
- Installing requested extensions (Conda, PyPI, providers, routers)
- Managing start/stop and configuration of backend services and Jupyter servers
- Handling uninstallations and aborting installation

The key Tauri command entry points (registered in `main.rs`) include:

- `install_conda`: initializes Conda installation
- `create_environment`: creates Python envs
- `install_extensions`: installs selected packages and OpenBB extensions
- `update_installation_error`: reports installation errors to frontend
- Several commands for backend and Jupyter service lifecycle

These routines handle filesystem operations, subprocess invocation, and emit events to notify frontend of progress and logs [desktop/src-tauri/src/main.rs:75-98]() and [src-tauri/src/tauri_handlers/startup.rs:1-194]().

### React Installation UI

The React component `src/routes/installation-progress.tsx` drives environment install UI. Its features include:

- Real-time display of installation phases, progress bars, and detailed messages
- Python version selection via a dedicated `PythonVersionSelector` component
- Interactive extension selection UI
- Event subscription to backend progress events using Tauri event listeners
- Graceful handling of installation cancellations and errors

It maintains local state for installation phase, error messages, selected extensions, and invokes backend commands such as `install_conda` or `update_environment` [desktop/src/routes/installation-progress.tsx:1-232]().

---

## 2. Extension Selector

The **Extension Selector** lets users pick additional packages and OpenBB extensions to customize their environment during installation.

### Extension Categories

Extensions are classified into these categories displayed as tabs in the UI:

- Conda Packages
- PyPI Packages (`extras`)
- Data Providers (OpenBB data providers)
- Routers (command API implementations)
- Others (including OBBject extensions and miscellaneous OpenBB packages)

Each category has descriptive metadata fetched remotely from JSON manifest files hosted on GitHub (e.g. `provider.json`, `router.json`, `obbject.json`) [desktop/src/components/AddExtensionSelector.tsx:20-195]().

### UI Behavior and Features

The `AddExtensionSelector` React component:

- Loads extension metadata on mount from GitHub using `fetch`
- Filters out already installed extensions based on a local state set of installed packages
- Implements dynamic search filtering on extension id, name, and description
- Allows adding/removing custom PyPI and Conda packages with channel selection for Conda (default: conda-forge)
- Displays credential requirements and installation instructions if provided

The extension selection is lifted up to the installation UI to be included in the environment setup step [desktop/src/components/AddExtensionSelector.tsx:120-195]().

### Python Version Selector

The Python version selector UI allows users to choose from supported Python versions (3.10–3.14, default 3.12). It renders radio buttons and notifies parent components of changes [desktop/src/components/AddExtensionSelector.tsx:50-97]().

---

## 3. Tauri Handlers in Rust

The core application logic involving system operations and environment management runs in Rust modules exposed as Tauri commands. These handlers are located in `src-tauri/src/tauri_handlers/` and provide async IPC endpoints callable from React.

### Key Handler Modules

- **startup.rs**: Installation state management, Conda and environment installation, directory checks
- **environments.rs**: Environment creation, extension installation, activation, updates, removal
- **backends.rs**: Backend service lifecycle (create, start, stop, update), backend logs window support
- **jupyter.rs**: Manage Jupyter server start/stop, listing servers, and logs display
- **credentials.rs**: Read/write user credentials securely
- **helpers.rs**: Utility commands like directory/file selection, theme toggling, URL opening

### Command Examples

Some important Tauri commands in `main.rs` are:

```rust
#[tauri::command]
async fn get_installation_status() -> Result<serde_json::Value, String>;

#[tauri::command]
async fn install_conda(...);

#[tauri::command]
async fn create_environment(...);

#[tauri::command]
async fn install_extensions(...);

#[tauri::command]
fn update_installation_error(...);

#[tauri::command]
fn register_process_monitoring(state: State<ProcessLogState>, process_id: String) -> bool;

#[tauri::command]
fn get_process_logs_history(state: State<ProcessLogState>, process_id: String, count: Option<usize>) -> Vec<LogEntry>;
```

### Process Log Monitoring

The Rust backend maintains a concurrent log storage for both backend and Jupyter processes to support live log streaming in the frontend. Commands for this feature include:

- `register_process_monitoring`
- `unregister_process_monitoring`
- `get_process_logs_history`
- `clear_process_logs_history`

This allows the frontend React components to fetch recent logs and display real-time updates for services managed by the desktop app [desktop/src-tauri/src/main.rs:65-98]().

---

## 4. Jupyter and Backend Log Pages

Two React components provide the user with detailed views of logs for running processes:

- `JupyterLogsPage.tsx`
- `BackendLogsPage.tsx`

### Features

- Fetch and display logs by invoking `get_process_logs_history` in Rust
- Poll backend every interval for new log entries to simulate streaming
- UI controls for clearing and refreshing logs
- Styled using dedicated CSS for readability (`jupyter-logs.css`)
- Use shared UI components such as `Button` and custom icons

These pages give users visibility into runtime diagnostics for integrated notebook servers and backend services [desktop/src/components/JupyterLogsPage.tsx](), [desktop/src/components/BackendLogsPage.tsx]().

---

## 5. Configuration and Settings Management

The desktop app supports extensive configuration management, including:

- User/system environment directory paths
- Credentials management stored securely, editable via UI
- Extension and backend service option persistence
- Theme toggling between dark and light modes
- Opening workspace URLs in external browsers or internal webviews

These features are implemented via Tauri commands in `helpers.rs` and `credentials.rs`, which expose file reading/writing, directory selection, and theme toggling. The `api-keys.tsx` React route demonstrates advanced API key management with import/export from `.env` or `.json` files, clipboard copy support, and validation:

- Parses imported `.env` or JSON files to extract keys
- Supports manual editing, masking/unmasking key values
- Clipboard copy with timeout UI feedback
- Search filter for credentials

This setup provides robust credentials management integrated with the OpenBB platform [desktop/src/routes/api-keys.tsx:1-215]().

---

## 6. Data Flow and Interaction Summary

```mermaid
flowchart TD
  UI[User Interface (React)]
  TauriCmd[Tauri Command Handlers (Rust)]

  UI -->|Invoke Tauri Commands| TauriCmd

  TauriCmd -->|Update Installation State| InstallState[InstallationState Mutex]
  TauriCmd -->|Install Conda & Environments| Filesystem[Filesystem & Conda]
  TauriCmd -->|Manage Extensions| ExtInstaller[Extension Installer]
  TauriCmd -->|Manage Backend & Jupyter| ProcLogs[Processes & Logs Storage]

  InstallState -->|Provide Status| UI
  ProcLogs -->|Provide Logs| UI
  ExtInstaller -->|Receive User Selection| UI

  subgraph Frontend
    UI
  end

  subgraph Backend
    TauriCmd
    InstallState
    Filesystem
    ExtInstaller
    ProcLogs
  end
```

**Explanation**: The React frontend communicates with Rust backend Tauri commands to execute environment and backend setup tasks. The Rust side manages installation state, filesystem operations, extension installation, and process logs. The frontend continuously polls or listens for updates to reflect real-time statuses.

---

## 7. Code Entity Mapping: Installation Flow

```mermaid
graph LR
  ReactUIInstall["installation-progress.tsx (React UI)"]
  RustStartup["tauri_handlers/startup.rs"]
  InstallState["INSTALLATION_STATE (Mutex)"]
  RustEnv["tauri_handlers/environments.rs"]
  RustBackend["tauri_handlers/backends.rs"]
  ProcMon["process_monitor (LogStorage)"]

  ReactUIInstall -->|invoke commands| RustStartup
  RustStartup -->|update| InstallState
  ReactUIInstall -->|poll| InstallState
  
  ReactUIInstall -->|invoke| RustEnv
  ReactUIInstall -->|invoke| RustBackend

  RustBackend -->|manage logs| ProcMon
```

This mapping shows how the React installation UI calls into Rust handlers for install setup and how shared state and logs are coordinated.

---

## 8. Code Entity Mapping: Extension Selector

```mermaid
graph TD
  AddExtSelector["AddExtensionSelector.tsx (React)"]
  ExtGitHub["GitHub JSON files (provider.json, router.json, obbject.json)"]
  LocalState["Local State: selectedExtensions, customPackages"]
  InstallProgressUI["installation-progress.tsx"]

  AddExtSelector -->|fetch| ExtGitHub
  AddExtSelector --> LocalState
  LocalState -->|filtered| AddExtSelector
  AddExtSelector -->|emit selected| InstallProgressUI
```

This diagram depicts the extension selector's fetching from remote manifests, managing local user selection, and communicating with the parent install UI.

---

## Summary Table of Important Files

| File | Description |
|-------|-------------|
| `desktop/src-tauri/src/main.rs` | Main Rust entrypoint registering Tauri handlers, managing process log state, and update logic. |
| `desktop/src-tauri/src/tauri_handlers/startup.rs` | Installation flow logic, installation state, directory permission checks, installation steps. |
| `desktop/src-tauri/src/tauri_handlers/environments.rs` | Create/update/remove virtual environments and manage extensions installation. |
| `desktop/src-tauri/src/tauri_handlers/backends.rs` | Backend service lifecycle management and logs. |
| `desktop/src-tauri/src/tauri_handlers/jupyter.rs` | Jupyter server management commands and logs handling. |
| `desktop/src/components/AddExtensionSelector.tsx` | React extension selector UI component with categories and package management. |
| `desktop/src/routes/installation-progress.tsx` | Installation progress React page linking environment installation flow, extension selector, and status updates. |
| `desktop/src/components/BackendLogsPage.tsx` | Backend logs viewer React component. |
| `desktop/src/components/JupyterLogsPage.tsx` | Jupyter logs viewer React component. |
| `desktop/src/routes/api-keys.tsx` | API keys/credentials React page with import/export and editing capabilities. |

---

# Conclusion

The OpenBB Desktop Application couples performant Rust backend handlers orchestrated by Tauri with a modern React frontend to deliver a rich, native-feeling desktop experience. Centralized installation state and process log management, combined with flexible extension selection and comprehensive credential management, provide a robust environment for managing OpenBB virtual Python environments and backend services.

Developers and users can leverage this architecture to seamlessly install, configure, and monitor the full OpenBB platform from a single desktop UI, ensuring both power and user-friendliness through clear separation of concerns and reactive design.

---

### Sources

- `desktop/src-tauri/src/main.rs:1-188`  
- `desktop/src-tauri/src/tauri_handlers/startup.rs:1-194`  
- `desktop/src/routes/installation-progress.tsx:1-232`  
- `desktop/src/components/AddExtensionSelector.tsx:1-195`  
- `desktop/src/components/BackendLogsPage.tsx`  
- `desktop/src/components/JupyterLogsPage.tsx`  
- `desktop/src/routes/api-keys.tsx:1-215`

---

# Page: Developer Workflow & Infrastructure

# Developer Workflow & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [cli/README.md](cli/README.md)
- [images/dmg_volume.icns](images/dmg_volume.icns)
- [images/openbb_dmg_background.png](images/openbb_dmg_background.png)
- [images/openbb_dmg_background@2x.png](images/openbb_dmg_background@2x.png)
- [images/openbb_folder_icon.icns](images/openbb_folder_icon.icns)
- [openbb_platform/CONTRIBUTING.md](openbb_platform/CONTRIBUTING.md)
- [openbb_platform/README.md](openbb_platform/README.md)
- [openbb_platform/core/README.md](openbb_platform/core/README.md)
- [openbb_platform/core/openbb_core/app/deprecation.py](openbb_platform/core/openbb_core/app/deprecation.py)
- [openbb_platform/core/tests/app/test_deprecation.py](openbb_platform/core/tests/app/test_deprecation.py)
- [openbb_platform/extensions/README.md](openbb_platform/extensions/README.md)
- [openbb_platform/obbject_extensions/charting/examples.md](openbb_platform/obbject_extensions/charting/examples.md)

</details>



This section outlines the essential workflows and infrastructure supporting development, testing, extension building, and continuous integration for the OpenBB Platform. It provides a high-level overview of how developers and contributors work with the codebase—from writing new features and extensions to ensuring quality and automating deployment. Detailed technical discussions for each topic are available in the linked child pages.

---

## Contributing to OpenBB Platform

The OpenBB Platform distinguishes between **Developers**, who build new features or extensions, and **Contributors**, who improve the existing platform by submitting pull requests. Developers typically create domain routers, data providers, or OBBject accessor extensions, while Contributors focus on quality assurance, tests, and maintenance.

Extensions are modular packages dynamically discovered at runtime through setuptools entry points under three categories:

- `openbb_core_extension` – routers exposing API commands and Python namespaces.
- `openbb_provider_extension` – providers implementing standardized data models via fetchers.
- `openbb_obbject_extension` – result accessors that add callable attributes or post-processing hooks to command outputs.

For local development, the `dev_install.py` utility installs all tracked packages (core, routers, providers, OBBject extensions and CLI) in editable mode with developer dependencies and optional extras (like router sets). After installation, `openbb-build` regenerates the static `openbb` Python package and reference metadata, ensuring the import surface matches installed extensions.

Pre-commit git hooks enforce consistent code quality by running linters, type checks, spell checkers, and markdown linters before commits finalize. These hooks match the checks performed in the CI pipeline and serve as a first line of defense against regressions.

For full contribution guidelines, architectural rationale, and best practices, see the [CONTRIBUTING.md](openbb_platform/CONTRIBUTING.md#introduction) document.

---

## Testing Strategy

Testing underpins platform stability and robustness. The OpenBB Platform incorporates:

- **Unit tests** to validate individual classes and functions.
- **Integration tests** that cover router command dispatch, provider fetchers, and the REST API layer.
- **Router testers** that simulate command execution flows.
- **Integration test generators** for building full-stack test scenarios programmatically.
- **HTTP cassette recording** in provider fetchers to replay recorded API responses, avoiding live external calls during CI runs.

Test coverage reports identify untested code and help maintain growth confidence. Testing also integrates tightly with Continuous Integration workflows, automatically running tests on each PR or push.

For implementation details, usage, and test categories, see the [Testing Strategy](#6.1) page.

---

## Building New Extensions (Cookiecutter)

Rapid development of new extensions is enabled by `openbb-cookiecutter` templates. These automated project scaffolds generate boilerplate for:

- Provider extensions including credential setup and fetcher class stubs.
- Router extensions defining command groups and namespaces.
- OBBject accessor extensions for result enrichment.

The generated layout conforms to OpenBB packaging and setuptools entry point standards, ensuring immediate compatibility with the runtime’s dynamic extension loader and static package builder. This accelerates development and standardizes contributions.

Step-by-step instructions, generated layouts, and guidelines for publishing extensions are available on the [Building New Extensions (Cookiecutter)](#6.2) page.

---

## Code Quality & Pre-commit

Code quality is maintained through an automated pre-commit infrastructure comprising:

- **Pre-commit hooks** that verify code standards before commits.
- **ruff** for fast Python linting and style enforcement.
- **ty** for static typing checks.
- **codespell** to catch common spelling mistakes.
- **markdownlint** ensuring documentation consistency.
- **Secrets scanning** to prevent accidental credential leaks.
- A **generated-file guard** to prohibit edits on auto-generated code sections.

This ensures that all contributions meet the project's quality bar early and continuously, preventing common pitfalls and enforcing best practices.

Details on setup, configuration, supported checks, and running pre-commit locally are in [Code Quality & Pre-commit](#6.3).

---

## CI/CD & GitHub Automation

The OpenBB Platform uses GitHub Actions to automate its continuous integration and deployment:

- Runs unit and integration test suites across supported Python versions.
- Performs static analysis: linting, type checking, and CodeQL for security scans.
- Builds desktop application artifacts and manages releases.
- Auto-generates release notes via Release Drafter.
- Enforces pull request and issue templates for consistent collaboration.
- Orchestrates complex workflows and environment management using `nox` scripts.

This automation ensures rapid feedback cycles, smooth release processes, and consistent quality across all consumption surfaces including CLI, REST API, and Desktop App.

For workflow definitions, job breakdowns, and troubleshooting, see [CI/CD & GitHub Automation](#6.4).

---

# Relationship Overview: Natural Language to Code Entities

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    N1["Developer Workflow"]
    N2["Testing Strategy"]
    N3["Extension Scaffolding"]
    N4["Code Quality Enforcement"]
    N5["CI/CD Automation"]
  end

  subgraph "Code Entity Space"
    C1["dev_install.py (dev-install workflow)"]
    C2["tests/ (unit & integration) + HTTP cassette fixtures"]
    C3["openbb-cookiecutter templates"]
    C4["pre-commit config + ruff/ty/codespell"]
    C5[".github/workflows/*.yml + noxfile.py"]
  end

  N1 --> C1
  N2 --> C2
  N3 --> C3
  N4 --> C4
  N5 --> C5
```

---

# Core Extension Discovery and Build Lifecycle

```mermaid
flowchart TD
  A["Installed Python Environment"] --> B["Setuptools Entry Points"]
  B --> C["ExtensionLoader in openbb_core/app/extension_loader.py"]
  C --> D["Runtime: Compose API client and FastAPI endpoints"]
  D --> E["openbb-build: Static package generation in openbb_core/build.py"]
  E --> F["Regenerated openbb/package/ + reference.json"]
  F --> G["`openbb` Python package ready for import"]
  G --> H["CLI / REST API server / MCP server consumption"]
```

- Extensions register themselves as `openbb_core_extension`, `openbb_provider_extension`, or `openbb_obbject_extension` via `pyproject.toml` entry points.
- The `ExtensionLoader` enumerates these at runtime to build the complete platform interface.
- The `openbb-build` console tool generates a static, typed Python package and a `reference.json` metadata file for IDE auto-completion and runtime introspection.
- The rebuilt `openbb` package powers the CLI, REST API server, MCP server, and other consumption layers.

---

# Summary

This "Developer Workflow & Infrastructure" page presents the foundational processes and tools empowering OpenBB’s ecosystem:

- Smooth contribution via clear roles, standards, and the `dev_install.py` workflow.
- Rigorous testing with unit, integration, and cassette-based provider tests.
- Rapid extension bootstrapping using cookiecutter templates.
- Enforced code quality through pre-commit and linters.
- Continuous integration and deployment workflows automated on GitHub.

For detailed technical guidance and examples, explore the following child pages:

- [Testing Strategy](#6.1)  
- [Building New Extensions (Cookiecutter)](#6.2)  
- [Code Quality & Pre-commit](#6.3)  
- [CI/CD & GitHub Automation](#6.4)  

Together, these components create a robust and developer-friendly platform framework that supports growth, extension, and reliability.

---

# References

- [openbb_platform/CONTRIBUTING.md:1-126]()
- [openbb_platform/README.md:1-181]()
- [openbb_platform/core/README.md:1-168]()
- [.gitignore:1-65]()

---

# Page: Testing Strategy

# Testing Strategy (6.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-unit-cli.yml](.github/workflows/test-unit-cli.yml)
- [openbb_platform/core/openbb_core/app/model/charts/chart.py](openbb_platform/core/openbb_core/app/model/charts/chart.py)
- [openbb_platform/core/openbb_core/app/static/utils/decorators.py](openbb_platform/core/openbb_core/app/static/utils/decorators.py)
- [openbb_platform/core/tests/app/model/charts/test_chart.py](openbb_platform/core/tests/app/model/charts/test_chart.py)
- [openbb_platform/extensions/tests/test_integration_tests_api.py](openbb_platform/extensions/tests/test_integration_tests_api.py)
- [openbb_platform/extensions/tests/test_integration_tests_python.py](openbb_platform/extensions/tests/test_integration_tests_python.py)
- [openbb_platform/extensions/tests/test_routers.py](openbb_platform/extensions/tests/test_routers.py)
- [openbb_platform/extensions/tests/utils/helpers.py](openbb_platform/extensions/tests/utils/helpers.py)
- [openbb_platform/extensions/tests/utils/integration_tests_api_generator.py](openbb_platform/extensions/tests/utils/integration_tests_api_generator.py)
- [openbb_platform/extensions/tests/utils/integration_tests_testers.py](openbb_platform/extensions/tests/utils/integration_tests_testers.py)
- [openbb_platform/extensions/tests/utils/router_testers.py](openbb_platform/extensions/tests/utils/router_testers.py)

</details>



This page details the testing strategy used within the OpenBB Open Data Platform (ODP) codebase. It clarifies the distinction between unit and integration tests, explains specialized router testing utilities, describes integration test generators, and covers HTTP cassette recording techniques employed for provider fetchers to ensure reliable and repeatable provider data fetching tests.

---

## 1. Purpose and Scope

Testing in ODP is designed to ensure confidence in functional correctness across multiple layers, including core logic, data providers, routers, and APIs. The testing framework balances:

- **Unit Tests** for isolated validation of individual components’ logic.
- **Integration Tests** to verify interoperability between components, especially between routers and providers or external HTTP interactions.
- Specialized **Router Testers** that validate router command compliance and example correctness.
- Automated **Integration Test Generators** which assist in creating comprehensive integration test coverage.
- Use of **HTTP Cassettes** that record and replay HTTP interactions for stable and fast provider fetch testing, ensuring deterministic tests without live external dependency.

With this strategy, ODP targets robustness in both core functionality and extension-based data fetchers, while validating the user-facing command layer.

---

## 2. Unit Tests vs Integration Tests

### Unit Tests
- **Definition**: Tests focusing on isolated functions or classes with dependencies mocked or stubbed.
- **Scope**: Verify single units of code with no external dependencies.
- **Example**: Testing the behavior of the `Exchange` class that normalizes and validates exchange identifiers without calling external services.

### Integration Tests
- **Definition**: Tests that validate the interaction of multiple components, especially runtime routing and provider data fetching.
- **Scope**: Typically involve invoking router commands that use providers to fetch data, verifying the end-to-end flow.
- **Example**: Running a router command that triggers a provider fetch, parses data, and returns a result, asserting the functionality works as intended in combination.

Integration tests are defined for both:
- **Python interface** (direct function calls).
- **API interface** (HTTP requests mimicking REST API calls).

Both types use automation helpers to verify coverage and parameter correctness.

---

## 3. Router Testing Utilities

Routers expose commands as part of the OpenBB platform domain extensions. Ensuring their quality involves several checks:

### Key Functions and Classes

- **`collect_routers(target_dir: str) -> list[str]`**  
  Scans a target directory (e.g., `extensions`) to collect all router module paths by searching for files named `*_router.py`. This enables automated runtime discovery of all routers to test.  
  [openbb_platform/extensions/tests/utils/helpers.py:121-142]()

- **`import_routers(routers: list) -> list`**  
  Dynamically imports the collected router modules by module path string names and returns list of imported modules.  
  [openbb_platform/extensions/tests/utils/helpers.py:145-153]()

- **`collect_router_functions(loaded_routers: list) -> dict`**  
  For each imported router module, extracts all functions (skipping those named exactly `'router'`) and groups them by module name as a dictionary of command functions.  
  [openbb_platform/extensions/tests/utils/helpers.py:155-166]()

- **`find_decorator(file_path: str, function_name: str) -> str`**  
  Parses the source code of a router file to locate the full multiline string of the `@router.command` decorator for a given function. This decorator encodes metadata like expected models and example parameters.  
  [openbb_platform/extensions/tests/utils/router_testers.py:159]()

### Validation Checks

- **Check router function models exist in provider interface map**  
  `check_router_function_models()` iterates through all router commands and verifies that the data models referenced by router command definitions exist within the provider interface's registry map. Missing models indicate mismatches between router declarations and actual provider capabilities.  
  [openbb_platform/extensions/tests/utils/router_testers.py:22-31]()

- **Check function signatures**  
  `check_router_model_functions_signature()` examines the router command functions to ensure their signatures contain expected mandatory arguments: `cc`, `provider_choices`, `standard_params`, `extra_params`. Additionally, it verifies the return type annotation is `OBBject` as required for standardized results.  
  [openbb_platform/extensions/tests/utils/router_testers.py:34-71]()

- **Check router command examples**  
  `check_router_command_examples()` analyzes the `examples` field provided in router command decorators. It validates:  
  - That each command has one or more examples defined.  
  - That the examples include all required parameters.  
  - That all example parameters are valid fields supported by the command's data model.  
  Failures indicate missing or malformed usage metadata that would impair client library generation or API documentation.  
  [openbb_platform/extensions/tests/utils/router_testers.py:73-159]()

These utilities are employed in `test_routers.py` to form Pytest assertions:

```python
def test_router_function_models() -> None:
    missing_models = check_router_function_models()
    assert not missing_models, "\n".join(missing_models)

def test_router_model_functions_signature() -> None:
    missing_args = check_router_model_functions_signature()
    assert not missing_args, "\n".join(missing_args)

def test_router_examples_rules() -> None:
    invalid_examples = check_router_command_examples()
    assert not invalid_examples, "\n".join(sorted(invalid_examples))
```

These tests execute automatically in CI to ensure domain router compliance.  
[openbb_platform/extensions/tests/test_routers.py:3-31]()

---

## 4. Integration Test Generators and Testers

Integration tests validate the end-to-end functionality of routing commands when combined with providers and external data fetching.

### Integration Test Loading

- **`get_integration_tests(test_type: Literal["api", "python"], filter_charting_ext: bool | None=True) -> list[Any]`**  
  Dynamically loads all integration test modules under extensions, filtering based on test type (`_api.py` or `_python.py` suffix) and optionally excluding charting extension tests. This supports unified discovery of applicable tests.  
  [openbb_platform/extensions/tests/utils/integration_tests_testers.py:18-47]()

- **`get_module_functions(module_list: list[Any]) -> dict[str, Any]`**  
  Given a list of imported modules, extracts all function objects and puts them in a dictionary keyed by function name, enabling run-time introspection of available test cases.  
  [openbb_platform/extensions/tests/utils/integration_tests_testers.py:50-57]()

### Coverage and Correctness Checks

The integration testing suite validates:

- Missing tests: All commands have corresponding integration tests.
- Missing providers: Tests cover all provider variations a command supports.
- Missing parameters: Required parameters are tested.
- Wrong parameters: No unsupported parameters are passed to commands.
- Outdated tests: Tests reflect current command parameter sets.

These checks help maintain thorough coverage and correctness of integration test implementations.

The Python and API integration tests are implemented in parallel test files `test_integration_tests_python.py` and `test_integration_tests_api.py` respectively. They use shared helper functions to load, examine, and validate the test suites:

```python
def run_test(test_type: Literal["api", "python"], check_function) -> None:
    integration_tests = get_integration_tests(test_type=test_type)
    functions = get_module_functions(integration_tests)
    missing_items = check_function(functions)
    assert not missing_items, "\n".join(missing_items)
```

This architecture enables modular verification of integration test completeness and correctness.  
[openbb_platform/extensions/tests/utils/integration_tests_testers.py:1-95]()  
[openbb_platform/extensions/tests/test_integration_tests_python.py:1-77]()  
[openbb_platform/extensions/tests/test_integration_tests_api.py:1-77]()

---

## 5. HTTP Cassette Recording for Provider Fetchers

Integration tests that use providers to fetch external data employ **HTTP cassette recording** techniques:

- The first test run records HTTP requests/responses from the external API into "cassettes" (serialized files).
- Subsequent test runs replay these recorded requests to avoid live HTTP calls.
- This ensures stable, repeatable, and fast test executions independent of network or API availability.
- It also prevents tests from hitting rate limits or causing side effects on external services.

While explicit cassette implementation code is not shown here, the technique applies primarily around provider fetchers and is integrated into the test frameworks, wrapping HTTP interactions during integration tests.

---

## 6. Data Flow in Testing

### Router Command Execution Flow

```mermaid
sequenceDiagram
    participant TestRunner as "Integration Test Runner"
    participant Router as "Router Command Function"
    participant ProviderInt as "Provider Interface"
    participant Fetcher as "Provider Fetcher"
    participant HttpCassette as "HTTP Cassette Recorder"
    participant ExternalAPI as "External API"

    TestRunner->>Router: invokes command with parameters
    Router->>ProviderInt: looks up provider fetcher
    ProviderInt->>Fetcher: calls fetcher to get data
    Fetcher-->>HttpCassette: checks for existing recorded HTTP request
    alt Cassette present
        HttpCassette-->>Fetcher: replay recorded response
    else No cassette
        Fetcher->>ExternalAPI: performs live HTTP request
        ExternalAPI-->>Fetcher: returns live data
        Fetcher->>HttpCassette: records response
    end
    Fetcher-->>ProviderInt: returns fetched data
    ProviderInt-->>Router: delivers data for response
    Router-->>TestRunner: returns final result object
```

This flow ensures all external HTTP calls during provider fetches in tests are captured or replayed via cassettes, making integration tests deterministic.

---

## 7. Diagrams

### 7.1 Testing Layer Overview: Natural Language to Code Entities

```mermaid
flowchart TD
    NL[/"Natural Language Space"\n"Concepts: Unit Test, Integration Test, Router, Provider, HTTP Cassette"/]
    CODE[/"Code Entity Space"\n"Key Classes/Functions"/]

    NL --> UNIT_TESTS[/"Unit Tests"\n"Test isolated functions/classes; no external calls"/]
    NL --> INTEGRATION_TESTS[/"Integration Tests"\n"Test router commands + provider fetchers"/]
    NL --> ROUTER_TESTERS[/"Router Testers"\n"check_router_function_models(), check_router_command_examples()"/]
    NL --> INTEGRATION_GEN[/"Integration Test Generators"\n"get_integration_tests(), check_missing_integration_test_providers()"/]
    NL --> HTTP_CASSETTES[/"HTTP Cassette Recording"\n"Wrap HTTP calls in provider fetchers"/]

    UNIT_TESTS --> ExchangeTest["test_exchange_utils.py\nTestExchange"]
    INTEGRATION_TESTS --> IntTestsAPI["test_integration_tests_api.py"]
    INTEGRATION_TESTS --> IntTestsPython["test_integration_tests_python.py"]
    ROUTER_TESTERS --> RouterTest["test_routers.py\nUses router_testers.py helpers"]
    INTEGRATION_GEN --> IntTestsHelpers["integration_tests_testers.py"]
    HTTP_CASSETTES --> ProviderFetchers["Provider fetchers"]

    CODE --> ExchangeClass[/"Exchange(str)"\n"openbb_core/provider/utils/exchange_utils.py"/]
    CODE --> RouterFuncs[/"Router commands"\n"extensions/*_router.py"/]
    CODE --> ProviderInterface["ProviderInterface()"]
```

Sources:  
- [openbb_platform/extensions/tests/test_routers.py:1-31]()  
- [openbb_platform/extensions/tests/utils/router_testers.py:1-159]()  
- [openbb_platform/extensions/tests/utils/integration_tests_testers.py:1-95]()  
- [openbb_platform/extensions/tests/test_integration_tests_api.py:1-77]()  
- [openbb_platform/extensions/tests/test_integration_tests_python.py:1-77]()  
- [openbb_platform/core/tests/provider/utils/test_exchange_utils.py:1-74]()  
- [openbb_platform/core/openbb_core/provider/utils/exchange_utils.py:1-205]()  

---

### 7.2 Router-to-Provider Integration Test Flow

```mermaid
sequenceDiagram
    participant TestRunner as "Integration Test Runner"
    participant RouterCmd as "Router Command"
    participant ProvInterface as "Provider Interface"
    participant ProvFetcher as "Provider Fetcher"
    participant CassetteRec as "HTTP Cassette Recorder"
    participant ExternalSrv as "External API"

    TestRunner->>RouterCmd: Invoke command function with params
    RouterCmd->>ProvInterface: Lookup provider fetcher
    ProvInterface->>ProvFetcher: Call fetcher to retrieve data
    ProvFetcher-->>CassetteRec: Check for recorded HTTP requests
    alt Cassette exists
        CassetteRec-->>ProvFetcher: Replay saved response
    else No cassette
        ProvFetcher->>ExternalSrv: Perform live HTTP request
        ExternalSrv-->>ProvFetcher: Return live data
        ProvFetcher->>CassetteRec: Save HTTP response
    end
    ProvFetcher-->>ProvInterface: Return data
    ProvInterface-->>RouterCmd: Deliver data to router
    RouterCmd-->>TestRunner: Return final result
```

Sources:  
- [openbb_platform/extensions/tests/utils/integration_tests_testers.py:1-95]() (concept inferred)  
- HTTP cassette concept from provider testing overview

---

## 8. Summary Table

| Testing Area                          | Description                                              | Key Files / Functions                                                            |
|-------------------------------------|----------------------------------------------------------|---------------------------------------------------------------------------------|
| Unit Tests                          | Isolated code validation without external calls          | `test_exchange_utils.py` (TestExchange)                                        |
| Integration Tests (Python & API)    | End-to-end tests of router commands and providers        | `test_integration_tests_python.py`, `test_integration_tests_api.py`, `integration_tests_testers.py` |
| Router Testers                      | Validate router function models, signatures, and examples| `test_routers.py` + helpers in `router_testers.py`                             |
| Integration Test Generators          | Discover and verify integration test completeness         | `integration_tests_testers.py`                                                  |
| HTTP Cassette Recording (provider)  | Record/replay HTTP calls for deterministic provider tests | Provider fetchers instrumentation (conceptual)                                 |

---

# Conclusion

The OpenBB testing strategy integrates classical testing patterns with domain-specific router and provider validations. It uses automated discovery and verification of integration tests, detailed router command compliance checks, and HTTP cassette recording to assure deterministic, fast, and reliable integration testing. This combination supports robust development of extensions and core functionality in the OpenBB ecosystem.

---

# References

- Router testing helpers and asserts: [openbb_platform/extensions/tests/utils/router_testers.py:1-159](), [openbb_platform/extensions/tests/test_routers.py:1-31]()
- Integration test discovery and validation: [openbb_platform/extensions/tests/utils/integration_tests_testers.py:1-95](), [openbb_platform/extensions/tests/test_integration_tests_python.py:1-77](), [openbb_platform/extensions/tests/test_integration_tests_api.py:1-77]()
- Unit test example for Exchange utility: [openbb_platform/core/openbb_core/provider/utils/exchange_utils.py:1-205](), [openbb_platform/core/tests/provider/utils/test_exchange_utils.py:1-74]()
- HTTP cassette recording: conceptual summary from integration test description and provider fetch flow

---

# Page: Building New Extensions (Cookiecutter)

# Building New Extensions (Cookiecutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookiecutter/openbb_cookiecutter/cli.py](cookiecutter/openbb_cookiecutter/cli.py)
- [cookiecutter/openbb_cookiecutter/template/cookiecutter.json](cookiecutter/openbb_cookiecutter/template/cookiecutter.json)
- [cookiecutter/openbb_cookiecutter/template/hooks/post_gen_project.py](cookiecutter/openbb_cookiecutter/template/hooks/post_gen_project.py)
- [cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/README.md](cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/README.md)
- [cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/pyproject.toml](cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/pyproject.toml)
- [cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/obbject/{{cookiecutter.obbject_name}}/__init__.py](cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/obbject/{{cookiecutter.obbject_name}}/__init__.py)
- [cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/routers/{{cookiecutter.router_name}}.py](cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/routers/{{cookiecutter.router_name}}.py)
- [cookiecutter/pyproject.toml](cookiecutter/pyproject.toml)
- [openbb_platform/core/openbb_core/app/extension_loader.py](openbb_platform/core/openbb_core/app/extension_loader.py)
- [openbb_platform/core/openbb_core/app/model/abstract/tagged.py](openbb_platform/core/openbb_core/app/model/abstract/tagged.py)
- [openbb_platform/core/openbb_core/app/model/defaults.py](openbb_platform/core/openbb_core/app/model/defaults.py)
- [openbb_platform/core/openbb_core/app/model/extension.py](openbb_platform/core/openbb_core/app/model/extension.py)
- [openbb_platform/core/openbb_core/app/static/container.py](openbb_platform/core/openbb_core/app/static/container.py)
- [openbb_platform/core/openbb_core/env.py](openbb_platform/core/openbb_core/env.py)
- [openbb_platform/core/tests/app/model/test_extension.py](openbb_platform/core/tests/app/model/test_extension.py)
- [openbb_platform/core/tests/app/static/test_container.py](openbb_platform/core/tests/app/static/test_container.py)

</details>



This section explains how to create new extensions for the OpenBB platform using the `openbb-cookiecutter` templating system. The cookiecutter project scaffolds extension packages implementing components such as routers, providers, and obbject extensions conforming to OpenBB’s architecture. It guides you through the implementation details, generated project layout, and key code entities.

---

## Purpose and Scope

OpenBB extensions add new capabilities to the Open Data Platform (ODP) by extending domains like new data providers, REST API routers, charting integrations, and data model extensions (obbjects). Instead of manually creating boilerplate, the `openbb-cookiecutter` system templates extensions based on your preferences for extension types and naming conventions. This wiki covers:

- The extension types supported by the template.
- How the project layout corresponds to extension components.
- Key classes and functions generated in each extension type.
- Post-generation cleanup and validation.
- Typical data flow from API request to command output.
- How to activate and test extensions.

---

## Supported Extension Types

Within a single generated extension package, the cookiecutter template supports one or more of these extension types:

- **Router** — The REST API domain exposing new commands under `obb.router_name`.
- **Provider** — Integration of new data sources or fetchers exposing financial data.
- **OBBject** — Data model extensions (accessors) on command results (`OBBject`).
- **On Command Output** — Plugins that trigger upon command output for customized behaviors.
- **Charting** — Chart definitions and views that integrate with `openbb-charting` for router commands.

You can generate an extension with any combination of these (including all) by specifying a comma-separated list of types under `extension_types`.

---

## Command-Line Interface for Extension Generation

The cookiecutter template is invoked via the CLI command `openbb-cookiecutter`, which prompts interactively for your project metadata and desired extension types. It defines a CLI in [`cookiecutter/openbb_cookiecutter/cli.py:3-196`]():

Key features:

- Validates input to ensure only allowed extension types are chosen.
- Defaults names for project tag, package, router, provider, and obbject.
- Supports no-input mode with default settings or preset extension types via CLI flags.
- Allows extra-context variables for advanced templating.

### Sample CLI Context Prompt Flow

```
full_name            : Hello World
email                : hello@world.com
project_name         : OpenBB Python Extension Template
project_tag          : extension-template
package_name         : extension_template
extension_types      : router,provider,obbject,on_command_output,charting
provider_name        : template
router_name          : template
obbject_name         : template_ext
```

Sources: [`cookiecutter/openbb_cookiecutter/cli.py:3-196`]()

---

## Generated Project Layout

The scaffolding produces a directory and file structure under your chosen root folder named by `package_name`. The main directories and files are:

```plaintext
{{package_name}}/
├── pyproject.toml                     # Package and build metadata with entry points
├── README.md                         # Basic usage and development instructions
├── routers/
│   ├── {{router_name}}.py             # Router commands definitions
│   ├── {{router_name}}_views.py       # (Optional) charting views for router commands
├── providers/
│   └── {{provider_name}}/
│       ├── __init__.py
│       └── (provider implementation files)
├── obbject/
│   └── {{obbject_name}}/
│       ├── __init__.py                # OBBject accessors and extensions
│       └── on_command_output.py       # (Optional) on_command_output plugin
tests/
├── test_router.py
├── test_provider.py
├── test_obbject.py
└── test_on_command_output.py
```

Only files corresponding to the selected extension types are retained; others are pruned by the post-generation script.

### `pyproject.toml`

This manifest configures metadata, dependency declarations, and crucially, entry points that register your extension components:

- `[project.entry-points."openbb_core_extension"]` — Router extension entry point exposing a `Router` instance.
- `[project.entry-points."openbb_provider_extension"]` — Provider extension entry point exposing a `Provider` instance.
- `[project.entry-points."openbb_obbject_extension"]` — OBBject extensions and on_command_output plugins via `Extension` instances or callables.
- `[project.entry-points."openbb_charting_extension"]` — Charting extension entry points linked to router views.

This file also includes optional installation of charting dependencies if the charting extension is selected.

Sources:  
- [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/pyproject.toml:1-103`]()  
- [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/README.md:1-65`]()  
- [`cookiecutter/openbb_cookiecutter/hooks/post_gen_project.py:1-116`]()  

---

## Key Generated Files & Components

### Router (`routers/{{router_name}}.py`)

This module defines asynchronous commands exposed under `obb.{{router_name}}`, organized using OpenBB's `Router` class:

- Declares a `Router` instance with a `prefix` and route description.
- Commands decorated with `@router.command()` for HTTP methods (GET, POST, etc.) and parameter schemas.
- Example commands demonstrate calls like asynchronous HTTP requests and return an `OBBject` wrapping the results.
- Supports injection of `CommandContext`, `ProviderChoices`, and parameter sets to facilitate integration with providers.

Example snippet:

```python
router = Router(prefix="", description="{{ cookiecutter.project_name }} commands.")

@router.command(methods=["GET"])
async def get_example(symbol: str = "AAPL") -> OBBject[dict]:
    response = await amake_request(f"https://example.com?symbol={symbol}")
    return OBBject(results=response["details"])
```

Sources: [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/routers/{{cookiecutter.router_name}}.py:1-94`]()  

---

### Provider (`providers/{{provider_name}}/`)

This directory contains the implementation of a provider extension conforming to OpenBB's provider interface:

- Defines a provider class implementing fetches, query parameters, and models.
- Registered by the `openbb_provider_extension` entry point under the `provider_name`.
- Provides a standard interface for queries that the router commands can invoke.

The specific provider source files beyond the template initialization are left for developer implementation.

Sources: Implied from `pyproject.toml` entry points and project layout.

---

### OBBject Extension (`obbject/{{obbject_name}}/__init__.py`)

This module defines OBBject extensions that add methods and accessors on command result objects (`OBBject`):

- Declares `Extension` instances (`ext` and optionally `class_ext`) that house accessors.
- Simple function-style accessors decorated by `@ext.obbject_accessor` expose functions on OBBject results.
- Class-based accessors under `class_ext` provide namespaced methods accessed as `obbject.<extension_name>`.
- Example includes a `to_string` accessor serializing results to JSON and a class with a `hello_world` method referencing the provider.

Example:

```python
ext = Extension(
    name="to_string",
    description="Serialize the results of an OBBject to a JSON string.",
)

@ext.obbject_accessor
def to_string(obbject: OBBject) -> str:
    return obbject.model_dump_json(exclude_none=True, exclude_unset=True, include={"results"})

class_ext = Extension(
    name="{{ cookiecutter.obbject_name }}",
    description="A namespace of methods on every OBBject.",
)

@class_ext.obbject_accessor
class OBBjectExtension:
    def __init__(self, obbject: OBBject):
        self._obbject = obbject

    def hello_world(self) -> str:
        return f"Hello from the OBBject returned by {self._obbject.provider}!"
```

Sources: [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/obbject/{{cookiecutter.obbject_name}}/__init__.py:1-63`]()  

---

### On Command Output Plugin (`obbject/{{obbject_name}}/on_command_output.py`)

An optional plugin executed asynchronously on matching command outputs, allowing for reactive behavior:

- Registered as a non-blocking plugin extension.
- Runs post-command, reacting to or modifying command results.
- Useful for side effects such as logging, caching, or notifications.
  
Included only if `on_command_output` is selected in the extension types.

Sources: Implied from project layout and entry points configuration.

---

### Charting Views (`routers/{{router_name}}_views.py`)

Optional router-specific charting views integrating with `openbb-charting`. These define chart handlers or view sets corresponding to router commands:

- Loaded dynamically if charting is enabled.
- Provide Plotly or other visualization configurations.
- Registered under `openbb_charting_extension` entry points with the router name.
  
Sources: Implied from project layout and `pyproject.toml`.

---

## Post-Generation Cleanup and Validation

After generating the new extension project, a post-generation script [`hooks/post_gen_project.py:1-116`]() performs cleanups and validation:

- Confirms that package, provider, router, and obbject names are valid Python identifiers.
- Removes files/directories for extension types *not* selected (e.g., delete provider folder if no provider).
- Removes local artifacts such as Python cache files and macOS `.DS_Store`.
- Optionally formats code with `ruff` if available.
- Prints summaries and ensures a clean project ready for initial commits and development.

---

## Data Flow and Lifecycle of an Extension

The typical data flow in an OpenBB extension comprising router, provider, and obbject is:

```mermaid
flowchart TD
    UI["User/API Request"]
    RouterCmd["Router Command\n(obb.{{cookiecutter.router_name}})"]
    QueryExec["Query Execution\n(Query & Provider)"]
    Provider["Provider Implementation\n({{cookiecutter.provider_name}}_provider)"]
    OBBjectRes["OBBject Result\n(wrapped data)"]
    OBBjectExt["OBBject Accessors\n(extensions e.g., to_string, {{cookiecutter.obbject_name}})"]

    UI --> RouterCmd
    RouterCmd --> QueryExec
    QueryExec --> Provider
    Provider --> OBBjectRes
    OBBjectRes --> OBBjectExt
```

- The user or API client invokes a router command.
- The router constructs a `Query` object and executes it.
- The query delegates to a registered provider instance for data retrieval.
- The provider returns raw data which is wrapped in an `OBBject`.
- Extensions defined on the OBBject provide additional accessors or methods callable by the user.

Sources:  
- [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/routers/{{cookiecutter.router_name}}.py:30-93`]()  
- [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/obbject/{{cookiecutter.obbject_name}}/__init__.py:9-62`]()  

---

## Namespaces in Code and Nomenclature

This diagram maps user-facing names to concrete code components within the generated extension:

```mermaid
graph TD
    subgraph Natural_Language_Space
        ExtName["Extension Name\n('{{cookiecutter.project_name}}')"]
        RTName["Router Name\n('{{cookiecutter.router_name}}')"]
        PVName["Provider Name\n('{{cookiecutter.provider_name}}')"]
        OBName["OBBject Name\n('{{cookiecutter.obbject_name}}')"]
    end

    subgraph Code_Entity_Space
        PKG["Python Package\n('{{cookiecutter.package_name}}')"]
        PyProj["pyproject.toml\n(entry points & project metadata)"]
        RouterMod["routers/{{cookiecutter.router_name}}.py\nRouter commands"]
        ProviderMod["providers/{{cookiecutter.provider_name}}/\nProvider implementation"]
        OBBjectMod["obbject/{{cookiecutter.obbject_name}}/__init__.py\nOBBject extensions"]
        PostGen["hooks/post_gen_project.py\nvalidation & cleanup"]

        ExtName --> PKG
        RTName --> RouterMod
        PVName --> ProviderMod
        OBName --> OBBjectMod
        PKG --> PyProj
        PKG --> PostGen
    end
```

This clarifies how your project and extension conceptual names connect to the source code artifacts and build infrastructure.

Sources:  
- [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/pyproject.toml:1-103`]()  
- [`cookiecutter/openbb_cookiecutter/hooks/post_gen_project.py:1-116`]()  

---

## Development and Testing Workflow

After generating the extension:

1. Create a Python virtual environment (recommended: using [uv](https://docs.astral.sh/uv/)).
2. Run `uv sync` to install your extension package and its development dependencies in editable mode.
3. Build the `openbb` package overlay to register your extension commands under `obb` via:
   ```bash
   uv run openbb-build
   ```
4. Run static analyzers and formatters:
   ```bash
   uv run ruff format --check .
   uv run ruff check .
   uv run ty check {{ cookiecutter.package_name }}
   ```
5. Execute tests scaffolded under `tests/` using:
   ```bash
   uv run pytest
   ```
6. Serve the API exposing your router with:
   ```bash
   uv run openbb-api
   ```
7. If using on-command-output extensions, enable them by:
   ```bash
   export OPENBB_ALLOW_ON_COMMAND_OUTPUT=true
   ```

This cycle allows iterative development, linting, testing, building, and deployment within the OpenBB ecosystem.

Sources: [`cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/README.md:30-64`]()  

---

# Summary

The `openbb-cookiecutter` tool streamlines creating OpenBB platform extensions by generating:

- The package skeleton aligned with OpenBB extension architecture.
- Router commands exposing API endpoints.
- Provider packages implementing new data integrations.
- OBBject extensions adding accessors to command results.
- Optionally, on_command_output plugins and charting views.
- Configuration files with entry points for automatic discovery.

The post-generation cleanup validates names and prunes unneeded files. Developers then install, build, test, and serve extensions seamlessly within the OpenBB ecosystem.

---

**Sources:**

- `cookiecutter/openbb_cookiecutter/cli.py:3-196`  
- `cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/pyproject.toml:1-103`  
- `cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/README.md:1-65`  
- `cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/routers/{{cookiecutter.router_name}}.py:1-94`  
- `cookiecutter/openbb_cookiecutter/template/{{cookiecutter.project_tag}}/{{cookiecutter.package_name}}/obbject/{{cookiecutter.obbject_name}}/__init__.py:1-63`  
- `cookiecutter/openbb_cookiecutter/hooks/post_gen_project.py:1-116`

---

# Page: Code Quality & Pre-commit

# Code Quality & Pre-commit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespell.skip](.codespell.skip)
- [.gitignore](.gitignore)
- [.markdownlintrc](.markdownlintrc)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [openbb_platform/core/openbb_core/provider/standard_models/management_discussion_analysis.py](openbb_platform/core/openbb_core/provider/standard_models/management_discussion_analysis.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/assets/default_apps.json](openbb_platform/extensions/platform_api/openbb_platform_api/assets/default_apps.json)
- [openbb_platform/providers/sec/openbb_sec/models/management_discussion_analysis.py](openbb_platform/providers/sec/openbb_sec/models/management_discussion_analysis.py)
- [openbb_platform/providers/sec/openbb_sec/utils/html2markdown.py](openbb_platform/providers/sec/openbb_sec/utils/html2markdown.py)

</details>



This section (6.3) documents the code quality standards and pre-commit infrastructure enforced within the OpenBB Open Data Platform (ODP) codebase. It details the configuration and orchestration of pre-commit hooks, static analyzers, linters, spell checking, secrets scanning, and guards against committing generated files. These mechanisms help maintain high code quality, consistency, readability, and security across the repository.

---

## Purpose and Scope

- **Goal**: Enforce automated checks on code changes before commits to catch errors early, prevent technical debt, and ensure adherence to style guidelines.
- **Scope**: Pre-commit hooks applied to core source directories (`openbb_platform/` and `cli/`) involving:
  - Syntax and formatting checks (YAML, JSON, trailing whitespace, EOF fixes)
  - Static code analysis (via `ruff` and `ty` tools)
  - Spelling correction (`codespell`)
  - Markdown linting (`markdownlint`)
  - Secrets detection (`detect-secrets`)
  - Prevention of accidental commits of generated files in the static package directory.

---

## Pre-commit Hooks Overview

The repository uses **[pre-commit](https://pre-commit.com/)** to orchestrate various hooks configured in `.pre-commit-config.yaml`. This YAML file defines repositories, hook IDs, hook arguments, inclusion/exclusion patterns, and execution order.

### Key hooks and responsibilities:

| Hook ID               | Purpose                                                                          | Scope / Target Files                                   | Notes                              |
|-----------------------|----------------------------------------------------------------------------------|-------------------------------------------------------|-----------------------------------|
| `check-yaml`          | Validate YAML syntax                                                             | All except `construct.yaml`                            | Built-in pre-commit hooks          |
| `check-json`           | Validate JSON syntax                                                             | All JSON files                                        | Built-in pre-commit hooks          |
| `end-of-file-fixer`   | Ensure files end with a newline                                                  | All except CSS, Markdown, plain text, SVG             | Built-in pre-commit hooks          |
| `trailing-whitespace` | Remove trailing whitespace                                                       | All except HTML, Markdown, plain text                  | Built-in pre-commit hooks          |
| `check-merge-conflict`| Detect unresolved merge conflicts                                                | All files                                             | Built-in pre-commit hooks          |
| `detect-private-key`  | Detect private cryptographic keys in files                                      | All files                                             | Built-in pre-commit hooks          |
| `ruff-format`         | Format Python files using `ruff`                                                | Python/pyi files in `openbb_platform/` and `cli/`     | Local hook, excludes some test and generated dirs |
| `ruff-check`          | Lint Python files statically with `ruff`                                       | Same as `ruff-format`                                 | Local hook                         |
| `ty`                  | Run `ty` static type checking per package                                      | Python/pyi files in `openbb_platform/` and `cli/`     | Runs custom shell script `.github/scripts/ty_per_package.sh` |
| `codespell`           | Catch common misspellings                                                       | All text files                                        | Configured with ignore and skip words via `.codespell` files |
| `check-generated-files`| Checks that no generated files other than `__init__.py` exist in static package dir | Runs always before commit                              | Local bash hook in repo            |
| `markdownlint`        | Lint Markdown files                                                             | Markdown files in root, changelogs, `openbb_platform/` | Excludes certain Markdown files    |
| `nbstripout`          | Strip output from Jupyter notebooks during commits                              | Notebook files                                        | Includes version control clean-up  |
| `detect-secrets`      | Scan for accidental secrets in source                                          | Most files, excludes certain paths                    | Uses `.secrets.baseline` for baseline |

### File Inclusion and Exclusion

- Python checks (`ruff`, `ty`) include only `openbb_platform/` and `cli/` directories but exclude tests and some generated package subdirectories.
- Markdown linting covers docs and most Markdown files, excluding some special purpose documents.
- Generated file guard restricts new non-`__init__.py` files inside `openbb_platform/core/openbb/package/`.
- `detect-secrets` excludes cassette and record directories as well as package lock files.

The configuration details can be found in `.pre-commit-config.yaml` [`.pre-commit-config.yaml:1-78`](.pre-commit-config.yaml:1-78).

---

## Ruff Static Analysis Configuration

`ruff` is configured with a `ruff.toml` config file in the repository root (not shown in full here, but referenced). Key configuration details:

- **Line length:** 88 characters (matches black and general Python standards).
- **Target Python version:** 3.10.
- **Fix mode enabled:** `fix = true` automatically applies safe fixes.
- **Excluded paths:** 
  - The auto-generated static package directory `openbb_platform/core/openbb/package/`
  - `cookiecutter/` templates directory.
- **Selected lint categories:** 
  Focus on readability, style errors (D), errors (E), warnings (W), complexity (C), safety (S), undefined names (F), import (I), pluggable logic rules (PLC, PLE, PLR, PLW).
- **Ignored rules:** Includes some style docstring warnings for preferred style and some import placement rules.
- **File-specific ignores:**
  - Tests ignore security warning S101.
  - `__init__.py` files ignore unused imports (F401).
  - Integration tests and website directory have some relaxed rules.
- **Pylint limits** set for function complexity (max args, branches, returns, statements).
- **Docstring style:** Numpy style enforced via pydocstyle setting.
- **Import aliases:** Defined for common packages like matplotlib.pyplot (`plt`), numpy (`np`), pandas (`pd`), seaborn (`sns`), and openbb (`obb`).

This robust setup ensures code adheres tightly to Python standards without excessive rigidity on docstring formatting or special file cases.

Sources: [.pre-commit-config.yaml:14-54]()

---

## Ty - Custom Type Checking Hook

The `ty` hook is a custom shell script-based static type checker for Python and stub files placed per package root. It is invoked as:

```bash
.github/scripts/ty_per_package.sh
```

and runs on `.py` and `.pyi` files under `openbb_platform/` and `cli/`, excluding tests and generated package code.

This tool enhances static typing validation complementing `ruff` by focusing on type consistency and correctness per package.

Sources: [.pre-commit-config.yaml:30-36]()

---

## Codespell - Spelling Correction

`codespell` checks textual files across the repo for common spelling errors, using configuration files:

- `.codespell.ignore` to list ignored words.
- `.codespell.skip` to list files/words to skip.

The command is wrapped in a bash script provided inline within `.pre-commit-config.yaml` entries:

```bash
codespell --ignore-words=.codespell.ignore \
          --skip="$(tr "\n" "," < .codespell.skip | sed "s/,$//")" \
          --quiet-level=2 "${@/#/./}"
```

The hook is triggered on `text` type files.

Sources: [.pre-commit-config.yaml:37-41]()

---

## Markdownlint Configuration

Markdown linting is set up using the `markdownlint-cli` tool with configuration in `.markdownlintrc`. Key options:

- Line length relaxed to 380 characters (with exceptions for code blocks and tables).
- Certain rules related to header styles, blank lines, and raw HTML disabled to fit repo-specific style.
- Linting applied to markdown files in root, changelogs, and most of `openbb_platform/` excluding a few known exceptions.

Sources: [.pre-commit-config.yaml:55-61](), [.markdownlintrc:1-12]()

---

## Secrets Scanning

Using `detect-secrets` Git pre-commit integration, the repo scans staged files for accidental inclusion of sensitive data such as private keys, tokens, passwords.

- Runs baseline check against `.secrets.baseline`.
- Excludes cassette and record directories (`cassettes/.*|record/.*`) where confidential test data may be staged.
- The hook skips `package.lock.json` files.

This protects the project from committing secrets accidentally into version control.

Sources: [.pre-commit-config.yaml:66-77]()

---

## Generated File Guard

The repo has a custom pre-commit check named `check-generated-files` which runs a shell snippet that forbids new non-`__init__.py` files inside the static generated package directory:

```bash
if git ls-files | grep "^openbb_platform/core/openbb/package/" | grep -v "^openbb_platform/core/openbb/package/__init__\.py$"; then
  echo "Error: Attempting to commit generated files in package directory. Only __init__.py should exist."
  exit 1
fi
```

This prevents developers from committing files generated automatically in the static `package` directory except for the `__init__.py` file. It safeguards the integrity of generated code, ensuring it is not manually altered or corrupted.

Sources: [.pre-commit-config.yaml:42-54]()

---

## Data Flow of Pre-commit Validation

The following diagram illustrates the sequence and interaction of the pre-commit hooks and their target files within the core repo directories:

```mermaid
flowchart TB
  A[Git Commit] --> B{Run pre-commit hooks}
  B --> C[Check YAML & JSON Syntax]
  B --> D[Fix whitespace & EOF]
  B --> E[Ruff format & check (Python)]
  B --> F[Ty type checking (Python)]
  B --> G[Codespell spell check (text)]
  B --> H[Markdownlint (Markdown files)]
  B --> I[Detect Secrets]
  B --> J[Check generated files guard]

  subgraph SourceCode
    S1("openbb_platform/")
    S2("cli/")
    S3("markdown docs")
    S4("text files")
    S5("package directory: openbb_platform/core/openbb/package/")
  end

  C -->|YAML/JSON files| S1
  C -->|YAML/JSON files| S2
  D -->|Whitespace/EOF fix| S1
  D -->|Whitespace/EOF fix| S2
  E -->|Python files except tests & package| S1
  E -->|Python files except tests & package| S2
  F -->|Python files & typings except tests| S1
  F -->|Python files & typings except tests| S2
  G -->|Text files| S4
  H -->|Markdown files (with exclusions)| S3
  I -->|All except excluded| S1
  I -->|All except excluded| S2
  J -->|Files in package folder checked| S5
```

Sources: [.pre-commit-config.yaml:1-77]()

---

## Key Classes and Scripts Related to Pre-commit

- `.pre-commit-config.yaml`: Primary configuration file defining hooks, tools, scopes, scripts, and options.
- `ruff.toml`: Configures `ruff` static analyzer including linters, ignores, and complexity limits.
- `.markdownlintrc`: Controls markdown linting rules and exceptions.
- `.github/scripts/ty_per_package.sh`: Custom shell script to run `ty` type checker per package root. Acts as a wrapper to invoke `ty` properly within the layered repo structure.
- `codespell` parameters controlled via `.codespell.ignore` and `.codespell.skip`.
- `.secrets.baseline`: Baseline file for `detect-secrets` to avoid false positives.
  
---

## Summary Table of the Tools & Their Code Entities

| Tool / Hook Name       | Key Config/File                      | Role Description                                                  |
|-----------------------|------------------------------------|------------------------------------------------------------------|
| `pre-commit`           | `.pre-commit-config.yaml`           | Main hook manager, orchestrates linting, formatting, scanning   |
| `ruff`                 | `ruff.toml`, `.pre-commit-config.yaml` | Python code formatter and linter                                 |
| `ty`                   | `.github/scripts/ty_per_package.sh` | Static type checker wrapper script                              |
| `codespell`            | `.pre-commit-config.yaml`, `.codespell.*` | Misspelling detection for text files                             |
| `markdownlint`         | `.pre-commit-config.yaml`, `.markdownlintrc` | Markdown style and formatting checker                            |
| `detect-secrets`       | `.pre-commit-config.yaml`, `.secrets.baseline` | Detects accidental secret keys or passwords in commits          |
| `check-generated-files`| `.pre-commit-config.yaml`           | Guard preventing incorrect commits of generated static files    |

---

## Diagram: Map of Code Quality Tools to Repository Structure and Files

```mermaid
graph TD
  RepoRoot["Project Root"]
  
  RepoRoot --> PP[.pre-commit-config.yaml]
  RepoRoot --> Ruff[ruff.toml]
  RepoRoot --> MDL[.markdownlintrc]
  RepoRoot --> TyScript[.github/scripts/ty_per_package.sh]
  RepoRoot --> CodespellIgnore[.codespell.ignore/.codespell.skip]
  RepoRoot --> SecretsBaseline[.secrets.baseline]
  
  RepoRoot --> OpenBBPlatform["openbb_platform/"]
  RepoRoot --> CLI["cli/"]
  RepoRoot --> Docs["docs/ and Markdown files"]
  RepoRoot --> PackageDir["openbb_platform/core/openbb/package/"]
  
  PP --> Ruff
  PP --> TyScript
  PP --> CodespellIgnore
  PP --> MDL
  PP --> SecretsBaseline
  
  Ruff --> OpenBBPlatform
  Ruff --> CLI
  TyScript --> OpenBBPlatform
  TyScript --> CLI
  CodespellIgnore --> OpenBBPlatform
  CodespellIgnore --> CLI
  MDL --> Docs
  SecretsBaseline --> OpenBBPlatform
  SecretsBaseline --> CLI
  
  PackageDir --> CheckGeneratedFile["Check for generated files guard"]

  classDef config fill:#f9f,stroke:#333,stroke-width:1px;
  class PP,Ruff,MDL,TyScript,CodespellIgnore,SecretsBaseline config;
```

---

## Practical Implications for Developers

- Developers must have `pre-commit` installed and run these hooks automatically upon committing.
- All Python code in main source directories must comply with `ruff` formatting and linting.
- Static type checks are enforced by the `ty` script.
- Markdown files are linted per `.markdownlintrc` rules.
- Spell checking and secrets scanning help avoid trivial and critical errors.
- Generated package files are audited to avoid manual modification.
- Hook failures block commits until issues are resolved.

This strict pre-commit infrastructure reduces technical debt, promotes code consistency, prevents common bugs, and protects sensitive data proactively.

---

# References

- `.pre-commit-config.yaml:1-78`  
- `.codespell.skip:1-36`  
- `.markdownlintrc:1-12`  
- `.github/scripts/ty_per_package.sh` (invoked as hook, content not shown)  

---

End of 6.3 — Code Quality & Pre-commit

---

# Page: CI/CD & GitHub Automation

# 6.4 CI/CD & GitHub Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/enhancement.md](.github/ISSUE_TEMPLATE/enhancement.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE/obb_developer_pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/obb_developer_pull_request_template.md)
- [.github/PULL_REQUEST_TEMPLATE/platform_pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/platform_pull_request_template.md)
- [.github/PULL_REQUEST_TEMPLATE/terminal_pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/terminal_pull_request_template.md)
- [.github/codeql/desktop-only.yml](.github/codeql/desktop-only.yml)
- [.github/codeql/python.yml](.github/codeql/python.yml)
- [.github/platform-drafter.yml](.github/platform-drafter.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/scripts/noxfile.py](.github/scripts/noxfile.py)
- [.github/workflows/build-desktop-osx64.yml](.github/workflows/build-desktop-osx64.yml)
- [.github/workflows/build-desktop-osxARM.yml](.github/workflows/build-desktop-osxARM.yml)
- [.github/workflows/build-desktop-win64.yml](.github/workflows/build-desktop-win64.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/draft-release.yml](.github/workflows/draft-release.yml)
- [.github/workflows/gh-branch-name-check.yml](.github/workflows/gh-branch-name-check.yml)
- [.github/workflows/gh-pr-labels.yml](.github/workflows/gh-pr-labels.yml)
- [.github/workflows/lint-openbb-platform.yml](.github/workflows/lint-openbb-platform.yml)
- [.github/workflows/pr_description.yml](.github/workflows/pr_description.yml)
- [.github/workflows/release-desktop.yml](.github/workflows/release-desktop.yml)
- [.github/workflows/test-unit-desktop-osx64.yml](.github/workflows/test-unit-desktop-osx64.yml)
- [.github/workflows/test-unit-desktop-osxARM.yml](.github/workflows/test-unit-desktop-osxARM.yml)
- [.github/workflows/test-unit-desktop-win64.yml](.github/workflows/test-unit-desktop-win64.yml)
- [.github/workflows/test-unit-desktop-winARM.yml](.github/workflows/test-unit-desktop-winARM.yml)
- [SECURITY.md](SECURITY.md)
- [openbb_platform/core/openbb_core/provider/standard_models/federal_funds_rate.py](openbb_platform/core/openbb_core/provider/standard_models/federal_funds_rate.py)
- [openbb_platform/core/openbb_core/provider/standard_models/overnight_bank_funding_rate.py](openbb_platform/core/openbb_core/provider/standard_models/overnight_bank_funding_rate.py)
- [openbb_platform/core/openbb_core/provider/standard_models/sofr.py](openbb_platform/core/openbb_core/provider/standard_models/sofr.py)
- [openbb_platform/core/openbb_core/provider/utils/lru.py](openbb_platform/core/openbb_core/provider/utils/lru.py)
- [openbb_platform/core/tests/provider/utils/test_lru.py](openbb_platform/core/tests/provider/utils/test_lru.py)
- [openbb_platform/providers/famafrench/openbb_famafrench/models/breakpoints.py](openbb_platform/providers/famafrench/openbb_famafrench/models/breakpoints.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/federal_funds_rate.py](openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/federal_funds_rate.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/overnight_bank_funding_rate.py](openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/overnight_bank_funding_rate.py)
- [openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/sofr.py](openbb_platform/providers/federal_reserve/openbb_federal_reserve/models/sofr.py)

</details>



This page documents the full technical details of the Continuous Integration/Continuous Deployment (CI/CD) and GitHub automation workflows implemented in the OpenBB Platform repository. These workflows include unit testing, linting, security analysis via CodeQL, desktop application builds and releases, release drafting, pull request and issue templates, and various auxiliary automation scripts like nox tasks. The discussion covers the GitHub Actions YAML workflow files, configuration files, and supporting scripts that enable consistent quality, automatic verification, and seamless delivery of OpenBB software.

---

## 1. GitHub Actions Workflows Overview

The OpenBB Platform relies extensively on GitHub Actions workflows defined under the `.github/workflows/` directory. These workflows automate tasks triggered on events such as pushes, pull requests, and manual dispatches.

Key workflows include:

- **Unit Tests and Linting**: Run across CLI and desktop codebases on PRs to `develop` or `main`.
- **CodeQL Security Analysis**: Scheduled weekly and also triggered on pushes and PRs to critical branches.
- **Desktop Builds and Releases**: Multi-platform Tauri desktop app builds, signing and artifact uploading.
- **Release Drafting**: Automatic drafting of release notes based on PR labels.
- **Branch Name Checks**: Enforce branch naming conventions on PRs.

Below is a diagram summarizing the major CI/CD workflows and their triggers:

```mermaid
flowchart TB
    PRs_to_DevelopMain["PRs to develop/main"]
    Push_to_DevelopMain["Push to develop/main"]
    Schedule_Weekly["Weekly Schedule"]
    Manual_Release_Build["Manual Dispatch: Build Draft Release"]

    PRs_to_DevelopMain -->|Run Unit Tests, Lint, Branch Name Check| UnitTestsLint
    PRs_to_DevelopMain -->|Run CodeQL Analysis| CodeQL
    Push_to_DevelopMain -->|Run CodeQL Analysis| CodeQL
    Schedule_Weekly -->|Run CodeQL Analysis| CodeQL

    Manual_Release_Build -->|Trigger Multi-Platform Desktop Builds| BuildDesktopWindows
    Manual_Release_Build --> BuildDesktopMacOS_ARM
    Manual_Release_Build --> BuildDesktopMacOS_x64

    BuildDesktopWindows --> PublishArtifacts
    BuildDesktopMacOS_ARM --> PublishArtifacts
    BuildDesktopMacOS_x64 --> PublishArtifacts

    UnitTestsLint["Unit Tests & Linting"]
    CodeQL["CodeQL Security Scan"]
    BuildDesktopWindows["Build Desktop Windows x64"]
    BuildDesktopMacOS_ARM["Build Desktop macOS ARM"]
    BuildDesktopMacOS_x64["Build Desktop macOS x64"]
    PublishArtifacts["Publish Release Artifacts"]
```

Sources:  
- `.github/workflows/test-unit-cli.yml`  
- `.github/workflows/test-unit-desktop-win64.yml`  
- `.github/workflows/test-unit-desktop-winARM.yml`  
- `.github/workflows/test-unit-desktop-osx64.yml`  
- `.github/workflows/test-unit-desktop-osxARM.yml`  
- `.github/workflows/lint-openbb-platform.yml`  
- `.github/workflows/codeql.yml`  
- `.github/workflows/draft-release.yml`  
- `.github/workflows/build-desktop-win64.yml`  
- `.github/workflows/build-desktop-osxARM.yml`  
- `.github/workflows/build-desktop-osx64.yml`  
- `.github/workflows/gh-branch-name-check.yml`  

---

## 2. Unit Tests and Linting Workflows

OpenBB uses separate GitHub workflows to execute unit tests and run linters for both the CLI and desktop subprojects.

- **Test CLI Workflow (`test-unit-cli.yml`)**: Executes Python unit tests on CLI code using `pytest` (workflow file not shown here, but implied).
- **Test Desktop Workflows (`test-unit-desktop-*.yml`)**: Distinct workflows target Windows (x64 and ARM64) and macOS (x64 and ARM64) architectures. These workflows run:
  - Rust unit tests,
  - Rust formatting checks via `cargo fmt`,
  - Rust lint checks using `cargo clippy`,
  - Frontend tests with npm (TypeScript/JavaScript),
  - Linting and type checks on frontend code.

Each desktop test workflow typically performs the following steps:

- Caching package managers' artifacts to speed up builds:
  - Rust cargo registry and git caches,
  - Node.js `node_modules` directory,
  - On Windows workflows, `vcpkg` cache for dependency management.
- Dependency installation:
  - Installing OpenSSL libraries (via vcpkg on Windows, Homebrew on macOS).
  - Installing npm packages.
- Running Rust format check, linter, and tests.
- Running npm lint, type checks (`tsc`), and frontend tests.
- Setting environment variables, e.g., `VCPKG_ROOT` on Windows to specify location of vcpkg.

The concurrency is set so that ongoing duplicate jobs for the same PR/run are cancelled automatically.

A representative snippet from `test-unit-desktop-win64.yml` highlights caching and install steps:

- Caches `vcpkg` folder and bootstraps it if missing.
- Installs OpenSSL with vcpkg.
- Sets environment variables for OpenSSL paths.
- Installs Node.js and Rust toolchain.
- Runs formatter, linter, and tests for Rust.
- Runs frontend dependency installation and tests.

Sources:  
- `.github/workflows/test-unit-cli.yml`  
- `.github/workflows/test-unit-desktop-win64.yml`  
- `.github/workflows/test-unit-desktop-winARM.yml`  
- `.github/workflows/test-unit-desktop-osx64.yml`  
- `.github/workflows/test-unit-desktop-osxARM.yml`  
- `.github/workflows/lint-openbb-platform.yml`  

---

## 3. CodeQL Security Scanning

Security analysis is fully automated using GitHub's CodeQL framework.

- Defined in `.github/workflows/codeql.yml`.
- Triggers on pushes and pull requests targeting the branches: `develop`, `PR-review`, `gh-pages`, and `main`.
- Also runs on a weekly scheduled cron job (`37 0 * * 6`).
- Analyzes multiple languages relevant to the codebase:
  - Python (used in platform APIs and CLI),
  - Rust (desktop application backend),
  - JavaScript/TypeScript (desktop frontend),
  - GitHub Actions workflows themselves.
- Uses language-specific configuration files like `.github/codeql/python.yml` for Python and `.github/codeql/desktop-only.yml` for desktop languages.
- Workflow initializes the CodeQL scanner tools, optionally performs manual builds if necessary, and uploads the analysis results back to GitHub security scanning portal.

This setup ensures early detection of security vulnerabilities and maintains compliance with secure coding practices.

Sources:  
- `.github/workflows/codeql.yml`  
- `.github/codeql/python.yml`  
- `.github/codeql/desktop-only.yml`  

---

## 4. Desktop Application Build & Release Workflows

The OpenBB desktop applications are built using Tauri, a framework combining React for frontend and Rust for backend. The CI/CD includes multi-platform build workflows:

- Windows x64: `.github/workflows/build-desktop-win64.yml`
- macOS x64: `.github/workflows/build-desktop-osx64.yml`
- macOS ARM64: `.github/workflows/build-desktop-osxARM.yml`

### Build Process Details

Each desktop build workflow performs the following:

- Checkout the repository code.
- Setup and cache dependencies:
  - Rust cargo registry and build caches,
  - Node.js cache (`~/.npm` and `desktop/node_modules`),
  - Windows-only: caches and bootstraps `vcpkg` for OpenSSL dependencies.
- Install OpenSSL dependencies:
  - Windows uses `vcpkg`,
  - macOS uses Homebrew-installed OpenSSL 3.
- Setup Rust toolchain (stable).
- Install Node.js (latest LTS).
- Generate Software Bill of Materials (SBOM) using `cyclonedx-npm` and `cargo-cyclonedx`.
- Build the Tauri app (`npm run tauri build`), optionally signing the binaries when `release: true` is passed.
- Rename build artifacts to include version and architecture.
- Upload build artifacts as GitHub Actions artifacts for downstream usage.

### Windows-Specific Signing

The Windows workflow performs additional steps to sign OpenSSL DLLs (`libcrypto-3-x64.dll` and `libssl-3-x64.dll`) before the app bundling. It uses `sslcom/esigner-codesign` GitHub action with secrets:

- `ESIGNER_USERNAME`
- `ESIGNER_PASSWORD`
- `ESIGNER_CREDENTIAL_ID`
- `ESIGNER_TOTP_SECRET`

The signing pipeline generates signed DLLs in a temporary folder, then replaces the unsigned versions, protecting application integrity.

### Release Draft Workflow

- `.github/workflows/draft-release.yml` coordinates release drafts triggered manually.
- Calls the OS-specific desktop build workflows concurrently with `release: true`.
- After successful builds, artifacts are downloaded, filenames sanitized (spaces replaced).
- Version is extracted from installer filenames (regex in shell).
- Creates a draft GitHub release with all platform artifacts attached.
- Uses `softprops/action-gh-release` GitHub action for release creation.

This allows seamless multi-architecture desktop release management.

Sources:  
- `.github/workflows/build-desktop-win64.yml`  
- `.github/workflows/build-desktop-osx64.yml`  
- `.github/workflows/build-desktop-osxARM.yml`  
- `.github/workflows/draft-release.yml`  

---

## 5. Branch Naming Convention Enforcement

The repository enforces GitFlow-based branch naming conventions on pull requests targeting `develop` and `main` branches using the workflow:

- `.github/workflows/gh-branch-name-check.yml`

### Behavior

- Triggered on PR events: opened, synchronize, or edited.
- Uses the `tj-actions/branch-names` action to retrieve the source (`head_ref_branch`) and target (`base_ref_branch`) branch names.
- For PRs targeting `develop`, accepted branch name patterns include:
  - `feature/*`
  - `docs/*`
  - `bugfix/*`
  - `hotfix/*`
  - `release/<optional-prefix><version>(rcN)?`
- For PRs targeting `main`, only a restricted set is allowed:
  - `hotfix/*`
  - `docs/*`
  - `release/<optional-prefix><version>(rcN)?`
- Upon detecting an invalid branch name:
  - An informative comment is posted on the PR (only once).
  - The workflow fails to block merging until compliance.

This enforcement encourages standardized development workflows aligned with GitFlow conventions.

Sources:  
- `.github/workflows/gh-branch-name-check.yml`  

---

## 6. Release Drafter Configuration

Automatic drafting of release notes is configured in:

- `.github/release-drafter.yml`

### Key Features

- Release name and tag format: `'OpenBB Platform v$NEXT_MINOR_VERSION'`.
- Categorizes PR changes by labels into sections:
  - 🚨 Breaking Changes (`breaking_change`)
  - 🦋 Enhancements (`platform`, `v4`)
  - 🐛 Bug Fixes (`bug`)
  - 📚 Documentation Changes (`docs`)
- Excludes specified contributors from contributor lists (e.g., bots and automation users).
- Formats each change entry as `- $TITLE @$AUTHOR (#$NUMBER)`.
- Appends a standard thank you message and links to community resources.
- Continuously updates drafts on merges to `main` or releases, aiding maintainers.

This automates changelog management, ensuring clear, structured release notes.

Sources:  
- `.github/release-drafter.yml`  

---

## 7. Pull Request and Issue Templates

Contribution communication is standardized through:

- `.github/pull_request_template.md`, which delegates to sub-templates depending on the type:
  - `platform_pull_request_template.md`,
  - `terminal_pull_request_template.md`,
  - `obb_developer_pull_request_template.md`.
- Issue templates for bug reports (`ISSUE_TEMPLATE/bug_report.md`), feature requests, and enhancements.
- Templates prompt for reproduction steps, environment info, and relevant context to help maintainers triage and address issues more effectively.

This structure supports high-quality contributions and smooth collaboration.

Sources:  
- `.github/pull_request_template.md`  
- `.github/ISSUE_TEMPLATE/bug_report.md`  
- `.github/ISSUE_TEMPLATE/feature_request.md`  
- `.github/ISSUE_TEMPLATE/enhancement.md`  

---

## 8. Nox Automation Scripts

To facilitate local developer automation matching CI steps, the repository includes `nox` tasks:

- Defined in `.github/scripts/noxfile.py`.
- Provides Python-based automation for running tests, linters, formatters, and other developer commands.
- Enables repeatable, consistent task executions without manually invoking separate tools or shell scripts.
- Useful for developers to validate before pushing code or for local CI emulation.

Sources:  
- `.github/scripts/noxfile.py`  

---

## Detailed Data Flow Diagram: CI/CD Workflows and Code Entities

```mermaid
flowchart TB
    subgraph GitHubEvents["GitHub Events"]
      PRs["Pull Request Event"]
      Pushes["Push Event"]
      Schedule["Schedule Event"]
      ManualRelease["Manual Dispatch for Release"]
    end

    subgraph CI_CD_Workflows["CI/CD Workflows (.github/workflows)"]
      UnitTestsLint["Testing & Linting\n(test-unit-*.yml,\nlint-openbb-platform.yml)"]
      CodeQLScan["Security Scan\n(codeql.yml)"]
      BranchCheck["Branch Name Check\n(gh-branch-name-check.yml)"]
      DesktopWinBuild["Windows Desktop Build\n(build-desktop-win64.yml)"]
      DesktopMacOSx64Build["macOS x64 Desktop Build\n(build-desktop-osx64.yml)"]
      DesktopMacOSarmBuild["macOS ARM Desktop Build\n(build-desktop-osxARM.yml)"]
      DraftRelease["Release Draft Creation\n(draft-release.yml)"]
    end

    subgraph Codebase["Codebase"]
      CLI["CLI Codebase\n(Python tests)"]
      DesktopRust["Desktop Code - Rust\n(Rust tests, build)"]
      DesktopFrontend["Desktop Frontend\n(JS/TS lint & tests)"]
      ReleaseDrafterCfg["Release Drafter Config"]
      NoxScripts["Nox Automation scripts"]
      PRTemplates["PR and Issue Templates"]
    end

    PRs --> UnitTestsLint
    PRs --> CodeQLScan
    PRs --> BranchCheck
    Pushes --> CodeQLScan
    Schedule --> CodeQLScan
    ManualRelease --> DesktopWinBuild
    ManualRelease --> DesktopMacOSx64Build
    ManualRelease --> DesktopMacOSarmBuild
    DesktopWinBuild --> DraftRelease
    DesktopMacOSx64Build --> DraftRelease
    DesktopMacOSarmBuild --> DraftRelease

    UnitTestsLint --> CLI
    UnitTestsLint --> DesktopRust
    UnitTestsLint --> DesktopFrontend

    CodeQLScan -.-> CLI
    CodeQLScan -.-> DesktopRust
    CodeQLScan -.-> DesktopFrontend

    BranchCheck --> PRTemplates
    DraftRelease --> ReleaseDrafterCfg

    NoxScripts -.-> UnitTestsLint
    NoxScripts -.-> DesktopRust
```

This diagram bridges the natural language process space (GitHub events and workflows) with concrete code entities and files, showing clear relationships and responsibilities between workflow definitions and code areas.

Sources:  
- All prior workflow files as grouped above  
- `.github/scripts/noxfile.py`  
- `.github/pull_request_template.md` and ISSUE_TEMPLATE files  
- `.github/release-drafter.yml`  

---

## Summary Table of Core CI/CD Components

| Component                         | Location / File                              | Purpose                                                | Tech Stack / Tools                       |
|----------------------------------|---------------------------------------------|--------------------------------------------------------|-----------------------------------------|
| Unit Test Workflows               | `.github/workflows/test-unit-*.yml`         | Automated test execution on PRs for CLI & Desktop code | pytest, cargo test, npm test            |
| Lint Workflow                    | `.github/workflows/lint-openbb-platform.yml`| Linting Python and type checking                        | ruff, mypy                             |
| CodeQL Security Scan             | `.github/workflows/codeql.yml`               | Static security analysis                                | CodeQL Action                          |
| Desktop Build Workflows          | `.github/workflows/build-desktop-*.yml`      | Build, sign, and package OpenBB desktop releases       | Rust/Cargo, Node.js, Tauri, Sign Actions|
| Release Draft Workflow           | `.github/workflows/draft-release.yml`        | Draft multi-platform releases with release notes       | softprops/action-gh-release            |
| Branch Name Enforcement          | `.github/workflows/gh-branch-name-check.yml` | Ensure branches follow GitFlow conventions              | Shell scripting, GitHub CLI            |
| Release Drafter Config           | `.github/release-drafter.yml`                 | Categorize and automate release notes                   | YAML config using PR labels            |
| PR and Issue Templates           | `.github/pull_request_template.md` etc.      | Standardized contribution communication forms           | Markdown                              |
| Nox Scripts                     | `.github/scripts/noxfile.py`                   | Developer task automation                                | Python Nox                            |

---

# Conclusion

The OpenBB Platform implements a comprehensive CI/CD and GitHub automation infrastructure to ensure code quality, security, and reliable delivery of its software components. By using GitHub Actions workflows for testing, linting, static analysis, building cross-platform desktop apps, automated release drafting, and branch name validation, the development lifecycle is streamlined and robust. Supporting resources like PR/issue templates and nox scripts further enhance the developer experience and contribution consistency.

This structured approach helps OpenBB maintain high software standards, enhance collaboration, and deploy releases reliably at scale.

---

# References

- `.github/release-drafter.yml`  
- `.github/workflows/draft-release.yml`  
- `.github/workflows/gh-branch-name-check.yml`  
- `.github/workflows/codeql.yml`  
- `.github/workflows/build-desktop-win64.yml`  
- `.github/workflows/build-desktop-osx64.yml`  
- `.github/workflows/build-desktop-osxARM.yml`  
- `.github/workflows/test-unit-desktop-win64.yml`  
- `.github/workflows/test-unit-desktop-winARM.yml`  
- `.github/workflows/test-unit-desktop-osx64.yml`  
- `.github/workflows/test-unit-desktop-osxARM.yml`  
- `.github/workflows/lint-openbb-platform.yml`  
- `.github/pull_request_template.md`  
- `.github/ISSUE_TEMPLATE/bug_report.md`  
- `.github/ISSUE_TEMPLATE/feature_request.md`  
- `.github/ISSUE_TEMPLATE/enhancement.md`  
- `.github/scripts/noxfile.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/odp-dark.svg](images/odp-dark.svg)
- [images/odp-light.svg](images/odp-light.svg)
- [openbb_platform/core/openbb_core/app/model/obbject.py](openbb_platform/core/openbb_core/app/model/obbject.py)
- [openbb_platform/core/openbb_core/app/service/user_service.py](openbb_platform/core/openbb_core/app/service/user_service.py)
- [openbb_platform/core/openbb_core/provider/abstract/annotated_result.py](openbb_platform/core/openbb_core/provider/abstract/annotated_result.py)
- [openbb_platform/core/openbb_core/provider/abstract/fetcher.py](openbb_platform/core/openbb_core/provider/abstract/fetcher.py)
- [openbb_platform/core/tests/app/model/test_obbject.py](openbb_platform/core/tests/app/model/test_obbject.py)
- [openbb_platform/core/tests/app/service/test_system_service.py](openbb_platform/core/tests/app/service/test_system_service.py)
- [openbb_platform/core/tests/app/service/test_user_service.py](openbb_platform/core/tests/app/service/test_user_service.py)
- [openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py](openbb_platform/obbject_extensions/charting/openbb_charting/charts/helpers.py)

</details>





This page provides precise definitions and technical details for key terms and concepts used within the OpenBB Open Data Platform (ODP) codebase. Each term is explained in depth with references to relevant code artifacts, implementation details, data flow, and key classes or functions. This glossary aims to clarify OpenBB-specific terminology to enable developers and contributors to navigate and understand the system effectively.

---

## ODP (Open Data Platform)

**Definition:**  
ODP is OpenBB's open-source infrastructure layer that consolidates diverse data sources — proprietary, licensed, public — into a unified platform. It provides "connect once, consume everywhere" capabilities, making data accessible across Python environments (for quants), OpenBB Workspace and Excel (for analysts), AI agents via MCP servers, and REST APIs.

**Code Context:**  
- ODP is the central platform that packages core modules such as `openbb_core`, CLI, desktop, cookiecutter templates, and examples in the repository [README.md:18-80]()  
- The package exposes interfaces like the `obb` static Python package to users, e.g., calling `obb.equity.price.historical("AAPL")` to fetch historical price data [README.md:30-34]().

---

## OBBject

**Definition:**  
An `OBBject` is the fundamental data container used by OpenBB to encapsulate fetched data along with associated charts, metadata, warnings, and extra information.

**Implementation Details:**  
- Defined as a generic Pydantic model class `OBBject[T]` that holds typed results (`results`), provider identifier (`provider`), optional `chart` object, warnings, and additional data (`extra`) [openbb_platform/core/openbb_core/app/model/obbject.py:34-69]()  
- Supports conversion of results to Pandas DataFrames through `.to_dataframe()` or `.to_df()` methods, handling various data formats such as lists of BaseModels, dicts, lists of primitives, and serializable data formats, with appropriate sorting and index setting [openbb_platform/core/openbb_core/app/model/obbject.py:79-197]()  
- Contains private attributes `_route`, `_standard_params`, and `_extra_params` to keep routing and parameter details internal [openbb_platform/core/openbb_core/app/model/obbject.py:61-69]()  
- The class also maintains a class-level set of `accessors` for dynamic property registration and holds references to user and system settings.

**Data Flow:**  
Fetched raw or structured data from Providers is wrapped into `OBBject` instances, which then support uniform data handling in CLI, API responses, or chart generation.

```mermaid
flowchart TD
    Query["User Query or Command"]
    Fetcher["Fetcher.fetch_data()"]
    Provider["Provider (external datasource)"]
    RawData["Raw Data"]
    Transform["Transformation & Validation"]
    OBBject["OBBject Container"]
    DataFrame["Pandas DataFrame (via to_dataframe)"]
    Chart["Chart Object"]
    
    Query --> Fetcher --> Provider
    Provider --> RawData --> Transform --> OBBject
    OBBject --> DataFrame
    OBBject --> Chart
```

**Sources:**  
openbb_platform/core/openbb_core/app/model/obbject.py:34-197  
README.md:18-34

---

## Fetcher

**Definition:**  
A Fetcher is an abstract generic base class defining the data retrieval interface from an external provider. It encapsulates steps for query parameter mapping, synchronous/asynchronous data extraction, and data transformation into typed results.

**Implementation Details:**  
- Declared as `Fetcher[Q, R]` where `Q` is a typed `QueryParams` subclass and `R` is the return type, typically a list or async iterator of `Data` models [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-167]()  
- Core methods to be implemented by subclasses:  
  - `transform_query(params: dict[str, Any]) -> Q`: Converts generic dict input to typed provider query params.  
  - `extract_data(query: Q, credentials: Optional[dict])`: Synchronously retrieve raw data from provider. Subclasses may implement async version `aextract_data`.  
  - `transform_data(query: Q, data: Any) -> R | AnnotatedResult[R]`: Converts raw data to typed domain models.  
  - `stream_data(query: Q, data: Any) -> R`: For streaming asynchronous fetchers.  
- Class properties:  
  - `is_streaming`: Indicates whether streaming fetcher methods are implemented.  
  - `query_params_type` and `return_type`: Reflect respective generic type arguments.  
- `fetch_data()` coroutine orchestrates transform → extract → transform steps, supporting streaming when available [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:94-107]()  
- Validation logic ensures at least one extraction method is implemented by subclasses [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:80-92]().

**Data Flow:**  
Input parameters → transform_query → extract_data → transform_data → typed data (possibly wrapped in `AnnotatedResult`)

```mermaid
flowchart TD
    InputParams["Input dict[str, Any]"]
    TransformQuery["transform_query(params)"]
    QueryParams["Typed QueryParams (Q)"]
    ExtractData["extract_data(query, credentials)"]
    RawData["Raw Provider Data"]
    StreamingCheck{"is_streaming?"}
    StreamData["stream_data(query, data) async iterator"]
    TransformData["transform_data(query, data)"]
    Result["Typed Data (R or AnnotatedResult[R])"]

    InputParams --> TransformQuery --> QueryParams --> ExtractData --> RawData --> StreamingCheck
    StreamingCheck -->|Yes| StreamData --> Result
    StreamingCheck -->|No| TransformData --> Result
```

**Sources:**  
openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-167

---

## Provider

**Definition:**  
A Provider encapsulates a particular external data source or API and exposes fetchers to translate internal typed queries into provider-specific requests and parse returned data.

**Details:**  
- Providers define specific fetchers which implement `transform_query`, `extract_data`, and `transform_data` tailored to the provider's API.  
- Credentials usage is flagged via `require_credentials` on fetchers to manage authentication requirements.

Providers are not defined in a single file snippet here but are integral to the data acquisition layer, responsible for source-specific logic behind Fetchers.

**Sources:**  
openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-50  
README.md:18-33

---

## Router

**Definition:**  
Routers are layered API or CLI command router components that define domain-specific endpoints or commands, routing calls to fetchers/providers.

**Details:**  
- Routers map command strings or REST paths to handler functions that invoke the underlying fetchers, managing parameter parsing and command execution context.  
- The `OBBject`'s private `_route` attribute references the router route used.  
- Router implementations include FastAPI routers and CLI command trees (as indicated throughout docs).

**Sources:**  
openbb_platform/core/openbb_core/app/model/obbject.py:61-63  
README.md:18-33

---

## QueryParams, StandardParams, ExtraParams

**Definitions:**  
- **QueryParams:** Typed Pydantic models representing validated input parameters for fetcher queries. These ensure consistent and typed requests to providers.  
- **StandardParams:** A common subset of parameters used across many commands and data domains, e.g., symbols, date ranges, intervals.  
- **ExtraParams:** Additional parameters supporting provider or command-specific functionality outside the standard param set.

**Implementation:**  
QueryParams are represented as generic types in `Fetcher` and implemented per provider/domain [openbb_platform/core/openbb_core/provider/abstract/fetcher.py:18-19](). The distinction between standard and extra params is maintained internally in classes such as `OBBject`.

---

## `widgets.json`

**Definition:**  
A static JSON configuration file listing defined workspace widgets that consume OpenBB platform data via the API.

**Details:**  
- Enables OpenBB Workspace and related UIs to discover available widgets, input parameters, and metadata descriptors.  
- Generated by the static package builder during build-time.  
- Used in the Platform API and Workspace integration layer.

---

## SSRM (Standardized Structured Request Model)

**Definition:**  
A specification defining a standardized, structured schema for requests, parameters, and metadata used across domains and widgets in the platform API.

---

## MCP (Modular Chatbot Platform)

**Definition:**  
An AI-agent consumption-oriented server that exposes OpenBB's capabilities as skills via service application discovery, tool settings, and command imports.

---

## CommandMap

**Definition:**  
A data structure or mapping that links CLI or API input command strings to executable command handler functions or classes.

---

## ExecutionContext

**Definition:**  
The runtime state context holding current execution parameters, environment settings, user session data, and flags throughout command processing.

---

## `obbject_registry`

**Definition:**  
A centralized registry cataloging all instantiated or available `OBBject` subclasses for lookup, dispatching, and management in CLI or API contexts.

---

## Accessor

**Definition:**  
Properties or methods registered on `OBBject` instances that provide direct, convenient access to particular result fields or computed properties.

---

## Package Builder

**Definition:**  
A build utility that statically generates the `obb` Python package, compiles metadata like `reference.json`, injects widgets config, and packs the package for distribution.  
- Coordinated via `build.py` and includes linters, extension loaders, and static packaging steps.

---

## `reference.json`

**Definition:**  
A static JSON artifact created by the package builder describing all commands, parameters, fetchers, and API endpoints metadata for introspection and consumption by external tools.

---

## `.spec` File

**Definition:**  
A specification file describing the command structure, endpoints, and CLI API, used for dispatchers, code generation, and interface bindings.

---

## Dispatcher

**Definition:**  
A component responsible for executing commands, dispatching inputs to command handlers, and managing communication between CLI or API and the underlying fetchers and routers.

---

## Cassette

**Definition:**  
Pre-recorded HTTP interaction logs (request and response recordings) used during provider fetcher testing to replay and simulate external API interactions, enabling deterministic testing.

---

## CIK (Central Index Key)

**Definition:**  
Unique identifier assigned by the SEC (U.S. Securities and Exchange Commission) for entities, essential for filing identification and retrieval in the SEC provider integration.

---

## XBRL (eXtensible Business Reporting Language)

**Definition:**  
An XML-based standardized language used for the electronic communication of business and financial data, heavily used in parsing SEC filings.

---

## Svensson Curve

**Definition:**  
A parametric model representing the zero-coupon yield curve widely used in fixed income analysis to fit observed bond yields and interest rate term structures.

---

## TTM (Trailing Twelve Months)

**Definition:**  
A financial metric denoting data aggregated over the most recent 12 months, commonly used to analyze recurring financial performance over a rolling period.

---

# Bridging Natural Language to Code Entities

### 1. System Architecture: From User Query to `OBBject`

This diagram maps the typical user action and system internals from input to final data structure:

```mermaid
flowchart TD
    UserInput["User Query (CLI, API, or UI)"]
    CLI["CLI Controller (openbb-cli)"]
    API["FastAPI Router Layer"]
    Router["Domain Router (e.g., equity_router)"]
    CommandMap["CommandMap (mapping commands to handlers)"]
    ExecutionContext["ExecutionContext (runtime context)"]
    Fetcher["Fetcher (provider-specific)"]
    Provider["Provider (external API)"]
    RawData["Raw Data from Provider"]
    DataTransform["Data Transformation (Fetcher.transform_data)"]
    OBBject["OBBject (data container)"]
    DataFrame["Pandas DataFrame (via OBBject.to_dataframe())"]
    Chart["Chart Object (OBBject.chart)"]
    Widgets["widgets.json & Workspace Widgets"]

    UserInput --> CLI
    UserInput --> API
    CLI --> CommandMap
    API --> Router
    Router --> CommandMap
    CommandMap --> ExecutionContext
    ExecutionContext --> Fetcher
    Fetcher --> Provider
    Provider --> RawData
    RawData --> DataTransform
    DataTransform --> OBBject
    OBBject --> DataFrame
    OBBject --> Chart
    DataFrame --> Widgets
    Chart --> Widgets
```

**Explanation:**  
- User queries arrive via CLI or API interface.  
- Routers and command maps resolve to fetcher calls inside an execution context.  
- Fetchers use providers to fetch raw data.  
- Data is transformed and wrapped in `OBBject`s.  
- Resulting data and charts feed workspace widgets for presentation.

---

### 2. Fetcher Process: Query Transformation to Typed Results

Illustrates the fetcher lifecycle processing parameters into fully typed results:

```mermaid
flowchart TD
    InputParams["Input Parameters (dict)"]
    TransformQuery["Fetcher.transform_query(params)"]
    TypedQuery["Typed QueryParams"]
    ExtractData["Fetcher.extract_data(query, credentials)"]
    RawData["Raw Data"]
    StreamCheck{"Fetcher.is_streaming?"}
    StreamData["Fetcher.stream_data(query, data) (async iterator)"]
    TransformData["Fetcher.transform_data(query, data)"]
    FinalResult["Typed Data or AnnotatedResult"]

    InputParams --> TransformQuery --> TypedQuery --> ExtractData --> RawData --> StreamCheck
    StreamCheck -->|Yes| StreamData --> FinalResult
    StreamCheck -->|No| TransformData --> FinalResult
```

---

# Summary Table of Key Terms and Code References

| Term               | Description                                                                              | Key Classes/Files                                      |
|--------------------|------------------------------------------------------------------------------------------|-------------------------------------------------------|
| ODP                | Open Data Platform; core open-source data integration platform                           | `README.md`                                           |
| OBBject            | Core data container with results, charts, metadata                                      | `openbb_platform/core/openbb_core/app/model/obbject.py`                               |
| Fetcher            | Abstract data fetcher class handling query transform, extraction, transformation        | `openbb_platform/core/openbb_core/provider/abstract/fetcher.py`                        |
| Provider           | External data source abstraction interfacing with Fetchers                              | Via fetcher implementations                            |
| Router             | API or CLI domain routers exposing commands                                            | Implicit in system; referenced via `_route` in OBBject                                |
| QueryParams        | Typed input parameter classes for fetcher queries                                      | Generic typing in Fetcher                              |
| StandardParams     | Common parameter subsets across commands                                               | Conceptual, managed in parameter models               |
| ExtraParams        | Additional provider or command specific parameters                                     | Stored privately in OBBject                            |
| widgets.json       | Static configuration JSON listing workspace widgets                                   | Generated during package build                         |
| SSRM               | Standardized structured request model across domains and widgets                       | Conceptual in platform API                             |
| MCP                | Modular Chatbot Platform for AI-agent consumption                                     | Documented in consumption surfaces                     |
| CommandMap         | Command string to executable handler mapping                                           | CLI/API routing internally                             |
| ExecutionContext   | Execution state and parameter context                                                  | Command execution subsystem                            |
| obbject_registry   | Registry of OBBject classes for instantiation and retrieval                            | Conceptual across CLI/API                              |
| accessor           | Dynamic property accessors on OBBject                                                 | Registered in OBBject class                            |
| package builder    | Static build utilities generating the `obb` Python package                            | `build.py` and related                                |
| reference.json     | Static metadata file with command and parameter info                                  | Generated artifact                                    |
| .spec file         | Specification file defining CLI commands and endpoints                               | Used by dispatchers and codegen                        |
| dispatcher         | Command executor managing input dispatch to handlers                                 | CLI dispatch infrastructure                            |
| cassette           | HTTP interaction recordings for deterministic provider fetcher testing                | Testing strategy; used in cassette tests               |
| CIK                | Central Index Key from SEC filings                                                    | SEC provider domain                                   |
| XBRL               | XML business reporting language                                                      | SEC filings decoding                                  |
| Svensson curve     | Parametric yield curve model                                                          | Fixed income domain                                   |
| TTM                | Trailing twelve months financial metric                                              | Financial data modeling and calculations              |

---

**Sources:**  
README.md:18-34,  
openbb_platform/core/openbb_core/app/model/obbject.py:34-197,  
openbb_platform/core/openbb_core/provider/abstract/fetcher.py:35-167,  
openbb_platform/core/tests/app/model/test_obbject.py:17-206,  
openbb_platform/core/openbb_core/app/service/user_service.py:14-79

---

This glossary complements other pages in the developer documentation for deeper insight into system behaviors and facilitates efficient navigation throughout the codebase.