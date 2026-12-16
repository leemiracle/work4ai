<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 2 Core Financial Library · fetched 2026-11-12 -->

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

