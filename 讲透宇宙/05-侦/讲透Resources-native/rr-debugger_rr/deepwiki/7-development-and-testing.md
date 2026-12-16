<!-- source: DeepWiki mcp.deepwiki.com · repo rr-debugger/rr · page 7 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [release-process/distro-configs/centos9.json](release-process/distro-configs/centos9.json)
- [release-process/distro-configs/debian11.json](release-process/distro-configs/debian11.json)
- [release-process/distro-configs/debian12.json](release-process/distro-configs/debian12.json)
- [release-process/distro-configs/ubuntu20-lts.json](release-process/distro-configs/ubuntu20-lts.json)
- [release-process/distro-configs/ubuntu22-lts.json](release-process/distro-configs/ubuntu22-lts.json)
- [release-process/rr-testing.sh](release-process/rr-testing.sh)
- [release-process/test-system.py](release-process/test-system.py)
- [src/log.cc](src/log.cc)
- [src/log.h](src/log.h)
- [src/test/util.py](src/test/util.py)
- [src/test/util.sh](src/test/util.sh)
- [src/test/watchpoint_unaligned.c](src/test/watchpoint_unaligned.c)
- [src/test/watchpoint_unaligned.py](src/test/watchpoint_unaligned.py)
- [src/test/watchpoint_unaligned.run](src/test/watchpoint_unaligned.run)

</details>



This document provides information for developers working on or with rr, covering the test framework, release process, and guidelines for debugging rr itself. For information about using rr as a debugger for your own applications, see [Overview](#1).

## Test Framework

rr includes a comprehensive test suite to ensure its functionality across different scenarios. The test framework consists of both shell-based and Python-based utilities that support recording, replaying, and validating rr behavior.

### Test Organization

```mermaid
flowchart TD
    subgraph "Test Structure"
        TestCase["Test Cases (.c/.cpp)"] --> TestRunner["Test Runners (.run)"]
        TestRunner --> RecordReplay["Record & Replay Tests"]
        TestRunner --> DebugTests["Debug Tests"]
        DebugTests --> DebugScripts["Python Expect Scripts (.py)"]
    end
    
    subgraph "Test Utilities"
        UtilSh["util.sh"] -->|"Provides"| ShellFunctions["Shell Functions"]
        ShellFunctions --> RecordFn["record()"]
        ShellFunctions --> ReplayFn["replay()"]
        ShellFunctions --> CheckFn["check()"]
        ShellFunctions --> DebugFn["debug_test()"]
        
        UtilPy["util.py"] -->|"Provides"| PyFunctions["Python Functions"]
        PyFunctions --> ExpectFn["expect_debugger()"]
        PyFunctions --> SendFn["send_gdb()/send_lldb()"]
        PyFunctions --> BreakpointFn["breakpoint_at_function()"]
    end
    
    TestCase --> TestExecution["Test Execution"]
    TestRunner --> TestExecution
    ShellFunctions --> TestExecution
    PyFunctions --> TestExecution
```

Sources: [src/test/util.sh](), [src/test/util.py](), [src/test/watchpoint_unaligned.run]()

The test framework consists of:

1. **Test Cases**: C/C++ files implementing scenarios to be tested
2. **Test Runners**: Shell scripts with `.run` extension that execute the test
3. **Debug Scripts**: Python scripts with `.py` extension that drive the debugger during tests
4. **Utility Scripts**: Helper functions in `util.sh` and `util.py`

### The `util.sh` Framework

The `util.sh` script provides the core functionality for running tests in rr. Test runners source this file to gain access to utility functions for recording, replaying, and validating tests.

Key functions include:

| Function | Purpose |
|----------|---------|
| `record` | Records execution of a test executable |
| `replay` | Replays a recorded execution |
| `check` | Verifies outputs match between record and replay |
| `debug_test` | Runs a test with a debugger attached |
| `compare_test` | Combined record/replay/check for simple tests |

A typical test runner (`.run` file) may look as simple as:

```bash
source `dirname $0`/util.sh
compare_test "EXIT-SUCCESS"
```

or for debugger-based tests:

```bash
source `dirname $0`/util.sh
debug_test
```

Sources: [src/test/util.sh:393-505](), [src/test/watchpoint_unaligned.run]()

### Python Test Utilities

For tests that require interaction with a debugger, `util.py` provides a Python-based framework using the `pexpect` library to control GDB or LLDB.

```mermaid
flowchart TD
    subgraph "Python Test Framework"
        PyTest["Python Test Script"] -->|"Uses"| UtilPy["util.py"]
        PyTest -->|"Implements"| TestLogic["Test-specific Logic"]
        UtilPy -->|"Provides"| Core["Core Testing Functions"]
        
        Core --> Debugger["Debugger Interface"]
        Debugger --> GDB["GDB Controls"]
        Debugger --> LLDB["LLDB Controls"]
        
        Core --> Expectations["Expectation Helpers"]
        Expectations --> ExpectToken["expect_debugger()"]
        Expectations --> ExpectBreak["expect_breakpoint_stop()"]
        
        Core --> Actions["Action Helpers"]
        Actions --> SendCmd["send_debugger()"]
        Actions --> Breakpoint["breakpoint_at_function()"]
        Actions --> Continue["cont()"]
    end
```

Sources: [src/test/util.py](), [src/test/watchpoint_unaligned.py]()

The Python utilities provide:

1. **Debugger Control**: Functions to send commands to GDB or LLDB and interpret responses
2. **Test Helpers**: Functions to set breakpoints, continue execution, etc.
3. **Expectation Management**: Functions to verify the debugger behaves as expected

A typical debug test might include:

```python
from util import *

# Set breakpoint at a function
breakpoint = breakpoint_at_function('some_function')

# Continue until the breakpoint is hit
cont()
expect_breakpoint_stop(breakpoint)

# Perform test-specific actions
# ...

# Indicate test completed successfully
ok()
```

Sources: [src/test/util.py:24-222](), [src/test/watchpoint_unaligned.py]()

### Creating New Tests

To create a new test:

1. Create a test case file (`.c` or `.cpp`) that exercises the functionality
2. Create a test runner (`.run`) that uses utility functions from `util.sh`
3. For debugger-based tests, create a Python script (`.py`) that drives the debugger

Test cases should generally include the string "EXIT-SUCCESS" in their output when they pass, which can be checked by the `compare_test` function.

## Logging and Debugging rr

rr includes a flexible logging system that helps developers understand and debug issues within rr itself.

### Logging System

```mermaid
flowchart TD
    subgraph "rr Logging System"
        LogSource["LOG() Macros"] -->|"Generate"| LogStream["log_stream()"]
        LogStream -->|"Write To"| Destination["Log Destination"]
        
        Destination --> StdErr["stderr (default)"]
        Destination --> LogFile["Log File (RR_LOG_FILE)"]
        Destination --> Buffer["Circular Buffer (RR_LOG_BUFFER)"]
        
        LogConfig["Configuration"] -->|"Controls"| LogLevel["Log Levels"]
        LogConfig --> EnvVars["Environment Variables"]
        EnvVars --> RRLog["RR_LOG"]
        EnvVars --> RRLogFile["RR_LOG_FILE"]
        EnvVars --> RRLogBuffer["RR_LOG_BUFFER"]
        
        LogLevel -->|"Per Module"| Modules["Log Modules"]
        Modules --> Fatal["LOG_fatal"]
        Modules --> Error["LOG_error"]
        Modules --> Warn["LOG_warn"]
        Modules --> Info["LOG_info"]
        Modules --> Debug["LOG_debug"]
    end
```

Sources: [src/log.h](), [src/log.cc]()

The rr logging system:

1. **Log Levels**: Supports multiple severity levels (fatal, error, warn, info, debug)
2. **Module-Based**: Logging can be controlled per module (source file)
3. **Configurable**: Controlled via environment variables

#### Controlling Logging

Log levels are specified via the `RR_LOG` environment variable using this format:

```
module1:level1,module2:level2,...
```

For example:
```
RR_LOG=all:debug,task:info
```

This sets the default log level to debug, but limits the "task" module to info-level messages.

When running rr under rr, use `RR_UNDER_RR_LOG` instead of `RR_LOG`.

Sources: [src/log.cc:73-195]()

#### Logging in rr Code

The rr codebase uses several logging macros:

| Macro | Purpose |
|-------|---------|
| `LOG(level)` | Log at specified level |
| `FATAL()` | Log fatal error and exit with stack trace |
| `CLEAN_FATAL()` | Log fatal error and exit without stack trace |
| `ASSERT(task, condition)` | Assert condition or launch emergency debugger |
| `DEBUG_ASSERT(condition)` | Assert in debug builds only |

Example usage:
```cpp
LOG(debug) << "Processing task " << task->tid;
if (error_occurred) {
  FATAL() << "Unexpected error: " << strerror(errno);
}
```

Sources: [src/log.h:177-240]()

### Debugging rr Itself

When rr encounters an internal error, it can launch an "emergency debugger" to help diagnose the issue. This happens when:

1. An `ASSERT()` fails during execution
2. rr detects an internal inconsistency

The emergency debugger allows you to examine the state of both rr and the program it's recording/replaying.

For more detailed debugging:

1. **Set `RR_LOG` appropriately**: Enable debug logging for relevant modules
2. **Use a log file**: Set `RR_LOG_FILE` to capture logs
3. **Run rr under rr**: Record rr itself for more complex issues

## Release Process

rr includes automated infrastructure for testing across multiple Linux distributions before release.

### Cross-Distribution Testing

```mermaid
flowchart TD
    subgraph "Release Testing Infrastructure"
        TestSystem["test-system.py"] -->|"Launches"| EC2VM["EC2 Virtual Machine"]
        EC2VM -->|"Configured With"| DistroConfig["Distribution Config JSON"]
        EC2VM -->|"Runs"| TestScript["rr-testing.sh"]
        
        TestScript -->|"Steps"| GitClone["Clone rr"]
        GitClone --> Build["Build rr"]
        Build --> RunTests["Run Core Tests"]
        RunTests --> IntegrationTests["Run Integration Tests"]
        IntegrationTests --> Package["Create Packages"]
        
        DistroConfig -->|"Defines"| BuildDeps["Build Dependencies"]
        DistroConfig -->|"Defines"| TestDeps["Test Dependencies"]
        DistroConfig -->|"Defines"| Exclusions["Test Exclusions"]
    end
```

Sources: [release-process/test-system.py](), [release-process/rr-testing.sh](), [release-process/distro-configs/ubuntu22-lts.json]()

The release testing process:

1. **VM Creation**: Launches EC2 instances for each supported distribution
2. **Environment Setup**: Installs build and test dependencies
3. **Test Execution**: Builds rr and runs the test suite
4. **Integration Testing**: Tests rr with real applications (Firefox, LibreOffice)
5. **Package Creation**: Creates distribution packages (RPM, DEB, etc.)

### Supported Distributions

rr's release process tests on multiple Linux distributions, including:

| Distribution | Architecture Support |
|--------------|---------------------|
| Ubuntu 20.04 LTS | x86_64 |
| Ubuntu 22.04 LTS | x86_64, arm64 |
| Debian 11 | x86_64 |
| Debian 12 | x86_64, arm64 |
| CentOS Stream 9 | x86_64, arm64 |

Each distribution has a configuration specifying:
- Package dependencies
- Build commands
- Test exclusions (tests known to fail on that platform)

Sources: [release-process/distro-configs/ubuntu22-lts.json](), [release-process/distro-configs/debian12.json](), [release-process/distro-configs/centos9.json]()

### Running the Release Tests

Release testing is typically performed before creating a new release of rr to ensure compatibility across supported platforms.

The process is initiated with:

```bash
./release-process/test-system.py <distro-config.json> <architecture> <keypair-file>
```

This will:
1. Launch an EC2 instance with the specified distribution
2. Run the full test suite
3. Create distribution packages if requested

For a complete release, tests are run on all supported distribution and architecture combinations.

Sources: [release-process/test-system.py:133-202]()

## Best Practices for rr Development

When developing new features or fixing bugs in rr:

1. **Create tests**: Add test cases that verify your changes work correctly
2. **Test across platforms**: Ensure functionality on all supported distributions
3. **Use logging**: Add appropriate LOG statements for debugging purposes
4. **Verify with real applications**: Test with real-world applications in addition to unit tests

For complex changes, consider running the full release test suite before submitting a pull request.

---

