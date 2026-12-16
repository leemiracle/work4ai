<!-- source: DeepWiki mcp.deepwiki.com · repo openbq-org/OpenBB · page 3 Router Extensions (Data Domains) · fetched 2026-11-12 -->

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

