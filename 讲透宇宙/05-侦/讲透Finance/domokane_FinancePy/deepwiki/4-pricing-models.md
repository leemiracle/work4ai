<!-- source: DeepWiki mcp.deepwiki.com · repo domokane/FinancePy · page 4 Pricing Models · fetched 2026-11-12 -->

# Pricing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/__init.py](financepy/__init.py)
- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/black_scholes_analytic.py](financepy/models/black_scholes_analytic.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/models/finite_difference.py](financepy/models/finite_difference.py)
- [financepy/models/gbm_process_simulator.py](financepy/models/gbm_process_simulator.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/utils/math.py](financepy/utils/math.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [golden_tests/TestFinBondZeroCoupon.py](golden_tests/TestFinBondZeroCoupon.py)
- [notebooks/models/FINGBMPROCESS_generatePaths.ipynb](notebooks/models/FINGBMPROCESS_generatePaths.ipynb)
- [notebooks/models/FINITE_DIFFERENCE.ipynb](notebooks/models/FINITE_DIFFERENCE.ipynb)
- [notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb](notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb)
- [notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb](notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



This document provides an overview of the pricing models available in the FinancePy library. Pricing models are essential components used to value financial instruments by combining product specifications with market data. For information about specific financial products that use these models, see [Financial Products](#3).

## Purpose and Scope

Pricing models in FinancePy implement various mathematical and numerical methods to determine the fair value of financial instruments. The library follows the equation:

`VALUATION = PRODUCT + MODEL + MARKET`

where:
- Products define the contractual terms and cash flows
- Models contain the mathematical valuation approaches
- Market data provides the necessary inputs like rates, volatilities, and prices

This separation of concerns allows for flexible valuation, where the same product can be valued using different models or market assumptions.

Sources: [financepy/models/black_scholes.py:15-39](), [financepy/models/finite_difference.py:1-51]()

## Model Architecture

The pricing model architecture in FinancePy consists of a base Model class with various implementations for different numerical methods and approximations.

### Model Hierarchy

```mermaid
classDiagram
    class Model {
        +value(spot_price, time_to_expiry, strike_price, risk_free_rate, dividend_rate, option_type)
    }
    Model <|-- BlackScholes
    BlackScholes --> BlackScholesTypes
    
    class BlackScholes {
        -volatility
        -bs_type
        -num_steps_per_year
        -num_paths
        -seed
        -use_sobol
        -params
        +value(spot_price, time_to_expiry, strike_price, risk_free_rate, dividend_rate, option_type)
    }
    
    class BlackScholesTypes {
        <<enumeration>>
        DEFAULT
        ANALYTICAL
        CRR_TREE
        BARONE_ADESI
        LSMC
        Bjerksund_Stensland
        FINITE_DIFFERENCE
        PSOR
    }
```

Sources: [financepy/models/black_scholes.py:25-33](), [financepy/models/black_scholes.py:39-64]()

### Valuation Process Flow

```mermaid
flowchart LR
    subgraph "Valuation Components"
        Product["Product\n(terms, cash flows)"]
        Model["Model\n(mathematical approach)"]
        Market["Market Data\n(rates, volatilities)"]
    end
    
    Product --> Valuation
    Model --> Valuation
    Market --> Valuation
    
    Valuation --> Result["Value/Risk Metrics"]
    
    subgraph "Example: Option Pricing"
        EquityOption["EquityOption\n- expiry\n- strike\n- option type"]
        BSModel["BlackScholes\n- volatility\n- method type"]
        MarketData["Market Data\n- spot price\n- discount curve\n- dividend curve"]
    end
    
    EquityOption -.-> Product
    BSModel -.-> Model
    MarketData -.-> Market
```

Sources: [financepy/models/black_scholes.py:69-77](), [financepy/products/equity/equity_american_option.py:57-64]()

## Available Models

FinancePy provides several types of pricing models to handle different financial instruments and market conditions.

### Black-Scholes and Variants

The Black-Scholes model is implemented with various extensions and solution methods:

| Model Type | Description | Key Features |
|------------|-------------|--------------|
| Analytical | Closed-form solutions | Fast, precise for European options |
| Barone-Adesi-Whaley | Analytical approximation | American option approximation |
| Bjerksund-Stensland | Analytical approximation | American option approximation |
| Implied Volatility | Root-finding algorithm | Calculates implied vol from price |

The model supports various option types including European calls/puts and American calls/puts.

Sources: [financepy/models/black_scholes_analytic.py:20-60](), [financepy/models/black_scholes_analytic.py:412-536]()

### Finite Difference Methods

Finite Difference methods solve the option pricing partial differential equations (PDEs) numerically:

```
0 = dV/dt + A*V
A = -risk_free_rate + mu*d/dx + 0.5*var*d²/dx²
```

Using the theta scheme for discretization:

```
[1-theta*dt*A]*V(t) = [1 + (1-theta)*dt*A]*V(t+dt)
```

Key parameters include:
- Grid size (num_samples)
- Number of time steps (num_time_steps)
- Theta parameter (0 = explicit, 0.5 = Crank-Nicolson, 1 = implicit)
- Wind parameter (governs treatment of first derivative)

Sources: [financepy/models/finite_difference.py:72-116](), [financepy/models/finite_difference.py:118-157]()

### Tree-Based Models

Tree-based models (like Cox-Ross-Rubinstein binomial trees) are used primarily for American options and other path-dependent derivatives. They represent the evolution of the underlying asset price as a discrete-time, discrete-state process.

The BlackScholes class provides an interface to tree-based methods through the CRR_TREE type.

Sources: [financepy/models/black_scholes.py:89-116](), [financepy/models/black_scholes.py:198-211]()

### Monte Carlo Methods

Monte Carlo simulation approaches include:

| Method | Description | Use Cases |
|--------|-------------|-----------|
| Standard GBM | Geometric Brownian Motion | European options, simple path-dependent |
| LSMC | Least Squares Monte Carlo | American options, complex exercise features |
| GBM Process Simulator | Multi-asset correlated simulation | Basket options, multi-asset derivatives |

The LSMC method uses regression techniques (polynomial fitting) to estimate continuation values for optimal exercise decisions.

Sources: [financepy/models/equity_lsmc.py:32-143](), [financepy/models/gbm_process_simulator.py:20-62]()

## Implementation Details

### Black-Scholes Implementation

The BlackScholes class is the primary implementation for option pricing. It supports multiple solution methods through the `bs_type` parameter:

```mermaid
flowchart TD
    Input["Inputs\n- spot_price\n- time_to_expiry\n- strike_price\n- risk_free_rate\n- dividend_rate\n- option_type\n- volatility"]
    
    Input --> BlackScholes["BlackScholes.value()"]
    
    BlackScholes --> OptionCheck{"Option Type?"}
    
    OptionCheck -->|"European Call/Put"| EuropeanMethod["Select Method"]
    OptionCheck -->|"American Call/Put"| AmericanMethod["Select Method"]
    
    EuropeanMethod -->|"ANALYTICAL"| BSAnalytic["bs_value()"]
    EuropeanMethod -->|"CRR_TREE"| CRRTree["crr_tree_val_avg()"]
    EuropeanMethod -->|"FINITE_DIFFERENCE"| FiniteDiff["black_scholes_fd()"]
    EuropeanMethod -->|"LSMC"| LSMC["equity_lsmc()"]
    
    AmericanMethod -->|"BARONE_ADESI"| BAW["baw_value()"]
    AmericanMethod -->|"CRR_TREE"| CRRTree
    AmericanMethod -->|"Bjerksund_Stensland"| BjerkSten["bjerksund_stensland_value()"]
    AmericanMethod -->|"FINITE_DIFFERENCE"| FiniteDiff
    AmericanMethod -->|"LSMC"| LSMC
    
    BSAnalytic --> Result["Option Value"]
    CRRTree --> Result
    FiniteDiff --> Result
    LSMC --> Result
    BAW --> Result
    BjerkSten --> Result
```

Sources: [financepy/models/black_scholes.py:69-278](), [financepy/models/black_scholes_analytic.py:25-59]()

### Finite Difference Implementation

The finite difference implementation follows these key steps:

1. Define the spatial grid (underlying asset prices)
2. Calculate finite difference matrices for derivatives
3. Set up the PDE operator matrix
4. Apply boundary conditions (option payoff at expiry)
5. Solve the system backward in time using the theta scheme

The implementation supports:
- Variable grid spacing
- Different wind schemes for first derivative treatment
- Digital (binary) option payoffs
- Smoothing of discontinuities at the strike

Sources: [financepy/models/finite_difference.py:183-282](), [financepy/models/finite_difference.py:14-70]()

### Monte Carlo Implementation

The Monte Carlo implementation in `equity_lsmc.py` uses:

1. Simulation of underlying asset paths using GBM
2. Regression-based estimation of continuation values
3. Backward induction to determine optimal exercise strategy
4. Path-wise valuation of the option

Different regression methods are supported through `FIT_TYPES`:
- HERMITE_E
- LAGUERRE
- HERMITE
- LEGENDRE
- CHEBYCHEV
- POLYNOMIAL

Sources: [financepy/models/equity_lsmc.py:19-26](), [financepy/models/equity_lsmc.py:32-143]()

## Usage Examples

### Basic Model Selection

To use a pricing model, instantiate it with appropriate parameters and pass it to a product's value method:

```python
# Create a model
model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.ANALYTICAL
)

# Use it to value an option
option_value = option.value(
    value_dt=valuation_date,
    stock_price=spot_price,
    discount_curve=discount_curve,
    dividend_curve=dividend_curve,
    model=model
)
```

For American options, appropriate model types must be used:

```python
# For American options, use a tree method
american_model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.CRR_TREE,
    num_steps_per_year=100
)
```

Sources: [financepy/products/equity/equity_american_option.py:57-106](), [financepy/models/black_scholes.py:174-234]()

### Advanced Model Configuration

For more complex models like Finite Difference:

```python
# Finite Difference model for an American option
fd_model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.FINITE_DIFFERENCE,
    params={
        "num_time_steps": 50,
        "num_samples": 200,
        "num_std": 5,
        "theta": 0.5
    }
)
```

For Monte Carlo simulation with Least Squares Method:

```python
# LSMC model for American option
lsmc_model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.LSMC,
    num_paths=10000,
    num_steps_per_year=50,
    seed=42,
    params={
        "poly_degree": 3,
        "fit_type": FIT_TYPES.HERMITE_E
    }
)
```

Sources: [financepy/models/black_scholes.py:44-66](), [financepy/models/equity_lsmc.py:32-143]()

## Performance Considerations

Different models have different performance characteristics:

| Model Type | Speed | Accuracy | Memory Usage | Use Cases |
|------------|-------|----------|--------------|-----------|
| Analytical | Fastest | High for European | Very Low | European options, real-time pricing |
| Tree Methods | Medium | Depends on steps | Medium | American options, structured products |
| Finite Difference | Slow | High with sufficient grid | High | Path-dependent options, complex features |
| Monte Carlo | Slowest | Depends on paths | Very High | Multi-asset, complex path dependence |

The appropriate model should be selected based on the product complexity, required accuracy, and performance constraints.

Sources: [financepy/models/black_scholes.py:69-278](), [financepy/models/finite_difference.py:183-282]()

---

