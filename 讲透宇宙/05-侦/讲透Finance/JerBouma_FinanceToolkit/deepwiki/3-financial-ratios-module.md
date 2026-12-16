<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 3 Financial Ratios Module · fetched 2026-11-12 -->

# Financial Ratios Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/efficiency_model.py](financetoolkit/ratios/efficiency_model.py)
- [financetoolkit/ratios/helpers.py](financetoolkit/ratios/helpers.py)
- [financetoolkit/ratios/liquidity_model.py](financetoolkit/ratios/liquidity_model.py)
- [financetoolkit/ratios/profitability_model.py](financetoolkit/ratios/profitability_model.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/ratios/solvency_model.py](financetoolkit/ratios/solvency_model.py)
- [financetoolkit/ratios/valuation_model.py](financetoolkit/ratios/valuation_model.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)

</details>



The Financial Ratios Module is a core component of the FinanceToolkit that provides comprehensive ratio analysis functionality. It contains over 50 financial ratios across five categories: profitability, efficiency, liquidity, solvency, and valuation. This module allows analysts, investors, and researchers to perform detailed company assessments based on their financial statements.

For information about technical indicator calculations, see the [Technical Analysis Module](#8) instead.

## Overview and Architecture

The Financial Ratios Module calculates standardized financial metrics by analyzing data from income statements, balance sheets, and cash flow statements. These ratios help assess a company's operational efficiency, profitability, financial health, and market valuation.

### Module Position in FinanceToolkit

```mermaid
flowchart TD
    subgraph "FinanceToolkit Architecture"
        User["User"] --> Toolkit["Toolkit Controller"]
        
        Toolkit --> DataLayer["Data Acquisition Layer"]
        DataLayer --> FinancialStatements["Financial Statements"]
        
        Toolkit --> AnalysisLayer["Analysis Modules"]
        
        AnalysisLayer --> Ratios["Ratios Module"]
        AnalysisLayer --> Models["Models Module"]
        AnalysisLayer --> Risk["Risk Module"]
        AnalysisLayer --> Performance["Performance Module"]
        AnalysisLayer --> Others["Other Modules..."]
        
        FinancialStatements --> Ratios
        Ratios --> Models
    end
```

Sources: [financetoolkit/ratios/ratios_controller.py:39-45]()

### Ratios Module Internal Structure

The `Ratios` class acts as a controller, delegating the actual mathematical logic to specific model files.

```mermaid
classDiagram
    class RatiosController["Ratios (Controller)"] {
        +tickers
        +balance_sheet_statement
        +income_statement
        +cash_flow_statement
        +collect_all_ratios()
        +collect_profitability_ratios()
        +collect_efficiency_ratios()
        +collect_liquidity_ratios()
        +collect_solvency_ratios()
        +collect_valuation_ratios()
        +collect_custom_ratios()
    }
    
    class ProfitabilityModel["profitability_model"] {
        +get_gross_margin()
        +get_operating_margin()
        +get_net_profit_margin()
        +get_return_on_assets()
        +get_return_on_equity()
    }
    
    class EfficiencyModel["efficiency_model"] {
        +get_asset_turnover_ratio()
        +get_inventory_turnover_ratio()
        +get_days_of_inventory_outstanding()
        +get_receivables_turnover()
    }
    
    class LiquidityModel["liquidity_model"] {
        +get_current_ratio()
        +get_quick_ratio()
        +get_cash_ratio()
    }
    
    class SolvencyModel["solvency_model"] {
        +get_debt_to_assets_ratio()
        +get_debt_to_equity_ratio()
        +get_interest_coverage_ratio()
    }
    
    class ValuationModel["valuation_model"] {
        +get_earnings_per_share()
        +get_price_earnings_ratio()
        +get_price_to_book_ratio()
    }
    
    RatiosController --> ProfitabilityModel: Imports
    RatiosController --> EfficiencyModel: Imports
    RatiosController --> LiquidityModel: Imports
    RatiosController --> SolvencyModel: Imports
    RatiosController --> ValuationModel: Imports
```

Sources: 
- [financetoolkit/ratios/ratios_controller.py:15-21]()
- [financetoolkit/ratios/ratios_controller.py:47-126]()
- [financetoolkit/ratios/profitability_model.py:8-193]()
- [financetoolkit/ratios/efficiency_model.py:8-189]()
- [financetoolkit/ratios/solvency_model.py:8-185]()

## Ratio Categories

The module organizes financial ratios into five main categories:

1. **[Profitability Ratios](#3.1)**: Measure a company's ability to generate earnings relative to its revenue, assets, equity, and other metrics.
2. **[Efficiency, Liquidity, and Solvency Ratios](#3.2)**: 
    - **Efficiency**: Evaluate how effectively a company uses its assets and manages its liabilities.
    - **Liquidity**: Assess a company's ability to pay off short-term obligations.
    - **Solvency**: Analyze a company's long-term debt-paying ability and capital structure.
3. **[Valuation and Custom Ratios](#3.3)**: Evaluate a company's stock price relative to its financials and allow for user-defined formulas.

### Ratio Categories and Their Calculations

```mermaid
flowchart TD
    subgraph "Financial Ratios Module"
        Ratios["Ratios Controller"] --> Categories
        
        subgraph Categories
            Profitability["Profitability Ratios"]
            Efficiency["Efficiency Ratios"]
            Liquidity["Liquidity Ratios"]
            Solvency["Solvency Ratios"]
            Valuation["Valuation Ratios"]
        end
        
        subgraph "Profitability Metrics"
            Profitability --> GrossMargin["get_gross_margin"]
            Profitability --> OperatingMargin["get_operating_margin"]
            Profitability --> ROE["get_return_on_equity"]
        end
        
        subgraph "Efficiency Metrics"
            Efficiency --> AssetTurnover["get_asset_turnover_ratio"]
            Efficiency --> CCC["get_cash_conversion_cycle"]
        end
        
        subgraph "Liquidity Metrics"
            Liquidity --> CurrentRatio["get_current_ratio"]
            Liquidity --> QuickRatio["get_quick_ratio"]
        end
        
        subgraph "Solvency Metrics"
            Solvency --> DebtToEquity["get_debt_to_equity_ratio"]
            Solvency --> InterestCoverage["get_interest_coverage_ratio"]
        end
        
        subgraph "Valuation Metrics"
            Valuation --> PE["get_price_to_earnings_ratio"]
            Valuation --> PB["get_price_to_book_ratio"]
        end
    end
```

Sources:
- [financetoolkit/ratios/profitability_model.py:8-193]()
- [financetoolkit/ratios/efficiency_model.py:8-163]()
- [financetoolkit/ratios/solvency_model.py:27-61]()
- [financetoolkit/ratios/valuation_model.py:45-147]()

## Implementation Details

### Initialization and Data Flow

The `Ratios` class is initialized with ticker symbols and financial statement data. The toolkit handles the acquisition of these statements before passing them to the module.

Sources:
- [financetoolkit/ratios/ratios_controller.py:47-62]()

### Method Patterns: `collect_` vs `get_`

The module follows a consistent naming convention for accessing data:
- **`get_` methods**: Return a single specific ratio (e.g., `get_quick_ratio`).
- **`collect_` methods**: Return a DataFrame containing all ratios within a specific category (e.g., `collect_profitability_ratios`).

Sources:
- [financetoolkit/ratios/ratios_controller.py:101-125]()

### Growth, Lag, and Trailing Support

Most ratio methods in the controller support standardized parameters for time-series analysis:
- **`growth`**: If `True`, returns the percentage change between periods instead of the raw ratio [financetoolkit/ratios/ratios_controller.py:25-29]().
- **`lag`**: Specifies the number of periods to look back for growth calculations.
- **`trailing`**: Supports Trailing Twelve Months (TTM) or other rolling period calculations by aggregating data before the ratio calculation.

Sources:
- [financetoolkit/ratios/ratios_controller.py:25-29]()
- [financetoolkit/utilities/statistics_model.py:26-31]()

### Forward-Looking Ratios
Unique to the `Valuation` category, the toolkit can fetch analyst estimates to calculate forward-looking metrics like the Forward P/E ratio. This requires a valid API key and is lazily loaded upon the first call to `get_forward_price_earnings_ratio`.

Sources:
- [financetoolkit/ratios/ratios_controller.py:76-81]()
- [financetoolkit/ratios/ratios_controller.py:13-14]()

## Summary

The Financial Ratios Module provides the building blocks for fundamental analysis. By separating the mathematical models from the controller, it allows for high-performance vectorized calculations across multiple tickers while maintaining a clean API for the user.

For detailed information on specific ratios, refer to the child pages:
- [Profitability Ratios](#3.1)
- [Efficiency, Liquidity, and Solvency Ratios](#3.2)
- [Valuation and Custom Ratios](#3.3)

---

