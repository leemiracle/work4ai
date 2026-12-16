<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 9 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/chip.c](tests/chip.c)
- [tests/io_mock.h](tests/io_mock.h)
- [tests/meson.build](tests/meson.build)
- [tests/tests.c](tests/tests.c)
- [tests/tests.h](tests/tests.h)
- [tests/wraps.h](tests/wraps.h)

</details>



## Purpose and Scope

This document describes the testing framework used by the flashrom project. It covers the overall architecture, how tests are organized, the mocking system used to isolate tests from actual hardware, and the different types of tests implemented. The testing framework is designed to verify correctness of flashrom's operations without requiring actual hardware for most tests.

## Test Architecture Overview

The flashrom testing framework uses CMocka as its unit testing library and implements an extensive mocking system to allow testing hardware operations without actual hardware. The framework is organized into test groups that target specific components of the codebase.

```mermaid
flowchart TD
    subgraph "Test Framework Architecture"
        A["CMocka Unit Test Framework"] --> B["Main Test Runner\n(tests.c)"]
        B --> C["Test Groups"]
        B --> D["Hardware Mocking System"]
        D --> E["System Call Wrappers"]
        D --> F["I/O Mocking"]
        C --> G["Helpers Tests"]
        C --> H["Flashrom Core Tests"]
        C --> I["libflashrom API Tests"]
        C --> J["SPI Protocol Tests"]
        C --> K["Lifecycle Tests"]
        C --> L["Layout Tests"]
        C --> M["Chip Operation Tests"]
        C --> N["Chip Write Protection Tests"]
        C --> O["Self-check Tests"]
    end
```

Sources: [tests/tests.c:456-595](), [tests/tests.h:22-128]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Runner as "Test Runner (main)"
    participant CMocka as "CMocka Framework"
    participant TestGroups as "Test Groups"
    participant Mocks as "Mocking System"
    
    User->>Runner: Execute test binary
    Runner->>Runner: Initialize test environment
    Runner->>CMocka: Configure test filter and output
    Runner->>Runner: Create background thread (for BSD fileno compatibility)
    
    Runner->>CMocka: Run helpers.c tests
    CMocka->>TestGroups: Execute helpers tests
    TestGroups->>Mocks: Use mocked functions when needed
    Mocks-->>TestGroups: Return mocked results
    TestGroups-->>CMocka: Report test results
    
    Runner->>CMocka: Run other test groups
    CMocka->>TestGroups: Execute tests
    TestGroups->>Mocks: Use mocked functions when needed
    Mocks-->>TestGroups: Return mocked results
    TestGroups-->>CMocka: Report test results
    
    CMocka-->>Runner: Return overall status
    Runner-->>User: Return exit code
```

Sources: [tests/tests.c:434-596]()

## Mocking System

The testing framework implements an extensive mocking system that intercepts system calls, file operations, and hardware I/O. This allows tests to run without actual hardware while still testing the code paths that would normally interact with hardware.

### I/O Mocking Interface

```mermaid
classDiagram
    class io_mock {
        +void* state
        +outb()
        +inb()
        +outw()
        +inw()
        +outl()
        +inl()
        +libusb_* functions
        +iom_open()
        +iom_fcntl()
        +iom_ioctl()
        +iom_read()
        +iom_write()
        +iom_fopen()
        +iom_fgets()
        +iom_fread()
        +iom_fwrite()
        +iom_fprintf()
        +iom_fclose()
        +fallback_open_state
    }
    
    class io_mock_fallback_open_state {
        +unsigned int noc
        +const char* paths[MAX_MOCK_OPEN]
        +int flags[MAX_MOCK_OPEN]
    }
    
    io_mock --> io_mock_fallback_open_state: contains

    class test_wrapper_functions {
        +__wrap_open()
        +__wrap_read()
        +__wrap_write()
        +__wrap_ioctl()
        +__wrap_fopen()
        +__wrap_fclose()
        +__wrap_OUTB()
        +__wrap_INB()
        +and many more...
    }
    
    test_wrapper_functions --> io_mock: uses
```

Sources: [tests/io_mock.h:31-135](), [tests/wraps.h:16-84](), [tests/tests.c:43-365]()

The mocking system is based on function wrapping using the linker's `--wrap` option. This allows the test framework to intercept calls to system functions and either redirect them to mock implementations or pass them through to the real functions when needed.

## Test Types

The testing framework supports multiple types of tests that target different levels of functionality:

### Unit Tests

These test individual functions in isolation, using mocks to simulate dependencies. For example, the helpers tests check utility functions like `address_to_bits`, `bitcount`, etc.

### Integration Tests

These test interactions between multiple components. For example, the lifecycle tests verify that a programmer can be properly initialized and shut down.

### Mock-based Chip Operation Tests

These simulate operations on a flash chip by maintaining a mock chip state in memory.

```mermaid
flowchart TD
    subgraph "Mock-based Chip Test Architecture"
        A["Test Function\n(e.g., erase_chip_test_success)"] --> B["setup_chip()"]
        B --> C["flashrom_flash_erase()"]
        C --> D["Mock Operations\n(read_chip, write_chip, block_erase_chip)"]
        D --> E["g_chip_state Buffer\n(simulates chip memory)"]
        A --> F["teardown()"]
    end
```

Sources: [tests/chip.c:54-82](), [tests/chip.c:100-141](), [tests/chip.c:206-233]()

### Dummyflasher Emulation Tests

These use the dummyflasher programmer to emulate real hardware. The dummyflasher can be configured to behave like specific flash chips.

```mermaid
flowchart TD
    subgraph "Dummyflasher Test Architecture"
        A["Test Function\n(e.g., erase_chip_with_dummyflasher_test_success)"] --> B["setup_chip()"]
        B --> C["flashrom_flash_erase()"]
        C --> D["Dummyflasher\n(emulates physical chip)"]
        B --> E["setup with: bus=spi,emulate=W25Q128FV"]
        A --> F["teardown()"]
    end
```

Sources: [tests/chip.c:267-295](), [tests/chip.c:100-141]()

## Test Groups

The flashrom test suite is organized into several test groups, each focusing on a specific component of the system:

| Test Group | Description | Source File |
|------------|-------------|-------------|
| helpers | Tests for utility functions | tests/helpers.c |
| selfcheck | Validation of internal data structures | tests/selfcheck.c |
| flashrom | Tests for core flashrom functionality | tests/flashrom.c |
| libflashrom | Tests for the libflashrom API | tests/libflashrom.c |
| spi25 | Tests for SPI flash protocol operations | tests/spi25.c |
| lifecycle | Tests for programmer initialization and shutdown | tests/lifecycle.c |
| layout | Tests for flash layout handling | tests/layout.c |
| chip | Tests for chip operations (read/write/erase) | tests/chip.c |
| chip_wp | Tests for write protection features | tests/chip_wp.c |
| erase_func_algo | Tests for erase algorithms | tests/erase_func_algo.c |
| udelay | Tests for delay functions | tests/udelay.c |

Sources: [tests/tests.c:456-595](), [tests/tests.h:22-128](), [tests/meson.build:14-30]()

## Build System Integration

The test framework is integrated into the flashrom build system using Meson. The `meson.build` file in the tests directory defines how to compile and link the test suite.

```mermaid
flowchart TD
    subgraph "Test Build System"
        A["tests/meson.build"] --> B["Collect Test Sources"]
        B --> C["Define Wrapped Functions\n(using -Wl,--wrap)"]
        C --> D["Build flashrom_unit_tests Executable"]
        D --> E["Run tests with 'meson test'"]
    end
```

Sources: [tests/meson.build:1-142]()

The build system uses the linker's `--wrap` option to replace system functions with test wrapper versions. This allows the tests to intercept calls to system functions like file operations and hardware I/O.

## Progress Callback System

The test framework includes functionality to test progress reporting for long-running operations. This allows verification that progress is reported correctly during operations like chip erase, read, and write.

```mermaid
flowchart TD
    subgraph "Progress Callback Testing"
        A["Test Function\n(e.g., erase_chip_with_progress)"] --> B["Create progress_user_data"]
        B --> C["flashrom_set_progress_callback_v2()"]
        C --> D["Operation (erase/read/write)"]
        D --> E["progress_callback()"]
        E --> F["Verify progress reporting is monotonic"]
    end
```

Sources: [tests/chip.c:49-98](), [tests/chip.c:235-265]()

## Test Execution

To run the tests, execute the `flashrom_unit_tests` binary. You can filter which tests to run by providing a regex pattern as the first argument:

```
./flashrom_unit_tests                  # Run all tests
./flashrom_unit_tests chip             # Run only chip tests
./flashrom_unit_tests 'spi.*success'   # Run successful SPI tests
```

The test runner creates a thread that does nothing, which is a workaround for BSD platforms to ensure that `fileno` can be mocked properly in a multi-threaded environment.

Sources: [tests/tests.c:430-455]()

## Contributing New Tests

When adding new functionality to flashrom, it's important to add corresponding tests. The testing framework is designed to be extensible, allowing new test groups to be added easily.

1. Create a new test function in an appropriate test file or create a new test file
2. Add the function declaration to tests.h
3. Add the test to the appropriate test group in tests.c
4. If needed, add mock functions to support the new test

---

