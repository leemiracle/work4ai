<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 9 Examples and Usage · fetched 2026-11-12 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.sln](QuantLib.sln)
- [ql/instruments/barrieroption.cpp](ql/instruments/barrieroption.cpp)
- [ql/instruments/barrieroption.hpp](ql/instruments/barrieroption.hpp)
- [ql/instruments/vanillaoption.cpp](ql/instruments/vanillaoption.cpp)
- [ql/instruments/vanillaoption.hpp](ql/instruments/vanillaoption.hpp)
- [ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp](ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp)
- [ql/pricingengines/vanilla/analyticdividendeuropeanengine.hpp](ql/pricingengines/vanilla/analyticdividendeuropeanengine.hpp)
- [test-suite/asianoptions.cpp](test-suite/asianoptions.cpp)
- [test-suite/barrieroption.cpp](test-suite/barrieroption.cpp)
- [test-suite/basketoption.cpp](test-suite/basketoption.cpp)
- [test-suite/cliquetoption.cpp](test-suite/cliquetoption.cpp)
- [test-suite/digitaloption.cpp](test-suite/digitaloption.cpp)
- [test-suite/europeanoption.cpp](test-suite/europeanoption.cpp)
- [test-suite/forwardoption.cpp](test-suite/forwardoption.cpp)
- [test-suite/jumpdiffusion.cpp](test-suite/jumpdiffusion.cpp)
- [test-suite/quantooption.cpp](test-suite/quantooption.cpp)

</details>



This document provides an overview of the comprehensive example programs that demonstrate QuantLib usage across various financial domains. These examples serve as practical tutorials showing how to implement real-world quantitative finance calculations using the library's core components.

For information about the underlying financial instrument implementations, see [Core Financial Library](#2). For details about the mathematical infrastructure supporting these examples, see [Mathematical Infrastructure](#2.6). For testing and validation of these implementations, see [Testing Framework](#5).

## Purpose and Example Structure

The QuantLib examples are organized into focused demonstrations that showcase different aspects of quantitative finance modeling. Each example is a complete, standalone program that illustrates specific workflows, from basic instrument pricing to advanced model calibration and risk management calculations.

### Example Categories and Organization

```mermaid
graph TD
    Examples["Examples Directory"] --> Basic["Basic Usage Examples"]
    Examples --> Options["Option Pricing Examples"] 
    Examples --> FixedIncome["Fixed Income Examples"]
    Examples --> Advanced["Advanced Modeling Examples"]
    
    Basic --> EquityOpt["EquityOption.cpp"]
    Basic --> Bonds["Bonds.cpp"]
    Basic --> FRA["FRA.cpp"]
    
    Options --> Replication["Replication.cpp"]
    Options --> DiscreteHedging["DiscreteHedging.cpp"]
    Options --> ConvertibleBonds["ConvertibleBonds.cpp"]
    
    FixedIncome --> BermudanSwaption["BermudanSwaption.cpp"]
    FixedIncome --> FittedBondCurve["FittedBondCurve.cpp"]
    FixedIncome --> CallableBonds["CallableBonds.cpp"]
    FixedIncome --> Repo["Repo.cpp"]
    
    Advanced --> Gaussian1dModels["Gaussian1dModels.cpp"]
    Advanced --> LatentModel["LatentModel.cpp"]
    Advanced --> BasketLosses["BasketLosses.cpp"]
    Advanced --> CVAIRS["CVAIRS.cpp"]
    Advanced --> MultidimIntegral["MultidimIntegral.cpp"]
    Advanced --> GlobalOptimizer["GlobalOptimizer.cpp"]
```

Sources: Examples directory structure, individual example files listed above

### Core Example Components and Workflow

```mermaid
graph LR
    MarketData["Market Data Setup"] --> Curves["Term Structure Construction"]
    Curves --> Instruments["Financial Instruments"]
    Instruments --> Engines["Pricing Engines"]
    Engines --> Results["Pricing Results"]
    
    MarketData --> SimpleQuote
    MarketData --> Handle
    
    Curves --> YieldTermStructure
    Curves --> VolatilityTermStructure
    Curves --> DefaultProbabilityTermStructure
    
    Instruments --> VanillaOption
    Instruments --> FixedRateBond
    Instruments --> VanillaSwap
    Instruments --> ForwardRateAgreement
    
    Engines --> AnalyticEuropeanEngine
    Engines --> DiscountingBondEngine
    Engines --> TreeSwaptionEngine
    Engines --> MonteCarloEngine
    
    Results --> NPV
    Results --> Greeks
    Results --> Calibration["Model Calibration"]
```

Sources: [Examples/EquityOption/EquityOption.cpp:100-112](), [Examples/Bonds/Bonds.cpp:260-270](), [Examples/BermudanSwaption/BermudanSwaption.cpp:98-108]()

## Basic Financial Instrument Examples

The foundational examples demonstrate core QuantLib patterns for pricing standard financial instruments using market-standard approaches.

### Option Pricing Foundations

The `EquityOption` example showcases multiple pricing methodologies for vanilla options:

| Pricing Method | Engine Class | Suitable For |
|---|---|---|
| Black-Scholes | `AnalyticEuropeanEngine` | European options |
| Binomial Trees | `BinomialVanillaEngine` | American/Bermudan exercise |
| Monte Carlo | `MCEuropeanEngine` | Path-dependent features |
| Finite Difference | `FdBlackScholesVanillaEngine` | Early exercise, barriers |

Key workflow components:
- `BlackScholesMertonProcess` for underlying dynamics
- `PlainVanillaPayoff` for standard option payoffs  
- `EuropeanExercise`, `AmericanExercise`, `BermudanExercise` for exercise styles

Sources: [Examples/EquityOption/EquityOption.cpp:111-117](), [Examples/EquityOption/EquityOption.cpp:122-129](), [Examples/EquityOption/EquityOption.cpp:241-253]()

### Bond Pricing Infrastructure

The `Bonds` example demonstrates term structure construction and bond valuation:

```mermaid
graph TD
    RateHelpers["Rate Helpers"] --> BootStrap["Bootstrap Process"]
    BootStrap --> YieldCurve["PiecewiseYieldCurve"]
    YieldCurve --> BondEngine["DiscountingBondEngine"]
    
    RateHelpers --> FixedRateBondHelper
    RateHelpers --> DepositRateHelper  
    RateHelpers --> SwapRateHelper
    
    BondEngine --> ZeroCouponBond
    BondEngine --> FixedRateBond
    BondEngine --> FloatingRateBond
    
    YieldCurve --> Discount["Discount Factors"]
    YieldCurve --> ForwardRates["Forward Rates"]
```

Sources: [Examples/Bonds/Bonds.cpp:131-158](), [Examples/Bonds/Bonds.cpp:241-254](), [Examples/Bonds/Bonds.cpp:268-297]()

## Interest Rate Derivatives

The interest rate examples demonstrate sophisticated yield curve construction, model calibration, and derivative pricing workflows.

### Swaption Calibration and Pricing

The `BermudanSwaption` example shows model calibration using market swaption volatilities:

```mermaid
sequenceDiagram
    participant Market as Market Data
    participant Helpers as SwaptionHelper  
    participant Models as ShortRateModel
    participant Calibration as LevenbergMarquardt
    participant Pricing as Pricing Engines

    Market->>Helpers: Create calibration basket
    Helpers->>Models: Set target instruments
    Models->>Calibration: calibrateVolatilitiesIterative()
    Calibration->>Models: Optimized parameters
    Models->>Pricing: Calibrated model
    Pricing->>Pricing: Price Bermudan swaption
```

Key model implementations:
- `G2` (two-factor Gaussian model)
- `HullWhite` (one-factor mean-reverting)
- `BlackKarasinski` (log-normal rates)

Sources: [Examples/BermudanSwaption/BermudanSwaption.cpp:194-197](), [Examples/BermudanSwaption/BermudanSwaption.cpp:261-264](), [Examples/BermudanSwaption/BermudanSwaption.cpp:64-90]()

### Advanced Interest Rate Models

The `Gaussian1dModels` example demonstrates modern interest rate modeling:

| Model Component | Class | Purpose |
|---|---|---|
| GSR Model | `Gsr` | Gaussian short rate model |
| Markov Functional | `MarkovFunctional` | Market-consistent calibration |
| CMS Pricing | `LinearTsrPricer` | Constant maturity swaps |
| Float-Float Swaps | `FloatFloatSwap` | Basis swaps and CMS |

Sources: [Examples/Gaussian1dModels/Gaussian1dModels.cpp:215-222](), [Examples/Gaussian1dModels/Gaussian1dModels.cpp:468-478]()

## Credit Risk and Portfolio Models

Advanced examples demonstrate credit risk modeling, portfolio loss analysis, and counterparty risk adjustments.

### Credit Portfolio Analysis

The `BasketLosses` and `LatentModel` examples showcase credit portfolio modeling:

```mermaid
graph TD
    DefaultCurves["Default Probability Term Structures"] --> LatentModels["Latent Variable Models"]
    LatentModels --> GaussianCopula["GaussianConstantLossLM"]
    LatentModels --> TCopula["TConstantLossLM"] 
    LatentModels --> SpotLoss["SpotLossLM"]
    
    GaussianCopula --> BinomialLoss["BinomialLossModel"]
    GaussianCopula --> RandomDefault["RandomDefaultLM"]
    GaussianCopula --> InhomogeneousLoss["IHGaussPoolLossModel"]
    
    TCopula --> TBinomial["TBinomialLossModel"]
    SpotLoss --> RandomLoss["RandomLossLM"]
    
    RandomDefault --> MCSimulation["Monte Carlo Simulation"]
    RandomLoss --> MCSimulation
```

Sources: [Examples/BasketLosses/BasketLosses.cpp:109-127](), [Examples/LatentModel/LatentModel.cpp:102-131](), [Examples/BasketLosses/BasketLosses.cpp:146-173]()

### CVA Calculations

The `CVAIRS` example demonstrates Credit Value Adjustment for interest rate swaps using the `CounterpartyAdjSwapEngine`:

Sources: [Examples/CVAIRS/CVAIRS.cpp:127-142](), [Examples/CVAIRS/CVAIRS.cpp:149-174]()

## Advanced Mathematical and Optimization Examples

Specialized examples demonstrate mathematical infrastructure and advanced numerical methods.

### Multi-dimensional Integration

The `MultidimIntegral` example showcases numerical integration capabilities:

- `GaussianQuadMultidimIntegrator` for smooth integrands
- `MultidimIntegral` for general multi-dimensional problems  
- `TrapezoidIntegral` for component-wise integration

Sources: [Examples/MultidimIntegral/MultidimIntegral.cpp:66-68](), [Examples/MultidimIntegral/MultidimIntegral.cpp:71-80]()

### Global Optimization Methods

The `GlobalOptimizer` example demonstrates various optimization algorithms:

| Algorithm | Class | Best For |
|---|---|---|
| Differential Evolution | `DifferentialEvolution` | Robust global search |
| Particle Swarm | `ParticleSwarmOptimization` | Multi-modal functions |
| Simulated Annealing | `SimulatedAnnealing` | Avoiding local minima |
| Firefly Algorithm | `FireflyAlgorithm` | Complex landscapes |

Sources: [Examples/GlobalOptimizer/GlobalOptimizer.cpp:178-201](), [Examples/GlobalOptimizer/GlobalOptimizer.cpp:286-320]()

## Static Replication and Hedging Strategies

The replication examples demonstrate advanced derivatives strategies and risk management techniques.

### Portfolio Replication

The `Replication` example shows static replication of barrier options using `CompositeInstrument`:

```mermaid
graph LR
    Target["Barrier Option"] --> Portfolio["CompositeInstrument"]
    Portfolio --> Vanilla["European Options"]
    Portfolio --> Digital["Digital Options"] 
    Portfolio --> KillOptions["Time-dependent Puts"]
    
    Vanilla --> PlainVanillaPayoff
    Digital --> CashOrNothingPayoff
    KillOptions --> BarrierKnockout["Barrier Knockout"]
```

Sources: [Examples/Replication/Replication.cpp:117-139](), [Examples/Replication/Replication.cpp:144-165]()

### Discrete Hedging Analysis

The `DiscreteHedging` example implements the Derman-Kamal discrete hedging framework using Monte Carlo simulation with custom `PathPricer` implementation.

Sources: [Examples/DiscreteHedging/DiscreteHedging.cpp:126-156](), [Examples/DiscreteHedging/DiscreteHedging.cpp:194-285]()

---

