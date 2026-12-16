<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 4 Financial Models Module · fetched 2026-11-12 -->

# Financial Models Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/altman_model.py](financetoolkit/models/altman_model.py)
- [financetoolkit/models/grover_model.py](financetoolkit/models/grover_model.py)
- [financetoolkit/models/growth_model.py](financetoolkit/models/growth_model.py)
- [financetoolkit/models/intrinsic_model.py](financetoolkit/models/intrinsic_model.py)
- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/models/piotroski_model.py](financetoolkit/models/piotroski_model.py)
- [financetoolkit/models/wacc_model.py](financetoolkit/models/wacc_model.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv)
- [tests/models/csv/test_models_controller/test_get_piotroski_score.csv](tests/models/csv/test_models_controller/test_get_piotroski_score.csv)
- [tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv](tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv)
- [tests/performance/test_performance_model.py](tests/performance/test_performance_model.py)

</details>



## Purpose and Scope

The Financial Models module provides implementation of well-established financial models and frameworks used for analyzing company performance, valuation, and financial health. It serves as a computational engine that transforms financial statement data into actionable insights through standardized financial models [financetoolkit/models/models_controller.py:38-43]().

This module is focused specifically on financial modeling techniques, as distinct from the ratio calculations found in the [Financial Ratios Module](#3). It builds upon the basic financial data provided by the core architecture and applies more complex analytical frameworks.

## Module Architecture

The Models module is structured around a central controller class that accesses various specialized model implementations.

### System Mapping: Logic to Implementation
The following diagram bridges the high-level model names to the specific Python modules and functions that implement them.

```mermaid
graph TD
    subgraph "Models Controller (models_controller.py)"
        MC["Models Class"]
    end
    
    subgraph "Valuation Implementations"
        MC -- "get_intrinsic_valuation()" --> IM["intrinsic_model.py: get_intrinsic_value()"]
        MC -- "get_weighted_average_cost_of_capital()" --> WM["wacc_model.py"]
        MC -- "get_gorden_growth_model()" --> IM2["intrinsic_model.py: get_gorden_growth_model()"]
    end

    subgraph "Analysis & Scoring Implementations"
        MC -- "get_dupont_analysis()" --> DM["dupont_model.py"]
        MC -- "get_altman_z_score()" --> AM["altman_model.py"]
        MC -- "get_piotroski_score()" --> PM["piotroski_model.py"]
        MC -- "get_beneish_m_score()" --> BM["beneish_model.py"]
    end
    
    subgraph "External Dependencies"
        MC -- "uses" --> RAT["ratios_controller.py"]
        MC -- "uses" --> PERF["performance_model.py: get_beta()"]
    end
```
Sources: [financetoolkit/models/models_controller.py:7-25](), [financetoolkit/models/intrinsic_model.py:13-154]()

### Controller and Implementation Relationship

The Models module follows a controller-implementation pattern where the `Models` class orchestrates access to specialized model implementations.

```mermaid
classDiagram
    class Models {
        +get_dupont_analysis()
        +get_extended_dupont_analysis()
        +get_enterprise_value_breakdown()
        +get_weighted_average_cost_of_capital()
        +get_intrinsic_valuation()
        +get_gorden_growth_model()
        +get_altman_z_score()
        +get_piotroski_score()
    }
    
    class dupont_model {
        +get_dupont_analysis()
        +get_extended_dupont_analysis()
    }
    
    class enterprise_model {
        +get_enterprise_value_breakdown()
    }
    
    class altman_model {
        +get_altman_z_score()
        +get_working_capital_to_total_assets_ratio()
    }
    
    class intrinsic_model {
        +get_intrinsic_value()
        +get_gorden_growth_model()
    }
    
    class wacc_model {
        +get_weighted_average_cost_of_capital()
    }
    
    Models --> dupont_model : uses
    Models --> enterprise_model : uses
    Models --> altman_model : uses
    Models --> intrinsic_model : uses
    Models --> wacc_model : uses
```
Sources: [financetoolkit/models/models_controller.py:37-130](), [financetoolkit/models/intrinsic_model.py:13-114]()

## Core Controller Class

The `Models` class serves as the central controller for all financial models. It is initialized with financial statement data and provides methods to perform various financial analyses.

### Initialization

The controller requires several data inputs to function properly:

```python
def __init__(
    self,
    tickers: str | list[str],
    historical_data: pd.DataFrame,
    risk_free_rate_data: pd.DataFrame,
    balance: pd.DataFrame,
    income: pd.DataFrame,
    cash: pd.DataFrame,
    quarterly: bool = False,
    rounding: int | None = 4,
    start_date: str | None = None,
    end_date: str | None = None,
)
```

These inputs include company ticker symbols, historical price data, risk-free rate data, and full financial statements [financetoolkit/models/models_controller.py:45-57]().

## Sub-Modules and Analysis Categories

### DuPont Analysis
The DuPont analysis breaks down Return on Equity (ROE) into component ratios. The toolkit supports both the 3-factor standard model and the 5-factor extended model [financetoolkit/models/models_controller.py:132-336]().
For details, see [DuPont Analysis](#4.1).

### Valuation Models
This category covers intrinsic valuation methods, including:
*   **Discounted Cash Flow (DCF):** Estimating value based on projected future cash flows [financetoolkit/models/intrinsic_model.py:13-62]().
*   **WACC:** Calculating the weighted average cost of capital, utilizing Beta from the performance module [financetoolkit/models/models_controller.py:24](), [financetoolkit/models/models_controller.py:447-605]().
*   **Gordon Growth Model:** Valuing stocks based on constant dividend growth [financetoolkit/models/intrinsic_model.py:114-154]().
*   **Sustainable Growth:** Determining the maximum growth rate without external financing [financetoolkit/models/growth_model.py:63-92]().

For details, see [Valuation Models](#4.2).

### Financial Health Scoring
The toolkit provides over 8 models for predicting bankruptcy and assessing financial strength:
*   **Altman Z-Score:** Solvency and bankruptcy likelihood [financetoolkit/models/altman_model.py:141-175]().
*   **Piotroski F-Score:** Financial strength assessment using 9 criteria [financetoolkit/models/piotroski_model.py:15-166]().
*   **Beneish M-Score:** Detection of potential earnings manipulation [financetoolkit/models/models_controller.py:9]().
*   **Other Scores:** Includes Ohlson O-Score, Springate, Zmijewski, Fulmer, and Grover [financetoolkit/models/models_controller.py:7-22]().

For details, see [Financial Health Scoring](#4.3).

## Data Flow

The following diagram illustrates how data flows through the Models module:

```mermaid
flowchart TD
    subgraph "Input Data"
        FD["Financial Statements Data"]
        HD["Historical Market Data"]
        RFR["Risk-Free Rate Data"]
    end
    
    subgraph "Models Controller"
        MC["Models Class (models_controller.py)"]
    end
    
    subgraph "Model Implementations"
        DM["dupont_model.py"]
        EVM["enterprise_model.py"]
        WACCM["wacc_model.py"]
        IVM["intrinsic_model.py"]
        AZM["altman_model.py"]
        PM["piotroski_model.py"]
    end
    
    subgraph "Outputs"
        DA["DuPont Analysis"]
        EVB["Enterprise Value Breakdown"]
        WACC["WACC Result"]
        IV["Intrinsic Value"]
        AZ["Altman Z-Score"]
        PS["Piotroski Score"]
    end
    
    FD --> MC
    HD --> MC
    RFR --> MC
    
    MC --> DM
    MC --> EVM
    MC --> WACCM
    MC --> IVM
    MC --> AZM
    MC --> PM
    
    DM --> DA
    EVM --> EVB
    WACCM --> WACC
    IVM --> IV
    AZM --> AZ
    PM --> PS
```
Sources: [financetoolkit/models/models_controller.py:32-130](), [financetoolkit/models/intrinsic_model.py:13-111]()

## Integration with Other Modules

The Models module integrates with several other modules:
*   **Ratios Module:** Used for component calculations in DuPont and Scoring models [financetoolkit/models/models_controller.py:25]().
*   **Performance Module:** Provides `get_beta` for WACC and CAPM-related calculations [financetoolkit/models/models_controller.py:24]().
*   **Statistics Helpers:** Used for `calculate_growth` and `finalize_dataset` to ensure consistent output formatting [financetoolkit/models/models_controller.py:28-32]().

Sources: [financetoolkit/models/models_controller.py:7-32]()

---

