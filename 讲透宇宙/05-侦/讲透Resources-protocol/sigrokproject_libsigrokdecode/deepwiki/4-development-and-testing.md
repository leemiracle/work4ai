<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/libsigrokdecode · page 4 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/lib.h](tests/lib.h)

</details>



This page provides a comprehensive guide for developers who want to work on libsigrokdecode itself, covering both development setup and testing procedures. For specific information about writing and testing protocol decoders, see [Writing and Testing Protocol Decoders](#4.1). For contribution guidelines, see [Contributing Guidelines](#4.2).

## Development Environment Setup

Setting up a proper development environment is crucial for working effectively with libsigrokdecode. The project uses a standard autotools-based build system with specific dependencies related to signal processing and Python integration.

### Prerequisites

Before starting development on libsigrokdecode, you'll need the following components:

- C compiler (GCC or Clang)
- Python development files (Python 3.x)
- Autotools (autoconf, automake, libtool)
- pkg-config
- Check library (for testing)
- Git (for version control)

### Build Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Run ./autogen.sh"]
    C --> D["Run ./configure with Development Options"]
    D --> E["Run make"]
    E --> F["Run make check"]
    F --> G["Development Ready"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
```

The typical workflow for setting up a development environment involves:

1. Cloning the repository: `git clone https://github.com/sigrokproject/libsigrokdecode.git`
2. Running `./autogen.sh` to generate the configure script
3. Running `./configure` with appropriate development flags (e.g., `--enable-debug`)
4. Building the library with `make`
5. Running the test suite with `make check`

For development, we recommend using these configure options:
- `--enable-debug`: Enables debug symbols and debug output
- `--disable-shared`: Builds static libraries for easier debugging
- `--enable-warnings`: Enables additional compiler warnings

Sources: [tests/lib.h:23-24]()

## Testing Architecture

The libsigrokdecode testing framework uses the Check unit testing framework for C. Tests are organized into suites that correspond to the major components of the library.

### Test Suite Organization

```mermaid
flowchart LR
    subgraph "Test Suite Structure"
        MainTest["main test runner"] --> CoreSuite["suite_core()"]
        MainTest --> DecoderSuite["suite_decoder()"]
        MainTest --> InstanceSuite["suite_inst()"]
        MainTest --> SessionSuite["suite_session()"]
        
        CoreSuite --> CoreTests["Core library tests"]
        DecoderSuite --> DecoderTests["Decoder management tests"]
        InstanceSuite --> InstanceTests["Instance handling tests"]
        SessionSuite --> SessionTests["Session handling tests"]
    end
    
    subgraph "Test Fixture"
        Setup["srdtest_setup()"] --- Test["Individual Test"]
        Test --- Teardown["srdtest_teardown()"]
    end
```

The testing architecture consists of four main test suites:

1. **Core Suite**: Tests the fundamental functionality of the library, including initialization, error handling, and versioning.
2. **Decoder Suite**: Tests the decoder management functionality, including loading, listing, and unloading protocol decoders.
3. **Instance Suite**: Tests the creation and configuration of decoder instances.
4. **Session Suite**: Tests the session management functionality, including data handling and processing.

Each test uses the `srdtest_setup()` and `srdtest_teardown()` functions to ensure a clean test environment.

Sources: [tests/lib.h:26-29]()

### Testing Methodology

The testing system follows a standard unit testing approach, with these key components:

1. **Test Fixtures**: Setup and teardown functions that prepare the environment for each test
2. **Test Cases**: Individual test functions that verify specific aspects of functionality
3. **Test Suites**: Collections of related test cases
4. **Test Runner**: The main program that executes all test suites

Tests are designed to verify:
- Correct behavior under normal conditions
- Proper error handling for invalid inputs
- Memory management and resource cleanup
- API consistency

Sources: [tests/lib.h:23-29]()

## Development Workflow

The development workflow for libsigrokdecode follows standard open-source practices with an emphasis on test-driven development.

```mermaid
flowchart TD
    Issue["Identify Issue/Feature"] --> Fork["Fork Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Tests["Write Tests"]
    Tests --> Implement["Implement Feature/Fix"]
    Implement --> RunTests["Run Tests"]
    RunTests -->|Fail| Revise["Revise Implementation"]
    Revise --> RunTests
    RunTests -->|Pass| PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review -->|Changes Requested| Revise
    Review -->|Approved| Merge["Merge to Main"]
```

### Code-to-Test Relationship

The following diagram illustrates how the test files correspond to the core library components:

```mermaid
flowchart LR
    subgraph "Library Code"
        Core["libsigrokdecode core (srd.c)"]
        DecoderMgmt["Decoder management (decoder.c)"]
        InstanceMgmt["Instance handling (instance.c)"]
        SessionMgmt["Session handling (session.c)"]
    end
    
    subgraph "Test Code"
        CoreTest["test_core.c"]
        DecoderTest["test_decoder.c"]
        InstTest["test_inst.c"]
        SessionTest["test_session.c"]
    end
    
    Core --- CoreTest
    DecoderMgmt --- DecoderTest
    InstanceMgmt --- InstTest
    SessionMgmt --- SessionTest
```

This parallel structure ensures comprehensive test coverage for all major components of the library.

Sources: [tests/lib.h:26-29]()

## Debugging Techniques

Effective debugging is essential for development. Here are the recommended approaches for debugging libsigrokdecode:

### Using Debug Output

The library includes a comprehensive logging system that can be enabled with the `--enable-debug` configure option. This generates detailed debug output that can help pinpoint issues.

### Using GDB for Debugging

For deep debugging, GDB can be used effectively:

1. Build with debug symbols: `./configure --enable-debug CFLAGS="-g -O0"`
2. Run the test suite under GDB: `gdb --args make check`
3. Or run a specific test: `gdb --args tests/check_decoder`

### Debugging Python Integration Issues

When debugging Python integration issues, these techniques are helpful:

1. Setting `PYTHONVERBOSE=1` environment variable
2. Using Python's traceback module to get more detailed error information
3. Adding debug print statements in Python decoders

## Performance Optimization

When optimizing libsigrokdecode performance, focus on these areas:

| Component | Optimization Focus | Tools |
|-----------|-------------------|-------|
| C Core | Memory allocation and pointer handling | Valgrind, callgrind |
| Python Interface | Minimizing data conversion overhead | cProfile, Python performance timers |
| Protocol Decoders | Efficient algorithms in decoder implementation | Python profilers |
| Data Processing | Buffer handling and memory footprint | Memory profilers |

### Memory Management Guidelines

Memory management is critical in libsigrokdecode due to its need to process large amounts of signal data:

1. Avoid unnecessary memory allocations and copies
2. Use appropriate data structures for the task at hand
3. Release resources promptly after use
4. Verify memory handling with Valgrind

## Continuous Integration

The project uses continuous integration to ensure code quality:

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI System"]
    CI --> Build["Build on Multiple Platforms"]
    Build --> UnitTests["Run Unit Tests"]
    UnitTests --> CoverageScan["Code Coverage Scan"]
    UnitTests --> StaticAnalysis["Static Analysis"]
    CoverageScan --> Results["Report Results"]
    StaticAnalysis --> Results
    Results -->|Pass| Approval["Ready for Review"]
    Results -->|Fail| FixIssues["Fix Issues"]
    FixIssues --> PR
```

The CI system helps catch issues early by:
- Building on multiple platforms (Linux, macOS, Windows)
- Running the full test suite
- Performing static analysis
- Tracking test coverage

## Documentation Standards

Documentation is an integral part of the development process:

1. **Code Documentation**: All public API functions should have comprehensive comments
2. **Internal Documentation**: Complex functions and algorithms should be explained
3. **Wiki Documentation**: System-level documentation should be maintained in the wiki
4. **Development Notes**: Changes that affect the development process should be documented

## Conclusion

Developing and testing libsigrokdecode requires understanding both the C core library and the Python integration. By following the guidelines in this document, developers can effectively contribute to the project while maintaining its reliability and performance.

For specific information about writing protocol decoders, refer to [Writing and Testing Protocol Decoders](#4.1). For guidance on contributing to the project, see [Contributing Guidelines](#4.2).

Sources: [tests/lib.h:20-31]()

---

