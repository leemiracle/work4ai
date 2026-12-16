<!-- source: DeepWiki mcp.deepwiki.com · repo google/tf-quant-finance · page 3 Interest Rate Models · fetched 2026-11-12 -->

# Interest Rate Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/hjm/gaussian_hjm.py](tf_quant_finance/models/hjm/gaussian_hjm.py)
- [tf_quant_finance/models/hjm/gaussian_hjm_test.py](tf_quant_finance/models/hjm/gaussian_hjm_test.py)
- [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py](tf_quant_finance/models/hjm/quasi_gaussian_hjm.py)
- [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py](tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py)
- [tf_quant_finance/models/hjm/swaption_pricing.py](tf_quant_finance/models/hjm/swaption_pricing.py)
- [tf_quant_finance/models/hjm/swaption_pricing_test.py](tf_quant_finance/models/hjm/swaption_pricing_test.py)
- [tf_quant_finance/models/hjm/swaption_util.py](tf_quant_finance/models/hjm/swaption_util.py)
- [tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py](tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py)
- [tf_quant_finance/models/hull_white/BUILD](tf_quant_finance/models/hull_white/BUILD)
- [tf_quant_finance/models/hull_white/__init__.py](tf_quant_finance/models/hull_white/__init__.py)
- [tf_quant_finance/models/hull_white/bermudan_swaption_test.py](tf_quant_finance/models/hull_white/bermudan_swaption_test.py)
- [tf_quant_finance/models/hull_white/calibration.py](tf_quant_finance/models/hull_white/calibration.py)
- [tf_quant_finance/models/hull_white/calibration_test.py](tf_quant_finance/models/hull_white/calibration_test.py)
- [tf_quant_finance/models/hull_white/cap_floor.py](tf_quant_finance/models/hull_white/cap_floor.py)
- [tf_quant_finance/models/hull_white/cap_floor_test.py](tf_quant_finance/models/hull_white/cap_floor_test.py)
- [tf_quant_finance/models/hull_white/hull_white_test.py](tf_quant_finance/models/hull_white/hull_white_test.py)
- [tf_quant_finance/models/hull_white/one_factor.py](tf_quant_finance/models/hull_white/one_factor.py)
- [tf_quant_finance/models/hull_white/swaption.py](tf_quant_finance/models/hull_white/swaption.py)
- [tf_quant_finance/models/hull_white/swaption_test.py](tf_quant_finance/models/hull_white/swaption_test.py)
- [tf_quant_finance/models/hull_white/vector_hull_white.py](tf_quant_finance/models/hull_white/vector_hull_white.py)
- [tf_quant_finance/models/hull_white/zero_coupon_bond_option.py](tf_quant_finance/models/hull_white/zero_coupon_bond_option.py)
- [tf_quant_finance/models/hull_white/zero_coupon_bond_option_test.py](tf_quant_finance/models/hull_white/zero_coupon_bond_option_test.py)
- [tf_quant_finance/rates/BUILD](tf_quant_finance/rates/BUILD)
- [tf_quant_finance/rates/__init__.py](tf_quant_finance/rates/__init__.py)
- [tf_quant_finance/rates/forwards.py](tf_quant_finance/rates/forwards.py)
- [tf_quant_finance/rates/swap_curve_bootstrap.py](tf_quant_finance/rates/swap_curve_bootstrap.py)
- [tf_quant_finance/rates/swap_curve_common.py](tf_quant_finance/rates/swap_curve_common.py)
- [tf_quant_finance/rates/swap_curve_fit.py](tf_quant_finance/rates/swap_curve_fit.py)
- [tf_quant_finance/rates/swap_curve_test.py](tf_quant_finance/rates/swap_curve_test.py)

</details>



This page documents the interest rate models implemented in TensorFlow Quantitative Finance (TF Quant Finance). These models allow the simulation of interest rate dynamics, pricing of interest rate derivatives, and construction of interest rate curves. For information about option pricing using these models, see [Option Pricing](#2).

## Overview

Interest rate models are stochastic processes that describe the evolution of interest rates over time. The TF Quant Finance library implements several industry-standard models with a focus on short rate models (Hull-White) and forward rate models (Heath-Jarrow-Morton). These implementations leverage TensorFlow's computational capabilities, enabling efficient simulations, derivative pricing, and model calibration.

The library offers:
- One-factor and multi-factor Hull-White (HW) models
- Gaussian and Quasi-Gaussian Heath-Jarrow-Morton (HJM) models
- Tools for interest rate curve construction
- Functionality for pricing interest rate derivatives (swaptions, caps/floors, bond options)
- Model calibration methods

### Interest Rate Models Architecture

```mermaid
graph TD
    A["tf_quant_finance.models"] --> B["hull_white"]
    A --> C["hjm"]
    D["tf_quant_finance.rates"] --> E["swap_curve_fit"]
    D --> F["swap_curve_bootstrap"]
    
    subgraph "Hull-White Models"
        B --> B1["HullWhiteModel1F"]
        B --> B2["VectorHullWhiteModel"]
        B --> B3["Derivative Pricing"]
        B3 --> B31["swaption_price()"]
        B3 --> B32["cap_floor_price()"]
        B3 --> B33["bond_option_price()"]
        B --> B4["calibration"]
        B4 --> B41["calibration_from_swaptions()"]
        B4 --> B42["calibration_from_cap_floors()"]
    end
    
    subgraph "HJM Models"
        C --> C1["GaussianHJM"]
        C --> C2["QuasiGaussianHJM"]
        C --> C3["swaption_price()"]
    end
    
    subgraph "Rate Curve Construction"
        E --> E1["Optimization-based curve fitting"]
        F --> F1["Sequential bootstrapping"]
    end
    
    classDef main fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef method fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,D main
    class B1,B2,C1,C2 model
    class B31,B32,B33,B41,B42,C3,E1,F1 method
```

Sources: [tf_quant_finance/models/hull_white/__init__.py](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py](). [tf_quant_finance/rates/swap_curve_fit.py](). [tf_quant_finance/rates/swap_curve_bootstrap.py]().

## Hull-White Model

The Hull-White model is a widely used short rate model that extends the Vasicek model by allowing time-dependent parameters. This enables calibration to market data through the forward rate curve.

### Mathematical Formulation

In the one-factor Hull-White model, the short rate `r(t)` follows:

```
dr(t) = (θ(t) - a(t) * r(t)) dt + σ(t) dW(t)
```

Where:
- `a(t)` is the mean reversion rate
- `σ(t)` is the volatility
- `θ(t)` is determined to match the initial forward rate curve
- `W(t)` is a standard Brownian motion

For multi-factor models, correlated processes are used:

```
dr_i(t) = (θ_i(t) - a_i(t) * r_i(t)) dt + σ_i(t) dW_i(t)
```

Where `i` indexes the factors, and `W_i` are correlated Brownian motions.

### Model Implementation and Class Hierarchy

```mermaid
classDiagram
    class GenericItoProcess {
        <<abstract>>
        +sample_paths()
        #_drift_fn()
        #_volatility_fn()
    }
    
    class VectorHullWhiteModel {
        -_mean_reversion
        -_volatility
        -_corr_matrix
        -_initial_discount_rate_fn
        +sample_paths()
        +sample_discount_curve_paths()
        +discount_bond_price()
    }
    
    class HullWhiteModel1F {
        +sample_paths()
        +sample_discount_curve_paths()
        +discount_bond_price()
    }
    
    GenericItoProcess <|-- VectorHullWhiteModel
    VectorHullWhiteModel <|-- HullWhiteModel1F
```

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:35-138](). [tf_quant_finance/models/hull_white/one_factor.py:29-138](). [tf_quant_finance/models/hull_white/hull_white_test.py:29-60]().

### Key Capabilities

The Hull-White model implementation offers:

1. **Path Simulation**
   - Exact sampling when parameters are piecewise constant
   - Euler discretization for general parameter specifications
   - Support for various random number generators (pseudo-random, Sobol, Halton)

2. **Discount Bond Pricing**
   - Analytical pricing of zero-coupon bonds based on the simulated short rate

3. **Derivative Pricing**
   - Swaptions (European and Bermudan)
   - Caps and floors
   - Zero-coupon bond options

4. **Parameter Calibration**
   - From swaption market prices
   - From cap/floor market prices

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:288-636](). [tf_quant_finance/models/hull_white/swaption.py:42-314](). [tf_quant_finance/models/hull_white/calibration.py:56-89]().

### Example: Using the Hull-White One-Factor Model

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# Define mean-reversion as a piecewise constant function
mean_reversion = tff.math.piecewise.PiecewiseConstantFunc(
    jump_locations=[1.0, 2.0],
    values=[0.1, 0.2, 0.3],
    dtype=dtype)

# Define volatility as a piecewise constant function
volatility = tff.math.piecewise.PiecewiseConstantFunc(
    jump_locations=[0.5, 1.5],
    values=[0.01, 0.02, 0.01],
    dtype=dtype)

# Define the initial discount rate function
def discount_fn(x):
    return 0.01 * tf.ones_like(x, dtype=dtype)

# Create the Hull-White model
model = tff.models.hull_white.HullWhiteModel1F(
    mean_reversion=mean_reversion,
    volatility=volatility,
    initial_discount_rate_fn=discount_fn,
    dtype=dtype)

# Sample paths
times = np.linspace(0.0, 5.0, 101)
num_samples = 1000
paths = model.sample_paths(
    times,
    num_samples=num_samples,
    random_type=tff.math.random.RandomType.SOBOL,
    seed=[42, 42])
```

Sources: [tf_quant_finance/models/hull_white/hull_white_test.py:89-132](). [tf_quant_finance/models/hull_white/one_factor.py:55-95]().

## Heath-Jarrow-Morton (HJM) Model

The Heath-Jarrow-Morton (HJM) model is a forward rate model that directly models the evolution of the entire forward rate curve.

### Mathematical Formulation

The HJM model specifies the dynamics of the instantaneous forward rate `f(t,T)`:

```
df(t,T) = μ(t,T) dt + Σ σᵢ(t,T) dWᵢ(t)
```

Where:
- `μ(t,T)` is the drift term
- `σᵢ(t,T)` is the volatility for the i-th factor
- `Wᵢ(t)` are correlated Brownian motions

Under the risk-neutral measure, no-arbitrage conditions constrain the drift:

```
μ(t,T) = Σ σᵢ(t,T) ∫ₜᵀ σᵢ(t,u) du
```

Using the separability condition `σ(t,T) = σ(t)·h(T)` (often with `h(T) = e^(-kT)`), the HJM model can be reformulated as a Markovian model:

```
dx_i(t) = (Σⱼ y_ij(t) - k_i x_i(t)) dt + σ_i(t) dW_i(t)
dy_ij(t) = (ρ_ij σ_i(t)σ_j(t) - (k_i + k_j) y_ij(t)) dt
r(t) = Σᵢ x_i(t) + f(0, t)
```

### HJM Model Class Hierarchy

```mermaid
classDiagram
    class GenericItoProcess {
        <<abstract>>
        +sample_paths()
        #_drift_fn()
        #_volatility_fn()
    }
    
    class QuasiGaussianHJM {
        -_dim
        -_mean_reversion
        -_volatility
        -_corr_matrix
        -_initial_discount_rate_fn
        +sample_paths()
        +sample_discount_curve_paths()
    }
    
    class GaussianHJM {
        +sample_paths()
        +sample_discount_curve_paths()
    }
    
    GenericItoProcess <|-- QuasiGaussianHJM
    QuasiGaussianHJM <|-- GaussianHJM
```

Sources: [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:33-117](). [tf_quant_finance/models/hjm/gaussian_hjm.py:31-124](). 

### HJM Model Implementations

The library provides two implementations:

1. **GaussianHJM**
   - Volatility `σᵢ(t,T)` is deterministic
   - Allows exact computation of some quantities
   - Simpler and more computationally efficient

2. **QuasiGaussianHJM**
   - More general specification for volatility
   - Can depend on the short rate `r(t)`
   - Handles more complex interest rate dynamics

Both implementations support:
- Multi-factor modeling
- Path simulation using Euler discretization
- Discount curve path generation
- Swaption pricing

Sources: [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:288-457](). [tf_quant_finance/models/hjm/gaussian_hjm.py:351-521](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py:433-525]().

### Example: HJM Model Simulation

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

def discount_fn(x):
  return 0.01 * tf.ones_like(x, dtype=dtype)

# Create a 4-factor HJM model
process = tff.models.hjm.QuasiGaussianHJM(
    dim=4,
    mean_reversion=[0.03, 0.01, 0.02, 0.005],  # constant mean-reversion
    volatility=[0.01, 0.011, 0.015, 0.008],    # constant volatility
    initial_discount_rate_fn=discount_fn,
    dtype=dtype)

# Simulation times
times = np.array([0.1, 1.0, 2.0, 3.0])

# Sample paths
short_rate_paths, discount_paths, _, _ = process.sample_paths(
    times,
    num_samples=10000,
    time_step=0.1,
    random_type=tff.math.random.RandomType.STATELESS_ANTITHETIC,
    seed=[1, 2])
```

Sources: [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:85-117](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py:30-60]().

## Interest Rate Derivatives Pricing

The library provides functionality for pricing various interest rate derivatives using the implemented models.

### Pricing Process Flow

```mermaid
flowchart TD
    A["Model Selection\n(HW or HJM)"] --> B["Parameter Configuration\n(mean_reversion, volatility)"]
    B --> C["Market Data Inputs\n(yield curve, instrument details)"]
    C --> D["Pricing Method Selection\n(analytic or simulation-based)"]
    
    D --> |Analytic Method| E["Closed-Form Formulas"]
    D --> |Simulation Method| F["Monte Carlo Path Generation"]
    
    E --> G["Derivative Price"]
    F --> H["Path-wise Payoff Calculation"]
    H --> I["Expectation (Average)"]
    I --> G
    
    subgraph "Pricing Methods"
        E
        F
        H
        I
    end
```

Sources: [tf_quant_finance/models/hull_white/swaption.py:42-214](). [tf_quant_finance/models/hjm/swaption_pricing.py:37-244]().

### Available Pricing Functions

| Derivative Type | Hull-White Model | HJM Model |
|-----------------|------------------|-----------|
| European Swaptions | `hull_white.swaption_price()` | `hjm.swaption_price()` |
| Bermudan Swaptions | `hull_white.bermudan_swaption_price()` | - |
| Caps/Floors | `hull_white.cap_floor_price()` | - |
| Bond Options | `hull_white.bond_option_price()` | - |

Sources: [tf_quant_finance/models/hull_white/__init__.py:22-38](). [tf_quant_finance/models/hjm/swaption_pricing.py:37-63]().

### Example: Pricing a European Swaption

```python
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# Swaption details (1y x 1y swaption with quarterly payments)
expiries = tf.constant([1.0], dtype=dtype)
fixed_leg_payment_times = tf.constant([1.25, 1.5, 1.75, 2.0], dtype=dtype)
fixed_leg_daycount_fractions = 0.25 * tf.ones_like(fixed_leg_payment_times)
fixed_leg_coupon = 0.011 * tf.ones_like(fixed_leg_payment_times)
floating_leg_start_times = tf.constant([1.0, 1.25, 1.5, 1.75], dtype=dtype)
floating_leg_end_times = tf.constant([1.25, 1.5, 1.75, 2.0], dtype=dtype)
floating_leg_daycount_fractions = 0.25 * tf.ones_like(floating_leg_start_times)

# Constant zero rate curve
zero_rate_fn = lambda x: 0.01 * tf.ones_like(x, dtype=dtype)

# Price the swaption using Hull-White model
price = tff.models.hull_white.swaption_price(
    expiries=expiries,
    floating_leg_start_times=floating_leg_start_times,
    floating_leg_end_times=floating_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=floating_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    notional=100.0,
    mean_reversion=[0.03],
    volatility=[0.01],
    dtype=dtype)
```

Sources: [tf_quant_finance/models/hull_white/swaption_test.py:33-68](). [tf_quant_finance/models/hull_white/swaption.py:84-120]().

## Model Calibration

The library provides functions to calibrate model parameters to match market prices.

### Calibration Process

```mermaid
flowchart TD
    A["Market Prices\n(Swaptions or Caps/Floors)"] --> B["Initial Parameter Guess\n(mean_reversion, volatility)"]
    B --> C["Compute Model Prices"]
    C --> D["Calculate Error\n(Model vs. Market)"]
    D --> E{"Converged?"}
    E -->|"No"| F["Update Parameters\n(Optimizer Step)"]
    F --> C
    E -->|"Yes"| G["Final Calibrated Parameters"]
    
    subgraph "Optimization Loop"
        C
        D
        E
        F
    end
```

Sources: [tf_quant_finance/models/hull_white/calibration.py:56-543](). [tf_quant_finance/models/hull_white/calibration_test.py:28-70]().

### Available Calibration Functions

1. **Hull-White Calibration**:
   - `calibration_from_swaptions()`: Calibrates to swaption market prices
   - `calibration_from_cap_floors()`: Calibrates to cap/floor market prices

Both functions return a `CalibrationResult` containing:
- `mean_reversion`: Calibrated mean reversion parameter(s)
- `volatility`: Calibrated volatility parameter(s)

Sources: [tf_quant_finance/models/hull_white/calibration.py:40-53](). [tf_quant_finance/models/hull_white/__init__.py:16-18]().

### Example: Calibrating Hull-White from Swaption Prices

```python
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# Market data
market_prices = [1.5, 2.1, 2.6, 3.2, 3.9]  # Example market prices
expiries = [1.0, 2.0, 3.0, 4.0, 5.0]
tenors = [1.0, 2.0, 3.0, 4.0, 5.0]

# Prepare swaption details
floating_leg_start_times = [...] # Structure based on expiries and tenors
floating_leg_end_times = [...]
fixed_leg_payment_times = [...]
floating_leg_daycount_fractions = [...]
fixed_leg_daycount_fractions = [...]
fixed_leg_coupon = [...]

# Constant zero rate curve
zero_rate_fn = lambda x: 0.01 * tf.ones_like(x, dtype=dtype)

# Initial guess for parameters
initial_mean_reversion = 0.01
initial_volatility = 0.005

# Calibrate the model
calibration_result, converged, iterations = tff.models.hull_white.calibration_from_swaptions(
    prices=market_prices,
    expiries=expiries,
    floating_leg_start_times=floating_leg_start_times,
    floating_leg_end_times=floating_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=floating_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    notional=100.0,
    mean_reversion=initial_mean_reversion,
    volatility=initial_volatility,
    optimizer_fn=tff.math.optimizer.conjugate_gradient_minimize,
    dtype=dtype)
```

Sources: [tf_quant_finance/models/hull_white/calibration.py:98-184](). [tf_quant_finance/models/hull_white/calibration_test.py:157-204]().

## Interest Rate Curves

The rates module provides tools for constructing and manipulating interest rate curves.

### Curve Construction Methods

```mermaid
flowchart TD
    A["Market Instruments\n(Swaps, Bonds, etc.)"] --> B["Extract Cash Flows"]
    B --> C1["Present Value Matching\n(swap_curve_fit)"]
    B --> C2["Sequential Bootstrapping\n(swap_curve_bootstrap)"]
    
    C1 --> D1["Initial Curve Guess"]
    D1 --> E1["Compute Model Present Values"]
    E1 --> F1["Calculate Error"]
    F1 --> G1{"Converged?"}
    G1 -->|"No"| H1["Update Curve"]
    H1 --> E1
    G1 -->|"Yes"| I["Final Rate Curve"]
    
    C2 --> D2["Short Rate Determination"]
    D2 --> E2["Sequential Rate Calculation"]
    E2 --> I
    
    subgraph "Optimization Approach"
        D1
        E1
        F1
        G1
        H1
    end
    
    subgraph "Bootstrapping Approach"
        D2
        E2
    end
```

Sources: [tf_quant_finance/rates/swap_curve_fit.py:48-319](). [tf_quant_finance/rates/swap_curve_bootstrap.py:33-44]().

### Key Curve Construction Functions

1. **`swap_curve_fit`**: 
   - Uses optimization to find the curve that minimizes the error between model-implied and market prices
   - Supports OIS discounting
   - Can handle various interpolation methods

2. **`swap_curve_bootstrap`**:
   - Constructs a curve by sequentially solving for rates
   - More direct approach when the curve can be uniquely determined from instruments
   - Generally faster but less flexible than optimization

Both functions return a `SwapCurveBuilderResult` containing the rates, discount factors, and metadata about the construction process.

Sources: [tf_quant_finance/rates/__init__.py:27-28](). [tf_quant_finance/rates/swap_curve_common.py:20-52]().

### Example: Building a Swap Curve

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = np.float64

# Swap maturities and par rates
maturities = [1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 30.0]
par_swap_rates = [0.02855, 0.03097, 0.03134, 0.03152, 0.03181, 0.03230, 0.03270]

# Set up cash flow times and daycount fractions
float_leg_start_times = [np.arange(0.0, x, 0.25, dtype=dtype) for x in maturities]
float_leg_end_times = [np.arange(0.25, x + 0.1, 0.25, dtype=dtype) for x in maturities]
float_leg_daycount = [np.repeat(0.25, len(x)).astype(dtype) for x in float_leg_start_times]

fixed_leg_start_times = [np.arange(0.0, x, 0.5, dtype=dtype) for x in maturities]
fixed_leg_end_times = [np.arange(0.5, x + 0.1, 0.5, dtype=dtype) for x in maturities]
fixed_leg_daycount = [np.repeat(0.5, len(x)).astype(dtype) for x in fixed_leg_start_times]
fixed_leg_cashflows = [np.repeat(-r, len(s)).astype(dtype) 
                      for r, s in zip(par_swap_rates, fixed_leg_start_times)]

# Present values (all zeros for par swaps)
present_values = np.zeros(len(maturities), dtype=dtype)
initial_curve_rates = np.repeat(0.01, len(maturities), dtype=dtype)

# Construct the curve
result = tff.rates.swap_curve_fit(
    float_leg_start_times=float_leg_start_times,
    float_leg_end_times=float_leg_end_times,
    float_leg_daycount_fractions=float_leg_daycount,
    fixed_leg_start_times=fixed_leg_start_times,
    fixed_leg_end_times=fixed_leg_end_times,
    fixed_leg_daycount_fractions=fixed_leg_daycount,
    fixed_leg_cashflows=fixed_leg_cashflows,
    present_values=present_values,
    initial_curve_rates=initial_curve_rates,
    dtype=dtype)
```

Sources: [tf_quant_finance/rates/swap_curve_test.py:29-93](). [tf_quant_finance/rates/swap_curve_fit.py:89-171]().

## Integration with TF Quant Finance

Interest Rate Models integrate with other components of the TF Quant Finance library:

```mermaid
graph TD
    A["Interest Rate Models"] --> B["TF Math Module"]
    A --> C["TF Models Module"]
    A --> D["TF Black-Scholes"]
    
    B --> B1["Piecewise Functions"]
    B --> B2["Optimization"]
    B --> B3["Random Generation"]
    B --> B4["Root Finding"]
    
    C --> C1["GenericItoProcess"]
    C --> C2["Euler Sampling"]
    
    subgraph "Interest Rate Models Components"
        E["Hull-White Models"]
        F["HJM Models"]
        G["Rate Curves"]
    end
    
    subgraph "Applications"
        H["Swaption Pricing"]
        I["Cap/Floor Pricing"]
        J["Bond Option Pricing"]
        K["Model Calibration"]
    end
    
    A --> E
    A --> F
    A --> G
    
    E --> H
    E --> I
    E --> J
    E --> K
    F --> H
    G --> E
    G --> F
```

Sources: [tf_quant_finance/models/hull_white/__init__.py:14-40](). [tf_quant_finance/rates/__init__.py:14-41](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:16-29]().

### Key Integration Points

1. **Mathematical Utilities**:
   - `piecewise` for representing time-dependent parameters
   - `optimizer` for calibration and curve fitting
   - `random` for simulation methods
   - `interpolation` for rate curve interpolation

2. **Models Framework**:
   - Interest rate models inherit from `GenericItoProcess`
   - Share common simulation infrastructure with other stochastic processes

3. **Automatic Differentiation**:
   - Leverages TensorFlow's autodiff for sensitivity calculations
   - Enables efficient gradient-based optimization for calibration

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:17-29](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:17-26]().

## References

The implementation is based on standard industry references:

1. D. Brigo, F. Mercurio. Interest Rate Models - Theory and Practice. Second Edition. 2007.
2. Leif B. G. Andersen and Vladimir V. Piterbarg. Interest Rate Modeling. Volume II: Term Structure Models.
3. J. Hull, A. White. One factor interest rate models and the valuation of interest rate derivative securities. Journal of Financial and Quantitative Analysis. 1990.

---

