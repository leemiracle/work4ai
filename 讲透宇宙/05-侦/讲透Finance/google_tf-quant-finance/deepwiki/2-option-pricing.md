<!-- source: DeepWiki mcp.deepwiki.com · repo google/tf-quant-finance · page 2 Option Pricing · fetched 2026-11-12 -->

# Option Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/black_scholes/__init__.py](tf_quant_finance/black_scholes/__init__.py)
- [tf_quant_finance/black_scholes/implied_vol_approximation.py](tf_quant_finance/black_scholes/implied_vol_approximation.py)
- [tf_quant_finance/black_scholes/implied_vol_approximation_test.py](tf_quant_finance/black_scholes/implied_vol_approximation_test.py)
- [tf_quant_finance/black_scholes/implied_vol_lib.py](tf_quant_finance/black_scholes/implied_vol_lib.py)
- [tf_quant_finance/black_scholes/implied_vol_lib_test.py](tf_quant_finance/black_scholes/implied_vol_lib_test.py)
- [tf_quant_finance/black_scholes/implied_vol_newton_root.py](tf_quant_finance/black_scholes/implied_vol_newton_root.py)
- [tf_quant_finance/black_scholes/implied_vol_newton_root_test.py](tf_quant_finance/black_scholes/implied_vol_newton_root_test.py)
- [tf_quant_finance/black_scholes/implied_vol_utils.py](tf_quant_finance/black_scholes/implied_vol_utils.py)
- [tf_quant_finance/black_scholes/vanilla_prices.py](tf_quant_finance/black_scholes/vanilla_prices.py)
- [tf_quant_finance/black_scholes/vanilla_prices_test.py](tf_quant_finance/black_scholes/vanilla_prices_test.py)
- [tf_quant_finance/experimental/american_option_pricing/BUILD](tf_quant_finance/experimental/american_option_pricing/BUILD)
- [tf_quant_finance/experimental/american_option_pricing/__init__.py](tf_quant_finance/experimental/american_option_pricing/__init__.py)
- [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py](tf_quant_finance/experimental/american_option_pricing/andersen_lake.py)
- [tf_quant_finance/experimental/american_option_pricing/andersen_lake_test.py](tf_quant_finance/experimental/american_option_pricing/andersen_lake_test.py)
- [tf_quant_finance/experimental/american_option_pricing/common.py](tf_quant_finance/experimental/american_option_pricing/common.py)
- [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py](tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py)
- [tf_quant_finance/experimental/american_option_pricing/exercise_boundary_test.py](tf_quant_finance/experimental/american_option_pricing/exercise_boundary_test.py)

</details>



This page provides a comprehensive overview of the option pricing functionality in TF Quant Finance. The library offers implementations for various option types including European options, binary options, barrier options, and experimental support for American options. All implementations leverage TensorFlow's computational capabilities, enabling efficient pricing of large batches of options with automatic differentiation support.

For interest rate modeling used in option pricing, see [Interest Rate Models](#3). For details on mathematical utilities that support option pricing, see [Mathematical Utilities](#5).

## Option Pricing Components

TF Quant Finance provides a comprehensive set of option pricing models, with the Black-Scholes model serving as the foundation for European options and extensions for more exotic derivatives.

### Option Pricing Module Hierarchy

```mermaid
graph TD
    TF["tf_quant_finance"] --> BS["black_scholes"]
    TF --> EXP["experimental"]
    
    BS --> VP["vanilla_prices.py"]
    BS --> IV["implied_vol_lib.py"]
    BS --> IVN["implied_vol_newton_root.py"]
    BS --> IVA["implied_vol_approximation.py"]
    
    VP --> OP["option_price()"]
    VP --> BP["binary_price()"]
    VP --> BAP["barrier_price()"]
    VP --> AON["asset_or_nothing_price()"]
    VP --> SP["swaption_price()"]
    
    EXP --> AOP["american_option_pricing"]
    
    AOP --> AL["andersen_lake.py"]
    AOP --> EB["exercise_boundary.py"]
```

Sources: [tf_quant_finance/black_scholes/__init__.py:14-64](), [tf_quant_finance/black_scholes/vanilla_prices.py:14-25](), [tf_quant_finance/experimental/american_option_pricing/__init__.py:1-12]()

## European Option Pricing

European options can only be exercised at expiration. TF Quant Finance implements the Black-Scholes model for pricing European options through the `option_price` function.

### Key Parameters for `option_price`

| Parameter | Description |
|-----------|-------------|
| `volatilities` | Volatilities to expiry |
| `strikes` | Strike prices of the options |
| `expiries` | Time to expiry for each option |
| `spots`/`forwards` | Current spot price or forward price (one must be provided) |
| `discount_rates`/`discount_factors` | Interest rates or discount factors for time value of money |
| `dividend_rates` | Continuous dividend rates on the underlying assets |
| `is_call_options` | Boolean tensor indicating whether each option is a call (True) or put (False) |
| `is_normal_volatility` | Whether to use normal (True) or lognormal (False) volatility model |

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:28-113]()

### European Option Pricing Process Flow

```mermaid
graph LR
    A["Inputs"] --> B["Validate Inputs"]
    B --> C["Convert to Tensors"]
    C --> D["Calculate Forward Prices"]
    D --> E["Determine Volatility Type"]
    
    E -->|"Lognormal Model"| F1["Calculate d1, d2"]
    E -->|"Normal Model"| F2["Calculate d1"]
    
    F1 --> G1["Compute Call Value:\nF*N(d1) - K*N(d2)"]
    F2 --> G2["Compute Call Value:\n(F-K)*N(d1) + σ*pdf(d1)"]
    
    G1 --> H["Apply Put-Call Conversion\nif needed"]
    G2 --> H
    
    H --> I["Apply Discounting"]
    I --> J["Return Option Prices"]
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:123-182]()

### European Option Usage Example

```python
import tf_quant_finance as tff

# Price a batch of 5 vanilla call options
volatilities = [0.0001, 102.0, 2.0, 0.1, 0.4]
forwards = [1.0, 2.0, 3.0, 4.0, 5.0]
strikes = [3.0]  # Will be broadcast to match other dimensions
expiries = 1.0   # Will be broadcast to shape [5]
prices = tff.black_scholes.option_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:44-60]()

## Binary and Asset-or-Nothing Options

Binary and asset-or-nothing options are derivatives that pay discrete amounts based on whether the option expires in-the-money.

### Binary Options

Binary options (also called digital options) pay a fixed amount if the option expires in-the-money and zero otherwise. The `binary_price` function implements this pricing.

```python
# Price a batch of binary call options
prices = tff.black_scholes.binary_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:449-548]()

### Asset-or-Nothing Options

Asset-or-nothing options pay out the value of the underlying asset if the option expires in-the-money, and nothing otherwise.

```python
# Price asset-or-nothing call options
prices = tff.black_scholes.asset_or_nothing_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:608-706]()

## Barrier Options

Barrier options have payoffs that depend on whether the underlying asset price reaches a specified barrier level during the option's lifetime.

### Types of Barrier Options

```mermaid
graph TD
    A["Barrier Options"] --> B["Knock-In\n(Option activates when\nbarrier is hit)"]
    A --> C["Knock-Out\n(Option terminates when\nbarrier is hit)"]
    
    B --> D["Up-and-In\n(Barrier above initial price)"]
    B --> E["Down-and-In\n(Barrier below initial price)"]
    
    C --> F["Up-and-Out\n(Barrier above initial price)"]
    C --> G["Down-and-Out\n(Barrier below initial price)"]
    
    D --> H["call_price = barrier_price(\nbarriers, is_barrier_down=False,\nis_knock_out=False, is_call_options=True)"]
    E --> I["put_price = barrier_price(\nbarriers, is_barrier_down=True,\nis_knock_out=False, is_call_options=False)"]
    F --> J["call_price = barrier_price(\nbarriers, is_barrier_down=False,\nis_knock_out=True, is_call_options=True)"]
    G --> K["put_price = barrier_price(\nbarriers, is_barrier_down=True,\nis_knock_out=True, is_call_options=False)"]
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:185-446]()

### Barrier Option Example

```python
# Calculate price of a down-and-out call option
barrier_price = tff.black_scholes.barrier_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    spots=spots,
    barriers=barriers,  # Barrier levels
    rebates=rebates,    # Payment if barrier is hit for knock-out
    is_barrier_down=True,
    is_knock_out=True,
    is_call_options=True)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:185-291]()

## Implied Volatility Calculation

TF Quant Finance provides methods to calculate implied volatility from option prices, which is essential for calibrating models and understanding market expectations.

### Implied Volatility Methods

The library offers two primary methods for computing implied volatility:

1. **Newton's Method** (`ImpliedVolMethod.NEWTON`): Uses Newton's root-finding algorithm to find accurate implied volatility values.
2. **Fast Approximation** (`ImpliedVolMethod.FAST_APPROX`): Uses the Stefanica-Radoicic algorithm for faster but approximate implied volatility calculations.

```mermaid
graph TD
    A["Option Price"] --> B["implied_vol()"]
    
    B --> C{"Method?"}
    
    C -->|"ImpliedVolMethod.FAST_APPROX"| D["implied_vol_approximation.py\nStefanica-Radoicic Algorithm"]
    C -->|"ImpliedVolMethod.NEWTON"| E["implied_vol_newton_root.py\nNewton's Method"]
    
    D --> F["Compute Implied Volatility\nfrom Polya Approximation"]
    E --> G["Initial Guess"]
    G --> H["Newton Root Finding"]
    H --> I{"Converged?"}
    
    I -->|"Yes"| J["Return Implied Vol"]
    I -->|"No"| K{"Max Iterations?"}
    
    K -->|"Yes"| L["Return Best Guess + Convergence Status"]
    K -->|"No"| H
    
    F --> M["Return Implied Vol"]
```

Sources: [tf_quant_finance/black_scholes/implied_vol_lib.py:24-171](), [tf_quant_finance/black_scholes/implied_vol_newton_root.py:36-185](), [tf_quant_finance/black_scholes/implied_vol_approximation.py:20-432]()

### Implied Volatility Example

```python
# Calculate implied volatility using Newton's method
implied_vols = tff.black_scholes.implied_vol(
    prices=market_prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    method=tff.black_scholes.ImpliedVolMethod.NEWTON)

# For faster but less precise results
approx_vols = tff.black_scholes.implied_vol(
    prices=market_prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    method=tff.black_scholes.ImpliedVolMethod.FAST_APPROX)
```

Sources: [tf_quant_finance/black_scholes/implied_vol_lib.py:35-140]()

## American Option Pricing

American options can be exercised at any time before expiration, making their pricing more complex than European options. TF Quant Finance provides an experimental implementation using the Andersen-Lake approximation.

### American Option Pricing Implementation

```mermaid
graph TD
    A["American Option"] --> B["andersen_lake()"]
    
    B --> C["Calculate European Option Price"]
    C --> D["Calculate Exercise Boundary"]
    
    D --> E["exercise_boundary()"]
    E --> F["Iterative Calculation\nvia Newton's Method"]
    F --> G["Converged Boundary"]
    
    G --> H["Gauss-Kronrod Integration\nover Early Exercise Premium"]
    H --> I["Add Early Exercise Premium\nto European Price"]
    I --> J["Return American Option Price"]
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-221](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:229-364]()

### American Option Example

```python
# Price American options using Andersen-Lake approximation
american_prices = tff.experimental.american_option_pricing.andersen_lake(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    spots=spots,
    discount_rates=discount_rates,
    dividend_rates=dividend_rates,
    is_call_options=is_call_options,
    grid_num_points=40,            # Number of time points in grid
    integration_num_points_kronrod=31,  # Points for numerical integration
    max_iterations_exercise_boundary=200)
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-148]()

## Comparing Option Types and Pricing Models

The following table summarizes the various option types and pricing models available in TF Quant Finance:

| Option Type | Function | File Location | Description |
|-------------|----------|---------------|-------------|
| European | `option_price()` | black_scholes/vanilla_prices.py | Standard call/put options exercisable at expiry |
| Binary | `binary_price()` | black_scholes/vanilla_prices.py | Fixed payout if option expires in-the-money |
| Asset-or-Nothing | `asset_or_nothing_price()` | black_scholes/vanilla_prices.py | Pays underlying asset value if in-the-money |
| Barrier | `barrier_price()` | black_scholes/vanilla_prices.py | Activates or terminates when price hits barrier |
| American | `andersen_lake()` | experimental/american_option_pricing/andersen_lake.py | Exercisable any time before expiry |
| Swaption | `swaption_price()` | black_scholes/vanilla_prices.py | Option on interest rate swaps |

Sources: [tf_quant_finance/black_scholes/__init__.py:14-64](), [tf_quant_finance/experimental/american_option_pricing/__init__.py:1-12]()

## Performance Considerations

- All functions support vectorized operations, allowing efficient pricing of large batches of options
- Calculations leverage TensorFlow's automatic differentiation for gradient-based tasks like hedging
- American option pricing is computationally more intensive due to the boundary calculation and numerical integration
- For large batches, consider using XLA compilation through `tf.function(jit_compile=True)` for improved performance

Sources: [tf_quant_finance/black_scholes/vanilla_prices_test.py:720-758]()

---

