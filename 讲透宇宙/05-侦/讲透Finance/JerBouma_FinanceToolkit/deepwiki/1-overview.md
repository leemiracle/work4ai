<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 0. README Examples.ipynb](examples/Finance Toolkit - 0. README Examples.ipynb)
- [examples/Finance Toolkit - 1. Getting Started.ipynb](examples/Finance Toolkit - 1. Getting Started.ipynb)
- [examples/Finance Toolkit - 10. Fixed Income Module.ipynb](examples/Finance Toolkit - 10. Fixed Income Module.ipynb)
- [examples/Finance Toolkit - 11. Portfolio Module.ipynb](examples/Finance Toolkit - 11. Portfolio Module.ipynb)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [examples/Finance Toolkit - 2. Discovery Module.ipynb](examples/Finance Toolkit - 2. Discovery Module.ipynb)
- [examples/Finance Toolkit - 3. Ratios Module.ipynb](examples/Finance Toolkit - 3. Ratios Module.ipynb)
- [examples/Finance Toolkit - 4. Models Module.ipynb](examples/Finance Toolkit - 4. Models Module.ipynb)
- [examples/Finance Toolkit - 5. Options Module.ipynb](examples/Finance Toolkit - 5. Options Module.ipynb)
- [examples/Finance Toolkit - 6. Technicals Module.ipynb](examples/Finance Toolkit - 6. Technicals Module.ipynb)
- [examples/Finance Toolkit - 7. Risk Module.ipynb](examples/Finance Toolkit - 7. Risk Module.ipynb)
- [examples/Finance Toolkit - 8. Performance Module.ipynb](examples/Finance Toolkit - 8. Performance Module.ipynb)
- [examples/Finance Toolkit - 9. Economics Module.ipynb](examples/Finance Toolkit - 9. Economics Module.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The FinanceToolkit is a comprehensive open-source Python library that provides transparent, consistent financial calculations for analyzing equities, options, fixed income, portfolios, and macroeconomic indicators. The toolkit implements **over 150 financial functions** (exposing 500+ methods via its controller) across specialized modules, with every calculation method fully documented and transparent.

## The Problem

Financial metrics vary significantly across data providers. For example, Microsoft's Price-to-Earnings (PE) ratio on May 6, 2023, was reported as: 28.93 (Stockopedia), 32.05 (Morningstar), 33.80 (Yahoo Finance), and 34.4 (Companies Market Cap). All calculations are technically correct but use different methodologies. Most providers do not disclose their calculation methods, creating inconsistencies.

## The Solution

The FinanceToolkit provides a single, unified implementation of 500+ financial methods with complete transparency [README.md:20-21](). Every calculation is implemented in plain Python with clear formulas, allowing users to verify the methodology [financetoolkit/ratios/valuation_model.py:1-20](). The toolkit supports:

- **Equities**: Stocks, ETFs, Indices [pyproject.toml:33-38]()
- **Options**: European and American options with Black-Scholes and Binomial Tree models [examples/Finance Toolkit - 5. Options Module.ipynb:98-99]()
- **Fixed Income**: Bond pricing, duration, convexity, and yield curve analysis [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:1-10]()
- **Macroeconomics**: GDP, CPI, unemployment, and interest rates for 60+ countries [examples/Finance Toolkit - 9. Economics Module.ipynb:94-95]()
- **Portfolios**: Transaction tracking, PnL calculation, and performance attribution [examples/Finance Toolkit - 11. Portfolio Module.ipynb:1-10]()
- **MCP Server**: Integration for AI agents (Claude, Cursor) via Model Context Protocol [README.md:27-29]()

For installation and setup information, see [Installation and Setup](#1.1). For details about configuring data sources and API keys, see [Data Sources and API Keys](#1.2).

Sources: [README.md:16-24](), [pyproject.toml:24-42](), [examples/Finance Toolkit - 1. Getting Started.ipynb:11]()

## Layered Architecture

The FinanceToolkit follows a layered architecture with clear separation between data sources, orchestration, analysis modules, and infrastructure. The architecture is designed for modularity and transparent calculations.

### Architecture Diagram

```mermaid
graph TB
    subgraph "External Data Sources"
        FMP["Financial Modeling Prep API<br/>Primary: Statements + Historical"]
        YF["Yahoo Finance<br/>Fallback: Historical + Options"]
        OECD["OECD API<br/>Economic Indicators"]
        GMDB["Global Macro Database<br/>Economic Data"]
    end
    
    subgraph "Core Toolkit Layer"
        TC["Toolkit Controller<br/>financetoolkit/toolkit_controller.py"]
        HM["Historical Model<br/>financetoolkit/historical_model.py"]
        FM["Fundamentals Model<br/>financetoolkit/fundamentals_model.py"]
        NM["Normalization Model<br/>financetoolkit/normalization_model.py"]
    end
    
    subgraph "Analysis Modules"
        Ratios["Ratios Module<br/>financetoolkit/ratios/"]
        Models["Models Module<br/>financetoolkit/models/"]
        Options["Options Module<br/>financetoolkit/options/"]
        Technicals["Technicals Module<br/>financetoolkit/technicals/"]
        Risk["Risk Module<br/>financetoolkit/risk/"]
        Performance["Performance Module<br/>financetoolkit/performance/"]
        Econometrics["Econometrics Module<br/>financetoolkit/econometrics/"]
    end
    
    subgraph "Infrastructure"
        Cache["Cache Model<br/>financetoolkit/cache_model.py"]
        MCP["MCP Server<br/>financetoolkit/mcp_server/"]
    end
    
    FMP --> TC
    YF --> TC
    OECD --> TC
    
    TC --> HM
    TC --> FM
    TC --> NM
    
    HM --> Ratios
    FM --> Ratios
    HM --> Options
    HM --> Technicals
    TC --> Econometrics
    
    TC --> Cache
    TC --> MCP
```
Sources: [financetoolkit/toolkit_controller.py:70-316](), [README.md:48-62](), [pyproject.toml:72-78]()

### Layer Responsibilities

**External Data Sources**: The system prioritizes Financial Modeling Prep (FMP) for comprehensive data but automatically falls back to Yahoo Finance when API limits are reached [examples/Finance Toolkit - 1. Getting Started.ipynb:95](). Economic modules access OECD and FRED [examples/Finance Toolkit - 9. Economics Module.ipynb:39-43]().

**Core Toolkit Layer**: The `Toolkit` class in `financetoolkit/toolkit_controller.py` acts as the central orchestrator [financetoolkit/toolkit_controller.py:70](). It initializes data models (`HistoricalModel`, `FundamentalsModel`), manages caching, and exposes analysis modules as properties.

**Analysis Modules**: Divided into specialized categories. For instance, the `Econometrics` module requires optional dependencies like `statsmodels` [pyproject.toml:56-60]() and provides regression and time-series forecasting [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-61]().

**Infrastructure**: Includes the SQLite-based `CacheModel` for performance [financetoolkit/cache_model.py]() and the `mcp_server` which exposes the toolkit to LLMs [pyproject.toml:61-70]().

Sources: [financetoolkit/toolkit_controller.py:70-316](), [pyproject.toml:44-70](), [examples/Finance Toolkit - 1. Getting Started.ipynb:32-39]()

## Module Scale and Coverage

The toolkit organizes 500+ methods into categorical modules accessible via the `Toolkit` controller.

| Module | Primary Focus | Access Pattern |
|--------|---------------|----------------|
| **Ratios** | Efficiency, Liquidity, Profitability, Solvency, Valuation | `toolkit.ratios.get_*()` |
| **Models** | DuPont, DCF, WACC, Altman Z-Score, Piotroski F-Score | `toolkit.models.get_*()` |
| **Options** | Black-Scholes, Binomial Trees, 18+ Greeks | `toolkit.options.get_*()` |
| **Technicals** | 40+ Indicators (RSI, MACD, Ichimoku) | `toolkit.technicals.get_*()` |
| **Risk** | VaR, CVaR, GARCH, Drawdowns | `toolkit.risk.get_*()` |
| **Performance** | Alpha/Beta, Sharpe, Fama-French 5-Factor | `toolkit.performance.get_*()` |
| **Econometrics** | OLS, Panel Data, Unit Root, Cointegration | `toolkit.econometrics.*` |
| **Economics** | Macro indicators (GDP, CPI, Unemployment) | `toolkit.economics.get_*()` |
| **Discovery** | Stock screening, Market lists, News | `Discovery()` |

### Function Naming Convention

The toolkit uses two function naming patterns:
- **`get_*()`**: Returns a single metric (e.g., `get_gross_margin()`) [examples/Finance Toolkit - 0. README Examples.ipynb:157-186]().
- **`collect_*()`**: Returns multiple related metrics as a DataFrame (e.g., `collect_profitability_ratios()`) [examples/Finance Toolkit - 0. README Examples.ipynb:163-169]().

Sources: [README.md:305-313](), [examples/Finance Toolkit - 0. README Examples.ipynb:154-186](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-61]()

## User Interaction Patterns

The FinanceToolkit supports several distinct usage patterns:

### Pattern 1: Company Analysis (Primary)
Initialize `Toolkit` with tickers to fetch historical and fundamental data automatically.
```python
from financetoolkit import Toolkit
companies = Toolkit(["AAPL", "MSFT"], api_key=API_KEY, start_date="2020-01-01")
ratios = companies.ratios.collect_profitability_ratios()
```
Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:84-88]()

### Pattern 2: Market Discovery
Use the `Discovery` module to find instruments or screen stocks without a full toolkit initialization.
```python
from financetoolkit import Discovery
discovery = Discovery(api_key=API_KEY)
stocks = discovery.get_stock_screener(market_cap_greater_than=1000000000)
```
Sources: [examples/Finance Toolkit - 2. Discovery Module.ipynb:85-86]()

### Pattern 3: Econometrics & AI (Advanced)
Use the `Econometrics` module for statistical analysis or the `MCP Server` to interact via AI.
```python
# Econometrics usage
ols_results = companies.econometrics.get_ols_regression(dependent="AAPL", independent=["MSFT", "GOOGL"])
```
Sources: [examples/Finance Toolkit - 12. Econometrics Module.ipynb:78-97](), [pyproject.toml:72-75]()

## Design Principles

1. **Transparency**: All formulas are documented in docstrings and implemented in pure Python [README.md:20-21]().
2. **MVC Pattern**: Clear separation between `*_model.py` (calculations) and `*_controller.py` (data management) [CONTRIBUTING.md:52-64]().
3. **Consistency**: All modules support standard parameters like `period` (daily, weekly, monthly, quarterly, yearly), `growth`, and `trailing` [examples/Finance Toolkit - 1. Getting Started.ipynb:95](), [examples/Finance Toolkit - 0. README Examples.ipynb:172-177]().
4. **Resilience**: Automatic fallback from FMP to Yahoo Finance and built-in rate limit management for Free tier users (250 requests/day) [examples/Finance Toolkit - 1. Getting Started.ipynb:32-39]().

Sources: [README.md:20-21](), [pyproject.toml:44-54](), [CONTRIBUTING.md:10-64]()

---

