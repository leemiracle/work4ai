<!-- source: DeepWiki mcp.deepwiki.com · repo domokane/FinancePy · page 7 Usage Examples · fetched 2026-11-12 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinancePyManual.pdf](FinancePyManual.pdf)
- [README.md](README.md)
- [docs/FinancePyManual.pdf](docs/FinancePyManual.pdf)
- [docs/head.tex](docs/head.tex)
- [docs/make_user_guide.py](docs/make_user_guide.py)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/utils/solver_nm.py](financepy/utils/solver_nm.py)
- [version.py](version.py)

</details>



This page provides practical examples of how to use FinancePy for various financial tasks, including bond pricing, option pricing, curve construction, and risk management. These examples demonstrate the core equation of FinancePy: VALUATION = PRODUCT + MODEL + MARKET. For a detailed explanation of the architecture behind this equation, see [Architecture](#2).

## Overview of Using FinancePy

FinancePy can be installed using pip:

```
pip install financepy
```

To upgrade an existing installation:

```
pip install --upgrade financepy
```

The typical workflow for using FinancePy involves:

1. Creating financial products
2. Defining market data
3. Selecting pricing models
4. Calculating valuations and risk metrics

```mermaid
graph TD
    subgraph "FinancePy Workflow"
        A["1. Define Product"] --> D["4. Valuation/Risk"]
        B["2. Define Market Data"] --> D
        C["3. Select Model"] --> D
    end
```

Sources: [README.md:4-15](), [README.md:75-77]()

## Bond Pricing Examples

### Creating and Pricing a Fixed-Rate Bond

To price a bond, you need to:
1. Create a bond object specifying its characteristics
2. Define a valuation date
3. Calculate prices, yields, and risk measures

```mermaid
flowchart LR
    subgraph "Bond Pricing Process"
        direction LR
        A["Create Bond Instance"] --> B["Calculate Clean/Dirty Price"]
        B --> C["Calculate Yield to Maturity"]
        B --> D["Calculate Risk Measures\n(Duration, Convexity)"]
    end

    subgraph "Required Components"
        direction TB
        E["Bond Parameters\n- Issue Date\n- Maturity Date\n- Coupon Rate\n- Frequency\n- Day Count"]
        F["Market Data\n- Settlement Date\n- Discount Curve\n- Yield"]
    end

    E --> A
    F --> B
```

Sources: [financepy/products/bonds/bond.py:95-166]()

### Calculating Bond Yields and Prices

FinancePy offers multiple conventions for calculating bond yields and prices:

| Convention | Description | Use Case |
|------------|-------------|----------|
| UK_DMO | UK Debt Management Office | UK Gilts |
| US_TREASURY | US Treasury | US Treasury Bonds |
| US_STREET | US Street Convention | Corporate Bonds |
| CFETS | China Foreign Exchange Trade System | Chinese Bonds |

Here's how to calculate a bond's dirty price from yield to maturity:

```python
# Create a bond
bond = Bond(issue_dt, maturity_dt, coupon, freq_type, dc_type)

# Calculate dirty price from yield
dirty_price = bond.dirty_price_from_ytm(settle_dt, ytm, YTMCalcType.UK_DMO)

# Calculate clean price from yield
clean_price = bond.clean_price_from_ytm(settle_dt, ytm, YTMCalcType.UK_DMO)

# Calculate yield from price
ytm = bond.yield_to_maturity(settle_dt, clean_price, YTMCalcType.US_TREASURY)
```

Sources: [financepy/products/bonds/bond.py:240-309](), [financepy/products/bonds/bond.py:593-733]()

### Bond Risk Measures

FinancePy supports various bond risk metrics:

```python
# Calculate dollar duration (DV01)
dollar_duration = bond.dollar_duration(settle_dt, ytm)

# Calculate Macauley duration
macauley_duration = bond.macauley_duration(settle_dt, ytm)

# Calculate modified duration
modified_duration = bond.modified_duration(settle_dt, ytm)

# Calculate convexity
convexity = bond.convexity_from_ytm(settle_dt, ytm)

# Calculate key rate durations
key_rate_tenors, key_rate_durations = bond.key_rate_durations(settle_dt, ytm)
```

Sources: [financepy/products/bonds/bond.py:366-571]()

## Option Pricing Examples

### Pricing Equity Options

FinancePy provides classes for various types of equity options such as vanilla options, barrier options, American options, and more. Here's the general approach to pricing equity options:

```mermaid
flowchart LR
    subgraph "Equity Option Pricing"
        A["Define Option Parameters"] --> B["Create Option Object"]
        B --> C["Select Pricing Model"]
        C --> D["Provide Market Data"]
        D --> E["Calculate Option Value and Greeks"]
    end

    subgraph "Option Types"
        F["EquityVanillaOption"]
        G["EquityBarrierOption"]
        H["EquityAmericanOption"]
        I["EquityAsianOption"]
        J["EquityDigitalOption"]
    end

    subgraph "Models"
        K["BlackScholes"]
        L["FiniteDifference"]
        M["Tree Models"]
        N["Monte Carlo"]
    end

    subgraph "Market Data"
        O["Stock Price"]
        P["DiscountCurve"]
        Q["EquityVolSurface"]
        R["DividendCurve"]
    end
```

Sources: [README.md:35-36]()

### Option Pricing Process

The typical process for pricing an option follows these steps:

1. Create the option object specifying terms
2. Select a pricing model (e.g., Black-Scholes, Monte Carlo)
3. Provide market data (e.g., stock price, discount curve, volatility)
4. Calculate the option value and risk measures (Greeks)

Here's an example of the classes and methods you might use:

```python
# Create the option
option = EquityVanillaOption(expiry_dt, strike_price, option_type)

# Select model
model = BlackScholes(volatility)

# Provide market data
stock_price = 100.0
discount_curve = DiscountCurve(value_dt, discount_factors)
dividend_curve = DiscountCurve(value_dt, dividend_factors)

# Calculate price and Greeks
price = option.value(value_dt, stock_price, discount_curve, dividend_curve, model)
delta = option.delta(value_dt, stock_price, discount_curve, dividend_curve, model)
gamma = option.gamma(value_dt, stock_price, discount_curve, dividend_curve, model)
```

Sources: [README.md:36]()

## Curve Construction Examples

### Building Discount Curves

FinancePy offers several types of discount curves for present value calculations:

```mermaid
flowchart TD
    subgraph "Discount Curve Types"
        A["DiscountCurve (Base Class)"]
        A --> B["DiscountCurveFlat"]
        A --> C["DiscountCurveNS (Nelson-Siegel)"]
        A --> D["DiscountCurvePWF (Piecewise Flat)"]
        A --> E["DiscountCurvePWL (Piecewise Linear)"]
        A --> F["DiscountCurveZeros (From Zero Rates)"]
    end

    subgraph "Curve Construction Process"
        G["1. Select Instruments\n- Deposits\n- FRAs\n- Swaps\n- Bonds"]
        H["2. Define Bootstrap Method"]
        I["3. Build Curve"]
        J["4. Interpolate as Needed"]
        
        G --> H
        H --> I
        I --> J
    end
```

Sources: [README.md:70]()

### Creating Volatility Surfaces

Volatility surfaces map volatilities across strikes and expirations:

```python
# Create a volatility surface for equity options
equity_vol_surface = EquityVolSurface(value_dt, stock_price, strikes, expiry_dts, volatilities)

# Create a volatility surface for FX options
fx_vol_surface = FXVolSurface(value_dt, spot_fx_rate, currency_pair, volatilities, strikes, expiry_dts)

# Create a volatility surface for swaptions
swaption_vol_surface = SwaptionVolSurface(value_dt, volatilities, strikes, expiry_dts, swap_tenors)
```

Sources: [README.md:36]()

## Risk Management Examples

### Calculating Greeks

Greeks measure the sensitivity of option prices to various factors:

| Greek | Measures Sensitivity To | Calculation Method |
|-------|-------------------------|-------------------|
| Delta | Underlying Price | option.delta() |
| Gamma | Delta Change | option.gamma() |
| Vega | Volatility | option.vega() |
| Theta | Time Decay | option.theta() |
| Rho | Interest Rates | option.rho() |

```mermaid
flowchart LR
    subgraph "Risk Measurement Process"
        A["Financial Instrument"] --> B["Calculate Price"]
        B --> C["Calculate Risk Metrics"]
        C --> D1["First-Order Greeks\n- Delta\n- Theta\n- Rho\n- Vega"]
        C --> D2["Second-Order Greeks\n- Gamma\n- Vanna\n- Volga"]
        C --> D3["Scenario Analysis"]
    end
```

Sources: [README.md:43-45]()

### Portfolio Risk Analysis

For portfolio risk management, FinancePy allows you to:

1. Aggregate positions across multiple instruments
2. Calculate portfolio-level risk measures
3. Run scenario analyses and stress tests

```python
# Create a portfolio of instruments
portfolio = BondPortfolio()
portfolio.add(bond1, notional1)
portfolio.add(bond2, notional2)

# Calculate portfolio value
value = portfolio.value(value_dt, discount_curve)

# Calculate portfolio risk
duration = portfolio.duration(value_dt, discount_curve)
convexity = portfolio.convexity(value_dt, discount_curve)
```

Sources: [README.md:46]()

## Practical Integration Example

This example shows how the three components (Product, Model, Market) work together:

```mermaid
graph TD
    subgraph "Complete Bond Valuation Example"
        P1["1. Create Bond\nBond(issue_dt, maturity_dt, coupon, freq_type, dc_type)"]
        M1["2. Choose Valuation Method\n- Yield to Maturity\n- Discount Curve"]
        MD1["3. Provide Market Data\n- Settlement Date\n- Discount Curve or Yield"]
        V1["4. Calculate Value and Risk\n- Price\n- Duration\n- Convexity"]
        
        P1 --> V1
        M1 --> V1
        MD1 --> V1
    end

    subgraph "Complete Option Valuation Example"
        P2["1. Create Option\nEquityVanillaOption(expiry_dt, strike_price, option_type)"]
        M2["2. Choose Model\nBlackScholes(volatility)"]
        MD2["3. Provide Market Data\n- Stock Price\n- Discount Curve\n- Volatility Surface"]
        V2["4. Calculate Value and Risk\n- Price\n- Delta, Gamma\n- Vega, Theta"]
        
        P2 --> V2
        M2 --> V2
        MD2 --> V2
    end
```

Sources: [README.md:75-77]()

## Conclusion

This page has demonstrated how to use FinancePy for various financial tasks. The library follows a consistent pattern where valuation is the result of combining a product definition, a model, and market data. For more detailed examples, refer to the specific sections on [Bonds](#3.1), [Equity Products](#3.2), [FX Products](#3.3), and [Interest Rate Products](#3.4).

Remember that FinancePy is designed to be both easy to use and transparent, allowing users to examine the underlying calculations while still achieving good performance through Numba optimization.

Sources: [README.md:31-58](), [__init__.py:1-11](), [version.py:1-2]()

---

