<!-- source: DeepWiki mcp.deepwiki.com · repo domokane/FinancePy · page 5 Market Data · fetched 2026-11-12 -->

# Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)

</details>



## Purpose and Scope

This page documents the market data representations in the FinancePy library. Market data in FinancePy refers to the various financial data structures that represent market conditions such as interest rates, volatilities, and other parameters needed for financial instrument valuation. These components are fundamental to the valuation framework, following the equation: VALUATION = PRODUCT + MODEL + MARKET.

For specific information about discount curve implementations, see [Discount Curves](#5.1). For volatility surface implementations, see [Volatility Surfaces](#5.2). For information about other market data representations like yield curves, see [Other Market Data](#5.3).

## Market Data Architecture

The market data components in FinancePy are organized into a hierarchy of specialized classes that represent different market data types. Each market data class is designed to provide the necessary information for pricing specific types of financial instruments.

### Market Data Class Hierarchy

```mermaid
classDiagram
    class "DiscountCurve" {
        +value_dt: Date
        +df(dates): float
        +df_t(times): float
        +zero_rate(dates): float
        +fwd(dates): float
        +fwd_rate(start_dt, end_dt): float
        +bump(bump_size): DiscountCurve
    }
    
    class "DiscountCurveFlat" {
        +flat_rate: float
        +freq_type: FrequencyTypes
        +dc_type: DayCountTypes
    }
    
    class "DiscountCurvePWF" {
        +times: array
        +_zero_dts: list
        +_zero_rates: array
    }
    
    class "DiscountCurveZeros" {
        +zero_dts: list
        +zero_rates: array
        +interpolator: Interpolator
    }
    
    class "VolatilitySurface" {
        +value_dt: Date
        +volatility(strike, expiry_dt): float
    }
    
    class "FXVolSurface" {
        +spot_fx_rate: float
        +currency_pair: str
        +atm_vols: array
        +ms_25_delta_vols: array
        +rr_25_delta_vols: array
    }
    
    class "FXVolSurfacePlus" {
        +ms_10_delta_vols: array
        +rr_10_delta_vols: array
        +alpha: float
    }
    
    class "EquityVolSurface" {
        +stock_price: float
        +strikes: array
        +expiry_dts: list
        +volatility_grid: array
    }
    
    class "SwaptionVolSurface" {
        +expiry_dts: list
        +fwd_swap_rates: array
        +strike_grid: array
        +vol_grid: array
    }
    
    DiscountCurve <|-- DiscountCurveFlat
    DiscountCurve <|-- DiscountCurvePWF
    DiscountCurve <|-- DiscountCurveZeros
    
    VolatilitySurface <|-- FXVolSurface
    FXVolSurface <|-- FXVolSurfacePlus
    VolatilitySurface <|-- EquityVolSurface
    VolatilitySurface <|-- SwaptionVolSurface
```

Sources: 
- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)

### Market Data in the Valuation Framework

Market data forms one of the three critical components in the FinancePy valuation framework:

```mermaid
graph LR
    subgraph "Valuation Framework"
        Product["Financial Product"]
        Model["Pricing Model"]
        Market["Market Data"]
        Valuation["Valuation/Price"]
    end
    
    Product --> Valuation
    Model --> Valuation
    Market --> Valuation
    
    subgraph "Market Data Components"
        Curves["Discount Curves"]
        Surfaces["Volatility Surfaces"]
        Other["Other Market Data"]
    end
    
    Market --- Curves
    Market --- Surfaces
    Market --- Other
```

Sources:
- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)

## Discount Curves

Discount curves are fundamental market data components that represent the time value of money. They are used to calculate the present value of future cash flows by providing discount factors for specific dates.

### Types of Discount Curves

FinancePy implements several types of discount curves:

1. **Base Discount Curve** (`DiscountCurve`): An abstract base class that defines the interface for all discount curves.
2. **Flat Discount Curve** (`DiscountCurveFlat`): A simple curve based on a single zero rate, useful for quick analysis.
3. **Piecewise Flat Discount Curve** (`DiscountCurvePWF`): A curve with piecewise flat zero rates.
4. **Zero Rate Discount Curve** (`DiscountCurveZeros`): A curve constructed from dates and corresponding zero rates.

### Key Methods of Discount Curves

Discount curves provide several key methods for financial calculations:

| Method | Description |
|--------|-------------|
| `df(dates)` | Returns discount factors for given dates |
| `df_t(times)` | Returns discount factors for given times |
| `zero_rate(dates)` | Returns zero rates for given dates |
| `cc_rate(dates)` | Returns continuously compounded rates |
| `fwd(dates)` | Returns forward rates at given dates |
| `fwd_rate(start_dt, date_or_tenor)` | Returns forward rate between two dates |
| `bump(bump_size)` | Returns a new curve with rates bumped by specified amount |
| `survival_prob(date)` | Returns survival probability to specified date |

### Discount Curve Construction

Discount curves can be constructed from various inputs:

```python
# Creating a flat discount curve
flat_curve = DiscountCurveFlat(
    value_dt=Date(1, 1, 2020),
    flat_rate=0.05,  # 5%
    freq_type=FrequencyTypes.CONTINUOUS,
    dc_type=DayCountTypes.ACT_ACT_ISDA
)

# Creating a curve from dates and rates
dates = [Date(1, 1, 2020), Date(1, 1, 2021), Date(1, 1, 2022)]
rates = [0.03, 0.04, 0.045]
zero_curve = DiscountCurveZeros(
    value_dt=dates[0],
    zero_dts=dates,
    zero_rates=rates,
    freq_type=FrequencyTypes.ANNUAL,
    dc_type=DayCountTypes.ACT_365,
    interp_type=InterpTypes.LINEAR_ZERO_RATES
)
```

Sources:
- [financepy/market/curves/discount_curve.py:25-469](financepy/market/curves/discount_curve.py:25-469)
- [financepy/market/curves/discount_curve_flat.py:25-121](financepy/market/curves/discount_curve_flat.py:25-121)
- [financepy/market/curves/discount_curve_pwf.py:22-235](financepy/market/curves/discount_curve_pwf.py:22-235)
- [financepy/market/curves/discount_curve_zeros.py:23-134](financepy/market/curves/discount_curve_zeros.py:23-134)

## Volatility Surfaces

Volatility surfaces represent the volatility of an underlying asset across different strikes and expiry dates. They are essential for pricing options and other derivatives.

### Types of Volatility Surfaces

FinancePy implements various volatility surface classes for different asset classes:

1. **FX Volatility Surface** (`FXVolSurface`): Represents volatility for FX options.
2. **Enhanced FX Volatility Surface** (`FXVolSurfacePlus`): An extended FX volatility surface with additional features.
3. **Equity Volatility Surface** (`EquityVolSurface`): Represents volatility for equity options.
4. **Swaption Volatility Surface** (`SwaptionVolSurface`): Represents volatility for interest rate swaptions.

### Volatility Surface Construction

```mermaid
graph TD
    subgraph "Volatility Surface Construction"
        MD["Market Data Inputs"]
        CALIB["Calibration Process"]
        VS["Volatility Surface"]
        INTERP["Interpolation"]
    end
    
    MD -->|"ATM, RR, MS vols"| CALIB
    CALIB -->|"Calibrated parameters"| VS
    VS -->|"query at any strike/expiry"| INTERP
    
    subgraph "Market Data Inputs (FX Example)"
        ATM["ATM Volatilities"]
        RR["Risk Reversals"]
        MS["Market Strangles"]
        TENORS["Expiry Tenors"]
    end
    
    ATM --> MD
    RR --> MD
    MS --> MD
    TENORS --> MD
    
    subgraph "Volatility Function Types"
        CLARK["CLARK"]
        SABR["SABR"]
        BBG["Bloomberg"]
        SVI["SVI/SSVI"]
    end
    
    CLARK --> CALIB
    SABR --> CALIB
    BBG --> CALIB
    SVI --> CALIB
```

Sources:
- [financepy/market/volatility/fx_vol_surface.py:42-526](financepy/market/volatility/fx_vol_surface.py:42-526)
- [financepy/market/volatility/fx_vol_surface_plus.py:41-534](financepy/market/volatility/fx_vol_surface_plus.py:41-534)
- [financepy/market/volatility/equity_vol_surface.py:41-257](financepy/market/volatility/equity_vol_surface.py:41-257)
- [financepy/market/volatility/swaption_vol_surface.py:41-224](financepy/market/volatility/swaption_vol_surface.py:41-224)

### FX Volatility Surface

The FX volatility surface is constructed from the following market data:

- **ATM Volatilities**: Volatilities for at-the-money options at different tenors
- **Risk Reversals (RR)**: Difference in implied volatility between equidistant OTM call and put
- **Market Strangles (MS)**: Average premium of equidistant OTM call and put

Example of creating an FX volatility surface:

```python
fx_vol_surface = FXVolSurface(
    value_dt=Date(1, 1, 2020),
    spot_fx_rate=1.3000,  # EUR/USD
    currency_pair="EURUSD",
    notional_currency="USD",
    domestic_curve=dom_curve,  # USD curve
    foreign_curve=for_curve,  # EUR curve
    tenors=["1M", "3M", "6M", "1Y", "2Y"],
    atm_vols=[10.0, 11.0, 11.5, 12.0, 12.5],  # percentages
    ms_25_delta_vols=[0.5, 0.6, 0.7, 0.8, 0.9],
    rr_25_delta_vols=[-0.3, -0.4, -0.5, -0.6, -0.7],
    atm_method=FinFXATMMethod.FWD_DELTA_NEUTRAL,
    delta_method=FinFXDeltaMethod.SPOT_DELTA,
    vol_func_type=VolFuncTypes.CLARK
)
```

### Equity Volatility Surface

The equity volatility surface is constructed from market data for different strikes and expiries:

```python
equity_vol_surface = EquityVolSurface(
    value_dt=Date(1, 1, 2020),
    stock_price=100.0,
    discount_curve=discount_curve,
    dividend_curve=dividend_curve,
    expiry_dts=[Date(1, 1, 2021), Date(1, 1, 2022)],
    strikes=np.array([80, 90, 100, 110, 120]),
    volatility_grid=np.array([
        [0.25, 0.23],  # volatilities for strike 80
        [0.22, 0.20],  # for strike 90
        [0.20, 0.18],  # for strike 100 (ATM)
        [0.22, 0.20],  # for strike 110
        [0.25, 0.23]   # for strike 120
    ]),
    vol_func_type=VolFuncTypes.SABR
)
```

### Swaption Volatility Surface

The swaption volatility surface is constructed with strike and volatility grids:

```python
swaption_vol_surface = SwaptionVolSurface(
    value_dt=Date(1, 1, 2020),
    expiry_dts=[Date(1, 1, 2021), Date(1, 1, 2022)],
    fwd_swap_rates=[0.02, 0.025],  # forward swap rates
    strike_grid=np.array([
        [0.01, 0.015],
        [0.02, 0.025],  # ATM strikes
        [0.03, 0.035]
    ]),
    vol_grid=np.array([
        [0.22, 0.20],
        [0.20, 0.18],  # ATM vols
        [0.22, 0.20]
    ]),
    vol_func_type=VolFuncTypes.SABR
)
```

Sources:
- [financepy/market/volatility/fx_vol_surface.py:534-622](financepy/market/volatility/fx_vol_surface.py:534-622)
- [financepy/market/volatility/fx_vol_surface_plus.py:1199-1267](financepy/market/volatility/fx_vol_surface_plus.py:1199-1267)
- [financepy/market/volatility/equity_vol_surface.py:258-458](financepy/market/volatility/equity_vol_surface.py:258-458)
- [financepy/market/volatility/swaption_vol_surface.py:379-434](financepy/market/volatility/swaption_vol_surface.py:379-434)

## Market Data Usage

Market data components are used throughout FinancePy for pricing and risk calculations. Here are some common usage patterns:

### Using Discount Curves for Present Value Calculations

```mermaid
graph TD
    Product["Financial Product"]
    CFs["Future Cash Flows"]
    DFs["Discount Factors"]
    DC["Discount Curve"]
    PV["Present Value"]
    
    Product -->|"generates"| CFs
    CFs -->|"require"| DFs
    DC -->|"provides"| DFs
    CFs -->|"multiplied by"| DFs
    DFs -->|"summed to get"| PV
```

Example of using a discount curve to price a bond:

```python
bond = Bond(
    issue_dt=Date(1, 1, 2020),
    maturity_dt=Date(1, 1, 2025),
    coupon=0.05,
    freq_type=FrequencyTypes.ANNUAL,
    accrual_type=DayCountTypes.ACT_ACT_ISDA
)

# Calculate the clean price
clean_price = bond.clean_price(
    settlement_dt=Date(1, 1, 2021),
    discount_curve=discount_curve
)

# Calculate z-spread
z_spread = bond.z_spread(
    settlement_dt=Date(1, 1, 2021),
    clean_price=98.0,
    discount_curve=discount_curve
)
```

### Using Volatility Surfaces for Option Pricing

```mermaid
graph TD
    Option["Option Product"]
    VS["Volatility Surface"]
    K["Strike"]
    T["Expiry"]
    Vol["Implied Volatility"]
    Model["Option Pricing Model"]
    Price["Option Price"]
    
    Option -->|"has"| K
    Option -->|"has"| T
    K -->|"input to"| VS
    T -->|"input to"| VS
    VS -->|"provides"| Vol
    Vol -->|"input to"| Model
    Model -->|"calculates"| Price
```

Example of using a volatility surface to price an FX option:

```python
fx_option = FXVanillaOption(
    expiry_dt=Date(1, 1, 2021),
    strike_fx_rate=1.35,
    currency_pair="EURUSD",
    option_type=OptionTypes.EUROPEAN_CALL,
    notional=1000000,
    prem_currency="USD"
)

# Get implied volatility from surface
strike = fx_option.strike_fx_rate
expiry_dt = fx_option.expiry_dt
implied_vol = fx_vol_surface.vol_from_strike_date(strike, expiry_dt)

# Create model with implied volatility
model = BlackScholes(implied_vol)

# Price the option
option_value = fx_option.value(
    value_dt=Date(1, 1, 2020),
    spot_fx_rate=1.3000,
    domestic_curve=dom_curve,
    foreign_curve=for_curve,
    model=model
)
```

### Market Data in Risk Calculations

Market data is also crucial for risk calculations and scenario analysis:

```mermaid
graph TD
    MD["Market Data"]
    Bump["Bumped Market Data"]
    BaseVal["Base Valuation"]
    BumpVal["Bumped Valuation"]
    Risk["Risk Measure"]
    
    MD -->|"bump"| Bump
    MD -->|"value with"| BaseVal
    Bump -->|"value with"| BumpVal
    BaseVal -->|"compare"| Risk
    BumpVal -->|"compare"| Risk
```

Example of calculating interest rate sensitivity:

```python
# Original price with base curve
base_price = bond.clean_price(
    settlement_dt=Date(1, 1, 2021),
    discount_curve=discount_curve
)

# Bumped curve (parallel shift of 1 basis point)
bumped_curve = discount_curve.bump(0.0001)  # 1bp = 0.01%

# Price with bumped curve
bumped_price = bond.clean_price(
    settlement_dt=Date(1, 1, 2021),
    discount_curve=bumped_curve
)

# DV01 - Dollar value of 1 basis point
dv01 = bumped_price - base_price
```

Sources:
- [financepy/market/curves/discount_curve.py:384-401](financepy/market/curves/discount_curve.py:384-401)
- [unit_tests/test_FinBondZSpread.py:19-118](unit_tests/test_FinBondZSpread.py:19-118)
- [financepy/products/fx/fx_vanilla_option.py:248-400](financepy/products/fx/fx_vanilla_option.py:248-400)
- [golden_tests/TestFinIborCurveRiskEngine.py:62-81](golden_tests/TestFinIborCurveRiskEngine.py:62-81)
- [golden_tests/TestFinIborBenchmarksReport.py:29-182](golden_tests/TestFinIborBenchmarksReport.py:29-182)

## Conclusion

Market data components form a critical part of the FinancePy valuation framework, providing the necessary representations of market conditions for pricing financial instruments. The library offers a comprehensive set of classes for representing various types of market data, from discount curves to volatility surfaces, with flexible construction methods and interpolation techniques.

These components are designed to be composable with the product and model components to form a complete valuation system according to the equation VALUATION = PRODUCT + MODEL + MARKET.

---

