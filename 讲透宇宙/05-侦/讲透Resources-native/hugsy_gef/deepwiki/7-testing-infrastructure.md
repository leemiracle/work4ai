<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 7 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api/misc.py](tests/api/misc.py)
- [tests/binaries/canary.c](tests/binaries/canary.c)
- [tests/binaries/default.c](tests/binaries/default.c)
- [tests/binaries/utils.h](tests/binaries/utils.h)
- [tests/commands/gef_remote.py](tests/commands/gef_remote.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the testing infrastructure used for validating GEF functionality. GEF employs a remote testing approach that allows commands and features to be tested against various architectures and debugging scenarios. For information about contributing to GEF, see [Contribution Guidelines](#6.3). For details on setting up a development environment, refer to [Setting Up Development Environment](#6.1).

## Overview of the Testing Architecture

GEF uses a sophisticated remote testing framework that enables automated testing of commands and APIs. The testing architecture is designed to validate GEF's cross-architecture capabilities by running tests against various CPU architectures and debugging scenarios.

```mermaid
flowchart TB
    subgraph "Testing Framework"
        RemoteGefTest["RemoteGefUnitTestGeneric"]
        TestUtils["Testing Utilities"]
        TestBinaries["Test Binaries"]
    end

    subgraph "Debug Targets"
        GDBServer["GDBServer Session"]
        QemuUser["QEMU User Session"]
        TestProgram["Debug Target Programs"]
    end

    subgraph "Test Categories"
        CommandTests["Command Tests"]
        APITests["API Tests"]
    end

    RemoteGefTest --> |"inherits from"| UnitTest["Python unittest.TestCase"]
    RemoteGefTest --> |"establishes"| RPyC["RPyC Connection"]
    RemoteGefTest --> |"controls"| GDBServer
    RemoteGefTest --> |"controls"| QemuUser
    
    TestUtils --> |"provides"| RemoteGefTest
    TestBinaries --> |"used by"| TestProgram
    TestProgram --> |"debugged by"| GDBServer
    TestProgram --> |"emulated by"| QemuUser

    CommandTests --> |"extends"| RemoteGefTest
    APITests --> |"extends"| RemoteGefTest
```

Sources: [tests/base.py](), [tests/utils.py:97-168](), [tests/commands/gef_remote.py:9-16]()

## Remote Testing Architecture

The core of GEF's testing framework is the `RemoteGefUnitTestGeneric` class, which uses RPyC (Remote Python Call) to establish a connection between the test runner and GDB. This approach allows test cases to:

1. Start and control a GDB session
2. Execute GEF commands
3. Access the GEF API directly through the remote connection
4. Validate command outputs and memory state

```mermaid
sequenceDiagram
    participant TestCase as "Test Case"
    participant GDBProcess as "GDB Process"
    participant GEF as "GEF Plugin"
    participant Target as "Debug Target"
    
    TestCase->>GDBProcess: Start GDB with GEF
    GDBProcess->>GEF: Load GEF plugin
    TestCase->>GDBProcess: Establish RPyC connection
    TestCase->>GDBProcess: Execute "target debug_binary"
    GDBProcess->>Target: Start/attach to target
    
    TestCase->>GDBProcess: Execute GEF command
    GDBProcess->>GEF: Process command
    GEF->>Target: Access target memory/registers
    GEF-->>GDBProcess: Return command output
    GDBProcess-->>TestCase: Return command result
    
    TestCase->>GDBProcess: Access GEF API via RPyC
    GDBProcess->>GEF: Execute API call
    GEF-->>GDBProcess: Return API result
    GDBProcess-->>TestCase: Return remote result
    
    TestCase->>TestCase: Assert expected behavior
```

Sources: [tests/commands/gef_remote.py:19-75](), [tests/api/misc.py:16-80]()

## Base Test Class Structure

The `RemoteGefUnitTestGeneric` class serves as the foundation for all GEF tests. It handles initialization of the test environment, connecting to GDB, and providing access to the GEF API.

Key components of this class include:

- Setup and teardown methods for test environment
- GDB process management
- RPyC connection establishment
- Helper methods for test execution

Test cases inherit from this base class and implement specific test methods for different commands or API functionalities.

Sources: [tests/commands/nop.py:21-277](), [tests/api/misc.py:16-80]()

## Testing Utilities

GEF provides a comprehensive set of testing utilities in `tests/utils.py` to support the testing framework. These utilities include:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Debug Target | `debug_target()` | Creates or retrieves test binaries for debugging |
| GDBServer | `start_gdbserver()`, `stop_gdbserver()`, `gdbserver_session()` | Manage GDBServer sessions for remote debugging tests |
| QEMU | `start_qemuuser()`, `stop_qemuuser()`, `qemuuser_session()` | Manage QEMU user mode sessions for architecture emulation |
| Memory | `u8()`, `u16()`, `u32()`, `u64()`, `p8()`, `p16()`, `p32()`, `p64()` | Memory reading and writing utilities |
| Symbol | `find_symbol()` | Locate symbols in ELF binaries |
| Text Processing | `findlines()`, `removeafter()`, `removeuntil()` | Process command output text |

```mermaid
classDiagram
    class TestUtils {
        +which(program: str): Path
        +is_64b(): bool
        +is_32b(): bool
        +debug_target(name: str, extension: str): Path
        +start_gdbserver(exe, host, port): Popen
        +stop_gdbserver(gdbserver): None
        +gdbserver_session(port, host, exe): contextmanager
        +start_qemuuser(exe, port): Popen
        +stop_qemuuser(process): None
        +qemuuser_session(): contextmanager
        +find_symbol(binary: Path, symbol: str): int
        +findlines(substring: str, buffer: str): List[str]
        +removeafter(substring: str, buffer: str, included: bool): str
        +removeuntil(substring: str, buffer: str, included: bool): str
        +download_file(url: str): Optional[bytes]
        +u8/u16/u32/u64(x: bytes): int
        +p8/p16/p32/p64(x: int): bytes
    }
```

Sources: [tests/utils.py:20-303]()

## Testing Debug Sessions

GEF tests can be executed in different debug session modes:

### GDBServer Mode

This mode tests GEF's functionality when connected to a remote target via GDBServer:

```python
def test_cmd_gef_remote_gdbserver(self):
    gdb = self._gdb
    gef = self._gef
    root = self._conn.root
    # ... test implementation
    with gdbserver_session(port=port):
        gdb.execute(f"gef-remote {GDBSERVER_DEFAULT_HOST} {port}")
        # ... assertions
```

Sources: [tests/commands/gef_remote.py:26-40](), [tests/utils.py:97-139]()

### QEMU User Mode

This mode tests GEF's functionality with QEMU user-mode emulation, allowing testing for different architectures:

```python
def test_cmd_gef_remote_qemu_user(self):
    # ... test setup
    with qemuuser_session(port=port):
        cmd = f"gef-remote --qemu-user --qemu-binary {self._target} {GDBSERVER_DEFAULT_HOST} {port}"
        gdb.execute(cmd)
        # ... assertions
```

Sources: [tests/commands/gef_remote.py:42-59](), [tests/utils.py:142-167]()

## Test Binaries

The framework includes test binaries in the `tests/binaries/` directory that are used for testing specific functionalities:

- `default.out`: Default test binary used for most tests
- `mmap-known-address.out`: Test binary that maps memory at known addresses
- Other specialized binaries for specific feature testing

The framework can automatically build these binaries using a makefile.

Sources: [tests/binaries/mmap-known-address.c:1-50](), [tests/utils.py:88-94]()

## Writing Tests for GEF Commands

Tests for GEF commands follow a standard pattern:

1. Inherit from `RemoteGefUnitTestGeneric`
2. Define test methods that:
   - Set up the test environment
   - Execute GEF commands
   - Validate command output and/or memory state

Example of a command test structure:

```python
class CommandNameTest(RemoteGefUnitTestGeneric):
    """Test for the 'command_name' command"""
    
    def setUp(self) -> None:
        self._target = debug_target("specific_binary")
        return super().setUp()
    
    def test_basic_functionality(self):
        # Start the debugged program
        self._gdb.execute("start")
        
        # Execute the command
        result = self._gdb.execute("command_name --option", to_string=True)
        
        # Validate the output
        self.assertIn("expected output", result)
        
        # Validate memory state
        memory = self._gef.memory.read(address, size)
        self.assertEqual(expected_value, memory)
```

Sources: [tests/commands/nop.py:21-240]()

## Architecture-Specific Testing

GEF tests can be conditionally executed based on the current architecture using pytest markers:

```python
@pytest.mark.skipif(ARCH not in ("i686", "x86_64"), reason=f"Skipped for {ARCH}")
def test_architecture_specific_feature(self):
    # Test implementation for x86 architectures only
```

This allows the test suite to run on different architectures while skipping tests that are not applicable to the current architecture.

Sources: [tests/commands/nop.py:32-238](), [tests/utils.py:30-34]()

## Running the Test Suite

The test suite is designed to be run using pytest. Tests can be executed against different architectures to validate GEF's cross-architecture support.

Command for running tests:
```
pytest -xvs tests/
```

To run specific test categories:
```
pytest -xvs tests/commands/
pytest -xvs tests/api/
```

Tests can be marked as slow to be skipped in regular test runs:
```python
@pytest.mark.slow
def test_slow_functionality(self):
    # Test implementation that takes a long time
```

Sources: [tests/commands/gef_remote.py:42]()

## Integration with CI Pipeline

The testing framework is integrated with GEF's CI pipeline to automatically run tests on different architectures and validate changes before they are merged.

The CI configuration specifies:
1. Which architectures to test against
2. Which test categories to run
3. Coverage requirements

Sources: [tests/utils.py:35-44]()

## Summary

GEF's testing framework provides a robust infrastructure for validating the functionality of GEF commands and APIs across different architectures and debugging scenarios. The remote testing approach allows for comprehensive testing of GEF's interaction with GDB and target programs, ensuring that GEF works correctly in various environments.

---

