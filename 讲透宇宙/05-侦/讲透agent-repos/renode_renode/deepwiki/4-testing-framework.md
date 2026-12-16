<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 4 Testing Framework · fetched 2026-11-19 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [platforms/cpus/egis_et171.repl](platforms/cpus/egis_et171.repl)
- [platforms/cpus/opentitan-earlgrey-cw310.repl](platforms/cpus/opentitan-earlgrey-cw310.repl)
- [platforms/cpus/opentitan-earlgrey.repl](platforms/cpus/opentitan-earlgrey.repl)
- [renode](renode)
- [scripts/single-node/opentitan-earlgrey.resc](scripts/single-node/opentitan-earlgrey.resc)
- [tests/nunit_tests_provider.py](tests/nunit_tests_provider.py)
- [tests/peripherals/AndesATCGPIO100.robot](tests/peripherals/AndesATCGPIO100.robot)
- [tests/peripherals/AndesATCPIT100.robot](tests/peripherals/AndesATCPIT100.robot)
- [tests/peripherals/AndesATCRTC100.robot](tests/peripherals/AndesATCRTC100.robot)
- [tests/peripherals/AndesNCEPLIC100.robot](tests/peripherals/AndesNCEPLIC100.robot)
- [tests/platforms/OpenTitan-EarlGrey.robot](tests/platforms/OpenTitan-EarlGrey.robot)
- [tests/platforms/egis_et171.robot](tests/platforms/egis_et171.robot)
- [tests/renode-keywords.robot](tests/renode-keywords.robot)
- [tests/retry_and_timeout_listener.py](tests/retry_and_timeout_listener.py)
- [tests/robot_tests_provider.py](tests/robot_tests_provider.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tests.yaml](tests/tests.yaml)
- [tests/tests_engine.py](tests/tests_engine.py)
- [tests/unit-tests/external-mmu.py](tests/unit-tests/external-mmu.py)
- [tests/unit-tests/external-mmu.robot](tests/unit-tests/external-mmu.robot)
- [tests/unit-tests/gdb/armv8.robot](tests/unit-tests/gdb/armv8.robot)
- [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot](tests/unit-tests/gdb/gdb_reverse_execution_resd.robot)
- [tools/building/fetch_libraries.sh](tools/building/fetch_libraries.sh)
- [tools/common.sh](tools/common.sh)
- [tools/packaging/macos/macos_run.command](tools/packaging/macos/macos_run.command)

</details>



Renode's testing framework provides a comprehensive system for automated testing of emulated hardware platforms and components. This framework enables automated validation of firmware running on emulated hardware without requiring physical devices for testing. For information on specific platform testing, see [Platform-Specific Testing](#3.3).

## Testing Framework Architecture

The Renode testing framework consists of several interconnected components that work together to provide a robust testing environment. The framework supports both Robot Framework-based tests for system/integration testing and NUnit tests for unit testing.

```mermaid
flowchart TD
    subgraph "Test Execution System"
        RunTests["run_tests.py"] --> TestEngine["tests_engine.py"]
        TestEngine --> RobotProvider["robot_tests_provider.py"]
        TestEngine --> NUnitProvider["nunit_tests_provider.py"]
        
        RobotProvider --> RobotSuite["RobotTestSuite"]
        NUnitProvider --> NUnitSuite["NUnitTestSuite"]
        
        TestEngine --> |"runs tests in parallel"| Workers["Worker Processes"]
        Workers --> |"execute"| TestGroups["Test Groups"]
    end
    
    subgraph "Renode Integration"
        RobotSuite --> |"manages"| RenodeServer["Renode Server Process"]
        RobotSuite --> |"uses"| RobotFramework["Robot Framework"]
        
        RobotFramework --> |"connects to"| RobotEngine["RobotFrameworkEngine"]
        RobotEngine --> KeywordMgr["KeywordManager"]
        KeywordMgr --> RenodeKW["RenodeKeywords"]
        KeywordMgr --> NetKW["NetworkInterfaceKeywords"]
        
        RenodeKW --> |"controls"| EmulationMgr["Emulation Manager"]
    end
    
    subgraph "Test Resources"
        TestFiles["Robot Test Files (.robot)"]
        UnitTests["NUnit Tests (.csproj)"]
        TestYAML["tests.yaml"]
    end
    
    TestYAML --> TestEngine
    TestFiles --> RobotProvider
    UnitTests --> NUnitProvider
```

Sources:
- [tests/run_tests.py]()
- [tests/tests_engine.py]()
- [tests/robot_tests_provider.py]()
- [tests/nunit_tests_provider.py]()

## Test Execution System

The test execution system discovers tests, executes them (potentially in parallel), and reports results. It's implemented primarily in Python with the following key components:

1. **run_tests.py**: The main entry point for running tests
2. **tests_engine.py**: Core engine that manages test discovery, execution, and reporting
3. **robot_tests_provider.py**: Handles Robot Framework tests
4. **nunit_tests_provider.py**: Handles NUnit tests

The test execution flow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant RunTests as "run_tests.py"
    participant TestEngine as "tests_engine.py"
    participant Provider as "Test Provider (Robot/NUnit)"
    participant TestSuite as "Test Suite"
    participant Renode as "Renode Server"
    
    User->>RunTests: Execute tests
    RunTests->>TestEngine: Initialize and register handlers
    TestEngine->>Provider: Discover tests
    Provider->>TestEngine: Return test suites
    TestEngine->>TestEngine: Group tests
    
    loop For each test group
        alt Parallel Execution
            TestEngine->>TestEngine: Create worker processes
        end
        TestEngine->>TestSuite: Prepare tests
        TestSuite->>Renode: Start Renode server
        TestSuite->>TestSuite: Run tests
        TestSuite->>TestEngine: Return results
    end
    
    TestEngine->>RunTests: Aggregate results
    RunTests->>User: Display test report
```

Sources:
- [tests/run_tests.py:37-42]()
- [tests/tests_engine.py:466-556]()
- [tests/robot_tests_provider.py:557-623]()

### Test Discovery and Organization

Tests are discovered and organized based on their type:

1. **Robot Framework tests**: `.robot` files containing test cases
2. **NUnit tests**: `.csproj` files containing C# unit tests

The test registry is defined in `tests.yaml`, which organizes tests into groups for execution control.

#### Test Registry Structure

The `tests.yaml` file serves as the master registry of all test suites in Renode. It has the following structure:

```yaml
# NUnit test projects (built before Robot tests)
- src/Infrastructure/src/Emulator/Extensions/MonitorTests/MonitorTests.csproj
- src/Infrastructure/src/Emulator/Main/Tests/UnitTests/UnitTests.csproj
- tests/unit-tests/RenodeTests/RenodeTests.csproj

# Test groups for sequential execution
heavy_tests:
  - tests/peripherals/MCAN.robot
  - tests/platforms/Zedboard.robot
  - tests/platforms/NRF52840.robot

# Test groups for parallel execution isolation (separate port numbers)
port_3334:
  - tests/unit-tests/gdb/gdb.robot

ports_3335_3336:
  - tests/platforms/verilated/axi.robot

# Regular tests
- tests/unit-tests/riscv-isa-tests.robot
- tests/platforms/STM32F103.robot
```

Test groups can be:
- **Sequential groups** (named groups like `heavy_tests`): Tests run sequentially within the group
- **Port-isolated groups** (names starting with `port_`): Tests requiring specific port numbers to avoid conflicts
- **Ungrouped tests**: Can be run in parallel with `-j` option

Sources:
- [tests/tests.yaml:1-249]()
- [tests/tests_engine.py:200-217]()
- [tests/tests_engine.py:272-304]()

### Parallel Test Execution

The framework supports parallel test execution using Python's `multiprocessing` module. Each test group can run in its own process, with results collected and merged at the end.

```python
if options.jobs == 1:
    tests_failed, logs = zip(*map(run_test_group, args))
else:
    multiprocessing.set_start_method("spawn")
    pool = multiprocessing.Pool(processes=options.jobs)
    tests_failed, logs = zip(*pool.map_async(run_test_group, args).get(999999))
    pool.close()
    print("Waiting for all processes to exit")
    pool.join()
```

Sources:
- [tests/tests_engine.py:466-522]()
- [tests/tests_engine.py:511-521]()

## Robot Framework Integration

Renode integrates with Robot Framework to enable high-level system and integration testing. This integration allows test authors to write readable test cases that interact with the emulated hardware.

### Robot Server Architecture

Robot Server Lifecycle and Communication:

```mermaid
flowchart TD
    subgraph "Robot Framework"
        RobotSuite["RobotTestSuite"] --> |"starts"| RenodeServer["Renode Server"]
        RobotTests["Robot Test Files"] --> Robot["Robot Framework"]
        Robot --> |"connects via XML-RPC"| XmlRpcServer["XmlRpcServer"]
    end
    
    subgraph "Renode"
        XmlRpcServer --> KeywordManager["KeywordManager"]
        KeywordManager --> |"creates"| KeywordProviders["IRobotFrameworkKeywordProvider instances"]
        KeywordProviders --> RenodeKeywords["RenodeKeywords"]
        KeywordProviders --> NetworkKeywords["NetworkInterfaceKeywords"]
        
        RenodeKeywords --> LogTester["LogTester"]
        RenodeKeywords --> Recorder["Recorder"]
    end
```

The Robot Framework integration consists of:

1. **RobotTestSuite**: Manages the lifecycle of Renode server process
2. **XmlRpcServer**: Handles XML-RPC requests from Robot Framework
3. **KeywordManager**: Registers and manages keywords
4. **Keyword Providers**: Classes that implement `IRobotFrameworkKeywordProvider` and provide Robot keywords

#### Renode Server Lifecycle

The `RobotTestSuite` class manages the Renode server process lifecycle:

**Sequential Execution (default)**:
- Single Renode server process is started once for all suites
- Port allocated from `robot_port` file in temporary directory
- Server kept alive between suites for performance
- Restarted automatically if it dies unexpectedly

**Parallel Execution (`-j` option)**:
- Each test group gets its own Renode server process
- Automatic port allocation to avoid conflicts
- Process cleanup after suite completion

**Port Allocation**:
The server writes its allocated port to a file in the system temporary directory:
```python
temp_dir = tempfile.gettempdir()
renode_port_file = os.path.join(temp_dir, f'renode-{self.renode_pid}', 'robot_port')
```

**Server Startup Command**:
```python
command = [remote_server_binary, '--robot-server-port', str(remote_server_port)]
if not options.show_log and not options.keep_renode_output:
    command.append('--hide-log')
if not options.enable_xwt:
    command.append('--disable-gui')
```

Sources:
- [tests/robot_tests_provider.py:274-346]()
- [tests/robot_tests_provider.py:349-508]()
- [tests/robot_tests_provider.py:541-584]()

### Keyword System

The keyword system allows Robot Framework tests to control Renode. Keywords are implemented as methods in C# classes decorated with the `RobotFrameworkKeyword` attribute.

```mermaid
classDiagram
    class IRobotFrameworkKeywordProvider {
        +Dispose()
    }
    
    class RenodeKeywords {
        +ResetEmulation()
        +StartEmulation()
        +ExecuteCommand(string command, string machine)
        +ExecutePython(string command, string machine)
        +ExecuteScript(string path)
        +CreateLogTester(float timeout, bool defaultPauseEmulation)
        +WaitForLogEntry(string pattern, float timeout, bool treatAsRegex)
        +Provides(string state, ProviderType type)
        +Requires(string state)
    }
    
    class NetworkInterfaceKeywords {
        +CreateNetworkInterfaceTester(string networkInterface, string machine)
        +WaitForOutgoingPacket(float timeout, int testerId)
        +SendFrame(string bytes, int testerId)
    }
    
    class LogTester {
        +WaitForEntry(string pattern, float timeout, bool treatAsRegex)
        +ClearHistory()
    }
    
    class Recorder {
        +RecordEvent(string name, object[] args, Replay replayMode)
        +SaveCurrentState(string name)
        +TryGetState(string name, out List~Event~ events)
        +ClearEvents()
    }
    
    IRobotFrameworkKeywordProvider <|-- RenodeKeywords
    IRobotFrameworkKeywordProvider <|-- NetworkInterfaceKeywords
    RenodeKeywords --> LogTester : uses
    RenodeKeywords --> Recorder : uses
```

Key keyword providers include:

1. **RenodeKeywords**: Core keywords for controlling Renode
   - `ResetEmulation`: Resets the emulation state
   - `StartEmulation`: Starts the emulation
   - `ExecuteCommand`: Executes a monitor command
   - `ExecutePython`: Executes Python code
   - `WaitForLogEntry`: Waits for a specific log entry

2. **NetworkInterfaceKeywords**: Keywords for network testing
   - `CreateNetworkInterfaceTester`: Creates a network interface tester
   - `WaitForOutgoingPacket`: Waits for a packet to be sent
   - `SendFrame`: Sends a network frame

Sources:
- [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs]()
- [src/Renode/RobotFrameworkEngine/NetworkInterfaceKeywords.cs]()
- [src/Renode/RobotFrameworkEngine/RobotFrameworkKeywordAttribute.cs]()

### Log Testing

The Log Tester is a key component for validating system behavior by monitoring log output. It allows tests to:

1. Wait for specific log messages
2. Verify that certain messages do not appear
3. Clear log history for clean test states

```csharp
public string WaitForEntry(string pattern, out IEnumerable<string> bufferedMessages, 
    float? timeout = null, bool keep = false, bool treatAsRegex = false,
    bool pauseEmulation = false, LogLevel level = null)
{
    var emulation = EmulationManager.Instance.CurrentEmulation;
    var regex = treatAsRegex ? new Regex(pattern) : null;
    var predicate = treatAsRegex ? 
        (Predicate<LogEntry>)(x => regex.IsMatch(x.FullMessage)) : 
        (x => x.FullMessage.Contains(pattern));
    // ...implementation details...
}
```

Sources:
- [src/Renode/RobotFrameworkEngine/LogTester.cs:90-144]()
- [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:307-333]()

### State Recording and Replay

The Recorder component enables state management in tests:

1. `Provides`: Saves the current emulation state under a named identifier
2. `Requires`: Loads a previously saved state by its identifier

This mechanism allows tests to quickly initialize to a known state without repeating setup steps, significantly improving test performance.

Sources:
- [src/Renode/RobotFrameworkEngine/Recorder.cs]()
- [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:164-205]()

## NUnit Integration

Renode supports NUnit-based unit testing through the `NUnitTestSuite` class. This integration allows for:

1. Building C# test projects
2. Running NUnit tests
3. Collecting and reporting test results

The NUnit test provider handles:
- Building test projects with the correct configuration
- Executing tests with appropriate filters
- Supporting test debugging

Sources:
- [tests/nunit_tests_provider.py]()

## Writing Tests

### Robot Framework Tests

Robot Framework tests are written in `.robot` files using the standard Robot Framework syntax. These tests use keywords provided by Renode to control the emulation.

The standard test structure uses the `renode-keywords.robot` resource file:

```robot
*** Settings ***
Suite Setup                 Setup
Suite Teardown              Teardown
Test Setup                  Test Setup
Test Teardown               Test Teardown
Resource                    ${RENODEKEYWORDS}

*** Test Cases ***
Should Boot And Print Message
    Execute Command         mach create
    Execute Command         machine LoadPlatformDescription @platforms/cpus/opentitan-earlgrey.repl
    Execute Command         sysbus LoadELF @${BINARY}
    Execute Command         cpu0 PC 0x00008084
    
    Create Terminal Tester  sysbus.uart0
    Start Emulation
    Wait For Line On Uart   Boot completed
```

#### Common Test Patterns

**State Management with Provides/Requires**:
Tests can save and restore emulation state for efficiency:

```robot
*** Test Cases ***
Should Print To Uart
    Setup Machine
    Start Emulation
    Wait For Line On Uart   The LEDs show the lower nibble
    Provides                initialization

Should Echo On Uart
    Requires                initialization
    Write Line To Uart      Testing testing 1-2-3
    Provides                working-uart

Should Test GPIO
    Requires                working-uart
    # Test continues from saved state
```

**Log Testing**:
Monitor internal Renode logs for specific events:

```robot
Create Log Tester           0
Execute Command             logLevel -1 peripheral
Execute Command             peripheral PerformAction
Wait For Log Entry          Expected log message
Should Not Be In Log        Unexpected message
```

**Terminal Testing**:
Interact with UART/serial terminals:

```robot
Create Terminal Tester      sysbus.uart0  defaultPauseEmulation=True
Wait For Line On Uart       Expected output  timeout=5
Write Line To Uart          Command input
Wait For Prompt On Uart     #
```

Sources:
- [tests/platforms/OpenTitan-EarlGrey.robot:104-142]()
- [tests/renode-keywords.robot:29-106]()

### NUnit Tests

NUnit tests are written in C# and typically focus on testing individual components of Renode.

```csharp
[TestFixture]
public class MemoryTests
{
    [Test]
    public void ShouldReadWriteByte()
    {
        using(var emulation = new Emulation())
        {
            var memory = new MappedMemory(sizeInBytes: 1024);
            memory.WriteByte(0x100, 0x42);
            var result = memory.ReadByte(0x100);
            Assert.AreEqual(0x42, result);
        }
    }
}
```

## Running Tests

Tests are run using the `run_tests.py` script, which serves as the entry point to the test engine:

```bash
./tests/run_tests.py [options] [test_files...]
```

### Command Line Options

The test runner is invoked through `run_tests.py`, which registers test handlers and calls `tests_engine.run()`:

```python
if __name__ == '__main__':
    check_robot_version()
    
    tests_engine.register_handler('nunit', 'csproj', nunit_tests_provider.NUnitTestSuite, 
                                  nunit_tests_provider.install_cli_arguments)
    tests_engine.register_handler('robot', 'robot', robot_tests_provider.RobotTestSuite, 
                                  robot_tests_provider.install_cli_arguments, 
                                  robot_tests_provider.verify_cli_arguments)
    tests_engine.run()
```

#### Core Options

| Option | Description |
|--------|-------------|
| `-f FIXTURE / --fixture` | Run only tests with names containing the specified fixture |
| `-n [N] / --repeat` | Repeat tests N times (no value = infinite) |
| `-N N / --retry` | Retry failed tests up to N times (includes original run) |
| `-j N / --jobs` | Run tests in N parallel jobs |
| `-t FILE / --tests` | Path to tests.yaml or custom test list file |
| `-T TYPE / --type` | Test type: `all`, `robot`, or `nunit` |
| `-r DIR / --results-dir` | Directory for test results (default: `tests/tests`) |

#### Filtering Options

| Option | Description |
|--------|-------------|
| `--include TAG` | Include only tests with specified tag |
| `--exclude TAG` | Exclude tests with specified tag (default: `skipped`) |
| `--stop-on-error` | Terminate immediately on first test failure |

#### Debugging Options

| Option | Description |
|--------|-------------|
| `--show-log` | Display Renode log messages in console |
| `--keep-renode-output` | Save stdout/stderr to separate log files per suite |
| `--debug-on-error` | Enable Renode UI when test fails |
| `--run-gdb` | Run tests under GDB control |
| `-p PORT / --port` | Remote debugging port (mono only) |
| `-s / --suspend` | Suspend and wait for debugger attachment |

#### Robot Framework Options

| Option | Description |
|--------|-------------|
| `--robot-framework-remote-server-port PORT` | Fixed port for Robot server (0 = auto-allocate) |
| `--verbose` | Print verbose Robot Framework output |
| `--variable VAR` | Pass variable to Robot Framework (repeatable) |
| `--css-file FILE` | Custom CSS for Robot reports |
| `--test-timeout TIME` | Default test timeout (e.g., "5s", "2 minutes") |
| `--listener PATH` | Additional Robot listener (repeatable) |

#### Performance Options

| Option | Description |
|--------|-------------|
| `--gather-execution-metrics` | Collect profiling data for each suite |
| `--perf-output-path DIR` | Generate perf.data files for analysis |

### Usage Examples

**Run all tests**:
```bash
./tests/run_tests.py
```

**Run specific test file**:
```bash
./tests/run_tests.py tests/platforms/STM32F103.robot
```

**Run tests in parallel**:
```bash
./tests/run_tests.py -j 4
```

**Run tests matching fixture**:
```bash
./tests/run_tests.py -f "Should Boot"
```

**Run with retries for flaky tests**:
```bash
./tests/run_tests.py -N 3
```

**Run only critical tests**:
```bash
./tests/run_tests.py --include critical --exclude slow
```

**Run with debugging enabled**:
```bash
./tests/run_tests.py --show-log --debug-on-error tests/platforms/STM32F103.robot
```

**Run tests repeatedly for stability testing**:
```bash
./tests/run_tests.py -n 100 tests/unit-tests/sysbus.robot
```

Sources:
- [tests/run_tests.py:37-46]()
- [tests/tests_engine.py:49-186]()
- [tests/robot_tests_provider.py:43-168]()

## Test Reporting and Analysis

The testing framework generates detailed reports upon test completion:

1. **Robot Framework Reports**:
   - `log.html`: Detailed log with test steps and results
   - `report.html`: Summary of test execution
   - `output.xml`: XML data for programmatic analysis

2. **NUnit Reports**:
   - XML reports containing test results

The system also provides rerun trace information for tests that were retried, helping to identify flaky tests:

```python
def print_rerun_trace(options):
    for handler in registered_handlers:
        handler_obj = handler["creator"]
        reruns = handler_obj.find_rerun_tests(options.results_directory)
        if not reruns:
            continue
        # ... print rerun information ...
```

Sources:
- [tests/tests_engine.py:396-446]()
- [tests/robot_tests_provider.py:648-709]()

## Handling Test Timeouts and Crashes

The testing framework includes sophisticated handling of test timeouts and crashes through the `retry_and_timeout_listener.py` module, which wraps the `RetryFailed` listener.

### Timeout Detection

Tests can specify timeouts using Robot Framework's timeout mechanism. The listener detects when a test times out:

```python
def end_test(self, test: running.TestCase, result: result.TestCase):
    timed_out = result.failed and result.timeout and result.timeout.timed_out()
    timeout_expected = self.tests_provider.timeout_expected_tag in test.tags
```

**Expected Timeouts**: Tests tagged with `timeout_expected` are treated specially:
- If timeout occurs within `test.timeout + 3s`, the test passes
- This allows testing timeout behavior itself

**Timeout Recovery**: When an unexpected timeout occurs:
1. The timeout handler restarts the Renode server
2. Subsequent tests in the suite are marked with `after_timeout_message_suffix`
3. The suite may be retried if `-N/--retry` option was used

### Crash Detection

The framework detects Renode crashes by examining test failure messages for specific patterns:

```python
retry_suite_regex = re.compile(r"|".join((
    r"\[Errno \d+\] Connection refused",
    r"Connection to remote server broken: \[WinError \d+\]",
    r"Connecting remote server at [^ ]+ failed",
    "Getting keyword names from library 'Remote' failed",
    after_timeout_message_suffix,
)))
```

**Suite Retry Logic**:
The `should_retry_suite` method examines test results to determine if retry is warranted:

```python
def should_retry_suite(self, options, iteration_index, suite_retry_index):
    tree = None
    assert self.suite_log_files is not None, "The suite has not yet been run."
    output_dir = self.get_output_dir(options, iteration_index, suite_retry_index)
    for log_file in self.suite_log_files:
        tree = ET.parse(os.path.join(output_dir, log_file))
        root = tree.getroot()
        
        # Always retry if Setup failed
        for kw in suite.iter('kw'):
            if kw.get('name') == 'Setup' and kw.get('library') == 'renode-keywords':
                if kw.find('status').get('status') != 'PASS':
                    return True
        
        # Check for crash patterns
        for test in suite.iter('test'):
            if self._has_renode_crashed(test):
                return True
```

**Exit Codes**:
- Exit code `1`: Test failure (normal)
- Exit code `2`: Renode crash detected
- Suite retries occur automatically for crashes when retry count is configured

### Retry Mechanics

The `retry_and_timeout_listener` provides:

1. **Test-level retries**: Individual tests can be retried using the `RetryFailed` listener
2. **Suite-level retries**: Entire suites retry when Renode crashes
3. **Retry suppression**: Tests with unexpected timeouts aren't retried (to avoid infinite loops)

```python
if timed_out:
    self.tests_provider.timeout_handler(test, result)
    self.after_timeout = True
    
    # Prevent retrying tests with unexpected timeout
    if self.retry_failed and not timeout_expected:
        self.retry_failed.max_retries = self.retry_failed.retries
```

Sources:
- [tests/retry_and_timeout_listener.py:1-79]()
- [tests/robot_tests_provider.py:280-298]()
- [tests/robot_tests_provider.py:767-797]()
- [tests/robot_tests_provider.py:586-595]()
- [tests/tests_engine.py:459-465]()

## Build Integration

The testing framework integrates with Renode's build system to ensure tests run against the correct build of Renode. The build script (`build.sh`) provides options for building test-specific configurations.

```bash
# From build.sh
if [ $CLEAN ]; then
    # ... cleaning logic ...
elif $PACKAGES && $NIGHTLY; then
    params="$params -n"
# ... other build options ...
fi
```

Sources:
- [build.sh]()
- [tools/common.sh]()

---

