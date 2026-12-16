<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 17 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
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
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/mcp_server/__main__.py](financetoolkit/mcp_server/__main__.py)
- [financetoolkit/mcp_server/auth_model.py](financetoolkit/mcp_server/auth_model.py)
- [financetoolkit/mcp_server/coercion_model.py](financetoolkit/mcp_server/coercion_model.py)
- [financetoolkit/mcp_server/config.yaml](financetoolkit/mcp_server/config.yaml)
- [financetoolkit/mcp_server/formatting_model.py](financetoolkit/mcp_server/formatting_model.py)
- [financetoolkit/mcp_server/mcp_controller.py](financetoolkit/mcp_server/mcp_controller.py)
- [financetoolkit/mcp_server/provider_model.py](financetoolkit/mcp_server/provider_model.py)
- [financetoolkit/mcp_server/registry_controller.py](financetoolkit/mcp_server/registry_controller.py)
- [financetoolkit/mcp_server/setup_model.py](financetoolkit/mcp_server/setup_model.py)
- [financetoolkit/mcp_server/tools_model.py](financetoolkit/mcp_server/tools_model.py)
- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/helpers.py](financetoolkit/risk/helpers.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [pyproject.toml](pyproject.toml)
- [tests/economics/test_economics_controller.py](tests/economics/test_economics_controller.py)
- [tests/mcp_server/test_mcp_oauth.py](tests/mcp_server/test_mcp_oauth.py)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain-specific jargon, and codebase-specific concepts used within the **FinanceToolkit**. It serves as a reference for engineers to map financial theory to specific code implementations.

## Core System Terms

### Toolkit Controller
The central orchestration class (`Toolkit`) that manages data acquisition, normalization, and provides access to specialized analysis modules (Ratios, Models, Risk, etc.). It acts as the primary entry point for users.
*   **Implementation**: [financetoolkit/toolkit_controller.py:80-116]()
*   **Role**: Manages API keys, date ranges, and ticker lists while lazy-loading sub-controllers.

### Lazy Loading
A design pattern used to defer the initialization of heavy sub-modules until they are explicitly accessed (e.g., `toolkit.ratios`). This minimizes memory overhead and unnecessary API calls.
*   **Implementation**: [financetoolkit/toolkit_controller.py:43-52]()

### Period Aggregation
The process of converting high-frequency data (daily) into lower-frequency buckets (weekly, monthly, quarterly, yearly). The toolkit uses a standard `period` parameter across most methods.
*   **Logic**: [financetoolkit/historical_model.py:39-42]()
*   **Translation**: [financetoolkit/utilities/statistics_model.py:18-20]()

---

## Data Acquisition Jargon

### FMP (Financial Modeling Prep)
The primary data provider for fundamental data (financial statements), analyst estimates, and real-time quotes.
*   **Integration**: [financetoolkit/fmp_model.py:24-36]()
*   **Fallback**: If FMP data is unavailable or the API key is missing, the system falls back to Yahoo Finance [financetoolkit/toolkit_controller.py:130-134]().

### FRED (Federal Reserve Economic Data)
The source for US-specific economic indicators and fixed income data, specifically ICE BofA bond indices.
*   **Controller Integration**: [financetoolkit/economics/economics_controller.py:20-22]()
*   **Key Requirement**: Requires a `fred_api_key` [financetoolkit/economics/economics_controller.py:137-152]().

### GMDB (Global Macro Database)
A comprehensive dataset for global macroeconomic indicators used as an alternative to OECD data.
*   **Implementation**: [financetoolkit/economics/gmdb_model.py:128-132]()

### Truncated Response Handling
A mechanism in the historical data pipeline that detects if a provider returned less data than requested (common in free API tiers) and attempts to fill gaps using secondary sources.
*   **Logic**: `_covers_requested_range` [financetoolkit/historical_model.py:106-171]()

---

## Analysis & Modeling Concepts

### The "Collect vs Get" Pattern
*   **`get_` methods**: Return a specific individual metric (e.g., `get_return_on_equity`).
*   **`collect_` methods**: Return a DataFrame containing a logical group of metrics (e.g., `collect_profitability_ratios`).
*   **Exclusion**: `collect_` methods are typically skipped by the MCP server to avoid redundant LLM context [financetoolkit/mcp_server/config.yaml:80-100]().

### Growth & Lag
Standardized parameters for calculating period-over-period changes. `growth=True` calculates the percentage change, while `lag` determines the distance between compared periods.
*   **Implementation**: [financetoolkit/utilities/statistics_model.py:56-56]()
*   **Usage**: [financetoolkit/ratios/ratios_controller.py:25-29]()

### Within-Period Calculations
Calculations performed on higher-frequency data (like daily) to derive a single metric for a lower-frequency period (like yearly). Example: Annual volatility derived from daily returns.
*   **Logic**: [financetoolkit/risk/helpers.py:24-24]()
*   **Controller usage**: [financetoolkit/performance/performance_controller.py:146-150]()

---

## MCP Server Terms

### Router Pattern
A mechanism that consolidates 500+ granular toolkit functions into ~22 "Master Tools" for AI agents. It uses an `indicator` string to route calls to the correct internal method.
*   **Controller**: [financetoolkit/mcp_server/registry_controller.py:1-7]()

### Coercion Model
The layer that converts string-based inputs from LLMs (e.g., "true", "2023-01-01") into Python-native types (bool, datetime) required by the toolkit.
*   **Implementation**: [financetoolkit/mcp_server/coercion_model.py:23-27]()

---

## System Mapping Diagrams

### Data Flow: Natural Language to Code Entity
This diagram illustrates how a user request for a financial ratio flows through the system components.

| Natural Language | Code Entity | File Reference |
| :--- | :--- | :--- |
| "Analyze Apple's Margins" | `Toolkit(["AAPL"])` | [financetoolkit/toolkit_controller.py:80]() |
| "Profitability Ratios" | `Ratios` class | [financetoolkit/ratios/ratios_controller.py:39]() |
| "Gross Margin" | `get_gross_margin` | [financetoolkit/ratios/profitability_model.py:18]() |

```mermaid
graph TD
    User["User Request: 'Get AAPL ROE'"] --> T["Toolkit Instance"]
    T -- "Lazy Load" --> R["Ratios Controller"]
    R -- "Invoke" --> RM["profitability_model.py"]
    RM -- "Fetch Data" --> H["Historical Data / Statements"]
    H -- "Source" --> FMP["FMP API"]
    H -- "Source" --> YF["Yahoo Finance"]
    
    subgraph "Code Entity Space"
        T["class Toolkit (toolkit_controller.py)"]
        R["class Ratios (ratios_controller.py)"]
        RM["get_return_on_equity()"]
    end
```
**Sources**: [financetoolkit/toolkit_controller.py:80-116](), [financetoolkit/ratios/ratios_controller.py:39-45](), [financetoolkit/historical_model.py:173-183]()

### MCP Router Logic: LLM to Toolkit
This diagram shows how the MCP Server bridges the gap between an AI Agent and the underlying toolkit methods.

```mermaid
graph LR
    LLM["LLM Agent"] -- "Call: get_profitability_ratios(indicator='get_roe')" --> MCP["MCP Server (FastMCP)"]
    MCP -- "Dispatch" --> RC["RegistryController"]
    RC -- "Validate & Coerce" --> CM["CoercionModel"]
    CM -- "Route" --> TP["ToolkitProvider"]
    TP -- "Execute" --> T["Toolkit.ratios.get_return_on_equity()"]
    
    subgraph "MCP Entity Space"
        RC["registry_controller.py"]
        CM["coercion_model.py"]
        TP["provider_model.py"]
    end
```
**Sources**: [financetoolkit/mcp_server/registry_controller.py:4-7](), [financetoolkit/mcp_server/coercion_model.py:23-27](), [financetoolkit/mcp_server/provider_model.py:30-30]()

---

## Domain Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VaR** | Value at Risk | Risk assessment of potential loss [financetoolkit/risk/var_model.py:22]() |
| **CVaR** | Conditional Value at Risk | Expected loss exceeding VaR [financetoolkit/risk/cvar_model.py:16]() |
| **EVaR** | Entropic Value at Risk | Upper bound for VaR and CVaR [financetoolkit/risk/evar_model.py:17]() |
| **DCF** | Discounted Cash Flow | Valuation model based on future cash flows [financetoolkit/models/models_controller.py:43]() |
| **WACC** | Weighted Average Cost of Capital | Firm's cost of financing [financetoolkit/mcp_server/registry_controller.py:109]() |
| **OHLC** | Open, High, Low, Close | Standard price data format [financetoolkit/historical_model.py:173]() |
| **TTM** | Trailing Twelve Months | Handled via the `trailing=4` parameter on quarterly data [financetoolkit/mcp_server/registry_controller.py:79-83]() |

**Sources**: [financetoolkit/risk/risk_controller.py:12-23](), [financetoolkit/mcp_server/registry_controller.py:49-119](), [financetoolkit/historical_model.py:32-40]()