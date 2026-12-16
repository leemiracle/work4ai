<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 5 Testing Framework · fetched 2026-11-12 -->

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

