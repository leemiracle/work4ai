<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 5 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CppUTest.yml](.github/workflows/CppUTest.yml)
- [.github/workflows/arduino-lint.yml](.github/workflows/arduino-lint.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/spell-check.yml](.github/workflows/spell-check.yml)
- [test/.gitkeep](test/.gitkeep)
- [test/Makefile](test/Makefile)
- [test/makefiles/Makefile_Tests.mk](test/makefiles/Makefile_Tests.mk)
- [test/src/AllTests.cpp](test/src/AllTests.cpp)
- [test/src/TestRainGaugeReal.cpp](test/src/TestRainGaugeReal.cpp)
- [test/src/TestRainGaugeReal_head.txt](test/src/TestRainGaugeReal_head.txt)

</details>



The **BresserWeatherSensorReceiver** project employs a robust unit testing suite to validate the complex logic involved in sensor data decoding, rainfall accumulation, and lightning strike tracking. Because the library is designed for Arduino-compatible microcontrollers, the testing infrastructure uses a combination of **CppUTest** and header mocks to allow core logic to be compiled and verified on a standard Linux environment (local or CI).

### Purpose and Scope
The test suite ensures that:
1.  **Stateful Logic** (e.g., `RainGauge` and `Lightning` counters) handles overflows, startups, and time-boundary transitions correctly.
2.  **Derived Metrics** (e.g., `WeatherUtils` calculations) produce mathematically accurate results.
3.  **Regressions** are caught automatically during development via GitHub Actions.

---

### Test Framework and Build System
The testing environment is decoupled from the Arduino IDE. It uses a `Makefile`-based system to compile the library source files alongside test scripts. 

**Key Components:**
*   **CppUTest:** The primary C++ testing framework [test/src/AllTests.cpp:30-32]().
*   **Mocks & Overrides:** To compile Arduino code on Linux, the system provides "header overrides" for `Arduino.h` and `Preferences.h`, along with mocks for logging [test/Makefile:17-19]().
*   **Coverage Reporting:** The build system integrates `lcov` to generate code coverage reports, which are then uploaded to Coveralls [test/Makefile:27-30]().

For details on setting up the local environment and the mock system, see **[Test Framework Setup & Build](#5.1)**.

### Unit Test Organization
Tests are organized by module, targeting specific classes and utility functions within the `src/` directory.

| Test Module | Target Class/Module | Primary Focus |
| :--- | :--- | :--- |
| `TestRainGauge.cpp` | `RainGauge` | Hourly/Daily/Weekly/Monthly bins, counter overflows. |
| `TestRainGaugeReal.cpp` | `RainGauge` | Replay of real-world precipitation data [test/src/TestRainGaugeReal.cpp:5-7](). |
| `TestLightning.cpp` | `Lightning` | Strike count updates and distance tracking. |
| `TestWeatherUtils.cpp` | `WeatherUtils` | Heat index, dew point, and Beaufort conversions. |
| `TestRollingCounter.cpp` | `RollingCounter` | Circular buffer index and history logic. |

For details on individual test cases and data replay strategies, see **[Unit Test Modules](#5.2)**.

---

### Code-to-Test Mapping
The following diagram illustrates how the test infrastructure maps specific test files to the core library components.

**Test Mapping Diagram**
```mermaid
graph TD
    subgraph "Test Space (test/src/)"
        TRG["TestRainGauge.cpp"]
        TRGR["TestRainGaugeReal.cpp"]
        TL["TestLightning.cpp"]
        TWU["TestWeatherUtils.cpp"]
        TRC["TestRollingCounter.cpp"]
    end

    subgraph "Code Entity Space (src/)"
        RG["RainGauge.cpp"]
        L["Lightning.cpp"]
        WU["WeatherUtils.cpp"]
        RC["RollingCounter.cpp"]
    end

    TRG --> RG
    TRGR --> RG
    TL --> L
    TWU --> WU
    TRC --> RC
    RG -- "inherits" --> RC
    L -- "inherits" --> RC
```
**Sources:** [test/makefiles/Makefile_Tests.mk:3-16](), [test/src/TestRainGaugeReal.cpp:48-49]()

---

### Continuous Integration (CI)
The project utilizes GitHub Actions to automate the testing lifecycle. Every push to the `main` branch or pull request triggers the `CppUTest.yml` workflow.

**CI Workflow Steps:**
1.  **Environment Setup:** Installs `cpputest` and `lcov` on an `ubuntu-latest` runner [.github/workflows/CppUTest.yml:30-31]().
2.  **Execution:** Runs the test suite via `make lcov` [.github/workflows/CppUTest.yml:43]().
3.  **Reporting:** Generates an `lcov.info` file and uploads it to Coveralls for tracking coverage trends [.github/workflows/CppUTest.yml:46-50]().
4.  **Compliance:** Parallel workflows run `arduino-lint` to ensure library metadata remains valid [.github/workflows/arduino-lint.yml:9-11]().

**CI Infrastructure Overview**
```mermaid
graph LR
    subgraph "GitHub Actions"
        W1["CppUTest.yml"]
        W2["arduino-lint.yml"]
        W3["doxygen.yml"]
    end

    subgraph "Local Actions"
        M["make lcov"]
        C["make clean"]
    end

    W1 -- "executes" --> M
    M -- "generates" --> L["lcov.info"]
    L -- "uploaded to" --> CO["Coveralls.io"]
    W3 -- "runs" --> DX["Doxygen"]
    DX -- "deploys" --> GP["GitHub Pages"]
```
**Sources:** [.github/workflows/CppUTest.yml:19-50](), [.github/workflows/doxygen.yml:19-33](), [test/Makefile:27-36]()

---
**Sources:**
* [.github/workflows/CppUTest.yml:1-51]()
* [.github/workflows/arduino-lint.yml:1-14]()
* [test/Makefile:1-39]()
* [test/makefiles/Makefile_Tests.mk:1-20]()
* [test/src/AllTests.cpp:28-32]()
* [test/src/TestRainGaugeReal.cpp:1-100]()

---

