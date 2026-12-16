<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 7 Testing and Quality Assurance · fetched 2026-11-16 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [find_parameter_set.py](find_parameter_set.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/src/unit_tests.cpp](test/src/unit_tests.cpp)

</details>



## Purpose and Scope

This document covers the testing infrastructure, quality assurance practices, and validation tools in the OpenAllegroParser project. It describes the unit test suite built with Catch2, the continuous integration pipeline, test case organization, and test execution procedures.

For information about the parameter discovery scripts themselves (as tools for handling dynamic file formats), see [Parameter Discovery System](#6). This page focuses on testing and quality assurance practices.

---

## Test Framework Architecture

The OpenAllegroParser project employs a comprehensive testing infrastructure centered around the Catch2 framework, with automated CI/CD validation on every commit.

### Testing Stack Overview

```mermaid
graph TB
    subgraph "Test Execution"
        TestExe["test executable<br/>(built from unit_tests.cpp)"]
        Catch2Main["Catch2::Catch2WithMain"]
    end
    
    subgraph "Test Components"
        UnitTests["unit_tests.cpp<br/>54+ TEST_CASE definitions"]
        MiscTests["Test_*.cpp<br/>(auto-discovered)"]
        TestCases["test_cases/*.pad<br/>Binary test files"]
    end
    
    subgraph "Core Library Under Test"
        Parser["Parser class"]
        PadFile["PadFile data model"]
        Enums["Enumerations<br/>PadstackUsage, HoleType,<br/>Figure, Units, etc."]
    end
    
    subgraph "Test Dependencies"
        Catch2Lib["Catch2 framework"]
        FmtLib["fmt library"]
        MagicEnum["magic_enum"]
        NameofLib["nameof"]
        OpenAllegroLib["OpenAllegroParser library"]
    end
    
    UnitTests --> TestExe
    MiscTests --> TestExe
    Catch2Main --> TestExe
    
    TestExe --> Parser
    TestExe --> PadFile
    TestExe --> Enums
    
    TestCases -.->|input files| TestExe
    
    Catch2Lib --> TestExe
    FmtLib --> TestExe
    MagicEnum --> TestExe
    NameofLib --> TestExe
    OpenAllegroLib --> TestExe
```

**Sources:** [test/CMakeLists.txt:1-40](), [test/src/unit_tests.cpp:1-10]()

---

## Unit Test Suite Structure

### Test File Organization

The test suite is organized into a primary test file containing focused test cases that validate individual features and data model elements:

| Component | Location | Purpose |
|-----------|----------|---------|
| Main test suite | `test/src/unit_tests.cpp` | Core unit tests with 54+ test cases |
| Additional tests | `test/src/Misc/Test_*.cpp` | Auto-discovered supplemental tests |
| Test data | `test_cases/*.pad` | Binary test files (0000.pad - 0054.pad) |
| Build configuration | `test/CMakeLists.txt` | CMake build setup for test executable |

**Sources:** [test/CMakeLists.txt:14-19](), [test/src/unit_tests.cpp:1-1283]()

### Test Case Pattern

Each test case follows a consistent pattern for parsing validation:

```cpp
TEST_CASE("Check <Feature> - <Variant>", "[Category]")
{
    fs::path inputFile = "test_cases/XXXX.pad";
    
    unknownParam uparam;
    uparam.numUserLayers  = <value>;
    uparam.bool1          = <true/false>;
    uparam.additionalStr2 = <value>;
    
    Parser parser{inputFile};
    PadFile padFile = parser.readPadFile(uparam);
    
    REQUIRE(padFile.<property> == <expected_value>);
}
```

**Sources:** [test/src/unit_tests.cpp:11-26]()

---

## Test Coverage by Category

### Enumeration Coverage Tests

The test suite provides comprehensive coverage of enumeration types to ensure correct parsing of categorical data:

```mermaid
graph LR
    subgraph "PadstackUsage Tests"
        PSU1["THRU_PIN<br/>test_cases/0000.pad"]
        PSU2["SMD_PIN<br/>test_cases/0001.pad"]
        PSU3["VIA<br/>test_cases/0002.pad"]
        PSU4["BBVIA<br/>test_cases/0003.pad"]
        PSU5["MICROVIA<br/>test_cases/0004.pad"]
        PSU6["SLOT<br/>test_cases/0005.pad"]
        PSU7["MECH_HOLE<br/>test_cases/0006.pad"]
        PSU8["TOOL_HOLE<br/>test_cases/0007.pad"]
        PSU9["MOUNT_HOLE<br/>test_cases/0008.pad"]
        PSU10["FIDUCIAL<br/>test_cases/0009.pad"]
        PSU11["BOND_FINGER<br/>test_cases/0010.pad"]
        PSU12["DIE_PAD<br/>test_cases/0011.pad"]
    end
    
    subgraph "Units Tests"
        U1["mils<br/>test_cases/0019.pad"]
        U2["inch<br/>test_cases/0020.pad"]
        U3["mm<br/>test_cases/0021.pad"]
        U4["cm<br/>test_cases/0022.pad"]
        U5["um<br/>test_cases/0023.pad"]
    end
    
    subgraph "Figure Tests"
        F1["NONE - 0033.pad"]
        F2["CIRCLE - 0034.pad"]
        F3["SQUARE - 0035.pad"]
        F4["HEXAGONX - 0036.pad"]
        F5["HEXAGONY - 0037.pad"]
        F6["OCTAGON - 0038.pad"]
        F7["CROSS - 0039.pad"]
        F8["DIAMOND - 0040.pad"]
        F9["TRIANGLE - 0041.pad"]
        F10["OBLONGY - 0043.pad"]
        F11["RECTANGLE - 0044.pad"]
    end
    
    subgraph "HoleType Tests"
        HT1["NONE - 0045.pad"]
        HT2["CIRCLE - 0046.pad"]
        HT3["SQUARE - 0047.pad"]
        HT4["OVAL_SLOT - 0048.pad"]
        HT5["RECT_SLOT - 0049.pad"]
    end
```

**Test Case Count by Category:**

| Category | Test Cases | File Range |
|----------|-----------|------------|
| `PadstackUsage` | 12 tests | 0000.pad - 0011.pad |
| Drill Offsets | 2 tests | 0012.pad - 0013.pad |
| Drill Symbols | 3 tests | 0014.pad - 0017.pad |
| `Units` | 5 tests | 0019.pad - 0023.pad |
| Accuracy | 5 tests | 0024.pad - 0028.pad |
| `Figure` (Drill Symbol) | 11 tests | 0033.pad - 0044.pad |
| `HoleType` | 7 tests | 0045.pad - 0051.pad |
| Predefined Layers | 2 tests | 0052.pad - 0053.pad |
| User-Defined Layers | 1 test | 0054.pad |

**Sources:** [test/src/unit_tests.cpp:11-1283]()

---

## Complex Integration Tests

Beyond simple property validation, the test suite includes complex integration tests that validate multiple related properties:

### Layer Definition Test Structure

```mermaid
graph TD
    Test0052["TEST_CASE: 0052<br/>Predefined Layers - Complex"]
    Test0053["TEST_CASE: 0053<br/>Complex with Backdrill"]
    Test0054["TEST_CASE: 0054<br/>User-Defined Mask Layers"]
    
    subgraph "Validated Properties per Layer"
        Props["getFigure()<br/>getWidth()<br/>getHeight()<br/>getOffsetX()<br/>getOffsetY()"]
    end
    
    subgraph "Layer Types Validated"
        L1["REGULAR_PAD"]
        L2["THERMAL_PAD"]
        L3["ANTIPAD_PAD"]
        L4["KEEPOUT"]
        L5["SOLDER_MASK_PAD"]
        L6["PASTE_MASK_PAD"]
        L7["FILM_MASK_PAD"]
        L8["COVERLAY_PAD"]
        L9["BACKDRILL layers"]
    end
    
    Test0052 --> Props
    Test0053 --> Props
    Test0054 --> Props
    
    Props --> L1
    Props --> L2
    Props --> L3
    Props --> L4
    Props --> L5
    Props --> L6
    Props --> L7
    Props --> L8
    Test0053 --> L9
```

**Example: Test Case 0052 validates 17 different layer configurations**

```
preDefLayers.at(3)  - REGULAR_PAD on DEFAULT_INTERNAL
preDefLayers.at(2)  - THERMAL_PAD on DEFAULT_INTERNAL
preDefLayers.at(1)  - ANTIPAD_PAD on DEFAULT_INTERNAL
preDefLayers.at(4)  - KEEPOUT on DEFAULT_INTERNAL
preDefLayers.at(23) - REGULAR_PAD on END_LAYER
preDefLayers.at(22) - THERMAL_PAD on END_LAYER
preDefLayers.at(21) - ANTIPAD_PAD on END_LAYER
preDefLayers.at(24) - KEEPOUT on END_LAYER
preDefLayers.at(20) - KEEPOUT on ADJACENT_KEEPOUT
preDefLayers.at(14) - REGULAR_PAD on TOP_SOLDER_MASK_PAD
preDefLayers.at(15) - REGULAR_PAD on BOTTOM_SOLDER_MASK_PAD
... and more
```

**Sources:** [test/src/unit_tests.cpp:950-1082](), [test/src/unit_tests.cpp:1085-1245](), [test/src/unit_tests.cpp:1248-1283]()

---

## Continuous Integration Pipeline

### GitHub Actions Workflow

The CI/CD pipeline automatically builds and tests the project on every push:

```mermaid
graph TB
    Push["Git Push Event"] --> Trigger["GitHub Actions<br/>Trigger"]
    
    Trigger --> VM["Ubuntu Latest VM<br/>Provisioning"]
    
    VM --> Checkout["Checkout Code<br/>actions/checkout@v1"]
    
    Checkout --> SetupVcpkg["Setup vcpkg<br/>1. apt install cmake<br/>2. git clone vcpkg<br/>3. bootstrap-vcpkg.sh"]
    
    SetupVcpkg --> CMakeConfig["CMake Configure<br/>cmake -B build -S .<br/>-DCMAKE_TOOLCHAIN_FILE=<br/>vcpkg/scripts/buildsystems/vcpkg.cmake"]
    
    CMakeConfig --> CMakeBuild["CMake Build<br/>cmake --build build"]
    
    CMakeBuild --> Artifacts["Build Artifacts<br/>- libOpenAllegroParser.so<br/>- OpenAllegroParser-cli<br/>- test executable"]
    
    Artifacts --> RunTests["Execute Tests<br/>cd test<br/>../build/test/test"]
    
    RunTests --> Results["Test Results<br/>Pass/Fail Status"]
    
    Results --> Badge["CI Badge Update"]
```

**CI Configuration Details:**

| Stage | Command | Purpose |
|-------|---------|---------|
| Checkout | `actions/checkout@v1` | Clone repository code |
| Setup | `sudo apt install cmake` | Install build tools |
| Bootstrap vcpkg | `git clone vcpkg && ./bootstrap-vcpkg.sh` | Setup package manager |
| Configure | `cmake -B build -S . -DCMAKE_TOOLCHAIN_FILE=...` | Configure build with dependencies |
| Build | `cmake --build build` | Compile library, CLI, and tests |
| Test | `cd test && ../build/test/test` | Execute Catch2 test suite |

**Sources:** [.github/workflows/main.yml:1-26]()

### Dependency Management

The CI pipeline uses vcpkg to manage all C++ dependencies, ensuring reproducible builds:

```
Catch2       - Test framework
fmt          - String formatting (used in tests)
magic_enum   - Enum reflection (used in tests)
nameof       - Name reflection (used in tests)
```

**Sources:** [test/CMakeLists.txt:1-12](), [.github/workflows/main.yml:10-16]()

---

## Test Execution and Development Workflow

### Local Test Execution

Developers can run tests locally using the following workflow:

```mermaid
graph LR
    subgraph "Build Phase"
        CMakeGen["cmake -B build -S .<br/>-DCMAKE_TOOLCHAIN_FILE=<br/>vcpkg/scripts/buildsystems/vcpkg.cmake"]
        CMakeBuild["cmake --build build"]
    end
    
    subgraph "Test Execution"
        CDTest["cd test"]
        RunAll["../build/test/test<br/>(run all tests)"]
        RunFiltered["../build/test/test '[tag]'<br/>(run filtered tests)"]
        RunSpecific["../build/test/test 'test name'<br/>(run specific test)"]
    end
    
    CMakeGen --> CMakeBuild
    CMakeBuild --> CDTest
    CDTest --> RunAll
    CDTest --> RunFiltered
    CDTest --> RunSpecific
```

### Catch2 Filtering Examples

The test suite supports Catch2's filtering capabilities:

| Filter Type | Command | Description |
|------------|---------|-------------|
| All tests | `../build/test/test` | Run entire test suite |
| By tag | `../build/test/test '[PadstackUsage]'` | Run all PadstackUsage tests |
| By tag | `../build/test/test '[Unit]'` | Run all Unit enum tests |
| By tag | `../build/test/test '[Complex]'` | Run complex integration tests |
| By name | `../build/test/test 'Check Accuracy - 0'` | Run specific test case |
| List tests | `../build/test/test --list-tests` | Show all available tests |

**Sources:** [test/src/unit_tests.cpp:11-1283]() (tags shown in TEST_CASE macros)

---

## Parameter Discovery as Quality Assurance

The `find_parameter_set.py` script serves as both a tool and a validation mechanism for ensuring correct parsing configuration:

### Automated Parameter Validation Workflow

```mermaid
graph TB
    Input["*.pad file(s)<br/>Unknown parameters"] --> Script["find_parameter_set.py"]
    
    Script --> Generator["permute_unknown_parameters()<br/>Generates 3,060 combinations"]
    
    Generator --> Loop["For each parameter set:<br/>bool1 × bool2 × int0[0-16] × additionalStr2[0-44]"]
    
    Loop --> Execute["Execute CLI:<br/>OpenAllegroParser-cli -i file.pad<br/>--bool1 --bool2 --int0 N --additionalStr2 M"]
    
    Execute --> Check{"CLI return code<br/>== 0?"}
    
    Check -->|"Yes"| Success["Valid parameter set found<br/>Print GREEN success message"]
    Check -->|"No"| Loop
    
    Success --> Summary["Generate summary report<br/>for all processed files"]
```

### Test Configuration Object

```python
class UnknownParameter:
    bool0: bool              # Not actively used
    bool1: bool              # Affects drill parsing
    bool2: bool              # Layer list selection
    int0: int                # Drill-related (0-16)
    numUserLayers: int       # User-defined layer count
    additionalStr2: int      # String table size (0-44)
```

**Quality Assurance Function:**

The parameter discovery script validates that:
1. The Parser can successfully read the file with at least one parameter configuration
2. No crashes or exceptions occur during parsing
3. The binary format variations are handled correctly
4. The parsing logic is robust across different file versions

**Sources:** [find_parameter_set.py:1-154]()

---

## Test Build Configuration

### CMake Test Target Setup

The test executable is configured with comprehensive dependencies and include paths:

```cmake
# Test executable dependencies
add_executable(test ${SOURCES} ${HEADERS})

target_include_directories(test PRIVATE
    ${LIB_INCLUDE_DIR}      # Library headers
    ${TEST_INCLUDE_DIR}     # Test-specific headers
)

target_link_libraries(test PRIVATE
    Catch2::Catch2WithMain  # Test framework with main()
    fmt::fmt                # Formatting library
    magic_enum::magic_enum  # Enum utilities
    nameof::nameof          # Name reflection
    OpenAllegroParser       # Library under test
)
```

### Dependency Resolution Flow

```mermaid
graph TD
    CMake["test/CMakeLists.txt"] --> FindPkg["find_package() calls"]
    
    FindPkg --> Catch2["Catch2 CONFIG"]
    FindPkg --> Fmt["fmt CONFIG"]
    FindPkg --> MagicEnum["magic_enum CONFIG"]
    FindPkg --> Nameof["nameof CONFIG"]
    
    Catch2 --> vcpkg1["vcpkg provides<br/>Catch2"]
    Fmt --> vcpkg2["vcpkg provides<br/>fmt"]
    MagicEnum --> vcpkg3["vcpkg provides<br/>magic_enum"]
    Nameof --> vcpkg4["vcpkg provides<br/>nameof"]
    
    vcpkg1 --> TestExe["test executable"]
    vcpkg2 --> TestExe
    vcpkg3 --> TestExe
    vcpkg4 --> TestExe
    
    LibSrc["lib/src/*.cpp"] --> LibTarget["OpenAllegroParser<br/>library target"]
    LibTarget --> TestExe
```

**Sources:** [test/CMakeLists.txt:1-40]()

---

## Test Data Organization

### Test Case File Naming Convention

Test cases follow a numeric naming scheme with dedicated purposes:

```
test_cases/
├── 0000.pad  -> PadstackUsage::THRU_PIN
├── 0001.pad  -> PadstackUsage::SMD_PIN
├── 0002.pad  -> PadstackUsage::VIA
├── 0003.pad  -> PadstackUsage::BBVIA
├── 0004.pad  -> PadstackUsage::MICROVIA
├── 0005.pad  -> PadstackUsage::SLOT
├── 0006.pad  -> PadstackUsage::MECH_HOLE
├── 0007.pad  -> PadstackUsage::TOOL_HOLE
├── 0008.pad  -> PadstackUsage::MOUNT_HOLE
├── 0009.pad  -> PadstackUsage::FIDUCIAL
├── 0010.pad  -> PadstackUsage::BOND_FINGER
├── 0011.pad  -> PadstackUsage::DIE_PAD
├── 0012.pad  -> Drill Offset X
├── 0013.pad  -> Drill Offset Y
├── 0014.pad  -> Drill Characters
├── 0015.pad  -> Drill Figure Width
├── 0017.pad  -> Complex DrillHole
├── 0019.pad  -> Units::mils
├── 0020.pad  -> Units::inch
├── 0021.pad  -> Units::mm
├── 0022.pad  -> Units::cm
├── 0023.pad  -> Units::um
├── 0024-0028.pad -> Accuracy levels 0-4
├── 0033-0044.pad -> Figure enumeration types
├── 0045-0051.pad -> HoleType enumeration types
├── 0052-0053.pad -> Complex predefined layers
└── 0054.pad  -> User-defined mask layers
```

**Sources:** [test/src/unit_tests.cpp:13-1283]() (file paths referenced in TEST_CASE functions)

---

## Quality Assurance Practices

### Defensive Programming Patterns

The test suite validates that the Parser correctly implements defensive programming patterns found throughout the codebase:

| Pattern | Purpose | Location |
|---------|---------|----------|
| `assumeData()` | Validate expected byte sequences | Parser implementation |
| `assumeZero()` | Validate zero-value expectations | Parser implementation |
| Exception handling | `runtime_error` on parse failures | Parser and test assertions |
| Structured logging | spdlog diagnostic output | Used during debugging |

### Test Coverage Goals

The test suite aims to validate:

1. **Enumeration Coverage**: All enum values are tested
2. **Property Validation**: Individual properties parsed correctly
3. **Complex Structures**: Multi-property integration tests
4. **Edge Cases**: Slot holes, offsets, special layers
5. **Format Variations**: Different `unknownParam` configurations

**Sources:** [test/src/unit_tests.cpp:1-1283]()

---

## Summary

The OpenAllegroParser testing infrastructure provides:

- **54+ unit tests** covering enumeration values, properties, and complex scenarios
- **Automated CI/CD** via GitHub Actions with every commit validation
- **Comprehensive coverage** of all major enumerations (PadstackUsage, Figure, HoleType, Units)
- **Integration testing** for complex layer definitions and drill specifications
- **Parameter discovery validation** ensuring robust parsing across format variations
- **Reproducible builds** using vcpkg dependency management
- **Catch2 filtering** for targeted test execution during development

The combination of extensive unit tests, automated CI, and parameter discovery tools ensures high code quality and format compatibility as the project evolves.

**Sources:** [test/src/unit_tests.cpp:1-1283](), [.github/workflows/main.yml:1-26](), [test/CMakeLists.txt:1-40](), [find_parameter_set.py:1-154]()

---

