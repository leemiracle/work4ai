<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 5 Options Analysis Module · fetched 2026-11-12 -->

# Options Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/helpers.py](financetoolkit/options/helpers.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/options_model.py](financetoolkit/options/options_model.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [tests/datasets/treasury_data.pickle](tests/datasets/treasury_data.pickle)
- [tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital.csv](tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital.csv)
- [tests/models/test_models_controller.py](tests/models/test_models_controller.py)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [tests/options/test_options_controller.py](tests/options/test_options_controller.py)
- [tests/portfolio/test_portfolio_controller.py](tests/portfolio/test_portfolio_controller.py)
- [tests/ratios/test_ratios_controller.py](tests/ratios/test_ratios_controller.py)
- [tests/test_toolkit_controller.py](tests/test_toolkit_controller.py)

</details>



The Options Analysis Module provides comprehensive tools for options pricing, Greeks calculation, and volatility surface analysis. This module enables users to perform theoretical options pricing using models like Black-Scholes and Binomial Trees, calculate over 18 different Greeks (including first, second, and third-order sensitivities), analyze market option chains, and calibrate Stochastic Volatility Inspired (SVI) volatility surfaces.

## Module Architecture

The Options module follows a controller-model architecture where the main `Options` class orchestrates specialized models for pricing, sensitivities, and surface calibration.

### Options Module Structure

```mermaid
graph TD
    A["Options Controller (options_controller.py)"] --> B["Black-Scholes (black_scholes_model.py)"]
    A --> C["Binomial Trees (binomial_trees_model.py)"]
    A --> D["Greeks (greeks_model.py)"]
    A --> E["SVI Surface (svi_model.py)"]
    A --> F["Exotics (exotics_model.py)"]
    
    B --> G["European Pricing"]
    B --> H["Implied Volatility (brentq)"]
    
    C --> I["American/European Trees"]
    C --> J["Recombining Nodes"]
    
    D --> K["1st Order (Delta, Vega, ...)"]
    D --> L["2nd Order (Gamma, Vanna, ...)"]
    D --> M["3rd Order (Speed, Color, ...)"]
    
    E --> N["Total Variance Calibration"]
    E --> O["Arbitrage Checks"]
    
    F --> P["Barrier Options"]
```

Sources: [financetoolkit/options/options_controller.py:10-23](), [financetoolkit/options/options_controller.py:35-40]()

### Integration with FinanceToolkit

The `Options` module is initialized within the main `Toolkit` controller, utilizing historical price data for volatility estimation and treasury data for risk-free rates.

```mermaid
flowchart LR
    subgraph Core ["financetoolkit/toolkit_controller.py"]
        T["Toolkit Class"]
    end

    subgraph OptionsSubsystem ["financetoolkit/options/"]
        OC["Options Controller"]
        BSM["black_scholes_model"]
        BTM["binomial_trees_model"]
        GM["greeks_model"]
        SVIM["svi_model"]
    end

    T -- "initializes" --> OC
    OC -- "uses" --> BSM
    OC -- "uses" --> BTM
    OC -- "uses" --> GM
    OC -- "uses" --> SVIM
```

Sources: [financetoolkit/options/options_controller.py:42-52](), [financetoolkit/options/options_controller.py:108-115]()

## Sub-Topic Overview

### 1. Black-Scholes and Pricing Models
The module implements the standard Black-Scholes-Merton formula for European options, including the calculation of $d_1$ and $d_2$. It also provides support for exotic options like Barrier options (Down-and-Out, Up-and-In, etc.) using the Reiner & Rubinstein (1991) closed-form formulas.

For details, see [Black-Scholes Model](#5.1).

Sources: [financetoolkit/options/black_scholes_model.py:92-133](), [financetoolkit/options/exotics_model.py:125-186]()

### 2. Greeks and Sensitivities
The toolkit calculates a comprehensive suite of 18+ Greeks. This includes first-order Greeks (Delta, Vega, Theta, Rho, Epsilon, Lambda), second-order Greeks (Gamma, Vanna, Charm, Vomma, Vera, Veta), and third-order Greeks (Speed, Zomma, Color, Ultima). These are derived from the Black-Scholes model to measure sensitivity to price, time, volatility, and interest rates.

For details, see [Greeks and Sensitivities](#5.2).

Sources: [financetoolkit/options/greeks_model.py:11-50](), [financetoolkit/options/greeks_model.py:148-177](), [financetoolkit/options/greeks_model.py:483-520]()

### 3. Binomial Trees, SVI Surface, and Implied Volatility
For American options, the module utilizes a Binomial Tree model that accounts for early exercise. It also features advanced volatility analysis, including:
* **Implied Volatility**: Numerical extraction from market prices using the Brent solver.
* **SVI Volatility Surface**: Calibration of the Stochastic Volatility Inspired (SVI) model to market total-variance observations, ensuring arbitrage-free parameterization.

For details, see [Binomial Trees, SVI Surface, and Implied Volatility](#5.3).

Sources: [financetoolkit/options/binomial_trees_model.py:198-225](), [financetoolkit/options/black_scholes_model.py:136-173](), [financetoolkit/options/svi_model.py:96-129]()

## Usage Summary

The module is typically accessed via the `toolkit.options` property. It supports both single-ticker analysis and bulk collection of metrics across option chains.

| Method | Description | Source |
|:---|:---|:---|
| `get_black_scholes_model` | Calculates theoretical European option prices. | [options_controller.py:221]() |
| `collect_all_greeks` | Returns a DataFrame with 18+ Greeks for the specified strikes. | [options_controller.py:1162]() |
| `get_binomial_model` | Prices options using Cox-Ross-Rubinstein binomial trees. | [options_controller.py:573]() |
| `get_implied_volatility` | Solves for $\sigma$ given a market price. | [options_controller.py:391]() |
| `get_option_chains` | Retrieves live Call/Put data from Yahoo Finance. | [options_model.py:46]() |

Sources: [financetoolkit/options/options_controller.py:68-76](), [financetoolkit/options/options_model.py:85-112]()

---

