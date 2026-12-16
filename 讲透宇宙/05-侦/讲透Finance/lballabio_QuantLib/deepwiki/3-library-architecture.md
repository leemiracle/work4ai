<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 3 Library Architecture · fetched 2026-11-12 -->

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

