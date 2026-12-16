<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 7 Risk Analysis Module · fetched 2026-11-12 -->

# Risk Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/risk/csv/test_risk_controller/test_collect_all_metrics.csv](tests/risk/csv/test_risk_controller/test_collect_all_metrics.csv)
- [tests/risk/csv/test_risk_controller/test_collect_all_metrics_1.csv](tests/risk/csv/test_risk_controller/test_collect_all_metrics_1.csv)
- [tests/risk/csv/test_risk_controller/test_collect_all_metrics_2.csv](tests/risk/csv/test_risk_controller/test_collect_all_metrics_2.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_1.csv](tests/risk/csv/test_risk_controller/test_get_egarch_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_forecast.csv](tests/risk/csv/test_risk_controller/test_get_egarch_forecast.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_forecast_1.csv](tests/risk/csv/test_risk_controller/test_get_egarch_forecast_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_parameters.csv](tests/risk/csv/test_risk_controller/test_get_egarch_parameters.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_parameters_1.csv](tests/risk/csv/test_risk_controller/test_get_egarch_parameters_1.csv)

</details>



The Risk Analysis Module is a comprehensive component of the FinanceToolkit designed to calculate critical risk metrics for financial assets and portfolios. This module provides tools for quantifying downside risk, volatility, and risk-adjusted returns, enabling investors and analysts to make informed decisions about risk exposure and portfolio construction.

For performance metrics and risk-adjusted return calculations, see [Performance Analysis Module](#6).

Sources: [financetoolkit/risk/risk_controller.py:57-62](), [financetoolkit/risk/risk_controller.py:31-34]()

## Core Architecture

The Risk module integrates with the main Toolkit controller and works alongside other analysis modules to provide a complete financial analysis framework. It processes historical price data to generate various risk metrics through specialized model components. The module handles both simple asset analysis and weighted portfolio analysis via the `@handle_portfolio` decorator [financetoolkit/risk/risk_controller.py:141-141]().

### Code Entity Mapping
The following diagram bridges the natural language risk concepts to the specific code entities and files responsible for their calculation.

```mermaid
flowchart TD
    subgraph "Controller Layer"
        RC["Risk (risk_controller.py)"]
    end

    subgraph "Model Layer (Quant Logic)"
        VM["var_model.py"]
        CVM["cvar_model.py"]
        EVM["evar_model.py"]
        GM["garch_model.py"]
        RM["risk_model.py"]
        MLM["market_liquidity_model.py"]
        BTM["backtesting_model.py"]
    end

    RC -- "VaR Variants" --> VM
    RC -- "Expected Shortfall" --> CVM
    RC -- "Entropic VaR" --> EVM
    RC -- "Volatility Forecast" --> GM
    RC -- "Drawdowns/Skew/Kurt" --> RM
    RC -- "Liquidity Metrics" --> MLM
    RC -- "Validation" --> BTM
```
Sources: [financetoolkit/risk/risk_controller.py:12-23](), [financetoolkit/risk/risk_controller.py:57-108]()

## Risk Module Components

The Risk Analysis Module is structured around the `Risk` class, which acts as the controller for accessing various risk metrics. The module interfaces with specialized model components that implement specific risk measurement methodologies.

```mermaid
classDiagram
    class Risk {
        +_historical_data
        +_tickers
        +_quarterly
        +_rounding
        +_portfolio_weights
        +_within_historical_data
        +get_value_at_risk()
        +get_conditional_value_at_risk()
        +get_entropic_value_at_risk() 
        +get_maximum_drawdown()
        +get_ulcer_index()
        +get_garch()
        +get_garch_forecast()
        +get_skewness()
        +get_kurtosis()
        +collect_all_metrics()
    }
    
    class var_model {
        +get_var_historic()
        +get_var_gaussian()
        +get_var_studentt()
        +get_var_evt()
    }
    
    class cvar_model {
        +get_cvar_historic()
        +get_cvar_gaussian()
        +get_cvar_studentt()
        +get_cvar_laplace()
        +get_cvar_evt()
    }
    
    class garch_model {
        +get_garch()
        +get_garch_weights()
        +get_garch_forecast()
        +_fit_multi_start()
    }
    
    class risk_model {
        +get_max_drawdown()
        +get_ui()
        +get_skewness()
        +get_kurtosis()
    }
    
    Risk --> var_model
    Risk --> cvar_model
    Risk --> garch_model
    Risk --> risk_model
```
Sources: [financetoolkit/risk/risk_controller.py:57-140](), [financetoolkit/risk/var_model.py:15-191](), [financetoolkit/risk/garch_model.py:21-136]()

## Sub-Topic Overview

### Value at Risk Methods
Value at Risk (VaR) quantifies the maximum potential loss over a specified time horizon and confidence level. The toolkit supports multiple distribution assumptions, including Historical, Gaussian, Student-t, and Extreme Value Theory (EVT) using the Peak-over-Threshold approach. It also includes Conditional VaR (CVaR) and Entropic VaR (EVaR).

For details, see [Value at Risk Methods](#7.1).

Sources: [financetoolkit/risk/var_model.py:15-191](), [financetoolkit/risk/cvar_model.py:18-161](), [financetoolkit/risk/evar_model.py:12-47]()

### Volatility and Drawdown Models
This section covers the dynamics of risk over time. It includes volatility forecasting using the GARCH(1,1) family (GARCH, EGARCH, GJR-GARCH), which utilizes a deterministic Sobol sequence for robust parameter optimization. It also tracks Maximum Drawdown (MDD) and the Ulcer Index to quantify the depth and duration of price declines.

For details, see [Volatility and Drawdown Models](#7.2).

Sources: [financetoolkit/risk/garch_model.py:21-101](), [financetoolkit/risk/risk_model.py:17-74](), [financetoolkit/risk/risk_model.py:74-162]()

### Advanced Risk Models
Advanced metrics address systemic risk and model validation. This includes **CoVaR** for measuring risk spillover between assets, **Copulas** (Gaussian and Student-t) for modeling non-linear tail dependence, and **Market Liquidity** metrics like the Amihud illiquidity ratio. It also provides backtesting frameworks such as the Kupiec POF and Christoffersen tests to validate VaR model accuracy.

For details, see [Advanced Risk Models](#7.3).

Sources: [financetoolkit/risk/risk_controller.py:12-23](), [financetoolkit/risk/backtesting_model.py]()

## Using the Risk Module

The Risk Analysis Module can be used through the main Toolkit interface. The controller lazily initializes these methods to ensure performance.

```python
from financetoolkit import Toolkit

# Initialize with asset tickers
toolkit = Toolkit(["AAPL", "MSFT"], api_key="YOUR_API_KEY")

# Calculate multiple risk metrics at once
risk_summary = toolkit.risk.collect_all_metrics(period='yearly')

# Access specific volatility forecasts
garch_vol = toolkit.risk.get_garch(period='daily')
```

Sources: [financetoolkit/risk/risk_controller.py:93-108](), [financetoolkit/risk/risk_controller.py:143-172]()

## Integration with Other Modules

The Risk Analysis Module works seamlessly with other components of the FinanceToolkit:

- **Performance Module**: Uses `get_volatility`, `get_max_drawdown`, and `get_ui` from the risk module to calculate risk-adjusted returns like the Sharpe and Sortino Ratios [financetoolkit/performance/performance_controller.py:16-24]().
- **Models Module**: Leverages risk data for calculating the cost of equity and WACC [financetoolkit/models/models_controller.py:24-25]().
- **Portfolio Management**: Automatically aggregates asset-level risk to portfolio-level risk using weights defined in `_portfolio_weights` [financetoolkit/risk/risk_controller.py:120-120]().

Sources: [financetoolkit/performance/performance_controller.py:16-24](), [financetoolkit/models/models_controller.py:24-25]()

---

