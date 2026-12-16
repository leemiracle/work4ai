<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 1 Overview · fetched 2026-11-12 -->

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

