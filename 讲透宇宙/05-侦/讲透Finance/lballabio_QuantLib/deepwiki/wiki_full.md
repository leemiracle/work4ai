# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/quantlib.hpp](ql/quantlib.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



QuantLib is a comprehensive C++ library for quantitative finance that provides pricing engines, mathematical tools, and financial instrument implementations. The library is structured around core abstractions like `Instrument`, `PricingEngine`, `TermStructure`, and `Quote` classes that enable flexible modeling of complex financial products.

For detailed information about specific components, please refer to the respective wiki pages on [Core Financial Library](#2), [Building and Configuration](#3), [Testing Framework](#5), or [Examples and Usage](#6).

## Library Purpose and Scope

QuantLib provides a complete C++ framework for quantitative finance applications. Key characteristics:

- **Architecture**: Object-oriented design with `Handle<T>` and `RelinkableHandle<T>` for lazy evaluation and automatic dependency tracking
- **Extensibility**: Plugin architecture using `PricingEngine` polymorphism and template-based term structure bootstrapping
- **Coverage**: Interest rate models, equity derivatives, credit products, and inflation instruments
- **Standards**: C++17 support with transition from Boost to standard library components (`std::any`, `std::optional`)
- **License**: BSD-style license enabling both academic and commercial usage

The main library interface is accessed through `#include <ql/quantlib.hpp>` which aggregates all core functionality.

Sources: [LICENSE.TXT:186-212](), [Docs/pages/history.docs:228-246](), [ql/quantlib.hpp:1-62]()

## Architectural Overview

### Build System and Library Architecture

```mermaid
graph TD
    subgraph "Build Infrastructure"
        CMAKE["CMakeLists.txt"] --> LIBQL["libQuantLib.la"]
        AUTOTOOLS["configure.ac"] --> LIBQL
        VCXPROJ["QuantLib.vcxproj"] --> LIBQL
        PKGCONFIG["QuantLib.pc"] --> LIBQL
    end
    
    subgraph "Core Library Headers"
        MAINHEADER["ql/quantlib.hpp"] --> SUBHEADERS["ql/*/all.hpp"]
        SUBHEADERS --> CASHFLOWS["ql/cashflows/all.hpp"]
        SUBHEADERS --> INSTRUMENTS["ql/instruments/all.hpp"]
        SUBHEADERS --> TERMSTRUCT["ql/termstructures/all.hpp"]
        SUBHEADERS --> PRICINGENG["ql/pricingengines/all.hpp"]
        SUBHEADERS --> MATH["ql/math/all.hpp"]
    end
    
    subgraph "Testing Framework"
        TESTSUITE["quantlibtestsuite.cpp"] --> UNITTESTS["test-suite/*.cpp"]
        BENCHMARK["quantlibbenchmark.cpp"] --> PERFTEST["Benchmark tests"]
    end
    
    LIBQL --> MAINHEADER
    CMAKE --> TESTSUITE
    CMAKE --> BENCHMARK
```

### Core Financial Class Architecture

```mermaid
graph TD
    subgraph "Base Classes"
        OBSERVER["Observer"] --> OBSERVABLE["Observable"]
        LAZYOBJECT["LazyObject"] --> INSTRUMENT["Instrument"]
        TERMSTRUCTURE["TermStructure"] --> YIELDTERMSTRUCT["YieldTermStructure"]
        TERMSTRUCTURE --> VOLTERMSTRUCT["VolatilityTermStructure"]
    end
    
    subgraph "Pricing Framework"
        PRICINGENGINE["PricingEngine"] --> ANALYTICENGINE["AnalyticEuropeanEngine"]
        PRICINGENGINE --> MCENGINE["MCEuropeanEngine"]
        PRICINGENGINE --> FDENGINE["FdBlackScholesVanillaEngine"]
        INSTRUMENT --> PRICINGENGINE
    end
    
    subgraph "Market Data"
        QUOTE["Quote"] --> SIMPLEQUOTE["SimpleQuote"]
        HANDLE["Handle<Quote>"] --> QUOTE
        RELINKHANDLE["RelinkableHandle<Quote>"] --> QUOTE
        INDEX["Index"] --> IBORINDEX["IborIndex"]
        INDEX --> OVERNIGHTINDEX["OvernightIndex"]
    end
    
    subgraph "Term Structure Construction"
        RATEHELPER["RateHelper"] --> DEPOSITRATEHELPER["DepositRateHelper"]
        RATEHELPER --> SWAPRATEHELPER["SwapRateHelper"]
        RATEHELPER --> FUTURESRATEHELPER["FuturesRateHelper"]
        PIECEWISECURVE["PiecewiseYieldCurve"] --> RATEHELPER
    end
    
    YIELDTERMSTRUCT --> PIECEWISECURVE
    HANDLE --> TERMSTRUCTURE
    INSTRUMENT --> LAZYOBJECT
```

The QuantLib architecture consists of:

1. **Build System**: Multi-platform support via `CMakeLists.txt`, `configure.ac`, and `QuantLib.vcxproj` producing `libQuantLib.la`
2. **Header Organization**: Main header `ql/quantlib.hpp` includes all subsystem headers via `ql/*/all.hpp` pattern
3. **Base Class Hierarchy**: `LazyObject`, `Observer/Observable` pattern, and `Handle<T>` framework for dependency management
4. **Pricing Architecture**: `Instrument` classes paired with polymorphic `PricingEngine` implementations

Sources: [ql/quantlib.hpp:1-62](), [CMakeLists.txt:1-10](), [configure.ac:1-10]()

### Financial Component Dependencies

```mermaid
graph TD
    subgraph "Term Structure Implementations"
        PIECEWISE["PiecewiseYieldCurve<Discount,LogLinear>"] --> DEPOSITHELPER["DepositRateHelper"]
        PIECEWISE --> SWAPHELPER["SwapRateHelper"] 
        PIECEWISE --> FUTURESHELPER["FuturesRateHelper"]
        BLACKVOLSURFACE["BlackVolatilityTermStructure"] --> BLACKVOLCONSTANT["BlackConstantVol"]
        INFLATIONCURVE["ZeroInflationTermStructure"] --> CPIHELPER["CPIBondHelper"]
    end
    
    subgraph "Instrument Implementations"
        VANILLAOPTION["VanillaOption"] --> EUROPEANOPTION["EuropeanOption"]
        VANILLAOPTION --> AMERICANOPTION["AmericanOption"]
        BARRIEROPTION["BarrierOption"] --> KNOCKOUTOPTION["Knock-out"]
        ASIANOPTION["DiscreteAveragingAsianOption"] --> GEOMETRICAVG["GeometricAverage"]
        VANILLASWAP["VanillaSwap"] --> FIXEDRATEBOND["FixedRateBond"]
        SWAPTION["Swaption"] --> VANILLASWAP
    end
    
    subgraph "Pricing Engine Specializations"
        ANALYTICEUROPEAN["AnalyticEuropeanEngine"] --> BLACKSCHOLESPROCESS["BlackScholesProcess"]
        ANALYTICAMERICAN["QdFpAmericanEngine"] --> BINOMIALTREE["BinomialVanillaEngine"]
        MCEUROPEAN["MCEuropeanEngine<PseudoRandom>"] --> SOBOLRSG["SobolRsg"]
        FDHESTON["FdHestonVanillaEngine"] --> HESTONPROCESS["HestonProcess"]
        TREESWAP["TreeSwaptionEngine"] --> HULLWHITEPROCESS["HullWhiteProcess"]
    end
    
    subgraph "Process Models"
        BLACKSCHOLESPROCESS --> YIELDTERMSTRUCT["YieldTermStructure"]
        BLACKSCHOLESPROCESS --> BLACKVOLSURFACE
        HESTONPROCESS --> YIELDTERMSTRUCT
        HESTONPROCESS --> BLACKVOLSURFACE
        HULLWHITEPROCESS --> YIELDTERMSTRUCT
    end
    
    PIECEWISE --> YIELDTERMSTRUCT
    VANILLAOPTION --> ANALYTICEUROPEAN
    VANILLAOPTION --> MCEUROPEAN
    BARRIEROPTION --> FDHESTON
    SWAPTION --> TREESWAP
```

Key architectural relationships:

- **Term Structure Bootstrap**: `PiecewiseYieldCurve` constructs yield curves from `RateHelper` derivatives using iterative solving
- **Instrument-Engine Binding**: `Instrument::setPricingEngine()` connects instruments like `VanillaOption` to engines like `AnalyticEuropeanEngine`
- **Process Dependencies**: Stochastic processes like `BlackScholesProcess` require `YieldTermStructure` and `BlackVolatilityTermStructure` inputs
- **Numerical Method Specialization**: Template-based engines like `MCEuropeanEngine<PseudoRandom>` support different random number generators

Sources: [ql/quantlib.hpp:46-61](), [News.md:77-96](), [ChangeLog.txt:637-646]()

## Core Library Components

### Term Structures

Term structures inherit from `TermStructure` base class and implement specific financial variable evolution over time. Core implementations:

| Base Class | Key Implementations | Bootstrap Method |
|------------|-------------------|------------------|
| `YieldTermStructure` | `PiecewiseYieldCurve`, `FittedBondDiscountCurve` | `DepositRateHelper`, `SwapRateHelper`, `FuturesRateHelper` |
| `BlackVolatilityTermStructure` | `BlackVarianceSurface`, `SabrVolSurface` | Smile calibration, SABR fitting |
| `ZeroInflationTermStructure` | `PiecewiseZeroInflationCurve` | `ZeroCouponInflationSwapHelper` |
| `DefaultProbabilityTermStructure` | `PiecewiseDefaultCurve` | `SpreadCdsHelper`, `UpfrontCdsHelper` |

Construction patterns:
- **Bootstrapping**: `PiecewiseYieldCurve<Discount, LogLinear>` uses iterative solving with `RateHelper` inputs
- **Global Bootstrap**: `GlobalBootstrap` class optimizes across multiple curves simultaneously
- **Fitted Curves**: `FittedBondDiscountCurve` fits parametric models (Nelson-Siegel, Svensson) to bond prices
- **Interpolation**: Support for `Linear`, `LogLinear`, `CubicNaturalSpline`, and `Lagrange` methods

Sources: [News.md:77-96](), [ChangeLog.txt:622-646](), [Docs/pages/history.docs:286-297]()

### Instruments and Pricing Engines

The `Instrument` base class provides `setPricingEngine()` method for runtime engine binding. Key instrument hierarchies:

| Instrument Class | Derived Types | Compatible Engines |
|------------------|---------------|-------------------|
| `VanillaOption` | `EuropeanOption`, `AmericanOption` | `AnalyticEuropeanEngine`, `QdFpAmericanEngine`, `MCEuropeanEngine` |
| `BarrierOption` | `PartialTimeBarrierOption` | `AnalyticBarrierEngine`, `AnalyticPartialTimeBarrierOptionEngine`, `FdBlackScholesBarrierEngine` |
| `AsianOption` | `DiscreteAveragingAsianOption`, `ContinuousAveragingAsianOption` | `AnalyticDiscreteGeometricAveragePriceAsianEngine`, `MCDiscreteArithmeticAPEngine` |
| `VanillaSwap` | `OvernightIndexedSwap`, `InflationSwap` | `DiscountingSwapEngine`, `TreeSwaptionEngine` |
| `Bond` | `FixedRateBond`, `FloatingRateBond`, `CPIBond` | `DiscountingBondEngine`, `TreeCallableFixedRateBondEngine` |
| `Swaption` | `BermudanSwaption` | `BlackSwaptionEngine`, `G2SwaptionEngine`, `TreeSwaptionEngine` |

Engine implementation patterns:
- **Analytic Engines**: Closed-form solutions (`AnalyticEuropeanEngine` using Black-Scholes formula)
- **Numerical Engines**: `FdBlackScholesVanillaEngine` for finite differences, `MCEuropeanEngine` for Monte Carlo
- **Model-Based Engines**: `G2SwaptionEngine` for G2++ short-rate model, `HestonEngine` for stochastic volatility

Recent additions include `AnalyticPDFHestonEngine`, `ContinuousArithmeticAsianLevyEngine`, and various barrier option engines moved from experimental to core.

Sources: [News.md:66-74](), [ChangeLog.txt:737-909](), [Docs/pages/history.docs:116-125]()

### Mathematical Infrastructure

The mathematical toolkit provides numerical foundations for financial computations:

| Component Category | Key Classes | Purpose |
|-------------------|-------------|---------|
| **Optimization** | `LevenbergMarquardt`, `Simplex`, `BFGS` | Model calibration, parameter fitting |
| **Integration** | `GaussKronrodAdaptive`, `GaussLobattoIntegral`, `TrapezoidIntegral` | Option pricing, probability calculations |
| **Linear Algebra** | `Matrix`, `Array`, `SVD`, `QRDecomposition` | Portfolio optimization, PCA |
| **Random Numbers** | `MersenneTwisterUniformRng`, `SobolRsg`, `ZigguratGaussianRng` | Monte Carlo simulation |
| **Root Finding** | `Brent`, `NewtonSafe`, `Bisection` | Implied volatility, yield calculations |
| **Interpolation** | `LinearInterpolation`, `CubicNaturalSpline`, `SABRInterpolation` | Term structure construction |

Statistical distributions include `NormalDistribution`, `CumulativeNormalDistribution`, `InverseCumulativeNormal`, and `BivariateCumulativeNormalDistribution` for options pricing.

Date/time functionality provides `Calendar` classes for different markets, `DayCounter` implementations (Actual/365, 30/360, etc.), and `Schedule` generation with business day conventions.

Sources: [ql/quantlib.hpp:52-61](), [Docs/pages/history.docs:403-404](), [ChangeLog.txt:402-417]()

## Design Philosophy

### Core Design Patterns Implementation

```mermaid
graph TD
    subgraph "Observer Pattern Implementation"
        OBSERVABLE["Observable"] --> OBSERVER["Observer"]
        SIMPLEQUOTE["SimpleQuote : Observable"] --> INSTRUMENT["Instrument : Observer"]
        YIELDTERMSTRUCT["YieldTermStructure : Observable"] --> BOND["Bond : Observer"]
        OBSERVABLE --> NOTIFYOBSERVERS["notifyObservers()"]
        OBSERVER --> UPDATE["update()"]
    end
    
    subgraph "Handle Framework"
        HANDLE["Handle<YieldTermStructure>"] --> LAZYREF["Lazy reference"]
        RELINKABLEHANDLE["RelinkableHandle<Quote>"] --> DYNAMICREF["Dynamic linking"]
        HANDLE --> TERMSTRUCTURE["TermStructure"]
        RELINKABLEHANDLE --> QUOTE["Quote"]
        LAZYREF --> AUTOCACHE["Automatic caching"]
    end
    
    subgraph "Template Strategy Pattern"
        PIECEWISECURVE["PiecewiseYieldCurve<T,I,B>"] --> TRAITS["T: Discount/ZeroYield/ForwardRate"]
        PIECEWISECURVE --> INTERPOLATOR["I: Linear/LogLinear/CubicSpline"]
        PIECEWISECURVE --> BOOTSTRAP["B: IterativeBootstrap/GlobalBootstrap"]
        MCENGINE["MCEuropeanEngine<RNG>"] --> PSEUDORANDOM["PseudoRandom"]
        MCENGINE --> LOWDISCREPANCY["LowDiscrepancyRNG"]
    end
```

### Lazy Evaluation and Dependency Management

```mermaid
graph TD
    subgraph "LazyObject Hierarchy"
        LAZYOBJECT["LazyObject"] --> CALCULATE["calculate()"]
        LAZYOBJECT --> CALCULATED["calculated_"]
        LAZYOBJECT --> PERFORMCALC["performCalculations()"]
        INSTRUMENT["Instrument : LazyObject"] --> NPVMETHOD["NPV()"]
        TERMSTRUCTURE["TermStructure : LazyObject"] --> DISCOUNTMETHOD["discount()"]
    end
    
    subgraph "Dependency Chain Example"
        MARKETQUOTE["SimpleQuote(rate=0.05)"] --> DEPOSITHELPER["DepositRateHelper"]
        DEPOSITHELPER --> YIELDCURVE["PiecewiseYieldCurve"]
        YIELDCURVE --> BONDENGINE["DiscountingBondEngine"]
        BONDENGINE --> BOND["FixedRateBond"]
        MARKETQUOTE --> TRIGGER["Quote change triggers"]
        TRIGGER --> CASCADE["Cascade recalculation"]
    end
    
    subgraph "Settings Singleton"
        SETTINGS["Settings::instance()"] --> EVALDATE["evaluationDate()"]
        SETTINGS --> ENFORCESTODAYHISTFIX["enforcesTodaysHistoricFixings"]
        EVALDATE --> GLOBAL["Global date dependency"]
    end
    
    LAZYOBJECT --> INSTRUMENT
    LAZYOBJECT --> TERMSTRUCTURE
    CASCADE --> CALCULATED
```

Key architectural principles:

1. **Observer/Observable Pattern**: `SimpleQuote` changes automatically propagate to dependent `Instrument` objects via `notifyObservers()`
2. **Handle Framework**: `Handle<T>` and `RelinkableHandle<T>` provide automatic dependency tracking and lazy evaluation
3. **Template Strategy**: `PiecewiseYieldCurve<Traits, Interpolator, Bootstrap>` allows compile-time algorithm selection
4. **LazyObject**: Base class implementing lazy evaluation with `calculated_` flag and `performCalculations()` virtual method
5. **Singleton Settings**: Global evaluation date and library settings via `Settings::instance()`

The design enables efficient recalculation cascades when market data changes, while supporting extensive customization through template parameters and virtual methods.

Sources: [ql/handle.hpp:1-50](), [ql/patterns/lazyobject.hpp:1-100](), [ChangeLog.txt:281-293]()

## Building and Using QuantLib

QuantLib supports multiple build systems generating the core library `libQuantLib.la`:

- **Autotools**: `./configure && make` using `configure.ac` and `Makefile.am` files
- **CMake**: Cross-platform builds via `CMakeLists.txt` with pkg-config file generation
- **Visual Studio**: Windows builds using `QuantLib.vcxproj` and `QuantLib.props`

### Usage Patterns

Basic inclusion for all functionality:
```cpp
#include <ql/quantlib.hpp>
```

Selective inclusion for faster compilation:
```cpp
#include <ql/instruments/all.hpp>      // All instruments
#include <ql/pricingengines/all.hpp>   // All pricing engines  
#include <ql/termstructures/all.hpp>   // All term structures
```

The library uses automatic linking on Windows via compiler directives embedded in headers. Requires matching runtime library settings between application and QuantLib build.

### Continuous Integration

Multi-platform testing via GitHub Actions workflows:
- `linux.yml`, `linux-full-tests.yml` for Ubuntu/GCC/Clang builds
- `msvc.yml`, `msvc-all-configs.yml` for Windows/Visual Studio builds  
- `cmake.yml` for CMake-based cross-platform testing

Sources: [Docs/pages/usage.docs:20-50](), [ChangeLog.txt:117-125](), [CMakeLists.txt:306-309]()

## Community and Development

QuantLib is an active open-source project with a strong community of contributors. The library is regularly updated with new features, improvements, and bug fixes.

The project maintains backward compatibility while evolving to support modern C++ standards and new financial models and instruments.

Sources: [Contributors.txt:1-313](), [Docs/pages/history.docs:20-147]()

---

# Page: Core Financial Library

# Core Financial Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acinclude.m4](acinclude.m4)
- [ql/instruments/asianoption.cpp](ql/instruments/asianoption.cpp)
- [ql/instruments/asianoption.hpp](ql/instruments/asianoption.hpp)
- [ql/patterns/lazyobject.hpp](ql/patterns/lazyobject.hpp)
- [ql/patterns/observable.cpp](ql/patterns/observable.cpp)
- [ql/patterns/observable.hpp](ql/patterns/observable.hpp)
- [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp](ql/pricingengines/asian/analytic_cont_geom_av_price.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp)
- [ql/quantlib.hpp](ql/quantlib.hpp)
- [ql/shared_ptr.hpp](ql/shared_ptr.hpp)
- [ql/termstructures/globalbootstrap.cpp](ql/termstructures/globalbootstrap.cpp)
- [ql/termstructures/multicurve.cpp](ql/termstructures/multicurve.cpp)
- [ql/termstructures/multicurve.hpp](ql/termstructures/multicurve.hpp)
- [quantlib-config.in](quantlib-config.in)
- [quantlib.pc.in](quantlib.pc.in)
- [test-suite/lazyobject.cpp](test-suite/lazyobject.cpp)
- [test-suite/observable.cpp](test-suite/observable.cpp)
- [test-suite/piecewiseyieldcurve.cpp](test-suite/piecewiseyieldcurve.cpp)

</details>



## Purpose and Scope

This page provides an overview of the core financial modeling components in QuantLib, their organization, and how they interact to enable quantitative finance calculations. It covers the fundamental architecture spanning market data, term structures, financial instruments, and pricing engines, along with the cross-cutting design patterns (Observable/Observer, LazyObject) that enable reactive computation.

For detailed information on specific subsystems, see:
- Term structure construction and bootstrapping: [Term Structures and Yield Curves](#2.1)
- Cash flow modeling and OIS coupons: [Cash Flows and Overnight Indexed Coupons](#2.2)  
- Option pricing implementations: [Option Pricing Engines](#2.3)
- CMS products and volatility surfaces: [CMS and Swaption Volatility](#2.4)
- LIBOR market models: [Market Models and Calibration](#2.5)
- Reactive design patterns: [Observable Pattern and Reactive Design](#2.6)

For library-wide architectural decisions, see [Library Architecture](#3).

---

## Library Organization

The core library is organized as a collection of C++ modules accessible through a single aggregate header [ql/quantlib.hpp:1-59](). This header includes all major subsystems:

| Module | Include Path | Purpose |
|--------|--------------|---------|
| **Cash Flows** | `<ql/cashflows/all.hpp>` | Coupon payments, OIS, CMS legs |
| **Instruments** | `<ql/instruments/all.hpp>` | Options, bonds, swaps, derivatives |
| **Term Structures** | `<ql/termstructures/all.hpp>` | Yield curves, volatility surfaces |
| **Pricing Engines** | `<ql/pricingengines/all.hpp>` | Analytic, FD, Monte Carlo engines |
| **Patterns** | `<ql/patterns/all.hpp>` | Observable, LazyObject, Singleton |
| **Indexes** | `<ql/indexes/all.hpp>` | LIBOR, SOFR, OIS indexes |
| **Math** | `<ql/math/all.hpp>` | Interpolation, optimization, random numbers |
| **Time** | `<ql/time/all.hpp>` | Calendars, day counters, schedules |

The library uses smart pointers abstracted via [ql/shared_ptr.hpp:29-58](), supporting both `std::shared_ptr` and `boost::shared_ptr` depending on the `QL_USE_STD_SHARED_PTR` configuration flag.

**Sources:** [ql/quantlib.hpp:1-59](), [ql/shared_ptr.hpp:29-58]()

---

## Architectural Layers

### Core Layer Architecture

```mermaid
graph TB
    subgraph "Market Data Layer"
        Quote["SimpleQuote<br/>ql/quotes/simplequote.hpp"]
        Index["IborIndex<br/>ql/indexes/iborindex.hpp"]
        Fixing["IndexManager<br/>Historical fixings"]
    end
    
    subgraph "Term Structure Layer"
        YieldTS["YieldTermStructure<br/>Base class"]
        PiecewiseYC["PiecewiseYieldCurve<br/>ql/termstructures/yield/piecewiseyieldcurve.hpp"]
        RateHelper["RateHelper<br/>ql/termstructures/bootstraphelper.hpp"]
        Bootstrap["IterativeBootstrap<br/>GlobalBootstrap<br/>LocalBootstrap"]
        MultiCurve["MultiCurve<br/>ql/termstructures/multicurve.hpp"]
    end
    
    subgraph "Instrument Layer"
        Instrument["Instrument<br/>ql/instrument.hpp"]
        VanillaOption["VanillaOption<br/>ql/instruments/vanillaoption.hpp"]
        AsianOption["DiscreteAveragingAsianOption<br/>ql/instruments/asianoption.hpp"]
        Swap["VanillaSwap<br/>ql/instruments/swap.hpp"]
        Bond["FixedRateBond<br/>ql/instruments/bond.hpp"]
    end
    
    subgraph "Pricing Engine Layer"
        PricingEngine["PricingEngine<br/>ql/pricingengine.hpp"]
        AnalyticEngine["AnalyticContinuousGeometricAveragePriceAsianEngine<br/>ql/pricingengines/asian/"]
        BlackEngine["BlackCalculator<br/>ql/pricingengines/blackcalculator.hpp"]
        MCEngine["MCEuropeanEngine<br/>Monte Carlo pricing"]
    end
    
    Quote --> RateHelper
    Index --> RateHelper
    Fixing --> Index
    
    RateHelper --> Bootstrap
    Bootstrap --> PiecewiseYC
    PiecewiseYC --> YieldTS
    MultiCurve --> PiecewiseYC
    
    YieldTS --> VanillaOption
    YieldTS --> AsianOption
    YieldTS --> Swap
    YieldTS --> Bond
    
    VanillaOption --> Instrument
    AsianOption --> Instrument
    Swap --> Instrument
    Bond --> Instrument
    
    Instrument --> PricingEngine
    PricingEngine --> AnalyticEngine
    PricingEngine --> BlackEngine
    PricingEngine --> MCEngine
```

The architecture follows a layered design where each layer builds upon the previous:

1. **Market Data Layer**: Raw market quotes (`SimpleQuote`) and reference rate indexes (`IborIndex`, `OvernightIndex`) provide input data. Historical fixings are managed by `IndexManager`.

2. **Term Structure Layer**: Converts market quotes into continuous curves via bootstrapping. `PiecewiseYieldCurve<T,I>` [ql/termstructures/yield/piecewiseyieldcurve.hpp]() constructs term structures from `RateHelper` instruments using iterative, local, or global bootstrap algorithms. For interdependent curves (e.g., OIS discounting with LIBOR forwarding), `MultiCurve` [ql/termstructures/multicurve.hpp:36-104]() coordinates simultaneous bootstrapping.

3. **Instrument Layer**: Financial instruments inherit from `Instrument` [ql/instrument.hpp]() (via `LazyObject`). Examples include `DiscreteAveragingAsianOption` [ql/instruments/asianoption.hpp:71-112](), `VanillaSwap`, and `FixedRateBond`. Each instrument defines contract terms but delegates pricing to engines.

4. **Pricing Engine Layer**: Implements valuation algorithms. Engines inherit from `PricingEngine` and implement specific methods (analytic formulas, finite difference, Monte Carlo). For instance, `AnalyticContinuousGeometricAveragePriceAsianEngine` [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp:29-109]() prices continuous geometric Asian options using closed-form solutions.

**Sources:** [ql/quantlib.hpp:1-59](), [ql/instruments/asianoption.hpp:71-112](), [ql/termstructures/multicurve.hpp:36-104](), [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp:29-109](), [test-suite/piecewiseyieldcurve.cpp:82-346]()

---

## Cross-Cutting Design Patterns

### Observable/Observer Pattern

The Observable/Observer pattern [ql/patterns/observable.hpp:25-594]() enables automatic recalculation when market data changes. This pattern permeates the entire library:

```mermaid
graph LR
    subgraph "Observable Objects"
        SimpleQuote["SimpleQuote<br/>setValue() triggers notification"]
        YieldCurve["PiecewiseYieldCurve<br/>Observes RateHelpers"]
        VolSurface["BlackVolTermStructure<br/>Observes quotes"]
    end
    
    subgraph "Observer Objects"
        RateHelper["RateHelper<br/>Observes quote"]
        Instrument["Instrument<br/>Observes curves"]
        Engine["PricingEngine<br/>Observes process"]
    end
    
    subgraph "Settings & Control"
        ObservableSettings["ObservableSettings<br/>ql/patterns/observable.hpp:88-115"]
        Settings["Settings::evaluationDate<br/>Global date setting"]
    end
    
    SimpleQuote -->|"notifyObservers()"| RateHelper
    RateHelper -->|"update()"| YieldCurve
    YieldCurve -->|"notifyObservers()"| Instrument
    VolSurface -->|"notifyObservers()"| Engine
    Settings -->|"date change"| YieldCurve
    
    ObservableSettings -.controls.-> SimpleQuote
    ObservableSettings -.controls.-> YieldCurve
```

Key classes:

- **Observable** [ql/patterns/observable.hpp:63-85](): Base class for objects that notify changes. Maintains a set of registered `Observer*` pointers and calls `notifyObservers()` after state changes.

- **Observer** [ql/patterns/observable.hpp:119-159](): Base class for objects that receive notifications. Implements `update()` method called when observables change.

- **ObservableSettings** [ql/patterns/observable.hpp:88-115](): Singleton controlling notification behavior. Supports:
  - `disableUpdates(false)`: Suppress notifications entirely
  - `disableUpdates(true)`: Defer notifications until `enableUpdates()` 
  - `enableUpdates()`: Restore notifications and trigger deferred updates

Thread-safe implementation is available via `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` [ql/patterns/observable.hpp:273-593](), using Boost.Signals2 for lock-protected notification.

**Example:** When `SimpleQuote::setValue()` is called [test-suite/observable.cpp:148-149](), it calls `notifyObservers()`, which triggers `update()` on all registered observers (e.g., `RateHelper` objects), which in turn notify yield curves, which notify instruments, cascading through the dependency graph.

**Sources:** [ql/patterns/observable.hpp:63-115](), [ql/patterns/observable.cpp:24-92](), [test-suite/observable.cpp:136-186]()

---

### LazyObject Pattern

`LazyObject` [ql/patterns/lazyobject.hpp:34-146]() implements calculation-on-demand with result caching. All instruments and some term structures inherit from `LazyObject`:

```mermaid
graph TB
    LazyObject["LazyObject<br/>ql/patterns/lazyobject.hpp:34-146"]
    
    subgraph "Calculation Lifecycle"
        calculated["calculated_ = false"]
        performCalc["performCalculations()<br/>pure virtual"]
        cacheResult["calculated_ = true"]
        returnValue["Return cached value"]
    end
    
    subgraph "Notification Handling"
        update["update() called"]
        invalidate["calculated_ = false"]
        notify["notifyObservers()"]
        forwardMode["alwaysForward_ flag<br/>controls re-notification"]
    end
    
    LazyObject --> calculated
    calculated -->|"First access"| performCalc
    performCalc --> cacheResult
    cacheResult --> returnValue
    
    update --> invalidate
    invalidate --> notify
    forwardMode -.controls.-> notify
    
    returnValue -->|"Later access"| returnValue
```

**Key methods:**

- `calculate() const` [ql/patterns/lazyobject.hpp:255-266](): Checks `calculated_` flag; if false, calls `performCalculations()` and sets flag true
- `performCalculations() const`: Pure virtual method implementing actual calculations (must be overridden)
- `update()` [ql/patterns/lazyobject.hpp:190-218](): Sets `calculated_ = false` and notifies observers (respecting `alwaysForward_` mode)
- `recalculate()` [ql/patterns/lazyobject.hpp:220-232](): Forces recalculation even if frozen

**Notification modes** [ql/patterns/lazyobject.hpp:116-127]():
- `forwardFirstNotificationOnly()`: Forward first notification after calculation, then suppress until next recalculation (faster, default with `QL_FASTER_LAZY_OBJECTS`)
- `alwaysForwardNotifications()`: Forward all notifications (safer but slower)

**Example:** `DiscreteAveragingAsianOption` inherits from `LazyObject` through `Instrument`. When market data changes, `update()` invalidates cached NPV. On next `NPV()` call, `calculate()` invokes the pricing engine's `performCalculations()`.

**Sources:** [ql/patterns/lazyobject.hpp:34-146](), [test-suite/lazyobject.cpp:46-200]()

---

### Handle Mechanism

The `Handle<T>` template [ql/handle.hpp]() provides observable references to term structures and quotes, managing both ownership (via `shared_ptr`) and observability:

| Type | Purpose | Example |
|------|---------|---------|
| `Handle<Quote>` | Observable reference to market quote | Rate helper input |
| `Handle<YieldTermStructure>` | Observable reference to yield curve | Instrument discounting |
| `RelinkableHandle<T>` | Handle with modifiable target | Multi-curve internal handles |

**Multi-curve setup** [ql/termstructures/multicurve.hpp:41-78]() demonstrates Handle usage:
1. Create empty `RelinkableHandle<YieldTermStructure>` for internal curve references
2. Construct curves using these internal handles (creating circular dependencies)
3. Link handles via `MultiCurve::addBootstrappedCurve()` [ql/termstructures/multicurve.cpp:33-43]()
4. External `Handle` instances share ownership with `MultiCurve` to prevent premature destruction

**Sources:** [ql/termstructures/multicurve.hpp:41-78](), [ql/termstructures/multicurve.cpp:25-78]()

---

## Component Interaction Example

### Bootstrapping a Yield Curve with Observability

This example shows how components interact when constructing a yield curve from market data:

```mermaid
sequenceDiagram
    participant User
    participant Quote as SimpleQuote
    participant Helper as SwapRateHelper
    participant Curve as PiecewiseYieldCurve
    participant Bootstrap as IterativeBootstrap
    participant Instrument as VanillaSwap
    
    User->>Quote: new SimpleQuote(4.54%)
    User->>Helper: new SwapRateHelper(quote, 1Y, ...)
    Note over Helper: Helper registers as observer of quote
    
    User->>Curve: new PiecewiseYieldCurve(helpers, ...)
    Note over Curve: Curve registers as observer of helpers
    Curve->>Bootstrap: perform()
    
    loop For each instrument
        Bootstrap->>Helper: impliedQuote()
        Helper->>Instrument: Create swap, price it
        Instrument->>Curve: discount(t)
        Curve-->>Instrument: DF
        Instrument-->>Helper: Fair rate
        Helper-->>Bootstrap: Compare to market
        Bootstrap->>Curve: Adjust node
    end
    
    User->>Instrument: Create client instrument
    Note over Instrument: Instrument registers with curve
    
    User->>Quote: setValue(4.60%)
    Quote->>Helper: update()
    Helper->>Curve: update()
    Note over Curve: calculated_ = false
    Curve->>Instrument: notifyObservers()
    Note over Instrument: calculated_ = false
    
    User->>Instrument: NPV()
    Instrument->>Curve: discount(t)
    Note over Curve: Trigger recalculation
    Curve->>Bootstrap: perform()
    Note over Bootstrap: Re-bootstrap with new quotes
```

**Code walkthrough:**

1. **Setup** [test-suite/piecewiseyieldcurve.cpp:239-296](): Create `SimpleQuote` objects for deposit and swap rates. Construct `SwapRateHelper` instances wrapping quotes.

2. **Bootstrap** [test-suite/piecewiseyieldcurve.cpp:354-357](): Instantiate `PiecewiseYieldCurve<T,I>` with helpers. Constructor triggers iterative bootstrap [ql/termstructures/yield/piecewiseyieldcurve.hpp]() that:
   - Creates instrument instances from helpers
   - Iteratively adjusts curve nodes until helper implied quotes match market quotes
   - Each iteration calls `RateHelper::impliedQuote()` which prices the instrument using the curve under construction

3. **Observation chain** [test-suite/piecewiseyieldcurve.cpp:842-859](): 
   - Helpers register with quotes
   - Curve registers with helpers  
   - Client instruments register with curve via `Handle<YieldTermStructure>`

4. **Market data change** [test-suite/piecewiseyieldcurve.cpp:853-858](): When `quote->setValue()` is called:
   - Quote notifies helpers → helpers notify curve → curve notifies instruments
   - All `calculated_` flags set to false
   - On next access (e.g., `instrument->NPV()`), lazy recalculation propagates through the chain

**Sources:** [test-suite/piecewiseyieldcurve.cpp:213-401](), [test-suite/piecewiseyieldcurve.cpp:830-873]()

---

## Multi-Curve Bootstrapping

Modern interest rate derivatives require multiple interdependent curves (e.g., OIS discounting curve + 3M LIBOR projection curve). The `MultiCurve` class [ql/termstructures/multicurve.hpp:79-104]() coordinates simultaneous bootstrapping via global optimization:

### Multi-Curve Architecture

```mermaid
graph TB
    subgraph "User Space"
        User["Client Code"]
        ExtHandleOIS["Handle&lt;YieldTermStructure&gt;<br/>External OIS reference"]
        ExtHandle3M["Handle&lt;YieldTermStructure&gt;<br/>External 3M reference"]
    end
    
    subgraph "MultiCurve Container"
        MultiCurve["MultiCurve<br/>ql/termstructures/multicurve.hpp:79-104"]
        Bootstrap["MultiCurveBootstrap<br/>ql/termstructures/globalbootstrap.cpp:25-118"]
        Optimizer["LevenbergMarquardt<br/>Optimization method"]
    end
    
    subgraph "Internal Handles"
        IntHandleOIS["RelinkableHandle&lt;YTS&gt;<br/>Internal OIS reference"]
        IntHandle3M["RelinkableHandle&lt;YTS&gt;<br/>Internal 3M reference"]
    end
    
    subgraph "Curves"
        OISCurve["PiecewiseYieldCurve&lt;...&gt;<br/>OIS discount curve"]
        Libor3MCurve["PiecewiseYieldCurve&lt;...&gt;<br/>3M LIBOR projection curve"]
    end
    
    subgraph "Rate Helpers"
        OISHelpers["OISRateHelper instances<br/>Use IntHandle3M for projection"]
        SwapHelpers["SwapRateHelper instances<br/>Use IntHandleOIS for discounting"]
    end
    
    User -->|"Create empty"| IntHandleOIS
    User -->|"Create empty"| IntHandle3M
    
    OISHelpers -->|"Reference"| IntHandle3M
    SwapHelpers -->|"Reference"| IntHandleOIS
    
    User -->|"Construct with helpers"| OISCurve
    User -->|"Construct with helpers"| Libor3MCurve
    
    User -->|"addBootstrappedCurve()"| MultiCurve
    MultiCurve -->|"Link internal"| IntHandleOIS
    MultiCurve -->|"Link internal"| IntHandle3M
    MultiCurve -->|"Return external"| ExtHandleOIS
    MultiCurve -->|"Return external"| ExtHandle3M
    
    MultiCurve --> Bootstrap
    Bootstrap --> Optimizer
    
    OISCurve -.owned by.-> MultiCurve
    Libor3MCurve -.owned by.-> MultiCurve
```

**Setup procedure** [ql/termstructures/multicurve.hpp:41-78]():

1. Create empty `RelinkableHandle<YieldTermStructure>` instances for internal references
2. Construct rate helpers using these internal handles (creating forward references)
3. Construct `PiecewiseYieldCurve` instances with `GlobalBootstrap` using helpers
4. Create `MultiCurve` instance with optimizer (default: `LevenbergMarquardt`)
5. Add curves via `addBootstrappedCurve()` which:
   - Links internal handle to curve (with null deleter to avoid ownership cycles)
   - Returns external handle sharing ownership with `MultiCurve`
   - Registers curve with global bootstrap

**Global bootstrap** [ql/termstructures/globalbootstrap.cpp:50-116]() coordinates solving:
- Collects initial guess from all contributors (curves)
- Defines cost function concatenating all curve errors
- Runs optimization to find node values satisfying all helpers simultaneously
- Updates all curves when any input changes via observer pattern

**Sources:** [ql/termstructures/multicurve.hpp:36-104](), [ql/termstructures/multicurve.cpp:25-78](), [ql/termstructures/globalbootstrap.cpp:25-118]()

---

## Instrument Example: Asian Options

Asian options demonstrate the instrument layer's design. The library provides separate classes for discrete and continuous averaging [ql/instruments/asianoption.hpp:39-147]():

### Asian Option Class Hierarchy

```mermaid
classDiagram
    class Instrument {
        <<abstract>>
        +NPV() Real
        +errorEstimate() Real
        +setPricingEngine(engine)
        #LazyObject methods
    }
    
    class OneAssetOption {
        <<abstract>>
        +delta() Real
        +gamma() Real
        +StrikedTypePayoff payoff
        +Exercise exercise
    }
    
    class DiscreteAveragingAsianOption {
        +DiscreteAveragingAsianOption(averageType, runningAccumulator, pastFixings, fixingDates, payoff, exercise)
        +DiscreteAveragingAsianOption(averageType, fixingDates, payoff, exercise, allPastFixings)
        -Average::Type averageType_
        -Real runningAccumulator_
        -Size pastFixings_
        -vector~Date~ fixingDates_
        -bool allPastFixingsProvided_
        -vector~Real~ allPastFixings_
    }
    
    class ContinuousAveragingAsianOption {
        +ContinuousAveragingAsianOption(averageType, payoff, exercise)
        +ContinuousAveragingAsianOption(averageType, startDate, payoff, exercise)
        -Average::Type averageType_
        -Date startDate_
    }
    
    class DiscreteAsianEngine {
        <<interface>>
        +calculate()
    }
    
    class ContinuousAsianEngine {
        <<interface>>
        +calculate()
    }
    
    class AnalyticContinuousGeometricAveragePriceAsianEngine {
        +calculate()
        -GeneralizedBlackScholesProcess process_
    }
    
    class ContinuousArithmeticAsianLevyEngine {
        +calculate()
        -GeneralizedBlackScholesProcess process_
        -Handle~Quote~ currentAverage_
        -Date startDate_
    }
    
    Instrument <|-- OneAssetOption
    OneAssetOption <|-- DiscreteAveragingAsianOption
    OneAssetOption <|-- ContinuousAveragingAsianOption
    
    DiscreteAveragingAsianOption --> DiscreteAsianEngine : uses
    ContinuousAveragingAsianOption --> ContinuousAsianEngine : uses
    
    ContinuousAsianEngine <|.. AnalyticContinuousGeometricAveragePriceAsianEngine
    ContinuousAsianEngine <|.. ContinuousArithmeticAsianLevyEngine
```

**Discrete averaging** [ql/instruments/asianoption.cpp:30-116]() supports two construction patterns:

1. **Traditional interface**: Provide `runningAccumulator` and `pastFixings` count explicitly
2. **Modern interface**: Provide all fixing dates and past fixings vector; the `setupArguments()` method [ql/instruments/asianoption.cpp:65-116]() compares fixing dates against `Settings::evaluationDate()` to compute running accumulator

**Continuous averaging** [ql/instruments/asianoption.cpp:146-180]() uses optional `startDate` to handle seasoned options. Engines like `ContinuousArithmeticAsianLevyEngine` [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp:48-123]() implement Lévy's formula for arithmetic averaging.

**Pricing flow:**
1. User calls `option->NPV()`  
2. `LazyObject::calculate()` checks `calculated_` flag
3. If false, calls `option->performCalculations()`
4. Instrument calls `engine->calculate()`
5. Engine accesses arguments via `arguments_` member, performs calculation, stores results in `results_` member
6. Instrument returns cached result

**Sources:** [ql/instruments/asianoption.hpp:39-147](), [ql/instruments/asianoption.cpp:30-180](), [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp:30-125](), [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp:29-109]()

---

## Testing Infrastructure

The test suite validates core library behavior through comprehensive unit tests [test-suite/piecewiseyieldcurve.cpp:80-1095](). Key test categories:

### Test Structure

```mermaid
graph TB
    subgraph "Test Fixtures"
        TopLevel["TopLevelFixture<br/>Global setup/teardown"]
        CommonVars["CommonVars<br/>test-suite/piecewiseyieldcurve.cpp:165-346"]
    end
    
    subgraph "Test Data"
        depositData["depositData[]<br/>1W-9M rates"]
        swapData["swapData[]<br/>1Y-30Y rates"]
        fraData["fraData[]<br/>FRA rates"]
        bondData["bondData[]<br/>Bond prices"]
    end
    
    subgraph "Test Functions"
        testCurveConsistency["testCurveConsistency&lt;T,I,B&gt;<br/>Template test function"]
        testBMACurveConsistency["testBMACurveConsistency&lt;T,I,B&gt;<br/>BMA swap tests"]
        testObservability["testObservability<br/>Observer pattern validation"]
    end
    
    subgraph "Validation Methods"
        RepriceDeposits["Reprice deposits<br/>Check index fixings"]
        RepriceSwaps["Reprice swaps<br/>Check fair rates"]
        RepriceFRAs["Reprice FRAs<br/>Forward rate validation"]
        RepriceBonds["Reprice bonds<br/>Check clean prices"]
    end
    
    TopLevel --> CommonVars
    CommonVars --> depositData
    CommonVars --> swapData
    CommonVars --> fraData
    CommonVars --> bondData
    
    depositData --> testCurveConsistency
    swapData --> testCurveConsistency
    fraData --> testCurveConsistency
    bondData --> testCurveConsistency
    
    testCurveConsistency --> RepriceDeposits
    testCurveConsistency --> RepriceSwaps
    testCurveConsistency --> RepriceFRAs
    testCurveConsistency --> RepriceBonds
```

**CommonVars fixture** [test-suite/piecewiseyieldcurve.cpp:165-346]():
- Sets up calendar (TARGET), settlement conventions, day counters
- Creates `SimpleQuote` instances for market rates
- Constructs various `RateHelper` types (deposits, FRAs, swaps, futures, bonds)
- Provides helper factories for different instrument types

**Consistency tests** [test-suite/piecewiseyieldcurve.cpp:349-562]() verify that:
1. Bootstrapped curves reprice input instruments within tolerance
2. Deposits yield correct index fixings [test-suite/piecewiseyieldcurve.cpp:363-375]()
3. Swaps price at par (fair rate equals market rate) [test-suite/piecewiseyieldcurve.cpp:378-401]()
4. FRAs price correctly with both indexed and at-par conventions [test-suite/piecewiseyieldcurve.cpp:441-503]()

**Observability test** [test-suite/piecewiseyieldcurve.cpp:830-873]() validates:
- Curve registers as observer of rate helpers
- Flag is raised when underlying quotes change
- Recalculation is triggered on next access
- Evaluation date changes propagate through the system

**Sources:** [test-suite/piecewiseyieldcurve.cpp:80-873](), [test-suite/observable.cpp:136-325](), [test-suite/lazyobject.cpp:46-200]()

---

## Key Design Principles

### 1. Separation of Concerns

Financial instruments define contract terms but do not implement pricing. Pricing logic resides in separate engine classes, enabling:
- Multiple pricing methods for the same instrument
- Engine reuse across similar instruments  
- Independent testing of valuation algorithms

### 2. Lazy Evaluation

Via `LazyObject`, calculations are deferred until results are accessed and cached until dependencies change. This improves performance for:
- Complex instrument portfolios
- Monte Carlo simulations
- Calibration procedures with repeated evaluations

### 3. Reactive Updates

The Observable pattern ensures consistency when market data changes:
- No manual recalculation required
- Automatic invalidation propagates through dependency graph
- Deferred updates allow efficient batch processing [ql/patterns/observable.hpp:92-115]()

### 4. Template-Based Flexibility

Generic programming enables compile-time selection of:
- Yield curve traits (Discount, ZeroYield, ForwardRate)
- Interpolation methods (Linear, Cubic, LogLinear)
- Bootstrap algorithms (Iterative, Local, Global)

Example: `PiecewiseYieldCurve<ForwardRate, Linear, IterativeBootstrap>` constructs a forward rate curve with linear interpolation using the iterative bootstrap algorithm.

**Sources:** [test-suite/piecewiseyieldcurve.cpp:674-791](), [ql/patterns/observable.hpp:88-115](), [ql/patterns/lazyobject.hpp:34-146]()

---

## Summary

The core financial library provides a layered architecture for quantitative finance calculations:

| Layer | Responsibility | Key Classes |
|-------|----------------|-------------|
| **Market Data** | Raw quotes and indexes | `SimpleQuote`, `IborIndex`, `OvernightIndex` |
| **Term Structures** | Curve construction and bootstrapping | `PiecewiseYieldCurve`, `RateHelper`, `MultiCurve` |
| **Instruments** | Financial contract definitions | `VanillaOption`, `DiscreteAveragingAsianOption`, `VanillaSwap` |
| **Pricing Engines** | Valuation algorithms | `AnalyticEngine`, `MCEngine`, `FDEngine` |
| **Patterns** | Cross-cutting concerns | `Observable`, `LazyObject`, `Handle` |

The Observable/Observer and LazyObject patterns enable reactive, efficient computation. Multi-curve bootstrapping via `MultiCurve` handles interdependent term structures. The design achieves flexibility through template-based configuration while maintaining type safety.

For implementation details on specific subsystems, see the child pages listed at the beginning of this document.

---

# Page: Term Structures and Yield Curves

# Term Structures and Yield Curves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acinclude.m4](acinclude.m4)
- [ql/instruments/asianoption.cpp](ql/instruments/asianoption.cpp)
- [ql/instruments/asianoption.hpp](ql/instruments/asianoption.hpp)
- [ql/instruments/forwardrateagreement.cpp](ql/instruments/forwardrateagreement.cpp)
- [ql/instruments/forwardrateagreement.hpp](ql/instruments/forwardrateagreement.hpp)
- [ql/instruments/futures.cpp](ql/instruments/futures.cpp)
- [ql/instruments/futures.hpp](ql/instruments/futures.hpp)
- [ql/patterns/lazyobject.hpp](ql/patterns/lazyobject.hpp)
- [ql/patterns/observable.cpp](ql/patterns/observable.cpp)
- [ql/patterns/observable.hpp](ql/patterns/observable.hpp)
- [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp](ql/pricingengines/asian/analytic_cont_geom_av_price.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp)
- [ql/pricingengines/cliquet/Makefile.am](ql/pricingengines/cliquet/Makefile.am)
- [ql/pricingengines/cliquet/all.hpp](ql/pricingengines/cliquet/all.hpp)
- [ql/pricingengines/cliquet/mcperformanceengine.cpp](ql/pricingengines/cliquet/mcperformanceengine.cpp)
- [ql/shared_ptr.hpp](ql/shared_ptr.hpp)
- [ql/termstructures/Makefile.am](ql/termstructures/Makefile.am)
- [ql/termstructures/all.hpp](ql/termstructures/all.hpp)
- [ql/termstructures/bootstraperror.hpp](ql/termstructures/bootstraperror.hpp)
- [ql/termstructures/bootstraphelper.hpp](ql/termstructures/bootstraphelper.hpp)
- [ql/termstructures/globalbootstrap.cpp](ql/termstructures/globalbootstrap.cpp)
- [ql/termstructures/globalbootstrap.hpp](ql/termstructures/globalbootstrap.hpp)
- [ql/termstructures/iterativebootstrap.hpp](ql/termstructures/iterativebootstrap.hpp)
- [ql/termstructures/localbootstrap.hpp](ql/termstructures/localbootstrap.hpp)
- [ql/termstructures/multicurve.cpp](ql/termstructures/multicurve.cpp)
- [ql/termstructures/multicurve.hpp](ql/termstructures/multicurve.hpp)
- [ql/termstructures/yield/ratehelpers.cpp](ql/termstructures/yield/ratehelpers.cpp)
- [ql/termstructures/yield/ratehelpers.hpp](ql/termstructures/yield/ratehelpers.hpp)
- [quantlib-config.in](quantlib-config.in)
- [quantlib.pc.in](quantlib.pc.in)
- [test-suite/forwardrateagreement.cpp](test-suite/forwardrateagreement.cpp)
- [test-suite/lazyobject.cpp](test-suite/lazyobject.cpp)
- [test-suite/observable.cpp](test-suite/observable.cpp)
- [test-suite/piecewiseyieldcurve.cpp](test-suite/piecewiseyieldcurve.cpp)

</details>



## Purpose and Scope

This document describes the yield curve construction framework in QuantLib, including the `PiecewiseYieldCurve` template class, rate helpers for bootstrapping, and the observable pattern for dependency management. The framework supports multiple interpolation methods, bootstrap algorithms, and handles both single-curve and multi-curve scenarios.

For information about specific cash flow calculations on yield curves, see [Cash Flows and Overnight Indexed Coupons](#2.2). For details on the observable pattern architecture used throughout the library, see [Observable Pattern and Reactive Design](#2.6).

---

## Architecture Overview

### System Components

```mermaid
graph TB
    subgraph "Market Data Layer"
        QUOTES["SimpleQuote<br/>Market rates/prices"]
        HANDLES["Handle&lt;Quote&gt;<br/>Observable references"]
    end
    
    subgraph "Rate Helper Layer"
        DEPOSIT["DepositRateHelper"]
        FRA["FraRateHelper"]
        FUTURES["FuturesRateHelper"]
        SWAP["SwapRateHelper"]
        BOND["FixedRateBondHelper"]
        FRAHELPER["FraRateHelper<br/>useIndexedCoupon flag"]
    end
    
    subgraph "Bootstrap Algorithms"
        ITERATIVE["IterativeBootstrap<br/>Pillar-by-pillar"]
        GLOBAL["GlobalBootstrap<br/>Global optimization"]
        LOCAL["LocalBootstrap<br/>Localized fitting"]
    end
    
    subgraph "Curve Traits"
        DISCOUNT["Discount<br/>DF(t)"]
        ZERO["ZeroYield<br/>z(t)"]
        FORWARD["ForwardRate<br/>f(t)"]
    end
    
    subgraph "Interpolation Methods"
        LINEAR["Linear"]
        LOGLINEAR["LogLinear"]
        CUBIC["Cubic"]
        CONVEXMONOTONE["ConvexMonotone"]
    end
    
    subgraph "Yield Curve Construction"
        PIECEWISE["PiecewiseYieldCurve<br/>&lt;Trait, Interpolator, Bootstrap&gt;"]
        INTERPOLATED["InterpolatedCurve"]
        YIELDTS["YieldTermStructure"]
    end
    
    subgraph "Multi-Curve Framework"
        MULTICURVE["MultiCurve"]
        MULTICURVEBOOT["MultiCurveBootstrap"]
        CONTRIBUTOR["MultiCurveBootstrapContributor"]
    end
    
    subgraph "Observable Pattern"
        OBSERVABLE["Observable"]
        OBSERVER["Observer"]
        LAZYOBJECT["LazyObject"]
    end
    
    QUOTES --> HANDLES
    HANDLES --> DEPOSIT
    HANDLES --> FRA
    HANDLES --> FUTURES
    HANDLES --> SWAP
    HANDLES --> BOND
    
    DEPOSIT --> ITERATIVE
    FRA --> ITERATIVE
    FUTURES --> ITERATIVE
    SWAP --> ITERATIVE
    BOND --> ITERATIVE
    
    DEPOSIT --> GLOBAL
    FRA --> GLOBAL
    SWAP --> GLOBAL
    
    ITERATIVE --> PIECEWISE
    GLOBAL --> PIECEWISE
    LOCAL --> PIECEWISE
    
    DISCOUNT --> PIECEWISE
    ZERO --> PIECEWISE
    FORWARD --> PIECEWISE
    
    LINEAR --> PIECEWISE
    LOGLINEAR --> PIECEWISE
    CUBIC --> PIECEWISE
    CONVEXMONOTONE --> PIECEWISE
    
    PIECEWISE --> INTERPOLATED
    INTERPOLATED --> YIELDTS
    
    PIECEWISE --> CONTRIBUTOR
    CONTRIBUTOR --> MULTICURVEBOOT
    MULTICURVEBOOT --> MULTICURVE
    
    YIELDTS --> OBSERVABLE
    PIECEWISE --> LAZYOBJECT
    LAZYOBJECT --> OBSERVER
    LAZYOBJECT --> OBSERVABLE
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:1-1000](), [ql/termstructures/yield/ratehelpers.hpp:1-400](), [ql/termstructures/iterativebootstrap.hpp:1-400](), [ql/termstructures/globalbootstrap.hpp:1-433]()

---

## Core Components

### PiecewiseYieldCurve Template Class

The `PiecewiseYieldCurve` is a template class parameterized by three types:

```mermaid
graph LR
    PIECEWISE["PiecewiseYieldCurve<br/>&lt;Trait, Interpolator, Bootstrap&gt;"]
    
    TRAIT["Trait Types<br/>- Discount<br/>- ZeroYield<br/>- ForwardRate"]
    INTERP["Interpolator Types<br/>- Linear<br/>- LogLinear<br/>- Cubic<br/>- ConvexMonotone<br/>- BackwardFlat"]
    BOOT["Bootstrap Types<br/>- IterativeBootstrap<br/>- GlobalBootstrap<br/>- LocalBootstrap"]
    
    TRAIT --> PIECEWISE
    INTERP --> PIECEWISE
    BOOT --> PIECEWISE
    
    PIECEWISE --> METHODS["Key Methods<br/>discount(date)<br/>zeroRate(date)<br/>forwardRate(date)"]
    PIECEWISE --> DATA["Internal Data<br/>dates_<br/>times_<br/>data_<br/>interpolation_"]
```

The trait determines what quantity is interpolated:
- **Discount**: Interpolates discount factors `DF(t)`
- **ZeroYield**: Interpolates zero rates `z(t)`
- **ForwardRate**: Interpolates instantaneous forward rates `f(t)`

**Sources:** [test-suite/piecewiseyieldcurve.cpp:349-562](), [ql/termstructures/iterativebootstrap.hpp:75-120]()

---

## Rate Helpers

### Rate Helper Hierarchy

```mermaid
graph TB
    BOOTSTRAP["BootstrapHelper&lt;TS&gt;<br/>Base class"]
    RELATIVE["RelativeDateBootstrapHelper&lt;TS&gt;<br/>Date-relative helpers"]
    RATEHELPER["RateHelper<br/>typedef for YieldTermStructure"]
    
    BOOTSTRAP --> RELATIVE
    BOOTSTRAP --> RATEHELPER
    RELATIVE --> RATEHELPER
    
    RATEHELPER --> DEPOSIT["DepositRateHelper<br/>impliedQuote()"]
    RATEHELPER --> FRA["FraRateHelper<br/>useIndexedCoupon_<br/>pillarChoice_"]
    RATEHELPER --> FUTURES["FuturesRateHelper<br/>convexityAdjustment()"]
    RATEHELPER --> SWAP["SwapRateHelper<br/>swap_<br/>spread_"]
    RATEHELPER --> BOND["FixedRateBondHelper"]
    RATEHELPER --> BMA["BMASwapRateHelper"]
    RATEHELPER --> FXSWAP["FxSwapRateHelper"]
    
    DEPOSIT --> METHODS["Common Interface<br/>quote()<br/>impliedQuote()<br/>quoteError()<br/>pillarDate()<br/>maturityDate()<br/>latestRelevantDate()"]
    FRA --> METHODS
    FUTURES --> METHODS
    SWAP --> METHODS
```

**Sources:** [ql/termstructures/bootstraphelper.hpp:51-165](), [ql/termstructures/yield/ratehelpers.hpp:46-400]()

### Rate Helper Types and Usage

| Rate Helper | Market Instrument | Key Parameters | Pillar Determination |
|-------------|-------------------|----------------|---------------------|
| `DepositRateHelper` | Deposit rate | tenor, fixingDays, dayCounter | maturityDate |
| `FraRateHelper` | Forward Rate Agreement | monthsToStart, monthsToEnd, useIndexedCoupon | pillarChoice: MaturityDate, LastRelevantDate, CustomDate |
| `FuturesRateHelper` | Futures contract | iborStartDate, convexityAdjustment, type (IMM/ASX) | maturityDate |
| `SwapRateHelper` | Interest rate swap | tenor, fixedFrequency, floatingIndex, spread | pillarChoice: MaturityDate, LastRelevantDate |
| `FixedRateBondHelper` | Fixed coupon bond | schedule, coupons, price | maturityDate |
| `BMASwapRateHelper` | BMA vs LIBOR swap | tenor, bmaIndex, liborIndex | maturityDate |
| `FxSwapRateHelper` | FX swap points | fwdPoint, spotFx, tenor | maturityDate |

**Sources:** [ql/termstructures/yield/ratehelpers.hpp:50-400](), [test-suite/piecewiseyieldcurve.cpp:165-346]()

### FRA Rate Helper: Indexed vs Par Coupon

The `FraRateHelper` supports two calculation modes controlled by the `useIndexedCoupon` flag:

```mermaid
graph LR
    FRA["FraRateHelper"]
    
    INDEXED["useIndexedCoupon = true<br/>Uses index fixing:<br/>iborIndex->fixing(fixingDate)"]
    PAR["useIndexedCoupon = false<br/>Par coupon approximation:<br/>(DF(start)/DF(end) - 1) / tau"]
    
    FRA --> INDEXED
    FRA --> PAR
    
    INDEXED --> IBORCOUPON["Corresponds to<br/>IborCoupon pricing"]
    PAR --> FRARATE["Direct FRA rate<br/>calculation"]
```

**Sources:** [ql/termstructures/yield/ratehelpers.cpp:360-423](), [test-suite/piecewiseyieldcurve.cpp:440-503]()

---

## Bootstrap Algorithms

### IterativeBootstrap Algorithm

The `IterativeBootstrap` class implements a pillar-by-pillar construction algorithm with retry logic:

```mermaid
graph TB
    START["initialize()<br/>Sort helpers<br/>Skip expired<br/>Setup dates/times"]
    
    LOOP["For each pillar i"]
    
    BRACKET["Determine min/max<br/>Calculate guess"]
    
    SOLVE["Solve for data[i]<br/>error function:<br/>helper->quoteError()"]
    
    SUCCESS{Success?}
    
    RETRY{More<br/>attempts?}
    
    WIDEN["Widen bounds<br/>min *= minFactor<br/>max *= maxFactor"]
    
    FALLBACK{dontThrow?}
    
    SEARCH["dontThrowFallback()<br/>Search for min error"]
    
    FAIL["Throw exception"]
    
    CONVERGENCE{Global<br/>convergence?}
    
    DONE["validCurve_ = true"]
    
    START --> LOOP
    LOOP --> BRACKET
    BRACKET --> SOLVE
    SOLVE --> SUCCESS
    SUCCESS -->|Yes| CONVERGENCE
    SUCCESS -->|No| RETRY
    RETRY -->|Yes| WIDEN
    WIDEN --> BRACKET
    RETRY -->|No| FALLBACK
    FALLBACK -->|Yes| SEARCH
    FALLBACK -->|No| FAIL
    SEARCH --> CONVERGENCE
    CONVERGENCE -->|Yes| DONE
    CONVERGENCE -->|No| LOOP
```

Key features:
- Uses `Brent` solver for first pillar, `FiniteDifferenceNewtonSafe` for subsequent pillars
- Supports widening bounds via `maxFactor` and `minFactor` on retry
- Optional `dontThrow` mode returns best-effort result
- Convergence loop for non-local interpolators

**Sources:** [ql/termstructures/iterativebootstrap.hpp:74-391](), [ql/termstructures/iterativebootstrap.hpp:222-390]()

### GlobalBootstrap Algorithm

The `GlobalBootstrap` class performs global optimization across all pillars simultaneously:

```mermaid
graph TB
    SETUP["setupCostFunction()<br/>Initialize helpers<br/>Build dates vector<br/>Merge pillar dates + additionalDates"]
    
    GUESS["Build initial guess:<br/>For each pillar:<br/>Traits::guess()"]
    
    COST["Cost function:<br/>evaluateCostFunction()<br/>Returns Array of helper errors"]
    
    OPTIMIZE["LevenbergMarquardt<br/>minimize(problem)"]
    
    UPDATE["setCostFunctionArgument()<br/>Traits::updateGuess()<br/>interpolation_.update()"]
    
    CONVERGE{EndCriteria<br/>succeeded?}
    
    VALID["setToValid()<br/>validCurve_ = true"]
    
    FAIL["Throw exception"]
    
    SETUP --> GUESS
    GUESS --> COST
    COST --> OPTIMIZE
    OPTIMIZE --> UPDATE
    UPDATE --> COST
    OPTIMIZE --> CONVERGE
    CONVERGE -->|Yes| VALID
    CONVERGE -->|No| FAIL
```

Key features:
- Supports `additionalDates` and `additionalPenalties` for constraints
- Can optimize `additionalVariables` (e.g., convexity adjustments)
- Instrument-specific weighting via `instrumentWeights`
- Integrates with `MultiCurveBootstrap` for simultaneous multi-curve calibration

**Sources:** [ql/termstructures/globalbootstrap.hpp:105-429](), [ql/termstructures/globalbootstrap.cpp:25-118]()

### LocalBootstrap Algorithm

The `LocalBootstrap` class provides localized fitting for non-local interpolation methods:

```mermaid
graph LR
    LOCAL["LocalBootstrap<br/>localisation parameter"]
    
    WINDOW["Optimization window:<br/>current pillar ±<br/>localisation points"]
    
    PENALTY["PenaltyFunction<br/>Sum of squared errors<br/>for helpers in window"]
    
    LEVENBERG["LevenbergMarquardt<br/>on localized problem"]
    
    LOCAL --> WINDOW
    WINDOW --> PENALTY
    PENALTY --> LEVENBERG
```

Benefits: Localizes risk profile while using smooth interpolation (e.g., ConvexMonotone spline).

**Sources:** [ql/termstructures/localbootstrap.hpp:69-103](), [ql/termstructures/localbootstrap.hpp:133-240]()

---

## Multi-Curve Framework

### MultiCurve Architecture

The `MultiCurve` class manages cycles of interdependent yield curves:

```mermaid
graph TB
    subgraph "Construction Phase"
        INTERNAL1["RelinkableHandle<br/>internalHandleOIS"]
        INTERNAL2["RelinkableHandle<br/>internalHandleDiscount"]
        
        CURVE1["PiecewiseYieldCurve<br/>OIS curve<br/>Uses internalHandleDiscount"]
        CURVE2["ZeroSpreadedTermStructure<br/>Discount curve<br/>Uses internalHandleOIS"]
        
        MULTICURVE["MultiCurve<br/>shared_ptr"]
    end
    
    subgraph "Registration Phase"
        ADDBOOT1["addBootstrappedCurve()<br/>internalHandleOIS<br/>move(curve1)"]
        ADDNON["addNonBootstrappedCurve()<br/>internalHandleDiscount<br/>move(curve2)"]
        
        EXTERNAL1["Handle externalOIS<br/>Shared ownership with MultiCurve"]
        EXTERNAL2["Handle externalDiscount<br/>Shared ownership with MultiCurve"]
    end
    
    subgraph "Bootstrap Phase"
        MULTI_BOOTSTRAP["MultiCurveBootstrap<br/>runMultiCurveBootstrap()"]
        
        GLOBAL1["GlobalBootstrap<br/>contributor 1<br/>setupCostFunction()"]
        GLOBAL2["GlobalBootstrap<br/>contributor 2<br/>setupCostFunction()"]
        
        OPTIMIZE["Global optimization:<br/>Concatenate guesses<br/>Concatenate errors<br/>LevenbergMarquardt"]
    end
    
    INTERNAL1 --> CURVE1
    INTERNAL2 --> CURVE2
    
    CURVE1 --> ADDBOOT1
    CURVE2 --> ADDNON
    
    ADDBOOT1 --> EXTERNAL1
    ADDNON --> EXTERNAL2
    
    MULTICURVE --> MULTI_BOOTSTRAP
    MULTI_BOOTSTRAP --> GLOBAL1
    MULTI_BOOTSTRAP --> GLOBAL2
    GLOBAL1 --> OPTIMIZE
    GLOBAL2 --> OPTIMIZE
```

Key concepts:
- **Internal handles**: Used within the cycle, no ownership/observability
- **External handles**: Used outside, shared ownership with `MultiCurve`
- **Cycle breaking**: `null_deleter()` prevents circular `shared_ptr` dependencies
- **Notification prevention**: Internal handles not registered as observers

**Sources:** [ql/termstructures/multicurve.hpp:36-107](), [ql/termstructures/multicurve.cpp:25-78]()

### MultiCurveBootstrap Process

```mermaid
sequenceDiagram
    participant MC as MultiCurve
    participant MCB as MultiCurveBootstrap
    participant C1 as Contributor 1
    participant C2 as Contributor 2
    participant OPT as Optimizer
    
    MC->>MCB: add(contributor1)
    MC->>MCB: add(contributor2)
    
    Note over MC,MCB: First calculation triggered
    
    MC->>MCB: runMultiCurveBootstrap()
    
    MCB->>C1: setupCostFunction()
    C1-->>MCB: Array guess1
    
    MCB->>C2: setupCostFunction()
    C2-->>MCB: Array guess2
    
    Note over MCB: Concatenate guesses
    
    loop Optimization iterations
        MCB->>C1: setCostFunctionArgument(x1)
        MCB->>C2: setCostFunctionArgument(x2)
        
        MCB->>C1: evaluateCostFunction()
        C1-->>MCB: Array errors1
        
        MCB->>C2: evaluateCostFunction()
        C2-->>MCB: Array errors2
        
        Note over MCB: Concatenate errors
        
        MCB->>OPT: Evaluate cost
        OPT-->>MCB: Update x
    end
    
    MCB->>C1: setToValid()
    MCB->>C2: setToValid()
```

**Sources:** [ql/termstructures/globalbootstrap.cpp:41-116]()

---

## Observable Pattern and Dependency Management

### Observable Pattern in Yield Curves

```mermaid
graph TB
    subgraph "Observable Sources"
        QUOTE1["SimpleQuote<br/>Deposit rate"]
        QUOTE2["SimpleQuote<br/>Swap rate"]
        EVALDATE["Settings::evaluationDate()"]
    end
    
    subgraph "Rate Helpers"
        DEPOSIT["DepositRateHelper<br/>Observer"]
        SWAP["SwapRateHelper<br/>Observer"]
    end
    
    subgraph "Yield Curve"
        PIECEWISE["PiecewiseYieldCurve<br/>LazyObject<br/>Observer + Observable"]
        CALC["calculate()<br/>performCalculations()<br/>bootstrap.calculate()"]
    end
    
    subgraph "Instruments"
        BOND["Bond<br/>Observer"]
        OPTION["Option<br/>Observer"]
    end
    
    QUOTE1 --> DEPOSIT
    QUOTE2 --> SWAP
    EVALDATE --> DEPOSIT
    EVALDATE --> SWAP
    
    DEPOSIT -.registerWith.-> PIECEWISE
    SWAP -.registerWith.-> PIECEWISE
    
    QUOTE1 -.notifyObservers.-> DEPOSIT
    DEPOSIT -.update.-> PIECEWISE
    PIECEWISE -.calculated_=false.-> CALC
    
    PIECEWISE --> BOND
    PIECEWISE --> OPTION
    
    PIECEWISE -.notifyObservers.-> BOND
    PIECEWISE -.notifyObservers.-> OPTION
```

**Sources:** [ql/patterns/observable.hpp:62-270](), [ql/patterns/lazyobject.hpp:32-146]()

### LazyObject Calculation Flow

```mermaid
graph TB
    ACCESS["Client calls<br/>curve->discount(date)"]
    
    CHECK{calculated_?}
    
    FROZEN{frozen_?}
    
    PERFORM["performCalculations()<br/>bootstrap.calculate()"]
    
    CACHED["Return cached result"]
    
    SETCALC["calculated_ = true"]
    
    ACCESS --> CHECK
    CHECK -->|No| FROZEN
    CHECK -->|Yes| CACHED
    FROZEN -->|No| PERFORM
    FROZEN -->|Yes| CACHED
    PERFORM --> SETCALC
    SETCALC --> CACHED
    
    style FROZEN fill:#f9f9f9
    style CACHED fill:#e8f5e9
```

Key `LazyObject` methods:
- `calculate()`: Triggers calculation if not cached
- `recalculate()`: Forces recalculation and notifies observers
- `freeze()`: Prevents recalculation
- `unfreeze()`: Re-enables recalculation and notifies

**Sources:** [ql/patterns/lazyobject.hpp:186-275](), [test-suite/piecewiseyieldcurve.cpp:830-873]()

### Notification Settings

```mermaid
graph LR
    SETTINGS["ObservableSettings<br/>Singleton"]
    
    ENABLED["updatesEnabled()<br/>Normal operation"]
    DISABLED["disableUpdates(false)<br/>No notifications"]
    DEFERRED["disableUpdates(true)<br/>Batch notifications"]
    
    ENABLE["enableUpdates()<br/>Trigger deferred updates"]
    
    SETTINGS --> ENABLED
    SETTINGS --> DISABLED
    SETTINGS --> DEFERRED
    DEFERRED --> ENABLE
```

Use cases:
- **Disabled**: Prevent cascading updates during batch quote changes
- **Deferred**: Queue notifications, then process all at once via `enableUpdates()`
- **Forward settings**: `forwardFirstNotificationOnly()` vs `alwaysForwardNotifications()`

**Sources:** [ql/patterns/observable.hpp:88-115](), [test-suite/observable.cpp:136-186]()

---

## Typical Usage Flow

### Single Curve Bootstrap

```mermaid
sequenceDiagram
    participant USER as User Code
    participant QUOTE as SimpleQuote
    participant HELPER as DepositRateHelper
    participant CURVE as PiecewiseYieldCurve
    participant BOOT as IterativeBootstrap
    
    USER->>QUOTE: new SimpleQuote(rate)
    USER->>HELPER: new DepositRateHelper(quote, tenor)
    
    Note over USER: Collect all helpers
    
    USER->>CURVE: new PiecewiseYieldCurve(helpers)
    
    Note over CURVE: First access
    
    USER->>CURVE: discount(date)
    CURVE->>BOOT: calculate()
    
    loop For each pillar
        BOOT->>HELPER: setTermStructure(this)
        BOOT->>HELPER: quoteError()
        Note over BOOT: Solve for curve point
    end
    
    BOOT-->>CURVE: calculated_ = true
    CURVE-->>USER: Return discount factor
    
    Note over USER: Update quote
    
    USER->>QUOTE: setValue(newRate)
    QUOTE->>HELPER: update()
    HELPER->>CURVE: update()
    Note over CURVE: calculated_ = false
    
    USER->>CURVE: discount(date)
    CURVE->>BOOT: calculate()
    Note over BOOT: Re-bootstrap
    CURVE-->>USER: Return new discount factor
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:349-401]()

### Multi-Curve Bootstrap

```mermaid
sequenceDiagram
    participant USER as User Code
    participant INT_OIS as internalHandleOIS
    participant INT_DISC as internalHandleDiscount
    participant C_OIS as OIS Curve
    participant C_DISC as Discount Curve
    participant MC as MultiCurve
    participant EXT_OIS as externalHandleOIS
    participant EXT_DISC as externalHandleDiscount
    
    USER->>INT_OIS: Create empty handle
    USER->>INT_DISC: Create empty handle
    
    Note over USER: Create curves with cross-dependencies
    
    USER->>C_OIS: new PiecewiseYieldCurve<br/>uses INT_DISC
    USER->>C_DISC: new ZeroSpreadedTermStructure<br/>uses INT_OIS
    
    USER->>MC: new MultiCurve(optimizer)
    
    USER->>MC: addBootstrappedCurve(INT_OIS, move(C_OIS))
    MC->>INT_OIS: linkTo(C_OIS, observer=false)
    MC-->>EXT_OIS: Return external handle
    
    USER->>MC: addNonBootstrappedCurve(INT_DISC, move(C_DISC))
    MC->>INT_DISC: linkTo(C_DISC, observer=false)
    MC-->>EXT_DISC: Return external handle
    
    Note over USER: Use external handles
    
    USER->>EXT_OIS: discount(date)
    EXT_OIS->>MC: Access curve
    MC->>C_OIS: calculate()
    Note over C_OIS,C_DISC: Global bootstrap<br/>both curves simultaneously
```

**Sources:** [ql/termstructures/multicurve.hpp:41-78](), [test-suite/piecewiseyieldcurve.cpp:1800-2000]() (inferred from description)

---

## Implementation Details

### Bootstrap Helper Interface

Every rate helper must implement:

```
class RateHelper : public BootstrapHelper<YieldTermStructure> {
    Real impliedQuote() const override;
    void setTermStructure(YieldTermStructure*) override;
    Date earliestDate() const override;
    Date maturityDate() const override;
    Date latestRelevantDate() const override;
    Date pillarDate() const override;
}
```

The `quoteError()` method (inherited from `BootstrapHelper`) returns:
```
Real quoteError() const { return quote_->value() - impliedQuote(); }
```

This is the objective function that bootstrap algorithms minimize to zero.

**Sources:** [ql/termstructures/bootstraphelper.hpp:61-120]()

### Pillar Date vs Latest Relevant Date

```mermaid
graph LR
    START["Value Date<br/>Curve reference date"]
    
    PILLAR["Pillar Date<br/>Where curve point is placed"]
    
    MATURITY["Maturity Date<br/>Instrument maturity"]
    
    LATEST["Latest Relevant Date<br/>Last date affecting valuation"]
    
    START --> PILLAR
    PILLAR --> MATURITY
    MATURITY --> LATEST
    
    EXAMPLE["Example: 3m FRA<br/>Value: T+2<br/>Pillar: depends on choice<br/>Maturity: 3m forward<br/>Latest: Ibor fixing end"]
```

For a 3-month FRA:
- `earliestDate`: FRA start date
- `maturityDate`: FRA end date  
- `latestRelevantDate`: Underlying Ibor fixing end date (if using indexed coupon)
- `pillarDate`: User choice via `Pillar::Choice` enum

**Sources:** [ql/termstructures/yield/ratehelpers.cpp:392-449](), [ql/termstructures/bootstraphelper.hpp:40-47]()

### Traits and Transformations

The `Traits` class (Discount, ZeroYield, ForwardRate) provides:

```
static Real guess(Size i, const Curve* c, bool validData, Size firstAliveHelper);
static void updateGuess(std::vector<Real>& data, Real guess, Size i);
static Real minValueAfter(Size i, const Curve* c, bool validData, Size first);
static Real maxValueAfter(Size i, const Curve* c, bool validData, Size first);

// For GlobalBootstrap:
static Real transformDirect(Real x, Size i, const Curve* c);
static Real transformInverse(Real x, Size i, const Curve* c);
```

These enable curve construction in transformed space (e.g., log-discount factors for positivity).

**Sources:** [ql/termstructures/iterativebootstrap.hpp:252-317](), [ql/termstructures/globalbootstrap.hpp:369-389]()

---

## Testing and Validation

### Test Coverage

The test suite validates:

| Test Category | Test Method | Validation Approach |
|--------------|-------------|---------------------|
| Consistency | `testCurveConsistency()` | Repricing instruments used in bootstrap |
| Interpolation | Various test cases | Different trait/interpolator combinations |
| Observability | `testObservability()` | Verify notification propagation |
| LIBOR Fixings | `testLiborFixing()` | Handle historical fixings |
| FRA | `testParFraRegression()` | Both indexed and par coupon modes |
| Bootstrap algorithms | Multiple tests | Iterative, Local, Global algorithms |

**Sources:** [test-suite/piecewiseyieldcurve.cpp:349-828]()

### Validation Methods

```mermaid
graph TB
    REPRICING["Repricing Validation<br/>Instrument NPV = Market NPV"]
    
    DEPOSITS["Deposits:<br/>index.fixing(today) = market rate"]
    
    SWAPS["Swaps:<br/>swap.fairRate() = market rate"]
    
    BONDS["Bonds:<br/>bond.cleanPrice() = market price"]
    
    FRAS["FRAs:<br/>fra.forwardRate() = market rate"]
    
    FUTURES["Futures:<br/>impliedQuote() = 100 - market rate"]
    
    REPRICING --> DEPOSITS
    REPRICING --> SWAPS
    REPRICING --> BONDS
    REPRICING --> FRAS
    REPRICING --> FUTURES
```

The `impliedQuote()` method calculates the theoretical quote implied by the current curve. Bootstrap minimizes `quoteError() = marketQuote - impliedQuote()`.

**Sources:** [test-suite/piecewiseyieldcurve.cpp:362-561]()

---

This document covers the core architecture of yield curve construction in QuantLib. For details on specific pricing engines that use these curves, see the Option Pricing Engines documentation [#2.3](#2.3). For advanced cash flow calculations including OIS coupons, see [#2.2](#2.2).

---

# Page: Cash Flows and Overnight Indexed Coupons

# Cash Flows and Overnight Indexed Coupons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ql/cashflows/blackovernightindexedcouponpricer.cpp](ql/cashflows/blackovernightindexedcouponpricer.cpp)
- [ql/cashflows/blackovernightindexedcouponpricer.hpp](ql/cashflows/blackovernightindexedcouponpricer.hpp)
- [ql/cashflows/overnightindexedcoupon.cpp](ql/cashflows/overnightindexedcoupon.cpp)
- [ql/cashflows/overnightindexedcoupon.hpp](ql/cashflows/overnightindexedcoupon.hpp)
- [ql/cashflows/overnightindexedcouponpricer.cpp](ql/cashflows/overnightindexedcouponpricer.cpp)
- [ql/cashflows/overnightindexedcouponpricer.hpp](ql/cashflows/overnightindexedcouponpricer.hpp)
- [ql/instruments/makeois.cpp](ql/instruments/makeois.cpp)
- [ql/instruments/makeois.hpp](ql/instruments/makeois.hpp)
- [ql/instruments/makevanillaswap.cpp](ql/instruments/makevanillaswap.cpp)
- [ql/instruments/makevanillaswap.hpp](ql/instruments/makevanillaswap.hpp)
- [ql/instruments/overnightindexedswap.cpp](ql/instruments/overnightindexedswap.cpp)
- [ql/instruments/overnightindexedswap.hpp](ql/instruments/overnightindexedswap.hpp)
- [ql/termstructures/yield/oisratehelper.cpp](ql/termstructures/yield/oisratehelper.cpp)
- [ql/termstructures/yield/oisratehelper.hpp](ql/termstructures/yield/oisratehelper.hpp)
- [test-suite/overnightindexedcoupon.cpp](test-suite/overnightindexedcoupon.cpp)
- [test-suite/overnightindexedswap.cpp](test-suite/overnightindexedswap.cpp)

</details>



## Purpose and Scope

This document describes the cash flow modeling infrastructure for overnight indexed coupons in QuantLib, specifically focusing on coupons that reference overnight rates (e.g., SOFR, ESTR, SONIA). These coupons compound or average daily overnight fixings over an accrual period, with support for market conventions including lookback periods, lockout conventions, observation shifts, and optional caps/floors.

For information about the overnight indexed swap instruments that use these coupons, see [Overnight Indexed Swaps](#2.2). For details on how these coupons are used in yield curve bootstrapping, see [Term Structures and Yield Curves](#2.1).

## Core Components Overview

The overnight indexed coupon system consists of three main layers: the coupon classes, the leg builder, and the pricing infrastructure.

```mermaid
graph TB
    subgraph "Coupon Classes"
        ONC["OvernightIndexedCoupon<br/>Base coupon class"]
        CFONC["CappedFlooredOvernightIndexedCoupon<br/>Capped/floored variant"]
    end
    
    subgraph "Leg Builder"
        ONL["OvernightLeg<br/>Builder pattern"]
    end
    
    subgraph "Pricer Hierarchy"
        BASE["OvernightIndexedCouponPricer<br/>Abstract base"]
        COMP["CompoundingOvernightIndexedCouponPricer<br/>Compound averaging"]
        ARITH["ArithmeticAveragedOvernightIndexedCouponPricer<br/>Simple averaging"]
        BLACKCOMP["BlackCompoundingOvernightIndexedCouponPricer<br/>Black caps/floors compound"]
        BLACKARITH["BlackAveragingOvernightIndexedCouponPricer<br/>Black caps/floors averaged"]
    end
    
    subgraph "Instruments"
        OIS["OvernightIndexedSwap<br/>OIS instrument"]
        HELPER["OISRateHelper<br/>Curve bootstrapping"]
    end
    
    ONC --> ONL
    CFONC --> ONL
    ONL --> OIS
    
    BASE --> COMP
    BASE --> ARITH
    COMP --> BLACKCOMP
    ARITH --> BLACKARITH
    
    COMP --> ONC
    ARITH --> ONC
    BLACKCOMP --> CFONC
    BLACKARITH --> CFONC
    
    ONL --> HELPER
```

**Diagram: Overnight Indexed Coupon Component Architecture**

Sources: [ql/cashflows/overnightindexedcoupon.hpp:1-272](), [ql/cashflows/overnightindexedcouponpricer.hpp:1-178](), [ql/cashflows/blackovernightindexedcouponpricer.hpp:1-98]()

## OvernightIndexedCoupon Class

The `OvernightIndexedCoupon` class models a coupon that pays interest based on daily overnight index fixings. It inherits from `FloatingRateCoupon` and adds specialized handling for overnight rate compounding or averaging.

### Key Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `paymentDate` | `Date` | When the coupon is paid |
| `nominal` | `Real` | Notional amount |
| `startDate` / `endDate` | `Date` | Accrual period boundaries |
| `overnightIndex` | `ext::shared_ptr<OvernightIndex>` | Reference overnight index (e.g., SOFR) |
| `gearing` | `Real` | Multiplier for the rate (default 1.0) |
| `spread` | `Spread` | Additional spread (default 0.0) |
| `telescopicValueDates` | `bool` | Use optimized value dates (default false) |
| `averagingMethod` | `RateAveraging::Type` | `Compound` or `Simple` |
| `lookbackDays` | `Natural` | Fixing observation lag |
| `lockoutDays` | `Natural` | Days to freeze the fixing at period end |
| `applyObservationShift` | `bool` | Apply lookback to interest dates |
| `compoundSpreadDaily` | `bool` | Compound spread daily or add after |

Sources: [ql/cashflows/overnightindexedcoupon.hpp:57-75](), [ql/cashflows/overnightindexedcoupon.cpp:50-79]()

### Internal Date Schedules

The coupon constructs three parallel date vectors to manage the overnight fixing schedule:

```mermaid
graph LR
    subgraph "Date Vectors"
        FD["fixingDates_<br/>vector&lt;Date&gt;<br/>Dates to pull fixings"]
        VD["valueDates_<br/>vector&lt;Date&gt;<br/>Value dates for forwards"]
        ID["interestDates_<br/>vector&lt;Date&gt;<br/>Interest accrual dates"]
    end
    
    subgraph "Associated Data"
        DT["dt_<br/>vector&lt;Time&gt;<br/>Day count fractions"]
        FIX["fixings_<br/>vector&lt;Rate&gt;<br/>Cached fixings"]
    end
    
    FD --> FIX
    ID --> DT
    VD -.telescope.-> FD
```

**Diagram: Internal Date Schedule Structure**

The constructor generates these schedules based on the overnight index calendar:

1. **valueDates_**: Daily schedule from start to end, adjusted by business day convention [ql/cashflows/overnightindexedcoupon.cpp:115-124]()
2. **fixingDates_**: Derived from valueDates_ with lookback applied [ql/cashflows/overnightindexedcoupon.cpp:148-178]()
3. **interestDates_**: Same as valueDates_ unless observation shift is used [ql/cashflows/overnightindexedcoupon.cpp:146-168]()
4. **dt_**: Year fractions between consecutive interest dates [ql/cashflows/overnightindexedcoupon.cpp:190-193]()

Sources: [ql/cashflows/overnightindexedcoupon.cpp:93-194]()

## Lookback, Lockout, and Observation Shift

These three mechanisms control how overnight fixings are observed and applied, addressing operational and market convention requirements.

### Lookback Period

Lookback shifts the fixing observation dates backward by a specified number of business days. This allows counterparties to know the coupon amount before payment.

**Without observation shift**: The fixing pulled k days before is applied to the interest period starting on that day.

**With observation shift**: The fixing pulled k days before is applied to a shortened interest period that also ends k days earlier.

```mermaid
graph TB
    subgraph "Lookback Without Observation Shift"
        V1["Value Date: Jan 5"]
        F1["Fixing Date: Jan 3<br/>(2-day lookback)"]
        I1["Interest Date: Jan 5"]
        I2["Interest Date: Jan 6"]
        
        F1 -.fixing.-> V1
        I1 --> I2
    end
    
    subgraph "Lookback With Observation Shift"
        V2["Value Date: Jan 5"]
        F2["Fixing Date: Jan 3<br/>(2-day lookback)"]
        I3["Interest Date: Jan 3"]
        I4["Interest Date: Jan 4"]
        
        F2 -.fixing.-> V2
        I3 --> I4
    end
```

**Diagram: Lookback with and without Observation Shift**

Implementation: [ql/cashflows/overnightindexedcoupon.cpp:151-177]()

Sources: [ql/cashflows/overnightindexedcoupon.cpp:87-91](), [ql/cashflows/overnightindexedcoupon.cpp:157-168]()

### Lockout Days

Lockout freezes the fixing rate for the last k days of the accrual period. The fixing from k days before the period end is reused for the remaining days.

```mermaid
graph LR
    D1["Day 1<br/>Fix: 2.40%"]
    D2["Day 2<br/>Fix: 2.41%"]
    D3["..."]
    D4["Day N-3<br/>Fix: 2.45%<br/>(Lockout starts)"]
    D5["Day N-2<br/>Fix: 2.45%<br/>(frozen)"]
    D6["Day N-1<br/>Fix: 2.45%<br/>(frozen)"]
    D7["Day N<br/>Fix: 2.45%<br/>(frozen)"]
    
    D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7
```

**Diagram: 3-Day Lockout Mechanism**

Implementation: [ql/cashflows/overnightindexedcoupon.cpp:179-187]()

```cpp
// Lockout implementation
if (lockoutDays_ != 0) {
    Date lockoutDate = fixingDates_[n_ - 1 - lockoutDays_];
    for (Size i = n_ - 1; i > n_ - 1 - lockoutDays_; --i)
        fixingDates_[i] = lockoutDate;
}
```

Sources: [ql/cashflows/overnightindexedcoupon.cpp:179-187](), [test-suite/overnightindexedcoupon.cpp:558-573]()

### Telescopic Formula Compatibility

The telescopic formula optimizes forward-looking rate projections by using discount factor ratios instead of individual fixings. However, it cannot be applied when lookback differs from the index's intrinsic fixing days, except when observation shift is used with a zero-day fixing index.

| Configuration | Telescopic Compatible? |
|---------------|----------------------|
| No lookback | ✓ Yes |
| Lookback = index fixing days | ✓ Yes |
| Lookback ≠ index fixing days, no observation shift | ✗ No |
| Lookback with observation shift, 0-day fixing index | ✓ Yes |

Implementation: [ql/cashflows/overnightindexedcoupon.hpp:124-128](), [ql/cashflows/overnightindexedcoupon.cpp:104-105]()

Sources: [ql/cashflows/overnightindexedcoupon.cpp:104-105](), [ql/cashflows/overnightindexedcoupon.hpp:119-128]()

## Averaging Methods

QuantLib supports two averaging conventions for overnight coupons: compound and simple (arithmetic).

### Compound Averaging

Compound averaging applies daily compounding to the overnight fixings:

$$
\text{Rate} = \frac{1}{\tau} \left( \prod_{i=1}^{n} (1 + r_i \cdot \Delta t_i) - 1 \right)
$$

Where:
- $r_i$ = overnight fixing on day $i$
- $\Delta t_i$ = day count fraction for day $i$
- $\tau$ = coupon accrual period

The `CompoundingOvernightIndexedCouponPricer` implements this formula with optimizations for forward projections using the telescopic property.

Sources: [ql/cashflows/overnightindexedcouponpricer.cpp:83-106](), [ql/cashflows/overnightindexedcoupon.cpp:195-207]()

### Simple (Arithmetic) Averaging

Simple averaging computes the arithmetic mean of overnight fixings:

$$
\text{Rate} = \frac{1}{n} \sum_{i=1}^{n} r_i
$$

This method requires convexity adjustments for accurate forward projections. The `ArithmeticAveragedOvernightIndexedCouponPricer` optionally applies adjustments based on Katsumi Takada (2011).

| Pricer Parameter | Purpose |
|------------------|---------|
| `meanReversion` | Mean reversion speed for convexity (default 0.03) |
| `volatility` | Rate volatility for convexity (default 0.0, no adjustment) |
| `byApprox` | Use Takada approximation vs. exact formula |

Sources: [ql/cashflows/overnightindexedcouponpricer.hpp:135-174](), [test-suite/overnightindexedswap.cpp:402-420]()

### Spread Treatment

Spreads can be applied in two ways:

**Compound spread daily** (`compoundSpreadDaily = true`):
$$
\text{Rate} = \frac{1}{\tau} \left( \prod_{i=1}^{n} (1 + (r_i + s) \cdot \Delta t_i) - 1 \right)
$$

**Add spread after compounding** (`compoundSpreadDaily = false`):
$$
\text{Rate} = \frac{1}{\tau} \left( \prod_{i=1}^{n} (1 + r_i \cdot \Delta t_i) - 1 \right) + s
$$

Sources: [ql/cashflows/overnightindexedcoupon.cpp:248-259](), [test-suite/overnightindexedcoupon.cpp:346-367]()

## Coupon Pricing

The pricing infrastructure separates the rate calculation logic from the coupon classes using the Strategy pattern.

```mermaid
graph TB
    FC["FloatingRateCoupon<br/>setPricer()"]
    
    subgraph "Base Pricer"
        BASE["OvernightIndexedCouponPricer<br/>- initialize()<br/>- averageRate()<br/>- capletRate()<br/>- floorletRate()"]
    end
    
    subgraph "Vanilla Pricers"
        COMP["CompoundingOvernightIndexedCouponPricer<br/>- swapletRate()<br/>- compute()<br/>- effectiveSpread()<br/>- effectiveIndexFixing()"]
        ARITH["ArithmeticAveragedOvernightIndexedCouponPricer<br/>- swapletRate()<br/>- convAdj1() / convAdj2()"]
    end
    
    subgraph "Black Pricers"
        BLACKC["BlackCompoundingOvernightIndexedCouponPricer<br/>- optionletRateGlobal()<br/>- optionletRateLocal()"]
        BLACKA["BlackAveragingOvernightIndexedCouponPricer<br/>- optionletRateGlobal()<br/>- optionletRateLocal()"]
    end
    
    FC --> BASE
    BASE --> COMP
    BASE --> ARITH
    COMP --> BLACKC
    ARITH --> BLACKA
```

**Diagram: Coupon Pricer Class Hierarchy**

Sources: [ql/cashflows/overnightindexedcouponpricer.hpp:41-175]()

### Compounding Pricer Implementation

The `CompoundingOvernightIndexedCouponPricer::compute()` method calculates the rate in three phases:

1. **Past fixings**: Multiply compound factors using historical fixings from the time series
2. **Today's fixing**: Check if today's fixing exists and include it if available  
3. **Future fixings**: Project forward rates using the yield curve

```cpp
// Simplified logic flow from compute()
Real compoundFactor = 1.0;

// Phase 1: Historical fixings
while (i < n && fixingDates[i] < today) {
    Rate fixing = pastFixings[fixingDates[i]];
    compoundFactor *= (1.0 + fixing * dt[i]);
    ++i;
}

// Phase 2: Today (border case)
// ... check for today's fixing ...

// Phase 3: Forward projection
if (canApplyTelescopicFormula()) {
    // Use discount factor ratios for efficiency
    compoundFactor *= startDiscount / endDiscount;
} else {
    // Project each individual fixing
    while (i < n) {
        Rate fixing = index->fixing(fixingDates[i]);
        compoundFactor *= (1.0 + fixing * dt[i]);
        ++i;
    }
}
```

Sources: [ql/cashflows/overnightindexedcouponpricer.cpp:108-244]()

### Telescopic Formula Optimization

When applicable, the telescopic formula significantly improves performance by avoiding projection of individual daily fixings:

$$
\prod_{i=1}^{n} (1 + r_i \cdot \Delta t_i) = \frac{P(t_{\text{start}})}{P(t_{\text{end}})}
$$

Where $P(t)$ is the discount factor at time $t$.

This optimization is implemented in [ql/cashflows/overnightindexedcouponpricer.cpp:184-241](), with special handling for lockout periods where the formula breaks down.

Sources: [ql/cashflows/overnightindexedcouponpricer.cpp:184-241]()

## Capped and Floored Overnight Coupons

The `CappedFlooredOvernightIndexedCoupon` class wraps an underlying `OvernightIndexedCoupon` and applies caps/floors either to the final rate or to daily fixings.

### Construction and Delegation

```cpp
CappedFlooredOvernightIndexedCoupon(
    const ext::shared_ptr<OvernightIndexedCoupon>& underlying,
    Real cap = Null<Real>(),
    Real floor = Null<Real>(), 
    bool nakedOption = false,
    bool dailyCapFloor = false)
```

| Parameter | Purpose |
|-----------|---------|
| `underlying` | Base overnight coupon to cap/floor |
| `cap` | Cap rate (null = uncapped) |
| `floor` | Floor rate (null = unfloored) |
| `nakedOption` | If true, return only the option value (not underlying) |
| `dailyCapFloor` | If true, cap/floor daily rates; if false, cap/floor final rate |

Sources: [ql/cashflows/overnightindexedcoupon.hpp:144-152](), [ql/cashflows/overnightindexedcoupon.cpp:274-305]()

### Effective Strike Calculation

The effective strike depends on four factors: daily vs. global cap/floor, gearing, spread, and spread compounding. The calculation ensures consistency with the coupon's rate formula.

**Daily cap/floor with daily spread compounding**:
```cpp
effectiveCap = cap - underlying->spread();
```

**Daily cap/floor without daily spread compounding**:
```cpp
effectiveCap = cap;
```

**Global cap/floor with daily spread compounding**:
```cpp
effectiveCap = (cap / gearing() - underlying->effectiveSpread());
```

**Global cap/floor without daily spread compounding**:
```cpp
effectiveCap = (cap - underlying->effectiveSpread()) / gearing();
```

Sources: [ql/cashflows/overnightindexedcoupon.cpp:348-396]()

### Black Pricing Methods

The Black pricers implement two pricing approaches:

**Global (period) method**: Applies Black formula to the effective compound rate over the entire period [ql/cashflows/blackovernightindexedcouponpricer.cpp:41-88]()

**Local (daily) method**: Approximates the value by applying Black formula to daily fixings with an averaged volatility adjustment [ql/cashflows/blackovernightindexedcouponpricer.cpp:100-245]()

The local method is more accurate for daily caps/floors but requires iterating through individual fixing dates.

```mermaid
graph TB
    CFON["CappedFlooredOvernightIndexedCoupon"]
    
    subgraph "Pricing Modes"
        GLOBAL["Global Cap/Floor<br/>optionletRateGlobal()<br/>Apply to final rate"]
        LOCAL["Daily Cap/Floor<br/>optionletRateLocal()<br/>Apply to each fixing"]
    end
    
    subgraph "Volatility Handling"
        EFFVOL["Effective Volatility Input<br/>Use directly"]
        ADJVOL["Adjusted Volatility<br/>Dampen by linear function"]
    end
    
    CFON --> GLOBAL
    CFON --> LOCAL
    GLOBAL --> EFFVOL
    GLOBAL --> ADJVOL
    LOCAL --> ADJVOL
```

**Diagram: Capped/Floored Coupon Pricing Modes**

Sources: [ql/cashflows/blackovernightindexedcouponpricer.cpp:41-275]()

## OvernightLeg Builder

The `OvernightLeg` class implements the Builder pattern to construct a leg of overnight indexed coupons with a fluent interface.

### Builder Pattern Usage

```cpp
Schedule schedule = MakeSchedule()
    .from(Date(1, July, 2025))
    .to(Date(1, July, 2026))
    .withTenor(3*Months)
    .withCalendar(UnitedStates(UnitedStates::GovernmentBond))
    .withConvention(ModifiedFollowing);

auto sofr = ext::make_shared<Sofr>(forecastCurve);

Leg overnightLeg = OvernightLeg(schedule, sofr)
    .withNotionals(1000000.0)
    .withPaymentDayCounter(Actual360())
    .withGearings(1.0)
    .withSpreads(0.0010)
    .withAveragingMethod(RateAveraging::Compound)
    .withLookbackDays(2)
    .withLockoutDays(2)
    .withObservationShift(true)
    .compoundingSpreadDaily(true);
```

Sources: [ql/cashflows/overnightindexedcoupon.hpp:211-268](), [test-suite/overnightindexedcoupon.cpp:198-244]()

### Conversion to Leg

The `operator Leg()` implementation iterates through the schedule periods and creates individual coupons:

```mermaid
graph LR
    START["OvernightLeg::operator Leg()"]
    
    subgraph "For each period"
        DATES["Extract dates from schedule"]
        COMPUTE["Compute rate computation dates"]
        GEARING["Check gearing"]
        FIXED["gearing ≈ 0?<br/>Create FixedRateCoupon"]
        FLOAT["Create OvernightIndexedCoupon"]
        CAPFLOOR["Apply caps/floors?<br/>Wrap with CappedFloored"]
    end
    
    RESULT["Return Leg (vector of CashFlows)"]
    
    START --> DATES --> COMPUTE --> GEARING
    GEARING --> FIXED --> RESULT
    GEARING --> FLOAT --> CAPFLOOR --> RESULT
```

**Diagram: OvernightLeg Conversion Logic**

Key logic elements:

1. **Zero gearing**: Creates fixed coupons with the spread as the fixed rate [ql/cashflows/overnightindexedcoupon.cpp:654-658]()
2. **In-arrears vs. in-advance**: Determines rate computation dates [ql/cashflows/overnightindexedcoupon.cpp:621-650]()
3. **Caps/floors**: Wraps coupons with `CappedFlooredOvernightIndexedCoupon` if specified [ql/cashflows/overnightindexedcoupon.cpp:669-680]()

Sources: [ql/cashflows/overnightindexedcoupon.cpp:563-684]()

## Integration with OIS Instruments

Overnight indexed coupons are the building blocks for `OvernightIndexedSwap` instruments, which exchange fixed payments for overnight floating payments.

### OISRateHelper for Curve Bootstrapping

The `OISRateHelper` class enables yield curve construction using OIS market quotes:

```mermaid
graph TB
    HELPER["OISRateHelper<br/>Market quote wrapper"]
    
    subgraph "Construction"
        MAKEOIS["MakeOIS<br/>Create swap instrument"]
        PRICER["Set coupon pricer<br/>(if custom)"]
    end
    
    subgraph "Bootstrapping"
        TSHANDLE["termStructureHandle_<br/>Curve being built"]
        DISCHANDLE["discountHandle_<br/>External discount curve"]
        SWAP["swap_<br/>Internal OIS instance"]
    end
    
    subgraph "Valuation"
        FAIR["fairRate()<br/>Compute par rate"]
        IMPLIED["impliedQuote()<br/>Return implied rate"]
    end
    
    HELPER --> MAKEOIS --> PRICER
    PRICER --> SWAP
    SWAP --> FAIR
    FAIR --> IMPLIED
    TSHANDLE -.feeds.-> SWAP
    DISCHANDLE -.feeds.-> SWAP
```

**Diagram: OISRateHelper Bootstrapping Flow**

Sources: [ql/termstructures/yield/oisratehelper.cpp:1-240](), [ql/termstructures/yield/oisratehelper.hpp:37-145]()

### Date Initialization and Pillar Choice

The helper computes relevant dates for curve node placement:

```cpp
void OISRateHelper::initializeDates() {
    // Create the OIS swap
    swap_ = MakeOIS(tenor_, overnightIndex_, 0.0, forwardStart_)
        .withSettlementDays(settlementDays_)
        .withTelescopicValueDates(telescopicValueDates_)
        .withAveragingMethod(averagingMethod_)
        .withLookbackDays(lookbackDays_)
        .withLockoutDays(lockoutDays_)
        /* ... other parameters ... */;
    
    earliestDate_ = swap_->startDate();
    maturityDate_ = swap_->maturityDate();
    
    // Compute latest relevant date (accounts for payment lag)
    Date lastPaymentDate = max(swap_->overnightLeg().back()->date(),
                              swap_->fixedLeg().back()->date());
    Date lastFixingDate = /* ... last overnight fixing date ... */;
    Date fixingEndDate = overnightIndex_->maturityDate(
        overnightIndex_->valueDate(lastFixingDate));
    latestRelevantDate_ = max({maturityDate_, lastPaymentDate, fixingEndDate});
}
```

The helper supports three pillar date choices:
- `Pillar::MaturityDate`: Use swap maturity
- `Pillar::LastRelevantDate`: Use latest relevant date (includes payment lag)
- `Pillar::CustomDate`: User-specified pillar date

Sources: [ql/termstructures/yield/oisratehelper.cpp:126-200]()

### Telescopic Value Dates in Bootstrapping

When bootstrapping with `telescopicValueDates = true`, the rate helper creates an optimized OIS that uses truncated value date schedules. The test then validates consistency by repricing with full schedules:

```cpp
// Bootstrap with telescopic dates for speed
auto helper = ext::make_shared<OISRateHelper>(
    settlementDays, tenor, quote, index, Handle<YieldTermStructure>(),
    true,  // telescopicValueDates
    paymentLag, Following, Annual, Calendar(), 0*Days, spread,
    Pillar::LastRelevantDate, Date(), averagingMethod);

// Test consistency: reprice with non-telescopic
auto swap = makeSwap(term, 0.0, 0.0, 
    false,  // telescopicValueDates = false
    Date(), paymentLag, averagingMethod);
Rate calculated = swap->fairRate();
```

Sources: [test-suite/overnightindexedswap.cpp:209-281]()

## Rate Computation Examples

### Past Coupon with Compound Averaging

For a fully-determined historical coupon, the calculation uses only past fixings:

```
Period: Oct 18, 2021 - Nov 18, 2021 (31 calendar days)
Fixings: Daily overnight rates
Method: Compound averaging
Spread: 0 bps

Compound factor = ∏(1 + r_i × Δt_i)
               = (1 + 0.0008 × 1/360) × (1 + 0.0009 × 1/360) × ...

Rate = (compoundFactor - 1) / τ
     = (1.000085128 - 1) / (31/360)
     = 0.000987136104 (9.87 bps)
```

Sources: [test-suite/overnightindexedcoupon.cpp:329-344]()

### Current Coupon with Forward Projection

For a coupon spanning today's date, the calculation combines past fixings with forward rates:

```
Period: Nov 10, 2021 - Dec 10, 2021
Evaluation date: Nov 23, 2021
Past days: 13 (Nov 10-22)
Future days: 17 (Nov 24-Dec 10)

Past compound factor = ∏(1 + pastFixing_i × Δt_i)  [13 days]
Future compound factor = P(Nov 24) / P(Dec 10)      [telescopic]

Total rate = (pastCF × futureCF - 1) / (30/360)
```

Sources: [test-suite/overnightindexedcoupon.cpp:369-394](), [ql/cashflows/overnightindexedcouponpricer.cpp:169-241]()

### Lookback with Observation Shift

For a lookback of 5 business days with observation shift:

```
Accrual period: Jul 1, 2019 - Jul 31, 2019
Lookback: 5 business days
Observation shift: Yes

Fixing for Jul 1 accrual: pulled from Jun 24 fixing (5 bd before Jul 1)
Interest applied from: Jun 24 to Jun 25 (observation shifted)

Expected rate: 0.024603611707 (246.04 bps)
```

The observation shift causes the interest period to align with the fixing period, enabling the telescopic formula even with lookback.

Sources: [test-suite/overnightindexedcoupon.cpp:532-549](), [ql/cashflows/overnightindexedcoupon.cpp:157-168]()

## Summary of Key Classes and Methods

| Class | File | Key Methods |
|-------|------|-------------|
| `OvernightIndexedCoupon` | [ql/cashflows/overnightindexedcoupon.hpp]() | `rate()`, `accruedAmount()`, `indexFixings()`, `effectiveSpread()` |
| `CappedFlooredOvernightIndexedCoupon` | [ql/cashflows/overnightindexedcoupon.hpp]() | `rate()`, `effectiveCap()`, `effectiveFloor()`, `effectiveCapletVolatility()` |
| `OvernightLeg` | [ql/cashflows/overnightindexedcoupon.hpp]() | `operator Leg()`, `with...()` builder methods |
| `CompoundingOvernightIndexedCouponPricer` | [ql/cashflows/overnightindexedcouponpricer.hpp]() | `swapletRate()`, `compute()`, `effectiveSpread()`, `effectiveIndexFixing()` |
| `ArithmeticAveragedOvernightIndexedCouponPricer` | [ql/cashflows/overnightindexedcouponpricer.hpp]() | `swapletRate()`, `convAdj1()`, `convAdj2()` |
| `BlackCompoundingOvernightIndexedCouponPricer` | [ql/cashflows/blackovernightindexedcouponpricer.hpp]() | `capletRate()`, `floorletRate()`, `optionletRateGlobal()`, `optionletRateLocal()` |
| `OISRateHelper` | [ql/termstructures/yield/oisratehelper.hpp]() | `impliedQuote()`, `initializeDates()`, `setTermStructure()` |

Sources: [ql/cashflows/overnightindexedcoupon.hpp:1-272](), [ql/cashflows/overnightindexedcouponpricer.hpp:1-178](), [ql/cashflows/blackovernightindexedcouponpricer.hpp:1-98](), [ql/termstructures/yield/oisratehelper.hpp:1-150]()

---

# Page: Option Pricing Engines

# Option Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page provides a comprehensive overview of the option pricing models implemented in QuantLib, their architecture, and the relationships between these models and their associated pricing engines. It focuses on the mathematical models used for pricing various derivatives and the computational methods used to calculate option values and sensitivities.

For information about specific option instruments and payoffs, see [Fixed Income Instruments](#2.4) and for interest rate models, see [Interest Rate Models](#2.3).

## Overview of Option Models

QuantLib implements numerous option pricing models to handle a wide range of derivative instruments. These models can be broadly categorized into:

1. **Analytic Models** - Closed-form solutions like Black-Scholes and some Heston model formulations
2. **Tree-Based Models** - Binomial and trinomial trees for American options
3. **Finite Difference Models** - Numerical solutions for PDEs
4. **Monte Carlo Models** - Simulation-based pricing
5. **Specialized Models** - Jump diffusion, CEV, SABR, and other volatility models

Each model is typically paired with one or more pricing engines that implement the computational methods for calculating option prices and Greeks.

Sources: [test-suite/europeanoption.cpp:30-38](). [test-suite/hestonmodel.cpp:46-48](). [ql/pricingengines/vanilla/all.hpp:1-16]().

## Model and Engine Architecture

The relationship between models, pricing engines, and option instruments follows a clear pattern in QuantLib:

```mermaid
flowchart TD
    subgraph "Option Instruments"
        VanOpt["VanillaOption"]
        AmOpt["AmericanOption"]
        EuOpt["EuropeanOption"]
        AsOpt["AsianOption"]
        BarOpt["BarrierOption"]
    end
    
    subgraph "Models"
        BSM["BlackScholesMertonProcess"]
        HM["HestonModel"]
        JD["JumpDiffusionProcess"]
        BatesM["BatesModel"]
    end
    
    subgraph "Pricing Engines"
        AnEng["AnalyticEngines"]
        BinEng["BinomialEngines"]
        MCEng["MonteCarloEngines"]
        FDEng["FiniteDiffEngines"]
    end
    
    VanOpt --> setPricingEngine
    AmOpt --> setPricingEngine
    EuOpt --> setPricingEngine
    AsOpt --> setPricingEngine
    BarOpt --> setPricingEngine
    
    setPricingEngine --> AnEng
    setPricingEngine --> BinEng
    setPricingEngine --> MCEng
    setPricingEngine --> FDEng
    
    BSM --> AnEng
    HM --> AnEng
    JD --> AnEng
    BatesM --> AnEng
    
    BSM --> BinEng
    BSM --> MCEng
    BSM --> FDEng
    
    HM --> FDEng
    HM --> MCEng
```

The architecture follows these principles:
- Option instruments accept pricing engines that determine how they're valued
- Pricing engines are constructed with a model (process) that defines the underlying dynamics
- Multiple engines can use the same model for different numerical methods
- Multiple instruments can be priced with the same engine type

Sources: [test-suite/hestonmodel.cpp:159-184](). [test-suite/europeanoption.cpp:102-189](). [test-suite/americanoption.cpp:156-178]().

## Black-Scholes-Merton Model

The Black-Scholes-Merton model is the foundational option pricing model in QuantLib.

### Black-Scholes Process

```mermaid
classDiagram
    class BlackScholesMertonProcess {
        +Handle~Quote~ underlying
        +Handle~YieldTermStructure~ dividendYield
        +Handle~YieldTermStructure~ riskFreeRate
        +Handle~BlackVolTermStructure~ volatility
        +Real drift(Time t, Real x)
        +Real diffusion(Time t, Real x)
    }
    class StochasticProcess
    BlackScholesMertonProcess --|> StochasticProcess
```

### Black-Scholes Pricing Engines

QuantLib provides multiple engines for Black-Scholes pricing:

| Engine Type | Engine Class | Description |
|-------------|--------------|-------------|
| Analytic | `AnalyticEuropeanEngine` | Closed-form for European options |
| Finite Difference | `FdBlackScholesVanillaEngine` | Numerical PDE solution |
| Binomial | `BinomialVanillaEngine<T>` | Lattice method with various branching types |
| Monte Carlo | `MCEuropeanEngine<RNG>` | Simulation-based method |

Example usage from tests:

```cpp
// Create BS process
ext::shared_ptr<BlackScholesMertonProcess> process(
    new BlackScholesMertonProcess(Handle<Quote>(spot),
                                  Handle<YieldTermStructure>(qTS),
                                  Handle<YieldTermStructure>(rTS),
                                  Handle<BlackVolTermStructure>(volTS)));

// Create engine using the process
ext::shared_ptr<PricingEngine> engine(new AnalyticEuropeanEngine(process));

// Attach engine to option for pricing
option.setPricingEngine(engine);
```

Sources: [test-suite/europeanoption.cpp:360-366](). [test-suite/europeanoption.cpp:102-118](). [test-suite/americanoption.cpp:161-172]().

## Heston Model

The Heston model extends Black-Scholes by modeling stochastic volatility, allowing for more realistic volatility smiles and skews.

### Heston Process and Model

```mermaid
classDiagram
    class HestonProcess {
        +Handle~YieldTermStructure~ riskFreeRate
        +Handle~YieldTermStructure~ dividendYield
        +Handle~Quote~ s0
        +Real v0
        +Real kappa
        +Real theta
        +Real sigma
        +Real rho
    }
    class HestonModel {
        +Real v0()
        +Real kappa()
        +Real theta()
        +Real sigma()
        +Real rho()
        +ext::shared_ptr~HestonProcess~ process()
    }
    HestonModel --> HestonProcess: contains
    class CalibratedModel
    HestonModel --|> CalibratedModel
```

### Heston Pricing Engines

QuantLib provides several specialized engines for the Heston model:

| Engine | Description |
|--------|-------------|
| `AnalyticHestonEngine` | Fourier transform-based analytic solution |
| `COSHestonEngine` | Fourier-cosine (COS) method |
| `FdHestonVanillaEngine` | Finite difference method |
| `MCEuropeanHestonEngine` | Monte Carlo simulation |
| `ExponentialFittingHestonEngine` | Exponential fitting approximation |

The `AnalyticHestonEngine` supports multiple integration methods and complex logarithm formulations for optimizing performance and accuracy:

```mermaid
classDiagram
    class AnalyticHestonEngine {
        +enum ComplexLogFormula
        +class Integration
        +class OptimalAlpha
        +std::complex~Real~ chF(std::complex~Real~ z, Time t)
        +void calculate()
    }
    
    class ComplexLogFormula {
        <<enumeration>>
        Gatheral
        BranchCorrection
        AndersenPiterbarg
        AndersenPiterbargOptCV
        AsymptoticChF
        AngledContour
        AngledContourNoCV
        OptimalCV
    }
    
    AnalyticHestonEngine --> ComplexLogFormula
```

Sources: [ql/pricingengines/vanilla/analytichestonengine.hpp:91-117](). [test-suite/hestonmodel.cpp:159-180](). [test-suite/hestonmodel.cpp:459-470]().

## Option Model Extensions

### Bates Model

The Bates model extends Heston by adding jumps to the underlying process, combining stochastic volatility with jump diffusion:

```mermaid
flowchart TD
    HM["HestonModel"]
    BM["BatesModel"]
    BE["BatesEngine"]
    JDP["JumpDiffusionProcess"]
    
    BM -.-> HM["Inherits from"]
    BM --> BE
    JDP --> BM["Add jumps"]
    
    subgraph "Parameters"
        lambda["Jump intensity (lambda)"]
        nu["Mean jump (nu)"]
        delta["Jump volatility (delta)"]
    end
    
    lambda --> BM
    nu --> BM
    delta --> BM
```

Sources: [test-suite/batesmodel.cpp:83-117](). [test-suite/batesmodel.cpp:189-215]().

### Jump Diffusion

For pure jump diffusion models (Merton 1976), QuantLib provides:

```mermaid
classDiagram
    class Merton76Process {
        +Handle~Quote~ underlying
        +Handle~YieldTermStructure~ dividendYield
        +Handle~YieldTermStructure~ riskFreeRate
        +Handle~BlackVolTermStructure~ volatility
        +Real jumpIntensity
        +Real meanLogJump
        +Real jumpVolatility
    }
    class BlackScholesMertonProcess
    Merton76Process --|> BlackScholesMertonProcess
    
    class JumpDiffusionEngine {
        +calculate()
    }
    JumpDiffusionEngine --> Merton76Process
```

Sources: [test-suite/jumpdiffusion.cpp:41-46](). [test-suite/jumpdiffusion.cpp:99-112]().

## Numerical Methods

QuantLib implements various numerical methods for option pricing:

### Finite Difference Methods

```mermaid
flowchart TD
    FD["Finite Difference Methods"]
    BS["Black-Scholes FD"]
    Heston["Heston FD"]
    Bates["Bates FD"]
    
    FD --> BS["FdBlackScholesVanillaEngine"]
    FD --> Heston["FdHestonVanillaEngine"]
    FD --> Bates["FdBatesVanillaEngine"]
    
    BS --> Vanilla["Vanilla options"]
    BS --> Barrier["Barrier options"]
    BS --> American["American options"]
    
    Heston --> HVanilla["Vanilla options"]
    Heston --> HBarrier["Barrier options"]
    Heston --> HAmerican["American options"]
```

Sources: [test-suite/hestonmodel.cpp:667-686](). [test-suite/barrieroption.cpp:615-641]().

### Binomial and Trinomial Trees

For American and other early-exercise options, tree methods are implemented:

| Tree Type | Implementation Class |
|-----------|----------------------|
| Cox-Ross-Rubinstein | `BinomialVanillaEngine<CoxRossRubinstein>` |
| Jarrow-Rudd | `BinomialVanillaEngine<JarrowRudd>` |
| Joshi | `BinomialVanillaEngine<Joshi4>` |
| Tian | `BinomialVanillaEngine<Tian>` |
| Leisen-Reimer | `BinomialVanillaEngine<LeisenReimer>` |
| Trigeorgis | `BinomialVanillaEngine<Trigeorgis>` |

Sources: [test-suite/europeanoption.cpp:124-156](). [test-suite/americanoption.cpp:156-182]().

### Monte Carlo Methods

Monte Carlo engines are available for various models:

```mermaid
flowchart TD
    MC["Monte Carlo Engines"]
    MCBS["MC Black-Scholes"]
    MCH["MC Heston"]
    
    MC --> MCBS["MCEuropeanEngine"]
    MC --> MCH["MCEuropeanHestonEngine"]
    
    subgraph "Random Number Generators"
        PRN["PseudoRandom"]
        LDS["LowDiscrepancy"]
    end
    
    PRN --> MCBS
    LDS --> MCBS
    PRN --> MCH
    LDS --> MCH
```

Sources: [test-suite/hestonmodel.cpp:550-569](). [test-suite/europeanoption.cpp:168-176]().

## Integration Methods for Fourier-Based Approaches

Fourier transform-based pricing engines like `AnalyticHestonEngine` use various integration methods:

| Integration Method | Description |
|-------------------|-------------|
| `GaussLobattoIntegral` | Adaptive integration with error control |
| `GaussKronrodAdaptive` | Adaptive Gauss-Kronrod quadrature |
| `GaussLegendreIntegration` | Fixed-point Gauss-Legendre quadrature |
| `SimpsonIntegral` | Simpson's rule integration |
| `TrapezoidIntegral` | Trapezoid rule integration |
| `ExpSinhIntegral` | Exponential-Sinh transformation for semi-infinite domains |
| `TanhSinhIntegral` | Tanh-Sinh transformation for difficult integrands |

These methods solve the characteristic function integrals in Fourier-based pricing models, with different methods suitable for different types of integrands.

Sources: [ql/pricingengines/vanilla/analytichestonengine.cpp:130-194](). [test-suite/integrals.cpp:168-244]().

## Option Greeks Calculation

Option models in QuantLib calculate various price sensitivities (Greeks):

| Greek | Description | Implemented By |
|-------|-------------|----------------|
| Delta | Sensitivity to underlying price | First-order price differentiation |
| Gamma | Second derivative of price to underlying | Second-order price differentiation |
| Vega | Sensitivity to volatility | Volatility differentiation |
| Theta | Sensitivity to time decay | Time differentiation |
| Rho | Sensitivity to interest rate | Rate differentiation |
| DividendRho | Sensitivity to dividend yield | Dividend rate differentiation |

Sources: [test-suite/europeanoption.cpp:393-676](). [test-suite/hestonmodel.cpp:232-365]().

## American Option Pricing Methods

QuantLib provides several methods for American option pricing, ranging from fast approximations to highly accurate numerical methods:

```mermaid
flowchart TD
    AmOpt["American Options"]
    
    subgraph "Approximation Methods"
        BAW["BaroneAdesiWhaleyApproximationEngine"]
        BSL["BjerksundStenslandApproximationEngine"] 
        JQ["JuQuadraticApproximationEngine"]
    end
    
    subgraph "Exact Numerical Methods"
        BT["BinomialVanillaEngine"]
        FD["FdBlackScholesVanillaEngine"]
        QdFp["QdFpAmericanEngine"]
        QdPlus["QdPlusAmericanEngine"]
    end
    
    AmOpt --> BAW
    AmOpt --> BSL
    AmOpt --> JQ
    AmOpt --> BT
    AmOpt --> FD
    AmOpt --> QdFp
    AmOpt --> QdPlus
```

### Advanced Quadrature-Based American Option Engines

The `QdFpAmericanEngine` and `QdPlusAmericanEngine` represent modern, high-precision approaches:

| Engine | Method | Key Features |
|--------|--------|--------------|
| `QdFpAmericanEngine` | Quadrature with fixed-point iteration | High accuracy, handles dividends |
| `QdPlusAmericanEngine` | Enhanced quadrature method | Improved convergence properties |

These engines use sophisticated numerical integration schemes:

```mermaid
classDiagram
    class QdFpAmericanEngine {
        +QdFpLegendreScheme scheme
        +calculate()
        +exerciseBoundary()
    }
    
    class QdFpLegendreScheme {
        +Size m_: fixedPointSteps
        +Size n_: interpolationNodes
        +ext::shared_ptr~Integrator~ fpIntegrator_
        +ext::shared_ptr~Integrator~ exerciseBoundaryIntegrator_
    }
    
    QdFpAmericanEngine --> QdFpLegendreScheme
```

Sources: [test-suite/americanoption.cpp:171-183](). [test-suite/americanoption.cpp:239-244](). [ql/pricingengines/vanilla/qdfpamericanengine.cpp:37-65](). [ql/pricingengines/vanilla/qdplusamericanengine.cpp:1-10]().

## Basket Options

QuantLib provides several sophisticated engines for pricing basket options, which are options on a portfolio of underlying assets.

### Basket Option Engine Architecture

```mermaid
flowchart TD
    BasketOpt["BasketOption"]
    
    subgraph "Payoff Types"
        MaxPayoff["MaxBasketPayoff"]
        MinPayoff["MinBasketPayoff"]
        SpreadPayoff["SpreadBasketPayoff"]
    end
    
    subgraph "Pricing Engines"
        Choi["ChoiBasketEngine"]
        Single["SingleFactorBsmBasketEngine"]
        DengLiZhou["DengLiZhouBasketEngine"]
        Kirk["KirkEngine"]
        Stulz["StulzEngine"]
        FdNdim["FdNdimBlackScholesVanillaEngine"]
        OperSplit["OperatorSplittingSpreadEngine"]
    end
    
    BasketOpt --> MaxPayoff
    BasketOpt --> MinPayoff
    BasketOpt --> SpreadPayoff
    
    BasketOpt --> Choi
    BasketOpt --> Single
    BasketOpt --> DengLiZhou
    BasketOpt --> Kirk
    BasketOpt --> Stulz
    BasketOpt --> FdNdim
    BasketOpt --> OperSplit
```

### Key Basket Option Engines

| Engine | Description | Use Case |
|--------|-------------|----------|
| `ChoiBasketEngine` | Multi-factor model with Gaussian quadrature | High-dimensional baskets with correlation |
| `SingleFactorBsmBasketEngine` | Single-factor approximation | Fast pricing for large baskets |
| `DengLiZhouBasketEngine` | Approximation method | Efficient for certain basket types |
| `KirkEngine` | Spread option approximation | Two-asset spread options |
| `StulzEngine` | Analytic solution for max/min options | Two-asset max/min options |
| `OperatorSplittingSpreadEngine` | PDE-based method | Complex spread options |

Example basket option setup:
```cpp
// From test-suite/basketoption.cpp
std::vector<ext::shared_ptr<StochasticProcess1D> > procs = { p1, p2 };
Matrix correlationMatrix(2, 2, rho);
ext::shared_ptr<StochasticProcessArray> process(
    new StochasticProcessArray(procs, correlationMatrix));

ext::shared_ptr<PricingEngine> engine(
    new ChoiBasketEngine(processes, correlationMatrix, lambda));
```

Sources: [test-suite/basketoption.cpp:25-38](). [ql/pricingengines/basket/choibasketengine.cpp:40-47](). [ql/pricingengines/basket/singlefactorbsmbasketengine.hpp:1-15]().

## Asian Options

Asian options depend on the average price of the underlying over a period:

### Asian Option Types and Engines

```mermaid
flowchart TD
    AsianOpt["AsianOption"]
    
    subgraph "Average Types"
        Geom["Geometric Average"]
        Arith["Arithmetic Average"]
    end
    
    subgraph "Engines"
        AnalyticGeom["AnalyticContinuousGeometricAveragePriceAsianEngine"]
        AnalyticDiscr["AnalyticDiscreteGeometricAveragePriceAsianEngine"]
        TurnWake["TurnbullWakemanAsianEngine"]
        MCArith["MCADiscreteArithmeticAPEngine"]
        FDAsian["FdBlackScholesAsianEngine"]
    end
    
    AsianOpt --> Geom
    AsianOpt --> Arith
    
    Geom --> AnalyticGeom
    Geom --> AnalyticDiscr
    Arith --> TurnWake
    Arith --> MCArith
    AsianOpt --> FDAsian
```

Sources: [test-suite/asianoptions.cpp:32-44](). [test-suite/asianoptions.cpp:176-192]().

## Barrier Options

Barrier options have payoffs that depend on whether the underlying crosses specified levels:

| Barrier Type | Engine | Description |
|-------------|---------|-------------|
| European | `AnalyticBarrierEngine` | Closed-form solutions |
| American | `BinomialBarrierEngine` | Tree-based methods |
| General | `FdBlackScholesBarrierEngine` | Finite difference |
| Heston | `FdHestonBarrierEngine` | Stochastic volatility barriers |

Sources: [test-suite/barrieroption.cpp:34-38](). [test-suite/barrieroption.cpp:613-616]().

## Other Exotic Options

| Option Type | Key Engines | Description |
|-------------|-------------|-------------|
| Digital | `AnalyticDigitalAmericanEngine`, `MCDigitalEngine` | Cash-or-nothing, asset-or-nothing |
| Quanto | `QuantoEngine`, `QuantoBarrierEngine` | Cross-currency options |
| Forward Start | `ForwardEngine`, `MCForwardEuropeanEngine` | Options that start at future date |

Sources: [test-suite/digitaloption.cpp:28-30](). [test-suite/quantooption.cpp:31-34](). [test-suite/forwardoption.cpp:26-29]().

## Calibration of Models

Models like Heston can be calibrated to market data using optimization methods:

```mermaid
flowchart TD
    HM["HestonModel"]
    CM["CalibratedModel"]
    Helpers["HestonModelHelper"]
    Opt["Optimization Methods"]
    
    HM --> CM["inherits"]
    CM --> calibrate["calibrate()"]
    Helpers --> calibrate
    Opt --> calibrate
    
    subgraph "Optimization Methods"
        LM["LevenbergMarquardt"]
        DE["DifferentialEvolution"]
    end
    
    LM --> Opt
    DE --> Opt
```

Sources: [test-suite/hestonmodel.cpp:283-309](). [test-suite/hestonmodel.cpp:343-369]().

## Integration with Term Structures

Option models integrate with QuantLib's term structure framework:

```mermaid
flowchart TD
    subgraph "Term Structures"
        YTS["YieldTermStructure"]
        VTS["BlackVolTermStructure"]
    end
    
    subgraph "Models"
        BSM["BlackScholesMertonProcess"]
        HM["HestonModel"]
    end
    
    YTS --> BSM
    VTS --> BSM
    YTS --> HM
```

Sources: [test-suite/europeanoption.cpp:342-347](). [test-suite/hestonmodel.cpp:99-104]().

## Performance and Precision Considerations

Different option models and numerical methods involve tradeoffs between speed, accuracy, and applicability:

| Model | Method | Pros | Cons |
|-------|--------|------|------|
| Black-Scholes | Analytic | Fast, exact | Limited to European options |
| Black-Scholes | Binomial | Handles American options | Less precise for short expirations |
| Black-Scholes | Finite Difference | Flexible for various payoffs | Computationally intensive |
| Heston | Analytic (Fourier) | Handles volatility smiles | Integration challenges |
| Heston | Finite Difference | Handles many option types | Slow for high precision |
| Heston | Monte Carlo | Flexible for path dependence | Slow convergence |

Sources: [test-suite/hestonmodel.cpp:433-438](). [test-suite/hestonmodel.cpp:897-937]().

---

# Page: CMS and Swaption Volatility

# CMS and Swaption Volatility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test-suite/cms.cpp](test-suite/cms.cpp)
- [test-suite/swaptionvolatilitycube.cpp](test-suite/swaptionvolatilitycube.cpp)

</details>



## Purpose and Scope

This page documents the Constant Maturity Swap (CMS) instruments and swaption volatility structures in QuantLib. It covers CMS coupon pricing using the conundrum pricing framework (Hagan's formula and Linear TSR model), swaption volatility term structures including ATM matrices and volatility cubes with SABR and linear interpolation. For general term structure construction, see [Term Structures and Yield Curves](#2.1). For market model calibration, see [Market Models and Calibration](#2.5).

---

## CMS Instruments Overview

CMS instruments reference a swap rate of constant maturity (e.g., 10-year swap rate) that resets periodically. Unlike standard swaps where the floating rate references a short-term index like LIBOR, CMS coupons depend on the entire yield curve through the referenced swap rate.

### Key Components

The CMS framework consists of:

| Component | Description | Key Classes |
|-----------|-------------|-------------|
| **CMS Coupon** | Single cash flow referencing a swap rate | `CappedFlooredCmsCoupon` |
| **CMS Swap** | Multi-period instrument with CMS leg vs floating leg | `Swap` with CMS coupons |
| **CMS Pricer** | Pricing algorithm for the convexity adjustment | `CmsCouponPricer` implementations |
| **Volatility Structure** | Swaption volatilities for pricing | `SwaptionVolatilityStructure` |

**Sources:** [test-suite/cms.cpp:1-465]()

---

## CMS Coupon Pricing Architecture

```mermaid
graph TB
    subgraph "CMS Instrument Layer"
        CappedFlooredCmsCoupon["CappedFlooredCmsCoupon<br/>paymentDate, nominal<br/>swapIndex, gearing, spread<br/>cap, floor"]
        MakeCms["MakeCms<br/>Builder pattern<br/>Period, SwapIndex, IborIndex"]
        CmsLeg["CMS Leg<br/>vector of coupons"]
    end
    
    subgraph "Pricing Engine Layer"
        CmsCouponPricer["CmsCouponPricer<br/>abstract base class"]
        NumericHaganPricer["NumericHaganPricer<br/>numerical integration"]
        AnalyticHaganPricer["AnalyticHaganPricer<br/>closed-form approximation"]
        LinearTsrPricer["LinearTsrPricer<br/>linear TSR model"]
    end
    
    subgraph "Yield Curve Models"
        GFunctionFactory["GFunctionFactory<br/>YieldCurveModel enum"]
        Standard["Standard"]
        ExactYield["ExactYield"]
        ParallelShifts["ParallelShifts"]
        NonParallelShifts["NonParallelShifts"]
    end
    
    subgraph "Volatility Input"
        SwaptionVolatilityStructure["SwaptionVolatilityStructure<br/>Handle"]
        SwaptionVolatilityMatrix["SwaptionVolatilityMatrix<br/>ATM vols"]
        SwaptionVolatilityCube["SwaptionVolatilityCube<br/>smile vols"]
    end
    
    MakeCms --> CmsLeg
    CmsLeg --> CappedFlooredCmsCoupon
    
    CappedFlooredCmsCoupon --> CmsCouponPricer
    CmsCouponPricer --> NumericHaganPricer
    CmsCouponPricer --> AnalyticHaganPricer
    CmsCouponPricer --> LinearTsrPricer
    
    NumericHaganPricer --> GFunctionFactory
    AnalyticHaganPricer --> GFunctionFactory
    LinearTsrPricer --> GFunctionFactory
    
    GFunctionFactory --> Standard
    GFunctionFactory --> ExactYield
    GFunctionFactory --> ParallelShifts
    GFunctionFactory --> NonParallelShifts
    
    NumericHaganPricer --> SwaptionVolatilityStructure
    AnalyticHaganPricer --> SwaptionVolatilityStructure
    LinearTsrPricer --> SwaptionVolatilityStructure
    
    SwaptionVolatilityStructure --> SwaptionVolatilityMatrix
    SwaptionVolatilityStructure --> SwaptionVolatilityCube
```

**CMS Coupon Pricing Architecture Diagram** - Shows the relationship between CMS instruments, pricing engines, yield curve models, and volatility structures.

**Sources:** [test-suite/cms.cpp:50-244](), [test-suite/cms.cpp:273-309]()

---

## CMS Coupon Implementation

### CappedFlooredCmsCoupon

The `CappedFlooredCmsCoupon` class represents a CMS coupon with optional cap and floor strikes. The payoff at fixing time is:

```
payoff = gearing × min(max(swapRate, floor), cap) + spread
```

Key parameters (from test setup):

```cpp
CappedFlooredCmsCoupon(
    paymentDate,        // Date: when the coupon is paid
    nominal,            // Real: notional amount
    startDate,          // Date: accrual start
    endDate,            // Date: accrual end
    fixingDays,         // Natural: swap index fixing days
    swapIndex,          // SwapIndex: e.g., 10Y EUR swap
    gearing,            // Real: multiplier (typically 1.0)
    spread,             // Spread: additive adjustment
    cap,                // Rate: cap strike (or Null<Real>())
    floor,              // Rate: floor strike (or Null<Real>())
    refPeriodStart,     // Date: reference period start
    refPeriodEnd,       // Date: reference period end
    dayCounter          // DayCounter: accrual calculation
)
```

**Sources:** [test-suite/cms.cpp:273-279](), [test-suite/cms.cpp:402-417]()

### MakeCms Builder

The `MakeCms` builder simplifies CMS swap construction:

```cpp
// From test code:
cms[i] = MakeCms(
    Period(swapLengths[i], Years),  // Total swap length
    swapIndex,                       // CMS reference index (e.g., 10Y swap)
    iborIndex,                       // Floating leg index
    spread,                          // Spread on floating leg
    10*Days                          // Forward start
);
```

**Sources:** [test-suite/cms.cpp:336-339]()

---

## CMS Pricing Models

QuantLib implements three main pricing approaches for CMS coupons, each addressing the "convexity adjustment" needed because the CMS rate is not a martingale under the standard pricing measure.

### Hagan's Conundrum Pricing

Patrick Hagan developed analytical approximations for CMS pricing based on replication using swaption portfolios.

#### NumericHaganPricer

Uses numerical integration to compute the replication portfolio:

```cpp
ext::shared_ptr<CmsCouponPricer> pricer(
    new NumericHaganPricer(
        atmVol,              // Handle<SwaptionVolatilityStructure>
        yieldCurveModel,     // GFunctionFactory::YieldCurveModel
        zeroMeanReversion    // Handle<Quote>: mean reversion
    )
);
```

**Yield Curve Models** (from `GFunctionFactory::YieldCurveModel`):
- `Standard`: Standard model
- `ExactYield`: Exact yield curve dynamics
- `ParallelShifts`: Parallel shift assumption
- `NonParallelShifts`: Non-parallel shift assumption

**Sources:** [test-suite/cms.cpp:232-234](), [test-suite/cms.cpp:220-224]()

#### AnalyticHaganPricer

Uses closed-form approximations, faster but slightly less accurate:

```cpp
ext::shared_ptr<CmsCouponPricer> pricer(
    new AnalyticHaganPricer(
        atmVol,              // Handle<SwaptionVolatilityStructure>
        yieldCurveModel,     // GFunctionFactory::YieldCurveModel
        zeroMeanReversion    // Handle<Quote>: mean reversion
    )
);
```

Test results show numerical vs. analytical agreement within 2.0e-4 tolerance for flat volatility structures.

**Sources:** [test-suite/cms.cpp:239-241](), [test-suite/cms.cpp:280-309]()

### Linear TSR Model

The Terminal Swap Rate (TSR) model provides an alternative approach:

```cpp
ext::shared_ptr<CmsCouponPricer> pricer(
    new LinearTsrPricer(
        atmVol,              // Handle<SwaptionVolatilityStructure>
        zeroMeanReversion    // Handle<Quote>: mean reversion
    )
);
```

The Linear TSR model achieves even better put-call parity accuracy (tolerance 1.0e-7) compared to Hagan pricers (tolerance 2.0e-5).

**Sources:** [test-suite/cms.cpp:236-237](), [test-suite/cms.cpp:437-439]()

---

## Swaption Volatility Structures

Swaption volatilities are required inputs for CMS pricing. QuantLib provides a hierarchy of volatility structures with increasing complexity.

```mermaid
graph TB
    subgraph "Volatility Structure Hierarchy"
        Base["SwaptionVolatilityStructure<br/>abstract base class<br/>volatility(optionTenor, swapTenor, strike)"]
        
        Matrix["SwaptionVolatilityMatrix<br/>2D ATM volatility grid<br/>optionTenors × swapTenors"]
        
        Cube["SwaptionVolatilityCube<br/>3D volatility surface<br/>optionTenors × swapTenors × strikeSpreads"]
        
        Interpolated["InterpolatedSwaptionVolatilityCube<br/>Linear interpolation<br/>exact ATM and spread reproduction"]
        
        Sabr["SabrSwaptionVolatilityCube<br/>SABR model calibration<br/>alpha, beta, rho, nu parameters"]
        
        Spreaded["SpreadedSwaptionVolatility<br/>Additive spread overlay<br/>base + constant spread"]
    end
    
    Base --> Matrix
    Base --> Cube
    Cube --> Interpolated
    Cube --> Sabr
    Base --> Spreaded
    
    subgraph "Input Data"
        ATMVols["ATM Volatility Matrix<br/>Handle<Quote> grid"]
        VolSpreads["Volatility Spreads<br/>smile spreads per pillar"]
        SABR["SABR Parameter Guesses<br/>alpha, beta, rho, nu"]
    end
    
    ATMVols --> Matrix
    ATMVols --> Interpolated
    ATMVols --> Sabr
    VolSpreads --> Interpolated
    VolSpreads --> Sabr
    SABR --> Sabr
```

**Swaption Volatility Structure Hierarchy** - Shows the inheritance and data flow for volatility structures.

**Sources:** [test-suite/cms.cpp:89-96](), [test-suite/swaptionvolatilitycube.cpp:40-146]()

---

## SwaptionVolatilityMatrix

The simplest volatility structure stores ATM (at-the-money) volatilities in a 2D grid.

### Construction

```cpp
atmVol = Handle<SwaptionVolatilityStructure>(
    ext::shared_ptr<SwaptionVolatilityStructure>(
        new SwaptionVolatilityMatrix(
            calendar,           // Calendar: business day conventions
            Following,          // BusinessDayConvention
            atmOptionTenors,    // vector<Period>: [1M, 6M, 1Y, 5Y, 10Y, 30Y]
            atmSwapTenors,      // vector<Period>: [1Y, 5Y, 10Y, 30Y]
            m,                  // Matrix: volatility values
            Actual365Fixed()    // DayCounter
        )
    )
);
```

### Example Data

From test setup, ATM volatility matrix (6 option tenors × 4 swap tenors):

| Option Tenor | 1Y Swap | 5Y Swap | 10Y Swap | 30Y Swap |
|--------------|---------|---------|----------|----------|
| 1M           | 0.1300  | 0.1560  | 0.1390   | 0.1220   |
| 6M           | 0.1440  | 0.1580  | 0.1460   | 0.1260   |
| 1Y           | 0.1600  | 0.1590  | 0.1470   | 0.1290   |
| 5Y           | 0.1640  | 0.1470  | 0.1370   | 0.1220   |
| 10Y          | 0.1400  | 0.1300  | 0.1250   | 0.1100   |
| 30Y          | 0.1130  | 0.1090  | 0.1070   | 0.0930   |

**Sources:** [test-suite/cms.cpp:76-96]()

---

## Swaption Volatility Cubes

Volatility cubes extend the ATM matrix with smile information across different strike spreads.

### Cube Structure

The cube is defined by three dimensions:

1. **Option Tenors**: Time to swaption expiry (e.g., 1Y, 10Y, 30Y)
2. **Swap Tenors**: Length of underlying swap (e.g., 2Y, 10Y, 30Y)
3. **Strike Spreads**: Offset from ATM strike (e.g., -20bp, -5bp, 0bp, +5bp, +20bp)

### Volatility Spreads Data

Example from test setup (9 pillars = 3 option × 3 swap tenors, 5 strike spreads):

```cpp
std::vector<Period> optionTenors = {1*Years, 10*Years, 30*Years};
std::vector<Period> swapTenors = {2*Years, 10*Years, 30*Years};
std::vector<Spread> strikeSpreads = {-0.020, -0.005, 0.000, 0.005, 0.020};
```

| Pillar | -20bp | -5bp | ATM (0bp) | +5bp | +20bp |
|--------|-------|------|-----------|------|-------|
| 1Y×2Y  | 0.0599| 0.0049| 0.0000   |-0.0001| 0.0127|
| 1Y×10Y | 0.0729| 0.0086| 0.0000   |-0.0024| 0.0098|
| 1Y×30Y | 0.0738| 0.0102| 0.0000   |-0.0039| 0.0065|
| ...    | ...   | ...  | ...       | ...   | ...   |

**Sources:** [test-suite/cms.cpp:99-167]()

---

## InterpolatedSwaptionVolatilityCube

Uses linear interpolation to construct the full volatility surface from market data pillars.

### Construction

```cpp
SabrVolCube2 = Handle<SwaptionVolatilityStructure>(
    ext::make_shared<InterpolatedSwaptionVolatilityCube>(
        atmVol,                  // Handle<SwaptionVolatilityStructure>
        optionTenors,            // vector<Period>
        swapTenors,              // vector<Period>
        strikeSpreads,           // vector<Spread>
        volSpreads,              // vector<vector<Handle<Quote>>>
        swapIndexBase,           // shared_ptr<SwapIndex>
        shortSwapIndexBase,      // shared_ptr<SwapIndex>
        vegaWeightedSmileFit     // bool: vega-weighted fitting
    )
);
```

### Key Properties

- **ATM Reproduction**: Machine precision (1.0e-16 tolerance) for ATM volatilities
- **Smile Reproduction**: Machine precision (1.0e-16 tolerance) for pillar spreads
- **Interpolation**: Linear between pillars
- **Extrapolation**: Must be explicitly enabled via `enableExtrapolation()`

**Sources:** [test-suite/cms.cpp:177-186](), [test-suite/swaptionvolatilitycube.cpp:181-192](), [test-suite/swaptionvolatilitycube.cpp:201-212]()

---

## SabrSwaptionVolatilityCube

Uses the SABR (Stochastic Alpha Beta Rho) model to fit volatility smiles at each pillar and interpolate SABR parameters across the cube.

### SABR Model

The SABR model describes stochastic volatility dynamics:

```
dF_t = σ_t F_t^β dW_1(t)
dσ_t = α σ_t dW_2(t)
dW_1(t) dW_2(t) = ρ dt
```

Four parameters per smile section:
- **α (alpha)**: Initial volatility of volatility
- **β (beta)**: CEV exponent (often fixed at 0.5)
- **ρ (rho)**: Correlation between forward and volatility
- **ν (nu)**: Volatility of volatility

### Construction

```cpp
SabrVolCube1 = Handle<SwaptionVolatilityStructure>(
    ext::make_shared<SabrSwaptionVolatilityCube>(
        atmVol,                  // Handle<SwaptionVolatilityStructure>
        optionTenors,            // vector<Period>
        swapTenors,              // vector<Period>
        strikeSpreads,           // vector<Spread>
        volSpreads,              // vector<vector<Handle<Quote>>>
        swapIndexBase,           // shared_ptr<SwapIndex>
        shortSwapIndexBase,      // shared_ptr<SwapIndex>
        vegaWeightedSmileFit,    // bool: vega-weighted fitting
        guess,                   // vector<vector<Handle<Quote>>>: SABR guesses
        isParameterFixed,        // vector<bool>: fix parameters
        isAtmCalibrated          // bool: calibrate to ATM
    )
);
```

### Parameter Guesses

Example initial guesses for each pillar:

```cpp
guess[i][0] = Handle<Quote>(new SimpleQuote(0.2));  // alpha
guess[i][1] = Handle<Quote>(new SimpleQuote(0.5));  // beta (often fixed)
guess[i][2] = Handle<Quote>(new SimpleQuote(0.4));  // rho
guess[i][3] = Handle<Quote>(new SimpleQuote(0.0));  // nu
```

### Calibration Accuracy

Test tolerances:
- **ATM volatilities**: 3.0e-4 tolerance
- **Smile spreads**: 12.0e-4 tolerance

The SABR cube trades exact reproduction for smooth, arbitrage-free smiles.

**Sources:** [test-suite/cms.cpp:188-218](), [test-suite/swaptionvolatilitycube.cpp:222-253]()

---

## SABR Parameter Interpolation

```mermaid
graph LR
    subgraph "Smile Section Pillars"
        Pillar1["Smile Section<br/>10Y option × 2Y swap<br/>α₁, β₁, ρ₁, ν₁, F₁"]
        Pillar2["Smile Section<br/>10Y option × 4Y swap<br/>α₂, β₂, ρ₂, ν₂, F₂"]
    end
    
    subgraph "Interpolation"
        Interp["Linear Interpolation<br/>per parameter"]
    end
    
    subgraph "Result"
        Pillar3["Smile Section<br/>10Y option × 3Y swap<br/>α₃=(α₁+α₂)/2<br/>β₃=(β₁+β₂)/2<br/>ρ₃=(ρ₁+ρ₂)/2<br/>ν₃=(ν₁+ν₂)/2<br/>F₃=(F₁+F₂)/2"]
    end
    
    Pillar1 --> Interp
    Pillar2 --> Interp
    Interp --> Pillar3
```

**SABR Parameter Interpolation** - Shows how SABR parameters are linearly interpolated between calibrated pillars.

### Implementation Details

For a point between two calibrated smiles, each SABR parameter is interpolated linearly:

```cpp
// Extract SABR parameters from smile sections
Real alpha1 = ext::dynamic_pointer_cast<SabrSmileSection>(smileSection1)->alpha();
Real alpha2 = ext::dynamic_pointer_cast<SabrSmileSection>(smileSection2)->alpha();

// Linear interpolation
Real alpha3 = 0.5 * (alpha1 + alpha2);  // For midpoint between pillars
```

This applies to all five parameters: α, β, ρ, ν, and the forward rate F.

**Sources:** [test-suite/swaptionvolatilitycube.cpp:508-571]()

---

## Put-Call Parity Testing

CMS caplets and floorlets must satisfy put-call parity:

```
CMS_coupon + strike × accrualPeriod = Caplet(strike) + Floorlet(strike)
```

### Test Implementation

```mermaid
graph TB
    subgraph "Test Setup"
        Swaplet["Swaplet<br/>(uncapped, unfloored)<br/>CappedFlooredCmsCoupon<br/>cap=Null, floor=Null"]
        Caplet["Caplet<br/>CappedFlooredCmsCoupon<br/>cap=strike, floor=Null"]
        Floorlet["Floorlet<br/>CappedFlooredCmsCoupon<br/>cap=Null, floor=strike"]
    end
    
    subgraph "Pricing"
        Pricer["CmsCouponPricer<br/>(Numeric/Analytic Hagan or LinearTSR)"]
        VolStructure["SwaptionVolatilityStructure<br/>(ATM, SABR Cube, or Interpolated Cube)"]
    end
    
    subgraph "Validation"
        Price1["swapletPrice + strike × accrualPeriod"]
        Price2["capletPrice + floorletPrice"]
        Compare["difference = |Price1 - Price2|"]
        Check["tolerance check"]
    end
    
    Swaplet --> Pricer
    Caplet --> Pricer
    Floorlet --> Pricer
    Pricer --> VolStructure
    
    Pricer --> Price1
    Pricer --> Price2
    Price1 --> Compare
    Price2 --> Compare
    Compare --> Check
```

**Put-Call Parity Test Flow** - Validates that CMS pricing satisfies fundamental option parity relationships.

### Test Results

| Pricer Type | Volatility Structure | Tolerance |
|-------------|---------------------|-----------|
| Numeric/Analytic Hagan | ATM, SABR, Interpolated | 2.0e-5 |
| Linear TSR | Any | 1.0e-7 |

The Linear TSR model achieves significantly better put-call parity due to its construction.

**Sources:** [test-suite/cms.cpp:372-460]()

---

## Volatility Cube Observability

```mermaid
graph TB
    subgraph "Observable Pattern"
        Quote["SimpleQuote<br/>(market data)"]
        Handle["Handle<Quote><br/>(observable wrapper)"]
        VolCube["SwaptionVolatilityCube<br/>(observer)"]
        Flag["Flag<br/>(test observer)"]
    end
    
    subgraph "Update Flow"
        Change["quote.setValue(newValue)"]
        Notify["Observable::notifyObservers()"]
        Update["VolCube::update()"]
        Recalc["Flag::isUp() == true"]
    end
    
    Quote --> Handle
    Handle --> VolCube
    VolCube --> Flag
    
    Change --> Notify
    Notify --> Update
    Update --> Recalc
```

**Volatility Cube Observability** - Shows how market data changes propagate through the observable pattern.

Both `InterpolatedSwaptionVolatilityCube` and `SabrSwaptionVolatilityCube` properly implement the observer pattern:

1. Changes to underlying quotes trigger notifications
2. Changes to the ATM volatility matrix propagate to the cube
3. Spreaded volatility structures propagate both base cube and spread changes

**Sources:** [test-suite/swaptionvolatilitycube.cpp:328-340](), [test-suite/swaptionvolatilitycube.cpp:342-470]()

---

## Key Test Files and Coverage

### CMS Tests

**File:** [test-suite/cms.cpp:1-465]()

| Test Case | Purpose | Tolerance |
|-----------|---------|-----------|
| `testFairRate` | Numeric vs. Analytic Hagan equivalence for flat vol | 2.0e-4 |
| `testCmsSwap` | Full swap pricing with multiple pricers | 2.0e-4 |
| `testParity` | Put-call parity across all vol structures | 2.0e-5 (Hagan)<br/>1.0e-7 (TSR) |

### Swaption Volatility Cube Tests

**File:** [test-suite/swaptionvolatilitycube.cpp:1-578]()

| Test Case | Purpose | Tolerance |
|-----------|---------|-----------|
| `testAtmVols` | Linear cube ATM reproduction | 1.0e-16 |
| `testSmile` | Linear cube smile spread reproduction | 1.0e-16 |
| `testSabrVols` | SABR calibration accuracy | 3.0e-4 (ATM)<br/>12.0e-4 (smile) |
| `testSabrNormalVolatility` | SABR with normal volatilities | 7.0e-4 |
| `testSpreadedCube` | Spreaded volatility structure | 1.0e-16 |
| `testObservability` | Observable pattern propagation | N/A |
| `testSabrParameters` | SABR parameter interpolation | 1.0e-4 |

---

## Related Code Modules

### Core Headers

| Header | Purpose |
|--------|---------|
| `ql/cashflows/capflooredcoupon.hpp` | CappedFlooredCmsCoupon class |
| `ql/cashflows/conundrumpricer.hpp` | NumericHaganPricer, AnalyticHaganPricer |
| `ql/cashflows/lineartsrpricer.hpp` | LinearTsrPricer |
| `ql/instruments/makecms.hpp` | MakeCms builder |
| `ql/termstructures/volatility/swaption/swaptionvolmatrix.hpp` | SwaptionVolatilityMatrix |
| `ql/termstructures/volatility/swaption/interpolatedswaptionvolatilitycube.hpp` | InterpolatedSwaptionVolatilityCube |
| `ql/termstructures/volatility/swaption/sabrswaptionvolatilitycube.hpp` | SabrSwaptionVolatilityCube |
| `ql/termstructures/volatility/swaption/spreadedswaptionvol.hpp` | SpreadedSwaptionVolatility |
| `ql/termstructures/volatility/sabrsmilesection.hpp` | SabrSmileSection |

**Sources:** [test-suite/cms.cpp:23-41](), [test-suite/swaptionvolatilitycube.cpp:23-31]()

---

## Summary

The CMS and swaption volatility framework in QuantLib provides:

1. **Flexible CMS Instruments**: `CappedFlooredCmsCoupon` with optional caps/floors, built easily using `MakeCms`
2. **Multiple Pricing Models**: Hagan's conundrum pricing (numerical and analytical) and Linear TSR model
3. **Volatility Structure Hierarchy**: From simple ATM matrices to full 3D cubes with SABR or linear interpolation
4. **Robust Testing**: Comprehensive test coverage validating pricing accuracy, put-call parity, and observability
5. **Observable Integration**: Automatic recalculation when market data changes

For CMS coupon implementation, use the appropriate pricer based on accuracy vs. performance requirements. For volatility structures, choose between `InterpolatedSwaptionVolatilityCube` (exact pillar reproduction) or `SabrSwaptionVolatilityCube` (smooth arbitrage-free smiles).

---

# Page: Market Models and Calibration

# Market Models and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ql/math/optimization/spherecylinder.cpp](ql/math/optimization/spherecylinder.cpp)
- [ql/math/optimization/spherecylinder.hpp](ql/math/optimization/spherecylinder.hpp)
- [ql/models/marketmodels/models/abcdvol.cpp](ql/models/marketmodels/models/abcdvol.cpp)
- [ql/models/marketmodels/models/alphafinder.cpp](ql/models/marketmodels/models/alphafinder.cpp)
- [ql/models/marketmodels/models/alphafinder.hpp](ql/models/marketmodels/models/alphafinder.hpp)
- [ql/models/marketmodels/models/alphaform.hpp](ql/models/marketmodels/models/alphaform.hpp)
- [ql/models/marketmodels/models/alphaformconcrete.cpp](ql/models/marketmodels/models/alphaformconcrete.cpp)
- [ql/models/marketmodels/models/alphaformconcrete.hpp](ql/models/marketmodels/models/alphaformconcrete.hpp)
- [ql/models/marketmodels/models/capletcoterminalalphacalibration.cpp](ql/models/marketmodels/models/capletcoterminalalphacalibration.cpp)
- [ql/models/marketmodels/models/capletcoterminalalphacalibration.hpp](ql/models/marketmodels/models/capletcoterminalalphacalibration.hpp)
- [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp](ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp)
- [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.hpp](ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.hpp)
- [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp](ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp)
- [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.hpp](ql/models/marketmodels/models/capletcoterminalswaptioncalibration.hpp)
- [ql/models/marketmodels/models/flatvol.cpp](ql/models/marketmodels/models/flatvol.cpp)
- [test-suite/marketmodel.cpp](test-suite/marketmodel.cpp)
- [test-suite/marketmodel_cms.cpp](test-suite/marketmodel_cms.cpp)
- [test-suite/marketmodel_smm.cpp](test-suite/marketmodel_smm.cpp)
- [test-suite/marketmodel_smmcapletalphacalibration.cpp](test-suite/marketmodel_smmcapletalphacalibration.cpp)
- [test-suite/marketmodel_smmcapletcalibration.cpp](test-suite/marketmodel_smmcapletcalibration.cpp)
- [test-suite/marketmodel_smmcaplethomocalibration.cpp](test-suite/marketmodel_smmcaplethomocalibration.cpp)
- [test-suite/swapforwardmappings.cpp](test-suite/swapforwardmappings.cpp)

</details>



## Purpose and Scope

This document covers QuantLib's LIBOR Market Model (LMM) framework and associated calibration algorithms. The system implements sophisticated methods for calibrating market models to caplet and swaption volatilities, including the GHLS (Glasserman-Heidelberger-Litvinov-Sepp) algorithm, maximum homogeneity calibration, and alpha parameterization techniques. Special emphasis is placed on the sphere-cylinder optimization method used in calibration.

The LMM framework models the evolution of forward LIBOR rates under various measures, enabling Monte Carlo simulation of interest rate derivatives. The calibration algorithms determine the instantaneous volatility structure that reproduces market-observed caplet and swaption prices while maintaining model consistency.

For related topics, see [Term Structures and Yield Curves](#2.1) for curve construction, [CMS and Swaption Volatility](#2.4) for volatility structures, and [Observable Pattern](#2.6) for the reactive design underpinning model updates.

## LIBOR Market Model Framework

QuantLib's market model framework centers around the `MarketModel` interface, which represents stochastic evolution of forward LIBOR rates or swap rates. The LIBOR Market Model (LMM) specifically models the evolution of forward rates {F₁(t), F₂(t), ..., Fₙ(t)} under lognormal dynamics:

dFᵢ(t) = μᵢ(t)Fᵢ(t)dt + σᵢ(t)Fᵢ(t)dWᵢ(t)

where σᵢ(t) is the instantaneous volatility and μᵢ(t) is the drift term determined by the chosen numeraire. The framework supports both forward rate models (LMM) and coterminal swap rate models (SMM/CTSM).

```mermaid
graph TD
    MM["MarketModel"] --> FV["FlatVol"]
    MM --> AV["AbcdVol"] 
    MM --> PRF["PseudoRootFacade"]
    
    MME["MarketModelEvolver"] --> LNFR["LogNormalFwdRatePC"]
    MME --> LNCS["LogNormalCotSwapRatePC"]
    MME --> LNCMS["LogNormalCmSwapRatePc"]
    
    MM --> MME
    
    ED["EvolutionDescription"] --> MM
    PCC["PiecewiseConstantCorrelation"] --> MM
    
    subgraph "Products"
        MSF["MultiStepForwards"]
        MSO["MultiStepOptionlets"] 
        MCS["MultiStepCoterminalSwaps"]
        MCSO["MultiStepCoterminalSwaptions"]
    end
    
    MME --> AE["AccountingEngine"]
    AE --> Products
```

### Core Market Model Classes

The core market model implementations include:

- **`FlatVol`**: Piecewise constant volatility model with flat volatility between evolution times. Volatility structure is defined by a vector of volatilities, one per forward rate, applied uniformly within each evolution step.
- **`AbcdVol`**: Time-dependent volatility using ABCD parameterization: σᵢ(t) = kᵢ × [a + b(T-t)]e^(-c(T-t)) + d, where {a,b,c,d} are ABCD parameters and kᵢ are scaling factors per rate.
- **`PseudoRootFacade`**: Wraps pre-computed pseudo-square-root covariance matrices resulting from calibration, enabling efficient simulation without recalibration.

**Sources:** [ql/models/marketmodels/models/flatvol.cpp:34-86](), [ql/models/marketmodels/models/abcdvol.cpp:31-70](), [test-suite/marketmodel.cpp:296-361]()

### Evolution and Numeraires

Market model evolution is controlled by the `EvolutionDescription` class and various numeraire choices:

```mermaid
graph LR
    ED["EvolutionDescription"] --> RT["rateTimes"]
    ED --> ET["evolutionTimes"] 
    ED --> NR["numberOfRates"]
    
    subgraph "Numeraire Types"
        TM["Terminal Measure"]
        MM["Money Market Measure"]
        MMP["MoneyMarketPlus Measure"]
        PS["Product Suggested"]
    end
    
    MME["MarketModelEvolver"] --> TM
    MME --> MM
    MME --> MMP
    MME --> PS
```

**Sources:** [test-suite/marketmodel.cpp:363-418](), [test-suite/marketmodel.cpp:420-462]()


## Caplet Calibration Framework

The calibration framework solves a challenging problem: determining instantaneous volatility functions that simultaneously match market caplet prices and maintain swaption price consistency. The core issue is that a coterminal swap rate Sᵢ is a weighted sum of forward rates, so calibrating to swap volatilities doesn't directly determine individual forward rate volatilities.

### Calibration Class Hierarchy

```mermaid
graph TD
    CC["CTSMMCapletCalibration<br/>(Base Class)"] --> COC["CTSMMCapletOriginalCalibration<br/>(GHLS Algorithm)"]
    CC --> CMH["CTSMMCapletMaxHomogeneityCalibration<br/>(Max Homogeneity)"] 
    CC --> CAF["CTSMMCapletAlphaFormCalibration<br/>(Flexible Alpha)"]
    
    COC --> ALPHA["alpha_ vector<br/>lowestRoot_<br/>useFullApprox_"]
    
    CMH --> PRIORITY["caplet0Swaption1Priority_"]
    CMH --> SCO["SphereCylinderOptimizer"]
    
    CAF --> AF["AlphaForm interface<br/>AlphaFormInverseLinear<br/>AlphaFormLinearHyperbolic"]
    CAF --> HOMOG["maximizeHomogeneity_"]
    
    subgraph "Input Data"
        CAPS["Market Caplet Vols"] 
        SWAPS["Swaption Variances<br/>PiecewiseConstantVariance"]
        CORR["Correlation<br/>PiecewiseConstantCorrelation"]
        CS["CurveState<br/>Initial Rates"]
    end
    
    CC --> CAPS
    CC --> SWAPS
    CC --> CORR
    CC --> CS
    
    subgraph "Output"
        PR["swapPseudoRoots_<br/>vector<Matrix>"]
    end
    
    CC --> PR
```

**Key Calibration Algorithms:**

1. **`CTSMMCapletOriginalCalibration`** (GHLS Algorithm): Original Glasserman-Heidelberger-Litvinov-Sepp method using alpha parameterization to weight swaption variance contributions. Solves quadratic equations for volatility adjustments at each step.

2. **`CTSMMCapletMaxHomogeneityCalibration`**: Minimizes deformation from homogeneous volatility while matching market data. Uses sphere-cylinder intersection optimization to balance caplet fit vs. swaption fit.

3. **`CTSMMCapletAlphaFormCalibration`**: Employs flexible functional forms for alpha (e.g., 1/(1+αt) or hyperbolic forms) to improve calibration stability and control time-dependence.

**Sources:** [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp:28-69](), [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp:246-264](), [ql/models/marketmodels/models/capletcoterminalalphacalibration.cpp:31-63](), [test-suite/marketmodel_smmcapletcalibration.cpp:213-264]()

### Calibration Algorithm Flow

The GHLS calibration proceeds iteratively, rate by rate:

```mermaid
graph TD
    START["Start: i=0"] --> SWAPVAR["Load swap variance for rate i+1"]
    SWAPVAR --> COMPUTE["Compute w₀, w₁ weights<br/>from inverse Z-matrix"]
    COMPUTE --> CORR["Extract correlations<br/>between rates"]
    CORR --> QUAD["Solve quadratic equation:<br/>w₁²σᵢ₊₁² + 2w₀w₁ρσᵢσᵢ₊₁ + w₀²σᵢ² = capletVar"]
    QUAD --> ALPHA["Apply alpha adjustment:<br/>σ(t) → σ(t)/(1+αt)"]
    ALPHA --> ROOT["Select root<br/>(lowest or highest)"]
    ROOT --> RESCALE["Rescale to match<br/>total swaption variance"]
    RESCALE --> STORE["Store pseudo-root matrix<br/>for step i"]
    STORE --> CHECK{"i < N-1?"}
    CHECK -->|Yes| NEXT["i = i+1"]
    NEXT --> SWAPVAR
    CHECK -->|No| END["Return pseudo-roots"]
```

At each step i, the algorithm determines the volatility of swap rate i+1 by fitting caplet i while maintaining consistency with previously calibrated rates. The Z-matrix relates swap rates to forward rates: S = Z·F, where Zᵢⱼ represents the contribution of forward rate j to swap rate i.

**Sources:** [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp:51-261](), [test-suite/marketmodel_smmcapletcalibration.cpp:213-333]()

## Alpha Parameterization

Alpha parameterization is central to the calibration process. The alpha parameters {α₁, α₂, ..., αₙ} modify the time-dependence of volatilities to achieve better fits:

σᵢ(t) = σᵢ⁰ × g(αᵢ, t)

where g is a function like:
- Inverse linear: g(α,t) = 1/(1+αt)
- Linear hyperbolic: g(α,t) = √[1 + αt(arctan(αt) - π/2)]

### Alpha Finding Algorithm

The `AlphaFinder` class implements sophisticated search algorithms to determine optimal alpha values:

```mermaid
graph TD
    AF["AlphaFinder"] --> SETUP["Setup:<br/>rateonevols_<br/>ratetwohomogeneousvols_<br/>correlations_<br/>w0_, w1_<br/>targetVariance"]
    
    SETUP --> COMPUTE["Compute quadratic parts<br/>as function of alpha"]
    
    COMPUTE --> LINEAR["computeLinearPart(alpha)<br/>= 2w₀w₁Σρᵢvᵢ¹vᵢ²g(α,tᵢ)"]
    COMPUTE --> QUADRATIC["computeQuadraticPart(alpha)<br/>= w₁²Σ(vᵢ²g(α,tᵢ))²"]
    
    LINEAR --> QUAD_EQ["Quadratic equation:<br/>θσ² + Bσ + C = 0"]
    QUADRATIC --> QUAD_EQ
    
    QUAD_EQ --> BISECT["Bisection search<br/>on alpha ∈ [αₘᵢₙ, αₘₐₓ]"]
    BISECT --> HOMOG{"Maximize<br/>homogeneity?"}
    
    HOMOG -->|Yes| MIN_DEFORM["Minimize:<br/>Σ(σᵢ-vᵢ²)²"]
    HOMOG -->|No| SOLVE["Solve for<br/>caplet variance"]
    
    MIN_DEFORM --> RESULT["Return alpha, a, b<br/>and adjusted vols"]
    SOLVE --> RESULT
```

The `AlphaFinder` supports two solution modes:

1. **`solve()`**: Find alpha that matches target caplet variance exactly
2. **`solveWithMaxHomogeneity()`**: Find alpha minimizing deviation from homogeneous volatility while matching variance

**Sources:** [ql/models/marketmodels/models/alphafinder.cpp:179-194](), [ql/models/marketmodels/models/alphafinder.cpp:232-282](), [test-suite/marketmodel_smmcapletalphacalibration.cpp:215-279]()

### Alpha Form Classes

```mermaid
graph TD
    AF["AlphaForm<br/>(Interface)"] --> AIL["AlphaFormInverseLinear"]
    AF --> ALH["AlphaFormLinearHyperbolic"]
    
    AIL --> IMPL1["operator()(i):<br/>return 1/(1+alpha*times[i])"]
    ALH --> IMPL2["operator()(i):<br/>at = alpha*times[i]<br/>return sqrt(1 + at*(atan(at) - π/2))"]
    
    AF --> SET["setAlpha(alpha)<br/>(update parameter)"]
```

These functional forms provide different time-decay characteristics:
- `AlphaFormInverseLinear`: Simple decay, good for short-dated structures
- `AlphaFormLinearHyperbolic`: More gradual decay with bounded behavior, better for long-dated

**Sources:** [ql/models/marketmodels/models/alphaformconcrete.cpp:26-53](), [ql/models/marketmodels/models/alphaform.hpp:20-36]()

## Sphere-Cylinder Optimization

The maximum homogeneity calibration uses a geometric optimization problem: find the point on the intersection of a sphere and cylinder that is closest to a target point. This arises naturally when simultaneously satisfying swaption variance (sphere constraint) and caplet variance (cylinder constraint) while minimizing deformation.

### Geometric Formulation

```mermaid
graph TD
    PROBLEM["Optimization Problem"] --> CONSTRAINTS["Constraints"]
    PROBLEM --> OBJECTIVE["Objective"]
    
    CONSTRAINTS --> SPHERE["Sphere:<br/>y₁² + y₂² + y₃² ≤ r²<br/>(swaption variance)"]
    CONSTRAINTS --> CYLINDER["Cylinder:<br/>(y₁-α)² + y₂² ≤ s²<br/>(caplet variance)"]
    
    OBJECTIVE --> TARGET["Minimize distance to<br/>target point (z₁, z₂, z₃)<br/>(homogeneous solution)"]
    OBJECTIVE --> WEIGHTED["Weighted distance:<br/>Σ(yᵢ-zᵢ)² with weight on y₃"]
```

**Physical Interpretation:**
- **Sphere (radius r)**: Total swaption variance from previous step must be preserved
- **Cylinder (radius s, center at α on y₁-axis)**: Caplet variance constraint for current rate
- **Target point (z₁,z₂,z₃)**: Homogeneous volatility solution (no deformation)
- **Goal**: Find feasible point closest to homogeneous solution

**Sources:** [ql/math/optimization/spherecylinder.cpp:75-108](), [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp:33-243]()

### SphereCylinderOptimizer Implementation

```mermaid
graph TD
    SCO["SphereCylinderOptimizer"] --> CONSTRUCT["Constructor:<br/>r_, s_, alpha_<br/>z1_, z2_, z3_<br/>zweight_"]
    
    CONSTRUCT --> CHECK["isIntersectionNonEmpty():<br/>|α-s| ≤ r"]
    
    CHECK -->|Empty| RETURN_PROJ["Return projection<br/>based on priority"]
    CHECK -->|Non-empty| FIND["findClosest()"]
    
    FIND --> INIT["Initial guess:<br/>findByProjection()"]
    INIT --> BRENT["BrentMinimize:<br/>1D optimization on y₁<br/>in [bottomValue_, topValue_]"]
    
    BRENT --> OBJ["objectiveFunction(y₁):<br/>y₂ = √(s²-(y₁-α)²)<br/>y₃ = √(r²-y₁²-y₂²)<br/>return Σ(yᵢ-zᵢ)²"]
    
    OBJ --> RESULT["Optimal (y₁, y₂, y₃)"]
```

The algorithm employs several clever techniques:

1. **Dimension Reduction**: The 3D problem reduces to 1D optimization over y₁:
   - Once y₁ is chosen, y₂ is determined by cylinder constraint: y₂ = √(s² - (y₁-α)²)
   - Then y₃ is determined by sphere constraint: y₃ = √(r² - y₁² - y₂²)

2. **Brent Minimization**: Golden section search with parabolic interpolation for efficient 1D optimization

3. **Projection Fallback**: If intersection is empty or optimization fails, project target onto feasible region

**Sources:** [ql/math/optimization/spherecylinder.cpp:75-174](), [ql/math/optimization/spherecylinder.cpp:114-145](), [test-suite/marketmodel_smmcaplethomocalibration.cpp:512-604]()

### Integration with Calibration

The sphere-cylinder optimizer is invoked at each calibration step within `singleRateClosestPointFinder`:

```mermaid
graph TD
    SRCF["singleRateClosestPointFinder()"] --> SETUP["Transform problem<br/>to sphere-cylinder form"]
    
    SETUP --> BASIS["Construct orthogonal basis<br/>BasisIncompleteOrdered"]
    BASIS --> CENTER["Move cylinder center<br/>to standard position"]
    
    CENTER --> ROTATE["Rotate to aligned frame<br/>orthTransformation"]
    ROTATE --> TARGET["Transform target point<br/>movedTarget"]
    
    TARGET --> OPT["SphereCylinderOptimizer"]
    OPT --> SOLVE["findClosest() or<br/>findByProjection()"]
    
    SOLVE --> ROTATE_BACK["Rotate solution back<br/>transpose(orthTransformation)"]
    ROTATE_BACK --> RETURN["Return solution vols<br/>and error estimates"]
```

The transformation ensures the problem is in canonical form for the optimizer, then transforms the solution back to original coordinates.

**Sources:** [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp:33-243](), [test-suite/marketmodel_smmcaplethomocalibration.cpp:225-350]()

## Market Model Evolution and Simulation

Once calibrated, the market model must be evolved forward to price derivatives via Monte Carlo simulation.

### Evolution Schemes

```mermaid
graph TD
    MME["MarketModelEvolver<br/>(Interface)"] --> LNFR["LogNormalFwdRatePc<br/>(Forward Rates)"]
    MME --> LNCS["LogNormalCotSwapRatePc<br/>(Coterminal Swaps)"]
    MME --> LNCMS["LogNormalCmSwapRatePc<br/>(CM Swaps)"]
    MME --> LNFRIPC["LogNormalFwdRateIpc<br/>(Iterative PC)"]
    MME --> LNFRB["LogNormalFwdRateBalland<br/>(Balland Scheme)"]
    MME --> NFPC["NormalFwdRatePc<br/>(Normal Model)"]
    
    subgraph "Numeraire Choices"
        TERM["Terminal Measure"]
        MM["MoneyMarket Measure"]
        MMP["MoneyMarketPlus Measure"]
    end
    
    MME --> TERM
    MME --> MM
    MME --> MMP
    
    subgraph "Brownian Generators"
        MT["MTBrownianGenerator<br/>(Mersenne Twister)"]
        SOB["SobolBrownianGenerator<br/>(Quasi-random)"]
    end
    
    MME --> MT
    MME --> SOB
```

**Key Evolution Schemes:**

- **Predictor-Corrector (PC)**: Standard explicit scheme with drift correction
- **Iterative PC (IPC)**: Iteratively refines drift calculation for improved accuracy  
- **Balland**: Preserves positivity by construction, avoiding negative rates
- **Euler**: Simple but can produce negative rates

The numeraire choice affects the drift term in the SDE. Terminal measure uses the final zero-coupon bond as numeraire, while money market measure uses the rolling money market account.

**Sources:** [test-suite/marketmodel.cpp:437-462](), [test-suite/marketmodel_smm.cpp:331-346](), [ql/models/marketmodels/evolvers/lognormalfwdratepc.hpp:1-50]()

### Monte Carlo Accounting Engine

```mermaid
graph TD
    AE["AccountingEngine"] --> INIT["Constructor:<br/>evolver<br/>product<br/>initialNumeraireValue"]
    
    INIT --> MULTIPLE["multiplePathValues()"]
    MULTIPLE --> LOOP["For path = 1 to N"]
    
    LOOP --> RESET["evolver->startNewPath()"]
    RESET --> STEP["For each evolution step"]
    
    STEP --> ADVANCE["evolver->advanceStep()"]
    ADVANCE --> STATE["Get CurveState"]
    STATE --> CASHFLOW["product->nextTimeStep()"]
    CASHFLOW --> DEFLATE["Deflate by numeraire"]
    DEFLATE --> ACCUMULATE["Add to statistics"]
    
    ACCUMULATE --> STEP
    STEP --> OUTPUT["Output to<br/>SequenceStatisticsInc"]
```

The `AccountingEngine` orchestrates path generation and cashflow collection:

1. Initialize with evolver (determines rate evolution), product (defines cashflows), and initial numeraire
2. For each Monte Carlo path:
   - Reset evolver and product to initial state
   - Step forward through evolution times
   - Collect cashflows from product at each step
   - Deflate by current numeraire value
   - Accumulate in statistics
3. Return mean values and standard errors

**Sources:** [test-suite/marketmodel.cpp:270-281](), [ql/models/marketmodels/accountingengine.hpp:1-50]()

## Swap-Forward Mappings

Calibration requires converting between different rate representations. The `SwapForwardMappings` class provides Jacobian matrices for these transformations.

### Mapping Functions

```mermaid
graph TD
    SFM["SwapForwardMappings"] --> ZM["coterminalSwapZedMatrix():<br/>Zᵢⱼ from S = ZF"]
    SFM --> IZ["coinitialSwapForwardJacobian():<br/>∂Sᵢ/∂Fⱼ"]
    SFM --> CMJ["cmSwapForwardJacobian():<br/>∂CMSᵢ/∂Fⱼ"]
    
    LMMCS["LMMCurveState"] --> ZM
    LMMCS --> IZ
    LMMCS --> CMJ
    
    subgraph "Rate Relationships"
        F["Forward Rates F"]
        S["Coterminal Swaps S"]
        CI["Coinitial Swaps CI"]
        CM["CM Swaps CMS"]
    end
    
    F --> S
    F --> CI
    F --> CM
    
    ZM --> INV["inverse(Z) used in<br/>calibration"]
```

**Z-Matrix Structure:** The coterminal swap rate Sᵢ is related to forward rates through:

Sᵢ = (Σⱼ₌ᵢᴺ⁻¹ τⱼFⱼDⱼ) / (Σⱼ₌ᵢᴺ⁻¹ τⱼDⱼ)

where τⱼ are accrual periods and Dⱼ are discount factors. The Z-matrix linearizes this relationship, which is crucial for converting swaption variances to forward rate variances in calibration.

The Jacobians enable:
1. Converting forward rate covariances to swap rate covariances for swaption pricing
2. Determining how perturbing one forward rate affects swap rates (used in calibration)
3. Model validation by repricing using different rate parameterizations

**Sources:** [test-suite/swapforwardmappings.cpp:179-228](), [test-suite/swapforwardmappings.cpp:230-286](), [ql/models/marketmodels/swapforwardmappings.cpp:1-100]()

## Implementation Architecture

The interest rate models framework follows a modular design pattern with clear separation of concerns:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Model Layer** | Core stochastic models | `FlatVol`, `AbcdVol`, `PseudoRootFacade` |
| **Evolution Layer** | Path simulation | `LogNormalFwdRatePC`, `LogNormalCotSwapRatePC` |
| **Product Layer** | Derivative instruments | `MultiStepSwaptions`, `MultiStepOptionlets` |
| **Calibration Layer** | Parameter fitting | `CTSMMCapletCalibration` hierarchy |
| **Volatility Layer** | Market volatility | `SwaptionVolatilityCube`, `SABR` models |
| **Pricing Layer** | Derivative valuation | `AccountingEngine`, CMS pricers |

The framework supports both analytical and Monte Carlo approaches, with sophisticated numerical methods for complex products and calibration scenarios.

**Sources:** [test-suite/marketmodel.cpp:1-150](), [test-suite/cms.cpp:50-244](), [test-suite/swaptionvolatilitycube.cpp:40-146]()

---

# Page: Observable Pattern and Reactive Design

# Observable Pattern and Reactive Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acinclude.m4](acinclude.m4)
- [ql/instruments/asianoption.cpp](ql/instruments/asianoption.cpp)
- [ql/instruments/asianoption.hpp](ql/instruments/asianoption.hpp)
- [ql/patterns/lazyobject.hpp](ql/patterns/lazyobject.hpp)
- [ql/patterns/observable.cpp](ql/patterns/observable.cpp)
- [ql/patterns/observable.hpp](ql/patterns/observable.hpp)
- [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp](ql/pricingengines/asian/analytic_cont_geom_av_price.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp)
- [ql/quantlib.hpp](ql/quantlib.hpp)
- [ql/shared_ptr.hpp](ql/shared_ptr.hpp)
- [ql/termstructures/globalbootstrap.cpp](ql/termstructures/globalbootstrap.cpp)
- [ql/termstructures/multicurve.cpp](ql/termstructures/multicurve.cpp)
- [ql/termstructures/multicurve.hpp](ql/termstructures/multicurve.hpp)
- [quantlib-config.in](quantlib-config.in)
- [quantlib.pc.in](quantlib.pc.in)
- [test-suite/lazyobject.cpp](test-suite/lazyobject.cpp)
- [test-suite/observable.cpp](test-suite/observable.cpp)
- [test-suite/piecewiseyieldcurve.cpp](test-suite/piecewiseyieldcurve.cpp)

</details>



## Purpose and Scope

This page documents QuantLib's implementation of the Observer pattern and its reactive design system, which enables automatic propagation of market data changes throughout the library. When market quotes or settings change, the pattern ensures that all dependent objects (term structures, instruments, pricing engines) are notified and can recalculate as needed.

This page covers:
- The `Observable` and `Observer` classes and their interaction
- `LazyObject` for calculation caching and deferred computation
- The `Handle<T>` system for managing observable references
- Configuration via `ObservableSettings`
- Thread-safe and non-thread-safe implementations
- Notification forwarding strategies

For information about how this pattern is used in specific contexts:
- Term structures and yield curves: see [2.1](#2.1)
- Multi-curve dependency management: see the `MultiCurve` class usage
- Instrument pricing: see [2.3](#2.3), [2.4](#2.4)

---

## Core Components

### Observable and Observer Classes

The reactive system is built on two fundamental classes defined in [ql/patterns/observable.hpp]():

**Observable**: An object that can notify registered observers when it changes. It maintains a set of observer pointers and calls their `update()` methods when `notifyObservers()` is invoked.

**Observer**: An object that registers with observables and receives notifications via its `update()` method. It maintains a set of observable references and can register/unregister dynamically.

```mermaid
classDiagram
    class Observable {
        -set~Observer*~ observers_
        +notifyObservers()
        +registerObserver(Observer*)
        +unregisterObserver(Observer*)
    }
    
    class Observer {
        -set~shared_ptr~Observable~~ observables_
        +update()*
        +deepUpdate()
        +registerWith(shared_ptr~Observable~)
        +unregisterWith(shared_ptr~Observable~)
        +unregisterWithAll()
    }
    
    class ObservableSettings {
        -bool updatesEnabled_
        -bool updatesDeferred_
        -map~Observer*, bool~ deferredObservers_
        +disableUpdates(bool deferred)
        +enableUpdates()
        +updatesEnabled() bool
        +updatesDeferred() bool
    }
    
    Observable --> Observer : notifies
    Observer --> Observable : observes
    ObservableSettings ..> Observable : controls
```

**Sources:** [ql/patterns/observable.hpp:61-159]()

### Registration and Ownership

Observers register with observables using `registerWith()`, which takes a `shared_ptr<Observable>`. The observer stores this shared pointer, maintaining a reference to keep the observable alive. Conversely, observables store raw pointers to observers to avoid circular ownership issues.

```mermaid
graph TD
    Q["SimpleQuote<br/>(Observable)"]
    TS["YieldTermStructure<br/>(Observer + Observable)"]
    I["Instrument<br/>(Observer)"]
    
    TS -->|"registerWith()<br/>shared_ptr reference"| Q
    I -->|"registerWith()<br/>shared_ptr reference"| TS
    
    Q -.->|"raw pointer<br/>notifyObservers()"| TS
    TS -.->|"raw pointer<br/>notifyObservers()"| I
```

**Sources:** [ql/patterns/observable.hpp:132-142](), [ql/patterns/observable.hpp:237-244]()

---

## LazyObject Pattern

`LazyObject` extends both `Observable` and `Observer` to provide calculation caching and deferred computation. It is the foundation for instruments, term structures, and pricing engines.

### State Machine

A `LazyObject` maintains two critical state flags:

- **`calculated_`**: Whether results are cached and valid
- **`frozen_`**: Whether recalculation is suspended

```mermaid
stateDiagram-v2
    [*] --> NotCalculated
    NotCalculated --> Calculated : calculate() called
    Calculated --> NotCalculated : update() notification
    Calculated --> Frozen : freeze()
    Frozen --> Calculated : unfreeze()
    
    note right of Calculated
        Results cached
        Returns cached values
    end note
    
    note right of NotCalculated
        No cached results
        Next call triggers calculation
    end note
    
    note right of Frozen
        Results cached
        Ignores notifications
    end note
```

**Sources:** [ql/patterns/lazyobject.hpp:32-146](), [ql/patterns/lazyobject.hpp:190-246]()

### Calculation Flow

When a client requests a value (e.g., `NPV()`, `discount()`, `volatility()`), the typical flow is:

1. Check `calculated_` flag
2. If `false` and not `frozen_`, call `performCalculations()` (pure virtual)
3. Set `calculated_ = true`
4. Return cached result

When an observable changes and calls `update()`:

1. Set `calculated_ = false`
2. Call `notifyObservers()` to propagate to downstream observers

```mermaid
sequenceDiagram
    participant Client
    participant LazyObject
    participant Dependencies
    
    Client->>LazyObject: NPV() or similar
    LazyObject->>LazyObject: check calculated_
    alt not calculated and not frozen
        LazyObject->>LazyObject: performCalculations()
        LazyObject->>Dependencies: access values (may trigger their calc)
        Dependencies-->>LazyObject: results
        LazyObject->>LazyObject: calculated_ = true
    end
    LazyObject-->>Client: return cached result
    
    Note over Dependencies,LazyObject: Later, dependency changes
    Dependencies->>LazyObject: update()
    LazyObject->>LazyObject: calculated_ = false
    LazyObject->>LazyObject: notifyObservers()
```

**Sources:** [ql/patterns/lazyobject.hpp:255-266](), [ql/patterns/lazyobject.hpp:190-218]()

### Notification Forwarding Strategies

`LazyObject` supports two notification forwarding strategies:

**Forward First Only** (faster, default if `QL_FASTER_LAZY_OBJECTS` is defined):
- After `update()` is called, immediately forward the notification
- Subsequent `update()` calls are suppressed until recalculation
- After recalculation, forward the next notification again

**Always Forward** (safer):
- Every `update()` call triggers `notifyObservers()`
- More notifications, but ensures downstream observers never miss changes

The strategy can be set per-object via `forwardFirstNotificationOnly()` or `alwaysForwardNotifications()`, or globally via `LazyObject::Defaults::instance()`.

**Sources:** [ql/patterns/lazyobject.hpp:101-128](), [ql/patterns/lazyobject.hpp:149-183]()

---

## Handle System

### Handle and RelinkableHandle

QuantLib provides `Handle<T>` and `RelinkableHandle<T>` template classes to manage observable references with value semantics. These are critical for working with term structures and market data.

**`Handle<T>`**: A smart pointer wrapper around `shared_ptr<T>` that is itself observable. When the underlying object changes, the handle notifies its observers. Handles are copyable with value semantics.

**`RelinkableHandle<T>`**: A handle that can be relinked to point to a different object. Relinking triggers notifications to all observers of the handle.

```mermaid
graph LR
    subgraph "Client Code"
        C1[Client 1]
        C2[Client 2]
    end
    
    subgraph "Handle Layer"
        RH[RelinkableHandle~YieldTS~]
        H1[Handle~YieldTS~]
        H2[Handle~YieldTS~]
    end
    
    subgraph "Term Structures"
        TS1[PiecewiseYieldCurve A]
        TS2[FlatForward B]
    end
    
    C1 -->|uses| H1
    C2 -->|uses| H2
    H1 -.->|points to| RH
    H2 -.->|points to| RH
    RH -->|currently links| TS1
    RH -.->|can relink to| TS2
    
    style RH fill:#f9f9f9
    style TS1 fill:#e1f5ff
    style TS2 fill:#ffe1e1
```

**Sources:** [ql/handle.hpp]() (referenced but not in provided files)

### Handle Usage Pattern

Typical usage in QuantLib:

1. Create a `RelinkableHandle<YieldTermStructure>` 
2. Pass copies of it (as `Handle<YieldTermStructure>`) to rate helpers, instruments
3. Build a term structure that bootstraps itself
4. Link the relinkable handle to the bootstrapped curve
5. Changes to the curve automatically propagate through the handle to dependents

This pattern is extensively used in piecewise yield curve construction.

**Sources:** [test-suite/piecewiseyieldcurve.cpp:359-361](), [test-suite/piecewiseyieldcurve.cpp:408-448]()

---

## Update Propagation Mechanics

### Notification Chain

When a market quote changes, notifications propagate through the dependency graph:

```mermaid
graph TB
    SQ1["SimpleQuote<br/>rate = 4.5%"]
    SQ2["SimpleQuote<br/>rate = 5.0%"]
    
    RH1["DepositRateHelper"]
    RH2["SwapRateHelper"]
    
    YC["PiecewiseYieldCurve<br/>(LazyObject)"]
    
    IDX["IborIndex<br/>(depends on YC)"]
    
    SWAP["VanillaSwap<br/>(LazyObject)"]
    
    SQ1 -->|"notifyObservers()"| RH1
    SQ2 -->|"notifyObservers()"| RH2
    RH1 -->|"update()"| YC
    RH2 -->|"update()"| YC
    YC -->|"notifyObservers()"| IDX
    IDX -->|"update()"| SWAP
    
    note1["1. Quote changes<br/>2. Helpers notified<br/>3. Curve invalidated"]
    note2["4. Curve notifies index<br/>5. Swap invalidated"]
    
    SQ1 -.- note1
    YC -.- note2
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:830-873]()

### Preventing Infinite Loops

`LazyObject` includes protection against recursive notifications:

- The `updating_` flag prevents re-entry during `update()`
- If `QL_THROW_IN_CYCLES` is defined, recursive calls throw an exception
- Otherwise, recursive calls silently return without further propagation

This handles cases where dependency graphs accidentally form cycles.

**Sources:** [ql/patterns/lazyobject.hpp:133-143](), [ql/patterns/lazyobject.hpp:190-218]()

---

## ObservableSettings and Global Control

### Disabling and Deferring Updates

The singleton `ObservableSettings` provides global control over the notification system:

**Disable Updates** (`disableUpdates(false)`):
- Notifications are completely suppressed
- Useful for batch operations

**Defer Updates** (`disableUpdates(true)`):
- Notifications are queued
- When `enableUpdates()` is called, all deferred observers are notified once
- Avoids redundant recalculations when changing multiple inputs

```mermaid
sequenceDiagram
    participant Client
    participant ObservableSettings
    participant Quote1
    participant Quote2
    participant Observer
    
    Client->>ObservableSettings: disableUpdates(true)
    Note over ObservableSettings: updatesDeferred_ = true
    
    Client->>Quote1: setValue(x)
    Quote1->>Observer: update() attempt
    Note over Observer: Added to deferredObservers_
    
    Client->>Quote2: setValue(y)
    Quote2->>Observer: update() attempt
    Note over Observer: Already in deferredObservers_
    
    Client->>ObservableSettings: enableUpdates()
    ObservableSettings->>Observer: update() (once)
    Note over Observer: Single recalculation
```

**Sources:** [ql/patterns/observable.hpp:87-115](), [ql/patterns/observable.cpp:28-59]()

### Testing Observability

The test suite verifies observable behavior:

```
testObservability() {
    1. Create piecewise yield curve
    2. Register a Flag observer with it
    3. For each input rate:
       - Lower the flag
       - Change the rate by 1%
       - Verify flag is up (notification received)
       - Verify curve recalculated (discount changed)
    4. Test evaluation date changes also trigger notifications
}
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:830-873]()

---

## Thread-Safe Implementation

QuantLib supports two implementations of the observer pattern, selected at compile time via `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN`.

### Non-Thread-Safe (Default)

**Architecture:**
- Observables store `set<Observer*>` raw pointers
- Observers store `set<shared_ptr<Observable>>` shared pointers
- Direct function calls for notifications
- Minimal overhead

**Trade-offs:**
- Fast and simple
- Not safe for concurrent access
- Suitable for single-threaded applications

**Sources:** [ql/patterns/observable.hpp:54-271]()

### Thread-Safe Implementation

**Architecture:**
- Uses Boost.Signals2 for thread-safe notifications
- Observer creates a `Proxy` object containing its update logic
- Observable stores proxies and connects them to a signal
- Mutexes protect shared state

```mermaid
graph TB
    subgraph "Observer Side"
        OBS["Observer"]
        PROXY["Observer::Proxy<br/>(with mutex)"]
        OBS -.->|"owns"| PROXY
    end
    
    subgraph "Observable Side"
        OBL["Observable"]
        SIG["detail::Signal<br/>(Boost.Signals2)"]
        PROXYSET["set&lt;shared_ptr&lt;Proxy&gt;&gt;"]
        OBL -->|"owns"| SIG
        OBL -->|"tracks"| PROXYSET
    end
    
    PROXY -.->|"weak_ptr for tracking"| OBS
    SIG -->|"calls through slot"| PROXY
    PROXYSET -.->|"shared_ptr keeps alive"| PROXY
    
    note1["Proxy allows safe<br/>garbage collection"]
    note2["Signal provides<br/>thread-safe dispatch"]
    
    PROXY -.- note1
    SIG -.- note2
```

**Key Features:**
- Proxy objects mediate between observer and observable
- Weak pointers allow observers to be garbage collected safely
- Signals automatically disconnect when proxies are destroyed
- Supports multi-threaded environments (JVM/.NET use case)

**Sources:** [ql/patterns/observable.hpp:273-593](), [ql/patterns/observable.cpp:94-211]()

### Deferred Updates in Thread-Safe Mode

The thread-safe implementation also supports deferred updates:

1. `disableUpdates(true)` sets atomic flag
2. Notifications collect proxies in a `set<weak_ptr<Proxy>>`
3. `enableUpdates()` locks mutex, calls all valid proxies once
4. Weak pointers allow safe garbage collection during deferral

**Sources:** [ql/patterns/observable.hpp:408-486](), [test-suite/observable.cpp:222-270]()

---

## Usage Patterns in QuantLib

### Term Structure Bootstrapping

Piecewise yield curves use the observer pattern extensively:

1. **Input**: Rate helpers observe market quotes
2. **Curve Construction**: Curve observes rate helpers
3. **Output**: Indices and instruments observe the curve

When a quote changes:
- Helper recalculates its implied rate
- Curve is notified → invalidates cached discount factors
- Curve notifies dependents (indices, instruments)
- Instruments recalculate when accessed

```mermaid
graph LR
    subgraph "Market Data"
        Q1["Quote: 4.5%"]
        Q2["Quote: 5.0%"]
    end
    
    subgraph "Rate Helpers (Observers + Observables)"
        H1["DepositHelper"]
        H2["SwapHelper"]
    end
    
    subgraph "Term Structure (LazyObject)"
        PWC["PiecewiseYieldCurve<br/>calculated_=false initially"]
    end
    
    subgraph "Instruments (LazyObject)"
        S["VanillaSwap<br/>calculated_=false initially"]
    end
    
    Q1 -->|observed by| H1
    Q2 -->|observed by| H2
    H1 -->|observed by| PWC
    H2 -->|observed by| PWC
    PWC -->|observed by| S
    
    style PWC fill:#e1f5ff
    style S fill:#ffe1e1
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:349-562]()

### Multi-Curve Dependencies

The `MultiCurve` class manages circular dependencies between curves using the observer pattern:

1. Create `RelinkableHandle` for each curve
2. Build curves that reference each other via handles (circular dependency)
3. Add curves to `MultiCurve` which:
   - Links internal handles (without ownership/observability to break cycles)
   - Returns external handles (with shared ownership)
   - Implements `Observer::update()` to coordinate recalculation

When a market input changes:
- All affected curves are invalidated
- `MultiCurve` receives `update()` call
- It calls `update()` on all member curves
- Bootstrap optimization runs to find consistent solution

**Sources:** [ql/termstructures/multicurve.hpp:79-104](), [ql/termstructures/multicurve.cpp:73-77]()

### Instrument Pricing

Instruments like `VanillaSwap`, `AsianOption` inherit from `LazyObject`:

- Observe term structures, volatility surfaces via handles
- Cache NPV, greeks, and other results
- Invalidate cache when market data changes
- Recalculate on next access

**Example**: Asian option observing underlying process:

```cpp
// ContinuousArithmeticAsianLevyEngine constructor
ContinuousArithmeticAsianLevyEngine::ContinuousArithmeticAsianLevyEngine(
    ext::shared_ptr<GeneralizedBlackScholesProcess> process,
    Handle<Quote> currentAverage)
: process_(std::move(process)), 
  currentAverage_(std::move(currentAverage)) {
    registerWith(process_);           // Observe process
    registerWith(currentAverage_);     // Observe current average
}
```

When spot price, rates, or volatility change:
- Process notifies engine
- Engine invalidates its cached results
- Engine notifies option instrument
- Option invalidates its NPV cache

**Sources:** [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp:30-46]()

---

## Configuration Options

### Compile-Time Flags

**`QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN`**:
- Enables thread-safe implementation using Boost.Signals2
- Requires Boost >= 1.58
- Adds dependency on pthread library
- Configured via `./configure --enable-thread-safe-observer-pattern`

**`QL_FASTER_LAZY_OBJECTS`**:
- Changes default notification forwarding to "first only"
- Reduces notification overhead significantly
- May miss some updates if observers are added dynamically
- Defined at compile time, affects all `LazyObject` instances

**`QL_THROW_IN_CYCLES`**:
- Makes `LazyObject::update()` throw on recursive notification loops
- Helps detect circular dependencies during development
- Without this flag, recursive calls silently return

**Sources:** [ql/patterns/observable.hpp:54](), [ql/patterns/lazyobject.hpp:178-182](), [acinclude.m4:79-95]()

### Run-Time Configuration

**Global Defaults** via `LazyObject::Defaults::instance()`:

```cpp
// Set all future LazyObjects to forward first notification only
LazyObject::Defaults::instance().forwardFirstNotificationOnly();

// Set all future LazyObjects to always forward
LazyObject::Defaults::instance().alwaysForwardNotifications();
```

**Per-Object Configuration**:

```cpp
ext::shared_ptr<Instrument> instrument = ...;
instrument->forwardFirstNotificationOnly();  // Override global default
```

**Global Update Control** via `ObservableSettings::instance()`:

```cpp
// Batch mode: disable updates during setup
ObservableSettings::instance().disableUpdates(false);
// ... change many quotes ...
ObservableSettings::instance().enableUpdates();

// Deferred mode: queue updates, notify once
ObservableSettings::instance().disableUpdates(true);
// ... change many quotes ...
ObservableSettings::instance().enableUpdates();  // Single notification wave
```

**Sources:** [ql/patterns/lazyobject.hpp:149-183](), [test-suite/observable.cpp:136-186]()

---

## Testing and Validation

### Test Coverage

The observer pattern has comprehensive test coverage:

**`test-suite/observable.cpp`**:
- `testObservableSettings()`: Verifies disable/defer/enable semantics
- `testAsyncGarbagCollector()`: Thread-safe garbage collection (thread-safe mode only)
- `testMultiThreadingGlobalSettings()`: Concurrent updates with deferred mode
- `testDeepUpdate()`: Nested observer updates when notifications disabled
- `testEmptyObserverList()`: Edge case handling
- `testAddAndDeleteObserverDuringNotifyObservers()`: Dynamic observer changes

**`test-suite/lazyobject.cpp`**:
- `testDiscardingNotifications()`: Forward-first-only behavior
- `testForwardingNotifications()`: Always-forward behavior
- `testNotificationLoop()`: Recursive notification handling
- Default configuration testing

**`test-suite/piecewiseyieldcurve.cpp`**:
- `testObservability()`: Yield curve observability with market data changes
- `testLiborFixing()`: Index fixing changes trigger updates
- Integration testing of the pattern in real term structure contexts

**Sources:** [test-suite/observable.cpp:1-420](), [test-suite/lazyobject.cpp:1-205](), [test-suite/piecewiseyieldcurve.cpp:830-934]()

### Validation Patterns

Common test pattern for observability:

```
1. Create observable object
2. Create observer (often a Flag)
3. Register observer with observable
4. Trigger change
5. Assert observer was notified (flag is up)
6. Assert cached values were invalidated
7. Assert recalculation produces new results
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:842-859](), [test-suite/observable.cpp:143-151]()

---

## Performance Considerations

### Notification Overhead

The observer pattern introduces overhead:

- Each `notifyObservers()` iterates all observers
- Each observer's `update()` may trigger further notifications (cascading)
- Deep dependency graphs can result in many notifications for one quote change

**Mitigation strategies:**

1. **Deferred updates**: Change multiple quotes, notify once
2. **Forward-first-only**: Reduce redundant notifications after invalidation
3. **Freeze objects**: Temporarily suspend recalculation during setup
4. **Batch operations**: Disable updates during bulk changes

**Sources:** [ql/patterns/lazyobject.hpp:101-128](), [ql/patterns/observable.hpp:92-99]()

### Lazy Calculation Benefits

Despite notification overhead, lazy calculation provides benefits:

- **Avoid unnecessary work**: Only recalculate when results are accessed
- **Cache results**: Expensive calculations cached until invalidated
- **Batch invalidation**: Multiple changes → single recalculation on access
- **Transparent**: Client code doesn't manage staleness explicitly

**Typical scenario**:
1. Change 10 market quotes (10 notifications cascading through graph)
2. Each dependent object invalidates its cache (cheap)
3. Client requests one NPV (triggers one expensive recalculation)
4. Result: 10 changes → 1 calculation instead of 10 calculations

**Sources:** [ql/patterns/lazyobject.hpp:77-98]()

---

## Key Takeaways

The Observable/Observer pattern in QuantLib provides:

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| **Automatic updates** | `Observable::notifyObservers()` | Changes propagate without manual tracking |
| **Lazy recalculation** | `LazyObject::calculate()` | Expensive work deferred until needed |
| **Caching** | `LazyObject::calculated_` flag | Results reused until invalidated |
| **Batch operations** | `ObservableSettings::disableUpdates()` | Efficient multi-quote changes |
| **Flexible forwarding** | Forward-first vs. always-forward | Performance vs. safety trade-off |
| **Thread safety** | Boost.Signals2 mode | Concurrent access support |
| **Cycle protection** | `updating_` flag | Prevents infinite recursion |
| **Memory safety** | Weak pointers in thread-safe mode | Safe garbage collection |

**Critical Design Decisions:**

- Observables hold raw pointers, observers hold shared pointers → avoids circular ownership
- `LazyObject` is both observer and observable → chains calculations
- Handles add indirection layer → enables relinking without breaking dependents
- Two implementations (thread-safe/non-thread-safe) → different performance/safety profiles

**Sources:** [ql/patterns/observable.hpp:61-594](), [ql/patterns/lazyobject.hpp:32-277]()

---

# Page: Library Architecture

# Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acinclude.m4](acinclude.m4)
- [ql/instruments/asianoption.cpp](ql/instruments/asianoption.cpp)
- [ql/instruments/asianoption.hpp](ql/instruments/asianoption.hpp)
- [ql/patterns/lazyobject.hpp](ql/patterns/lazyobject.hpp)
- [ql/patterns/observable.cpp](ql/patterns/observable.cpp)
- [ql/patterns/observable.hpp](ql/patterns/observable.hpp)
- [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp](ql/pricingengines/asian/analytic_cont_geom_av_price.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp)
- [ql/quantlib.hpp](ql/quantlib.hpp)
- [ql/shared_ptr.hpp](ql/shared_ptr.hpp)
- [ql/termstructures/globalbootstrap.cpp](ql/termstructures/globalbootstrap.cpp)
- [ql/termstructures/multicurve.cpp](ql/termstructures/multicurve.cpp)
- [ql/termstructures/multicurve.hpp](ql/termstructures/multicurve.hpp)
- [quantlib-config.in](quantlib-config.in)
- [quantlib.pc.in](quantlib.pc.in)
- [test-suite/lazyobject.cpp](test-suite/lazyobject.cpp)
- [test-suite/observable.cpp](test-suite/observable.cpp)
- [test-suite/piecewiseyieldcurve.cpp](test-suite/piecewiseyieldcurve.cpp)

</details>



## Purpose and Scope

This page documents the overall architectural design of QuantLib, explaining how the library is structured, organized, and how its components interact. It covers the high-level organization principles, key architectural patterns, and design decisions that shape the library's implementation.

For detailed information about specific aspects of the architecture:
- Module organization and header file structure: see [Module Organization and Headers](#3.1)
- Design pattern implementations and idioms: see [Design Patterns and Idioms](#3.2)
- Build system configuration: see [Building and Configuration](#4)
- Observable pattern details: see [Observable Pattern and Reactive Design](#2.6)

## Layered Architecture

QuantLib is organized into four primary architectural layers that separate concerns and manage dependencies:

```mermaid
graph TB
    subgraph "Layer 4: Development Infrastructure"
        BUILD["Build Systems<br/>configure.ac, CMakeLists.txt<br/>Visual Studio projects"]
        CI["CI/CD Pipelines<br/>GitHub Actions workflows"]
        DOC["Documentation<br/>Doxygen configuration"]
    end
    
    subgraph "Layer 3: Testing & Validation"
        TESTSUITE["Test Suite<br/>test-suite/quantlibtestsuite.cpp"]
        UNITTESTS["Unit Tests<br/>180+ test files"]
        BENCHMARK["Benchmarks<br/>quantlibbenchmark.cpp"]
        EXAMPLES["Examples<br/>20+ example programs"]
    end
    
    subgraph "Layer 2: Core Financial Library"
        AGGREGATE["Aggregate Header<br/>ql/quantlib.hpp"]
        INSTRUMENTS["Financial Instruments<br/>ql/instruments/"]
        TERMSTRUCT["Term Structures<br/>ql/termstructures/"]
        PRICING["Pricing Engines<br/>ql/pricingengines/"]
        MODELS["Market Models<br/>ql/models/"]
        CASHFLOWS["Cash Flows<br/>ql/cashflows/"]
    end
    
    subgraph "Layer 1: Foundation"
        PATTERNS["Design Patterns<br/>ql/patterns/"]
        MATH["Mathematics<br/>ql/math/"]
        TIME["Time & Calendars<br/>ql/time/"]
        UTILITIES["Utilities<br/>ql/utilities/"]
    end
    
    BUILD --> AGGREGATE
    CI --> TESTSUITE
    DOC --> AGGREGATE
    
    TESTSUITE --> UNITTESTS
    UNITTESTS -.validates.-> INSTRUMENTS
    UNITTESTS -.validates.-> TERMSTRUCT
    
    AGGREGATE --> INSTRUMENTS
    AGGREGATE --> TERMSTRUCT
    AGGREGATE --> PRICING
    AGGREGATE --> MODELS
    AGGREGATE --> CASHFLOWS
    
    INSTRUMENTS --> PATTERNS
    TERMSTRUCT --> PATTERNS
    PRICING --> MATH
    MODELS --> MATH
    CASHFLOWS --> TIME
    
    PATTERNS --> UTILITIES
    MATH --> UTILITIES
    TIME --> UTILITIES
```

**Sources:** [ql/quantlib.hpp:1-59](), [test-suite/piecewiseyieldcurve.cpp:1-100]()

### Layer 1: Foundation

The foundation layer provides generic, reusable components that have no dependencies on financial domain concepts:

- **Design Patterns** ([ql/patterns/]()): Observable/Observer, LazyObject, Singleton
- **Mathematics** ([ql/math/]()): Interpolation, optimization, integration, random numbers
- **Time Infrastructure** ([ql/time/]()): Calendars, day counters, schedule generation
- **Utilities** ([ql/utilities/]()): Error handling, data formatters, null values

### Layer 2: Core Financial Library

The financial modeling layer implements domain-specific functionality:

- **Instruments** ([ql/instruments/]()): Options, bonds, swaps, and other financial contracts
- **Term Structures** ([ql/termstructures/]()): Yield curves, volatility surfaces, bootstrapping
- **Pricing Engines** ([ql/pricingengines/]()): Analytic, finite difference, Monte Carlo engines
- **Market Models** ([ql/models/]()): LIBOR market model, calibration algorithms
- **Cash Flows** ([ql/cashflows/]()): Coupon types, overnight indexed coupons

**Sources:** [ql/quantlib.hpp:43-58]()

### Layer 3: Testing & Validation

The testing layer ensures correctness and performance:

- **Test Suite** ([test-suite/quantlibtestsuite.cpp]()): Main entry point with fixture hierarchy
- **Unit Tests** ([test-suite/]()): Comprehensive tests for all components
- **Benchmarks** ([test-suite/quantlibbenchmark.cpp]()): Performance measurement
- **Examples** ([Examples/]()): Practical usage demonstrations

**Sources:** [test-suite/piecewiseyieldcurve.cpp:78-80]()

### Layer 4: Development Infrastructure

The infrastructure layer supports the development process:

- **Build Systems**: Autotools, CMake, Visual Studio projects
- **CI/CD**: GitHub Actions workflows for multiple platforms and compilers
- **Documentation**: Doxygen-based API documentation generation

**Sources:** [acinclude.m4:1-235](), [quantlib-config.in:1-54]()

## Reactive Architecture

QuantLib employs a reactive architecture based on the Observable/Observer pattern, enabling automatic recalculation when market data changes. This is a fundamental architectural decision that affects how all components interact.

```mermaid
graph TB
    subgraph "Observable Layer"
        QUOTE["SimpleQuote<br/>Market data"]
        TERMSTRUCT["YieldTermStructure<br/>Observable"]
        VOLCURVE["VolatilityTermStructure<br/>Observable"]
    end
    
    subgraph "Observer Layer"
        INSTRUMENT["Instrument<br/>Observer + Observable"]
        PRICER["PricingEngine<br/>Observer"]
        HELPER["BootstrapHelper<br/>Observer"]
    end
    
    subgraph "Lazy Calculation Layer"
        LAZYOBJ["LazyObject<br/>Deferred calculation"]
        CACHE["Calculation Cache<br/>calculated_ flag"]
    end
    
    QUOTE -->|"notifyObservers()"| TERMSTRUCT
    QUOTE -->|"notifyObservers()"| VOLCURVE
    TERMSTRUCT -->|"notifyObservers()"| INSTRUMENT
    TERMSTRUCT -->|"notifyObservers()"| HELPER
    VOLCURVE -->|"notifyObservers()"| PRICER
    
    INSTRUMENT -.inherits.-> LAZYOBJ
    LAZYOBJ -.manages.-> CACHE
    
    PRICER -->|"registerWith()"| VOLCURVE
    INSTRUMENT -->|"registerWith()"| TERMSTRUCT
    HELPER -->|"registerWith()"| QUOTE
```

**Sources:** [ql/patterns/observable.hpp:54-271](), [ql/patterns/lazyobject.hpp:32-183]()

### Observable Pattern Implementation

The library provides two implementations of the Observable/Observer pattern:

1. **Single-threaded** (default): Uses raw pointers and `std::set` for observer registration
2. **Thread-safe** (optional): Uses `boost::signals2` and `std::recursive_mutex` for thread safety

The pattern is implemented in [ql/patterns/observable.hpp:54-594]() with compile-time selection via `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN`.

**Key Classes:**
- `Observable`: Base class for objects that notify changes
- `Observer`: Base class for objects that receive notifications
- `ObservableSettings`: Singleton controlling global notification behavior

**Sources:** [ql/patterns/observable.hpp:63-85](), [ql/patterns/observable.cpp:24-93]()

### LazyObject Pattern

The `LazyObject` class implements deferred calculation with result caching:

```mermaid
graph LR
    subgraph "LazyObject State Machine"
        UNCALC["Uncalculated<br/>calculated_=false"]
        CALC["Calculated<br/>calculated_=true"]
        FROZEN["Frozen<br/>frozen_=true"]
    end
    
    UNCALC -->|"calculate()"| CALC
    CALC -->|"update() notification"| UNCALC
    CALC -->|"freeze()"| FROZEN
    FROZEN -->|"unfreeze()"| UNCALC
    UNCALC -->|"freeze()"| FROZEN
```

**Notification Modes:**
- `forwardFirstNotificationOnly()`: Forwards only the first notification after calculation (faster, default)
- `alwaysForwardNotifications()`: Forwards all notifications (safer but slower)

**Sources:** [ql/patterns/lazyobject.hpp:32-147](), [test-suite/lazyobject.cpp:46-77]()

## Memory Management Strategy

QuantLib uses smart pointers extensively to manage object lifetimes and dependencies, with an abstraction layer to support both `std::shared_ptr` and `boost::shared_ptr`.

```mermaid
graph TB
    subgraph "Smart Pointer Abstraction"
        SHARED_PTR["ql/shared_ptr.hpp<br/>ext::shared_ptr&lt;T&gt;"]
        STD["std::shared_ptr<br/>QL_USE_STD_SHARED_PTR"]
        BOOST["boost::shared_ptr<br/>Default"]
    end
    
    subgraph "Handle System"
        HANDLE["Handle&lt;T&gt;<br/>Observable reference"]
        RELINKABLE["RelinkableHandle&lt;T&gt;<br/>Rebindable reference"]
        NULLDELETER["null_deleter<br/>Ownership removal"]
    end
    
    subgraph "Usage Pattern"
        OWNER["Owning Reference<br/>shared_ptr&lt;T&gt;"]
        OBSERVER_REF["Observing Reference<br/>Handle&lt;T&gt;"]
    end
    
    SHARED_PTR -.config.-> STD
    SHARED_PTR -.config.-> BOOST
    
    HANDLE -.wraps.-> SHARED_PTR
    RELINKABLE -.extends.-> HANDLE
    
    OWNER -.provides.-> OBSERVER_REF
    OBSERVER_REF -.uses.-> HANDLE
```

**Sources:** [ql/shared_ptr.hpp:1-60]()

### Smart Pointer Types

The library defines smart pointer types in the `QuantLib::ext` namespace:

| Type | Purpose | Configurable |
|------|---------|--------------|
| `ext::shared_ptr<T>` | Shared ownership | Yes (`QL_USE_STD_SHARED_PTR`) |
| `ext::weak_ptr<T>` | Non-owning reference | Yes |
| `ext::make_shared<T>` | Construction helper | Yes |
| `ext::enable_shared_from_this<T>` | Self-reference capability | Yes |

**Sources:** [ql/shared_ptr.hpp:37-55]()

### Handle System

The `Handle<T>` class provides observable references to objects:

- Holds a `shared_ptr` to the object
- Implements `Observer` to receive notifications
- Allows querying whether the referenced object is empty or valid
- `RelinkableHandle<T>` allows changing the referenced object dynamically

**Common Pattern:**
```cpp
// Instrument holds Handle to YieldTermStructure
Handle<YieldTermStructure> yts(...);
// Instrument registers as observer of yts
instrument.registerWith(yts);
```

**Sources:** [ql/handle.hpp]() (referenced but not in provided files)

### Multi-Curve Ownership Pattern

The `MultiCurve` class demonstrates a sophisticated ownership pattern for handling circular dependencies:

```mermaid
graph TB
    subgraph "MultiCurve Architecture"
        MC["MultiCurve<br/>Observer + shared_from_this"]
        INTERNAL["RelinkableHandle&lt;YTS&gt;<br/>Internal reference"]
        EXTERNAL["Handle&lt;YTS&gt;<br/>External reference"]
    end
    
    subgraph "Curve Objects"
        CURVE1["YieldTermStructure<br/>Bootstrapped curve"]
        CURVE2["YieldTermStructure<br/>Spread curve"]
    end
    
    INTERNAL -.links to.-> CURVE1
    INTERNAL -.no ownership.-> NULL_DELETER["null_deleter<br/>No destruction"]
    
    EXTERNAL -.shared ownership.-> MC
    EXTERNAL -.pointer to.-> CURVE1
    
    MC -.owns.-> CURVE1
    MC -.owns.-> CURVE2
    
    CURVE1 -.references.-> INTERNAL
    CURVE2 -.references.-> INTERNAL
```

**Key Techniques:**
1. **Internal handles** use `null_deleter` to avoid circular shared_ptr ownership
2. **External handles** share ownership with `MultiCurve` to keep curves alive
3. `MultiCurve` inherits `enable_shared_from_this` to create external handles with shared ownership

**Sources:** [ql/termstructures/multicurve.hpp:79-104](), [ql/termstructures/multicurve.cpp:55-71]()

## Template-Based Design

QuantLib makes extensive use of C++ templates to achieve compile-time polymorphism and type safety while maintaining performance.

### Template Traits Pattern

Yield curves use trait-based templates for interpolation and bootstrapping:

```cpp
// Template parameters control behavior
template <class Traits, class Interpolator, 
          template<class> class Bootstrap = IterativeBootstrap>
class PiecewiseYieldCurve;

// Traits define what quantity is interpolated
struct Discount;  // Interpolate discount factors
struct ZeroYield; // Interpolate zero rates
struct ForwardRate; // Interpolate forward rates

// Interpolators define the mathematical method
class Linear;
class LogLinear;
class Cubic;
class ConvexMonotone;

// Bootstrap methods define the algorithm
template<class C> class IterativeBootstrap;
template<class C> class GlobalBootstrap;
template<class C> class LocalBootstrap;
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:349-358](), [test-suite/piecewiseyieldcurve.cpp:674-705]()

### Compile-Time Configuration

The library uses preprocessor directives to enable optional features:

| Macro | Effect | Default |
|-------|--------|---------|
| `QL_USE_STD_SHARED_PTR` | Use `std::shared_ptr` instead of `boost::shared_ptr` | Off |
| `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` | Enable thread-safe Observable/Observer | Off |
| `QL_FASTER_LAZY_OBJECTS` | Forward only first notification in LazyObject | Off |
| `QL_THROW_IN_CYCLES` | Throw exception on notification cycles | Off |

**Sources:** [ql/patterns/observable.hpp:54](), [ql/patterns/lazyobject.hpp:178-182](), [test-suite/lazyobject.cpp:179-194]()

## Package Organization

The library is organized into logical packages under the `ql/` directory:

```mermaid
graph TB
    subgraph "ql/ Package Structure"
        ROOT["ql/quantlib.hpp<br/>Aggregate header"]
        
        PATTERNS["ql/patterns/<br/>Design patterns"]
        MATH["ql/math/<br/>Numerical methods"]
        TIME["ql/time/<br/>Dates and calendars"]
        
        INSTRUMENTS["ql/instruments/<br/>Financial contracts"]
        TERMSTRUCT["ql/termstructures/<br/>Market curves"]
        CASHFLOWS["ql/cashflows/<br/>Payment streams"]
        PRICING["ql/pricingengines/<br/>Valuation methods"]
        MODELS["ql/models/<br/>Market models"]
        
        PROCESSES["ql/processes/<br/>Stochastic processes"]
        METHODS["ql/methods/<br/>Numerical methods"]
        QUOTES["ql/quotes/<br/>Market quotes"]
        INDEXES["ql/indexes/<br/>Rate indices"]
    end
    
    ROOT --> PATTERNS
    ROOT --> MATH
    ROOT --> TIME
    ROOT --> INSTRUMENTS
    ROOT --> TERMSTRUCT
    ROOT --> CASHFLOWS
    ROOT --> PRICING
    ROOT --> MODELS
    ROOT --> PROCESSES
    ROOT --> METHODS
    ROOT --> QUOTES
    ROOT --> INDEXES
```

**Sources:** [ql/quantlib.hpp:1-59]()

### Header Aggregation

Each package contains an `all.hpp` header that includes all headers in that package:

- `ql/cashflows/all.hpp` - All cash flow types
- `ql/instruments/all.hpp` - All instrument types
- `ql/pricingengines/all.hpp` - All pricing engines
- `ql/termstructures/all.hpp` - All term structure types

The top-level `ql/quantlib.hpp` includes all package-level aggregate headers, providing a single-include convenience header for users.

**Sources:** [ql/quantlib.hpp:43-58]()

## Instrument Architecture

Financial instruments follow a common architectural pattern separating specification from valuation:

```mermaid
graph TB
    subgraph "Instrument Hierarchy"
        INSTRUMENT["Instrument<br/>Base class<br/>LazyObject + Observable"]
        OPTION["Option<br/>Base for options"]
        ASIANOPTION["AsianOption<br/>Specific instrument"]
        DISCRASIA["DiscreteAveragingAsianOption<br/>Concrete type"]
        CONTASIA["ContinuousAveragingAsianOption<br/>Concrete type"]
    end
    
    subgraph "Arguments and Results"
        ARGS["arguments<br/>Contract specification"]
        RESULTS["results<br/>Calculated values"]
    end
    
    subgraph "Pricing Engine"
        ENGINE["PricingEngine<br/>Abstract interface"]
        ANALYTICENGINE["AnalyticEngine<br/>Concrete implementation"]
        MCENGINE["MonteCarloEngine<br/>Concrete implementation"]
    end
    
    INSTRUMENT -.base.-> OPTION
    OPTION -.base.-> ASIANOPTION
    ASIANOPTION -.base.-> DISCRASIA
    ASIANOPTION -.base.-> CONTASIA
    
    DISCRASIA -->|"setupArguments()"| ARGS
    ENGINE -->|"calculate()"| RESULTS
    DISCRASIA -.setPricingEngine.-> ENGINE
    
    ENGINE -.implements.-> ANALYTICENGINE
    ENGINE -.implements.-> MCENGINE
```

**Sources:** [ql/instruments/asianoption.hpp:39-148](), [ql/instruments/asianoption.cpp:30-181]()

### Separation of Concerns

Instruments are separated into three components:

1. **Instrument Class**: Defines the contract specification (strike, expiry, averaging dates)
2. **Arguments**: Passed from instrument to engine containing contract details
3. **Pricing Engine**: Implements the valuation algorithm, populates results

**Example: DiscreteAveragingAsianOption**

- Contract: [ql/instruments/asianoption.hpp:71-112]()
- Arguments: [ql/instruments/asianoption.hpp:115-126]()
- Setup: [ql/instruments/asianoption.cpp:65-116]()
- Engine interface: [ql/instruments/asianoption.hpp:140-142]()

This separation allows:
- Multiple pricing engines for the same instrument
- Engines to be swapped at runtime via `setPricingEngine()`
- Clean separation of contract specification from valuation logic

**Sources:** [ql/instruments/asianoption.hpp:71-142](), [ql/instruments/asianoption.cpp:30-116]()

## Bootstrap Architecture

Term structure bootstrapping uses a layered architecture supporting multiple algorithms:

```mermaid
graph TB
    subgraph "Curve Construction"
        PIECEWISE["PiecewiseYieldCurve&lt;T,I,B&gt;<br/>Template-based curve"]
        TRAITS["Traits&lt;T&gt;<br/>Discount/Zero/Forward"]
        INTERPOLATOR["Interpolator&lt;I&gt;<br/>Linear/Cubic/etc"]
        BOOTSTRAP["Bootstrap&lt;B&gt;<br/>Algorithm"]
    end
    
    subgraph "Bootstrap Algorithms"
        ITERATIVE["IterativeBootstrap<br/>Sequential solving"]
        GLOBAL["GlobalBootstrap<br/>Simultaneous solving"]
        LOCAL["LocalBootstrap<br/>Local optimization"]
    end
    
    subgraph "Multi-Curve Support"
        MULTICURVE["MultiCurve<br/>Circular dependencies"]
        CONTRIBUTOR["MultiCurveBootstrapContributor<br/>Interface"]
        MULTIBOOTSTRAP["MultiCurveBootstrap<br/>Optimizer-based"]
    end
    
    PIECEWISE -.uses.-> TRAITS
    PIECEWISE -.uses.-> INTERPOLATOR
    PIECEWISE -.uses.-> BOOTSTRAP
    
    BOOTSTRAP -.implements.-> ITERATIVE
    BOOTSTRAP -.implements.-> GLOBAL
    BOOTSTRAP -.implements.-> LOCAL
    
    PIECEWISE -.implements.-> CONTRIBUTOR
    MULTICURVE -.manages.-> MULTIBOOTSTRAP
    MULTIBOOTSTRAP -.coordinates.-> CONTRIBUTOR
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:349-358](), [ql/termstructures/globalbootstrap.cpp:26-118](), [ql/termstructures/multicurve.hpp:36-107]()

### Bootstrap Strategies

1. **IterativeBootstrap**: Solves pillars sequentially, each pillar independently
2. **GlobalBootstrap**: Solves all pillars simultaneously using optimization
3. **LocalBootstrap**: Optimizes locally around each pillar
4. **MultiCurveBootstrap**: Coordinates multiple interdependent curves using global optimization

**Multi-Curve Pattern:**
The `MultiCurve` class allows constructing curves with circular dependencies:
- Creates internal handles with `null_deleter` to break ownership cycles
- Uses `MultiCurveBootstrap` to coordinate simultaneous solving
- Provides external handles that share ownership with `MultiCurve` instance

**Sources:** [ql/termstructures/multicurve.hpp:41-78](), [ql/termstructures/multicurve.cpp:25-78](), [ql/termstructures/globalbootstrap.cpp:41-116]()

## Configuration and Portability

QuantLib maintains portability across platforms and compilers through a multi-layered configuration system:

### Build System Abstraction

```mermaid
graph LR
    subgraph "Platform Entry Points"
        AUTOTOOLS["Autotools<br/>configure.ac"]
        CMAKE["CMake<br/>CMakeLists.txt"]
        VCXPROJ["Visual Studio<br/>.vcxproj"]
    end
    
    subgraph "Configuration Detection"
        CPP17["QL_CHECK_CPP17"]
        BOOST["QL_CHECK_BOOST"]
        THREADING["QL_CHECK_BOOST_SIGNALS2"]
    end
    
    subgraph "Generated Config"
        QLDEFINES["ql/qldefines.hpp<br/>Feature macros"]
        PKGCONFIG["quantlib.pc<br/>pkg-config"]
        QLCONFIG["quantlib-config<br/>Shell script"]
    end
    
    AUTOTOOLS --> CPP17
    AUTOTOOLS --> BOOST
    AUTOTOOLS --> THREADING
    
    CPP17 --> QLDEFINES
    BOOST --> QLDEFINES
    THREADING --> QLDEFINES
    
    QLDEFINES --> PKGCONFIG
    QLDEFINES --> QLCONFIG
```

**Sources:** [acinclude.m4:1-235](), [quantlib-config.in:1-54](), [quantlib.pc.in:1-11]()

### Feature Detection

The Autotools build system includes macros for detecting capabilities:

- `QL_CHECK_CPP17`: Detects C++17 support, adds `-std=c++17` if needed ([acinclude.m4:2-22]())
- `QL_CHECK_BOOST_DEVEL`: Verifies Boost headers are available ([acinclude.m4:43-59]())
- `QL_CHECK_BOOST_VERSION`: Ensures Boost >= 1.48 ([acinclude.m4:61-77]())
- `QL_CHECK_BOOST_UNIT_TEST`: Detects Boost.Test framework ([acinclude.m4:115-145]())
- `QL_CHECK_BOOST_SIGNALS2`: Verifies signals2 for thread-safe observer ([acinclude.m4:147-182]())

**Sources:** [acinclude.m4:1-235]()

### Client Configuration

Client applications query build configuration via:

1. **Shell script** (`quantlib-config --cflags --libs`): Returns compiler and linker flags
2. **pkg-config** (`pkg-config --cflags --libs QuantLib`): Standard package query interface

Both provide:
- Include paths (`-I@includedir@`)
- Library paths (`-L@libdir@ -lQuantLib`)
- Required flags (`@OPENMP_CXXFLAGS@ @PTHREAD_CXXFLAGS@ @CPP17_CXXFLAGS@`)

**Sources:** [quantlib-config.in:41-46](), [quantlib.pc.in:9-10]()

## Testing Architecture Integration

The test suite validates the library architecture through comprehensive unit tests:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        MAIN["quantlibtestsuite.cpp<br/>Entry point"]
        GLOBAL["QuantLibGlobalFixture<br/>One-time setup"]
        TOPLEVEL["TopLevelFixture<br/>Per-suite setup"]
    end
    
    subgraph "Architecture Tests"
        OBS_TEST["observable.cpp<br/>Observer pattern tests"]
        LAZY_TEST["lazyobject.cpp<br/>LazyObject tests"]
        CURVE_TEST["piecewiseyieldcurve.cpp<br/>Bootstrap tests"]
    end
    
    subgraph "Validation Methods"
        NOTIFICATION["Notification counting<br/>UpdateCounter"]
        STATE["State verification<br/>Flag::isUp()"]
        CONSISTENCY["Repricing consistency<br/>testCurveConsistency()"]
    end
    
    MAIN --> GLOBAL
    GLOBAL --> TOPLEVEL
    TOPLEVEL --> OBS_TEST
    TOPLEVEL --> LAZY_TEST
    TOPLEVEL --> CURVE_TEST
    
    OBS_TEST --> NOTIFICATION
    LAZY_TEST --> STATE
    CURVE_TEST --> CONSISTENCY
```

**Sources:** [test-suite/observable.cpp:54-62](), [test-suite/lazyobject.cpp:33-43](), [test-suite/piecewiseyieldcurve.cpp:349-562]()

### Observer Pattern Validation

Tests verify notification behavior under various scenarios:
- **Basic notifications**: [test-suite/observable.cpp:136-186]()
- **Deferred updates**: [test-suite/observable.cpp:163-171]()
- **Garbage collection**: [test-suite/observable.cpp:191-220]() (thread-safe mode)
- **Deep update propagation**: [test-suite/observable.cpp:273-309]()

### LazyObject Validation

Tests verify calculation caching and notification modes:
- **Discarding notifications**: [test-suite/lazyobject.cpp:46-77]()
- **Forwarding notifications**: [test-suite/lazyobject.cpp:110-134]()
- **Default behavior**: [test-suite/lazyobject.cpp:79-108]()
- **Notification loops**: [test-suite/lazyobject.cpp:162-200]()

### Bootstrap Validation

Tests verify curve construction for various interpolation and bootstrap methods:
- **Template instantiation**: [test-suite/piecewiseyieldcurve.cpp:349-358]()
- **Consistency checks**: [test-suite/piecewiseyieldcurve.cpp:362-437]()
- **Observability**: [test-suite/piecewiseyieldcurve.cpp:830-873]()

**Sources:** [test-suite/observable.cpp:1-420](), [test-suite/lazyobject.cpp:1-205](), [test-suite/piecewiseyieldcurve.cpp:349-873]()

---

# Page: Module Organization and Headers

# Module Organization and Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ql/quantlib.hpp](ql/quantlib.hpp)

</details>



## Purpose and Scope

This document explains how QuantLib is organized into modules and how the header file system is structured. It covers:

- The hierarchical package structure organizing the library into functional domains
- The aggregate header pattern with `ql/quantlib.hpp` as the top-level convenience header
- Module-level `all.hpp` headers that provide convenient access to entire subsystems
- Root-level header files defining core types and abstractions
- Guidelines for header inclusion in client code and within the library itself

For information about the design patterns and idioms used throughout these modules, see [Design Patterns and Idioms](#3.2). For build system configuration that affects header installation and visibility, see [Build Systems](#4.1).

## Library Package Structure

QuantLib is organized into a hierarchical module structure where each directory under `ql/` represents a cohesive functional domain. The library uses a consistent naming convention where each module provides an aggregate `all.hpp` header for convenient inclusion of all components within that module.

### Module Hierarchy

```mermaid
graph TB
    QL["ql/"]
    
    CASHFLOWS["ql/cashflows/"]
    CURRENCIES["ql/currencies/"]
    EXPERIMENTAL["ql/experimental/"]
    INDEXES["ql/indexes/"]
    INSTRUMENTS["ql/instruments/"]
    LEGACY["ql/legacy/"]
    MATH["ql/math/"]
    METHODS["ql/methods/"]
    MODELS["ql/models/"]
    PATTERNS["ql/patterns/"]
    PRICINGENGINES["ql/pricingengines/"]
    PROCESSES["ql/processes/"]
    QUOTES["ql/quotes/"]
    TERMSTRUCTURES["ql/termstructures/"]
    TIME["ql/time/"]
    UTILITIES["ql/utilities/"]
    
    QL --> CASHFLOWS
    QL --> CURRENCIES
    QL --> EXPERIMENTAL
    QL --> INDEXES
    QL --> INSTRUMENTS
    QL --> LEGACY
    QL --> MATH
    QL --> METHODS
    QL --> MODELS
    QL --> PATTERNS
    QL --> PRICINGENGINES
    QL --> PROCESSES
    QL --> QUOTES
    QL --> TERMSTRUCTURES
    QL --> TIME
    QL --> UTILITIES
    
    CASHFLOWS_DESC["Cash flow types<br/>Coupons, legs, schedules"]
    CURRENCIES_DESC["Currency definitions<br/>Exchange rates"]
    EXPERIMENTAL_DESC["Experimental features<br/>Under development"]
    INDEXES_DESC["Market indices<br/>LIBOR, SOFR, Euribor"]
    INSTRUMENTS_DESC["Financial instruments<br/>Options, bonds, swaps"]
    LEGACY_DESC["Deprecated components<br/>Backward compatibility"]
    MATH_DESC["Numerical methods<br/>Optimization, interpolation"]
    METHODS_DESC["Pricing methods<br/>FD, MC, lattices"]
    MODELS_DESC["Market models<br/>Short rate, LIBOR"]
    PATTERNS_DESC["Design patterns<br/>Observable, Singleton"]
    PRICINGENGINES_DESC["Pricing engines<br/>Instrument-specific"]
    PROCESSES_DESC["Stochastic processes<br/>Diffusion models"]
    QUOTES_DESC["Market quotes<br/>Observable values"]
    TERMSTRUCTURES_DESC["Term structures<br/>Yield curves, vol surfaces"]
    TIME_DESC["Time utilities<br/>Calendars, day counters"]
    UTILITIES_DESC["General utilities<br/>Data structures"]
    
    CASHFLOWS -.-> CASHFLOWS_DESC
    CURRENCIES -.-> CURRENCIES_DESC
    EXPERIMENTAL -.-> EXPERIMENTAL_DESC
    INDEXES -.-> INDEXES_DESC
    INSTRUMENTS -.-> INSTRUMENTS_DESC
    LEGACY -.-> LEGACY_DESC
    MATH -.-> MATH_DESC
    METHODS -.-> METHODS_DESC
    MODELS -.-> MODELS_DESC
    PATTERNS -.-> PATTERNS_DESC
    PRICINGENGINES -.-> PRICINGENGINES_DESC
    PROCESSES -.-> PROCESSES_DESC
    QUOTES -.-> QUOTES_DESC
    TERMSTRUCTURES -.-> TERMSTRUCTURES_DESC
    TIME -.-> TIME_DESC
    UTILITIES -.-> UTILITIES_DESC
```

**Sources:** [ql/quantlib.hpp:43-58]()

### Module Responsibilities

| Module | Primary Responsibility | Key Components |
|--------|----------------------|----------------|
| `cashflows/` | Cash flow modeling and coupon types | `FixedRateCoupon`, `FloatingRateCoupon`, `OvernightIndexedCoupon`, `CashFlowVectors` |
| `currencies/` | Currency definitions and exchange | `Currency`, `ExchangeRate`, regional currency definitions |
| `experimental/` | Features under development | Experimental instruments, engines, and models |
| `indexes/` | Market index definitions | `IborIndex`, `OvernightIndex`, `SwapIndex`, regional index families |
| `instruments/` | Financial instrument abstractions | `VanillaOption`, `Bond`, `Swap`, `CapFloor`, exotic derivatives |
| `legacy/` | Deprecated components | Maintained for backward compatibility |
| `math/` | Numerical algorithms | `Optimization`, `Interpolation`, `Integration`, `RandomNumbers`, matrix operations |
| `methods/` | Pricing methodologies | `FiniteDifferences`, `MonteCarlo`, `Lattice` frameworks |
| `models/` | Market and pricing models | `ShortRateModel`, `MarketModel`, calibration engines |
| `patterns/` | Design pattern implementations | `Observable`, `Singleton`, `Visitor` base classes |
| `pricingengines/` | Instrument-specific pricing | Engines for options, bonds, swaps organized by instrument type |
| `processes/` | Stochastic process models | `BlackScholesProcess`, `HestonProcess`, diffusion processes |
| `quotes/` | Market data containers | `SimpleQuote`, `DerivedQuote`, observable market values |
| `termstructures/` | Curve and surface construction | Yield curves, volatility surfaces, bootstrapping algorithms |
| `time/` | Date and time utilities | `Calendar`, `DayCounter`, `Schedule`, business day conventions |
| `utilities/` | General-purpose utilities | Data structures, algorithms, parsers |

**Sources:** [ql/quantlib.hpp:43-58]()

## The Aggregate Header: ql/quantlib.hpp

The file `ql/quantlib.hpp` serves as the top-level aggregate header that provides access to the entire QuantLib library through a single include. This header is automatically generated and should not be manually edited [ql/quantlib.hpp:1-2]().

### Header Inclusion Strategy

```mermaid
graph TB
    CLIENT["Client Code"]
    QUANTLIB_HPP["ql/quantlib.hpp<br/>(aggregate header)"]
    
    subgraph "Core Configuration"
        QLDEFINES["ql/qldefines.hpp<br/>Platform and feature macros"]
        VERSION["ql/version.hpp<br/>Library version"]
        AUTOLINK["ql/auto_link.hpp<br/>MSVC auto-linking"]
    end
    
    subgraph "Root-Level Headers"
        TYPES["ql/types.hpp<br/>Integer, Real, Size, Time"]
        SHARED_PTR["ql/shared_ptr.hpp<br/>Smart pointer typedef"]
        HANDLE["ql/handle.hpp<br/>Observable reference wrapper"]
        ERRORS["ql/errors.hpp<br/>Error and QL_REQUIRE macros"]
        SETTINGS["ql/settings.hpp<br/>Global settings singleton"]
        INSTRUMENT["ql/instrument.hpp<br/>Base instrument class"]
        TERMSTRUCTURE["ql/termstructure.hpp<br/>Base term structure"]
        PRICINGENGINE["ql/pricingengine.hpp<br/>Pricing engine interface"]
        OTHERS["... 24 more root headers ..."]
    end
    
    subgraph "Module Aggregate Headers"
        CASHFLOWS_ALL["ql/cashflows/all.hpp"]
        CURRENCIES_ALL["ql/currencies/all.hpp"]
        EXPERIMENTAL_ALL["ql/experimental/all.hpp"]
        INDEXES_ALL["ql/indexes/all.hpp"]
        INSTRUMENTS_ALL["ql/instruments/all.hpp"]
        LEGACY_ALL["ql/legacy/all.hpp"]
        MATH_ALL["ql/math/all.hpp"]
        METHODS_ALL["ql/methods/all.hpp"]
        MODELS_ALL["ql/models/all.hpp"]
        PATTERNS_ALL["ql/patterns/all.hpp"]
        PRICINGENGINES_ALL["ql/pricingengines/all.hpp"]
        PROCESSES_ALL["ql/processes/all.hpp"]
        QUOTES_ALL["ql/quotes/all.hpp"]
        TERMSTRUCTURES_ALL["ql/termstructures/all.hpp"]
        TIME_ALL["ql/time/all.hpp"]
        UTILITIES_ALL["ql/utilities/all.hpp"]
    end
    
    CLIENT --> QUANTLIB_HPP
    
    QUANTLIB_HPP --> QLDEFINES
    QUANTLIB_HPP --> VERSION
    QUANTLIB_HPP --> AUTOLINK
    
    QUANTLIB_HPP --> TYPES
    QUANTLIB_HPP --> SHARED_PTR
    QUANTLIB_HPP --> HANDLE
    QUANTLIB_HPP --> ERRORS
    QUANTLIB_HPP --> SETTINGS
    QUANTLIB_HPP --> INSTRUMENT
    QUANTLIB_HPP --> TERMSTRUCTURE
    QUANTLIB_HPP --> PRICINGENGINE
    QUANTLIB_HPP --> OTHERS
    
    QUANTLIB_HPP --> CASHFLOWS_ALL
    QUANTLIB_HPP --> CURRENCIES_ALL
    QUANTLIB_HPP --> EXPERIMENTAL_ALL
    QUANTLIB_HPP --> INDEXES_ALL
    QUANTLIB_HPP --> INSTRUMENTS_ALL
    QUANTLIB_HPP --> LEGACY_ALL
    QUANTLIB_HPP --> MATH_ALL
    QUANTLIB_HPP --> METHODS_ALL
    QUANTLIB_HPP --> MODELS_ALL
    QUANTLIB_HPP --> PATTERNS_ALL
    QUANTLIB_HPP --> PRICINGENGINES_ALL
    QUANTLIB_HPP --> PROCESSES_ALL
    QUANTLIB_HPP --> QUOTES_ALL
    QUANTLIB_HPP --> TERMSTRUCTURES_ALL
    QUANTLIB_HPP --> TIME_ALL
    QUANTLIB_HPP --> UTILITIES_ALL
```

**Sources:** [ql/quantlib.hpp:1-59]()

### Three-Tier Include Structure

The aggregate header follows a three-tier inclusion pattern:

1. **Configuration Layer** [ql/quantlib.hpp:4-8]() - Platform and compiler configuration
   - `ql/qldefines.hpp`: Preprocessor macros controlling library features
   - `ql/version.hpp`: Version information
   - `ql/auto_link.hpp`: Automatic library linking for MSVC (conditional)

2. **Root Headers Layer** [ql/quantlib.hpp:10-41]() - Core types and base abstractions
   - Fundamental types (`types.hpp`, `shared_ptr.hpp`)
   - Core abstractions (`instrument.hpp`, `termstructure.hpp`, `pricingengine.hpp`)
   - Design pattern bases (`handle.hpp`, `quote.hpp`)
   - Cross-cutting concerns (`errors.hpp`, `settings.hpp`)

3. **Module Aggregates Layer** [ql/quantlib.hpp:43-58]() - Complete subsystem access
   - Each `<ql/module/all.hpp>` includes all public headers from that module
   - Follows consistent naming: `ql/cashflows/all.hpp`, `ql/instruments/all.hpp`, etc.

**Sources:** [ql/quantlib.hpp:1-59]()

## Root-Level Headers

The root `ql/` directory contains 32 header files that define the core types, base classes, and fundamental abstractions used throughout the library. These headers are included directly by `ql/quantlib.hpp` before any module-level headers.

### Core Type Definitions

| Header | Purpose | Key Symbols |
|--------|---------|-------------|
| `ql/types.hpp` | Fundamental numeric and size types | `Integer`, `Real`, `Size`, `BigInteger`, `Time`, `Rate`, `Spread`, `DiscountFactor` |
| `ql/shared_ptr.hpp` | Smart pointer typedef | `ext::shared_ptr`, `ext::make_shared`, `ext::weak_ptr` |
| `ql/optional.hpp` | Optional value wrapper | `ext::optional`, `ext::nullopt` |
| `ql/any.hpp` | Type-erased container | `ext::any` |

**Sources:** [ql/quantlib.hpp:35,40,27,10]()

### Financial Abstractions

| Header | Purpose | Key Classes |
|--------|---------|-------------|
| `ql/instrument.hpp` | Base class for all instruments | `Instrument` |
| `ql/pricingengine.hpp` | Pricing engine interface | `PricingEngine` |
| `ql/termstructure.hpp` | Base for yield curves and vol surfaces | `TermStructure`, `YieldTermStructure`, `VolatilityTermStructure` |
| `ql/stochasticprocess.hpp` | Base for stochastic processes | `StochasticProcess`, `StochasticProcess1D` |
| `ql/cashflow.hpp` | Cash flow interface | `CashFlow`, `Leg` |
| `ql/index.hpp` | Market index interface | `Index` |

**Sources:** [ql/quantlib.hpp:22,31,37,36,11,21]()

### Option-Related Types

| Header | Purpose | Key Classes |
|--------|---------|-------------|
| `ql/option.hpp` | Option type and style enums | `Option::Type`, `Option::Style` |
| `ql/exercise.hpp` | Exercise style definitions | `Exercise`, `EuropeanExercise`, `AmericanExercise`, `BermudanExercise` |
| `ql/payoff.hpp` | Option payoff functions | `Payoff`, `PlainVanillaPayoff`, `StrikedTypePayoff` |
| `ql/position.hpp` | Long/short position enum | `Position::Type` |

**Sources:** [ql/quantlib.hpp:26,18,28,29]()

### Design Pattern Support

| Header | Purpose | Key Classes |
|--------|---------|-------------|
| `ql/handle.hpp` | Observable reference wrapper | `Handle<T>`, `RelinkableHandle<T>` |
| `ql/quote.hpp` | Observable market value | `Quote`, `SimpleQuote` |
| `ql/settings.hpp` | Global settings singleton | `Settings` |
| `ql/errors.hpp` | Exception types and assertion macros | `Error`, `QL_REQUIRE`, `QL_FAIL`, `QL_ASSERT` |

**Sources:** [ql/quantlib.hpp:20,32,34,16]()

### Time and Interest Rate Types

| Header | Purpose | Key Classes |
|--------|---------|-------------|
| `ql/interestrate.hpp` | Interest rate with compounding | `InterestRate` |
| `ql/compounding.hpp` | Compounding convention enum | `Compounding` |
| `ql/timegrid.hpp` | Time discretization | `TimeGrid` |
| `ql/timeseries.hpp` | Historical data series | `TimeSeries<T>` |

**Sources:** [ql/quantlib.hpp:23,12,38,39]()

### Other Core Headers

| Header | Purpose | Key Types |
|--------|---------|-----------|
| `ql/currency.hpp` | Currency definition | `Currency` |
| `ql/money.hpp` | Monetary amount with currency | `Money` |
| `ql/exchangerate.hpp` | Currency conversion rates | `ExchangeRate`, `ExchangeRateManager` |
| `ql/event.hpp` | Date-based event interface | `Event` |
| `ql/default.hpp` | Default probability types | `DefaultProbability`, `SurvivalProbability` |
| `ql/prices.hpp` | Mid/bid/ask price container | `IntervalPrice`, `MidEquivalent` |
| `ql/numericalmethod.hpp` | Numerical method base | `NumericalMethod` |
| `ql/discretizedasset.hpp` | Asset for lattice methods | `DiscretizedAsset` |
| `ql/volatilitymodel.hpp` | Volatility model interface | `VolatilityModel` |
| `ql/rebatedexercise.hpp` | Exercise with rebate | `RebatedExercise` |

**Sources:** [ql/quantlib.hpp:13,24,17,19,14,30,25,15,41,33]()

## Module-Level all.hpp Headers

Each module directory contains an `all.hpp` header that includes all public headers from that module and its subdirectories. This provides a convenient way to access complete functionality from a subsystem without enumerating individual headers.

### Module Aggregate Pattern

```mermaid
graph TB
    subgraph "ql/instruments/"
        INSTRUMENTS_ALL["ql/instruments/all.hpp"]
        
        BOND_HPP["ql/instruments/bond.hpp"]
        SWAP_HPP["ql/instruments/swap.hpp"]
        VANILLAOPTION_HPP["ql/instruments/vanillaoption.hpp"]
        CAPFLOOR_HPP["ql/instruments/capfloor.hpp"]
        SWAPTION_HPP["ql/instruments/swaption.hpp"]
        
        BONDS_ALL["ql/instruments/bonds/all.hpp"]
        BOND_ZERO["ql/instruments/bonds/zerocouponbond.hpp"]
        BOND_FIXED["ql/instruments/bonds/fixedratebond.hpp"]
        BOND_FLOAT["ql/instruments/bonds/floatingratebond.hpp"]
        
        OPTIONS_ALL["ql/instruments/options/all.hpp"]
        OPT_BARRIER["ql/instruments/options/barrieroption.hpp"]
        OPT_ASIAN["ql/instruments/options/asianoption.hpp"]
        OPT_BASKET["ql/instruments/options/basketoption.hpp"]
    end
    
    INSTRUMENTS_ALL --> BOND_HPP
    INSTRUMENTS_ALL --> SWAP_HPP
    INSTRUMENTS_ALL --> VANILLAOPTION_HPP
    INSTRUMENTS_ALL --> CAPFLOOR_HPP
    INSTRUMENTS_ALL --> SWAPTION_HPP
    
    INSTRUMENTS_ALL --> BONDS_ALL
    INSTRUMENTS_ALL --> OPTIONS_ALL
    
    BONDS_ALL --> BOND_ZERO
    BONDS_ALL --> BOND_FIXED
    BONDS_ALL --> BOND_FLOAT
    
    OPTIONS_ALL --> OPT_BARRIER
    OPTIONS_ALL --> OPT_ASIAN
    OPTIONS_ALL --> OPT_BASKET
```

**Sources:** [ql/quantlib.hpp:47]()

### Hierarchical Module Structure

Many modules have subdirectories that themselves contain `all.hpp` aggregates. The parent module's `all.hpp` includes these sub-module aggregates, creating a tree of includes:

```mermaid
graph TB
    MATH_ALL["ql/math/all.hpp"]
    
    INTERPOLATIONS_ALL["ql/math/interpolations/all.hpp"]
    INTEGRALS_ALL["ql/math/integrals/all.hpp"]
    DISTRIBUTIONS_ALL["ql/math/distributions/all.hpp"]
    OPTIMIZATION_ALL["ql/math/optimization/all.hpp"]
    RANDOMNUMBERS_ALL["ql/math/randomnumbers/all.hpp"]
    SOLVERS1D_ALL["ql/math/solvers1d/all.hpp"]
    
    INTERPOLATIONS_HEADERS["Linear, Cubic, Spline<br/>interpolation implementations"]
    INTEGRALS_HEADERS["Gauss-Legendre, Simpson<br/>quadrature methods"]
    DISTRIBUTIONS_HEADERS["Normal, ChiSquare<br/>probability distributions"]
    OPTIMIZATION_HEADERS["Simplex, Levenberg-Marquardt<br/>optimization algorithms"]
    RANDOMNUMBERS_HEADERS["Mersenne Twister, RANLUX<br/>random number generators"]
    SOLVERS1D_HEADERS["Brent, Newton<br/>1D root-finding algorithms"]
    
    MATH_ALL --> INTERPOLATIONS_ALL
    MATH_ALL --> INTEGRALS_ALL
    MATH_ALL --> DISTRIBUTIONS_ALL
    MATH_ALL --> OPTIMIZATION_ALL
    MATH_ALL --> RANDOMNUMBERS_ALL
    MATH_ALL --> SOLVERS1D_ALL
    
    INTERPOLATIONS_ALL --> INTERPOLATIONS_HEADERS
    INTEGRALS_ALL --> INTEGRALS_HEADERS
    DISTRIBUTIONS_ALL --> DISTRIBUTIONS_HEADERS
    OPTIMIZATION_ALL --> OPTIMIZATION_HEADERS
    RANDOMNUMBERS_ALL --> RANDOMNUMBERS_HEADERS
    SOLVERS1D_ALL --> SOLVERS1D_HEADERS
```

**Sources:** [ql/quantlib.hpp:49]()

### Complete Module List with Aggregates

The 16 module-level `all.hpp` headers included by `ql/quantlib.hpp`:

| Include Statement | Module | Aggregates |
|-------------------|--------|-----------|
| `#include <ql/cashflows/all.hpp>` | Cash flows | Coupon types, cash flow legs, schedules |
| `#include <ql/currencies/all.hpp>` | Currencies | Currency definitions for all regions |
| `#include <ql/experimental/all.hpp>` | Experimental | Features under development |
| `#include <ql/indexes/all.hpp>` | Indexes | IBOR, overnight, swap, inflation indices |
| `#include <ql/instruments/all.hpp>` | Instruments | Options, bonds, swaps, caps/floors |
| `#include <ql/legacy/all.hpp>` | Legacy | Deprecated backward-compatible code |
| `#include <ql/math/all.hpp>` | Math | Interpolation, optimization, integration |
| `#include <ql/methods/all.hpp>` | Methods | Finite differences, Monte Carlo, lattices |
| `#include <ql/models/all.hpp>` | Models | Short rate, market models, equity models |
| `#include <ql/patterns/all.hpp>` | Patterns | Observable, Singleton implementations |
| `#include <ql/pricingengines/all.hpp>` | Pricing engines | Instrument-specific pricing engines |
| `#include <ql/processes/all.hpp>` | Processes | Black-Scholes, Heston, diffusion processes |
| `#include <ql/quotes/all.hpp>` | Quotes | Quote implementations and derived quotes |
| `#include <ql/termstructures/all.hpp>` | Term structures | Yield curves, volatility surfaces |
| `#include <ql/time/all.hpp>` | Time | Calendars, day counters, schedules |
| `#include <ql/utilities/all.hpp>` | Utilities | Data structures, algorithms, parsers |

**Sources:** [ql/quantlib.hpp:43-58]()

## Header Inclusion Guidelines

### For Client Code

Clients of the QuantLib library have two primary options for including headers:

**Option 1: Full Library Include**
```cpp
#include <ql/quantlib.hpp>
```
This includes the entire library (all modules and root headers). Use this for:
- Simple applications that use multiple QuantLib subsystems
- Examples and tutorials
- Applications where compile time is not critical

**Option 2: Selective Module Includes**
```cpp
#include <ql/qldefines.hpp>
#include <ql/types.hpp>
#include <ql/instruments/bonds/fixedratebond.hpp>
#include <ql/termstructures/yield/piecewiseyieldcurve.hpp>
#include <ql/time/all.hpp>
```
This includes only necessary components. Use this for:
- Large applications with longer compile times
- Library code that depends on QuantLib
- When minimizing compilation dependencies

**Sources:** [ql/quantlib.hpp:1-59]()

### For Library Internal Code

Within the QuantLib library itself, headers should include only what they directly use to minimize compilation dependencies and avoid circular dependencies:

**Best Practices:**
- Include specific headers, not `all.hpp` aggregates
- Forward declare classes when possible instead of including headers
- Use `qldefines.hpp` for preprocessor macros
- Include `errors.hpp` only when using `QL_REQUIRE` or `QL_FAIL`
- Include base class headers before derived class definitions

### Auto-Generated Warning

The `ql/quantlib.hpp` file begins with a comment indicating it is auto-generated [ql/quantlib.hpp:1-2](). This file should not be manually edited. The build system generates it from the list of headers in `Makefile.am`. When adding new headers to the library:

1. Add the header file to the appropriate directory
2. Update `Makefile.am` to include the new header in installation
3. Regenerate `ql/quantlib.hpp` during the build process
4. The new header will automatically appear in the aggregate

**Sources:** [ql/quantlib.hpp:1-2]()

## MSVC Auto-Linking

On Windows with Microsoft Visual C++, the library provides automatic linking support. When `BOOST_MSVC` is defined and `BOOST_ALL_NO_LIB` is not defined, `ql/quantlib.hpp` includes `ql/auto_link.hpp` [ql/quantlib.hpp:6-8]().

The `auto_link.hpp` header uses `#pragma comment(lib, ...)` directives to automatically link the appropriate QuantLib library file based on:
- Build configuration (Debug/Release)
- Runtime library (MT/MD)
- Platform (x86/x64)

This eliminates the need to manually specify library names in Visual Studio project settings.

**Sources:** [ql/quantlib.hpp:6-8]()

## Summary

QuantLib's modular organization provides a well-structured, hierarchical approach to financial modeling:

- **16 top-level modules** organize functionality by financial domain
- **`ql/quantlib.hpp`** provides one-include access to the entire library
- **Module-level `all.hpp` files** aggregate complete subsystems
- **32 root-level headers** define core types and base abstractions
- **Three-tier inclusion** separates configuration, core types, and modules

This organization allows clients to include the entire library for simplicity or selectively include specific components for faster compilation. The consistent use of aggregate headers at each level of the hierarchy makes the library easy to navigate and use.

**Sources:** [ql/quantlib.hpp:1-59]()

---

# Page: Design Patterns and Idioms

# Design Patterns and Idioms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acinclude.m4](acinclude.m4)
- [ql/cashflows/blackovernightindexedcouponpricer.cpp](ql/cashflows/blackovernightindexedcouponpricer.cpp)
- [ql/cashflows/blackovernightindexedcouponpricer.hpp](ql/cashflows/blackovernightindexedcouponpricer.hpp)
- [ql/cashflows/overnightindexedcoupon.cpp](ql/cashflows/overnightindexedcoupon.cpp)
- [ql/cashflows/overnightindexedcoupon.hpp](ql/cashflows/overnightindexedcoupon.hpp)
- [ql/cashflows/overnightindexedcouponpricer.cpp](ql/cashflows/overnightindexedcouponpricer.cpp)
- [ql/cashflows/overnightindexedcouponpricer.hpp](ql/cashflows/overnightindexedcouponpricer.hpp)
- [ql/instruments/asianoption.cpp](ql/instruments/asianoption.cpp)
- [ql/instruments/asianoption.hpp](ql/instruments/asianoption.hpp)
- [ql/instruments/makeois.cpp](ql/instruments/makeois.cpp)
- [ql/instruments/makeois.hpp](ql/instruments/makeois.hpp)
- [ql/instruments/makevanillaswap.cpp](ql/instruments/makevanillaswap.cpp)
- [ql/instruments/makevanillaswap.hpp](ql/instruments/makevanillaswap.hpp)
- [ql/instruments/overnightindexedswap.cpp](ql/instruments/overnightindexedswap.cpp)
- [ql/instruments/overnightindexedswap.hpp](ql/instruments/overnightindexedswap.hpp)
- [ql/patterns/lazyobject.hpp](ql/patterns/lazyobject.hpp)
- [ql/patterns/observable.cpp](ql/patterns/observable.cpp)
- [ql/patterns/observable.hpp](ql/patterns/observable.hpp)
- [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp](ql/pricingengines/asian/analytic_cont_geom_av_price.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp)
- [ql/shared_ptr.hpp](ql/shared_ptr.hpp)
- [ql/termstructures/globalbootstrap.cpp](ql/termstructures/globalbootstrap.cpp)
- [ql/termstructures/multicurve.cpp](ql/termstructures/multicurve.cpp)
- [ql/termstructures/multicurve.hpp](ql/termstructures/multicurve.hpp)
- [ql/termstructures/yield/oisratehelper.cpp](ql/termstructures/yield/oisratehelper.cpp)
- [ql/termstructures/yield/oisratehelper.hpp](ql/termstructures/yield/oisratehelper.hpp)
- [quantlib-config.in](quantlib-config.in)
- [quantlib.pc.in](quantlib.pc.in)
- [test-suite/lazyobject.cpp](test-suite/lazyobject.cpp)
- [test-suite/observable.cpp](test-suite/observable.cpp)
- [test-suite/overnightindexedcoupon.cpp](test-suite/overnightindexedcoupon.cpp)
- [test-suite/overnightindexedswap.cpp](test-suite/overnightindexedswap.cpp)
- [test-suite/piecewiseyieldcurve.cpp](test-suite/piecewiseyieldcurve.cpp)

</details>



This page documents the core design patterns and C++ idioms used throughout QuantLib. These patterns form the architectural foundation that enables QuantLib's flexibility, extensibility, and efficient calculation propagation. For specific information about the observable pattern's role in term structure construction, see [2.1](#2.1). For library organization and module structure, see [3.1](#3.1).

## Overview of Pattern Usage

QuantLib employs several classical and custom design patterns to achieve:

- **Automatic recalculation** when market data changes (Observable/Observer, LazyObject)
- **Memory management** without circular dependencies (Handle/RelinkableHandle)
- **Flexible object construction** with many optional parameters (Builder pattern)
- **Type-safe polymorphic operations** without runtime type identification (Visitor pattern)
- **Pluggable calculation strategies** for pricing and calibration (Strategy/Pricer pattern)

The patterns work together to create a reactive system where market data changes automatically propagate through term structures to instruments, with calculations cached until invalidated.

---

## Observable and Observer Pattern

The Observable/Observer pattern is QuantLib's notification backbone, enabling automatic recalculation when dependencies change. When market data updates, observables notify their observers, which can trigger cascading updates through the entire calculation graph.

### Core Implementation

```mermaid
graph TB
    subgraph "Observable Side"
        Observable["Observable<br/>notifyObservers()"]
        ObservableSettings["ObservableSettings<br/>Singleton"]
        observers_["observers_<br/>set&lt;Observer*&gt;"]
    end
    
    subgraph "Observer Side"
        Observer["Observer<br/>update()<br/>registerWith()"]
        observables_["observables_<br/>set&lt;shared_ptr&lt;Observable&gt;&gt;"]
    end
    
    subgraph "Deferred Updates"
        deferredObservers_["deferredObservers_<br/>map&lt;Observer*, bool&gt;"]
        enableUpdates["enableUpdates()<br/>processes deferred"]
    end
    
    Observable --> observers_
    observers_ -.notifies.-> Observer
    Observer --> observables_
    observables_ -.registers with.-> Observable
    
    ObservableSettings --> deferredObservers_
    ObservableSettings --> enableUpdates
    Observable -.checks.-> ObservableSettings
    
    style Observable fill:#f9f9f9
    style Observer fill:#f9f9f9
    style ObservableSettings fill:#e8e8e8
```

**Sources:** [ql/patterns/observable.hpp:1-594](), [ql/patterns/observable.cpp:1-224]()

### Key Classes and Methods

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `Observable` | `notifyObservers()` | Notifies all registered observers of changes |
| `Observer` | `update()`, `registerWith()`, `unregisterWith()` | Receives notifications and manages subscriptions |
| `ObservableSettings` | `disableUpdates()`, `enableUpdates()` | Controls update propagation globally |

The pattern supports two implementations:

**Non-Thread-Safe** (default): Uses raw pointers for efficiency. Observers stored as `std::set<Observer*>` in observables.

**Thread-Safe** (enabled with `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN`): Uses shared pointers and mutexes. Observers stored indirectly through `Proxy` objects.

### Deferred Updates

ObservableSettings allows temporarily disabling notifications:

```cpp
// From observable.cpp showing deferred update processing
void ObservableSettings::enableUpdates() {
    updatesEnabled_  = true;
    updatesDeferred_ = false;
    
    if (!deferredObservers_.empty()) {
        runningDeferredUpdates_ = true;
        for (const auto& [deferredObserver, isValid] : deferredObservers_) {
            if (isValid)
                deferredObserver->update();
        }
        deferredObservers_.clear();
        runningDeferredUpdates_ = false;
    }
}
```

**Sources:** [ql/patterns/observable.cpp:28-59]()

### Usage Example in QuantLib

```mermaid
graph LR
    SimpleQuote["SimpleQuote<br/>(Observable)"]
    DepositRateHelper["DepositRateHelper<br/>(Observer)"]
    PiecewiseYieldCurve["PiecewiseYieldCurve<br/>(Observer)"]
    VanillaSwap["VanillaSwap<br/>(Observer)"]
    
    SimpleQuote -->|notifies| DepositRateHelper
    DepositRateHelper -->|notifies| PiecewiseYieldCurve
    PiecewiseYieldCurve -->|notifies| VanillaSwap
    
    VanillaSwap -->|recalculates| NPV[/"NPV Result"/]
```

When a quote changes, the notification cascades through rate helpers to term structures to instruments.

**Sources:** [test-suite/piecewiseyieldcurve.cpp:830-873](), [ql/patterns/observable.hpp:61-85]()

---

## LazyObject Pattern

LazyObject extends Observer to provide calculation caching with automatic invalidation. It ensures expensive calculations are performed only when needed and results are cached until dependencies change.

### Class Hierarchy

```mermaid
graph TB
    Observable["Observable"]
    Observer["Observer"]
    LazyObject["LazyObject<br/>calculate()<br/>performCalculations()"]
    Instrument["Instrument"]
    YieldTermStructure["YieldTermStructure"]
    
    LazyObject -->|inherits| Observable
    LazyObject -->|inherits| Observer
    Instrument -->|inherits| LazyObject
    YieldTermStructure -->|inherits| LazyObject
    
    subgraph "State Management"
        calculated_["calculated_: bool"]
        frozen_["frozen_: bool"]
        alwaysForward_["alwaysForward_: bool"]
    end
    
    LazyObject -.manages.-> calculated_
    LazyObject -.manages.-> frozen_
    LazyObject -.manages.-> alwaysForward_
```

**Sources:** [ql/patterns/lazyobject.hpp:1-175]()

### Calculation Flow

| Method | Purpose | When Called |
|--------|---------|-------------|
| `calculate()` | Checks `calculated_` flag; calls `performCalculations()` if needed | By derived class getters (e.g., `NPV()`) |
| `performCalculations()` | Pure virtual; implements actual calculation logic | From `calculate()` when cache invalid |
| `update()` | Sets `calculated_ = false` | By Observable when dependencies change |
| `freeze()`/`unfreeze()` | Prevents/allows recalculation | For performance optimization |

### Notification Strategies

LazyObject supports two notification forwarding modes:

**Forward First Only** (default, faster):
```cpp
void LazyObject::forwardFirstNotificationOnly() {
    alwaysForward_ = false;
}
```
After successful calculation, only the first subsequent notification is forwarded. Rationale: observers were already notified and don't need more until they recalculate.

**Always Forward** (safer, slower):
```cpp
void LazyObject::alwaysForwardNotifications() {
    alwaysForward_ = true;
}
```
All notifications are forwarded immediately.

**Sources:** [ql/patterns/lazyobject.hpp:100-128]()

### Example: Instrument Calculation

```mermaid
sequenceDiagram
    participant Client
    participant Instrument
    participant LazyObject
    participant PricingEngine
    
    Client->>Instrument: NPV()
    Instrument->>LazyObject: calculate()
    LazyObject->>LazyObject: check calculated_
    alt not calculated
        LazyObject->>Instrument: performCalculations()
        Instrument->>PricingEngine: calculate()
        PricingEngine-->>Instrument: results
        Instrument->>LazyObject: set calculated_ = true
    end
    LazyObject-->>Client: return cached NPV
    
    Note over Instrument: Market data changes
    Observer->>LazyObject: update()
    LazyObject->>LazyObject: calculated_ = false
    LazyObject->>Observable: notifyObservers()
```

**Sources:** [ql/patterns/lazyobject.hpp:76-98](), [test-suite/lazyobject.cpp:1-200]()

---

## Handle and RelinkableHandle

Handles provide smart pointer semantics with observability, solving the problem of managing dependencies without creating circular `shared_ptr` references that would prevent garbage collection.

### Handle Types

```mermaid
graph TB
    HandleBase["Handle&lt;T&gt;<br/>Observable wrapper"]
    RelinkableHandle["RelinkableHandle&lt;T&gt;<br/>Can change target"]
    
    subgraph "Internal Structure"
        Link["Link (Observable)<br/>shared_ptr&lt;T&gt; link_"]
        Observers["Observers"]
    end
    
    HandleBase --> Link
    RelinkableHandle --> HandleBase
    Link -.notifies.-> Observers
    
    subgraph "Usage Pattern"
        Quote["Quote"]
        TermStructure["YieldTermStructure"]
        RateHelper["RateHelper"]
    end
    
    RateHelper -->|Handle&lt;Quote&gt;| Quote
    RateHelper -->|RelinkableHandle&lt;TS&gt;| TermStructure
```

### Key Differences

| Type | Mutability | Primary Use Case |
|------|-----------|------------------|
| `Handle<T>` | Immutable after construction | Market data inputs (quotes, term structures) |
| `RelinkableHandle<T>` | Can call `linkTo()` to change target | Bootstrapping, curve dependencies |

### Linking Strategy in Multi-Curve Bootstrap

The `MultiCurve` class demonstrates advanced Handle usage for managing circular dependencies:

```mermaid
graph TB
    subgraph "MultiCurve Setup"
        InternalHandle["RelinkableHandle<br/>(internal)<br/>No ownership"]
        ExternalHandle["Handle<br/>(external)<br/>Shared ownership"]
        Curve["YieldTermStructure<br/>shared_ptr"]
        MultiCurve["MultiCurve<br/>shared_ptr"]
    end
    
    InternalHandle -.linkTo.-> Curve
    ExternalHandle --> MultiCurve
    ExternalHandle -.points to.-> Curve
    MultiCurve -->|owns| Curve
    
    Note1["Internal: Used inside<br/>curve dependencies<br/>No observer registration"]
    Note2["External: Used by<br/>client code<br/>With ownership"]
```

**Sources:** [ql/termstructures/multicurve.hpp:79-104](), [ql/termstructures/multicurve.cpp:55-71]()

### Avoiding Circular Dependencies

```cpp
// From multicurve.cpp showing ownership strategy
Handle<YieldTermStructure>
MultiCurve::addCurve(RelinkableHandle<YieldTermStructure>& internalHandle,
                     ext::shared_ptr<YieldTermStructure>&& curve) {
    // Internal handle: no ownership, no observer registration
    internalHandle.linkTo(ext::shared_ptr<YieldTermStructure>(curve.get(), null_deleter()),
                          false);  // false = no observer registration
    
    // External handle: ownership via MultiCurve shared_ptr
    Handle<YieldTermStructure> externalHandle(ext::shared_ptr<YieldTermStructure>(
        shared_from_this(), curve.get()));
    
    curves_.push_back(curve);  // MultiCurve owns the curve
    return externalHandle;
}
```

**Sources:** [ql/termstructures/multicurve.cpp:56-71]()

---

## Builder Pattern

The Builder pattern provides fluent interfaces for constructing complex instruments with many optional parameters. Instead of constructors with dozens of parameters, builders use chained method calls.

### MakeOIS and MakeVanillaSwap

```mermaid
graph LR
    subgraph "Builder Pattern"
        MakeOIS["MakeOIS<br/>Fluent Interface"]
        withNominal["withNominal()"]
        withSettlementDays["withSettlementDays()"]
        withEffectiveDate["withEffectiveDate()"]
        withPaymentLag["withPaymentLag()"]
        withTelescopicValueDates["withTelescopicValueDates()"]
        withLookbackDays["withLookbackDays()"]
        withLockoutDays["withLockoutDays()"]
        conversionOp["operator shared_ptr&lt;OIS&gt;()"]
    end
    
    subgraph "Result"
        OIS["OvernightIndexedSwap"]
        Schedule["Schedule"]
        OvernightLeg["OvernightLeg"]
        FixedLeg["FixedLeg"]
    end
    
    MakeOIS --> withNominal
    withNominal --> withSettlementDays
    withSettlementDays --> withEffectiveDate
    withEffectiveDate --> withPaymentLag
    withPaymentLag --> withTelescopicValueDates
    withTelescopicValueDates --> withLookbackDays
    withLookbackDays --> withLockoutDays
    withLockoutDays --> conversionOp
    conversionOp --> OIS
    
    OIS --> Schedule
    OIS --> OvernightLeg
    OIS --> FixedLeg
```

**Sources:** [ql/instruments/makeois.hpp:39-89](), [ql/instruments/makeois.cpp:32-181]()

### Builder Implementation Pattern

```cpp
// Typical builder method from makeois.cpp
MakeOIS& MakeOIS::withNominal(Real n) {
    nominal_ = n;
    return *this;  // Enable chaining
}

// Conversion operator performs actual construction
MakeOIS::operator ext::shared_ptr<OvernightIndexedSwap>() const {
    // Complex logic to compute defaults and build instrument
    Date startDate;
    if (effectiveDate_ != Date())
        startDate = effectiveDate_;
    else {
        // Compute from settlement days and calendar
        // ...
    }
    
    // Build schedules
    Schedule fixedSchedule(...);
    Schedule overnightSchedule(...);
    
    // Construct and return instrument
    return ext::make_shared<OvernightIndexedSwap>(...);
}
```

**Sources:** [ql/instruments/makeois.cpp:197-204](), [ql/instruments/makeois.cpp:47-181]()

### Usage Example

```cpp
auto ois = MakeOIS(5*Years, overnightIndex, 0.02)
    .withNominal(1000000)
    .withSettlementDays(2)
    .withPaymentLag(2)
    .withTelescopicValueDates(true)
    .withLookbackDays(2)
    .withLockoutDays(0);
```

This pattern appears throughout QuantLib for:
- `MakeVanillaSwap` ([ql/instruments/makevanillaswap.hpp:39-88]())
- `MakeOIS` ([ql/instruments/makeois.hpp:39-89]())
- `OvernightLeg` ([ql/cashflows/overnightindexedcoupon.hpp:211-243]())
- `MakeSchedule` (used internally by builders)

**Sources:** [ql/instruments/makevanillaswap.cpp:40-185](), [ql/cashflows/overnightindexedcoupon.cpp:424-684]()

---

## Visitor Pattern

QuantLib uses the Acyclic Visitor pattern to perform operations on heterogeneous object hierarchies without runtime type checking. This allows type-safe polymorphic operations while maintaining the Open/Closed Principle.

### AcyclicVisitor Implementation

```mermaid
graph TB
    subgraph "Visitor Hierarchy"
        AcyclicVisitor["AcyclicVisitor<br/>(empty base)"]
        VisitorT["Visitor&lt;T&gt;<br/>visit(T&)"]
        ConcreteVisitor["ConcreteVisitor<br/>Implements multiple Visitor&lt;T&gt;"]
    end
    
    subgraph "Visitable Hierarchy"
        Coupon["Coupon<br/>accept(AcyclicVisitor&)"]
        OvernightIndexedCoupon["OvernightIndexedCoupon<br/>accept(AcyclicVisitor&)"]
        FixedRateCoupon["FixedRateCoupon<br/>accept(AcyclicVisitor&)"]
    end
    
    AcyclicVisitor <|-- VisitorT
    VisitorT <|-- ConcreteVisitor
    
    Coupon <|-- OvernightIndexedCoupon
    Coupon <|-- FixedRateCoupon
    
    OvernightIndexedCoupon -.calls.-> ConcreteVisitor
    FixedRateCoupon -.calls.-> ConcreteVisitor
```

### Accept Method Pattern

```cpp
// From overnightindexedcoupon.cpp
void OvernightIndexedCoupon::accept(AcyclicVisitor& v) {
    auto* v1 = dynamic_cast<Visitor<OvernightIndexedCoupon>*>(&v);
    if (v1 != nullptr) {
        v1->visit(*this);
    } else {
        FloatingRateCoupon::accept(v);  // Try base class
    }
}
```

**Sources:** [ql/cashflows/overnightindexedcoupon.cpp:239-246]()

### Usage: Cash Flow Operations

The Visitor pattern enables operations like summing cash flows, computing BPS, or extracting specific coupon types without modifying the coupon classes themselves:

```mermaid
sequenceDiagram
    participant Client
    participant Leg as Leg (vector<CashFlow>)
    participant Coupon as OvernightIndexedCoupon
    participant Visitor as NPVVisitor
    
    Client->>Leg: for each cashflow
    Leg->>Coupon: accept(visitor)
    Coupon->>Coupon: dynamic_cast<Visitor<OIC>*>
    Coupon->>Visitor: visit(*this)
    Visitor->>Visitor: accumulate NPV
    Visitor-->>Client: total
```

This pattern appears in:
- Cash flow visitors for NPV, BPS calculation
- Instrument pricing (alternative to virtual `calculate()`)
- Tree-based pricing engines traversing exercise nodes

**Sources:** [ql/cashflows/overnightindexedcoupon.cpp:239-246](), [ql/termstructures/yield/oisratehelper.cpp:232-238]()

---

## Strategy Pattern: Pricer Hierarchy

The Pricer pattern (a Strategy variant) allows pluggable calculation algorithms for pricing cash flows and instruments. Different pricers implement alternative pricing methods without modifying the instrument classes.

### Coupon Pricer Architecture

```mermaid
graph TB
    subgraph "Pricer Interface"
        FloatingRateCouponPricer["FloatingRateCouponPricer<br/>swapletRate()<br/>initialize(coupon)"]
    end
    
    subgraph "OIS Pricer Hierarchy"
        OvernightIndexedCouponPricer["OvernightIndexedCouponPricer<br/>averageRate(date)<br/>capletRate()<br/>floorletRate()"]
        CompoundingPricer["CompoundingOvernightIndexedCouponPricer<br/>Compounding logic"]
        ArithmeticPricer["ArithmeticAveragedOvernightIndexedCouponPricer<br/>Simple averaging"]
        BlackCompoundingPricer["BlackCompoundingOvernightIndexedCouponPricer<br/>Volatility-based caps/floors"]
    end
    
    FloatingRateCouponPricer <|-- OvernightIndexedCouponPricer
    OvernightIndexedCouponPricer <|-- CompoundingPricer
    OvernightIndexedCouponPricer <|-- ArithmeticPricer
    OvernightIndexedCouponPricer <|-- BlackCompoundingPricer
    
    subgraph "Coupon"
        OvernightIndexedCoupon["OvernightIndexedCoupon<br/>pricer_<br/>rate()"]
    end
    
    OvernightIndexedCoupon -->|delegates to| OvernightIndexedCouponPricer
```

**Sources:** [ql/cashflows/overnightindexedcouponpricer.hpp:41-120]()

### Pricer Selection

Coupons automatically select appropriate pricers based on averaging method:

```cpp
// From overnightindexedcoupon.cpp constructor
switch (averagingMethod) {
  case RateAveraging::Simple:
    setPricer(ext::make_shared<ArithmeticAveragedOvernightIndexedCouponPricer>(
        telescopicValueDates));
    break;
  case RateAveraging::Compound:
    setPricer(ext::make_shared<CompoundingOvernightIndexedCouponPricer>());
    break;
  default:
    QL_FAIL("unknown compounding convention");
}
```

**Sources:** [ql/cashflows/overnightindexedcoupon.cpp:195-207]()

### Pricer Interface

| Method | Purpose | Implementation Varies By |
|--------|---------|------------------------|
| `initialize(coupon)` | Extract coupon data | Coupon type |
| `swapletRate()` | Compute period rate | Averaging method |
| `averageRate(date)` | Compute rate up to date | Partial period handling |
| `capletRate(cap)` | Price cap option | Volatility model |
| `floorletRate(floor)` | Price floor option | Volatility model |

### Advanced: Black Pricer with Volatility

```mermaid
graph LR
    BlackPricer["BlackCompoundingOvernightIndexedCouponPricer"]
    VolStructure["OptionletVolatilityStructure<br/>Handle"]
    Coupon["CappedFlooredOvernightIndexedCoupon"]
    
    BlackPricer -->|uses| VolStructure
    Coupon -->|setPricer| BlackPricer
    
    subgraph "Pricing Steps"
        effectiveIndexFixing["Compute effective index fixing"]
        effectiveStrike["Adjust strike for spread"]
        blackFormula["Apply Black formula"]
    end
    
    BlackPricer --> effectiveIndexFixing
    effectiveIndexFixing --> effectiveStrike
    effectiveStrike --> blackFormula
```

**Sources:** [ql/cashflows/blackovernightindexedcouponpricer.hpp:35-66](), [ql/cashflows/blackovernightindexedcouponpricer.cpp:1-500]()

---

## Template Method Pattern: Global Bootstrap

The Template Method pattern defines the skeleton of an algorithm in a base class, with specific steps implemented by derived classes. QuantLib's `GlobalBootstrap` and `MultiCurveBootstrap` demonstrate this for term structure construction.

### Bootstrap Template Structure

```mermaid
graph TB
    subgraph "Bootstrap Template"
        BootstrapBase["Bootstrap Base"]
        calculate["calculate()<br/>(template method)"]
        setupCostFunction["setupCostFunction()<br/>(hook)"]
        setVariable["setVariable()<br/>(hook)"]
        getImpliedQuote["getImpliedQuote()<br/>(hook)"]
    end
    
    subgraph "Global Bootstrap"
        MultiCurveBootstrap["MultiCurveBootstrap"]
        contributors_["contributors_<br/>vector"]
        runMultiCurveBootstrap["runMultiCurveBootstrap()"]
        Optimizer["OptimizationMethod"]
        EndCriteria["EndCriteria"]
    end
    
    subgraph "Contributors"
        PiecewiseYieldCurve["PiecewiseYieldCurve"]
        Contributor1["Contributor 1<br/>setupCostFunction()"]
        Contributor2["Contributor 2<br/>setupCostFunction()"]
    end
    
    BootstrapBase --> calculate
    calculate --> setupCostFunction
    calculate --> setVariable
    calculate --> getImpliedQuote
    
    MultiCurveBootstrap --> contributors_
    MultiCurveBootstrap --> runMultiCurveBootstrap
    runMultiCurveBootstrap --> Optimizer
    runMultiCurveBootstrap --> EndCriteria
    
    PiecewiseYieldCurve -.provides.-> Contributor1
    PiecewiseYieldCurve -.provides.-> Contributor2
    contributors_ --> Contributor1
    contributors_ --> Contributor2
```

**Sources:** [ql/termstructures/globalbootstrap.cpp:1-100]()

### Multi-Curve Bootstrap Algorithm

```cpp
// From globalbootstrap.cpp
void MultiCurveBootstrap::runMultiCurveBootstrap() {
    std::vector<Size> guessSizes;
    std::vector<Real> globalGuess;
    
    // Collect initial guesses from all contributors
    for (auto const& c : contributors_) {
        Array guess = c->setupCostFunction();
        globalGuess.insert(globalGuess.end(), guess.begin(), guess.end());
        guessSizes.push_back(guess.size());
    }
    
    // Define global cost function
    auto fn = [this, &guessSizes](const Array& x) {
        // Distribute parameters to contributors
        Size offset = 0;
        for (Size i = 0; i < contributors_.size(); ++i) {
            Array segment(guessSizes[i]);
            std::copy(x.begin() + offset, x.begin() + offset + guessSizes[i], 
                     segment.begin());
            contributors_[i]->setVariable(segment);
            offset += guessSizes[i];
        }
        
        // Collect errors from all contributors
        Array result(x.size());
        offset = 0;
        for (Size i = 0; i < contributors_.size(); ++i) {
            Array errors = contributors_[i]->getImpliedQuote();
            std::copy(errors.begin(), errors.end(), result.begin() + offset);
            offset += errors.size();
        }
        return result;
    };
    
    // Solve globally
    Problem problem(fn, globalGuess);
    optimizer_->minimize(problem, *endCriteria_);
}
```

**Sources:** [ql/termstructures/globalbootstrap.cpp:50-96]()

### Benefits of Template Method

- Allows **global optimization** across multiple interdependent curves
- Each curve provides hooks (`setupCostFunction`, `setVariable`, `getImpliedQuote`)
- Bootstrap algorithm remains consistent while curve-specific logic varies
- Enables **multi-curve bootstrapping** for OIS-LIBOR dual curves

**Sources:** [ql/termstructures/multicurve.hpp:36-104](), [test-suite/piecewiseyieldcurve.cpp:2600-2700]()

---

## Memory Management Idioms

QuantLib uses several C++ idioms for memory management that avoid common pitfalls while maintaining efficiency.

### Shared Pointer Strategy

```mermaid
graph TB
    subgraph "Ownership Patterns"
        SharedPtr["ext::shared_ptr&lt;T&gt;<br/>Shared ownership"]
        WeakPtr["ext::weak_ptr&lt;T&gt;<br/>Non-owning reference"]
        NullDeleter["null_deleter<br/>Ownership without deletion"]
        EnableSharedFromThis["enable_shared_from_this<br/>Safe this pointer"]
    end
    
    subgraph "Use Cases"
        Instruments["Instruments<br/>shared ownership"]
        Observers["Observer registration<br/>weak_ptr in thread-safe mode"]
        MultiCurveInternal["MultiCurve internal handles<br/>null_deleter"]
        Observer["Observer::shared_from_this()"]
    end
    
    SharedPtr -.used in.-> Instruments
    WeakPtr -.used in.-> Observers
    NullDeleter -.used in.-> MultiCurveInternal
    EnableSharedFromThis -.used in.-> Observer
```

### Smart Pointer Selection

| Pointer Type | When to Use | Example |
|--------------|-------------|---------|
| `ext::shared_ptr<T>` | Shared ownership, object lifetime managed by reference counting | Instruments, term structures, indices |
| `ext::weak_ptr<T>` | Non-owning reference that can be promoted | Thread-safe Observer implementation |
| Raw pointer `T*` | Non-owning reference in non-thread-safe mode | Observer set in non-thread-safe builds |
| `null_deleter` | Shared pointer semantics without ownership | MultiCurve internal handles |

### Namespace Alias

```cpp
// From ql/shared_ptr.hpp
#if defined(QL_USE_STD_SHARED_PTR)
    namespace ext = std;
#else
    namespace ext = boost;
#endif
```

This allows switching between `std::shared_ptr` (C++11+) and `boost::shared_ptr` at compile time.

**Sources:** [ql/shared_ptr.hpp:1-50]()

### Avoiding Circular References

```cpp
// Anti-pattern: circular references prevent deletion
class A {
    ext::shared_ptr<B> b_;  // A owns B
};
class B {
    ext::shared_ptr<A> a_;  // B owns A -> LEAK!
};

// Solution 1: Use Handle (Observable wrapper)
class RateHelper {
    Handle<Quote> quote_;  // Observable reference, not ownership
    RelinkableHandle<YieldTermStructure> termStructure_;
};

// Solution 2: Use null_deleter for internal links
internalHandle.linkTo(
    ext::shared_ptr<YieldTermStructure>(curve.get(), null_deleter()),
    false);  // false = no observer registration
```

**Sources:** [ql/termstructures/multicurve.cpp:56-71]()

---

## Summary Table

| Pattern | Primary Classes | Purpose | Key Benefit |
|---------|----------------|---------|-------------|
| **Observable/Observer** | `Observable`, `Observer`, `ObservableSettings` | Automatic notification on changes | Reactive recalculation |
| **LazyObject** | `LazyObject`, derived instruments | Calculation caching | Performance optimization |
| **Handle/RelinkableHandle** | `Handle<T>`, `RelinkableHandle<T>` | Observable smart pointers | Avoid circular dependencies |
| **Builder** | `MakeOIS`, `MakeVanillaSwap`, `OvernightLeg` | Fluent construction | Readable, flexible instantiation |
| **Visitor** | `AcyclicVisitor`, `Visitor<T>` | Type-safe operations on hierarchies | Extensibility without modification |
| **Strategy (Pricer)** | `FloatingRateCouponPricer` hierarchy | Pluggable pricing algorithms | Algorithm selection at runtime |
| **Template Method** | `MultiCurveBootstrap`, contributors | Skeleton algorithm with hooks | Global optimization framework |

**Sources:** All sections above

---

## Configuration and Compilation

Design pattern implementations vary based on compilation flags:

| Flag | Impact | Files Affected |
|------|--------|----------------|
| `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` | Thread-safe Observable using `boost::signals2` | [ql/patterns/observable.hpp:273-593]() |
| `QL_USE_STD_SHARED_PTR` | Use `std::shared_ptr` instead of `boost::shared_ptr` | [ql/shared_ptr.hpp:1-50]() |
| Default LazyObject notification | Set via `LazyObject::Defaults::forwardFirstNotificationOnly()` | [ql/patterns/lazyobject.hpp:149-168]() |

**Sources:** [ql/patterns/observable.hpp:54-594](), [ql/shared_ptr.hpp:1-50](), [acinclude.m4:147-182]()

---

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [QuantLib.sln](QuantLib.sln)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



This document covers QuantLib's comprehensive build system architecture, which supports multiple build environments, platforms, and configuration options. The build infrastructure includes Autotools, CMake, and Visual Studio project systems, along with extensive CI/CD automation and configuration management.

For information about the testing framework integration, see [Testing Framework](#5). For documentation generation, see [Documentation System](#4).

## Build System Architecture

QuantLib supports three primary build systems to accommodate different development environments and platforms:

```mermaid
graph TD
    subgraph "Build Systems"
        AUTOTOOLS["Autotools Build System<br/>configure.ac, Makefile.am"]
        CMAKE["CMake Build System<br/>CMakeLists.txt"]
        MSVC["Visual Studio Projects<br/>.vcxproj, .vcxproj.filters"]
    end
    
    subgraph "Configuration Sources"
        CONFIGURE_AC["configure.ac<br/>Main Autotools config"]
        USERCONFIG["ql/userconfig.hpp<br/>Windows manual config"]
        CMAKELIST["CMakeLists.txt<br/>CMake options"]
        PRESETS["CMakePresets.json<br/>Platform presets"]
    end
    
    subgraph "Generated Configuration"
        CONFIG_HPP["ql/config.hpp<br/>Generated config header"]
        QLDEFINES["ql/qldefines.hpp<br/>Feature definitions"]
        VERSION["ql/version.hpp<br/>Version information"]
    end
    
    subgraph "Platform Support"
        LINUX["Linux/Unix<br/>Autotools + CMake"]
        WINDOWS["Windows<br/>CMake + MSVC"]
        MACOS["macOS<br/>Autotools + CMake"]
    end
    
    CONFIGURE_AC --> AUTOTOOLS
    USERCONFIG --> MSVC
    CMAKELIST --> CMAKE
    PRESETS --> CMAKE
    
    AUTOTOOLS --> CONFIG_HPP
    CMAKE --> CONFIG_HPP
    MSVC --> USERCONFIG
    
    CONFIG_HPP --> QLDEFINES
    CONFIG_HPP --> VERSION
    
    AUTOTOOLS --> LINUX
    CMAKE --> LINUX
    CMAKE --> WINDOWS
    MSVC --> WINDOWS
    AUTOTOOLS --> MACOS
    CMAKE --> MACOS
```

Sources: [configure.ac:1-576](), [CMakeLists.txt:1-287](), [ql/userconfig.hpp:1-165](), [CMakePresets.json:1-360]()

### Autotools Build System

The Autotools system is the primary build mechanism for Unix-like systems, configured through `configure.ac`. It provides extensive configuration options and automatic dependency detection:

```mermaid
graph LR
    subgraph "Autotools Flow"
        AUTOGEN["autogen.sh<br/>Generate build files"]
        CONFIGURE["configure<br/>Platform detection"]
        MAKE["make<br/>Compilation"]
        INSTALL["make install<br/>Installation"]
    end
    
    subgraph "Configuration Detection"
        BOOST_CHECK["QL_CHECK_BOOST<br/>Boost library detection"]
        CPP17_CHECK["QL_CHECK_CPP17<br/>C++17 support check"]
        OPENMP_CHECK["AC_OPENMP<br/>OpenMP detection"]
        THREAD_CHECK["Threading support<br/>Sessions/Observer pattern"]
    end
    
    subgraph "Generated Files"
        MAKEFILES["Makefile hierarchy<br/>Per-directory builds"]
        CONFIG_H["ql/config.hpp<br/>Feature definitions"]
        QUANTLIB_CONFIG["quantlib-config<br/>pkg-config script"]
    end
    
    AUTOGEN --> CONFIGURE
    CONFIGURE --> MAKE
    MAKE --> INSTALL
    
    CONFIGURE --> BOOST_CHECK
    CONFIGURE --> CPP17_CHECK
    CONFIGURE --> OPENMP_CHECK
    CONFIGURE --> THREAD_CHECK
    
    CONFIGURE --> MAKEFILES
    CONFIGURE --> CONFIG_H
    CONFIGURE --> QUANTLIB_CONFIG
```

Sources: [configure.ac:30-79](), [configure.ac:451-576]()

### CMake Build System

CMake provides cross-platform build support with modern tooling integration:

The CMake system supports extensive configuration through options and presets, as defined in the main `CMakeLists.txt`. Key configuration variables include build type selection, compiler options, and feature toggles:

| Option | Default | Description |
|--------|---------|-------------|
| `QL_BUILD_EXAMPLES` | ON | Build example programs |
| `QL_BUILD_TEST_SUITE` | ON | Build test suite |
| `QL_ENABLE_OPENMP` | OFF | Enable OpenMP support |
| `QL_USE_STD_CLASSES` | OFF | Use std library classes |
| `QL_TAGGED_LAYOUT` | MSVC only | Use layout tags in library names |

Sources: [CMakeLists.txt:42-72](), [CMakeLists.txt:227-245]()

## Configuration Options

QuantLib provides extensive configuration options to customize library behavior and feature sets. These options are managed differently across build systems:

### Feature Configuration Matrix

```mermaid
graph TD
    subgraph "Error Handling Options"
        ERROR_FUNC["QL_ERROR_FUNCTIONS<br/>Add function info to errors"]
        ERROR_LINES["QL_ERROR_LINES<br/>Add file/line info to errors"]
        TRACING["QL_ENABLE_TRACING<br/>Runtime tracing support"]
        SAFETY["QL_EXTRA_SAFETY_CHECKS<br/>Additional runtime checks"]
    end
    
    subgraph "Threading Options"
        SESSIONS["QL_ENABLE_SESSIONS<br/>Per-thread singletons"]
        THREAD_SAFE["QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN<br/>Thread-safe observers"]
        PARALLEL_TESTS["QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER<br/>Parallel test execution"]
    end
    
    subgraph "Library Integration"
        STD_ANY["QL_USE_STD_ANY<br/>std::any vs boost::any"]
        STD_OPTIONAL["QL_USE_STD_OPTIONAL<br/>std::optional vs boost::optional"]
        STD_PTR["QL_USE_STD_SHARED_PTR<br/>std::shared_ptr vs boost::shared_ptr"]
        INDEXED_COUPON["QL_USE_INDEXED_COUPON<br/>Indexed vs par coupons"]
    end
    
    subgraph "Advanced Features"
        HIGH_RES_DATE["QL_HIGH_RESOLUTION_DATE<br/>Microsecond date precision"]
        THROW_CYCLES["QL_THROW_IN_CYCLES<br/>Exception on notification cycles"]
        FASTER_LAZY["QL_FASTER_LAZY_OBJECTS<br/>Optimized lazy evaluation"]
        NULL_FUNCTIONS["QL_NULL_AS_FUNCTIONS<br/>Null as template functions"]
    end
```

Sources: [configure.ac:91-380](), [ql/userconfig.hpp:36-163](), [CMakeLists.txt:46-69]()

### Configuration Methods by Platform

The configuration approach varies by platform and build system:

**Linux/Unix (Autotools)**: Configuration options are passed as flags to the `configure` script, which generates `ql/config.hpp` with appropriate preprocessor definitions.

**Windows (Manual)**: Options are manually defined in `ql/userconfig.hpp` by uncommenting relevant `#define` statements.

**CMake (Cross-platform)**: Options are set as CMake variables, either via command line (`-DQL_OPTION=ON`) or through CMake presets.

Sources: [Docs/pages/config.docs:27-37](), [ql/userconfig.hpp:28-31]()

## Platform Support

### Multi-Platform Build Matrix

QuantLib's CI system validates builds across multiple platforms and configurations:

```mermaid
graph TB
    subgraph "Linux Builds"
        GCC_BUILDS["GCC 8-14<br/>Various Boost versions"]
        CLANG_BUILDS["Clang 7-20<br/>LLVM toolchain"]
        CPP_STANDARDS["C++17/20/23/26<br/>Language standard tests"]
    end
    
    subgraph "Windows Builds"
        MSVC2019["Visual Studio 2019<br/>Boost 1.77"]
        MSVC2022["Visual Studio 2022<br/>Boost 1.88"]
        PLATFORMS_WIN["x64 + Win32<br/>Multiple architectures"]
    end
    
    subgraph "macOS Builds"
        INTEL_MAC["macOS 13 (Intel)<br/>Autotools + CMake"]
        ARM_MAC["macOS 14 (Apple Silicon)<br/>Native ARM64 build"]
    end
    
    subgraph "Special Builds"
        UNITY["Unity Build<br/>Single compilation unit"]
        SANITIZERS["Address/Thread Sanitizers<br/>Memory safety validation"]
        STATIC_ANALYSIS["Clang-tidy + MSVC Analysis<br/>Code quality checks"]
    end
```

Sources: [.github/workflows/linux.yml:12-146](), [.github/workflows/msvc.yml:9-17](), [.github/workflows/macos.yml:9]()

### CMake Platform Presets

The `CMakePresets.json` file defines platform-specific build configurations:

**Linux Presets**: Support for both GCC and Clang compilers with Make and Ninja generators.
**Windows Presets**: MSVC and Clang-cl compiler support with architecture-specific configurations.
**macOS Presets**: Apple Silicon (ARM64) native build support.

Sources: [CMakePresets.json:45-94](), [CMakePresets.json:18-43]()

## CI/CD Integration

### GitHub Actions Workflow Architecture

```mermaid
graph TD
    subgraph "Primary Workflows"
        LINUX_CI["linux.yml<br/>Main Linux builds"]
        CMAKE_CI["cmake.yml<br/>CMake cross-platform"]
        MSVC_CI["msvc.yml<br/>Windows MSVC builds"]
        MACOS_CI["macos.yml<br/>macOS builds"]
    end
    
    subgraph "Extended Testing"
        FULL_MATRIX["linux-full-tests.yml<br/>Comprehensive compiler matrix"]
        NONDEFAULT["*-nondefault.yml<br/>Non-standard configurations"]
        SANITIZER["sanitizer.yml<br/>Memory safety testing"]
    end
    
    subgraph "Code Quality"
        TIDY["tidy.yml<br/>Clang-tidy fixes"]
        HEADERS["headers.yml<br/>Single header compilation"]
        FILELISTS["filelists.yml<br/>Build file validation"]
        COVERAGE["coveralls.yml<br/>Code coverage reporting"]
    end
    
    subgraph "Maintenance"
        COPYRIGHTS["copyrights.yml<br/>License updates"]
        GENERATED["generated-headers.yml<br/>Auto-generated file updates"]
        MISSPELL["misspell.yml<br/>Typo detection"]
    end
```

Sources: [.github/workflows/linux.yml:1-2](), [.github/workflows/cmake.yml:1-2](), [.github/workflows/tidy.yml:1-6]()

### Build Caching Strategy

The CI system implements sophisticated caching to optimize build times:

**ccache Integration**: Compiler cache used across Linux and macOS builds to reuse compiled objects.
**sccache Integration**: Windows equivalent providing similar compilation acceleration.
**Dependency Caching**: Boost libraries and other dependencies cached between workflow runs.

Sources: [.github/workflows/linux.yml:150-157](), [.github/workflows/cmake.yml:67-76]()

## Version Management

### Version Information Flow

```mermaid
graph LR
    subgraph "Version Sources"
        CONFIGURE_VERSION["configure.ac:2<br/>AC_INIT version"]
        CMAKE_VERSION["CMakeLists.txt:7-10<br/>QUANTLIB_VERSION_*"]
        VERSION_HPP["ql/version.hpp:34-37<br/>QL_VERSION macros"]
    end
    
    subgraph "Generated Artifacts"
        QUANTLIB_CONFIG["quantlib-config<br/>pkg-config script"]
        PC_FILE["quantlib.pc<br/>pkg-config metadata"]
        CONFIG_HPP["ql/config.hpp<br/>Runtime configuration"]
    end
    
    subgraph "Runtime Components"
        COMPILED_VERSION["compiledBoostVersion()<br/>Boost compatibility check"]
        VERSION_CHECK["Version consistency<br/>Library vs headers"]
    end
    
    CONFIGURE_VERSION --> QUANTLIB_CONFIG
    CMAKE_VERSION --> PC_FILE
    VERSION_HPP --> CONFIG_HPP
    
    CONFIG_HPP --> COMPILED_VERSION
    COMPILED_VERSION --> VERSION_CHECK
```

Sources: [configure.ac:2-4](), [CMakeLists.txt:7-16](), [ql/version.hpp:34-37](), [ql/version.cpp:38-41]()

The version management system ensures consistency across build systems and provides runtime validation. The `compiledBoostVersion()` function enables verification that client code uses compatible Boost versions with the compiled library.

Sources: [ql/version.cpp:38-41](), [test-suite/compiledboostversion.cpp:34-40](), [configure.ac:212-221](), [CMakeLists.txt:203-223]()

---

# Page: Build Systems

# Build Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-latest-runners.yml](.github/workflows/cmake-latest-runners.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coveralls.yml](.github/workflows/coveralls.yml)
- [.github/workflows/devenv-images.yml](.github/workflows/devenv-images.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/filelists.yml](.github/workflows/filelists.yml)
- [.github/workflows/headers.yml](.github/workflows/headers.yml)
- [.github/workflows/linux-full-tests.yml](.github/workflows/linux-full-tests.yml)
- [.github/workflows/linux-nondefault.yml](.github/workflows/linux-nondefault.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos-nondefault.yml](.github/workflows/macos-nondefault.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/msvc-all-configs.yml](.github/workflows/msvc-all-configs.yml)
- [.github/workflows/msvc-analysis.yml](.github/workflows/msvc-analysis.yml)
- [.github/workflows/msvc-nondefault.yml](.github/workflows/msvc-nondefault.yml)
- [.github/workflows/msvc.yml](.github/workflows/msvc.yml)
- [.github/workflows/sanitizer.yml](.github/workflows/sanitizer.yml)
- [.github/workflows/test-times.yml](.github/workflows/test-times.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [QuantLib.sln](QuantLib.sln)
- [configure.ac](configure.ac)
- [dockerfiles/ci.Dockerfile](dockerfiles/ci.Dockerfile)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



## Purpose and Scope

This document explains the three parallel build systems used to compile QuantLib across different platforms: **Autotools** (for Linux/Unix), **CMake** (cross-platform), and **Visual Studio** projects (for Windows). Each system provides equivalent functionality but is optimized for different development environments. 

For information about configuration options and feature flags that these build systems expose, see [Configuration Options](#4.2). For platform-specific build instructions and compiler requirements, see [Platform Support](#4.3).

---

## Build System Architecture Overview

QuantLib maintains three independent but synchronized build configurations:

```mermaid
graph TB
    subgraph "Source Configuration"
        USERCONFIG[ql/userconfig.hpp<br/>Manual Windows config]
        CFGTEMPLATE[ql/config.hpp.cfg<br/>CMake template]
    end
    
    subgraph "Build System Definitions"
        CONFIGURE["configure.ac<br/>Autotools configuration<br/>Version: 1.42-dev"]
        CMAKE["CMakeLists.txt<br/>CMake configuration<br/>Version: 1.42-dev"]
        VCXPROJ["QuantLib.vcxproj<br/>Visual Studio project"]
        PRESETS["CMakePresets.json<br/>30+ preset configs"]
    end
    
    subgraph "Generated Build Files"
        MAKEFILE[Makefiles<br/>Unix Make]
        NINJAFILE[build.ninja<br/>Ninja]
        VCBUILD[MSBuild files<br/>Visual Studio]
        CONFIGHEADER[ql/config.hpp<br/>Generated]
    end
    
    subgraph "Build Outputs"
        LIBQL["libQuantLib.a/.so<br/>Static/shared library"]
        TESTSUITE["quantlib-test-suite<br/>Test executable"]
        BENCHMARK["quantlib-benchmark<br/>Benchmark executable"]
        EXAMPLES["Example programs<br/>20+ executables"]
    end
    
    CONFIGURE --> MAKEFILE
    CMAKE --> NINJAFILE
    CMAKE --> VCBUILD
    PRESETS --> CMAKE
    VCXPROJ --> VCBUILD
    CFGTEMPLATE --> CONFIGHEADER
    USERCONFIG -.Windows only.-> CONFIGHEADER
    
    MAKEFILE --> LIBQL
    NINJAFILE --> LIBQL
    VCBUILD --> LIBQL
    
    LIBQL --> TESTSUITE
    LIBQL --> BENCHMARK
    LIBQL --> EXAMPLES
    
    style CONFIGURE fill:#e1f5ff
    style CMAKE fill:#e1f5ff
    style VCXPROJ fill:#e1f5ff
    style PRESETS fill:#ffe1e1
```

**Diagram: QuantLib Build System Architecture**

The three systems operate independently but produce equivalent outputs. Configuration consistency is maintained through manual synchronization of version numbers and feature flags across [configure.ac:2-4](), [CMakeLists.txt:7-10](), and [ql/version.hpp:35-38]().

**Sources:** [configure.ac:1-577](), [CMakeLists.txt:1-287](), [CMakePresets.json:1-360](), [QuantLib.sln:1-13]()

---

## Autotools Build System

The Autotools build system is the traditional Unix/Linux build method, using GNU Autoconf and Automake.

### Configuration Entry Point

The primary configuration file is `configure.ac`, which defines:

| Configuration Aspect | Location | Description |
|---------------------|----------|-------------|
| Package identity | [configure.ac:2-4]() | Name: "QuantLib", Version: "1.42-dev" |
| Build prerequisites | [configure.ac:5]() | Requires Autoconf 2.62+ |
| Compiler detection | [configure.ac:47-50]() | `AC_PROG_CC`, `AC_PROG_CXX`, `AC_PROG_CPP` |
| C++17 requirement | [configure.ac:67-68]() | `QL_CHECK_CPP17` macro |
| Boost detection | [configure.ac:35-43,74]() | `--with-boost-include` option |
| OpenMP support | [configure.ac:56-65]() | `--enable-openmp` option |
| Output generation | [configure.ac:451-575]() | 80+ Makefile.am configurations |

### Feature Flag System

Autotools exposes all configuration options via `--enable-*` and `--disable-*` flags:

```mermaid
graph LR
    subgraph "Configure Options"
        ERRFUNC["--enable-error-functions"]
        ERRLINES["--enable-error-lines"]
        TRACING["--enable-tracing"]
        SAFETY["--enable-extra-safety-checks"]
        INDEXED["--enable-indexed-coupons"]
        SESSIONS["--enable-sessions"]
        TSAFE["--enable-thread-safe-observer-pattern"]
        INTRADAY["--enable-intraday"]
        CYCLES["--enable-throwing-in-cycles"]
        LAZY["--enable-faster-lazy-objects"]
        STDANY["--enable-std-any"]
        STDOPT["--enable-std-optional"]
        STDPTR["--enable-std-pointers"]
        STDCLS["--enable-std-classes"]
        NULLFN["--enable-null-as-functions"]
        PARALLEL["--enable-parallel-unit-test-runner"]
        UNITY["--enable-unity-build"]
    end
    
    subgraph "Generated Config"
        CFGHPP["ql/config.hpp<br/>C preprocessor defines"]
    end
    
    ERRFUNC --> CFGHPP
    ERRLINES --> CFGHPP
    TRACING --> CFGHPP
    SAFETY --> CFGHPP
    INDEXED --> CFGHPP
    SESSIONS --> CFGHPP
    TSAFE --> CFGHPP
    INTRADAY --> CFGHPP
    CYCLES --> CFGHPP
    LAZY --> CFGHPP
    STDANY --> CFGHPP
    STDOPT --> CFGHPP
    STDPTR --> CFGHPP
    STDCLS --> CFGHPP
    NULLFN --> CFGHPP
    PARALLEL --> CFGHPP
    UNITY -.build mode.-> CFGHPP
```

**Diagram: Autotools Configuration Flag Mapping**

Each `--enable-*` flag maps to a C preprocessor macro definition in the generated `ql/config.hpp`. For example:
- `--enable-error-functions` → `#define QL_ERROR_FUNCTIONS 1` [configure.ac:91-104]()
- `--enable-sessions` → `#define QL_ENABLE_SESSIONS 1` [configure.ac:169-184]()
- `--enable-std-classes` → enables `QL_USE_STD_ANY`, `QL_USE_STD_OPTIONAL`, `QL_USE_STD_SHARED_PTR` [configure.ac:323-340]()

### Build Workflow

```mermaid
graph TB
    AUTOGEN["./autogen.sh<br/>Generate configure script"]
    CONFIGURE["./configure [OPTIONS]<br/>Platform detection<br/>Feature selection"]
    MAKE["make -j N<br/>Parallel compilation"]
    TEST["make check<br/>Run test suite"]
    INSTALL["make install<br/>Install to prefix"]
    
    AUTOGEN --> CONFIGURE
    CONFIGURE --> MAKE
    MAKE --> TEST
    TEST --> INSTALL
    
    CONFIGURE -.generates.-> MAKEFILES["Makefiles in<br/>ql/ and subdirs"]
    CONFIGURE -.generates.-> CONFIG["ql/config.hpp"]
    MAKE -.builds.-> LIBQL["libQuantLib.a/.so"]
    MAKE -.builds.-> TESTS["test-suite/quantlib-test-suite"]
```

**Diagram: Autotools Build Workflow**

**Sources:** [configure.ac:1-577](), [.github/workflows/linux.yml:166-170](), [.github/workflows/linux-full-tests.yml:219-223]()

---

## CMake Build System

CMake provides a cross-platform build configuration that works on Linux, macOS, and Windows.

### Main Configuration File

The [CMakeLists.txt:1-287]() file defines the complete build:

| Section | Lines | Purpose |
|---------|-------|---------|
| Version policy | [1-4]() | Requires CMake 3.15+, sets CMP0091 for MSVC runtime |
| Version info | [6-18]() | Package name, version (1.42-dev), bug report URL |
| C++ standard | [73-85]() | Requires C++17 minimum, disables compiler extensions |
| Options | [42-71]() | 30+ `option()` declarations for feature flags |
| Dependencies | [164-191]() | Boost, OpenMP, Threads detection |
| Subdirectories | [255-266]() | Adds ql/, Examples/, test-suite/ |
| Installation | [211-224]() | Generates quantlib-config script and .pc file |

### CMake Options vs Autotools Flags

CMake options directly parallel Autotools configure flags:

| Autotools Flag | CMake Option | Default |
|---------------|--------------|---------|
| `--enable-openmp` | `QL_ENABLE_OPENMP` | OFF |
| `--enable-sessions` | `QL_ENABLE_SESSIONS` | OFF |
| `--enable-thread-safe-observer-pattern` | `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` | OFF |
| `--enable-error-functions` | `QL_ERROR_FUNCTIONS` | OFF |
| `--enable-extra-safety-checks` | `QL_EXTRA_SAFETY_CHECKS` | OFF |
| `--enable-std-classes` | `QL_USE_STD_CLASSES` | OFF |
| `--enable-unity-build` | Unity build handled via `CMAKE_UNITY_BUILD` | - |

Options are set via `-DQL_OPTION_NAME=ON/OFF` on the CMake command line or in CMakePresets.json.

**Sources:** [CMakeLists.txt:42-71](), [configure.ac:56-427]()

### CMake Presets

The [CMakePresets.json:1-360]() file provides 30+ pre-configured build configurations:

```mermaid
graph TB
    subgraph "Platform Base Presets"
        WINBASE["windows-base<br/>x64 architecture"]
        LINUXBASE["linux-base<br/>GCC/Clang detection"]
        APPLEBASE["apple-arm64-base<br/>ARM64 architecture"]
    end
    
    subgraph "Compiler Variants"
        WINMSVC["windows-msvc-base<br/>cl.exe compiler"]
        WINCLANG["windows-clang-base<br/>clang-cl.exe"]
        LINUXGCC["linux-gcc-base<br/>g++ compiler"]
        LINUXCLANG["linux-clang-base<br/>clang++ compiler"]
    end
    
    subgraph "Generator Variants"
        NINJA["ninja<br/>Ninja generator"]
        MAKE["make<br/>Unix Makefiles"]
    end
    
    subgraph "Build Type Variants"
        RELEASE["_release<br/>CMAKE_BUILD_TYPE=Release"]
        DEBUG["_debug<br/>CMAKE_BUILD_TYPE=Debug"]
        RELWITHDEB["_relwithdebinfo<br/>CMAKE_BUILD_TYPE=RelWithDebInfo"]
    end
    
    subgraph "CI-Specific Presets"
        LINUXCI["linux-ci-build-with-nonstandard-options<br/>Sessions, thread-safe, intraday, etc."]
        WINCI["windows-ci-build-with-nonstandard-options<br/>Unity build + all features"]
    end
    
    WINBASE --> WINMSVC
    WINBASE --> WINCLANG
    LINUXBASE --> LINUXGCC
    LINUXBASE --> LINUXCLANG
    
    WINMSVC --> NINJA
    LINUXGCC --> MAKE
    LINUXGCC --> NINJA
    
    NINJA --> RELEASE
    NINJA --> DEBUG
    MAKE --> RELEASE
    
    LINUXGCC --> LINUXCI
    WINMSVC --> WINCI
```

**Diagram: CMake Preset Inheritance Hierarchy**

Presets use inheritance to compose configurations. For example:
- `linux-gcc-ninja-release` inherits from `ninja`, `linux-gcc-base`, `make`, and `_release` [CMakePresets.json:202-208]()
- `linux-ci-build-with-nonstandard-options` enables non-default features for CI testing [CMakePresets.json:289-309]()
- `windows-ci-build-with-nonstandard-options` tests Windows with unity builds [CMakePresets.json:311-330]()

### CMake Build Workflow

```mermaid
graph TB
    PRESET["cmake --preset <name><br/>OR<br/>cmake -B build -DOPTIONS..."]
    BUILD["cmake --build build"]
    TEST["ctest<br/>OR<br/>./build/test-suite/quantlib-test-suite"]
    INSTALL["cmake --install build"]
    
    PRESET --> BUILD
    BUILD --> TEST
    TEST --> INSTALL
    
    PRESET -.generates.-> BUILDFILES["build/ directory<br/>Ninja/Make/MSBuild files"]
    PRESET -.generates.-> CONFIG["build/ql/config.hpp<br/>from ql/config.hpp.cfg"]
    BUILD -.builds.-> LIBQL["build/ql/libQuantLib*"]
```

**Diagram: CMake Build Workflow**

The CMake workflow is invoked in CI as:
- Linux: [.github/workflows/cmake.yml:25-31]() using Ninja generator
- Windows: [.github/workflows/cmake.yml:94-104]() using Ninja with MSVC
- macOS: [.github/workflows/cmake.yml:208-214]() using Ninja with Clang

**Sources:** [CMakeLists.txt:1-287](), [CMakePresets.json:1-360](), [.github/workflows/cmake.yml:1-219]()

---

## Visual Studio Build System

The Visual Studio build uses native `.vcxproj` project files and a `.sln` solution file.

### Solution Structure

The [QuantLib.sln:1-13]() file defines the solution structure:

```mermaid
graph TB
    SLN["QuantLib.sln<br/>Visual Studio Solution"]
    
    subgraph "Core Projects"
        QUANTLIB["QuantLib.vcxproj<br/>Main library project"]
        TESTSUITE["testsuite.vcxproj<br/>Test suite"]
    end
    
    subgraph "Example Projects"
        EX1["MulticurveBootstrapping.vcxproj"]
        EX2["EquityOption.vcxproj"]
        EX3["AsianOption.vcxproj"]
        EX4["BermudanSwaption.vcxproj"]
        EX5["Bonds.vcxproj"]
        EX6["... 15+ more examples"]
    end
    
    SLN --> QUANTLIB
    SLN --> TESTSUITE
    SLN --> EX1
    SLN --> EX2
    SLN --> EX3
    SLN --> EX4
    SLN --> EX5
    SLN --> EX6
    
    TESTSUITE -.depends on.-> QUANTLIB
    EX1 -.depends on.-> QUANTLIB
    EX2 -.depends on.-> QUANTLIB
```

**Diagram: Visual Studio Solution Structure**

The solution contains the main QuantLib library, test suite, and 20+ example projects grouped under an "Examples" solution folder [QuantLib.sln:49]().

### Build Configurations

Visual Studio projects support four configurations across two platforms:

| Configuration | Platform | Runtime Linking |
|--------------|----------|----------------|
| Release | Win32, x64 | Dynamic (`/MD`) |
| Debug | Win32, x64 | Dynamic (`/MDd`) |
| Release (static runtime) | Win32, x64 | Static (`/MT`) |
| Debug (static runtime) | Win32, x64 | Static (`/MTd`) |

These are defined in the global solution configuration [QuantLib.sln:52-60]() and invoked via:
```
msbuild QuantLib.sln /property:Configuration="Release" /property:Platform=x64
```

### Local Build Properties

Visual Studio builds require a local `Build.props` file that specifies the Boost location. CI workflows copy platform-specific templates:
- Standard config: [.github/workflows/msvc.yml:34-37]() copies `.ci/VS2019.props` or `.ci/VS2022.props`
- Non-default config: [.github/workflows/msvc-nondefault.yml:34-38]() copies `.ci/VS2019.alt.props` or `.ci/VS2022.alt.props`
- Feature flags: [.github/workflows/msvc-nondefault.yml:38]() copies `.ci/userconfig2019.alt.hpp` to `ql/userconfig.hpp`

### Unity Build Support

Unity builds (combining multiple source files into one translation unit) are enabled via `Directory.Build.props`:
- CI copies `.ci/Unity.props` to the root directory [.github/workflows/msvc.yml:39-42]()
- This is automatically picked up by MSBuild for all projects

**Sources:** [QuantLib.sln:1-13](), [.github/workflows/msvc.yml:1-56](), [.github/workflows/msvc-nondefault.yml:1-57]()

---

## Configuration File Synchronization

The three build systems generate a common configuration header `ql/config.hpp` through different mechanisms:

```mermaid
graph TB
    subgraph "Configuration Sources"
        USERCONFIG["ql/userconfig.hpp<br/>Manual Windows defaults<br/>Lines 36-162"]
        CFGTEMPLATE["ql/config.hpp.cfg<br/>CMake template<br/>Lines 24-45"]
        CONFIGURE["configure.ac<br/>Autotools macros<br/>Lines 91-379"]
    end
    
    subgraph "Generated Configuration"
        CONFIGHPP["ql/config.hpp<br/>Platform-specific defines"]
    end
    
    subgraph "Feature Macro Examples"
        M1["QL_ERROR_FUNCTIONS"]
        M2["QL_ERROR_LINES"]
        M3["QL_ENABLE_SESSIONS"]
        M4["QL_USE_STD_ANY"]
        M5["QL_USE_STD_OPTIONAL"]
        M6["QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER"]
    end
    
    USERCONFIG -.Windows MSVC.-> CONFIGHPP
    CFGTEMPLATE --CMake-->|configure_file| CONFIGHPP
    CONFIGURE --Autotools-->|AC_DEFINE| CONFIGHPP
    
    CONFIGHPP --> M1
    CONFIGHPP --> M2
    CONFIGHPP --> M3
    CONFIGHPP --> M4
    CONFIGHPP --> M5
    CONFIGHPP --> M6
```

**Diagram: Configuration Header Generation**

### Configuration Mechanisms

| Build System | Input File | Output File | Mechanism |
|-------------|-----------|-------------|-----------|
| Autotools | configure.ac | ql/config.hpp | `AC_CONFIG_HEADERS` + `AC_DEFINE` macros [configure.ac:8,100-103]() |
| CMake | ql/config.hpp.cfg | build/ql/config.hpp | `configure_file()` with `@VAR@` substitution [CMakeLists.txt:207-208]() |
| Visual Studio | ql/userconfig.hpp | (read directly) | Manual `#define` statements [ql/userconfig.hpp:36-162]() |

### Version Number Synchronization

Version numbers must be manually synchronized across multiple files:

| File | Version Definition | Line |
|------|-------------------|------|
| configure.ac | `AC_INIT([QuantLib], [1.42-dev], ...)` | [2]() |
| CMakeLists.txt | `set(PACKAGE_VERSION "1.42-dev")` | [14]() |
| ql/version.hpp | `#define QL_VERSION "1.42-dev"` | [35]() |
| ql/version.hpp | `#define QL_HEX_VERSION 0x01420000` | [38]() |

As documented in [tools/version_number.txt:1-10](), updating these files requires:
1. Manual edit of configure.ac and ql/version.hpp
2. Run `./autogen.sh && ./configure` to propagate to other Autotools-generated files

**Sources:** [configure.ac:2,8,100-379](), [CMakeLists.txt:14,207-208](), [ql/config.hpp.cfg:24-45](), [ql/userconfig.hpp:36-162](), [tools/version_number.txt:1-10]()

---

## Build Outputs and Artifacts

All three build systems produce equivalent output artifacts:

```mermaid
graph TB
    subgraph "Library Output"
        STATIC["libQuantLib.a<br/>libQuantLib.lib<br/>Static library"]
        SHARED["libQuantLib.so<br/>libQuantLib.dylib<br/>libQuantLib.dll<br/>Shared library"]
    end
    
    subgraph "Executable Outputs"
        TESTS["quantlib-test-suite<br/>QuantLib-test-suite-*.exe<br/>Unit test runner"]
        BENCH["quantlib-benchmark<br/>QuantLib-benchmark-*.exe<br/>Performance benchmark"]
    end
    
    subgraph "Example Executables"
        EX["20+ example programs<br/>EquityOption, AsianOption,<br/>BermudanSwaption, etc."]
    end
    
    subgraph "Development Files"
        HEADERS["ql/*.hpp<br/>Header file tree"]
        PKGCONFIG["quantlib.pc<br/>pkg-config metadata"]
        QLCONFIG["quantlib-config<br/>Shell script for flags"]
        CMAKE_CONFIG["QuantLibConfig.cmake<br/>CMake package config"]
    end
    
    BUILD["Build Process"] --> STATIC
    BUILD --> SHARED
    BUILD --> TESTS
    BUILD --> BENCH
    BUILD --> EX
    
    INSTALL["make install<br/>cmake --install"] --> HEADERS
    INSTALL --> PKGCONFIG
    INSTALL --> QLCONFIG
    INSTALL --> CMAKE_CONFIG
```

**Diagram: Build Output Artifacts**

### Library Naming Conventions

Static and shared libraries use platform-specific naming:

| Platform | Static Library | Shared Library |
|----------|---------------|----------------|
| Linux | `libQuantLib.a` | `libQuantLib.so` |
| macOS | `libQuantLib.a` | `libQuantLib.dylib` |
| Windows (MSVC) | `QuantLib-x64-mt.lib` (tagged) | `QuantLib-x64-mt.dll` (if dynamic runtime) |

Windows builds support tagged library names [CMakeLists.txt:228-245]() with suffixes indicating:
- Platform: `-x64` for 64-bit
- Threading: `-mt` for multi-threaded
- Runtime: `-s` for static runtime, `-gd` for debug dynamic runtime

### Installation Directories

| Artifact | Autotools | CMake | Visual Studio |
|----------|-----------|-------|---------------|
| Headers | `${prefix}/include/ql/` | `${QL_INSTALL_INCLUDEDIR}/` | `C:\Program Files (x86)\QuantLib\include\` |
| Libraries | `${prefix}/lib/` | `${QL_INSTALL_LIBDIR}/` | `C:\Program Files (x86)\QuantLib\lib\` |
| Executables | `${prefix}/bin/` | `${QL_INSTALL_BINDIR}/` | `C:\Program Files (x86)\QuantLib\bin\` |
| Examples | (optional) | `${QL_INSTALL_EXAMPLESDIR}/` | (not installed) |

**Sources:** [CMakeLists.txt:33-39,228-245](), [configure.ac:572-575]()

---

## Dependency Management

All build systems require the Boost C++ libraries as a core dependency.

### Boost Version Requirements

```mermaid
graph TB
    subgraph "Minimum Boost Versions"
        BASE["Boost 1.58.0<br/>Base requirement<br/>for C++17"]
        CPP20["Boost 1.75.0<br/>Required for C++20+<br/>compilation"]
    end
    
    subgraph "Optional Boost Components"
        SIGNALS2["Boost.Signals2<br/>Required if:<br/>QL_ENABLE_SESSIONS OR<br/>QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN"]
        INTERPROCESS["Boost.Test.Interprocess<br/>Required if:<br/>QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER"]
        UNITTEST["Boost.Test<br/>Required for:<br/>test-suite compilation"]
    end
    
    subgraph "Detection Mechanism"
        AUTO_BOOST["configure.ac:<br/>QL_CHECK_BOOST macro"]
        CMAKE_BOOST["CMakeLists.txt:<br/>find_package(Boost)"]
        MSVC_BOOST["Build.props:<br/>Manual BOOST_ROOT"]
    end
    
    BASE -.if C++ >= 20.-> CPP20
    BASE --> SIGNALS2
    BASE --> INTERPROCESS
    BASE --> UNITTEST
    
    AUTO_BOOST --> BASE
    CMAKE_BOOST --> BASE
    MSVC_BOOST --> BASE
```

**Diagram: Boost Dependency Structure**

### Boost Configuration by Build System

| Build System | Configuration Method | Lines |
|--------------|---------------------|-------|
| Autotools | `--with-boost-include=PATH` flag | [configure.ac:35-43]() |
| CMake | `BOOST_ROOT` environment variable or `find_package(Boost ${QL_BOOST_VERSION})` | [CMakeLists.txt:151-167]() |
| Visual Studio | `BOOST_ROOT` in Build.props, Boost auto-linking disabled | Manual setup |

### Boost Version Checking

CMake automatically selects the appropriate minimum Boost version [CMakeLists.txt:151-158]():
```cmake
if (CMAKE_CXX_STANDARD GREATER_EQUAL 20)
    set(QL_BOOST_VERSION 1.75.0)
else()
    set(QL_BOOST_VERSION 1.58.0)
endif()
```

Sessions and thread-safe observer pattern require Boost 1.58+ [configure.ac:205-210](), while parallel test runner requires 1.59+ [configure.ac:375-376]().

### Boost Linking

CMake disables Boost auto-linking to avoid conflicts [CMakeLists.txt:170]():
```cmake
add_compile_definitions(BOOST_ALL_NO_LIB)
```

This requires explicit library linking for components like Boost.Test.

### Other Dependencies

| Dependency | Purpose | Configuration |
|-----------|---------|---------------|
| OpenMP | Parallel computation | `--enable-openmp` / `QL_ENABLE_OPENMP` |
| Threads | Sessions and thread-safe observer | Automatic when features enabled [CMakeLists.txt:182-191]() |
| rt (Linux) | Parallel test runner IPC | Detected on Unix systems [CMakeLists.txt:185-186]() |

**Sources:** [configure.ac:35-43,74,205-210,375-376](), [CMakeLists.txt:151-191]()

---

## Build System Usage in CI/CD

The CI/CD infrastructure validates all three build systems across multiple platforms and configurations.

### CI Platform Matrix

| Workflow | Build System | Platforms | Compilers |
|----------|-------------|-----------|-----------|
| [.github/workflows/linux.yml]() | Autotools | Ubuntu 20.04-25.10 | GCC 8-15, Clang 7-21 |
| [.github/workflows/cmake.yml]() | CMake | Ubuntu, Windows, macOS | GCC, Clang, MSVC |
| [.github/workflows/msvc.yml]() | Visual Studio | Windows Server 2022 | MSVC v142 (2019), v143 (2022) |

### Build Validation Steps

```mermaid
graph TB
    CHECKOUT["Checkout code"]
    SETUP["Setup dependencies<br/>Boost, compilers, tools"]
    BUILD["Compile library<br/>+ test suite + examples"]
    TEST["Run test-suite<br/>quantlib-test-suite"]
    EXAMPLES["Run all examples"]
    GLOBAL["Check global header<br/>#include <ql/quantlib.hpp>"]
    
    CHECKOUT --> SETUP
    SETUP --> BUILD
    BUILD --> TEST
    TEST --> EXAMPLES
    EXAMPLES --> GLOBAL
```

**Diagram: CI Validation Workflow**

Each workflow performs identical validation:
1. Compile with warnings as errors
2. Run full test suite with `--log_level=message`
3. Execute all example programs
4. Verify global header compiles standalone

### Scheduled Extended Testing

Weekly scheduled workflows test additional configurations:
- [.github/workflows/linux-full-tests.yml]() - Full compiler matrix (all GCC/Clang versions)
- [.github/workflows/linux-nondefault.yml]() - Non-default feature combinations
- [.github/workflows/msvc-nondefault.yml]() - All MSVC configurations (Win32/x64, static/dynamic runtime)
- [.github/workflows/msvc-all-configs.yml]() - All Debug/Release variations

**Sources:** [.github/workflows/linux.yml:1-186](), [.github/workflows/cmake.yml:1-219](), [.github/workflows/msvc.yml:1-56](), [.github/workflows/linux-full-tests.yml:1-236]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



## Purpose and Scope

This document describes all available configuration options for building and customizing QuantLib's behavior. These options control threading models, standard library usage, error reporting, calculation semantics, and build-time features. For information about the build systems themselves (Autotools, CMake, Visual Studio), see [Build Systems](#4.1). For platform-specific configurations, see [Platform Support](#4.3).

Configuration options are set differently depending on the build system:
- **Autotools**: Pass flags to `./configure` (e.g., `--enable-sessions`)
- **CMake**: Set via `-D` flags or CMakePresets.json (e.g., `-DQL_ENABLE_SESSIONS=ON`)
- **Visual Studio**: Manually edit [ql/userconfig.hpp:1-164]() to define or undefine macros

## Configuration Flow

The following diagram shows how configuration options flow through the build system into the compiled library:

```mermaid
graph TB
    subgraph "Configuration Input"
        AUTOTOOLS["configure.ac<br/>AC_ARG_ENABLE macros"]
        CMAKE["CMakeLists.txt<br/>option() commands"]
        MANUAL["ql/userconfig.hpp<br/>Manual #define"]
    end
    
    subgraph "Generated Files"
        CONFIG_HPP["ql/config.hpp<br/>(from config.hpp.cfg)"]
        DEFINES["Preprocessor Defines<br/>QL_* macros"]
    end
    
    subgraph "Library Behavior"
        SINGLETON["Singleton Pattern<br/>ql/patterns/singleton.hpp"]
        OBSERVABLE["Observable Pattern<br/>Memory management"]
        COUPON["Coupon Calculation<br/>Indexed vs Par"]
        DATE["Date Resolution<br/>Daily vs Intraday"]
        ERROR["Error Messages<br/>Function/Line info"]
    end
    
    AUTOTOOLS -->|"AC_DEFINE"| CONFIG_HPP
    CMAKE -->|"cmakedefine"| CONFIG_HPP
    MANUAL --> DEFINES
    CONFIG_HPP --> DEFINES
    
    DEFINES --> SINGLETON
    DEFINES --> OBSERVABLE
    DEFINES --> COUPON
    DEFINES --> DATE
    DEFINES --> ERROR
    
    style AUTOTOOLS fill:#e1f5ff
    style CMAKE fill:#e1f5ff
    style CONFIG_HPP fill:#ffe1e1
    style DEFINES fill:#fff5e1
```

**Sources:** [configure.ac:1-577](), [CMakeLists.txt:1-287](), [ql/userconfig.hpp:1-164](), [ql/config.hpp.cfg:1-47]()

## Threading and Concurrency Options

These options control how QuantLib handles multi-threaded environments and parallel execution.

### QL_ENABLE_SESSIONS

**Default:** Disabled  
**Autotools:** `--enable-sessions`  
**CMake:** `-DQL_ENABLE_SESSIONS=ON`

When enabled, singletons return different instances for different threads. This makes the evaluation date, stored index fixings, and all other singleton-based settings thread-local.

**Implementation Details:**
- Modifies [ql/patterns/singleton.hpp:76-99]() to use `thread_local static` storage
- Requires Boost 1.58+ and Boost.Signals2
- Cannot be combined with async garbage collectors (use `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` instead)

**Configuration Dependencies:**
```mermaid
graph LR
    SESSIONS["QL_ENABLE_SESSIONS"]
    BOOST_VERSION["Boost >= 1.58"]
    BOOST_SIGNALS2["Boost.Signals2"]
    THREADS["Threads::Threads"]
    
    SESSIONS --> BOOST_VERSION
    SESSIONS --> BOOST_SIGNALS2
    SESSIONS --> THREADS
```

**Sources:** [configure.ac:169-184](), [CMakeLists.txt:47](), [ql/patterns/singleton.hpp:76-99]()

### QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN

**Default:** Disabled  
**Autotools:** `--enable-thread-safe-observer-pattern`  
**CMake:** `-DQL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN=ON`

Enables a thread-safe (but less performant) version of the Observable/Observer pattern. Use this when interfacing with JVM, .NET, or any environment with an asynchronous garbage collector.

**Implementation Details:**
- Uses locking mechanisms to protect observer lists from concurrent modification
- Requires Boost 1.58+ and Boost.Signals2
- Performance penalty due to synchronization overhead
- Mutually exclusive design goal with `QL_ENABLE_SESSIONS` (both affect singleton behavior)

**Sources:** [configure.ac:186-203](), [CMakeLists.txt:48](), [ql/userconfig.hpp:84-86]()

### QL_ENABLE_OPENMP

**Default:** Disabled  
**Autotools:** `--enable-openmp`  
**CMake:** `-DQL_ENABLE_OPENMP=ON`

Detects and enables OpenMP support for parallel computation in numerical methods.

**Implementation Details:**
- Adds compiler flag `${OPENMP_CXXFLAGS}` (typically `-fopenmp` or `/openmp`)
- Used by Monte Carlo engines and finite difference solvers
- Check via [configure.ac:56-65]() and [CMakeLists.txt:172-174]()

**Sources:** [configure.ac:56-65](), [CMakeLists.txt:45,172-174]()

### QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER

**Default:** Disabled  
**Autotools:** `--enable-parallel-unit-test-runner`  
**CMake:** `-DQL_ENABLE_PARALLEL_UNIT_TEST_RUNNER=ON`

Enables parallel execution of the test suite using Boost.Test's multi-process runner, reducing test execution time on multi-core CPUs.

**Implementation Details:**
- Requires Boost 1.59+ for `boost::interprocess`
- On Unix (non-Apple), requires `librt` for shared memory operations
- See [CMakeLists.txt:182-191]() for dependency logic

**Sources:** [configure.ac:361-379](), [CMakeLists.txt:46,182-191](), [ql/userconfig.hpp:160-162]()

## Standard Library vs Boost Options

QuantLib can use either standard library or Boost implementations for several facilities. The following diagram shows the available choices:

```mermaid
graph TB
    subgraph "Smart Pointers"
        PTR_CHOICE{"QL_USE_STD_SHARED_PTR"}
        PTR_CHOICE -->|"ON"| STD_PTR["std::shared_ptr<br/>std::weak_ptr<br/>std::enable_shared_from_this"]
        PTR_CHOICE -->|"OFF (default)"| BOOST_PTR["boost::shared_ptr<br/>boost::weak_ptr<br/>boost::enable_shared_from_this"]
    end
    
    subgraph "Optional Values"
        OPT_CHOICE{"QL_USE_STD_OPTIONAL"}
        OPT_CHOICE -->|"ON (default)"| STD_OPT["std::optional<br/>std::nullopt"]
        OPT_CHOICE -->|"OFF"| BOOST_OPT["boost::optional<br/>boost::none"]
    end
    
    subgraph "Type-erased Values"
        ANY_CHOICE{"QL_USE_STD_ANY"}
        ANY_CHOICE -->|"ON (default)"| STD_ANY["std::any<br/>std::any_cast"]
        ANY_CHOICE -->|"OFF"| BOOST_ANY["boost::any<br/>boost::any_cast"]
    end
    
    subgraph "Shortcut"
        STD_CLASSES["QL_USE_STD_CLASSES<br/>(enables all)"]
        STD_CLASSES -.->|"sets"| PTR_CHOICE
        STD_CLASSES -.->|"sets"| OPT_CHOICE
        STD_CLASSES -.->|"sets"| ANY_CHOICE
    end
```

**Sources:** [configure.ac:275-340](), [CMakeLists.txt:65-92](), [ql/userconfig.hpp:122-145]()

### QL_USE_STD_ANY

**Default:** Enabled  
**Autotools:** `--enable-std-any` / `--disable-std-any`  
**CMake:** `-DQL_USE_STD_ANY=ON` (default)

Controls whether `std::any` or `boost::any` is used for type erasure.

**Sources:** [configure.ac:275-288](), [CMakeLists.txt:65](), [ql/userconfig.hpp:126-128]()

### QL_USE_STD_OPTIONAL

**Default:** Enabled  
**Autotools:** `--enable-std-optional` / `--disable-std-optional`  
**CMake:** `-DQL_USE_STD_OPTIONAL=ON` (default)

Controls whether `std::optional` or `boost::optional` is used for optional values.

**Sources:** [configure.ac:290-303](), [CMakeLists.txt:67](), [ql/userconfig.hpp:134-136]()

### QL_USE_STD_SHARED_PTR

**Default:** Disabled  
**Autotools:** `--enable-std-pointers`  
**CMake:** `-DQL_USE_STD_SHARED_PTR=ON`

Controls whether `std::shared_ptr` or `boost::shared_ptr` is used for memory management.

**Warning:** `std::shared_ptr` does not perform checked access in some implementations and may cause segmentation faults where `boost::shared_ptr` would throw exceptions.

**Sources:** [configure.ac:305-321](), [CMakeLists.txt:68](), [ql/userconfig.hpp:143-145]()

### QL_USE_STD_CLASSES

**Default:** Disabled  
**Autotools:** `--enable-std-classes`  
**CMake:** `-DQL_USE_STD_CLASSES=ON`

Convenience option that enables all three standard library options (`QL_USE_STD_ANY`, `QL_USE_STD_OPTIONAL`, `QL_USE_STD_SHARED_PTR`). This supersedes any individual `--disable-*` flags.

**Implementation:** [configure.ac:323-340](), [CMakeLists.txt:88-92]()

**Sources:** [configure.ac:323-340](), [CMakeLists.txt:66,88-92]()

### QL_NULL_AS_FUNCTIONS

**Default:** Disabled  
**Autotools:** `--enable-null-as-functions`  
**CMake:** `-DQL_NULL_AS_FUNCTIONS=ON`

Implements `Null<T>` as template functions instead of class templates. This allows working with user-defined `Real` types but was reported to cause internal compiler errors with Visual C++ 2022.

**Sources:** [configure.ac:342-359](), [CMakeLists.txt:58](), [ql/userconfig.hpp:153-155]()

## Error Handling and Debugging

Configuration options that control error reporting, validation, and diagnostic information.

### Error Information Options

| Option | Default | Description | Performance Impact |
|--------|---------|-------------|-------------------|
| `QL_ERROR_FUNCTIONS` | Disabled | Add function names to error messages | Minimal |
| `QL_ERROR_LINES` | Disabled | Add file and line numbers to error messages | Minimal |
| `QL_ENABLE_TRACING` | Disabled | Allow tracing messages at runtime | Moderate |
| `QL_EXTRA_SAFETY_CHECKS` | Disabled | Extra runtime validation checks | High (prevents inlining) |

**Autotools:** `--enable-error-functions`, `--enable-error-lines`, `--enable-tracing`, `--enable-extra-safety-checks`  
**CMake:** `-DQL_ERROR_FUNCTIONS=ON`, `-DQL_ERROR_LINES=ON`, `-DQL_ENABLE_TRACING=ON`, `-DQL_EXTRA_SAFETY_CHECKS=ON`

**Sources:** [configure.ac:91-151](), [CMakeLists.txt:49-54](), [ql/userconfig.hpp:36-61]()

### QL_ERROR_FUNCTIONS

When enabled, error messages include the current function name using `__func__` or compiler-specific macros.

**Configuration:** [configure.ac:91-104](), [CMakeLists.txt:52]()

### QL_ERROR_LINES

When enabled, error messages include file path and line number using `__FILE__` and `__LINE__` macros.

**Configuration:** [configure.ac:106-119](), [CMakeLists.txt:53]()

### QL_ENABLE_TRACING

Enables compilation of tracing code paths. Actual trace output depends on runtime settings. Can degrade performance even when tracing is not active.

**Configuration:** [configure.ac:121-135](), [CMakeLists.txt:49]()

### QL_EXTRA_SAFETY_CHECKS

Adds additional runtime validation to functions, which can prevent inlining and significantly impact performance. Use only for debugging.

**Configuration:** [configure.ac:137-151](), [CMakeLists.txt:54]()

**Sources:** [configure.ac:91-151](), [CMakeLists.txt:49-54](), [ql/userconfig.hpp:33-61]()

## Calculation Behavior Options

These options modify how financial calculations are performed throughout the library.

### QL_USE_INDEXED_COUPON

**Default:** Disabled (use par coupons)  
**Autotools:** `--enable-indexed-coupons`  
**CMake:** `-DQL_USE_INDEXED_COUPON=ON`

Controls whether floating-rate coupons use indexed coupon calculation (fixing at coupon start) or par coupon calculation (fixing at coupon end). This is a fundamental choice that affects swap and bond valuations.

**Impact:** Changes cash flow generation for all floating-rate legs in the library.

**Sources:** [configure.ac:153-167](), [CMakeLists.txt:64](), [ql/userconfig.hpp:66-68]()

### QL_HIGH_RESOLUTION_DATE

**Default:** Disabled  
**Autotools:** `--enable-intraday`  
**CMake:** `-DQL_HIGH_RESOLUTION_DATE=ON`

Enables intraday date resolution down to microseconds. Strictly monotone daycounters (`Actual360`, `Actual365Fixed`, `ActualActual`) will use this information for accurate intraday pricing.

**Status:** Experimental feature  
**Impact:** Changes `Date` object size and behavior throughout the library

**Sources:** [configure.ac:212-230](), [CMakeLists.txt:55](), [ql/userconfig.hpp:95-97]()

### Observable Pattern Behavior

The following options control how the Observable/Observer pattern propagates change notifications:

```mermaid
graph TB
    subgraph "Notification Cycle Handling"
        CYCLE_DETECT["Cycle Detection"]
        THROW_OPT{"QL_THROW_IN_CYCLES"}
        THROW_OPT -->|"ON"| THROW_EXCEPT["Throw exception<br/>on cycle"]
        THROW_OPT -->|"OFF (default)"| BREAK_CYCLE["Break cycle<br/>silently"]
    end
    
    subgraph "Notification Frequency"
        LAZY_OPT{"QL_FASTER_LAZY_OBJECTS"}
        LAZY_OPT -->|"ON (default)"| FORWARD_ONE["Forward first<br/>notification only"]
        LAZY_OPT -->|"OFF"| FORWARD_ALL["Forward every<br/>notification"]
    end
    
    CYCLE_DETECT --> THROW_OPT
    
    style FORWARD_ONE fill:#e1ffe1
    style THROW_EXCEPT fill:#ffe1e1
```

**Sources:** [configure.ac:232-273](), [CMakeLists.txt:56-57](), [ql/userconfig.hpp:99-120]()

### QL_THROW_IN_CYCLES

**Default:** Disabled  
**Autotools:** `--enable-throwing-in-cycles`  
**CMake:** `-DQL_THROW_IN_CYCLES=ON`

When enabled, lazy objects throw an exception if they detect a notification cycle (which would cause infinite recursion). When disabled, they break the cycle silently.

**Recommendation:** Enable this option to catch design errors early. However, it may cause existing code that inadvertently creates cycles to throw exceptions.

**Sources:** [configure.ac:232-249](), [CMakeLists.txt:56](), [ql/userconfig.hpp:105-107]()

### QL_FASTER_LAZY_OBJECTS

**Default:** Enabled  
**Autotools:** `--disable-faster-lazy-objects`  
**CMake:** `-DQL_FASTER_LAZY_OBJECTS=ON` (default)

When enabled, lazy objects forward only the first notification received, then discard subsequent notifications until recalculation. This is much faster but not always semantically correct.

**Rationale:** Observers were already notified by the first notification. They don't need more notifications until they recalculate, at which point the lazy object would be recalculated too.

**Sources:** [configure.ac:251-273](), [CMakeLists.txt:57](), [ql/userconfig.hpp:118-120]()

## Build Configuration Options

Options that control what components are built and installed.

### Component Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `QL_BUILD_EXAMPLES` | ON | Build example programs |
| `QL_BUILD_TEST_SUITE` | ON | Build unit test suite |
| `QL_BUILD_FUZZ_TEST_SUITE` | OFF | Build fuzz test suite (Clang only) |

**CMake Only:** [CMakeLists.txt:42-44]()

**Sources:** [CMakeLists.txt:42-44,257-266]()

### Installation Options

| Option | Default (Autotools) | Default (CMake) | Description |
|--------|-------------------|----------------|-------------|
| `QL_INSTALL_EXAMPLES` | Disabled | ON | Install example binaries |
| `QL_INSTALL_BENCHMARK` | Disabled | ON | Install benchmark binary |
| `QL_INSTALL_TEST_SUITE` | N/A | ON | Install test suite binary |
| `QL_ENABLE_SKIP_EXAMPLES` | Disabled | N/A | Skip building examples entirely |

**Autotools:** `--enable-examples`, `--enable-benchmark`, `--enable-skip-examples`  
**CMake:** `-DQL_INSTALL_EXAMPLES=OFF`, `-DQL_INSTALL_BENCHMARK=OFF`, `-DQL_INSTALL_TEST_SUITE=OFF`

**Sources:** [configure.ac:381-413](), [CMakeLists.txt:59-61]()

### QL_TAGGED_LAYOUT

**Default:** Enabled for MSVC, disabled otherwise  
**CMake:** `-DQL_TAGGED_LAYOUT=ON`

When enabled, library names include layout tags indicating configuration:
- Platform: `-x64` for 64-bit builds
- Threading: `-mt` (always set)
- Runtime: `-gd` (debug, dynamic CRT) or `-sgd` (debug, static CRT) or `-s` (release, static CRT)

**Example:** `QuantLib-x64-mt-sgd.lib` for 64-bit, multithreaded, static CRT, debug build

**Implementation:** [CMakeLists.txt:228-245]()

**Sources:** [CMakeLists.txt:62,228-245]()

### Development Options

```mermaid
graph LR
    subgraph "Code Quality Tools"
        CLANG_TIDY["QL_USE_CLANG_TIDY<br/>Run clang-tidy"]
        WARN_ERROR["QL_COMPILE_WARNING_AS_ERROR<br/>Treat warnings as errors"]
        WARN_LEVEL["QL_ENABLE_DEFAULT_WARNING_LEVEL<br/>CI pipeline warning level"]
    end
    
    subgraph "Build Optimization"
        UNITY["--enable-unity-build<br/>(Autotools only)<br/>Combine source files"]
    end
    
    CLANG_TIDY --> WARN_ERROR
    WARN_LEVEL --> WARN_ERROR
```

**Sources:** [CMakeLists.txt:50-51,63,95-120,122-134](), [configure.ac:415-427]()

### QL_USE_CLANG_TIDY

**Default:** Disabled  
**CMake:** `-DQL_USE_CLANG_TIDY=ON`

Runs `clang-tidy` during compilation for static analysis. Customize the executable and options via `QL_CLANG_TIDY` and `QL_CLANG_TIDY_OPTIONS` variables.

**Sources:** [CMakeLists.txt:63,122-134]()

### QL_COMPILE_WARNING_AS_ERROR

**Default:** Disabled  
**CMake:** `-DQL_COMPILE_WARNING_AS_ERROR=ON`

Treats all compiler warnings as errors. Uses CMake 3.24+ `CMAKE_COMPILE_WARNING_AS_ERROR` if available, otherwise sets compiler-specific flags (`-Werror` or `/WX`).

**Sources:** [CMakeLists.txt:51,106-120]()

### QL_ENABLE_DEFAULT_WARNING_LEVEL

**Default:** Enabled  
**CMake:** `-DQL_ENABLE_DEFAULT_WARNING_LEVEL=ON`

Enables the warning level used in CI pipelines:
- **MSVC:** `/W3`
- **GCC/Clang:** `-Wall -Wno-unknown-pragmas -Wno-array-bounds`

**Sources:** [CMakeLists.txt:50,95-104]()

## Configuration Matrix Summary

The following table summarizes all configuration options, their defaults, and where they're defined:

| Category | Option | Default | Autotools Flag | CMake Option | Performance Impact |
|----------|--------|---------|---------------|--------------|-------------------|
| **Threading** | `QL_ENABLE_SESSIONS` | OFF | `--enable-sessions` | `QL_ENABLE_SESSIONS` | Low |
| | `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` | OFF | `--enable-thread-safe-observer-pattern` | `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` | Medium |
| | `QL_ENABLE_OPENMP` | OFF | `--enable-openmp` | `QL_ENABLE_OPENMP` | N/A (enables optimization) |
| | `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` | OFF | `--enable-parallel-unit-test-runner` | `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` | N/A (test only) |
| **Error Handling** | `QL_ERROR_FUNCTIONS` | OFF | `--enable-error-functions` | `QL_ERROR_FUNCTIONS` | Minimal |
| | `QL_ERROR_LINES` | OFF | `--enable-error-lines` | `QL_ERROR_LINES` | Minimal |
| | `QL_ENABLE_TRACING` | OFF | `--enable-tracing` | `QL_ENABLE_TRACING` | Medium |
| | `QL_EXTRA_SAFETY_CHECKS` | OFF | `--enable-extra-safety-checks` | `QL_EXTRA_SAFETY_CHECKS` | High |
| **Calculation** | `QL_USE_INDEXED_COUPON` | OFF | `--enable-indexed-coupons` | `QL_USE_INDEXED_COUPON` | None (semantic change) |
| | `QL_HIGH_RESOLUTION_DATE` | OFF | `--enable-intraday` | `QL_HIGH_RESOLUTION_DATE` | Low |
| | `QL_THROW_IN_CYCLES` | OFF | `--enable-throwing-in-cycles` | `QL_THROW_IN_CYCLES` | None |
| | `QL_FASTER_LAZY_OBJECTS` | ON | `--disable-faster-lazy-objects` | `QL_FASTER_LAZY_OBJECTS` | High (when disabled) |
| **Standard Library** | `QL_USE_STD_ANY` | ON | `--enable-std-any` | `QL_USE_STD_ANY` | None |
| | `QL_USE_STD_OPTIONAL` | ON | `--enable-std-optional` | `QL_USE_STD_OPTIONAL` | None |
| | `QL_USE_STD_SHARED_PTR` | OFF | `--enable-std-pointers` | `QL_USE_STD_SHARED_PTR` | None |
| | `QL_USE_STD_CLASSES` | OFF | `--enable-std-classes` | `QL_USE_STD_CLASSES` | None |
| | `QL_NULL_AS_FUNCTIONS` | OFF | `--enable-null-as-functions` | `QL_NULL_AS_FUNCTIONS` | None |
| **Build** | `QL_BUILD_EXAMPLES` | N/A | (always built) | `QL_BUILD_EXAMPLES` | N/A |
| | `QL_BUILD_TEST_SUITE` | `--enable-test-suite` (ON) | `--disable-test-suite` | `QL_BUILD_TEST_SUITE` | N/A |
| | `QL_INSTALL_EXAMPLES` | OFF | `--enable-examples` | `QL_INSTALL_EXAMPLES` | N/A |
| | `QL_INSTALL_BENCHMARK` | OFF | `--enable-benchmark` | `QL_INSTALL_BENCHMARK` | N/A |
| | `QL_TAGGED_LAYOUT` | MSVC only | N/A | `QL_TAGGED_LAYOUT` | N/A |

**Sources:** [configure.ac:56-438](), [CMakeLists.txt:41-72](), [ql/userconfig.hpp:36-162]()

## Option Dependencies and Conflicts

Some configuration options have dependencies or conflicts with each other:

```mermaid
graph TB
    subgraph "Threading Options"
        SESSIONS["QL_ENABLE_SESSIONS"]
        TSOP["QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN"]
        PARALLEL_TEST["QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER"]
    end
    
    subgraph "Required Dependencies"
        BOOST_158["Boost >= 1.58"]
        BOOST_159["Boost >= 1.59"]
        BOOST_SIGNALS2["Boost.Signals2"]
        BOOST_INTERPROCESS["Boost.Test.Interprocess"]
        THREADS["CMake Threads"]
        RT_LIB["librt (Unix)"]
    end
    
    subgraph "Conflicting Designs"
        SESSIONS_DESC["Sessions:<br/>Thread-local singletons"]
        TSOP_DESC["Thread-safe Observer:<br/>Shared with locking"]
    end
    
    SESSIONS --> BOOST_158
    SESSIONS --> BOOST_SIGNALS2
    SESSIONS --> THREADS
    SESSIONS -.->|"design conflict"| TSOP_DESC
    
    TSOP --> BOOST_158
    TSOP --> BOOST_SIGNALS2
    TSOP --> THREADS
    TSOP -.->|"design conflict"| SESSIONS_DESC
    
    PARALLEL_TEST --> BOOST_159
    PARALLEL_TEST --> BOOST_INTERPROCESS
    PARALLEL_TEST --> THREADS
    PARALLEL_TEST -->|"Unix only"| RT_LIB
    
    style SESSIONS_DESC fill:#ffe1e1
    style TSOP_DESC fill:#ffe1e1
```

**Key Relationships:**
1. Both `QL_ENABLE_SESSIONS` and `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` require Boost 1.58+ and threading support
2. They address different threading models and should not typically be enabled together
3. `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` requires Boost 1.59+ and additional libraries
4. On Unix (non-Apple), parallel test runner also requires `librt` for shared memory

**Sources:** [configure.ac:205-210](), [CMakeLists.txt:182-191](), [ql/patterns/singleton.hpp:76-99]()

## Version and Boost Compatibility

QuantLib tracks the Boost version it was compiled with to ensure consistent usage across the library and client code:

```mermaid
graph LR
    subgraph "Version Tracking"
        VERSION_HPP["ql/version.hpp<br/>QL_VERSION macro<br/>QL_HEX_VERSION macro"]
        VERSION_CPP["ql/version.cpp<br/>compiledBoostVersion()"]
    end
    
    subgraph "Runtime Check"
        TEST["test-suite/compiledboostversion.cpp<br/>Verify Boost version match"]
    end
    
    subgraph "Build Requirements"
        CPP17["C++17 minimum"]
        BOOST_MIN["Boost 1.58+ (default)<br/>Boost 1.75+ (C++20+)"]
    end
    
    VERSION_CPP -->|"returns BOOST_VERSION"| TEST
    TEST -->|"BOOST_CHECK"| BOOST_MIN
    CPP17 --> BOOST_MIN
    
    style VERSION_HPP fill:#e1f5ff
    style TEST fill:#ffe1e1
```

The function `QuantLib::compiledBoostVersion()` ([ql/version.cpp:38-41]()) returns the Boost version that QuantLib was compiled with. The test suite verifies that client code uses the same Boost version ([test-suite/compiledboostversion.cpp:34-40]()).

**Boost Version Requirements:**
- **Default:** Boost 1.58.0 ([CMakeLists.txt:156]())
- **C++20 or higher:** Boost 1.75.0 ([CMakeLists.txt:153-154]())
- **Sessions/Thread-safe Observer:** Boost 1.58+ with Signals2 ([configure.ac:206-207]())
- **Parallel Test Runner:** Boost 1.59+ with Test.Interprocess ([configure.ac:375-376]())

**Sources:** [ql/version.hpp:1-53](), [ql/version.cpp:1-44](), [test-suite/compiledboostversion.cpp:1-45](), [CMakeLists.txt:151-158](), [configure.ac:74,206-207,375-376]()

## Platform-Specific Configuration

Some configurations are applied automatically based on the detected platform:

| Setting | Linux/Unix | Windows (MSVC) | macOS |
|---------|-----------|----------------|-------|
| **Shared Libraries** | Default ON | Default OFF | Default ON |
| **Boost Static Libs** | Default OFF | Default ON | Default OFF |
| **Boost Static Runtime** | Default OFF | Default ON | Default OFF |
| **Tagged Layout** | Default OFF | Default ON | Default OFF |
| **Position Independent Code** | Default ON | Default ON | Default ON |

**Configuration:** [CMakeLists.txt:137-148,194-201]()

**Special Cases:**
- **Solaris:** Automatically defines `QL_PATCH_SOLARIS` ([configure.ac:442-447]())
- **GCC < 8.4 with Sessions:** Uses `-O0` optimization for `Singleton::instance()` to work around compiler bug ([ql/patterns/singleton.hpp:78-84]())

**Sources:** [CMakeLists.txt:137-148,194-201](), [configure.ac:442-447](), [ql/patterns/singleton.hpp:78-84]()

## Configuration Validation

After configuration, several checks validate the environment:

**Autotools Checks:**
1. C++17 support via `QL_CHECK_CPP17` macro ([configure.ac:68]())
2. System header prefix via `QL_CHECK_SYSTEM_HEADER_PREFIX` ([configure.ac:71]())
3. Boost components via `QL_CHECK_BOOST` ([configure.ac:74]())
4. Boost version checks for specific features ([configure.ac:206-207,375-376]())

**CMake Checks:**
1. Minimum CMake version 3.15.0 ([CMakeLists.txt:1]())
2. C++17 or higher standard ([CMakeLists.txt:74-78]())
3. Required packages: Boost, Threads, OpenMP (if enabled)
4. Position-independent code support ([CMakeLists.txt:199-201]())

**Sources:** [configure.ac:67-74,206-210,375-379](), [CMakeLists.txt:1,74-78,164-201]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [QuantLib.sln](QuantLib.sln)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



This page details the platforms, compilers, and architectures supported by QuantLib, along with platform-specific configuration mechanisms and compiler workarounds. For information about the build systems themselves (Autotools, CMake, Visual Studio), see [Build Systems](#4.1). For library feature flags and compilation options, see [Configuration Options](#4.2).

## Supported Platforms and Compilers

QuantLib supports three primary platforms with specific compiler toolchains:

### Linux/Unix Platform

QuantLib supports a wide range of GCC and Clang compiler versions on Linux systems:

| Compiler Family | Supported Versions | C++ Standard |
|----------------|-------------------|--------------|
| GCC | 8.x through 15.x | C++17/20/23/26 |
| Clang | 7.x through 21.x | C++17/20/23/26 |
| Intel ICPX | Latest | C++17/20/23/26 |

The minimum C++ standard is C++17, enforced in [CMakeLists.txt:73-78]():

```cmake
if (NOT DEFINED CMAKE_CXX_STANDARD)
    set(CMAKE_CXX_STANDARD 17)
elseif(CMAKE_CXX_STANDARD LESS 17)
    message(FATAL_ERROR "Please specify CMAKE_CXX_STANDARD of 17 or higher")
endif()
```

Sources: [CMakeLists.txt:73-85](), [configure.ac:67-68]()

### macOS Platform

QuantLib supports recent macOS versions (14.x and 15.x) using AppleClang or LLVM Clang compilers. The build system treats macOS as a Unix platform, using either Autotools or CMake.

**Compiler Detection:**

```mermaid
graph TB
    Build["Build Invocation"]
    Detect["CMake Compiler Detection"]
    GCC["CMAKE_CXX_COMPILER_ID == GNU"]
    Clang["CMAKE_CXX_COMPILER_ID == Clang"]
    AppleClang["CMAKE_CXX_COMPILER_ID == AppleClang"]
    MSVC["CMAKE_CXX_COMPILER_ID == MSVC"]
    
    Warnings["Warning Flags<br/>-Wall -Wno-unknown-pragmas"]
    MSVCWarnings["MSVC Warnings<br/>-W3 level"]
    
    Build --> Detect
    Detect --> GCC
    Detect --> Clang
    Detect --> AppleClang
    Detect --> MSVC
    
    GCC --> Warnings
    Clang --> Warnings
    AppleClang --> Warnings
    MSVC --> MSVCWarnings
```

Sources: [CMakeLists.txt:95-104]()

### Windows Platform

Windows builds use Microsoft Visual C++ (MSVC) compiler, with support for:

- **Visual Studio 2019** (v142 toolset)
- **Visual Studio 2022** (v143 toolset)

Windows-specific configuration uses preprocessor macros defined in [ql/userconfig.hpp:21-164]() rather than the Autotools-generated configuration used on Unix systems.

Sources: [ql/userconfig.hpp:28-31](), [QuantLib.sln:1-51](), [CMakeLists.txt:96-99]()

## Platform Detection and Configuration

### Unix Platform Detection

Autotools performs platform-specific detection in [configure.ac:442-447]():

```bash
case $host in
  sparc-sun-solaris*)
    AC_DEFINE([QL_PATCH_SOLARIS],[1],
              [Define if running on a Sun Solaris machine.])
    ;;
esac
```

This defines `QL_PATCH_SOLARIS` for Solaris systems, enabling platform-specific code paths.

### Configuration File Generation

**Unix/Linux Systems:**

When `./configure` is run, Autotools generates `ql/config.hpp` from system detection. Users do not edit configuration files directly; instead, they pass options to `configure`:

```bash
./configure --enable-openmp --with-boost-include=/opt/boost
```

**Windows Systems:**

On Windows, users directly edit [ql/userconfig.hpp:24-164]() to enable or disable features by commenting/uncommenting preprocessor definitions:

```cpp
#ifndef QL_ERROR_FUNCTIONS
//#   define QL_ERROR_FUNCTIONS
#endif
```

**CMake Systems:**

CMake generates [ql/config.hpp]() from [ql/config.hpp.cfg:1-47]() using template substitution:

```cpp
#cmakedefine QL_ENABLE_SESSIONS 1
#cmakedefine QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN 1
#cmakedefine QL_ENABLE_TRACING 1
```

Sources: [configure.ac:442-447](), [ql/userconfig.hpp:24-31](), [ql/config.hpp.cfg:21-46](), [CMakeLists.txt:203-208]()

## Visual Studio Project Structure

```mermaid
graph TB
    Solution["QuantLib.sln<br/>Visual Studio Solution"]
    
    LibProject["QuantLib.vcxproj<br/>Main Library Project"]
    TestProject["test-suite/testsuite.vcxproj<br/>Test Suite"]
    
    ExampleFolder["Examples Folder"]
    
    Ex1["MulticurveBootstrapping.vcxproj"]
    Ex2["EquityOption.vcxproj"]
    Ex3["AsianOption.vcxproj"]
    Ex4["Bonds.vcxproj"]
    Ex5["BermudanSwaption.vcxproj"]
    Ex6["MarketModels.vcxproj"]
    ExMore["... 14 more example projects"]
    
    Solution --> LibProject
    Solution --> TestProject
    Solution --> ExampleFolder
    
    ExampleFolder --> Ex1
    ExampleFolder --> Ex2
    ExampleFolder --> Ex3
    ExampleFolder --> Ex4
    ExampleFolder --> Ex5
    ExampleFolder --> Ex6
    ExampleFolder --> ExMore
```

The Visual Studio solution [QuantLib.sln:1-51]() contains:

1. **QuantLib library project** - Core library compilation
2. **Test suite project** - Unit and integration tests
3. **20+ example projects** - Demonstration programs organized in a solution folder

### Build Configurations

Each project supports four configurations across two architectures:

| Configuration | Platform | Runtime Library |
|---------------|----------|-----------------|
| Debug | Win32, x64 | Dynamic (`/MD`) or Static (`/MT`) |
| Debug (static runtime) | Win32, x64 | Static (`/MTd`) |
| Release | Win32, x64 | Dynamic (`/MD`) or Static (`/MT`) |
| Release (static runtime) | Win32, x64 | Static (`/MT`) |

**CMake Tagged Layout:**

The `QL_TAGGED_LAYOUT` option ([CMakeLists.txt:228-245]()) generates platform-specific library names:

```cpp
if (${CMAKE_SIZEOF_VOID_P} EQUAL 8)
    set(DEBUG_POSTFIX "-x64")
    set(RELEASE_POSTFIX "-x64")
endif()
set(DEBUG_POSTFIX ${DEBUG_POSTFIX}-mt)
set(RELEASE_POSTFIX ${RELEASE_POSTFIX}-mt)
if (CMAKE_MSVC_RUNTIME_LIBRARY MATCHES ".*DLL$")
    set(DEBUG_POSTFIX ${DEBUG_POSTFIX}-gd)
else()
    set(DEBUG_POSTFIX ${DEBUG_POSTFIX}-sgd)
    set(RELEASE_POSTFIX ${RELEASE_POSTFIX}-s)
endif()
```

This produces library names like:
- `QuantLib-x64-mt-gd.lib` (64-bit, multi-threaded, debug, dynamic runtime)
- `QuantLib-x64-mt-s.lib` (64-bit, multi-threaded, release, static runtime)

Sources: [QuantLib.sln:1-330](), [CMakeLists.txt:228-245](), [CMakeLists.txt:62]()

## Compiler-Specific Workarounds

### GCC Session Support Bug

When sessions are enabled (`QL_ENABLE_SESSIONS`), older GCC versions (< 8.4) encounter a compiler bug. The singleton implementation includes a workaround:

```cpp
#if (defined(__GNUC__) && !defined(__clang__)) && (((__GNUC__ == 8) && (__GNUC_MINOR__ < 4)) || (__GNUC__ < 8))
#pragma message("Singleton::instance() is always compiled with `-O0` for versions of GCC below 8.4 when sessions are enabled.")
#pragma message("This is to work around the following compiler bug: https://gcc.gnu.org/bugzilla/show_bug.cgi?id=91757")
#pragma message("If possible, please update your compiler to a more recent version.")
#pragma GCC push_options
#pragma GCC optimize("-O0")
#endif

template <class T, class Global>
T& Singleton<T, Global>::instance() {
    if(Global()) {
        static T global_instance;
        return global_instance;
    } else {
        thread_local static T local_instance;
        return local_instance;
    }
}

#if (defined(__GNUC__) && !defined(__clang__)) && (((__GNUC__ == 8) && (__GNUC_MINOR__ < 4)) || (__GNUC__ < 8))
#pragma GCC pop_options
#endif
```

This forces the `instance()` method to compile without optimization on affected GCC versions to avoid internal compiler errors.

Sources: [ql/patterns/singleton.hpp:76-99]()

### Platform-Specific Force No-Inline

The `QL_FORCE_NONINLINE` macro ensures certain functions are not inlined, which is critical for version checking:

```cpp
#if defined(BOOST_MSVC)       // Microsoft Visual C++
#define QL_FORCE_NONINLINE __declspec(noinline)
#elif defined(__GNUC__) || defined(__clang__)
#define QL_FORCE_NONINLINE __attribute__((noinline))
#else
// we don't know how to enable it, just define the macro away and emit a warning
#define QL_FORCE_NONINLINE
#warning QL_FORCE_NONINLINE is not implemented on this platform
#endif
```

This is used in [ql/version.cpp:38-41]() to prevent the Boost version check from being optimized away:

```cpp
QL_FORCE_NONINLINE std::size_t compiledBoostVersion()
{
    return static_cast<std::size_t>(BOOST_VERSION);
}
```

Sources: [ql/version.cpp:24-33](), [ql/version.cpp:38-41]()

### MSVC-Specific Warning Configuration

CMake applies MSVC-specific warning levels:

```cpp
if (QL_ENABLE_DEFAULT_WARNING_LEVEL)
    if (MSVC)
        // warning level 3
        // There are also specific warnings disabled for MSCV in cmake/Platform.cmake.
        add_compile_options(-W3)
    elseif (CMAKE_CXX_COMPILER_ID STREQUAL "GNU" OR CMAKE_CXX_COMPILER_ID STREQUAL "Clang" OR CMAKE_CXX_COMPILER_ID STREQUAL "AppleClang")
        // lots of warnings
        add_compile_options(-Wall -Wno-unknown-pragmas -Wno-array-bounds)
    endif()
endif()
```

Sources: [CMakeLists.txt:95-104]()

### Visual C++ 2022 Null Implementation Issue

A known issue with Visual Studio 2022 affects the `Null` template implementation. The configuration provides a workaround flag:

```cpp
#ifndef QL_NULL_AS_FUNCTIONS
//#    define QL_NULL_AS_FUNCTIONS
#endif
```

The documentation notes: "was reported to cause internal compiler errors with Visual C++ 2022 in some cases" ([ql/userconfig.hpp:147-155]()).

Sources: [ql/userconfig.hpp:153-155](), [configure.ac:342-359]()

## Boost Version Requirements

```mermaid
graph TB
    StartBuild["Build Configuration"]
    CheckStd["Check CMAKE_CXX_STANDARD"]
    
    Cpp20["C++20 or higher"]
    Cpp17["C++17/C++14"]
    
    Boost175["Require Boost >= 1.75.0"]
    Boost158["Require Boost >= 1.58.0"]
    
    FindBoost["find_package Boost"]
    
    CheckSessions["Sessions or TSOP enabled?"]
    CheckParallel["Parallel test runner enabled?"]
    
    Boost158Signal["Boost.Signals2 required"]
    Boost159Interprocess["Boost.Interprocess required"]
    
    BoostFound["Boost Found"]
    
    StartBuild --> CheckStd
    CheckStd --> Cpp20
    CheckStd --> Cpp17
    
    Cpp20 --> Boost175
    Cpp17 --> Boost158
    
    Boost175 --> FindBoost
    Boost158 --> FindBoost
    
    FindBoost --> BoostFound
    BoostFound --> CheckSessions
    BoostFound --> CheckParallel
    
    CheckSessions -->|Yes| Boost158Signal
    CheckParallel -->|Yes| Boost159Interprocess
```

### Base Requirements

The minimum Boost version depends on the C++ standard:

- **C++20 or higher**: Boost 1.75.0 minimum
- **C++17**: Boost 1.58.0 minimum

From [CMakeLists.txt:151-159]():

```cmake
if (NOT DEFINED QL_BOOST_VERSION)
    # Boost 1.75.0 or greater required for compiling with C++20
    if (CMAKE_CXX_STANDARD GREATER_EQUAL 20)
        set(QL_BOOST_VERSION 1.75.0)
    else()
        set(QL_BOOST_VERSION 1.58.0)
    endif()
endif()
```

### Feature-Specific Requirements

Certain features require higher Boost versions:

**Sessions or Thread-Safe Observer Pattern** ([configure.ac:205-210]()):
- Requires Boost 1.58.0+
- Needs `Boost.Signals2` library

**Parallel Unit Test Runner** ([configure.ac:375-376]()):
- Requires Boost 1.59.0+
- Needs `Boost.Test.Interprocess` library

### Version Consistency Validation

QuantLib validates that the test suite and library are built with the same Boost version. The library exports its compiled Boost version through `compiledBoostVersion()` ([ql/version.cpp:38-41]()), and the test suite verifies consistency in [test-suite/compiledboostversion.cpp:34-40]():

```cpp
BOOST_AUTO_TEST_CASE(test) {
    BOOST_TEST_MESSAGE("Testing compiled boost version...");
    // this will fail if the test suite is being built with a different boost version than the library was
    BOOST_CHECK(QuantLib::compiledBoostVersion() == BOOST_VERSION);
}
```

Sources: [CMakeLists.txt:151-159](), [configure.ac:205-210](), [configure.ac:375-376](), [ql/version.hpp:44-48](), [ql/version.cpp:38-41](), [test-suite/compiledboostversion.cpp:34-40]()

## Boost Library Linking Configuration

### Static vs Dynamic Boost Libraries

QuantLib's CMake configuration defaults to static Boost libraries on Windows (MSVC) and dynamic libraries on Unix:

```cmake
# Boost static libs ON for MSVC
if (NOT DEFINED Boost_USE_STATIC_LIBS)
    set(Boost_USE_STATIC_LIBS ${MSVC})
endif()

# Boost static runtime ON for MSVC
if (NOT DEFINED Boost_USE_STATIC_RUNTIME)
    set(Boost_USE_STATIC_RUNTIME ${MSVC})
endif()
```

The build also disables Boost's auto-linking feature on all platforms:

```cmake
# Avoid using Boost auto-linking
add_compile_definitions(BOOST_ALL_NO_LIB)
```

Sources: [CMakeLists.txt:141-149](), [CMakeLists.txt:169-170]()

### Autotools Boost Configuration

On Unix systems, Autotools allows specifying the Boost include path:

```bash
AC_ARG_WITH([boost-include],
            AS_HELP_STRING([--with-boost-include=INCLUDE_PATH],
                           [Supply the location of Boost header files]),
            [ql_boost_include_path="`cd ${withval} 2>/dev/null && pwd`"],
            [ql_boost_include_path=""])
if test [ -n "$ql_boost_include_path" ] ; then
   AC_SUBST([BOOST_INCLUDE],["-isystem ${ql_boost_include_path}"])
   AC_SUBST([CPPFLAGS],["${CPPFLAGS} -isystem ${ql_boost_include_path}"])
fi
```

This uses `-isystem` to treat Boost headers as system headers, suppressing warnings from Boost code.

Sources: [configure.ac:35-43]()

## Architecture Support

### 32-bit vs 64-bit

QuantLib supports both 32-bit (Win32) and 64-bit (x64) architectures on Windows. The CMake build system detects pointer size to configure library naming:

```cmake
if (QL_TAGGED_LAYOUT)
    if (${CMAKE_SIZEOF_VOID_P} EQUAL 8)
        set(DEBUG_POSTFIX "-x64")
        set(RELEASE_POSTFIX "-x64")
    endif()
    # ... additional configuration
endif()
```

Visual Studio solution configurations explicitly list both architectures in [QuantLib.sln:52-60]():

```
Debug (static runtime)|Win32 = Debug (static runtime)|Win32
Debug (static runtime)|x64 = Debug (static runtime)|x64
Debug|Win32 = Debug|Win32
Debug|x64 = Debug|x64
Release (static runtime)|Win32 = Release (static runtime)|Win32
Release (static runtime)|x64 = Release (static runtime)|x64
Release|Win32 = Release|Win32
Release|x64 = Release|x64
```

Sources: [CMakeLists.txt:228-232](), [QuantLib.sln:52-60]()

## Platform-Specific Build Considerations

### Shared vs Static Library Builds

The default library type varies by platform:

```cmake
# Project shared libs ON for UNIX
if (NOT DEFINED BUILD_SHARED_LIBS)
    set(BUILD_SHARED_LIBS ${UNIX})
endif()
```

- **Unix/Linux/macOS**: Defaults to shared libraries (`.so`/`.dylib`)
- **Windows**: Defaults to static libraries (`.lib`)

Sources: [CMakeLists.txt:136-139]()

### Position Independent Code (PIC)

CMake enables Position Independent Code by default for shared libraries and Position Independent Executables for binaries:

```cmake
# If available, use PIC for shared libs and PIE for executables
if (NOT DEFINED CMAKE_POSITION_INDEPENDENT_CODE)
    set(CMAKE_POSITION_INDEPENDENT_CODE ON)
endif()
if (CMAKE_POSITION_INDEPENDENT_CODE)
    # cmake policy CMP0083: add PIE support if possible (need cmake 3.14)
    include(CheckPIESupported)
    check_pie_supported()
endif()
```

Sources: [CMakeLists.txt:193-201]()

### Threading Libraries

When threading features are enabled, QuantLib links against platform-specific threading libraries:

```cmake
if (QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER OR QL_ENABLE_SESSIONS OR QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN)
    find_package(Threads REQUIRED)
    # Parallel test runner needs library rt on *nix for shm_open, etc.
    if (QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER AND UNIX AND NOT APPLE)
        find_library(RT_LIBRARY rt REQUIRED)
        set(QL_THREAD_LIBRARIES Threads::Threads ${RT_LIBRARY})
    else()
        set(QL_THREAD_LIBRARIES Threads::Threads)
    endif()
endif()
```

On Linux (but not macOS), the parallel test runner requires `librt` for shared memory operations (`shm_open`).

Sources: [CMakeLists.txt:182-191]()

### OpenMP Support

OpenMP support is opt-in via configuration flags:

**Autotools:**
```bash
./configure --enable-openmp
```

**CMake:**
```cmake
option(QL_ENABLE_OPENMP "Detect and use OpenMP" OFF)

if (QL_ENABLE_OPENMP)
    find_package(OpenMP REQUIRED)
endif()
```

When enabled, OpenMP compiler flags are automatically added to the build.

Sources: [configure.ac:56-65](), [CMakeLists.txt:45](), [CMakeLists.txt:172-174]()

## Platform Summary

The following table summarizes platform-specific defaults and capabilities:

| Aspect | Linux/Unix | macOS | Windows |
|--------|-----------|-------|---------|
| **Primary Build System** | Autotools, CMake | Autotools, CMake | CMake, Visual Studio |
| **Compilers** | GCC 8-15, Clang 7-21 | AppleClang, Clang | MSVC v142, v143 |
| **Configuration Method** | `./configure` or CMake | `./configure` or CMake | `ql/userconfig.hpp` or CMake |
| **Default Library Type** | Shared (`.so`) | Shared (`.dylib`) | Static (`.lib`) |
| **Boost Static Libs** | No | No | Yes |
| **Architectures** | x86_64, ARM64 | x86_64, ARM64 (Apple Silicon) | Win32 (x86), x64 |
| **Threading Library** | pthread + rt (parallel tests) | pthread | Windows threads |
| **OpenMP** | Optional | Optional | Optional |
| **C++ Standards** | C++17/20/23/26 | C++17/20/23/26 | C++17/20/23/26 |

Sources: [configure.ac:1-577](), [CMakeLists.txt:1-287](), [QuantLib.sln:1-51](), [ql/userconfig.hpp:21-164]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.vcxproj](QuantLib.vcxproj)
- [QuantLib.vcxproj.filters](QuantLib.vcxproj.filters)
- [cmake/GenerateHeaders.cmake](cmake/GenerateHeaders.cmake)
- [ql/CMakeLists.txt](ql/CMakeLists.txt)
- [ql/experimental/exoticoptions/Makefile.am](ql/experimental/exoticoptions/Makefile.am)
- [ql/experimental/exoticoptions/all.hpp](ql/experimental/exoticoptions/all.hpp)
- [ql/instruments/Makefile.am](ql/instruments/Makefile.am)
- [ql/instruments/all.hpp](ql/instruments/all.hpp)
- [ql/methods/finitedifferences/Makefile.am](ql/methods/finitedifferences/Makefile.am)
- [ql/methods/finitedifferences/all.hpp](ql/methods/finitedifferences/all.hpp)
- [ql/pricingengines/exotic/Makefile.am](ql/pricingengines/exotic/Makefile.am)
- [ql/pricingengines/exotic/all.hpp](ql/pricingengines/exotic/all.hpp)
- [test-suite/CMakeLists.txt](test-suite/CMakeLists.txt)
- [test-suite/Makefile.am](test-suite/Makefile.am)
- [test-suite/extensibleoptions.cpp](test-suite/extensibleoptions.cpp)
- [test-suite/quantlibbenchmark.cpp](test-suite/quantlibbenchmark.cpp)
- [test-suite/quantlibglobalfixture.cpp](test-suite/quantlibglobalfixture.cpp)
- [test-suite/quantlibglobalfixture.hpp](test-suite/quantlibglobalfixture.hpp)
- [test-suite/quantlibtestsuite.cpp](test-suite/quantlibtestsuite.cpp)
- [test-suite/testsuite.vcxproj](test-suite/testsuite.vcxproj)
- [test-suite/testsuite.vcxproj.filters](test-suite/testsuite.vcxproj.filters)
- [test-suite/toplevelfixture.hpp](test-suite/toplevelfixture.hpp)

</details>



## Purpose and Scope

This document describes the QuantLib test suite infrastructure, which is the most critical component in the repository by file importance (910.81). The testing framework provides comprehensive validation of all financial modeling components through ~180 unit test files. This page covers the test suite architecture, fixture hierarchy, speed levels, parallel execution, and the benchmark suite. For information about CI/CD workflows that execute these tests, see [CI/CD Infrastructure](#6). For details on specific test categories by financial domain, see [Unit Tests by Component](#5.2).

**Sources:** [test-suite/quantlibtestsuite.cpp:1-38](), [test-suite/Makefile.am:1-262]()

---

## Test Suite Architecture

### Main Entry Point

The test suite is built on the **Boost.Test** framework. The main entry point is [test-suite/quantlibtestsuite.cpp](), which defines the test module and conditionally includes either the parallel test runner or standard Boost.Test:

```mermaid
graph TB
    MAIN["quantlibtestsuite.cpp<br/>BOOST_TEST_MODULE QuantLibTests"]
    PARALLEL["paralleltestrunner.hpp<br/>Parallel Execution"]
    BOOST["boost/test/included/unit_test.hpp<br/>Standard Execution"]
    GLOBAL["QuantLibGlobalFixture<br/>Global Setup/Teardown"]
    TOPLEVEL["TopLevelFixture<br/>Per-Suite Isolation"]
    TESTS["~180 Test Files<br/>asianoptions.cpp, cms.cpp, etc."]
    
    MAIN -->|QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER| PARALLEL
    MAIN -->|Default| BOOST
    MAIN --> GLOBAL
    GLOBAL --> TOPLEVEL
    TOPLEVEL --> TESTS
```

The conditional compilation at [test-suite/quantlibtestsuite.cpp:25-29]() selects between parallel and standard execution modes. Both modes use the same underlying Boost.Test infrastructure but differ in how test cases are distributed across processes.

**Sources:** [test-suite/quantlibtestsuite.cpp:21-38]()

---

## Fixture Hierarchy

The test suite employs a two-tier fixture system that manages global state and per-suite isolation.

### Global Fixture: QuantLibGlobalFixture

The `QuantLibGlobalFixture` class ([test-suite/quantlibglobalfixture.hpp:27-37]()) is registered as a **global fixture** using `BOOST_TEST_GLOBAL_FIXTURE` and executes once for the entire test suite lifecycle:

```mermaid
graph LR
    CTOR["Constructor<br/>Setup"]
    CONFIG["configure()<br/>Set Evaluation Date"]
    SPEED["Parse Speed Level<br/>--slow, --fast, --faster"]
    REPORT["Print Configuration<br/>Version, Date, Settings"]
    TESTS["Execute All Tests"]
    DTOR["Destructor<br/>Report Total Time"]
    
    CTOR --> CONFIG
    CONFIG --> SPEED
    SPEED --> REPORT
    REPORT --> TESTS
    TESTS --> DTOR
```

**Key responsibilities:**

| Responsibility | Implementation |
|----------------|----------------|
| **Evaluation Date** | Parses `--date=YYYY-MM-DD` or `--date=today` from command line; defaults to 2015-09-16 |
| **Speed Level** | Parses `--slow`, `--fast`, or `--faster` flags to control test execution scope |
| **Configuration Display** | Prints library version, evaluation date, and settings (reference date events, today's cash flows) |
| **Timing** | Measures total execution time from construction to destruction |

The fixture is instantiated via the macro at [test-suite/quantlibglobalfixture.cpp:149]():

```cpp
BOOST_TEST_GLOBAL_FIXTURE(QuantLibGlobalFixture);
```

**Sources:** [test-suite/quantlibglobalfixture.hpp:27-41](), [test-suite/quantlibglobalfixture.cpp:76-150]()

### TopLevel Fixture: TopLevelFixture

The `TopLevelFixture` class ([test-suite/toplevelfixture.hpp:33-52]()) provides **per-suite isolation** using the Boost.Test suite-level fixture mechanism:

```cpp
namespace QuantLib {
    class TopLevelFixture {
      public:
        SavedSettings restore;  // Automatically restores settings on destruction
        
        TopLevelFixture() = default;
        
        ~TopLevelFixture() {
            IndexManager::instance().clearHistories();
            BOOST_CHECK(true);
        }
    };
}
```

Each test suite declares it as a fixture:

```cpp
BOOST_FIXTURE_TEST_SUITE(QuantLibTests, TopLevelFixture)
```

**Isolation mechanisms:**

```mermaid
graph TD
    SUITE_START["Test Suite Begins"]
    CONSTRUCT["TopLevelFixture Constructor<br/>SavedSettings captures state"]
    TEST1["Test Case 1<br/>May modify Settings"]
    TEST2["Test Case 2<br/>May modify Settings"]
    TESTN["Test Case N"]
    DESTRUCT["TopLevelFixture Destructor<br/>Restore settings, clear index histories"]
    SUITE_END["Test Suite Ends"]
    
    SUITE_START --> CONSTRUCT
    CONSTRUCT --> TEST1
    TEST1 --> TEST2
    TEST2 --> TESTN
    TESTN --> DESTRUCT
    DESTRUCT --> SUITE_END
```

| Component | Purpose |
|-----------|---------|
| `SavedSettings restore` | RAII object that captures `Settings::instance()` state in constructor and restores it in destructor |
| `IndexManager::clearHistories()` | Clears all historical fixing data to prevent cross-suite contamination |

**Sources:** [test-suite/toplevelfixture.hpp:33-56](), [test-suite/extensibleoptions.cpp:34]()

---

## Speed Levels

The test suite supports three speed levels to balance coverage and execution time:

```mermaid
graph LR
    CLI["Command Line"]
    PARSE["speed_level()<br/>Parse Arguments"]
    SLOW["Slow<br/>All Tests"]
    FAST["Fast<br/>Most Tests"]
    FASTER["Faster<br/>Fast Tests Only"]
    
    CLI -->|"--slow or none"| PARSE
    CLI -->|"--fast"| PARSE
    CLI -->|"--faster"| PARSE
    PARSE --> SLOW
    PARSE --> FAST
    PARSE --> FASTER
```

**Speed level definitions** ([test-suite/quantlibglobalfixture.cpp:151-169]()):

| Level | Command Line | Tests Included | Use Case |
|-------|--------------|----------------|----------|
| `Slow` | `--slow` (default) | All tests | CI comprehensive validation, release testing |
| `Fast` | `--fast` | Excludes slowest tests | CI standard builds, developer testing |
| `Faster` | `--faster` | Only fastest tests | Local rapid iteration, smoke testing |

Tests query the speed level using:

```cpp
SpeedLevel speed = QuantLibGlobalFixture::get_speed();
if (speed == Slow) {
    // Run expensive tests
}
```

**Sources:** [test-suite/quantlibglobalfixture.hpp:24](), [test-suite/quantlibglobalfixture.cpp:151-169]()

---

## Test Organization

The test suite contains **~180 test files** organized by financial domain. Each file tests a specific component using Boost.Test macros.

### Test File Inventory

The complete list is defined in [test-suite/Makefile.am:2-175]() and [test-suite/CMakeLists.txt:1-175]():

```mermaid
graph TB
    subgraph "Term Structures"
        PIECEWISE["piecewiseyieldcurve.cpp<br/>Yield curve bootstrapping"]
        TERM["termstructures.cpp<br/>General term structure tests"]
        DEFAULT["defaultprobabilitycurves.cpp<br/>Credit curves"]
    end
    
    subgraph "Options"
        ASIAN["asianoptions.cpp<br/>Asian option pricing"]
        BARRIER["barrieroption.cpp<br/>Barrier option pricing"]
        EUROPEAN["europeanoption.cpp<br/>European option tests"]
        AMERICAN["americanoption.cpp<br/>American option tests"]
    end
    
    subgraph "Fixed Income"
        CMS["cms.cpp<br/>CMS coupon/swap tests"]
        CAPFLOOR["capfloor.cpp<br/>Cap/floor pricing"]
        BONDS["bonds.cpp<br/>Bond pricing tests"]
        SWAP["swap.cpp<br/>Swap valuation"]
    end
    
    subgraph "Market Models"
        MARKETMODEL["marketmodel.cpp<br/>LIBOR market model"]
        CALIBRATION["marketmodel_smmcapletcalibration.cpp<br/>Caplet calibration"]
    end
    
    subgraph "Cash Flows"
        CASHFLOWS["cashflows.cpp<br/>Cash flow calculations"]
        OIS["overnightindexedcoupon.cpp<br/>OIS coupon pricing"]
    end
```

**Major test categories:**

| Category | Example Files | Count |
|----------|--------------|-------|
| **Options** | `asianoptions.cpp`, `barrieroption.cpp`, `basketoption.cpp` | ~25 files |
| **Fixed Income** | `bonds.cpp`, `cms.cpp`, `capfloor.cpp`, `swap.cpp` | ~30 files |
| **Term Structures** | `piecewiseyieldcurve.cpp`, `termstructures.cpp` | ~15 files |
| **Market Models** | `marketmodel.cpp`, `libormarketmodel.cpp` | ~8 files |
| **Math/Numerical** | `interpolations.cpp`, `integrals.cpp`, `optimizers.cpp` | ~20 files |
| **Dates/Calendars** | `dates.cpp`, `calendars.cpp`, `daycounters.cpp` | ~10 files |

**Sources:** [test-suite/Makefile.am:2-175](), [test-suite/CMakeLists.txt:1-175]()

### Test File Structure

Individual test files follow a standard pattern using Boost.Test macros:

```cpp
// Example from extensibleoptions.cpp
#include "toplevelfixture.hpp"
#include "utilities.hpp"

using namespace QuantLib;
using namespace boost::unit_test_framework;

// Declare test suite with fixture
BOOST_FIXTURE_TEST_SUITE(QuantLibTests, TopLevelFixture)

BOOST_AUTO_TEST_SUITE(ExtensibleOptionsTests)

// Individual test case
BOOST_AUTO_TEST_CASE(testAnalyticHolderExtensibleOptionEngine) {
    BOOST_TEST_MESSAGE("Testing analytic engine for holder-extensible option...");
    
    // Setup
    Option::Type type = Option::Call;
    Real strike1 = 100.0;
    // ... create option and engine
    
    // Execute
    Real calculated = option.NPV();
    Real expected = 9.4233;
    
    // Validate
    Real error = std::fabs(calculated-expected);
    Real tolerance = 1e-4;
    if (error > tolerance)
        BOOST_ERROR("Failed to reproduce holder-extensible option value"
                    << "\n    expected:   " << expected
                    << "\n    calculated: " << calculated
                    << "\n    error:      " << error);
}

BOOST_AUTO_TEST_SUITE_END()
BOOST_AUTO_TEST_SUITE_END()
```

**Sources:** [test-suite/extensibleoptions.cpp:1-157]()

---

## Parallel Test Runner

The test suite supports **optional parallel execution** using Boost.Process and Boost.Interprocess when compiled with `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER`:

```mermaid
graph TB
    MASTER["Master Process<br/>Parse arguments, spawn workers"]
    QUEUE["Boost.Interprocess<br/>Message Queue<br/>Task Distribution"]
    WORKER1["Worker Process 1<br/>Execute test subset"]
    WORKER2["Worker Process 2<br/>Execute test subset"]
    WORKERN["Worker Process N<br/>Execute test subset"]
    COLLECT["Master Process<br/>Collect results, report"]
    
    MASTER --> QUEUE
    QUEUE --> WORKER1
    QUEUE --> WORKER2
    QUEUE --> WORKERN
    WORKER1 --> COLLECT
    WORKER2 --> COLLECT
    WORKERN --> COLLECT
```

**Architecture:**

| Component | Purpose |
|-----------|---------|
| **Master Process** | Discovers test cases, creates message queue, spawns worker processes, aggregates results |
| **Message Queue** | Boost.Interprocess message queue distributes test case names to workers |
| **Worker Processes** | Each worker pulls test names from queue, executes them using Boost.Test framework, reports pass/fail |

The parallel runner header is included at [test-suite/quantlibtestsuite.cpp:26]() when the macro is defined. This enables multi-core testing for faster local development and CI builds.

**Sources:** [test-suite/quantlibtestsuite.cpp:25-29](), [test-suite/Makefile.am:231-232]()

---

## Benchmark Suite

The **benchmark suite** ([test-suite/quantlibbenchmark.cpp]()) is a separate executable that measures performance rather than correctness. It uses the same test cases but runs them outside the Boost.Test framework to eliminate overhead.

### Benchmark Architecture

```mermaid
graph TB
    BENCH_MAIN["quantlibbenchmark.cpp<br/>main()"]
    BENCHMARKS["Benchmark Container<br/>std::vector&lt;Benchmark&gt;"]
    FINDER["TestUnitFinder<br/>Map test names to Boost test_unit"]
    VALIDATOR["Validation Phase<br/>Run each test once via Boost.Test"]
    OBSERVER["BenchmarkResult<br/>test_observer: Pass/Fail"]
    TIMING["Timing Phase<br/>Run test bodies directly, measure time"]
    PARALLEL_MASTER["Parallel Master<br/>Distribute tasks"]
    WORKERS["Worker Processes<br/>Execute benchmarks"]
    RESULTS["Aggregate Results<br/>tasks/second"]
    
    BENCH_MAIN --> BENCHMARKS
    BENCHMARKS --> FINDER
    FINDER --> VALIDATOR
    VALIDATOR --> OBSERVER
    OBSERVER --> TIMING
    TIMING -->|Single process| RESULTS
    TIMING -->|Parallel mode| PARALLEL_MASTER
    PARALLEL_MASTER --> WORKERS
    WORKERS --> RESULTS
```

**Key classes:**

| Class | Purpose | Location |
|-------|---------|----------|
| `Benchmark` | Encapsulates a single test case with name, body function, and cost weight | [test-suite/quantlibbenchmark.cpp:116-191]() |
| `BenchmarkResult` | Boost.Test observer that captures pass/fail status during validation | [test-suite/quantlibbenchmark.cpp:201-225]() |
| `TestUnitFinder` | Traverses Boost.Test tree to find test_unit for each benchmark | [test-suite/quantlibbenchmark.cpp:232-280]() |

### Two-Phase Execution

**Phase 1: Validation**

```cpp
double Benchmark::runValidation() const {
    auto startTime = std::chrono::steady_clock::now();
    boost::unit_test::framework::run(test_, false);  // Run via Boost.Test
    auto stopTime = std::chrono::steady_clock::now();
    return duration;
}
```

- Executes each test **once** through Boost.Test framework
- All `BOOST_CHECK` assertions are evaluated
- Any failures cause immediate termination
- Validates correctness before measuring performance

**Phase 2: Timing**

```cpp
double Benchmark::runBenchmark() const {
    auto startTime = std::chrono::steady_clock::now();
    testBody_();  // Call test body directly, no Boost overhead
    auto stopTime = std::chrono::steady_clock::now();
    return duration;
}
```

- Executes test body **multiple times** without Boost.Test framework
- Eliminates framework overhead for accurate performance measurement
- Directly calls test function bypassing all Boost machinery

**Sources:** [test-suite/quantlibbenchmark.cpp:86-192]()

### Benchmark Sizes

Predefined benchmark sizes control total workload ([test-suite/quantlibbenchmark.cpp:299]()):

```cpp
const std::vector<std::pair<std::string, unsigned int>> bmSizes = {
    {"1", 1},         // Minimal: single iteration per test
    {"2", 10},        // Small: 10 iterations
    {"4", 100},       // Medium: 100 iterations
    {"8", 1000},      // Large: 1000 iterations
    {"16", 10000}     // Extra-large: 10000 iterations
};
```

Invocation: `./quantlib-benchmark --size=8 --nProc=16`

**Sources:** [test-suite/quantlibbenchmark.cpp:22-39](), [test-suite/quantlibbenchmark.cpp:289-324]()

---

## Build System Integration

The test suite integrates with all three build systems:

### Autotools (Makefile.am)

[test-suite/Makefile.am:193-241]() defines targets:

```makefile
bin_PROGRAMS = quantlib-test-suite quantlib-benchmark

quantlib_test_suite_SOURCES = $(QL_TESTS) quantlibtestsuite.cpp
quantlib_test_suite_LDADD = ${top_builddir}/ql/libQuantLib.la

TESTS = quantlib-test-suite$(EXEEXT)
TESTS_ENVIRONMENT = BOOST_TEST_LOG_LEVEL=message BOOST_TEST_COLOR_OUTPUT=false

benchmark: quantlib-benchmark$(EXEEXT)
	BOOST_TEST_LOG_LEVEL=message ./quantlib-benchmark$(EXEEXT)
```

| Target | Command | Purpose |
|--------|---------|---------|
| `make check` | Runs test suite | CI validation |
| `make benchmark` | Runs benchmark suite | Performance measurement |

### CMake

[test-suite/CMakeLists.txt:187-216]() creates test executables:

```cmake
add_executable(ql_test_suite quantlibtestsuite.cpp)
target_link_libraries(ql_test_suite PRIVATE ql_test)
add_test(NAME quantlib_test_suite COMMAND ql_test_suite --log_level=message)

add_executable(ql_benchmark quantlibbenchmark.cpp)
target_link_libraries(ql_benchmark PRIVATE ql_test)
```

### Visual Studio

[test-suite/testsuite.vcxproj:1-892]() defines project with post-build event ([test-suite/testsuite.vcxproj:228-230]()):

```xml
<PostBuildEvent>
  <Message>Auto run test</Message>
  <Command>"$(TargetDir)$(TargetName).exe" --log_level=message --build_info=yes</Command>
</PostBuildEvent>
```

**Sources:** [test-suite/Makefile.am:193-241](), [test-suite/CMakeLists.txt:187-216](), [test-suite/testsuite.vcxproj:228-230]()

---

## Summary

The QuantLib testing framework provides:

1. **Comprehensive validation**: ~180 test files covering all financial components
2. **Two-tier fixture system**: Global setup and per-suite isolation
3. **Flexible execution**: Speed levels (slow/fast/faster) and optional parallelization
4. **Separate benchmarking**: Validates correctness, then measures performance
5. **Multi-platform support**: Integrates with Autotools, CMake, and Visual Studio

This architecture ensures QuantLib maintains high code quality while supporting efficient developer workflows and CI/CD pipelines.

**Sources:** [test-suite/quantlibtestsuite.cpp:1-38](), [test-suite/quantlibglobalfixture.cpp:1-170](), [test-suite/quantlibbenchmark.cpp:1-800]()

---

# Page: Test Suite Architecture

# Test Suite Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.vcxproj](QuantLib.vcxproj)
- [QuantLib.vcxproj.filters](QuantLib.vcxproj.filters)
- [cmake/GenerateHeaders.cmake](cmake/GenerateHeaders.cmake)
- [ql/CMakeLists.txt](ql/CMakeLists.txt)
- [ql/experimental/exoticoptions/Makefile.am](ql/experimental/exoticoptions/Makefile.am)
- [ql/experimental/exoticoptions/all.hpp](ql/experimental/exoticoptions/all.hpp)
- [ql/instruments/Makefile.am](ql/instruments/Makefile.am)
- [ql/instruments/all.hpp](ql/instruments/all.hpp)
- [ql/methods/finitedifferences/Makefile.am](ql/methods/finitedifferences/Makefile.am)
- [ql/methods/finitedifferences/all.hpp](ql/methods/finitedifferences/all.hpp)
- [ql/pricingengines/exotic/Makefile.am](ql/pricingengines/exotic/Makefile.am)
- [ql/pricingengines/exotic/all.hpp](ql/pricingengines/exotic/all.hpp)
- [test-suite/CMakeLists.txt](test-suite/CMakeLists.txt)
- [test-suite/Makefile.am](test-suite/Makefile.am)
- [test-suite/extensibleoptions.cpp](test-suite/extensibleoptions.cpp)
- [test-suite/quantlibbenchmark.cpp](test-suite/quantlibbenchmark.cpp)
- [test-suite/quantlibglobalfixture.cpp](test-suite/quantlibglobalfixture.cpp)
- [test-suite/quantlibglobalfixture.hpp](test-suite/quantlibglobalfixture.hpp)
- [test-suite/quantlibtestsuite.cpp](test-suite/quantlibtestsuite.cpp)
- [test-suite/testsuite.vcxproj](test-suite/testsuite.vcxproj)
- [test-suite/testsuite.vcxproj.filters](test-suite/testsuite.vcxproj.filters)
- [test-suite/toplevelfixture.hpp](test-suite/toplevelfixture.hpp)

</details>



## Purpose and Scope

This document describes QuantLib's comprehensive testing infrastructure, including its organization, build system integration, execution framework, and benchmarking capabilities. The test suite validates the correctness of all QuantLib financial models, mathematical methods, and utility functions across multiple platforms and build environments.

For information about the specific unit tests covering different financial domains, see [Unit Tests](#5.2). For performance measurement and optimization details, see [Benchmarking](#5.3).

## Testing Framework Foundation

QuantLib's test suite is built on the **Boost.Test** framework, providing structured test organization and execution capabilities. The main entry point is defined in `quantlibtestsuite.cpp`, which establishes the test module and configures the execution environment.

```mermaid
graph TD
    subgraph "Test Suite Entry Point"
        QTS["quantlibtestsuite.cpp"] --> BTM["BOOST_TEST_MODULE QuantLibTests"]
        QTS --> PTR["Parallel Test Runner"]
        QTS --> AL["Auto-linking (MSVC)"]
    end
    
    subgraph "Test Framework"
        BTM --> BF["Boost.Test Framework"]
        PTR --> PTE["QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER"]
        BF --> TC["Test Cases"]
        BF --> TS["Test Suites"]
    end
    
    subgraph "Execution Environment"
        TS --> GF["QuantLibGlobalFixture"]
        TC --> TLF["TopLevelFixture"]
        GF --> ENV["Environment Setup"]
        TLF --> CLEANUP["Per-test Cleanup"]
    end
```

**Test Suite Core Components**

Sources: [test-suite/quantlibtestsuite.cpp:21-38](), [test-suite/quantlibglobalfixture.hpp:27-37](), [test-suite/toplevelfixture.hpp:33-53]()

The framework supports both standard and parallel execution modes. When `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` is defined, the test suite can utilize multiple processes for improved performance on large test sets.

## Test Organization Structure

The test suite is organized into domain-specific test files, each covering a particular area of QuantLib functionality. The structure follows the library's modular organization with separate test files for each major component.

```mermaid
graph LR
    subgraph "Test File Categories"
        FI["Fixed Income Tests"]
        EQ["Equity/Options Tests"]
        MM["Mathematical Methods"]
        INF["Inflation Tests"]
        CR["Credit Tests"]
        UT["Utility Tests"]
    end
    
    subgraph "Fixed Income"
        FI --> BONDS["bonds.cpp"]
        FI --> SWAP["swap.cpp"]
        FI --> CF["capfloor.cpp"]
        FI --> CMS["cms.cpp"]
    end
    
    subgraph "Equity/Options"
        EQ --> EURO["europeanoption.cpp"]
        EQ --> AMER["americanoption.cpp"]
        EQ --> ASIAN["asianoptions.cpp"]
        EQ --> BARRIER["barrieroption.cpp"]
    end
    
    subgraph "Mathematical"
        MM --> INTERP["interpolations.cpp"]
        MM --> INTEG["integrals.cpp"]
        MM --> MATRIX["matrices.cpp"]
        MM --> STATS["stats.cpp"]
    end
```

**Test File Inventory**

The complete test inventory is maintained in build system files, ensuring consistency across different platforms:

Sources: [test-suite/Makefile.am:2-174](), [test-suite/CMakeLists.txt:1-174]()

## Build System Integration

The test suite integrates with three primary build systems, each providing platform-specific optimizations and configurations.

```mermaid
graph TD
    subgraph "Build Systems"
        AUTO["Autotools"]
        CMAKE["CMake"]
        MSVC["Visual Studio"]
    end
    
    subgraph "Autotools Configuration"
        AUTO --> MAM["Makefile.am"]
        MAM --> UNITY["Unity Build Support"]
        MAM --> TESTS["Test Execution"]
        MAM --> BENCH["Benchmark Target"]
    end
    
    subgraph "CMake Configuration" 
        CMAKE --> CML["CMakeLists.txt"]
        CML --> QTLIB["ql_test Library"]
        CML --> QTSUITE["ql_test_suite Executable"]
        CML --> QBENCH["ql_benchmark Executable"]
    end
    
    subgraph "Visual Studio"
        MSVC --> VCXPROJ["testsuite.vcxproj"]
        VCXPROJ --> CONFIGS["Multiple Configurations"]
        VCXPROJ --> AUTORUN["Auto-run Post-build"]
    end
```

**Build Configuration Details**

Each build system provides specific features:

- **Autotools**: Supports unity builds for faster compilation, configurable test environments, and automatic test execution
- **CMake**: Creates object library for shared compilation, separate executables for tests and benchmarks
- **Visual Studio**: Multiple build configurations (Debug/Release, static/dynamic runtime), integrated post-build test execution

Sources: [test-suite/Makefile.am:192-260](), [test-suite/CMakeLists.txt:186-217](), [test-suite/testsuite.vcxproj:171-230]()

## Test Fixture Architecture

The test suite employs a two-level fixture system providing both global and per-test setup/teardown capabilities.

```mermaid
graph TD
    subgraph "Fixture Hierarchy"
        GLOBAL["QuantLibGlobalFixture"]
        TOPLEVEL["TopLevelFixture"]
        INDIVIDUAL["Individual Test Cases"]
    end
    
    subgraph "Global Setup"
        GLOBAL --> EVALDATE["Evaluation Date Configuration"]
        GLOBAL --> SPEED["Speed Level Settings"]  
        GLOBAL --> TIMING["Execution Timing"]
        GLOBAL --> CONFIG["QuantLib Settings"]
    end
    
    subgraph "Per-Test Setup"
        TOPLEVEL --> RESTORE["SavedSettings"]
        TOPLEVEL --> CLEANUP["Index Manager Cleanup"]
        TOPLEVEL --> VALIDATION["Test Validation"]
    end
    
    GLOBAL --> TOPLEVEL
    TOPLEVEL --> INDIVIDUAL
```

**Fixture Implementation**

The global fixture configures the testing environment once at startup, while the top-level fixture ensures clean state between individual tests:

- **Global Configuration**: Sets evaluation date, speed levels, and library-wide settings
- **Per-Test Isolation**: Restores settings and clears index manager histories between tests
- **Speed Control**: Supports `--slow`, `--fast`, and `--faster` execution modes

Sources: [test-suite/quantlibglobalfixture.cpp:76-148](), [test-suite/toplevelfixture.hpp:33-53](), [test-suite/quantlibglobalfixture.cpp:151-169]()

## Benchmark System Architecture

The benchmarking system provides performance measurement capabilities through a sophisticated parallel execution framework.

```mermaid
graph TD
    subgraph "Benchmark Framework"
        QBC["quantlibbenchmark.cpp"]
        BM["Benchmark Class"]
        TUF["TestUnitFinder"]
        BS["BenchmarkSupport"]
    end
    
    subgraph "Execution Strategy"
        BM --> VALIDATE["runValidation()"]
        BM --> MEASURE["runBenchmark()"]
        VALIDATE --> BF["Boost Framework Validation"]
        MEASURE --> DIRECT["Direct Test Body Execution"]
    end
    
    subgraph "Parallel Processing"
        BS --> IPC["Boost.IPC Message Queue"]
        BS --> WORKERS["Worker Processes"]
        BS --> SIZES["Predefined Benchmark Sizes"]
        IPC --> WORKDIST["Work Distribution"]
    end
    
    subgraph "Result Collection"
        WORKERS --> TIMING["Performance Timing"]
        TIMING --> METRICS["Tasks/Second Metrics"]
        METRICS --> REPORT["Benchmark Report"]
    end
```

**Benchmark Implementation Strategy**

The benchmark system addresses the performance overhead of the Boost.Test framework by implementing a dual-execution approach:

1. **Validation Phase**: Runs each test once through Boost.Test framework to ensure correctness
2. **Benchmark Phase**: Executes test bodies directly, bypassing framework overhead for accurate timing

The system supports configurable workload sizes and automatic parallelization across available CPU cores.

Sources: [test-suite/quantlibbenchmark.cpp:116-191](), [test-suite/quantlibbenchmark.cpp:232-280](), [test-suite/quantlibbenchmark.cpp:287-580]()

## Test Execution and Environment Control

The test suite provides extensive configuration options for controlling execution behavior and test environment settings.

| Configuration Option | Purpose | Default Behavior |
|----------------------|---------|------------------|
| `--date=YYYY-MM-DD` | Set evaluation date | Known good default (2015-09-16) |
| `--date=today` | Use current date | Dynamic date selection |
| `--slow` | Run all tests | Complete test coverage |
| `--fast` | Skip slowest tests | Moderate test coverage |
| `--faster` | Run only fast tests | Minimal test coverage |

**Environment Configuration**

Test execution can be customized through command-line arguments and environment variables:

- **Date Control**: Allows testing with specific dates to reproduce date-dependent behaviors
- **Speed Levels**: Enables trade-offs between execution time and test coverage
- **Logging**: Configurable through `BOOST_TEST_LOG_LEVEL` and `BOOST_TEST_COLOR_OUTPUT`

Sources: [test-suite/quantlibglobalfixture.cpp:49-73](), [test-suite/quantlibglobalfixture.cpp:151-169](), [test-suite/Makefile.am:235-236]()

## Integration with QuantLib Library

The test suite maintains tight integration with the QuantLib library through carefully managed dependencies and build configurations.

```mermaid
graph TD
    subgraph "Library Dependencies"
        TESTSUITE["Test Suite"]
        QLLIB["QuantLib Library"]
        BOOST["Boost Libraries"]
        SYSTEM["System Libraries"]
    end
    
    subgraph "Linking Configuration"
        TESTSUITE --> QLLIB
        TESTSUITE --> BOOST
        TESTSUITE --> PTHREAD["pthread (Unix)"]
        TESTSUITE --> INTERPROCESS["Boost.Interprocess"]
    end
    
    subgraph "Header Dependencies"
        TESTSUITE --> QLHEADERS["QuantLib Headers"]
        TESTSUITE --> TESTUTILS["Test Utilities"]
        TESTUTILS --> UTILITIES["utilities.hpp"]
        TESTUTILS --> PRECOND["preconditions.hpp"]
    end
    
    subgraph "Auto-linking Support"
        QLLIB --> AUTOLINK["auto_link.hpp"]
        AUTOLINK --> MSVCLIBS["MSVC Library Detection"]
    end
```

**Dependency Management**

The test suite carefully manages its dependencies to ensure proper compilation and execution across different platforms:

- **Library Linking**: Links against the main QuantLib library and required Boost components
- **Threading Support**: Includes pthread support for parallel test execution on Unix systems
- **Auto-linking**: Automatic library detection and linking on Microsoft Visual C++

Sources: [test-suite/Makefile.am:229-233](), [test-suite/CMakeLists.txt:195-201](), [test-suite/quantlibtestsuite.cpp:31-36]()

---

# Page: Unit Tests by Component

# Unit Tests by Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.vcxproj](QuantLib.vcxproj)
- [QuantLib.vcxproj.filters](QuantLib.vcxproj.filters)
- [acinclude.m4](acinclude.m4)
- [cmake/GenerateHeaders.cmake](cmake/GenerateHeaders.cmake)
- [ql/CMakeLists.txt](ql/CMakeLists.txt)
- [ql/experimental/exoticoptions/Makefile.am](ql/experimental/exoticoptions/Makefile.am)
- [ql/experimental/exoticoptions/all.hpp](ql/experimental/exoticoptions/all.hpp)
- [ql/instruments/Makefile.am](ql/instruments/Makefile.am)
- [ql/instruments/all.hpp](ql/instruments/all.hpp)
- [ql/instruments/asianoption.cpp](ql/instruments/asianoption.cpp)
- [ql/instruments/asianoption.hpp](ql/instruments/asianoption.hpp)
- [ql/instruments/barrieroption.cpp](ql/instruments/barrieroption.cpp)
- [ql/instruments/barrieroption.hpp](ql/instruments/barrieroption.hpp)
- [ql/instruments/vanillaoption.cpp](ql/instruments/vanillaoption.cpp)
- [ql/instruments/vanillaoption.hpp](ql/instruments/vanillaoption.hpp)
- [ql/methods/finitedifferences/Makefile.am](ql/methods/finitedifferences/Makefile.am)
- [ql/methods/finitedifferences/all.hpp](ql/methods/finitedifferences/all.hpp)
- [ql/patterns/lazyobject.hpp](ql/patterns/lazyobject.hpp)
- [ql/patterns/observable.cpp](ql/patterns/observable.cpp)
- [ql/patterns/observable.hpp](ql/patterns/observable.hpp)
- [ql/pricingengines/asian/analytic_cont_geom_av_price.cpp](ql/pricingengines/asian/analytic_cont_geom_av_price.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.cpp)
- [ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp](ql/pricingengines/asian/continuousarithmeticasianlevyengine.hpp)
- [ql/pricingengines/exotic/Makefile.am](ql/pricingengines/exotic/Makefile.am)
- [ql/pricingengines/exotic/all.hpp](ql/pricingengines/exotic/all.hpp)
- [ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp](ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp)
- [ql/pricingengines/vanilla/analyticdividendeuropeanengine.hpp](ql/pricingengines/vanilla/analyticdividendeuropeanengine.hpp)
- [ql/shared_ptr.hpp](ql/shared_ptr.hpp)
- [ql/termstructures/globalbootstrap.cpp](ql/termstructures/globalbootstrap.cpp)
- [ql/termstructures/multicurve.cpp](ql/termstructures/multicurve.cpp)
- [ql/termstructures/multicurve.hpp](ql/termstructures/multicurve.hpp)
- [quantlib-config.in](quantlib-config.in)
- [quantlib.pc.in](quantlib.pc.in)
- [test-suite/CMakeLists.txt](test-suite/CMakeLists.txt)
- [test-suite/Makefile.am](test-suite/Makefile.am)
- [test-suite/asianoptions.cpp](test-suite/asianoptions.cpp)
- [test-suite/barrieroption.cpp](test-suite/barrieroption.cpp)
- [test-suite/basketoption.cpp](test-suite/basketoption.cpp)
- [test-suite/cliquetoption.cpp](test-suite/cliquetoption.cpp)
- [test-suite/cms.cpp](test-suite/cms.cpp)
- [test-suite/digitaloption.cpp](test-suite/digitaloption.cpp)
- [test-suite/europeanoption.cpp](test-suite/europeanoption.cpp)
- [test-suite/extensibleoptions.cpp](test-suite/extensibleoptions.cpp)
- [test-suite/forwardoption.cpp](test-suite/forwardoption.cpp)
- [test-suite/jumpdiffusion.cpp](test-suite/jumpdiffusion.cpp)
- [test-suite/lazyobject.cpp](test-suite/lazyobject.cpp)
- [test-suite/observable.cpp](test-suite/observable.cpp)
- [test-suite/piecewiseyieldcurve.cpp](test-suite/piecewiseyieldcurve.cpp)
- [test-suite/quantlibbenchmark.cpp](test-suite/quantlibbenchmark.cpp)
- [test-suite/quantlibglobalfixture.cpp](test-suite/quantlibglobalfixture.cpp)
- [test-suite/quantlibglobalfixture.hpp](test-suite/quantlibglobalfixture.hpp)
- [test-suite/quantlibtestsuite.cpp](test-suite/quantlibtestsuite.cpp)
- [test-suite/quantooption.cpp](test-suite/quantooption.cpp)
- [test-suite/swaptionvolatilitycube.cpp](test-suite/swaptionvolatilitycube.cpp)
- [test-suite/testsuite.vcxproj](test-suite/testsuite.vcxproj)
- [test-suite/testsuite.vcxproj.filters](test-suite/testsuite.vcxproj.filters)
- [test-suite/toplevelfixture.hpp](test-suite/toplevelfixture.hpp)

</details>



## Purpose and Scope

This page documents the organization and structure of QuantLib's approximately 180 unit test files, which collectively validate the library's financial modeling components. Each test file corresponds to a specific financial domain (options, bonds, term structures, etc.) and employs domain-specific validation strategies.

For information about the overall test suite architecture and execution framework, see [Test Suite Architecture](#5.1). For performance benchmarking, see [Benchmark Suite](#5.3).

---

## Test Suite Entry Point

The test suite is built as a single executable that aggregates all component tests using the Boost.Test framework. The main entry point is [test-suite/quantlibtestsuite.cpp:1-38](), which defines the test module and handles library auto-linking:

```cpp
#define BOOST_TEST_MODULE QuantLibTests
```

The test suite can optionally use a parallel test runner via `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER`, which distributes test execution across multiple processes using Boost.Interprocess.

**Sources:** [test-suite/quantlibtestsuite.cpp:1-38]()

---

## Test File Organization

### Complete Test File Listing

All test files are enumerated in three build system configurations:

| Build System | Configuration File | Purpose |
|--------------|-------------------|---------|
| Autotools | [test-suite/Makefile.am:2-175]() | Lists all `.cpp` test sources in `QL_TEST_SRCS` |
| CMake | [test-suite/CMakeLists.txt:1-175]() | Defines `QL_TEST_SOURCES` variable |
| Visual Studio | [test-suite/testsuite.vcxproj:1-1000]() | Project file with all test sources |

The test files are organized by financial domain, with approximately 180 test modules covering:

```mermaid
graph TB
    SUITE["quantlibtestsuite.cpp<br/>Main Test Entry"]
    
    subgraph "Option Pricing Tests (30+ files)"
        EURO["europeanoption.cpp"]
        AMERICAN["americanoption.cpp"]
        ASIAN["asianoptions.cpp"]
        BARRIER["barrieroption.cpp"]
        BASKET["basketoption.cpp"]
        DIGITAL["digitaloption.cpp"]
        EXOTIC["Other exotic options"]
    end
    
    subgraph "Fixed Income Tests (25+ files)"
        BONDS["bonds.cpp"]
        SWAPS["swap.cpp"]
        SWAPTION["swaption.cpp"]
        CMS["cms.cpp"]
        OIS["overnightindexedcoupon.cpp<br/>overnightindexedswap.cpp"]
        CAPFLOOR["capfloor.cpp"]
    end
    
    subgraph "Term Structure Tests (15+ files)"
        PIECEWISE["piecewiseyieldcurve.cpp"]
        TERMSTRUCT["termstructures.cpp"]
        VOLCUBE["swaptionvolatilitycube.cpp"]
        INFLATION["inflation.cpp"]
    end
    
    subgraph "Market Models Tests (10+ files)"
        MM["marketmodel.cpp"]
        MM_CMS["marketmodel_cms.cpp"]
        MM_CALIB["marketmodel_smmcapletcalibration.cpp"]
        LIBOR["libormarketmodel.cpp"]
    end
    
    subgraph "Math & Utilities Tests (40+ files)"
        ARRAY["array.cpp"]
        MATRIX["matrices.cpp"]
        INTERP["interpolations.cpp"]
        DISTRIB["distributions.cpp"]
        CALENDAR["calendars.cpp"]
    end
    
    subgraph "Infrastructure Tests"
        OBSERVABLE["observable.cpp"]
        LAZY["lazyobject.cpp"]
        SETTINGS["settings.cpp"]
    end
    
    SUITE --> EURO
    SUITE --> BONDS
    SUITE --> PIECEWISE
    SUITE --> MM
    SUITE --> ARRAY
    SUITE --> OBSERVABLE
```

**Sources:** [test-suite/Makefile.am:2-175](), [test-suite/CMakeLists.txt:1-175]()

---

## Test Infrastructure

### Fixture Hierarchy

Tests use a two-tier fixture system for setup and teardown:

```mermaid
graph TD
    GLOBAL["QuantLibGlobalFixture<br/>Global setup/teardown"]
    TOPLEVEL["TopLevelFixture<br/>Per-suite isolation"]
    TESTCASE["Individual Test Cases<br/>BOOST_AUTO_TEST_CASE"]
    
    GLOBAL -->|"Initialized once"| TOPLEVEL
    TOPLEVEL -->|"Per test suite"| TESTCASE
    
    GLOBAL_IMPL["quantlibglobalfixture.cpp<br/>- Sets evaluation date<br/>- Configures settings"]
    TOPLEVEL_IMPL["toplevelfixture.hpp<br/>- Inherits global fixture<br/>- Suite-level isolation"]
    
    GLOBAL --> GLOBAL_IMPL
    TOPLEVEL --> TOPLEVEL_IMPL
```

The `QuantLibGlobalFixture` is defined in [test-suite/quantlibglobalfixture.cpp]() and handles global initialization. The `TopLevelFixture` is declared in [test-suite/toplevelfixture.hpp]() and ensures each test suite has proper isolation.

Test files use these fixtures via:
```cpp
BOOST_FIXTURE_TEST_SUITE(QuantLibTests, TopLevelFixture)
BOOST_AUTO_TEST_SUITE(ComponentTests)
BOOST_AUTO_TEST_CASE(testSomething) { ... }
```

**Sources:** [test-suite/quantlibglobalfixture.cpp](), [test-suite/toplevelfixture.hpp]()

### Common Test Utilities

The [test-suite/utilities.hpp]() and [test-suite/utilities.cpp]() files provide shared testing infrastructure:

| Utility | Purpose |
|---------|---------|
| `REPORT_FAILURE` macros | Standardized error reporting with detailed context |
| `flatRate()`, `flatVol()` | Create flat term structures for testing |
| `exerciseTypeToString()` | Convert exercise types to readable strings |
| `payoffTypeToString()` | Convert payoff types to readable strings |
| String formatting helpers | Format rates, volatilities, and dates consistently |

**Sources:** [test-suite/utilities.hpp]()

---

## Option Pricing Test Components

### European Option Tests

The [test-suite/europeanoption.cpp:1-800]() file tests analytical and numerical pricing of European options:

```mermaid
graph LR
    TEST["EuropeanOptionTests"]
    
    subgraph "Test Cases"
        VALUES["testValues<br/>Known pricing formulas"]
        GREEKS["testGreeks<br/>Delta, gamma, theta, etc."]
        PARITY["testImpliedVol<br/>Put-call parity"]
        MC["testMCPricing<br/>Monte Carlo validation"]
        FD["testFDPricing<br/>Finite difference validation"]
    end
    
    subgraph "Engines Tested"
        ANALYTIC["AnalyticEuropeanEngine"]
        BINOMIAL["BinomialEngine<br/>JR, CRR, EQP, TIAN, etc."]
        MCENGINE["MCEuropeanEngine"]
        FDENGINE["FDBlackScholesVanillaEngine"]
        FFT["FFTVanillaEngine"]
    end
    
    TEST --> VALUES
    TEST --> GREEKS
    TEST --> PARITY
    TEST --> MC
    TEST --> FD
    
    VALUES --> ANALYTIC
    GREEKS --> ANALYTIC
    MC --> MCENGINE
    FD --> FDENGINE
```

Tests validate against known values from option pricing literature (Haug's "Option Pricing Formulas"):

```cpp
struct EuropeanOptionData {
    Option::Type type;
    Real strike;
    Real s;        // spot
    Rate q;        // dividend
    Rate r;        // risk-free rate
    Time t;        // time to maturity
    Volatility v;  // volatility
    Real result;   // expected result
    Real tol;      // tolerance
};
```

**Sources:** [test-suite/europeanoption.cpp:50-100]()

### Asian Option Tests

The [test-suite/asianoptions.cpp:1-2000]() file validates geometric and arithmetic averaging:

```mermaid
graph TB
    ASIAN["AsianOptionTests"]
    
    subgraph "Average Types"
        GEOM["Geometric Average<br/>Analytical solutions"]
        ARITH["Arithmetic Average<br/>Approximations/MC"]
    end
    
    subgraph "Averaging Methods"
        CONT["Continuous Averaging"]
        DISC["Discrete Averaging<br/>Fixed dates"]
    end
    
    subgraph "Engines"
        ANALYTIC_GEOM["AnalyticContinuousGeometricAveragePriceAsianEngine"]
        TURNBULL["TurnbullWakemanAsianEngine"]
        MC_ASIAN["MCDiscreteArithmeticAPEngine"]
        FD_ASIAN["FDBlackScholesAsianEngine"]
        CHOI["ChoiAsianEngine"]
        VECER["ContinuousArithmeticAsianVecerEngine"]
    end
    
    ASIAN --> GEOM
    ASIAN --> ARITH
    GEOM --> CONT
    GEOM --> DISC
    ARITH --> CONT
    ARITH --> DISC
    
    CONT --> ANALYTIC_GEOM
    ARITH --> TURNBULL
    DISC --> MC_ASIAN
    DISC --> FD_ASIAN
    ARITH --> CHOI
    CONT --> VECER
```

Tests handle both past and future fixings:

```cpp
Size pastFixings = Null<Size>();
Real runningAccumulator = Null<Real>();
std::vector<Date> fixingDates;  // Future fixing dates
```

**Sources:** [test-suite/asianoptions.cpp:100-200]()

### Barrier Option Tests

The [test-suite/barrieroption.cpp:1-2500]() file tests single and double barrier options:

| Barrier Type | Description | Test Cases |
|--------------|-------------|------------|
| DownIn | Activates when spot falls below barrier | European & American |
| DownOut | Deactivates when spot falls below barrier | European & American |
| UpIn | Activates when spot rises above barrier | European & American |
| UpOut | Deactivates when spot rises above barrier | European & American |

Tests validate:
- Analytical barrier option formulas
- PDE-based pricing (Finite Differences)
- Monte Carlo simulations with barrier monitoring
- Rebate payments upon barrier hit/expiry

**Sources:** [test-suite/barrieroption.cpp:1-500]()

### Basket Option Tests

The [test-suite/basketoption.cpp:1-3000]() file tests multi-asset options:

```mermaid
graph LR
    BASKET["BasketOptionTests"]
    
    subgraph "Basket Types"
        MIN["MinBasket<br/>Payoff on worst performer"]
        MAX["MaxBasket<br/>Payoff on best performer"]
        SPREAD["SpreadBasket<br/>Payoff on difference"]
    end
    
    subgraph "Pricing Methods"
        KIRK["KirkEngine<br/>Spread approximation"]
        STULZ["StulzEngine<br/>Min/max analytical"]
        FD2D["Fd2dBlackScholesVanillaEngine"]
        MC["MCEuropeanBasketEngine"]
    end
    
    BASKET --> MIN
    BASKET --> MAX
    BASKET --> SPREAD
    
    MIN --> STULZ
    MAX --> STULZ
    SPREAD --> KIRK
    MIN --> FD2D
    MAX --> FD2D
    SPREAD --> MC
```

**Sources:** [test-suite/basketoption.cpp:100-200]()

---

## Fixed Income Test Components

### Piecewise Yield Curve Tests

The [test-suite/piecewiseyieldcurve.cpp:1-2000]() file is one of the most comprehensive, testing bootstrapping algorithms:

```mermaid
graph TB
    PYC["PiecewiseYieldCurveTests"]
    
    subgraph "Rate Helpers"
        DEPOSITS["DepositRateHelper<br/>Short-term deposits"]
        FRAS["FraRateHelper<br/>Forward rate agreements"]
        FUTURES["FuturesRateHelper<br/>IMM/ASX futures"]
        SWAPS["SwapRateHelper<br/>Interest rate swaps"]
        BONDS["FixedRateBondHelper<br/>Government bonds"]
        OIS["OisRateHelper<br/>Overnight indexed swaps"]
    end
    
    subgraph "Interpolation Methods"
        LINEAR["Linear"]
        LOGLINEAR["LogLinear"]
        CUBIC["CubicSpline"]
        MONOTONE["ConvexMonotone"]
    end
    
    subgraph "Bootstrap Types"
        DISCOUNT["Discount factors"]
        ZERO["Zero rates"]
        FORWARD["Forward rates"]
    end
    
    subgraph "Validation"
        REPRICING["Instrument repricing<br/>matches market quotes"]
        CONSISTENCY["Internal consistency<br/>across instruments"]
    end
    
    PYC --> DEPOSITS
    PYC --> FRAS
    PYC --> FUTURES
    PYC --> SWAPS
    PYC --> BONDS
    PYC --> OIS
    
    DEPOSITS --> LINEAR
    SWAPS --> CUBIC
    BONDS --> LOGLINEAR
    
    LINEAR --> DISCOUNT
    CUBIC --> ZERO
    LOGLINEAR --> FORWARD
    
    DISCOUNT --> REPRICING
    ZERO --> CONSISTENCY
```

The main test function [test-suite/piecewiseyieldcurve.cpp:349-562]() validates that bootstrapped curves correctly reprice the input instruments:

```cpp
template <class T, class I, template<class C> class B>
void testCurveConsistency(CommonVars& vars,
                          const I& interpolator = I(),
                          Real tolerance = 1.0e-9) {
    
    vars.termStructure = ext::make_shared<PiecewiseYieldCurve<T,I,B>>(
        vars.settlement, vars.instruments, Actual360(), interpolator);
    
    // Check deposits reprice correctly
    // Check swaps reprice correctly
    // Check FRAs reprice correctly
    // Check futures reprice correctly
}
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:82-562]()

### CMS Tests

The [test-suite/cms.cpp:1-800]() file tests Constant Maturity Swap coupons and pricers:

```mermaid
graph TB
    CMS["CmsTests"]
    
    subgraph "CMS Coupon Types"
        PLAIN["Plain CMS Coupon"]
        CAPPED["Capped CMS Coupon"]
        FLOORED["Floored CMS Coupon"]
        COLLARED["Collared CMS Coupon"]
    end
    
    subgraph "Pricing Methods"
        HAGAN["Analytic/Numeric HaganPricer<br/>Convexity adjustment"]
        LINEAR["LinearTsrPricer<br/>Linear TSR model"]
    end
    
    subgraph "Volatility Structures"
        ATM["ATM Swaption Vol Matrix"]
        CUBE["Swaption Vol Cube<br/>SABR smile"]
    end
    
    subgraph "Yield Curve Models"
        STANDARD["Standard"]
        EXACTYIELD["ExactYield"]
        PARALLEL["ParallelShifts"]
        NONPARALLEL["NonParallelShifts"]
    end
    
    CMS --> PLAIN
    CMS --> CAPPED
    CMS --> FLOORED
    
    PLAIN --> HAGAN
    CAPPED --> LINEAR
    
    HAGAN --> ATM
    HAGAN --> CUBE
    
    HAGAN --> STANDARD
    HAGAN --> EXACTYIELD
    LINEAR --> PARALLEL
```

**Sources:** [test-suite/cms.cpp:50-250]()

### Overnight Indexed Coupon Tests

The [test-suite/overnightindexedcoupon.cpp]() file validates OIS coupon calculations with lookback periods, lockout conventions, and rate cutoffs:

| Test Case | Validates |
|-----------|-----------|
| `testPastCouponRate` | Coupons with all past fixings |
| `testCurrentCouponRate` | Coupons with current fixing |
| `testFutureCouponRate` | Coupons with projected rates |
| `testRateCutoff` | Rate cutoff conventions |
| `testLookback` | Lookback period handling |
| `testLockout` | Lockout period handling |
| `testTelescopicValueDates` | Non-telescopic date adjustments |

**Sources:** [test-suite/overnightindexedcoupon.cpp]()

---

## Term Structure Test Components

### Swaption Volatility Cube Tests

The [test-suite/swaptionvolatilitycube.cpp:1-800]() file validates volatility cube construction and SABR smile fitting:

```mermaid
graph TB
    VOLCUBE["SwaptionVolatilityCubeTests"]
    
    subgraph "Cube Construction"
        ATMVOL["ATM Volatility Matrix<br/>Base volatility surface"]
        SPREADS["Vol Spreads Matrix<br/>Smile by strike"]
    end
    
    subgraph "Cube Types"
        INTERPOLATED["InterpolatedSwaptionVolatilityCube<br/>Direct vol interpolation"]
        SABR["SabrSwaptionVolatilityCube<br/>SABR parameter interpolation"]
    end
    
    subgraph "Tests"
        ATM_TEST["testAtmVols<br/>ATM level preservation"]
        SPREAD_TEST["testSpreadedCube<br/>Parallel vol shifts"]
        SABR_TEST["testSabrVols<br/>SABR smile fit quality"]
        OBS_TEST["testObservability<br/>Observable pattern"]
    end
    
    VOLCUBE --> ATMVOL
    VOLCUBE --> SPREADS
    
    ATMVOL --> INTERPOLATED
    ATMVOL --> SABR
    SPREADS --> INTERPOLATED
    SPREADS --> SABR
    
    INTERPOLATED --> ATM_TEST
    SABR --> SABR_TEST
    INTERPOLATED --> SPREAD_TEST
    SABR --> OBS_TEST
```

**Sources:** [test-suite/swaptionvolatilitycube.cpp:1-800]()

---

## Market Model Test Components

The market model tests validate LIBOR Market Model (LMM) calibration and evolution:

| Test File | Focus Area |
|-----------|-----------|
| [test-suite/marketmodel.cpp]() | Basic market model setup |
| [test-suite/marketmodel_cms.cpp]() | CMS products in market models |
| [test-suite/marketmodel_smm.cpp]() | Swaption Market Model |
| [test-suite/marketmodel_smmcapletcalibration.cpp]() | Caplet calibration |
| [test-suite/marketmodel_smmcapletalphacalibration.cpp]() | Alpha parameter calibration |
| [test-suite/libormarketmodel.cpp]() | LIBOR market model specifics |

**Sources:** [test-suite/Makefile.am:100-110]()

---

## Pattern and Infrastructure Tests

### Observable Pattern Tests

The [test-suite/observable.cpp:1-400]() file validates the Observer/Observable pattern:

```mermaid
graph LR
    OBS_TEST["ObservableTests"]
    
    subgraph "Test Cases"
        BASIC["testObservableSettings<br/>Update enable/disable"]
        DEFERRED["testDeferredObservers<br/>Deferred updates"]
        MULTIPLE["testMultipleObservers<br/>Multiple registrations"]
        CHAIN["testChainedObservers<br/>Update propagation"]
    end
    
    subgraph "Classes Tested"
        OBSERVABLE["Observable<br/>ql/patterns/observable.hpp"]
        OBSERVER["Observer<br/>ql/patterns/observable.hpp"]
        SETTINGS["ObservableSettings<br/>Global update control"]
    end
    
    OBS_TEST --> BASIC
    OBS_TEST --> DEFERRED
    OBS_TEST --> MULTIPLE
    
    BASIC --> OBSERVABLE
    DEFERRED --> SETTINGS
    MULTIPLE --> OBSERVER
```

**Sources:** [test-suite/observable.cpp:1-400](), [ql/patterns/observable.hpp:1-200]()

### LazyObject Tests

The [test-suite/lazyobject.cpp:1-200]() file validates calculation caching:

```cpp
class LazyObjectTest : public LazyObject {
    // Tests that calculations are performed only when needed
    // and cached until marked as stale
    void performCalculations() const override;
};
```

**Sources:** [test-suite/lazyobject.cpp:1-200](), [ql/patterns/lazyobject.hpp:1-100]()

---

## Test Validation Strategies

### Validation Method Taxonomy

```mermaid
graph TB
    VALIDATION["Test Validation Methods"]
    
    subgraph "Comparison Methods"
        KNOWN["Known Values<br/>Literature references"]
        ANALYTICAL["Analytical Formulas<br/>Closed-form solutions"]
        APPROX["Approximations<br/>Numerical methods"]
    end
    
    subgraph "Financial Identities"
        PARITY["Put-Call Parity<br/>C - P = S - K*exp(-rT)"]
        NOARB["No-Arbitrage<br/>Forward = Spot*exp((r-q)T)"]
        CONSISTENCY["Instrument Repricing<br/>Market quote = Model price"]
    end
    
    subgraph "Numerical Checks"
        CONVERGENCE["Convergence Tests<br/>Refinement reduces error"]
        SYMMETRY["Symmetry Tests<br/>Call/Put equivalence"]
        MONOTONE["Monotonicity<br/>Greeks have expected signs"]
    end
    
    subgraph "Cross-Validation"
        ENGINE["Engine Comparison<br/>MC vs FD vs Analytical"]
        TRANSFORM["Price Transformations<br/>Foreign vs Domestic"]
    end
    
    VALIDATION --> KNOWN
    VALIDATION --> PARITY
    VALIDATION --> CONVERGENCE
    VALIDATION --> ENGINE
    
    KNOWN --> ANALYTICAL
    PARITY --> NOARB
    CONVERGENCE --> SYMMETRY
    ENGINE --> TRANSFORM
```

**Sources:** [test-suite/europeanoption.cpp:1-1000](), [test-suite/piecewiseyieldcurve.cpp:349-562]()

### Error Reporting Macros

Each test domain defines custom `REPORT_FAILURE` macros for detailed error context:

```cpp
#define REPORT_FAILURE(greekName, payoff, exercise, s, q, r, today, \
                       v, expected, calculated, error, tolerance)
```

These macros output:
- Instrument type and payoff details
- Market data (spot, strike, rates, volatilities)
- Expected vs. calculated values
- Absolute error and tolerance threshold

**Sources:** [test-suite/europeanoption.cpp:52-68](), [test-suite/asianoptions.cpp:62-88]()

---

## Test Data Organization

### Common Variables Pattern

Most test suites define a `CommonVars` struct to centralize test setup:

```cpp
struct CommonVars {
    // Market data
    Calendar calendar;
    Date today, settlement;
    DayCounter dayCounter;
    
    // Term structures
    RelinkableHandle<YieldTermStructure> riskFreeRate;
    RelinkableHandle<YieldTermStructure> dividendYield;
    RelinkableHandle<BlackVolTermStructure> volatility;
    
    // Instruments
    std::vector<ext::shared_ptr<RateHelper>> instruments;
    
    // Setup
    CommonVars() {
        // Initialize market data
        // Create term structures
        // Build instruments
    }
};
```

**Sources:** [test-suite/piecewiseyieldcurve.cpp:165-346](), [test-suite/cms.cpp:50-244]()

### Test Case Patterns

Tests follow consistent patterns:

```mermaid
graph LR
    SETUP["Test Setup<br/>CommonVars initialization"]
    CREATE["Instrument Creation<br/>Payoff + Exercise"]
    ENGINE["Engine Selection<br/>Pricing method"]
    PRICE["Calculate Price<br/>instrument->NPV()"]
    VALIDATE["Validation<br/>Compare vs expected"]
    REPORT["Report Failure<br/>REPORT_FAILURE macro"]
    
    SETUP --> CREATE
    CREATE --> ENGINE
    ENGINE --> PRICE
    PRICE --> VALIDATE
    VALIDATE -->|"Error > tolerance"| REPORT
```

**Sources:** [test-suite/europeanoption.cpp:200-400]()

---

## Benchmark Integration

The [test-suite/quantlibbenchmark.cpp:1-800]() file extends the test suite for performance measurement:

```mermaid
graph TB
    BENCH["quantlibbenchmark.cpp"]
    
    subgraph "Benchmark Class"
        NAME["Test Name"]
        COST["Relative Cost<br/>Runtime weighting"]
        BODY["Test Body<br/>Direct function call"]
        VALIDATE["runValidation()<br/>Boost.Test framework"]
        RUN["runBenchmark()<br/>Direct execution"]
    end
    
    subgraph "Parallel Execution"
        MASTER["Master Process<br/>Task distribution"]
        WORKERS["Worker Processes<br/>Task execution"]
        IPC["Boost.Interprocess<br/>Message queue"]
    end
    
    BENCH --> NAME
    BENCH --> COST
    NAME --> BODY
    COST --> VALIDATE
    BODY --> RUN
    
    MASTER --> IPC
    IPC --> WORKERS
    WORKERS --> RUN
```

Benchmarks bypass Boost.Test overhead by calling test bodies directly after initial validation:

```cpp
// First run validates correctness
double time = benchmark.runValidation();

// Subsequent runs measure performance
for (int i = 0; i < iterations; ++i) {
    time += benchmark.runBenchmark();
}
```

**Sources:** [test-suite/quantlibbenchmark.cpp:116-191]()

---

## Test Compilation Modes

### Unity Build Support

Both Autotools and CMake support unity builds for faster compilation:

**Autotools:** [test-suite/Makefile.am:204-228]()
```makefile
if UNITY_BUILD
unity.cpp: Makefile.am
    echo "/* This file is automatically generated */" > $@
    for i in $(QL_TEST_SRCS); do \
        echo "#include \"test-suite/$$i\"" >> $@; \
    done
endif
```

**CMake:** [test-suite/CMakeLists.txt:192-196]()
```cmake
if(CMAKE_UNITY_BUILD)
    target_compile_options(ql_test PUBLIC "/bigobj")
endif()
```

**Sources:** [test-suite/Makefile.am:204-228](), [test-suite/CMakeLists.txt:192-196]()

---

## Summary

The QuantLib test suite comprises approximately 180 component-specific test files organized by financial domain. Tests employ domain-appropriate validation strategies: option tests verify put-call parity and compare against analytical formulas, yield curve tests ensure instrument repricing consistency, and market model tests validate calibration accuracy. The test infrastructure uses Boost.Test with a two-tier fixture system (`QuantLibGlobalFixture` and `TopLevelFixture`) and provides shared utilities for error reporting, term structure creation, and string formatting. The parallel benchmark suite extends this infrastructure for performance measurement across multiple processes.

---

# Page: Benchmark Suite

# Benchmark Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.vcxproj](QuantLib.vcxproj)
- [QuantLib.vcxproj.filters](QuantLib.vcxproj.filters)
- [cmake/GenerateHeaders.cmake](cmake/GenerateHeaders.cmake)
- [ql/CMakeLists.txt](ql/CMakeLists.txt)
- [ql/experimental/exoticoptions/Makefile.am](ql/experimental/exoticoptions/Makefile.am)
- [ql/experimental/exoticoptions/all.hpp](ql/experimental/exoticoptions/all.hpp)
- [ql/instruments/Makefile.am](ql/instruments/Makefile.am)
- [ql/instruments/all.hpp](ql/instruments/all.hpp)
- [ql/methods/finitedifferences/Makefile.am](ql/methods/finitedifferences/Makefile.am)
- [ql/methods/finitedifferences/all.hpp](ql/methods/finitedifferences/all.hpp)
- [ql/pricingengines/exotic/Makefile.am](ql/pricingengines/exotic/Makefile.am)
- [ql/pricingengines/exotic/all.hpp](ql/pricingengines/exotic/all.hpp)
- [test-suite/CMakeLists.txt](test-suite/CMakeLists.txt)
- [test-suite/Makefile.am](test-suite/Makefile.am)
- [test-suite/extensibleoptions.cpp](test-suite/extensibleoptions.cpp)
- [test-suite/quantlibbenchmark.cpp](test-suite/quantlibbenchmark.cpp)
- [test-suite/quantlibglobalfixture.cpp](test-suite/quantlibglobalfixture.cpp)
- [test-suite/quantlibglobalfixture.hpp](test-suite/quantlibglobalfixture.hpp)
- [test-suite/quantlibtestsuite.cpp](test-suite/quantlibtestsuite.cpp)
- [test-suite/testsuite.vcxproj](test-suite/testsuite.vcxproj)
- [test-suite/testsuite.vcxproj.filters](test-suite/testsuite.vcxproj.filters)
- [test-suite/toplevelfixture.hpp](test-suite/toplevelfixture.hpp)

</details>



The QuantLib benchmark suite (`quantlib-benchmark`) provides performance measurement for computationally intensive financial calculations. It reuses the test suite infrastructure from [Unit Tests](#5.2) but executes tests in a specialized two-phase approach: first validating correctness through Boost.Test, then measuring performance by directly calling test bodies to eliminate framework overhead. The system supports parallel execution across multiple processes using Boost.IPC for work distribution.

## Architecture Overview

The benchmarking system is built on top of the Boost.Test framework but bypasses its overhead during performance measurements. It reuses test cases from the test suite while providing specialized execution modes for accurate timing and parallel processing.

Two-Phase Execution Architecture

```mermaid
graph TD
    TestSuiteTests["~174 Test Suite Tests"] --> BenchmarkClass["Benchmark Class<br/>wraps each test"]
    
    BenchmarkClass --> Phase1["Phase 1: Validation"]
    BenchmarkClass --> Phase2["Phase 2: Performance"]
    
    Phase1 --> BoostRun["runValidation()<br/>via Boost.Test framework"]
    Phase2 --> DirectRun["runBenchmark()<br/>direct testBody_ call"]
    
    BoostRun --> BenchmarkResult["BenchmarkResult<br/>test_observer"]
    BenchmarkResult --> CheckPass{"All tests<br/>passed?"}
    CheckPass -->|No| Terminate["Terminate benchmark"]
    CheckPass -->|Yes| DirectRun
    
    DirectRun --> SingleProc["Single Process<br/>--nProc=1"]
    DirectRun --> MultiProc["Multi-Process<br/>--nProc=N"]
    
    MultiProc --> MessageQueue["boost::interprocess::<br/>message_queue"]
    MessageQueue --> Workers["N Worker Processes"]
    Workers --> TasksPerSec["Tasks/Second Metric"]
    SingleProc --> TasksPerSec
```

Sources: [test-suite/quantlibbenchmark.cpp:116-191](), [test-suite/quantlibbenchmark.cpp:145-183]()
</thinking>

The benchmark suite enforces correctness before measuring performance: `runValidation()` executes each test once through the Boost framework to verify results, then `runBenchmark()` directly invokes the test body multiple times for accurate timing measurements.

## Core Components

### Benchmark Class

The `Benchmark` class encapsulates individual performance tests with dual execution modes.

Core Benchmark Components

```mermaid
classDiagram
    class Benchmark {
        -string name_
        -const test_unit* test_
        -double cost_
        -double totalRuntime_
        -function~void~ testBody_
        +Benchmark(name, body, cost)
        +runValidation() double
        +runBenchmark() double
        +getCost() double
        +getName() string
        +getTotalRuntime() double
        +foundTestUnit() bool
        +setTestUnit(unit)
    }
    
    class BenchmarkResult {
        -bool passed_
        +BenchmarkResult()
        +assertion_result(ar)
        +pass() bool
        +reset()
    }
    
    class TestUnitFinder {
        -vector~Benchmark~ bm_
        +visit(test_unit) bool
        +findAllTests(argv, bm) static
        +init_unit_test_suite() bool
    }
    
    class BenchmarkSupport {
        +int verbose
        +vector~pair~ bmSizes
        +parseBmSize(size) unsigned int
    }
    
    Benchmark --> BenchmarkResult : "validates with"
    TestUnitFinder --> Benchmark : "locates test units"
    BenchmarkSupport --> Benchmark : "configures"
```

Key members and their roles:

| Member | Type | Purpose |
|--------|------|---------|
| `name_` | `std::string` | Test name for Boost test unit lookup |
| `test_` | `const test_unit*` | Pointer to Boost test unit |
| `cost_` | `double` | Relative computational cost for work distribution |
| `totalRuntime_` | `double` | Accumulated runtime across multiple executions |
| `testBody_` | `std::function<void()>` | Direct callable bypassing Boost overhead |

Sources: [test-suite/quantlibbenchmark.cpp:116-191](), [test-suite/quantlibbenchmark.cpp:289-295]()

### Test Discovery and Validation

Test Unit Discovery Process

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant TUF as "TestUnitFinder"
    participant Framework as "Boost Framework"
    participant Benchmarks as "vector~Benchmark~"
    
    Main->>Framework: init(init_unit_test_suite)
    Framework->>Framework: finalize_setup_phase()
    Main->>TUF: findAllTests(argv, bm)
    TUF->>Framework: traverse_test_tree()
    
    loop For each test_unit
        Framework->>TUF: visit(test_unit)
        TUF->>TUF: Check name match
        TUF->>Benchmarks: setTestUnit(unit)
    end
    
    TUF->>Benchmarks: Verify all found
    alt Missing test unit
        TUF->>Main: throw runtime_error
    end
```

The `TestUnitFinder` visitor pattern implementation matches benchmark names against Boost test unit paths. Each test name is expected to start with "QuantLibTests/" (14 characters), which is stripped during matching.

Validation Observer Pattern

```mermaid
classDiagram
    class test_observer {
        <<interface>>
        +assertion_result(ar)
    }
    
    class BenchmarkResult {
        -bool passed_
        +BenchmarkResult()
        +~BenchmarkResult()
        +assertion_result(ar)
        +pass() bool
        +reset()
    }
    
    class framework {
        +register_observer(observer)
        +deregister_observer(observer)
    }
    
    test_observer <|-- BenchmarkResult
    framework --> test_observer : "notifies"
```

The `BenchmarkResult` observer registers with the Boost framework in its constructor and deregisters in its destructor. It monitors `assertion_result()` callbacks and maintains cumulative pass/fail state, ensuring any single failure causes the entire benchmark to terminate.

Sources: [test-suite/quantlibbenchmark.cpp:232-280](), [test-suite/quantlibbenchmark.cpp:201-225](), [test-suite/quantlibbenchmark.cpp:241-254]()

## Build System Integration

The benchmarking system integrates with both Autotools and CMake build systems, creating separate executable targets from the main test suite.

### Autotools Configuration

```mermaid
graph LR
    TestSources["QL_TEST_SRCS<br/>174 test files"] --> TestSuite["quantlib-test-suite"]
    TestSources --> Benchmark["quantlib-benchmark"]
    
    AutoBenchmark{"AUTO_BENCHMARK<br/>flag"} --> BinPrograms["bin_PROGRAMS"]
    AutoBenchmark --> NoinstPrograms["noinst_PROGRAMS"]
    
    BinPrograms --> TestSuite
    BinPrograms --> Benchmark
    NoinstPrograms --> Benchmark
    
    MakeTarget["make benchmark"] --> BenchmarkExec["./quantlib-benchmark"]
```

The Makefile defines conditional compilation based on the `AUTO_BENCHMARK` flag:
- When enabled: Both test suite and benchmark are installed binaries
- When disabled: Benchmark is built but not installed

Sources: [test-suite/Makefile.am:196-201](), [test-suite/Makefile.am:238-240]()

### CMake Configuration

```mermaid
graph TD
    QLTestSources["QL_TEST_SOURCES<br/>173 test files"] --> QLTestObject["ql_test OBJECT library"]
    QLTestObject --> TestSuiteExe["ql_test_suite executable"]
    QLTestObject --> BenchmarkExe["ql_benchmark executable"]
    
    BuildFlag["QL_BUILD_TEST_SUITE"] --> ConditionalBuild["Conditional compilation"]
    InstallTestFlag["QL_INSTALL_TEST_SUITE"] --> TestSuiteInstall["Test suite installation"]
    InstallBenchFlag["QL_INSTALL_BENCHMARK"] --> BenchmarkInstall["Benchmark installation"]
    
    TestSuiteExe --> TestTarget["quantlib_test_suite CTest"]
```

Sources: [test-suite/CMakeLists.txt:186-215]()

## Task Distribution and Execution

### Work Distribution Strategy

The benchmark suite distributes work using a cost-based approach where each benchmark has a relative computational cost. Tasks are assigned dynamically to workers via a message queue to ensure load balancing.

Task Distribution Architecture

```mermaid
graph LR
    Master["Master Process"] --> CreateQueue["Create message_queue<br/>name: bmQueue"]
    CreateQueue --> PopulateWork["Populate work items<br/>by cost-weighted repetition"]
    
    PopulateWork --> Task1["Task 1: benchmark_name"]
    PopulateWork --> Task2["Task 2: benchmark_name"]
    PopulateWork --> TaskN["Task N: benchmark_name"]
    
    Master --> SpawnWorkers["Spawn N worker processes<br/>boost::process::child"]
    
    SpawnWorkers --> Worker1["Worker Process 1"]
    SpawnWorkers --> Worker2["Worker Process 2"]
    SpawnWorkers --> WorkerN["Worker Process N"]
    
    Worker1 --> PullWork1["message_queue::receive()"]
    Worker2 --> PullWork2["message_queue::receive()"]
    WorkerN --> PullWorkN["message_queue::receive()"]
    
    PullWork1 --> Execute1["Execute benchmark"]
    PullWork2 --> Execute2["Execute benchmark"]
    PullWorkN --> ExecuteN["Execute benchmark"]
    
    Execute1 --> SendResult1["message_queue::send(runtime)"]
    Execute2 --> SendResult2["message_queue::send(runtime)"]
    ExecuteN --> SendResultN["message_queue::send(runtime)"]
    
    SendResult1 --> Aggregate["Master aggregates results"]
    SendResult2 --> Aggregate
    SendResultN --> Aggregate
```

The message queue implementation uses `boost::interprocess::message_queue` with fixed-size messages. Workers continuously pull work until the queue is empty, then signal completion.

Sources: [test-suite/quantlibbenchmark.cpp:44-54](), [test-suite/quantlibbenchmark.cpp:313-400]()

### Single Process Mode

For development and validation, single-process execution avoids IPC overhead:

```bash
./quantlib-benchmark --size=1 --nProc=1
```

In this mode, the master process directly executes all benchmarks sequentially without spawning workers.

### Multi-Process Mode

Production benchmarking uses parallel execution:

```bash
# Auto-detect hardware threads (default)
./quantlib-benchmark

# Specify process count explicitly
./quantlib-benchmark --nProc=16

# Large workload across 32 processes
./quantlib-benchmark --size=large --nProc=32
```

Worker processes are spawned using `boost::process::child` (or `boost::process::v1::child` for Boost >= 1.88), each receiving the `--worker` flag to distinguish their role.

Sources: [test-suite/quantlibbenchmark.cpp:44-52](), [test-suite/quantlibbenchmark.cpp:25-36]()

## Performance Metrics and Sizing

### Benchmark Sizes

The `BenchmarkSupport::bmSizes` vector defines predefined workload scales:

| Size | Multiplier | Typical Runtime | Use Case |
|------|------------|-----------------|----------|
| `tiny` | 1 | Seconds | Quick development validation |
| `small` | 10 | Tens of seconds | Local testing |
| `medium` | 100 | Minutes | Standard CI benchmarking |
| `large` | 1000 | Tens of minutes | Stress testing |
| `huge` | 10000 | Hours | Maximum throughput measurement |

Example usage:
```bash
./quantlib-benchmark --size=medium
./quantlib-benchmark --size=1000  # Custom multiplier
```

Sources: [test-suite/quantlibbenchmark.cpp:298-312]()

### Performance Measurement

The benchmark outputs throughput as **tasks per second**, calculated as:

```
tasks/second = (total_tasks × size_multiplier) / total_wall_time
```

Weak Scaling Characteristics

```mermaid
graph LR
    Size1x["size=1x<br/>Time: t"] --> Time2x["size=2x<br/>Time: ≈2t"]
    Time2x --> Time10x["size=10x<br/>Time: ≈10t"]
    Time10x --> Throughput["tasks/sec<br/>remains constant"]
    
    Cores1["1 core<br/>Rate: r"] --> Cores2["2 cores<br/>Rate: ≈r"]
    Cores2 --> Cores16["16 cores<br/>Rate: ≈r"]
    Cores16 --> Saturation["Saturated machine:<br/>weak scaling"]
```

The benchmark exhibits weak scaling: doubling workload size doubles execution time while maintaining constant throughput. This behavior validates that the workload is CPU-bound and properly distributed.

Sources: [test-suite/quantlibbenchmark.cpp:298-312]()

## Integration with Test Framework

The benchmarking system maintains compatibility with the existing test infrastructure while providing performance-oriented execution paths.

```mermaid
graph LR
    BoostTest["Boost.Test Framework"] --> ValidationPath["Validation Execution"]
    DirectCall["Direct Test Body"] --> PerformancePath["Performance Execution"]
    
    ValidationPath --> Overhead["Framework Overhead<br/>(High)"]
    ValidationPath --> Checking["Result Validation<br/>(Enabled)"]
    
    PerformancePath --> MinimalOverhead["Minimal Overhead<br/>(Low)"]
    PerformancePath --> NoChecking["Result Validation<br/>(Disabled)"]
    
    BenchmarkClass["Benchmark Class"] --> ValidationPath
    BenchmarkClass --> PerformancePath
```

This dual-mode approach ensures:
- **Correctness**: Each test runs once through Boost framework for validation
- **Performance**: Subsequent runs bypass framework overhead for accurate timing
- **Safety**: Any test failures cause immediate benchmark termination

Sources: [test-suite/quantlibbenchmark.cpp:145-162](), [test-suite/quantlibbenchmark.cpp:166-183]()

---

# Page: CI/CD Infrastructure

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-latest-runners.yml](.github/workflows/cmake-latest-runners.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coveralls.yml](.github/workflows/coveralls.yml)
- [.github/workflows/devenv-images.yml](.github/workflows/devenv-images.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/filelists.yml](.github/workflows/filelists.yml)
- [.github/workflows/headers.yml](.github/workflows/headers.yml)
- [.github/workflows/linux-full-tests.yml](.github/workflows/linux-full-tests.yml)
- [.github/workflows/linux-nondefault.yml](.github/workflows/linux-nondefault.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos-nondefault.yml](.github/workflows/macos-nondefault.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/msvc-all-configs.yml](.github/workflows/msvc-all-configs.yml)
- [.github/workflows/msvc-analysis.yml](.github/workflows/msvc-analysis.yml)
- [.github/workflows/msvc-nondefault.yml](.github/workflows/msvc-nondefault.yml)
- [.github/workflows/msvc.yml](.github/workflows/msvc.yml)
- [.github/workflows/sanitizer.yml](.github/workflows/sanitizer.yml)
- [.github/workflows/test-times.yml](.github/workflows/test-times.yml)
- [CMakePresets.json](CMakePresets.json)
- [dockerfiles/ci.Dockerfile](dockerfiles/ci.Dockerfile)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure that validates QuantLib across multiple platforms, compilers, and configurations. The system uses GitHub Actions workflows to automate compilation, testing, and analysis on every code change.

For information about the build systems themselves (Autotools, CMake, Visual Studio), see [Build Systems](#4.1). For details about the test suite structure and execution, see [Testing Framework](#5).

## Overview

The CI/CD system consists of 19 GitHub Actions workflow files in [.github/workflows/]() that validate code quality through compilation, testing, and static analysis. The workflows are organized into three tiers:

- **Standard workflows**: Run on every push and pull request for fast feedback
- **Extended workflows**: Run weekly via cron schedule to test comprehensive compiler/configuration matrices
- **Analysis workflows**: Run weekly to perform static analysis, sanitizer checks, and coverage reporting

All Linux workflows use Docker containers from `ghcr.io/lballabio/quantlib-devenv` with pre-installed compilers and Boost libraries.

**Sources**: [.github/workflows/linux.yml](), [.github/workflows/linux-full-tests.yml](), [.github/workflows/cmake.yml]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["git push to any branch"]
        PR["Pull Request"]
        SCHEDULE["Cron Schedule<br/>(weekly, Sunday 00:00 UTC)"]
        MANUAL["workflow_dispatch<br/>(manual trigger)"]
    end
    
    subgraph "Standard Workflows"
        LINUX_STD["linux.yml<br/>8 configurations"]
        MACOS_STD["macos.yml<br/>macos-14, macos-15"]
        CMAKE_STD["cmake.yml<br/>Linux/macOS/Windows"]
        MSVC_STD["msvc.yml<br/>v142/v143 toolsets"]
        HEADERS["headers.yml<br/>single header compile"]
        FILELISTS["filelists.yml<br/>file list validation"]
        TESTIMES["test-times.yml<br/>test speed categorization"]
        DOXYGEN_STD["doxygen.yml<br/>doc generation check"]
    end
    
    subgraph "Extended Workflows"
        LINUX_FULL["linux-full-tests.yml<br/>37 configurations"]
        LINUX_NONDEFAULT["linux-nondefault.yml<br/>non-default flags"]
        MACOS_NONDEFAULT["macos-nondefault.yml<br/>non-default flags"]
        MSVC_NONDEFAULT["msvc-nondefault.yml<br/>Win32 + x64 platforms"]
        MSVC_ALLCONFIGS["msvc-all-configs.yml<br/>Debug + static runtime"]
        CMAKE_LATEST["cmake-latest-runners.yml<br/>C++17/20/23 standards"]
    end
    
    subgraph "Analysis Workflows"
        COVERALLS["coveralls.yml<br/>code coverage"]
        SANITIZER["sanitizer.yml<br/>address/thread/UB"]
        CODEQL["codeql-analysis.yml<br/>static analysis"]
        MSVC_ANALYSIS["msvc-analysis.yml<br/>MSVC static analysis"]
    end
    
    PUSH --> LINUX_STD
    PUSH --> MACOS_STD
    PUSH --> CMAKE_STD
    PUSH --> MSVC_STD
    PUSH --> HEADERS
    PUSH --> FILELISTS
    PUSH --> TESTIMES
    PUSH --> DOXYGEN_STD
    
    PR --> LINUX_STD
    PR --> MACOS_STD
    PR --> CMAKE_STD
    PR --> MSVC_STD
    PR --> HEADERS
    PR --> FILELISTS
    PR --> TESTIMES
    PR --> DOXYGEN_STD
    PR --> COVERALLS
    
    SCHEDULE --> LINUX_FULL
    SCHEDULE --> LINUX_NONDEFAULT
    SCHEDULE --> MACOS_NONDEFAULT
    SCHEDULE --> MSVC_NONDEFAULT
    SCHEDULE --> MSVC_ALLCONFIGS
    SCHEDULE --> CMAKE_LATEST
    SCHEDULE --> SANITIZER
    SCHEDULE --> CODEQL
    SCHEDULE --> MSVC_ANALYSIS
    
    MANUAL --> LINUX_FULL
    MANUAL --> LINUX_NONDEFAULT
    MANUAL --> MACOS_NONDEFAULT
    MANUAL --> MSVC_NONDEFAULT
    MANUAL --> MSVC_ALLCONFIGS
    MANUAL --> CMAKE_LATEST
    MANUAL --> SANITIZER
    MANUAL --> CODEQL
    MANUAL --> MSVC_ANALYSIS
    MANUAL --> COVERALLS
```

**Sources**: [.github/workflows/linux.yml:2-7](), [.github/workflows/linux-full-tests.yml:2-6](), [.github/workflows/sanitizer.yml:2-6]()

## Trigger Mechanisms

The workflows use four distinct trigger types defined in their `on` clauses:

| Trigger Type | Syntax | Workflows | Purpose |
|--------------|--------|-----------|---------|
| Push | `push: branches: ['**']` | 8 standard workflows | Fast feedback on every commit |
| Pull Request | `pull_request` | 8 standard workflows + coveralls | PR validation |
| Weekly Schedule | `schedule: cron: '0 0 * * 0'` | 9 extended workflows | Comprehensive testing |
| Manual Dispatch | `workflow_dispatch` | All extended workflows | On-demand execution |

The standard workflows execute in ~15-30 minutes, while extended workflows can take 2-3 hours due to exhaustive matrix coverage.

**Sources**: [.github/workflows/linux.yml:2-7](), [.github/workflows/linux-full-tests.yml:2-6](), [.github/workflows/coveralls.yml:2-8]()

## Platform and Compiler Matrix

```mermaid
graph LR
    subgraph "Linux Ubuntu"
        DOCKER_IMAGES["Docker Images<br/>ghcr.io/lballabio/quantlib-devenv"]
        
        GCC8["gcc 8.3<br/>cosmic<br/>Boost 1.72"]
        GCC9["gcc 9.3<br/>focal<br/>Boost 1.78"]
        GCC11["gcc 11.4<br/>jammy<br/>Boost 1.82"]
        GCC13["gcc 13.3<br/>noble<br/>Boost 1.89"]
        GCC15["gcc 15.x<br/>questing"]
        
        CLANG7["Clang 7<br/>cosmic<br/>Boost 1.72"]
        CLANG10["Clang 10<br/>focal<br/>Boost 1.78"]
        CLANG14["Clang 14<br/>jammy<br/>Boost 1.82"]
        CLANG18["Clang 18<br/>noble<br/>Boost 1.89"]
        CLANG21["Clang 21<br/>resolute"]
        
        DOCKER_IMAGES --> GCC8
        DOCKER_IMAGES --> GCC9
        DOCKER_IMAGES --> GCC11
        DOCKER_IMAGES --> GCC13
        DOCKER_IMAGES --> GCC15
        DOCKER_IMAGES --> CLANG7
        DOCKER_IMAGES --> CLANG10
        DOCKER_IMAGES --> CLANG14
        DOCKER_IMAGES --> CLANG18
        DOCKER_IMAGES --> CLANG21
    end
    
    subgraph "macOS"
        MACOS14["macos-14<br/>Apple Silicon"]
        MACOS15["macos-15<br/>Apple Silicon"]
        
        APPLECLANG["Apple Clang<br/>from Xcode"]
        
        MACOS14 --> APPLECLANG
        MACOS15 --> APPLECLANG
    end
    
    subgraph "Windows"
        WIN2022["windows-2022<br/>GitHub Runner"]
        
        MSVC_V142["MSVC v142<br/>VS 2019<br/>Boost 1.77"]
        MSVC_V143["MSVC v143<br/>VS 2022<br/>Boost 1.90"]
        
        WIN2022 --> MSVC_V142
        WIN2022 --> MSVC_V143
    end
```

The full test matrix spans:
- **GCC**: versions 8, 9, 10, 11, 12, 13, 14, 15 (8 versions)
- **Clang**: versions 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 (15 versions)
- **MSVC**: v142 (VS 2019), v143 (VS 2022) (2 toolsets)
- **C++ Standards**: C++17, C++20, C++23, C++26 (4 standards)
- **Platforms**: x64 (all), Win32 (Windows only)

**Sources**: [.github/workflows/linux-full-tests.yml:13-127](), [.github/workflows/macos.yml:9-13](), [.github/workflows/msvc.yml:13-21]()

## Docker Infrastructure

Linux workflows use pre-built Docker images to ensure reproducible environments. The images are built via [.github/workflows/devenv-images.yml]() and hosted at GitHub Container Registry.

### Image Tags

Each Ubuntu release codename maps to a specific Docker tag:

| Tag | Ubuntu Version | GCC Version | Clang Version | Boost Version |
|-----|----------------|-------------|---------------|---------------|
| `cosmic` | 18.10 | 8.3 | 7 | 1.72 |
| `focal` | 20.04 LTS | 9.3 | 10 | 1.78 |
| `jammy` | 22.04 LTS | 11.4 | 14 | 1.82 |
| `noble` | 24.04 LTS | 13.3 | 18 | 1.89 |
| `questing` | 25.04 | 15.x | 20 | latest |
| `rolling` | Latest | Latest | Latest | latest |

**Sources**: [.github/workflows/linux.yml:151](), [.github/workflows/devenv-images.yml:9-42]()

### Dockerfile

The [dockerfiles/ci.Dockerfile]() builds images with:

```dockerfile
# Core build tools
build-essential wget libbz2-dev autoconf automake libtool ccache cmake clang git

# Boost compilation from source
./bootstrap.sh
./b2 --without-python --prefix=/usr -j 4 link=shared runtime-link=shared install
```

**Sources**: [dockerfiles/ci.Dockerfile:6-21]()

## Build System Integration

The CI workflows support all three QuantLib build systems:

### Autotools Workflow

Used by [.github/workflows/linux.yml]() and [.github/workflows/macos.yml]():

```bash
./autogen.sh
./configure --disable-static ${{ matrix.configureflags }} \
    CC="ccache ${{ matrix.cc }}" \
    CXX="ccache ${{ matrix.cxx }}" \
    CXXFLAGS="-O2 -g0 -Wall -Wno-unknown-pragmas -Werror ${{ matrix.cxxflags }}"
make -j 4
```

**Sources**: [.github/workflows/linux.yml:166-170]()

### CMake Workflow

Used by [.github/workflows/cmake.yml]():

```bash
cmake .. -GNinja \
    -DBOOST_ROOT=/usr \
    -DCMAKE_BUILD_TYPE=Release \
    -DQL_COMPILE_WARNING_AS_ERROR=ON \
    -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake --build . --verbose
```

**Sources**: [.github/workflows/cmake.yml:29-31]()

### Visual Studio Workflow

Used by [.github/workflows/msvc.yml]():

```cmd
msbuild ./QuantLib.sln /verbosity:normal \
    /property:Configuration=Release \
    /property:Platform=x64 \
    /property:PlatformToolset=${{ matrix.toolset }}
```

**Sources**: [.github/workflows/msvc.yml:45]()

## CMake Presets

The [CMakePresets.json]() file defines 30+ configuration presets for different platforms and build types:

```mermaid
graph TB
    subgraph "Base Presets (hidden)"
        WINDOWS_BASE["windows-base<br/>x64 architecture"]
        WINDOWS_MSVC["windows-msvc-base<br/>cl.exe compiler"]
        WINDOWS_CLANG["windows-clang-base<br/>clang-cl.exe"]
        LINUX_BASE["linux-base<br/>condition: hostSystemName==Linux"]
        LINUX_GCC["linux-gcc-base<br/>g++ compiler"]
        LINUX_CLANG["linux-clang-base<br/>clang++ compiler"]
        APPLE_BASE["apple-arm64-base<br/>arm64 architecture"]
        
        NINJA["ninja<br/>generator: Ninja"]
        MAKE["make<br/>generator: Unix Makefiles"]
        
        RELEASE["_release<br/>CMAKE_BUILD_TYPE=Release"]
        DEBUG["_debug<br/>CMAKE_BUILD_TYPE=Debug"]
        RELWITHDEBINFO["_relwithdebinfo<br/>CMAKE_BUILD_TYPE=RelWithDebInfo"]
    end
    
    subgraph "Concrete Presets"
        LINUX_GCC_DEBUG["linux-gcc-debug<br/>inherits: linux-gcc-base + make + _debug"]
        LINUX_GCC_RELEASE["linux-gcc-release"]
        LINUX_CLANG_NINJA_RELEASE["linux-clang-ninja-release<br/>inherits: ninja + linux-clang-release"]
        WINDOWS_MSVC_RELEASE["windows-msvc-release<br/>inherits: windows-msvc-base + ninja + _release"]
    end
    
    subgraph "CI-Specific Presets"
        LINUX_CI_NONSTANDARD["linux-ci-build-with-nonstandard-options<br/>QL_ENABLE_SESSIONS=ON<br/>QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN=ON<br/>QL_USE_INDEXED_COUPON=ON"]
        WINDOWS_CI_NONSTANDARD["windows-ci-build-with-nonstandard-options<br/>CMAKE_UNITY_BUILD=ON<br/>QL_HIGH_RESOLUTION_DATE=ON"]
        LINUX_CI_CLANG_TIDY["linux-ci-build-with-clang-tidy<br/>QL_USE_CLANG_TIDY=ON<br/>CMAKE_UNITY_BUILD=ON"]
    end
    
    LINUX_GCC --> LINUX_GCC_DEBUG
    LINUX_GCC --> LINUX_GCC_RELEASE
    LINUX_CLANG --> LINUX_CLANG_NINJA_RELEASE
    WINDOWS_MSVC --> WINDOWS_MSVC_RELEASE
    
    LINUX_GCC_RELEASE -.inherits.-> LINUX_CI_NONSTANDARD
    WINDOWS_MSVC_RELEASE -.inherits.-> WINDOWS_CI_NONSTANDARD
    LINUX_GCC -.inherits.-> LINUX_CI_CLANG_TIDY
```

The presets use inheritance to compose configurations:

**Sources**: [CMakePresets.json:1-360]()

### CI Presets

Two special presets are used in CI workflows:

#### linux-ci-build-with-nonstandard-options

Used by [.github/workflows/cmake.yml:59]():

```json
{
  "QL_ENABLE_SESSIONS": "ON",
  "QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN": "ON",
  "QL_HIGH_RESOLUTION_DATE": "ON",
  "QL_FASTER_LAZY_OBJECTS": "OFF",
  "QL_THROW_IN_CYCLES": "ON",
  "QL_NULL_AS_FUNCTIONS": "ON",
  "QL_USE_INDEXED_COUPON": "ON",
  "QL_USE_STD_SHARED_PTR": "ON",
  "QL_USE_STD_ANY": "OFF",
  "QL_USE_STD_OPTIONAL": "OFF"
}
```

**Sources**: [CMakePresets.json:289-308]()

#### windows-ci-build-with-nonstandard-options

Used by [.github/workflows/cmake.yml:183]():

```json
{
  "CMAKE_UNITY_BUILD": "ON",
  "CMAKE_CXX_COMPILER_LAUNCHER": "sccache"
}
```

**Sources**: [CMakePresets.json:311-329]()

## Configuration Testing Matrix

The standard workflows test 8 selected configurations, while extended workflows test all configurations comprehensively.

### Standard Matrix Configurations

Defined in [.github/workflows/linux.yml:13-150]():

| Configuration | Compiler | Tag | Purpose |
|--------------|----------|-----|---------|
| gcc 9.3 | gcc/g++ | focal | Older LTS baseline |
| gcc 11.4 | gcc/g++ | jammy | Current LTS |
| gcc 13.3 | gcc/g++ | noble | Latest stable + tests |
| gcc 15.x | gcc/g++ | questing | Bleeding edge + tests |
| Clang 10 | clang/clang++ | focal | Older Clang |
| Clang 14 | clang/clang++ | jammy | LTS Clang |
| Clang 18 | clang/clang++ | noble | Recent Clang + tests |
| Clang 21 | clang/clang++ | resolute | Latest Clang + tests |
| C++17 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++17` |
| C++20 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++20` |
| C++23 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++23` |
| C++26 mode | gcc/g++ | rolling | `CXXFLAGS=-std=c++26` |
| Unity build | gcc/g++ | rolling | `--enable-unity-build` |
| Intraday | gcc/g++ | rolling | `--enable-intraday` + tests |
| Throwing in cycles | gcc/g++ | rolling | `--enable-throwing-in-cycles` + tests |
| Indexed coupons | gcc/g++ | rolling | `--enable-indexed-coupons` + tests |
| Standard Library classes | gcc/g++ | rolling | `--enable-std-classes` + tests |
| Thread-safe observer | gcc/g++ | rolling | `--enable-thread-safe-observer-pattern` + tests |
| Sessions | gcc/g++ | rolling | `--enable-sessions` + tests |
| OpenMP | gcc/g++ | rolling | `--enable-openmp` + tests |
| Parallel test runner | gcc/g++ | rolling | `--enable-parallel-unit-test-runner` + tests |
| Null as functions | gcc/g++ | rolling | `--enable-null-as-functions` + tests |

Configurations marked with "+ tests" execute the full validation pipeline including `quantlib-test-suite` and example runs.

**Sources**: [.github/workflows/linux.yml:14-150]()

### Non-Default Configuration Testing

The [.github/workflows/linux-nondefault.yml]() workflow enables multiple non-default flags simultaneously:

```bash
./configure --disable-static \
    --enable-error-lines \
    --enable-error-functions \
    --enable-tracing \
    --enable-indexed-coupons \
    --enable-extra-safety-checks \
    --enable-sessions \
    --enable-thread-safe-observer-pattern \
    --enable-intraday \
    --disable-faster-lazy-objects \
    --enable-throwing-in-cycles \
    --enable-null-as-functions \
    ${{ matrix.configureflags }}
```

This configuration tests the interaction of multiple feature flags to catch conflicts.

**Sources**: [.github/workflows/linux-nondefault.yml:174]()

## Validation Pipeline

Each workflow executes a multi-stage validation pipeline:

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6<br/>Clone repository"]
    
    CACHE["hendrikmuhs/ccache-action@v1.2<br/>Restore build cache<br/>key: workflow-compiler-ref"]
    
    COMPILER["Compiler version check<br/>gcc --version or clang --version"]
    
    BUILD["Build Stage<br/>./autogen.sh<br/>./configure<br/>make -j 4"]
    
    CONFIG_CHECK["Display configuration<br/>cat ql/config.hpp"]
    
    TESTS["Run unit tests<br/>./test-suite/quantlib-test-suite --log_level=message"]
    
    EXAMPLES["Run examples<br/>make check-examples"]
    
    GLOBAL_HEADER["Check global header<br/>compile test1.cpp and test2.cpp<br/>with #include <ql/quantlib.hpp>"]
    
    INSTALL["make install<br/>Test installed library"]
    
    CHECKOUT --> CACHE
    CACHE --> COMPILER
    COMPILER --> BUILD
    BUILD --> CONFIG_CHECK
    CONFIG_CHECK --> TESTS
    TESTS --> EXAMPLES
    EXAMPLES --> INSTALL
    INSTALL --> GLOBAL_HEADER
```

**Sources**: [.github/workflows/linux.yml:152-185]()

### Conditional Test Execution

Not all matrix configurations run tests. The `tests: true` flag in the matrix controls execution:

```yaml
- name: Run tests
  if: ${{ matrix.tests }}
  run: |
    ./test-suite/quantlib-test-suite --log_level=message
```

This allows fast-feedback configurations (compile-only) and thorough configurations (compile + test).

**Sources**: [.github/workflows/linux.yml:171-174]()

### Global Header Validation

All workflows that run tests also validate the global header [ql/quantlib.hpp]():

```bash
echo "#include <ql/quantlib.hpp>" > test1.cpp && echo "int main() { return 0; }" >> test1.cpp
echo "#include <ql/quantlib.hpp>" > test2.cpp
make install
${{ matrix.cxx }} -O2 -g0 -Wall -Wno-unknown-pragmas -Werror \
    `quantlib-config --cflags` test1.cpp test2.cpp `quantlib-config --libs`
```

This ensures:
1. The global header compiles without errors
2. The installed library links correctly
3. `quantlib-config` returns correct flags

**Sources**: [.github/workflows/linux.yml:179-185]()

## Caching Strategy

Build caching significantly reduces CI execution time using ccache (Linux/macOS) or sccache (Windows).

### Cache Key Hierarchy

```mermaid
graph TB
    PRIMARY["Primary Key<br/>workflow-compiler-${{github.ref}}"]
    
    FALLBACK1["Fallback 1<br/>workflow-compiler-refs/heads/master"]
    
    FALLBACK2["Fallback 2<br/>workflow-compiler-"]
    
    PRIMARY --> FALLBACK1
    FALLBACK1 --> FALLBACK2
```

The cache restoration follows this priority:
1. Exact match on current branch
2. Cache from master branch
3. Any cache for this workflow/compiler

**Sources**: [.github/workflows/linux.yml:154-161]()

### Cache Configuration

```yaml
- name: Cache
  uses: hendrikmuhs/ccache-action@v1.2
  with:
    key: linux-ci-build-${{ matrix.shortname }}-${{ github.ref }}
    restore-keys: |
      linux-ci-build-${{ matrix.shortname }}-${{ github.ref }}
      linux-ci-build-${{ matrix.shortname }}-refs/heads/master
      linux-ci-build-${{ matrix.shortname }}-
```

**Sources**: [.github/workflows/linux.yml:154-161]()

### Compiler Launcher Setup

The cache is used by wrapping the compiler:

```bash
# Autotools
./configure CC="ccache gcc" CXX="ccache g++"

# CMake
cmake -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
```

**Sources**: [.github/workflows/linux.yml:168](), [.github/workflows/cmake.yml:29]()

## Static Analysis and Quality Gates

### Coverage Analysis

The [.github/workflows/coveralls.yml]() workflow measures code coverage:

```bash
# Compile with coverage instrumentation
./configure --disable-shared CXXFLAGS='-O1 -fprofile-arcs -ftest-coverage' LDFLAGS='-lgcov'

# Capture baseline
lcov --no-external --capture --initial --directory . --output-file ./tmp/lcov_base.info

# Run tests
./test-suite/quantlib-test-suite --log_level=message

# Capture runtime coverage
lcov --no-external --capture --directory . --output-file ./tmp/lcov_run.info

# Combine and filter
lcov --add-tracefile ./tmp/lcov_base.info --add-tracefile ./tmp/lcov_run.info --output-file ./tmp/lcov_total.info
lcov --remove ./tmp/lcov_total.info "$PWD/Examples/*" "$PWD/test-suite/*" --output-file ./coverage/lcov.info
```

Reports are uploaded to Coveralls via `coverallsapp/github-action@v2`.

**Sources**: [.github/workflows/coveralls.yml:18-42]()

### Sanitizer Checks

The [.github/workflows/sanitizer.yml]() workflow runs address, thread, and undefined behavior sanitizers:

#### Address and Undefined Behavior Sanitizer

```bash
./configure --disable-static \
    CXXFLAGS="-O2 -g0 -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer"
    
LSAN_OPTIONS=suppressions=.lsan.txt ./test-suite/quantlib-test-suite
```

**Sources**: [.github/workflows/sanitizer.yml:18]()

#### Thread Sanitizer

```bash
./configure --disable-static \
    --enable-sessions \
    --enable-thread-safe-observer-pattern \
    CXXFLAGS="-O2 -g0 -fsanitize=thread -fno-sanitize-recover=all"
```

**Sources**: [.github/workflows/sanitizer.yml:37]()

### CodeQL Analysis

The [.github/workflows/codeql-analysis.yml]() performs static security analysis:

```yaml
- name: Initialize CodeQL
  uses: github/codeql-action/init@v4
  with:
    languages: cpp

- name: Autobuild
  uses: github/codeql-action/autobuild@v4

- name: Perform CodeQL Analysis
  uses: github/codeql-action/analyze@v4
```

**Sources**: [.github/workflows/codeql-analysis.yml:23-52]()

### MSVC Static Analysis

The [.github/workflows/msvc-analysis.yml]() runs Microsoft's C++ Code Analysis:

```yaml
- name: Run MSVC Code Analysis
  uses: microsoft/msvc-code-analysis-action@v0.1.1
  env:
    CAExcludePath: C:\local\boost
  with:
    cmakeBuildDirectory: ${{ env.build }}
    buildConfiguration: Release
    ruleset: '${{ github.workspace }}/.msvc-analysis.ruleset'
```

Results are uploaded to GitHub Security tab as SARIF files.

**Sources**: [.github/workflows/msvc-analysis.yml:33-53]()

## Specialized Validation Workflows

### Single Header Compilation

The [.github/workflows/headers.yml]() workflow verifies every header can be compiled independently:

```bash
./tools/check_all_headers.sh
```

This catches missing includes and forward declarations.

**Sources**: [.github/workflows/headers.yml:25-29]()

### File List Consistency

The [.github/workflows/filelists.yml]() validates that CMakeLists.txt and Visual Studio projects contain the same source files as the Autotools build:

```bash
./tools/check_filelists.sh
```

**Sources**: [.github/workflows/filelists.yml:22-23]()

### Test Time Classification

The [.github/workflows/test-times.yml]() measures individual test execution times to categorize them as `--faster` or `--fast`:

```bash
./test-suite/quantlib-test-suite --logger=JUNIT,warning,faster.xml:HRF,message -- --faster
./test-suite/quantlib-test-suite --logger=JUNIT,warning,fast.xml:HRF,message -- --fast
./test-suite/quantlib-test-suite --logger=JUNIT,warning,all.xml:HRF,message

python ./tools/check_test_times.py
```

This ensures test speed categories remain accurate as tests evolve.

**Sources**: [.github/workflows/test-times.yml:30-46]()

### Documentation Generation

The [.github/workflows/doxygen.yml]() workflow verifies Doxygen can generate documentation without errors:

```bash
./configure --with-boost-include=$(brew --prefix)/include
make docs
```

It also validates that all headers have Doxygen comments:

```bash
./tools/check_all_header_docs.sh
```

**Sources**: [.github/workflows/doxygen.yml:17-32]()

## Windows-Specific Workflows

Windows workflows use MSBuild directly on Visual Studio solution files.

### Visual Studio Configuration

The [.github/workflows/msvc.yml]() workflow tests two toolsets:

| Toolset | Visual Studio Version | Boost Version |
|---------|----------------------|---------------|
| v142 | VS 2019 | 1.77 |
| v143 | VS 2022 | 1.90 |

Each toolset is tested in both unity build and single-file modes.

**Sources**: [.github/workflows/msvc.yml:13-21]()

### Local Properties Setup

Build configuration is controlled by copying preset property files:

```cmd
COPY .ci\VS${{ matrix.vsversion }}.props .\Build.props
COPY .ci\Unity.props .\Directory.Build.props  # if unity build
```

**Sources**: [.github/workflows/msvc.yml:36-42]()

### Platform Matrix

The [.github/workflows/msvc-nondefault.yml]() and [.github/workflows/msvc-all-configs.yml]() test multiple platforms:

- **x64**: 64-bit builds (standard)
- **Win32**: 32-bit builds (extended only)

And multiple runtime configurations:

- **Release**: Optimized build
- **Debug**: Debug symbols
- **Release (static runtime)**: `/MT` flag
- **Debug (static runtime)**: `/MTd` flag

**Sources**: [.github/workflows/msvc-all-configs.yml:13-14]()

## Summary

The QuantLib CI/CD infrastructure provides comprehensive validation through:

- **23 compiler versions** across 3 platforms
- **4 C++ standards** (C++17 through C++26)
- **30+ configuration combinations** via feature flags
- **Multiple build systems** (Autotools, CMake, MSBuild)
- **5 static analysis tools** (CodeQL, MSVC Analysis, sanitizers, coverage, header checks)
- **Parallel execution** via GitHub Actions matrix strategy
- **Intelligent caching** to minimize build times

This multi-layered approach ensures code quality and portability while maintaining fast feedback cycles for developers.

---

# Page: Workflow Overview

# Workflow Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-latest-runners.yml](.github/workflows/cmake-latest-runners.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coveralls.yml](.github/workflows/coveralls.yml)
- [.github/workflows/devenv-images.yml](.github/workflows/devenv-images.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/filelists.yml](.github/workflows/filelists.yml)
- [.github/workflows/headers.yml](.github/workflows/headers.yml)
- [.github/workflows/linux-full-tests.yml](.github/workflows/linux-full-tests.yml)
- [.github/workflows/linux-nondefault.yml](.github/workflows/linux-nondefault.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos-nondefault.yml](.github/workflows/macos-nondefault.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/msvc-all-configs.yml](.github/workflows/msvc-all-configs.yml)
- [.github/workflows/msvc-analysis.yml](.github/workflows/msvc-analysis.yml)
- [.github/workflows/msvc-nondefault.yml](.github/workflows/msvc-nondefault.yml)
- [.github/workflows/msvc.yml](.github/workflows/msvc.yml)
- [.github/workflows/sanitizer.yml](.github/workflows/sanitizer.yml)
- [.github/workflows/test-times.yml](.github/workflows/test-times.yml)
- [CMakePresets.json](CMakePresets.json)
- [dockerfiles/ci.Dockerfile](dockerfiles/ci.Dockerfile)

</details>



## Purpose and Scope

This page documents the structure and organization of QuantLib's GitHub Actions-based CI/CD workflows. It covers trigger events (push, pull request, scheduled execution, manual dispatch), the distinction between standard and extended workflows, workflow categorization by purpose, and the common validation gates applied across builds.

For details on specific platform and compiler configurations tested by these workflows, see [Platform and Compiler Matrix](#6.2). For information about validation tools and analysis techniques employed, see [Validation and Analysis](#6.3).

---

## Trigger Events

QuantLib's CI workflows are activated through four trigger mechanisms defined in GitHub Actions workflow files:

| Trigger Type | Syntax | Purpose | Typical Workflows |
|--------------|--------|---------|-------------------|
| **Push** | `on: push: branches: ['**']` | Validates every commit to any branch | Standard build workflows |
| **Pull Request** | `on: pull_request` | Pre-merge validation for PRs | Standard build workflows |
| **Scheduled** | `on: schedule: cron: '0 0 * * 0'` | Weekly comprehensive testing (Sundays at midnight UTC) | Extended testing, analysis workflows |
| **Manual Dispatch** | `on: workflow_dispatch` | On-demand execution | All workflows (as backup trigger) |

### Trigger Event Diagram

```mermaid
graph TB
    subgraph "Trigger Sources"
        PUSH["Push Event<br/>Any branch"]
        PR["Pull Request Event"]
        SCHEDULE["Scheduled Event<br/>Sundays 00:00 UTC"]
        MANUAL["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Standard Workflows"
        LINUX_STD["linux.yml<br/>Fast validation"]
        CMAKE_STD["cmake.yml<br/>CMake builds"]
        MACOS_STD["macos.yml<br/>macOS builds"]
        MSVC_STD["msvc.yml<br/>Windows builds"]
        HEADERS["headers.yml<br/>Header compilation"]
        FILELISTS["filelists.yml<br/>File list checks"]
        DOXYGEN["doxygen.yml<br/>Documentation"]
        TESTTIMES["test-times.yml<br/>Test timing"]
    end
    
    subgraph "Extended Workflows"
        LINUX_FULL["linux-full-tests.yml<br/>All compilers"]
        LINUX_NONDEFAULT["linux-nondefault.yml<br/>Non-default configs"]
        SANITIZER["sanitizer.yml<br/>Address/Thread sanitizers"]
        MSVC_ANALYSIS["msvc-analysis.yml<br/>Static analysis"]
        CODEQL["codeql-analysis.yml<br/>CodeQL scan"]
        MACOS_NONDEFAULT["macos-nondefault.yml<br/>Non-default configs"]
    end
    
    PUSH --> LINUX_STD
    PUSH --> CMAKE_STD
    PUSH --> MACOS_STD
    PUSH --> MSVC_STD
    PUSH --> HEADERS
    PUSH --> FILELISTS
    PUSH --> DOXYGEN
    PUSH --> TESTTIMES
    
    PR --> LINUX_STD
    PR --> CMAKE_STD
    PR --> MACOS_STD
    PR --> MSVC_STD
    PR --> HEADERS
    PR --> FILELISTS
    PR --> DOXYGEN
    PR --> TESTTIMES
    
    SCHEDULE --> LINUX_FULL
    SCHEDULE --> LINUX_NONDEFAULT
    SCHEDULE --> SANITIZER
    SCHEDULE --> MSVC_ANALYSIS
    SCHEDULE --> CODEQL
    SCHEDULE --> MACOS_NONDEFAULT
    
    MANUAL --> LINUX_STD
    MANUAL --> LINUX_FULL
    MANUAL --> SANITIZER
```

**Sources:** [.github/workflows/linux.yml:2-7](), [.github/workflows/linux-full-tests.yml:2-6](), [.github/workflows/sanitizer.yml:2-6](), [.github/workflows/codeql-analysis.yml:8-11]()

---

## Standard vs Extended Workflows

The CI infrastructure distinguishes between **standard workflows** (fast, run on every push/PR) and **extended workflows** (comprehensive, run weekly or on-demand).

### Standard Workflows

Standard workflows prioritize fast feedback for developers. They run a **subset** of configurations with the `tests: true` flag set for selected matrix entries.

**Configuration Selection Pattern** in [.github/workflows/linux.yml:13-151]():
```yaml
matrix:
  include:
    - name: "gcc 13.3 (Boost 1.89)"
      tests: true    # Selected for fast validation
    - name: "gcc 15.x"
      tests: true
    - name: "Clang 18 (Boost 1.89)"
      tests: true
    - name: "gcc 9.3 (Boost 1.78)"
      # No tests: true - compile-only validation
```

**Standard Workflow Validation Gates:**
1. Compilation verification for all matrix entries
2. Full test suite execution (`quantlib-test-suite --log_level=message`) for selected entries
3. Example program execution (`make check-examples`) for selected entries
4. Global header compilation check for selected entries

### Extended Workflows

Extended workflows run exhaustively on all configurations without the `tests: true` filter:

**Configuration Exhaustiveness** in [.github/workflows/linux-full-tests.yml:11-211]():
- All 8 GCC versions (8 through 15)
- All 15 Clang versions (7 through 21)
- All C++ standard modes (C++17, C++20, C++23, C++26)
- All feature flags (unity build, intraday, sessions, OpenMP, etc.)

**Extended Workflow Categories:**

| Workflow File | Purpose | Matrix Size |
|---------------|---------|-------------|
| `linux-full-tests.yml` | All compiler versions, all tests | ~30 configurations |
| `linux-nondefault.yml` | Non-default feature flag combinations | ~30 configurations |
| `macos-nondefault.yml` | macOS with non-default settings | 4 configurations |
| `msvc-all-configs.yml` | All MSVC configurations (Debug/Release, x64/Win32) | 32 configurations |
| `sanitizer.yml` | Address, undefined behavior, thread sanitizers | 2 configurations |

**Sources:** [.github/workflows/linux.yml:1-186](), [.github/workflows/linux-full-tests.yml:1-236](), [.github/workflows/linux-nondefault.yml:1-189](), [.github/workflows/msvc-all-configs.yml:1-59](), [.github/workflows/sanitizer.yml:1-45]()

---

## Workflow Categories and Architecture

### Build Workflow Matrix Structure

```mermaid
graph TB
    subgraph "Build System Workflows"
        AUTOTOOLS["Autotools Workflows<br/>linux.yml, macos.yml<br/>./autogen.sh, ./configure"]
        CMAKE_WF["CMake Workflows<br/>cmake.yml<br/>cmake presets"]
        MSBUILD["MSBuild Workflows<br/>msvc.yml<br/>QuantLib.sln"]
    end
    
    subgraph "Platform Matrix"
        LINUX_DOCKER["Linux + Docker<br/>ghcr.io/lballabio/quantlib-devenv"]
        MACOS_BREW["macOS + Homebrew<br/>brew install boost"]
        WINDOWS_BOOST["Windows + Boost binaries<br/>boost_1_*_0.zip"]
    end
    
    subgraph "Compiler Matrix"
        GCC["GCC 8-15<br/>8 versions"]
        CLANG["Clang 7-21<br/>15 versions"]
        MSVC["MSVC v142, v143<br/>VS 2019, 2022"]
    end
    
    subgraph "Common Pipeline Stages"
        CHECKOUT["actions/checkout@v6"]
        SETUP["Setup dependencies<br/>Boost, ccache"]
        CACHE["Cache ccache<br/>hendrikmuhs/ccache-action"]
        COMPILE["Compile QuantLib<br/>-j 4, -O2"]
        TEST["quantlib-test-suite<br/>--log_level=message"]
        EXAMPLES["make check-examples<br/>Examples/*.exe"]
        VERIFY["Global header check<br/>test1.cpp, test2.cpp"]
    end
    
    AUTOTOOLS --> LINUX_DOCKER
    AUTOTOOLS --> MACOS_BREW
    CMAKE_WF --> LINUX_DOCKER
    CMAKE_WF --> WINDOWS_BOOST
    CMAKE_WF --> MACOS_BREW
    MSBUILD --> WINDOWS_BOOST
    
    LINUX_DOCKER --> GCC
    LINUX_DOCKER --> CLANG
    MACOS_BREW --> CLANG
    WINDOWS_BOOST --> MSVC
    
    GCC --> CHECKOUT
    CLANG --> CHECKOUT
    MSVC --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> CACHE
    CACHE --> COMPILE
    COMPILE --> TEST
    TEST --> EXAMPLES
    EXAMPLES --> VERIFY
```

**Sources:** [.github/workflows/linux.yml:151-186](), [.github/workflows/cmake.yml:8-219](), [.github/workflows/msvc.yml:8-56](), [.github/workflows/macos.yml:8-43]()

### Workflow Categories Table

| Category | Workflows | Trigger | Purpose |
|----------|-----------|---------|---------|
| **Standard Builds** | `linux.yml`, `cmake.yml`, `macos.yml`, `msvc.yml` | Push, PR | Fast validation with representative configurations |
| **Full Test Matrix** | `linux-full-tests.yml`, `msvc-all-configs.yml` | Schedule | Exhaustive compiler and configuration testing |
| **Non-Default Configs** | `linux-nondefault.yml`, `macos-nondefault.yml`, `msvc-nondefault.yml` | Schedule | Test non-standard feature flag combinations |
| **Static Analysis** | `msvc-analysis.yml`, `codeql-analysis.yml` | Schedule | MSVC Code Analysis, GitHub CodeQL |
| **Dynamic Analysis** | `sanitizer.yml` | Schedule | AddressSanitizer, UndefinedBehaviorSanitizer, ThreadSanitizer |
| **Coverage** | `coveralls.yml` | Push to master, PR | Code coverage reporting via lcov |
| **Documentation** | `doxygen.yml` | Push, PR | Verify Doxygen documentation generation |
| **Validation** | `headers.yml`, `filelists.yml`, `test-times.yml` | Push, PR | Header compilation, file list consistency, test timing |
| **Latest Runners** | `cmake-latest-runners.yml` | Schedule (Monday) | Test against GitHub's latest runner images |
| **Infrastructure** | `devenv-images.yml` | Manual | Build and publish Docker development environment images |

**Sources:** [.github/workflows/linux.yml:1](), [.github/workflows/codeql-analysis.yml:1-6](), [.github/workflows/sanitizer.yml:1-6](), [.github/workflows/coveralls.yml:1-8](), [.github/workflows/doxygen.yml:1-7]()

---

## Validation Pipeline Stages

All build workflows follow a common validation pipeline with platform-specific variations. The standard pipeline is defined across multiple workflow files.

### Common Pipeline Pattern

```mermaid
graph LR
    A["1. Checkout<br/>actions/checkout@v6"] --> B["2. Setup<br/>Install Boost, ccache"]
    B --> C["3. Cache<br/>ccache-action"]
    C --> D["4. Compiler Version<br/>gcc --version"]
    D --> E["5. Configure<br/>./configure or cmake"]
    E --> F["6. Display Config<br/>cat ql/config.hpp"]
    F --> G["7. Build<br/>make -j 4"]
    G --> H{"tests: true?"}
    H -->|Yes| I["8. Run Tests<br/>quantlib-test-suite"]
    H -->|No| END["End"]
    I --> J["9. Run Examples<br/>make check-examples"]
    J --> K["10. Verify Headers<br/>Global header check"]
    K --> END
```

**Sources:** [.github/workflows/linux.yml:152-186](), [.github/workflows/cmake.yml:10-37]()

### Stage Details

#### 1. Checkout Stage
**Action:** `actions/checkout@v6`

All workflows start with repository checkout using GitHub's official action.

**Example** from [.github/workflows/linux.yml:153]():
```yaml
- uses: actions/checkout@v6
```

#### 2. Setup Stage
**Purpose:** Install build dependencies

Platform-specific setup varies:

**Linux** ([.github/workflows/linux.yml:151]()):
```yaml
container: ghcr.io/lballabio/quantlib-devenv:${{ matrix.tag }}
```
Uses Docker containers with pre-installed dependencies (see [Docker Infrastructure](#docker-infrastructure))

**macOS** ([.github/workflows/macos.yml:16-20]()):
```yaml
- name: Setup
  run: |
    brew install automake autoconf libtool boost ccache
```

**Windows** ([.github/workflows/cmake.yml:80-89]()):
```yaml
- name: Setup
  run: |
    $Url = "https://archives.boost.io/release/1.90.0/source/boost_1_90_0.zip"
    (New-Object System.Net.WebClient).DownloadFile($Url, "$RUNNER_TEMP\boost.zip")
    Expand-Archive -Path "$RUNNER_TEMP\boost.zip" -DestinationPath C:\local
```

#### 3. Cache Stage
**Action:** `hendrikmuhs/ccache-action@v1.2`

Caches compiled object files to speed up subsequent builds using `ccache` (Linux/macOS) or `sccache` (Windows).

**Example** from [.github/workflows/linux.yml:154-162]():
```yaml
- name: Cache
  uses: hendrikmuhs/ccache-action@v1.2
  with:
    key: linux-ci-build-${{ matrix.shortname }}-${{ github.ref }}
    restore-keys: |
      linux-ci-build-${{ matrix.shortname }}-${{ github.ref }}
      linux-ci-build-${{ matrix.shortname }}-refs/heads/master
      linux-ci-build-${{ matrix.shortname }}-
```

**Cache Key Hierarchy:**
1. Branch-specific cache (`linux-ci-build-gcc13-refs/heads/feature`)
2. Master branch cache (`linux-ci-build-gcc13-refs/heads/master`)
3. Any cache for this configuration (`linux-ci-build-gcc13-`)

#### 4. Compiler Version Stage

Displays compiler version for diagnostic purposes in CI logs.

**Example** from [.github/workflows/linux.yml:162-164]():
```yaml
- name: Compiler version
  run: |
    ${{ matrix.cc }} --version
```

#### 5. Configure Stage

**Autotools** ([.github/workflows/linux.yml:166-168]()):
```yaml
- name: Build
  run: |
    ./autogen.sh
    ./configure --disable-static ${{ matrix.configureflags }} CC="ccache ${{ matrix.cc }}" CXX="ccache ${{ matrix.cxx }}" CXXFLAGS="-O2 -g0 -Wall -Wno-unknown-pragmas -Werror ${{ matrix.cxxflags }}"
```

**CMake** ([.github/workflows/cmake.yml:26-29]()):
```yaml
- name: Compile
  run: |
    mkdir build
    cd build
    cmake .. -GNinja -DBOOST_ROOT=/usr -DCMAKE_BUILD_TYPE=Release -DQL_COMPILE_WARNING_AS_ERROR=ON -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -L
```

**CMake Presets** ([.github/workflows/cmake.yml:59]()):
```yaml
run: |
  cmake --preset linux-ci-build-with-nonstandard-options -L
```

Available presets defined in [CMakePresets.json:1-359]() include:
- `linux-ci-build-with-nonstandard-options` (line 289)
- `windows-ci-build-with-nonstandard-options` (line 311)
- `linux-ci-build-with-clang-tidy` (line 275)

#### 6. Display Configuration Stage

**Purpose:** Verify generated configuration for debugging

**Example** from [.github/workflows/linux.yml:169]():
```yaml
cat ql/config.hpp
```

This displays the generated `ql/config.hpp` file containing all enabled feature flags (see [Configuration Options](#4.2) for details).

#### 7. Build Stage

**Autotools** ([.github/workflows/linux.yml:170]()):
```yaml
make -j 4
```

**CMake** ([.github/workflows/cmake.yml:31]()):
```yaml
cmake --build . --verbose
```

**MSBuild** ([.github/workflows/msvc.yml:45]()):
```yaml
msbuild ./QuantLib.sln /verbosity:normal /property:Configuration=Release /property:Platform=x64 /property:PlatformToolset=${{ matrix.toolset }}
```

#### 8. Test Execution Stage

**Condition:** Only runs when `matrix.tests: true`

**Test Suite Invocation** from [.github/workflows/linux.yml:171-174]():
```yaml
- name: Run tests
  if: ${{ matrix.tests }}
  run: |
    ./test-suite/quantlib-test-suite --log_level=message
```

**Test Logging Level:**
- `--log_level=message` outputs test progress without detailed Boost.Test debug info
- Alternative levels: `all`, `test_suite`, `error`, `warning`

#### 9. Example Execution Stage

**Condition:** Only runs when `matrix.tests: true`

**Autotools** ([.github/workflows/linux.yml:175-178]()):
```yaml
- name: Run examples
  if: ${{ matrix.tests }}
  run: |
    make check-examples
```

**Windows** ([.github/workflows/msvc.yml:49-56]()):
```yaml
- name: Run examples
  run: |
    foreach ($file in Get-ChildItem -Path .\Examples\*.exe -Recurse)
    {
      & $file.FullName
      if (!$?) { Exit $LASTEXITCODE }
    }
```

#### 10. Global Header Verification Stage

**Condition:** Only runs when `matrix.tests: true`

Verifies that the aggregate header `ql/quantlib.hpp` compiles correctly and that the installed library configuration works.

**Implementation** from [.github/workflows/linux.yml:179-185]():
```yaml
- name: Check global header
  if: ${{ matrix.tests }}
  run: |
    echo "#include <ql/quantlib.hpp>" > test1.cpp && echo "int main() { return 0; }" >> test1.cpp
    echo "#include <ql/quantlib.hpp>" > test2.cpp
    make install
    ${{ matrix.cxx }} -O2 -g0 -Wall -Wno-unknown-pragmas -Werror ${{ matrix.cxxflags }} `quantlib-config --cflags` test1.cpp test2.cpp `quantlib-config --libs`
```

This stage:
1. Creates two test files including `ql/quantlib.hpp`
2. Installs QuantLib to system paths
3. Compiles using the installed library via `quantlib-config`

**Sources:** [.github/workflows/linux.yml:152-186](), [.github/workflows/cmake.yml:25-37](), [.github/workflows/msvc.yml:22-56]()

---

## Docker Infrastructure

Linux workflows leverage Docker containers to provide consistent build environments across different Ubuntu versions and Boost versions.

### Docker Container Selection

**Container Specification** in [.github/workflows/linux.yml:151]():
```yaml
container: ghcr.io/lballabio/quantlib-devenv:${{ matrix.tag }}
```

**Available Tags** (matrix entries from [.github/workflows/linux.yml:14-150]()):
- `cosmic` - Ubuntu 18.10, GCC 8.3, Clang 7, Boost 1.72
- `focal` - Ubuntu 20.04, GCC 9.3, Clang 10, Boost 1.78
- `jammy` - Ubuntu 22.04, GCC 11.4, Clang 14, Boost 1.82
- `noble` - Ubuntu 24.04, GCC 13.3, Clang 18, Boost 1.89
- `rolling` - Latest Ubuntu, used for feature flag testing
- `questing` - Ubuntu 25.04 (future), GCC 15.x, Clang 21
- `resolute` - Ubuntu 25.10 (future), Clang 21

### Docker Image Build Process

Docker images are built using [.github/workflows/devenv-images.yml:1-43]() and the Dockerfile at [dockerfiles/ci.Dockerfile:1-24]().

**Image Build Workflow Trigger** ([.github/workflows/devenv-images.yml:2-7]()):
```yaml
on:
  workflow_dispatch:
    inputs:
      boostVersion:
        description: 'Boost version'
        required: true
```

**Dockerfile Structure** ([dockerfiles/ci.Dockerfile:1-24]()):

1. **Base Image Selection** (line 1-2):
   ```dockerfile
   ARG tag=latest
   FROM ubuntu:${tag}
   ```

2. **Build Tools Installation** (line 6-9):
   ```dockerfile
   RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y build-essential wget libbz2-dev autoconf automake libtool ccache cmake clang git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
   ```

3. **Boost Compilation** (line 11-21):
   ```dockerfile
   ARG boost_version
   ARG boost_dir
   
   RUN wget https://archives.boost.io/release/${boost_version}/source/${boost_dir}.tar.gz \
       && tar xfz ${boost_dir}.tar.gz \
       && rm ${boost_dir}.tar.gz \
       && cd ${boost_dir} \
       && ./bootstrap.sh \
       && ./b2 --without-python --prefix=/usr -j 4 link=shared runtime-link=shared install \
       && cd .. && rm -rf ${boost_dir} && ldconfig
   ```

**Image Tagging Strategy** ([.github/workflows/devenv-images.yml:18-29]()):
```bash
docker tag ghcr.io/lballabio/quantlib-devenv:${{ matrix.tag }} ghcr.io/lballabio/quantlib-devenv:${{ matrix.tag }}-${{ github.event.inputs.boostVersion }}
if test "${{ matrix.tag }}" = "$ROLLING" ; then
    docker tag ghcr.io/lballabio/quantlib-devenv:${{ matrix.tag }} ghcr.io/lballabio/quantlib-devenv:rolling
fi
```

Tags:
- `ghcr.io/lballabio/quantlib-devenv:noble` - Latest build for Ubuntu 24.04
- `ghcr.io/lballabio/quantlib-devenv:noble-1.89.0` - Specific Boost version
- `ghcr.io/lballabio/quantlib-devenv:rolling` - Alias for current development tag

**Sources:** [dockerfiles/ci.Dockerfile:1-24](), [.github/workflows/devenv-images.yml:1-43](), [.github/workflows/linux.yml:151]()

---

## Non-Standard Configuration Testing

Extended workflows test combinations of non-default feature flags to ensure library functionality under diverse configurations.

### Linux Non-Default Configuration

**Configuration Flags** in [.github/workflows/linux-nondefault.yml:174]():
```bash
./configure --disable-static \
  --enable-error-lines \
  --enable-error-functions \
  --enable-tracing \
  --enable-indexed-coupons \
  --enable-extra-safety-checks \
  --enable-sessions \
  --enable-thread-safe-observer-pattern \
  --enable-intraday \
  --disable-faster-lazy-objects \
  --enable-throwing-in-cycles \
  --enable-null-as-functions \
  ${{ matrix.configureflags }} \
  CC="${{ matrix.cc }}" CXX="${{ matrix.cxx }}" \
  CPPFLAGS="-Wall -Wno-unknown-pragmas -Wno-array-bounds -Werror" \
  CXXFLAGS="-O2 -g0 ${{ matrix.cxxflags }}"
```

This enables:
- Error location tracking (`--enable-error-lines`, `--enable-error-functions`)
- Execution tracing (`--enable-tracing`)
- Alternative coupon indexing (`--enable-indexed-coupons`)
- Additional runtime checks (`--enable-extra-safety-checks`)
- Multi-threading support (`--enable-sessions`, `--enable-thread-safe-observer-pattern`)
- High-resolution dates (`--enable-intraday`)
- Observable pattern cycle detection (`--enable-throwing-in-cycles`)
- Alternative null handling (`--enable-null-as-functions`)

**Additional Matrix Variations** ([.github/workflows/linux-nondefault.yml:154-164]()):
```yaml
- name: "Standard Library classes enabled"
  configureflags: --enable-std-pointers --disable-std-any --disable-std-optional
- name: "OpenMP enabled"
  configureflags: --enable-openmp
```

### CMake Non-Default Configuration Presets

**CMake Preset** defined in [CMakePresets.json:289-309]():
```json
{
  "name": "linux-ci-build-with-nonstandard-options",
  "inherits": ["linux-gcc-ninja-release"],
  "cacheVariables": {
    "QL_ENABLE_SESSIONS": "ON",
    "QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN": "ON",
    "QL_HIGH_RESOLUTION_DATE": "ON",
    "QL_FASTER_LAZY_OBJECTS": "OFF",
    "QL_THROW_IN_CYCLES": "ON",
    "QL_NULL_AS_FUNCTIONS": "ON",
    "QL_USE_INDEXED_COUPON": "ON",
    "QL_USE_STD_SHARED_PTR": "ON",
    "QL_USE_STD_ANY": "OFF",
    "QL_USE_STD_OPTIONAL": "OFF",
    "QL_COMPILE_WARNING_AS_ERROR": "ON"
  }
}
```

**Usage** in [.github/workflows/cmake.yml:59]():
```yaml
cmake --preset linux-ci-build-with-nonstandard-options -L
```

**Sources:** [.github/workflows/linux-nondefault.yml:1-189](), [CMakePresets.json:289-309](), [.github/workflows/cmake.yml:40-66]()

---

## Specialized Analysis Workflows

### Sanitizer Workflows

**Address and Undefined Behavior Sanitizer** ([.github/workflows/sanitizer.yml:7-25]()):
```yaml
sanitize-address-undefined:
  runs-on: ubuntu-latest
  container: ghcr.io/lballabio/quantlib-devenv:rolling
  steps:
  - uses: actions/checkout@v6
  - name: Build
    run: |
      ./autogen.sh
      ./configure --disable-static CC="gcc" CXX="g++" CXXFLAGS="-O2 -g0 -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -Wall -Wno-unknown-pragmas -Werror"
      make -j 4
  - name: Run tests
    run: |
      LSAN_OPTIONS=suppressions=.lsan.txt ./test-suite/quantlib-test-suite --log_level=message
```

**Thread Sanitizer** ([.github/workflows/sanitizer.yml:26-44]()):
```yaml
sanitize-thread:
  runs-on: ubuntu-latest
  container: ghcr.io/lballabio/quantlib-devenv:rolling
  steps:
  - name: Build
    run: |
      ./configure --disable-static --enable-sessions --enable-thread-safe-observer-pattern CC="gcc" CXX="g++" CXXFLAGS="-O2 -g0 -fsanitize=thread -fno-sanitize-recover=all -Wall -Wno-unknown-pragmas -Werror"
```

Note: Thread sanitizer requires enabling thread-safe configurations.

### Static Analysis Workflows

**Microsoft C++ Code Analysis** ([.github/workflows/msvc-analysis.yml:12-47]()):
```yaml
analyze:
  name: Analyze
  runs-on: windows-2022
  steps:
    - name: Configure CMake
      env:
        BOOST_ROOT: C:\local\boost
      run: cmake -B ${{ env.build }} -DQL_USE_STD_CLASSES=ON
    
    - name: Run MSVC Code Analysis
      uses: microsoft/msvc-code-analysis-action@v0.1.1
      env:
        CAExcludePath: C:\local\boost
      with:
        cmakeBuildDirectory: ${{ env.build }}
        buildConfiguration: Release
        ruleset: '${{ github.workspace }}/.msvc-analysis.ruleset'
    
    - name: Upload SARIF to GitHub
      uses: github/codeql-action/upload-sarif@v4
```

**CodeQL Analysis** ([.github/workflows/codeql-analysis.yml:13-52]()):
```yaml
analyze:
  name: CodeQL analysis
  runs-on: ubuntu-latest
  steps:
    - name: Initialize CodeQL
      uses: github/codeql-action/init@v4
      with:
        languages: cpp
    
    - name: Autobuild
      uses: github/codeql-action/autobuild@v4
    
    - name: Perform CodeQL Analysis
      uses: github/codeql-action/analyze@v4
```

### Coverage Reporting Workflow

**Coverage Collection** ([.github/workflows/coveralls.yml:9-42]()):
```yaml
coverage:
  runs-on: ubuntu-22.04
  steps:
    - name: Compile
      run: |
        ./configure --disable-shared CXXFLAGS='-O1 -fprofile-arcs -ftest-coverage' LDFLAGS='-lgcov'
    
    - name: Capture baseline
      run: |
        lcov --no-external --capture --initial --directory . --output-file ./tmp/lcov_base.info
    
    - name: Run tests
      run: |
        ./test-suite/quantlib-test-suite --log_level=message
    
    - name: Capture coverage
      run: |
        lcov --no-external --capture --directory . --output-file ./tmp/lcov_run.info
        lcov --add-tracefile ./tmp/lcov_base.info --add-tracefile ./tmp/lcov_run.info --output-file ./tmp/lcov_total.info
        lcov --remove ./tmp/lcov_total.info "$PWD/Examples/*" "$PWD/test-suite/*" --output-file ./coverage/lcov.info
    
    - name: Upload coverage to Coveralls
      uses: coverallsapp/github-action@v2
```

**Sources:** [.github/workflows/sanitizer.yml:1-45](), [.github/workflows/msvc-analysis.yml:1-54](), [.github/workflows/codeql-analysis.yml:1-53](), [.github/workflows/coveralls.yml:1-43]()

---

## Validation-Only Workflows

### Header Compilation Verification

Ensures every header file compiles independently without missing includes.

**Workflow** ([.github/workflows/headers.yml:8-30]()):
```yaml
headers:
  runs-on: ubuntu-latest
  steps:
    - name: Check
      env:
        CXX: ccache g++
      run: |
        ./tools/check_all_headers.sh
```

The script `./tools/check_all_headers.sh` iterates through all `.hpp` files and compiles each independently.

### File List Consistency

Verifies that CMake file lists and Visual Studio project files remain synchronized with the actual source tree.

**Workflow** ([.github/workflows/filelists.yml:8-24]()):
```yaml
filelists:
  runs-on: ubuntu-latest
  steps:
    - name: Configure
      run: |
        ./autogen.sh
        ./configure
    
    - name: Check
      run: |
        ./tools/check_filelists.sh
```

### Test Timing Analysis

Tracks individual test execution times to identify slow tests and ensure proper classification (faster/fast/all).

**Workflow** ([.github/workflows/test-times.yml:8-47]()):
```yaml
check-test-times:
  runs-on: ubuntu-latest
  steps:
    - name: Run faster tests
      run: |
        ./test-suite/quantlib-test-suite --logger=JUNIT,warning,faster.xml:HRF,message -- --faster
    
    - name: Run fast tests
      run: |
        ./test-suite/quantlib-test-suite --logger=JUNIT,warning,fast.xml:HRF,message -- --fast
    
    - name: Run all tests
      run: |
        ./test-suite/quantlib-test-suite --logger=JUNIT,warning,all.xml:HRF,message
    
    - name: Check test times
      run: |
        python ./tools/check_test_times.py
```

The script analyzes JUnit XML output to identify tests exceeding their speed category thresholds.

**Sources:** [.github/workflows/headers.yml:1-30](), [.github/workflows/filelists.yml:1-24](), [.github/workflows/test-times.yml:1-47]()

---

## Workflow Execution Summary

```mermaid
graph TB
    subgraph "Event Layer"
        PUSH_EVENT["Push to branch"]
        PR_EVENT["Pull request"]
        SCHEDULE_EVENT["Weekly schedule<br/>Sunday 00:00 UTC"]
        MANUAL_EVENT["Manual dispatch"]
    end
    
    subgraph "Fast Path (Standard Workflows)"
        FAST_BUILD["Build on selected configs<br/>GCC 13/15, Clang 18/21<br/>C++17/20/23/26"]
        FAST_TEST["Run tests on selected configs<br/>quantlib-test-suite"]
        FAST_VALIDATE["Validate headers/filelists<br/>check_all_headers.sh"]
        FAST_DOCS["Generate documentation<br/>Doxygen"]
    end
    
    subgraph "Comprehensive Path (Extended Workflows)"
        FULL_BUILD["Build all compiler versions<br/>GCC 8-15, Clang 7-21<br/>All feature flags"]
        FULL_TEST["Run tests on all configs<br/>quantlib-test-suite"]
        SANITIZERS["Run sanitizers<br/>Address, Thread, UB"]
        STATIC_ANALYSIS["Static analysis<br/>MSVC, CodeQL"]
        COVERAGE["Coverage analysis<br/>lcov + Coveralls"]
    end
    
    subgraph "Validation Gates"
        COMPILE_CHECK["Compilation success"]
        TEST_CHECK["Test suite pass"]
        EXAMPLE_CHECK["Examples execute"]
        HEADER_CHECK["Global header compiles"]
    end
    
    PUSH_EVENT --> FAST_BUILD
    PR_EVENT --> FAST_BUILD
    SCHEDULE_EVENT --> FULL_BUILD
    MANUAL_EVENT --> FULL_BUILD
    
    FAST_BUILD --> FAST_TEST
    FAST_TEST --> FAST_VALIDATE
    FAST_VALIDATE --> FAST_DOCS
    
    FULL_BUILD --> FULL_TEST
    FULL_TEST --> SANITIZERS
    SANITIZERS --> STATIC_ANALYSIS
    STATIC_ANALYSIS --> COVERAGE
    
    FAST_TEST --> COMPILE_CHECK
    FAST_TEST --> TEST_CHECK
    FAST_TEST --> EXAMPLE_CHECK
    FAST_TEST --> HEADER_CHECK
    
    FULL_TEST --> COMPILE_CHECK
    FULL_TEST --> TEST_CHECK
    FULL_TEST --> EXAMPLE_CHECK
    FULL_TEST --> HEADER_CHECK
```

**Typical Execution Times:**
- Standard workflows (push/PR): ~15-30 minutes
- Extended workflows (scheduled): ~4-6 hours (parallelized across multiple runners)
- Coverage workflow: ~20-30 minutes
- Static analysis workflows: ~30-45 minutes each

**Sources:** All workflow files in [.github/workflows/]()

---

# Page: Platform and Compiler Matrix

# Platform and Compiler Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-latest-runners.yml](.github/workflows/cmake-latest-runners.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coveralls.yml](.github/workflows/coveralls.yml)
- [.github/workflows/devenv-images.yml](.github/workflows/devenv-images.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/filelists.yml](.github/workflows/filelists.yml)
- [.github/workflows/headers.yml](.github/workflows/headers.yml)
- [.github/workflows/linux-full-tests.yml](.github/workflows/linux-full-tests.yml)
- [.github/workflows/linux-nondefault.yml](.github/workflows/linux-nondefault.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos-nondefault.yml](.github/workflows/macos-nondefault.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/msvc-all-configs.yml](.github/workflows/msvc-all-configs.yml)
- [.github/workflows/msvc-analysis.yml](.github/workflows/msvc-analysis.yml)
- [.github/workflows/msvc-nondefault.yml](.github/workflows/msvc-nondefault.yml)
- [.github/workflows/msvc.yml](.github/workflows/msvc.yml)
- [.github/workflows/sanitizer.yml](.github/workflows/sanitizer.yml)
- [.github/workflows/test-times.yml](.github/workflows/test-times.yml)
- [CMakePresets.json](CMakePresets.json)
- [dockerfiles/ci.Dockerfile](dockerfiles/ci.Dockerfile)

</details>



## Purpose and Scope

This page documents the comprehensive compiler and platform test matrix used by QuantLib's CI/CD infrastructure. It details the specific compiler versions, operating systems, C++ standard modes, and Docker environments that are tested on every push and pull request, as well as in extended weekly validation runs. For information about workflow triggers and validation gates, see [Workflow Overview](#6.1). For details about the validation layers and analysis tools applied during CI, see [Validation and Analysis](#6.3).

The test matrix ensures QuantLib's portability across 15+ compiler versions spanning nearly a decade of releases, three operating systems, and four C++ standard versions (C++17 through C++26).

## Test Matrix Overview

QuantLib's CI infrastructure tests across three dimensions: platforms, compilers, and C++ standards. The matrix is organized into two tiers:

1. **Standard workflows** (triggered on every push/PR): A subset of critical configurations
2. **Extended workflows** (triggered weekly): Full exhaustive matrix

```mermaid
graph TB
    subgraph "Platform Dimension"
        LINUX["Linux (Ubuntu)"]
        MACOS["macOS"]
        WINDOWS["Windows"]
    end
    
    subgraph "Compiler Dimension"
        GCC["GCC 8-15<br/>(8 versions)"]
        CLANG["Clang 7-21<br/>(15 versions)"]
        MSVC["MSVC<br/>(v142, v143)"]
    end
    
    subgraph "C++ Standard Dimension"
        CPP17["C++17"]
        CPP20["C++20"]
        CPP23["C++23"]
        CPP26["C++26"]
    end
    
    subgraph "Build System Dimension"
        AUTOTOOLS["Autotools"]
        CMAKE["CMake"]
        MSBUILD["MSBuild"]
    end
    
    LINUX --> GCC
    LINUX --> CLANG
    LINUX --> AUTOTOOLS
    LINUX --> CMAKE
    
    MACOS --> CLANG
    MACOS --> AUTOTOOLS
    MACOS --> CMAKE
    
    WINDOWS --> MSVC
    WINDOWS --> CMAKE
    WINDOWS --> MSBUILD
    
    GCC --> CPP17
    GCC --> CPP20
    GCC --> CPP23
    GCC --> CPP26
    
    CLANG --> CPP17
    CLANG --> CPP20
    CLANG --> CPP23
    CLANG --> CPP26
    
    MSVC --> CPP17
    MSVC --> CPP20
    MSVC --> CPP23
```

**Sources:** [.github/workflows/linux.yml](), [.github/workflows/linux-full-tests.yml](), [.github/workflows/cmake.yml](), [.github/workflows/msvc.yml]()

## Linux Platform Matrix

### GCC Compiler Versions

The Linux platform tests eight GCC versions ranging from 8.3 (released 2019) to the bleeding-edge 15.x. Each version is packaged in a Docker container based on specific Ubuntu releases.

| GCC Version | Ubuntu Tag | Boost Version | Workflow | Docker Image |
|-------------|------------|---------------|----------|--------------|
| gcc 8.3 | cosmic | 1.72 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:cosmic` |
| gcc 9.3 | focal | 1.78 | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:focal` |
| gcc 10.3 | hirsute | 1.79 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:hirsute` |
| gcc 11.4 | jammy | 1.82 | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:jammy` |
| gcc 12.3 | lunar | 1.86 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:lunar` |
| gcc 13.3 | noble | 1.89 | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:noble` |
| gcc 14.x | plucky | latest | Full tests only | `ghcr.io/lballabio/quantlib-devenv:plucky` |
| gcc 15.x | questing | latest | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:questing` |

The matrix entries are defined in [.github/workflows/linux.yml:14-35]() and [.github/workflows/linux-full-tests.yml:13-52]():

```yaml
matrix:
  include:
    - name: "gcc 9.3 (Boost 1.78)"
      shortname: gcc9
      tag: focal
      cc: gcc
      cxx: g++
```

**Sources:** [.github/workflows/linux.yml:14-35](), [.github/workflows/linux-full-tests.yml:13-52]()

### Clang Compiler Versions

QuantLib tests 15 Clang versions from 7 through 21, providing comprehensive coverage of LLVM compiler releases.

| Clang Version | Ubuntu Tag | Boost Version | Workflow | Docker Image |
|---------------|------------|---------------|----------|--------------|
| Clang 7 | cosmic | 1.72 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:cosmic` |
| Clang 8 | disco | 1.72 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:disco` |
| Clang 9 | eoan | 1.74 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:eoan` |
| Clang 10 | focal | 1.78 | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:focal` |
| Clang 11 | groovy | 1.78 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:groovy` |
| Clang 12 | hirsute | 1.79 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:hirsute` |
| Clang 13 | impish | 1.79 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:impish` |
| Clang 14 | jammy | 1.82 | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:jammy` |
| Clang 15 | lunar | 1.86 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:lunar` |
| Clang 16 | mantic | 1.86 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:mantic` |
| Clang 17 | clang-17 | 1.84 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:clang-17` |
| Clang 18 | noble | 1.89 | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:noble` |
| Clang 19 | oracular | 1.89 | Full tests only | `ghcr.io/lballabio/quantlib-devenv:oracular` |
| Clang 20 | questing | latest | Full tests only | `ghcr.io/lballabio/quantlib-devenv:questing` |
| Clang 21 | resolute | latest | Standard + Full | `ghcr.io/lballabio/quantlib-devenv:resolute` |

Matrix entries are defined in [.github/workflows/linux.yml:36-57]() and [.github/workflows/linux-full-tests.yml:53-127]().

**Sources:** [.github/workflows/linux.yml:36-57](), [.github/workflows/linux-full-tests.yml:53-127]()

### Docker Development Environment Images

Linux builds execute inside Docker containers provided by the `quantlib-devenv` image family. Each image is based on a specific Ubuntu release and includes pre-installed Boost libraries, compilers, and build tools.

```mermaid
graph LR
    subgraph "Docker Image Build Process"
        DOCKERFILE["dockerfiles/ci.Dockerfile"]
        WORKFLOW["devenv-images.yml"]
    end
    
    subgraph "Image Tags"
        COSMIC["cosmic<br/>(Ubuntu 18.10)<br/>gcc 8.3, clang 7"]
        FOCAL["focal<br/>(Ubuntu 20.04)<br/>gcc 9.3, clang 10-11"]
        JAMMY["jammy<br/>(Ubuntu 22.04)<br/>gcc 11.4, clang 14"]
        NOBLE["noble<br/>(Ubuntu 24.04)<br/>gcc 13.3, clang 18-19"]
        PLUCKY["plucky<br/>(Ubuntu 25.04)<br/>gcc 14.x"]
        QUESTING["questing<br/>(Ubuntu 25.10)<br/>gcc 15.x, clang 20"]
        RESOLUTE["resolute<br/>(Ubuntu 26.04)<br/>clang 21"]
        ROLLING["rolling<br/>(alias for questing)"]
    end
    
    DOCKERFILE --> WORKFLOW
    WORKFLOW --> COSMIC
    WORKFLOW --> FOCAL
    WORKFLOW --> JAMMY
    WORKFLOW --> NOBLE
    WORKFLOW --> PLUCKY
    WORKFLOW --> QUESTING
    WORKFLOW --> RESOLUTE
    QUESTING --> ROLLING
```

The Docker images are built and published via [.github/workflows/devenv-images.yml]() using [dockerfiles/ci.Dockerfile:1-24](). The Dockerfile installs:

- Build tools: `build-essential`, `autoconf`, `automake`, `libtool`, `cmake`
- Compilers: `gcc`, `clang`, `ccache`
- Boost: Downloaded from `boost.io` and compiled with specified version

The `rolling` tag (line [.github/workflows/devenv-images.yml:9]()) always points to the latest Ubuntu development release (`questing`).

**Sources:** [dockerfiles/ci.Dockerfile:1-24](), [.github/workflows/devenv-images.yml:1-43](), [.github/workflows/linux.yml:151]()

### Linux Workflow Execution

Linux workflows use the Docker containers and execute a standard build sequence:

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6"]
    CACHE["hendrikmuhs/ccache-action@v1.2"]
    VERSION["Compiler version check<br/>$CC --version"]
    BUILD["Build Steps"]
    TEST["Run tests"]
    EXAMPLES["Run examples"]
    HEADER["Check global header"]
    
    subgraph "Build Steps"
        AUTOGEN["./autogen.sh"]
        CONFIGURE["./configure<br/>--disable-static<br/>CC=ccache $CC<br/>CXX=ccache $CXX"]
        CONFIG_CHECK["cat ql/config.hpp"]
        MAKE["make -j 4"]
    end
    
    CHECKOUT --> CACHE
    CACHE --> VERSION
    VERSION --> AUTOGEN
    AUTOGEN --> CONFIGURE
    CONFIGURE --> CONFIG_CHECK
    CONFIG_CHECK --> MAKE
    MAKE --> TEST
    TEST --> EXAMPLES
    EXAMPLES --> HEADER
```

The standard workflow ([.github/workflows/linux.yml:152-185]()) executes these steps:

1. **Checkout**: [.github/workflows/linux.yml:153]() - Clone repository
2. **Cache**: [.github/workflows/linux.yml:154-161]() - Restore ccache for faster compilation
3. **Compiler version**: [.github/workflows/linux.yml:162-164]() - Log compiler version for debugging
4. **Build**: [.github/workflows/linux.yml:165-170]() - Configure and compile with ccache
5. **Run tests**: [.github/workflows/linux.yml:171-174]() - Execute `quantlib-test-suite` (if `tests: true`)
6. **Run examples**: [.github/workflows/linux.yml:175-178]() - Validate example programs
7. **Check global header**: [.github/workflows/linux.yml:179-185]() - Verify `ql/quantlib.hpp` compiles

**Sources:** [.github/workflows/linux.yml:152-185](), [.github/workflows/linux-full-tests.yml:213-235]()

## macOS Platform Matrix

The macOS platform tests on two recent macOS versions using the system Clang compiler provided by Apple's Xcode toolchain.

| macOS Version | Runner | Clang Version | Boost Installation | Workflow |
|---------------|--------|---------------|-------------------|----------|
| macOS 14 | `macos-14` | Apple Clang (Xcode 15) | Homebrew | Standard + Extended |
| macOS 15 | `macos-15` | Apple Clang (Xcode 16) | Homebrew | Standard + Extended |

Matrix configuration in [.github/workflows/macos.yml:9-13]():

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [macos-14, macos-15]
```

### macOS Build Process

macOS workflows use Homebrew for dependency management and build with Autotools:

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6"]
    SETUP["Install Dependencies"]
    CACHE["ccache Setup"]
    VERSION["Compiler Version"]
    BUILD["Build"]
    TEST["Run Tests"]
    EXAMPLES["Run Examples"]
    
    subgraph "Install Dependencies"
        BREW["brew install"]
        DEPS["automake<br/>autoconf<br/>libtool<br/>boost<br/>ccache"]
    end
    
    subgraph "Build"
        AUTOGEN["./autogen.sh"]
        CONFIGURE["./configure<br/>--disable-shared<br/>--with-boost-include"]
        MAKE["make -j 3"]
    end
    
    CHECKOUT --> BREW
    BREW --> DEPS
    DEPS --> CACHE
    CACHE --> VERSION
    VERSION --> AUTOGEN
    AUTOGEN --> CONFIGURE
    CONFIGURE --> MAKE
    MAKE --> TEST
    TEST --> EXAMPLES
```

Key differences from Linux:

- Uses `--disable-shared` to build static libraries ([.github/workflows/macos.yml:35]())
- Specifies Boost include path: `--with-boost-include=$(brew --prefix)/include`
- Uses 3 parallel jobs instead of 4: `make -j 3` ([.github/workflows/macos.yml:36]())
- No Docker containers; runs directly on macOS runner
- Sets `HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1` to speed up Homebrew ([.github/workflows/macos.yml:18]())

**Sources:** [.github/workflows/macos.yml:1-43](), [.github/workflows/macos-nondefault.yml:1-39]()

## Windows Platform Matrix

The Windows platform uses Microsoft Visual Studio compilers (MSVC) with two primary toolsets and multiple configurations.

### MSVC Toolsets

| Toolset | Visual Studio Version | Boost Version | Platforms | Configurations |
|---------|----------------------|---------------|-----------|----------------|
| v142 | Visual Studio 2019 | 1.77 | x64, Win32 | Release, Debug, Static Runtime variants |
| v143 | Visual Studio 2022 | 1.90 | x64, Win32 | Release, Debug, Static Runtime variants |

Matrix defined in [.github/workflows/msvc.yml:10-21]():

```yaml
strategy:
  fail-fast: false
  matrix:
    toolset: [v142, v143]
    unity: [unity, singles]
    include:
      - toolset: v142
        boost_version: 77
        vsversion: 2019
      - toolset: v143
        boost_version: 90
        vsversion: 2022
```

### Windows Build Configurations

The full Windows test matrix ([.github/workflows/msvc-all-configs.yml:11-22]()) tests all combinations:

| Configuration | Runtime | Tested |
|---------------|---------|--------|
| Release | Dynamic (MD) | Yes |
| Debug | Dynamic (MDd) | No (compile only) |
| Release (static runtime) | Static (MT) | Yes |
| Debug (static runtime) | Static (MTd) | No (compile only) |

Only Release configurations execute tests and examples to reduce CI time ([.github/workflows/msvc-all-configs.yml:48-58]()).

### Windows Build Process with MSBuild

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6"]
    MSVC_ENV["Setup MSVC environment<br/>ilammy/msvc-dev-cmd@v1"]
    BOOST_SETUP["Download and Extract Boost"]
    PROPS["Copy Build Properties"]
    UNITY["Copy Unity Properties<br/>(conditional)"]
    BUILD["MSBuild"]
    TEST["Run Test Suite"]
    EXAMPLES["Run Examples"]
    
    subgraph "Boost Setup"
        DOWNLOAD["Download from boost.io"]
        EXTRACT["Expand-Archive"]
        RENAME["Rename to C:\\local\\boost"]
    end
    
    subgraph "MSBuild"
        MSBUILD["msbuild QuantLib.sln"]
        PARAMS["/property:Configuration=Release<br/>/property:Platform=x64<br/>/property:PlatformToolset=v143"]
    end
    
    CHECKOUT --> MSVC_ENV
    MSVC_ENV --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> RENAME
    RENAME --> PROPS
    PROPS --> UNITY
    UNITY --> MSBUILD
    MSBUILD --> PARAMS
    PARAMS --> TEST
    TEST --> EXAMPLES
```

The Windows workflow process ([.github/workflows/msvc.yml:23-55]()):

1. **Setup MSVC environment**: [.github/workflows/msvc.yml:24-27]() - Configure x64 compiler
2. **Download Boost**: [.github/workflows/msvc.yml:28-33]() - Fetch precompiled Boost binaries
3. **Configure properties**: [.github/workflows/msvc.yml:34-37]() - Copy Visual Studio version-specific settings
4. **Unity build** (optional): [.github/workflows/msvc.yml:38-43]() - Enable unity build for faster compilation
5. **MSBuild**: [.github/workflows/msvc.yml:44-45]() - Compile with specified toolset
6. **Test**: [.github/workflows/msvc.yml:46-48]() - Run test suite executable
7. **Examples**: [.github/workflows/msvc.yml:49-55]() - Execute all example binaries

The build uses property files from `.ci/` directory:
- `VS2019.props` and `VS2022.props`: Standard configuration ([.github/workflows/msvc.yml:37]())
- `VS2019.alt.props` and `VS2022.alt.props`: Non-default configuration
- `Unity.props`: Unity build configuration ([.github/workflows/msvc.yml:42]())

**Sources:** [.github/workflows/msvc.yml:1-56](), [.github/workflows/msvc-nondefault.yml:1-57](), [.github/workflows/msvc-all-configs.yml:1-59]()

### Windows Build with CMake

Windows also supports CMake builds alongside MSBuild. The CMake workflows test additional scenarios:

```mermaid
graph LR
    subgraph "CMake Windows Jobs"
        DEFAULT["cmake-win<br/>Default runtime (MT)"]
        DYNAMIC["cmake-win-dynamic-runtime<br/>Dynamic runtime (MD)"]
        OPTIONS["cmake-win-with-options<br/>Non-standard config"]
    end
    
    subgraph "Common Steps"
        SETUP["Setup Boost + Ninja"]
        MSVC["Setup MSVC environment"]
        CMAKE_CONFIG["cmake configure"]
        CMAKE_BUILD["cmake --build"]
        INSTALL["cmake --install"]
        TEST["Run quantlib-test-suite"]
    end
    
    DEFAULT --> SETUP
    DYNAMIC --> SETUP
    OPTIONS --> SETUP
    SETUP --> MSVC
    MSVC --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD
    CMAKE_BUILD --> INSTALL
    INSTALL --> TEST
```

CMake configuration differences ([.github/workflows/cmake.yml:67-150]()):

- **Default**: Static runtime with Ninja generator ([.github/workflows/cmake.yml:94-105]())
- **Dynamic runtime**: `CMAKE_MSVC_RUNTIME_LIBRARY=MultiThreadedDLL` ([.github/workflows/cmake.yml:143]())
- **With options**: Uses preset `windows-ci-build-with-nonstandard-options` ([.github/workflows/cmake.yml:183]())

All Windows CMake builds use:
- Boost 1.90.0 downloaded from `boost.io` archives
- Ninja generator for faster parallel builds
- sccache for compiler caching (Windows variant of ccache)
- Installation to `C:\Program Files (x86)\QuantLib`

**Sources:** [.github/workflows/cmake.yml:67-190]()

## C++ Standard Mode Matrix

QuantLib tests four C++ standard versions to ensure forward compatibility and standards compliance.

| C++ Standard | Compiler Flag | Workflow | Test Frequency |
|--------------|---------------|----------|----------------|
| C++17 | `-std=c++17` | Standard + Full | Every push |
| C++20 | `-std=c++20` | Standard + Full | Every push |
| C++23 | `-std=c++23` | Standard + Full | Every push |
| C++26 | `-std=c++26` | Standard + Full | Every push |

Matrix entries in [.github/workflows/linux.yml:58-81]():

```yaml
- name: "C++17 mode"
  shortname: c++17
  tag: rolling
  cc: gcc
  cxx: g++
  cxxflags: "-std=c++17"
- name: "C++20 mode"
  shortname: c++20
  tag: rolling
  cc: gcc
  cxx: g++
  cxxflags: "-std=c++20"
```

All C++ standard tests use the `rolling` Docker image (currently `questing`) which contains the latest GCC and Clang compilers. The `cxxflags` parameter passes the standard flag directly to the compiler during configuration ([.github/workflows/linux.yml:168]()).

### C++ Standard Testing Strategy

```mermaid
graph TB
    subgraph "Linux C++ Standards"
        LINUX_17["C++17<br/>GCC latest + rolling"]
        LINUX_20["C++20<br/>GCC latest + rolling"]
        LINUX_23["C++23<br/>GCC latest + rolling"]
        LINUX_26["C++26<br/>GCC latest + rolling"]
    end
    
    subgraph "Latest Runners Matrix"
        LATEST_LINUX["Linux<br/>GCC + Clang"]
        LATEST_MACOS["macOS<br/>Apple Clang"]
        LATEST_WIN["Windows<br/>MSVC cl"]
    end
    
    subgraph "Standards Tested"
        STD17["C++17"]
        STD20["C++20"]
        STD23["C++23"]
    end
    
    LINUX_17 --> STD17
    LINUX_20 --> STD20
    LINUX_23 --> STD23
    
    LATEST_LINUX --> STD17
    LATEST_LINUX --> STD20
    LATEST_LINUX --> STD23
    
    LATEST_MACOS --> STD17
    LATEST_MACOS --> STD20
    LATEST_MACOS --> STD23
    
    LATEST_WIN --> STD17
    LATEST_WIN --> STD20
    LATEST_WIN --> STD23
```

The [.github/workflows/cmake-latest-runners.yml]() workflow provides additional C++ standard coverage by testing on the absolute latest runners ([.github/workflows/cmake-latest-runners.yml:14-43]()):

- `macos-latest`, `ubuntu-latest`, `windows-latest` runners
- C++17, C++20, C++23 standards (matrix parameter [.github/workflows/cmake-latest-runners.yml:44]())
- Multiple compilers: GCC, Clang, MSVC
- Tests on the first Monday of each month at 02:35 ([.github/workflows/cmake-latest-runners.yml:5-6]())

**Sources:** [.github/workflows/linux.yml:58-81](), [.github/workflows/linux-full-tests.yml:128-151](), [.github/workflows/cmake-latest-runners.yml:1-118]()

## CMake Preset Matrix

The [CMakePresets.json]() file defines 30+ preset configurations for different platforms, compilers, and build types. These presets are used by CMake-based workflows and can be used by developers.

### Preset Hierarchy

```mermaid
graph TB
    subgraph "Base Presets (hidden)"
        WINDOWS_BASE["windows-base<br/>x64 architecture"]
        WINDOWS_MSVC["windows-msvc-base<br/>cl.exe compiler"]
        WINDOWS_CLANG["windows-clang-base<br/>clang-cl.exe"]
        LINUX_BASE["linux-base<br/>Linux condition"]
        LINUX_GCC["linux-gcc-base<br/>g++ compiler"]
        LINUX_CLANG["linux-clang-base<br/>clang++ compiler"]
        APPLE_BASE["apple-arm64-base<br/>arm64 architecture"]
        NINJA["ninja<br/>Ninja generator"]
        MAKE["make<br/>Unix Makefiles"]
        RELEASE["_release"]
        DEBUG["_debug"]
        RELWDEBINFO["_relwithdebinfo"]
    end
    
    subgraph "Concrete Presets"
        LINUX_GCC_REL["linux-gcc-release"]
        LINUX_GCC_DEB["linux-gcc-debug"]
        LINUX_CLANG_REL["linux-clang-release"]
        WIN_MSVC_REL["windows-msvc-release"]
        WIN_CLANG_REL["windows-clang-release"]
        APPLE_REL["apple-arm64-ninja-release"]
    end
    
    subgraph "CI Presets"
        LINUX_CI_OPTS["linux-ci-build-with-nonstandard-options"]
        WIN_CI_OPTS["windows-ci-build-with-nonstandard-options"]
        LINUX_CI_TIDY["linux-ci-build-with-clang-tidy"]
    end
    
    LINUX_GCC --> LINUX_GCC_REL
    LINUX_GCC --> LINUX_GCC_DEB
    LINUX_CLANG --> LINUX_CLANG_REL
    WINDOWS_MSVC --> WIN_MSVC_REL
    WINDOWS_CLANG --> WIN_CLANG_REL
    APPLE_BASE --> APPLE_REL
    
    LINUX_BASE --> LINUX_GCC
    LINUX_BASE --> LINUX_CLANG
    WINDOWS_BASE --> WINDOWS_MSVC
    WINDOWS_BASE --> WINDOWS_CLANG
    
    MAKE --> LINUX_GCC_REL
    NINJA --> LINUX_CLANG_REL
    NINJA --> WIN_MSVC_REL
    NINJA --> APPLE_REL
    
    RELEASE --> LINUX_GCC_REL
    DEBUG --> LINUX_GCC_DEB
    
    LINUX_GCC_REL --> LINUX_CI_OPTS
    WIN_MSVC_REL --> WIN_CI_OPTS
    LINUX_GCC_DEB --> LINUX_CI_TIDY
```

**Sources:** [CMakePresets.json:1-359]()

### Platform-Specific Base Presets

Base presets define common settings for each platform ([CMakePresets.json:5-94]()):

**Windows Base** ([CMakePresets.json:5-43]()):
- Conditions on `hostSystemName == "Windows"`
- x64 architecture
- Binary directory: `build/${presetName}`
- Variants: `windows-msvc-base` (cl.exe), `windows-clang-base` (clang-cl.exe)

**Linux Base** ([CMakePresets.json:45-80]()):
- Conditions on `hostSystemName == "Linux"`
- Binary directory: `build/${presetName}`
- Variants: `linux-gcc-base` (g++), `linux-clang-base` (clang++)
- IntelliSense mode: `linux-gcc-x64`

**Apple Base** ([CMakePresets.json:82-94]()):
- Conditions on `hostSystemName == "Darwin"`
- arm64 architecture for Apple Silicon
- Binary directory: `build/${presetName}`

### Generator and Build Type Presets

Common generators ([CMakePresets.json:96-117]()):
- `ninja`: Ninja build system (fast parallel builds)
- `make`: Unix Makefiles (traditional)
- `_release`: `CMAKE_BUILD_TYPE=Release`
- `_debug`: `CMAKE_BUILD_TYPE=Debug`
- `_relwithdebinfo`: `CMAKE_BUILD_TYPE=RelWithDebInfo`

These are marked `"hidden": true` and combined with platform presets using inheritance.

### Concrete Developer Presets

The file defines concrete presets for common development scenarios:

**Linux GCC** ([CMakePresets.json:151-173]()):
- `linux-gcc-debug`, `linux-gcc-release`, `linux-gcc-relwithdebinfo`
- With Ninja: `linux-gcc-ninja-debug`, `linux-gcc-ninja-release`, `linux-gcc-ninja-relwithdebinfo`

**Linux Clang** ([CMakePresets.json:127-149]()):
- `linux-clang-debug`, `linux-clang-release`, `linux-clang-relwithdebinfo`
- With Ninja: `linux-clang-ninja-debug`, `linux-clang-ninja-release`, `linux-clang-ninja-relwithdebinfo`

**Windows MSVC** ([CMakePresets.json:251-273]()):
- `windows-msvc-debug`, `windows-msvc-release`, `windows-msvc-relwithdebinfo`
- All use Ninja generator

**Windows Clang** ([CMakePresets.json:227-249]()):
- `windows-clang-debug`, `windows-clang-release`, `windows-clang-relwithdebinfo`
- All use Ninja generator with clang-cl.exe

**Apple ARM64** ([CMakePresets.json:332-357]()):
- `apple-arm64-ninja-debug`, `apple-arm64-ninja-release`, `apple-arm64-ninja-relwithdebinfo`
- All for Apple Silicon (M-series chips)

### CI-Specific Presets

Three presets are specifically designed for CI workflows:

**`linux-ci-build-with-nonstandard-options`** ([CMakePresets.json:289-309]()):
```json
{
  "name": "linux-ci-build-with-nonstandard-options",
  "inherits": ["linux-gcc-ninja-release"],
  "cacheVariables": {
    "BOOST_ROOT": "/usr",
    "BUILD_SHARED_LIBS": false,
    "CMAKE_CXX_COMPILER_LAUNCHER": "ccache",
    "QL_ENABLE_SESSIONS": "ON",
    "QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN": "ON",
    "QL_HIGH_RESOLUTION_DATE": "ON",
    "QL_FASTER_LAZY_OBJECTS": "OFF",
    "QL_THROW_IN_CYCLES": "ON",
    "QL_NULL_AS_FUNCTIONS": "ON",
    "QL_USE_INDEXED_COUPON": "ON",
    "QL_USE_STD_SHARED_PTR": "ON",
    "QL_USE_STD_ANY": "OFF",
    "QL_USE_STD_OPTIONAL": "OFF",
    "QL_COMPILE_WARNING_AS_ERROR": "ON"
  }
}
```

Used by [.github/workflows/cmake.yml:59]() to test non-default library configuration options.

**`windows-ci-build-with-nonstandard-options`** ([CMakePresets.json:311-330]()):
- Similar to Linux variant but for Windows
- Adds `CMAKE_UNITY_BUILD: "ON"` for faster compilation
- Uses `sccache` instead of `ccache`
- Used by [.github/workflows/cmake.yml:183]()

**`linux-ci-build-with-clang-tidy`** ([CMakePresets.json:275-287]()):
```json
{
  "name": "linux-ci-build-with-clang-tidy",
  "inherits": ["linux-gcc-debug"],
  "cacheVariables": {
    "BOOST_ROOT": "/usr",
    "CMAKE_UNITY_BUILD": "ON",
    "QL_CLANG_TIDY": "clang-tidy-19",
    "QL_CLANG_TIDY_OPTIONS": "-quiet;-fix",
    "QL_USE_CLANG_TIDY": "ON",
    "QL_USE_STD_CLASSES": "ON"
  }
}
```

This preset enables clang-tidy static analysis during compilation. Note: This preset is defined but not currently used in active workflows.

**Sources:** [CMakePresets.json:275-330]()

## Matrix Execution Strategy

The test matrix employs a tiered strategy to balance coverage with CI resource usage.

### Standard Workflow Matrix

Triggered on every push and pull request ([.github/workflows/linux.yml:2-6]()):

**Linux** (8 configurations):
- gcc 9, 11, 13, 15 (4 versions)
- Clang 10, 14, 18, 21 (4 versions)
- C++17, C++20, C++23, C++26 modes
- Selected feature configurations (intraday, cycles, indexed, etc.)

Only configurations with `tests: true` run the full test suite ([.github/workflows/linux.yml:29]()). Others only compile.

**macOS** (2 configurations):
- macOS 14, macOS 15
- System Clang compiler

**Windows** (4 configurations):
- v142 + v143 toolsets
- Unity and single-file builds
- x64 platform only

**Total: ~20 configurations per push/PR**

**Sources:** [.github/workflows/linux.yml:10-150](), [.github/workflows/macos.yml:9-13](), [.github/workflows/msvc.yml:10-21]()

### Extended Workflow Matrix

Triggered weekly on Sunday at 00:00 ([.github/workflows/linux-full-tests.yml:3-4]()):

**Linux Full Tests** (30+ configurations):
- All GCC versions: 8, 9, 10, 11, 12, 13, 14, 15
- All Clang versions: 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21
- All C++ standard modes
- All feature flag combinations

**Linux Non-Default** (25+ configurations):
- All compiler versions with non-default flags enabled
- Tests combinations like `--enable-error-lines`, `--enable-tracing`, `--enable-sessions`

**macOS Non-Default** (4 configurations):
- macOS 14 + 15 with Boost vs std classes

**Windows Non-Default** (16 configurations):
- v142 + v143 × x64 + Win32 × unity + singles

**Windows All Configs** (32 configurations):
- v142 + v143 × x64 + Win32 × 4 configurations × unity + singles
- Tests Debug and static runtime variants

**Sanitizers** (2 configurations):
- Address + Undefined sanitizer
- Thread sanitizer

**Total: ~100+ configurations weekly**

**Sources:** [.github/workflows/linux-full-tests.yml:1-236](), [.github/workflows/linux-nondefault.yml:1-189](), [.github/workflows/msvc-nondefault.yml:1-57](), [.github/workflows/msvc-all-configs.yml:1-59](), [.github/workflows/sanitizer.yml:1-45]()

### Matrix Execution Flow

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to any branch"]
        PR["Pull Request"]
        SCHEDULE["Weekly Schedule<br/>Sunday 00:00"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Workflow Selection"
        STANDARD["Standard Workflows<br/>~20 configs"]
        EXTENDED["Extended Workflows<br/>~100 configs"]
    end
    
    subgraph "Job Execution"
        CONTAINER["Docker Container<br/>(Linux)"]
        RUNNER_MAC["macOS Runner<br/>(macOS)"]
        RUNNER_WIN["Windows Runner<br/>(Windows)"]
    end
    
    subgraph "Validation Steps"
        COMPILE["Compilation"]
        UNITTEST["Unit Tests"]
        EXAMPLES_CHECK["Examples"]
        HEADER_CHECK["Header Check"]
    end
    
    PUSH --> STANDARD
    PR --> STANDARD
    SCHEDULE --> EXTENDED
    MANUAL --> EXTENDED
    
    STANDARD --> CONTAINER
    STANDARD --> RUNNER_MAC
    STANDARD --> RUNNER_WIN
    
    EXTENDED --> CONTAINER
    EXTENDED --> RUNNER_MAC
    EXTENDED --> RUNNER_WIN
    
    CONTAINER --> COMPILE
    RUNNER_MAC --> COMPILE
    RUNNER_WIN --> COMPILE
    
    COMPILE --> UNITTEST
    UNITTEST --> EXAMPLES_CHECK
    EXAMPLES_CHECK --> HEADER_CHECK
```

### Ccache and Sccache Usage

All workflows use compiler caching to speed up incremental builds:

**Linux and macOS**: `ccache` via [hendrikmuhs/ccache-action@v1.2]()
- Cache key pattern: `{workflow}-{shortname}-{github.ref}` ([.github/workflows/linux.yml:157]())
- Restore keys: Match branch, then master, then any ([.github/workflows/linux.yml:158-161]())
- Wraps compiler: `CC="ccache gcc"` ([.github/workflows/linux.yml:168]())

**Windows**: `sccache` (Windows variant of ccache)
- Cache key pattern: Similar to ccache ([.github/workflows/cmake.yml:74]())
- Used via: `CMAKE_CXX_COMPILER_LAUNCHER=sccache` ([.github/workflows/cmake.yml:101]())
- Specified as variant: `variant: sccache` ([.github/workflows/cmake.yml:79]())

**Sources:** [.github/workflows/linux.yml:154-161](), [.github/workflows/cmake.yml:71-79](), [.github/workflows/macos.yml:21-28]()

## Summary

The QuantLib test matrix provides comprehensive validation across:

- **23 compiler versions**: GCC 8-15 (8), Clang 7-21 (15), MSVC v142-v143 (2)
- **3 operating systems**: Linux (Ubuntu variants), macOS (14-15), Windows (2022)
- **4 C++ standards**: C++17, C++20, C++23, C++26
- **3 build systems**: Autotools, CMake, MSBuild
- **30+ CMake presets**: Covering all platform/compiler/build-type combinations
- **Docker images**: 10+ tags for different Ubuntu/Boost combinations
- **100+ total configurations**: When including extended weekly tests

This matrix ensures QuantLib remains portable and standards-compliant across the diverse ecosystem of C++ compilers and platforms used by quantitative finance practitioners.

---

# Page: Validation and Analysis

# Validation and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-latest-runners.yml](.github/workflows/cmake-latest-runners.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/coveralls.yml](.github/workflows/coveralls.yml)
- [.github/workflows/devenv-images.yml](.github/workflows/devenv-images.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/filelists.yml](.github/workflows/filelists.yml)
- [.github/workflows/headers.yml](.github/workflows/headers.yml)
- [.github/workflows/linux-full-tests.yml](.github/workflows/linux-full-tests.yml)
- [.github/workflows/linux-nondefault.yml](.github/workflows/linux-nondefault.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos-nondefault.yml](.github/workflows/macos-nondefault.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/msvc-all-configs.yml](.github/workflows/msvc-all-configs.yml)
- [.github/workflows/msvc-analysis.yml](.github/workflows/msvc-analysis.yml)
- [.github/workflows/msvc-nondefault.yml](.github/workflows/msvc-nondefault.yml)
- [.github/workflows/msvc.yml](.github/workflows/msvc.yml)
- [.github/workflows/sanitizer.yml](.github/workflows/sanitizer.yml)
- [.github/workflows/test-times.yml](.github/workflows/test-times.yml)
- [CMakePresets.json](CMakePresets.json)
- [QuantLib.vcxproj](QuantLib.vcxproj)
- [QuantLib.vcxproj.filters](QuantLib.vcxproj.filters)
- [cmake/GenerateHeaders.cmake](cmake/GenerateHeaders.cmake)
- [dockerfiles/ci.Dockerfile](dockerfiles/ci.Dockerfile)
- [ql/CMakeLists.txt](ql/CMakeLists.txt)
- [ql/experimental/exoticoptions/Makefile.am](ql/experimental/exoticoptions/Makefile.am)
- [ql/experimental/exoticoptions/all.hpp](ql/experimental/exoticoptions/all.hpp)
- [ql/instruments/Makefile.am](ql/instruments/Makefile.am)
- [ql/instruments/all.hpp](ql/instruments/all.hpp)
- [ql/methods/finitedifferences/Makefile.am](ql/methods/finitedifferences/Makefile.am)
- [ql/methods/finitedifferences/all.hpp](ql/methods/finitedifferences/all.hpp)
- [ql/pricingengines/exotic/Makefile.am](ql/pricingengines/exotic/Makefile.am)
- [ql/pricingengines/exotic/all.hpp](ql/pricingengines/exotic/all.hpp)
- [test-suite/CMakeLists.txt](test-suite/CMakeLists.txt)
- [test-suite/Makefile.am](test-suite/Makefile.am)
- [test-suite/extensibleoptions.cpp](test-suite/extensibleoptions.cpp)
- [test-suite/quantlibbenchmark.cpp](test-suite/quantlibbenchmark.cpp)
- [test-suite/quantlibglobalfixture.cpp](test-suite/quantlibglobalfixture.cpp)
- [test-suite/quantlibglobalfixture.hpp](test-suite/quantlibglobalfixture.hpp)
- [test-suite/quantlibtestsuite.cpp](test-suite/quantlibtestsuite.cpp)
- [test-suite/testsuite.vcxproj](test-suite/testsuite.vcxproj)
- [test-suite/testsuite.vcxproj.filters](test-suite/testsuite.vcxproj.filters)
- [test-suite/toplevelfixture.hpp](test-suite/toplevelfixture.hpp)

</details>



## Purpose and Scope

This document describes the validation and analysis infrastructure that ensures correctness and quality of the QuantLib codebase. These validation layers run as part of the CI/CD pipeline and include compilation checks, unit tests, benchmarks, sanitizers, coverage analysis, static analysis, and documentation generation checks. For information about workflow orchestration and triggers, see [Workflow Overview](#6.1). For details on platform and compiler support, see [Platform and Compiler Matrix](#6.2).

## Validation Pipeline Architecture

The validation system consists of multiple sequential and parallel validation gates that execute on each build:

```mermaid
graph TB
    subgraph "Primary Validation Gates"
        COMPILE["Compilation Check<br/>All configurations"]
        UNITTEST["Unit Test Execution<br/>quantlib-test-suite"]
        EXAMPLES["Example Programs<br/>20+ examples"]
        GLOBALHEADER["Global Header Check<br/>ql/quantlib.hpp"]
    end
    
    subgraph "Extended Validation Gates"
        BENCHMARK["Benchmark Suite<br/>quantlib-benchmark"]
        SANITIZER["Memory Sanitizers<br/>ASan, UBSan, TSan"]
        COVERAGE["Coverage Analysis<br/>lcov + Coveralls"]
        STATICANALYSIS["Static Analysis<br/>CodeQL, MSVC"]
    end
    
    subgraph "Documentation Validation"
        DOXYGEN["Doxygen Generation<br/>quantlib.doxy"]
        DOCCHECK["Documentation Check<br/>Warnings as errors"]
    end
    
    COMPILE --> UNITTEST
    COMPILE --> EXAMPLES
    COMPILE --> GLOBALHEADER
    
    UNITTEST --> BENCHMARK
    UNITTEST --> SANITIZER
    UNITTEST --> COVERAGE
    
    COMPILE --> STATICANALYSIS
    COMPILE --> DOXYGEN
    DOXYGEN --> DOCCHECK
    
    style UNITTEST fill:#ffcccc
    style COMPILE fill:#ccccff
    style BENCHMARK fill:#ccffcc
```

Sources: [.github/workflows/linux.yml:165-185](), [.github/workflows/cmake.yml:25-39](), [.github/workflows/coveralls.yml:18-37]()

## Test Suite Infrastructure

### Core Components

The test suite is built around Boost.Test and consists of several key components that work together:

```mermaid
graph LR
    subgraph "Test Suite Entry Points"
        MAIN["quantlibtestsuite.cpp<br/>Main test driver"]
        BENCH["quantlibbenchmark.cpp<br/>Benchmark driver"]
    end
    
    subgraph "Test Infrastructure"
        GLOBALFIXTURE["QuantLibGlobalFixture<br/>Global setup/teardown"]
        TOPLEVEL["TopLevelFixture<br/>Per-suite isolation"]
        UTILITIES["utilities.hpp/cpp<br/>Test helper functions"]
    end
    
    subgraph "Build Configuration"
        MAKEFILEAM["Makefile.am<br/>Autotools config"]
        CMAKELISTST["CMakeLists.txt<br/>CMake config"]
        VCXPROJ["testsuite.vcxproj<br/>MSVC project"]
    end
    
    subgraph "Test Files"
        TESTFILES["~180 test files<br/>*option.cpp, bonds.cpp, etc."]
    end
    
    MAIN --> GLOBALFIXTURE
    MAIN --> TOPLEVEL
    MAIN --> TESTFILES
    
    BENCH --> GLOBALFIXTURE
    BENCH --> TESTFILES
    
    TESTFILES --> UTILITIES
    
    MAKEFILEAM --> MAIN
    CMAKELISTST --> MAIN
    VCXPROJ --> MAIN
```

Sources: [test-suite/quantlibtestsuite.cpp:1-38](), [test-suite/quantlibbenchmark.cpp:1-82](), [test-suite/Makefile.am:1-262](), [test-suite/CMakeLists.txt:1-218]()

### Boost.Test Integration

The test suite uses Boost.Test as its framework with custom configuration:

| Configuration | Value | Location |
|--------------|-------|----------|
| Module name | `QuantLibTests` | [test-suite/quantlibtestsuite.cpp:23]() |
| Test framework | `boost::unit_test::included` | [test-suite/quantlibtestsuite.cpp:28]() |
| Parallel runner | Optional via `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` | [test-suite/quantlibtestsuite.cpp:25-27]() |
| Log level | Controlled by `BOOST_TEST_LOG_LEVEL` | [test-suite/Makefile.am:237]() |
| Color output | Disabled in CI (`BOOST_TEST_COLOR_OUTPUT=false`) | [test-suite/Makefile.am:237]() |

The test suite supports multiple execution modes:

**Standard Execution:**
```bash
./quantlib-test-suite --log_level=message
```

**Filtered Execution by Speed:**
```bash
# Run only fast tests
./quantlib-test-suite -- --fast

# Run faster tests
./quantlib-test-suite -- --faster
```

**Parallel Execution (when enabled):**
```bash
# Parallel runner uses Boost.Interprocess for task distribution
./quantlib-test-suite --nProc=4
```

Sources: [test-suite/quantlibtestsuite.cpp:21-36](), [test-suite/Makefile.am:236-237](), [.github/workflows/test-times.yml:31-38]()

### Test File Organization

The test suite contains approximately 180 test files organized by financial domain:

| Category | Example Test Files | Count |
|----------|-------------------|-------|
| **Options** | `americanoption.cpp`, `asianoptions.cpp`, `barrieroption.cpp`, `europeanoption.cpp` | ~30 |
| **Fixed Income** | `bonds.cpp`, `capfloor.cpp`, `swaption.cpp`, `swap.cpp` | ~25 |
| **Term Structures** | `piecewiseyieldcurve.cpp`, `swaptionvolatilitycube.cpp`, `termstructures.cpp` | ~15 |
| **Cash Flows** | `cashflows.cpp`, `overnightindexedcoupon.cpp`, `digitalcoupon.cpp` | ~10 |
| **Market Models** | `marketmodel.cpp`, `libormarketmodel.cpp`, `marketmodel_cms.cpp` | ~8 |
| **Math/Statistics** | `distributions.cpp`, `matrices.cpp`, `optimizers.cpp`, `solvers.cpp` | ~20 |
| **Utilities** | `dates.cpp`, `calendars.cpp`, `daycounters.cpp`, `schedule.cpp` | ~15 |
| **Other** | Credit, inflation, commodities, experimental features | ~57 |

Sources: [test-suite/Makefile.am:2-175](), [test-suite/CMakeLists.txt:1-175]()

### Global and Per-Suite Fixtures

The test suite employs a two-tier fixture system for setup and teardown:

```mermaid
graph TB
    subgraph "Fixture Hierarchy"
        GLOBAL["QuantLibGlobalFixture<br/>Process-level setup"]
        TOPLEVEL["TopLevelFixture<br/>Test suite isolation"]
        TESTCASE["Individual Test Cases<br/>BOOST_AUTO_TEST_CASE"]
    end
    
    GLOBAL -->|"Initialized once"| TOPLEVEL
    TOPLEVEL -->|"Per suite"| TESTCASE
    
    subgraph "Global Fixture Responsibilities"
        SETTINGSRESET["Reset global Settings<br/>Date, evaluation date"]
        INDEXCLEAR["Clear index fixings"]
        INDEXMANAGER["Clear IndexManager"]
    end
    
    subgraph "TopLevel Fixture Responsibilities"
        SUITESETTINGS["Isolate suite settings"]
        SUITEDATE["Independent evaluation dates"]
    end
    
    GLOBAL --> SETTINGSRESET
    GLOBAL --> INDEXCLEAR
    GLOBAL --> INDEXMANAGER
    
    TOPLEVEL --> SUITESETTINGS
    TOPLEVEL --> SUITEDATE
```

Sources: [test-suite/quantlibglobalfixture.cpp:1-150]()

## Benchmark Suite Architecture

### Benchmark System Design

The benchmark suite (`quantlib-benchmark`) provides performance measurement with parallel execution capabilities:

```mermaid
graph TB
    subgraph "Benchmark Entry Point"
        BENCHMAIN["quantlibbenchmark.cpp<br/>Main benchmark driver"]
    end
    
    subgraph "Benchmark Components"
        BENCHCLASS["Benchmark Class<br/>Individual benchmark wrapper"]
        BENCHRESULT["BenchmarkResult<br/>test_observer for validation"]
        TESTUNITFINDER["TestUnitFinder<br/>Maps benchmarks to test_units"]
    end
    
    subgraph "Execution Phases"
        VALIDATION["Validation Phase<br/>Run with boost::unit_test::framework"]
        TIMING["Timing Phase<br/>Direct execution bypassing framework"]
    end
    
    subgraph "Parallelization"
        IPC["Boost.Interprocess<br/>message_queue"]
        WORKERS["Worker Processes<br/>nProc workers"]
        TASKDIST["Task Distribution<br/>Cost-based scheduling"]
    end
    
    BENCHMAIN --> BENCHCLASS
    BENCHMAIN --> TESTUNITFINDER
    
    BENCHCLASS --> VALIDATION
    VALIDATION --> BENCHRESULT
    VALIDATION --> TIMING
    
    BENCHMAIN --> IPC
    IPC --> WORKERS
    WORKERS --> TASKDIST
    TASKDIST --> BENCHCLASS
```

Sources: [test-suite/quantlibbenchmark.cpp:86-313]()

### Benchmark Execution Model

The benchmark system solves a key dilemma: **validating correctness while measuring performance**. It uses a two-phase approach:

**Phase 1 - Validation Phase:**
- Each benchmark runs exactly once through `boost::unit_test::framework::run`
- All `BOOST_CHECK` assertions are evaluated
- Any failure triggers immediate teardown
- Registers a `test_observer` to capture pass/fail status

**Phase 2 - Timing Phase:**
- Benchmarks execute directly by calling test body functions
- Bypasses Boost.Test framework overhead entirely
- Runs multiple iterations based on `--size` parameter
- Accumulates timing across all runs

```cpp
// Validation: slow but validates correctness
double runValidation() const {
    boost::unit_test::framework::run(test_, false);
    // Checks all BOOST_CHECK assertions
}

// Timing: fast but no validation
double runBenchmark() const {
    testBody_();  // Direct call, no framework
}
```

Sources: [test-suite/quantlibbenchmark.cpp:145-183]()

### Parallel Benchmark Execution

The benchmark suite supports parallel execution across multiple processes using Boost.Interprocess:

| Feature | Implementation | Default |
|---------|---------------|---------|
| Parallelization | Boost.Interprocess `message_queue` | Process-based |
| Worker count | `--nProc` parameter | Hardware threads |
| Task distribution | Cost-weighted scheduling | Pre-computed costs |
| Benchmark sizes | Predefined presets (`tiny`, `small`, `medium`, `large`, `huge`) | `medium` |
| Communication | IPC message queue | N/A |

**Benchmark Sizes:**

| Size | Iteration Count | Purpose |
|------|----------------|---------|
| `tiny` | 1 | Quick smoke test |
| `small` | 10 | Development testing |
| `medium` | 100 | Standard benchmark |
| `large` | 1000 | Comprehensive testing |
| `huge` | 10000 | Saturation testing |

Sources: [test-suite/quantlibbenchmark.cpp:295-313](), [test-suite/quantlibbenchmark.cpp:452-517]()

## Memory Safety Validation

### Sanitizer Integration

The CI pipeline runs builds with multiple sanitizers enabled to detect memory and threading issues:

```mermaid
graph LR
    subgraph "Sanitizer Types"
        ASAN["AddressSanitizer<br/>ASan"]
        UBSAN["UndefinedBehaviorSanitizer<br/>UBSan"]
        TSAN["ThreadSanitizer<br/>TSan"]
    end
    
    subgraph "ASan Detection"
        HEAPBUF["Heap buffer overflow"]
        STACKBUF["Stack buffer overflow"]
        USEAFTERFREE["Use-after-free"]
        LEAK["Memory leaks"]
    end
    
    subgraph "UBSan Detection"
        NULLDEREF["Null pointer dereference"]
        SIGNEDOVERFLOW["Signed integer overflow"]
        ALIGNMENT["Alignment violations"]
        DIVZERO["Division by zero"]
    end
    
    subgraph "TSan Detection"
        DATARACE["Data races"]
        DEADLOCK["Deadlocks"]
        THREADERROR["Thread errors"]
    end
    
    ASAN --> HEAPBUF
    ASAN --> STACKBUF
    ASAN --> USEAFTERFREE
    ASAN --> LEAK
    
    UBSAN --> NULLDEREF
    UBSAN --> SIGNEDOVERFLOW
    UBSAN --> ALIGNMENT
    UBSAN --> DIVZERO
    
    TSAN --> DATARACE
    TSAN --> DEADLOCK
    TSAN --> THREADERROR
```

Sources: [.github/workflows/sanitizer.yml:1-57]()

### Sanitizer Configuration

**Address and Undefined Behavior Sanitizer:**
```bash
# Compiler flags
CXXFLAGS="-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer"

# Runtime options
LSAN_OPTIONS=suppressions=sanitizer-suppressions.txt
```

**Thread Sanitizer:**
```bash
# Compiler flags
CXXFLAGS="-fsanitize=thread"

# Runtime options
TSAN_OPTIONS="suppressions=tsan-suppressions.txt second_deadlock_stack=1"
```

Sources: [.github/workflows/sanitizer.yml:15-20](), [.github/workflows/sanitizer.yml:38-43]()

## Coverage Analysis

### Coverage Collection Pipeline

Code coverage analysis measures which parts of the codebase are exercised by tests:

```mermaid
graph TB
    subgraph "Compilation with Coverage"
        COMPILE["Compile with<br/>-fprofile-arcs -ftest-coverage"]
        BASELINE["Capture baseline<br/>lcov --capture --initial"]
    end
    
    subgraph "Test Execution"
        UNITTESTS["Run quantlib-test-suite"]
        EXAMPLES["Run examples"]
    end
    
    subgraph "Coverage Processing"
        CAPTURE["Capture coverage<br/>lcov --capture"]
        MERGE["Merge baseline + runtime<br/>lcov --add-tracefile"]
        FILTER["Filter external code<br/>lcov --no-external"]
    end
    
    subgraph "Reporting"
        COVERALLS["Upload to Coveralls.io"]
        HTML["Generate HTML report<br/>genhtml"]
    end
    
    COMPILE --> BASELINE
    BASELINE --> UNITTESTS
    UNITTESTS --> EXAMPLES
    EXAMPLES --> CAPTURE
    CAPTURE --> MERGE
    MERGE --> FILTER
    FILTER --> COVERALLS
    FILTER --> HTML
```

Sources: [.github/workflows/coveralls.yml:10-45]()

### Coverage Metrics

The coverage analysis produces several metrics:

| Metric | Description | Tool |
|--------|-------------|------|
| Line coverage | Percentage of code lines executed | `lcov` |
| Function coverage | Percentage of functions called | `lcov` |
| Branch coverage | Percentage of branches taken | `lcov --rc lcov_branch_coverage=1` |
| External filtering | Excludes Boost and system headers | `lcov --no-external` |

Coverage workflow configuration:
```bash
# Compilation with coverage instrumentation
./configure --disable-shared CXXFLAGS='-O1 -fprofile-arcs -ftest-coverage' LDFLAGS='-lgcov'

# Capture baseline before tests
lcov --no-external --capture --initial --directory . --output-file ./tmp/lcov_base.info

# Run tests
./test-suite/quantlib-test-suite --log_level=message
make -C Examples check-examples

# Capture runtime coverage
lcov --no-external --capture --directory . --output-file ./tmp/lcov_run.info

# Merge and filter
lcov --add-tracefile ./tmp/lcov_base.info --add-tracefile ./tmp/lcov_run.info --output-file ./tmp/lcov_total.info
lcov --remove ./tmp/lcov_total.info '*/test-suite/*' '*/Examples/*' --output-file ./coverage/coverage.info
```

Sources: [.github/workflows/coveralls.yml:18-40]()

## Static Analysis

### Analysis Tools

The codebase undergoes multiple forms of static analysis:

```mermaid
graph LR
    subgraph "Analysis Tools"
        CODEQL["CodeQL Analysis<br/>GitHub Security"]
        MSVC["MSVC Code Analysis<br/>/analyze"]
        CLANGTIDY["Clang-Tidy<br/>Optional"]
    end
    
    subgraph "CodeQL Scans"
        CPP["C++ Security Queries"]
        VULN["Vulnerability Detection"]
        DATAFLOW["Data flow analysis"]
    end
    
    subgraph "MSVC Analysis"
        STATICRULES["Static analysis rules"]
        CUSTOMRULESET[".msvc-analysis.ruleset"]
        SARIF["SARIF output"]
    end
    
    subgraph "Clang-Tidy Checks"
        MODERNIZE["modernize-* checks"]
        BUGPRONE["bugprone-* checks"]
        PERFORMANCE["performance-* checks"]
    end
    
    CODEQL --> CPP
    CODEQL --> VULN
    CODEQL --> DATAFLOW
    
    MSVC --> STATICRULES
    MSVC --> CUSTOMRULESET
    MSVC --> SARIF
    
    CLANGTIDY --> MODERNIZE
    CLANGTIDY --> BUGPRONE
    CLANGTIDY --> PERFORMANCE
```

Sources: [.github/workflows/codeql-analysis.yml:1-48](), [.github/workflows/msvc-analysis.yml:1-55](), [CMakePresets.json:217-224]()

### CodeQL Configuration

CodeQL performs security-focused static analysis on the codebase:

**Workflow trigger:**
- Weekly scheduled run (Sunday midnight)
- Manual workflow dispatch

**Analysis steps:**
1. Initialize CodeQL database for C++
2. Build the library with Autotools
3. Perform CodeQL analysis
4. Upload results to GitHub Security

**Query packs:**
- `security-extended` - Extended security queries
- `security-and-quality` - Security and quality queries

Sources: [.github/workflows/codeql-analysis.yml:1-48]()

### MSVC Static Analysis

Microsoft C++ Code Analysis runs with custom rulesets:

**Configuration:**
```xml
<!-- .msvc-analysis.ruleset -->
<RuleSet Name="QuantLib Rules" ToolsVersion="17.0">
  <!-- Custom rule configuration -->
</RuleSet>
```

**Execution:**
```bash
# Build with static analysis
cmake -B build -DQL_USE_STD_CLASSES=ON
# Run analysis
CAExcludePath=C:\local\boost
# Excludes Boost from analysis
```

**Output:**
- SARIF format for GitHub integration
- Uploaded to Security tab
- Available as build artifact

Sources: [.github/workflows/msvc-analysis.yml:27-53]()

## Example Program Validation

### Example Execution

All example programs must execute successfully as part of validation:

| Build System | Command | Example Count |
|-------------|---------|--------------|
| Autotools | `make check-examples` | 20+ |
| CMake | Build and execute all examples | 20+ |
| MSVC | Individual example projects | 20+ |

**Example categories:**
- Equity derivatives (equity options, basket options)
- Fixed income (bonds, swaps, CDS)
- Monte Carlo methods
- Finite difference methods
- Calibration examples

Example execution validates:
1. Instruments can be created with realistic parameters
2. Pricing engines produce reasonable results
3. Market data structures work correctly
4. Observable pattern updates propagate properly

Sources: [.github/workflows/linux.yml:176-178](), [.github/workflows/cmake.yml:34-37]()

## Documentation Validation

### Doxygen Generation Check

Documentation generation is validated to ensure all API documentation builds correctly:

```mermaid
graph TB
    subgraph "Doxygen Workflow"
        SETUP["Install doxygen + graphviz"]
        GENERATE["Run doxygen quantlib.doxy"]
        CHECK["Check for warnings"]
        FAIL["Fail if warnings present"]
    end
    
    subgraph "Generated Output"
        HTML["HTML documentation"]
        SEARCH["Search database"]
        DIAGRAMS["Class diagrams"]
    end
    
    SETUP --> GENERATE
    GENERATE --> CHECK
    CHECK --> FAIL
    
    GENERATE --> HTML
    GENERATE --> SEARCH
    GENERATE --> DIAGRAMS
```

**Configuration:**
- Warnings are treated as errors
- All public APIs must be documented
- Cross-references must be valid
- LaTeX formulas must compile

**Validation command:**
```bash
doxygen quantlib.doxy
# Exit code non-zero if warnings present
```

Sources: [.github/workflows/doxygen.yml:1-29]()

### Global Header Validation

The global header `ql/quantlib.hpp` is validated to ensure it can be included successfully:

**Test compilation:**
```cpp
// test1.cpp
#include <ql/quantlib.hpp>
int main() { return 0; }

// test2.cpp
#include <ql/quantlib.hpp>
// No main - validates header-only inclusion
```

**Validation:**
```bash
g++ -O2 -Wall -Werror `quantlib-config --cflags` test1.cpp test2.cpp `quantlib-config --libs`
```

This validates:
- No missing includes in headers
- No circular dependencies
- Proper include guards
- Linkage works correctly

Sources: [.github/workflows/linux.yml:180-185]()

## Test Speed Classification

### Speed Levels

Tests are classified by execution time to enable fast development cycles:

| Speed Level | Criteria | Typical Runtime | Use Case |
|------------|----------|----------------|----------|
| `--faster` | Quickest tests | < 1 minute total | Rapid iteration during development |
| `--fast` | Fast + medium tests | < 5 minutes total | Pre-commit verification |
| Full suite | All tests | 15-30 minutes | CI validation |

**Speed classification mechanism:**
Tests self-report their speed level through test configuration. The classification is based on empirical runtime measurement.

**Execution:**
```bash
# Run only fastest tests
./quantlib-test-suite -- --faster

# Run fast tests
./quantlib-test-suite -- --fast

# Run all tests (default)
./quantlib-test-suite
```

Sources: [.github/workflows/test-times.yml:30-38]()

## Validation Matrix Summary

The complete validation matrix spans multiple dimensions:

| Validation Type | Frequency | Platforms | Purpose |
|----------------|-----------|-----------|---------|
| Compilation | Every push/PR | Linux, macOS, Windows | Syntax and linkage |
| Unit tests | Every push/PR | All platforms | Functional correctness |
| Examples | Every push/PR | All platforms | End-to-end validation |
| Benchmarks | On demand | Any platform | Performance regression |
| ASan/UBSan | Weekly | Linux | Memory safety |
| TSan | Weekly | Linux | Thread safety |
| Coverage | Push to master | Linux | Test completeness |
| CodeQL | Weekly | Linux | Security vulnerabilities |
| MSVC Analysis | Weekly | Windows | Windows-specific issues |
| Doxygen | Every push/PR | macOS | Documentation correctness |

Sources: [.github/workflows/linux.yml:1-186](), [.github/workflows/linux-full-tests.yml:1-236](), [.github/workflows/sanitizer.yml:1-57](), [.github/workflows/coveralls.yml:1-45]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/Makefile.am](Docs/Makefile.am)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [Docs/quantlib.doxy](Docs/quantlib.doxy)
- [Docs/quantlibextra.css](Docs/quantlibextra.css)
- [Docs/quantlibfooter.html](Docs/quantlibfooter.html)
- [Docs/quantlibheader.html](Docs/quantlibheader.html)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [QuantLib.spec.in](QuantLib.spec.in)
- [ql/experimental/credit/cdo.hpp](ql/experimental/credit/cdo.hpp)
- [ql/qldefines.hpp](ql/qldefines.hpp)
- [ql/qldefines.hpp.cfg](ql/qldefines.hpp.cfg)

</details>



This document covers QuantLib's comprehensive documentation generation system, which uses Doxygen to create API reference documentation from source code comments and specialized documentation pages. The system includes custom styling, mathematical formula support, and automated build integration.

For information about the testing framework that validates code examples in documentation, see [Testing Framework](#5). For details about the CI/CD system that automates documentation builds, see [CI/CD System](#3.3).

## Architecture Overview

QuantLib's documentation system is built around Doxygen as the core documentation generator, with extensive customization for mathematical finance content and professional presentation.

```mermaid
graph TB
    subgraph "Input Sources"
        HPP["Header Files<br/>*.hpp"]
        DOCS["Documentation Pages<br/>*.docs"]
        EXAMPLES["Example Code<br/>Examples/*.cpp"]
        LICENSE["License Files<br/>LICENSE.TXT, Contributors.txt"]
    end

    subgraph "Configuration System"
        DOXYFILE["quantlib.doxy<br/>Main Doxygen Config"]
        MAKEFILE["Docs/Makefile.am<br/>Build Integration"]
        DEFINES["ql/qldefines.hpp<br/>Documentation Macros"]
    end

    subgraph "Styling & Templates"
        HEADER["quantlibheader.html<br/>Custom Header Template"]
        FOOTER["quantlibfooter.html<br/>Custom Footer Template"]
        CSS["quantlibextra.css<br/>Custom Styling"]
        IMAGES["images/<br/>Favicon, Graphics"]
    end

    subgraph "Processing Engine"
        DOXYGEN["Doxygen Processor<br/>Code Analysis & Generation"]
        MATHJAX["MathJax Integration<br/>Mathematical Formulas"]
        GRAPHVIZ["Graphviz Integration<br/>Class Diagrams"]
    end

    subgraph "Output"
        HTML["HTML Documentation<br/>html/ directory"]
        SEARCH["Search Index<br/>searchdata.xml"]
        DIAGRAMS["Class Diagrams<br/>*.png files"]
    end

    HPP --> DOXYGEN
    DOCS --> DOXYGEN
    EXAMPLES --> DOXYGEN
    LICENSE --> HTML

    DOXYFILE --> DOXYGEN
    DEFINES --> DOXYGEN
    MAKEFILE --> DOXYGEN

    HEADER --> DOXYGEN
    FOOTER --> DOXYGEN
    CSS --> HTML
    IMAGES --> HTML

    DOXYGEN --> HTML
    DOXYGEN --> SEARCH
    DOXYGEN --> DIAGRAMS

    MATHJAX --> HTML
    GRAPHVIZ --> DIAGRAMS
```

Sources: [Docs/quantlib.doxy:1-368](), [Docs/Makefile.am:1-41](), [ql/qldefines.hpp:1-222]()

## Doxygen Configuration System

The documentation system centers around a comprehensive Doxygen configuration that defines input processing, output generation, and customization options.

```mermaid
graph LR
    subgraph "Core Configuration"
        PROJECT["PROJECT_NAME: QuantLib<br/>PROJECT_BRIEF: quantitative finance<br/>PROJECT_NUMBER: ql_version"]
        INPUT["INPUT: ql_basepath/Docs/pages<br/>ql_basepath/ql"]
        PATTERNS["FILE_PATTERNS: *.docs, *.hpp, *.h<br/>EXCLUDE_PATTERNS: */all.hpp"]
    end

    subgraph "Documentation Features"
        ALIASES["ALIASES: warning, test, bug, deprecated"]
        MARKDOWN["MARKDOWN_SUPPORT: YES<br/>AUTOLINK_SUPPORT: YES"]
        MATH["USE_MATHJAX: YES<br/>MATHJAX_VERSION: MathJax_2"]
    end

    subgraph "Output Configuration"
        HTML_OUT["HTML_OUTPUT: html<br/>HTML_FILE_EXTENSION: .html"]
        SEARCH_EN["SEARCHENGINE: YES<br/>SERVER_BASED_SEARCH: NO"]
        DIAGRAMS["HAVE_DOT: YES<br/>CLASS_GRAPH: YES<br/>GRAPHICAL_HIERARCHY: YES"]
    end

    subgraph "Processing Options"
        EXTRACT["EXTRACT_ALL: NO<br/>HIDE_UNDOC_CLASSES: YES"]
        WARNINGS["WARNINGS: YES<br/>WARN_AS_ERROR: YES"]
        PREPROC["ENABLE_PREPROCESSING: YES<br/>PREDEFINED: __DOXYGEN__"]
    end

    PROJECT --> HTML_OUT
    INPUT --> EXTRACT
    PATTERNS --> PREPROC
    ALIASES --> MARKDOWN
    MARKDOWN --> MATH
    MATH --> SEARCH_EN
    SEARCH_EN --> DIAGRAMS
```

Sources: [Docs/quantlib.doxy:7-42](), [Docs/quantlib.doxy:125-141](), [Docs/quantlib.doxy:34-37]()

### Key Configuration Elements

| Configuration Group | Purpose | Key Settings |
|---------------------|---------|--------------|
| Project Settings | Basic project information | `PROJECT_NAME`, `PROJECT_BRIEF`, `PROJECT_NUMBER` |
| Input Processing | Source file handling | `INPUT`, `FILE_PATTERNS`, `RECURSIVE: YES` |
| Documentation Aliases | Special markup commands | `warning`, `test`, `bug`, `deprecated` |
| Mathematical Support | Formula rendering | `USE_MATHJAX: YES`, `MATHJAX_RELPATH` |
| Class Diagrams | Visual documentation | `HAVE_DOT: YES`, `CLASS_GRAPH: YES` |
| Search Integration | Documentation search | `SEARCHENGINE: YES`, `SEARCHDATA_FILE` |

Sources: [Docs/quantlib.doxy:34-37](), [Docs/quantlib.doxy:224-227](), [Docs/quantlib.doxy:329-364]()

## Build Process Integration

The documentation build process integrates with QuantLib's Autotools-based build system through specialized Makefile targets and dependency tracking.

```mermaid
flowchart TD
    START["make docs"] --> TIMESTAMP_CHECK{".time-stamp exists?"}
    
    TIMESTAMP_CHECK -->|No| COPY_FILES["Copy LICENSE.TXT, Contributors.txt"]
    TIMESTAMP_CHECK -->|Yes| CHECK_DEPS["Check Dependencies"]
    
    CHECK_DEPS --> DEPS_CHANGED{{"Dependencies Changed?"}}
    DEPS_CHANGED -->|Yes| COPY_FILES
    DEPS_CHANGED -->|No| DONE["Documentation Up-to-Date"]
    
    COPY_FILES --> PROCESS_CONFIG["sed: Replace ql_basepath, ql_version<br/>in quantlib.doxy"]
    PROCESS_CONFIG --> RUN_DOXYGEN["$(DOXYGEN) .quantlib.doxy"]
    
    RUN_DOXYGEN --> CLEANUP["Remove .quantlib.doxy<br/>Remove html/*.md5, html/*.map"]
    CLEANUP --> TOUCH_TIMESTAMP["touch .time-stamp"]
    TOUCH_TIMESTAMP --> DONE
    
    subgraph "Dependencies"
        CONFIG_DEPS["$(DOXYGEN_CONFIG)<br/>quantlib.doxy"]
        CUSTOM_DEPS["$(DOXYGEN_CUSTOM)<br/>CSS, HTML templates"]
        INPUT_DEPS["$(DOXYGEN_INPUT)<br/>*.hpp files, *.docs files"]
        LICENSE_DEP["../LICENSE.TXT"]
    end
    
    CONFIG_DEPS --> CHECK_DEPS
    CUSTOM_DEPS --> CHECK_DEPS
    INPUT_DEPS --> CHECK_DEPS
    LICENSE_DEP --> CHECK_DEPS
```

Sources: [Docs/Makefile.am:24-40](), [Docs/Makefile.am:8-11](), [Docs/Makefile.am:31-40]()

### Build System Components

The build process relies on several key components defined in the Makefile:

- **DOXYGEN_CONFIG**: `quantlib.doxy` - Main configuration file
- **DOXYGEN_CUSTOM**: Custom styling files (`quantlibextra.css`, `quantlibheader.html`, `quantlibfooter.html`)
- **DOXYGEN_INPUT**: Dynamically found `*.hpp` files and `*.docs` pages
- **BASEPATH**: Absolute path resolution for source file locations

Sources: [Docs/Makefile.am:8-13]()

## Customization and Styling System

QuantLib's documentation uses custom HTML templates and CSS to create a professional, branded appearance that integrates mathematical content effectively.

### HTML Template Structure

```mermaid
graph TB
    subgraph "quantlibheader.html"
        DOCTYPE["DOCTYPE html PUBLIC XHTML 1.0"]
        META["Meta Tags<br/>Content-Type, X-UA-Compatible, viewport"]
        TITLE_AREA["TITLEAREA<br/>Project name, number, brief"]
        BRANDING["QuantLib Branding<br/>Link to quantlib.org"]
        SEARCH_BOX["Search Integration<br/>$searchbox variable"]
    end

    subgraph "Content Area"
        DOXY_CONTENT["Doxygen Generated Content<br/>Classes, functions, documentation"]
    end

    subgraph "quantlibfooter.html"
        NAV_PATH["Navigation Path<br/>$navpath variable"]
        FOOTER_INFO["Generated by Doxygen<br/>$doxygenversion"]
    end

    DOCTYPE --> META
    META --> TITLE_AREA
    TITLE_AREA --> BRANDING
    BRANDING --> SEARCH_BOX
    SEARCH_BOX --> DOXY_CONTENT
    DOXY_CONTENT --> NAV_PATH
    NAV_PATH --> FOOTER_INFO
```

Sources: [Docs/quantlibheader.html:1-56](), [Docs/quantlibfooter.html:1-21]()

### Custom CSS Styling

The `quantlibextra.css` file provides custom styling focused on typography and branding:

| CSS Selector | Purpose | Key Properties |
|-------------|---------|----------------|
| `#projectname` | Main project title | `font-family: "Lato"`, `font-weight: 700`, `font-style: italic` |
| `#projectnumber` | Version information | `font-size: 60%`, `font-weight: 400` |
| `body, table, div, p, dl` | General content | `font: 300 16px/22px Lato,sans-serif` |
| `.title` | Section titles | `font-style: italic` |
| `table.directory` | File listings | `font: 400 16px "Lato",sans-serif` |

Sources: [Docs/quantlibextra.css:1-49]()

## Special Documentation Features

QuantLib's documentation system includes several specialized features for financial and mathematical content.

### Documentation Aliases

The system defines custom Doxygen aliases for common documentation patterns:

```cpp
// From ql/qldefines.hpp and quantlib.doxy
ALIASES = "warning=\xrefitem caveats \"Warning\" \"Caveats\"" \
          "test=\xrefitem test \"Tests\" \"Test Suite\"" \
          "bug=\xrefitem bug \"Bug\" \"Known Bugs\"" \
          "deprecated=\xrefitem deprecated \"Deprecated\" \"Deprecated Features\""
```

These aliases enable consistent documentation markup across the codebase:
- `\warning` - Highlights important caveats and warnings
- `\test` - Links to related test cases  
- `\bug` - Documents known issues
- `\deprecated` - Marks deprecated functionality

Sources: [Docs/quantlib.doxy:34-37]()

### Mathematical Formula Integration

The system integrates MathJax for rendering mathematical formulas directly in the documentation:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `USE_MATHJAX` | `YES` | Enable MathJax rendering |
| `MATHJAX_VERSION` | `MathJax_2` | Specify MathJax version |
| `MATHJAX_FORMAT` | `HTML-CSS` | Output format |
| `MATHJAX_RELPATH` | CDN URL | External MathJax source |
| `HTML_FORMULA_FORMAT` | `png` | Fallback format |

Sources: [Docs/quantlib.doxy:224-229]()

### Class Diagram Generation

The system generates class inheritance and collaboration diagrams using Graphviz:

```mermaid
graph LR
    subgraph "Diagram Configuration"
        HAVE_DOT["HAVE_DOT: YES"]
        CLASS_GRAPH["CLASS_GRAPH: YES"] 
        HIERARCHY["GRAPHICAL_HIERARCHY: YES"]
        COLLABORATION["COLLABORATION_GRAPH: NO"]
    end

    subgraph "Diagram Styling"
        COMMON_ATTR["DOT_COMMON_ATTR<br/>fontname=Helvetica,fontsize=10"]
        NODE_ATTR["DOT_NODE_ATTR<br/>shape=box,height=0.2,width=0.4"]
        EDGE_ATTR["DOT_EDGE_ATTR<br/>labelfontname=Helvetica"]
    end

    subgraph "Output Control"
        IMAGE_FORMAT["DOT_IMAGE_FORMAT: png"]
        MAX_NODES["DOT_GRAPH_MAX_NODES: 150"]
        MAX_DEPTH["MAX_DOT_GRAPH_DEPTH: 2"]
    end

    HAVE_DOT --> CLASS_GRAPH
    CLASS_GRAPH --> HIERARCHY
    HIERARCHY --> COMMON_ATTR
    COMMON_ATTR --> NODE_ATTR
    NODE_ATTR --> EDGE_ATTR
    EDGE_ATTR --> IMAGE_FORMAT
    IMAGE_FORMAT --> MAX_NODES
    MAX_NODES --> MAX_DEPTH
```

Sources: [Docs/quantlib.doxy:329-365]()

## Output Generation and Distribution

The documentation system generates multiple output formats and integrates with distribution mechanisms.

### Generated Output Structure

```mermaid
graph TB
    subgraph "HTML Output Directory"
        INDEX["index.html<br/>Main Documentation Page"]
        CLASSES["Class Documentation<br/>class*.html files"]
        FILES["File Documentation<br/>*.hpp.html files"]
        SEARCH["searchdata.xml<br/>Search Index"]
        ASSETS["CSS, JS, Images<br/>tabs.css, jquery.js, favicon.ico"]
    end

    subgraph "Optional Outputs"
        LATEX["LaTeX Output<br/>GENERATE_LATEX: NO"]
        XML["XML Output<br/>GENERATE_XML: NO"]
        MAN["Man Pages<br/>GENERATE_MAN: NO"]
        RTF["RTF Output<br/>GENERATE_RTF: NO"]
    end

    INDEX --> CLASSES
    CLASSES --> FILES
    FILES --> SEARCH
    SEARCH --> ASSETS

    style LATEX fill:#f9f9f9
    style XML fill:#f9f9f9
    style MAN fill:#f9f9f9
    style RTF fill:#f9f9f9
```

Sources: [Docs/quantlib.doxy:170-178](), [Docs/quantlib.doxy:240-297]()

### Distribution Integration

The documentation system integrates with multiple distribution mechanisms:

| Distribution Method | Configuration | Files Involved |
|-------------------|---------------|----------------|
| RPM Packaging | `QuantLib-docs` package | `QuantLib.spec.in` |
| Source Distribution | `dist-hook` target | `Docs/Makefile.am` |
| Web Deployment | HTML output | Generated `html/` directory |
| Development Builds | Local generation | `.time-stamp` dependency tracking |

The RPM specification includes a dedicated documentation package that installs the generated HTML documentation to the system documentation directory.

Sources: [QuantLib.spec.in:56-71](), [Docs/Makefile.am:17-22]()

---

# Page: Doxygen Configuration

# Doxygen Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/Makefile.am](Docs/Makefile.am)
- [Docs/quantlib.doxy](Docs/quantlib.doxy)
- [Docs/quantlibextra.css](Docs/quantlibextra.css)
- [Docs/quantlibfooter.html](Docs/quantlibfooter.html)
- [Docs/quantlibheader.html](Docs/quantlibheader.html)
- [QuantLib.spec.in](QuantLib.spec.in)
- [ql/experimental/credit/cdo.hpp](ql/experimental/credit/cdo.hpp)
- [ql/qldefines.hpp](ql/qldefines.hpp)
- [ql/qldefines.hpp.cfg](ql/qldefines.hpp.cfg)

</details>



This document details the Doxygen documentation generation system for QuantLib, including the main configuration file `quantlib.doxy`, custom HTML templates, CSS styling, build integration, and preprocessor handling. For information about the narrative documentation content, see [Documentation Pages](#7.2). For the overall documentation workflow within CI/CD, see [Validation and Analysis](#6.3).

## Purpose and Scope

Doxygen generates the reference documentation for QuantLib by extracting documentation from source code comments and creating a browsable HTML website. The configuration system controls which files are scanned, how output is formatted, and how the resulting documentation is customized with QuantLib branding and styling.

## Configuration File Structure

The primary Doxygen configuration file is `quantlib.doxy`, which uses Doxygen 1.14.0 format. The file contains 368 lines organized into logical sections that control all aspects of documentation generation.

```mermaid
graph TB
    subgraph "Configuration Sections"
        PROJECT["Project Metadata<br/>Lines 6-11<br/>PROJECT_NAME, PROJECT_NUMBER"]
        BUILD["Build Options<br/>Lines 65-106<br/>EXTRACT_*, HIDE_*, SORT_*"]
        INPUT["Input Configuration<br/>Lines 125-149<br/>INPUT, FILE_PATTERNS, EXCLUDE"]
        OUTPUT["Output Settings<br/>Lines 170-236<br/>HTML_*, GENERATE_HTML"]
        PREPROC["Preprocessor<br/>Lines 308-316<br/>MACRO_EXPANSION, PREDEFINED"]
        DIAGRAMS["Diagram Tools<br/>Lines 329-365<br/>HAVE_DOT, CLASS_GRAPH"]
    end
    
    CONFIG[quantlib.doxy]
    
    CONFIG --> PROJECT
    CONFIG --> BUILD
    CONFIG --> INPUT
    CONFIG --> OUTPUT
    CONFIG --> PREPROC
    CONFIG --> DIAGRAMS
    
    PROJECT --> |"ql_version placeholder"| VERSION_SUB[Version Substitution]
    PROJECT --> |"ql_basepath placeholder"| PATH_SUB[Path Substitution]
    
    INPUT --> |"Docs/pages/*.docs"| NARRATIVE[Narrative Pages]
    INPUT --> |"ql/**/*.hpp"| HEADERS[Header Files]
    
    OUTPUT --> TEMPLATE[Custom Templates]
    OUTPUT --> STYLING[Custom CSS]
```

**Sources:** [Docs/quantlib.doxy:1-368]()

### Project Configuration

The project metadata section defines basic information displayed in the generated documentation:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `DOXYFILE_ENCODING` | UTF-8 | Character encoding for config file |
| `PROJECT_NAME` | QuantLib | Main project title |
| `PROJECT_NUMBER` | ql_version | Version placeholder (substituted at build time) |
| `PROJECT_BRIEF` | "A free/open-source library for quantitative finance" | Tagline |
| `OUTPUT_LANGUAGE` | English | Documentation language |

The `PROJECT_NUMBER` uses the placeholder `ql_version`, which is replaced with the actual version number during the build process using `sed` substitution in the Makefile.

**Sources:** [Docs/quantlib.doxy:6-16]()

## Input Source Configuration

Doxygen scans two primary input locations to generate documentation:

```mermaid
graph LR
    INPUT[INPUT Configuration]
    
    PAGES["Docs/pages<br/>*.docs files"]
    HEADERS["ql/<br/>*.hpp, *.h files"]
    
    EXCLUDE1["ql/config.hpp"]
    EXCLUDE2["ql/config.msvc.hpp"]
    EXCLUDE_PATTERN["*/all.hpp"]
    
    INPUT --> PAGES
    INPUT --> HEADERS
    
    HEADERS -.excludes.-> EXCLUDE1
    HEADERS -.excludes.-> EXCLUDE2
    HEADERS -.excludes.-> EXCLUDE_PATTERN
    
    PAGES --> |"Narrative documentation"| DOXYGEN[Doxygen Parser]
    HEADERS --> |"API reference"| DOXYGEN
```

**Sources:** [Docs/quantlib.doxy:125-136]()

### Input Paths and Patterns

The input configuration specifies which files to process:

```
INPUT = ql_basepath/Docs//pages \
        ql_basepath/ql

FILE_PATTERNS = *.docs \
                *.hpp \
                *.h

RECURSIVE = YES
```

The `ql_basepath` placeholder is substituted with the actual source tree path during the build process.

**Sources:** [Docs/quantlib.doxy:125-132]()

### Exclusion Rules

Certain files are explicitly excluded from documentation generation:

| Excluded File | Reason |
|--------------|--------|
| `ql/config.hpp` | Auto-generated configuration (Autotools) |
| `ql/config.msvc.hpp` | Platform-specific configuration (Windows) |
| `*/all.hpp` | Aggregate headers (pattern exclusion) |

The aggregate headers are excluded because they simply include other headers and don't contain documentation themselves. Each module has an `all.hpp` file that includes all headers in that module.

**Sources:** [Docs/quantlib.doxy:133-136]()

### Example Path Configuration

Example code is included for reference in the documentation:

```
EXAMPLE_PATH = ql_basepath/Examples \
               .

EXAMPLE_PATTERNS = *.cpp

EXAMPLE_RECURSIVE = YES
```

This allows Doxygen to reference example code files when documentation uses the `\include` or `\dontinclude` commands.

**Sources:** [Docs/quantlib.doxy:138-141]()

## Build Option Configuration

The build-related options control what elements are extracted and how they are displayed in the generated documentation.

### Extraction Settings

| Option | Value | Effect |
|--------|-------|--------|
| `EXTRACT_ALL` | NO | Only extract documented entities |
| `EXTRACT_PRIVATE` | NO | Skip private members |
| `EXTRACT_STATIC` | NO | Skip static members |
| `HIDE_UNDOC_CLASSES` | YES | Hide classes without documentation |
| `HIDE_UNDOC_NAMESPACES` | YES | Hide undocumented namespaces |
| `HIDE_IN_BODY_DOCS` | YES | Ignore comments inside function bodies |

This configuration follows a documentation-only approach: undocumented code elements are not included in the output. This keeps the documentation focused and clean.

**Sources:** [Docs/quantlib.doxy:65-78]()

### Sorting and Organization

```
SORT_MEMBER_DOCS = NO
SORT_BRIEF_DOCS = NO
SORT_MEMBERS_CTORS_1ST = YES
SORT_GROUP_NAMES = YES
SORT_BY_SCOPE_NAME = YES
```

Members are not alphabetically sorted within a class, preserving the source code ordering which typically groups related functionality. Constructors are always placed first, and groups are sorted alphabetically.

**Sources:** [Docs/quantlib.doxy:88-92]()

### Special Lists Generation

```
GENERATE_TODOLIST = NO
GENERATE_TESTLIST = YES
GENERATE_BUGLIST = YES
GENERATE_DEPRECATEDLIST = YES
```

The configuration generates special pages for tests, bugs, and deprecated features, but not for TODO items. These special lists are populated using custom aliases.

**Sources:** [Docs/quantlib.doxy:94-97]()

### Custom Aliases

Four custom aliases are defined to create cross-references:

```
ALIASES = "warning=\xrefitem caveats \"Warning\" \"Caveats\"" \
          "test=\xrefitem test \"Tests\" \"Test Suite\"" \
          "bug=\xrefitem bug \"Bug\" \"Known Bugs\"" \
          "deprecated=\xrefitem deprecated \"Deprecated\" \"Deprecated Features\""
```

These can be used in source comments like `\warning` or `\bug` to automatically create entries in the corresponding special list pages.

**Sources:** [Docs/quantlib.doxy:34-37]()

## HTML Output Configuration

The HTML output is extensively customized with templates, stylesheets, and color schemes.

```mermaid
graph TB
    HTML_CONFIG["HTML Configuration<br/>Lines 170-236"]
    
    subgraph "Output Structure"
        HTML_OUTPUT["HTML_OUTPUT = html<br/>Output directory"]
        HTML_EXT["HTML_FILE_EXTENSION = .html"]
    end
    
    subgraph "Custom Templates"
        HEADER["HTML_HEADER<br/>quantlibheader.html"]
        FOOTER["HTML_FOOTER<br/>quantlibfooter.html"]
        STYLESHEET["HTML_EXTRA_STYLESHEET<br/>quantlibextra.css"]
        FAVICON["HTML_EXTRA_FILES<br/>images/favicon.ico"]
    end
    
    subgraph "Dynamic Features"
        MENUS["HTML_DYNAMIC_MENUS = YES"]
        SECTIONS["HTML_DYNAMIC_SECTIONS = YES"]
        FOLDING["HTML_CODE_FOLDING = YES"]
        CLIPBOARD["HTML_COPY_CLIPBOARD = YES"]
    end
    
    subgraph "Search & Math"
        SEARCH["SEARCHENGINE = YES"]
        MATHJAX["USE_MATHJAX = YES<br/>MathJax 2.7.5 CDN"]
    end
    
    HTML_CONFIG --> HTML_OUTPUT
    HTML_CONFIG --> HTML_EXT
    HTML_CONFIG --> HEADER
    HTML_CONFIG --> FOOTER
    HTML_CONFIG --> STYLESHEET
    HTML_CONFIG --> FAVICON
    HTML_CONFIG --> MENUS
    HTML_CONFIG --> SECTIONS
    HTML_CONFIG --> FOLDING
    HTML_CONFIG --> CLIPBOARD
    HTML_CONFIG --> SEARCH
    HTML_CONFIG --> MATHJAX
```

**Sources:** [Docs/quantlib.doxy:170-236]()

### Template Files

Three custom files control the HTML appearance:

1. **quantlibheader.html** - Custom page header with QuantLib branding
2. **quantlibfooter.html** - Custom page footer with Doxygen credit
3. **quantlibextra.css** - Additional CSS styling rules

The header template includes a custom title area with a link back to the QuantLib website:

```html
<div id="projectname">
    <a href="https://www.quantlib.org">QuantLib</a>: 
    a free/open-source library for quantitative finance
    <div id="projectnumber">Reference manual - version $projectnumber</div>
</div>
```

**Sources:** [Docs/quantlibheader.html:24-36](), [Docs/quantlibfooter.html:1-21]()

### Custom CSS Styling

The extra CSS file defines typography and styling for the documentation:

| CSS Target | Style | Purpose |
|-----------|-------|---------|
| `#projectname` | font-family: "Lato"; font-weight: 700; font-style: italic | Project title styling |
| `#projectnumber` | font-size: 60%; margin-top: 1em | Version number styling |
| `body, table, div, p, dl` | font: 300 16px/22px Lato | Main text font |
| `h1` | font-style: italic | Section headers |

The Lato font family is used throughout for a modern, professional appearance.

**Sources:** [Docs/quantlibextra.css:1-49]()

### Color Scheme

```
HTML_COLORSTYLE = AUTO_LIGHT
HTML_COLORSTYLE_HUE = 220
HTML_COLORSTYLE_SAT = 100
HTML_COLORSTYLE_GAMMA = 80
```

The documentation uses an automatic light color scheme with blue tones (hue 220), full saturation, and 80% gamma for optimal readability.

**Sources:** [Docs/quantlib.doxy:178-181]()

### Mathematical Formula Rendering

MathJax is enabled for rendering LaTeX mathematical formulas in the documentation:

```
USE_MATHJAX = YES
MATHJAX_VERSION = MathJax_2
MATHJAX_FORMAT = HTML-CSS
MATHJAX_RELPATH = https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.5/
```

This allows mathematical notation to be embedded in documentation comments using LaTeX syntax, which is essential for a quantitative finance library.

**Sources:** [Docs/quantlib.doxy:224-227]()

## Diagram Generation Configuration

Doxygen uses Graphviz's `dot` tool to generate inheritance diagrams and other visual representations.

```mermaid
graph LR
    DOT_CONFIG["Diagram Configuration<br/>Lines 329-365"]
    
    HAVE_DOT["HAVE_DOT = YES<br/>Enable Graphviz"]
    
    CLASS_GRAPH["CLASS_GRAPH = YES<br/>Inheritance diagrams"]
    HIERARCHY["GRAPHICAL_HIERARCHY = YES<br/>Class hierarchy tree"]
    
    DISABLED_COLLAB["COLLABORATION_GRAPH = NO"]
    DISABLED_INCLUDE["INCLUDE_GRAPH = NO"]
    DISABLED_CALL["CALL_GRAPH = NO"]
    
    DOT_CONFIG --> HAVE_DOT
    
    HAVE_DOT --> CLASS_GRAPH
    HAVE_DOT --> HIERARCHY
    HAVE_DOT --> DISABLED_COLLAB
    HAVE_DOT --> DISABLED_INCLUDE
    HAVE_DOT --> DISABLED_CALL
    
    CLASS_GRAPH --> |"For each class"| INHERITANCE[Inheritance Diagram]
    HIERARCHY --> |"Global view"| TREE[Class Hierarchy]
```

**Sources:** [Docs/quantlib.doxy:329-365]()

### Enabled Diagrams

Only two diagram types are enabled:

| Diagram Type | Option | Purpose |
|--------------|--------|---------|
| Class graphs | `CLASS_GRAPH = YES` | Show inheritance relationships for each class |
| Graphical hierarchy | `GRAPHICAL_HIERARCHY = YES` | Overall class hierarchy tree view |

### Disabled Diagrams

Several computationally expensive diagram types are disabled:

- `COLLABORATION_GRAPH = NO` - Member dependency graphs
- `INCLUDE_GRAPH = NO` - Header inclusion dependencies
- `CALL_GRAPH = NO` - Function call graphs
- `CALLER_GRAPH = NO` - Reverse call graphs

These are disabled to reduce documentation generation time and keep output size manageable.

**Sources:** [Docs/quantlib.doxy:336-347]()

### Graphviz Styling

```
DOT_COMMON_ATTR = "fontname=Helvetica,fontsize=10"
DOT_EDGE_ATTR = "labelfontname=Helvetica,labelfontsize=10"
DOT_NODE_ATTR = "shape=box,height=0.2,width=0.4"
```

All diagrams use Helvetica font and box-shaped nodes for consistency with the overall documentation style.

**Sources:** [Docs/quantlib.doxy:331-333]()

### Diagram Size Limits

```
DOT_GRAPH_MAX_NODES = 150
MAX_DOT_GRAPH_DEPTH = 2
```

Graphs are limited to 150 nodes and 2 levels of depth to prevent overly complex diagrams that would be difficult to read.

**Sources:** [Docs/quantlib.doxy:361-362]()

## Preprocessor Configuration

Doxygen's preprocessor handles C++ macros and conditional compilation directives during documentation extraction.

```mermaid
graph TB
    PREPROC["Preprocessor Configuration"]
    
    ENABLE["ENABLE_PREPROCESSING = YES<br/>Process macros"]
    EXPAND["MACRO_EXPANSION = YES<br/>Expand macro definitions"]
    EXPAND_PREDEF["EXPAND_ONLY_PREDEF = NO<br/>Expand all macros"]
    
    PREDEFINED["PREDEFINED = __DOXYGEN__<br/>Doxygen-specific macro"]
    
    SKIP_FUNC["SKIP_FUNCTION_MACROS = YES<br/>Ignore function-like macros"]
    
    PREPROC --> ENABLE
    ENABLE --> EXPAND
    EXPAND --> EXPAND_PREDEF
    
    PREPROC --> PREDEFINED
    PREPROC --> SKIP_FUNC
    
    PREDEFINED --> |"Conditional compilation"| SOURCE_CODE["#ifdef __DOXYGEN__<br/>in ql/qldefines.hpp"]
```

**Sources:** [Docs/quantlib.doxy:308-316]()

### Key Preprocessor Settings

| Option | Value | Effect |
|--------|-------|--------|
| `ENABLE_PREPROCESSING` | YES | Enable C preprocessor |
| `MACRO_EXPANSION` | YES | Expand macros before documentation extraction |
| `EXPAND_ONLY_PREDEF` | NO | Expand all macros, not just predefined ones |
| `PREDEFINED` | `__DOXYGEN__` | Define special macro for Doxygen builds |
| `SKIP_FUNCTION_MACROS` | YES | Don't document function-like macros |

### Special Doxygen Macro

The `__DOXYGEN__` macro is predefined during documentation generation. This allows conditional compilation in source files:

```cpp
#ifdef __DOXYGEN__
    // Documentation-only code or simplified declarations
#endif
```

This macro can be used to provide simplified documentation for complex template code or platform-specific implementations.

**Sources:** [Docs/quantlib.doxy:314](), [ql/qldefines.hpp:1-223]()

## Warning and Error Configuration

Doxygen's warning system is configured to be strict but focused:

```
QUIET = YES
WARNINGS = YES
WARN_IF_UNDOCUMENTED = NO
WARN_IF_DOC_ERROR = YES
WARN_IF_INCOMPLETE_DOC = NO
WARN_NO_PARAMDOC = NO
WARN_IF_UNDOC_ENUM_VAL = NO
WARN_AS_ERROR = YES
```

The key aspect is `WARN_AS_ERROR = YES`, which treats warnings as errors and fails the build if documentation has errors. However, missing documentation (`WARN_IF_UNDOCUMENTED = NO`) doesn't generate warnings since the `EXTRACT_ALL = NO` setting already filters undocumented items.

**Sources:** [Docs/quantlib.doxy:110-121]()

### Warning Format

```
WARN_FORMAT = "$file:$line: $text"
WARN_LINE_FORMAT = "at line $line of file $file"
```

Warnings are formatted to be compatible with compiler error messages, making them easy to identify in CI/CD logs.

**Sources:** [Docs/quantlib.doxy:119-120]()

## Build System Integration

The documentation build is integrated into both Autotools and CMake build systems through the Makefile in the `Docs/` directory.

```mermaid
graph TB
    subgraph "Build Process Flow"
        MAKEFILE["Docs/Makefile.am<br/>Build rules"]
        
        TARGET_DOCS["make docs<br/>Build target"]
        TARGET_CLEAN["make clean-local<br/>Clean target"]
        TARGET_DIST["make dist-hook<br/>Distribution target"]
    end
    
    subgraph "Input Files"
        CONFIG["quantlib.doxy"]
        TEMPLATES["quantlib*.html<br/>quantlibextra.css"]
        SOURCE["ql/**/*.hpp<br/>pages/*.docs"]
        LICENSE["LICENSE.TXT<br/>Contributors.txt"]
    end
    
    subgraph "Build Steps"
        COPY_FILES["Copy LICENSE.TXT<br/>Contributors.txt"]
        SUBSTITUTE["sed substitution<br/>ql_basepath → actual path<br/>ql_version → version number"]
        RUN_DOXYGEN["doxygen .quantlib.doxy<br/>Generate HTML"]
        CLEANUP["Remove .md5, .map files<br/>Remove temp config"]
    end
    
    subgraph "Output"
        HTML_DIR["html/<br/>Generated documentation"]
        TIMESTAMP[".time-stamp<br/>Build marker"]
    end
    
    TARGET_DOCS --> COPY_FILES
    CONFIG --> SUBSTITUTE
    TEMPLATES --> SUBSTITUTE
    SOURCE --> RUN_DOXYGEN
    LICENSE --> COPY_FILES
    
    COPY_FILES --> SUBSTITUTE
    SUBSTITUTE --> RUN_DOXYGEN
    RUN_DOXYGEN --> CLEANUP
    CLEANUP --> HTML_DIR
    CLEANUP --> TIMESTAMP
    
    TARGET_CLEAN -.removes.-> HTML_DIR
    TARGET_CLEAN -.removes.-> TIMESTAMP
    
    TARGET_DIST --> |"Creates distribution"| DIST_PAGES["$(distdir)/pages"]
    TARGET_DIST --> |"Creates distribution"| DIST_IMAGES["$(distdir)/images"]
```

**Sources:** [Docs/Makefile.am:1-41]()

### Make Targets

The Makefile defines several targets for documentation management:

| Target | Purpose | Actions |
|--------|---------|---------|
| `docs` | Generate documentation | Copy files, substitute placeholders, run Doxygen |
| `clean-local` | Remove generated files | Delete `html/` directory and `.time-stamp` |
| `dist-hook` | Prepare distribution | Copy pages and images to distribution directory |

### Build Process Details

The documentation build process (`.time-stamp` target) performs these steps:

1. **Copy Support Files**
   ```makefile
   cp -p ${top_srcdir}/LICENSE.TXT ${top_srcdir}/Contributors.txt .
   ```
   Copies license and contributor files to the current directory for inclusion in documentation.

2. **Substitute Placeholders**
   ```makefile
   $(SED) -e "s|ql_basepath|${BASEPATH}/|" \
          -e "s|ql_version|$(VERSION)|" \
          ${srcdir}/quantlib.doxy > .quantlib.doxy
   ```
   Uses `sed` to replace `ql_basepath` with the actual source directory path and `ql_version` with the version number.

3. **Run Doxygen**
   ```makefile
   $(DOXYGEN) .quantlib.doxy
   ```
   Executes Doxygen with the processed configuration file.

4. **Cleanup Artifacts**
   ```makefile
   rm -f .quantlib.doxy
   rm -f html/*.md5
   rm -f html/*.map
   ```
   Removes temporary files and Doxygen-generated metadata files.

5. **Create Timestamp**
   ```makefile
   touch .time-stamp
   ```
   Creates a marker file to track when documentation was last built.

**Sources:** [Docs/Makefile.am:31-40]()

### Dependency Tracking

The `.time-stamp` target depends on all relevant input files:

```makefile
DOXYGEN_CONFIG := quantlib.doxy
DOXYGEN_CUSTOM := quantlibextra.css quantlibheader.html quantlibfooter.html
DOXYGEN_INPUT := $(shell find ${top_srcdir} -name *.hpp) \
                 $(wildcard pages/*.docs)

.time-stamp: $(DOXYGEN_CONFIG) $(DOXYGEN_CUSTOM) $(DOXYGEN_INPUT) ../LICENSE.TXT
```

This ensures documentation is regenerated whenever any configuration file, template, header file, or documentation page changes.

**Sources:** [Docs/Makefile.am:8-11](), [Docs/Makefile.am:31]()

### Distribution Packaging

The `dist-hook` target prepares documentation source files for inclusion in source distributions:

```makefile
dist-hook:
	mkdir -p $(distdir)/pages $(distdir)/images
	cp -p $(srcdir)/pages/*.docs $(distdir)/pages
	cp -p $(srcdir)/images/*.jpg \
	      $(srcdir)/images/*.ico \
	      $(distdir)/images
```

This ensures that narrative documentation pages and image assets are included in tarball releases.

**Sources:** [Docs/Makefile.am:17-22]()

## Integration with RPM Packaging

The Doxygen configuration is also integrated into the RPM package specification for generating binary packages.

```mermaid
graph LR
    SPEC["QuantLib.spec.in<br/>RPM specification"]
    
    DOCS_PKG["QuantLib-docs<br/>Documentation package"]
    
    BUILD_REQUIRES["BuildRequires:<br/>doxygen ≥ 1.3<br/>graphviz"]
    
    BUILD_STEP["Build step:<br/>cd Docs<br/>make docs"]
    
    INSTALL_STEP["Install step:<br/>cp -pr Docs/html<br/>to docdir"]
    
    SPEC --> DOCS_PKG
    SPEC --> BUILD_REQUIRES
    
    BUILD_REQUIRES --> BUILD_STEP
    BUILD_STEP --> INSTALL_STEP
    INSTALL_STEP --> DOCS_PKG
```

**Sources:** [QuantLib.spec.in:56-96]()

### Documentation Package

The RPM specification defines a separate `QuantLib-docs` package:

```spec
%package docs
Summary: The documentations for QuantLib.
Group: Documentation
Requires: QuantLib = %{version}
BuildRequires: doxygen >= 1.3, graphviz
```

This package requires Doxygen 1.3 or higher and Graphviz for diagram generation during the build process.

### Build and Installation

The documentation is built as part of the RPM build:

```spec
%build
...
# make documentations
cd Docs
make docs

%install
...
cp -pr Docs/html %{buildroot}%{docdir}
rm -f %{buildroot}%{docdir}/html/*.dot
```

The generated HTML is copied to the documentation directory, and Graphviz `.dot` source files are removed from the installed package.

**Sources:** [QuantLib.spec.in:75-97]()

## Output Formats

While HTML is the primary output format, the configuration file includes settings for multiple output formats, though most are disabled:

| Format | Enabled | Purpose |
|--------|---------|---------|
| HTML | YES | Web-based reference documentation |
| LaTeX | NO | PDF generation (disabled) |
| RTF | NO | Rich text format (disabled) |
| Man pages | NO | Unix manual pages (disabled) |
| XML | NO | Structured output for post-processing (disabled) |

Only HTML generation is enabled to reduce build time and storage requirements. If PDF documentation is needed, the LaTeX output can be enabled and processed with `pdflatex`.

**Sources:** [Docs/quantlib.doxy:240-297]()

## Summary

The Doxygen configuration system provides comprehensive control over documentation generation:

- **Input scanning** processes header files from the `ql/` directory tree and narrative pages from `Docs/pages/`
- **Build options** extract only documented entities, hiding undocumented code
- **HTML customization** uses custom templates, CSS, and MathJax for professional appearance
- **Diagram generation** creates class inheritance diagrams with controlled complexity
- **Preprocessor handling** expands macros and supports conditional documentation
- **Build integration** connects to Autotools, CMake, and RPM packaging systems
- **Warning enforcement** treats documentation errors as build failures

The configuration supports the generation of API reference documentation from approximately 700+ header files while maintaining reasonable build times and output quality.

**Sources:** [Docs/quantlib.doxy:1-368](), [Docs/Makefile.am:1-41](), [Docs/quantlibheader.html:1-56](), [Docs/quantlibfooter.html:1-21](), [Docs/quantlibextra.css:1-49]()

---

# Page: Documentation Pages

# Documentation Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/Makefile.am](Docs/Makefile.am)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [Docs/quantlib.doxy](Docs/quantlib.doxy)
- [Docs/quantlibextra.css](Docs/quantlibextra.css)
- [Docs/quantlibfooter.html](Docs/quantlibfooter.html)
- [Docs/quantlibheader.html](Docs/quantlibheader.html)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [QuantLib.spec.in](QuantLib.spec.in)
- [ql/experimental/credit/cdo.hpp](ql/experimental/credit/cdo.hpp)
- [ql/qldefines.hpp](ql/qldefines.hpp)
- [ql/qldefines.hpp.cfg](ql/qldefines.hpp.cfg)

</details>



## Purpose and Scope

This page documents the narrative documentation files (`.docs`) that provide high-level conceptual explanations of QuantLib's frameworks and systems. These files are written in Doxygen comment format and generate dedicated documentation pages that complement the API reference with mathematical backgrounds, usage patterns, and framework overviews.

For information about the Doxygen configuration that processes these files, see [Doxygen Configuration](#7.1). For information about project metadata and versioning, see [Project Metadata and History](#8).

## Overview

Documentation pages are located in [Docs/pages/]() and serve as entry points for understanding QuantLib's major subsystems. Unlike inline code documentation, these `.docs` files provide standalone narrative content with mathematical formulas, conceptual explanations, and cross-references to related code components.

**Sources:** [Docs/quantlib.doxy:125-131](), [Docs/Makefile.am:10-11]()

## File Structure and Format

### Doxygen Comment Syntax

All `.docs` files follow a consistent structure with three main components:

1. **Copyright Header**: Standard QuantLib copyright notice and BSD license reference
2. **Doxygen Command**: Either `\page` (for standalone pages) or `\defgroup` (for API groupings)
3. **Content**: Narrative text with LaTeX mathematical formulas and code references

Example structure from [Docs/pages/mcarlo.docs:1-25]():

```cpp
/*
 Copyright (C) ...
 
 This file is part of QuantLib...
*/

/*! \defgroup mcarlo Monte Carlo framework

    This framework (corresponding to the ql/methods/montecarlo directory)
    contains basic building blocks for Monte Carlo simulations.
*/
```

**Sources:** [Docs/pages/mcarlo.docs:1-25](), [Docs/pages/fixedincome.docs:1-103](), [Docs/pages/index.docs:1-42]()

### Page vs. Group Commands

The documentation uses two Doxygen commands:

| Command | Purpose | Example |
|---------|---------|---------|
| `\page` | Creates standalone documentation page | `\page license QuantLib License` |
| `\defgroup` | Creates grouping for API classes/functions | `\defgroup mcarlo Monte Carlo framework` |

Groups created with `\defgroup` can have source files assigned to them using `\ingroup` in the actual headers, linking narrative documentation to code entities.

**Sources:** [Docs/pages/license.docs:2](), [Docs/pages/mcarlo.docs:19]()

## Documentation Page Catalog

### Framework Documentation Pages

```mermaid
graph TB
    subgraph "Numerical Methods"
        MCARLO["mcarlo.docs<br/>\defgroup mcarlo<br/>Monte Carlo framework"]
        FINDIFF["findiff.docs<br/>\defgroup findiff<br/>Finite-differences framework"]
        LATTICES["lattices.docs<br/>\defgroup lattices<br/>Lattice methods"]
    end
    
    subgraph "Financial Models"
        SHORTRATE["fixedincome.docs<br/>\defgroup shortrate<br/>Short-rate modeling"]
        INSTRUMENTS["instruments.docs<br/>\defgroup instruments<br/>Financial instruments"]
        PROCESSES["processes.docs<br/>\defgroup processes<br/>Stochastic processes"]
    end
    
    subgraph "Mathematical Tools"
        MATH["math.docs<br/>\defgroup math<br/>Math tools"]
        DATETIME["datetime.docs<br/>\defgroup datetime<br/>Date and time"]
    end
    
    MCARLO -.ingroup.-> MATH
    FINDIFF -.ingroup.-> MATH
    SHORTRATE -.uses.-> LATTICES
    SHORTRATE -.uses.-> PROCESSES
    INSTRUMENTS -.uses.-> DATETIME
```

**Numerical Methods Documentation**

- **mcarlo.docs**: Monte Carlo framework basics ([Docs/pages/mcarlo.docs:19-24]())
  - Directory: `ql/methods/montecarlo`
  - Defines `\defgroup mcarlo`
  
- **findiff.docs**: Finite-differences framework ([Docs/pages/findiff.docs:19-24]())
  - Directory: `ql/methods/finitedifferences`
  - Defines `\defgroup findiff`

- **lattices.docs**: Lattice methods including binomial and trinomial trees ([Docs/pages/lattices.docs:19-96]())
  - Directory: `ql/methods/lattices`
  - Defines `\defgroup lattices`
  - Contains detailed mathematical formulas for tree construction
  - Documents `QuantLib::Lattice`, `QuantLib::Tree`, `QuantLib::TrinomialTree`
  - Explains `QuantLib::DiscretizedAsset` pricing framework

**Sources:** [Docs/pages/mcarlo.docs:1-25](), [Docs/pages/findiff.docs:1-25](), [Docs/pages/lattices.docs:1-96]()

### Financial Models Documentation

The short-rate modeling documentation provides extensive detail on term structure models:

**fixedincome.docs** ([Docs/pages/fixedincome.docs:19-103]()) documents:
- `\defgroup shortrate` for short-rate modeling framework
- Directory: `ql/models/shortrate`
- Single-factor models: `HullWhite`, `BlackKarasinski`, extended CIR
- Two-factor models
- `QuantLib::CalibrationHelper`, `QuantLib::CapHelper`, `QuantLib::SwaptionHelper`
- Tree-based pricers: `QuantLib::TreeCapFloor`, `QuantLib::TreeSwaption`
- Analytical pricers: `QuantLib::AnalyticalCapFloor`, `QuantLib::JamshidianSwaption`

Mathematical formulas included:
- Hull & White: `dr_t = (θ(t) - α(t) r_t)dt + σ(t) dW_t`
- Black-Karasinski: `d ln(r_t) = (θ(t) - α ln(r_t))dt + σ dW_t`
- Extended CIR: `dr_t = (θ(t) - k r_t)dt + σ √(r_t) dW_t`

**Sources:** [Docs/pages/fixedincome.docs:19-103](), [Docs/pages/instruments.docs:19-21](), [Docs/pages/processes.docs:19-26]()

### Mathematical Tools Documentation

**math.docs** ([Docs/pages/math.docs:19-52]()) defines multiple subgroups:
- `\defgroup math` - Main math tools grouping
- `\defgroup interpolations` - 1-D interpolations and traits
- `\defgroup solvers` - One-dimensional solvers (references `QuantLib::Solver1D`)
- `\defgroup optimizers` - Multi-dimensional optimization (references `QuantLib::CostFunction`)

**datetime.docs** ([Docs/pages/datetime.docs:20-56]()) defines:
- `\defgroup datetime` - Date and time calculations
- `\defgroup calendars` - Calendar implementations (`QuantLib::Calendar`)
- `\defgroup daycounters` - Day counting conventions (`QuantLib::DayCounter`)

**Sources:** [Docs/pages/math.docs:1-52](), [Docs/pages/datetime.docs:1-57]()

### Project Information Pages

```mermaid
graph LR
    INDEX["index.docs<br/>\mainpage Introduction"]
    LICENSE["license.docs<br/>\page license"]
    AUTHORS["authors.docs<br/>\page group Contributors"]
    HISTORY["history.docs<br/>\page history"]
    RESOURCES["resources.docs<br/>\page resources"]
    
    INDEX --> LICENSE
    INDEX --> AUTHORS
    INDEX --> RESOURCES
    LICENSE -.verbinclude.-> LICENSETXT["LICENSE.TXT"]
    AUTHORS -.htmlinclude.-> CONTRIBUTORSTXT["Contributors.txt"]
    HISTORY -.links to.-> GITHUB["GitHub Releases"]
```

**index.docs** - Main page ([Docs/pages/index.docs:19-41]()):
- Uses `\mainpage Introduction` command
- Provides project overview and disclaimer
- References license and states OSI certification
- **Key entities**: Links to `https://www.quantlib.org/`

**license.docs** - License page ([Docs/pages/license.docs:2-29]()):
- Uses `\page license QuantLib License`
- Includes `LICENSE.TXT` via `\verbinclude` directive
- Explains modified BSD license, GPL compatibility
- Lists external code attributions (Peter Jäckel, University of Chicago, Stephen Joe and Frances Kuo)

**authors.docs** - Contributors page ([Docs/pages/authors.docs:20-23]()):
- Uses `\page group Contributors`
- Includes `Contributors.txt` via `\htmlinclude` directive
- Dynamically updated with contributor list

**history.docs** - Version history ([Docs/pages/history.docs:18-23]()):
- Uses `\page history Version history`
- Links to GitHub releases: `https://github.com/lballabio/QuantLib/releases`

**resources.docs** - Additional resources ([Docs/pages/resources.docs:19-37]()):
- Uses `\page resources Additional resources`
- Links to QuantLib website sections: docs, mailing lists, style guidelines, GitHub issues/PRs

**Sources:** [Docs/pages/index.docs:19-41](), [Docs/pages/license.docs:2-29](), [Docs/pages/authors.docs:20-23](), [Docs/pages/history.docs:18-23](), [Docs/pages/resources.docs:19-37]()

## Integration with Build System

### Makefile Integration

```mermaid
graph TB
    MAKEFILE["Docs/Makefile.am"]
    DOXYINPUT["DOXYGEN_INPUT variable"]
    TIMESTAMP[".time-stamp target"]
    DOCS["docs target"]
    
    MAKEFILE --> DOXYINPUT
    MAKEFILE --> TIMESTAMP
    MAKEFILE --> DOCS
    
    DOXYINPUT --> FINDCMD["find ${top_srcdir} -name *.hpp"]
    DOXYINPUT --> WILDCMD["wildcard pages/*.docs"]
    
    TIMESTAMP --> SEDCMD["sed: replace ql_basepath, ql_version"]
    TIMESTAMP --> DOXYGEN["doxygen .quantlib.doxy"]
    TIMESTAMP --> COPYLICENSE["cp LICENSE.TXT Contributors.txt"]
    
    DOCS --> TIMESTAMP
```

The build process ([Docs/Makefile.am:10-40]()):

1. **Input Discovery**: `DOXYGEN_INPUT` variable collects all `.hpp` files and `.docs` files
2. **Preprocessing**: `sed` replaces `ql_basepath` with actual directory path and `ql_version` with version number
3. **License Copying**: `LICENSE.TXT` and `Contributors.txt` copied to Docs directory
4. **Doxygen Execution**: Generates HTML from processed configuration
5. **Cleanup**: Removes `.md5` and `.map` files from output

**Sources:** [Docs/Makefile.am:1-41]()

### Doxygen Configuration

The `.docs` files are processed according to [Docs/quantlib.doxy:125-141]():

```
INPUT = ql_basepath/Docs//pages \
        ql_basepath/ql
FILE_PATTERNS = *.docs \
                *.hpp \
                *.h
EXAMPLE_PATH = ql_basepath/Examples
```

This configuration:
- Scans `Docs/pages/` for `.docs` files
- Scans `ql/` for header files with inline documentation
- Links example code from `Examples/` directory
- Excludes `all.hpp` aggregate headers via `EXCLUDE_PATTERNS`

**Sources:** [Docs/quantlib.doxy:125-141]()

## Content Authoring Guidelines

### Mathematical Formulas

Documentation pages extensively use LaTeX for mathematical notation. From [Docs/pages/fixedincome.docs:26-28]():

```cpp
/*! \f[ 
    dx_i = \mu(t,x_i) dt + \sigma(t,x_i) dW_t 
\f] */
```

Supports:
- Inline math: `\f$ expression \f$`
- Display math: `\f[ expression \f]`
- Complex arrays and cases using LaTeX syntax

### Cross-References

Pages reference code entities using qualified names:
- Classes: `QuantLib::ClassName`
- Namespaces: `QuantLib::`
- Directory paths: `ql/methods/montecarlo`

Example from [Docs/pages/lattices.docs:24]():
```cpp
/*! A lattice, i.e. an instance of the abstract class
    QuantLib::Lattice, relies on one or several trees... */
```

### Linking to Other Documentation

Documentation uses Doxygen link commands:
- `\ref pagename` for page references
- `\ref classname` for class references
- `\section` and `\subsection` for internal structure

**Sources:** [Docs/pages/fixedincome.docs:24-103](), [Docs/pages/lattices.docs:19-96]()

## Special Content Inclusion

### Verbatim File Inclusion

The license page demonstrates verbatim inclusion ([Docs/pages/license.docs:4]()):

```cpp
/*! \page license QuantLib License

\verbinclude LICENSE.TXT
*/
```

This includes the entire [LICENSE.TXT]() file with copyright holders listed at [LICENSE.TXT:2-181]().

### HTML File Inclusion

The contributors page uses HTML inclusion ([Docs/pages/authors.docs:22]()):

```cpp
/*! \page group Contributors

\htmlinclude Contributors.txt
*/
```

This embeds the contributors list from [Contributors.txt:1-336]() containing 300+ contributor names.

**Sources:** [Docs/pages/license.docs:2-5](), [Docs/pages/authors.docs:20-24](), [LICENSE.TXT:2-181](), [Contributors.txt:1-336]()

## Maintenance and Updates

### Automated Updates

Several documentation files are automatically maintained:

1. **Contributors List**: Updated by automated workflow copying [LICENSE.TXT:2-181]() to [Contributors.txt]()
2. **Copyright Headers**: License URL updates via automated PR ([ChangeLog.txt:238-243]())
3. **Version Numbers**: Substituted during build via `sed` ([Docs/Makefile.am:33-35]())

### Manual Content

Framework documentation pages require manual updates when:
- New mathematical models are added
- API changes affect usage patterns
- New subsystems are introduced

Example recent addition: The CDO pricing documentation could be added as a new `.docs` file documenting [ql/experimental/credit/cdo.hpp:36-182]() with its mathematical formulas.

**Sources:** [ChangeLog.txt:238-243](), [Docs/Makefile.am:31-40](), [ql/experimental/credit/cdo.hpp:36-96]()

## HTML Output Customization

### Header and Footer Templates

Documentation pages use custom HTML templates:

- **Header**: [Docs/quantlibheader.html:1-56]() defines branding and navigation
  - Project name linked to `https://www.quantlib.org`
  - Version number displayed as "Reference manual - version $projectnumber"
  - Custom fonts: Lato font family

- **Footer**: [Docs/quantlibfooter.html:1-21]() provides consistent page footers
  - Doxygen attribution
  - Navigation path for tree view

### CSS Styling

Custom styles in [Docs/quantlibextra.css:1-49]():

```css
#projectname, #projectname a {
    font-family: "Lato", sans-serif;
    font-weight: 700;
    font-style: italic;
}

body, table, div, p, dl {
    font: 300 16px/22px Lato,sans-serif;
}
```

Applies consistent typography across all generated pages.

**Sources:** [Docs/quantlibheader.html:1-56](), [Docs/quantlibfooter.html:1-21](), [Docs/quantlibextra.css:1-49](), [Docs/quantlib.doxy:173-176]()

## RPM Package Documentation

The RPM spec file defines documentation packaging ([QuantLib.spec.in:56-71]()):

```
%package docs
Summary: The documentations for QuantLib.
Requires: QuantLib = %{version}
BuildRequires: doxygen >= 1.3, graphviz

%description docs
This package contains documentation files generated from 
the source code of QuantLib.
```

Installation includes:
- HTML documentation from `Docs/html/`
- `LICENSE.TXT`, `ChangeLog.txt`, `Readme.txt`, `News.txt`
- `Contributors.txt`
- Example programs from `Examples/`

**Sources:** [QuantLib.spec.in:56-97]()

---

# Page: Project Metadata and History

# Project Metadata and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



This page documents QuantLib's versioning system, licensing, contributor tracking, and release management processes. These metadata systems ensure consistent version identification across build systems, maintain proper attribution to contributors, and automate the release workflow.

For information about building the library with different configurations, see [Configuration Options](#4.2). For details about the CI/CD automation that validates releases, see [CI/CD Infrastructure](#6).

---

## Version Management System

QuantLib uses a three-component version number in the format `MAJOR.MINOR.PATCH` (e.g., `1.42.0`). During development, the version string includes a `-dev` suffix (e.g., `1.42-dev`). Release candidates append `-rc` (e.g., `1.41-rc`).

### Version Number Storage Locations

Version information must be manually synchronized across three primary files:

```mermaid
graph TB
    subgraph "Version Definition Files"
        CONFIGURE["configure.ac<br/>AC_INIT macro<br/>Line 2"]
        VERSION_HPP["ql/version.hpp<br/>QL_VERSION macro<br/>Line 35"]
        CMAKE["CMakeLists.txt<br/>QUANTLIB_VERSION_*<br/>Lines 7-10"]
    end
    
    subgraph "Generated Files"
        PKGCONFIG["quantlib.pc<br/>pkg-config metadata"]
        CONFIG_HPP["ql/config.hpp<br/>PACKAGE_VERSION"]
        QLDEFINES["ql/qldefines.hpp<br/>QL_HEX_VERSION"]
    end
    
    subgraph "Documentation"
        NEWS["News.md<br/>Release notes"]
        CHANGELOG["ChangeLog.txt<br/>Git commit log"]
    end
    
    CONFIGURE -->|"./autogen.sh<br/>./configure"| PKGCONFIG
    CONFIGURE -->|"./autogen.sh<br/>./configure"| CONFIG_HPP
    CMAKE -->|"cmake configure"| CONFIG_HPP
    CMAKE -->|"cmake configure"| QLDEFINES
    VERSION_HPP -.documents.-> NEWS
    
    style CONFIGURE fill:#e1f5ff
    style VERSION_HPP fill:#e1f5ff
    style CMAKE fill:#e1f5ff
```

**Version Number Components:**

| Component | File | Macro/Variable | Example Value |
|-----------|------|----------------|---------------|
| String | [configure.ac:2]() | `AC_INIT` second argument | `"1.42-dev"` |
| String | [ql/version.hpp:35]() | `QL_VERSION` | `"1.42-dev"` |
| Hexadecimal | [ql/version.hpp:38]() | `QL_HEX_VERSION` | `0x01420000` |
| Major | [CMakeLists.txt:7]() | `QUANTLIB_VERSION_MAJOR` | `1` |
| Minor | [CMakeLists.txt:8]() | `QUANTLIB_VERSION_MINOR` | `42` |
| Patch | [CMakeLists.txt:9]() | `QUANTLIB_VERSION_PATCH` | `0` |
| Package String | [CMakeLists.txt:14]() | `PACKAGE_VERSION` | `"1.42-dev"` |

Sources: [configure.ac:2-4](), [ql/version.hpp:35-38](), [CMakeLists.txt:6-18]()

### Version Update Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PR as Pull Request
    participant Bot as lballabio[bot]
    participant Files as Version Files
    
    Note over Dev,Files: Manual Version Update
    Dev->>Files: Edit configure.ac
    Dev->>Files: Edit ql/version.hpp
    Dev->>Files: Edit CMakeLists.txt
    Dev->>PR: Create PR
    
    Note over Bot,Files: Automated Release Process
    Bot->>Files: Update changelog<br/>(prepare-release-candidate.yml)
    Bot->>Files: Set version to X.Y-rc
    Bot->>Files: Tag release candidate
    
    Note over Bot,Files: After Testing
    Bot->>Files: Set version to X.Y
    Bot->>Files: Create release tag
    Bot->>Files: Set version to X.(Y+1)-dev
```

**Automated Workflows:**

The version update process is partially automated through GitHub Actions workflows:

- **[.github/workflows/prepare-release-candidate.yml]()** - Sets version to release candidate (`X.Y-rc`), updates `ChangeLog.txt`
- **[.github/workflows/prepare-release.yml]()** - Sets version to final release (`X.Y`)
- **[.github/workflows/increase-version-number.yml]()** - Increments to next development version (`X.(Y+1)-dev`)

These workflows modify [configure.ac:2](), [ql/version.hpp:35,38](), and [CMakeLists.txt:7-10]() using automated commits from the `lballabio[bot]` account.

Sources: [ChangeLog.txt:1-90](), [tools/version_number.txt:1-10]()

### Boost Version Compatibility

QuantLib tracks the Boost version it was compiled against to detect version mismatches:

```cpp
// ql/version.hpp
std::size_t compiledBoostVersion();
```

The function `compiledBoostVersion()` is implemented in [ql/version.cpp:38-41]() and marked with `QL_FORCE_NONINLINE` to prevent inlining. This ensures it returns the Boost version from the compiled library, not the header version seen by client code. The test suite validates this in [test-suite/compiledboostversion.cpp:34-40]().

Sources: [ql/version.hpp:44-48](), [ql/version.cpp:38-41](), [test-suite/compiledboostversion.cpp:34-40]()

---

## License and Copyright

QuantLib is released under a **modified BSD License** (also known as the XFree86-style license). This is a permissive, non-copyleft free software license that is GPL-compatible and OSI-certified.

### License Characteristics

```mermaid
graph LR
    subgraph "License Properties"
        BSD["Modified BSD License"]
        OSI["OSI Certified<br/>Open Source"]
        GPL["GPL Compatible"]
        NONCOPYLEFT["Non-Copyleft<br/>Free Software"]
    end
    
    subgraph "Permissions"
        REDISTRIBUTE["Redistribute<br/>Source & Binary"]
        MODIFY["Modify"]
        COMMERCIAL["Commercial Use<br/>with Proprietary<br/>Extensions"]
    end
    
    BSD --> OSI
    BSD --> GPL
    BSD --> NONCOPYLEFT
    BSD --> REDISTRIBUTE
    BSD --> MODIFY
    BSD --> COMMERCIAL
```

The license text is maintained in [LICENSE.TXT:1-219]() and documented in [Docs/pages/license.docs:1-30](). Key characteristics from the license documentation:

- **Non-copyleft**: Modifications and proprietary extensions can be commercialized
- **GPL-compatible**: Can be combined with GPL-licensed code
- **OSI-certified**: Meets Open Source Initiative certification criteria
- **Permissive attribution**: Requires copyright notice preservation but allows proprietary derivatives

Sources: [LICENSE.TXT:192-218](), [Docs/pages/license.docs:9-28]()

### Copyright Holders

The library has accumulated copyright from multiple organizations and individual contributors over 25+ years:

**Primary Organizations:**
- **RiskMap srl** (2000-2003) - Original authors
- **StatPro Italia srl** (2003-2021) - Primary maintainer
- **Ferdinando Ametrano** (2004-2015) - Core contributor
- **Klaus Spanderen** (2004-2025) - Longest individual contribution span

**Recent Contributors (2025):**
- Eugene Toder
- Hiroto Ogawa  
- Kareem Fareed
- Paolo D'Elia
- Sotirios Papathanasopoulos
- Uzair Beg
- William Day

The full copyright list in [LICENSE.TXT:2-181]() contains over 150 copyright entries spanning organizations, universities (e.g., Master IMAFA - Université de Nice), banks (e.g., Skandinaviska Enskilda Banken), and individual contributors.

Sources: [LICENSE.TXT:2-181](), [ChangeLog.txt:64-68]()

### License File Updates

The copyright list is automatically maintained:

```mermaid
graph LR
    subgraph "Automated Maintenance"
        WORKFLOW[".github/workflows/<br/>copyrights.yml"]
        BOT["lballabio[bot]"]
        LICENSE["LICENSE.TXT"]
    end
    
    subgraph "Manual Process"
        COMMIT["New Contribution<br/>with Copyright Header"]
        SCAN["Scan source files<br/>for Copyright lines"]
    end
    
    COMMIT --> SCAN
    SCAN --> WORKFLOW
    WORKFLOW --> BOT
    BOT --> LICENSE
    
    style WORKFLOW fill:#e1f5ff
```

The [.github/workflows/copyrights.yml]() workflow scans source files for copyright headers and updates [LICENSE.TXT:2-181]() automatically. Recent automated updates are visible in commits like [ChangeLog.txt:741-744]().

Sources: [ChangeLog.txt:741-744](), [LICENSE.TXT:1-219]()

---

## Contributors and Acknowledgments

### Contributor Tracking

QuantLib maintains a comprehensive list of 300+ contributors in [Contributors.txt:1-336](). The file is alphabetically sorted and includes:

**Contributor Categories:**
- Individual developers
- Corporate contributors (identified by affiliation)
- Academic contributors (universities, research institutions)

**Acknowledgment Format:**
```
Name,
Name,
Name,
...
and Name.
```

Recent additions (from [ChangeLog.txt:64-68]()):
- **2025 contributors**: 7 new contributors added in version 1.41

Sources: [Contributors.txt:1-336](), [ChangeLog.txt:64-68]()

### External Code Attribution

Beyond individual contributors, QuantLib acknowledges external code sources:

```mermaid
graph TB
    subgraph "External Code Sources"
        JACKEL["Peter Jäckel<br/>'Monte Carlo Methods in Finance'<br/>Book code"]
        ARGONNE["University of Chicago<br/>Argonne National Laboratory"]
        JOE_KUO["Stephen Joe & Frances Kuo<br/>Sobol sequences<br/>BSD-style license"]
    end
    
    subgraph "Integration Points"
        MCARLO["ql/methods/montecarlo/<br/>Monte Carlo framework"]
        SOBOL["ql/math/randomnumbers/<br/>Sobol sequence generators"]
    end
    
    JACKEL --> MCARLO
    JOE_KUO --> SOBOL
    ARGONNE -.general contribution.-> MCARLO
```

These attributions are documented in both [LICENSE.TXT:182-189]() and [Contributors.txt:330-335]().

Sources: [LICENSE.TXT:182-189](), [Contributors.txt:330-336]()

### Contributor Documentation

The contributor list is exposed through Doxygen documentation:

- [Docs/pages/authors.docs:20-23]() includes `Contributors.txt` via `\htmlinclude`
- The generated page appears in the reference documentation as a "Contributors" section

Sources: [Docs/pages/authors.docs:1-25]()

---

## Release Process

### Release Workflow Stages

The QuantLib release process involves three automated stages:

```mermaid
stateDiagram-v2
    [*] --> Development
    Development --> ReleaseCandidate: prepare-release-candidate.yml
    ReleaseCandidate --> Testing: CI validation
    Testing --> ReleaseCandidate: Fix issues
    Testing --> Final: prepare-release.yml
    Final --> Published: publish-release.yml
    Published --> NextDev: increase-version-number.yml
    NextDev --> Development
    
    note right of ReleaseCandidate
        Version: X.Y-rc
        ChangeLog condensed
        Tag: vX.Y-rc
    end note
    
    note right of Final
        Version: X.Y
        Tag: vX.Y
        GitHub release created
    end note
    
    note right of NextDev
        Version: X.(Y+1)-dev
        Ready for new features
    end note
```

**Workflow Files:**
1. **[.github/workflows/prepare-release-candidate.yml]()** - Initiated manually, creates RC tag
2. **[.github/workflows/prepare-release.yml]()** - Creates final release tag
3. **[.github/workflows/publish-release.yml]()** - Publishes documentation and artifacts
4. **[.github/workflows/increase-version-number.yml]()** - Increments version for next cycle

Sources: Workflow references from system overview context

### Changelog Management

The changelog follows a specific condensation process during release:

**Development Phase:**
- [ChangeLog.txt:1-XXXXX]() contains full git commit log
- Every commit is preserved with full details

**Release Candidate Phase:**
- Changelog is condensed to ~2000 lines (from [ChangeLog.txt:18]() showing 11008→1946 lines)
- Commit "Update changelog" triggers condensation
- Older releases moved to archive

**Example from Recent Release (v1.41-rc):**
```
commit 5225d64206cd4f2555b5cf3a03b20ca55405d934
Author: lballabio[bot] <224797326+lballabio-bot@users.noreply.github.com>
Date:   Mon, 5 Jan 2026 19:24:10 +0000

    Update changelog

 ChangeLog.txt | 11008 ++++++++++-------------------------------------
 1 file changed, 1946 insertions(+), 9062 deletions(-)
```

Sources: [ChangeLog.txt:12-30]()

### Version Tag Management

Version tags follow the pattern:

| Stage | Version String | Tag Name | Example Commit |
|-------|----------------|----------|----------------|
| Development | `X.Y-dev` | None | Normal development |
| Release Candidate | `X.Y-rc` | `vX.Y-rc` | [ChangeLog.txt:21-30]() |
| Final Release | `X.Y` | `vX.Y` | [ChangeLog.txt:1-10]() |

**Tag Creation Process:**
1. Bot commits version change to `configure.ac`, `ql/version.hpp`, `CMakeLists.txt`
2. Bot updates `ChangeLog.txt` (condensed for RC/release)
3. Bot creates annotated git tag
4. GitHub Actions workflow publishes release

Sources: [ChangeLog.txt:1-30]()

### Release Notes

Release notes are maintained in [News.md:1-42]():

**Structure:**
```markdown
Changes for QuantLib X.Y
========================

Removals and deprecations
-------------------------
[Details of removed/deprecated features]

Full list of pull requests
--------------------------
[Link to GitHub release page]
```

**Deprecation Policy:**
- Features deprecated in version X.Y are listed with migration guidance
- Removals occur in X.(Y+5) or later (e.g., v1.36 deprecations removed in v1.41)
- Each deprecated item includes reasoning and alternative approaches

Example from [News.md:10-31]():
- Old engine constructors deprecated with replacements specified
- Empty experimental headers deprecated (functionality moved to main library)
- Alternative approaches documented for each deprecation

Sources: [News.md:1-42]()

---

## Project Metadata File Locations

### Configuration and Metadata Files

```mermaid
graph TB
    subgraph "Build System Metadata"
        CONFIGURE["configure.ac<br/>Autotools configuration<br/>Version, package info"]
        CMAKE["CMakeLists.txt<br/>CMake configuration<br/>Version, options"]
        PKGCONFIG["quantlib.pc.in<br/>pkg-config template"]
    end
    
    subgraph "Library Metadata"
        VERSION["ql/version.hpp<br/>Version macros<br/>Boost compatibility"]
        CONFIG["ql/config.hpp.cfg<br/>CMake config template"]
        USERCONFIG["ql/userconfig.hpp<br/>Manual config<br/>(Windows)"]
    end
    
    subgraph "Documentation Metadata"
        LICENSE["LICENSE.TXT<br/>BSD license<br/>Copyright holders"]
        CONTRIBUTORS["Contributors.txt<br/>Contributor list"]
        NEWS["News.md<br/>Release notes"]
        CHANGELOG["ChangeLog.txt<br/>Git commit log"]
        HISTORY["Docs/pages/history.docs<br/>Version history page"]
    end
    
    CONFIGURE -->|generates| PKGCONFIG
    CONFIGURE -->|generates| CONFIG
    CMAKE -->|generates| CONFIG
    VERSION -.included in.-> CONFIG
```

**File Responsibilities:**

| File | Purpose | Update Method |
|------|---------|---------------|
| [configure.ac:1-577]() | Autotools version, feature detection | Manual + autogen.sh |
| [CMakeLists.txt:1-287]() | CMake version, build options | Manual |
| [ql/version.hpp:1-53]() | Version macros, Boost check | Manual |
| [ql/userconfig.hpp:1-165]() | Windows-specific manual config | Manual editing |
| [ql/config.hpp.cfg:1-47]() | CMake config template | Generated |
| [LICENSE.TXT:1-219]() | License and copyrights | Automated scan |
| [Contributors.txt:1-336]() | Contributor acknowledgments | Manual |
| [News.md:1-42]() | Release notes | Manual |
| [ChangeLog.txt:1-XXXXX]() | Full git history | Automated |

Sources: [configure.ac:1-577](), [CMakeLists.txt:1-287](), [ql/version.hpp:1-53](), [ql/userconfig.hpp:1-165](), [ql/config.hpp.cfg:1-47](), [LICENSE.TXT:1-219](), [Contributors.txt:1-336](), [News.md:1-42](), [ChangeLog.txt:1-90]()

### Documentation Pages

Doxygen-based documentation includes metadata pages:

- **[Docs/pages/history.docs:18-23]()** - Links to GitHub releases page
- **[Docs/pages/license.docs:1-30]()** - Embeds LICENSE.TXT and explains licensing
- **[Docs/pages/authors.docs:20-23]()** - Includes Contributors.txt
- **[Docs/pages/config.docs:1-161]()** - Documents configuration macros

These `.docs` files use Doxygen comment syntax to generate HTML documentation pages integrated into the reference manual.

Sources: [Docs/pages/history.docs:1-24](), [Docs/pages/license.docs:1-30](), [Docs/pages/authors.docs:1-25](), [Docs/pages/config.docs:1-161]()

---

## User Configuration System

QuantLib provides compile-time configuration through preprocessor macros documented in [Docs/pages/config.docs:19-160]().

### Configuration Macro Categories

**Error Reporting:**
- `QL_ERROR_FUNCTIONS` - Add function info to error messages
- `QL_ERROR_LINES` - Add file/line info to error messages
- `QL_ENABLE_TRACING` - Enable runtime tracing (performance impact)

**Safety and Performance:**
- `QL_EXTRA_SAFETY_CHECKS` - Extra runtime checks (may prevent inlining)
- `QL_FASTER_LAZY_OBJECTS` - Optimize notification propagation (default: ON)
- `QL_THROW_IN_CYCLES` - Throw on notification cycles vs. silent break

**Threading:**
- `QL_ENABLE_SESSIONS` - Thread-local singletons for multi-threaded use
- `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` - Thread-safe observer (for JVM/.NET GC)

**Standard Library vs. Boost:**
- `QL_USE_STD_ANY` - Use `std::any` instead of `boost::any` (default: ON)
- `QL_USE_STD_OPTIONAL` - Use `std::optional` instead of `boost::optional` (default: ON)  
- `QL_USE_STD_SHARED_PTR` - Use `std::shared_ptr` instead of `boost::shared_ptr` (default: OFF)

**Financial Conventions:**
- `QL_USE_INDEXED_COUPON` - Use indexed coupons vs. par coupons in floating legs
- `QL_HIGH_RESOLUTION_DATE` - Intraday datetime resolution (experimental)

**Testing:**
- `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` - Parallel test execution on multi-core

### Configuration Methods by Platform

**Linux/Unix (Autotools):**
```bash
./configure --enable-sessions --enable-error-lines
```
Macros defined in generated [ql/config.hpp]() via [configure.ac:91-438]()

**Windows (Manual):**
Edit [ql/userconfig.hpp:24-164]() to uncomment desired macros:
```cpp
#ifndef QL_ERROR_FUNCTIONS
//#   define QL_ERROR_FUNCTIONS  // Uncomment to enable
#endif
```

**CMake (All platforms):**
```bash
cmake -DQL_ENABLE_SESSIONS=ON -DQL_ERROR_LINES=ON ..
```
Options defined in [CMakeLists.txt:41-72](), written to [ql/config.hpp]() via [ql/config.hpp.cfg:30-44]()

Sources: [ql/userconfig.hpp:24-164](), [configure.ac:91-438](), [CMakeLists.txt:41-72](), [ql/config.hpp.cfg:30-44](), [Docs/pages/config.docs:19-160]()

---

## Singleton Pattern and Sessions

The `Singleton` template class in [ql/patterns/singleton.hpp:24-113]() implements the singleton pattern with optional session support.

### Session-Based Singleton Behavior

```mermaid
graph LR
    subgraph "QL_ENABLE_SESSIONS undefined (default)"
        GLOBAL_OFF["Singleton::instance()"]
        SINGLE["Single static instance<br/>shared across all threads"]
        GLOBAL_OFF --> SINGLE
    end
    
    subgraph "QL_ENABLE_SESSIONS defined"
        GLOBAL_ON["Singleton<T, Global=false>"]
        LOCAL["thread_local static<br/>Per-thread instance"]
        GLOBAL_TRUE["Singleton<T, Global=true>"]
        SHARED["static instance<br/>Shared across threads"]
        
        GLOBAL_ON --> LOCAL
        GLOBAL_TRUE --> SHARED
    end
    
    style LOCAL fill:#e1f5ff
    style SHARED fill:#ffe1e1
```

**Implementation Details:**

When `QL_ENABLE_SESSIONS` is enabled ([ql/patterns/singleton.hpp:76-99]()):
- `Singleton<T, std::integral_constant<bool, false>>` returns `thread_local static T` 
- `Singleton<T, std::integral_constant<bool, true>>` returns `static T`
- Settings like evaluation date, index fixings become per-thread

**GCC Workaround:**
For GCC versions < 8.4, the `instance()` method is compiled with `-O0` due to compiler bug #91757 ([ql/patterns/singleton.hpp:78-84]()).

**Thread Safety:**
The singleton instance creation is thread-safe via C++11 static initialization guarantees. However, subsequent operations on the singleton must be synchronized within the singleton implementation itself ([ql/patterns/singleton.hpp:51-53]()).

Sources: [ql/patterns/singleton.hpp:24-113]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



## Purpose and Scope

This document explains how QuantLib manages version numbering, release processes, and version-related metadata. It covers the version number format, the files where versions are defined, the release candidate workflow, and automated version update mechanisms.

For information about the overall build and deployment pipeline, see [CI/CD Infrastructure](#6). For details about licensing and contributor management, see [License and Contributors](#8.2).

---

## Version Numbering Scheme

QuantLib uses a **semantic versioning** scheme with three components and an optional development suffix:

```
MAJOR.MINOR.PATCH[-dev|-rc]
```

- **MAJOR**: Incremented for major releases (currently `1`)
- **MINOR**: Incremented for feature releases (e.g., `41`, `42`)
- **PATCH**: Bug fix releases (typically `0` for main releases)
- **Suffix**: `-dev` for development versions, `-rc` for release candidates

The version is also encoded as a **hexadecimal number** for programmatic comparison:

```
0xMMNNPP00
```

where `MM` = major, `NN` = minor, `PP` = patch.

**Current Development Version**: `1.42-dev` (hex: `0x01420000`)

Sources: [ql/version.hpp:35-38](), [CMakeLists.txt:7-18](), [configure.ac:2-4]()

---

## Version Definition Files

Version information must be maintained in multiple files to support different build systems and platforms:

| File | Purpose | Version Format |
|------|---------|----------------|
| `configure.ac` | Autotools configuration | String in `AC_INIT` macro |
| `CMakeLists.txt` | CMake build system | Separate MAJOR/MINOR/PATCH variables |
| `ql/version.hpp` | C++ header definitions | `QL_VERSION` and `QL_HEX_VERSION` macros |
| `ChangeLog.txt` | Git commit history | Updated with each release |
| `News.md` | Release notes | Changelog for each version |

```mermaid
graph TB
    subgraph "Version Source Files"
        CONFIGURE["configure.ac<br/>AC_INIT QuantLib 1.42-dev"]
        CMAKE["CMakeLists.txt<br/>MAJOR=1, MINOR=42, PATCH=0"]
        HEADER["ql/version.hpp<br/>QL_VERSION, QL_HEX_VERSION"]
    end
    
    subgraph "Generated Files"
        CONFIG_HPP["ql/config.hpp<br/>(generated by CMake)"]
        PC_FILE["quantlib.pc<br/>(pkg-config)"]
        SCRIPT["quantlib-config<br/>(shell script)"]
    end
    
    subgraph "Documentation Files"
        CHANGELOG["ChangeLog.txt<br/>(git log)"]
        NEWS["News.md<br/>(release notes)"]
    end
    
    CONFIGURE --> SCRIPT
    CMAKE --> CONFIG_HPP
    CMAKE --> PC_FILE
    HEADER -.read by.-> "Client Code"
    
    CONFIGURE -.updated with.-> CHANGELOG
    CMAKE -.updated with.-> CHANGELOG
    HEADER -.updated with.-> CHANGELOG
    
    style CONFIGURE fill:#f9f9f9
    style CMAKE fill:#f9f9f9
    style HEADER fill:#f9f9f9
```

Sources: [tools/version_number.txt:2-8](), [CMakeLists.txt:6-18](), [configure.ac:1-4](), [ql/version.hpp:34-38]()

---

## Version Macros and Runtime Detection

The `ql/version.hpp` header provides macros and functions for version checking:

```cpp
// Compile-time macros
#define QL_VERSION "1.42-dev"
#define QL_HEX_VERSION 0x01420000

// Runtime function
namespace QuantLib {
    std::size_t compiledBoostVersion();
}
```

The `compiledBoostVersion()` function returns the Boost version used to compile the library, allowing client code to verify compatibility:

```mermaid
graph LR
    CLIENT["Client Application"] --> HEADER["#include ql/version.hpp"]
    HEADER --> MACROS["QL_VERSION<br/>QL_HEX_VERSION"]
    HEADER --> FUNC["compiledBoostVersion()"]
    
    FUNC --> CHECK["Version Compatibility Check"]
    CHECK --> BOOST["Boost Version Match?"]
    
    BOOST -->|Yes| OK["Safe to Use"]
    BOOST -->|No| ERROR["Undefined Behavior Warning"]
```

**Test Validation**: The test suite verifies version consistency in [test-suite/compiledboostversion.cpp:34-40](), ensuring the library and test suite use the same Boost version.

Sources: [ql/version.hpp:34-50](), [ql/version.cpp:38-41](), [test-suite/compiledboostversion.cpp:34-40]()

---

## Release Workflow

The release process follows a structured workflow from development through release candidate to final release:

```mermaid
graph TB
    DEV["Development Branch<br/>version: 1.42-dev"] --> PREPARE_RC["Prepare Release Candidate"]
    PREPARE_RC --> RC["Tag: v1.41-rc<br/>version: 1.41-rc"]
    
    RC --> TEST_RC["Extended Testing<br/>CI/CD Pipeline"]
    TEST_RC --> FIXES{Fixes<br/>Needed?}
    
    FIXES -->|Yes| RC_UPDATES["Apply Fixes<br/>to RC Branch"]
    RC_UPDATES --> TEST_RC
    
    FIXES -->|No| PREPARE_FINAL["Prepare Final Release"]
    PREPARE_FINAL --> FINAL["Tag: v1.41<br/>version: 1.41"]
    
    FINAL --> UPDATE_CHANGELOG["Update ChangeLog"]
    FINAL --> PUBLISH_DOCS["Publish Documentation"]
    FINAL --> NEXT_DEV["Increment to 1.42-dev"]
    
    UPDATE_CHANGELOG --> ARTIFACTS["Build Release Artifacts"]
    ARTIFACTS --> TARBALL["Source Tarball"]
    ARTIFACTS --> DOCS["Documentation Package"]
    
    style RC fill:#fff5e1
    style FINAL fill:#e1ffe1
```

### Version Update Sequence

When preparing a release candidate, version numbers are updated in this order:

1. **Set RC version**: Change `-dev` to `-rc` in all version files
2. **Update ChangeLog**: Compress git history 
3. **Tag repository**: Create `vX.YY-rc` tag
4. **Test extensively**: Run full CI/CD pipeline
5. **Set final version**: Remove `-rc` suffix
6. **Tag release**: Create `vX.YY` tag
7. **Increment dev**: Change to `X.(YY+1)-dev`

Sources: [ChangeLog.txt:1-31](), [News.md:1-41]()

---

## Automated Version Updates

Several GitHub Actions workflows automate version management tasks:

### Update Workflows

| Workflow | Trigger | Actions |
|----------|---------|---------|
| `prepare-release-candidate.yml` | Manual dispatch | Sets version to `-rc`, updates changelog |
| `prepare-release.yml` | Manual dispatch | Sets final version, creates release tag |
| `increase-version-number.yml` | Manual dispatch | Increments version to next `-dev` |
| `copyrights.yml` | Scheduled | Updates copyright year in headers |
| `license-url.yml` | Scheduled | Updates license URLs |

```mermaid
graph TB
    subgraph "Manual Triggers"
        PREP_RC["prepare-release-candidate.yml"]
        PREP_REL["prepare-release.yml"]
        INC_VER["increase-version-number.yml"]
    end
    
    subgraph "Automated Bot Updates"
        BOT["lballabio[bot]<br/>GitHub Bot Account"]
    end
    
    subgraph "Version Files Updated"
        CONFIGURE["configure.ac"]
        CMAKE["CMakeLists.txt"]
        VERSION_HPP["ql/version.hpp"]
    end
    
    subgraph "Metadata Updates"
        CHANGELOG["ChangeLog.txt"]
        CONTRIBUTORS["Contributors.txt"]
        LICENSE["LICENSE.TXT"]
    end
    
    PREP_RC --> BOT
    PREP_REL --> BOT
    INC_VER --> BOT
    
    BOT --> CONFIGURE
    BOT --> CMAKE
    BOT --> VERSION_HPP
    BOT --> CHANGELOG
    BOT --> CONTRIBUTORS
    BOT --> LICENSE
    
    style BOT fill:#e1e1ff
```

**Bot Commits**: The `lballabio[bot]` account creates automated commits visible in the ChangeLog, such as:
- `Set version to 1.41` [ChangeLog.txt:5-10]()
- `Update changelog` [ChangeLog.txt:16-19]()
- `Set version to 1.41-rc` [ChangeLog.txt:25-30]()

Sources: [ChangeLog.txt:1-80](), [.github/workflows/prepare-release-candidate.yml](), [.github/workflows/prepare-release.yml]()

---

## ChangeLog Management

The `ChangeLog.txt` file is a compressed git history showing commit messages, authors, and file changes:

```
commit dbea7afad72f59706fa08a4cbfa5880684d9b8d9
Author: lballabio[bot] <224797326+lballabio-bot@users.noreply.github.com>
Date:   Mon, 12 Jan 2026 09:21:31 +0000

    Set version to 1.41

 CMakeLists.txt | 4 ++--
 configure.ac   | 2 +-
 ql/version.hpp | 4 ++--
 3 files changed, 5 insertions(+), 5 deletions(-)
```

### ChangeLog Format

Each entry includes:
- **Commit hash**: Full SHA-1 identifier
- **Author**: Name and email (often bot account for automated updates)
- **Date**: ISO 8601 timestamp
- **Message**: Commit description
- **File changes**: Diff statistics showing additions/deletions

The ChangeLog is **regenerated** for each release candidate and final release, compressing the full git history into a readable format. Older releases may have their history summarized to keep file size manageable.

Sources: [ChangeLog.txt:1-100](), [Docs/pages/history.docs:18-23]()

---

## Version-Related Configuration

### CMake Version Setup

CMake uses separate variables for version components that are combined during configuration:

```cmake
# Version info
set(QUANTLIB_VERSION_MAJOR 1)
set(QUANTLIB_VERSION_MINOR 42)
set(QUANTLIB_VERSION_PATCH 0)
set(QUANTLIB_VERSION ${QUANTLIB_VERSION_MAJOR}.${QUANTLIB_VERSION_MINOR}.${QUANTLIB_VERSION_PATCH})

# Project Info
set(PACKAGE_NAME          "QuantLib")
set(PACKAGE_VERSION       "1.42-dev")
set(PACKAGE_VERSION_HEX   "0x01420000")
```

These variables are substituted into:
- [ql/config.hpp.cfg:24-28]() → `ql/config.hpp` (generated)
- [quantlib-config.in]() → `quantlib-config` script
- [quantlib.pc.in]() → `quantlib.pc` pkg-config file

### Autotools Version Setup

The Autotools build uses a single version string in the `AC_INIT` macro:

```autoconf
AC_INIT([QuantLib], [1.42-dev],
        [quantlib-dev@lists.sourceforge.net],
        [QuantLib])
```

Running `./configure` propagates this version to generated files.

Sources: [CMakeLists.txt:6-18](), [configure.ac:2-4](), [ql/config.hpp.cfg:24-28]()

---

## Release Artifacts and Version Metadata

When a release is tagged, several artifacts are generated with embedded version information:

```mermaid
graph TB
    TAG["Git Tag: v1.41"] --> BUILD["Build Process"]
    
    BUILD --> TARBALL["Source Tarball<br/>QuantLib-1.41.tar.gz"]
    BUILD --> DOCS["Documentation<br/>Version: 1.41"]
    BUILD --> LIBS["Compiled Libraries<br/>libQuantLib.so.1.41"]
    
    TARBALL --> INCLUDES_ALL["Contains:<br/>- All source files<br/>- Version headers<br/>- NEWS.md<br/>- ChangeLog.txt"]
    
    DOCS --> DOXYGEN["Doxygen HTML<br/>Title: QuantLib 1.41"]
    DOCS --> CHANGELOG_HTML["History Page"]
    
    LIBS --> VERSIONED["Version Symbols<br/>in Binary"]
    
    style TAG fill:#e1ffe1
```

**CPack Configuration**: The CMake configuration defines package metadata at [CMakeLists.txt:268-286]():

```cmake
set(CPACK_PACKAGE_VERSION_MAJOR ${QUANTLIB_VERSION_MAJOR})
set(CPACK_PACKAGE_VERSION_MINOR ${QUANTLIB_VERSION_MINOR})
set(CPACK_PACKAGE_VERSION_PATCH ${QUANTLIB_VERSION_PATCH})
set(CPACK_PACKAGE_FILE_NAME ${PACKAGE_NAME}-${PACKAGE_VERSION})
set(CPACK_SOURCE_PACKAGE_FILE_NAME ${PACKAGE_NAME}-${PACKAGE_VERSION})
```

Sources: [CMakeLists.txt:268-286]()

---

## Version History Documentation

### News.md Release Notes

Each release includes a `News.md` file documenting changes:

- **Removals and deprecations**: Features removed or deprecated
- **Pull request list**: Links to GitHub PRs merged in the release
- **ChangeLog reference**: Points to `ChangeLog.txt` for commit details

Example structure:

```markdown
Changes for QuantLib 1.41
=========================

Removals and deprecations
-------------------------

Features deprecated in release 1.36 were removed in this release...

Full list of pull requests
--------------------------

All the pull requests merged in this release are listed on its release
page at <https://github.com/lballabio/QuantLib/releases/tag/v1.41>.
```

### History Page

The Doxygen documentation includes a version history page at [Docs/pages/history.docs:18-23]() that links to the GitHub releases page.

Sources: [News.md:1-41](), [Docs/pages/history.docs:18-23]()

---

## Manual Version Update Process

When updating versions manually, the documented process is:

1. **Update primary sources**:
   - [configure.ac:2](): Change `AC_INIT([QuantLib], [NEW_VERSION])`
   - [CMakeLists.txt:7-9](): Update `QUANTLIB_VERSION_*` variables
   - [CMakeLists.txt:14](): Update `PACKAGE_VERSION`
   - [CMakeLists.txt:15](): Update `PACKAGE_VERSION_HEX`
   - [ql/version.hpp:35](): Update `QL_VERSION`
   - [ql/version.hpp:38](): Update `QL_HEX_VERSION`

2. **Regenerate configuration**:
   ```bash
   ./autogen.sh  # Regenerates autotools files
   ./configure   # Propagates version to generated files
   ```

3. **Update documentation**:
   - [News.md:1](): Add new release section
   - [Contributors.txt](): Add new contributors

4. **Commit and tag**:
   ```bash
   git commit -am "Set version to X.Y"
   git tag vX.Y
   ```

**Important**: The version string format must be consistent across all files, including the `-dev` or `-rc` suffix when applicable.

Sources: [tools/version_number.txt:1-9](), [configure.ac:2-4](), [CMakeLists.txt:6-18](), [ql/version.hpp:34-38]()

---

## Version Compatibility Checks

The library includes runtime checks to ensure compatibility between library and client code:

### Boost Version Verification

The `compiledBoostVersion()` function [ql/version.cpp:38-41]() allows client code to verify it's using a compatible Boost version:

```cpp
namespace QuantLib {
    QL_FORCE_NONINLINE std::size_t compiledBoostVersion() {
        return static_cast<std::size_t>(BOOST_VERSION);
    }
}
```

The `QL_FORCE_NONINLINE` macro prevents inlining, ensuring the function returns the library's compiled Boost version rather than the client's header version.

### Test Suite Validation

The test suite includes explicit version compatibility checks at [test-suite/compiledboostversion.cpp:34-40]():

```cpp
BOOST_AUTO_TEST_CASE(test) {
    BOOST_TEST_MESSAGE("Testing compiled boost version...");
    
    // This will fail if the test suite is being built with a 
    // different boost version than the library was
    BOOST_CHECK(QuantLib::compiledBoostVersion() == BOOST_VERSION);
}
```

Sources: [ql/version.cpp:38-43](), [ql/version.hpp:44-50](), [test-suite/compiledboostversion.cpp:34-40]()

---

## Version-Dependent Build Configuration

CMake uses version information to determine Boost requirements:

```cmake
if (NOT DEFINED QL_BOOST_VERSION)
    # Boost 1.75.0 or greater required for compiling with C++20
    if (CMAKE_CXX_STANDARD GREATER_EQUAL 20)
        set(QL_BOOST_VERSION 1.75.0)
    else()
        set(QL_BOOST_VERSION 1.58.0)
    endif()
endif()
```

This ensures the build system selects appropriate dependencies based on the QuantLib version and configured C++ standard.

Sources: [CMakeLists.txt:151-158](), [CMakeLists.txt:164]()

---

## Summary

QuantLib's version management system maintains consistency across multiple build systems through:

1. **Centralized version definitions** in `configure.ac`, `CMakeLists.txt`, and `ql/version.hpp`
2. **Automated workflows** that update versions via bot commits
3. **Structured release process** from development → release candidate → final release
4. **Comprehensive changelog** tracking all changes
5. **Runtime compatibility checks** for library dependencies

The process balances automation (bot-driven updates) with manual control (release decision points), ensuring version consistency while maintaining release quality.

Sources: [configure.ac:2-4](), [CMakeLists.txt:6-18](), [ql/version.hpp:34-50](), [ChangeLog.txt:1-100](), [tools/version_number.txt:1-9]()

---

# Page: License and Contributors

# License and Contributors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)

</details>



## Purpose and Scope

This page documents QuantLib's licensing model and contributor acknowledgment system. It covers the modified BSD license under which QuantLib is distributed, the copyright structure that allows each contributor to retain their copyright, and the automated workflows that maintain copyright notices and contributor lists. For information about version history and release processes, see [Version Management](#8.1).

---

## License Overview

QuantLib is distributed under a **modified BSD license** (also known as the XFree86-style license), which is a permissive open-source license that allows both academic and commercial use without copyleft restrictions.

### License Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Type** | Non-Copylefted Free Software |
| **OSI Status** | OSI Certified Open Source Software |
| **GPL Compatibility** | Yes, confirmed by Free Software Foundation |
| **Commercial Use** | Permitted without restriction |
| **Proprietary Extensions** | Allowed and can be commercialized |
| **Attribution Required** | Yes, copyright notices must be preserved |

The license text is maintained in [LICENSE.TXT:192-218]() and follows the standard three-clause BSD format with attribution requirements but no restrictions on commercial use or proprietary extensions.

Sources: [LICENSE.TXT:1-219](), [Docs/pages/license.docs:1-30]()

---

## Copyright Structure

QuantLib employs a **distributed copyright model** where each contributor retains their individual copyright rather than assigning it to a central entity. This is reflected in the copyright notices at the beginning of [LICENSE.TXT:1-181]().

### Copyright Notice Organization

```mermaid
graph TD
    subgraph "Copyright Timeline"
        EARLY["Early Contributors<br/>2000-2003<br/>RiskMap, Nicolas Di Césaré,<br/>Sadruddin Rejeb"]
        CORE["Core Organizations<br/>2003-2025<br/>StatPro Italia srl,<br/>Ferdinando Ametrano"]
        MAJOR["Major Individual Contributors<br/>Klaus Spanderen (2004-2025)<br/>Peter Caspers (2012-2025)"]
        RECENT["Recent Contributors<br/>2023-2025<br/>Eugene Toder, Kareem Fareed,<br/>Paolo D'Elia, etc."]
    end
    
    subgraph "Third-Party Acknowledgments"
        JACKEL["Peter Jäckel<br/>Monte Carlo Methods in Finance"]
        ARGONNE["University of Chicago<br/>Argonne National Laboratory"]
        JOE_KUO["Stephen Joe and Frances Kuo<br/>Sobol sequence numbers"]
    end
    
    LICENSE["LICENSE.TXT<br/>Consolidated Copyright Notices"]
    
    EARLY --> LICENSE
    CORE --> LICENSE
    MAJOR --> LICENSE
    RECENT --> LICENSE
    JACKEL --> LICENSE
    ARGONNE --> LICENSE
    JOE_KUO --> LICENSE
```

**Diagram: Copyright Notice Structure in LICENSE.TXT**

The copyright notices are organized chronologically by year ranges, starting with the earliest contributors (2000) and extending to the most recent (2025). Each entry specifies the year ranges during which the contributor made contributions.

Sources: [LICENSE.TXT:2-181]()

---

## Automated Copyright Maintenance

QuantLib uses GitHub Actions workflows to automatically maintain copyright notices and ensure they remain up-to-date across the codebase.

### Copyright Management Workflows

```mermaid
graph TB
    subgraph "Automated Workflows"
        COPYRIGHTS[".github/workflows/copyrights.yml<br/>Update Copyright Notices"]
        LICENSE_URL[".github/workflows/license-url.yml<br/>Update License URLs"]
        PUBLISH[".github/workflows/publish-release.yml<br/>Copy Copyright to Website"]
    end
    
    subgraph "Triggers"
        SCHEDULE["Weekly Schedule<br/>Every Sunday 23:00 UTC"]
        MANUAL["Manual Workflow Dispatch"]
        TAG["Tag Creation<br/>Release Event"]
    end
    
    subgraph "Targets"
        LICENSE_TXT["LICENSE.TXT<br/>Master Copyright List"]
        SOURCE_FILES["Source Files<br/>Individual Copyright Headers"]
        WEBSITE["quantlib.org<br/>Published Copyright List"]
    end
    
    SCHEDULE --> COPYRIGHTS
    MANUAL --> COPYRIGHTS
    MANUAL --> LICENSE_URL
    TAG --> PUBLISH
    
    COPYRIGHTS --> LICENSE_TXT
    LICENSE_URL --> SOURCE_FILES
    PUBLISH --> WEBSITE
```

**Diagram: Automated Copyright Maintenance System**

#### Copyright Update Workflow

The copyright update workflow ([.github/workflows/copyrights.yml]()) performs the following operations:

1. **Scans the codebase** for copyright notices in source files
2. **Consolidates unique copyright holders** with their year ranges
3. **Updates [LICENSE.TXT:1-181]()** with the consolidated list
4. **Creates a pull request** if changes are detected

This workflow runs weekly on a schedule and can also be triggered manually. Recent executions include:

- Line 743-744 (Dec 3, 2025): "Update copyright list in license"
- Line 969-971 (Nov 27, 2025): "Update copyright list in license"

#### License URL Update Workflow

The license URL workflow ([.github/workflows/license-url.yml]()) scans source files for outdated license URLs and updates them to the current format (`https://www.quantlib.org/license.shtml`). Examples from recent history:

- Line 239-243 (Dec 18, 2025): "Update old license links" in overnight indexed coupon pricers
- Line 746-755 (Dec 3, 2025): "Update old license links" in multicurve files

#### Release Publication

When a new release is tagged, the [.github/workflows/publish-release.yml:113-116]() workflow copies the latest copyright list from `LICENSE.TXT` to the QuantLib website, ensuring the public-facing copyright information remains synchronized.

Sources: [ChangeLog.txt:113-116](), [ChangeLog.txt:239-243](), [ChangeLog.txt:743-755](), [ChangeLog.txt:969-971]()

---

## Contributor Acknowledgment

### Contributors.txt Structure

The [Contributors.txt:1-336]() file maintains an alphabetical list of all individuals who have contributed to QuantLib. The file format is straightforward:

```
We gratefully acknowledge contributions from (in alphabetical order):

Nathan Abbott,
Samad Abdessadki,
Kakhkhor Abdijalilov,
...
and Roy Zywina.
```

The list includes **328+ individual contributors** as of version 1.41, spanning from the project's inception in 2000 to the present.

#### Recent Contributor Additions

From [ChangeLog.txt:64-68](), the contributor list is updated during the release candidate preparation phase. For version 1.41, three new contributors were added:

```
commit e41f1b6b3402c4cd44f22b7b5050f80e56c7cabc
Date:   Mon, 5 Jan 2026 12:37:24 +0100

    Update news for 1.41 and list of contributors

 Contributors.txt |  3 +++
```

These additions correspond to the 2025 copyright entries in [LICENSE.TXT:174-180]():

- Eugene Toder
- Hiroto Ogawa
- Kareem Fareed
- Paolo D'Elia
- Sotirios Papathanasopoulos
- Uzair Beg
- William Day

### Documentation Integration

Contributors are acknowledged in multiple locations throughout the codebase:

```mermaid
graph LR
    subgraph "Source Files"
        CONTRIBUTORS_TXT["Contributors.txt<br/>Master List"]
        LICENSE_TXT_COPY["LICENSE.TXT<br/>Copyright Notices"]
    end
    
    subgraph "Documentation"
        AUTHORS_DOCS["Docs/pages/authors.docs<br/>Doxygen Page"]
        NEWS_MD["News.md<br/>Release Notes"]
    end
    
    subgraph "Generated Documentation"
        HTML_CONTRIBUTORS["HTML: Contributors Page<br/>Generated by Doxygen"]
    end
    
    CONTRIBUTORS_TXT --> AUTHORS_DOCS
    AUTHORS_DOCS --> HTML_CONTRIBUTORS
    LICENSE_TXT_COPY --> HTML_CONTRIBUTORS
    CONTRIBUTORS_TXT -.mentioned in.-> NEWS_MD
```

**Diagram: Contributor Acknowledgment Flow**

The [Docs/pages/authors.docs:20-23]() file includes the `Contributors.txt` content in the generated Doxygen documentation:

```cpp
/*! \page group Contributors

    \htmlinclude Contributors.txt
*/
```

This ensures that contributors are visible in the HTML reference documentation generated by Doxygen.

Sources: [Contributors.txt:1-336](), [Docs/pages/authors.docs:1-24](), [ChangeLog.txt:64-68]()

---

## Third-Party Code Acknowledgments

QuantLib includes code and data from external sources, which are explicitly acknowledged in [LICENSE.TXT:182-190]():

### Included Third-Party Components

| Source | Description | License |
|--------|-------------|---------|
| **Peter Jäckel** | Code from "Monte Carlo Methods in Finance" | Included with permission |
| **University of Chicago / Argonne National Laboratory** | Software components | Argonne license |
| **Stephen Joe and Frances Kuo** | Sobol sequence numbers | BSD-style license |

These acknowledgments ensure proper attribution for incorporated work and comply with the respective licenses.

Sources: [LICENSE.TXT:182-190]()

---

## License Terms and Conditions

The full license text in [LICENSE.TXT:192-218]() specifies the terms under which QuantLib may be redistributed and used. Key provisions include:

### Redistribution Requirements

```mermaid
graph TD
    subgraph "Source Code Distribution"
        SOURCE_COPY["Redistributions of<br/>source code"]
        COPYRIGHT_NOTICE["Must retain copyright notice"]
        CONDITIONS["Must retain conditions"]
        DISCLAIMER["Must retain disclaimer"]
        
        SOURCE_COPY --> COPYRIGHT_NOTICE
        SOURCE_COPY --> CONDITIONS
        SOURCE_COPY --> DISCLAIMER
    end
    
    subgraph "Binary Distribution"
        BINARY_COPY["Redistributions in<br/>binary form"]
        REPRODUCE_NOTICE["Must reproduce copyright notice<br/>in documentation"]
        REPRODUCE_CONDITIONS["Must reproduce conditions<br/>in documentation"]
        REPRODUCE_DISCLAIMER["Must reproduce disclaimer<br/>in documentation"]
        
        BINARY_COPY --> REPRODUCE_NOTICE
        BINARY_COPY --> REPRODUCE_CONDITIONS
        BINARY_COPY --> REPRODUCE_DISCLAIMER
    end
    
    subgraph "Name Usage Restriction"
        NO_ENDORSEMENT["Cannot use copyright holder names<br/>to endorse derived products<br/>without written permission"]
    end
```

**Diagram: License Requirements for Redistribution**

### Warranty Disclaimer

The license includes standard disclaimer language ([LICENSE.TXT:206-218]()):

- **No warranty** of any kind, express or implied
- No guarantee of **merchantability** or **fitness for a particular purpose**
- No liability for **damages** (direct, indirect, incidental, special, exemplary, or consequential)

This protects contributors from liability while allowing broad use of the software.

Sources: [LICENSE.TXT:192-218]()

---

## Adding New Contributors

### Contribution Workflow

When a new contributor submits code to QuantLib, the following process ensures proper attribution:

1. **Pull Request Submission**: Contributor submits changes via GitHub pull request
2. **Copyright Header Addition**: New files include appropriate copyright notice:
   ```cpp
   /*
    Copyright (C) YYYY Contributor Name
    
    This file is part of QuantLib, a free-software/open-source library
    for financial quantitative analysts and developers - http://quantlib.org/
    
    QuantLib is free software: you can redistribute it and/or modify it
    under the terms of the QuantLib license...
   */
   ```
3. **Review and Merge**: Code is reviewed and merged by maintainers
4. **Automated Copyright Update**: Weekly workflow scans for new copyright notices and updates `LICENSE.TXT`
5. **Manual Contributor List Update**: During release preparation, maintainers add the contributor's name to `Contributors.txt`

The recent addition of contributors for version 1.41 demonstrates this process ([ChangeLog.txt:64-68]()).

### Example: Recent Contributor Additions

From the ChangeLog, we can trace specific contributor additions:

**Paolo D'Elia** (added in 1.41):
- Contributed overnight indexed coupon alignment features ([ChangeLog.txt:252-260]())
- Added black arithmetic ON pricer ([ChangeLog.txt:271-278]())
- Copyright notice: `Copyright (C) 2025 Paolo D'Elia` ([LICENSE.TXT:177]())

**Kareem Fareed** (added in 1.41):
- Contributed seasoned Asian options support ([ChangeLog.txt:783-791]())
- Copyright notice: `Copyright (C) 2025 Kareem Fareed` ([LICENSE.TXT:176]())

**Eugene Toder** (added in 1.41):
- Contributed pricing engine accessor ([ChangeLog.txt:567-574]())
- Contributed fitted bond discount curve improvements ([ChangeLog.txt:558-566]())
- Copyright notice: `Copyright (C) 2025 Eugene Toder` ([LICENSE.TXT:174]())

Sources: [ChangeLog.txt:64-68](), [ChangeLog.txt:252-278](), [ChangeLog.txt:567-574](), [ChangeLog.txt:783-791](), [LICENSE.TXT:174-177]()

---

## Copyright Notice Format in Source Files

Individual source files contain copyright headers that follow a standard format. These headers are automatically scanned by the copyright maintenance workflow.

### Standard Copyright Header Template

```cpp
/*
 Copyright (C) YYYY-YYYY Author Name
 Copyright (C) YYYY-YYYY Organization Name

 This file is part of QuantLib, a free-software/open-source library
 for financial quantitative analysts and developers - http://quantlib.org/

 QuantLib is free software: you can redistribute it and/or modify it
 under the terms of the QuantLib license.  You should have received a
 copy of the license along with this program; if not, please email
 <quantlib-dev@lists.sf.net>. The license is also available online at
 <https://www.quantlib.org/license.shtml>.

 This program is distributed in the hope that it will be useful, but WITHOUT
 ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
 FOR A PARTICULAR PURPOSE.  See the license for more details.
*/
```

The year ranges are updated automatically as files are modified. For example, examining documentation files:

- [Docs/pages/license.docs:1-16](): Copyright header for license documentation
- [Docs/pages/authors.docs:2-18](): Copyright header for contributors documentation
- [Docs/pages/history.docs:2-16](): Copyright header for history documentation

All documentation files follow the same pattern, ensuring consistent attribution throughout the codebase.

Sources: [Docs/pages/license.docs:1-16](), [Docs/pages/authors.docs:2-18](), [Docs/pages/history.docs:2-16]()

---

## Summary

QuantLib's license and contributor management system balances **open-source principles** with **practical commercial viability**:

1. **Modified BSD License**: Permissive license allowing commercial use and proprietary extensions
2. **Distributed Copyright**: Contributors retain individual copyright, acknowledged in `LICENSE.TXT`
3. **Automated Maintenance**: GitHub Actions workflows keep copyright notices current
4. **Contributor Recognition**: Alphabetical list in `Contributors.txt`, integrated into documentation
5. **Third-Party Attribution**: Explicit acknowledgment of included external code
6. **Clear Terms**: Standard BSD redistribution requirements with warranty disclaimers

This system has scaled successfully to accommodate **328+ contributors** over **25+ years** of development while maintaining clear attribution and legal clarity.

Sources: [LICENSE.TXT:1-219](), [Contributors.txt:1-336](), [ChangeLog.txt:64-68](), [ChangeLog.txt:113-116](), [ChangeLog.txt:239-243](), [ChangeLog.txt:743-755]()

---

# Page: Examples and Usage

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ql/instruments/barrieroption.cpp](ql/instruments/barrieroption.cpp)
- [ql/instruments/barrieroption.hpp](ql/instruments/barrieroption.hpp)
- [ql/instruments/vanillaoption.cpp](ql/instruments/vanillaoption.cpp)
- [ql/instruments/vanillaoption.hpp](ql/instruments/vanillaoption.hpp)
- [ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp](ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp)
- [ql/pricingengines/vanilla/analyticdividendeuropeanengine.hpp](ql/pricingengines/vanilla/analyticdividendeuropeanengine.hpp)
- [ql/quantlib.hpp](ql/quantlib.hpp)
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



This page provides a practical introduction to using QuantLib for pricing financial instruments. It covers the basic workflow of setting up market data, creating instruments, attaching pricing engines, and computing values. For detailed information on specific instrument types, see [Option Pricing Examples](#9.2) and [Fixed Income Examples](#9.3). For advanced modeling techniques, see [Advanced Modeling Examples](#9.4).

## Overview of the Pricing Workflow

QuantLib follows a consistent pattern for pricing any financial instrument. The workflow consists of four main stages: defining market data, constructing a stochastic process, creating the instrument, and attaching a pricing engine to compute results.

```mermaid
graph LR
    MarketData["Market Data<br/>Quote, YieldTermStructure,<br/>BlackVolTermStructure"] --> Process["Stochastic Process<br/>BlackScholesMertonProcess"]
    Process --> Instrument["Instrument<br/>VanillaOption,<br/>BarrierOption, etc."]
    Process --> Engine["Pricing Engine<br/>AnalyticEuropeanEngine,<br/>FdBlackScholesVanillaEngine"]
    Engine --> Instrument
    Instrument --> Results["Results<br/>NPV(), delta(), gamma()"]
    
    style MarketData fill:#f9f9f9,stroke:#333
    style Process fill:#f9f9f9,stroke:#333
    style Instrument fill:#f9f9f9,stroke:#333
    style Engine fill:#f9f9f9,stroke:#333
    style Results fill:#f9f9f9,stroke:#333
```

**Diagram: QuantLib Pricing Workflow**

Sources: [test-suite/europeanoption.cpp:280-391](), [test-suite/asianoptions.cpp:153-231]()

## Core Building Blocks

### Market Data Objects

Market data in QuantLib is represented through observable objects that can notify dependent calculations when values change. The three fundamental market data types are:

| Market Data Type | Class | Purpose | Example Usage |
|-----------------|-------|---------|---------------|
| **Spot Price** | `SimpleQuote` | Current asset price | `ext::shared_ptr<SimpleQuote> spot(new SimpleQuote(100.0));` |
| **Interest Rates** | `YieldTermStructure` | Risk-free and dividend yield curves | `flatRate(today, rRate, dc)` |
| **Volatility** | `BlackVolTermStructure` | Implied volatility surface | `flatVol(today, vol, dc)` |

Sources: [test-suite/europeanoption.cpp:338-347](), [test-suite/asianoptions.cpp:160-169]()

### Stochastic Processes

A stochastic process encapsulates the dynamics of the underlying asset. The `BlackScholesMertonProcess` combines market data to describe geometric Brownian motion with continuous dividend yield:

```mermaid
graph TB
    subgraph "BlackScholesMertonProcess"
        SpotQuote["Handle&lt;Quote&gt;<br/>spot price"]
        DivYield["Handle&lt;YieldTermStructure&gt;<br/>dividend yield"]
        RiskFree["Handle&lt;YieldTermStructure&gt;<br/>risk-free rate"]
        Vol["Handle&lt;BlackVolTermStructure&gt;<br/>volatility"]
    end
    
    SpotQuote --> BSMProcess["BlackScholesMertonProcess"]
    DivYield --> BSMProcess
    RiskFree --> BSMProcess
    Vol --> BSMProcess
    BSMProcess --> PricingEngine["Pricing Engines"]
    
    style BSMProcess fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: BlackScholesMertonProcess Structure**

Sources: [test-suite/europeanoption.cpp:360-364](), [ql/quantlib.hpp:36]()

### Instruments and Payoffs

Instruments define the contract being priced. A `VanillaOption` requires a payoff (defining the option type and strike) and an exercise (defining when it can be exercised):

```mermaid
graph LR
    Payoff["StrikedTypePayoff<br/>PlainVanillaPayoff(Call/Put, strike)"]
    Exercise["Exercise<br/>EuropeanExercise(maturityDate)"]
    Payoff --> Option["VanillaOption"]
    Exercise --> Option
    Engine["PricingEngine"] --> Option
    Option --> NPV["option.NPV()<br/>option.delta()<br/>option.gamma()"]
    
    style Option fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: VanillaOption Construction**

Sources: [test-suite/europeanoption.cpp:351-353](), [ql/instruments/vanillaoption.hpp:38-41]()

### Pricing Engines

Pricing engines implement the mathematical models for valuation. Different instruments and exercise styles require specific engines:

| Instrument Type | Exercise Style | Recommended Engine | Class Name |
|----------------|---------------|-------------------|------------|
| Vanilla Option | European | Analytic (Black-Scholes) | `AnalyticEuropeanEngine` |
| Vanilla Option | American | Finite Difference | `FdBlackScholesVanillaEngine` |
| Barrier Option | European | Analytic | `AnalyticBarrierEngine` |
| Asian Option | European | Monte Carlo | `MCDiscreteArithmeticAPEngine` |

Sources: [test-suite/europeanoption.cpp:365-366](), [test-suite/barrieroption.cpp:193-194]()

## A Complete Example: Pricing a European Call Option

The following example demonstrates the complete workflow for pricing a European call option using the Black-Scholes model. Each step is explained with its corresponding code entities.

### Step 1: Initialize the Environment

Set up the evaluation date and day counter convention:

```mermaid
graph LR
    Settings["Settings::instance()"] --> EvalDate["evaluationDate()"]
    DayCounter["DayCounter<br/>Actual360"] --> YearFrac["yearFraction()"]
    
    style Settings fill:#f9f9f9,stroke:#333
    style DayCounter fill:#f9f9f9,stroke:#333
```

**Diagram: Date and Time Configuration**

The `Settings` singleton manages the global evaluation date, while `DayCounter` objects convert calendar dates to year fractions for calculations.

Sources: [test-suite/europeanoption.cpp:339](), [test-suite/asianoptions.cpp:160]()

### Step 2: Define Market Data

Create market data quotes using `SimpleQuote` objects wrapped in `Handle` smart pointers for automatic update propagation:

```mermaid
graph TB
    subgraph "Market Data Creation Pattern"
        SQ1["SimpleQuote spot(100.0)"]
        SQ2["SimpleQuote qRate(0.05)"]
        SQ3["SimpleQuote rRate(0.08)"]
        SQ4["SimpleQuote vol(0.30)"]
    end
    
    SQ2 --> FlatRate1["flatRate(today, qRate, dc)"]
    SQ3 --> FlatRate2["flatRate(today, rRate, dc)"]
    SQ4 --> FlatVol["flatVol(today, vol, dc)"]
    
    FlatRate1 --> qTS["YieldTermStructure qTS"]
    FlatRate2 --> rTS["YieldTermStructure rTS"]
    FlatVol --> volTS["BlackVolTermStructure volTS"]
    
    style SQ1 fill:#f9f9f9,stroke:#333
    style qTS fill:#f9f9f9,stroke:#333
    style rTS fill:#f9f9f9,stroke:#333
    style volTS fill:#f9f9f9,stroke:#333
```

**Diagram: Market Data Initialization**

Key pattern: `SimpleQuote` objects hold mutable values, while term structure objects (created via `flatRate` and `flatVol` helper functions) provide the interface expected by processes and engines.

Sources: [test-suite/europeanoption.cpp:341-347](), [test-suite/asianoptions.cpp:163-169]()

### Step 3: Construct the Stochastic Process

Combine market data into a `BlackScholesMertonProcess`:

```mermaid
graph LR
    Quote["Handle&lt;Quote&gt;(spot)"] --> BSM
    QTS["Handle&lt;YieldTermStructure&gt;(qTS)"] --> BSM
    RTS["Handle&lt;YieldTermStructure&gt;(rTS)"] --> BSM
    VolTS["Handle&lt;BlackVolTermStructure&gt;(volTS)"] --> BSM
    BSM["BlackScholesMertonProcess<br/>stochProcess"] --> EngineConstruction["Engine Creation"]
    
    style BSM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Process Construction with Handles**

The `Handle<T>` template wraps shared pointers and provides observable semantics—when the underlying `SimpleQuote` values change, all dependent calculations are automatically invalidated.

Sources: [test-suite/europeanoption.cpp:360-364](), [ql/quantlib.hpp:20]()

### Step 4: Create the Option Contract

Define the payoff and exercise, then construct the option:

```mermaid
graph TB
    Strike[/"Real strike = 100.0"/]
    Type[/"Option::Type = Call"/]
    Maturity[/"Date exDate = today + 360"/]
    
    Strike --> Payoff["PlainVanillaPayoff<br/>payoff(type, strike)"]
    Type --> Payoff
    Maturity --> Exercise["EuropeanExercise<br/>exercise(exDate)"]
    
    Payoff --> Option["VanillaOption<br/>option(payoff, exercise)"]
    Exercise --> Option
    
    style Payoff fill:#f9f9f9,stroke:#333
    style Exercise fill:#f9f9f9,stroke:#333
    style Option fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Option Instantiation**

The `PlainVanillaPayoff` implements the standard max(S-K, 0) payoff for calls and max(K-S, 0) for puts. `EuropeanExercise` specifies a single exercise date at maturity.

Sources: [test-suite/europeanoption.cpp:351-353](), [test-suite/europeanoption.cpp:368-369]()

### Step 5: Attach Pricing Engine and Calculate

Create an appropriate engine, attach it to the option, and compute results:

```mermaid
graph LR
    Process["stochProcess"] --> Engine["AnalyticEuropeanEngine<br/>engine(stochProcess)"]
    Engine --> SetEngine["option.setPricingEngine(engine)"]
    SetEngine --> Calculate["Calculate Results"]
    Calculate --> NPV["option.NPV()"]
    Calculate --> Greeks["option.delta()<br/>option.gamma()<br/>option.vega()"]
    
    style Engine fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NPV fill:#f9f9f9,stroke:#333
    style Greeks fill:#f9f9f9,stroke:#333
```

**Diagram: Engine Attachment and Calculation**

The `AnalyticEuropeanEngine` uses closed-form Black-Scholes formulas. When `setPricingEngine()` is called, the engine registers itself with the option. Calling `NPV()` or any Greek method triggers the engine's `calculate()` method if results are stale.

Sources: [test-suite/europeanoption.cpp:365-366](), [test-suite/europeanoption.cpp:368-377]()

## Understanding Results and Greeks

After calculation, the option object provides access to both value and sensitivities:

| Method | Greek | Interpretation |
|--------|-------|----------------|
| `option.NPV()` | Value | Present value of the option |
| `option.delta()` | Δ (Delta) | ∂V/∂S - sensitivity to spot price |
| `option.gamma()` | Γ (Gamma) | ∂²V/∂S² - convexity of delta |
| `option.theta()` | Θ (Theta) | ∂V/∂t - time decay |
| `option.vega()` | ν (Vega) | ∂V/∂σ - sensitivity to volatility |
| `option.rho()` | ρ (Rho) | ∂V/∂r - sensitivity to interest rate |
| `option.dividendRho()` | ρ_div | ∂V/∂q - sensitivity to dividend yield |

The Greeks are computed analytically by the `AnalyticEuropeanEngine` using the `BlackCalculator` class, which implements the standard Black-Scholes formulas.

Sources: [test-suite/europeanoption.cpp:371-372](), [test-suite/europeanoption.cpp:462-469]()

## Working with Discrete Dividends

For options on assets with known discrete dividend payments, use `AnalyticDividendEuropeanEngine` instead:

```mermaid
graph TB
    DivSchedule["DividendSchedule dividends"]
    Dividend1["ext::shared_ptr&lt;Dividend&gt;"] --> DivSchedule
    Dividend2["ext::shared_ptr&lt;Dividend&gt;"] --> DivSchedule
    
    DivSchedule --> Engine["AnalyticDividendEuropeanEngine<br/>engine(process, dividends)"]
    Process["BlackScholesMertonProcess"] --> Engine
    
    Engine --> Option["option.setPricingEngine(engine)"]
    
    style Engine fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DivSchedule fill:#f9f9f9,stroke:#333
```

**Diagram: Discrete Dividend Handling**

The engine adjusts the spot price by subtracting the present value of dividends paid before expiration, then applies standard Black-Scholes pricing.

Sources: [ql/pricingengines/vanilla/analyticdividendeuropeanengine.cpp:34-56](), [ql/instruments/vanillaoption.cpp:69-72]()

## Common Patterns and Best Practices

### Using Handles for Observable Market Data

The `Handle<T>` template provides two key benefits:

1. **Lazy evaluation**: Calculations are only performed when results are requested
2. **Automatic invalidation**: When underlying quotes change, dependent calculations are marked stale

This pattern is implemented through the Observable/Observer design pattern documented in [Observable Pattern and Reactive Design](#2.6).

Sources: [ql/quantlib.hpp:20](), [test-suite/europeanoption.cpp:216-220]()

### Switching Between Pricing Methods

The same option can be priced with different engines by calling `setPricingEngine()` multiple times:

```mermaid
graph TB
    Option["VanillaOption option"] 
    
    Analytic["AnalyticEuropeanEngine"] --> Option
    FD["FdBlackScholesVanillaEngine"] --> Option
    MC["MCEuropeanEngine"] --> Option
    
    Option --> Result1["Analytic result"]
    Option --> Result2["FD result"]
    Option --> Result3["MC result"]
    
    style Option fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Engine Interchangeability**

This flexibility allows validation of results across different numerical methods and comparison of performance characteristics.

Sources: [test-suite/europeanoption.cpp:365-390](), [test-suite/europeanoption.cpp:192-193]()

### Handling Different Exercise Styles

The appropriate engine depends on the exercise type:

- **European**: `AnalyticEuropeanEngine` for speed, `FdBlackScholesVanillaEngine` for flexibility
- **American**: `FdBlackScholesVanillaEngine` or `BinomialVanillaEngine` (no analytic solution exists)
- **Bermudan**: `FdBlackScholesVanillaEngine` or `BinomialVanillaEngine`

The instrument class hierarchy ensures type safety—attempting to price American options with European-only engines will fail at runtime with a clear error message.

Sources: [ql/instruments/vanillaoption.cpp:67-83](), [test-suite/europeanoption.cpp:118-183]()

## Including QuantLib in Your Project

### Using the Aggregate Header

For convenience, include the complete library with a single header:

```cpp
#include <ql/quantlib.hpp>
```

This includes all core components via [ql/quantlib.hpp:1-59](). For production code, include only specific headers to reduce compilation time.

Sources: [ql/quantlib.hpp:1-59]()

### Essential Headers for Basic Usage

For a minimal setup, include:

```cpp
#include <ql/settings.hpp>               // Global settings
#include <ql/time/daycounters/actual360.hpp>  // Day counter
#include <ql/quotes/simplequote.hpp>     // Market quotes
#include <ql/termstructures/yield/flatforward.hpp>  // Yield curves
#include <ql/termstructures/volatility/equityfx/blackconstantvol.hpp>  // Volatility
#include <ql/processes/blackscholesprocess.hpp>  // Stochastic process
#include <ql/instruments/vanillaoption.hpp>  // Instrument
#include <ql/pricingengines/vanilla/analyticeuropeanengine.hpp>  // Engine
```

Sources: [ql/quantlib.hpp:4-58]()

## Next Steps

After mastering the basic European option example, explore:

- **Exotic Options**: See [Option Pricing Examples](#9.2) for Asian, Barrier, and Basket options
- **Fixed Income**: Learn bond and swap pricing in [Fixed Income Examples](#9.3)  
- **Advanced Models**: Explore stochastic volatility and market models in [Advanced Modeling Examples](#9.4)
- **Calibration**: Understand how to fit models to market data in [Market Models and Calibration](#2.5)
- **Term Structures**: Dive into yield curve construction in [Term Structures and Yield Curves](#2.1)

The test suite files provide additional working examples for every instrument type and pricing method supported by the library.

Sources: [test-suite/europeanoption.cpp](), [test-suite/asianoptions.cpp](), [test-suite/barrieroption.cpp]()

---

# Page: Option Pricing Examples

# Option Pricing Examples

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



This document demonstrates option pricing across different models and instrument types using QuantLib's example programs. The examples showcase equity options, interest rate options (swaptions), convertible bonds, and discrete hedging strategies. Each example compares multiple pricing engines and models, from analytical formulas to Monte Carlo simulation. For basic QuantLib usage patterns, see page 6.1. For fixed income examples, see page 6.3.

## QuantLib Option Pricing Architecture

QuantLib's option pricing examples demonstrate the modular architecture where instruments, exercises, and pricing engines are combined to value complex derivatives:

### Core Option Components

```mermaid
graph TB
    subgraph "Instruments"
        VO["VanillaOption"] --> NPV["NPV()"]
        BO["BarrierOption"] --> NPV
        CBB["ConvertibleFixedCouponBond"] --> NPV
        NDS["NonstandardSwaption"] --> NPV
    end
    
    subgraph "Exercises"
        EE["EuropeanExercise"] --> VO
        AE["AmericanExercise"] --> VO
        BE["BermudanExercise"] --> VO
        RE["RebatedExercise"] --> CBB
    end
    
    subgraph "Pricing Engines"
        AEE["AnalyticEuropeanEngine"] --> VO
        BAE["BaroneAdesiWhaleyEngine"] --> VO
        BSE["BjerksundStenslandEngine"] --> VO
        BVE["BinomialVanillaEngine"] --> VO
        FDVE["FdBlackScholesVanillaEngine"] --> VO
        MCE["MCEuropeanEngine"] --> VO
        G1SE["Gaussian1dSwaptionEngine"] --> NDS
        BCE["BinomialConvertibleEngine"] --> CBB
    end
    
    subgraph "Stochastic Processes"
        BSP["BlackScholesMertonProcess"] --> AEE
        BSP --> BAE
        BSP --> BSE
        BSP --> BVE
        BSP --> FDVE
        BSP --> MCE
        BSP --> BCE
        GSR["Gsr"] --> G1SE
        HW["HullWhite"] --> G1SE
    end
```

Sources: [Examples/EquityOption/EquityOption.cpp:24-44](), [Examples/BermudanSwaption/BermudanSwaption.cpp:26-44](), [Examples/ConvertibleBonds/ConvertibleBonds.cpp:25-29](), [Examples/Gaussian1dModels/Gaussian1dModels.cpp:24-44]()

### Pricing Engine Categories

The examples demonstrate four main categories of pricing engines:

| Category | Engines | Best For |
|----------|---------|----------|
| **Analytical** | `AnalyticEuropeanEngine`, `AnalyticHestonEngine`, `BatesEngine` | European options with closed-form solutions |
| **Approximation** | `BaroneAdesiWhaleyEngine`, `BjerksundStenslandEngine`, `QdFpAmericanEngine` | American options requiring fast pricing |
| **Tree Methods** | `BinomialVanillaEngine<JarrowRudd>`, `BinomialVanillaEngine<CoxRossRubinstein>` | American/Bermudan options with early exercise |
| **Numerical** | `FdBlackScholesVanillaEngine`, `MCEuropeanEngine`, `MCAmericanEngine` | Complex payoffs and path-dependent options |

Sources: [Examples/EquityOption/EquityOption.cpp:122-392]()

## Equity Option Pricing Example

The `Examples/EquityOption/EquityOption.cpp` demonstrates comprehensive option pricing with multiple engines. This example prices European, Bermudan, and American options using the same underlying setup but different pricing engines.

### Market Data Setup

```mermaid
graph LR
    subgraph "Market Data Construction"
        TODAY["todaysDate = Date(15, May, 1998)"] --> SETUP
        SETUP["Settings::instance().evaluationDate()"] --> BSP
        
        UQ["underlyingH = makeQuoteHandle(36)"] --> BSP
        RF["flatTermStructure\n(riskFreeRate = 0.06)"] --> BSP
        DY["flatDividendTS\n(dividendYield = 0.00)"] --> BSP
        VOL["flatVolTS\n(volatility = 0.20)"] --> BSP
        
        BSP["BlackScholesMertonProcess"] --> ENGINES
        ENGINES["Multiple Pricing Engines"] --> RESULTS["NPV Comparison"]
    end
```

Sources: [Examples/EquityOption/EquityOption.cpp:53-112]()

### Engine Comparison Results

The example creates three option types and prices them with different engines:

| Engine Type | European | Bermudan | American | Implementation |
|-------------|----------|----------|----------|----------------|
| **Black-Scholes** | ✓ | - | - | `AnalyticEuropeanEngine` |
| **Heston** | ✓ | - | - | `AnalyticHestonEngine` |
| **Bates** | ✓ | - | - | `BatesEngine` |
| **Barone-Adesi/Whaley** | - | - | ✓ | `BaroneAdesiWhaleyEngine` |
| **Bjerksund/Stensland** | - | - | ✓ | `BjerksundStenslandEngine` |
| **QD+ Fixed-Point** | - | - | ✓ | `QdFpAmericanEngine` |
| **Finite Differences** | ✓ | ✓ | ✓ | `FdBlackScholesVanillaEngine` |
| **Binomial Trees** | ✓ | ✓ | ✓ | `BinomialVanillaEngine<T>` |
| **Monte Carlo** | ✓ | - | ✓ | `MCEuropeanEngine`, `MCAmericanEngine` |

Sources: [Examples/EquityOption/EquityOption.cpp:122-392]()

### Advanced Pricing Models

The example demonstrates advanced stochastic volatility models beyond Black-Scholes:

#### Heston Model Implementation
```cpp
// Heston process setup
auto hestonProcess = ext::make_shared<HestonProcess>(
    flatTermStructure, flatDividendTS, underlyingH, 
    volatility*volatility,  // initial variance
    1.0,                    // kappa (mean reversion speed)
    volatility*volatility,  // theta (long-term variance)
    0.001,                  // sigma (vol of vol)
    0.0);                   // rho (correlation)

auto hestonModel = ext::make_shared<HestonModel>(hestonProcess);
europeanOption.setPricingEngine(ext::make_shared<AnalyticHestonEngine>(hestonModel));
```

#### Bates Model (Jump-Diffusion)
```cpp
// Bates process with jumps
auto batesProcess = ext::make_shared<BatesProcess>(
    flatTermStructure, flatDividendTS, underlyingH,
    volatility*volatility,  // initial variance
    1.0,                    // kappa
    volatility*volatility,  // theta  
    0.001,                  // sigma
    0.0,                    // rho
    1e-14, 1e-14, 1e-14);  // jump parameters

auto batesModel = ext::make_shared<BatesModel>(batesProcess);
europeanOption.setPricingEngine(ext::make_shared<BatesEngine>(batesModel));
```

Sources: [Examples/EquityOption/EquityOption.cpp:148-175]()

## Discrete Hedging Analysis

The `Examples/DiscreteHedging/DiscreteHedging.cpp` example demonstrates the replication error when hedging options with discrete rebalancing, following Derman & Kamal's research on discrete hedging corrections.

### Hedging Simulation Architecture

```mermaid
graph TB
    subgraph "Discrete Hedging Components"
        RE["ReplicationError\n(main class)"] --> RPC
        RPC["ReplicationPathPricer\n(PathPricer implementation)"] --> MCS
        
        BGR["BoxMullerGaussianRng"] --> PSRSG
        MTUR["MersenneTwisterUniformRng"] --> BGR
        PSRSG["PseudoRandom::rsg_type"] --> PG
        
        BSP["BlackScholesMertonProcess"] --> PG
        PG["SingleVariate::path_generator_type"] --> MCS
        MCS["MonteCarloModel"] --> STATS["Statistics\n(P&L distribution)"]
    end
    
    subgraph "Path Pricing Logic"
        PATH["Path"] --> HEDGE["Delta Hedging\nat each time step"]
        HEDGE --> PL["Final P&L\n(money_account)"]
        BC["BlackCalculator\n(for delta calculation)"] --> HEDGE
    end
```

### Replication Error Calculation

The example implements a custom `PathPricer` that calculates the P&L from discrete delta hedging:

| Hedging Component | Implementation |
|-------------------|----------------|
| **Initial Setup** | Sell option at Black-Scholes price, buy delta shares |
| **Rebalancing** | Recalculate delta using `BlackCalculator`, adjust position |
| **Money Account** | Accrue interest at risk-free rate between rebalances |
| **Final P&L** | Deliver option payoff, unwind hedge, calculate total P&L |

The `operator()` method in `ReplicationPathPricer` implements the complete discrete hedging strategy along each Monte Carlo path.

Sources: [Examples/DiscreteHedging/DiscreteHedging.cpp:126-285](), [Examples/DiscreteHedging/DiscreteHedging.cpp:289-367]()

## Interest Rate Options: Bermudan Swaptions

The `Examples/BermudanSwaption/BermudanSwaption.cpp` example demonstrates calibrating short-rate models to swaption volatilities and pricing Bermudan swaptions. This showcases interest rate option pricing with multiple models.

### Model Calibration Framework

```mermaid
graph TB
    subgraph "Market Data Input"
        SVG["swaptionVols[]\n(5x5 volatility grid)"] --> SH
        SL["swapLengths[]\n(1Y, 2Y, 3Y, 4Y, 5Y)"] --> SH
        SM["swaptionMaturities\n(1Y, 2Y, 3Y, 4Y, 5Y)"] --> SH
        
        SH["SwaptionHelper\n(calibration instruments)"] --> MODELS
    end
    
    subgraph "Short-Rate Models"
        G2M["G2\n(two-factor)"] --> G2E["G2SwaptionEngine"]
        HWM["HullWhite\n(one-factor)"] --> JSE["JamshidianSwaptionEngine"]
        HWM --> TSE["TreeSwaptionEngine"] 
        BKM["BlackKarasinski\n(one-factor)"] --> TSE
        
        G2E --> CALIB["calibrateModel()"]
        JSE --> CALIB
        TSE --> CALIB
    end
    
    subgraph "Bermudan Pricing"
        CALIB --> BSWAPTION["Bermudan Swaption\n(ATM, OTM, ITM)"]
        FDG2["FdG2SwaptionEngine"] --> BSWAPTION
        FDHW["FdHullWhiteSwaptionEngine"] --> BSWAPTION
    end
```

### Model-Specific Implementations

| Model | Analytical Engine | Tree Engine | FD Engine | Calibration Method |
|-------|------------------|-------------|-----------|-------------------|
| **G2++** | `G2SwaptionEngine` | `TreeSwaptionEngine` | `FdG2SwaptionEngine` | Analytic calibration |
| **Hull-White** | `JamshidianSwaptionEngine` | `TreeSwaptionEngine` | `FdHullWhiteSwaptionEngine` | Analytic + numerical |
| **Black-Karasinski** | - | `TreeSwaptionEngine` | - | Tree-based only |

The example uses `LevenbergMarquardt` optimization with `calibrateModel()` to fit model parameters to market swaption volatilities.

Sources: [Examples/BermudanSwaption/BermudanSwaption.cpp:192-245](), [Examples/BermudanSwaption/BermudanSwaption.cpp:64-90]()

## Convertible Bonds

The `Examples/ConvertibleBonds/ConvertibleBonds.cpp` example demonstrates pricing convertible bonds using various binomial tree implementations. Convertible bonds combine bond and option features, requiring sophisticated tree methods for accurate pricing.

### Convertible Bond Setup

```mermaid
graph TB
    subgraph "Convertible Bond Components"
        SCHEDULE["Schedule\n(coupon payment dates)"] --> CFB
        COUPONS["coupons[]\n(fixed coupon rates)"] --> CFB
        CALLS["CallabilitySchedule\n(call dates and prices)"] --> CFB
        CONVR["conversionRatio\n(shares per bond)"] --> CFB
        
        CFB["ConvertibleFixedCouponBond"] --> PRICING
    end
    
    subgraph "Market Data"
        UQ["underlying = 36.0"] --> BSP
        RF["riskFreeRate = 0.06"] --> BSP  
        DIV["dividendYield = 0.02"] --> BSP
        VOL["volatility = 0.20"] --> BSP
        
        BSP["BlackScholesMertonProcess"] --> BCE
        CS["creditSpread = 0.005"] --> BCE
        DIVS["DividendSchedule"] --> BCE
    end
    
    subgraph "Tree Engines"
        BCE["BinomialConvertibleEngine<T>"] --> PRICING["NPV Calculation"]
        JR["JarrowRudd"] --> BCE
        CRR["CoxRossRubinstein"] --> BCE
        AEQP["AdditiveEQPBinomialTree"] --> BCE
        TRI["Trigeorgis"] --> BCE
        TIAN["Tian"] --> BCE
        LR["LeisenReimer"] --> BCE
        JOSHI["Joshi4"] --> BCE
    end
```

### Tree Method Comparison

The example compares seven different binomial tree implementations for both European and American exercise:

| Tree Method | European NPV | American NPV | Characteristics |
|-------------|--------------|--------------|-----------------|
| **Jarrow-Rudd** | Calculated | Calculated | Simple implementation |
| **Cox-Ross-Rubinstein** | Calculated | Calculated | Most common in practice |  
| **Additive EQP** | Calculated | Calculated | Equal probabilities |
| **Trigeorgis** | Calculated | Calculated | Log-normal matching |
| **Tian** | Calculated | Calculated | Third moment matching |
| **Leisen-Reimer** | Calculated | Calculated | Higher-order convergence |
| **Joshi** | Calculated | Calculated | Optimized for barrier options |

Each engine uses the Tsiveriotis-Fernandes method to handle the conversion feature and credit risk.

Sources: [Examples/ConvertibleBonds/ConvertibleBonds.cpp:178-246](), [Examples/ConvertibleBonds/ConvertibleBonds.cpp:36-106]()

## Advanced Interest Rate Models

The `Examples/Gaussian1dModels/Gaussian1dModels.cpp` example demonstrates advanced Gaussian one-factor models for pricing non-standard swaptions and callable bonds. This example shows model calibration, basket generation, and exotic instrument pricing.

### Gaussian 1D Model Architecture  

```mermaid
graph TB
    subgraph "Market Setup"
        YTS6M["yts6m\n(Euribor 6M curve)"] --> GSR
        YTSOIS["ytsOis\n(OIS discounting curve)"] --> GSR
        SWVOL["swaptionVol\n(flat volatility)"] --> CALIB
    end
    
    subgraph "GSR Model"
        GSR["Gsr\n(Gaussian Short Rate)"] --> ENGINES
        STEPD["stepDates[]\n(volatility pillars)"] --> GSR
        SIGMAS["sigmas[]\n(piecewise volatility)"] --> GSR
        REV["reversion = 0.01"] --> GSR
    end
    
    subgraph "Pricing Engines"
        G1SE["Gaussian1dSwaptionEngine"] --> SWAPTION
        G1NSE["Gaussian1dNonstandardSwaptionEngine"] --> NSSWAPTION
        G1FFSE["Gaussian1dFloatFloatSwaptionEngine"] --> FFSWAP
        
        ENGINES --> G1SE
        ENGINES --> G1NSE  
        ENGINES --> G1FFSE
    end
    
    subgraph "Instruments"
        SWAPTION["Standard Swaptions\n(calibration)"] --> CALIB["calibrateVolatilitiesIterative()"]
        NSSWAPTION["NonstandardSwaption\n(Bermudan)"] --> NPV1["NPV()"]
        FFSWAP["FloatFloatSwaption\n(CMS vs Euribor)"] --> NPV2["NPV()"]
    end
```

### Calibration Basket Generation

The example demonstrates two basket generation modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Naive** | ATM swaptions at exercise dates | Standard calibration |
| **MaturityStrikeByDeltaGamma** | Match NPV, delta, gamma of underlying swaps | Exotic instrument hedging |

The `calibrationBasket()` method generates `SwaptionHelper` objects that match the characteristics of the exotic instrument being priced.

### Advanced Instrument Features

The example prices several complex instruments:
- **Amortizing swaptions** with declining notional schedules
- **Callable bonds** with rebated exercise (using `RebatedExercise`)
- **CMS vs Euribor swaptions** with different leg frequencies
- **Credit spread adjustments** via OAS parameter

Sources: [Examples/Gaussian1dModels/Gaussian1dModels.cpp:194-275](), [Examples/Gaussian1dModels/Gaussian1dModels.cpp:467-524]()

## Practical Examples

### Example 1: Option Engine Comparison

The `Examples/EquityOption` example provides a comprehensive comparison of different pricing engines for European, Bermudan, and American options:

| Method                          | European | Bermudan | American |
|---------------------------------|----------|----------|----------|
| Analytic                        | ✓        | -        | -        |
| Barone-Adesi-Whaley             | -        | -        | ✓        |
| Bjerksund-Stensland             | -        | -        | ✓        |
| Integral                        | ✓        | -        | -        |
| Finite differences              | ✓        | ✓        | ✓        |
| Binomial Jarrow-Rudd            | ✓        | ✓        | ✓        |
| Binomial Cox-Ross-Rubinstein    | ✓        | ✓        | ✓        |
| Monte Carlo                     | ✓        | -        | -        |

Sources: [Examples/EquityOption/EquityOption.cpp:45-190]()

### Example 2: Discrete Hedging

The `Examples/DiscreteHedging` demonstrates how to simulate hedging an option at discrete intervals, calculating P&L and comparing with theoretical continuous hedging:

```mermaid
graph TD
    subgraph "Discrete Hedging Simulation"
        S1["Set up option parameters"] --> S2
        S2["Calculate option value"] --> S3
        S3["Compute delta hedge ratio"] --> S4
        S4["Simulate price paths"] --> S5
        S5["Rebalance portfolio at\ndiscrete intervals"] --> S6
        S6["Calculate P&L at maturity"] --> S7
        S7["Analyze hedging error"]
    end
```

Sources: [Examples/DiscreteHedging/DiscreteHedging.cpp:67-124](). [Examples/DiscreteHedging/DiscreteHedging.cpp:194-285]()

### Example 3: Bermudan Swaption Calibration

The `Examples/BermudanSwaption` example demonstrates calibrating interest rate models and pricing Bermudan swaptions:

```mermaid
graph TB
    subgraph "Bermudan Swaption Example"
        S1["Define market data\n(swap rates, vols)"] --> S2
        S2["Create calibration instruments\n(European swaptions)"] --> S3
        S3["Calibrate models\n(Hull-White, G2, etc.)"] --> S4
        S4["Create Bermudan exercise schedule"] --> S5
        S5["Price Bermudan swaption\nwith calibrated models"]
    end
```

Sources: [Examples/BermudanSwaption/BermudanSwaption.cpp:92-202](). [Examples/BermudanSwaption/BermudanSwaption.cpp:248-286]()

## Performance Considerations

When implementing option pricing, consider these performance trade-offs:

| Method              | Speed      | Accuracy   | Flexibility | Best For                          |
|---------------------|------------|------------|-------------|-----------------------------------|
| Analytic formulas   | Very fast  | Exact      | Limited     | European options, simple models   |
| Tree methods        | Medium     | Good       | High        | American/Bermudan options         |
| Finite differences  | Medium-slow| Very good  | Very high   | Complex payoffs, barriers         |
| Monte Carlo         | Slow       | Adjustable | Highest     | Path-dependent, multi-asset       |
| Quadrature methods  | Fast       | Very good  | Medium      | American options (recent addition)|

Sources: [Examples/EquityOption/EquityOption.cpp:45-190](). [ql/pricingengines/vanilla/qdfpamericanengine.hpp:1-50]()

## Conclusion

QuantLib provides a comprehensive framework for pricing a wide variety of options. The key to effective option pricing is selecting the appropriate combinations of:
1. Option type (Vanilla, Asian, Barrier, etc.)
2. Payoff type (Plain vanilla, Digital, etc.)
3. Exercise style (European, American, Bermudan)
4. Pricing engine (Analytical, Tree, FD, MC)

For complex or performance-critical applications, consider comparing results from multiple pricing engines to ensure accuracy and efficiency.

---

# Page: Fixed Income Examples

# Fixed Income Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.sln](QuantLib.sln)
- [test-suite/cms.cpp](test-suite/cms.cpp)
- [test-suite/swaptionvolatilitycube.cpp](test-suite/swaptionvolatilitycube.cpp)

</details>



## Purpose and Scope

This page documents the comprehensive set of fixed income examples in QuantLib, demonstrating practical implementation of bond pricing, yield curve construction, interest rate derivatives valuation, and advanced fixed income analytics. These examples showcase real-world applications of QuantLib's fixed income capabilities, from basic bond mathematics to sophisticated derivative pricing models.

For general option pricing examples, see [Option Pricing Examples](#6.2). For information about the underlying mathematical infrastructure, see [Mathematical Infrastructure](#2.6).

## Core Fixed Income Instruments

QuantLib's fixed income examples cover the fundamental building blocks of fixed income markets, demonstrating both vanilla and complex instrument pricing.

### Bond Pricing Framework

The bond pricing examples demonstrate QuantLib's comprehensive bond analytics capabilities:

```mermaid
graph TB
    subgraph "Bond Types"
        ZCB["ZeroCouponBond"]
        FRB["FixedRateBond"] 
        FLB["FloatingRateBond"]
        CB["CallableBond"]
        CONV["ConvertibleBond"]
    end
    
    subgraph "Pricing Engines"
        DBE["DiscountingBondEngine"]
        TCBE["TreeCallableBondEngine"]
        BCE["BinomialConvertibleEngine"]
    end
    
    subgraph "Term Structures"
        YTS["YieldTermStructure"]
        HWTS["HullWhiteTermStructure"]
        VOLTS["VolatilityTermStructure"]
    end
    
    ZCB --> DBE
    FRB --> DBE
    FLB --> DBE
    CB --> TCBE
    CONV --> BCE
    
    DBE --> YTS
    TCBE --> HWTS
    BCE --> VOLTS
```

**Basic Bond Examples**

The `Bonds.cpp` example demonstrates three fundamental bond types:

| Bond Type | Key Features | Pricing Engine |
|-----------|--------------|----------------|
| Zero Coupon | Single payment at maturity | `DiscountingBondEngine` |
| Fixed Rate | Regular coupon payments | `DiscountingBondEngine` |
| Floating Rate | Variable coupon based on index | `DiscountingBondEngine` + `CouponPricer` |

Sources: [Examples/Bonds/Bonds.cpp:271-330]()

### Advanced Bond Instruments

**Callable Bonds**

The callable bond example shows Hull-White model pricing for bonds with embedded call options:

```mermaid
graph LR
    CB["CallableFixedRateBond"] --> TCBE["TreeCallableBondEngine"]
    TCBE --> HW["HullWhite Model"]
    HW --> YTS["YieldTermStructure"]
    CB --> CS["CallabilitySchedule"]
    CS --> CALL["Callability Options"]
```

Sources: [Examples/CallableBonds/CallableBonds.cpp:168-172]()

**Convertible Bonds**

Convertible bonds combine debt and equity features, priced using binomial tree methods:

```mermaid
graph TD
    CONV["ConvertibleFixedCouponBond"] --> BCE["BinomialConvertibleEngine"]
    BCE --> BSM["BlackScholesMertonProcess"]
    BCE --> CS["CallabilitySchedule"] 
    BCE --> DS["DividendSchedule"]
    
    BSM --> STOCK["Underlying Stock Process"]
    CS --> CALL["Call Provisions"]
    CS --> PUT["Put Provisions"]
```

Sources: [Examples/ConvertibleBonds/ConvertibleBonds.cpp:168-176]()

## Yield Curve Construction

QuantLib provides multiple approaches to yield curve construction, from bootstrapping to sophisticated fitting methods.

### Bootstrapping Methods

The basic approach uses rate helpers to bootstrap yield curves from market instruments:

```mermaid
graph TB
    subgraph "Market Instruments"
        DEP["Deposits"]
        FRA["FRAs"] 
        SWAP["Swaps"]
        BOND["Bonds"]
    end
    
    subgraph "Rate Helpers"
        DH["DepositRateHelper"]
        FH["FraRateHelper"]
        SH["SwapRateHelper"]
        BH["BondHelper"]
    end
    
    subgraph "Curve Construction"
        PWC["PiecewiseYieldCurve"]
        INTERP["Interpolation Methods"]
    end
    
    DEP --> DH
    FRA --> FH
    SWAP --> SH
    BOND --> BH
    
    DH --> PWC
    FH --> PWC
    SH --> PWC
    BH --> PWC
    
    PWC --> INTERP
```

Sources: [Examples/FRA/FRA.cpp:141-151](), [Examples/Bonds/Bonds.cpp:175-176]()

### Advanced Curve Fitting

The `FittedBondCurve` example demonstrates multiple sophisticated fitting methodologies:

| Fitting Method | Key Features | Use Case |
|----------------|--------------|----------|
| `ExponentialSplinesFitting` | Smooth exponential basis | General purpose |
| `SimplePolynomialFitting` | Polynomial basis functions | Short-term fitting |
| `NelsonSiegelFitting` | Nelson-Siegel parameterization | Central bank curves |
| `CubicBSplinesFitting` | B-spline basis with knots | Complex curve shapes |
| `SvenssonFitting` | Extended Nelson-Siegel | Long-term extrapolation |

```mermaid
graph TD
    BONDS["Bond Market Data"] --> HELPERS["BondHelpers"]
    HELPERS --> FBDC["FittedBondDiscountCurve"]
    
    subgraph "Fitting Methods"
        ES["ExponentialSplinesFitting"]
        SP["SimplePolynomialFitting"] 
        NS["NelsonSiegelFitting"]
        CBS["CubicBSplinesFitting"]
        SV["SvenssonFitting"]
    end
    
    FBDC --> ES
    FBDC --> SP
    FBDC --> NS
    FBDC --> CBS
    FBDC --> SV
```

Sources: [Examples/FittedBondCurve/FittedBondCurve.cpp:169-241]()

## Interest Rate Derivatives

### Forward Rate Agreements

FRAs represent the building blocks of interest rate derivative markets:

```mermaid
graph LR
    FRA["ForwardRateAgreement"] --> INDEX["IborIndex"]
    FRA --> CURVE["YieldTermStructure"]
    
    INDEX --> FIXING["Fixing Calendar"]
    INDEX --> DC["DayCounter"]
    
    CURVE --> BOOTSTRAP["Bootstrapped from FRA Quotes"]
```

The FRA example demonstrates:
- Term structure construction from FRA quotes
- FRA pricing and NPV calculation  
- Sensitivity analysis with rate shifts

Sources: [Examples/FRA/FRA.cpp:180-183]()

### Interest Rate Swaps and Swaptions

**Bermudan Swaptions**

The Bermudan swaption example showcases multiple short-rate models:

```mermaid
graph TD
    BS["BermudanSwaption"] --> UND["Underlying VanillaSwap"]
    BS --> EX["BermudanExercise"]
    
    subgraph "Pricing Models"
        G2["G2 Model"]
        HW["HullWhite Model"] 
        BK["BlackKarasinski Model"]
    end
    
    subgraph "Pricing Engines"
        G2E["G2SwaptionEngine"]
        JSE["JamshidianSwaptionEngine"]
        TSE["TreeSwaptionEngine"]
    end
    
    BS --> G2E
    BS --> JSE
    BS --> TSE
    
    G2E --> G2
    JSE --> HW
    TSE --> BK
```

The example includes model calibration to swaption volatilities and comparison of pricing methods.

Sources: [Examples/BermudanSwaption/BermudanSwaption.cpp:194-245]()

**Credit-Adjusted Swaps**

The CVA example demonstrates counterparty risk adjustment for interest rate swaps:

```mermaid
graph TB
    SWAP["VanillaSwap"] --> CVAENG["CounterpartyAdjSwapEngine"]
    CVAENG --> YTS["YieldTermStructure"]
    CVAENG --> HZTS["HazardRateTermStructure"]
    CVAENG --> RR["Recovery Rate"]
    CVAENG --> VOL["Black Volatility"]
    
    HZTS --> PD["Default Probabilities"]
    RR --> LOSS["Loss Given Default"]
```

Sources: [Examples/CVAIRS/CVAIRS.cpp:127-142]()

## Advanced Analytics

### Gaussian 1D Models

The Gaussian 1D framework provides a unified approach to pricing complex interest rate derivatives:

```mermaid
graph TD
    subgraph "Models"
        GSR["Gsr Model"]
        MF["MarkovFunctional Model"]
    end
    
    subgraph "Instruments"
        NS["NonstandardSwaption"]
        FF["FloatFloatSwaption"]
        BERMU["BermudanSwaption"]
    end
    
    subgraph "Engines"
        G1SE["Gaussian1dSwaptionEngine"]
        G1NSE["Gaussian1dNonstandardSwaptionEngine"] 
        G1FFE["Gaussian1dFloatFloatSwaptionEngine"]
    end
    
    GSR --> G1SE
    GSR --> G1NSE
    GSR --> G1FFE
    
    NS --> G1NSE
    FF --> G1FFE
    BERMU --> G1SE
```

Sources: [Examples/Gaussian1dModels/Gaussian1dModels.cpp:215-224]()

### Repo Transactions

Repo calculations using bond forwards demonstrate funding and collateral management:

```mermaid
graph LR
    REPO["Repo Transaction"] --> BF["BondForward"]
    BF --> BOND["FixedRateBond"]
    BF --> REPOCURVE["Repo Rate Curve"]
    
    BF --> CLEAN["Clean Forward Price"]
    BF --> DIRTY["Dirty Forward Price"]
    BF --> INCOME["Spot Income"]
```

Sources: [Examples/Repo/Repo.cpp:141-143]()

## Implementation Patterns

### Engine-Instrument Separation

QuantLib's fixed income examples consistently demonstrate the separation between instruments and pricing engines:

```mermaid
graph TB
    subgraph "Instruments"
        BOND["Bond"]
        SWAP["Swap"]
        SWAPTION["Swaption"]
    end
    
    subgraph "Engines"
        DISC["Discounting Engines"]
        TREE["Tree Engines"]
        MC["Monte Carlo Engines"]
        ANALYTIC["Analytic Engines"]
    end
    
    subgraph "Market Data"
        CURVES["Yield Curves"]
        VOLS["Volatility Surfaces"]
        MODELS["Interest Rate Models"]
    end
    
    BOND --> DISC
    SWAP --> DISC
    SWAPTION --> TREE
    SWAPTION --> ANALYTIC
    
    DISC --> CURVES
    TREE --> MODELS
    ANALYTIC --> VOLS
```

### Term Structure Management

The examples show consistent patterns for term structure usage:

1. **Construction** from market helpers
2. **Bootstrapping** or fitting to market data  
3. **Interpolation** for missing tenors
4. **Extrapolation** beyond available data

Sources: [Examples/FittedBondCurve/FittedBondCurve.cpp:164-177](), [Examples/Bonds/Bonds.cpp:175-177]()

## Key Classes and Methods

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `FixedRateBond` | Fixed coupon bond | `cleanPrice()`, `yield()`, `accruedAmount()` |
| `FloatingRateBond` | Variable coupon bond | `nextCouponRate()`, `previousCouponRate()` |
| `CallableFixedRateBond` | Bond with call options | Inherits from `FixedRateBond` |
| `ConvertibleFixedCouponBond` | Convertible bond | Combines bond and option features |
| `VanillaSwap` | Interest rate swap | `fairRate()`, `fixedLegNPV()`, `floatingLegNPV()` |
| `Swaption` | Swap option | Inherits from `Option` |
| `ForwardRateAgreement` | FRA contract | `forwardRate()`, `amount()` |

Sources: [Examples/Bonds/Bonds.cpp:288-328](), [Examples/ConvertibleBonds/ConvertibleBonds.cpp:168-176](), [Examples/FRA/FRA.cpp:180-183]()

---

# Page: Advanced Modeling Examples

# Advanced Modeling Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantLib.sln](QuantLib.sln)
- [ql/math/optimization/spherecylinder.cpp](ql/math/optimization/spherecylinder.cpp)
- [ql/math/optimization/spherecylinder.hpp](ql/math/optimization/spherecylinder.hpp)
- [ql/models/marketmodels/models/abcdvol.cpp](ql/models/marketmodels/models/abcdvol.cpp)
- [ql/models/marketmodels/models/alphafinder.cpp](ql/models/marketmodels/models/alphafinder.cpp)
- [ql/models/marketmodels/models/alphafinder.hpp](ql/models/marketmodels/models/alphafinder.hpp)
- [ql/models/marketmodels/models/alphaform.hpp](ql/models/marketmodels/models/alphaform.hpp)
- [ql/models/marketmodels/models/alphaformconcrete.cpp](ql/models/marketmodels/models/alphaformconcrete.cpp)
- [ql/models/marketmodels/models/alphaformconcrete.hpp](ql/models/marketmodels/models/alphaformconcrete.hpp)
- [ql/models/marketmodels/models/capletcoterminalalphacalibration.cpp](ql/models/marketmodels/models/capletcoterminalalphacalibration.cpp)
- [ql/models/marketmodels/models/capletcoterminalalphacalibration.hpp](ql/models/marketmodels/models/capletcoterminalalphacalibration.hpp)
- [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp](ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp)
- [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.hpp](ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.hpp)
- [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp](ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp)
- [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.hpp](ql/models/marketmodels/models/capletcoterminalswaptioncalibration.hpp)
- [ql/models/marketmodels/models/flatvol.cpp](ql/models/marketmodels/models/flatvol.cpp)
- [test-suite/marketmodel.cpp](test-suite/marketmodel.cpp)
- [test-suite/marketmodel_cms.cpp](test-suite/marketmodel_cms.cpp)
- [test-suite/marketmodel_smm.cpp](test-suite/marketmodel_smm.cpp)
- [test-suite/marketmodel_smmcapletalphacalibration.cpp](test-suite/marketmodel_smmcapletalphacalibration.cpp)
- [test-suite/marketmodel_smmcapletcalibration.cpp](test-suite/marketmodel_smmcapletcalibration.cpp)
- [test-suite/marketmodel_smmcaplethomocalibration.cpp](test-suite/marketmodel_smmcaplethomocalibration.cpp)
- [test-suite/swapforwardmappings.cpp](test-suite/swapforwardmappings.cpp)

</details>



## Purpose and Scope

This page documents advanced example programs in QuantLib that demonstrate sophisticated modeling techniques beyond basic option and fixed income pricing. The focus is on market models (LIBOR market models and coterminal swap market models), calibration algorithms, multidimensional integration, and global optimization. For simpler examples, see [Getting Started](#9.1). For basic option pricing, see [Option Pricing Examples](#9.2). For standard fixed income instruments, see [Fixed Income Examples](#9.3).

The examples covered here include:
- Market model calibration to caplet and swaption volatilities
- Monte Carlo simulation with market model evolvers
- Sphere-cylinder optimization for calibration
- Gaussian 1D model applications
- Multidimensional numerical integration
- Global optimization algorithms

**Sources:** [QuantLib.sln:35-47](), [test-suite/marketmodel.cpp:1-120]()

---

## Market Model Calibration Framework

Market models in QuantLib allow simulation of multiple forward rates or swap rates simultaneously under a consistent stochastic framework. The key challenge is calibrating these models to match market-observed caplet and swaption volatilities while maintaining no-arbitrage conditions.

### Core Market Model Architecture

```mermaid
graph TB
    subgraph "Market Data Inputs"
        CAPVOLS["Caplet Volatilities<br/>std::vector&lt;Volatility&gt;"]
        SWAPVOLS["Swaption Volatilities<br/>PiecewiseConstantVariance"]
        CORR["Correlation Structure<br/>PiecewiseConstantCorrelation"]
        RATES["Forward/Swap Rates<br/>CurveState"]
    end
    
    subgraph "Calibration Algorithms"
        ORIGINAL["CTSMMCapletOriginalCalibration<br/>GHLS Algorithm"]
        MAXHOMO["CTSMMCapletMaxHomogeneityCalibration<br/>Sphere-Cylinder Optimization"]
        ALPHAFORM["CTSMMCapletAlphaFormCalibration<br/>Parametric Alpha"]
        PERIODIC["capletSwaptionPeriodicCalibration<br/>Periodic Matching"]
    end
    
    subgraph "Market Models"
        FLATVOL["FlatVol<br/>Time-homogeneous volatility"]
        ABCDVOL["AbcdVol<br/>ABCD parameterization"]
        PSEUDOROOT["PseudoRootFacade<br/>Direct pseudo-root input"]
    end
    
    subgraph "Simulation Components"
        EVOLVER["MarketModelEvolver<br/>LogNormalFwdRatePc<br/>LogNormalCotSwapRatePc"]
        ENGINE["AccountingEngine<br/>Path generation"]
        PRODUCT["MarketModelMultiProduct<br/>Payoff definition"]
    end
    
    CAPVOLS --> ORIGINAL
    CAPVOLS --> MAXHOMO
    CAPVOLS --> ALPHAFORM
    CAPVOLS --> PERIODIC
    SWAPVOLS --> ORIGINAL
    SWAPVOLS --> MAXHOMO
    SWAPVOLS --> ALPHAFORM
    SWAPVOLS --> PERIODIC
    CORR --> ORIGINAL
    CORR --> MAXHOMO
    CORR --> ALPHAFORM
    CORR --> PERIODIC
    RATES --> ORIGINAL
    RATES --> MAXHOMO
    RATES --> ALPHAFORM
    RATES --> PERIODIC
    
    ORIGINAL --> PSEUDOROOT
    MAXHOMO --> PSEUDOROOT
    ALPHAFORM --> PSEUDOROOT
    PERIODIC --> PSEUDOROOT
    
    PSEUDOROOT --> FLATVOL
    PSEUDOROOT --> ABCDVOL
    
    FLATVOL --> EVOLVER
    ABCDVOL --> EVOLVER
    EVOLVER --> ENGINE
    PRODUCT --> ENGINE
```

The calibration process produces pseudo-root matrices at each time step that define the instantaneous covariance structure of the market model.

**Sources:** [test-suite/marketmodel.cpp:296-361](), [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.hpp:28-73](), [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.hpp:28-66]()

---

## Caplet Calibration Strategies

### GHLS Original Calibration

The original Glasserman-Heidelberger-Litvinchuk-Shamir algorithm uses an alpha parameter to control time-homogeneity in the volatility structure. The calibration modifies swaption pseudo-roots to match caplet volatilities.

**Algorithm Overview:**

```mermaid
graph LR
    SWAPTION["Swaption<br/>Variances"] --> ALPHA["Apply Alpha<br/>Time Scaling"]
    ALPHA --> RESCALE["Rescale to Match<br/>Total Variance"]
    RESCALE --> CAPLET["Target Caplet<br/>Variance"]
    CAPLET --> QUADRATIC["Solve Quadratic<br/>Equation"]
    QUADRATIC --> ROOTS["Select Root<br/>lowestRoot flag"]
    ROOTS --> PSEUDO["Compute<br/>Pseudo-Root"]
```

**Key Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `alpha` | `std::vector<Real>` | Time-homogeneity control per rate |
| `lowestRoot` | `bool` | Root selection strategy for quadratic |
| `useFullApprox` | `bool` | Full approximation vs simplified |
| `maxIterations` | `Natural` | Iterative refinement limit |
| `tolerance` | `Real` | Convergence threshold |

**Sources:** [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp:28-49](), [ql/models/marketmodels/models/capletcoterminalswaptioncalibration.cpp:51-334](), [test-suite/marketmodel_smmcapletcalibration.cpp:213-333]()

---

### Max Homogeneity Calibration

The max homogeneity approach uses sphere-cylinder optimization to find the closest point on the intersection of a sphere (swaption constraint) and cylinder (caplet constraint) to maximize homogeneity in the volatility structure.

#### Sphere-Cylinder Optimization

```mermaid
graph TB
    subgraph "Geometric Problem"
        SPHERE["Sphere S<br/>radius R<br/>centered at origin"]
        CYLINDER["Cylinder C<br/>radius s<br/>axis at (α,0,z3)"]
        INTERSECTION["Intersection S ∩ C"]
        TARGET["Target Point Z<br/>(z1, z2, z3)"]
    end
    
    subgraph "Optimization Algorithm"
        CHECK["Check Non-Empty<br/>|α - s| ≤ R"]
        PROJECTION["Project Z onto<br/>Cylinder Surface"]
        BRENT["Brent Minimization<br/>along Cylinder"]
        OBJECTIVE["Distance Function<br/>(x1-z1)² + (x2-z2)² + w(x3-z3)²"]
    end
    
    subgraph "Financial Interpretation"
        SWAPTION_CONST["R: Swaption<br/>Volatility Target"]
        CAPLET_CONST["s, α: Caplet<br/>Volatility Target"]
        HOMOGENEITY["Z: Homogeneous<br/>Solution"]
    end
    
    SPHERE --> INTERSECTION
    CYLINDER --> INTERSECTION
    INTERSECTION --> CHECK
    CHECK -->|"Non-empty"| PROJECTION
    CHECK -->|"Empty"| PRIORITIZE["Priority-based<br/>Selection"]
    PROJECTION --> BRENT
    TARGET --> OBJECTIVE
    BRENT --> OBJECTIVE
    
    SWAPTION_CONST -.maps to.-> SPHERE
    CAPLET_CONST -.maps to.-> CYLINDER
    HOMOGENEITY -.maps to.-> TARGET
```

**SphereCylinderOptimizer Class:**

The `SphereCylinderOptimizer` class implements the geometric optimization problem. Key methods:

- `isIntersectionNonEmpty()`: Checks if constraints are compatible
- `findByProjection()`: Fast projection-based solution
- `findClosest()`: Iterative Brent optimization for exact solution
- `objectiveFunction()`: Distance metric with optional weighting

**Sources:** [ql/math/optimization/spherecylinder.hpp:40-66](), [ql/math/optimization/spherecylinder.cpp:75-201](), [test-suite/marketmodel_smmcaplethomocalibration.cpp:512-604]()

#### Calibration Workflow

```mermaid
graph TD
    START["Initialize with<br/>Swaption Variances"] --> LOOP["For each rate i"]
    LOOP --> HOMO["Homogeneous Solution<br/>from previous rate"]
    HOMO --> CORREL["Compute Correlations<br/>between rates"]
    CORREL --> WEIGHTS["Z-matrix Weights<br/>w0, w1"]
    WEIGHTS --> GEOMETRY["Map to Sphere-Cylinder<br/>R, s, α parameters"]
    GEOMETRY --> OPTIMIZE["SphereCylinderOptimizer<br/>maxIterations, tolerance"]
    OPTIMIZE --> SUCCESS{Success?}
    SUCCESS -->|Yes| STORE["Store Pseudo-Root<br/>for time step"]
    SUCCESS -->|No| FALLBACK["Priority Fallback<br/>caplet0Swaption1Priority"]
    FALLBACK --> STORE
    STORE --> NEXT{More rates?}
    NEXT -->|Yes| LOOP
    NEXT -->|No| OUTPUT["Output Pseudo-Roots<br/>deformationSize, errors"]
```

**Configuration:**

- `caplet0Swaption1Priority`: Value in [0,1] controlling which constraint to prioritize when intersection is empty (0=caplet, 1=swaption)
- `maxIterations`: Number of Brent optimization iterations (0 for projection only)
- `tolerance`: Convergence tolerance for optimization
- `finalWeight`: Weight for third dimension in objective function

**Sources:** [ql/models/marketmodels/models/capletcoterminalmaxhomogeneity.cpp:246-420](), [test-suite/marketmodel_smmcaplethomocalibration.cpp:225-350]()

---

### Alpha Form Calibration

The alpha form calibration uses parametric forms for the alpha parameter to reduce dimensionality while maintaining flexibility. Two standard forms are provided:

#### Alpha Parameterizations

| Form | Class | Formula | Use Case |
|------|-------|---------|----------|
| Inverse Linear | `AlphaFormInverseLinear` | `1/(1 + α·t)` | Simple time decay |
| Linear Hyperbolic | `AlphaFormLinearHyperbolic` | `√(1 + (atan(α·t) - π/2)·α·t)` | Smooth nonlinear behavior |

```mermaid
graph LR
    subgraph "Parametric Approach"
        SINGLE["Single α Parameter"] --> FORM["AlphaForm Function"]
        FORM --> MULTI["α(t) for all times"]
    end
    
    subgraph "Optimization"
        TARGET["Target Caplet<br/>Variance"] --> FINDER["AlphaFinder<br/>Bisection/Minimization"]
        FINDER --> SOLVE["Solve for α"]
        MULTI --> FINDER
    end
    
    subgraph "Constraints"
        ALPHAMAX["αMax Upper Bound"]
        ALPHAMIN["αMin Lower Bound"]
        HOMOG["Maximize Homogeneity<br/>Optional"]
    end
    
    ALPHAMAX --> SOLVE
    ALPHAMIN --> SOLVE
    HOMOG --> SOLVE
```

**AlphaFinder Algorithm:**

The `AlphaFinder` class searches for the optimal alpha value using:
1. Bisection to find alpha achieving target variance
2. Minimization to maximize homogeneity (if enabled)
3. Constraint checking to ensure valid solutions

**Sources:** [ql/models/marketmodels/models/alphaform.hpp:27-34](), [ql/models/marketmodels/models/alphaformconcrete.hpp:28-51](), [ql/models/marketmodels/models/alphafinder.hpp:29-71](), [ql/models/marketmodels/models/capletcoterminalalphacalibration.cpp:31-61]()

---

### Periodic Calibration

For instruments with periodic structure (e.g., semi-annual payments), periodic calibration matches caplets while maintaining consistency across periods.

```mermaid
graph TB
    RATES["All Forward Rates<br/>period × n rates"] --> PERIODIC["Group by Period<br/>offset, period"]
    PERIODIC --> BIGRATES["Big Rates<br/>n compound rates"]
    BIGRATES --> INTERPOL["Interpolation Specifier<br/>VolatilityInterpolationSpecifierabcd"]
    INTERPOL --> ITERATE["Iterative Calibration"]
    
    ITERATE --> INNER["Inner Calibration<br/>Max Homogeneity"]
    INNER --> SCALING["Scale to Match<br/>Short Rates"]
    SCALING --> CHECK{Converged?}
    CHECK -->|No| ITERATE
    CHECK -->|Yes| RESULT["Final Pseudo-Roots<br/>iterationsDone, errorImprovement"]
    
    CAPLETS["Target Caplet Vols"] --> ITERATE
    SWAPTIONS["Big Rate Swaptions"] --> INNER
```

**Key Parameters:**

- `period`: Number of short rates per long rate
- `offset`: Starting offset for alignment
- `maxPeriodIterations`: Outer iteration limit
- `periodTolerance`: Convergence tolerance
- `maxUnperiodicIterations`, `max1dIterations`: Inner calibration limits

**Sources:** [test-suite/marketmodel_smmcaplethomocalibration.cpp:352-510](), [ql/models/marketmodels/models/capletcoterminalperiodic.hpp:1-100]()

---

## Market Model Simulation

### Evolver Types

Market models require evolvers to simulate rate dynamics. QuantLib provides several predictor-corrector schemes:

| Evolver Class | Model Type | Scheme | Use Case |
|---------------|------------|--------|----------|
| `LogNormalFwdRatePc` | Forward rates | Predictor-corrector | Standard LIBOR model |
| `LogNormalFwdRateIpc` | Forward rates | Iterative PC | Higher accuracy |
| `LogNormalFwdRateBalland` | Forward rates | Balland scheme | Alternative PC |
| `LogNormalCotSwapRatePc` | Coterminal swaps | Predictor-corrector | Swap market model |
| `LogNormalCmSwapRatePc` | Constant maturity | Predictor-corrector | CMS products |
| `NormalFwdRatePc` | Forward rates | Predictor-corrector | Normal model |

```mermaid
graph LR
    subgraph "Evolver Setup"
        MODEL["MarketModel<br/>pseudoRoots"] --> FACTORY["BrownianGeneratorFactory<br/>MTBrownianGenerator<br/>SobolBrownianGenerator"]
        FACTORY --> NUMERAIRES["Numeraire Sequence<br/>Measure selection"]
        NUMERAIRES --> EVOLVER["MarketModelEvolver"]
    end
    
    subgraph "Simulation Loop"
        EVOLVER --> STATE["CurveState<br/>Rate values"]
        STATE --> PRODUCT["MultiProduct<br/>Payoff calculation"]
        PRODUCT --> ACCOUNTING["AccountingEngine<br/>Discounting"]
        ACCOUNTING --> STATS["SequenceStatisticsInc<br/>Mean, std error"]
    end
```

**Example Simulation Function:**

The standard simulation pattern is:

1. Create evolver with model and measure
2. Initialize `AccountingEngine` with initial numeraire value
3. Call `multiplePathValues()` to generate paths
4. Extract mean and error estimates from statistics

**Sources:** [test-suite/marketmodel.cpp:270-281](), [test-suite/marketmodel.cpp:420-462](), [test-suite/marketmodel_smm.cpp:163-174]()

---

## Test Suite Validation

### Repricing Tests

The market model test suite validates calibration by repricing known instruments:

#### Forward and Optionlet Tests

```mermaid
graph TB
    SETUP["Setup Market Data<br/>forwards, vols, correlations"] --> PRODUCT["Create Product<br/>OneStepForwards<br/>OneStepOptionlets"]
    PRODUCT --> EVOLVERS["Test Multiple Evolvers<br/>Pc, Ipc, Balland"]
    EVOLVERS --> SIMULATE["Monte Carlo<br/>32767 paths"]
    SIMULATE --> EXPECTED["Analytical Prices<br/>BlackCalculator"]
    SIMULATE --> ACTUAL["MC Results<br/>mean ± stderr"]
    EXPECTED --> COMPARE["Compare<br/>errorThreshold = 2.5σ"]
    ACTUAL --> COMPARE
    COMPARE --> REPORT{Pass?}
    REPORT -->|Fail| ERROR["Report discrepancies<br/>by rate"]
    REPORT -->|Pass| NEXT["Next configuration"]
```

**Validation Metrics:**

- Forward repricing: Must match `(f - K)·τ·P(0,T)` within 2.5 standard errors
- Caplet repricing: Must match Black-Scholes formula within 2.5 standard errors
- Swaption repricing: Must match displaced lognormal formula within 2.0 standard errors

**Sources:** [test-suite/marketmodel.cpp:522-586](), [test-suite/marketmodel.cpp:700-783]()

#### Callable Swap Identity Tests

For callable products, the suite verifies fundamental identities:

- Payer swap + Receiver swap = 0 (within machine precision)
- Bermudan option ≥ 0
- Callable ≥ Receiver swap
- Callable = Receiver + Bermudan (within machine precision)

**Sources:** [test-suite/marketmodel.cpp:655-697]()

---

## Global Optimization Example

The global optimizer example demonstrates optimization of complex objective functions using the `DifferentialEvolution` algorithm.

### Optimization Framework

```mermaid
graph LR
    subgraph "Problem Definition"
        OBJECTIVE["Cost Function<br/>Problem class"] --> BOUNDS["Parameter Bounds<br/>lower/upper vectors"]
        BOUNDS --> CONSTRAINT["Constraint<br/>BoundaryConstraint"]
    end
    
    subgraph "Optimizer Configuration"
        STRATEGY["DE Strategy<br/>BestMemberWithJitter<br/>Rand1Standard, etc."]
        CROSSOVER["Crossover<br/>probability"]
        STAGNATION["Stagnation<br/>iterations"]
    end
    
    subgraph "Optimization Process"
        CONSTRAINT --> OPTIMIZER["DifferentialEvolution<br/>populationMembers<br/>stepsizeWeight"]
        STRATEGY --> OPTIMIZER
        CROSSOVER --> OPTIMIZER
        STAGNATION --> OPTIMIZER
        OPTIMIZER --> MINIMIZE["minimize()<br/>maxIterations<br/>maxStationaryStateIterations"]
        MINIMIZE --> RESULT["EndCriteria::Type<br/>solution vector"]
    end
```

**Configuration Parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `populationMembers` | 100 | Population size |
| `stepsizeWeight` | 0.2 | Mutation step size |
| `crossoverProbability` | 0.9 | Crossover rate |
| `seed` | 0 | Random seed |
| `strategy` | `BestMemberWithJitter` | Mutation strategy |
| `maxIterations` | 10000 | Global iteration limit |
| `maxStationaryStateIterations` | 500 | Stagnation limit |

**Sources:** [Examples/GlobalOptimizer]() (referenced in [QuantLib.sln:47]())

---

## Multidimensional Integration Example

The multidimensional integral example demonstrates numerical integration over complex domains using various quadrature schemes.

### Integration Approaches

```mermaid
graph TB
    subgraph "Problem Setup"
        INTEGRAND["Multi-dimensional<br/>Function"] --> DOMAIN["Integration Domain<br/>bounds per dimension"]
    end
    
    subgraph "Quadrature Methods"
        GAUSS["Gauss-Hermite<br/>GaussHermiteIntegration"]
        LEGENDRE["Gauss-Legendre<br/>GaussLegendreIntegration"]
        KRONROD["Gauss-Kronrod<br/>GaussKronrodAdaptive"]
    end
    
    subgraph "Accuracy Control"
        ORDER["Quadrature Order<br/>points per dimension"]
        ADAPTIVE["Adaptive Refinement<br/>tolerance"]
        ORDER --> RESULT["Numerical Result<br/>error estimate"]
        ADAPTIVE --> RESULT
    end
    
    INTEGRAND --> GAUSS
    INTEGRAND --> LEGENDRE
    INTEGRAND --> KRONROD
    DOMAIN --> GAUSS
    DOMAIN --> LEGENDRE
    DOMAIN --> KRONROD
    GAUSS --> ORDER
    LEGENDRE --> ORDER
    KRONROD --> ADAPTIVE
```

Common applications include:
- Option pricing with stochastic volatility
- Basket option valuation
- Credit portfolio loss distributions
- Multi-factor model calibration

**Sources:** [Examples/MultidimIntegral]() (referenced in [QuantLib.sln:39]())

---

## Gaussian 1D Model Example

The Gaussian 1D models provide a flexible framework for single-factor interest rate models with analytical tractability.

### Model Classes

```mermaid
graph TB
    subgraph "Base Framework"
        GAUSSIAN1D["Gaussian1dModel<br/>Base class"] --> CALIBRATED["Gaussian1dCalibratedModel<br/>Calibration support"]
    end
    
    subgraph "Specific Models"
        CALIBRATED --> GSR["Gsr (Markov Functional)<br/>Hull-White generalization"]
        CALIBRATED --> MARKOV["MarkovFunctional<br/>Flexible digital calibration"]
    end
    
    subgraph "Calibration Instruments"
        SWAPTIONS["Swaption Basket"] --> CALIBRATED
        CAPFLOOR["Cap/Floor Strip"] --> CALIBRATED
    end
    
    subgraph "Pricing Engines"
        GSR --> GSRENGINE["Gaussian1dSwaptionEngine<br/>Gaussian1dCapFloorEngine"]
        MARKOV --> GSRENGINE
    end
    
    subgraph "Numerical Methods"
        GSRENGINE --> INTEGRATION["Numerical Integration<br/>State variable grid"]
        INTEGRATION --> PRICES["Instrument Prices<br/>Greeks"]
    end
```

**Key Features:**

- **GSR Model**: Generalizes Hull-White to match market volatility term structures
- **Markov Functional**: Maximum flexibility via digital option calibration
- **Numerical Methods**: Efficient integration on state variable grid
- **Basket Calibration**: Joint calibration to multiple instruments

**Sources:** [Examples/Gaussian1dModels]() (referenced in [QuantLib.sln:37]())

---

## Performance Considerations

### Path Generation

Market model simulation performance depends critically on:

| Factor | Impact | Recommendation |
|--------|--------|----------------|
| Number of paths | Linear | Use debug builds: 127, production: 32767+ |
| Number of factors | Quadratic | Reduce when acceptable (e.g., 3-5 factors) |
| Brownian generator | 2-3× | Use `SobolBrownianGenerator` for variance reduction |
| Evolver type | 10-20% | `Pc` faster than `Ipc` or `Balland` |

```mermaid
graph LR
    PATHS["Path Count"] --> TIME["Simulation Time"]
    FACTORS["Factor Count"] --> TIME
    GENERATOR["Generator Type<br/>MT vs Sobol"] --> TIME
    EVOLVER["Evolver Type<br/>Pc vs Ipc"] --> TIME
    PRODUCT["Product Complexity"] --> TIME
```

**Debug vs Production Settings:**

The test suite uses conditional compilation to adjust simulation intensity:

```
#ifdef _DEBUG
    paths_ = 127;
    trainingPaths_ = 31;
#else
    paths_ = 32767;
    trainingPaths_ = 8191;
#endif
```

**Sources:** [test-suite/marketmodel.cpp:261-267](), [test-suite/marketmodel_smmcapletcalibration.cpp:193-199]()

---

## Summary

Advanced modeling in QuantLib centers on market models with sophisticated calibration algorithms:

1. **GHLS Calibration**: Original alpha-based approach with root selection
2. **Max Homogeneity**: Sphere-cylinder optimization for maximum stability
3. **Alpha Form**: Parametric calibration reducing dimensionality
4. **Periodic Calibration**: Specialized for periodic payment structures

These techniques enable matching market caplet and swaption volatilities while maintaining no-arbitrage conditions and computational stability. The framework supports multiple evolver types, Brownian generators, and validation through extensive test suites.

Additional advanced examples cover global optimization, multidimensional integration, and Gaussian 1D models, providing comprehensive tools for quantitative finance applications.

**Sources:** [test-suite/marketmodel.cpp:1-2000](), [test-suite/marketmodel_smmcapletcalibration.cpp:1-338](), [test-suite/marketmodel_smmcaplethomocalibration.cpp:1-609](), [test-suite/marketmodel_smmcapletalphacalibration.cpp:1-334]()