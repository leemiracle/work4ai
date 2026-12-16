<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 1 Overview · fetched 2026-11-12 -->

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

