<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 9 Economics and Fixed Income Module · fetched 2026-11-12 -->

# Economics and Fixed Income Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/economics/economics_controller.py](financetoolkit/economics/economics_controller.py)
- [financetoolkit/economics/fred_model.py](financetoolkit/economics/fred_model.py)
- [financetoolkit/economics/gmdb_model.py](financetoolkit/economics/gmdb_model.py)
- [financetoolkit/economics/oecd_model.py](financetoolkit/economics/oecd_model.py)
- [financetoolkit/fixedincome/bond_model.py](financetoolkit/fixedincome/bond_model.py)
- [financetoolkit/fixedincome/ecb_model.py](financetoolkit/fixedincome/ecb_model.py)
- [financetoolkit/fixedincome/euribor_model.py](financetoolkit/fixedincome/euribor_model.py)
- [financetoolkit/fixedincome/fed_model.py](financetoolkit/fixedincome/fed_model.py)
- [financetoolkit/fixedincome/fixedincome_controller.py](financetoolkit/fixedincome/fixedincome_controller.py)
- [financetoolkit/fixedincome/helpers.py](financetoolkit/fixedincome/helpers.py)
- [financetoolkit/mcp_server/auth_model.py](financetoolkit/mcp_server/auth_model.py)
- [financetoolkit/risk/helpers.py](financetoolkit/risk/helpers.py)
- [tests/economics/test_economics_controller.py](tests/economics/test_economics_controller.py)
- [tests/mcp_server/test_mcp_oauth.py](tests/mcp_server/test_mcp_oauth.py)

</details>



This document provides a high-level overview of the standalone modules for macroeconomic indicators and fixed income analysis within the `FinanceToolkit`. These modules are designed for independent initialization but can also be accessed via the main `Toolkit` controller.

## Module Architecture

The `Economics` and `FixedIncome` modules act as controllers that orchestrate data acquisition from various providers (OECD, FRED, GMDB, ECB, Fed) and apply mathematical models to compute financial and economic metrics.

### System to Code Entity Mapping

The following diagram bridges the conceptual data sources and analysis types to the specific controller and model classes in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Macro["Macroeconomic Analysis"]
        BondAnal["Bond & Rates Analysis"]
    end

    subgraph "Code Entity Space (Economics)"
        EC["Economics Class"]
        OECD["oecd_model"]
        GMDB["gmdb_model"]
        FRED_E["fred_model (US Activity)"]
    end

    subgraph "Code Entity Space (Fixed Income)"
        FI["FixedIncome Class"]
        BM["bond_model"]
        DM["derivative_model"]
        FED["fed_model (NY Fed)"]
        ECB["ecb_model / euribor_model"]
    end

    Macro --> EC
    EC --> OECD
    EC --> GMDB
    EC --> FRED_E

    BondAnal --> FI
    FI --> BM
    FI --> DM
    FI --> FED
    FI --> ECB
```
Sources: [financetoolkit/economics/economics_controller.py:27-44](), [financetoolkit/fixedincome/fixedincome_controller.py:62-77](), [financetoolkit/economics/oecd_model.py:1-20](), [financetoolkit/fixedincome/bond_model.py:1-6]()

## Economics Module

The `Economics` module retrieves data ranging from Gross Domestic Product (GDP) to Inflation and Consumer Price Index (CPI) [financetoolkit/economics/economics_controller.py:28-32]().

### Data Sources and Integration
- **OECD**: Primary source for international indicators. It enforces a rate limit (60 downloads/hour), which the toolkit manages via `allow_stale_oecd_cache` [financetoolkit/economics/economics_controller.py:60-64]().
- **Global Macro Database (GMDB)**: Ingests a large Stata dataset containing historical annual data for multiple countries [financetoolkit/economics/gmdb_model.py:14-34]().
- **FRED**: Used specifically for US labor market and real-activity indicators like Nonfarm Payrolls and Retail Sales [financetoolkit/economics/economics_controller.py:55-59]().

For detailed documentation on the 15+ indicators and country mapping, see [Economic Indicators](#9.1).

Sources: [financetoolkit/economics/economics_controller.py:12-16](), [financetoolkit/economics/oecd_model.py:48-220](), [financetoolkit/economics/gmdb_model.py:11-12]()

## Fixed Income Module

The `FixedIncome` module contains methods to obtain data related to Central Banks, Option Adjusted Spreads (OAS), and valuation models for bonds and derivatives [financetoolkit/fixedincome/fixedincome_controller.py:63-66]().

### Core Components
- **Bond Valuation**: Functions for pricing, YTM, duration (Macaulay, Modified, Effective), and convexity [financetoolkit/fixedincome/bond_model.py:7-190]().
- **Derivative Models**: Implementation of the Black and Bachelier models for pricing swaptions and other interest rate derivatives.
- **Yield Curve & Market Data**:
    - **Federal Reserve Bank of NY**: Rates like SOFR, EFFR, and OBFR [financetoolkit/fixedincome/fed_model.py:15-22]().
    - **European Central Bank (ECB)**: Main refinancing operations and deposit facilities [financetoolkit/fixedincome/ecb_model.py:10-70]().
    - **Euribor**: Interbank lending rates for various tenors [financetoolkit/fixedincome/euribor_model.py:10-30]().
    - **FRED**: US Treasury yields and ICE BofA bond indices [financetoolkit/fixedincome/fixedincome_controller.py:86-89]().

For details on bond statistics and yield curve modeling, see [Fixed Income Analysis](#9.2).

Sources: [financetoolkit/fixedincome/fixedincome_controller.py:15-24](), [financetoolkit/fixedincome/bond_model.py:1-382](), [financetoolkit/fixedincome/fed_model.py:98-210]()

## Initialization and Usage

Both modules can be initialized independently of the main `Toolkit` class, allowing for lightweight analysis when equity data is not required.

```mermaid
sequenceDiagram
    participant User
    participant Economics
    participant FixedIncome
    participant Cache

    User->>Economics: Initialize(start_date, gmdb_source=True)
    Economics->>Cache: set_active_cache(cache)
    Economics->>Economics: collect_global_macro_database_dataset()
    
    User->>FixedIncome: Initialize(fred_api_key)
    FixedIncome->>FixedIncome: get_ice_bofa_effective_yield()
```
Sources: [financetoolkit/economics/economics_controller.py:34-44](), [financetoolkit/fixedincome/fixedincome_controller.py:68-77](), [financetoolkit/economics/economics_controller.py:124-129]()

### Shared Infrastructure
- **Caching**: Both modules utilize the `Cache` controller to store large datasets (like the GMDB Stata file or ECB full history) to minimize redundant network requests [financetoolkit/economics/gmdb_model.py:42-50](), [financetoolkit/fixedincome/helpers.py:38-51]().
- **Rounding and Finalization**: Results are standardized using `finalize_dataset` to ensure consistent decimal places and structure [financetoolkit/economics/economics_controller.py:16](), [financetoolkit/fixedincome/fixedincome_controller.py:27]().

Sources: [financetoolkit/cache/cache_controller.py:12-13](), [financetoolkit/utilities/statistics_model.py:1-20]()

---

