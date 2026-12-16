<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 8 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/continuous_deployment.yml](.github/workflows/continuous_deployment.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/deploy.js](.github/workflows/deploy.js)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CHANGES.md](CHANGES.md)
- [README-spirv-remap.txt](README-spirv-remap.txt)
- [README.md](README.md)
- [SPIRV/SPVRemapper.cpp](SPIRV/SPVRemapper.cpp)
- [SPIRV/SPVRemapper.h](SPIRV/SPVRemapper.h)
- [StandAlone/spirv-remap.cpp](StandAlone/spirv-remap.cpp)
- [Test/120.frag](Test/120.frag)
- [Test/120.vert](Test/120.vert)
- [Test/130.frag](Test/130.frag)
- [Test/300layout.frag](Test/300layout.frag)
- [Test/300layout.vert](Test/300layout.vert)
- [Test/330.frag](Test/330.frag)
- [Test/400.frag](Test/400.frag)
- [Test/400.geom](Test/400.geom)
- [Test/420.vert](Test/420.vert)
- [Test/430.vert](Test/430.vert)
- [Test/440.frag](Test/440.frag)
- [Test/440.vert](Test/440.vert)
- [Test/baseResults/120.frag.out](Test/baseResults/120.frag.out)
- [Test/baseResults/120.vert.out](Test/baseResults/120.vert.out)
- [Test/baseResults/130.frag.out](Test/baseResults/130.frag.out)
- [Test/baseResults/300layout.frag.out](Test/baseResults/300layout.frag.out)
- [Test/baseResults/300layout.vert.out](Test/baseResults/300layout.vert.out)
- [Test/baseResults/330.frag.out](Test/baseResults/330.frag.out)
- [Test/baseResults/400.frag.out](Test/baseResults/400.frag.out)
- [Test/baseResults/400.geom.out](Test/baseResults/400.geom.out)
- [Test/baseResults/420.vert.out](Test/baseResults/420.vert.out)
- [Test/baseResults/430.vert.out](Test/baseResults/430.vert.out)
- [Test/baseResults/440.frag.out](Test/baseResults/440.frag.out)
- [Test/baseResults/440.vert.out](Test/baseResults/440.vert.out)
- [Test/baseResults/functionSemantics.frag.out](Test/baseResults/functionSemantics.frag.out)
- [Test/baseResults/specExamples.frag.out](Test/baseResults/specExamples.frag.out)
- [Test/baseResults/specExamples.vert.out](Test/baseResults/specExamples.vert.out)
- [Test/find_package/CMakeLists.txt](Test/find_package/CMakeLists.txt)
- [Test/find_package/example.c](Test/find_package/example.c)
- [Test/find_package/stub.cpp](Test/find_package/stub.cpp)
- [Test/functionSemantics.frag](Test/functionSemantics.frag)
- [Test/specExamples.vert](Test/specExamples.vert)
- [Test/spv.builtInXFB.vert](Test/spv.builtInXFB.vert)

</details>



This page provides an overview of the testing infrastructure used in the glslang repository, covering test organization, test execution methods, and the continuous integration setup.

For information about building the codebase, see [Build System](#7).

## Overview

Glslang's testing infrastructure serves to validate shader compilation, linking, and SPIR-V generation. The system includes unit tests, integration tests for shader compilation, and specialized tests for the SPIR-V remapper. Tests run both locally during development and in CI/CD pipelines to ensure code quality.

```mermaid
flowchart TD
    subgraph "Testing Components"
        direction TB
        GTests["Google Tests<br>Unit & Integration"]
        RunTests["runtests Script<br>Multi-shader & MT Tests"]
        BaseResults["Reference Output<br>/Test/baseResults"]
        TestFiles["Test Input<br>/Test/*.vert,*.frag,etc"]
        Validation["SPIRV-Tools Validation"]
    end
    
    subgraph "CI Infrastructure"
        GHActions["GitHub Actions<br>Workflows"]
        BuildMatrix["Build Matrix<br>OS/Compiler/Config"]
        Artifacts["Build Artifacts"]
    end
    
    Developer --> GTests
    Developer --> RunTests
    GTests --> BaseResults
    RunTests --> BaseResults
    TestFiles --> GTests
    TestFiles --> RunTests
    GTests --> Validation
    GHActions --> GTests
    GHActions --> RunTests
    BuildMatrix --> GHActions
    GHActions --> Artifacts
```

Sources: [README.md:260-334](), [.github/workflows/continuous_integration.yml]()

## Test Harnesses

Glslang uses two main test harnesses:

1. **Google Test Framework**: Unit tests and single-shader, single-threaded integration tests
2. **runtests Script**: Multiple-shader linking tests and multi-threaded tests

### Google Test (gtest)

Located in the `gtests/` directory, these tests include:
- Unit tests for individual components
- Integration tests that compile shaders and verify against expected outputs
- Tests registered in `gtests/*.FromFile.cpp` files

The tests use the file-based approach where input shaders are compiled and outputs compared against expected results in the `baseResults/` directory.

```mermaid
flowchart LR
    Input["Test Input Files"] --> GTest["glslangtests<br>Binary"]
    GTest --> Compare["Compare Results"]
    BaseResults["baseResults<br>Reference Output"] --> Compare
    Compare --> |Pass/Fail| Results["Test Report"]
    
    subgraph "Update Mode"
        direction TB
        GTestUpdate["glslangtests<br>--update-mode"] --> UpdateBase["Update<br>baseResults"]
    end
```

Sources: [README.md:262-270](), [README.md:316-324]()

### runtests Script

The `Test/runtests` script:
- Runs multiple-shader linking tests
- Executes multi-threaded tests
- Generates output in the `localResults/` directory
- Compares results against `baseResults/` using `diff`

To update the tracked test results, the `bump` shell script is used to copy from `localResults/` to `baseResults/`.

Sources: [README.md:260-270](), [README.md:325-333]()

## Test Organization

```mermaid
flowchart TD
    TestDir["Test/ Directory"] --> |Input| TestFiles["Shader Source Files<br>(.vert, .frag, etc)"]
    TestDir --> |Expected Output| BaseResults["baseResults/<br>Reference Output Files"]
    TestDir --> |Script| RunTests["runtests Script"]
    TestDir --> |Generated| LocalResults["localResults/<br>Test Run Output"]
    
    GTestDir["gtests/ Directory"] --> UnitTests["Unit Tests"]
    GTestDir --> IntegrationTests["Integration Tests<br>FromFile.cpp"]
    
    LocalResults --> |Compare| Diff["diff"]
    BaseResults --> |Compare| Diff
    Diff --> |Differences| TestResult["Test Results"]
```

### Test Input Files

Test inputs are organized in the `Test/` directory as shader source files with appropriate extensions:
- `.vert` - Vertex shaders
- `.frag` - Fragment shaders
- `.geom` - Geometry shaders
- `.comp` - Compute shaders
- `.tesc` - Tessellation control shaders
- `.tese` - Tessellation evaluation shaders
- Various ray tracing extensions (`.rgen`, `.rint`, etc.)

### Expected Results

The `Test/baseResults/` directory contains expected outputs from running the tests. These files include:
- Compiler warnings and errors
- Abstract Syntax Tree (AST) representations
- Any other relevant compilation output

### Private Test Lists

You can create a private list of additional tests not tracked publicly by using the `localtestlist` file. These tests are automatically included in the `diff` and `bump` processes.

Sources: [README.md:331-333]()

## Running Tests

### Google Test Execution

```bash
# From the build directory
ctest

# For Windows, specify the build configuration
ctest -C {Debug|Release|RelWithDebInfo|MinSizeRel}

# Run the test binary directly for more control
<dir-to-glslangtests-in-build-dir>/glslangtests
```

### runtests Script Execution

```bash
cd $SOURCE_DIR/Test && ./runtests
```

Note: If some tests fail with validation errors, there may be a mismatch between the version of `spirv-val` on the system and the version of glslang. In this case, run `update_glslang_sources.py` to sync the required dependencies.

Sources: [README.md:277-303]()

## Continuous Integration

Glslang uses GitHub Actions for continuous integration, testing the codebase across multiple platforms, compilers, and configurations.

### Key Workflows

1. **Continuous Integration** ([.github/workflows/continuous_integration.yml]())
   - Triggered by pull requests to the main branch
   - Tests across multiple platforms (Linux, macOS, Windows)
   - Various compiler configurations (gcc, clang, MSVC)
   - Multiple build types (Debug, Release)
   - Sanitizer builds (Address, Thread, Undefined Behavior)

2. **Continuous Deployment** ([.github/workflows/continuous_deployment.yml]())
   - Triggered by pushes to the main branch
   - Builds and packages the code for distribution
   - Creates downloadable artifacts

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["Continuous Integration<br>Workflow"]
    Push["Push to main"] --> CD["Continuous Deployment<br>Workflow"]
    
    subgraph "CI Matrix"
        Linux["Ubuntu<br>GCC/Clang<br>Debug/Release"]
        MacOS["macOS<br>Clang<br>Debug/Release"]
        Windows["Windows<br>MSVC<br>Debug/Release"]
        iOS["iOS Build"]
        Android["Android Build"]
        Emscripten["Emscripten Build"]
        ASAN["Linux Sanitizers<br>Address/Thread/UB"]
    end
    
    CI --> Linux & MacOS & Windows & iOS & Android & Emscripten & ASAN
    
    Linux --> RunTests["Run Tests"]
    MacOS --> RunTests
    Windows --> RunTests
    ASAN --> RunTests
    
    CD --> Build["Build Packages"]
    Build --> Test["Test Packages"]
    Test --> Deploy["Deploy Artifacts"]
```

Sources: [.github/workflows/continuous_integration.yml](), [.github/workflows/continuous_deployment.yml]()

### CI Job Structure

The CI workflow includes several job types:

1. **Platform-specific builds**
   - Linux (Ubuntu) with GCC and Clang
   - macOS with Clang
   - Windows with MSVC

2. **Specialized builds**
   - Shared library builds
   - Sanitizer builds (Address, Thread, Undefined Behavior)
   - Backward compatibility tests

3. **Platform-specific deployment**
   - iOS
   - Android
   - Emscripten (Web/WASM)

Each job:
1. Checks out the code
2. Sets up the build environment
3. Runs `update_glslang_sources.py` to sync dependencies
4. Configures the build with CMake
5. Builds the code
6. Runs the tests
7. Verifies that the known validation failures match expectations

Sources: [.github/workflows/continuous_integration.yml:12-321]()

## Contributing Tests

When making changes that modify functionality, test results should always be included with pull requests.

### Adding Unit Tests

To add unit tests:
1. Use the Google Test framework
2. Place tests in the `gtests/` directory
3. Follow existing test patterns

### Adding Integration Tests

For integration tests:
1. Add test input files to the `Test/` directory
2. Register them in the appropriate `gtests/*.FromFile.cpp` file
3. Run with `--update-mode` to generate initial expected outputs
4. Review the generated outputs for correctness

### Updating Expected Results

To update expected test results:
1. For Google Test: Use the `--update-mode` flag which will overwrite the golden files in `baseResults/`
2. For `runtests`: Run the tests, then use the `bump` script to copy results from `localResults/` to `baseResults/`

Sources: [README.md:305-333]()

## SPIR-V Remapper Testing

The SPIR-V remapper (`SPVRemapper`) is tested as part of the overall test suite.

```mermaid
flowchart TD
    spirvbin["SPVRemapper<br>SPIRV/SPVRemapper.cpp"] --> |Optimizations| DoEverything["DO_EVERYTHING<br>All Optimizations"]
    
    subgraph "SPVRemapper Options"
        STRIP["STRIP<br>Strip Debug Info"]
        MAP_TYPES["MAP_TYPES<br>Remap Type IDs"]
        MAP_NAMES["MAP_NAMES<br>Remap Name IDs"]
        MAP_FUNCS["MAP_FUNCS<br>Remap Function IDs"]
        DCE_FUNCS["DCE_FUNCS<br>Dead Function Elimination"]
        DCE_VARS["DCE_VARS<br>Dead Variable Elimination"]
        DCE_TYPES["DCE_TYPES<br>Dead Type Elimination"]
        OPT_LOADSTORE["OPT_LOADSTORE<br>Optimize Load/Store"]
    end
    
    DoEverything --> STRIP & MAP_TYPES & MAP_NAMES & MAP_FUNCS & DCE_FUNCS & DCE_VARS & DCE_TYPES & OPT_LOADSTORE
    
    SPIR-V["SPIR-V Binary"] --> spirvbin
    spirvbin --> OptimizedSPIRV["Optimized SPIR-V"]
```

The remapper is used to:
- Strip debug information
- Remap IDs for optimal SPIR-V size
- Perform dead code elimination
- Optimize load/store operations

The spirv-remap tool provides a command-line interface to the remapper functionality, and tests for this functionality are included in the general test suite.

Sources: [SPIRV/SPVRemapper.h:61-81](), [SPIRV/SPVRemapper.cpp](), [StandAlone/spirv-remap.cpp]()

## Test Execution Details

When tests are run through CMake's CTest, the following steps occur:

1. The test executable `glslangtests` is run
2. For each test case, input shader files are compiled
3. The output is compared with expected results in `baseResults/`
4. If there are differences, the test fails

Additionally, the system checks for validation failures and compares them against a known list of expected validation failures:

```bash
grep -l 'Validation failed' Test/baseResults/* | sort -fd | diff -u Test/baseResults/validation_fails.txt -
```

This ensures that any validation failures are either expected or caught as errors.

Sources: [.github/workflows/continuous_integration.yml:45-46]()

## Summary

The testing infrastructure in glslang combines unit tests, integration tests, and continuous integration to maintain code quality across multiple platforms and configurations. By following the established patterns for adding and updating tests, contributors can ensure that their changes are properly validated.

---

