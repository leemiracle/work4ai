<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 10 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VisualC-GDK/SDL_test/SDL_test.vcxproj
- VisualC/SDL_test/SDL_test.vcxproj
- VisualC/SDL_test/SDL_test.vcxproj.filters
- include/SDL3/SDL_test_assert.h
- include/SDL3/SDL_test_crc32.h
- include/SDL3/SDL_test_fuzzer.h
- include/SDL3/SDL_test_harness.h
- include/SDL3/SDL_test_log.h
- include/SDL3/SDL_test_md5.h
- src/test/SDL_test_assert.c
- src/test/SDL_test_fuzzer.c
- src/test/SDL_test_harness.c
- src/test/SDL_test_internal.h
- src/test/SDL_test_log.c
- test/CMakeLists.txt
- test/testautomation_sdltest.c
- test/testffmpeg.c
- test/testffmpeg_vulkan.c
- test/testffmpeg_vulkan.h
- test/testpopup.c
- test/testqsort.c
- test/testshape.c
- test/testvulkan.c
- test/win32/sdlprocdump.c

</details>



The SDL testing infrastructure provides a multi-layered approach to ensuring library stability across dozens of platforms. It consists of a dedicated test support library (`SDL_test`), an extensive automated test suite (`testautomation`), and a collection of example programs that serve as both functional tests and developer documentation.

## SDL Test Framework
The `SDL_test` library is a separate static library designed to support SDL-based test applications. It provides a specialized test harness, reproducible fuzzing utilities, and common assertions.

*   **Test Harness**: Manages the execution of test suites and individual cases, supporting features like test filtering, iterations, and execution keys for fuzzer reproducibility [src/test/SDL_test_harness.c:42-54]().
*   **Fuzzer and Randomness**: Provides data generators for fuzzing test data in a reproducible way using an execution key to seed the internal random state [src/test/SDL_test_fuzzer.c:46-50]().
*   **Assertions and Logging**: Offers specialized functions for verifying SDL-specific states, logging messages with priorities, and tracking test results [src/test/SDL_test_harness.c:29-40]().
*   **Common Utilities**: Includes memory tracking, CRC32 calculation, MD5 hashing, and image comparison tools [include/SDL3/SDL_test_harness.h:101-110]().

For details, see [SDL Test Framework](#10.1).

### Test Harness Architecture
The following diagram illustrates the relationship between the test harness and the execution of test suites.

**Test Execution Model**
```mermaid
graph TD
    subgraph "Harness Space"
        RUNNER["SDLTest_TestSuiteRunner"]
        HARNESS_C["SDL_test_harness.c"]
    end

    subgraph "Test Suite Definition"
        TS_REF["SDLTest_TestSuiteReference"]
        TC_REF["SDLTest_TestCaseReference"]
    end

    subgraph "Execution Flow"
        SETUP["SDLTest_TestCaseSetUpFp"]
        TEST_FN["SDLTest_TestCaseFp"]
        TEARDOWN["SDLTest_TestCaseTearDownFp"]
    end

    RUNNER -->|executes| TS_REF
    TS_REF -->|contains| TC_REF
    TC_REF -->|calls| SETUP
    SETUP -->|then| TEST_FN
    TEST_FN -->|finally| TEARDOWN
    HARNESS_C -->|manages| RUNNER
```
Sources: [include/SDL3/SDL_test_harness.h:75-98](), [src/test/SDL_test_harness.c:212-240]()

## Automated Test Suites and CI
SDL uses a comprehensive CI/CD pipeline primarily driven by GitHub Actions to validate commits across Windows, Linux, macOS, Android, iOS, and various console/embedded platforms.

*   **Test Automation Suite**: A large collection of non-interactive tests located in the `test/` directory (e.g., `testautomation_sdltest.c`) that utilize the `SDL_test` framework [test/testautomation_sdltest.c:1-10]().
*   **CI Configuration**: Workflows are defined to handle cross-platform builds, including specialized environments like Emscripten which utilizes a custom Python-based server for test delivery [test/CMakeLists.txt:78-89]().
*   **Platform-Specific Tooling**: Includes `sdlprocdump` for Windows minidump generation and GDB batch mode integration for Unix-like systems [test/CMakeLists.txt:61-76]().

For details, see [Automated Test Suites and CI](#10.2).

## Example Programs and Demos
The `test/` directory contains numerous standalone applications that demonstrate specific SDL features. These serve as "interactive tests" and reference implementations for users.

*   **Functional Demos**: Programs like `testffmpeg.c` demonstrate complex subsystem integration (Video, Audio, and GPU) with external libraries like FFmpeg and Vulkan [test/testffmpeg.c:108-176](), [test/testffmpeg_vulkan.c:85-123]().
*   **Standard Library Tests**: Utilities like `testqsort.c` verify SDL's internal implementations of standard functions against system defaults [test/testqsort.c:83-99]().
*   **Feature-Specific Tests**: Dedicated programs for testing transparency and window shaping (`testshape.c`) or modern graphics APIs (`testvulkan.c`) [test/testshape.c:82-112](), [test/testvulkan.c:149-169]().

For details, see [Example Programs and Demos](#10.3).

### Test Infrastructure Components
This diagram maps the high-level testing concepts to their specific code entities.

**Testing Entity Map**
```mermaid
graph LR
    subgraph "Natural Language"
        Harness["Test Harness"]
        Fuzzer["Reproducible Fuzzer"]
        Suite["Test Suite"]
        Utils["Test Utilities"]
    end

    subgraph "Code Entity Space"
        Harness --- H_CODE["SDLTest_ExecuteTestSuiteRunner()"]
        Fuzzer --- F_CODE["SDLTest_FuzzerInit(execKey)"]
        Suite --- S_CODE["SDLTest_TestSuiteReference"]
        Utils --- U_CODE["sdltests_utils"]
    end

    H_CODE --- H_FILE["SDL_test_harness.c"]
    F_CODE --- F_FILE["SDL_test_fuzzer.c"]
    S_CODE --- S_FILE["SDL_test_harness.h"]
    U_CODE --- U_FILE["testutils.c"]
```
Sources: [src/test/SDL_test_harness.c:111-168](), [src/test/SDL_test_fuzzer.c:46-55](), [include/SDL3/SDL_test_harness.h:89-98](), [test/CMakeLists.txt:52-54]()

## Build System Integration
The testing infrastructure is integrated directly into the CMake build system. Users can configure the build to include tests, link against shared or static SDL libraries, and include resource files.

| Feature | CMake Variable / Target | Description |
| :--- | :--- | :--- |
| Build Tests | `add_sdl_test_executable` | Function to define test targets with dependencies [test/CMakeLists.txt:155-165]() |
| Resource Handling | `copy-sdl-test-resources` | Custom target to deploy assets like `.png` and `.wav` to the bin directory [test/CMakeLists.txt:109-134]() |
| Memory Tracking | `SDLTEST_TRACKMEM` | Option to run tests with internal memory tracking [test/CMakeLists.txt:59]() |
| Windows Minidumps | `SDLTEST_PROCDUMP` | Enables `sdlprocdump` for crash analysis [test/CMakeLists.txt:62-65]() |
| Browser Testing | `SDLTEST_BROWSER` | Specifies the browser for Emscripten-based unit tests [test/CMakeLists.txt:79]() |

Sources: [test/CMakeLists.txt:52-175]()

---

