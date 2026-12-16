# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gs_quant/__init__.py](gs_quant/__init__.py)
- [gs_quant/api/gs/countries.py](gs_quant/api/gs/countries.py)
- [gs_quant/documentation/02_pricing_and_risk/00_instruments_and_measures/examples/02_fx/11_fx_multi_cross_products.ipynb](gs_quant/documentation/02_pricing_and_risk/00_instruments_and_measures/examples/02_fx/11_fx_multi_cross_products.ipynb)
- [gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb](gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb)
- [gs_quant/documentation/Contents.ipynb](gs_quant/documentation/Contents.ipynb)
- [gs_quant/documentation/README.md](gs_quant/documentation/README.md)
- [versioneer.py](versioneer.py)

</details>



This page provides a high-level introduction to the `gs-quant` Python library: what it is, what problems it solves, and how its major subsystems relate to each other. It is the starting point for navigating the rest of this wiki.

For detailed setup and authentication instructions, see [Getting Started](). For a technical deep-dive into the infrastructure layers (session, APIs, serialization), see [Core Architecture]().

---

## What is gs-quant?

`gs-quant` is a Python toolkit for quantitative finance, created and maintained by quantitative developers (quants) at Goldman Sachs. It serves two distinct but complementary roles:

1. **Marquee Platform Client** — It provides programmatic access to Goldman Sachs Marquee developer APIs, including derivatives pricing, market data, portfolio analytics, risk models, and basket management. [README.md:1-10]()
2. **Standalone Analytics Library** — It can be used independently of the Marquee platform as a library for time series analytics, financial instrument modeling, backtesting, and statistical analysis. [README.md:3-5]()

The library requires Python 3.9 or higher and is distributed via PyPI as the `gs-quant` package. [README.md:11-20]()

---

## The Goldman Sachs Marquee Platform

Marquee is Goldman Sachs's developer platform that exposes quantitative financial services over HTTP APIs. `gs-quant` wraps these APIs with Python objects and abstractions. The connection is established through `GsSession` in `gs_quant/session.py`, which authenticates using OAuth2 and routes all HTTP calls to the appropriate Marquee environment. [gs_quant/session.py:1-50]()

All API calls flow through `GsSession.current`, which is typically set via the `GsSession.use()` static method. [gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb:24-24]()

Sources: [README.md:1-10](), [gs_quant/session.py:1-50](), [gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb:24-24]()

---

## Major Functional Areas

The library is organized into several functional areas. Each maps to a set of Python modules and, where applicable, a corresponding set of Marquee API endpoints.

| Area | Key Python Modules | Marquee Dependency |
|---|---|---|
| **Infrastructure** | `gs_quant/session.py`, `gs_quant/api/gs/` | Required |
| **Data Access** | `gs_quant/data/`, `gs_quant/api/gs/data.py` | Required |
| **Financial Instruments** | `gs_quant/instrument/`, `gs_quant/target/` | Optional |
| **Markets & Portfolios** | `gs_quant/markets/`, `gs_quant/api/gs/portfolios.py` | Required |
| **Risk Management** | `gs_quant/risk/`, `gs_quant/api/gs/risk.py` | Required |
| **Backtesting** | `gs_quant/backtests/` | Both modes |
| **Factor Models** | `gs_quant/models/`, `gs_quant/api/gs/risk_models.py` | Required |
| **Analytics & Time Series** | `gs_quant/timeseries/`, `gs_quant/datetime/` | Standalone |
| **AI Integration** | `gs_quant/mcp/`, `gs_quant/skills/` | Required |

Sources: [gs_quant/documentation/README.md:1-332](), [gs_quant/__init__.py:69-72]()

---

## System Architecture

The diagram below shows how the major layers compose, mapping system concepts to the actual code modules that implement them.

**Diagram: gs-quant Layered Architecture**

```mermaid
graph TD
    subgraph "User Code"
        UC["Application / Notebook"]
    end

    subgraph "Infrastructure [gs_quant/session.py, gs_quant/api/gs/]"
        GsSession["GsSession\nsession.py"]
        APIClients["GS API Clients\ngs_quant/api/gs/\n(data.py, risk.py, assets.py,\nportfolios.py, backtests.py,\nrisk_models.py, countries.py)"]
        JsonConv["json_convertors\ngs_quant/json_convertors.py"]
    end

    subgraph "Target Data Models [gs_quant/target/]"
        Enums["Common Enums\n(Currency, AssetClass, DayCountFraction)"]
        InstrDefs["Instrument Definitions\n(IRSwap, FXOption, EqOption, Bond)"]
        RiskMeasures["Risk Measure Definitions\n(IRDelta, FXDelta, Price)"]
    end

    subgraph "Domain Layer"
        Instruments["Instruments\ngs_quant/instrument/"]
        Markets["Markets\ngs_quant/markets/\n(Portfolio, PricingContext)"]
        Baskets["Basket\ngs_quant/markets/baskets.py"]
        SecMaster["SecurityMaster\ngs_quant/markets/securities.py"]
    end

    subgraph "AI & MCP [gs_quant/mcp/, gs_quant/skills/]"
        MCPServer["MCP Server\ngs_quant/mcp/"]
        Skills["Claude Skills\ngs_quant/skills/"]
    end

    UC --> GsSession
    GsSession --> APIClients
    APIClients --> JsonConv
    JsonConv --> Enums
    JsonConv --> InstrDefs
    JsonConv --> RiskMeasures
    Enums --> Instruments
    InstrDefs --> Instruments
    Instruments --> Markets
    Markets --> Baskets
    Markets --> SecMaster
    UC --> MCPServer
    MCPServer --> APIClients
    Skills --> UC
```

Sources: [README.md:1-3](), [gs_quant/documentation/README.md:1-50](), [gs_quant/api/gs/countries.py:23-23]()

---

## Functional Area Descriptions

### Infrastructure
`GsSession` in [gs_quant/session.py]() manages authentication (OAuth2), HTTP lifecycle, and environment selection. Every API client class in `gs_quant/api/gs/` calls through `GsSession.current` to execute requests. Serialization between Python objects and JSON is handled by `gs_quant/json_convertors.py`.

### Data Access
The `GsDataApi` class provides access to Goldman Sachs market data datasets. The `GsCountryApi` in [gs_quant/api/gs/countries.py:23-79]() provides access to country and subdivision reference data, utilizing `GsSession.current.sync` and `GsSession.current.async_` for HTTP requests.

### Financial Instruments and Markets
Instruments (e.g., `IRSwap`, `FXOption`, `FXMultiCrossBinary`) are defined in `gs_quant/instrument/`. [gs_quant/documentation/02_pricing_and_risk/00_instruments_and_measures/examples/02_fx/11_fx_multi_cross_products.ipynb:62-72](). `Portfolio` groups these instruments for collective pricing and risk. [gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb:11-11]()

### Risk Management
The risk subsystem computes pricing and risk measures. Calculations are dispatched through `GsRiskApi` in `gs_quant/api/gs/risk.py`. Users can define complex multi-cross products and calculate measures like `FairPremiumInPercent`. [gs_quant/documentation/02_pricing_and_risk/00_instruments_and_measures/examples/02_fx/11_fx_multi_cross_products.ipynb:71-71]()

### AI Integration (MCP & Skills)
The `gs_quant.mcp` package implements a Model Context Protocol server that exposes `gs-quant` functionality as tools for LLM agents. The `gs_quant.skills` package provides bundled Claude Skills for common workflows like session setup and portfolio construction.

---

## Key Class Map

The following diagram maps the principal user-facing classes to their source files.

**Diagram: Principal Classes and Source Locations**

```mermaid
graph LR
    subgraph "session.py"
        GsSession["GsSession"]
    end

    subgraph "gs_quant/api/gs/"
        GsDataApi["GsDataApi\ndata.py"]
        GsRiskApi["GsRiskApi\nrisk.py"]
        GsAssetApi["GsAssetApi\nassets.py"]
        GsPortfolioApi["GsPortfolioApi\nportfolios.py"]
        GsRiskModelApi["GsRiskModelApi\nrisk_models.py"]
        GsCountryApi["GsCountryApi\ncountries.py"]
    end

    subgraph "gs_quant/markets/"
        Portfolio["Portfolio\nportfolio.py"]
        PricingContext["PricingContext\npricing_context.py"]
        SecurityMaster["SecurityMaster\nsecurities.py"]
    end

    subgraph "gs_quant/instrument/"
        IRSwaption["IRSwaption"]
        FXMultiCrossBinary["FXMultiCrossBinary"]
    end

    GsSession --> GsCountryApi
    GsCountryApi --> GsSession
    Portfolio --> IRSwaption
    FXMultiCrossBinary --> GsRiskApi
```

Sources: [gs_quant/api/gs/countries.py:23-23](), [gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb:10-12](), [gs_quant/documentation/02_pricing_and_risk/00_instruments_and_measures/examples/02_fx/11_fx_multi_cross_products.ipynb:62-64]()

---

## Documentation Organization

The `gs_quant/documentation/` directory organizes tutorials and examples by functional area:

| Documentation Folder | Functional Area |
|---|---|
| `00_data/` | Datasets, analytics, workspaces [gs_quant/documentation/README.md:7-18]() |
| `01_markets/` | Securities, relative dates [gs_quant/documentation/README.md:35-46]() |
| `02_pricing_and_risk/` | Instruments, rates, FX [gs_quant/documentation/README.md:47-81]() |
| `03_portfolios/` | Portfolio management and dependencies [gs_quant/documentation/03_portfolios/examples/030010_portfolio_inter_leg_dependencies.ipynb:1-15]() |

Sources: [gs_quant/documentation/README.md:1-332](), [gs_quant/documentation/Contents.ipynb:1-50]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gs_quant/api/gs/countries.py](gs_quant/api/gs/countries.py)
- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/config.ini](gs_quant/config.ini)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)
- [gs_quant/session.py](gs_quant/session.py)
- [versioneer.py](versioneer.py)

</details>



This document walks through the initial setup, environment configuration, authentication workflows, and development standards for `gs-quant`. It provides the technical foundation for interacting with the Goldman Sachs Marquee platform.

## Installation

`gs-quant` requires Python 3.9 or greater [README.md:13-13](). It is distributed via PyPI and can be installed using the standard package manager.

```bash
pip install gs-quant
```

For developers contributing to the library or running the full test suite, additional dependencies are required:
```bash
pip install gs-quant[test]
```

Sources: [README.md:11-20](), [.gitlab-ci.yml:40-40]()

## Environment Configuration

The library uses a `config.ini` file to manage environment-specific endpoints. This allows the same code to point to different stages of the Marquee infrastructure by simply changing the `Environment` enum.

### Configuration Structure
The configuration defines several key domains for each environment [gs_quant/config.ini:1-27]():
*   **AppDomain**: The primary API gateway (e.g., `https://api.gs.com`).
*   **AuthURL**: The OAuth2 token endpoint (e.g., `https://idfs.gs.com/as/token.oauth2`).
*   **MdsDomainEast / MdsWebDomain**: Specific endpoints for Market Data Services.

### Environment Selection
Environments are defined by the `Environment` enum in `gs_quant.session.py` [gs_quant/session.py:57-61]():
*   `Environment.PROD`: Production environment.
*   `Environment.QA`: Quality Assurance/Testing environment.
*   `Environment.DEV`: Internal development environment.

Sources: [gs_quant/config.ini:1-27](), [gs_quant/session.py:56-61]()

## Authentication with GsSession

`GsSession` is the central class for managing the lifecycle of an API connection. It handles OAuth2 credential exchange, token refreshing, and provides the transport layer for all API clients.

### Session Initialization
The standard way to initialize a global session is via the `GsSession.use()` method:

```python
from gs_quant.session import GsSession, Environment

GsSession.use(
    Environment.PROD,
    client_id='YOUR_CLIENT_ID',
    client_secret='YOUR_CLIENT_SECRET',
    application='my-analytics-app'
)
```

### Internal Implementation
When a session is initialized, it configures a `CustomHttpAdapter` [gs_quant/session.py:63-83]() which uses a specialized `ssl_context` to handle secure connections and certificate verification via `certifi` [gs_quant/session.py:76-76]().

The session exposes two interfaces for making requests:
1.  **Synchronous**: Accessible via `GsSession.current.sync` (returns `_SyncSessionAPI`) [gs_quant/session.py:91-186]().
2.  **Asynchronous**: Accessible via `GsSession.current.async_` (returns `_AsyncSessionAPI`) [gs_quant/session.py:188-285]().

### Request Flow Diagram
The following diagram illustrates how a high-level API call (e.g., `GsCountryApi`) flows through the `GsSession` transport layer.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "GsCountryApi"
    participant Session as "GsSession (current)"
    participant Sync as "_SyncSessionAPI"
    participant Auth as "OAuth2 Handler"
    participant GS as "Goldman Sachs API"

    User->>API: get_country('US')
    API->>Session: current.sync.get('/countries/US')
    Session->>Sync: get(...)
    Sync->>Session: _get(...)
    Note over Session: Check Token Validity
    alt Token Expired
        Session->>Auth: _authenticate()
        Auth->>GS: POST /as/token.oauth2
        GS-->>Auth: Access Token
    end
    Session->>GS: GET /v1/countries/US (with Bearer Token)
    GS-->>Session: JSON Response
    Session-->>User: Country Object (Deserialized)
```

Sources: [gs_quant/session.py:91-285](), [gs_quant/api/gs/countries.py:36-38]()

## Development and Test Suite

### Running Tests
The project uses `pytest` for its test suite. Tests are located in the `gs_quant/test` directory.

To run the tests locally:
```bash
export PYTHONPATH=.
pytest gs_quant/test
```

The CI/CD pipeline runs tests against multiple Python versions (e.g., Python 3.10) using a RHEL8-based image [ .gitlab-ci.yml:31-33]().

### Code Style
The project follows **PEP 8** standards [CONTRIBUTING.md:55-56](). 
*   **Copyright Headers**: Every modified file must contain the Apache 2.0 header and a copyright line [CONTRIBUTING.md:34-38]().
*   **DCO**: Contributors must submit a Developer Certificate of Origin (DCO) before their first pull request [CONTRIBUTING.md:59-82]().

Sources: [CONTRIBUTING.md:25-56](), [.gitlab-ci.yml:31-47]()

## CI/CD and Publishing Workflow

The library uses GitLab CI for automated testing and publishing.

### Pipeline Stages
1.  **test**: Executes the `pytest` suite [ .gitlab-ci.yml:16-16]().
2.  **clmscan**: Scans for license compliance and security vulnerabilities [ .gitlab-ci.yml:17-17]().
3.  **etch_upload**: Handles the publishing of artifacts to internal and external repositories [ .gitlab-ci.yml:18-18]().

### Internal vs External Publishing
Internal builds are published to a private PyPI mirror at `pypi.site.gs.com` [ .gitlab-ci.yml:11-12](). External releases are pushed to PyPI after passing internal compliance checks.

Sources: [.gitlab-ci.yml:1-47]()

## MCP Server and Skills (Experimental)

`gs-quant` now includes an experimental Model Context Protocol (MCP) server that exposes quantitative tools to LLM agents.

### Server Setup
The server can be started using the `gs_quant.mcp` module. It supports two authentication modes:
*   **local**: Uses a single set of credentials for all requests [gs_quant/mcp/README.md:122-127]().
*   **passthrough**: Forwards user authentication (cookies/JWT) from the client [gs_quant/mcp/README.md:136-148]().

```bash
python -m gs_quant.mcp server --auth local --client-id $ID --client-secret $SECRET
```

### Code Entity Association (MCP)
This diagram maps the MCP server concepts to the underlying code implementation.

```mermaid
graph TD
    subgraph "MCP Server (gs_quant.mcp)"
        CLI["__main__.py (Typer CLI)"]
        Config["McpServiceConfig (config.py)"]
        Server["FastMCP Server"]
        Middleware["Auth Middleware (middleware.py)"]
    end

    subgraph "Core Integration"
        Tools["mcp_tool (tools.py)"]
        Deps["depends_user_session (dependencies.py)"]
        Sess["GsSession (session.py)"]
    end

    CLI --> Config
    CLI --> Server
    Server --> Middleware
    Middleware --> Sess
    Tools --> Deps
    Deps --> Sess
```

Sources: [gs_quant/mcp/README.md:1-150](), [gs_quant/mcp/__main__.py:91-153](), [gs_quant/mcp/dependencies.py:1-20]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/target/assets.py](gs_quant/target/assets.py)
- [gs_quant/target/common.py](gs_quant/target/common.py)
- [gs_quant/target/data.py](gs_quant/target/data.py)
- [gs_quant/target/indices.py](gs_quant/target/indices.py)
- [gs_quant/target/instrument.py](gs_quant/target/instrument.py)
- [gs_quant/target/monitor.py](gs_quant/target/monitor.py)
- [gs_quant/target/portfolios.py](gs_quant/target/portfolios.py)
- [gs_quant/target/reports.py](gs_quant/target/reports.py)
- [gs_quant/target/risk.py](gs_quant/target/risk.py)
- [gs_quant/target/trades.py](gs_quant/target/trades.py)
- [setup.py](setup.py)

</details>



This page provides a map of the four foundational infrastructure layers in gs-quant: **session management**, **GS API clients**, **target data models**, and **serialization**. These layers compose to form the backbone on which all higher-level features — instruments, portfolios, risk calculations, backtesting — are built.

For details on individual layers, see the child pages:
- [Session Management](#3.1) — `GsSession` initialization, authentication, HTTP methods
- [Data Access and APIs](#3.2) — `GsDataApi`, `GsAssetApi`, `GsPortfolioApi`, and other API clients
- [Data Models and Enums](#3.3) — `Base`, `EnumBase`, common enumerations, instrument definitions
- [JSON Serialization](#3.4) — `JSONEncoder`, `json_convertors`, `dataclass_json` integration

For financial instruments and markets built on top of these layers, see [Financial Instruments and Markets](#4).

---

## Four-Layer Architecture

The following diagram shows the four layers and their composition, using the actual module paths and class names from the codebase.

**Diagram: Core Infrastructure Layers**

```mermaid
graph TD
    subgraph "Serialization (gs_quant/base.py, gs_quant/json_convertors.py)"
        JSONEncoder["JSONEncoder\n(json_encoder.py)"]
        json_convertors["json_convertors.py\nencode_date_or_str, decode_datetime\ndecode_instrument, dc_decode"]
        dataclasses_json["dataclasses_json\n(LetterCase.CAMEL, dataclass_json)"]
    end

    subgraph "Target Data Models (gs_quant/target/, gs_quant/base.py)"
        Base["Base (base.py)\nABC + dataclass"]
        EnumBase["EnumBase (base.py)\ncase-insensitive lookup"]
        CommonEnums["target/common.py\nAssetClass, AssetType\nCurrency, DayCountFraction\nBusinessDayConvention"]
        InstrumentModels["target/instrument.py\nBond, Cash, IRSwap\nFXOption, CommodSwapData"]
        TargetData["target/data.py\nDataQuery, DataSetEntity\nDataQueryResponse"]
        TargetRisk["target/risk.py\nRiskRequest, RiskPosition\nRiskRequestParameters"]
    end

    subgraph "GS API Clients (gs_quant/api/gs/)"
        GsDataApi["GsDataApi (api/gs/data.py)\nquery_data, get_market_data\nbuild_market_data_query"]
        GsAssetApi["GsAssetApi (api/gs/assets.py)\nget_many_assets\nmap_identifiers"]
        GsRiskApi["GsRiskApi (api/gs/risk.py)\ncalc, calc_multi, get_results"]
        GsPortfolioApi["GsPortfolioApi (api/gs/portfolios.py)\nget_portfolio, update_positions"]
        DataApi["DataApi (api/data.py)\nget_session()"]
    end

    subgraph "Session (gs_quant/session.py)"
        GsSession["GsSession\n_get, _post, _put, _delete\n_authenticate, use(), get()"]
        OAuth2Session["OAuth2Session\nclient_credentials flow"]
        PassThroughSession["PassThroughSession\nBearer token passthrough"]
        ContextBase["ContextBase (context_base.py)\nwith-statement support"]
    end

    ContextBase --> GsSession
    GsSession --> OAuth2Session
    GsSession --> PassThroughSession
    GsSession --> GsDataApi
    GsSession --> GsAssetApi
    GsSession --> GsRiskApi
    GsSession --> GsPortfolioApi
    DataApi --> GsDataApi
    Base --> CommonEnums
    Base --> InstrumentModels
    Base --> TargetData
    Base --> TargetRisk
    EnumBase --> CommonEnums
    json_convertors --> Base
    dataclasses_json --> Base
    GsDataApi --> TargetData
    GsRiskApi --> TargetRisk
    GsAssetApi --> CommonEnums
```

Sources: [gs_quant/session.py:56-186](), [gs_quant/base.py:160-236](), [gs_quant/api/gs/risk.py:46-90](), [gs_quant/target/common.py:26-78](), [gs_quant/target/instrument.py:26-126]()

---

## Layer Summaries

### 1. Session Layer

`GsSession` in [gs_quant/session.py:257-863]() is the single point of contact with the Marquee API. It:

- Reads environment configuration from `config.ini` via `Environment` enum ([gs_quant/session.py:56-61]()).
- Manages a `requests.Session` for synchronous calls and an `httpx.AsyncClient` for async ([gs_quant/session.py:34-40]()).
- Exposes internal `_get`, `_post`, `_put`, `_delete` methods used by the `_SyncSessionAPI` and `_AsyncSessionAPI` interfaces ([gs_quant/session.py:91-236]()).
- Implements the `ContextBase` protocol so it can be used as a Python context manager ([gs_quant/session.py:44]()).
- Stores the active session in `GsSession.current` via `GsSession.use()`.

The session layer also includes custom adapters like `CustomHttpAdapter` to handle specific SSL contexts and pool management ([gs_quant/session.py:63-83]()).

See [Session Management](#3.1) for full details.

---

### 2. GS API Client Layer

All GS API clients live under `gs_quant/api/gs/` and follow the same pattern: they are **class-method-only** classes (no instances) that call `cls.get_session()` — inherited from `ApiWithCustomSession` ([gs_quant/api/api_session.py]()) — to obtain the current `GsSession`, then delegate all HTTP work to `session.sync` or `session.async_`.

| Client Class | Module | Primary Responsibilities |
|---|---|---|
| `GsDataApi` | `api/gs/data.py` | Market data queries, dataset CRUD, coverage. |
| `GsAssetApi` | `api/gs/assets.py` | Asset lookup, identifier mapping. |
| `GsRiskApi` | `api/gs/risk.py` | Risk calc submission ([gs_quant/api/gs/risk.py:52-84]()), WebSocket/poll result retrieval ([gs_quant/api/gs/risk.py:92-183]()). |
| `GsPortfolioApi` | `api/gs/portfolios.py` | Portfolio/position management. |

`GsRiskApi` is notable for its implementation of `calc` and `calc_multi`, which handle the packaging of `RiskRequest` objects for the Marquee backend ([gs_quant/api/gs/risk.py:52-64]()).

See [Data Access and APIs](#3.2) for full details.

---

### 3. Target Data Model Layer

The `gs_quant/target/` directory contains **generated data model classes** that map directly to the Marquee API's JSON schemas. They all inherit from `Base` ([gs_quant/base.py:237-420]()).

**Diagram: Target Model Class Hierarchy**

```mermaid
classDiagram
    direction TB
    class Base {
        +from_dict(d) Base
        +to_dict() dict
        +to_json() str
        __getattr__()
        __setattr__()
    }
    class EnumBase {
        +_missing_(key) member
    }
    class InstrumentBase {
        <<abstract>>
    }
    class Instrument {
        "instrument/core.py"
        +resolve()
        +calc()
    }
    class AssetClass {
        "target/common.py"
        Cash, Equity, FX
    }
    class AssetType {
        "target/common.py"
        Bond, Swap, Cash
    }
    class Currency {
        "target/common.py"
    }
    class DataSetType {
        "target/data.py"
    }
    class RiskRequest {
        "gs_quant/risk/core.py"
    }
    class Bond {
        "target/instrument.py"
    }
    class Cash {
        "target/instrument.py"
    }

    Base <|-- InstrumentBase
    InstrumentBase <|-- Instrument
    Instrument <|-- Bond
    Instrument <|-- Cash
    Base <|-- RiskRequest
    EnumBase <|-- AssetClass
    EnumBase <|-- AssetType
    EnumBase <|-- Currency
```

Key conventions in the target model layer:

- Every class uses `@dataclass_json(letter_case=LetterCase.CAMEL)` for automatic camelCase JSON mapping ([gs_quant/target/common.py:22]()).
- `@handle_camel_case_args` (defined in `base.py`) normalises camelCase constructor kwargs to `snake_case` ([gs_quant/base.py:96-117]()).
- `field_metadata = config(exclude=exclude_none)` ensures `None` fields are omitted from serialization ([gs_quant/base.py:124]()).
- Enum classes mix in `EnumBase` ([gs_quant/base.py:160-179]()) for case-insensitive `_missing_` lookups.

See [Data Models and Enums](#3.3) for full details.

---

### 4. Serialization Layer

Serialization is handled by two cooperating modules:

| Module | Role |
|---|---|
| `gs_quant/json_encoder.py` | `JSONEncoder` subclass and `encode_default` hook ([gs_quant/session.py:46]()). |
| `gs_quant/json_convertors.py` | Individual encode/decode functions (e.g., `decode_instrument`, `encode_datetime`) wired into `dataclasses_json` field metadata ([gs_quant/base.py:37-52]()). |

The `Base` class imports and uses these converters directly to bridge generic JSON with complex financial types like instruments and dates ([gs_quant/base.py:37-52]()). `GsSession` utilizes these during its `_post` and `_get` cycles to ensure that outgoing `Base` objects are correctly encoded and incoming dictionaries are unpacked into typed objects.

See [JSON Serialization](#3.4) for full details.

---

## How the Layers Compose

The following diagram traces a complete request lifecycle from user code through all four layers.

**Diagram: Request Lifecycle**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PC as "PricingContext\n(markets/core.py)"
    participant RiskApi as "GsRiskApi\n(api/gs/risk.py)"
    participant Session as "GsSession\n(session.py)"
    participant MarqueeAPI as "Marquee REST API"
    participant TargetModel as "RiskRequest / Base\n(base.py)"
    participant Encoder as "JSONEncoder\n(json_encoder.py)"

    User->>PC: "with PricingContext(): instrument.calc(measure)"
    PC->>RiskApi: "calc(RiskRequest)"
    RiskApi->>Session: "_post('/risk/calculate', payload=RiskRequest)"
    Session->>Encoder: "json.dumps(payload, cls=JSONEncoder)"
    Session->>MarqueeAPI: "POST /v1/risk/calculate"
    MarqueeAPI-->>Session: "JSON response"
    Session->>TargetModel: "cls.from_dict(response)"
    TargetModel-->>RiskApi: "typed result object"
    RiskApi-->>PC: "ResultInfo (FloatWithInfo/DataFrameWithInfo)"
    PC-->>User: "Final Result"
```

Sources: [gs_quant/session.py:353-401](), [gs_quant/markets/core.py:80-152](), [gs_quant/api/gs/risk.py:67-84](), [gs_quant/risk/core.py:37-72]()

---

## Context Management

Both `GsSession` and `PricingContext` implement the **context protocol** by inheriting from `ContextBase` / `ContextBaseWithDefault`. This allows:

- **Thread-local current instance**: `GsSession.current` and `PricingContext.current` hold the active context per thread.
- **`with` block lifecycle**: `_on_enter` / `_on_exit` hooks manage resource initialization and teardown.
- **Pricing behavior control**: `PricingContext` allows users to toggle `is_async`, `is_batch`, and `use_cache` for risk calculations ([gs_quant/markets/core.py:85-103]()).

`GsSession.use()` is the standard way to set a persistent global session without a `with` block.

---

## Key Base Classes at a Glance

| Class | Module | Role |
|---|---|---|
| `ContextBase` | `gs_quant/context_base.py` | Thread-local current-context protocol. |
| `GsSession` | `gs_quant/session.py` | Auth, HTTP, env config ([gs_quant/session.py:257]()). |
| `Base` | `gs_quant/base.py` | Dataclass + JSON parent for all target models ([gs_quant/base.py:237]()). |
| `EnumBase` | `gs_quant/base.py` | Case-insensitive enum mixin ([gs_quant/base.py:160]()). |
| `RiskKey` | `gs_quant/base.py` | Named tuple identifying a risk calculation ([gs_quant/base.py:128]()). |
| `ResultInfo` | `gs_quant/risk/core.py` | Abstract base for risk calculation results ([gs_quant/risk/core.py:37]()). |
| `Instrument` | `gs_quant/instrument/core.py` | Base class for all priceable financial instruments ([gs_quant/instrument/core.py:44]()). |

Sources: [gs_quant/base.py:128-237](), [gs_quant/session.py:56-186](), [gs_quant/risk/core.py:37-155]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/config.ini](gs_quant/config.ini)
- [gs_quant/session.py](gs_quant/session.py)

</details>



This page documents `GsSession` and the related classes in [gs_quant/session.py](), which form the authentication and HTTP transport layer of gs-quant. Every API client in the library routes requests through a `GsSession` instance. For documentation on the API client classes that consume the session, see [3.2](). For serialization utilities that sit below the API layer, see [3.4]().

---

## Overview

`GsSession` is an abstract base class that wraps an authenticated `requests.Session` (and an optional `httpx.AsyncClient`). Subclasses implement `_authenticate()` for a specific credential type. The active session is stored as a context variable via the `ContextBase` mechanism, and all GS API clients call `GsSession.current` to obtain it.

**Session subclass hierarchy:**

```mermaid
classDiagram
    class "GsSession" {
        +domain: str
        +environment: Environment
        +api_version: str
        +application: str
        +init()
        +close()
        +use()$
        +get()$
        +_get()
        +_post()
        +_put()
        +_delete()
        +_connect_websocket()
        #_authenticate()
    }
    class "OAuth2Session" {
        +client_id: str
        +client_secret: str
        +scopes: tuple
        +auth_url: str
        #_authenticate()
    }
    class "PassThroughSession" {
        +token: str
        #_authenticate()
    }
    class "KerberosSession" {
        #_authenticate()
    }
    class "PassThroughGSSSOSession" {
        #_authenticate()
    }
    class "MQLoginSession" {
        +mq_login_token: str
        #_authenticate()
    }
    "GsSession" <|-- "OAuth2Session"
    "GsSession" <|-- "PassThroughSession"
    "GsSession" <|-- "MQLoginSession"
    "GsSession" <|-- "KerberosSession"
    "GsSession" <|-- "PassThroughGSSSOSession"
```

Sources: [gs_quant/session.py:114-1000]()

---

## Environment and Configuration

### `Environment` Enum

Defined at [gs_quant/session.py:56-60](), the `Environment` enum has three values:

| Value | Description |
|-------|-------------|
| `Environment.PROD` | Production (default) |
| `Environment.QA` | Quality assurance |
| `Environment.DEV` | Development / internal |

### `config.ini`

Each environment's endpoints are declared in [gs_quant/config.ini](). `GsSession._config_for_environment()` reads this file via `ConfigParser` and returns the section matching the environment name.

| Key | PROD | QA | DEV |
|-----|------|----|-----|
| `AppDomain` | `https://api.gs.com` | `https://api.marquee-qa.gs.com` | `https://api.marquee-dev-ext.web.gs.com` |
| `MdsDomainEast` | `https://us-east.data.gsapis.com` | `https://qa.us-east.data.gsapis.com` | `https://dev.us-east.data.gsapis.com` |
| `MdsWebDomain` | `https://data.gs.com` | `https://data-qa.gs.com` | `https://data-dev.gs.com` |
| `AuthURL` | `https://idfs.gs.com/as/token.oauth2` | `https://idfs-qa.gs.com/as/token.oauth2` | `https://idfs-dev.nimbus.gs.com:9031/as/token.oauth2` |
| `MarqueeWebDomain` | `https://marquee.gs.com` | `https://marquee-qa.gs.com` | `https://marquee-dev.web.gs.com` |

### `Domain` Constants

The `Domain` class ([gs_quant/session.py:85-89]()) exposes three string constants that map to keys in `config.ini`:

| Constant | Config Key | Purpose |
|----------|-----------|---------|
| `Domain.APP` | `AppDomain` | Primary Marquee API |
| `Domain.MDS_US_EAST` | `MdsDomainEast` | US East market data service |
| `Domain.MDS_WEB` | `MdsWebDomain` | Web-facing market data |

Sources: [gs_quant/config.ini:1-27](), [gs_quant/session.py:56-89]()

---

## Session Initialization

### `GsSession.__init__`

[gs_quant/session.py:114-150]()

Key constructor parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `domain` | required | URL string or `Environment` |
| `environment` | `None` | Resolved to `Environment` enum |
| `api_version` | `'v1'` | Prepended to all paths |
| `application` | `'gs-quant'` | Sent as `X-Application` header |
| `verify` | `True` | TLS certificate verification |
| `http_adapter` | `None` | Custom `HTTPAdapter`; defaults to `CustomHttpAdapter` on OpenSSL ≥ 3 |
| `proxies` | `None` | Passed to both `requests` and `httpx` |
| `redirect_to_mds` | `False` | Route certain dataset queries to the MDS domain |

### `GsSession.init()`

[gs_quant/session.py:208-220]()

Creates the underlying `requests.Session`, mounts the HTTP adapter, sets `X-Application` and `X-Version` headers, then calls `_authenticate()`. If the `domain` was `Domain.APP`, also posts an initialization event to the activity service.

### `GsSession.close()`

[gs_quant/session.py:222-233]()

Closes the synchronous session (unless a shared adapter is present) and awaits closure of the async `httpx.AsyncClient`.

### Lifecycle as a Context Manager

`GsSession` inherits `ContextBase`, so it can be used with `with` or `async with`. On entering a context, `init()` is called if the session is not already active; on exit, the session is cleared if it was created during the `with` block.

```mermaid
sequenceDiagram
    participant "user code"
    participant "GsSession.__enter__/_on_enter"
    participant "GsSession.init"
    participant "_authenticate"
    participant "requests.Session"
    "user code"->>+"GsSession.__enter__/_on_enter": enter context
    "GsSession.__enter__/_on_enter"->>"GsSession.init": if _session is None
    "GsSession.init"->>"requests.Session": create + mount adapter
    "GsSession.init"->>"_authenticate": obtain credentials
    "_authenticate"-->>"requests.Session": set Authorization header
    "GsSession.init"-->>"GsSession.__enter__/_on_enter": session ready
    "GsSession.__enter__/_on_enter"-->-"user code": context entered
    "user code"->>"GsSession.__enter__/_on_enter": exit context
    "GsSession.__enter__/_on_enter"->>"requests.Session": set _session = None
```

Sources: [gs_quant/session.py:170-207]()

---

## Authentication

### `GsSession.Scopes` Enum

Defined at [gs_quant/session.py:93-112](). Represents OAuth2 scopes. `Scopes.get_default()` returns the four read scopes always included in an OAuth2 request:

- `read_content`
- `read_product_data`
- `read_financial_data`
- `read_user_profile`

Additional scopes such as `modify_financial_data`, `run_analytics`, or `execute_trades` can be passed explicitly to `GsSession.get()` or `GsSession.use()`.

### `OAuth2Session._authenticate()`

[gs_quant/session.py:898-910]()

Posts `grant_type=client_credentials` with `client_id`, `client_secret`, and `scope` to the environment's `AuthURL`. On success, extracts `access_token` and sets `Authorization: Bearer <token>` in the session headers.

The `_authenticate` method on `GsSession` is decorated with `@backoff.on_exception` and `@backoff.on_predicate` ([gs_quant/session.py:152-155]()), automatically retrying with exponential back-off on HTTP errors or 5xx responses (up to 5 tries, factor 2).

### `PassThroughSession._authenticate()`

[gs_quant/session.py:956-957]()

Simply sets `Authorization: Bearer <token>` using a caller-supplied token string. No external call is made.

### `KerberosSession` / `PassThroughGSSSOSession`

[gs_quant/session.py:963-999]()

Available only when the optional `gs_quant_auth` package is installed. Uses Kerberos/GSSSO tickets. `_headers()` returns a `GSSSO` cookie for WebSocket connections.

### `MQLoginSession`

Uses a Marquee login token. Available when the appropriate auth library is installed; falls back to raising `MqUninitialisedError` otherwise.

### Authentication flow diagram

```mermaid
flowchart TD
    A["GsSession.get() or GsSession.use()"]
    B{"client_id\nprovided?"}
    C{"token\nprovided?"}
    D{"is_gssso?"}
    E{"is_marquee_login?"}
    F["OAuth2Session\n(client_credentials grant)"]
    G["PassThroughGSSSOSession\n(requires gs_quant_auth)"]
    H["MQLoginSession"]
    I["PassThroughSession\n(bearer token)"]
    J["MQLoginSession\n(default fallback)"]

    A --> B
    B -- "Yes" --> F
    B -- "No" --> C
    C -- "Yes" --> D
    D -- "Yes" --> G
    D -- "No" --> E
    E -- "Yes" --> H
    E -- "No" --> I
    C -- "No" --> J
```

Sources: [gs_quant/session.py:776-859]()

---

## Setting the Global Session: `GsSession.use()` and `GsSession.get()`

### `GsSession.get()`

[gs_quant/session.py:776-859]()

A class method that constructs and returns (but does not activate) the correct subclass instance based on credentials supplied. Useful for testing or managing multiple sessions.

### `GsSession.use()`

[gs_quant/session.py:719-750]()

The canonical way to initialize the library. Calls `GsSession.get()` internally, then calls `init()` on the result, and finally assigns it to `GsSession.current`. All API clients read `GsSession.current` when making requests.

```python
# Typical initialization pattern
GsSession.use(Environment.PROD, client_id='...', client_secret='...')
```

Relevant parameters:

| Parameter | Description |
|-----------|-------------|
| `environment_or_domain` | `Environment` enum or raw URL string |
| `client_id` / `client_secret` | OAuth2 credentials |
| `scopes` | Extra scopes beyond the default four |
| `api_version` | Defaults to `'v1'` |
| `application` | Reported in `X-Application` header |
| `http_adapter` | Custom `HTTPAdapter` |
| `use_mds` | Route to `Domain.MDS_US_EAST` instead of `Domain.APP` |
| `domain` | Override the domain constant (`Domain.APP`, `Domain.MDS_US_EAST`, etc.) |

Sources: [gs_quant/session.py:719-750](), [gs_quant/session.py:776-859]()

---

## HTTP Adapter and SSL

### `CustomHttpAdapter`

[gs_quant/session.py:63-82]()

A subclass of `requests.adapters.HTTPAdapter`. When OpenSSL ≥ 3.0 is detected, `GsSession.__init__` automatically uses `CustomHttpAdapter` instead of the default adapter.

It creates a singleton `ssl.SSLContext` (`ssl.PROTOCOL_TLS_CLIENT`) with:
- `check_hostname = False`
- `verify_mode = 0`
- `OP_LEGACY_SERVER_CONNECT` flag set
- Certificates loaded from `certifi`

The same context is reused for async (`httpx.AsyncClient`) and WebSocket connections.

Sources: [gs_quant/session.py:63-82](), [gs_quant/session.py:140-146]()

---

## HTTP Request Methods

### Synchronous Methods

The synchronous methods are accessible via `GsSession.current.sync` ([gs_quant/session.py:91-186]()) and are thin wrappers around the private `__request()` method ([gs_quant/session.py:353-401]()):

| Method | HTTP Verb | Typical Use |
|--------|-----------|-------------|
| `_get(path, payload, ...)` | GET | Read resources; params as query string |
| `_post(path, payload, ...)` | POST | Create or query (with body) |
| `_put(path, payload, ...)` | PUT | Update resources |
| `_delete(path, payload, ...)` | DELETE | Remove resources |

All methods share parameters:

| Parameter | Description |
|-----------|-------------|
| `path` | API path (e.g. `/data/datasets/...`) |
| `payload` | `dict`, `Base`, `pd.DataFrame`, `bytes`, or `str` |
| `request_headers` | Extra headers dict merged into session headers |
| `cls` | If provided, results are deserialized using `cls.from_dict()` |
| `include_version` | Whether to prepend `api_version` to the path (default `True`) |
| `timeout` | Request timeout in seconds (default 65) |
| `return_request_id` | If `True`, returns `(result, request_id)` tuple |
| `domain` | Override the session domain for this request |

### Async Methods

Every synchronous method has an `async` counterpart (`_get_async`, `_post_async`, `_put_async`, `_delete_async`) accessible via `GsSession.current.async_` ([gs_quant/session.py:188-254]()) that uses the `httpx.AsyncClient` stored in `_session_async`. The async client is lazily initialized by `_init_async()` ([gs_quant/session.py:183-190]()).

### Request Construction: `_build_request_params()`

[gs_quant/session.py:262-325]()

Handles serialization and header construction:

- **GET / DELETE without body**: payload becomes query string parameters.
- **POST / PUT (or GET/DELETE with `use_body=True`)**: payload is serialized to JSON via `JSONEncoder`, or to MessagePack via `msgpack.dumps` when `Content-Type: application/x-msgpack` is set.
- Injects OpenTelemetry tracing headers when a span is active (see [7.4]()).

### Response Parsing: `_parse_response()`

[gs_quant/session.py:327-351]()

- On non-2xx status: raises an error via `error_builder()` (producing `MqRequestError`, `MqAuthenticationError`, etc.).
- On `application/x-msgpack`: unpacks with `msgpack.unpackb`.
- On `application/json`: parses with `json.loads`.
- If `cls` is supplied and the response contains a `results` key, each item is unpacked using `GsSession.__unpack()`.

### 401 Re-authentication

If a request returns HTTP 401, `__request()` calls `_authenticate()` and retries once (with `try_auth=False` to prevent infinite loops). This handles expired tokens transparently.

```mermaid
sequenceDiagram
    participant "API Client"
    participant "_get/_post/etc"
    participant "__request"
    participant "requests.Session"
    participant "_authenticate"
    "API Client"->>"_get/_post/etc": call with path + payload
    "_get/_post/etc"->>"__request": delegate
    "__request"->>"requests.Session": HTTP request
    "requests.Session"-->>"__request": response
    alt "status == 401"
        "__request"->>"_authenticate": refresh token
        "__request"->>"__request": retry with try_auth=False
        "__request"->>"requests.Session": HTTP request (retry)
        "requests.Session"-->>"__request": response
    end
    "__request"->>"__request": _parse_response()
    "__request"-->>"API Client": parsed result / exception
```

Sources: [gs_quant/session.py:353-401](), [gs_quant/session.py:454-636]()

---

## WebSocket Support

### `_connect_websocket()`

[gs_quant/session.py:638-687]()

An async context manager that opens a WebSocket connection using the `websockets` library. The URL is constructed by replacing the `https` scheme with `ws` (or using a supplied domain). Session credentials are passed as extra headers via `_headers()`:

- `OAuth2Session._headers()` returns `[('Authorization', 'Bearer ...')]`
- `KerberosSession._headers()` returns `[('Cookie', 'GSSSO=...')]`

WebSocket connections use the same `CustomHttpAdapter.ssl_context()` for TLS.

Tracing headers are injected into the WebSocket handshake when a span is active.

Sources: [gs_quant/session.py:638-690]()

---

## URL Construction

### `_build_url()`

[gs_quant/session.py:256-259]()

```
url = domain + ('/' + api_version if include_version else '') + path
```

The `domain` defaults to `self.domain` (set during construction), but individual request methods accept a `domain` override for routing specific calls to MDS or web domains.

### MDS Domain Routing

`_get_mds_domain()` ([gs_quant/session.py:692-705]()) and `_get_web_domain()` ([gs_quant/session.py:707-709]()) resolve the correct alternative domain by reading `config.ini`. These are used by `GsDataApi` when `redirect_to_mds=True` is set on the session.

---

## Interaction with API Clients

All GS API client classes (e.g., `GsRiskApi`, `GsPortfolioApi`) call `get_session()` (which typically resolves to `GsSession.current`) to get the active session, then invoke its sync or async methods.

**Example: GsRiskApi Data Flow**

`GsRiskApi._exec` ([gs_quant/api/gs/risk.py:67-84]()) uses the synchronous session to post risk calculation requests.

```mermaid
flowchart LR
    A["GsRiskApi.calc()"]
    B["GsRiskApi._exec()"]
    C["GsSession.current.sync.post()"]
    D["GsSession._post()"]
    E["GsSession.__request()"]
    F["requests.Session.request()"]
    G["Marquee Risk API"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> F
    F --> E
    E --> D
    D --> C
    C --> B
    B --> A
```

Sources: [gs_quant/api/gs/risk.py:67-84](), [gs_quant/session.py:119-139](), [gs_quant/session.py:353-401]()

---

## Error Types

Raised by `error_builder()` called from `_parse_response()`:

| Error Class | Condition |
|-------------|-----------|
| `MqAuthenticationError` | HTTP 401 (on retry) |
| `MqRequestError` | Other 4xx / 5xx HTTP errors |
| `MqUninitialisedError` | Session not set up before calling API |
| `MqError` | General library error (e.g., invalid method) |

Sources: [gs_quant/session.py:45](), [gs_quant/session.py:327-351](), [gs_quant/session.py:383-400]()

---

# Page: Data Access and APIs

# Data Access and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/data.py](gs_quant/api/data.py)
- [gs_quant/api/gs/data.py](gs_quant/api/gs/data.py)
- [gs_quant/api/gs/portfolios.py](gs_quant/api/gs/portfolios.py)
- [gs_quant/api/utils.py](gs_quant/api/utils.py)
- [gs_quant/test/timeseries/test_measures.py](gs_quant/test/timeseries/test_measures.py)
- [gs_quant/test/timeseries/test_measures_rates.py](gs_quant/test/timeseries/test_measures_rates.py)
- [gs_quant/test/tracing/__init__.py](gs_quant/test/tracing/__init__.py)
- [gs_quant/timeseries/measures.py](gs_quant/timeseries/measures.py)
- [gs_quant/timeseries/measures_rates.py](gs_quant/timeseries/measures_rates.py)

</details>



This document covers the data access infrastructure and API systems in `gs-quant`, including session management, market data retrieval, asset master interfaces, and the delegation of HTTP calls through `GsSession`.

## System Overview

The data access system follows a layered architecture where specialized API clients provide high-level methods for specific domains (Assets, Data, Portfolios) while delegating the underlying network communication and authentication to a centralized session layer.

### Core API Client Hierarchy

```mermaid
graph TD
    subgraph "Application Layer"
        TimeSeries["TimeSeries Measures"]
        Markets["Markets/Securities"]
    end

    subgraph "API Client Layer"
        GsDataApi["GsDataApi"]
        GsAssetApi["GsAssetApi"]
        GsPortfolioApi["GsPortfolioApi"]
        GsSecurityMasterApi["GsSecurityMasterApi"]
        GsCountryApi["GsCountryApi"]
    end

    subgraph "Session & Transport"
        GsSession["GsSession.current"]
        HttpSync["GsSession.sync (HTTP Methods)"]
    end

    TimeSeries --> GsDataApi
    Markets --> GsAssetApi
    Markets --> GsSecurityMasterApi
    
    GsDataApi --> GsSession
    GsAssetApi --> GsSession
    GsPortfolioApi --> GsSession
    GsSecurityMasterApi --> GsSession
    GsCountryApi --> GsSession
    
    GsSession --> HttpSync
```

Sources: [gs_quant/api/gs/data.py:33-47](), [gs_quant/api/gs/portfolios.py:40-43](), [gs_quant/api/gs/assets.py:30-35](), [gs_quant/timeseries/measures.py:30-33]()

## Core API Clients

### GsDataApi
`GsDataApi` is the primary interface for retrieving time-series and market data. It implements the `DataApi` interface and manages complex query patterns including real-time and historical data.

- **Query Types**: Supports an extensive range of financial data types via the `QueryType` enum, including `IMPLIED_VOLATILITY`, `SWAP_RATE`, `ES_SCORE`, and `FACTOR_EXPOSURE` [gs_quant/api/gs/data.py:52-190]().
- **Pagination**: Handles data retrieval across large datasets, often utilizing `limit` parameters and batching responses [gs_quant/api/gs/data.py:271-316]().
- **Caching**: Implements `ApiRequestCache` to store and reuse responses based on a hash of the URL and payload [gs_quant/api/gs/data.py:193-222]().

### GsPortfolioApi
Manages the lifecycle of portfolios and their constituent positions.
- **CRUD Operations**: Provides methods like `get_portfolios`, `create_portfolio`, `update_portfolio`, and `delete_portfolio` [gs_quant/api/gs/portfolios.py:46-90]().
- **Position Management**: Retrieves historical and latest positions via `get_positions` and `get_latest_positions` [gs_quant/api/gs/portfolios.py:101-175]().
- **Resilience**: Uses `@backoff` decorators to handle `MqRateLimitedError` and `MqTimeoutError` [gs_quant/api/gs/portfolios.py:99-100]().

### GsAssetApi & GsSecurityMasterApi
These clients provide access to the Goldman Sachs Asset Master.
- **Asset Resolution**: `GsAssetApi.map_identifiers` translates between various identifier types (RIC, BBID, ISIN) and internal GS IDs [gs_quant/api/gs/assets.py:35-43]().
- **Temporal References**: Supports temporal cross-references to track asset identifiers over time [gs_quant/api/gs/assets.py:35-40]().

Sources: [gs_quant/api/gs/data.py:52-316](), [gs_quant/api/gs/portfolios.py:40-175](), [gs_quant/api/gs/assets.py:30-45]()

## Common Request Patterns and Delegation

All API clients inherit from `ApiWithCustomSession` or interact with `GsSession.current`. They do not implement HTTP logic directly; instead, they call `GsSession.current.sync` methods.

### Request Delegation Flow

```mermaid
sequenceDiagram
    participant Client as GsPortfolioApi
    participant Session as GsSession.current
    participant Auth as OAuth2/Kerberos
    participant Remote as Marquee API

    Client->>Session: sync.get("/portfolios/{id}")
    Session->>Auth: Ensure Valid Token
    Auth-->>Session: Bearer Token
    Session->>Remote: HTTP GET /portfolios/{id} (Auth Header)
    Remote-->>Session: JSON Response
    Session-->>Client: Parsed Dataclass/Dict
```

Sources: [gs_quant/api/gs/portfolios.py:64-65](), [gs_quant/api/gs/data.py:271-285](), [gs_quant/api/api_session.py:25-30]()

### Pagination and Batching
Clients like `GsDataApi` and `GsPortfolioApi` handle pagination by providing a `limit` parameter and processing `totalResults` fields from the API responses.

| Method | Pagination Mechanism | Source |
| :--- | :--- | :--- |
| `GsPortfolioApi.get_portfolios` | Uses `limit` and `offset` query params | [gs_quant/api/gs/portfolios.py:46-61]() |
| `GsDataApi.query_data` | Handles batch responses via `MDAPIDataBatchResponse` | [gs_quant/api/gs/data.py:271-316]() |

## Implementation Detail: ThreadPoolManager

For high-throughput data access, `gs-quant` utilizes a `ThreadPoolManager` to parallelize API calls while maintaining the correct session and data context across threads.

- **Context Propagation**: The `__run` method ensures that `GsSession.current`, `DataContext.current`, and the active `Tracer` span are injected into the worker thread [gs_quant/api/utils.py:72-76]().
- **Async Execution**: `run_async` submits multiple tasks to a `ThreadPoolExecutor` and aggregates results [gs_quant/api/utils.py:55-70]().

Sources: [gs_quant/api/utils.py:48-77](), [gs_quant/timeseries/measures.py:33-33]()

## Data Conversion and Mapping

The API layer frequently interacts with the `timeseries` module to convert raw API responses into analysis-ready formats.

- **Rates Conversion**: `TdapiRatesDefaultsProvider` maps currencies to default benchmark rates and floating rate options for swaptions [gs_quant/timeseries/measures_rates.py:145-175]().
- **Asset Normalization**: Functions like `currency_to_default_ois_asset` use `GsAssetApi` to resolve specific instrument IDs required for rates data queries [gs_quant/timeseries/measures.py:186-204]().

Sources: [gs_quant/timeseries/measures_rates.py:145-175](), [gs_quant/timeseries/measures.py:186-204](), [gs_quant/test/timeseries/test_measures.py:186-204]()

---

# Page: Data Models and Enums

# Data Models and Enums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/common.py](gs_quant/common.py)
- [gs_quant/risk/measures.py](gs_quant/risk/measures.py)
- [gs_quant/target/assets.py](gs_quant/target/assets.py)
- [gs_quant/target/common.py](gs_quant/target/common.py)
- [gs_quant/target/data.py](gs_quant/target/data.py)
- [gs_quant/target/indices.py](gs_quant/target/indices.py)
- [gs_quant/target/instrument.py](gs_quant/target/instrument.py)
- [gs_quant/target/measures.py](gs_quant/target/measures.py)
- [gs_quant/target/monitor.py](gs_quant/target/monitor.py)
- [gs_quant/target/portfolios.py](gs_quant/target/portfolios.py)
- [gs_quant/target/reports.py](gs_quant/target/reports.py)
- [gs_quant/target/risk.py](gs_quant/target/risk.py)
- [gs_quant/target/trades.py](gs_quant/target/trades.py)
- [gs_quant/test/timeseries/test_technicals.py](gs_quant/test/timeseries/test_technicals.py)
- [gs_quant/timeseries/technicals.py](gs_quant/timeseries/technicals.py)

</details>



## Purpose and Scope

This document describes the core data models and enumeration types used throughout the `gs-quant` library. These components form the foundation of the type system that enables consistent representation of financial instruments, market data, risk calculations, and other essential elements in the codebase. For information about data access mechanisms, see page 3.2. For JSON serialization of these types, see page 3.4.

## Module Layout

The data model layer lives primarily in `gs_quant/target/` and the top-level `gs_quant/common.py`.

| File | Purpose |
|---|---|
| `gs_quant/target/common.py` | Enumerations and shared dataclasses used across all domains |
| `gs_quant/target/instrument.py` | Concrete instrument classes (IRSwap, FXOption, Bond, etc.) |
| `gs_quant/target/risk.py` | Risk-related enums and analytics response types |
| `gs_quant/target/data.py` | Data query and dataset definition structures |
| `gs_quant/target/assets.py` | Asset metadata and classification structures |
| `gs_quant/target/reports.py` | Report types, statuses, and job structures |
| `gs_quant/target/indices.py` | Basket and index construction structures |
| `gs_quant/target/measures.py` | `RiskMeasure` subclasses with typed parameter support |
| `gs_quant/common.py` | Re-exports `target/common.py`, overrides `PayReceive`, defines `RiskMeasure` and `ParameterisedRiskMeasure` |

All target modules begin with `from gs_quant.base import *`, which brings in the base classes (`Base`, `EnumBase`, `DictBase`, `RiskMeasureParameter`, and common decorators).

## Base Class System

All structured data classes in `gs_quant/target/` inherit from a small set of base classes imported from `gs_quant.base`.

**Base classes (from `gs_quant/base.py`):**

| Class | Role |
|---|---|
| `Base` | Root class for all structured data models; provides `as_dict()` / `from_dict()` via `dataclasses_json` |
| `EnumBase` | Mixin for all enumerations; pairs with Python `Enum` |
| `DictBase` | Untyped dictionary wrapper for free-form JSON fields |
| `RiskMeasureParameter` | Base for typed parameter objects attached to `ParameterisedRiskMeasure` |

Instrument definitions additionally import `Instrument` from `gs_quant.instrument.core`.

**Diagram: Base class relationships**

```mermaid
classDiagram
    class Base {
        +as_dict()
        +from_dict()
    }
    class EnumBase {
    }
    class DictBase {
    }
    class RiskMeasureParameter {
        +parameter_type: str
        +as_dict()
    }
    class Instrument["Instrument\n(gs_quant/instrument/core.py)"] {
        +asset_class: AssetClass
        +type_: AssetType
        +name: str
    }
    class Bond["Bond\n(gs_quant/target/instrument.py)"] {
        +buy_sell: BuySell
        +identifier: str
        +settlement_currency: Currency
    }
    class Cash["Cash\n(gs_quant/target/instrument.py)"] {
        +currency: Currency
        +payment_date: date
        +notional_amount: Union[float, str]
    }
    class RiskMeasure["RiskMeasure\n(gs_quant/common.py)"] {
        +measure_type: RiskMeasureType
        +asset_class: AssetClass
        +unit: RiskMeasureUnit
        +parameters: RiskMeasureParameter
        +pricing_context
    }
    class ParameterisedRiskMeasure["ParameterisedRiskMeasure\n(gs_quant/common.py)"] {
        +parameters: RiskMeasureParameter
        +parameter_is_empty()
    }

    Enum <|-- EnumBase
    Base <|-- Instrument
    Instrument <|-- Bond
    Instrument <|-- Cash
    Base <|-- RiskMeasure
    RiskMeasure <|-- ParameterisedRiskMeasure
```

Sources: [gs_quant/target/common.py:17-25](), [gs_quant/target/instrument.py:17-24](), [gs_quant/common.py:61-116](), [gs_quant/target/instrument.py:81-102]()

## Enumeration System

All enumerations follow the same pattern: they inherit from both `EnumBase` and Python's `Enum`. The string value of each member is what appears in JSON serialization.

**Diagram: Enum taxonomy by domain**

```mermaid
graph TD
    subgraph "gs_quant/target/common.py"
        AssetClass["AssetClass\n(Cash, Equity, Rates, FX, Credit, ...)"]
        AssetType["AssetType\n(Bond, Option, Swap, Future, FXForward, ...)"]
        Currency["Currency\n(ISO 4217 + exchange modifiers)"]
        DayCountFraction["DayCountFraction\n(ACT/360, 30/360, ACT/ACT ISDA, ...)"]
        BusinessDayConvention["BusinessDayConvention\n(Following, Modified Following, ...)"]
        BuySell["BuySell\n(Buy, Sell)"]
        OptionType["OptionType\n(Call, Put)"]
        AccrualConvention["AccrualConvention\n(Adjusted, Unadjusted)"]
        CountryCode["CountryCode\n(ISO country codes)"]
    end
    subgraph "gs_quant/target/risk.py"
        FactorRiskTableMode["FactorRiskTableMode\n(Exposure, ZScore, Pnl, Mctr)"]
        OptimizationType["OptimizationType\n(APEX)"]
        RiskViewsUnit["RiskViewsUnit\n(Notional, Percent)"]
        ShockUnit["ShockUnit\n(percent, standardDeviation)"]
    end
    subgraph "gs_quant/target/reports.py"
        ReportType["ReportType\n(Portfolio Factor Risk, ...)"]
        ReportStatus["ReportStatus\n(new, executing, done, error, ...)"]
        PositionSourceType["PositionSourceType\n(Portfolio, Asset, Backtest, ...)"]
    end
    subgraph "gs_quant/target/indices.py"
        ApprovalStatus["ApprovalStatus\n(Draft, Submitted, Approved, ...)"]
    end
```

Sources: [gs_quant/target/common.py:26-1008](), [gs_quant/target/risk.py:26-87](), [gs_quant/target/reports.py:26-109](), [gs_quant/target/indices.py:26-101]()

### Key Enumerations Reference

#### Asset Classification

`AssetClass` [gs_quant/target/common.py:55-77]() categorizes assets at a broad level. Its values are used as the `asset_class` field on every instrument definition.

| Member | Wire Value |
|---|---|
| `Cash` | `"Cash"` |
| `Commod` | `"Commod"` |
| `Credit` | `"Credit"` |
| `Equity` | `"Equity"` |
| `FX` | `"FX"` |
| `Rates` | `"Rates"` |
| `Cross_Asset` | `"Cross Asset"` |
| `Digital_Asset` | `"Digital Asset"` |

`AssetType` [gs_quant/target/common.py:99-263]() lists the product-level categorization. Each concrete instrument class hardcodes its `type_` field to one of these values using `field(init=False, default=AssetType.Bond, ...)` [gs_quant/target/instrument.py:89]().

#### Market Conventions

| Enum | File | Description |
|---|---|---|
| `DayCountFraction` | `target/common.py` | `ACT/360`, `ACT/365 (Fixed)`, `ACT/ACT ISDA`, `30/360`, etc. |
| `BusinessDayConvention` | `target/common.py` | `Following`, `Modified Following`, `Previous`, `Unadjusted` |
| `AccrualConvention` | `target/common.py` | `Adjusted`, `Unadjusted` [gs_quant/target/common.py:26-30]() |

Sources: [gs_quant/target/common.py:26-53](), [gs_quant/target/common.py:1035-1047]()

#### Trading and Rates

- `BuySell` [gs_quant/target/common.py:316-321](): `Buy` / `Sell`.
- `PayReceive` [gs_quant/common.py:46-58](): `Pay` / `Rec` / `Straddle`. The `gs_quant/common.py` version overrides `_missing_` to accept `"receive"` and `"receiver"` as aliases for `Rec`.
- `PositionType` [gs_quant/common.py:28-37](): `OPEN`, `CLOSE`, `ANY`.

#### Currency

`Currency` [gs_quant/target/common.py:664-1008]() covers ISO 4217 codes plus exchange-specific modifiers such as `GBp` (pence).

## Dataclass Conventions

Every structured data model in `gs_quant/target/` uses the same three-decorator stack on top of a dataclass:

```python
@handle_camel_case_args
@dataclass_json(letter_case=LetterCase.CAMEL)
@dataclass(unsafe_hash=True, repr=False)
class SomeModel(Base):
    ...
```

- `@dataclass_json(letter_case=LetterCase.CAMEL)` [gs_quant/target/instrument.py:27]() — enables automatic camelCase ↔ snake_case conversion.
- `@handle_camel_case_args` [gs_quant/target/instrument.py:26]() — allows passing camelCase keyword arguments to the constructor.
- `@dataclass(unsafe_hash=True, repr=False)` [gs_quant/target/instrument.py:28]() — enables hashing and suppresses default repr.

### Field Metadata Helpers

Fields use standard metadata configurations for serialization:

| Metadata | Usage |
|---|---|
| `field_metadata` | Standard field serialization. |
| `name_metadata` | The `name` field; omitted from serialization if `None` [gs_quant/target/instrument.py:33](). |
| `config(field_name='type', exclude=exclude_none)` | Renames `type_` → `"type"` and excludes `None` values [gs_quant/target/instrument.py:32](). |

Sources: [gs_quant/target/instrument.py:26-33](), [gs_quant/target/data.py:86-96]()

## Instrument Data Models

All instrument classes live in `gs_quant/target/instrument.py` and inherit from `Instrument`.

**Diagram: Instrument class hierarchy (selected)**

```mermaid
classDiagram
    class Instrument["Instrument\n(gs_quant/instrument/core.py)"] {
        +asset_class: AssetClass
        +type_: AssetType
        +name: str
    }
    class Bond["Bond\n(gs_quant/target/instrument.py)"] {
        +buy_sell: BuySell
        +identifier: str
        +identifier_type: UnderlierType
        +size: float
        +settlement_currency: Currency
        +asset_class = Cross_Asset
        +type_ = Bond
    }
    class Cash["Cash\n(gs_quant/target/instrument.py)"] {
        +currency: Currency
        +notional_amount: Union[float, str]
        +payment_date: date
        +asset_class = Cash
        +type_ = Cash
    }
    class CommodIndexSwap["CommodIndexSwap\n(gs_quant/target/instrument.py)"] {
        +index: str
        +quantity: Union[float, str]
        +effective_date: Union[date, str]
        +asset_class = Commodity
        +type_ = IndexSwap
    }

    Instrument <|-- Bond
    Instrument <|-- Cash
    Instrument <|-- CommodIndexSwap
```

Sources: [gs_quant/target/instrument.py:81-126]()

## RiskMeasure and ParameterisedRiskMeasure

Risk measure types describe what quantity to calculate on a portfolio or instrument.

### `RiskMeasure` (`gs_quant/common.py`)

`RiskMeasure` [gs_quant/common.py:61-83]() extends the generated `__RiskMeasure` class from `target/common.py` with:
- `__lt__` [gs_quant/common.py:62-74](): Comparison for sorting.
- `pricing_context` [gs_quant/common.py:79-83](): Returns `PricingContext.current`.

### `ParameterisedRiskMeasure` (`gs_quant/common.py`)

`ParameterisedRiskMeasure` [gs_quant/common.py:86-116]() extends `RiskMeasure` to support an attached `RiskMeasureParameter`. This allows a single measure type (e.g. `IRDelta`) to be instantiated with different parameter sets.

### Typed Measure Subclasses (`gs_quant/target/measures.py`)

`gs_quant/target/measures.py` defines convenience subclasses that add a strongly-typed `__call__` method:

| Class | Parameter Type | Exposed Property |
|---|---|---|
| `RiskMeasureWithCurrencyParameter` | `CurrencyParameter` | `.currency` [gs_quant/target/measures.py:28]() |
| `RiskMeasureWithFiniteDifferenceParameter` | `FiniteDifferenceParameter` | `.bump_size`, `.currency`, etc. [gs_quant/target/measures.py:170-175]() |
| `RiskMeasureWithStringParameter` | `StringParameter` | `.string` [gs_quant/target/measures.py:143]() |

The `__call__` implementation [gs_quant/target/measures.py:31-46]() clones the measure and applies the new parameter.

**Diagram: RiskMeasure class hierarchy**

```mermaid
classDiagram
    class RiskMeasureBase["__RiskMeasure\n(gs_quant/target/common.py)"] {
        +measure_type: RiskMeasureType
        +asset_class: AssetClass
        +parameters: RiskMeasureParameter
    }
    class RiskMeasure["RiskMeasure\n(gs_quant/common.py)"] {
        +pricing_context
        +__lt__()
    }
    class ParameterisedRiskMeasure["ParameterisedRiskMeasure\n(gs_quant/common.py)"] {
        +parameter_is_empty()
    }
    class RiskMeasureWithCurrencyParameter["RiskMeasureWithCurrencyParameter\n(gs_quant/target/measures.py)"] {
        +currency
        +__call__(currency, name)
    }

    RiskMeasureBase <|-- RiskMeasure
    RiskMeasure <|-- ParameterisedRiskMeasure
    ParameterisedRiskMeasure <|-- RiskMeasureWithCurrencyParameter
```

Sources: [gs_quant/common.py:61-116](), [gs_quant/target/measures.py:26-220]()

## Import Structure

`gs_quant/common.py` is the primary public entry point for enums and common types.

**Diagram: Import flow for common types**

```mermaid
graph LR
    base["gs_quant/base.py\n(Base, EnumBase, DictBase)"]
    targetcommon["gs_quant/target/common.py\n(AssetClass, Currency, RiskMeasure)"]
    common["gs_quant/common.py\n(re-exports target/common.*,\ndefines ParameterisedRiskMeasure)"]
    instrument_py["gs_quant/target/instrument.py\n(Bond, Cash, IRSwap)"]
    measures_py["gs_quant/target/measures.py\n(RiskMeasureWithCurrencyParameter)"]
    user["User Code /\nAPI Clients"]

    base --> targetcommon
    base --> instrument_py
    targetcommon --> common
    common --> instrument_py
    common --> measures_py
    common --> user
    instrument_py --> user
    measures_py --> user
```

Sources: [gs_quant/common.py:17-21](), [gs_quant/target/instrument.py:17-23](), [gs_quant/target/measures.py:20-23]()

## Summary

The `gs-quant` data models and enumerations form a comprehensive type system for representing financial concepts. By using Python's modern features like enums and dataclasses, `gs-quant` ensures type safety and consistency across the library.

Sources: [gs_quant/target/common.py](), [gs_quant/target/instrument.py](), [gs_quant/target/data.py]()

---

# Page: JSON Serialization

# JSON Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/analytics/core/query_helpers.py](gs_quant/analytics/core/query_helpers.py)
- [gs_quant/analytics/datagrid/datagrid.py](gs_quant/analytics/datagrid/datagrid.py)
- [gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/generic_datatype_encoders.py](gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/generic_datatype_encoders.py)
- [gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py](gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py)
- [gs_quant/api/gs/backtests_xasset/request.py](gs_quant/api/gs/backtests_xasset/request.py)
- [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py](gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py)
- [gs_quant/backtests/backtest_utils.py](gs_quant/backtests/backtest_utils.py)
- [gs_quant/json_convertors.py](gs_quant/json_convertors.py)
- [gs_quant/json_convertors_common.py](gs_quant/json_convertors_common.py)
- [gs_quant/json_encoder.py](gs_quant/json_encoder.py)
- [gs_quant/test/api/backtests_xasset/json_encoders/test_response_encoders.py](gs_quant/test/api/backtests_xasset/json_encoders/test_response_encoders.py)

</details>



## Purpose and Scope

This page documents the JSON serialization infrastructure in `gs_quant/json_convertors.py`, which provides encode/decode functions for Python types that do not have native JSON representations — primarily `datetime.date`, `datetime.datetime`, `pandas.Series`, `Instrument`, and `Portfolio` objects. These converters are wired into the `dataclasses-json` framework used throughout the `target/` data model layer and the cross-asset backtesting API.

This page also describes the `DataGrid` analytics component ([gs_quant/analytics/datagrid/datagrid.py]()), which builds on these utilities to persist and retrieve structured grid definitions.

## Design Overview

All target data model classes are Python `dataclass`es decorated with `@dataclass_json` from the `dataclasses-json` library. `json_convertors.py` extends this by supplying **custom encoder/decoder callables** for field types that `dataclasses-json` cannot handle natively.

**Serialization flow:**

```mermaid
flowchart LR
    pyobj["Python Object\n(date, Instrument, Series, ...)"]
    jsonstr["JSON string / dict"]

    pyobj -->|"encoder function\ne.g. encode_date_or_str"| jsonstr
    jsonstr -->|"decoder function\ne.g. decode_optional_date"| pyobj
```

The encoder/decoder pairs are registered per field using `dataclasses_json.config(encoder=..., decoder=...)`. Two pre-built `config` objects are exported for common use:

| Config object | Encoder | Decoder |
|---|---|---|
| `optional_date_config` | `encode_date_or_str` | `decode_optional_date` |
| `optional_datetime_config` | `optional_to_isodatetime` | `optional_from_isodatetime` |

Sources: [gs_quant/json_convertors.py:134-135]()

## Date and Time Converters

### Supported Input Formats

`decode_optional_date` accepts any of the following string formats, trying each in order until one succeeds:

| Format | Example |
|---|---|
| `%Y-%m-%d` | `2020-07-28` |
| `%d%b%y` | `28Jul20` |
| `%d%b%Y` | `28Jul2020` |
| `%d-%b-%y` | `28-Jul-20` |
| `%d/%m/%Y` | `28/07/2020` |

A special case exists in `decode_date_or_str`: if the incoming value is a `float`, it is treated as an Excel serial date (applying the Excel 1900 leap-year bug correction), enabling direct round-tripping from Excel-origin data.

Sources: [gs_quant/json_convertors.py:27-33](), [gs_quant/json_convertors.py:176-191]()

### Function Reference

```mermaid
graph TD
    subgraph "Date Functions (json_convertors.py)"
        eod["encode_date_or_str(value)\n→ isoformat or passthrough"]
        dod["decode_optional_date(value)\n→ dt.date or None"]
        dos["decode_date_or_str(value)\n→ dt.date or str (tenor)\nor Excel float"]
        ddt["decode_date_tuple(blob)\n→ tuple of dt.date"]
        edt["encode_date_tuple(values)\n→ tuple of str"]
        did["decode_iso_date_or_datetime(value)\n→ dt.date, dt.datetime, or tuple"]
    end

    subgraph "Datetime Functions (json_convertors.py)"
        edt2["encode_datetime(value)\n→ ISO 8601 with 'Z' suffix"]
        ddt2["decode_datetime(value)\n→ dt.datetime\n(handles int epoch ms, str ISO)"]
        ofi["optional_from_isodatetime(datetime)\n→ dt.datetime or None"]
        oti["optional_to_isodatetime(datetime)\n→ ISO string with 'Z' suffix"]
    end

    subgraph "Time Functions (json_convertors.py)"
        dot["decode_optional_time(value)\n→ dt.time or None"]
        eot["encode_optional_time(value)\n→ str or None"]
    end
```

Sources: [gs_quant/json_convertors.py:38-132](), [gs_quant/json_convertors.py:194-210]()

### Datetime Encoding Rules

`encode_datetime` always appends `'Z'` when the `datetime` object has no `tzinfo`, making the UTC assumption explicit. For timezone-aware objects it emits the offset. The milliseconds are truncated to 3 digits.

`decode_datetime` accepts three input forms:

- `None` → `None`
- `int` → interprets as Unix milliseconds, calls `dt.datetime.fromtimestamp(value / 1000)`
- `str` → calls `isoparse` after truncating sub-second precision beyond 6 digits (Python's `isoparse` limit)

Sources: [gs_quant/json_convertors.py:194-210]()

## Instrument and Portfolio Converters

Instrument and portfolio serialization requires dispatching on type at decode time because the wire format is a plain `dict` that must be reconstructed into the correct Python class.

**Encode/decode graph:**

```mermaid
flowchart TD
    subgraph "Encode path"
        eni["encode_named_instrument(obj)"]
        enp["encode_named_portfolio(obj)"]
        asd["obj.as_dict()"]
        eni -->|"obj is Portfolio"| enp
        eni -->|"obj is Instrument"| asd
        enp -->|"recurse"| eni
    end

    subgraph "Decode path"
        dni["decode_named_instrument(value)"]
        dnp["decode_named_portfolio(value)"]
        di["decode_instrument(value)"]
        ifd["Instrument.from_dict(value)"]
        pfd["Portfolio(instruments, name=...)"]
        di --> ifd
        dni -->|"has 'portfolio_name' key"| dnp
        dni -->|"is list or tuple"| dni
        dni -->|"plain dict"| ifd
        dnp --> pfd
    end
```

- `decode_instrument` — decodes a single instrument dict, delegating to `Instrument.from_dict`.
- `decode_named_instrument` — handles lists, nested `Portfolio` dicts (identified by the `portfolio_name` key), or plain instrument dicts.
- `encode_named_portfolio` — serializes a `Portfolio` as `{'portfolio_name': ..., 'instruments': [...]}`.

Sources: [gs_quant/json_convertors.py:228-261]()

## pandas Series Converters

`encode_pandas_series` converts a `pd.Series` to a plain dict. If the index consists of `dt.date` or `dt.datetime` keys, they are converted to ISO 8601 strings first.

`decode_pandas_series` reverses this: each key is passed through `decode_iso_date_or_datetime`, which dispatches to either `decode_optional_date` (10-character strings) or `optional_from_isodatetime` (longer strings).

Sources: [gs_quant/json_convertors.py:264-273]()

## Dict-Keyed Converters

Several helper functions handle the common pattern of JSON objects whose keys are date strings (since JSON only allows string keys in objects):

| Function | Description |
|---|---|
| `decode_dict_date_key(value)` | `{str: any}` → `{dt.date: any}` |
| `decode_dict_date_key_or_float(value)` | Dispatches to `decode_dict_date_key` or `decode_float_or_str` based on input type |
| `decode_dict_dict_date_key(value)` | Nested dict with inner date keys |
| `decode_dict_date_value(value)` | `{any: str}` → `{any: dt.date}` |

Sources: [gs_quant/json_convertors.py:138-162]()

## Numeric and Timedelta Converters

`decode_float_or_str` normalizes numeric fields that may arrive as `int`, `float`, or a string like `'ATM'` (a strike shorthand). It attempts `float(value)` on strings and falls back to returning the string verbatim on `ValueError`.

`parse_timedelta` converts strings like `'15m'`, `'1h30m'`, or numeric strings into `datetime.timedelta` objects. It uses a strict pattern for intraday intervals.

Sources: [gs_quant/json_convertors.py:211-225](), [gs_quant/backtests/backtest_utils.py:167-204]()

## The `dc_decode` Factory

`dc_decode` is a factory function that generates a decoder capable of deserializing a polymorphic field — one where the correct class to instantiate depends on a discriminator field in the incoming dict.

**How it works:**

```mermaid
flowchart LR
    call["dc_decode(*classes,\nname_field='class_type',\nallow_missing=False)"]
    gdt["_get_dc_type(cls, name_field, allow_missing)\n→ reads cls.class_type default value"]
    map["type_to_cls_map: Dict[str, type]"]
    vd["_value_decoder(type_to_cls_map)\n→ decode_value closure"]
    dv["decode_value(value)\n→ dispatches on value['class_type']\n→ calls cls.from_dict(value)"]

    call --> gdt
    gdt --> map
    map --> vd
    vd --> dv
```

**Steps:**

1. `dc_decode` accepts one or more dataclass types.
2. For each type it calls `_get_dc_type`, which introspects the class's field named `class_type` (or the configured `name_field`) and reads its `default` value.
3. A `type_to_cls_map` dict is built: `{discriminator_string: dataclass_type}`.
4. The returned closure handles recursive decoding of lists/tuples and dispatches dicts to the appropriate `cls.from_dict(value)`.

Sources: [gs_quant/json_convertors.py:323-366]()

## Risk Measure Converters

`gs_quant/json_convertors_common.py` provides specialized logic for serializing `RiskMeasure` and `ParameterisedRiskMeasure` objects.

- `encode_risk_measure`: Converts a measure to a camelCase dict, including its parameters if present.
- `decode_risk_measure`: Attempts to resolve a measure by name from `gs_quant.risk`. If the name is absent, it attempts lookup by `assetClass` and `measureType` from `gs_quant.target.measures`.

Sources: [gs_quant/json_convertors_common.py:36-129]()

## DataGrid: Serialization in Practice

`DataGrid` ([gs_quant/analytics/datagrid/datagrid.py]()) is a major consumer of these utilities in the analytics layer. It is a structured grid of rows (entities) and columns (processors) that can be persisted to the Marquee `/data/grids` API.

**Lifecycle and serialization points:**

```mermaid
sequenceDiagram
    participant "User Code" as user
    participant "DataGrid" as dg
    participant "GsSession" as sess
    participant "Marquee API (/data/grids)" as api

    user->>dg: "DataGrid(name, rows, columns)"
    user->>dg: "datagrid.save()"
    dg->>dg: "as_dict() → plain dict"
    dg->>dg: "__as_json() → json.dumps(as_dict())"
    dg->>sess: "_post('/data/grids', json_str)"
    sess->>api: "HTTP POST"
    api-->>sess: "response dict with 'id'"
    sess-->>dg: "response dict"
    dg->>dg: "DataGrid.from_dict(response)"
    dg-->>user: "id string"
```

### `as_dict` / `from_dict`

`DataGrid.as_dict` produces a plain Python dict with a `parameters` sub-object containing `rows`, `columns`, `primaryColumnIndex`, `pollingTime`, and optionally `sorts`, `filters`, `multiColumnGroups`.

`DataGrid.from_dict` reconstructs a `DataGrid` from a response dict. It delegates row reconstruction to `row_from_dict` and column reconstruction to `DataColumn.from_dict`.

Sources: [gs_quant/analytics/datagrid/datagrid.py:589-648](), [gs_quant/analytics/datagrid/datagrid.py:698-699]()

## Summary: Converter Reference Table

| Function | Input type(s) | Output type | Notes |
|---|---|---|---|
| `encode_date_or_str` | `dt.date` or `str` | `str` | ISO format |
| `decode_optional_date` | `str`, `None`, `dt.date` | `dt.date` or `None` | Tries 5 formats |
| `decode_date_or_str` | `str`, `float`, `dt.date` | `dt.date` or `str` | Float = Excel serial |
| `encode_datetime` | `dt.datetime` | `str` | Appends `Z` if naive |
| `decode_datetime` | `int`, `str`, `None` | `dt.datetime` | Int = Unix ms |
| `encode_pandas_series` | `pd.Series` | `dict` | Date/datetime keys → ISO strings |
| `decode_instrument` | `dict` or `None` | `Instrument` or `None` | Calls `Instrument.from_dict` |
| `dc_decode(*classes)` | — | decoder closure | Polymorphic dispatch |

Sources: [gs_quant/json_convertors.py:38-366]()

---

# Page: Financial Instruments and Markets

# Financial Instruments and Markets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/assets.py](gs_quant/api/gs/assets.py)
- [gs_quant/datetime/time.py](gs_quant/datetime/time.py)
- [gs_quant/documentation/09_security_master/Security Master SDK.ipynb](gs_quant/documentation/09_security_master/Security Master SDK.ipynb)
- [gs_quant/documentation/09_security_master/Security Master.ipynb](gs_quant/documentation/09_security_master/Security Master.ipynb)
- [gs_quant/markets/baskets.py](gs_quant/markets/baskets.py)
- [gs_quant/markets/indices_utils.py](gs_quant/markets/indices_utils.py)
- [gs_quant/markets/portfolio.py](gs_quant/markets/portfolio.py)
- [gs_quant/markets/position_set.py](gs_quant/markets/position_set.py)
- [gs_quant/markets/securities.py](gs_quant/markets/securities.py)
- [gs_quant/risk/results.py](gs_quant/risk/results.py)
- [gs_quant/test/datetime_/test_time.py](gs_quant/test/datetime_/test_time.py)
- [gs_quant/test/markets/test_portfolio.py](gs_quant/test/markets/test_portfolio.py)
- [gs_quant/test/markets/test_securities.py](gs_quant/test/markets/test_securities.py)
- [gs_quant/test/timeseries/test_measures_factset.py](gs_quant/test/timeseries/test_measures_factset.py)
- [gs_quant/timeseries/measures_factset.py](gs_quant/timeseries/measures_factset.py)

</details>



This page describes the financial instrument abstractions, asset classification system, security lookup interfaces, and portfolio constructs available in gs-quant. It covers how assets are identified, typed, and organized into portfolios, and how instrument definitions are structured.

For pricing and risk calculation using these instruments, see [Risk Management](#5). For custom equity basket creation and lifecycle management, see [Baskets](#4.3). For portfolio reporting and factor risk, see [Portfolio Management](#4.2).

---

## Overview

The financial instruments and markets subsystem sits between the raw API layer and the risk/analytics engines. It provides:

- A shared **asset classification vocabulary** (`AssetClass`, `AssetType`, `Currency`) used across the entire library.
- An **`Asset` class hierarchy** for resolving, identifying, and querying securities.
- A **`SecurityMaster`** interface for looking up securities by any identifier type.
- A **`Portfolio`** container that holds priceable instruments and connects to Marquee portfolios.
- A large library of typed **instrument dataclasses** (e.g. `IRSwap`, `EqOption`, `FXForward`) that flow through the risk calculation pipeline.

**Component Map**

```mermaid
graph TD
    subgraph "gs_quant/target/common.py"
        AssetClass["AssetClass (enum)"]
        AssetType_t["AssetType (enum)"]
        Currency["Currency (enum)"]
        DayCountFraction["DayCountFraction (enum)"]
        BuySell["BuySell (enum)"]
    end

    subgraph "gs_quant/markets/securities.py"
        Asset["Asset (ABC)"]
        SecMasterAsset["SecMasterAsset"]
        SecurityMaster["SecurityMaster"]
        AssetIdentifier["AssetIdentifier (enum)"]
        SecurityIdentifier["SecurityIdentifier (enum)"]
        AssetType_s["AssetType (enum)"]
        ExchangeCode["ExchangeCode (enum)"]
    end

    subgraph "gs_quant/markets/portfolio.py"
        Portfolio["Portfolio"]
    end

    subgraph "gs_quant/instrument/instrument.py"
        Instrument["Instrument (base)"]
    end

    AssetClass --> Asset
    AssetType_t --> Asset
    Asset --> SecMasterAsset
    SecurityMaster --> Asset
    SecurityMaster --> SecMasterAsset
    AssetIdentifier --> SecurityMaster
    SecurityIdentifier --> SecMasterAsset
    Instrument --> Portfolio
    Asset --> Portfolio
```

Sources: [gs_quant/markets/securities.py:57-260](), [gs_quant/markets/portfolio.py:46-75](), [gs_quant/api/gs/assets.py:36-45]()

---

## Asset Classification System

All assets in gs-quant are described by a combination of core enumerations defined in `gs_quant/common.py`.

### `AssetClass`

Broad categorization of the asset. Used to route pricing logic and data queries.

| Value | Description |
|---|---|
| `Equity` | Single stocks, ETFs, indices, baskets |
| `Rates` | Interest rate products |
| `FX` | FX crosses, forwards, options |
| `Credit` | Credit default swaps, bonds |
| `Commod` | Commodity derivatives |
| `Cash` | Cash instruments |

Sources: [gs_quant/markets/securities.py:40-40]()

### `AssetType`

Fine-grained product type within an asset class. The `AssetType` enum in `gs_quant/markets/securities.py` provides a securities-focused vocabulary:

| Value | Meaning |
|---|---|
| `STOCK` | Single Stock |
| `INDEX` | Equity index |
| `CUSTOM_BASKET` | Programmatically managed basket |
| `RESEARCH_BASKET` | GS Investment Research basket |
| `ETF` | Exchange-traded fund |
| `SWAP` | Interest rate swap |
| `FUTURE` | Listed future |
| `OPTION` | Option |

Sources: [gs_quant/markets/securities.py:68-205]()

### `Currency`

ISO 4217 currency codes used throughout instrument definitions, portfolio creation, and pricing.

Sources: [gs_quant/markets/securities.py:40-40]()

---

## Asset Hierarchy

**Class hierarchy: Asset resolution**

```mermaid
classDiagram
    class Entity {
        +id_: str
        +EntityType entity_type
    }
    class Asset {
        +id_: str
        +AssetClass asset_class
        +str name
        +str exchange
        +str currency
        +get_marquee_id() str
        +get_identifiers(as_of) dict
        +get_identifier(id_type, as_of) str
        +get_type() AssetType
    }
    class SecMasterAsset {
        +AssetType __asset_type
        +get_type() AssetType
        +get_marquee_id() str
        +get_identifier(id_type, as_of) str
    }
    class SecurityMaster {
        +get_asset(id_value, id_type, ...) Asset
        +get_many_assets(id_type, id_values, ...) list
        +map(identifiers, ...) DataFrame
        +search(query, ...) list
    }

    Entity <|-- Asset
    Asset <|-- SecMasterAsset
    SecurityMaster ..> Asset : "returns"
```

Sources: [gs_quant/markets/securities.py:260-1000]()

### `Asset` (Abstract Base Class)

`Asset` is the abstract base class for all securities. It provides:

- **`get_identifiers(as_of)`** — returns a `dict` of all known identifier values (TICKER, ISIN, CUSIP, etc.) at the given date.
- **`get_identifier(id_type, as_of)`** — returns a single identifier value for a given `AssetIdentifier` enum member.
- **`get_type()`** — returns the asset category (e.g., STOCK, INDEX).

Sources: [gs_quant/markets/securities.py:260-646]()

### `SecurityMaster`

The `SecurityMaster` class is the main entry point for resolving assets. It interfaces with `GsAssetApi` or `GsSecurityMasterApi` depending on the configured source.

| Method | Description |
|---|---|
| `get_asset(id_value, id_type, ...)` | Resolve a single asset |
| `get_many_assets(id_type, id_values)` | Resolve multiple assets |
| `map(identifiers, ...)` | Map between identifier types |
| `search(query, ...)` | Text search across the security universe |

Sources: [gs_quant/markets/securities.py:870-1100]()

---

## Asset Identifiers

### `AssetIdentifier` — Marquee Asset Service

Used for identifying assets within the Marquee ecosystem.

| Member | String Value | Description |
|---|---|---|
| `MARQUEE_ID` | `"MQID"` | Internal Marquee ID |
| `REUTERS_ID` | `"RIC"` | Reuters Instrument Code |
| `BLOOMBERG_ID` | `"BBID"` | Bloomberg ID + exchange |
| `CUSIP` | `"CUSIP"` | CUSIP code |
| `ISIN` | `"ISIN"` | ISIN |
| `TICKER` | `"TICKER"` | Exchange ticker |

Sources: [gs_quant/markets/securities.py:211-230]()

---

## Portfolio and Position Management

The library provides high-level constructs for managing collections of assets and instruments.

### `Portfolio`

`Portfolio` in `gs_quant/markets/portfolio.py` is the primary container for instruments. It can hold `Instrument` instances and nested `Portfolio` instances.

- **`calc(measures)`** — executes risk calculations across all contained instruments via `PricingContext`.
- **`save(overwrite=False)`** — persists the portfolio and its positions to Marquee via `GsPortfolioApi`.
- **`from_asset_id(asset_id)`** — constructs a portfolio by fetching positions from an existing Marquee asset (like a Basket).

Sources: [gs_quant/markets/portfolio.py:46-400]()

### `PositionSet` and `Position`

Used to define the composition of a portfolio or basket at a specific point in time.

- **`Position`** — Represents a single holding, identified by an asset ID or external identifier, with an associated weight, quantity, or notional.
- **`PositionSet`** — A collection of `Position` objects, often used for rebalancing workflows or historical composition tracking.

Sources: [gs_quant/markets/position_set.py:64-220](), [gs_quant/markets/position_set.py:351-400]()

---

## Baskets

The `Basket` class (extending `Asset`) allows for the creation and management of custom equity baskets.

- **`create()`** — Initializes a new basket on Marquee with a specific composition and methodology.
- **`rebalance()`** — Updates the basket's composition using a `PositionSet`.
- **`get_details()`** — Retrieves metadata, including return type, weighting strategy, and publication parameters.

For details, see [Baskets](#4.3).

Sources: [gs_quant/markets/baskets.py:108-200]()

---

## End-to-End Asset and Portfolio Flow

```mermaid
sequenceDiagram
    participant User
    participant SecurityMaster
    participant GsAssetApi
    participant Portfolio
    participant GsRiskApi

    User->>SecurityMaster: get_asset('GS', AssetIdentifier.TICKER)
    SecurityMaster->>GsAssetApi: query asset by ticker
    GsAssetApi-->>SecurityMaster: GsAsset data
    SecurityMaster-->>User: Asset instance

    User->>Portfolio: Portfolio([Instrument1, Instrument2])
    User->>Portfolio: calc(DollarPrice)
    Portfolio->>GsRiskApi: RiskRequest(instruments)
    GsRiskApi-->>Portfolio: PortfolioRiskResult
    Portfolio-->>User: Results (e.g. Pandas Series/DataFrame)
```

Sources: [gs_quant/markets/securities.py:870-1100](), [gs_quant/markets/portfolio.py:46-400]()

---

# Page: Securities and Asset Management

# Securities and Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [gs_quant/api/gs/plots.py](gs_quant/api/gs/plots.py)
- [gs_quant/api/gs/secmaster.py](gs_quant/api/gs/secmaster.py)
- [gs_quant/datetime/time.py](gs_quant/datetime/time.py)
- [gs_quant/documentation/09_security_master/Security Master SDK.ipynb](gs_quant/documentation/09_security_master/Security Master SDK.ipynb)
- [gs_quant/documentation/09_security_master/Security Master.ipynb](gs_quant/documentation/09_security_master/Security Master.ipynb)
- [gs_quant/markets/securities.py](gs_quant/markets/securities.py)
- [gs_quant/target/secmaster.py](gs_quant/target/secmaster.py)
- [gs_quant/target/workflow_quote.py](gs_quant/target/workflow_quote.py)
- [gs_quant/test/datetime_/test_time.py](gs_quant/test/datetime_/test_time.py)
- [gs_quant/test/markets/test_securities.py](gs_quant/test/markets/test_securities.py)
- [gs_quant/test/timeseries/test_measures_factset.py](gs_quant/test/timeseries/test_measures_factset.py)
- [gs_quant/timeseries/measures_factset.py](gs_quant/timeseries/measures_factset.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



This document covers the securities and asset management system within gs-quant, including the SecurityMaster interface, asset class hierarchies, asset identification systems, and security reference data management. This system provides the foundational building blocks for working with financial instruments and their reference data.

For information about portfolio management and position handling, see [Portfolio Management](#4.2). For risk calculation and analysis workflows, see [Risk Management](#5).

## Asset Class Hierarchy

The securities system is built around a hierarchical object-oriented design with `Asset` as the base class for all financial securities and instruments.

### Core Asset Architecture

Title: Asset Class Hierarchy
```mermaid
classDiagram
    class Asset {
        +get_marquee_id()
        +get_identifiers()
        +get_identifier()
        +get_data_series()
        +get_type()
    }
    
    class SecMasterAsset {
        +get_marquee_id()
        +get_identifiers()
        +__load_identifiers()
        +__is_validate_range()
    }
    
    class Stock {
        +get_type() AssetType.STOCK
        +get_currency()
        +get_thematic_beta()
    }
    
    class Cross {
        +get_type() AssetType.CROSS
    }
    
    class Future {
        +get_type() AssetType.FUTURE
        +get_currency()
    }
    
    class Currency {
        +get_type() AssetType.CURRENCY
    }
    
    class Rate {
        +get_type() AssetType.RATE
    }
    
    Asset <|-- SecMasterAsset
    Asset <|-- Stock
    Asset <|-- Cross
    Asset <|-- Future
    Asset <|-- Currency
    Asset <|-- Rate
```

**Asset Base Class Structure**
Sources: [gs_quant/markets/securities.py:256-584]()

The `Asset` class provides core functionality for all financial instruments including identifier management, data retrieval, and market data access. Each concrete asset type implements the abstract `get_type()` method to specify its asset type classification. [gs_quant/markets/securities.py:256-584]()

### `SecurityMaster` vs Asset Service Sources

The system supports two data source modes, selected via `SecurityMaster.set_source(SecurityMasterSource)`: [gs_quant/markets/securities.py:1082-1270]()

Title: Asset source routing by SecurityMasterSource
```mermaid
graph TD
    SM["SecurityMaster\n(gs_quant/markets/securities.py)"] --> |"ASSET_SERVICE (default)"| GsAssetApi["GsAssetApi\n(gs_quant/api/gs/assets.py)"]
    SM --> |"SECURITY_MASTER"| GsSecurityMasterApi["GsSecurityMasterApi\n(gs_quant/api/gs/secmaster.py)"]

    GsAssetApi --> AssetSubclasses["Stock / Cross / Future / Currency / Rate / etc."]
    GsSecurityMasterApi --> SecMasterAsset["SecMasterAsset\n(gs_quant/markets/securities.py)"]

    AssetSubclasses --> |"id_type: AssetIdentifier"| AssetIdentifier_enum["AssetIdentifier enum"]
    SecMasterAsset --> |"id_type: SecurityIdentifier"| SecurityIdentifier_enum["SecurityIdentifier enum"]
```

- When using `ASSET_SERVICE`, lookups accept `AssetIdentifier` values (e.g., `MARQUEE_ID`, `REUTERS_ID`, `BLOOMBERG_ID`, `TICKER`). [gs_quant/markets/securities.py:211-235]()
- When using `SECURITY_MASTER`, lookups accept `SecurityIdentifier` values (e.g., `GSID`, `RIC`, `BBID`, `CUSIP`, `ISIN`, `ASSET_ID`). [gs_quant/markets/securities.py:237-243]()

Sources: [gs_quant/markets/securities.py:211-243](), [gs_quant/test/markets/test_securities.py:207-224]()

## Asset Identification System

The system provides comprehensive asset identification through multiple identifier types and temporal identifier management.

### Identifier Types and Enumerations

Title: Identifier Type Mapping
```mermaid
graph LR
    AssetIdentifier["AssetIdentifier Enum"] --> MARQUEE_ID["MARQUEE_ID<br/>MA4B66MW5E27UAHKG34"]
    AssetIdentifier --> REUTERS_ID["REUTERS_ID<br/>GS.N"]
    AssetIdentifier --> BLOOMBERG_ID["BLOOMBERG_ID<br/>GS UN"]
    AssetIdentifier --> CUSIP["CUSIP<br/>38141G104"]
    AssetIdentifier --> ISIN["ISIN<br/>US38141G1040"]
    AssetIdentifier --> TICKER["TICKER<br/>GS"]
    
    SecurityIdentifier["SecurityIdentifier Enum"] --> GSID["GSID"]
    SecurityIdentifier --> RIC["RIC"]
    SecurityIdentifier --> BBID["BBID"]
    SecurityIdentifier --> ASSET_ID["ASSET_ID"]
```

**Identifier Management**
Sources: [gs_quant/markets/securities.py:211-243](), [gs_quant/markets/securities.py:285-341]()

### Temporal Identifier Resolution

The system handles identifier changes over time through temporal cross-reference (xref) data: [gs_quant/markets/securities.py:330-341]()

Title: Temporal Identifier Resolution Process
```mermaid
sequenceDiagram
    participant Client
    participant Asset
    participant GsAssetApi
    participant XRefData["Temporal XRef Data"]
    
    Client->>Asset: get_identifier(CUSIP, as_of=date)
    Asset->>GsAssetApi: get_asset_xrefs(marquee_id)
    GsAssetApi->>XRefData: retrieve temporal data
    XRefData-->>GsAssetApi: xref records with date ranges
    GsAssetApi-->>Asset: temporal xref data
    Asset->>Asset: filter by as_of date
    Asset-->>Client: identifier value
```

Sources: [gs_quant/markets/securities.py:330-341](), [gs_quant/api/gs/assets.py:334-341]()

## SecurityMaster Interface

The asset lookup system has two layers. `SecurityMaster` in `gs_quant/markets/securities.py` is the high-level interface used by application code; `GsSecurityMasterApi` in `gs_quant/api/gs/secmaster.py` is the lower-level API client that makes HTTP calls via `GsSession`. [gs_quant/api/gs/secmaster.py:98-154]()

A `SecurityMasterSource` enum controls which backend `SecurityMaster` routes to: [gs_quant/markets/securities.py:1082-1270]()

- `SecurityMasterSource.ASSET_SERVICE` — uses `GsAssetApi`, returns standard `Asset` subclasses (`Stock`, `Cross`, etc.)
- `SecurityMasterSource.SECURITY_MASTER` — uses `GsSecurityMasterApi`, returns `SecMasterAsset` instances

Sources: [gs_quant/markets/securities.py:1082-1270](), [gs_quant/test/markets/test_securities.py:207-224]()

### Two-Layer Architecture

Title: SecurityMaster API Client Interaction
```mermaid
graph TD
    ClientCode["Client Code"] --> SM["SecurityMaster\n(gs_quant/markets/securities.py)"]
    SM --> SetSource["set_source(SecurityMasterSource)"]
    SM --> GetAsset["get_asset(id_value, id_type, as_of, exchange_code, asset_type)"]
    SM --> GetAllIdentifiers["get_all_identifiers(as_of, asset_class, asset_type, ...)"]
    SM --> MapIdentifiers["map_identifiers(input_type, output_types, ids)"]
    SM --> Search["search(q, limit, type_, is_primary)"]

    GetAsset --> SourceBranch{"SecurityMasterSource"}
    SourceBranch --> GsAssetApi["GsAssetApi\n(gs_quant/api/gs/assets.py)"]
    SourceBranch --> GsSecurityMasterApi["GsSecurityMasterApi\n(gs_quant/api/gs/secmaster.py)"]

    GsSecurityMasterApi --> get_security["get_security()"]
    GsSecurityMasterApi --> get_many_securities["get_many_securities()"]
    GsSecurityMasterApi --> get_all_securities["get_all_securities()"]
    GsSecurityMasterApi --> get_identifiers["get_identifiers()"]
    GsSecurityMasterApi --> get_many_identifiers["get_many_identifiers()"]
    GsSecurityMasterApi --> map_fn["map()"]
    GsSecurityMasterApi --> search_fn["search()"]
    GsSecurityMasterApi --> get_corporate_actions["get_corporate_actions()"]
    GsSecurityMasterApi --> get_capital_structure["get_capital_structure()"]
```

Sources: [gs_quant/api/gs/secmaster.py:98-419](), [gs_quant/markets/securities.py:1082-1270]()

### GsSecurityMasterApi Method Reference

| Method | Description |
|---|---|
| `get_security(id_value, id_type, effective_date)` | Fetch single security reference data [gs_quant/api/gs/secmaster.py:99-114]() |
| `get_many_securities(type_, effective_date, limit, flatten, **query_params)` | Fetch one page of securities [gs_quant/api/gs/secmaster.py:116-155]() |
| `get_all_securities(type_, effective_date, flatten, **query_params)` | Fetch all matching securities via pagination [gs_quant/api/gs/secmaster.py:157-206]() |
| `get_identifiers(secmaster_id)` | Identifier history for one secmaster id [gs_quant/api/gs/secmaster.py:311-326]() |
| `get_many_identifiers(ids, limit, xref_format)` | Bulk identifier history [gs_quant/api/gs/secmaster.py:328-347]() |
| `map(input_type, ids, output_types, start_date, end_date, effective_date)` | Cross-map between identifier types [gs_quant/api/gs/secmaster.py:349-388]() |
| `search(q, limit, type_, is_primary, active_listing)` | Full-text search across names and identifiers [gs_quant/api/gs/secmaster.py:390-419]() |
| `get_corporate_actions(id_value, id_type, effective_date)` | Corporate action history for a security [gs_quant/api/gs/secmaster.py:449-482]() |
| `get_capital_structure(id_value, id_type, type_, is_primary, effective_date)` | Full capital structure for a company [gs_quant/api/gs/secmaster.py:484-545]() |

Sources: [gs_quant/api/gs/secmaster.py:91-526]()

### Asset Retrieval Flow

Title: SecurityMaster.get_asset resolution path
```mermaid
sequenceDiagram
    participant Client
    participant SecurityMaster["SecurityMaster\n(gs_quant/markets/securities.py)"]
    participant GsAssetApi["GsAssetApi\n(gs_quant/api/gs/assets.py)"]
    participant GsSecurityMasterApi["GsSecurityMasterApi\n(gs_quant/api/gs/secmaster.py)"]
    participant Factory["__gs_asset_to_asset / __sec_master_to_asset"]

    Client->>SecurityMaster: "get_asset(id_value, id_type, as_of)"
    alt "source == ASSET_SERVICE"
        SecurityMaster->>GsAssetApi: "get_asset / resolve_assets"
        GsAssetApi-->>SecurityMaster: "GsAsset"
        SecurityMaster->>Factory: "__gs_asset_to_asset(gs_asset)"
    else "source == SECURITY_MASTER"
        SecurityMaster->>GsSecurityMasterApi: "get_many_securities(**{id_type: id_value})"
        GsSecurityMasterApi-->>SecurityMaster: "dict result"
        SecurityMaster->>Factory: "__sec_master_to_asset(result)"
    end
    Factory-->>SecurityMaster: "typed Asset subclass"
    SecurityMaster-->>Client: "Asset instance"
```

Sources: [gs_quant/markets/securities.py:1082-1270](), [gs_quant/api/gs/secmaster.py:91-147]()

### `map` Method

`GsSecurityMasterApi.map()` translates a list of identifiers of one type to one or more other types, with optional date-range scoping. [gs_quant/api/gs/secmaster.py:349-388]()

Returns a list of dicts with mappings for each input identifier.

Sources: [gs_quant/api/gs/secmaster.py:349-388]()

### `search` Method

`GsSecurityMasterApi.search()` performs full-text search across names and identifiers. Supports optional filters for `type_` (`SecMasterAssetType`), `is_primary`, and `active_listing`. [gs_quant/api/gs/secmaster.py:390-419]()

Sources: [gs_quant/api/gs/secmaster.py:390-419]()

## Asset Types and Classification

The system provides comprehensive asset type classification through enumerations and class mappings.

### Asset Type Hierarchy

The `AssetType` enum in `gs_quant/markets/securities.py` covers standard types plus the extended set sourced from Security Master: [gs_quant/markets/securities.py:68-204]()

| Category | `AssetType` Values |
|---|---|
| Equity | `STOCK`, `ETF`, `INDEX`, `COMMON_STOCK`, `ADR`, `GDR`, `PREFERRED`, `REIT`, `MLP`, `CLOSED_END_FUND`, `OPEN_END_FUND`, `FUND_OF_FUNDS`, `MUTUAL_FUND` |
| Fixed Income | `BOND` |
| Derivatives | `FUTURE`, `OPTION`, `SWAP`, `SWAPTION`, `BINARY`, `DEFAULT_SWAP`, `FORWARD` |
| FX | `CROSS`, `CURRENCY` |
| Commodities | `COMMODITY`, `COMMODITY_REFERENCE_PRICE`, `COMMODITY_NATURAL_GAS_HUB`, `COMMODITY_EU_NATURAL_GAS_HUB`, `COMMODITY_POWER_NODE`, `COMMODITY_POWER_AGGREGATED_NODES` |
| Baskets / Structured | `CUSTOM_BASKET`, `RESEARCH_BASKET`, `SYSTEMATIC_HEDGING`, `RISK_PREMIA`, `MULTI_ASSET_ALLOCATION`, `ACCESS` |
| Other | `RATE`, `CASH`, `WEATHER_INDEX`, `FUND`, `CRYPTOCURRENCY` |

The `SecMasterAssetType` enum in `gs_quant/target/secmaster.py` is used with `GsSecurityMasterApi` and includes additional fixed income types like `Municipal_Bond`, `Corporate_Bond`, `Government_Bond`, `Agency_Bond`, `Convertible_Bond`, and structured products such as `Pool`, `Agency_CMO`, `To_Be_Announced`. [gs_quant/target/secmaster.py:26-90]()

Sources: [gs_quant/markets/securities.py:68-204](), [gs_quant/target/secmaster.py:26-90]()

### Exchange and Market Classification

Title: Exchange and Asset Class Categories
```mermaid
graph LR
    ExchangeCode["Exchange Codes"] --> NASDAQ["NASDAQ<br/>NASD"]
    ExchangeCode --> NYSE["NYSE<br/>NYSE"]
    
    AssetClass["Asset Classes"] --> Equity["Equity"]
    AssetClass --> FX["FX"]
    AssetClass --> Rates["Rates"]
    AssetClass --> Credit["Credit"]
    AssetClass --> Commod["Commodities"]
```

**Market Classification System**
Sources: [gs_quant/markets/securities.py:54-63]()

## Data Integration and Caching

The system integrates with multiple data sources through a unified API layer. `SecurityMaster` delegates to either `GsAssetApi` or `GsSecurityMasterApi` depending on the configured `SecurityMasterSource`.

`Asset.get_identifier()` uses a `cachetools.TTLCache` (256 entries, 600s TTL) with a `threading.RLock` to avoid redundant cross-reference lookups. [gs_quant/markets/securities.py:349-396]()

`SecMasterAsset` caches its full identifier history lazily via `__load_identifiers()`, calling `get_identifiers()` via `GsSecurityMasterApi` once and storing results per identifier type. [gs_quant/markets/securities.py:850-867]()

Sources: [gs_quant/markets/securities.py:349-396](), [gs_quant/markets/securities.py:850-867]()

## Corporate Actions

`GsSecurityMasterApi.get_corporate_actions()` retrieves the full corporate action history for a security. Only `SecMasterIdentifiers.GSID` and `SecMasterIdentifiers.ID` are supported as identifier types. [gs_quant/api/gs/secmaster.py:449-482]()

The underlying data model includes `SecMasterCorporateActionType` and `SecMasterCorporateActionStatus` (defined in `gs_quant/target/secmaster.py`): [gs_quant/target/secmaster.py:93-126]()

**`SecMasterCorporateActionType` values**: `Cash_Dividend`, `Merger`, `Spinoff`, `Split`, `Rights`, `Reorganization`, `Special_Adjustment`, `Quote_Lot_Adjustment`, `Currency_Adjustment`. [gs_quant/target/secmaster.py:112-126]()

**`SecMasterCorporateActionStatus` values**: `Normal`, `Completed`, `Pending`, `Deleted`, `Incomplete`, `Cancelled`, `Lapsed`, `Proposed`, `Withdrawn`. [gs_quant/target/secmaster.py:93-110]()

Sources: [gs_quant/api/gs/secmaster.py:449-482](), [gs_quant/target/secmaster.py:93-228]()

## Capital Structure

`GsSecurityMasterApi.get_capital_structure()` returns all instruments in a company's capital structure, grouped by issuer. It accepts a `CapitalStructureIdentifiers` type (which extends `SecMasterIdentifiers` with an additional `ISSUER_ID` member). [gs_quant/api/gs/secmaster.py:484-545]()

The response groups results by issuer, with each issuer entry containing instrument records filtered by `SecMasterAssetType`.

Sources: [gs_quant/api/gs/secmaster.py:66-74](), [gs_quant/api/gs/secmaster.py:484-545]()

## Exchange Reference Data

The `ExchangeId` enum in `gs_quant/api/gs/secmaster.py` enumerates the identifier types available for exchanges: `MIC`, `OPERATING_MIC`, `BBG_EXCHANGE_CODE`, `RIC_SUFFIX_CODE`, `RIC_EXCHANGE_CODE`, `GS_EXCHANGE_ID`, `COUNTRY`, `EXCHANGE_NAME`, and several vendor-specific codes. [gs_quant/api/gs/secmaster.py:76-96]()

The simple `ExchangeCode` enum in `gs_quant/markets/securities.py` provides the two US venue codes used for asset filtering: `NASDAQ = "NASD"` and `NYSE = "NYSE"`. [gs_quant/markets/securities.py:57-66]()

Sources: [gs_quant/api/gs/secmaster.py:76-96](), [gs_quant/markets/securities.py:57-66](), [gs_quant/target/secmaster.py:231-242]()

## Data Series and Market Data Access

Assets provide direct access to time series data and market data through integrated coordinate systems.

### Data Coordinate System

Title: Market Data Access Path
```mermaid
graph TD
    Asset["Asset Instance"] --> DataCoordinate["get_data_coordinate()"]
    DataCoordinate --> Measure["DataMeasure<br/>(CLOSE_PRICE, etc.)"]
    DataCoordinate --> Frequency["DataFrequency<br/>(DAILY, REAL_TIME)"]
    DataCoordinate --> Dimensions["DataDimensions<br/>(tenor, etc.)"]
    
    Asset --> DataSeries["get_data_series()"]
    Asset --> ClosePrices["get_close_prices()"]
    Asset --> HLOCPrices["get_hloc_prices()"]
```

**Market Data Access Methods**
Sources: [gs_quant/markets/securities.py:426-576]()

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/assets.py](gs_quant/api/gs/assets.py)
- [gs_quant/api/gs/portfolios.py](gs_quant/api/gs/portfolios.py)
- [gs_quant/api/gs/reports.py](gs_quant/api/gs/reports.py)
- [gs_quant/backtests/data_sources.py](gs_quant/backtests/data_sources.py)
- [gs_quant/backtests/predefined_asset_engine.py](gs_quant/backtests/predefined_asset_engine.py)
- [gs_quant/documentation/03_portfolios/tutorials/Create New Portfolio.ipynb](gs_quant/documentation/03_portfolios/tutorials/Create New Portfolio.ipynb)
- [gs_quant/entities/entity.py](gs_quant/entities/entity.py)
- [gs_quant/markets/baskets.py](gs_quant/markets/baskets.py)
- [gs_quant/markets/indices_utils.py](gs_quant/markets/indices_utils.py)
- [gs_quant/markets/portfolio.py](gs_quant/markets/portfolio.py)
- [gs_quant/markets/portfolio_manager.py](gs_quant/markets/portfolio_manager.py)
- [gs_quant/markets/position_set.py](gs_quant/markets/position_set.py)
- [gs_quant/markets/report.py](gs_quant/markets/report.py)
- [gs_quant/risk/results.py](gs_quant/risk/results.py)
- [gs_quant/test/api/test_reports.py](gs_quant/test/api/test_reports.py)
- [gs_quant/test/markets/test_portfolio.py](gs_quant/test/markets/test_portfolio.py)
- [gs_quant/test/markets/test_report.py](gs_quant/test/markets/test_report.py)

</details>



The Portfolio Management system in `gs-quant` provides two distinct but related portfolio constructs:

- **`Portfolio`** ([gs_quant/markets/portfolio.py:46-51]()): A container of priceable instruments used for pricing and risk calculations. Extends `PriceableImpl` and integrates with `PricingContext`. Mirrors a Marquee portfolio when loaded via `Portfolio.get()` or saved via `Portfolio.save()`.
- **`PortfolioManager`** ([gs_quant/markets/portfolio_manager.py:82-85]()): An administrative interface for Marquee portfolios, handling position uploads, report scheduling, and entitlement management.

These interact with `PositionSet` and `Position` (equity-style position management), and a set of report classes — `PerformanceReport`, `FactorRiskReport`, `ThematicReport` — for analytics retrieval from Marquee.

## System Architecture

The Portfolio Management system has two parallel tracks: one for instrument pricing (`Portfolio` + `PricingContext`) and one for Marquee portfolio administration (`PortfolioManager` + API clients).

**Portfolio Management — Class and Module Map**

```mermaid
graph TD
    Client["Client Code"]

    subgraph markets ["gs_quant/markets/"]
        Portfolio_m["Portfolio\nportfolio.py"]
        PM_m["PortfolioManager\nportfolio_manager.py"]
        PS_m["PositionSet / Position\nposition_set.py"]
        Report_m["PerformanceReport\nFactorRiskReport\nThematicReport\nreport.py"]
    end

    subgraph apis ["gs_quant/api/gs/"]
        GsPortfolioApi_m["GsPortfolioApi\nportfolios.py"]
        GsReportApi_m["GsReportApi\nreports.py"]
        GsPriceApi_m["GsPriceApi\nprice.py"]
        GsAssetApi_m["GsAssetApi\nassets.py"]
    end

    PricingContext_m["PricingContext\nmarkets/__init__.py"]
    MarqueeAPI["Marquee REST API"]

    Client --> Portfolio_m
    Client --> PM_m
    Client --> PS_m

    Portfolio_m --> |"save() / get()"| GsPortfolioApi_m
    Portfolio_m --> |"calc(risk_measure)"| PricingContext_m

    PS_m --> |"resolve()"| GsAssetApi_m
    PS_m --> |"price()"| GsPriceApi_m

    PM_m --> GsPortfolioApi_m
    PM_m --> GsReportApi_m
    PM_m --> Report_m

    GsPortfolioApi_m --> MarqueeAPI
    GsReportApi_m --> MarqueeAPI
    GsPriceApi_m --> MarqueeAPI
    GsAssetApi_m --> MarqueeAPI
```

Sources: [gs_quant/markets/portfolio.py:46-75](), [gs_quant/markets/portfolio_manager.py:82-94](), [gs_quant/markets/position_set.py:64-187](), [gs_quant/api/gs/portfolios.py:40-45](), [gs_quant/api/gs/reports.py:50-51]()

**Core Class Relationships**

```mermaid
classDiagram
    class Portfolio {
        +priceables: Tuple[PriceableImpl]
        +name: str
        +id: str
        +instruments: Tuple[Instrument]
        +all_instruments: Tuple[Instrument]
        +get(portfolio_id, portfolio_name)$
        +save(overwrite)
        +from_frame(data, mappings)$
        +from_csv(csv_file)$
        +from_asset_id(asset_id, date)$
        +append(priceables)
        +scale(scaling)
        +save_as_quote(overwrite)
    }

    class PriceableImpl {
        +calc(risk_measure)
    }

    class PortfolioManager {
        +portfolio_id: str
        +get_performance_report()
        +get_factor_risk_report()
        +schedule_reports()
        +run_reports()
        +set_entitlements()
        +share()
        +update_positions()
    }

    class PositionSet {
        +positions: List[Position]
        +date: date
        +reference_notional: float
        +resolve()
        +price(currency)
        +get_positions()
        +equalize_position_weights()
        +redistribute_weights()
        +to_frame()
        +from_frame()$
        +from_list()$
        +from_dicts()$
    }

    class Position {
        +identifier: str
        +weight: float
        +quantity: float
        +notional: float
        +asset_id: str
        +tags: List[PositionTag]
        +add_tag(name, value)
        +as_dict()
    }

    class PerformanceReport {
        +get_pnl()
        +get_long_exposure()
        +get_short_exposure()
        +get_aum()
        +upload_custom_aum()
    }

    class FactorRiskReport {
        +get_factor_exposure()
        +get_factor_pnl()
        +get_daily_risk()
        +get_annual_risk()
    }

    Portfolio --|> PriceableImpl
    Portfolio --> GsPortfolioApi : "save() / get()"
    PortfolioManager --> GsPortfolioApi : uses
    PortfolioManager --> GsReportApi : uses
    PortfolioManager --> PerformanceReport : returns
    PortfolioManager --> FactorRiskReport : returns
    PositionSet o-- Position : contains
    PositionSet --> GsPortfolioApi : "update_positions()"
```

Sources: [gs_quant/markets/portfolio.py:46-163](), [gs_quant/markets/position_set.py:64-187](), [gs_quant/markets/portfolio_manager.py:82-130](), [gs_quant/markets/report.py:197-215]()

## Core Components

### Portfolio Class

`Portfolio` (defined in [gs_quant/markets/portfolio.py:46-51]()) is a `PriceableImpl` subclass that holds a collection of instruments for pricing and risk calculation. It also provides persistence to the Marquee platform.

#### Construction

| Method | Description |
|--------|-------------|
| `Portfolio(priceables, name)` | Construct from instruments or nested portfolios [gs_quant/markets/portfolio.py:53-71]() |
| `Portfolio.get(portfolio_id, portfolio_name, query_instruments)` | Load from Marquee by ID or name |
| `Portfolio.from_frame(data, mappings)` | Build from a pandas DataFrame |
| `Portfolio.from_csv(csv_file, mappings)` | Build from a CSV file |
| `Portfolio.from_asset_id(asset_id, date)` | Load positions from a Marquee asset |
| `Portfolio.from_eti(eti)` | Load from internal ETI (GS-internal use) |
| `Portfolio.from_book(book, book_type)` | Load from internal book (GS-internal use) |

#### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `instruments` | `Tuple[Instrument]` | Top-level instruments (non-Portfolio priceables) [gs_quant/markets/portfolio.py:195-197]() |
| `all_instruments` | `Tuple[Instrument]` | Instruments from all levels of nested portfolios |
| `portfolios` | `Tuple[Portfolio]` | Direct sub-portfolios |
| `all_portfolios` | `Tuple[Portfolio]` | All nested sub-portfolios |
| `id` | `str` | Marquee portfolio ID (set after `save()` or `get()`) [gs_quant/markets/portfolio.py:170-171]() |

#### Persistence Methods

- **`save(overwrite=False)`**: Creates the portfolio in Marquee (via `GsPortfolioApi.create_portfolio()`), then uploads current instruments as a `PositionSet` using the active `PositionContext` date.
- **`save_as_quote(overwrite=False)`**: Saves as a risk quote via `GsPortfolioApi.save_quote()`.
- **`save_to_shadowbook(name)`**: Saves instruments to an internal shadow book.

#### Pricing Integration

Because `Portfolio` extends `PriceableImpl`, it integrates directly with `PricingContext` for risk calculations:

```python
from gs_quant.markets.portfolio import Portfolio
from gs_quant.instrument import IRSwap
from gs_quant.risk import IRDelta

swap1 = IRSwap('Pay', '10y', 'USD', fixed_rate=0.02, name='swap1')
swap2 = IRSwap('Pay', '5y', 'USD', fixed_rate=0.015, name='swap2')

port = Portfolio([swap1, swap2], name='MyRatesPortfolio')

# Risk calculation returns PortfolioRiskResult
result = port.calc(IRDelta)
```

#### Marquee Portfolio Roundtrip

```python
from gs_quant.markets.portfolio import Portfolio

# Load from Marquee
port = Portfolio.get(portfolio_id='MPXXXXX', query_instruments=True)

# Modify and save back
port.append(swap3)
port.save(overwrite=True)
```

**Portfolio Persistence Flow**

```mermaid
graph LR
    Portfolio_cls["Portfolio"]
    GsPortfolioApi_cls["GsPortfolioApi"]
    GsAssetApi_cls["GsAssetApi"]
    MarqueeAPI["Marquee REST API"]

    Portfolio_cls --> |"save(): POST /portfolios"| GsPortfolioApi_cls
    Portfolio_cls --> |"get_or_create_asset_from_instrument()"| GsAssetApi_cls
    Portfolio_cls --> |"update_positions(): PUT /portfolios/id/positions"| GsPortfolioApi_cls
    Portfolio_cls --> |"get(): GET /portfolios/id"| GsPortfolioApi_cls

    GsPortfolioApi_cls --> MarqueeAPI
    GsAssetApi_cls --> MarqueeAPI
```

Sources: [gs_quant/api/gs/portfolios.py:80-90](), [gs_quant/api/gs/assets.py:183-185]()

---

### PortfolioManager Class

The `PortfolioManager` class is the central component for managing portfolios in Marquee. It inherits from `PositionedEntity` and provides functionality for portfolio operations, reporting, and entitlement management.

#### Key Attributes
- `portfolio_id`: The Marquee portfolio ID [gs_quant/markets/portfolio_manager.py:97-98]()

#### Key Methods
- `schedule_reports()`: Schedules reports for the portfolio with optional batching [gs_quant/markets/portfolio_manager.py:131-133]()
- `run_reports()`: Runs reports and returns results asynchronously or synchronously  
- `set_entitlements()`: Sets portfolio entitlements
- `share()`: Shares portfolio with users
- `get_performance_report()`: Gets the performance report for analysis [gs_quant/markets/portfolio_manager.py:104-104]()
- `update_positions()`: Updates portfolio positions using position sets
- `get_position_dates()`: Gets available position dates

#### Usage Example

```python
from gs_quant.markets.portfolio_manager import PortfolioManager
from gs_quant.markets.position_set import PositionSet
import datetime as dt

# Create portfolio manager
pm = PortfolioManager('PORTFOLIO_ID')

# Schedule reports with batching for large date ranges
pm.schedule_reports(
    start_date=dt.date(2021, 1, 1), 
    end_date=dt.date(2021, 12, 31),
    months_per_batch=6
)

# Update positions
position_sets = [PositionSet.from_list(['AAPL UW', 'MSFT UW'], dt.date.today())]
pm.update_positions(position_sets)
```

Sources: [gs_quant/markets/portfolio_manager.py:82-153]()

### Position Management

#### Position Class

The `Position` class represents a single position in a portfolio [gs_quant/markets/position_set.py:64-64]().

#### Key Attributes
- `identifier`: The position identifier (e.g., ticker, CUSIP) [gs_quant/markets/position_set.py:105-106]()
- `weight`: The position weight in the portfolio [gs_quant/markets/position_set.py:113-114]()
- `quantity`: The position quantity [gs_quant/markets/position_set.py:121-122]()
- `name`: The position name [gs_quant/markets/position_set.py:137-138]()
- `asset_id`: The Marquee asset ID [gs_quant/markets/position_set.py:145-146]()
- `tags`: A list of position tags [gs_quant/markets/position_set.py:153-154]()

#### Key Methods
- `add_tag()`: Adds a tag to the position [gs_quant/markets/position_set.py:176-176]()
- `as_dict()`: Converts the position to a dictionary [gs_quant/markets/position_set.py:187-187]()

Sources: [gs_quant/markets/position_set.py:64-202]()

#### PositionSet Class

The `PositionSet` class represents a collection of positions for a specific date and provides position management functionality.

#### Key Attributes
- `positions`: List of `Position` objects
- `date`: The date for which positions are valid
- `divisor`: Optional divisor for index calculation
- `reference_notional`: Reference notional for weight-based portfolios
- `unresolved_positions`: Positions that failed identifier resolution
- `unpriced_positions`: Positions that failed pricing

#### Key Methods
- `resolve()`: Resolves position identifiers to Marquee asset IDs
- `price()`: Calculates weights from quantities or vice versa
- `get_positions()`: Returns DataFrame of resolved positions
- `get_unresolved_positions()`: Returns DataFrame of unresolved positions
- `equalize_position_weights()`: Sets equal weights for all positions
- `redistribute_weights()`: Normalizes weights to sum to 1.0
- `get_subset()`: Extracts positions based on tag values
- `to_frame()`: Converts to DataFrame with optional tag columns

#### Factory Methods
- `from_frame()`: Creates PositionSet from DataFrame
- `from_list()`: Creates equally-weighted PositionSet from identifiers
- `from_dicts()`: Creates PositionSet from list of position dictionaries

Sources: [gs_quant/markets/position_set.py:210-220]()

### Portfolio Analytics and Reporting

The Portfolio Management system provides analytics through various report types managed by `PortfolioManager` and accessible via report classes.

#### PerformanceReport Integration

The `PerformanceReport` class provides historical portfolio analytics accessible through `PortfolioManager`.

#### Key Analytics Methods
- `get_pnl()`: Retrieves portfolio PnL data in notional or percentage terms [gs_quant/markets/report.py:419-420]()
- `get_long_exposure()` / `get_short_exposure()`: Gets directional exposures [gs_quant/markets/report.py:456-460]()
- `get_gross_exposure()` / `get_net_exposure()`: Gets exposure metrics [gs_quant/markets/report.py:464-468]()
- `get_aum()`: Gets assets under management data [gs_quant/markets/report.py:560-561]()
- `upload_custom_aum()`: Uploads custom AUM time series [gs_quant/markets/report.py:590-591]()

**Portfolio Analytics Flow**

```mermaid
graph TD
    PortfolioManager["PortfolioManager"] --> |"get_performance_report()"| PerformanceReport["PerformanceReport"]
    PortfolioManager --> |"schedule_reports()"| ReportScheduling["Report Scheduling"]
    
    PerformanceReport --> |"get_pnl()"| PnLData["PnL Analytics"]
    PerformanceReport --> |"get_long_exposure()"| ExposureData["Exposure Analytics"]
    PerformanceReport --> |"get_aum()"| AUMData["AUM Data"]
    
    ReportScheduling --> |"GsReportApi"| MarqueeReports["Marquee Report Engine"]
    MarqueeReports --> |"completed reports"| AnalyticsData["Analytics Data"]
    
    PnLData --> DataFrame["pandas.DataFrame"]
    ExposureData --> DataFrame
    AUMData --> DataFrame
```

Sources: [gs_quant/markets/portfolio_manager.py:104-129](), [gs_quant/markets/report.py:419-599]()

### Reports

The Portfolio Management system provides various report types for portfolio analysis.

#### Report Classes
- `Report`: Base class for all reports [gs_quant/markets/report.py:197-200]()
- `PerformanceReport`: Historical analysis of portfolio performance [gs_quant/markets/report.py:416-417]()
- `FactorRiskReport`: Analysis of portfolio factor risk
- `ThematicReport`: Analysis of portfolio thematic exposure

**Report Hierarchy**

```mermaid
classDiagram
    class Report {
        +id: str
        +name: str
        +position_source_id: str
        +position_source_type: PositionSourceType
        +type: ReportType
        +parameters: ReportParameters
        +schedule()
        +run()
    }
    
    class PerformanceReport {
        +get_pnl()
        +get_long_exposure()
        +get_short_exposure()
        +get_aum_source()
        +set_aum_source()
    }
    
    class FactorRiskReport {
        +get_factor_exposure()
        +get_factor_pnl()
        +get_factor_proportion_of_risk()
        +get_daily_risk()
    }
    
    class ThematicReport {
        +get_thematic_exposure()
        +get_thematic_beta()
        +get_thematic_breakdown()
    }
    
    Report <|-- PerformanceReport
    Report <|-- FactorRiskReport
    Report <|-- ThematicReport
```

#### `ReportJobFuture`

When `run_reports()` is called with `is_async=True` (the default), it returns a list of `ReportJobFuture` objects [gs_quant/markets/report.py:118-121](). Each future polls the Marquee report job status.

| Method | Description |
|--------|-------------|
| `status()` | Returns current `ReportStatus` [gs_quant/markets/report.py:136-137]() |
| `done()` | Returns `True` when status is `done`, `error`, or `cancelled` [gs_quant/markets/report.py:143-144]() |
| `result()` | Blocks and returns a `pd.DataFrame` of results [gs_quant/markets/report.py:150-151]() |
| `wait_for_completion(sleep_time, max_retries)` | Polls until done or timeout [gs_quant/markets/report.py:174-175]() |
| `reschedule()` | Re-queues a failed or cancelled job [gs_quant/markets/report.py:193-194]() |

Sources: [gs_quant/markets/report.py:118-196]()

### Marquee API Integration

The `GsPortfolioApi` class provides the interface to Marquee platform services for portfolio operations.

#### Key API Methods
- `get_portfolios()`: Retrieves portfolios with filtering options [gs_quant/api/gs/portfolios.py:46-48]()
- `create_portfolio()`: Creates new portfolio in Marquee [gs_quant/api/gs/portfolios.py:80-80]()
- `update_portfolio()`: Updates existing portfolio metadata [gs_quant/api/gs/portfolios.py:84-84]()
- `get_positions()`: Gets position sets for date ranges [gs_quant/api/gs/portfolios.py:101-103]()
- `update_positions()`: Uploads position sets with netting options
- `schedule_reports()`: Schedules portfolio reports
- `get_reports()`: Retrieves portfolio reports with tag filtering

#### Position Management API Methods
- `get_latest_positions()`: Gets most recent position set [gs_quant/api/gs/portfolios.py:169-169]()
- `get_positions_for_date()`: Gets positions for specific date [gs_quant/api/gs/portfolios.py:114-116]()
- `get_position_dates()`: Gets available position dates [gs_quant/api/gs/portfolios.py:180-180]()

**API Integration Architecture**

```mermaid
graph TD
    PortfolioManager_cls["PortfolioManager"]
    PositionSet_cls["PositionSet"]
    Portfolio_cls["Portfolio"]
    GsPortfolioApi_cls["GsPortfolioApi"]
    GsReportApi_cls["GsReportApi"]
    MarqueeAPI["Marquee REST API"]
    BackoffRetry["@backoff.on_exception\n(MqTimeoutError, MqRateLimitedError)"]

    Portfolio_cls --> |"POST /portfolios"| GsPortfolioApi_cls
    Portfolio_cls --> |"PUT /portfolios/id/positions"| GsPortfolioApi_cls
    PortfolioManager_cls --> |"PUT /portfolios/id/positions"| GsPortfolioApi_cls
    PortfolioManager_cls --> |"POST /portfolios/id/schedule"| GsPortfolioApi_cls
    PortfolioManager_cls --> |"GET /reports"| GsReportApi_cls
    PositionSet_cls --> |"to_target()"| GsPortfolioApi_cls

    BackoffRetry --> GsPortfolioApi_cls
    BackoffRetry --> GsReportApi_cls

    GsPortfolioApi_cls --> MarqueeAPI
    GsReportApi_cls --> MarqueeAPI
```

Sources: [gs_quant/api/gs/portfolios.py:40-180](), [gs_quant/api/gs/reports.py:50-126]()

## Performance Considerations

When working with large portfolios or extensive historical data, consider these performance optimizations:

1. **Report Batching**: Use `months_per_batch` parameter in `schedule_reports()` to break large date ranges into manageable chunks [gs_quant/markets/portfolio_manager.py:131-133]().

2. **Position Resolution Optimization**: Resolution can be time-consuming. Cache resolved position sets when possible.

3. **API Rate Limiting**: API clients include `@backoff` decorators for rate limiting and retry logic [gs_quant/api/gs/portfolios.py:99-100]().

| Operation | Optimization Strategy | Code Reference |
|-----------|----------------------|----------------|
| Report Scheduling | Use `months_per_batch` | `PortfolioManager.schedule_reports()` |
| API Calls | Leverage backoff decorators | `GsPortfolioApi` methods |

Sources: [gs_quant/markets/portfolio_manager.py:154-165](), [gs_quant/api/gs/portfolios.py:99-101]()

---

# Page: Baskets

# Baskets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/assets.py](gs_quant/api/gs/assets.py)
- [gs_quant/api/gs/indices.py](gs_quant/api/gs/indices.py)
- [gs_quant/documentation/06_baskets/examples/01_basket_composition_data/0002_get_basket_composition_for_date_range.ipynb](gs_quant/documentation/06_baskets/examples/01_basket_composition_data/0002_get_basket_composition_for_date_range.ipynb)
- [gs_quant/documentation/06_baskets/examples/01_basket_composition_data/0003_get_full_basket_composition_history.ipynb](gs_quant/documentation/06_baskets/examples/01_basket_composition_data/0003_get_full_basket_composition_history.ipynb)
- [gs_quant/documentation/06_baskets/tutorials/Basket Create.ipynb](gs_quant/documentation/06_baskets/tutorials/Basket Create.ipynb)
- [gs_quant/documentation/06_baskets/tutorials/Basket Edit.ipynb](gs_quant/documentation/06_baskets/tutorials/Basket Edit.ipynb)
- [gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb](gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb)
- [gs_quant/markets/baskets.py](gs_quant/markets/baskets.py)
- [gs_quant/markets/indices_utils.py](gs_quant/markets/indices_utils.py)
- [gs_quant/markets/position_set.py](gs_quant/markets/position_set.py)
- [gs_quant/risk/transform.py](gs_quant/risk/transform.py)

</details>



This page covers the `Basket` class and its supporting infrastructure for creating and managing custom equity baskets on the Marquee platform. It addresses the full lifecycle: defining composition with `PositionSet`, setting publishing and pricing options, creating, rebalancing, and monitoring basket reports.

For general portfolio management without the basket publication workflow, see [Portfolio Management](#4.2). For asset lookup utilities used during position resolution, see [Securities and Asset Management](#4.1).

---

## Overview

A *custom basket* in Marquee is a tradable equity index with a user-defined composition that ticks live. The `Basket` class in [gs_quant/markets/baskets.py:108-111]() is the primary interface. It combines two base classes:

- `Asset` — provides asset metadata, identifier resolution, entitlement management. [gs_quant/markets/securities.py]()
- `PositionedEntity` — provides access to position sets, reports, and position history. [gs_quant/entities/entity.py:349-351]()

The underlying API operations are delegated to `GsIndexApi`, `GsAssetApi`, and `GsReportApi`.

---

## Class Hierarchy

**Basket class hierarchy and key dependencies**

```mermaid
graph TD
    Asset["Asset\n(gs_quant/markets/securities.py)"]
    PositionedEntity["PositionedEntity\n(gs_quant/entities/entity.py)"]
    Basket["Basket\n(gs_quant/markets/baskets.py)"]
    PositionSet["PositionSet\n(gs_quant/markets/position_set.py)"]
    Position["Position\n(gs_quant/markets/position_set.py)"]
    GsIndexApi["GsIndexApi\n(gs_quant/api/gs/indices.py)"]
    GsAssetApi["GsAssetApi\n(gs_quant/api/gs/assets.py)"]
    GsReportApi["GsReportApi\n(gs_quant/api/gs/reports.py)"]
    CustomBasketsCreateInputs["CustomBasketsCreateInputs\n(gs_quant/target/indices.py)"]
    CustomBasketsRebalanceInputs["CustomBasketsRebalanceInputs\n(gs_quant/target/indices.py)"]
    CustomBasketsEditInputs["CustomBasketsEditInputs\n(gs_quant/target/indices.py)"]

    Asset --> Basket
    PositionedEntity --> Basket
    Basket --> PositionSet
    PositionSet --> Position
    Basket --> GsIndexApi
    Basket --> GsAssetApi
    Basket --> GsReportApi
    GsIndexApi --> CustomBasketsCreateInputs
    GsIndexApi --> CustomBasketsRebalanceInputs
    GsIndexApi --> CustomBasketsEditInputs
```

Sources: [gs_quant/markets/baskets.py:108-137](), [gs_quant/markets/position_set.py:64-230]()

---

## Initialization Paths

A `Basket` instance is created in one of two ways:

| Path | Method | Use Case |
|------|--------|----------|
| Fetch existing | `Basket.get(identifier)` | Load a basket that already exists in Marquee [gs_quant/markets/baskets.py:139-160]() |
| Define new | `Basket()` with keyword args | Build a new basket before calling `create()` [gs_quant/markets/baskets.py:113-137]() |

`Basket.get(identifier)` resolves the identifier (ticker, BBID, CUSIP, etc.) via `GsAssetApi`, confirms the asset is of a basket type via `BasketType.to_list()`, and populates attributes for the existing basket. [gs_quant/markets/baskets.py:116-131]()

Creating a new basket object (no `gs_asset`) calls `__populate_default_attributes_for_new_basket`, which sets default values for optional properties. [gs_quant/markets/baskets.py:133]()

Sources: [gs_quant/markets/baskets.py:113-160](), [gs_quant/markets/indices_utils.py:40-52]()

---

## Basket Properties

### Required at Creation

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Display name [gs_quant/markets/baskets.py:125]() |
| `ticker` | `str` | 8-character basket identifier [gs_quant/documentation/06_baskets/tutorials/Basket Create.ipynb]() |
| `currency` | `Currency` | Denomination; cannot be changed after creation [gs_quant/markets/baskets.py:127]() |
| `return_type` | `ReturnType` | Dividend reinvestment methodology [gs_quant/markets/indices_utils.py:188-193]() |
| `position_set` | `PositionSet` | Constituent weights or quantities [gs_quant/markets/baskets.py:56]() |

### Optional at Creation

| Property | Type | Description |
|----------|------|-------------|
| `description` | `str` | Basket description [gs_quant/documentation/06_baskets/tutorials/Basket Create.ipynb]() |
| `styles` | `List[CustomBasketStyles]` | Classification styles [gs_quant/markets/indices_utils.py:75-102]() |
| `region` | `Region` | Geographic region [gs_quant/markets/indices_utils.py:141-149]() |
| `publish_to_bloomberg` | `bool` | Publish to Bloomberg [gs_quant/target/indices.py:63]() |
| `publish_to_reuters` | `bool` | Publish to Reuters [gs_quant/target/indices.py:63]() |
| `publish_to_factset` | `bool` | Publish to Factset [gs_quant/target/indices.py:63]() |
| `include_price_history` | `bool` | Republish price history when publishing to Bloomberg [gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb]() |
| `weighting_strategy` | `WeightingStrategy` | Pricing strategy [gs_quant/markets/indices_utils.py:215-221]() |
| `reweight` | `bool` | Reweight positions if weights don't sum to 1 [gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb]() |
| `initial_price` | `float` | Starting price level [gs_quant/target/indices.py:62]() |
| `divisor` | `float` | Custom divisor [gs_quant/target/indices.py:62]() |
| `historical_methodology` | `EqBasketHistoryMethodology` | Methodology for publishing history (Backcast, Backtest, Custom) [gs_quant/common.py:37]() |
| `cash_reinvestment_treatment` | `CashReinvestmentTreatment` | How to treat dividends and cash acquisitions [gs_quant/common.py:39]() |
| `allow_ca_restricted_assets` | `bool` | Allow constituents that won't be corporate-action adjusted [gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb]() |

Sources: [gs_quant/markets/baskets.py:181-188](), [gs_quant/markets/indices_utils.py:188-225](), [gs_quant/documentation/06_baskets/tutorials/Basket Create.ipynb]()

---

## Return Types

The `ReturnType` enum is defined in [gs_quant/markets/indices_utils.py:188-196]() and controls how dividends affect the index level:

| `ReturnType` value | Behavior |
|-------------------|----------|
| `ReturnType.PRICE_RETURN` | Dividends not reinvested; index reflects price changes only |
| `ReturnType.GROSS_RETURN` | Dividends reinvested gross (before tax) |
| `ReturnType.TOTAL_RETURN` | Dividends reinvested net of withholding tax |

Sources: [gs_quant/markets/indices_utils.py:188-196]()

---

## Position Set Composition

A `PositionSet` is the container for basket constituents. Each `Position` may carry a `weight`, `quantity`, or `notional`. [gs_quant/markets/position_set.py:64-85]()

**PositionSet construction methods**

| Factory | Input |
|---------|-------|
| `PositionSet(positions, date)` | Direct list of `Position` objects [gs_quant/markets/position_set.py:233]() |
| `PositionSet.from_list(identifiers, date)` | List of identifier strings; assigns equal weights [gs_quant/markets/position_set.py:902]() |
| `PositionSet.from_dicts(position_dicts, date)` | List of dictionaries [gs_quant/markets/position_set.py:925]() |
| `PositionSet.from_frame(dataframe, date)` | Pandas DataFrame [gs_quant/markets/position_set.py:953]() |

Before passing a `PositionSet` to a basket, identifiers must be resolved to Marquee asset IDs by calling `position_set.resolve()`. [gs_quant/markets/position_set.py:659]()

Sources: [gs_quant/markets/position_set.py:64-263](), [gs_quant/markets/position_set.py:902-1010]()

---

## Basket Lifecycle

**Basket operations and API calls**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Basket as "Basket\n(baskets.py)"
    participant GsIndexApi as "GsIndexApi\n(api/gs/indices.py)"
    participant GsAssetApi as "GsAssetApi\n(api/gs/assets.py)"
    participant GsReportApi as "GsReportApi\n(api/gs/reports.py)"

    User->>Basket: "Basket.get(identifier)"
    Basket->>GsAssetApi: "get_many_assets_data()"
    GsAssetApi-->>Basket: "GsAsset"

    User->>Basket: "basket.create()"
    Basket->>GsIndexApi: "create(CustomBasketsCreateInputs)"
    GsIndexApi-->>Basket: "CustomBasketsResponse (asset_id, report_id)"
    Basket->>GsAssetApi: "get_asset(asset_id)"

    User->>Basket: "basket.update()"
    Basket->>GsIndexApi: "edit(id, CustomBasketsEditInputs)"
    Basket->>GsIndexApi: "rebalance(id, CustomBasketsRebalanceInputs)"

    User->>Basket: "basket.poll_status()"
    Basket->>GsReportApi: "get_report(report_id)"
    GsReportApi-->>User: "ReportStatus"

    User->>Basket: "basket.upload_position_history(position_sets)"
    Basket->>GsIndexApi: "backcast(id, CustomBasketsBackcastInputs)"
```

Sources: [gs_quant/markets/baskets.py:190-287](), [gs_quant/api/gs/indices.py:71-127]()

---

## Creating a Basket

The `create()` method packages all set properties into a `CustomBasketsCreateInputs` object and POSTs to the Marquee index API via `GsIndexApi.create()`. [gs_quant/markets/baskets.py:190-221]()

Internally, `create()` iterates over properties defined in:
- `CustomBasketsCreateInputs.properties()` — basket metadata
- `CustomBasketsPricingParameters.properties()` — pricing options
- `PublishParameters.properties()` — publishing flags

Sources: [gs_quant/markets/baskets.py:205-214](), [gs_quant/api/gs/indices.py:71-74]()

---

## Validation Guards

The `_validate` decorator [gs_quant/markets/baskets.py:89-105]() wraps methods that require certain preconditions. The `ErrorMessage` enum [gs_quant/markets/baskets.py:79-87]() defines the available guard types:

| `ErrorMessage` | Applied To | Raised When |
|---------------|------------|-------------|
| `UNINITIALIZED` | Most data-retrieval methods | Basket was created via `Basket()`, not `Basket.get()` |
| `NON_ADMIN` | `update()`, `cancel_rebalance()` | Caller app lacks admin entitlement |
| `NON_INTERNAL` | Internal-only settings | Caller is not an internal GS application |
| `RESTRICTED_ATTRIBUTE` | Certain attributes | Attribute requires special permissions |
| `UNMODIFIABLE` | `currency` and other fixed fields | Field cannot be changed post-creation |

Sources: [gs_quant/markets/baskets.py:79-105]()

---

## Historical Methodology

The `historical_methodology` property (using `EqBasketHistoryMethodology` enum) controls how historical index levels are computed. [gs_quant/common.py:37]()

| Methodology | Description |
|-------------|-------------|
| **Backcast** | Apply current composition backwards up to 5 years, assuming constituent shares remained constant. [gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb]() |
| **Backtest** | Reset composition based on selected criteria and rebalance frequency over a time horizon. [gs_quant/documentation/06_baskets/tutorials/Basket Rebalance.ipynb]() |
| **Custom History** | Provide explicit composition history via `upload_position_history()`. [gs_quant/markets/baskets.py:289-327]() |

`upload_position_history(position_sets)` calls `GsIndexApi.backcast()` with `CustomBasketsBackcastInputs`. [gs_quant/api/gs/indices.py:123-127]()

Sources: [gs_quant/markets/baskets.py:289-327](), [gs_quant/api/gs/indices.py:123-127]()

---

## Rebalancing a Basket

`update()` detects what changed since the basket was last fetched and routes to `GsIndexApi.edit()` for metadata or `GsIndexApi.rebalance()` for composition changes. [gs_quant/markets/baskets.py:250-287]()

**Internal update routing in `Basket.update()`**

```mermaid
flowchart TD
    A["basket.update()"]
    B{"Entitlements\nchanged?"}
    C["GsAssetApi.update_asset_entitlements()"]
    D{"edit_inputs\nor rebal_inputs?"}
    E{"Both?"}
    F["GsIndexApi.edit(id, edit_inputs)"]
    G["GsIndexApi.rebalance(id, rebal_inputs)"]
    H["__edit_and_rebalance()\n(edit then rebalance)"]
    I["Refresh Basket\nfrom GsAsset"]

    A --> B
    B -- "Yes" --> C
    B --> D
    D -- "edit only" --> F
    D -- "rebalance only" --> G
    D -- "both" --> E
    E --> H
    H --> I
    F --> I
    G --> I
    C --> I
```

Sources: [gs_quant/markets/baskets.py:250-287](), [gs_quant/api/gs/indices.py:77-89]()

---

## Rebalance Approval Workflow

Some baskets require approval before a rebalance takes effect.

| Method | API Call | Returns |
|--------|----------|---------|
| `get_rebalance_approval_status()` | `GsIndexApi.last_rebalance_approval(id)` | `ApprovalCustomBasketResponse` [gs_quant/api/gs/indices.py:105-108]() |
| `cancel_rebalance()` | `GsIndexApi.cancel_rebalance(id, ...)` | `RebalanceCancelResponse` [gs_quant/api/gs/indices.py:92-96]() |
| `poll_status(timeout, step)` | Polls `GsReportApi.get_report(report_id)` | `ReportStatus` [gs_quant/markets/baskets.py:427-459]() |

Sources: [gs_quant/api/gs/indices.py:92-108](), [gs_quant/markets/baskets.py:427-459]()

---

## Utility Functions

[gs_quant/markets/indices_utils.py]() provides functions for querying the basket universe:

| Function | Description |
|----------|-------------|
| `get_my_baskets(user_id)` | Returns a DataFrame of baskets the user/app is permissioned to via `GsMonitorsApi`. [gs_quant/markets/indices_utils.py:227-245]() |
| `get_flagship_baskets(...)` | Returns flagship baskets matching filters. [gs_quant/markets/indices_utils.py:249]() |

Sources: [gs_quant/markets/indices_utils.py:227-289]()

---

## Key Enumerations

**Enumeration types used in the basket subsystem**

```mermaid
graph LR
    subgraph "indices_utils.py"
        BasketType["BasketType\nCUSTOM_BASKET\nRESEARCH_BASKET"]
        ReturnType["ReturnType\nGROSS_RETURN\nPRICE_RETURN\nTOTAL_RETURN"]
        WeightingStrategy["WeightingStrategy\nEQUAL\nMARKET_CAPITALIZATION\nQUANTITY\nWEIGHT"]
        CorporateActionType["CorporateActionType\n9 event types"]
    end

    subgraph "baskets.py"
        ErrorMessage["ErrorMessage\nNON_ADMIN\nUNINITIALIZED\nUNMODIFIABLE\n..."]
    end
```

Sources: [gs_quant/markets/indices_utils.py:40-225](), [gs_quant/markets/baskets.py:79-87]()

---

## Data Flow: create() to Live Basket

**End-to-end flow from code to Marquee**

```mermaid
flowchart LR
    PositionList["Position list\n(identifiers + weights/quantities)"]
    PS["PositionSet\n.resolve()"]
    BasketObj["Basket\n(properties set)"]
    CreateInputs["CustomBasketsCreateInputs\n+ PricingParameters\n+ PublishParameters"]
    GsIndexApiCreate["GsIndexApi.create()"]
    MarqueeReport["Marquee Report\n(ReportStatus)"]
    LiveBasket["Live Basket\n(ticks on Marquee)"]

    PositionList --> PS
    PS --> BasketObj
    BasketObj --> CreateInputs
    CreateInputs --> GsIndexApiCreate
    GsIndexApiCreate --> MarqueeReport
    MarqueeReport --> LiveBasket
```

Sources: [gs_quant/markets/baskets.py:190-221](), [gs_quant/api/gs/indices.py:71-74]()

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/gs/risk_models.py](gs_quant/api/gs/risk_models.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/models/risk_model.py](gs_quant/models/risk_model.py)
- [gs_quant/models/risk_model_utils.py](gs_quant/models/risk_model_utils.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/target/risk_models.py](gs_quant/target/risk_models.py)
- [gs_quant/test/models/test_risk_model.py](gs_quant/test/models/test_risk_model.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page introduces the risk management subsystem of gs-quant: the components responsible for computing risk sensitivities, present values, and other analytic measures for financial instruments. It covers the `PricingContext` execution environment, risk measure types, the `GsRiskApi` calculation pipeline (including result retrieval via WebSocket and polling), result type hierarchy, and result handler dispatch.

For detailed documentation on specific sub-topics, see:
- [Risk Calculation System](#5.1) — `GsRiskApi`, `PricingContext`, `RiskRequest`, result handlers, and WebSocket/poll retrieval
- [Risk Models](#5.2) — `MarqueeRiskModel`, `FactorRiskModel`, factor data retrieval, and covariance matrices
- [Workflow and Quotes](#5.3) — workflow quote data models and chart management

---

## System Overview

The risk management subsystem spans four layers: instrument definition, execution context, API transport, and result handling.

**Subsystem Architecture**

```mermaid
graph TD
    subgraph "User Code"
        I["Instrument\n(gs_quant/instrument/core.py)"]
    end

    subgraph "Execution Layer"
        PC["PricingContext\n(gs_quant/markets/core.py)"]
        HPC["HistoricalPricingContext\n(gs_quant/markets/historical.py)"]
        RK["RiskKey\n(gs_quant/base.py)"]
        Cache["PricingCache\n(gs_quant/markets/core.py)"]
    end

    subgraph "API Layer"
        GRA["GsRiskApi\n(gs_quant/api/gs/risk.py)"]
        RA["RiskApi\n(gs_quant/api/risk.py)"]
        WS["WebSocket result retrieval\n__get_results_ws"]
        POLL["Polling result retrieval\n__get_results_poll"]
    end

    subgraph "Result Layer"
        RH["result_handlers\n(gs_quant/risk/result_handlers.py)"]
        FWI["FloatWithInfo"]
        DFWI["DataFrameWithInfo"]
        SWI["SeriesWithInfo"]
        EV["ErrorValue"]
    end

    I -- "calc(risk_measure)" --> PC
    PC -- "builds" --> RK
    RK -- "cache lookup" --> Cache
    PC -- "dispatches RiskRequest" --> GRA
    GRA --> RA
    GRA --> WS
    GRA --> POLL
    WS --> RH
    POLL --> RH
    RH --> FWI
    RH --> DFWI
    RH --> SWI
    RH --> EV
```

Sources: [gs_quant/instrument/core.py:44-214](), [gs_quant/markets/core.py:54-500](), [gs_quant/api/gs/risk.py:46-340](), [gs_quant/api/risk.py:40-300](), [gs_quant/risk/core.py:36-450](), [gs_quant/risk/result_handlers.py:40-230]()

---

## PricingContext

`PricingContext` (in [gs_quant/markets/core.py:80-500]()) is the central execution environment for all risk calculations. It is a context manager that governs which pricing date, market data source, and execution mode to use when `calc()` is called on instruments.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `pricing_date` | `dt.date` | Date to price as of. Defaults to today. |
| `market_data_location` | `PricingLocation` / `str` | Market data source: `'NYC'`, `'LDN'`, or `'HKG'`. Defaults to LDN. |
| `is_async` | `bool` | If `True`, returns a `PricingFuture` immediately without blocking. |
| `is_batch` | `bool` | Use for long-running calculations (>3 min) to avoid HTTP timeouts. |
| `use_cache` | `bool` | Store results in `PricingCache` for reuse. |
| `csa_term` | `str` | Credit support annex term. Defaults to local currency OIS. |
| `market` | `Market` | Explicit `Market` object (e.g., `CloseMarket`, `OverlayMarket`). |
| `market_behaviour` | `str` | Curve build mode: `'ContraintsBased'` (default) or `'Calibrated'`. |
| `provider` | `Type[GenericRiskApi]` | Override the risk API implementation used for requests. |
| `show_progress` | `bool` | Display a `tqdm` progress bar during batch calculations. |

### Usage Pattern

```python
from gs_quant.markets import PricingContext
from gs_quant.instrument import IRSwap
from gs_quant.risk import IRDelta

swap = IRSwap('Pay', '10y', 'USD')

# Synchronous
with PricingContext(pricing_date=dt.date(2024, 1, 15), market_data_location='NYC'):
    delta = swap.calc(IRDelta)

# Asynchronous with future
with PricingContext(is_async=True):
    delta_f = swap.calc(IRDelta)
delta = delta_f.result()
```

### HistoricalPricingContext

`HistoricalPricingContext` (in [gs_quant/markets/historical.py:30-124]()) extends `PricingContext` to iterate over a date range, producing one `RiskKey` per date and combining results into a `HistoricalPricingFuture`.

### PricingCache

`PricingCache` ([gs_quant/markets/core.py:54-77]()) is a `WeakKeyDictionary` keyed on instruments. Results for historical or overlay markets are stored by `RiskKey`. Live market results are never cached.

Sources: [gs_quant/markets/core.py:54-500](), [gs_quant/markets/historical.py:30-124]()

---

## Risk Measures

Risk measures are typed objects that identify what quantity to compute. They are defined under `gs_quant/target/` and `gs_quant/common/`.

The `RiskMeasure` base class carries a `name` field (e.g., `'IRDelta'`, `'Price'`, `'EqDelta'`).

Common risk measures exposed from `gs_quant.risk`:

| Measure | Asset Class | Result Type |
|---------|-------------|-------------|
| `Price` | All | `FloatWithInfo` |
| `DollarPrice` | All | `FloatWithInfo` |
| `IRDelta` | Rates | `DataFrameWithInfo` |
| `IRVega` | Rates | `DataFrameWithInfo` |
| `EqDelta` | Equity | `FloatWithInfo` |
| `FXDelta` | FX | `DataFrameWithInfo` |
| `Cashflows` | All | `DataFrameWithInfo` |
| `ResolvedInstrumentValues` | All | `InstrumentBase` |

Sources: [gs_quant/risk/result_handlers.py:40-230](), [gs_quant/base.py:127-153](), [gs_quant/instrument/core.py:116-166]()

---

## RiskKey

`RiskKey` ([gs_quant/base.py:127-153]()) is a `namedtuple` that uniquely identifies a single risk calculation unit:

```
RiskKey(provider, date, market, params, scenario, risk_measure)
```

| Field | Type | Role |
|-------|------|------|
| `provider` | `Type[GenericRiskApi]` | API class used for computation |
| `date` | `dt.date` | Pricing date |
| `market` | `Market` | Market snapshot (close, live, overlay) |
| `params` | `RiskRequestParameters` | CSA, raw results flag, etc. |
| `scenario` | `Scenario` | Active scenario |
| `risk_measure` | `RiskMeasure` | Measure being computed |

Sources: [gs_quant/base.py:127-153]()

---

## GsRiskApi: Calculation Pipeline

`GsRiskApi` ([gs_quant/api/gs/risk.py:46-340]()) implements the transport layer for submitting `RiskRequest` objects to the GS Marquee pricing service.

**Calculation Pipeline**

```mermaid
sequenceDiagram
    participant "Instrument.calc()" as IC
    participant "PricingContext" as PC
    participant "RiskApi.run()" as RA
    participant "GsRiskApi.calc_multi()" as CM
    participant "GS Pricing Service" as SVC
    participant "get_results_ws / get_results_poll" as GR
    participant "result_handlers" as RH
    participant "PricingFuture" as PF

    IC->>PC: "calc(instrument, risk_measure)"
    PC->>RA: "dispatch RiskRequest queue"
    RA->>CM: "calc_multi(requests)"
    CM->>SVC: "POST /risk/calculate/bulk"
    SVC-->>CM: "reportId list"
    CM-->>RA: "request->reportId map"
    RA->>GR: "subscribe / poll for reportId"
    GR-->>RH: "raw result dict"
    RH-->>PF: "FloatWithInfo / DataFrameWithInfo"
```

Sources: [gs_quant/api/gs/risk.py:46-340](), [gs_quant/api/risk.py:56-300]()

### calc and calc_multi

| Method | Signature | Description |
|--------|-----------|-------------|
| `calc` | `(request: RiskRequest) -> Iterable` | Submits one request via `POST /risk/calculate` |
| `calc_multi` | `(requests: Iterable[RiskRequest]) -> dict` | Submits a batch via `POST /risk/calculate/bulk` using msgpack encoding |

The `_exec` classmethod ([gs_quant/api/gs/risk.py:67-84]()) handles both cases, choosing msgpack content type for bulk requests [gs_quant/api/gs/risk.py:69]().

### Result Retrieval: WebSocket vs. Polling

`get_results` ([gs_quant/api/gs/risk.py:92-106]()) selects the retrieval mode:

- **WebSocket** (`__get_results_ws`): Default for non-batch requests. Automatically reconnects on close codes `1000`, `1001`, `1006` [gs_quant/api/gs/risk.py:49]().
- **Polling** (`__get_results_poll`): Used when `POLL_FOR_BATCH_RESULTS = True` or when the WebSocket is unavailable [gs_quant/api/gs/risk.py:99-106]().

Sources: [gs_quant/api/gs/risk.py:92-340]()

---

## Result Type Hierarchy

All risk results extend `ResultInfo` ([gs_quant/risk/core.py:36-101]()) which carries `risk_key`, `unit`, `error`, and `request_id`.

**Result Class Hierarchy**

```mermaid
classDiagram
    class ResultInfo {
        +risk_key RiskKey
        +unit dict
        +error str
        +request_id str
        +raw_value()
    }
    class ScalarWithInfo {
        +compose(components)
    }
    class FloatWithInfo {
        +raw_value() float
    }
    class SeriesWithInfo {
        +raw_value() pd.Series
    }
    class DataFrameWithInfo {
        +raw_value() pd.DataFrame
    }
    class ErrorValue {
        +raw_value() None
    }

    ResultInfo <|-- ScalarWithInfo
    ResultInfo <|-- SeriesWithInfo
    ResultInfo <|-- DataFrameWithInfo
    ResultInfo <|-- ErrorValue
    ScalarWithInfo <|-- FloatWithInfo
```

- `FloatWithInfo` subclasses `float` and `ScalarWithInfo` [gs_quant/risk/core.py:189]().
- `DataFrameWithInfo` and `SeriesWithInfo` carry result metadata alongside pandas data structures [gs_quant/risk/core.py:24-30]().
- `ErrorValue` is returned when a calculation fails [gs_quant/risk/core.py:104-121]().

Sources: [gs_quant/risk/core.py:36-450]()

---

## Result Handlers

Result handlers ([gs_quant/risk/result_handlers.py]()) transform raw service responses into typed result objects.

**Handler Dispatch**

```mermaid
flowchart LR
    RAW["raw dict from service"] --> DISPATCH["result_handlers dict\n(result_handlers.py)"]
    DISPATCH -- "type=Error" --> EH["error_handler()\n→ ErrorValue"]
    DISPATCH -- "type=Risk" --> RH["risk_handler()\n→ FloatWithInfo or DataFrameWithInfo"]
    DISPATCH -- "type=Cashflows" --> CH["cashflows_handler()\n→ DataFrameWithInfo"]
    DISPATCH -- "type=NumberAndUnit" --> NUH["number_and_unit_handler()\n→ FloatWithInfo"]
```

| Handler | Output | Notes |
|---------|--------|-------|
| `risk_handler` | `FloatWithInfo` or `DataFrameWithInfo` | Handles scalar values or leg-level children [gs_quant/risk/result_handlers.py:151-166]() |
| `cashflows_handler` | `DataFrameWithInfo` | Maps cashflow fields like `payDate`, `payAmount`, `rate` [gs_quant/risk/result_handlers.py:82-102]() |
| `error_handler` | `ErrorValue` | Processes `errorString` and attaches `request_id` [gs_quant/risk/result_handlers.py:105-113]() |

Sources: [gs_quant/risk/result_handlers.py:40-230]()

---

## Factor Risk Model Integration

Factor risk models provide decomposition via `MarqueeRiskModel` and `FactorRiskModel` [gs_quant/models/risk_model.py:127-310]().

- **CRUD Operations**: Handled via `GsRiskModelApi` [gs_quant/models/risk_model.py:27]().
- **Data Measures**: Includes `Covariance_Matrix`, `Factor_Return`, `Specific_Risk`, etc. [gs_quant/target/risk_models.py:36-92]().
- **Asset Universe**: Managed through `RiskModelUniverseIdentifier` [gs_quant/target/risk_models.py:125-134]().

For full documentation see [Risk Models](#5.2).

Sources: [gs_quant/models/risk_model.py:1-310](), [gs_quant/target/risk_models.py:36-152]()

---

# Page: Risk Calculation System

# Risk Calculation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/markets/markets.py](gs_quant/markets/markets.py)
- [gs_quant/priceable.py](gs_quant/priceable.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/test/markets/test_pricing_context.py](gs_quant/test/markets/test_pricing_context.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Risk Calculation System is the core infrastructure for calculating risk measures on financial instruments. It coordinates across three layers:

- **Instrument layer**: `Instrument.calc()` and the `Priceable` base class provide the user-facing API for triggering calculations [[gs_quant/instrument/core.py:116-166]]().
- **Context layer**: `PricingContext` controls pricing parameters, collects pending calculation requests, and manages `PricingFuture` objects [[gs_quant/markets/core.py:80-152]]().
- **API layer**: `GsRiskApi` serializes requests, communicates with the Marquee backend via HTTP POST and WebSocket/polling, and processes results through a registry of typed result handler functions [[gs_quant/api/gs/risk.py:46-85]]().

The `RiskKey` named tuple is the internal identifier linking a provider, date, market, parameters, scenario, and risk measure into a single hashable key used throughout the pipeline [[gs_quant/base.py:128-159]]().

For information about risk models and factor analysis, see page 5.2. For portfolio-level risk management workflows, see page 5.3.

## System Architecture

The following diagram maps the full call chain from `Instrument.calc()` to the Marquee backend and back, using the actual class and method names from the codebase.

**Diagram: End-to-end calculation call chain**

```mermaid
graph TD
    INST_CALC["Instrument.calc(risk_measure)<br/>instrument/core.py"] --> PC_CALC["PricingContext._calc(instrument, risk_key)<br/>markets/core.py"]
    PC_CALC --> PEND["added to __pending dict<br/>PricingFuture returned to caller"]
    PEND --> EXIT["PricingContext.__exit__<br/>calls _calc_pending()"]
    EXIT --> BUILD["RiskRequest built from batched RiskKeys<br/>target/risk.py"]
    BUILD --> RUN["RiskApi.run(requests)<br/>api/risk.py"]
    RUN --> EXEC["GsRiskApi._exec(request)<br/>api/gs/risk.py"]
    EXEC --> POST["POST /risk/calculate<br/>or /risk/calculate/bulk"]
    POST --> ASYNC_Q{"wait_for_results?"}
    ASYNC_Q -->|"False (batch/async)"| GETRES["get_results_ws() or get_results_poll()"]
    ASYNC_Q -->|"True (sync)"| DIRECT["Result in HTTP response body"]
    GETRES --> HANDLE["result_handlers[result_type](result, risk_key, inst)<br/>risk/result_handlers.py"]
    DIRECT --> HANDLE
    HANDLE --> TYPED["FloatWithInfo / DataFrameWithInfo / ErrorValue"]
    TYPED --> SETRES["PricingFuture.set_result(value)"]
```

Sources: [[gs_quant/api/risk.py:174-212]](), [[gs_quant/api/gs/risk.py:53-85]](), [[gs_quant/markets/core.py:80-152]](), [[gs_quant/instrument/core.py:116-166]]()

## Core Components

### RiskApi Classes

The system uses an abstract base class pattern with specific implementations:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `RiskApi` | Abstract base for risk calculation APIs | `calc()`, `calc_multi()`, `get_results()` [[gs_quant/api/risk.py:56]]() |
| `GsRiskApi` | Goldman Sachs specific implementation | `calc()`, `_exec()`, `get_results()` [[gs_quant/api/gs/risk.py:46]]() |
| `GenericRiskApi` | Abstract base with session management | `populate_pending_futures()`, `build_keyed_results()` [[gs_quant/api/risk.py:40]]() |

```mermaid
graph TB
    subgraph "Risk API Hierarchy"
        GENAPI["GenericRiskApi<br/>(Abstract)"]
        RAPI["RiskApi<br/>(Abstract)"]
        GSAPI["GsRiskApi<br/>(Concrete)"]
        
        GENAPI --> RAPI
        RAPI --> GSAPI
    end
    
    subgraph "Key Methods"
        CALC["calc(request)"]
        MULTI["calc_multi(requests)"]
        RESULTS["get_results(responses, results)"]
        EXEC["_exec(request)"]
    end
    
    subgraph "Session Management"
        SESSION["get_session()"]
        POPULATE["populate_pending_futures()"]
        BUILD["build_keyed_results()"]
    end
    
    GSAPI --> CALC
    GSAPI --> MULTI
    GSAPI --> RESULTS
    GSAPI --> EXEC
    
    RAPI --> SESSION
    GENAPI --> POPULATE
    GENAPI --> BUILD
```

Sources: [[gs_quant/api/risk.py:40-106]](), [[gs_quant/api/gs/risk.py:46-91]]()

### Request Processing Flow

The `RiskApi.run()` method [[gs_quant/api/risk.py:174-212]]() manages concurrency using asyncio queues and a background thread for HTTP dispatch. The key stages are:

1. Requests are chunked and enqueued into `outstanding_requests`.
2. A daemon thread calls `calc_multi()` → `GsRiskApi._exec()` for each chunk [[gs_quant/api/gs/risk.py:53-60]]().
3. Responses are placed on an `asyncio.Queue`.
4. For async mode, a `get_results` task subscribes to WebSocket or polls for results [[gs_quant/api/gs/risk.py:92-106]]().
5. `build_keyed_results()` applies the appropriate handler from `result_handlers` for each result [[gs_quant/api/risk.py:51-53]]().
6. Each `PricingFuture` in `__pending` is resolved [[gs_quant/api/risk.py:74-80]]().

**Diagram: Async queue architecture in RiskApi.run()**

```mermaid
graph LR
    subgraph "Main Thread"
        REQS["requests list"]
        OUTSTQ["outstanding_requests<br/>queue.Queue"]
        RAWRES["raw_results<br/>asyncio.Queue"]
    end
    subgraph "Dispatch Thread (daemon)"
        DRAIN_OUT["drain_queue(outstanding_requests)"]
        CALC["calc_multi() -> GsRiskApi._exec()"]
        ENQRESP["enqueue(responses, results)"]
    end
    subgraph "Result Handler (async task)"
        RESPQ["responses<br/>asyncio.Queue"]
        GET_RES["get_results(responses, raw_results)"]
        PROC["build_keyed_results()"]
    end
    subgraph "Output"
        PENDING["pending dict<br/>(RiskKey, Priceable) -> PricingFuture"]
        FUTURES["PricingFuture.set_result()"]
    end

    REQS --> OUTSTQ
    OUTSTQ --> DRAIN_OUT
    DRAIN_OUT --> CALC
    CALC --> ENQRESP
    ENQRESP --> RESPQ
    RESPQ --> GET_RES
    GET_RES --> RAWRES
    RAWRES --> PROC
    PROC --> PENDING
    PENDING --> FUTURES
```

Sources: [[gs_quant/api/risk.py:174-212]](), [[gs_quant/api/gs/risk.py:154-213]]()

### RiskKey

`RiskKey` is a named tuple defined in [[gs_quant/base.py:128-159]]() that serves as the unique identity for a single calculation unit throughout the pipeline.

```python
class RiskKey(namedtuple('RiskKey', ('provider', 'date', 'market', 'params', 'scenario', 'risk_measure'))):
```

| Field | Type | Description |
|-------|------|-------------|
| `provider` | `GenericRiskApi` | The API class that will execute the calculation (e.g. `GsRiskApi`) |
| `date` | `dt.date` | The pricing date |
| `market` | `Market` | The market data source (e.g. `CloseMarket`, `LiveMarket`) |
| `params` | `RiskRequestParameters` | CSA term, raw results flag, market behaviour |
| `scenario` | `Scenario` or `None` | Optional scenario overlay (e.g. `MarketDataScenario`) |
| `risk_measure` | `RiskMeasure` | The risk measure to compute (e.g. `IRDelta`, `Price`) |

Sources: [[gs_quant/base.py:128-159]]()

## PricingContext

`PricingContext` in [[gs_quant/markets/core.py:80-152]]() is the central orchestrator. It is a `ContextBaseWithDefault`, meaning it can be used as a Python context manager and also has a global `current` instance. When used as a context manager, all `Instrument.calc()` calls within the block accumulate and are dispatched as a batch when the block exits.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pricing_date` | `dt.date` | today | Date for pricing calculations [[gs_quant/markets/core.py:108]]() |
| `market_data_location` | `PricingLocation` | LDN | Market data source location (`NYC`, `LDN`, `HKG`) [[gs_quant/markets/core.py:109]]() |
| `is_async` | `bool` | `False` | Return futures immediately without blocking [[gs_quant/markets/core.py:110]]() |
| `is_batch` | `bool` | `False` | For calculations expected to run > 3 minutes [[gs_quant/markets/core.py:111]]() |
| `use_cache` | `bool` | `False` | Store results in `PricingCache` [[gs_quant/markets/core.py:113]]() |
| `provider` | `GenericRiskApi` | `None` | Override the default `GsRiskApi` provider [[gs_quant/markets/core.py:102]]() |

Sources: [[gs_quant/markets/core.py:85-152]]()

### Lifecycle and Cache

The `PricingCache` [[gs_quant/markets/core.py:54-76]]() is a `WeakKeyDictionary` keyed by instrument. Results are stored keyed by `RiskKey`. Results are not stored for `ErrorValue` results or `LiveMarket` keys [[gs_quant/markets/core.py:71-72]]().

`HistoricalPricingContext` [[gs_quant/markets/historical.py:30-124]]() extends `PricingContext` to iterate over a date range, constructing a separate `RiskKey` per date with `CloseMarket`. Its `calc()` method returns a `HistoricalPricingFuture` wrapping a list of per-date `PricingFuture` objects [[gs_quant/markets/historical.py:112-124]]().

Sources: [[gs_quant/markets/core.py:54-76]](), [[gs_quant/markets/historical.py:30-124]]()

## Instrument Base Class

The `Instrument` class in [[gs_quant/instrument/core.py:44-214]]() is the concrete base for all financial instruments. It extends `PriceableImpl` and `InstrumentBase`.

### Class-level Provider

```python
class Instrument(PriceableImpl, InstrumentBase):
    PROVIDER = GsRiskApi
```

Every `Instrument` subclass uses `GsRiskApi` as its default provider [[gs_quant/instrument/core.py:45]](). The `provider` property exposes `self.PROVIDER`, which `PricingContext` reads when constructing a `RiskKey` [[gs_quant/instrument/core.py:71-72]]().

### Key Methods

| Method | Description |
|--------|-------------|
| `calc(risk_measure, fn=None)` | Calculate a risk measure; returns a result or `PricingFuture` [[gs_quant/instrument/core.py:116]]() |
| `resolve(in_place=True)` | Resolve unspecified instrument properties using `ResolvedInstrumentValues` [[gs_quant/instrument/core.py:74]]() |

**`Instrument.calc()`** [[gs_quant/instrument/core.py:116-214]]() creates a `RiskKey` via the active `PricingContext`. It handles `MultiScenario` contexts by wrapping futures in `MultipleScenarioFuture` [[gs_quant/instrument/core.py:170-175]]() and supports multiple risk measures via `MultipleRiskMeasureFuture` [[gs_quant/instrument/core.py:184]]().

Sources: [[gs_quant/instrument/core.py:44-214]]()

## Communication Mechanisms

The system supports multiple communication patterns via `GsRiskApi`:

| Method | Use Case | Implementation |
|--------|----------|----------------|
| HTTP POST | Synchronous and bulk requests | `GsRiskApi._exec()` [[gs_quant/api/gs/risk.py:67]]() |
| WebSocket | Async result subscription (default) | `GsRiskApi.__get_results_ws()` [[gs_quant/api/gs/risk.py:154]]() |
| HTTP Polling | Fallback mechanism | `GsRiskApi.__get_results_poll()` [[gs_quant/api/gs/risk.py:108]]() |

`GsRiskApi.get_results()` [[gs_quant/api/gs/risk.py:92-106]]() selects the mechanism: if `POLL_FOR_BATCH_RESULTS` is `True` it uses polling; otherwise it attempts WebSocket and falls back to polling on `WebsocketUnavailable`.

### WebSocket Message Protocol

Each result message arriving over the WebSocket has the format `<REQUEST_ID>;<STATUS_CHAR><DATA>` [[gs_quant/api/gs/risk.py:183]](). The status character determines decoding [[gs_quant/api/gs/risk.py:185-198]]():

| Status Char | Encoding | Description |
|------------|----------|-------------|
| `E` | UTF-8 | Error string |
| `R` | JSON | JSON-encoded result |
| `B` | Msgpack | Raw binary msgpack (preferred) |

Sources: [[gs_quant/api/gs/risk.py:92-213]]()

## Result Processing

### Result Handler System

The `result_handlers` system maps result type strings returned by the API to Python handler functions [[gs_quant/risk/result_handlers.py]]().

**Diagram: Result type to handler function mapping**

```mermaid
graph LR
    subgraph "API Result Type Strings"
        T_ERR["Error"]
        T_RISK["Risk"]
        T_CF["IRPCashflowTable"]
        T_MSG["Message"]
        T_NUM["NumberAndUnit"]
        T_DICT["Dict"]
    end

    subgraph "Handler Functions (risk/result_handlers.py)"
        H_ERR["error_handler()"]
        H_RISK["risk_handler()"]
        H_CF["cashflows_handler()"]
        H_MSG["message_handler()"]
        H_NUM["number_and_unit_handler()"]
        H_DICT["dict_risk_handler()"]
    end

    subgraph "Return Types (risk/core.py)"
        R_ERR["ErrorValue"]
        R_FLOAT["FloatWithInfo"]
        R_DF["DataFrameWithInfo"]
        R_STR["StringWithInfo"]
        R_DICT["DictWithInfo"]
    end

    T_ERR --> H_ERR --> R_ERR
    T_RISK --> H_RISK --> R_FLOAT
    T_CF --> H_CF --> R_DF
    T_MSG --> H_MSG --> R_STR
    T_NUM --> H_NUM --> R_FLOAT
    T_DICT --> H_DICT --> R_DICT
```

Sources: [[gs_quant/risk/result_handlers.py:82-153]](), [[gs_quant/risk/core.py:37-230]]()

### Key Result Handlers

- **`cashflows_handler`**: Formats instrument cashflow tables into `DataFrameWithInfo` [[gs_quant/risk/result_handlers.py:82-102]]().
- **`risk_handler`**: Handles scalar risk values and leg valuations [[gs_quant/risk/result_handlers.py:151-165]]().
- **`error_handler`**: Processes error strings and creates `ErrorValue` objects [[gs_quant/risk/result_handlers.py:105-113]]().
- **`number_and_unit_handler`**: Extracts values and units (e.g., Currency) into `FloatWithInfo` [[gs_quant/risk/result_handlers.py:132-135]]().

Sources: [[gs_quant/risk/result_handlers.py:82-165]]()

---

# Page: Risk Models

# Risk Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/risk_models.py](gs_quant/api/gs/risk_models.py)
- [gs_quant/markets/factor.py](gs_quant/markets/factor.py)
- [gs_quant/models/risk_model.py](gs_quant/models/risk_model.py)
- [gs_quant/models/risk_model_utils.py](gs_quant/models/risk_model_utils.py)
- [gs_quant/target/risk_models.py](gs_quant/target/risk_models.py)
- [gs_quant/test/models/test_risk_model.py](gs_quant/test/models/test_risk_model.py)
- [gs_quant/test/timeseries/test_measures_risk_models.py](gs_quant/test/timeseries/test_measures_risk_models.py)
- [gs_quant/timeseries/measures_risk_models.py](gs_quant/timeseries/measures_risk_models.py)

</details>



This page documents the factor risk model subsystem: the class hierarchy used to represent and interact with Marquee risk models, the API layer that performs CRUD operations and data I/O, utilities for batching large data uploads, and the time series `plot_measure` functions that expose risk model outputs as analytical series.

This page focuses on the `MarqueeRiskModel` / `FactorRiskModel` / `MacroRiskModel` class tree. For how risk measures flow through the pricing pipeline (e.g., `IRDelta`, `FXDelta`), see [Risk Calculation System](#5.1). For factor exposure and PnL analytics surfaced through portfolio reports, see [Portfolio Management](#4.2).

---

## Architecture Overview

The risk model subsystem spans three layers: model management classes in `gs_quant/models/`, an API client in `gs_quant/api/gs/`, target data models in `gs_quant/target/`, and time series measure functions in `gs_quant/timeseries/`.

**Component map**

```mermaid
graph TD
    subgraph "gs_quant/models/"
        ["RiskModel"]
        ["MarqueeRiskModel"]
        ["FactorRiskModel"]
        ["MacroRiskModel"]
        ["risk_model_utils"]
        ["RiskModel"] --> ["MarqueeRiskModel"]
        ["MarqueeRiskModel"] --> ["FactorRiskModel"]
        ["MarqueeRiskModel"] --> ["MacroRiskModel"]
        ["MarqueeRiskModel"] --> ["risk_model_utils"]
        ["FactorRiskModel"] --> ["risk_model_utils"]
    end
    subgraph "gs_quant/markets/"
        ["Factor"]
    end
    subgraph "gs_quant/api/gs/"
        ["GsRiskModelApi"]
        ["GsFactorRiskModelApi"]
        ["GsRiskModelApi"] --> ["GsFactorRiskModelApi"]
    end
    subgraph "gs_quant/target/"
        ["RiskModel_Target"]
        ["RiskModelData"]
        ["RiskModelDataMeasure"]
        ["Factor_Target"]
    end
    subgraph "gs_quant/timeseries/"
        ["measures_risk_models"]
    end

    ["MarqueeRiskModel"] --> ["GsRiskModelApi"]
    ["FactorRiskModel"] --> ["GsFactorRiskModelApi"]
    ["MacroRiskModel"] --> ["GsFactorRiskModelApi"]
    ["Factor"] --> ["GsFactorRiskModelApi"]
    ["measures_risk_models"] --> ["MarqueeRiskModel"]
    ["measures_risk_models"] --> ["FactorRiskModel"]
    ["measures_risk_models"] --> ["Factor"]
    ["GsRiskModelApi"] --> ["RiskModel_Target"]
    ["GsFactorRiskModelApi"] --> ["RiskModelData"]
    ["GsFactorRiskModelApi"] --> ["RiskModelDataMeasure"]
    ["GsFactorRiskModelApi"] --> ["Factor_Target"]
```

Sources: [gs_quant/models/risk_model.py:1-65](), [gs_quant/api/gs/risk_models.py:1-50](), [gs_quant/target/risk_models.py:1-65](), [gs_quant/timeseries/measures_risk_models.py:1-40]()

---

## Class Hierarchy

**Model class inheritance**

```mermaid
classDiagram
    class RiskModel {
        +id str
        +name str
    }
    class MarqueeRiskModel {
        +type RiskModelType
        +vendor str
        +version float
        +coverage RiskModelCoverage
        +universe_identifier UniverseIdentifier
        +term RiskModelTerm
        +universe_size int
        +entitlements Entitlements
        +description str
        +expected_update_time time
        +save()
        +delete()
        +get_classmethod()
        +get_dates()
        +get_calendar()
        +upload_calendar()
        +get_missing_dates()
        +get_most_recent_date_from_calendar()
        +get_asset_universe()
        +get_factor()
        +get_many_factors()
        +get_factor_data()
        +get_factor_returns_by_name()
        +get_factor_returns_by_id()
        +get_universe_exposure()
        +get_specific_risk()
        +get_intraday_factor_data()
        +save_factor_metadata()
        +delete_factor_metadata()
        +get_data()
    }
    class FactorRiskModel {
        +get_covariance_matrix()
        +get_total_risk()
        +get_predicted_beta()
        +get_historical_beta()
        +get_factor_standard_deviation()
        +get_factor_mean()
        +get_factor_cross_sectional_mean()
        +get_factor_cross_sectional_standard_deviation()
        +upload_data()
    }
    class MacroRiskModel {
        +get_r_squared()
        +get_fair_value_gap()
    }
    RiskModel <|-- MarqueeRiskModel
    MarqueeRiskModel <|-- FactorRiskModel
    MarqueeRiskModel <|-- MacroRiskModel
```

Sources: [gs_quant/models/risk_model.py:91-175](), [gs_quant/test/models/test_risk_model.py:24-25]()

### RiskModel

`RiskModel` [gs_quant/models/risk_model.py:95-125]() is a minimal base class holding `id` and `name`. It is not used directly.

### MarqueeRiskModel

`MarqueeRiskModel` [gs_quant/models/risk_model.py:127-257]() is the primary class for interacting with risk models registered on Marquee. It is constructed with the fields required by the Marquee API:

| Parameter | Type | Description |
|---|---|---|
| `id_` | `str` | Marquee risk model identifier |
| `name` | `str` | Human-readable model name |
| `type_` | `RiskModelType` | e.g. `Factor`, `Macro`, `Thematic` |
| `vendor` | `str` | Model provider (e.g. `"GS"`, `"Barra"`) |
| `version` | `float` | Model version number |
| `coverage` | `CoverageType` | `Country`, `Global`, `Region`, `Market_Type` |
| `universe_identifier` | `UniverseIdentifier` | Identifier type data was uploaded with (`gsid`, `sedol`, etc.) |
| `term` | `Term` | Investment horizon: `Trading`, `Daily`, `Short`, `Medium`, `Long` |
| `universe_size` | `int` | Optional: expected number of assets |
| `entitlements` | `Entitlements` or `dict` | Access control |
| `description` | `str` | Optional description |
| `expected_update_time` | `dt.time` | Optional expected daily update time |

### FactorRiskModel

`FactorRiskModel` extends `MarqueeRiskModel` with methods specific to equity factor models: covariance matrix retrieval, total and specific risk, predicted/historical beta, and data upload. This is the class used for models such as Barra USMEDS, Wolfe DM, or Axioma.

### MacroRiskModel

`MacroRiskModel` extends `MarqueeRiskModel` with `get_r_squared` and `get_fair_value_gap`, which are specific to macro model output measures.

Sources: [gs_quant/models/risk_model.py:127-400]()

---

## API Layer

### GsRiskModelApi and GsFactorRiskModelApi

Both are defined in [gs_quant/api/gs/risk_models.py](). All methods delegate HTTP calls through `GsSession.current`.

**API endpoint map**

```mermaid
graph LR
    subgraph "GsRiskModelApi"
        ["create_risk_model"] -- "POST /risk/models" --> ["GsSession"]
        ["get_risk_model"] -- "GET /risk/models/{id}" --> ["GsSession"]
        ["get_risk_models"] -- "GET /risk/models?..." --> ["GsSession"]
        ["update_risk_model"] -- "PUT /risk/models/{id}" --> ["GsSession"]
        ["delete_risk_model"] -- "DEL /risk/models/{id}" --> ["GsSession"]
        ["get_risk_model_calendar"] -- "GET /risk/models/{id}/calendar" --> ["GsSession"]
        ["upload_risk_model_calendar"] -- "PUT /risk/models/{id}/calendar" --> ["GsSession"]
        ["get_risk_model_dates"] -- "GET /risk/models/{id}/dates" --> ["GsSession"]
    end
    subgraph "GsFactorRiskModelApi"
        ["get_risk_model_factors"] -- "GET /risk/models/{id}/factors" --> ["GsSession"]
        ["create_risk_model_factor"] -- "POST /risk/models/{id}/factors" --> ["GsSession"]
        ["update_risk_model_factor"] -- "PUT /risk/models/{id}/factors/{fid}" --> ["GsSession"]
        ["delete_risk_model_factor"] -- "DEL /risk/models/{id}/factors/{fid}" --> ["GsSession"]
        ["get_risk_model_factor_data"] -- "GET /risk/models/{id}/factors/data" --> ["GsSession"]
        ["get_risk_model_factor_data_intraday"] -- "GET /risk/models/{id}/factors/data/intraday" --> ["GsSession"]
        ["upload_risk_model_data"] -- "POST /risk/models/data/{id}" --> ["GsSession"]
        ["get_risk_model_data"] -- "POST /risk/models/data/{id}/query" --> ["GsSession"]
    end
```

Sources: [gs_quant/api/gs/risk_models.py:51-279]()

`get_risk_model`, `get_risk_model_calendar`, `get_risk_model_dates`, `get_risk_model_factor_data`, `get_risk_model_factor_data_intraday`, and `get_risk_model_data` are decorated with `@backoff.on_exception` to retry on `MqTimeoutError`, `MqInternalServerError` (up to 5 times with exponential backoff), and `MqRateLimitedError` (constant 90-second wait, up to 5 retries). [gs_quant/api/gs/risk_models.py:59-62](), [gs_quant/api/gs/risk_models.py:107-110](), [gs_quant/api/gs/risk_models.py:158-161]().

---

## Model Management (CRUD)

### Creating and Saving a Model

`MarqueeRiskModel.save()` [gs_quant/models/risk_model.py:381-400]() constructs a `RiskModelBuilder` (alias for the target `RiskModel` dataclass) and attempts `GsRiskModelApi.create_risk_model`. If the model already exists (raises `MqRequestError`), it falls back to `GsRiskModelApi.update_risk_model`.

### Loading a Model

```python
model = FactorRiskModel.get("BARRA_USMEDS")
```

`MarqueeRiskModel.get()` [gs_quant/models/risk_model.py:402-410]() calls `GsRiskModelApi.get_risk_model` then invokes `cls.from_target(model)` to convert the `RiskModelBuilder` dataclass into the appropriate Python class instance.

### Deleting a Model

`MarqueeRiskModel.delete()` calls `GsRiskModelApi.delete_risk_model(self.id)` [gs_quant/models/risk_model.py:412-416]().

---

## Calendar and Date Management

```python
model.get_dates(start_date, end_date)          # dates with published data
model.get_calendar(start_date, end_date)        # RiskModelCalendar (business_dates)
model.get_missing_dates(start_date, end_date)   # calendar dates missing data
model.get_most_recent_date_from_calendar()      # T-1 business day
model.upload_calendar(calendar)                 # PUT calendar
```

`RiskModelCalendar` [gs_quant/target/risk_models.py:174-181]() is a simple dataclass holding `business_dates: tuple[datetime.date, ...]`.

`get_missing_dates` [gs_quant/models/risk_model.py:336-373]() computes the set difference between the calendar and actually-posted dates, defaulting end date to yesterday.

Sources: [gs_quant/models/risk_model.py:258-379](), [gs_quant/target/risk_models.py:174-181]()

---

## Data Retrieval

All high-level data retrieval methods ultimately call `MarqueeRiskModel.get_data`, which invokes `GsFactorRiskModelApi.get_risk_model_data` (a POST to `/risk/models/data/{id}/query`).

**Data retrieval call chain**

```mermaid
graph TD
    user["User code"]
    hm["High-level methods\n(get_factor_returns_by_name,\nget_covariance_matrix, etc.)"]
    gd["MarqueeRiskModel.get_data()"]
    api["GsFactorRiskModelApi.get_risk_model_data()\nPOST /risk/models/data/{id}/query"]
    utils["risk_model_utils\n(build_factor_data_map,\nget_covariance_matrix_dataframe,\nbuild_asset_data_map, etc.)"]
    result["pd.DataFrame or dict"]

    user --> hm
    hm --> gd
    gd --> api
    api --> utils
    utils --> result
```

Sources: [gs_quant/models/risk_model.py:870-912](), [gs_quant/api/gs/risk_models.py:255-279]()

### Query Parameters

`get_data` accepts:

| Parameter | Type | Description |
|---|---|---|
| `start_date` | `dt.date` | Start of range |
| `end_date` | `dt.date` | End of range (defaults to last published date) |
| `assets` | `DataAssetsRequest` | Asset identifier type and list of IDs to filter by |
| `measures` | `List[Measure]` | Which data measures to include |
| `factors` | `list` | Factor names to limit results to |
| `limit_factors` | `bool` | Whether to limit factor data to those relevant to the requested assets |

`RiskModelDataAssetsRequest` [gs_quant/target/risk_models.py:283-287]() specifies both the identifier type (`RiskModelUniverseIdentifierRequest`) and the list of asset IDs to query:

```python
from gs_quant.target.risk_models import RiskModelDataAssetsRequest, RiskModelUniverseIdentifierRequest
assets = RiskModelDataAssetsRequest(
    identifier=RiskModelUniverseIdentifierRequest.bbid,
    universe=["GS UN", "AAPL UW"]
)
```

### Factor Data

```python
# Returns a DataFrame with factor metadata (name, identifier, type, factorCategory, etc.)
factor_data = model.get_factor_data(start_date, end_date)

# Filter by category
factor_data = model.get_factor_data(start_date, end_date, category_filter=["Style"])

# Return only Factor-type rows (excludes Aggregations)
factor_data = model.get_factor_data(start_date, end_date, factor_type=FactorType.Factor)
```

`get_factor_data` [gs_quant/models/risk_model.py:677-787]() calls `GsFactorRiskModelApi.get_risk_model_factor_data` (GET `/risk/models/{id}/factors/data`) and returns a `DataFrame` by default. Pass `format=ReturnFormat.JSON` for a raw list of dicts.

### Factor Returns

```python
# Keyed by factor name (DataFrame: index=date, columns=factor_name)
returns = model.get_factor_returns_by_name(start_date, end_date)

# Keyed by factor id
returns = model.get_factor_returns_by_id(start_date, end_date)
```

Both delegate to `_get_factor_data_measure` [gs_quant/models/risk_model.py:870-891]() which calls `get_data` with `Measure.Factor_Return`, then processes results using `build_factor_data_map`.

### Covariance Matrix

```python
cov = model.get_covariance_matrix(start_date, end_date)
# Returns DataFrame with MultiIndex (date, factor_name) x factor_name columns
```

`get_covariance_matrix_dataframe` [gs_quant/models/risk_model_utils.py:197-210]() reshapes the raw list of `covarianceMatrix` arrays from the API into a concatenated DataFrame keyed by date, with factor names as both row and column labels.

### Asset Universe and Exposures

```python
# Full universe for all dates
universe = model.get_asset_universe(start_date, end_date)

# Factor exposures for specific assets (DataFrame: MultiIndex (asset, date) x factor)
exposures = model.get_universe_exposure(start_date, end_date, assets=assets)
```

### Asset-Level Risk Measures

```python
specific_risk = model.get_specific_risk(start_date, end_date, assets=assets)
total_risk     = model.get_total_risk(start_date, end_date, assets=assets)
hist_beta      = model.get_historical_beta(start_date, end_date, assets=assets)
pred_beta      = model.get_predicted_beta(start_date, end_date, assets=assets)
```

All use `_get_asset_data_measure` [gs_quant/models/risk_model.py:893-911]() which calls `build_asset_data_map` from `risk_model_utils`.

### Intraday Factor Data

```python
intraday = model.get_intraday_factor_data(
    start_time=dt.datetime.now() - dt.timedelta(hours=3),
    end_time=dt.datetime.now(),
    factors=["Momentum", "Value"],
    data_source=IntradayFactorDataSource.GS_FMP
)
```

Calls `GsFactorRiskModelApi.get_risk_model_factor_data_intraday` (GET `/risk/models/{id}/factors/data/intraday`). The `IntradayFactorDataSource` enum [gs_quant/api/gs/risk_models.py:40-49]() values are: `GS_FMP`, `GS_REGRESSION`, `BARRA`, `AXIOMA`, `WOLFE`, `QI`.

Sources: [gs_quant/models/risk_model.py:412-971](), [gs_quant/models/risk_model_utils.py:80-234]()

---

## The Factor Class

`Factor` [gs_quant/markets/factor.py:49-307]() represents an individual factor from a risk model and provides direct analytics methods. Instances are returned by `MarqueeRiskModel.get_factor()` and `get_many_factors()`.

| Method | Returns | Description |
|---|---|---|
| `covariance(other, start, end)` | `DataFrame` or `dict` | Annualized covariance time series (×252) |
| `variance(start, end)` | `DataFrame` or `dict` | Annualized variance time series |
| `volatility(start, end)` | `DataFrame` or `dict` | Annualized volatility time series |
| `correlation(other, start, end)` | `DataFrame` or `dict` | Correlation time series |
| `returns(start, end)` | `DataFrame` or `dict` | Daily factor return time series |
| `intraday_returns(start_time, end_time)` | `DataFrame` or `dict` | Intraday factor returns |

All methods accept a `format: ReturnFormat` argument (`ReturnFormat.DATA_FRAME` or `ReturnFormat.JSON`).

Internally, `covariance` and `correlation` call `GsFactorRiskModelApi.get_risk_model_data` with `RiskModelDataMeasure.Covariance_Matrix`, then process results using `get_covariance_matrix_dataframe`. `volatility` uses `RiskModelDataMeasure.Factor_Volatility` and `build_factor_volatility_dataframe`. `returns` uses `RiskModelDataMeasure.Factor_Return` and `build_factor_data_map`.

Sources: [gs_quant/markets/factor.py:49-307]()

---

## Data Upload

`FactorRiskModel.upload_data` [gs_quant/models/risk_model.py:1330-1363]() batches and uploads a day's worth of model data through `GsFactorRiskModelApi.upload_risk_model_data`.

### Upload Data Schema

`RiskModelData` [gs_quant/target/risk_models.py:321-334]() is the top-level upload container:

| Field | Type | Required |
|---|---|---|
| `date` | `datetime.date` | Yes |
| `asset_data` | `RiskModelAssetData` | For factor models |
| `factor_data` | `tuple[RiskModelFactorData, ...]` | For factor models |
| `covariance_matrix` | `tuple[tuple[float, ...], ...]` | For factor models |
| `issuer_specific_covariance` | `RiskModelIssuerSpecificCovarianceData` | Optional |
| `factor_portfolios` | `RiskModelFactorPortfoliosData` | Optional |

`RiskModelAssetData` [gs_quant/target/risk_models.py:226-265]() required fields:
- `universe`: `tuple[str, ...]` — asset IDs (using `universe_identifier` type)
- `specific_risk`: `tuple[float, ...]`
- `factor_exposure`: `tuple[RiskModelFactorExposure, ...]` — each element is `Dict[factor_id, float]`

### Batching Strategy

Large datasets are split across multiple POST requests. `batch_and_upload_partial_data` [gs_quant/models/risk_model_utils.py:322-348]() handles this:

1. **Factor data** (including covariance matrix) is uploaded first as a single request with `partialUpload=true`.
2. **Asset data**, `issuerSpecificCovariance`, and `factorPortfolios` are each batched independently by `_batch_input_data`, which calculates `split_num = ceil(universe_size / max_asset_size)` and slices each array field uniformly.
3. Between requests, a random sleep of 3–7 seconds (`random.uniform(3, 7)`) is inserted to avoid rate limits.
4. Each batch request passes `targetUniverseSize` to the API. The final batch sets `finalUpload=true`.

Retry logic (`_repeat_try_catch_request`) wraps each upload call, retrying up to 5 times with exponential backoff on `MqRequestError` with `status >= 500` or `status == 429`.

**Upload flow**

```mermaid
sequenceDiagram
    participant FRM as "FactorRiskModel.upload_data()"
    participant U as "batch_and_upload_partial_data()"
    participant API as "GsFactorRiskModelApi.upload_risk_model_data()"
    participant GS as "POST /risk/models/data/{id}"

    FRM->>U: data dict, max_asset_size
    U->>API: factor_data + covariance_matrix (partialUpload=true)
    API->>GS: POST
    U->>U: sleep(3-7s)
    loop "asset_data batches"
        U->>API: asset_data chunk (partialUpload=true, targetUniverseSize=N)
        API->>GS: POST
        U->>U: sleep(3-7s)
    end
    loop "optional data (ISC, PFP) batches"
        U->>API: optional chunk (partialUpload=true, finalUpload=true on last)
        API->>GS: POST
    end
```

### Asset Coverage Dataset

`batch_and_upload_coverage_data` [gs_quant/models/risk_model_utils.py:368-380]() uploads asset IDs to the `RISK_MODEL_ASSET_COVERAGE` dataset via `GsDataApi.upload_data`. This records which assets the model covers for discoverability purposes.

Sources: [gs_quant/models/risk_model_utils.py:322-380](), [gs_quant/api/gs/risk_models.py:230-278](), [gs_quant/target/risk_models.py:226-334]()

---

## Enumerations

The following enums are defined in `gs_quant/target/risk_models.py` and imported into `gs_quant/models/risk_model.py`:

| Enum | Values |
|---|---|
| `RiskModelCoverage` | `Country`, `Global`, `Market_Type`, `Region` |
| `RiskModelTerm` | `Trading`, `Daily`, `Short`, `Medium`, `Long` |
| `RiskModelUniverseIdentifier` | `sedol`, `bcid`, `cusip`, `gsid`, `isin` (upload identifier) |
| `RiskModelUniverseIdentifierRequest` | `gsid`, `bbid`, `bcid`, `cusip`, `sedol`, `ric`, `ticker`, `primeId`, `isin` (query identifier) |
| `RiskModelEventType` | `Risk_Model`, `Risk_Model_PFP_Data`, `Risk_Model_ISC_Data`, `Risk_Model_AWS`, `Risk_Model_PFP_Data_AWS`, `Risk_Model_ISC_Data_AWS` |

Additional enums defined in `gs_quant/models/risk_model.py`:

| Enum | Values | Purpose |
|---|---|---|
| `ReturnFormat` | `JSON`, `DATA_FRAME` | Format of method return value |
| `Unit` | `PERCENT`, `STANDARD_DEVIATION` | Unit for risk measures |
| `FactorType` | `Factor`, `Category` | Filter factor queries to individual factors or categories |

`RiskModelDataMeasure` [gs_quant/target/risk_models.py:36-92]() is a large enum covering all queryable data measures. Selected values:

| Measure | API Field |
|---|---|
| `Asset_Universe` | universe |
| `Specific_Risk` | specificRisk |
| `Total_Risk` | totalRisk |
| `Historical_Beta` | historicalBeta |
| `Predicted_Beta` | predictedBeta |
| `Universe_Factor_Exposure` | factorExposure |
| `Factor_Return` | factorReturn |
| `Factor_Standard_Deviation` | factorStandardDeviation |
| `Covariance_Matrix` | covarianceMatrix |
| `Factor_Volatility` | factorVolatility |
| `Issuer_Specific_Covariance` | issuerSpecificCovariance |
| `Factor_Portfolios` | factorPortfolios |
| `R_Squared` | rSquared |
| `Fair_Value_Gap_Percent` | fairValueGapPercent |

The mapping from `RiskModelDataMeasure` to the JSON field name used in API responses is implemented in `_map_measure_to_field_name` [gs_quant/models/risk_model_utils.py:34-77]().

Sources: [gs_quant/target/risk_models.py:26-148](), [gs_quant/models/risk_model.py:67-90](), [gs_quant/models/risk_model_utils.py:34-77]()

---

## Time Series Measure Functions

`gs_quant/timeseries/measures_risk_models.py` exposes risk model data as Marquee `plot_measure` time series functions. These integrate with the `DataContext` date range system.

**Measure function map**

```mermaid
graph LR
    subgraph "measures_risk_models.py"
        ["risk_model_measure"] -- "plot_measure" --> ["Equity/Single_Stock"]
        ["factor_zscore"] -- "plot_measure" --> ["Equity/Single_Stock"]
        ["factor_covariance"] -- "plot_measure_entity" --> ["RISK_MODEL"]
        ["factor_volatility"] -- "plot_measure_entity" --> ["RISK_MODEL"]
        ["factor_correlation"] -- "plot_measure_entity" --> ["RISK_MODEL"]
        ["factor_performance"] -- "plot_measure_entity" --> ["RISK_MODEL"]
        ["factor_returns_intraday"] -- "plot_measure_entity" --> ["RISK_MODEL"]
        ["factor_returns_percentile"] -- "plot_measure_entity" --> ["RISK_MODEL"]
    end
    subgraph "Delegates to"
        ["MarqueeRiskModel.get_data"]
        ["FactorRiskModel.get_factor"]
        ["Factor.covariance"]
        ["Factor.volatility"]
        ["Factor.correlation"]
        ["Factor.returns"]
        ["Factor.intraday_returns"]
    end
    ["risk_model_measure"] --> ["MarqueeRiskModel.get_data"]
    ["factor_zscore"] --> ["MarqueeRiskModel.get_data"]
    ["factor_zscore"] --> ["FactorRiskModel.get_factor"]
    ["factor_covariance"] --> ["FactorRiskModel.get_factor"]
    ["factor_covariance"] --> ["Factor.covariance"]
    ["factor_volatility"] --> ["FactorRiskModel.get_factor"]
    ["factor_volatility"] --> ["Factor.volatility"]
    ["factor_correlation"] --> ["FactorRiskModel.get_factor"]
    ["factor_correlation"] --> ["Factor.correlation"]
    ["factor_performance"] --> ["FactorRiskModel.get_factor"]
    ["factor_performance"] --> ["Factor.returns"]
    ["factor_returns_intraday"] --> ["FactorRiskModel.get_factor"]
    ["factor_returns_intraday"] --> ["Factor.intraday_returns"]
    ["factor_returns_percentile"] --> ["FactorRiskModel.get_factor"]
    ["factor_returns_percentile"] --> ["Factor.returns"]
```

Sources: [gs_quant/timeseries/measures_risk_models.py:118-391]()

### Function Reference

| Function | Decorator | Key Parameters | Returns |
|---|---|---|---|
| `risk_model_measure` | `@plot_measure` | `asset`, `risk_model_id`, `risk_model_measure_selected: ModelMeasureString` | Single-asset measure time series |
| `factor_zscore` | `@plot_measure` | `asset`, `risk_model_id`, `factor_name` | Asset z-score for a factor |
| `factor_covariance` | `@plot_measure_entity` | `risk_model_id`, `factor_name_1`, `factor_name_2` | Covariance between two factors |
| `factor_volatility` | `@plot_measure_entity` | `risk_model_id`, `factor_name` | Factor annualized volatility (×100) |
| `factor_correlation` | `@plot_measure_entity` | `risk_model_id`, `factor_name_1`, `factor_name_2` | Correlation between two factors |
| `factor_performance` | `@plot_measure_entity` | `risk_model_id`, `factor_name` | Factor returns as price index (base 100) |
| `factor_returns_intraday` | `@plot_measure_entity` | `risk_model_id`, `factor_name`, `data_source` | Intraday factor returns |
| `factor_returns_percentile` | `@plot_measure_entity` | `risk_model_id`, `factor_name`, `lookback_days`, `n_percentile` | Nth percentile of returns over lookback |

`ModelMeasureString` [gs_quant/timeseries/measures_risk_models.py:81-116]() is the enum used as the selectable measure in `risk_model_measure`. Its values map to `RiskModelDataMeasure` through the `ModelMeasureStr` dict at the top of that file.

All functions use `DataContext.current.start_time` / `end_time` for date range, and output via `__format_plot_measure_results` which creates a `pd.Series` with a `datetime` index appropriate for plotting.

Sources: [gs_quant/timeseries/measures_risk_models.py:41-391]()

---

## Utility Functions

`gs_quant/models/risk_model_utils.py` contains pure data-shaping functions called by the model methods.

| Function | Purpose |
|---|---|
| `build_factor_data_map` | Pivots raw factor data list into `DataFrame(index=date, columns=factor)` |
| `build_asset_data_map` | Returns `{asset: {date: value}}` dict for a given measure |
| `get_covariance_matrix_dataframe` | Produces `DataFrame` with `MultiIndex(date, factor)` from raw covariance matrix lists |
| `build_factor_volatility_dataframe` | Produces `DataFrame(index=date, columns=factor)` for volatility data |
| `build_pfp_data_dataframe` | Reshapes factor portfolio weights into a tidy DataFrame |
| `get_optional_data_as_dataframe` | Generic concatenation of optional matrix-type data by date |
| `build_factor_id_to_name_map` | Returns `{factor_id: factor_name}` lookup dict |
| `get_universe_size` | Extracts universe size from a data dict for batching purposes |
| `batch_and_upload_partial_data` | Full batched upload pipeline for one day's data |
| `batch_and_upload_coverage_data` | Uploads asset coverage to `RISK_MODEL_ASSET_COVERAGE` dataset |
| `upload_model_data` | Single-shot upload without batching |
| `only_factor_data_is_present` | Checks if data contains only factor-level data (no asset data) |
| `_repeat_try_catch_request` | Retry wrapper with exponential backoff |

Sources: [gs_quant/models/risk_model_utils.py:34-519]()

---

# Page: Workflow and Quotes

# Workflow and Quotes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [gs_quant/api/gs/plots.py](gs_quant/api/gs/plots.py)
- [gs_quant/api/gs/secmaster.py](gs_quant/api/gs/secmaster.py)
- [gs_quant/risk/scenarios.py](gs_quant/risk/scenarios.py)
- [gs_quant/target/charts.py](gs_quant/target/charts.py)
- [gs_quant/target/secmaster.py](gs_quant/target/secmaster.py)
- [gs_quant/target/workflow_quote.py](gs_quant/target/workflow_quote.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



This page documents the **workflow quote data models** and the **chart management API** in `gs-quant`. These components support the creation, structuring, and sharing of derivative quotes on the Marquee platform—capturing positions, risk measures, pricing parameters, visual reports, and chart objects in a structured way.

For information about risk measure definitions and the pricing pipeline that underpins quote calculations, see [Risk Calculation System](). For factor risk model integration, see [Risk Models]().

---

## Overview

The workflow and quotes subsystem is split into two primary concerns:

1. **Quote Data Models** ([gs_quant/target/workflow_quote.py]()): Dataclasses and enumerations that describe a quote request—the position set, risk measures, pricing context, visual report configuration, hedging instructions, and entitlements.
2. **Chart Management API** ([gs_quant/api/gs/plots.py]()): `GsPlotApi`, which provides CRUD operations for `Chart` objects on the Marquee `/charts` endpoint and a runner for time-series expressions.

### Code Entity Map: Data Model Hierarchy

The following diagram maps the logical components of a quote to their corresponding classes in the codebase.

```mermaid
graph TD
    Base["Base (gs_quant.base)"]
    QuoteReport["QuoteReport (gs_quant.common)"]
    HedgeTypes["HedgeTypes"]
    CustomComments["CustomComments (gs_quant.common)"]

    SaveQuoteRequest["SaveQuoteRequest"]
    WorkflowPosition["WorkflowPosition"]
    WorkflowPositionsResponse["WorkflowPositionsResponse"]
    VisualStructuringReport["VisualStructuringReport"]

    DeltaHedge["DeltaHedge"]
    CustomDeltaHedge["CustomDeltaHedge"]

    BinaryImageComments["BinaryImageComments"]
    HyperLinkImageComments["HyperLinkImageComments"]

    ChartingParameters["ChartingParameters"]
    MarketDataParameters["MarketDataParameters"]
    OverlayParameters["OverlayParameters"]
    SolvingInfo["SolvingInfo"]
    SolvingTarget["SolvingTarget"]
    SalesPremiumAdjustment["SalesPremiumAdjustment"]
    StrategyDescription["StrategyDescription"]
    WorkflowEntitlements["WorkflowEntitlements"]
    WorkflowEntitlement["WorkflowEntitlement"]
    MarketRefOverride["MarketRefOverride"]

    Base --> SaveQuoteRequest
    Base --> WorkflowPosition
    Base --> WorkflowPositionsResponse
    Base --> ChartingParameters
    Base --> MarketDataParameters
    Base --> OverlayParameters
    Base --> SolvingInfo
    Base --> SolvingTarget
    Base --> SalesPremiumAdjustment
    Base --> StrategyDescription
    Base --> WorkflowEntitlements
    Base --> WorkflowEntitlement
    Base --> MarketRefOverride

    HedgeTypes --> DeltaHedge
    HedgeTypes --> CustomDeltaHedge

    QuoteReport --> VisualStructuringReport

    CustomComments --> BinaryImageComments
    CustomComments --> HyperLinkImageComments
```

Sources: [gs_quant/target/workflow_quote.py:108-317]()

---

## Enumerations

All workflow enumerations extend `EnumBase` and the standard Python `Enum`.

| Enum | Values | Purpose |
|---|---|---|
| `HedgeModel` | `Smile`, `BlackScholes` | Pricing model used for delta hedging calculations. [gs_quant/target/workflow_quote.py:36-39]() |
| `OverlayType` | `Payout`, `Price`, `MtM`, `Delta`, `Vega`, `Theta`, `Gamma`, `Volatility`, etc. | Determines what is rendered as overlay/underlay on a chart. [gs_quant/target/workflow_quote.py:61-81]() |
| `PriceFormat` | `Absolute`, `Relative`, `Cents`, `Bps`, `Percentage` | Display unit for price values. [gs_quant/target/workflow_quote.py:84-92]() |
| `RelativeStrikeType` | `Relative_Delta`, `Relative_Spot`, `Relative_Fwd`, `Fixed` | Method for expressing option strikes. [gs_quant/target/workflow_quote.py:101-107]() |
| `RelativeExpiryType` | `Relative`, `Fixed` | Method for expressing option expiry. [gs_quant/target/workflow_quote.py:95-98]() |
| `MarketRefOverrideType` | `Spot`, `Fwd` | Whether a market ref override applies to spot or forward. [gs_quant/target/workflow_quote.py:53-58]() |
| `ImgType` | `APNG`, `AVIF`, `GIF`, `JPEG`, `PNG`, `SVG`, `WEBP` | Image format for binary comment attachments. [gs_quant/target/workflow_quote.py:42-50]() |
| `Encoding` | `HTML`, `URL`, `Unicode`, `Base64`, `Hex`, `ASCII` | Encoding of binary image data. [gs_quant/target/workflow_quote.py:26-33]() |

---

## Core Data Models

### SaveQuoteRequest
The top-level request object used to persist a quote to the Marquee workflow system. It encapsulates the positions, the risk measures to be calculated, and the metadata for reporting.

[gs_quant/target/workflow_quote.py:274-291]()

| Field | Type | Description |
|---|---|---|
| `positions` | `Tuple[PositionSet, ...]` | The position set(s) being quoted. |
| `measures` | `Tuple[RiskMeasure, ...]` | Risk measures to compute (e.g., Delta, Vega). |
| `pricing_and_market_data_as_of` | `Tuple[PricingDateAndMarketDataAsOf, ...]` | Pricing date and market data snapshot reference. |
| `pricing_location` | `PricingLocation` | Geographic pricing location. |
| `scenario` | `MarketDataScenario` | Optional market data scenario override. |
| `parameters` | `RiskRequestParameters` | Solver/risk request parameters. |
| `reports` | `Tuple[QuoteReport, ...]` | Associated reports (e.g., `VisualStructuringReport`). |
| `shared_users` | `Tuple[str, ...]` | User IDs with whom the quote is shared. |
| `entitlements` | `WorkflowEntitlements` | Access control configuration. |

### WorkflowPosition
Represents a persisted workflow position, typically returned as a response from the Marquee API.

[gs_quant/target/workflow_quote.py:294-308]()

| Field | Type | Description |
|---|---|---|
| `id_` | `str` | Unique workflow position identifier (serialized as `id`). |
| `position_sets` | `Tuple[PositionSet, ...]` | Position sets in this workflow. |
| `reports` | `Tuple[QuoteReport, ...]` | Associated reports. |
| `creator` | `str` | ID of the creating user. |
| `originating_system` | `str` | System that created this workflow. |
| `is_read_only` | `bool` | Whether editing is permitted. |

### VisualStructuringReport
Extends `QuoteReport` and represents a visual structuring report attached to a quote. It carries all parameters needed to render a charted, annotated view of the trade payoff.

[gs_quant/target/workflow_quote.py:251-271]()

| Field | Type | Description |
|---|---|---|
| `report_type` | `str` | Fixed to `'VisualStructuringReport'`. |
| `market_data_parameters` | `MarketDataParameters` | Market data snapshot and overrides. |
| `overlay_parameters` | `OverlayParameters` | Overlay type for charting. |
| `solving_info` | `SolvingInfo` | Target constraint for solving. |
| `charting_parameters` | `ChartingParameters` | Spot style, overlay, underlay, description. |
| `hedge_instruction` | `HedgeTypes` | Hedging instruction (`DeltaHedge` or `CustomDeltaHedge`). |
| `price_format` | `PriceFormat` | Price display unit. |

Sources: [gs_quant/target/workflow_quote.py:251-271]()

---

## Supporting Models

### Charting and Market Parameters
*   **`ChartingParameters`**: Controls how a trade payoff is displayed in a visual report. It includes fields for `spot_style`, `overlay`, `underlay`, and `description`. [gs_quant/target/workflow_quote.py:175-181]()
*   **`MarketDataParameters`**: Configures the market data snapshot, including `max_history`, `timestamp`, and `spot_ref`. [gs_quant/target/workflow_quote.py:240-248]()
*   **`MarketRefOverride`**: Holds per-asset overrides for `asset`, `value`, and `mkt_ref_override_type` (`Spot` or `Fwd`). [gs_quant/target/workflow_quote.py:195-201]()

### Hedging Instructions
`HedgeTypes` is the base class for hedge instructions. Two concrete implementations are available:

| Class | Discriminator (`type_`) | Fields |
|---|---|---|
| `DeltaHedge` | `'DeltaHedge'` | `model: HedgeModel` (Smile or BlackScholes). [gs_quant/target/workflow_quote.py:186-190]() |
| `CustomDeltaHedge` | `'CustomDeltaHedge'` | `amount: float`. [gs_quant/target/workflow_quote.py:117-121]() |

### Access Control and Comments
*   **`WorkflowEntitlements`**: Contains `readers` and `writers` tuples of `WorkflowEntitlement`. [gs_quant/target/workflow_quote.py:230-237]()
*   **`BinaryImageComments`**: Allows attaching images to reports using `ImgType` and `Encoding`. [gs_quant/target/workflow_quote.py:164-170]()
*   **`SolvingInfo`**: Holds a `SolvingTarget` which specifies a `constraint` float for the pricing engine to solve for (e.g., zero premium). [gs_quant/target/workflow_quote.py:144-150](), [gs_quant/target/workflow_quote.py:214-216]()

---

## Chart Management: GsPlotApi

`GsPlotApi` provides a client interface for the Marquee `/charts` and `/plots` endpoints. It handles CRUD operations for `Chart` objects and provides a runner for time-series expressions.

### System Interaction Diagram

This diagram shows how `GsPlotApi` interacts with `GsSession` and the remote API endpoints.

```mermaid
graph LR
    subgraph "gs-quant Client"
        PlotApi["GsPlotApi (gs_quant.api.gs.plots)"]
        Session["GsSession (gs_quant.session)"]
    end

    subgraph "Marquee API"
        ChartsEP["/charts"]
        PlotsRunnerEP["/plots/runner"]
    end

    PlotApi -- "sync/async GET/POST/PUT/DELETE" --> Session
    Session -- "HTTP Request" --> ChartsEP
    Session -- "HTTP POST" --> PlotsRunnerEP
```

Sources: [gs_quant/api/gs/plots.py:28-154]()

### CRUD Methods

| Method | HTTP | Endpoint | Return Type |
|---|---|---|---|
| `get_many_charts(limit)` | `GET` | `/charts?limit={limit}` | `Tuple[Chart, ...]` |
| `get_chart(chart_id)` | `GET` | `/charts/{chart_id}` | `Chart` |
| `create_chart(chart)` | `POST` | `/charts` | `Chart` |
| `update_chart(chart)` | `PUT` | `/charts/{chart_id}` | `Chart` |
| `delete_chart(chart_id)` | `DELETE` | `/charts/{chart_id}` | `dict` |
| `share_chart(chart_id, users)` | `POST` | `/charts/{chart_id}/share` | `Chart` |

Every method has a corresponding `_async` variant (e.g., `get_chart_async`). [gs_quant/api/gs/plots.py:34-71]()

### Plot Runner
The `plot_runner` and `plot_runner_async` methods allow execution of time-series expressions (e.g., Marquee PlotTool expressions).

*   **`_build_plot_payload`**: Internal helper that constructs the JSON payload, handling `RelativeDate` application and interval defaults (`1m` for real-time, `1D` for historical). [gs_quant/api/gs/plots.py:76-101]()
*   **`plot_runner`**: Synchronous execution of expressions. [gs_quant/api/gs/plots.py:121-135]()

---

## Data Flow: Quote Submission

The following sequence shows the typical workflow for creating a structuring report and saving it as a quote.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant SQR as "SaveQuoteRequest"
    participant VSR as "VisualStructuringReport"
    participant HI as "DeltaHedge"
    participant API as "GsSession / Marquee API"

    C->>HI: "construct DeltaHedge(model=HedgeModel.Smile)"
    C->>VSR: "construct VisualStructuringReport(hedge_instruction=HI, ...)"
    C->>SQR: "construct SaveQuoteRequest(positions=..., reports=[VSR])"
    C->>API: "POST /workflows/quotes (SQR.to_json())"
    API-->>C: "WorkflowPosition (JSON Response)"
```

Sources: [gs_quant/target/workflow_quote.py:251-291]()

---

## Serialization Notes

Workflow and Charting classes use the standard `gs-quant` serialization pattern:
*   **Dataclass JSON**: Classes are decorated with `@dataclass_json(letter_case=LetterCase.CAMEL)` to map Python snake_case to API camelCase. [gs_quant/target/workflow_quote.py:115-116]()
*   **Type Discriminators**: Classes like `VisualStructuringReport` and `DeltaHedge` use a `type_` field (serialized as `type`) to identify the object type in polymorphic collections. [gs_quant/target/workflow_quote.py:188](), [gs_quant/target/workflow_quote.py:253]()
*   **CamelCase Handling**: Constructors are wrapped with `@handle_camel_case_args` to allow flexible instantiation. [gs_quant/target/workflow_quote.py:114]()

Sources: [gs_quant/target/workflow_quote.py:114-116](), [gs_quant/target/charts.py:150-152]()

---

# Page: Backtesting Framework

# Backtesting Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/backtests/actions.py](gs_quant/backtests/actions.py)
- [gs_quant/backtests/backtest_objects.py](gs_quant/backtests/backtest_objects.py)
- [gs_quant/backtests/equity_vol_engine.py](gs_quant/backtests/equity_vol_engine.py)
- [gs_quant/backtests/generic_engine.py](gs_quant/backtests/generic_engine.py)
- [gs_quant/backtests/generic_engine_action_impls.py](gs_quant/backtests/generic_engine_action_impls.py)
- [gs_quant/backtests/strategy_systematic.py](gs_quant/backtests/strategy_systematic.py)
- [gs_quant/backtests/triggers.py](gs_quant/backtests/triggers.py)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb)
- [gs_quant/target/backtests.py](gs_quant/target/backtests.py)
- [gs_quant/test/backtest/test_backtest_eq_vol_engine.py](gs_quant/test/backtest/test_backtest_eq_vol_engine.py)
- [gs_quant/test/backtest/test_generic_engine.py](gs_quant/test/backtest/test_generic_engine.py)

</details>



This page introduces the two backtesting approaches available in gs-quant and explains when to use each. It covers the high-level architecture, key abstractions, and how the components relate. For detailed documentation of individual components, see:

- [Generic Engine](#6.1)
- [Systematic Strategies](#6.2)
- [Triggers and Actions](#6.3)
- [Portfolio Optimization and Hedging](#6.4)
- [Cross-Asset Backtesting](#6.5)

---

## Overview

The backtesting framework in gs-quant supports simulating trading strategies over historical date ranges. Two distinct engines exist, designed for different use cases:

| Engine | Primary Class | Use Case |
|---|---|---|
| **Generic Engine** | `GenericEngine` | Arbitrary multi-asset strategies defined via triggers and actions; local Python execution using the pricing API |
| **Systematic Strategy / Equity Vol Engine** | `StrategySystematic` / `EquityVolEngine` | Structured volatility flow strategies (equity options, FX options, IR swaptions); delegates to the Marquee backtest service |

A third engine, `PredefinedAssetEngine`, supports backtesting with pre-loaded price data for liquid, non-derivative instruments without calling the pricing API.

All engines share the same `Strategy` abstraction: a set of _triggers_ that fire on conditions, each attached to one or more _actions_ that modify a portfolio.

---

## Architecture

**Figure 1: Backtesting Framework — Major Components**

```mermaid
graph TD
    subgraph "User_Code"
        U["Strategy(triggers, initial_portfolio)"]
    end

    subgraph "gs_quant/backtests/"
        GE["GenericEngine\n.run_backtest()"]
        EVE["EquityVolEngine\n.run_backtest()"]
        SS["StrategySystematic\n.backtest()"]
        BT["BackTest\n(result object)"]
        TRIG["Trigger hierarchy\n(DateTrigger, PeriodicTrigger,\nMktTrigger, StrategyRiskTrigger)"]
        ACT["Action hierarchy\n(AddTradeAction, HedgeAction,\nExitTradeAction, AddScaledTradeAction)"]
        DS["DataSource\n(GenericDataSource, GsDataSource)"]
        TCM["TransactionModel\n(Constant, Scaled, Aggregate)"]
    end

    subgraph "API_Layer"
        XAPI["GsBacktestXassetApi\n.calculate_basic_backtest()"]
        GSBT["GsBacktestApi\n.run_backtest()"]
    end

    subgraph "gs_quant/markets/"
        PC["PricingContext / HistoricalPricingContext"]
        PORT["Portfolio"]
    end

    U --> GE
    U --> EVE
    U --> SS

    GE --> TRIG
    GE --> ACT
    GE --> BT
    GE --> PC
    GE --> PORT

    EVE --> SS
    SS --> XAPI
    SS --> GSBT

    TRIG --> DS
    ACT --> TCM
```

Sources: [gs_quant/backtests/generic_engine.py:89-155](), [gs_quant/backtests/strategy_systematic.py:64-182](), [gs_quant/backtests/equity_vol_engine.py:146-210]()

---

## The Two Main Engines

### Generic Engine

`GenericEngine` is a fully local, event-driven backtesting engine located in [gs_quant/backtests/generic_engine.py]().

It simulates a strategy by:
1. Building a date schedule from `start`, `end`, `frequency`, or an explicit list of `states` [gs_quant/backtests/generic_engine.py:137-155]()
2. On each date, evaluating every trigger's `has_triggered()` condition [gs_quant/backtests/triggers.py:122-138]()
3. Dispatching matched triggers to the corresponding action implementation via `GenericEngineActionFactory` [gs_quant/backtests/generic_engine.py:70-87]()
4. Pricing the resulting portfolio on every date using `PricingContext` and `HistoricalPricingContext` [gs_quant/backtests/generic_engine.py:110-135]()
5. Tracking cash flows, transaction costs, and mark-to-market values in the `BackTest` result object [gs_quant/backtests/backtest_objects.py:93-120]()

The engine supports any instrument priceable by the GS risk API. Transaction costs can be modeled as fixed (`ConstantTransactionModel`), proportional (`ScaledTransactionModel`), or composed (`AggregateTransactionModel`) [gs_quant/backtests/backtest_objects.py:393-438]().

**When to use:** Custom multi-asset strategies (FX options, IR swaps, FX forwards, etc.), strategies that require path-dependent logic, or any use case where the exact trigger/action sequence needs to be controlled at the Python level.

### Systematic Strategy / Equity Vol Engine

`StrategySystematic` in [gs_quant/backtests/strategy_systematic.py]() provides a higher-level interface for volatility-flow backtests. It:

1. Accepts one or more underlier instruments (equity options, FX options, IR swaptions) [gs_quant/backtests/strategy_systematic.py:64-91]()
2. Packages them into a `BasicBacktestRequest` with `BacktestTradingParameters`, transaction cost configuration, and optional hedge settings [gs_quant/backtests/strategy_systematic.py:101-182]()
3. Delegates execution to the Marquee xasset backtesting service via `GsBacktestXassetApi.calculate_basic_backtest()` [gs_quant/backtests/strategy_systematic.py:23-24]()
4. Returns a `BacktestResult` with risk time series, portfolio history, and trade events [gs_quant/backtests/equity_vol_engine.py:96-143]()

`EquityVolEngine` in [gs_quant/backtests/equity_vol_engine.py]() wraps `StrategySystematic` with validation logic. It accepts a `Strategy` defined with the standard trigger/action model and converts it to a `StrategySystematic` call, enforcing constraints like supported instrument types and trigger structure [gs_quant/backtests/equity_vol_engine.py:146-210]().

**When to use:** Structured equity/FX/IR vol flow strategies (rolling options, delta-hedged positions, variance swaps). The service handles pricing and roll logic server-side, providing faster execution and GS-calibrated models.

---

## Shared Strategy Abstraction

Both engines consume the same `Strategy` object from `gs_quant.backtests.strategy`.

**Figure 2: Strategy, Trigger, and Action Class Hierarchy**

```mermaid
classDiagram
    class Strategy {
        +initial_portfolio
        +triggers: List~Trigger~
    }

    class Trigger {
        +trigger_requirements: TriggerRequirements
        +actions: List~Action~
        +has_triggered(state, backtest) TriggerInfo
    }

    class TriggerRequirements {
        +has_triggered(state, backtest) TriggerInfo
        +get_trigger_times() List~date~
    }

    class PeriodicTriggerRequirements {
        +start_date
        +end_date
        +frequency: str
    }

    class MktTriggerRequirements {
        +data_source: DataSource
        +trigger_level: float
        +direction: TriggerDirection
    }

    class RiskTriggerRequirements {
        +risk: RiskMeasure
        +trigger_level: float
        +direction: TriggerDirection
    }

    class Action {
        +name: str
        +transaction_cost: TransactionModel
    }

    class AddTradeAction {
        +priceables
        +trade_duration
    }

    class AddScaledTradeAction {
        +priceables
        +scaling_type: ScalingActionType
        +scaling_level
        +scaling_risk: RiskMeasure
    }

    class HedgeAction {
        +risk: RiskMeasure
        +priceables
        +trade_duration
    }

    Strategy --> Trigger
    Trigger --> TriggerRequirements
    Trigger --> Action
    TriggerRequirements <|-- PeriodicTriggerRequirements
    TriggerRequirements <|-- MktTriggerRequirements
    TriggerRequirements <|-- RiskTriggerRequirements
    Action <|-- AddTradeAction
    Action <|-- AddScaledTradeAction
    Action <|-- HedgeAction
```

Sources: [gs_quant/backtests/triggers.py:58-200](), [gs_quant/backtests/actions.py:63-220]()

---

## Data Flow: Generic Engine

**Figure 3: GenericEngine.run_backtest() Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant "GenericEngine" as GE
    participant "Trigger.has_triggered()" as TR
    participant "ActionHandler.apply_action()" as AH
    participant "BackTest" as BT
    participant "PricingContext" as PC

    User->>GE: run_backtest(strategy, states, risks, ...)
    GE->>BT: BackTest(strategy, states, risks)
    loop For each state (date)
        GE->>TR: has_triggered(state, backtest)
        TR-->>GE: TriggerInfo(triggered, info_dict)
        alt triggered
            GE->>AH: apply_action(state, backtest, trigger_info)
            AH->>BT: update portfolio_dict, cash_payments
        end
    end
    GE->>PC: batch price all portfolios across all states
    PC-->>BT: PortfolioRiskResult per state
    GE-->>User: BackTest (result_summary, trade_ledger)
```

Sources: [gs_quant/backtests/generic_engine.py:137-155](), [gs_quant/backtests/backtest_objects.py:93-185](), [gs_quant/backtests/generic_engine_action_impls.py:103-140]()

---

## Data Flow: Systematic Strategy

**Figure 4: StrategySystematic execution Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant "StrategySystematic" as SS
    participant "GsBacktestXassetApi" as XAPI
    participant "MarqueeService" as SVC
    participant "BacktestResult" as BR

    User->>SS: backtest(start, end)
    SS->>SS: Build BasicBacktestRequest\n(Trade, Configuration, StrategyHedge)
    SS->>XAPI: calculate_basic_backtest(request)
    XAPI->>SVC: HTTP POST /backtests/xasset/calculate
    SVC-->>XAPI: BasicBacktestResponse
    XAPI-->>SS: BasicBacktestResponse
    SS->>BR: BacktestResult(results)
    BR-->>User: .get_measure_series(FlowVolBacktestMeasure)
```

Sources: [gs_quant/backtests/strategy_systematic.py:101-182](), [gs_quant/backtests/equity_vol_engine.py:96-143]()

---

## Transaction Cost Models

Transaction costs are modeled at the action level and apply to both entry and exit of positions.

| Class | Location | Behavior |
|---|---|---|
| `ConstantTransactionModel` | [gs_quant/backtests/backtest_objects.py:393-400]() | Fixed cost per trade (e.g., `cost=10`) |
| `ScaledTransactionModel` | [gs_quant/backtests/backtest_objects.py:403-420]() | Cost proportional to a risk measure or instrument attribute |
| `AggregateTransactionModel` | [gs_quant/backtests/backtest_objects.py:423-438]() | Combines multiple models via SUM, MAX, or MIN |
| `TransactionCostConfig` | [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py:289-294]() | Configuration for service-based backtests |

The generic engine uses `TransactionCostEntry` [gs_quant/backtests/backtest_objects.py:442-556]() as a stateful wrapper that links a cost model to a specific instrument on a specific date.

---

## Result Objects

**Generic Engine** returns a `BackTest` object ([gs_quant/backtests/backtest_objects.py:93-370]()) with the following key properties:

| Property / Method | Description |
|---|---|
| `result_summary` | DataFrame with daily PV, risk measures, cumulative cash, and transaction costs |
| `trade_ledger()` | DataFrame of each trade's open/close dates and P&L |
| `portfolio_dict` | `Dict[date, Portfolio]` of holdings on each date |
| `cash_payments` | `Dict[date, List[CashPayment]]` of all entry/exit cash flows |

**Systematic Strategy** returns a `BacktestResult` ([gs_quant/backtests/equity_vol_engine.py:96-143]()) with:

| Method | Description |
|---|---|
| `get_measure_series(FlowVolBacktestMeasure)` | Returns a `pd.Series` for a named measure (PNL, delta, vega, etc.) |
| `get_portfolio_history()` | DataFrame of daily holdings |
| `get_trade_history()` | DataFrame of all transactions with price, quantity, and cost |

---

## Decision Guide: Which Engine to Use

```mermaid
flowchart TD
    A["What instruments are in the strategy?"]
    A -->|"Equity options / variance swaps\nFX options\nIR swaptions"| B["Does strategy fit the\nVolatilityFlow parameter model?"]
    A -->|"IR swaps, FX forwards,\nbonds, mixed"| C["Use GenericEngine"]

    B -->|"Yes – periodic rolls,\ndelta hedge optional"| E["Use EquityVolEngine\nor StrategySystematic"]
    B -->|"No – complex path\ndependency or custom logic"| C
```

Sources: [gs_quant/backtests/generic_engine.py:89-109](), [gs_quant/backtests/equity_vol_engine.py:146-210](), [gs_quant/backtests/strategy_systematic.py:64-91]()

---

# Page: Generic Engine

# Generic Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/reports.py](gs_quant/api/gs/reports.py)
- [gs_quant/backtests/actions.py](gs_quant/backtests/actions.py)
- [gs_quant/backtests/backtest_objects.py](gs_quant/backtests/backtest_objects.py)
- [gs_quant/backtests/data_sources.py](gs_quant/backtests/data_sources.py)
- [gs_quant/backtests/generic_engine.py](gs_quant/backtests/generic_engine.py)
- [gs_quant/backtests/generic_engine_action_impls.py](gs_quant/backtests/generic_engine_action_impls.py)
- [gs_quant/backtests/predefined_asset_engine.py](gs_quant/backtests/predefined_asset_engine.py)
- [gs_quant/backtests/triggers.py](gs_quant/backtests/triggers.py)
- [gs_quant/documentation/03_portfolios/tutorials/Create New Portfolio.ipynb](gs_quant/documentation/03_portfolios/tutorials/Create New Portfolio.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb)
- [gs_quant/entities/entity.py](gs_quant/entities/entity.py)
- [gs_quant/markets/portfolio_manager.py](gs_quant/markets/portfolio_manager.py)
- [gs_quant/markets/report.py](gs_quant/markets/report.py)
- [gs_quant/test/api/test_reports.py](gs_quant/test/api/test_reports.py)
- [gs_quant/test/backtest/test_generic_engine.py](gs_quant/test/backtest/test_generic_engine.py)
- [gs_quant/test/markets/test_report.py](gs_quant/test/markets/test_report.py)

</details>



## Purpose and Scope

The Generic Engine is a comprehensive backtesting framework within gs-quant that executes trading strategies by processing triggers and actions across time series data. It provides a flexible, general-purpose engine for simulating systematic trading strategies with support for complex instruments, risk management, transaction costs, and portfolio scaling.

For information about systematic cross-asset strategies, see [Systematic Strategies](#6.2). For trigger and action system details, see [Triggers and Actions](#6.3). For portfolio optimization capabilities, see [Portfolio Optimization and Hedging](#6.4).

## Architecture Overview

The Generic Engine follows a modular architecture that separates strategy definition, execution logic, and result management:

Title: Generic Engine Architecture
```mermaid
graph TB
    subgraph "Strategy Definition"
        Strategy["Strategy"]
        Triggers["Triggers"]
        Actions["Actions"]
    end
    
    subgraph "Generic Engine Core"
        GenericEngine["GenericEngine"]
        ActionFactory["GenericEngineActionFactory"]
        ActionHandlers["Action Handlers"]
    end
    
    subgraph "Action Implementations"
        AddTradeImpl["AddTradeActionImpl"]
        HedgeImpl["HedgeActionImpl"]
        ExitImpl["ExitTradeActionImpl"]
        ScaledImpl["AddScaledTradeActionImpl"]
        RebalanceImpl["RebalanceActionImpl"]
    end
    
    subgraph "Backtest Management"
        BackTest["BackTest"]
        Portfolio["Portfolio Management"]
        CashFlow["Cash Flow Tracking"]
        Results["Risk Results"]
    end
    
    subgraph "Pricing & Risk"
        PricingContext["PricingContext"]
        RiskMeasures["Risk Measures"]
        TransactionCosts["Transaction Costs"]
    end
    
    Strategy --> GenericEngine
    Triggers --> ActionFactory
    Actions --> ActionFactory
    
    GenericEngine --> ActionFactory
    ActionFactory --> ActionHandlers
    
    ActionHandlers --> AddTradeImpl
    ActionHandlers --> HedgeImpl
    ActionHandlers --> ExitImpl
    ActionHandlers --> ScaledImpl
    ActionHandlers --> RebalanceImpl
    
    GenericEngine --> BackTest
    BackTest --> Portfolio
    BackTest --> CashFlow
    BackTest --> Results
    
    GenericEngine --> PricingContext
    ActionHandlers --> RiskMeasures
    ActionHandlers --> TransactionCosts
```

Sources: [gs_quant/backtests/generic_engine.py:89-155](), [gs_quant/backtests/backtest_objects.py:92-113](), [gs_quant/backtests/actions.py:61-112]()

## Core Components

### GenericEngine Class

`GenericEngine` in [gs_quant/backtests/generic_engine.py:89-155]() is the main entry point for strategy execution. It accepts an optional `action_impl_map` to override or extend the default action-to-handler mapping, and a `price_measure` (default `Price`) used to track portfolio value.

**`GenericEngine` public interface:**

| Method | Description |
|--------|-------------|
| `run_backtest(strategy, ...)` | Execute the strategy; returns a `BackTest` object [gs_quant/backtests/generic_engine.py:137-155]() |
| `get_action_handler(action)` | Resolve an `Action` to its `ActionHandler` via the factory [gs_quant/backtests/generic_engine.py:97-99]() |
| `supports_strategy(strategy)` | Check whether all actions in a strategy are handled [gs_quant/backtests/generic_engine.py:101-108]() |
| `new_pricing_context()` | Create a reusable `PricingContext` with batch settings [gs_quant/backtests/generic_engine.py:110-135]() |

**`run_backtest()` parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `strategy` | `Strategy` | — | Strategy defining triggers and actions |
| `start` | `dt.date` | `None` | Backtest start date |
| `end` | `dt.date` | `None` | Backtest end date |
| `frequency` | `str` | `'1m'` | Date schedule frequency (used with `start`/`end`) |
| `states` | `Iterable[dt.date]` | `None` | Explicit date list; overrides `start`/`end`/`frequency` |
| `risks` | `Iterable[RiskMeasure]` | `None` | Additional risk measures to calculate |
| `show_progress` | `bool` | `True` | Show a progress bar |
| `initial_value` | `float` | `0` | Initial cash value of strategy |
| `result_ccy` | `str \| Currency` | `None` | Convert all risks and cash to this currency |
| `is_batch` | `bool` | `True` | Use WebSocket batching to reduce timeouts |
| `pnl_explain` | `PnlDefinition` | `None` | PnL attribution definition |

Sources: [gs_quant/backtests/generic_engine.py:137-155]()

### Action Handler Factory

`GenericEngineActionFactory` in [gs_quant/backtests/generic_engine.py:70-87]() maps action types to their handler implementations. It is instantiated by `GenericEngine.get_action_handler()` on each call.

| Action Type | Implementation Class |
|-------------|---------------------|
| `AddTradeAction` | `AddTradeActionImpl` [gs_quant/backtests/generic_engine_action_impls.py:79]() |
| `AddScaledTradeAction` | `AddScaledTradeActionImpl` [gs_quant/backtests/generic_engine_action_impls.py:142]() |
| `HedgeAction` | `HedgeActionImpl` [gs_quant/backtests/generic_engine_action_impls.py:378]() |
| `ExitTradeAction` | `ExitTradeActionImpl` [gs_quant/backtests/generic_engine_action_impls.py:450]() |
| `RebalanceAction` | `RebalanceActionImpl` [gs_quant/backtests/generic_engine_action_impls.py:552]() |

Sources: [gs_quant/backtests/generic_engine.py:70-87](), [gs_quant/backtests/generic_engine_action_impls.py:59-611]()

## Strategy Execution Flow

The `run_backtest()` method sets up the `PricingContext` via `new_pricing_context()` and executes the event loop.

Title: Backtest Execution Sequence
```mermaid
sequenceDiagram
    participant User as "User"
    participant GE as "GenericEngine.run_backtest()"
    participant Schedule as "RelativeDateSchedule"
    participant BT as "BackTest"
    participant Trigger as "Trigger.has_triggered()"
    participant Handler as "ActionHandler.apply_action()"
    participant PC as "PricingContext"

    User->>GE: "run_backtest(strategy, start, end, frequency)"
    GE->>Schedule: "apply_rule(holiday_calendar)"
    Schedule-->>GE: "strategy_pricing_dates"
    GE->>BT: "BackTest(strategy, states, risks, price_measure, ...)"
    loop "For each date in strategy_pricing_dates"
        GE->>Trigger: "has_triggered(state, backtest)"
        Trigger-->>GE: "TriggerInfo(triggered, info_dict)"
        alt "Trigger fired"
            GE->>Handler: "apply_action(state, backtest, trigger_info)"
            Handler->>BT: "Update portfolio_dict, cash_payments, etc."
        end
        GE->>PC: "Portfolio(date_instruments).calc(risks)"
        PC-->>BT: "Store PortfolioRiskResult in results[date]"
    end
    GE-->>User: "BackTest Result Object"
```

Sources: [gs_quant/backtests/generic_engine.py:137-155](), [gs_quant/backtests/triggers.py:122-137]()

## Action Implementations

All action handlers in the generic engine share a base logic for resolving instruments and managing portfolio changes.

Title: Action Implementation Hierarchy
```mermaid
graph TD
    ActionHandler["ActionHandler\n(action_handler.py)"]
    OrderBased["OrderBasedActionImpl\ngeneric_engine_action_impls.py:60"]
    AddTradeImpl["AddTradeActionImpl\ngeneric_engine_action_impls.py:79"]
    ScaledTradeImpl["AddScaledTradeActionImpl\ngeneric_engine_action_impls.py:142"]
    HedgeImpl["HedgeActionImpl\ngeneric_engine_action_impls.py:378"]
    ExitImpl["ExitTradeActionImpl\ngeneric_engine_action_impls.py:450"]
    RebalanceImpl["RebalanceActionImpl\ngeneric_engine_action_impls.py:552"]

    ActionHandler --> OrderBased
    ActionHandler --> ExitImpl
    ActionHandler --> RebalanceImpl
    OrderBased --> AddTradeImpl
    OrderBased --> ScaledTradeImpl
    OrderBased --> HedgeImpl
```

### AddTradeActionImpl
Resolves instruments at the trigger date and adds them to `backtest.portfolio_dict` for the duration of the trade [gs_quant/backtests/generic_engine_action_impls.py:103-139](). It records entry and unwind cashflows and registers transaction costs [gs_quant/backtests/generic_engine_action_impls.py:113-127]().

### AddScaledTradeActionImpl
Extends basic trade adding by scaling the portfolio based on `ScalingActionType` (risk measure, size, or NAV) [gs_quant/backtests/generic_engine_action_impls.py:142-148](). For NAV scaling, it iteratively solves for the scale factor that accounts for transaction costs [gs_quant/backtests/generic_engine_action_impls.py:150-168]().

### HedgeActionImpl
Creates a `Hedge` object that the engine later scales to neutralize a specific risk measure [gs_quant/backtests/generic_engine_action_impls.py:378-447]().

Sources: [gs_quant/backtests/generic_engine_action_impls.py:60-611]()

## Backtest Result Object

The `BackTest` class in [gs_quant/backtests/backtest_objects.py:91-370]() encapsulates the state and results of a backtest run.

**Key attributes of `BackTest`:**

| Attribute | Description |
|-----------|-------------|
| `portfolio_dict` | Map of date to `Portfolio` of active instruments [gs_quant/backtests/backtest_objects.py:126-131]() |
| `cash_payments` | List of entry/unwind payments per date [gs_quant/backtests/backtest_objects.py:134-139]() |
| `transaction_costs` | Aggregate transaction costs by date [gs_quant/backtests/backtest_objects.py:142-147]() |
| `results` | Computed risk results (e.g., Price, Delta) per date [gs_quant/backtests/backtest_objects.py:170-181]() |

**Result Analysis Methods:**

| Method | Description |
|--------|-------------|
| `get_risk_summary_df()` | Aggregates risk results into a DataFrame [gs_quant/backtests/backtest_objects.py:202-233]() |
| `trade_ledger()` | Returns a DataFrame of all trades, their entry/exit dates, and PnL [gs_quant/backtests/backtest_objects.py:277-321]() |

Sources: [gs_quant/backtests/backtest_objects.py:91-370]()

## Data Sources

The engine uses `DataSource` abstractions to retrieve market data or signals.

| Class | Source | Purpose |
|-------|--------|---------|
| `GsDataSource` | Marquee `Dataset` | Fetching data from the GS API [gs_quant/backtests/data_sources.py:60-80]() |
| `GenericDataSource` | `pd.Series` | Using local dataframes or series for signals [gs_quant/backtests/data_sources.py:98-112]() |

`GenericDataSource` supports `MissingDataStrategy` (fill forward, interpolate, or fail) to handle gaps in time series data [gs_quant/backtests/data_sources.py:32-35]().

Sources: [gs_quant/backtests/data_sources.py:32-171]()

## Transaction Cost Handling

Transaction costs are modeled via the `TransactionModel` hierarchy [gs_quant/backtests/backtest_objects.py:386-440]().

| Model | Logic |
|-------|-------|
| `ConstantTransactionModel` | Fixed cost per transaction [gs_quant/backtests/backtest_objects.py:393-401]() |
| `ScaledTransactionModel` | Cost scaled by risk or notional [gs_quant/backtests/backtest_objects.py:403-421]() |
| `AggregateTransactionModel` | Sum, Max, or Min of multiple models [gs_quant/backtests/backtest_objects.py:423-440]() |

Costs are tracked via `TransactionCostEntry` which resolves the actual cost during the pricing phase of the backtest [gs_quant/backtests/backtest_objects.py:442-556]().

Sources: [gs_quant/backtests/backtest_objects.py:386-556]()

---

# Page: Systematic Strategies

# Systematic Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/backtests.py](gs_quant/api/gs/backtests.py)
- [gs_quant/backtests/core.py](gs_quant/backtests/core.py)
- [gs_quant/backtests/equity_vol_engine.py](gs_quant/backtests/equity_vol_engine.py)
- [gs_quant/backtests/strategy_systematic.py](gs_quant/backtests/strategy_systematic.py)
- [gs_quant/target/backtests.py](gs_quant/target/backtests.py)
- [gs_quant/test/api/test_backtests.py](gs_quant/test/api/test_backtests.py)
- [gs_quant/test/api/test_data.py](gs_quant/test/api/test_data.py)
- [gs_quant/test/backtest/test_backtest_eq_vol_engine.py](gs_quant/test/backtest/test_backtest_eq_vol_engine.py)

</details>



This document covers the `StrategySystematic` class, the `EquityVolEngine` adapter, and the associated cross-asset backtesting infrastructure. Systematic strategies enable backtesting of volatility flow strategies across equity, foreign exchange, and interest rate instruments using either the legacy equity backtesting service or the newer cross-asset backtesting service.

For information about the broader backtesting framework and `GenericEngine`, see page 6.1. For portfolio optimization strategies, see page 6.4. For the cross-asset API layer, see page 6.5.

## Overview

The `StrategySystematic` class provides a unified interface for backtesting systematic trading strategies across multiple asset classes. It automatically routes requests to the appropriate backtesting service based on the instrument types and configuration.

**Component map:**

```mermaid
graph TB
    subgraph "User-facing entry points"
        EQV["EquityVolEngine.run_backtest()"]
        SS["StrategySystematic.backtest()"]
    end

    subgraph "Service routing (strategy_systematic.py)"
        SS --> CHK{"use_xasset_backtesting_service?"}
        CHK -->|"FX / IR always True"| XAPI["GsBacktestXassetApi\n.calculate_basic_backtest()"]
        CHK -->|"EQ legacy path"| GAPI["GsBacktestApi\n.run_backtest() / .create_backtest()"]
    end

    subgraph "Results"
        XAPI --> BRXASSET["BacktestResult (target/backtests.py)"]
        GAPI --> BACKTEST["Backtest (backtests/core.py)"]
    end

    EQV --> SS
    EQV --> BRVOL["BacktestResult (equity_vol_engine.py)"]
    BRXASSET --> BRVOL
```

Sources: [gs_quant/backtests/strategy_systematic.py:64-91](), [gs_quant/backtests/equity_vol_engine.py:146-154](), [gs_quant/api/gs/backtests.py:115-132]()

## Supported Instruments

`StrategySystematic` supports instruments across three asset classes. Mixing asset classes raises a `MqValueError`. FX and IR instruments always route to the cross-asset service; equity instruments default to cross-asset but can use the legacy path via `use_xasset_backtesting_service=False`.

| Asset Class | Supported Instruments | Default Service |
|-------------|----------------------|-----------------|
| Equity | `EqOption`, `EqVarianceSwap` | Cross-Asset |
| Foreign Exchange | `FXOption`, `FXBinary`, `FXCorrelationSwap`, `FXOneTouch`, `FXVarianceSwap`, `FXVolatilitySwap` | Cross-Asset (always) |
| Interest Rates | `IRSwaption` | Cross-Asset (always) |

**Instrument routing logic in `__init__`:**

```mermaid
graph LR
    INS["underliers (Instrument or Iterable)"]
    INS --> SINGLECHECK{"isinstance(underliers,\nIterable)?"}
    SINGLECHECK -->|"No"| SINGLE["one BacktestStrategyUnderlier\nnotional_percentage=100"]
    SINGLECHECK -->|"Yes"| MULTI["per-underlier BacktestStrategyUnderlier\n(instrument, notional_percentage) tuples"]
    SINGLE --> VALIDATE["all_eq / all_fx / all_ir check"]
    MULTI --> VALIDATE
    VALIDATE -->|"mixed classes"| ERR["MqValueError"]
    VALIDATE -->|"all_fx or all_ir"| FORCEX["use_xasset_backtesting_service = True"]
    VALIDATE -->|"all_eq"| FLAG["use_xasset_backtesting_service\n= user provided arg"]
```

Sources: [gs_quant/backtests/strategy_systematic.py:67-67](), [gs_quant/backtests/strategy_systematic.py:117-154](), [gs_quant/backtests/strategy_systematic.py:192-205]()

## Cross-Asset Backtesting Service

The cross-asset service is the primary execution path. The internal method `__run_service_based_backtest` constructs a `BasicBacktestRequest` and dispatches it through `GsBacktestXassetApi.calculate_basic_backtest`.

**`BasicBacktestRequest` field mapping:**

```mermaid
graph TB
    subgraph "BasicBacktestRequest (backtests_xasset/request.py)"
        DC["DateConfig\n(start_date, end_date, frequency)"]
        TR["Trade\n(legs, buy_frequency, holding_period,\nbuy_dates, exit_dates, quantity, quantity_type)"]
        MS["measures: Tuple[FlowVolBacktestMeasure]"]
        TC["transaction_costs: TransactionCostConfig"]
        CFG["Configuration\n(market_model, roll_date_mode,\ncash_accrual, combine_roll_signal_entries)"]
        HG["StrategyHedge\n(risk, frequency, risk_percentage)"]
    end
    REQ["BasicBacktestRequest"] --> DC
    REQ --> TR
    REQ --> MS
    REQ --> TC
    REQ --> CFG
    REQ --> HG
```

Sources: [gs_quant/backtests/strategy_systematic.py:208-275](), [gs_quant/api/gs/backtests_xasset/request.py:24-34](), [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py:134-170]()

## Configuration Parameters

`StrategySystematic.__init__` accepts parameters to define the trading lifecycle and pricing assumptions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `underliers` | `Instrument` or `Iterable` | — | Instruments to trade; may be `(instrument, notional_pct)` tuples |
| `quantity` | `float` | `1` | Trade size |
| `quantity_type` | `BacktestTradingQuantityType` | `notional` | Unit: `notional`, `quantity`, `vega`, `gamma`, `NAV`, `premium` |
| `trade_in_method` | `TradeInMethod` | `FixedRoll` | Strategy for entering positions |
| `roll_frequency` | `str` | `None` | Frequency of rolls, e.g. `'1m'`, `'1w'` |
| `delta_hedge` | `DeltaHedgeParameters` | `None` | Parameters for delta hedging the strategy [target/backtests.py:175-180]() |
| `market_model` | `EquityMarketModel` | `SFK` | Pricing model: `SFK`, `SD`, or `SVR` [target/backtests.py:71-78]() |
| `trade_in_signals` | `Tuple[BacktestSignalSeriesItem, ...]` | `None` | Explicit entry dates with boolean signals |
| `transaction_cost_config` | `TransactionCostConfig` | `None` | Cost model for trades and hedges |
| `use_xasset_backtesting_service` | `bool` | `True` | Route to cross-asset service (forced True for FX/IR) |

Sources: [gs_quant/backtests/strategy_systematic.py:69-91](), [gs_quant/target/backtests.py:53-57](), [gs_quant/target/backtests.py:101-109]()

## Transaction Cost Modeling

`TransactionCostConfig` wraps separate cost models for trade legs and hedge legs. Each leg uses a `TradingCosts` object specifying entry and exit costs independently.

```mermaid
graph TB
    TCC["TransactionCostConfig\n(backtest_datatypes.py:289)"]
    TCC --> TCT["trade_cost_model: TradingCosts"]
    TCC --> TCH["hedge_cost_model: TradingCosts (optional)"]
    TCT --> ENT["entry: FixedCostModel | ScaledCostModel | AggregateCostModel"]
    TCT --> EXT["exit: FixedCostModel | ScaledCostModel | AggregateCostModel (optional)"]
    ENT --> FCM["FixedCostModel\ncost: float"]
    ENT --> SCM["ScaledCostModel\nscaling_level: float\nscaling_quantity_type: TransactionCostScalingType"]
    ENT --> ACM["AggregateCostModel\nmodels: Tuple[...]\naggregation_type: CostAggregationType"]
```

`EquityVolEngine` maps standard `TransactionModel` objects to these service-specific types via `__map_tc_model`:

| `TransactionModel` subtype | Maps to |
|---------------------------|---------|
| `ConstantTransactionModel` | `FixedCostModel` [gs_quant/backtests/equity_vol_engine.py:421]() |
| `ScaledTransactionModel` | `ScaledCostModel` [gs_quant/backtests/equity_vol_engine.py:424]() |
| `AggregateTransactionModel` | `AggregateCostModel` [gs_quant/backtests/equity_vol_engine.py:431]() |

Sources: [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py:199-293](), [gs_quant/backtests/equity_vol_engine.py:417-434]()

## Execution Workflow

### `StrategySystematic.backtest()`

This method serves as the main entry point, branching between the legacy GS API and the cross-asset service.

```mermaid
graph TB
    BT["StrategySystematic.backtest()\nstrategy_systematic.py:284"]
    BT --> XAS{"use_xasset_backtesting_service?"}

    XAS -->|"True"| RSB["__run_service_based_backtest()\nstrategy_systematic.py:208"]
    XAS -->|"False"| ASYNC{"is_async?"}

    RSB --> XCALL["GsBacktestXassetApi.calculate_basic_backtest()"]
    XCALL --> BBRES["BasicBacktestResponse"]
    BBRES --> BTRES["BacktestResult (target/backtests.py)"]

    ASYNC -->|"True"| CREATE["GsBacktestApi.create_backtest()"]
    ASYNC -->|"False"| RUN["GsBacktestApi.run_backtest()"]
```

Sources: [gs_quant/backtests/strategy_systematic.py:284-323](), [gs_quant/api/gs/backtests.py:115-132]()

### `EquityVolEngine.run_backtest()`

`EquityVolEngine` translates a generic `Strategy` (composed of triggers and actions) into a `StrategySystematic` execution.

```mermaid
graph TB
    EVBT["EquityVolEngine.run_backtest(strategy, start, end, ...)\nequity_vol_engine.py:303"]
    EVBT --> CHK["check_strategy(strategy)"]
    CHK --> PARSE["Parse Triggers\n(PeriodicTrigger → roll_frequency\nAggregateTrigger → signals)"]
    PARSE --> TCMAP["__map_tc_model()"]
    TCMAP --> SSBK["StrategySystematic.backtest()"]
    SSBK --> BRVOL["BacktestResult (equity_vol_engine.py:96)"]
```

Sources: [gs_quant/backtests/equity_vol_engine.py:303-401](), [gs_quant/backtests/equity_vol_engine.py:148-292]()

## Data Structures and Results

### `BacktestResult` (equity_vol_engine.py)

`EquityVolEngine.run_backtest` returns a result wrapper that provides pandas accessors for performance and transparency.

| Method | Returns | Description |
|--------|---------|-------------|
| `get_measure_series(measure)` | `pd.Series` | Time series for a `FlowVolBacktestMeasure` [gs_quant/backtests/equity_vol_engine.py:100]() |
| `get_portfolio_history()` | `pd.DataFrame` | Historical positions with instrument metadata [gs_quant/backtests/equity_vol_engine.py:109]() |
| `get_trade_history()` | `pd.DataFrame` | History of all transactions, prices, and costs [gs_quant/backtests/equity_vol_engine.py:122]() |

### Available Measures

`FlowVolBacktestMeasure` defines the metrics calculated by the backtest engine:

| Measure | Description |
|---------|-------------|
| `PNL` | Total P&L |
| `PNL_spot` / `PNL_vol` | P&L attribution to spot or volatility moves |
| `PNL_delta` / `PNL_gamma` | P&L attribution to Greek exposures |
| `delta` / `gamma` / `vega` | Historical risk exposures of the portfolio |
| `NAV` | Net Asset Value of the strategy |

Sources: [gs_quant/target/backtests.py:80-100](), [gs_quant/backtests/equity_vol_engine.py:101-107]()

---

# Page: Triggers and Actions

# Triggers and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/backtests/actions.py](gs_quant/backtests/actions.py)
- [gs_quant/backtests/backtest_objects.py](gs_quant/backtests/backtest_objects.py)
- [gs_quant/backtests/generic_engine.py](gs_quant/backtests/generic_engine.py)
- [gs_quant/backtests/generic_engine_action_impls.py](gs_quant/backtests/generic_engine_action_impls.py)
- [gs_quant/backtests/strategy.py](gs_quant/backtests/strategy.py)
- [gs_quant/backtests/triggers.py](gs_quant/backtests/triggers.py)
- [gs_quant/content/events/00_gsquant_meets_markets/00_us_election_analysis/0003_trades.ipynb](gs_quant/content/events/00_gsquant_meets_markets/00_us_election_analysis/0003_trades.ipynb)
- [gs_quant/content/events/00_gsquant_meets_markets/01_ideas_for_risk_re_rating/eq_sx5e_spx_vol_spread_trade.ipynb](gs_quant/content/events/00_gsquant_meets_markets/01_ideas_for_risk_re_rating/eq_sx5e_spx_vol_spread_trade.ipynb)
- [gs_quant/content/events/00_gsquant_meets_markets/01_ideas_for_risk_re_rating/fx_covid19_recovery_trade.ipynb](gs_quant/content/events/00_gsquant_meets_markets/01_ideas_for_risk_re_rating/fx_covid19_recovery_trade.ipynb)
- [gs_quant/content/events/00_gsquant_meets_markets/03_esg_basket_portfolio_optimisation/quants_meet_markets_msci.ipynb](gs_quant/content/events/00_gsquant_meets_markets/03_esg_basket_portfolio_optimisation/quants_meet_markets_msci.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040300_strategy_periodic_trigger.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040300_strategy_periodic_trigger.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040301_strategy_risk_trigger.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040301_strategy_risk_trigger.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040302_strategy_delta_hedge_FX.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040302_strategy_delta_hedge_FX.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040303_strategy_delta_hedge_Rates.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040303_strategy_delta_hedge_Rates.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040304_strategy_mean_reversion.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040304_strategy_mean_reversion.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040305_strategy_exit_trade_action.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040305_strategy_exit_trade_action.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040306_strategy_mkt_trigger.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040306_strategy_mkt_trigger.ipynb)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb)
- [gs_quant/test/backtest/test_generic_engine.py](gs_quant/test/backtest/test_generic_engine.py)

</details>



This page documents the trigger and action system used by the **generic event-driven backtesting engine**. It covers every trigger type, every action type, the action info namedtuples that pass state between them, and the action implementation layer that executes each action against the `BackTest` object.

For the overall generic engine loop (how triggers and actions are invoked per state date), see [Generic Engine](#6.1). For systematic strategy backtesting (a separate engine with different abstractions), see [Systematic Strategies](#6.2).

---

## Overview

The generic engine drives backtests through a simple contract:

1. **Triggers** inspect the current state (date, market data, portfolio risk, etc.) and return a `TriggerInfo` object indicating whether they have fired.
2. **Actions** are associated with each trigger. When a trigger fires, the engine calls each action's implementation, which mutates the `BackTest` object — adding instruments to portfolios, recording cash payments, applying scaling, etc.

The two modules that define the public API are:

| Module | Contents |
|---|---|
| `gs_quant/backtests/triggers.py` | All `Trigger` and `TriggerRequirements` classes |
| `gs_quant/backtests/actions.py` | All `Action` classes and `ActionInfo` namedtuples |

Action *implementations* (the engine-side objects that actually mutate `BackTest`) live in `gs_quant/backtests/generic_engine_action_impls.py` and are dispatched via the engine in `gs_quant/backtests/generic_engine.py`.

---

## Class Hierarchy Diagram

**Trigger and Action class hierarchy**

```mermaid
graph TD
  subgraph "triggers.py"
    TR["TriggerRequirements"]
    T["Trigger"]

    PTR["PeriodicTriggerRequirements"]
    DTR["DateTriggerRequirements"]
    MKTR["MktTriggerRequirements"]
    RTR["RiskTriggerRequirements"]
    ATR["AggregateTriggerRequirements"]
    NTR["NotTriggerRequirements"]
    INTR["IntradayTriggerRequirements"]
    PORTR["PortfolioTriggerRequirements"]
    MRTR["MeanReversionTriggerRequirements"]
    TCTR["TradeCountTriggerRequirements"]
    ETR["EventTriggerRequirements"]

    PT["PeriodicTrigger"]
    DT["DateTrigger"]
    MKT["MktTrigger"]
    SRT["StrategyRiskTrigger"]
    AT["AggregateTrigger"]
    NT["NotTrigger"]
    IPT["IntradayPeriodicTrigger"]
    PORT["PortfolioTrigger"]
    MRT["MeanReversionTrigger"]
    TCT["TradeCountTrigger"]
    EVT["EventTrigger"]

    TR --> PTR & DTR & MKTR & RTR & ATR & NTR & INTR & PORTR & MRTR & TCTR & ETR
    T --> PT & DT & MKT & SRT & AT & NT & IPT & PORT & MRT & TCT & EVT
  end

  subgraph "actions.py"
    A["Action"]
    ATA["AddTradeAction"]
    ASTA["AddScaledTradeAction"]
    HA["HedgeAction"]
    ETA["ExitTradeAction"]
    EAPA["ExitAllPositionsAction"]
    RA["RebalanceAction"]

    A --> ATA & ASTA & HA & ETA & RA
    ETA --> EAPA
  end
```

Sources: [gs_quant/backtests/triggers.py:56-620](), [gs_quant/backtests/actions.py:60-438]()

---

## Triggers

### Core Data Types

#### `TriggerRequirements`

[gs_quant/backtests/triggers.py:56-75]()

Abstract base class. Subclasses implement:

- `has_triggered(state, backtest) -> TriggerInfo` — called once per state date during engine loop. [gs_quant/backtests/triggers.py:122-137]()
- `get_trigger_times() -> list` — returns any additional dates the trigger needs inserted into the schedule (e.g., a `DateTrigger` injects its dates so the engine includes them even if they fall outside the normal schedule frequency). [gs_quant/backtests/triggers.py:315-316]()
- `calc_type` property — tells the engine whether this trigger depends on previously computed results (`CalcType.path_dependent`, `semi_path_dependent`, or `simple`). [gs_quant/backtests/triggers.py:72-74]()

#### `TriggerInfo`

[gs_quant/backtests/triggers.py:77-88]()

Returned by every `has_triggered` call. Wraps a `bool` and an optional `info_dict`. The `info_dict` maps action *types* to action *info namedtuples* (see [Action Info Types](#action-info-types)), allowing the trigger to pass state-specific data to the action.

```python
# Example of a trigger returning state for an action
TriggerInfo(triggered=True, info_dict={AddTradeAction: AddTradeActionInfo(scaling=None, next_schedule=dt.date(2022, 1, 1))})
```
[gs_quant/backtests/triggers.py:131-135]()

#### `Trigger`

[gs_quant/backtests/triggers.py:452-491]()

Pairs a `TriggerRequirements` instance with a list of `Action` instances. Delegates `has_triggered` to its requirements object. The engine calls `trigger.has_triggered(state, backtest)` and, if triggered, iterates over `trigger.actions`.

---

### Trigger Types

The table below summarises every concrete trigger class.

| Trigger class | Requirements class | Fires when | Key parameters |
|---|---|---|---|
| `DateTrigger` | `DateTriggerRequirements` | Current state is in the provided list of dates | `dates`, `entire_day` |
| `PeriodicTrigger` | `PeriodicTriggerRequirements` | Current state falls on the generated schedule | `start_date`, `end_date`, `frequency`, `calendar` |
| `IntradayPeriodicTrigger` | `IntradayTriggerRequirements` | Current intraday time is in the generated time list | `start_time`, `end_time`, `frequency` (minutes) |
| `MktTrigger` | `MktTriggerRequirements` | Data source value crosses `trigger_level` | `data_source`, `trigger_level`, `direction` |
| `StrategyRiskTrigger` | `RiskTriggerRequirements` | Portfolio risk crosses `trigger_level` | `risk`, `trigger_level`, `direction`, `risk_transformation` |
| `AggregateTrigger` | `AggregateTriggerRequirements` | ALL_OF or ANY_OF child triggers fire | `triggers`, `aggregate_type` |
| `NotTrigger` | `NotTriggerRequirements` | Child trigger does **not** fire | `trigger` |
| `PortfolioTrigger` | `PortfolioTriggerRequirements` | Portfolio property (e.g. number of positions) crosses threshold | `data_source`, `trigger_level`, `direction` |
| `MeanReversionTrigger` | `MeanReversionTriggerRequirements` | Z-score of data source exceeds bound | `data_source`, `z_score_bound`, `rolling_mean_window` |
| `TradeCountTrigger` | `TradeCountTriggerRequirements` | Number of instruments in current portfolio crosses threshold | `trade_count`, `direction` |
| `EventTrigger` | `EventTriggerRequirements` | Macro event (from `MACRO_EVENTS_CALENDAR` dataset) occurs | `event_name`, `offset_days`, `data_source` |

Sources: [gs_quant/backtests/triggers.py:103-573]()

---

### `TriggerDirection`

[gs_quant/backtests/triggers.py:45-48]()

Used by `MktTrigger`, `StrategyRiskTrigger`, `PortfolioTrigger`, and `TradeCountTrigger`:

| Value | Meaning |
|---|---|
| `ABOVE` | Fires when data value `>` trigger level |
| `BELOW` | Fires when data value `<` trigger level |
| `EQUAL` | Fires when data value `==` trigger level |

[gs_quant/backtests/triggers.py:90-101]()

---

### Schedule-generating triggers

`DateTrigger` and `PeriodicTrigger` inject their dates into the engine's global state list via `get_trigger_times()`. This means strategies using these triggers will evaluate on every trigger date even if that date would not otherwise appear in the backtest schedule.

[gs_quant/backtests/triggers.py:115-120](), [gs_quant/backtests/triggers.py:315-316]()

For `PeriodicTrigger`, dates are generated using `RelativeDateSchedule` with the trigger's `frequency` string (e.g. `'1m'`, `'1b'`). [gs_quant/backtests/triggers.py:117-119]()

---

### `calc_type` and engine scheduling

Trigger requirements declare a `calc_type` that controls how the engine handles them:

| `CalcType` | Used by | Meaning |
|---|---|---|
| `simple` | Most triggers | No dependency on prior risk results; can be processed in a single batch |
| `semi_path_dependent` | `HedgeAction` (via `HedgeActionImpl`) | Depends on resolved instrument state, but not on risk results from earlier dates |
| `path_dependent` | `RiskTriggerRequirements`, `TradeCountTriggerRequirements`, `ExitAllPositionsAction` | Must run sequentially because it reads backtest risk results or portfolio state from previous dates |

`AggregateTriggerRequirements.calc_type` propagates the most restrictive `CalcType` of its children. [gs_quant/backtests/triggers.py:228-232]()

Sources: [gs_quant/backtests/triggers.py:205-256](), [gs_quant/backtests/actions.py:320-323]()

---

## Actions

### `Action` Base Class

[gs_quant/backtests/actions.py:60-111]()

Every action has:
- `name` — auto-assigned as `Action1`, `Action2`, … if not specified. [gs_quant/backtests/actions.py:91-95]()
- `transaction_cost` — a `TransactionModel` applied when the position is entered (defaults to `ConstantTransactionModel(0)`). [gs_quant/backtests/actions.py:67]()
- `transaction_cost_exit` — `TransactionModel` applied when the position is exited (defaults to the entry cost if not separately specified). [gs_quant/backtests/actions.py:106-111]()
- `calc_type` — `CalcType.simple` by default, overridden by subclasses. [gs_quant/backtests/actions.py:84-85]()
- `risk` — risk measure used by the action (non-None only for `HedgeAction`). [gs_quant/backtests/actions.py:87-89]()

---

### Action Types

**Action type reference**

```mermaid
graph LR
  subgraph "actions.py"
    ATA["AddTradeAction\n(priceables, trade_duration)"]
    ASTA["AddScaledTradeAction\n(priceables, scaling_type,\nscaling_level, scaling_risk)"]
    HA["HedgeAction\n(risk, priceables,\ntrade_duration, risk_percentage)"]
    ETA["ExitTradeAction\n(priceable_names)"]
    EAPA["ExitAllPositionsAction"]
    RA["RebalanceAction\n(priceable, size_parameter, method)"]
  end

  subgraph "generic_engine_action_impls.py - implementations"
    ATAi["AddTradeActionImpl"]
    ASTAi["AddScaledTradeActionImpl"]
    HAi["HedgeActionImpl"]
    ETAi["ExitTradeActionImpl"]
    RAi["RebalanceActionImpl"]
  end

  ATA --> ATAi
  ASTA --> ASTAi
  HA --> HAi
  ETA --> ETAi
  EAPA --> ETAi
  RA --> RAi
```

Sources: [gs_quant/backtests/actions.py:116-438](), [gs_quant/backtests/generic_engine_action_impls.py:59-629]()

---

#### `AddTradeAction`

[gs_quant/backtests/actions.py:116-171]()

Adds one or more instruments to the portfolio on each trigger date. Instruments are resolved at the trigger date (live market data) and remain in the portfolio until `trade_duration` expires.

| Parameter | Type | Description |
|---|---|---|
| `priceables` | `Instrument` or list | Instruments to add |
| `trade_duration` | str / date / timedelta / `CustomDuration` | How long the trade lives. `None` = forever. `'next schedule'` = exit at the next periodic trigger date |
| `transaction_cost` | `TransactionModel` | Entry cost |
| `transaction_cost_exit` | `TransactionModel` | Exit cost (defaults to entry cost) |
| `holiday_calendar` | list of dates | Calendar for date math |

Instrument names are automatically prefixed: `{action_name}_{instrument_name}`. [gs_quant/backtests/actions.py:155-160]()

---

#### `AddScaledTradeAction`

[gs_quant/backtests/actions.py:181-235]()

Like `AddTradeAction` but scales the position before adding it. The `ScalingActionType` enum controls the scaling mode:

| `ScalingActionType` | Behaviour |
|---|---|
| `size` | Multiply instrument notional by `scaling_level` |
| `NAV` | Scale so the cost of the position equals available cash (`scaling_level` as initial cash, then reinvests sale proceeds) |
| `risk_measure` | Scale so that `scaling_risk` of the position equals `scaling_level` |

`scaling_level` may be a `float` or a `dict[date, float]` (time-varying signal).

Sources: [gs_quant/backtests/actions.py:54-57](), [gs_quant/backtests/generic_engine_action_impls.py:142-375]()

---

#### `HedgeAction`

[gs_quant/backtests/actions.py:326-408]()

Adds a hedge instrument and dynamically scales it so that it offsets a specified risk measure in the portfolio. The engine recalculates the required size on each active date.

| Parameter | Type | Description |
|---|---|---|
| `risk` | `RiskMeasure` | The risk to hedge (e.g. `FXDelta`, `IRDelta`) |
| `priceables` | `Priceable` or `Portfolio` | The hedge instrument(s) |
| `trade_duration` | Duration | Lifetime of the hedge |
| `csa_term` | str | CSA term for pricing |
| `risk_transformation` | `Transformer` | Optional transformation applied to raw risk before hedging |
| `risk_percentage` | float | Proportion of risk to hedge (default: 100%) |

The engine represents active hedge positions as `Hedge` objects in `backtest.hedges`. [gs_quant/backtests/backtest_objects.py:108]()

Sources: [gs_quant/backtests/generic_engine_action_impls.py:378-447]()

---

#### `ExitTradeAction`

[gs_quant/backtests/actions.py:297-310]()

Removes trades from the portfolio on the trigger date. If `priceable_names` is provided, only trades whose names match are removed. Otherwise, all trades present on the trigger date are removed.

Trade names follow the pattern `{action_name}_{instrument_name}_{trade_date}`, so `ExitTradeAction` implementation filters by these substrings. [gs_quant/backtests/generic_engine_action_impls.py:450-548]()

---

#### `ExitAllPositionsAction`

[gs_quant/backtests/actions.py:312-323]()

A convenience subclass of `ExitTradeAction` with no `priceable_names` filter — exits every position. Sets `calc_type = CalcType.path_dependent` because it must read the current portfolio state. [gs_quant/backtests/actions.py:320-323]()

---

#### `RebalanceAction`

[gs_quant/backtests/actions.py:410-437]()

Adjusts the size of an existing position to a new target determined by a callable `method(state, backtest, trigger_info)`. The difference between the current size and the target size is traded as a new instrument slice. [gs_quant/backtests/generic_engine_action_impls.py:551-629]()

---

### Action Info Types

When a trigger fires, it may populate `TriggerInfo.info_dict` with context for the action. The engine extracts the appropriate namedtuple from this dict by action type.

| Namedtuple | Fields | Populated by |
|---|---|---|
| `AddTradeActionInfo` | `scaling`, `next_schedule` | `DateTriggerRequirements`, `PeriodicTriggerRequirements`, `MeanReversionTriggerRequirements` |
| `AddScaledTradeActionInfo` | `next_schedule` | `DateTriggerRequirements`, `PeriodicTriggerRequirements` |
| `HedgeActionInfo` | `next_schedule` | `DateTriggerRequirements`, `PeriodicTriggerRequirements` |
| `ExitTradeActionInfo` | `not_applicable` | (not used) |
| `RebalanceActionInfo` | `not_applicable` | (not used) |

`next_schedule` is the *following* trigger date. Actions that use `trade_duration='next schedule'` read this field to determine when the position should expire. [gs_quant/backtests/backtest_utils.py:50]()

Sources: [gs_quant/backtests/actions.py:174-180](), [gs_quant/backtests/triggers.py:122-136](), [gs_quant/backtests/triggers.py:301-313]()

---

## Action Implementations

The `GenericEngine` delegates action execution to an `ActionHandler` subclass for each action type. The factory that maps action types to handlers is `GenericEngineActionFactory`.

**Action handler dispatch**

```mermaid
graph TD
  GE["GenericEngine.get_action_handler(action)"]
  GEAF["GenericEngineActionFactory\n.get_action_handler(action)"]
  GE --> GEAF

  GEAF -- "AddTradeAction" --> ATAi["AddTradeActionImpl\n.apply_action()"]
  GEAF -- "AddScaledTradeAction" --> ASTAi["AddScaledTradeActionImpl\n.apply_action()"]
  GEAF -- "HedgeAction" --> HAi["HedgeActionImpl\n.apply_action()"]
  GEAF -- "ExitTradeAction\nExitAllPositionsAction" --> ETAi["ExitTradeActionImpl\n.apply_action()"]
  GEAF -- "RebalanceAction" --> RAi["RebalanceActionImpl\n.apply_action()"]

  ATAi --> BT["BackTest\n.portfolio_dict\n.cash_payments\n.transaction_cost_entries"]
  ASTAi --> BT
  HAi --> BT2["BackTest\n.hedges\n.cash_payments\n.transaction_cost_entries"]
  ETAi --> BT3["BackTest\n.portfolio_dict\n.cash_payments"]
  RAi --> BT4["BackTest\n.portfolio_dict\n.cash_payments"]
```

Sources: [gs_quant/backtests/generic_engine.py:70-87](), [gs_quant/backtests/generic_engine_action_impls.py:59-629]()

All trade-adding implementations inherit from `OrderBasedActionImpl`, which resolves instruments under a `PricingContext` (at the trigger date) using `ResolvedInstrumentValues`. [gs_quant/backtests/generic_engine_action_impls.py:60-77]()

---

## Transaction Cost Models

Transaction costs are attached to `Action` objects via `transaction_cost` and `transaction_cost_exit` parameters. They are computed lazily using `TransactionCostEntry` and batched under the same `PricingContext` for efficiency. [gs_quant/backtests/generic_engine_action_impls.py:114-138]()

| Class | Description |
|---|---|
| `ConstantTransactionModel` | Fixed monetary cost per transaction |
| `ScaledTransactionModel` | Cost = `scaling_level × abs(instrument_attribute)`. Attribute can be a string instrument property (e.g. `'notional_amount'`) or a `RiskMeasure` |
| `AggregateTransactionModel` | Applies multiple models and aggregates via `TransactionAggType` (`SUM`, `MAX`, `MIN`) |

`TransactionCostEntry` is the stateful wrapper that holds unresolved futures, resolves them at the right time, and tracks `additional_scaling` (used by NAV-scaled strategies). [gs_quant/backtests/backtest_objects.py:416-556]()

Sources: [gs_quant/backtests/backtest_objects.py:386-414]()

---

## Data Sources for Market Triggers

`MktTrigger` and `MeanReversionTrigger` require a `DataSource` to supply market values at each state date. [gs_quant/backtests/triggers.py:174]()

| Class | Description |
|---|---|
| `GenericDataSource` | Wraps a `pd.Series` indexed by date; supports `fill_forward`, `interpolate`, or `fail` missing data strategies |
| `GsDataSource` | Fetches data from a Marquee `Dataset` by `data_set` ID and `asset_id` |

Sources: [gs_quant/backtests/data_sources.py:38-171]()

---

## Composing Triggers and Actions

**Typical strategy construction pattern**

```mermaid
sequenceDiagram
  participant User
  participant TriggerReq as "TriggerRequirements"
  participant Trigger as "Trigger"
  participant Action as "Action"
  participant Strategy as "Strategy"
  participant Engine as "GenericEngine"

  User->>TriggerReq: "construct (e.g. PeriodicTriggerRequirements)"
  User->>Action: "construct (e.g. AddTradeAction)"
  User->>Trigger: "construct Trigger(requirements, actions)"
  User->>Strategy: "construct Strategy(initial_portfolio, triggers)"
  User->>Engine: "run_backtest(strategy, ...)"
  Engine->>Trigger: "has_triggered(state, backtest)"
  Trigger->>TriggerReq: "has_triggered(state, backtest)"
  TriggerReq-->>Trigger: "TriggerInfo(triggered, info_dict)"
  Engine->>Action: "get_action_handler(action).apply_action(state, backtest, info)"
```

Sources: [gs_quant/backtests/triggers.py:452-491](), [gs_quant/backtests/generic_engine.py:137-155]()

---

## Combining Triggers

`AggregateTrigger` and `NotTrigger` allow boolean composition:

```python
# Fire only when mkt_trigger AND risk_trigger both fire
AggregateTrigger(
    AggregateTriggerRequirements(
        triggers=[mkt_trig_req, risk_trig_req],
        aggregate_type=AggType.ALL_OF
    ),
    actions=[action]
)
```
[gs_quant/backtests/triggers.py:209-256]()

`AggregateTriggerRequirements` accepts either `TriggerRequirements` or `Trigger` instances in its `triggers` field — if `Trigger` instances are passed, it extracts their requirements automatically. [gs_quant/backtests/triggers.py:220-226]()

---

## `StrategyRiskTrigger` — Special Behavior

`StrategyRiskTrigger` differs from other triggers in that it exposes the risk measure it evaluates (via the `risks` property) so the engine can include it in risk calculations. The engine must have computed portfolio risk *before* the trigger can evaluate itself. [gs_quant/backtests/triggers.py:515-523]()

This is why `RiskTriggerRequirements` reports `CalcType.path_dependent` — the engine runs risk-triggered strategies in a sequential per-date loop rather than in a single batched computation. [gs_quant/backtests/triggers.py:205-207]()

---

# Page: Portfolio Optimization and Hedging

# Portfolio Optimization and Hedging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/hedges.py](gs_quant/api/gs/hedges.py)
- [gs_quant/documentation/05_factor_models/01_Factor_Models.ipynb](gs_quant/documentation/05_factor_models/01_Factor_Models.ipynb)
- [gs_quant/documentation/10_one_delta/Hedger/01_Performance_Hedger.ipynb](gs_quant/documentation/10_one_delta/Hedger/01_Performance_Hedger.ipynb)
- [gs_quant/documentation/10_one_delta/Hedger/02_Factor_Hedger_(Axioma_Portfolio_Optimizer).ipynb](gs_quant/documentation/10_one_delta/Hedger/02_Factor_Hedger_(Axioma_Portfolio_Optimizer).ipynb)
- [gs_quant/markets/hedge.py](gs_quant/markets/hedge.py)
- [gs_quant/markets/optimizer.py](gs_quant/markets/optimizer.py)
- [gs_quant/target/hedge.py](gs_quant/target/hedge.py)

</details>



The Portfolio Optimization and Hedging system in `gs-quant` provides a comprehensive framework for constructing optimal portfolios and managing risk exposures. It integrates Goldman Sachs' risk analytics with the Axioma Portfolio Optimizer to minimize factor risk and replicate asset performance through historical correlations.

## System Overview

The system supports two primary workflows:
1.  **Factor Optimization**: Using `OptimizerStrategy` to minimize factor risk using a risk model (e.g., Axioma, Barra).
2.  **Performance Hedging**: Using `PerformanceHedge` to replicate the returns of a target asset or portfolio using a candidate universe.

### Workflow Architecture

```mermaid
flowchart TD
    subgraph "Natural Language / User Intent"
        UI1["'Minimize my portfolio's factor risk'"]
        UI2["'Hedge my exposure to AAPL using SPY'"]
    end

    subgraph "Code Entity Space: Factor Optimization"
        direction TB
        OS["OptimizerStrategy"]
        OC["OptimizerConstraints"]
        OU["OptimizerUniverse"]
        FRM["FactorRiskModel"]
        
        OS --> OC
        OS --> OU
        OS --> FRM
    end

    subgraph "Code Entity Space: Performance Hedging"
        direction TB
        PH["PerformanceHedge"]
        PHP["PerformanceHedgeParameters"]
        HC["HedgeConstraints"]
        HE["HedgeExclusions"]
        
        PH --> PHP
        PHP --> HC
        PHP --> HE
    end

    subgraph "API Layer"
        GH["GsHedgeApi"]
    end

    UI1 -.-> OS
    UI2 -.-> PH
    OS -- "run()" --> GH
    PH -- "calculate()" --> GH
```
Sources: [gs_quant/markets/optimizer.py:1366-1614](), [gs_quant/markets/hedge.py:306-679](), [gs_quant/api/gs/hedges.py:29-32]()

---

## Factor Optimization

Factor optimization is managed via the `OptimizerStrategy` class, which orchestrates the inputs required for the Axioma Portfolio Optimizer.

### Core Classes and Configuration

| Class | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `OptimizerStrategy` | Main entry point for optimization. | `initial_position_set`, `risk_model`, `constraints`, `universe` |
| `OptimizerUniverse` | Defines the investable assets. | `assets`, `explode_composites`, `exclude_hard_to_borrow_assets` |
| `OptimizerConstraints` | Container for all constraints. | `asset_constraints`, `factor_constraints`, `sector_constraints` |
| `OptimizerSettings` | Optimization parameters. | `notional`, `allow_long_short`, `max_names`, `max_adv` |
| `OptimizerObjectiveParameters` | Defines the cost function. | `objective` (e.g., `MINIMIZE_FACTOR_RISK`), `terms` |

Sources: [gs_quant/markets/optimizer.py:1366-1460](), [gs_quant/markets/optimizer.py:771-819](), [gs_quant/markets/optimizer.py:958-1062](), [gs_quant/markets/optimizer.py:1190-1301]()

### Constraint Priorities
The `ConstraintPriorities` class allows users to define the strictness of various constraints using the `PrioritySetting` enum (0-5, where 0 is hard/mandatory).

```python
from gs_quant.markets.optimizer import ConstraintPriorities, PrioritySetting

priorities = ConstraintPriorities(
    min_sector_weights=PrioritySetting.ZERO,      # Mandatory
    style_factor_exposures=PrioritySetting.TWO    # Relaxed
)
```
Sources: [gs_quant/markets/optimizer.py:1064-1188](), [gs_quant/markets/optimizer.py:168-175]()

---

## Performance Hedging

`PerformanceHedge` is used for "unidirectional" or "bidirectional" hedging based on historical performance correlation rather than factor models.

### Implementation Logic

```mermaid
sequenceDiagram
    participant User
    participant PH as PerformanceHedge
    participant API as GsHedgeApi
    participant GS as GsSession

    User->>PH: Initialize(PerformanceHedgeParameters)
    PH->>PH: to_dict()
    PH->>API: construct_performance_hedge_query(...)
    API->>GS: post('/hedges', payload)
    GS-->>API: Hedge Object
    API-->>PH: Hedge Object
    User->>PH: calculate()
    PH->>API: get_hedge_results(hedge_id)
    API-->>PH: results
```
Sources: [gs_quant/markets/hedge.py:306-679](), [gs_quant/api/gs/hedges.py:76-150]()

### Key Parameters: `PerformanceHedgeParameters`
- `observation_start_date`: The start date for historical correlation analysis. [gs_quant/markets/hedge.py:328]()
- `sampling_period`: 'Daily' or 'Weekly'. [gs_quant/markets/hedge.py:330]()
- `lasso_weight`: Controls concentration (sparsity) in the hedge. [gs_quant/api/gs/hedges.py:120]()
- `ridge_weight`: Controls diversity in the hedge. [gs_quant/api/gs/hedges.py:122]()

---

## Factor Analytics Workflow

The `FactorAnalytics` class provides a high-level workflow for analyzing risk before and after hedging. It is often used in conjunction with the `OptimizerStrategy`.

### Implementation Detail
1.  **Pre-Trade Analysis**: Calculate factor exposures of the current `PositionSet`.
2.  **Optimization**: Run `OptimizerStrategy` to generate a hedge.
3.  **Post-Trade Analysis**: Compare the risk profile of the original vs. optimized portfolio.

```python
from gs_quant.markets.factor_analytics import FactorAnalytics

# Initialize analytics with a risk model
analytics = FactorAnalytics(risk_model_id='AXIOMA_AXUS4S', currency='USD')

# Analyze a PositionSet
exposure_results = analytics.get_factor_exposures(position_set)
```
Sources: [gs_quant/documentation/10_one_delta/Hedger/02_Factor_Hedger_(Axioma_Portfolio_Optimizer).ipynb:196-202]()

---

## API Integration: `GsHedgeApi`

The `GsHedgeApi` is the low-level client that communicates with the Marquee `/hedges` endpoints.

### Key Functions
- `create_hedge(hedge: Dict)`: Registers a new hedge configuration. [gs_quant/api/gs/hedges.py:42-43]()
- `get_hedge_results(hedge_id: str)`: Retrieves the calculated hedge positions and performance metrics. [gs_quant/api/gs/hedges.py:59-65]()
- `construct_performance_hedge_query(...)`: Helper to build the complex JSON payload required for performance-based hedging. [gs_quant/api/gs/hedges.py:76-105]()

### Data Models
The system uses models defined in `gs_quant.target.hedge`, including:
- `ClassificationConstraint`: For Sector/Industry/Country limits. [gs_quant/target/hedge.py:106-111]()
- `FactorConstraint`: For specific factor exposure targets. [gs_quant/target/hedge.py:125-129]()
- `CorporateActionsTypes`: Enum for excluding assets with pending mergers, splits, etc. [gs_quant/target/hedge.py:26-36]()

Sources: [gs_quant/api/gs/hedges.py:29-73](), [gs_quant/target/hedge.py:1-200]()

---

# Page: Cross-Asset Backtesting

# Cross-Asset Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/backtests_xasset/apis.py](gs_quant/api/gs/backtests_xasset/apis.py)
- [gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/generic_datatype_encoders.py](gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/generic_datatype_encoders.py)
- [gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/risk_result_encoders.py](gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/risk_result_encoders.py)
- [gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py](gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py)
- [gs_quant/api/gs/backtests_xasset/request.py](gs_quant/api/gs/backtests_xasset/request.py)
- [gs_quant/api/gs/backtests_xasset/response.py](gs_quant/api/gs/backtests_xasset/response.py)
- [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py](gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py)
- [gs_quant/api/gs/backtests_xasset/response_datatypes/generic_backtest_datatypes.py](gs_quant/api/gs/backtests_xasset/response_datatypes/generic_backtest_datatypes.py)
- [gs_quant/api/gs/backtests_xasset/response_datatypes/risk_result.py](gs_quant/api/gs/backtests_xasset/response_datatypes/risk_result.py)
- [gs_quant/backtests/backtest_utils.py](gs_quant/backtests/backtest_utils.py)
- [gs_quant/json_convertors.py](gs_quant/json_convertors.py)
- [gs_quant/test/api/backtests_xasset/json_encoders/response_datatypes/test_risk_result_encoders.py](gs_quant/test/api/backtests_xasset/json_encoders/response_datatypes/test_risk_result_encoders.py)
- [gs_quant/test/api/backtests_xasset/json_encoders/test_response_encoders.py](gs_quant/test/api/backtests_xasset/json_encoders/test_response_encoders.py)
- [gs_quant/test/api/backtests_xasset/response_datatypes/test_risk_result.py](gs_quant/test/api/backtests_xasset/response_datatypes/test_risk_result.py)
- [gs_quant/test/api/backtests_xasset/test_response.py](gs_quant/test/api/backtests_xasset/test_response.py)
- [gs_quant/test/timeseries/test_measures_fx_vol.py](gs_quant/test/timeseries/test_measures_fx_vol.py)
- [gs_quant/timeseries/measures_fx_vol.py](gs_quant/timeseries/measures_fx_vol.py)

</details>



This page documents the cross-asset (xasset) backtesting subsystem in `gs-quant`, which provides a lower-level API for running risk calculations and basic strategy backtests across multiple asset classes via the Marquee platform. It focuses on the classes in `gs_quant/api/gs/backtests_xasset/`.

For the trigger/action-based generic engine, see [Generic Engine](#6.1). For the equity vol systematic strategy engine, see [Systematic Strategies](#6.2). For portfolio optimization, see [Portfolio Optimization and Hedging](#6.4).

---

## Overview

The cross-asset backtesting subsystem exposes two distinct operations through dedicated API clients:

| Operation | Endpoint | Method |
|---|---|---|
| Spot risk calculation | `POST /backtests/xasset/risk` | `calculate_risk` |
| Basic strategy backtest | `POST /backtests/xasset/strategy/basic` | `calculate_basic_backtest` |
| Generic strategy backtest | `POST /backtests/xasset/strategy/generic` | `calculate_generic_backtest` |

Both operations are available in synchronous and asynchronous variants through `GsBacktestXassetApi` and `GsBacktestXassetApiAsync`.

Sources: [gs_quant/api/gs/backtests_xasset/apis.py:22-68](), [gs_quant/api/gs/backtests_xasset/request.py:150-178]()

---

## API Clients

**Overall flow diagram: API Clients and Endpoints**

```mermaid
flowchart TD
    subgraph "GsBacktestXassetApi [apis.py]"
        CR["calculate_risk(risk_request)"]
        CB["calculate_basic_backtest(backtest_request, decode_instruments)"]
        CG["calculate_generic_backtest(backtest_request, decode_instruments)"]
    end

    subgraph "GsBacktestXassetApiAsync [apis.py]"
        CRA["calculate_risk (async)"]
        CBA["calculate_basic_backtest (async)"]
        CGA["calculate_generic_backtest (async)"]
    end

    subgraph "GsSession [session.py]"
        POST["sync.post(url, payload, headers, timeout)"]
        POSTA["async_.post(url, payload, headers, timeout)"]
    end

    subgraph "Endpoints"
        EP1["POST /backtests/xasset/risk"]
        EP2["POST /backtests/xasset/strategy/basic"]
        EP3["POST /backtests/xasset/strategy/generic"]
    end

    CR --> POST --> EP1
    CB --> POST --> EP2
    CG --> POST --> EP3
    CRA --> POSTA --> EP1
    CBA --> POSTA --> EP2
    CGA --> POSTA --> EP3
```

Sources: [gs_quant/api/gs/backtests_xasset/apis.py:22-68]()

### `GsBacktestXassetApi`

Defined in [gs_quant/api/gs/backtests_xasset/apis.py:22-60]().

- Default timeout: 90 seconds (Basic/Risk), 120 seconds (Generic).
- All requests use `Accept: application/json` header.
- `calculate_risk(risk_request: RiskRequest) -> RiskResponse` — serializes the request via `to_json()`, posts to `/backtests/xasset/risk`, and deserializes via `RiskResponse.from_dict(response)`.
- `calculate_basic_backtest(backtest_request: BasicBacktestRequest, decode_instruments: bool = True) -> BasicBacktestResponse` — posts to `/backtests/xasset/strategy/basic`, deserializes via `BasicBacktestResponse.from_dict_custom(response, decode_instruments)`.
- `calculate_generic_backtest(backtest_request: GenericBacktestRequest, decode_instruments: bool = True) -> GenericBacktestResponse`.

The `decode_instruments` flag controls whether instrument JSON blobs in the response are fully deserialized into `Instrument` objects or left as raw dicts (useful for large responses where full deserialization is not needed).

### `GsBacktestXassetApiAsync`

Defined in [gs_quant/api/gs/backtests_xasset/apis.py:62-96](), subclasses `GsBacktestXassetApi`.

Overrides methods with `async` versions that call `GsSession.current.async_.post(...)` instead of the sync version. The response deserialization logic is identical.

---

## Request Types

`RiskRequest`, `BasicBacktestRequest`, and `GenericBacktestRequest` are the primary input models.

| Class | Purpose | Key Fields |
|---|---|---|
| `RiskRequest` | Single point risk | `measures`, `legs`, `start_date`, `end_date`, `parameters` |
| `BasicBacktestRequest` | Systematic backtest | `dates`, `trades`, `measures`, `transaction_costs`, `hedge`, `risk_provider` |
| `GenericBacktestRequest` | Event-driven strategy | `strategy`, `dates`, `configuration`, `measures`, `pnl_explain_def` |

Sources: [gs_quant/api/gs/backtests_xasset/request.py:124-178]()

---

## Response Types

**Response type diagram**

```mermaid
classDiagram
    class "RiskResponse [response.py]" {
        +legRefs: Dict~str, PriceableImpl~
        +riskMeasureRefs: Dict~str, RiskMeasure~
        +results: Tuple~RiskResults, ...~
        +from_dict(data) RiskResponse
    }

    class "BacktestResponse [response.py]" {
        +measures: Dict~FlowVolBacktestMeasure, Dict~date, RiskResultWithData~~
        +portfolio: Dict~date, Tuple~Instrument, ...~~
        +transactions: Dict~date, Tuple~Transaction, ...~~
        +strategy: Optional~object~
        +additional_results: Optional~AdditionalResults~
        +from_dict_custom(data, decode_instruments) BacktestResponse
    }

    class "RiskResults [risk_result.py]" {
        +refs: Dict~RefType, str~
    }

    class "RiskResultsByDate [risk_result.py]" {
        +result: Dict~date, RiskResultWithData~
    }

    class "RiskResultsError [risk_result.py]" {
        +error: Optional~str~
        +trace_id: Optional~str~
    }

    RiskResponse --> "RiskResults"
    RiskResultsByDate --|> "RiskResults"
    RiskResultsError --|> "RiskResults"
    BacktestResponse --|> "BasicBacktestResponse"
    BacktestResponse --|> "GenericBacktestResponse"
```

Sources: [gs_quant/api/gs/backtests_xasset/response.py:43-91](), [gs_quant/api/gs/backtests_xasset/response_datatypes/risk_result.py:22-27]()

### `RiskResponse`

[gs_quant/api/gs/backtests_xasset/response.py:43-48]()

- `legRefs`: Maps reference IDs to deserialized `PriceableImpl` (instruments).
- `riskMeasureRefs`: Maps reference IDs to `RiskMeasure` objects.
- `results`: Sequence of per-leg/per-measure risk result objects.

### `BacktestResponse`

[gs_quant/api/gs/backtests_xasset/response.py:60-72]()

Used for both Basic and Generic backtest responses. `from_dict_custom` [gs_quant/api/gs/backtests_xasset/response.py:74-85]() allows skipping instrument decoding for performance on `portfolio` and `transactions` fields.

---

## `RiskResultWithData` Type Hierarchy

This hierarchy models the variety of result shapes returned by the API. The decoder in `risk_result_encoders.py` maps the `type` field in JSON to these classes.

| Server `type` | Python Class | Data Field Type |
|---|---|---|
| `float` | `FloatWithData` | `float` |
| `string` | `StringWithData` | `str` |
| `vector` | `VectorWithData` | `pd.Series` |
| `matrix` | `MatrixWithData` | `pd.DataFrame` |
| `defn` | `DefnValuesWithData` | `PriceableImpl` |
| `dict` | `DictsWithData` | `dict` |

Sources: [gs_quant/api/gs/backtests_xasset/response_datatypes/risk_result_datatypes.py:33-120](), [gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/risk_result_encoders.py:39-46]()

---

## Transaction Cost Models

Cost models are specified in `TransactionCostConfig`. They support algebraic addition to combine multiple models.

- `FixedCostModel`: Constant cost per transaction.
- `ScaledCostModel`: Cost scaled by a property (Quantity, Notional, Delta, Vega).
- `AggregateCostModel`: A collection of models combined using `Sum`, `Max`, or `Min`.

Adding two models of different types or different scaling properties automatically results in an `AggregateCostModel` with `CostAggregationType.Sum`.

Sources: [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py:182-205](), [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py:51-90]()

---

## JSON Response Pipeline

The decoding process uses a specialized pipeline to handle nested date keys and instrument snapshots.

**Decoding pipeline diagram**

```mermaid
flowchart TD
    RAW["Raw JSON dict from GsSession"]

    subgraph "response_encoders.py [json_encoders/]"
        DLR["decode_leg_refs"]
        DRM["decode_risk_measure_refs"]
        DBBM["decode_basic_bt_measure_dict"]
        DBBT["decode_basic_bt_transactions"]
    end

    subgraph "risk_result_encoders.py [json_encoders/response_datatypes/]"
        DRRWD["decode_risk_result_with_data"]
        TTM["_type_to_datatype_map"]
    end

    subgraph "generic_datatype_encoders.py [json_encoders/response_datatypes/]"
        DI["decode_inst"]
        DDP["decode_daily_portfolio"]
    end

    RAW --> DLR --> DI
    RAW --> DRM
    RAW --> DBBM --> DRRWD --> TTM
    RAW --> DBBT --> DI
    RAW --> DDP --> DI
```

Sources: [gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py:1-101](), [gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/risk_result_encoders.py:39-67]()

### Specialized Converters

- **Dates**: Decoded using `dt.date.fromisoformat` for keys in result dictionaries. [gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py:71-73]()
- **Instruments**: `decode_inst` and `decode_inst_tuple` handle the transformation from raw dictionaries to `Instrument` objects. [gs_quant/api/gs/backtests_xasset/json_encoders/response_datatypes/generic_datatype_encoders.py:22-25]()
- **Currencies**: `decode_basic_bt_transactions` uses a `to_ccy` helper to resolve currency strings to `Currency` or `CurrencyName` enums. [gs_quant/api/gs/backtests_xasset/json_encoders/response_encoders.py:79-85]()
- **Frequencies**: `encode_frequency` and `decode_frequency` handle tenor strings (e.g., "1b", "1m"). [gs_quant/api/gs/backtests_xasset/request.py:40-41]()

---

# Page: Analytics and Reporting

# Analytics and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/data.py](gs_quant/api/gs/data.py)
- [gs_quant/data/dataset.py](gs_quant/data/dataset.py)
- [gs_quant/test/api/test_gs_data_tracing.py](gs_quant/test/api/test_gs_data_tracing.py)
- [gs_quant/test/data/test_dataset.py](gs_quant/test/data/test_dataset.py)
- [gs_quant/test/data/test_dataset_tracing.py](gs_quant/test/data/test_dataset_tracing.py)
- [gs_quant/test/timeseries/test_analysis.py](gs_quant/test/timeseries/test_analysis.py)
- [gs_quant/test/timeseries/test_datetime.py](gs_quant/test/timeseries/test_datetime.py)
- [gs_quant/test/timeseries/test_helper.py](gs_quant/test/timeseries/test_helper.py)
- [gs_quant/test/timeseries/test_measures.py](gs_quant/test/timeseries/test_measures.py)
- [gs_quant/test/timeseries/test_measures_rates.py](gs_quant/test/timeseries/test_measures_rates.py)
- [gs_quant/test/tracing/test_tracing.py](gs_quant/test/tracing/test_tracing.py)
- [gs_quant/timeseries/analysis.py](gs_quant/timeseries/analysis.py)
- [gs_quant/timeseries/datetime.py](gs_quant/timeseries/datetime.py)
- [gs_quant/timeseries/helper.py](gs_quant/timeseries/helper.py)
- [gs_quant/timeseries/measures.py](gs_quant/timeseries/measures.py)
- [gs_quant/timeseries/measures_rates.py](gs_quant/timeseries/measures_rates.py)
- [gs_quant/tracing/tracing.py](gs_quant/tracing/tracing.py)

</details>



The analytics layer in `gs-quant` provides a high-level functional interface for financial time series manipulation, market data measurement, and date management. It bridges raw data retrieved via `GsDataApi` with quantitative applications like backtesting and risk reporting.

## Overview and Architecture

The analytics system is organized into specialized modules for time series algebra, financial measures, and temporal utilities. It utilizes `pandas` as the underlying data structure, often extending it with metadata (e.g., `ExtendedSeries`) to track data provenance.

```mermaid
graph TB
    subgraph "Analytics Core"
        TSA["Time Series Analysis<br/>(gs_quant.timeseries)"]
        MDM["Market Data Measures<br/>(measures.py / measures_rates.py)"]
        CDM["Calendar & Date Management<br/>(datetime.py / gscalendar.py)"]
    end

    subgraph "Data & Context"
        DC["DataContext<br/>(data/core.py)"]
        DS["Dataset<br/>(data/dataset.py)"]
        GDA["GsDataApi<br/>(api/gs/data.py)"]
    end

    subgraph "Observability"
        TRC["Tracing & Utilities<br/>(tracing/tracing.py)"]
    end

    DS --> TSA
    GDA --> MDM
    DC --> TSA
    TSA --> MDM
    CDM --> TSA
    TSA --> TRC
```

**Sources:** [gs_quant/timeseries/measures.py:30-58](), [gs_quant/api/gs/data.py:52-179](), [gs_quant/tracing/tracing.py:1-40]()

## Time Series Analysis

The core time series library provides functions for aligning disparate datasets, interpolating missing values, and performing window-based analysis. It includes a `Window` class to handle both observation-based (integer) and time-based (string/DateOffset) rolling windows.

*   **Algebra & Alignment**: Functions like `align` and `union` synchronize series using various `Interpolate` methods (intersect, step, nan, zero, time). [gs_quant/timeseries/datetime.py:76-149]()
*   **Analysis**: Core operations such as `diff`, `lag`, `smooth_spikes`, and `smooth_outliers` for data cleaning and transformation. [gs_quant/timeseries/analysis.py:42-175]()
*   **Decorators**: The `plot_function` and `plot_measure` decorators allow these functions to be registered and utilized by the Marquee Plot Service. [gs_quant/timeseries/helper.py:35-58]()

For details, see [Time Series Analysis](#7.1).

**Sources:** [gs_quant/timeseries/datetime.py:152-156](), [gs_quant/timeseries/helper.py:139-175](), [gs_quant/timeseries/analysis.py:1-33]()

## Market Data Measures

Market data measures are specialized functions that query the GS Data Lake to return financial metrics. These functions often map a user-friendly name (e.g., `implied_volatility`) to a specific `QueryType` and `Dataset`.

```mermaid
graph LR
    subgraph "Measure Mapping"
        M_EQ["implied_volatility_eq()"] -- "QueryType" --> IV["IMPLIED_VOLATILITY"]
        M_FX["fwd_points()"] -- "QueryType" --> FP["FWD_POINTS"]
        M_RT["swap_rate()"] -- "QueryType" --> SR["SWAP_RATE"]
    end

    subgraph "Data Retrieval"
        IV --> GDA["GsDataApi.query_data()"]
        FP --> GDA
        SR --> GDA
    end

    subgraph "Return Types"
        GDA --> ES["ExtendedSeries<br/>(pd.Series + dataset_ids)"]
    end
```

**Sources:** [gs_quant/api/gs/data.py:52-179](), [gs_quant/timeseries/measures.py:86-101](), [gs_quant/timeseries/measures_rates.py:28-50]()

*   **Asset Classes**: Specific measures exist for Equities (implied vol, dividends), FX (forward points, spot carry), and Rates (swap rates, swaption premiums). [gs_quant/timeseries/measures_rates.py:145-200]()
*   **Portfolio Measures**: High-level analytics for portfolios, including `factor_exposure`, `pnl`, and `daily_risk`. [gs_quant/api/gs/data.py:133-139]()

For details, see [Market Data Measures](#7.2).

## Calendar and Date Management

This subsystem handles the complexities of financial calendars, business day conventions, and relative date logic.

*   **Relative Dates**: The `RelativeDate` and `RelativeDateSchedule` classes allow for date logic like "1m-1d" (one month minus one day). [gs_quant/timeseries/datetime.py:55-56]()
*   **Holiday Calendars**: Integration with `GsCalendar` provides access to global holiday data, used for business day adjustments (`bRule`). [gs_quant/timeseries/measures.py:40-41]()
*   **Day Counting**: Support for various day count fractions (e.g., ACT/360, 30/360) via `day_count_fraction`. [gs_quant/timeseries/datetime.py:36-37]()

For details, see [Calendar and Date Management](#7.3).

**Sources:** [gs_quant/timeseries/datetime.py:17-38](), [gs_quant/timeseries/measures.py:104-112]()

## Tracing and Utilities

Observability is integrated into the analytics layer via `OpenTelemetry`. This allows developers to trace the execution of complex calculations and monitor API latency.

*   **Tracer**: A context manager used to wrap analytical blocks. It captures spans, tags (like `dataset_id`), and logs events. [gs_quant/tracing/tracing.py:114-137]()
*   **Span Management**: `TracingSpan` and `SpanConsumer` facilitate the collection and export of trace data. [gs_quant/tracing/tracing.py:53-80]()
*   **Concurrency**: The `ThreadPoolManager` is used within measures to parallelize data requests across multiple assets. [gs_quant/timeseries/measures.py:33-33]()

For details, see [Tracing and Utilities](#7.4).

**Sources:** [gs_quant/tracing/tracing.py:138-216](), [gs_quant/data/dataset.py:36-36]()

---

# Page: Time Series Analysis

# Time Series Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/test/timeseries/test_algebra.py](gs_quant/test/timeseries/test_algebra.py)
- [gs_quant/test/timeseries/test_analysis.py](gs_quant/test/timeseries/test_analysis.py)
- [gs_quant/test/timeseries/test_datetime.py](gs_quant/test/timeseries/test_datetime.py)
- [gs_quant/test/timeseries/test_econometrics.py](gs_quant/test/timeseries/test_econometrics.py)
- [gs_quant/test/timeseries/test_event_study.py](gs_quant/test/timeseries/test_event_study.py)
- [gs_quant/test/timeseries/test_helper.py](gs_quant/test/timeseries/test_helper.py)
- [gs_quant/test/timeseries/test_measures_portfolios.py](gs_quant/test/timeseries/test_measures_portfolios.py)
- [gs_quant/test/timeseries/test_statistics.py](gs_quant/test/timeseries/test_statistics.py)
- [gs_quant/timeseries/__init__.py](gs_quant/timeseries/__init__.py)
- [gs_quant/timeseries/_event_study/__init__.py](gs_quant/timeseries/_event_study/__init__.py)
- [gs_quant/timeseries/_event_study/event_study_api.py](gs_quant/timeseries/_event_study/event_study_api.py)
- [gs_quant/timeseries/_event_study/event_study_asset_source.py](gs_quant/timeseries/_event_study/event_study_asset_source.py)
- [gs_quant/timeseries/_event_study/event_study_definitions.py](gs_quant/timeseries/_event_study/event_study_definitions.py)
- [gs_quant/timeseries/_event_study/event_study_frame.py](gs_quant/timeseries/_event_study/event_study_frame.py)
- [gs_quant/timeseries/_event_study/event_study_impact.py](gs_quant/timeseries/_event_study/event_study_impact.py)
- [gs_quant/timeseries/_event_study/event_study_labels.py](gs_quant/timeseries/_event_study/event_study_labels.py)
- [gs_quant/timeseries/_event_study/event_study_macro_source.py](gs_quant/timeseries/_event_study/event_study_macro_source.py)
- [gs_quant/timeseries/_event_study/event_study_objects.py](gs_quant/timeseries/_event_study/event_study_objects.py)
- [gs_quant/timeseries/algebra.py](gs_quant/timeseries/algebra.py)
- [gs_quant/timeseries/analysis.py](gs_quant/timeseries/analysis.py)
- [gs_quant/timeseries/datetime.py](gs_quant/timeseries/datetime.py)
- [gs_quant/timeseries/econometrics.py](gs_quant/timeseries/econometrics.py)
- [gs_quant/timeseries/helper.py](gs_quant/timeseries/helper.py)
- [gs_quant/timeseries/measures_portfolios.py](gs_quant/timeseries/measures_portfolios.py)
- [gs_quant/timeseries/statistics.py](gs_quant/timeseries/statistics.py)

</details>



Time Series Analysis in `gs-quant` provides comprehensive tools for econometric functions, statistical analysis, algebraic operations, and specialized financial measures. This module is designed to handle financial time series data with dedicated support for data alignment, interpolation, and complex windowed calculations.

## Overview

The Time Series Analysis module consists of several specialized components for quantitative finance analytics. The module handles financial time series data with dedicated support for econometric analysis, statistical operations, and data manipulation.

Time Series Analysis Module Architecture
```mermaid
flowchart TD
    subgraph "Core Analytics"
        Statistics["statistics.py\nStatistical Ops"]
        Econometrics["econometrics.py\nFinancial Analytics"]
        Algebra["algebra.py\nAlgebraic Ops"]
    end
    
    subgraph "Data Manipulation"
        Analysis["analysis.py\nTransformation"]
        DateTime["datetime.py\nAlignment & Interpolation"]
    end
    
    subgraph "Infrastructure"
        Helper["helper.py\nWindow & Decorators"]
    end

    Statistics --> |"uses"|Helper
    Econometrics --> |"uses"|Helper
    Algebra --> |"uses"|DateTime
    Analysis --> |"uses"|DateTime
    
    Helper --> |"provides"|Window["Window Class"]
    Helper --> |"provides"|Decorators["plot_function\nplot_measure"]
```

Sources: 
- [gs_quant/timeseries/statistics.py:1-49]()
- [gs_quant/timeseries/econometrics.py:1-48]()
- [gs_quant/timeseries/algebra.py:1-36]()
- [gs_quant/timeseries/datetime.py:1-43]()
- [gs_quant/timeseries/helper.py:1-36]()

## Core Infrastructure: Window and Interpolate

The `helper.py` module defines the foundational classes and enums used across all time series functions.

### Window Class
The `Window` class specifies the rolling window size and the ramp-up period for calculations [gs_quant/timeseries/helper.py:139-175]().
*   `w`: Window size (integer number of observations or string tenor like '1m').
*   `r`: Ramp-up value. Defaults to the window size if not provided.

### Interpolate Enum
The `Interpolate` enum defines how data points are handled when series are combined or aligned [gs_quant/timeseries/helper.py:133-133]():
*   `intersect`: Resultant series only has values on the intersection of dates.
*   `nan`: Resultant series has values on the union, with missing values as NaN.
*   `zero`: Resultant series has values on the union, with missing values as zero.
*   `step`: Forward-fill missing values using the last valid point.
*   `time`: Interpolate missing values linearly based on time intervals.

### Decorators
*   `@plot_function`: Registers a function to be available for plotting in the Marquee UI [gs_quant/timeseries/helper.py:227-245]().
*   `@plot_measure`: Used to register specific market data measures [gs_quant/timeseries/helper.py:321-344]().

Sources:
- [gs_quant/timeseries/helper.py:133-245]()
- [gs_quant/timeseries/helper.py:321-344]()

## Date and Time Operations

The `datetime.py` module handles series alignment and interpolation, ensuring that disparate data sources can be compared accurately.

### Series Alignment
The `align()` function aligns two series or a series and a scalar using a specified `Interpolate` method [gs_quant/timeseries/datetime.py:76-149]().

### Interpolation
The `interpolate()` function projects a series onto a new set of dates or another series' index [gs_quant/timeseries/datetime.py:152-205]().

### Series Combination
*   `append()`: Concatenates series sequentially [gs_quant/timeseries/datetime.py:528-554]().
*   `union()`: Merges multiple series into one, handling date collisions [gs_quant/timeseries/datetime.py:584-605]().
*   `bucketize()`: Aggregates data into specific periods (week, month, quarter, year) using functions like `mean`, `sum`, `max`, or `min` [gs_quant/timeseries/datetime.py:608-632]().

Sources:
- [gs_quant/timeseries/datetime.py:76-205]()
- [gs_quant/timeseries/datetime.py:528-632]()

## Statistical and Algebraic Operations

### Statistics
The `statistics.py` library provides basic arithmetic and statistical operations. Most functions support a `Window` parameter for rolling calculations.
*   **Basic**: `min_()`, `max_()`, `mean()`, `median()`, `sum_()`, `product()` [gs_quant/timeseries/statistics.py:87-340]().
*   **Dispersion**: `std()` (standard deviation), `var()` (variance) [gs_quant/timeseries/statistics.py:393-455]().
*   **Analysis**: `zscores()`, `percentiles()`, `winsorize()` [gs_quant/timeseries/statistics.py:487-673]().

### Algebra
The `algebra.py` module provides element-wise operations that automatically handle series alignment.
*   **Arithmetic**: `add()`, `subtract()`, `multiply()`, `divide()` [gs_quant/timeseries/algebra.py:49-217](). These functions default to `Interpolate.STEP` to ensure continuous data flow.
*   **Functions**: `exp()`, `log()`, `sqrt()`, `abs_()` [gs_quant/timeseries/algebra.py:220-300]().
*   **Filtering**: `filter_()` allows filtering a series based on a `FilterOperator` (e.g., `GREATER`, `LESS`) and a boundary value [gs_quant/timeseries/algebra.py:343-376]().

Sources:
- [gs_quant/timeseries/statistics.py:87-673]()
- [gs_quant/timeseries/algebra.py:39-376]()

## Analysis and Econometrics

### Analysis Functions
The `analysis.py` module contains functions for analyzing and cleaning series.
*   **Smoothing**: `smooth_spikes()` replaces values exceeding a threshold with the average of neighbors [gs_quant/timeseries/analysis.py:42-97](). `smooth_outliers()` handles prolonged anomalous regimes using rolling medians [gs_quant/timeseries/analysis.py:101-175]().
*   **Shifting**: `lag()` shifts a series by a number of observations or a time duration. It supports `LagMode.TRUNCATE` or `LagMode.EXTEND` [gs_quant/timeseries/analysis.py:237-292]().
*   **Comparison**: `diff()` calculates the difference between observations [gs_quant/timeseries/analysis.py:202-234](). `compare()` performs element-wise comparison between two series [gs_quant/timeseries/analysis.py:178-199]().

### Econometric Functions
The `econometrics.py` module focuses on finance-oriented operations.
*   **Returns**: `returns()` calculates simple, logarithmic, or absolute returns [gs_quant/timeseries/econometrics.py:232-284]().
*   **Risk**: `volatility()` computes annualized realized volatility [gs_quant/timeseries/econometrics.py:518-579]().
*   **Performance**: `sharpe_ratio()` calculates the Sharpe ratio using a risk-free rate for specific currencies [gs_quant/timeseries/econometrics.py:582-672]().
*   **Excess Returns**: `excess_returns()` computes returns above a benchmark or risk-free rate [gs_quant/timeseries/econometrics.py:80-108]().

Sources:
- [gs_quant/timeseries/analysis.py:42-292]()
- [gs_quant/timeseries/econometrics.py:80-672]()

## Data Flow: Natural Language to Code Entity

This diagram maps common financial analysis requests to the specific code entities in `gs-quant`.

NL to Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL1["'Calculate daily returns'"]
        NL2["'Find 20-day rolling average'"]
        NL3["'Compare Asset A and B dates'"]
        NL4["'Remove bad data spikes'"]
    end

    subgraph "Code Entity Space"
        CE1["econometrics.returns()"]
        CE2["statistics.mean(x, Window(20))"]
        CE3["datetime.align(x, y, Interpolate.INTERSECT)"]
        CE4["analysis.smooth_spikes(x, threshold)"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4
```

Sources:
- [gs_quant/timeseries/econometrics.py:232-284]()
- [gs_quant/timeseries/statistics.py:248-305]()
- [gs_quant/timeseries/datetime.py:76-149]()
- [gs_quant/timeseries/analysis.py:42-97]()

## Technical Indicators

The `technicals.py` module provides standard market indicators used in technical analysis.

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `moving_average` | Simple Moving Average (SMA) | Uses `statistics.mean` [gs_quant/timeseries/technicals.py:53-91]() |
| `exponential_moving_average` | EMA | Uses a decay factor `beta` [gs_quant/timeseries/technicals.py:150-198]() |
| `bollinger_bands` | Volatility bands | Uses `moving_average` and `std` [gs_quant/timeseries/technicals.py:200-251]() |
| `relative_strength_index` | RSI | Measures speed and change of price [gs_quant/timeseries/technicals.py:254-291]() |
| `macd` | MACD | Difference between two EMAs [gs_quant/timeseries/technicals.py:294-412]() |

Sources:
- [gs_quant/timeseries/technicals.py:53-412]()

---

# Page: Market Data Measures

# Market Data Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/backtests_xasset/apis.py](gs_quant/api/gs/backtests_xasset/apis.py)
- [gs_quant/api/gs/data.py](gs_quant/api/gs/data.py)
- [gs_quant/api/gs/groups.py](gs_quant/api/gs/groups.py)
- [gs_quant/api/gs/users.py](gs_quant/api/gs/users.py)
- [gs_quant/context_base.py](gs_quant/context_base.py)
- [gs_quant/datetime/time.py](gs_quant/datetime/time.py)
- [gs_quant/documentation/09_security_master/Security Master SDK.ipynb](gs_quant/documentation/09_security_master/Security Master SDK.ipynb)
- [gs_quant/documentation/09_security_master/Security Master.ipynb](gs_quant/documentation/09_security_master/Security Master.ipynb)
- [gs_quant/markets/securities.py](gs_quant/markets/securities.py)
- [gs_quant/target/measures.py](gs_quant/target/measures.py)
- [gs_quant/test/datetime_/test_time.py](gs_quant/test/datetime_/test_time.py)
- [gs_quant/test/markets/test_securities.py](gs_quant/test/markets/test_securities.py)
- [gs_quant/test/test_context_base.py](gs_quant/test/test_context_base.py)
- [gs_quant/test/timeseries/test_measures.py](gs_quant/test/timeseries/test_measures.py)
- [gs_quant/test/timeseries/test_measures_factset.py](gs_quant/test/timeseries/test_measures_factset.py)
- [gs_quant/test/timeseries/test_measures_fx_vol.py](gs_quant/test/timeseries/test_measures_fx_vol.py)
- [gs_quant/test/timeseries/test_measures_rates.py](gs_quant/test/timeseries/test_measures_rates.py)
- [gs_quant/test/timeseries/test_measures_reports.py](gs_quant/test/timeseries/test_measures_reports.py)
- [gs_quant/test/timeseries/test_measures_tba.py](gs_quant/test/timeseries/test_measures_tba.py)
- [gs_quant/test/timeseries/test_technicals.py](gs_quant/test/timeseries/test_technicals.py)
- [gs_quant/timeseries/measures.py](gs_quant/timeseries/measures.py)
- [gs_quant/timeseries/measures_factset.py](gs_quant/timeseries/measures_factset.py)
- [gs_quant/timeseries/measures_fx_vol.py](gs_quant/timeseries/measures_fx_vol.py)
- [gs_quant/timeseries/measures_rates.py](gs_quant/timeseries/measures_rates.py)
- [gs_quant/timeseries/measures_reports.py](gs_quant/timeseries/measures_reports.py)
- [gs_quant/timeseries/measures_tba.py](gs_quant/timeseries/measures_tba.py)
- [gs_quant/timeseries/technicals.py](gs_quant/timeseries/technicals.py)

</details>



## Purpose and Scope

This page documents the timeseries measure functions in `gs_quant/timeseries/` that retrieve market data from the Marquee platform and expose financial analytics as `pd.Series` results. Coverage includes equity/FX/commodity implied volatility, interest rate swap and swaption measures, FX forward and carry measures, credit/CDS spreads, portfolio factor-risk report analytics, FactSet estimates and fundamentals, and technical indicators.

For the core time series algebra utilities (`align`, `interpolate`, `lag`, `Window`, etc.), see [Time Series Analysis](#7.1). For calendar and date utilities used to resolve pricing dates, see [Calendar and Date Management](#7.3). For the raw data API (`GsDataApi`) and `Dataset` layer these functions call through, see [Data Access and APIs](#3.2).

---

## Module Organization

The measures system is spread across specialised modules by financial domain:

**Module map: timeseries measure files, domains, and dependencies**

```mermaid
graph TD
    subgraph "gs_quant/timeseries/"
        M["measures.py\nequity IV, skew, FX, commodity,\ncredit/CDS, ESG, fundamentals"]
        MR["measures_rates.py\nswap rate, swaption vol,\nOIS, inflation, curve measures"]
        MFX["measures_fx_vol.py\nFX vol surface, fwd points,\nspot carry, vol swap"]
        MREP["measures_reports.py\nfactor exposure, factor PnL,\ndaily/annual risk, performance"]
        MPRT["measures_portfolios.py\nAUM, portfolio-level wrappers\ndelegating to measures_reports"]
        MFS["measures_factset.py\nestimates, fundamentals, ratings"]
        MTBA["measures_tba.py\nMortgage TBA price swaps\nand spreads"]
        TECH["technicals.py\nmoving avg, RSI, MACD,\nBollinger bands"]
    end

    GDA["GsDataApi\nbuild_market_data_query\nget_market_data\nget_mxapi_curve_measure\nget_mxapi_backtest_data"]
    DS["Dataset\n(higher-level data access)"]
    QT["QueryType\n(field selector enum)"]

    M -->|"_market_data_timed"| GDA
    MR --> GDA
    MFX --> GDA
    MREP --> GDA
    MTBA --> DS
    MPRT -->|"resolves report, delegates"| MREP
    MFS --> DS

    GDA --> QT
    TECH -.->|"pure computation\nno API calls"| TECH
```

Sources: [gs_quant/timeseries/measures.py:13-58](), [gs_quant/timeseries/measures_rates.py:27-50](), [gs_quant/timeseries/measures_fx_vol.py:25-45](), [gs_quant/timeseries/measures_reports.py:29-50](), [gs_quant/timeseries/measures_factset.py:24-32](), [gs_quant/timeseries/measures_tba.py:23-32](), [gs_quant/timeseries/technicals.py:1-20]()

---

## Core Patterns

### The `@plot_measure` and `@plot_measure_entity` Decorators

Every public measure function is decorated with either `@plot_measure` or `@plot_measure_entity` (from `gs_quant/timeseries/helper.py`). These decorators:

1. Restrict which `AssetClass` / `AssetType` (or `EntityType`) the function applies to.
2. Declare which `QueryType` values are required, enabling the Marquee Plot Service to check data availability.
3. Optionally specify a `MeasureDependency` with an `id_provider` function that resolves a transformed asset ID before querying.
4. Optionally override the exposed name in the Plot Service via `display_name`.

| Decorator | Applies to | First argument type | Used in |
|---|---|---|---|
| `@plot_measure` | Asset (equity, FX, rates, credit, etc.) | `Tuple[AssetClass, ...]` | `measures.py`, `measures_rates.py`, `measures_fx_vol.py`, `measures_factset.py`, `measures_tba.py` |
| `@plot_measure_entity` | Report, Portfolio, Index | `EntityType` | `measures_reports.py` |

Sources: [gs_quant/timeseries/measures.py:57-58](), [gs_quant/timeseries/measures_reports.py:57-58](), [gs_quant/timeseries/measures_tba.py:154-158]()

### `QueryType` Enum

`QueryType` is defined in `gs_quant/api/gs/data.py`. It maps a logical measure name to the column name or field in the underlying dataset. `_extract_series_from_df()` uses `QueryType.value` to select the correct column from the returned `DataFrame`.

Selected entries:

| `QueryType` member | `.value` | Domain |
|---|---|---|
| `IMPLIED_VOLATILITY` | `"Implied Volatility"` | Equity/FX/Commodity IV |
| `SWAP_RATE` | `"Swap Rate"` | Rates |
| `SWAPTION_VOL` | `"Swaption Vol"` | Rates |
| `BASIS_SWAP_RATE` | `"Basis Swap Rate"` | Rates |
| `INFLATION_SWAP_RATE` | `"Inflation Swap Rate"` | Rates |
| `FWD_POINTS` | `"Fwd Points"` | FX |
| `FACTOR_EXPOSURE` | `"Factor Exposure"` | Portfolio risk |
| `FACTOR_PNL` | `"Factor Pnl"` | Portfolio risk |
| `DAILY_RISK` | `"Daily Risk"` | Portfolio risk |
| `SHARPE_RATIO` | `"Sharpe Ratio"` | Performance analytics |

Sources: [gs_quant/api/gs/data.py:52-191]()

### `ExtendedSeries` and `MeasureDependency`

`ExtendedSeries` (in `measures.py`) subclasses `pd.Series` to carry a `dataset_ids` attribute tracking which Marquee dataset IDs contributed to the result. All measure functions return `ExtendedSeries` via `_extract_series_from_df()`.

`MeasureDependency` is a `namedtuple("MeasureDependency", ["id_provider", "query_type"])`. When passed to `@plot_measure`, it instructs the Plot Service to call `id_provider(asset)` to resolve an alternate asset ID before fetching data.

Sources: [gs_quant/timeseries/measures.py:83-101]()

---

## Asset Resolution Helpers

Several functions in `measures.py` translate an input `Asset` (or Marquee ID) to the correct asset ID for the target dataset. They are also used as `id_provider` values in `MeasureDependency`.

| Helper function | Conversion |
|---|---|
| `cross_stored_direction_for_fx_vol` | Returns canonical FX cross direction for vol queries (e.g. USDEUR → EURUSD Marquee ID) |
| `currency_to_default_benchmark_rate` | Currency → benchmark rate asset (e.g. USD → USD-LIBOR-BBA) |
| `currency_to_default_swap_rate_asset` | Currency → swap rate asset (e.g. USD → USD-3m) |
| `currency_to_default_ois_asset` | Currency → OIS rate asset (e.g. EUR → EUR OIS) |
| `currency_to_inflation_benchmark_rate` | Currency → inflation benchmark (e.g. GBP → CPI-UKRPI) |
| `cross_to_basis` | FX cross → cross-currency basis asset |

All resolutions ultimately call `GsAssetApi.map_identifiers` to convert identifiers to Marquee asset IDs.

Sources: [gs_quant/timeseries/measures.py:312-341](), [gs_quant/timeseries/measures.py:356-478]()

---

## Equity and Cross-Asset Volatility Measures

Located in `gs_quant/timeseries/measures.py`. These functions use `@plot_measure` with `AssetClass.Equity`, `AssetClass.FX`, or `AssetClass.Commod`.

### Key Functions

| Function | Asset classes | Key parameters | `QueryType` |
|---|---|---|---|
| `implied_volatility` | Equity, FX, Commod | `tenor`, `strike_reference` (`VolSmileReference`), `relative_strike` | `IMPLIED_VOLATILITY` |
| `skew` | Equity, FX, Commod | `tenor`, `strike_reference` (`SkewReference`), `distance`, `normalization_mode` | `IMPLIED_VOLATILITY` |
| `cds_implied_volatility` | Credit (Index) | `expiry`, `tenor`, `strike_reference` (`CdsVolReference`), `relative_strike` | `IMPLIED_VOLATILITY_BY_DELTA_STRIKE` |
| `cds_spread` | Credit (Default_Swap) | `spread` (100, 250, or 500 bps) | `CDS_SPREAD_100/250/500` |

Sources: [gs_quant/timeseries/measures.py:153-176](), [gs_quant/timeseries/measures.py:548-854]()

---

## FX Measures

FX measures span two files. Cross-direction helpers and basic FX spot/forward logic are in `measures.py`; the FX options vol surface is in `measures_fx_vol.py`.

### Key Functions (`measures_fx_vol.py`)

| Function | Description | Key parameters |
|---|---|---|
| `implied_volatility_fxvol` | FX implied vol from FX vol surface dataset | `tenor`, `strike_reference` (`VolReference`), `relative_strike` |
| `fwd_points` | FX forward points | `settlement_date`, `location` |
| `spot_carry` | FX carry from interest rate differential | `interest_rate_reference`, `carry_type` (`FXSpotCarry`) |
| `vol_swap_strike` | Vol swap fair strike for FX | `tenor`, `location` |

Sources: [gs_quant/timeseries/measures_fx_vol.py:48-170]()

---

## Rates Measures

Located in `gs_quant/timeseries/measures_rates.py`.

### `TdapiRatesDefaultsProvider` and `SWAPTION_DEFAULTS`

`TdapiRatesDefaultsProvider` wraps the `SWAPTION_DEFAULTS` dictionary, which provides per-currency default swaption parameters like `benchmarkType` (e.g. `SOFR`, `LIBOR`) and `floatingRateOption`.

Key methods:
- `is_supported(currency)` – checks if a currency is covered [gs_quant/timeseries/measures_rates.py:156-158]()
- `get_swaption_parameter(currency, field, value)` – retrieves a parameter with override support [gs_quant/timeseries/measures_rates.py:162-174]()

### Key Functions

| Function | `QueryType` | Description |
|---|---|---|
| `swap_rate` | `SWAP_RATE` | Vanilla fixed-for-floating swap rate |
| `basis_swap_rate` | `BASIS_SWAP_RATE` | Basis swap spread |
| `ois_rate` | `SWAP_RATE` | OIS swap rate |
| `swaption_vol` | `SWAPTION_VOL` | Swaption implied volatility |
| `cap_floor_vol` | `CAP_FLOOR_VOL` | Cap/floor implied vol |
| `xccy_swap_spread` | `XCCY_SWAP_SPREAD` | Cross-currency swap spread |

Sources: [gs_quant/timeseries/measures_rates.py:145-174](), [gs_quant/timeseries/measures_rates.py:212-244]()

---

## Portfolio and Report Measures

Portfolio and report analytics are in `measures_reports.py`. These functions are bound to `EntityType.REPORT` via `@plot_measure_entity`.

### Report Measure Functions (`measures_reports.py`)

| Function | `QueryType` | Description |
|---|---|---|
| `factor_exposure` | `FACTOR_EXPOSURE` | Factor exposure (Notional or Percent) |
| `factor_pnl` | `FACTOR_PNL` | Factor P&L |
| `daily_risk` | `DAILY_RISK` | 1-day risk (Factor / Specific / Total) |
| `annual_risk` | `ANNUAL_RISK` | Annualised risk |
| `normalized_performance` | `PNL` | AUM-normalized performance |
| `sharpe_ratio` | `SHARPE_RATIO` | Sharpe ratio |

Sources: [gs_quant/timeseries/measures_reports.py:57-165]()

---

## FactSet Data Measures

Located in `gs_quant/timeseries/measures_factset.py`. These functions retrieve FactSet-sourced data via the `Dataset` API.

### Key Functions

| Function | Description | Key parameters |
|---|---|---|
| `estimates` | Consensus sell-side estimates | `asset`, `metric` (`EstimateItem`), `period`, `period_direction` |
| `fundamentals` | Reported financial statement data | `asset`, `period`, `period_direction`, `metric` |
| `ratings` | Analyst buy/sell/hold ratings | `asset`, `metric` |

Sources: [gs_quant/timeseries/measures_factset.py:34-129]()

---

## Mortgage TBA Measures

Located in `gs_quant/timeseries/measures_tba.py`. This module provides specialized measures for Mortgage To-Be-Announced (TBA) securities.

### Key Functions

| Function | Description | Implementation |
|---|---|---|
| `cpn_swap` | Price difference between two adjacent coupon TBAs | Fetches `price3pmClose` for `<asset> <coupon>` and `<asset> <coupon - 0.5>` from `TBA_EOD_LEVELS` dataset and returns the difference. |

Sources: [gs_quant/timeseries/measures_tba.py:154-209]()

---

## Technical Indicators

Located in `gs_quant/timeseries/technicals.py`. All functions are pure computations on `pd.Series` inputs and make no API calls.

| Function | Description | Key parameters |
|---|---|---|
| `moving_average` | Simple moving average | `w`: window (default 22) |
| `exponential_moving_average` | EMA with smoothing factor | `alpha` (default 0.9) |
| `relative_strength_index` | RSI | `w`: look-back period (default 14) |
| `macd` | MACD and signal line | `fast_period`, `slow_period`, `signal_period` |
| `bollinger_bands` | Upper/lower Bollinger bands | `w`: window, `k`: std dev multiplier |

Sources: [gs_quant/timeseries/technicals.py:23-170]()

---

## System Mapping

The following diagram maps major measure functions to their decorators and the underlying API surface they call.

**Measure functions, decorators, and API calls**

```mermaid
graph LR
    subgraph "measures.py"
        skew_fn["skew()"]
        iv_fn["implied_volatility()"]
        cds_fn["cds_spread()"]
    end

    subgraph "measures_rates.py"
        sr_fn["swap_rate()"]
        sv_fn["swaption_vol()"]
    end

    subgraph "measures_reports.py"
        fe_fn["factor_exposure()"]
        dr_fn["daily_risk()"]
    end

    subgraph "measures_factset.py"
        est_fn["estimates()"]
    end

    PM["@plot_measure\n(AssetClass, AssetType,\nQueryType / MeasureDependency)"]
    PME["@plot_measure_entity\n(EntityType, QueryType)"]

    BMCQ["GsDataApi\n.build_market_data_query()"]
    GMT["_market_data_timed()\n→ GsDataApi.get_market_data()"]
    DST["Dataset\n.get_data()"]

    skew_fn --> PM
    iv_fn --> PM
    cds_fn --> PM
    sr_fn --> PM
    sv_fn --> PM
    est_fn --> PM

    fe_fn --> PME
    dr_fn --> PME

    PM --> BMCQ
    BMCQ --> GMT

    est_fn -->|"also uses"| DST
```

Sources: [gs_quant/timeseries/measures.py:548-560](), [gs_quant/timeseries/measures_reports.py:57-165](), [gs_quant/api/gs/data.py:52-191]()

---

# Page: Calendar and Date Management

# Calendar and Date Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/datetime/date.py](gs_quant/datetime/date.py)
- [gs_quant/datetime/gscalendar.py](gs_quant/datetime/gscalendar.py)
- [gs_quant/datetime/point.py](gs_quant/datetime/point.py)
- [gs_quant/datetime/relative_date.py](gs_quant/datetime/relative_date.py)
- [gs_quant/datetime/rules.py](gs_quant/datetime/rules.py)
- [gs_quant/test/backtest/test_backtest_flow_vol.py](gs_quant/test/backtest/test_backtest_flow_vol.py)
- [gs_quant/test/datetime_/test_relative_date.py](gs_quant/test/datetime_/test_relative_date.py)
- [gs_quant/test/utils/test_utils.py](gs_quant/test/utils/test_utils.py)

</details>



This page documents the calendar and date management subsystems in `gs-quant`. It covers `RelativeDate`, `RelativeDateSchedule`, the `RDateRule` rule class hierarchy, business day adjustment logic, `GsCalendar` integration, and datetime utility functions used by the time series layer.

---

## Overview

The date management system provides tools for relative date arithmetic, holiday calendar lookup, and day count conventions. It bridges high-level rule strings (e.g., `"-1b"`, `"1y-1d"`) to concrete calendar operations.

**Component relationship diagram**

```mermaid
graph TD
    User["User code"]

    subgraph datetime_pkg["gs_quant/datetime/"]
        RelativeDate["RelativeDate\n(relative_date.py)"]
        RelativeDateSchedule["RelativeDateSchedule\n(relative_date.py)"]
        RDateRule["RDateRule ABC\n(rules.py)"]
        ConcreteRules["bRule / dRule / mRule / wRule\nyRule / kRule / ...\n(rules.py)"]
        GsCalendar["GsCalendar\n(gscalendar.py)"]
        PointSort["point_sort_order\n(point.py)"]
        DateUtils["is_business_day\nbusiness_day_offset\n(date.py)"]
    end

    PricingContext["PricingContext\n(markets/)"]
    GsDataApi["GsDataApi\n(data.py)"]

    User --> RelativeDate
    User --> RelativeDateSchedule
    User --> DateUtils
    RelativeDate --> PricingContext
    RelativeDate --> RDateRule
    RelativeDateSchedule --> RelativeDate
    RDateRule --> ConcreteRules
    ConcreteRules --> GsCalendar
    GsCalendar --> GsDataApi
```

Sources: [gs_quant/datetime/relative_date.py:34-274](), [gs_quant/datetime/rules.py:35-285](), [gs_quant/datetime/gscalendar.py:49-129]()

---

## RelativeDate

`RelativeDate` is the primary entry point for relative date arithmetic. It stores a rule string and a base date, then resolves the concrete date via `apply_rule()`.

**Location:** [gs_quant/datetime/relative_date.py:34-194]()

### Constructor and Base Date Resolution

```python
RelativeDate(rule: str, base_date: Optional[dt.date] = None)
```

Base date resolution priority [gs_quant/datetime/relative_date.py:63-73]():
1. Explicit `base_date` argument.
2. `PricingContext.current.pricing_date` (if a pricing context is active).
3. `dt.date.today()`.

### `apply_rule()`

```python
apply_rule(
    currencies: List[Union[Currency, str]] = None,
    exchanges: List[Union[ExchangeCode, str]] = None,
    holiday_calendar: List[dt.date] = None,
    week_mask: str = '1111100',
    **kwargs
) -> dt.date
```

The method parses the rule string into sub-rules and applies them sequentially [gs_quant/datetime/relative_date.py:98-109](). `week_mask` follows NumPy's convention (default `'1111100'` for Sat/Sun weekends) [gs_quant/datetime/gscalendar.py:52]().

---

## RelativeDateSchedule

`RelativeDateSchedule` wraps `RelativeDate` to produce a list of dates from a base date up to an `end_date` [gs_quant/datetime/relative_date.py:197-274](). It is used for generating coupon schedules or backtest observation dates.

---

## Rule Parsing and Dispatch

The rule string parser `_get_rules()` splits compound rules at alpha/digit boundaries [gs_quant/datetime/relative_date.py:111-133]().

**Rule parsing and dispatch diagram**

```mermaid
flowchart LR
    RuleStr["rule string\ne.g. '1y-1d'"]
    GetRules["_get_rules()\nsplit logic"]
    SubRules["sub-rule list\n['1y', '-1d']"]
    HandleRule["__handle_rule()\nparse sign/number"]
    Lookup["getattr(rules, f'{rule_str}Rule')"]
    RuleInstance["RDateRule.handle()\nConcrete Rule Logic"]
    Result["final dt.date"]

    RuleStr --> GetRules --> SubRules --> HandleRule --> Lookup --> RuleInstance --> Result
```

Sources: [gs_quant/datetime/relative_date.py:111-188](), [gs_quant/datetime/rules.py:35-65]()

---

## RDateRule Hierarchy

All rule implementations extend `RDateRule` (abstract base class) [gs_quant/datetime/rules.py:35-54]().

**RDateRule class diagram**

```mermaid
classDiagram
    class RDateRule {
        +result: dt.date
        +number: int
        +week_mask: str
        +handle() dt.date
        +_get_holidays() List[dt.date]
        +_apply_business_days_logic() dt.date
    }
    class bRule { "Business days offset" }
    class dRule { "Calendar days offset" }
    class mRule { "Months offset" }
    class wRule { "Weeks offset" }
    class yRule { "Years offset" }
    class eRule { "End of month" }
    class JRule { "First of month" }
    class ARule { "First of year" }

    RDateRule <|-- bRule
    RDateRule <|-- dRule
    RDateRule <|-- mRule
    RDateRule <|-- wRule
    RDateRule <|-- yRule
    RDateRule <|-- eRule
    RDateRule <|-- JRule
    RDateRule <|-- ARule
```

### Quick Reference Table

| Rule code | Class | Behavior | Business day adjusted? |
|-----------|-------|----------|----------------------|
| `b` | `bRule` | N business days [gs_quant/datetime/rules.py:126]() | Yes |
| `d` | `dRule` | N calendar days [gs_quant/datetime/rules.py:133]() | No |
| `m` | `mRule` | N months [gs_quant/datetime/rules.py:185]() | Yes |
| `w` | `wRule` | N weeks [gs_quant/datetime/rules.py:228]() | Yes |
| `y` | `yRule` | N years [gs_quant/datetime/rules.py:277]() | Yes |
| `e` | `eRule` | End of current month [gs_quant/datetime/rules.py:138]() | No |
| `J` | `JRule` | First day of current month [gs_quant/datetime/rules.py:171]() | No |
| `A` | `ARule` | First day of year [gs_quant/datetime/rules.py:120]() | No |

Sources: [gs_quant/datetime/rules.py:120-285]()

---

## Holiday Calendar Integration (GsCalendar)

`GsCalendar` manages holiday data fetched from the GS Data API.

**Location:** [gs_quant/datetime/gscalendar.py:49-129]()

- **Caching:** Uses `TTLCache` for both calendar data (600s) and dataset coverage (3600s) [gs_quant/datetime/gscalendar.py:33-34]().
- **Dataset Integration:** Fetches holidays from `Dataset.GS.HOLIDAY` (for exchanges) and `Dataset.GS.HOLIDAY_CURRENCY` (for currencies) [gs_quant/datetime/gscalendar.py:116-117]().
- **Numpy Integration:** `business_day_calendar()` converts fetched holidays into a `np.busdaycalendar` object for high-performance arithmetic [gs_quant/datetime/gscalendar.py:121-128]().

---

## Date and Point Utilities

### Business Day Functions

Located in `gs_quant/datetime/date.py`, these functions wrap NumPy's business day logic:

- `is_business_day`: Checks if dates are business days [gs_quant/datetime/date.py:83-102]().
- `business_day_offset`: Applies offsets and rolls to the nearest business day [gs_quant/datetime/date.py:105-129]().
- `business_day_count`: Counts business days between two dates [gs_quant/datetime/date.py:151-174]().

### Point Sorting and Tenors

`gs_quant/datetime/point.py` provides utilities for sorting market data points (e.g., `"1y"`, `"Dec20"`, `"O/N"`).

- **`relative_date_add`**: Converts a date rule string into a float representing the number of days [gs_quant/datetime/point.py:98-121]().
- **`point_sort_order`**: Calculates a numeric value to sort market coordinates (e.g., `"O/N"` < `"1m"` < `"1y"`) [gs_quant/datetime/point.py:125-214]().

Sources: [gs_quant/datetime/date.py:83-174](), [gs_quant/datetime/point.py:98-214]()

---

# Page: Tracing and Utilities

# Tracing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/api/gs/groups.py](gs_quant/api/gs/groups.py)
- [gs_quant/api/gs/users.py](gs_quant/api/gs/users.py)
- [gs_quant/api/utils.py](gs_quant/api/utils.py)
- [gs_quant/context_base.py](gs_quant/context_base.py)
- [gs_quant/data/dataset.py](gs_quant/data/dataset.py)
- [gs_quant/test/api/test_gs_data_tracing.py](gs_quant/test/api/test_gs_data_tracing.py)
- [gs_quant/test/data/test_dataset.py](gs_quant/test/data/test_dataset.py)
- [gs_quant/test/data/test_dataset_tracing.py](gs_quant/test/data/test_dataset_tracing.py)
- [gs_quant/test/test_context_base.py](gs_quant/test/test_context_base.py)
- [gs_quant/test/timeseries/test_measures_tba.py](gs_quant/test/timeseries/test_measures_tba.py)
- [gs_quant/test/tracing/__init__.py](gs_quant/test/tracing/__init__.py)
- [gs_quant/test/tracing/test_tracing.py](gs_quant/test/tracing/test_tracing.py)
- [gs_quant/timeseries/measures_tba.py](gs_quant/timeseries/measures_tba.py)
- [gs_quant/tracing/tracing.py](gs_quant/tracing/tracing.py)

</details>



This page documents the observability and utility infrastructure in `gs-quant`: the OpenTelemetry-based tracing subsystem (`gs_quant/tracing/tracing.py`), the `ThreadPoolManager` for concurrent task execution (`gs_quant/api/utils.py`), and the `GsUsersApi` client for user lookups (`gs_quant/api/gs/users.py`).

This page covers internal infrastructure components. For the GsSession HTTP layer that the tracer instruments, see [Session Management](#3.1). For API clients that use these utilities in practice, see [Data Access and APIs](#3.2).

---

## Tracing Subsystem

The tracing subsystem wraps the [OpenTelemetry](https://opentelemetry.io/) Python SDK with a simpler interface designed for use in quantitative workflows and Jupyter notebooks. It records hierarchical timing spans for operations, annotates spans with tags and events, and provides text and chart-based visualization.

The system sits in the infrastructure layer: `GsSession` and risk calculation code use `Tracer` to instrument their HTTP calls and computations; the results can be inspected interactively after execution.

**Class hierarchy and OpenTelemetry mapping:**

```mermaid
graph TD
    subgraph "OpenTelemetry SDK"
        OtelTracer["opentelemetry.trace.Tracer"]
        OtelSpan["opentelemetry.sdk.trace.Span"]
        OtelEvent["opentelemetry.sdk.trace.Event"]
        SpanExporter["opentelemetry.sdk.trace.export.SpanExporter"]
        TracerProvider["opentelemetry.sdk.trace.TracerProvider"]
        SynchronousMultiSpanProcessor["SynchronousMultiSpanProcessor"]
    end

    subgraph "gs_quant/tracing/tracing.py"
        TracerFactory["TracerFactory\nmanages TracerProvider setup"]
        Tracer["Tracer\nContextDecorator\nmain user entry point"]
        SpanConsumer["SpanConsumer\nextends SpanExporter\nsingleton span collector"]
        TracingSpan["TracingSpan\nwraps Span"]
        NonRecordingTracingSpan["NonRecordingTracingSpan\nextends TracingSpan"]
        TransportableSpan["TransportableSpan\nextends TracingSpan\npicklable snapshot"]
        TracingScope["TracingScope\ncontext manager for span lifetime"]
        TracingEvent["TracingEvent\nwraps Event"]
        TransportableTracingEvent["TransportableTracingEvent\nextends TracingEvent"]
        TracingContext["TracingContext\nwraps SpanContext"]
        Tags["Tags\nEnum of HTTP tag keys"]
    end

    SpanExporter -->|"base class"| SpanConsumer
    OtelSpan -->|"wrapped by"| TracingSpan
    OtelEvent -->|"wrapped by"| TracingEvent
    TracerFactory -->|"creates"| TracerProvider
    TracerFactory -->|"adds"| SynchronousMultiSpanProcessor
    SynchronousMultiSpanProcessor -->|"routes to"| SpanConsumer
    TracerFactory -->|"produces"| OtelTracer
    Tracer -->|"uses"| TracerFactory
    Tracer -->|"creates"| TracingScope
    TracingScope -->|"holds"| TracingSpan
    TracingSpan -->|"subclassed by"| NonRecordingTracingSpan
    TracingSpan -->|"subclassed by"| TransportableSpan
    TracingEvent -->|"subclassed by"| TransportableTracingEvent
```

Sources: [gs_quant/tracing/tracing.py:46-135](), [gs_quant/tracing/tracing.py:397-421]()

---

### TracerFactory

`TracerFactory` is responsible for constructing the OpenTelemetry `TracerProvider` and the underlying `OtelTracer` instance. It is a lazy singleton: the provider is only initialized on first call to `get()`.

[gs_quant/tracing/tracing.py:397-421]()

| Method | Description |
|---|---|
| `get()` | Returns (or creates) the singleton `OtelTracer` instance. Builds a `SynchronousMultiSpanProcessor` that routes completed spans to `SpanConsumer` and any pre-registered extra processors. [gs_quant/tracing/tracing.py:403-417]() |
| `preregister_span_processor(processor)` | Registers additional `SpanProcessor` instances before the tracer is first created. [gs_quant/tracing/tracing.py:419-421]() |

`Tracer.__factory` holds the `TracerFactory` instance. Calling `Tracer.set_factory(factory)` replaces it, which is used in testing or when integrating with custom exporters. [gs_quant/tracing/tracing.py:438-440]()

---

### SpanConsumer

`SpanConsumer` is a `SpanExporter` that stores completed spans in-memory. It is a singleton accessed via `SpanConsumer.get_instance()`.

[gs_quant/tracing/tracing.py:53-78]()

| Method | Description |
|---|---|
| `get_spans()` | Returns all collected `TracingSpan` objects since last reset. [gs_quant/tracing/tracing.py:62-64]() |
| `reset()` | Clears the collected spans list. [gs_quant/tracing/tracing.py:66-68]() |
| `manually_record(spans)` | Appends spans directly (used for `TransportableSpan` propagation). [gs_quant/tracing/tracing.py:70-72]() |
| `export(spans)` | Called by OTel pipeline; wraps each `ReadableSpan` in a `TracingSpan`. [gs_quant/tracing/tracing.py:77-78]() |

---

### TracingSpan

`TracingSpan` wraps an OpenTelemetry `Span` and exposes span data through a stable interface.

[gs_quant/tracing/tracing.py:138-241]()

| Property / Method | Type | Description |
|---|---|---|
| `operation_name` | `str` | The span's label. [gs_quant/tracing/tracing.py:157-159]() |
| `trace_id` | `str` | Hex trace ID. [gs_quant/tracing/tracing.py:172-174]() |
| `span_id` | `str` | Hex span ID. [gs_quant/tracing/tracing.py:201-202]() |
| `parent_id` | `Optional[str]` | Hex parent span ID, or `None` for root spans. [gs_quant/tracing/tracing.py:205-207]() |
| `start_time` | `int` | Start timestamp in nanoseconds. [gs_quant/tracing/tracing.py:179-183]() |
| `end_time` | `Optional[int]` | End timestamp in nanoseconds. [gs_quant/tracing/tracing.py:186-190]() |
| `duration` | `float` | Duration in milliseconds (`None` if not finished). [gs_quant/tracing/tracing.py:193-199]() |
| `tags` | `Mapping[str, any]` | Span attributes dictionary. [gs_quant/tracing/tracing.py:210-211]() |
| `events` | `Sequence[TracingEvent]` | Span events (log-like records). [gs_quant/tracing/tracing.py:214-215]() |
| `is_recording()` | `bool` | Whether the underlying span is still active. [gs_quant/tracing/tracing.py:153-155]() |
| `is_error()` | `bool` | Whether the `error` tag is set to `True`. [gs_quant/tracing/tracing.py:175-176]() |
| `set_tag(key, value)` | `TracingSpan` | Sets a span attribute. Accepts `Enum` keys/values and `dt.date` values (converted to ISO strings). [gs_quant/tracing/tracing.py:217-227]() |
| `add_event(name, attributes, timestamp)` | `TracingSpan` | Appends an OTel event to the span. [gs_quant/tracing/tracing.py:229-234]() |
| `log_kv(key_values, timestamp)` | `TracingSpan` | Convenience wrapper around `add_event`; uses `"log"` as the event name unless `key_values["event"]` is set. [gs_quant/tracing/tracing.py:236-241]() |
| `transportable(endpoint_override)` | `TransportableSpan` | Creates a picklable snapshot of the current span. [gs_quant/tracing/tracing.py:160-161]() |

`Tags` is an enum providing standard attribute key names for HTTP instrumentation:

[gs_quant/tracing/tracing.py:46-51]()

| Enum Member | Value |
|---|---|
| `Tags.HTTP_METHOD` | `"http.method"` |
| `Tags.HTTP_URL` | `"http.url"` |
| `Tags.HTTP_STATUS_CODE` | `"http.status_code"` |
| `Tags.CONTENT_LENGTH` | `"content.length"` |

---

### Tracer — Main Entry Point

`Tracer` is both a context manager and a `ContextDecorator`. It is the primary interface users interact with.

[gs_quant/tracing/tracing.py:423-673]()

**Constructor parameters:** [gs_quant/tracing/tracing.py:423-436]()

| Parameter | Default | Description |
|---|---|---|
| `label` | `'Execution'` | Name of the span. |
| `print_on_exit` | `False` | Unused field (visualization is controlled manually). |
| `threshold` | `None` | Reserved. |
| `wrap_exceptions` | `False` | If `True`, wraps exceptions in `MqWrappedError` on exit. |
| `parent_span` | `None` | A `TracingSpan` or `TracingContext` to use as the parent. |

**Usage as a context manager:**

```python
with Tracer('My Operation') as scope:
    scope.span.set_tag('key', 'value')
    # do work
```

`scope` is a `TracingScope`; `scope.span` is a `TracingSpan`. [gs_quant/tracing/tracing.py:113-135]()

**Instrumentation in Data API:**
The `Tracer` is used extensively in data retrieval methods to track performance and metadata. For example, `Dataset.get_data` uses a tracer to record the dataset ID and the resulting row count.

[gs_quant/data/dataset.py:205-209]()

```python
with Tracer(f'Dataset.get_data/{self.id}') as scope:
    tag_dataset_id(scope, self.id)
    # ... execution ...
    tag_row_count(scope, len(df))
```

**Static methods summary:**

| Method | Description |
|---|---|
| `active_span()` | Returns the currently active `TracingSpan`, or a `NonRecordingTracingSpan` if none. [gs_quant/tracing/tracing.py:464-471]() |
| `start_active_span(...)` | Creates a new span and sets it as current context. [gs_quant/tracing/tracing.py:492-517]() |
| `activate_span(span, ...)` | Makes an existing `TracingSpan` the current context without creating a new span. [gs_quant/tracing/tracing.py:456-462]() |
| `record_exception(e, span, ...)` | Sets `error=True` tag and logs structured exception info. [gs_quant/tracing/tracing.py:519-544]() |
| `reset()` | Clears all collected spans via `SpanConsumer.reset()`. [gs_quant/tracing/tracing.py:546-548]() |
| `print(reset, root_id, trace_id)` | Formats and logs the span tree as text. [gs_quant/tracing/tracing.py:628-650]() |
| `plot(reset, show)` | Renders the span tree as a Plotly Gantt chart. [gs_quant/tracing/tracing.py:554-607]() |
| `inject(carrier)` | Injects the current span context into a dict-like carrier. [gs_quant/tracing/tracing.py:473-475]() |
| `extract(carrier)` | Extracts a `TracingContext` from a carrier dict. [gs_quant/tracing/tracing.py:477-483]() |

---

### Context Propagation and ThreadPoolManager

`ThreadPoolManager` in `gs_quant/api/utils.py` manages a shared `ThreadPoolExecutor` and ensures that each worker thread inherits the caller's `GsSession`, `DataContext`, and active tracing span.

[gs_quant/api/utils.py:48-76]()

**Diagram: ThreadPoolManager context propagation**

```mermaid
graph LR
    subgraph "Calling Thread"
        run_async["ThreadPoolManager.run_async(tasks)"]
        active_span["Tracer.active_span()"]
        gs_session["GsSession.current"]
        data_ctx["DataContext.current"]
    end

    subgraph "Worker Thread (ThreadPoolExecutor)"
        private_run["ThreadPoolManager.__run(session, data_context, span, func)"]
        activate_span["Tracer.activate_span(span)"]
        session_ctx["with session"]
        data_ctx2["with data_context"]
        func["func()"]
    end

    run_async -->|"captures"| active_span
    run_async -->|"captures"| gs_session
    run_async -->|"captures"| data_ctx
    run_async -->|"submits to executor"| private_run
    private_run --> activate_span
    activate_span --> session_ctx
    session_ctx --> data_ctx2
    data_ctx2 --> func
```

Sources: [gs_quant/api/utils.py:56-76]()

| Method | Description |
|---|---|
| `initialize(max_workers)` | Creates the `ThreadPoolExecutor` with a fixed number of workers. [gs_quant/api/utils.py:52-54]() |
| `run_async(tasks)` | Submits tasks to the thread pool. Each task is wrapped to run with the caller's session, data context, and tracing span via the `__run` method. [gs_quant/api/utils.py:56-70]() |

The private `__run` static method [gs_quant/api/utils.py:72-76]() calls `Tracer.activate_span(span)` so that any spans created inside the worker are correctly nested under the caller's trace.

---

### Jupyter `%%trace` Cell Magic

When running inside a Jupyter kernel, importing `gs_quant` automatically registers the `%%trace` IPython cell magic. [gs_quant/tracing/tracing.py:683-707]()

**Usage:**
```python
%%trace
# cell contents are wrapped in a Tracer span
my_risk_calculation()
```

```python
%%trace plot
# same, but calls Tracer.plot() instead of Tracer.print() after execution
my_risk_calculation()
```

---

## GsUsersApi

`GsUsersApi` in `gs_quant/api/gs/users.py` is a thin API client for the `/users` Marquee endpoint. All methods delegate to `GsSession.current.sync`.

[gs_quant/api/gs/users.py:42-109]()

| Method | Endpoint | Description |
|---|---|---|
| `get_users(...)` | `GET /users` | Retrieves a list of `User` objects matching the given filters (ids, emails, names, companies). [gs_quant/api/gs/users.py:44-62]() |
| `get_my_guid()` | `GET /users/self` | Returns the current authenticated user's GUID in `"guid:{id}"` format. [gs_quant/api/gs/users.py:65-66]() |
| `get_current_user_info()` | `GET /users/self` | Returns the full user info dict for the currently authenticated user. [gs_quant/api/gs/users.py:69-74]() |
| `get_current_app_managers()` | `GET /users/self` | Returns a list of GUIDs for the app managers associated with the current user. [gs_quant/api/gs/users.py:77-78]() |
| `get_many(key_type, keys, fields)` | `GET /users` | Bulk lookup; fetches users by a given key type (e.g., `"id"`, `"email"`) in chunks of 100. [gs_quant/api/gs/users.py:85-98]() |
| `search(query, fields, where)` | `POST /search/users/query` | Full-text search for users. [gs_quant/api/gs/users.py:101-109]() |

`DEFAULT_SEARCH_FIELDS` [gs_quant/api/gs/users.py:24-39]() includes standard identity and organizational attributes such as `firstName`, `lastName`, `kerberos`, `company`, `divisionName`, and `email`.

---

## Component Relationships

The following diagram shows how these utilities integrate with the broader infrastructure:

```mermaid
graph TD
    subgraph "gs_quant/tracing/tracing.py"
        Tracer["Tracer\n(ContextDecorator)"]
        TracerFactory["TracerFactory"]
        SpanConsumer["SpanConsumer\n(SpanExporter)"]
        TracingSpan["TracingSpan"]
        TransportableSpan["TransportableSpan"]
    end

    subgraph "gs_quant/api/utils.py"
        ThreadPoolManager["ThreadPoolManager"]
        handle_proxy["handle_proxy()"]
    end

    subgraph "gs_quant/api/gs/users.py"
        GsUsersApi["GsUsersApi"]
    end

    subgraph "External"
        GsSession["GsSession"]
        DataContext["DataContext"]
        OTel["opentelemetry SDK"]
    end

    Tracer -->|"uses"| TracerFactory
    TracerFactory -->|"registers"| SpanConsumer
    TracerFactory -->|"uses"| OTel
    Tracer -->|"produces"| TracingSpan
    TracingSpan -->|"snapshot"| TransportableSpan

    ThreadPoolManager -->|"captures"| Tracer
    ThreadPoolManager -->|"captures"| GsSession
    ThreadPoolManager -->|"captures"| DataContext

    GsUsersApi -->|"uses"| GsSession

    handle_proxy -->|"checks"| GsSession
```

Sources: [gs_quant/api/utils.py:1-77](), [gs_quant/api/gs/users.py:1-109](), [gs_quant/tracing/tracing.py:1-708]()

---

# Page: MCP Server and AI Integration

# MCP Server and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)

</details>



The `gs-quant` library provides experimental support for the **Model Context Protocol (MCP)** and **Claude Skills**, enabling Large Language Model (LLM) agents to interact directly with Goldman Sachs' quantitative finance tools. These integrations bridge the gap between natural language prompts and the execution of complex financial operations.

### Overview of Integration Layers

The integration consists of two primary components:
1.  **MCP Server**: A standardized interface based on [FastMCP](https://github.com/jlowin/fastmcp) that exposes `gs-quant` functions as "tools" that agents can call.
2.  **Claude Skills**: A set of specialized instruction sets and examples (in `SKILL.md` format) that teach agents how to utilize the `gs-quant` SDK effectively for tasks like portfolio construction and risk analysis.

### System Architecture: Language to Code

The following diagram illustrates how a natural language request from a user is transformed into a structured tool call executed by the `gs-quant` MCP server.

**Figure 1: MCP Tool Execution Flow**
```mermaid
graph TD
    User["User (Natural Language)"] --> Agent["LLM Agent (Claude/Copilot)"]
    Agent -- "mcp:call_tool" --> FastMCP["FastMCP Client"]
    FastMCP -- "StreamableHttpTransport" --> MCPServer["gs_quant.mcp.server"]
    
    subgraph "MCP Server Internals"
        MCPServer --> Auth["Auth Middleware"]
        Auth --> Registry["Tool Registry"]
        Registry --> ToolFunc["@mcp_tool function"]
    end

    ToolFunc --> GSSession["GsSession (Marquee API)"]
    GSSession --> Marquee["Marquee Platform"]
```
**Sources:** [gs_quant/mcp/README.md:6-16](), [gs_quant/mcp/client.py:123-129](), [gs_quant/mcp/middleware.py:36-42]()

### MCP Server Integration

The MCP server is the execution engine for AI agents. It features:
*   **Authentication Modes**: Supports `local` mode for single-user desktop environments and `passthrough` mode for multi-user remote deployments [gs_quant/mcp/middleware.py:36-84]().
*   **Dependency Injection**: Automatically injects `GsSession` and user profiles into tool functions using `depends_user_session` and `depends_user_profile` [gs_quant/mcp/dependencies.py:25-45]().
*   **Tool Discovery**: Automatically scans packages for functions decorated with `@mcp_tool` [gs_quant/mcp/__main__.py:60-67]().

For detailed configuration, CLI options, and tool registration, see [MCP Server](#8.1).

### Claude Skills Integration

Skills provide the "knowledge" layer for LLMs. Instead of just having access to raw tools, skills provide context on how to chain `gs-quant` operations together.

**Figure 2: Skill-Based Agent Knowledge Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Req["'Build a tech portfolio'"]
    end

    subgraph "Code Entity Space"
        Skill["gs-quant-overview.skill"]
        GSS["GsSession.use()"]
        Inst["Instrument Resolution"]
        Port["Portfolio.resolve()"]
    end

    NL_Req -.-> Skill
    Skill --> GSS
    Skill --> Inst
    Skill --> Port
```
**Sources:** [.claude/skills/README.md:1-13](), [gs_quant/mcp/README.md:208-215]()

Key features of the skills system include:
*   **Skill Installer**: A dedicated CLI to install skills globally or at a project level [gs_quant/mcp/README.md:6-10]().
*   **Bundled Knowledge**: Pre-written skills covering `GsSession` setup, instrument resolution, and pricing contexts.

For details on the `SKILL.md` format and installer usage, see [Claude Skills](#8.2).

### Summary Table: MCP vs. Skills

| Feature | MCP Server (`gs_quant.mcp`) | Claude Skills (`gs_quant.skills`) |
| :--- | :--- | :--- |
| **Primary Role** | Execution (The "Hands") | Context/Guidance (The "Brain") |
| **Technology** | FastMCP, Streamable HTTP | Markdown (`SKILL.md`), Claude Code |
| **Auth Handling** | `LocalUserAuthMiddleware` / `RemoteUserAuthMiddleware` | Instructions on `GsSession` config |
| **Discovery** | `registry_discover_tools` | `python -m gs_quant.skills install` |

**Sources:** [gs_quant/mcp/__main__.py:145-153](), [gs_quant/mcp/middleware.py:36-84](), [.claude/skills/README.md:1-13]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)
- [gs_quant/session.py](gs_quant/session.py)

</details>



The Model Context Protocol (MCP) server in `gs-quant` is an experimental feature that exposes quantitative finance functionality as tools for Large Language Model (LLM) agents. Built on the `FastMCP` framework, it allows external clients to discover and execute `gs-quant` functions through a standardized protocol.

### Overview and Architecture

The MCP implementation bridges the gap between natural language prompts and the `gs-quant` SDK. It provides a structured way to register tools, manage user sessions, and handle authentication across different deployment scenarios.

#### System Data Flow
The following diagram illustrates how a request from an MCP client (like Claude) is processed by the `gs-quant` MCP server to execute a tool.

**MCP Request Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Client["MCP Client (e.g. Claude)"]
    end

    subgraph "MCP Server (gs_quant.mcp)"
        CLI["__main__.py (CLI)"]
        Server["FastMCP Server"]
        Middleware["Auth Middleware (middleware.py)"]
        Registry["Tool Registry (tools.py)"]
    end

    subgraph "Code Entity Space"
        Session["GsSession (session.py)"]
        ToolFunc["@mcp_tool Function"]
        GSAPI["GS Data/Risk APIs"]
    end

    Client -->|JSON-RPC| CLI
    CLI --> Server
    Server --> Middleware
    Middleware -->|Injects| Session
    Server --> Registry
    Registry -->|Execute| ToolFunc
    ToolFunc -->|Uses| Session
    ToolFunc --> GSAPI
```
Sources: [gs_quant/mcp/README.md:1-15](), [gs_quant/mcp/__main__.py:131-153](), [gs_quant/mcp/middleware.py:36-128]()

---

### Server CLI and Configuration

The server is launched via the `gs_quant.mcp` module. It supports both command-line arguments and YAML-based configuration.

#### CLI Options
Key options for the `python -m gs_quant.mcp server` command include:
*   `--config` / `-c`: Path to a `McpServiceConfig` YAML file [gs_quant/mcp/__main__.py:93]().
*   `--auth`: Choice between `local` (single user) and `passthrough` (multi-user) [gs_quant/mcp/__main__.py:105-107]().
*   `--packages`: Comma-separated packages for tool discovery (defaults to `gs_quant.mcp.tools`) [gs_quant/mcp/__main__.py:99]().
*   `--enable-tags` / `--disable-tags`: Filters the available tools by their assigned tags [gs_quant/mcp/__main__.py:101-102]().

#### Configuration Model
The `McpServiceConfig` class (using Pydantic) defines the server's operational parameters.

| Field | Type | Description |
| :--- | :--- | :--- |
| `base_path` | `str` | URL path for the MCP endpoint (default `/mcp`) |
| `port` | `int` | Bind port for the server |
| `host` | `str` | Bind address (default `0.0.0.0`) |
| `env` | `Environment` | Target GS environment (Dev, QA, Prod) |
| `ssl_config` | `SSLConfig` | Paths to `cert_path` and `key_path` |

Sources: [gs_quant/mcp/config.py:36-44](), [gs_quant/mcp/__main__.py:92-110]()

---

### Authentication Modes

The server implements authentication via middleware to ensure that tools have access to a valid `GsSession`.

#### 1. Local Authentication (`--auth local`)
Designed for desktop or single-user environments. The server initializes a single `GsSession` at startup using provided OAuth credentials and shares this session across all tool calls [gs_quant/mcp/middleware.py:37-42]().
*   **Implementation**: `LocalUserAuthMiddleware` [gs_quant/mcp/middleware.py:36]().
*   **Behavior**: Injects the same `user_session` and `user_profile` into every request context [gs_quant/mcp/middleware.py:58-60]().

#### 2. Passthrough Authentication (`--auth passthrough`)
Designed for multi-user deployments. The server creates a unique `GsSession` for every incoming request by extracting credentials from HTTP headers or cookies [gs_quant/mcp/middleware.py:79-84]().
*   **Implementation**: `RemoteUserAuthMiddleware` [gs_quant/mcp/middleware.py:79]().
*   **Credential Sources**: Inspects `GSSSO` cookies, `MarqueeLogin` cookies, or `Authorization` Bearer tokens [gs_quant/mcp/README.md:140-148]().

Sources: [gs_quant/mcp/middleware.py:36-128](), [gs_quant/mcp/README.md:117-154]()

---

### Tool Registry and Dependency Injection

Tools are registered using the `@mcp_tool` decorator and can request system resources via dependency injection.

#### Dependency Injection System
The server uses `depends_user_session` and `depends_user_profile` to provide tools with authenticated access to GS APIs without requiring the tool author to handle authentication manually.

| Dependency | Code Entity | Description |
| :--- | :--- | :--- |
| `depends_user_session` | `user_session_from_ctx` | Injects an active `GsSession` [gs_quant/mcp/dependencies.py:45]() |
| `depends_user_profile` | `user_profile_from_ctx` | Injects the authenticated user's profile dict [gs_quant/mcp/dependencies.py:32]() |

#### Built-in Tools
The server includes several standard tools out-of-the-box:
*   `whois`: Look up user information by login.
*   `current_user_info`: Return the profile of the caller.
*   `get_daily_data` / `get_last_data`: Interface with the GS Data API.

Sources: [gs_quant/mcp/dependencies.py:25-46](), [gs_quant/mcp/README.md:210-215]()

---

### Writing and Registering Custom Tools

To extend the MCP server, developers create functions decorated with `@mcp_tool`.

#### Implementation Pattern
```python
from gs_quant.mcp.tools import mcp_tool
from gs_quant.mcp.dependencies import depends_user_session
from gs_quant.session import GsSession

@mcp_tool(tags=["custom", "analytics"])
def calculate_custom_metric(asset_id: str, session: GsSession = depends_user_session) -> dict:
    """
    Calculates a custom metric for a given asset.
    """
    with session:
        # Implementation using gs-quant APIs
        return {"asset": asset_id, "result": 42}
```

#### Tool Discovery
The server uses `discover_tools(package_path)` to scan modules for functions decorated with `@mcp_tool`. By default, it scans `gs_quant.mcp.tools`, but additional packages can be added via the `--extra-packages` CLI flag [gs_quant/mcp/__main__.py:60-66]().

**Tool Registration Architecture**
```mermaid
graph LR
    subgraph "Discovery Process"
        Registry["registry_discover_tools()"]
        Decorator["@mcp_tool"]
    end

    subgraph "Registry Storage"
        Store["get_registered_tools()"]
    end

    Decorator -->|Registers| Registry
    Registry -->|Populates| Store
    Store -->|Used by| FastMCP["FastMCP.add_tool()"]
```
Sources: [gs_quant/mcp/tools.py](), [gs_quant/mcp/__main__.py:60-88](), [gs_quant/mcp/README.md:196-215]()

---

# Page: Claude Skills

# Claude Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gs_quant/api/gs/countries.py](gs_quant/api/gs/countries.py)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)
- [versioneer.py](versioneer.py)

</details>



The `gs_quant.skills` package provides a mechanism to export domain-specific knowledge and code patterns from the `gs-quant` library into Large Language Model (LLM) agents, such as Claude Code and GitHub Copilot. These skills are defined using the `SKILL.md` format and can be managed via a dedicated Command Line Interface (CLI) to assist developers in writing quantitative finance code.

### 1. The SKILL.md Format
Skills are encapsulated in subdirectories, each containing a `SKILL.md` file. This file serves as a structured guide for an AI agent, typically including:
*   **Purpose**: A high-level description of what the skill enables.
*   **Context**: Instructions on when the agent should apply this skill.
*   **Examples**: Canonical code snippets demonstrating `gs-quant` patterns (e.g., `GsSession` initialization).
*   **Best Practices**: Guidance on instrument resolution, risk calculation, and portfolio management.

Sources: [.claude/skills/README.md:1-6]()

---

### 2. Skills Installer CLI
The `gs_quant.skills` module includes a CLI to manage the lifecycle of these skills. It handles the discovery of bundled skills within the package and their deployment to local or global configuration directories.

#### CLI Usage
The installer is invoked using `python -m gs_quant.skills` followed by a command and optional scope flags.

| Command | Description |
| :--- | :--- |
| `install` | Copies bundled skills to the target `.claude/skills/` directory. |
| `uninstall` | Removes `gs-quant` skills from the target directory. |
| `list` | Displays currently installed skills and their versions. |

#### Scope Flags
*   `--global`: Targets the user's home directory (e.g., `~/.claude/skills/`). This makes skills available across all projects for that user.
*   `--project`: Targets the current working directory (e.g., `./.claude/skills/`). This is useful for repository-specific AI guidance.

Sources: [.claude/skills/README.md:8-13]()

---

### 3. Bundled Skill: gs-quant-overview
The primary skill bundled with the package is `gs-quant-overview`. It provides the foundational knowledge required for an agent to interact with the Goldman Sachs Marquee platform effectively.

#### Data Flow: Natural Language to Financial Code
The following diagram illustrates how the `gs-quant-overview` skill bridges the gap between a user's natural language request and the execution of code using core library entities.

**Figure 1: Natural Language to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Calculate risk for a 5Y USD Swap'"]
    end

    subgraph "Skill Guidance (gs-quant-overview)"
        B["Identify Instrument Type"]
        C["Determine Resolution Requirements"]
    end

    subgraph "Code Entity Space (gs_quant)"
        D["GsSession.use()"]
        E["IRSwap(pay_or_receive='Receive', termination_date='5y')"]
        F["PricingContext"]
        G["GsRiskApi.calc()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [README.md:1-9](), [gs_quant/api/gs/countries.py:19-28]()

---

### 4. Implementation and Data Flow
The skills system operates by mapping package-internal resources to the filesystem locations expected by AI tools.

#### System Architecture
The installer reads from the source tree at `gs_quant/skills/` and writes to the destination specified by the CLI flags.

**Figure 2: Skills Deployment Architecture**
```mermaid
graph LR
    subgraph "gs_quant Package"
        direction TB
        P1["gs_quant/skills/gs-quant-overview/SKILL.md"]
        P2["gs_quant/skills/backtesting/SKILL.md"]
    end

    subgraph "CLI Installer (gs_quant.skills.__main__)"
        direction TB
        C1["argparse logic"]
        C2["shutil.copytree"]
    end

    subgraph "Target Environment"
        direction TB
        T1[".claude/skills/"]
        T2["~/.claude/skills/"]
    end

    P1 & P2 --> C1
    C1 --> C2
    C2 -- "--project" --> T1
    C2 -- "--global" --> T2
```
Sources: [.claude/skills/README.md:1-13]()

---

### 5. Adding New Skills
To contribute a new skill to the `gs-quant` project:
1.  **Create Directory**: Add a new folder under `gs_quant/skills/` (e.g., `gs_quant/skills/risk-models/`).
2.  **Author SKILL.md**: Write the skill content following the standard format. Ensure it references correct classes such as `GsSession` or `GsRiskApi`.
3.  **Test Installation**: Run `python -m gs_quant.skills install --project` and verify the files appear in `.claude/skills/`.
4.  **Copyright**: Ensure the `SKILL.md` or accompanying metadata includes the Apache 2.0 license header as required by the project's contribution guidelines.

Sources: [CONTRIBUTING.md:34-42](), [.claude/skills/README.md:1-13]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [gs_quant/api/gs/data.py](gs_quant/api/gs/data.py)
- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/gs/risk_models.py](gs_quant/api/gs/risk_models.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/backtests/actions.py](gs_quant/backtests/actions.py)
- [gs_quant/backtests/backtest_objects.py](gs_quant/backtests/backtest_objects.py)
- [gs_quant/backtests/generic_engine.py](gs_quant/backtests/generic_engine.py)
- [gs_quant/backtests/generic_engine_action_impls.py](gs_quant/backtests/generic_engine_action_impls.py)
- [gs_quant/backtests/triggers.py](gs_quant/backtests/triggers.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)
- [gs_quant/models/risk_model.py](gs_quant/models/risk_model.py)
- [gs_quant/models/risk_model_utils.py](gs_quant/models/risk_model_utils.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/target/assets.py](gs_quant/target/assets.py)
- [gs_quant/target/common.py](gs_quant/target/common.py)
- [gs_quant/target/data.py](gs_quant/target/data.py)
- [gs_quant/target/indices.py](gs_quant/target/indices.py)
- [gs_quant/target/instrument.py](gs_quant/target/instrument.py)
- [gs_quant/target/monitor.py](gs_quant/target/monitor.py)
- [gs_quant/target/portfolios.py](gs_quant/target/portfolios.py)
- [gs_quant/target/reports.py](gs_quant/target/reports.py)
- [gs_quant/target/risk.py](gs_quant/target/risk.py)
- [gs_quant/target/risk_models.py](gs_quant/target/risk_models.py)
- [gs_quant/target/trades.py](gs_quant/target/trades.py)
- [gs_quant/test/backtest/test_generic_engine.py](gs_quant/test/backtest/test_generic_engine.py)
- [gs_quant/test/models/test_risk_model.py](gs_quant/test/models/test_risk_model.py)
- [gs_quant/test/timeseries/test_measures.py](gs_quant/test/timeseries/test_measures.py)
- [gs_quant/test/timeseries/test_measures_rates.py](gs_quant/test/timeseries/test_measures_rates.py)
- [gs_quant/timeseries/measures.py](gs_quant/timeseries/measures.py)
- [gs_quant/timeseries/measures_rates.py](gs_quant/timeseries/measures_rates.py)
- [setup.py](setup.py)

</details>



This glossary defines technical terms, financial concepts, and architectural components specific to the `gs-quant` codebase. It serves as a reference for onboarding engineers to navigate the domain-specific language used in the Marquee platform and quantitative finance toolkit.

## Core Platform and Session Concepts

### Marquee
The Goldman Sachs platform for institutional clients providing data, risk analytics, and execution services. `gs-quant` acts as the Pythonic interface to Marquee's REST and WebSocket APIs [gs_quant/session.py:42-53]().

### GsSession
The primary entry point for authentication and communication with Marquee. It manages OAuth2 flows, environment selection (DEV, QA, PROD), and provides both synchronous (`.sync`) and asynchronous (`.async_`) HTTP interfaces [gs_quant/session.py:91-214]().

### Environment
An enumeration defining the target deployment of the Marquee backend.
*   `PROD`: Production environment for live data and trading.
*   `QA`: Testing environment for pre-release features.
*   `DEV`: Development environment for internal GS use [gs_quant/session.py:57-61]().

### DataContext
A context manager used to define the temporal scope (start date, end date) and frequency for data lookups and timeseries calculations [gs_quant/api/gs/data.py:36-37]().

---

## Financial Instrument Terminology

### Asset
The base class for all tradable or trackable entities. Assets are identified by a unique `mqid` and categorized by `AssetClass` and `AssetType` [gs_quant/markets/securities.py:44-45]().

### AssetClass
Broad categorization of financial instruments. Common values include `Equity`, `Rates`, `FX`, `Commod`, `Credit`, and `Cash` [gs_quant/target/common.py:55-77]().

### AssetType
A more granular classification within an `AssetClass`. Examples include `Stock`, `Index`, `Swap`, `Option`, `Future`, and `Custom Basket` [gs_quant/target/common.py:99-226]().

### Instrument
A code representation of a financial contract (e.g., `IRSwap`, `FXOption`). Unlike a static `Asset`, an `Instrument` typically contains parameters like `notional_amount`, `termination_date`, and `strike` required for pricing [gs_quant/instrument/core.py:23-24]().

### SecurityMaster
The interface for mapping identifiers (ISIN, CUSIP, Ticker) to Marquee IDs (`mqid`) and searching for asset metadata [gs_quant/markets/securities.py:44-50]().

### Mapping "Natural Language" to Code Entities (Instruments)

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'A Stock'"]
        B["'Interest Rate Swap'"]
        C["'Foreign Exchange'"]
    end

    subgraph "Code Entity Space (gs_quant.target.instrument)"
        A --> A1["Stock (Class)"]
        B --> B1["IRSwap (Class)"]
        C --> C1["FXForward (Class)"]
        
        A1 -- "inherits" --> D["Instrument (Base)"]
        B1 -- "inherits" --> D
        C1 -- "inherits" --> D
    end

    subgraph "Enums (gs_quant.target.common)"
        A1 -.-> E["AssetClass.Equity"]
        B1 -.-> F["AssetClass.Rates"]
        C1 -.-> G["AssetClass.FX"]
    end
```
**Sources:** [gs_quant/target/instrument.py:23-102](), [gs_quant/target/common.py:55-77](), [gs_quant/instrument/core.py:23-24]()

---

## Risk and Pricing Concepts

### PricingContext
A context manager that batches risk requests. When code inside a `PricingContext` block calls a calculation, the request is queued and sent as a single bulk request to the Marquee Risk API upon exiting the block [gs_quant/markets/core.py](), [gs_quant/api/gs/risk.py:53-65]().

### RiskMeasure
A definition of a risk metric to be calculated, such as `Price`, `Delta`, `Gamma`, or `Vega`. These are passed to the `calc()` methods [gs_quant/backtests/backtest_objects.py:37-51]().

### GsRiskApi
The implementation layer for executing risk calculations. It supports standard POST requests and persistent WebSocket connections for long-running batch calculations [gs_quant/api/gs/risk.py:46-106]().

---

## Backtesting Vocabulary

### GenericEngine
An event-driven backtesting engine that processes a `Strategy` across a series of `states` (dates). It evaluates `Triggers` and executes `Actions` [gs_quant/backtests/generic_engine.py:89-137]().

### Trigger
A condition that determines when an action should be taken during a backtest.
*   `DateTrigger`: Fires on specific dates.
*   `PeriodicTrigger`: Fires at regular intervals (e.g., monthly).
*   `MktTrigger`: Fires based on market data levels [gs_quant/backtests/triggers.py]().

### Action
The operation performed when a trigger fires.
*   `AddTradeAction`: Adds a new instrument to the portfolio.
*   `HedgeAction`: Offsets specific risk exposures.
*   `ExitTradeAction`: Closes out existing positions [gs_quant/backtests/actions.py:26-36]().

### Strategy
A container for a set of triggers and their associated actions, defining the logic of a backtest [gs_quant/backtests/strategy.py:49]().

---

## Data and Timeseries Terms

### Dataset
A collection of related data points (e.g., "EDR_EOD_PRICES"). Datasets are the primary way users access historical market data [gs_quant/data/core.py:35-37]().

### Measure
A specific function decorated with `@plot_measure` that retrieves and processes data from a dataset to return a `pd.Series` (e.g., `implied_volatility`) [gs_quant/timeseries/measures.py:57-58]().

### ExtendedSeries
A subclass of `pd.Series` used in `gs-quant` to attach metadata, such as `dataset_ids`, to timeseries results [gs_quant/timeseries/measures.py:86-101]().

### Data Flow from API to Timeseries

```mermaid
graph LR
    subgraph "API Layer"
        API["GsDataApi.get_data()"]
    end

    subgraph "Processing Layer"
        M["Measure Function (e.g. tm.price)"]
        H["preprocess_implied_vol_strikes_eq"]
    end

    subgraph "Data Structures"
        DF["MarketDataResponseFrame"]
        ES["ExtendedSeries (pd.Series)"]
    end

    API --> DF
    DF --> M
    M --> H
    H --> ES
```
**Sources:** [gs_quant/api/gs/data.py:31-41](), [gs_quant/timeseries/measures.py:31-59](), [gs_quant/timeseries/measures.py:86-101]()

---

## AI and MCP Integration

### MCP (Model Context Protocol)
An open standard that allows AI models (like Claude) to access external tools and data. `gs-quant` implements an MCP server to expose financial functions to LLMs [gs_quant/mcp/README.md]().

### Claude Skill
A bundled set of instructions and tool definitions (in `.claude/skills`) that teach an AI agent how to use `gs-quant` for specific workflows like "Portfolio Construction" or "Risk Analysis" [.claude/skills/README.md]().

### mcp_tool
A decorator used in `gs_quant.mcp` to register a Python function as a tool that can be discovered and called by an MCP client [gs_quant/mcp/__init__.py]().

---

## Summary Table of Key Classes

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **GsSession** | `gs_quant.session.GsSession` | Manages connection and auth to Marquee APIs. |
| **Instrument** | `gs_quant.instrument.core.Instrument` | Base class for financial contracts with pricing parameters. |
| **PricingContext** | `gs_quant.markets.PricingContext` | Batches risk requests for efficient execution. |
| **GenericEngine** | `gs_quant.backtests.generic_engine.GenericEngine` | Event-driven engine for running strategy backtests. |
| **RiskMeasure** | `gs_quant.common.RiskMeasure` | Definition of a financial risk metric (Price, Delta, etc.). |
| **Dataset** | `gs_quant.data.Dataset` | Interface for querying Marquee data catalogs. |

**Sources:** [gs_quant/session.py:216](), [gs_quant/instrument/core.py:23](), [gs_quant/backtests/generic_engine.py:89](), [gs_quant/backtests/backtest_objects.py:37](), [gs_quant/api/gs/data.py:31]()