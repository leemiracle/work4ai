<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 9 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [tests/__init__.py](tests/__init__.py)
- [tests/common.py](tests/common.py)
- [tests/frontend_tests.py](tests/frontend_tests.py)
- [tests/inferior.c](tests/inferior.c)
- [tests/lldb_api_tests.py](tests/lldb_api_tests.py)
- [tests/lldb_cli_tests.py](tests/lldb_cli_tests.py)
- [tests/test.c](tests/test.c)

</details>



This page documents the testing framework used in Voltron, explaining how tests are structured, how to run them, and how to create new tests for the system. 

## Overview of Testing Architecture

Voltron employs a comprehensive testing approach that validates different layers of the system, from low-level debugger adaptors to end-to-end CLI interactions. The testing architecture mirrors the plugin-based design of the main system.

```mermaid
flowchart TD
    subgraph "Test Types"
        API["API Tests"]
        Frontend["Frontend Tests"]
        CLI["CLI Tests"]
    end
    
    subgraph "Test Infrastructure"
        Nose["Nose Test Runner"]
        Common["Common Test Utilities"]
        TestInferior["Test Inferior Program"]
    end
    
    subgraph "System Under Test"
        Client["Client"]
        Server["Server"]
        Adaptor["Debugger Adaptor"]
        Debugger["Debugger Host"]
    end
    
    API -->|"Tests"| Adaptor
    Frontend -->|"Tests"| Client --> Server --> Adaptor
    CLI -->|"Tests"| Server --> Adaptor --> Debugger
    
    Nose -->|"Runs"| API
    Nose -->|"Runs"| Frontend
    Nose -->|"Runs"| CLI
    
    Common -->|"Supports"| API
    Common -->|"Supports"| Frontend
    Common -->|"Supports"| CLI
    
    TestInferior -->|"Used by"| API
    TestInferior -->|"Used by"| Frontend
    TestInferior -->|"Used by"| CLI
```

Sources: [tests/lldb_api_tests.py](), [tests/frontend_tests.py](), [tests/lldb_cli_tests.py](), [tests/common.py]()

## Test Hierarchy

Voltron's tests are organized in a hierarchy that tests the system at different levels of abstraction:

1. **API Tests** - Test debugger adaptors directly without the server/client components
2. **Frontend Tests** - Test the client-server-adaptor communication chain
3. **CLI Tests** - End-to-end tests that test the entire system through the debugger CLI

```mermaid
classDiagram
    class BaseTest {
        +setup()
        +teardown()
    }
    
    class APITest {
        +test_version()
        +test_registers()
        +test_memory()
        +test_disassemble()
        +test_breakpoints()
    }
    
    class FrontendTest {
        +test_state_no_target()
        +test_state_stopped()
        +test_registers()
        +test_memory()
        +test_multi_request()
    }
    
    class CLITest {
        +test_bad_request()
        +test_version()
        +test_registers()
        +test_memory()
        +test_state_stopped()
    }
    
    BaseTest <|-- APITest
    BaseTest <|-- FrontendTest
    BaseTest <|-- CLITest
```

Sources: [tests/lldb_api_tests.py](), [tests/frontend_tests.py](), [tests/lldb_cli_tests.py]()

## Test Components

### Test Inferior

The test inferior is a simple C program used in various tests to provide a predictable debugging target. It supports different behaviors based on command-line arguments:

| Argument | Behavior |
|----------|----------|
| sleep    | Sleeps for 5 seconds |
| loop     | Enters an infinite loop |
| function | Calls a test function |
| crash    | Deliberately causes a segmentation fault |

Sources: [tests/inferior.c:10-47]()

### Common Test Utilities

Common testing utilities include:

1. **Logging Configuration** - Sets up consistent logging across tests
2. **Mock Responses** - Predefined responses for various API calls
3. **Mock Injection** - Utility to inject mocks into adaptors for testing

Sources: [tests/common.py:1-91]()

## Test Types in Detail

### API Tests

API tests directly test the debugger adaptor classes without going through the server-client communication layer.

```mermaid
sequenceDiagram
    participant Test
    participant Adaptor as "DebuggerAdaptor"
    participant Debugger as "Debugger Host (LLDB)"
    
    Test->>Adaptor: test_registers()
    Adaptor->>Debugger: registers()
    Debugger-->>Adaptor: register values
    Adaptor-->>Test: registers response
    
    Test->>Adaptor: test_memory()
    Adaptor->>Debugger: memory(address, length)
    Debugger-->>Adaptor: memory data
    Adaptor-->>Test: memory response
    
    Test->>Adaptor: test_disassemble()
    Adaptor->>Debugger: disassemble(count)
    Debugger-->>Adaptor: disassembly
    Adaptor-->>Test: disassembly response
```

Key test functions include:
- `test_version()` - Tests the version reporting
- `test_registers()` - Tests register access
- `test_memory()` - Tests memory reading
- `test_disassemble()` - Tests disassembly functionality
- `test_breakpoints()` - Tests breakpoint information

Sources: [tests/lldb_api_tests.py:56-162]()

### Frontend Tests

Frontend tests validate the client-server-adaptor communication chain by creating client requests and verifying the responses.

```mermaid
sequenceDiagram
    participant Test
    participant Client
    participant Server
    participant Adaptor as "DebuggerAdaptor"
    participant Debugger as "Debugger Host (LLDB)"
    
    Test->>Client: create_request('registers')
    Client->>Server: send_request(req)
    Server->>Adaptor: registers()
    Adaptor->>Debugger: API call
    Debugger-->>Adaptor: register values
    Adaptor-->>Server: registers response
    Server-->>Client: response
    Client-->>Test: response data
```

Key test functions include:
- `test_state_no_target()` - Tests error handling with no active target
- `test_state_stopped()` - Tests state reporting when debuggee is stopped
- `test_targets()` - Tests target information
- `test_registers()` - Tests register access through client
- `test_multi_request()` - Tests sending multiple requests simultaneously

Sources: [tests/frontend_tests.py:69-175]()

### CLI Tests

CLI tests are end-to-end tests that use the debugger's command-line interface to interact with Voltron, testing the full stack including the CLI integration.

```mermaid
sequenceDiagram
    participant Test
    participant CLI as "Debugger CLI"
    participant Voltron as "Voltron Plugin"
    participant Client
    participant Server
    participant Adaptor as "DebuggerAdaptor"
    
    Test->>CLI: "voltron init"
    CLI->>Voltron: Initialize
    
    Test->>CLI: "b main"
    CLI->>Voltron: Set breakpoint
    
    Test->>CLI: "run loop"
    CLI->>Voltron: Run program
    
    Test->>Client: create_request('registers')
    Client->>Server: send_request(req)
    Server->>Adaptor: registers()
    Adaptor->>CLI: Get registers
    CLI-->>Adaptor: register values
    Adaptor-->>Server: registers response
    Server-->>Client: response
    Client-->>Test: response data
```

Key test functions include:
- `test_bad_request()` - Tests error handling for invalid requests
- `test_version()` - Tests version reporting
- `test_registers()` - Tests register access
- `test_memory()` - Tests memory reading
- `test_state_stopped()` - Tests state reporting when debuggee is stopped

Sources: [tests/lldb_cli_tests.py:116-264]()

## Running Tests

Voltron uses the nose testing framework. To run the tests:

1. Install nose: `pip install nose`
2. Install test dependencies: `pip install mock pexpect`
3. Run all tests: `python -m nose -sv tests/`
4. Run a specific test file: `python -m nose -sv tests/lldb_cli_tests.py`

The Travis CI configuration shows the standard test execution in a CI environment:

```
python -m nose -sv tests/gdb_cli_tests.py
python -m nose -sv tests/lldb_cli_tests.py
```

Sources: [.travis.yml:37-42]()

## Writing New Tests

When writing new tests for Voltron, follow these guidelines:

1. **Choose the appropriate test level**: 
   - For testing adaptor functionality, use the API test pattern
   - For testing client-server communication, use the Frontend test pattern
   - For end-to-end testing, use the CLI test pattern

2. **Use the common infrastructure**:
   - Import common utilities from `tests/common.py`
   - Use the test inferior program for consistent testing

3. **Follow the existing patterns**:
   - Test setup should initialize the appropriate components
   - Test teardown should clean up resources
   - Test functions should have clear assertions

4. **Test both success and error cases**:
   - Verify correct behavior with valid inputs
   - Verify appropriate error handling with invalid inputs

### Example Test Function

A typical test function follows this pattern:

1. Set up the test environment
2. Perform the API request or action
3. Assert the expected outcomes
4. Clean up resources

For example, to test a new API feature:

1. Add a test to the appropriate test file
2. Follow the pattern of existing tests
3. Make sure to test both success and error conditions

## Test Coverage and CI Integration

Voltron uses Travis CI for continuous integration. The CI configuration in `.travis.yml` shows how tests are automatically run in the CI environment. Currently, Voltron tests primarily focus on:

1. LLDB integration on Linux and macOS
2. GDB integration on Linux

Sources: [.travis.yml:1-42]()

## Debugging Tests

When tests fail, the following techniques can be helpful:

1. **Increase verbosity**: Run tests with `-v` or `-vv` options
2. **Check logs**: Examine the test logs in `tests/test.log`
3. **Debug one test**: Run a single test with nose's `-s` option to see all output:
   ```
   python -m nose -sv tests/lldb_cli_tests.py:test_registers
   ```

4. **Add debug prints**: Add `print` statements or use the logging infrastructure to see intermediate values

Sources: [tests/common.py:1-40]()