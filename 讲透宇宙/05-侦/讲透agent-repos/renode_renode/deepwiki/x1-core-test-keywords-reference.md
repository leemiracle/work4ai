<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Core Test Keywords Reference · fetched 2026-11-19 -->

# RenodeKeywords Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpus/egis_et171.repl](platforms/cpus/egis_et171.repl)
- [platforms/cpus/opentitan-earlgrey-cw310.repl](platforms/cpus/opentitan-earlgrey-cw310.repl)
- [platforms/cpus/opentitan-earlgrey.repl](platforms/cpus/opentitan-earlgrey.repl)
- [platforms/cpus/zynqmp.repl](platforms/cpus/zynqmp.repl)
- [scripts/single-node/opentitan-earlgrey.resc](scripts/single-node/opentitan-earlgrey.resc)
- [scripts/single-node/rzg2l_linux.resc](scripts/single-node/rzg2l_linux.resc)
- [scripts/single-node/rzg2l_openamp.resc](scripts/single-node/rzg2l_openamp.resc)
- [scripts/single-node/rzg2l_uboot.resc](scripts/single-node/rzg2l_uboot.resc)
- [scripts/single-node/rzg2l_zephyr.resc](scripts/single-node/rzg2l_zephyr.resc)
- [scripts/single-node/zynqmp_docker.resc](scripts/single-node/zynqmp_docker.resc)
- [scripts/single-node/zynqmp_linux.resc](scripts/single-node/zynqmp_linux.resc)
- [scripts/single-node/zynqmp_openamp.resc](scripts/single-node/zynqmp_openamp.resc)
- [scripts/single-node/zynqmp_remoteproc.resc](scripts/single-node/zynqmp_remoteproc.resc)
- [scripts/single-node/zynqmp_zephyr.resc](scripts/single-node/zynqmp_zephyr.resc)
- [tests/peripherals/AndesATCGPIO100.robot](tests/peripherals/AndesATCGPIO100.robot)
- [tests/peripherals/AndesATCPIT100.robot](tests/peripherals/AndesATCPIT100.robot)
- [tests/peripherals/AndesATCRTC100.robot](tests/peripherals/AndesATCRTC100.robot)
- [tests/peripherals/AndesNCEPLIC100.robot](tests/peripherals/AndesNCEPLIC100.robot)
- [tests/platforms/OpenTitan-EarlGrey.robot](tests/platforms/OpenTitan-EarlGrey.robot)
- [tests/platforms/Renesas_RZ_G2L.robot](tests/platforms/Renesas_RZ_G2L.robot)
- [tests/platforms/UP_Squared.robot](tests/platforms/UP_Squared.robot)
- [tests/platforms/egis_et171.robot](tests/platforms/egis_et171.robot)
- [tests/platforms/zynqmp.robot](tests/platforms/zynqmp.robot)
- [tests/tests.yaml](tests/tests.yaml)
- [tests/unit-tests/external-mmu.py](tests/unit-tests/external-mmu.py)
- [tests/unit-tests/external-mmu.robot](tests/unit-tests/external-mmu.robot)
- [tests/unit-tests/gdb/armv8.robot](tests/unit-tests/gdb/armv8.robot)
- [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot](tests/unit-tests/gdb/gdb_reverse_execution_resd.robot)

</details>



## Purpose and Scope

This reference documents the Robot Framework keywords provided by the `RenodeKeywords` class, which serves as the primary API for controlling Renode emulation from Robot Framework test scripts. These keywords enable test automation by providing high-level commands for emulation control, command execution, log verification, and state management.

For information about the LogTester component used by many keywords, see [Log Testing with LogTester](#3.1.2). For details on the test execution system that orchestrates these keywords, see [Test Execution System](#3.2). For broader context on Robot Framework integration, see [Robot Framework Integration](#3.1).

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:1-486]()

## Overview

The `RenodeKeywords` class implements the `IRobotFrameworkKeywordProvider` interface and exposes methods decorated with the `[RobotFrameworkKeyword]` attribute as Robot Framework keywords. These keywords communicate with the Renode emulation engine through the Monitor system and provide functionality for test automation, including:

- Executing monitor commands and Python scripts
- Controlling emulation lifecycle (start, pause, reset)
- Waiting for and verifying log output
- Managing emulation state (save/restore)
- Controlling GUI and external connections
- File management and downloading

### RenodeKeywords Architecture

```mermaid
graph TB
    subgraph "Robot Framework Test Suite"
        RobotTest["Robot Test File<br/>.robot"]
    end
    
    subgraph "RobotFrameworkEngine"
        RenodeKeywords["RenodeKeywords<br/>IRobotFrameworkKeywordProvider"]
        CommandWrapper["CommandInteractionWrapper<br/>Command Output Capture"]
        LogTester["LogTester<br/>Log Verification Backend"]
    end
    
    subgraph "Renode Core"
        Monitor["Monitor<br/>Command Interpreter"]
        EmulationManager["EmulationManager<br/>Instance Management"]
        Logger["Logger<br/>Log Backends"]
        Recorder["Recorder<br/>Event Recording"]
        Machine["Machine<br/>Emulation State"]
    end
    
    subgraph "Temporary Resources"
        TempFiles["TemporaryFilesManager<br/>File Cleanup"]
        Savepoints["Savepoints Dictionary<br/>State Storage"]
    end
    
    RobotTest -->|calls keywords| RenodeKeywords
    RenodeKeywords -->|wraps| Monitor
    RenodeKeywords -->|captures output| CommandWrapper
    RenodeKeywords -->|registers backend| LogTester
    RenodeKeywords -->|controls| EmulationManager
    RenodeKeywords -->|records events| Recorder
    RenodeKeywords -->|manages| TempFiles
    RenodeKeywords -->|stores states| Savepoints
    
    Monitor -->|executes on| Machine
    LogTester -->|backend for| Logger
    CommandWrapper -->|wraps| Monitor
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:21-31](), [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:460-463]()

## Emulation Control Keywords

### ResetEmulation

Clears the entire emulation state, removing all machines, peripherals, and recorded events. Also removes the LogTester backend if it exists.

**Signature:** `ResetEmulation()`

**Implementation:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:40-50]()

```python
# Example usage in Robot Framework
ResetEmulation
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:40-50]()

### StartEmulation

Starts all machines in the current emulation. This keyword is marked with `replayMode: Replay.Always`, meaning it executes during both normal execution and state replay.

**Signature:** `StartEmulation()`

**Implementation:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:52-56]()

```python
# Example usage
Start Emulation
Wait For Log Entry              "System started"
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:52-56]()

### WaitForPause

Waits for the emulation to pause, with a specified timeout in seconds (virtual time). Throws a `KeywordException` if the emulation does not pause within the timeout.

**Signature:** `WaitForPause(float timeout)`

**Parameters:**
- `timeout`: Maximum time to wait in virtual seconds

**Implementation:** Uses the `MasterTimeSource.BlockHook` to detect when emulation pauses and ensures that virtual time has actually passed before considering it a valid pause.

**Example:**
```python
# Wait up to 5 seconds for emulation to pause
Wait For Pause                  5.0
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:213-244]()

### WaitForGdbConnection

Waits for a GDB client to connect to the specified port on a machine. Can optionally pause the emulation while waiting.

**Signature:** `WaitForGdbConnection(int port, string machine = null, bool pauseToWait = true, bool acceptRunningServer = true)`

**Parameters:**
- `port`: GDB server port number
- `machine`: Machine name (uses default if null)
- `pauseToWait`: Whether to pause emulation while waiting
- `acceptRunningServer`: Whether to accept an already-running server

**Example:**
```python
# Wait for GDB connection on port 3333
Wait For Gdb Connection         3333  machine=target  pauseToWait=true
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:246-288]()

## Command Execution Keywords

### ExecuteCommand

Executes a monitor command and returns its output. If the command fails, throws a `KeywordException` with the error message. This keyword has two overloads: one accepting a single string, another accepting an array of strings that are joined with spaces.

**Signature:** 
- `ExecuteCommand(string command, string machine = null)`
- `ExecuteCommand(string[] commandFragments, string machine = null)`

**Parameters:**
- `command` / `commandFragments`: Command to execute
- `machine`: Optional machine context to set before execution

**Implementation:** Uses `CommandInteractionWrapper` to capture command output and errors.

**Examples:**
```python
# Single command
Execute Command                 mach create

# Command with machine context
Execute Command                 sysbus ReadDoubleWord 0x1000  machine=target

# Multi-line command using array notation
Execute Command                 machine LoadPlatformDescription
...                            @platforms/boards/stm32f4_discovery-kit.repl
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:59-108](), [tests/unit-tests/log-tests.robot:3-7]()

### ExecutePython

Executes a Python command in the monitor's Python engine and returns the result object. Rethrows inner exceptions from `RecoverableException` with preserved stack traces.

**Signature:** `ExecutePython(string command, string machine = null)`

**Parameters:**
- `command`: Python code to execute
- `machine`: Optional machine context

**Example:**
```python
${result}=                      Execute Python  2 + 2
Should Be Equal As Integers     ${result}  4
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:79-94]()

### ExecuteScript

Executes a Renode script file (.resc) and returns the combined output.

**Signature:** `ExecuteScript(string path)`

**Parameters:**
- `path`: Path to the script file

**Example:**
```python
Execute Script                  ${CURDIR}/setup.resc
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:110-122]()

### Command Execution Flow

```mermaid
flowchart TD
    Keyword["RenodeKeywords.ExecuteCommand"]
    Wrapper["CommandInteractionWrapper"]
    Clear["Clear Output Buffer"]
    SetMachine["SetMonitorMachine<br/>Set Context"]
    Parse["Monitor.Parse<br/>Execute Command"]
    CheckError["Check for Errors"]
    Return["Return Output"]
    Throw["Throw KeywordException"]
    
    Keyword --> Wrapper
    Wrapper --> Clear
    Clear --> SetMachine
    SetMachine --> Parse
    Parse --> CheckError
    CheckError -->|success| Return
    CheckError -->|error| Throw
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:59-77](), [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:444-454]()

## State Management Keywords

### Provides

Saves the current emulation state under a given name, enabling later restoration via `Requires`. Supports two provider types: `Serialization` (saves to file) and `Reexecution` (records events only).

**Signature:** `Provides(string state, ProviderType type = ProviderType.Serialization)`

**Parameters:**
- `state`: Name identifier for the saved state
- `type`: Provider type (default: Serialization)

**Replay Mode:** `Replay.Never` - does not execute during state replay

**Example:**
```python
# Save state after initialization
Execute Script                  setup.resc
Provides                        initialized
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:170-181](), [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:467-471]()

### Requires

Restores a previously saved state by name. Resets emulation first, then either loads from serialized file or re-executes recorded events depending on the provider type used in `Provides`.

**Signature:** `Requires(string state)`

**Parameters:**
- `state`: Name of the state to restore

**Replay Mode:** `Replay.Never`

**Implementation Details:**
- If serialization was used, loads from file and only replays events with `Replay.Always` or `Replay.InSerializationMode`
- If reexecution was used, replays all recorded events
- Restores the selected machine context if it was saved

**Example:**
```python
Requires                        initialized
Wait For Log Entry              "System ready"
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:183-211]()

### State Management Architecture

```mermaid
graph LR
    subgraph "State Storage"
        Savepoints["savepoints Dictionary<br/>Dictionary&lt;string, Savepoint&gt;"]
        RecorderStates["Recorder.Instance<br/>Event History"]
        TempFile["Temporary File<br/>Serialized State"]
    end
    
    subgraph "Provides Keyword"
        SaveState["Save Current State"]
        Serialize["Serialize to File"]
        RecordEvents["Record Event List"]
    end
    
    subgraph "Requires Keyword"
        ResetEmu["ResetEmulation"]
        LoadState["Load State"]
        ReplayEvents["Replay Events"]
    end
    
    SaveState --> Serialize
    Serialize --> TempFile
    SaveState --> RecordEvents
    RecordEvents --> RecorderStates
    Serialize -.-> Savepoints
    
    ResetEmu --> LoadState
    LoadState --> TempFile
    LoadState --> RecorderStates
    LoadState --> ReplayEvents
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:170-211](), [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:473-484]()

## Log Testing Keywords

Log testing keywords interact with the `LogTester` backend to verify log output during emulation execution. These keywords are essential for testing expected behaviors and detecting errors.

### CreateLogTester

Creates and registers a `LogTester` backend with the logging system. This must be called before using any log testing keywords.

**Signature:** `CreateLogTester(float timeout, bool? defaultPauseEmulation = null)`

**Parameters:**
- `timeout`: Default timeout in virtual seconds for log entry waits
- `defaultPauseEmulation`: Default behavior for pausing emulation when log entries are found

**Replay Mode:** `Replay.Always`

**Example:**
```python
Create Log Tester               10.0  defaultPauseEmulation=true
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:329-335](), [src/Renode/RobotFrameworkEngine/LogTester.cs:22-34]()

### WaitForLogEntry

Waits for a log entry matching the specified pattern. Returns the matching log entry or throws an exception if not found within the timeout. If a failing string is matched, throws an `InvalidOperationException`.

**Signature:** `WaitForLogEntry(string pattern, float? timeout = null, bool keep = false, bool treatAsRegex = false, bool? pauseEmulation = null, LogLevel level = null)`

**Parameters:**
- `pattern`: Pattern to match (literal string or regex)
- `timeout`: Override default timeout (null uses CreateLogTester timeout)
- `keep`: Keep matched entries in buffer (default: false, removes them)
- `treatAsRegex`: Treat pattern as regular expression
- `pauseEmulation`: Override default pause behavior
- `level`: Filter by log level (e.g., `LogLevel.Warning`)

**Returns:** The matching log entry text

**Example:**
```python
# Wait for specific log message
Wait For Log Entry              "System initialized"

# Wait with regex and timeout
Wait For Log Entry              "Error: 0x[0-9A-F]+"  timeout=5.0  treatAsRegex=true

# Wait for warning level message
Wait For Log Entry              "Memory access failed"  level=Warning
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:337-359](), [tests/unit-tests/log-tests.robot:18-24](), [tests/unit-tests/log-tests.robot:32-42]()

### ShouldNotBeInLog

Verifies that a pattern does NOT appear in the log within the specified timeout. Throws a `KeywordException` if the pattern is found.

**Signature:** `ShouldNotBeInLog(string pattern, float? timeout = null, bool treatAsRegex = false, bool? pauseEmulation = null, LogLevel level = null)`

**Parameters:** Same as `WaitForLogEntry`

**Example:**
```python
# Verify no error messages appear
Should Not Be In Log            "ERROR"  timeout=5.0

# Verify no warning with specific pattern
Should Not Be In Log            "(tag: '${tag}')"  level=Warning
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:361-373](), [tests/unit-tests/log-tests.robot:76-84]()

### RegisterFailingLogString

Registers a pattern as a "failing string" that will cause test failure if it appears in the log. When detected during `WaitForLogEntry`, an `InvalidOperationException` is thrown.

**Signature:** `RegisterFailingLogString(string pattern, bool treatAsRegex = false)`

**Parameters:**
- `pattern`: Pattern that indicates test failure
- `treatAsRegex`: Treat as regular expression

**Example:**
```python
# Fail if assertion error appears
Register Failing Log String     "ASSERTION FAILED"

# Fail on error code pattern
Register Failing Log String     "Error: 0x[0-9A-F]+"  treatAsRegex=true
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:313-319](), [tests/unit-tests/log-tests.robot:168-177]()

### UnregisterFailingLogString

Removes a previously registered failing string pattern.

**Signature:** `UnregisterFailingLogString(string pattern, bool treatAsRegex = false)`

**Example:**
```python
Unregister Failing Log String   "Error: 0x[0-9A-F]+"  treatAsRegex=true
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:321-327](), [tests/unit-tests/log-tests.robot:179-188]()

### ClearLogTesterHistory

Clears all buffered log entries from the LogTester, starting fresh.

**Signature:** `ClearLogTesterHistory()`

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:375-380]()

### Log Testing Flow

```mermaid
sequenceDiagram
    participant Test as Robot Test
    participant Keywords as RenodeKeywords
    participant LogTester as LogTester
    participant Logger as Logger
    participant Emulation as Emulation
    
    Test->>Keywords: CreateLogTester(timeout)
    Keywords->>LogTester: new LogTester(timeout)
    Keywords->>Logger: AddBackend(logTester)
    
    Test->>Keywords: StartEmulation()
    Keywords->>Emulation: StartAll()
    
    loop During Emulation
        Emulation->>Logger: Log messages
        Logger->>LogTester: Log(entry)
        LogTester->>LogTester: Check predicates
        alt Pattern matches
            LogTester->>LogTester: Set predicate event
            opt pauseEmulation=true
                LogTester->>Emulation: PauseAll()
            end
        end
    end
    
    Test->>Keywords: WaitForLogEntry(pattern)
    Keywords->>LogTester: WaitForEntry(pattern)
    alt Entry found in buffer
        LogTester-->>Keywords: Return entry
    else Timeout event
        LogTester-->>Keywords: null
        Keywords-->>Test: KeywordException
    end
    Keywords-->>Test: Log entry text
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:329-373](), [src/Renode/RobotFrameworkEngine/LogTester.cs:91-145]()

## File Management Keywords

### AllocateTemporaryFile

Allocates a temporary file path that will be automatically cleaned up at the end of the test session.

**Signature:** `AllocateTemporaryFile()`

**Returns:** Path to a temporary file

**Replay Mode:** `Replay.Always`

**Example:**
```python
${temp_file}=                   Allocate Temporary File
Execute Command                 save ${temp_file}
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:290-294]()

### DownloadFile

Downloads a file from a URI using the emulation's `FileFetcher` and returns the local path.

**Signature:** `DownloadFile(string uri)`

**Parameters:**
- `uri`: URI to download from

**Returns:** Local file path

**Example:**
```python
${firmware}=                    Download File  https://example.com/firmware.elf
Execute Command                 sysbus LoadELF ${firmware}
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:296-311]()

### LogToFile

Adds a file backend to the logging system, writing all log messages to the specified file.

**Signature:** `LogToFile(string filePath, bool flushAfterEveryWrite = false)`

**Parameters:**
- `filePath`: Path to log file
- `flushAfterEveryWrite`: Whether to flush after each write

**Replay Mode:** `Replay.Never`

**Example:**
```python
Log To File                     ${OUTPUT_DIR}/renode.log
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:382-386]()

### Cached Logging Keywords

Three keywords manage a cached log for selective log saving:

- **EnableLoggingToCache**: Enables logging to a cache file in the temporary directory
- **SaveCachedLog**: Copies the cached log to a specified location
- **ClearCachedLog**: Removes and recreates the cached log

**Example:**
```python
Enable Logging To Cache
# Run tests...
Save Cached Log                 ${OUTPUT_DIR}/debug.log
Clear Cached Log
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:400-434]()

## GUI Control Keywords

### OpenGUI

Opens the Renode GUI window if running in a graphical environment.

**Signature:** `OpenGUI()`

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:388-392]()

### CloseGUI

Closes the Renode GUI window.

**Signature:** `CloseGUI()`

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:394-398]()

## Advanced Keywords

### HandleHotSpot

Performs a "hot spot" action for testing serialization and pause/resume behavior. This is primarily used internally for testing robustness.

**Signature:** `HandleHotSpot(HotSpotAction action)`

**Parameters:**
- `action`: One of `None`, `Pause`, or `Serialize`

**Actions:**
- `None`: Does nothing
- `Pause`: Pauses and immediately resumes emulation
- `Serialize`: Saves state to temporary file, reloads it, and resumes

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:131-168]()

### StopRemoteServer

Shuts down the Robot Framework remote server, terminating the test session.

**Signature:** `StopRemoteServer()`

**Replay Mode:** `Replay.Always`

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:124-129]()

## Keyword Attribute System

The `[RobotFrameworkKeyword]` attribute marks methods as exposed Robot Framework keywords. It supports a `replayMode` parameter that controls behavior during state replay:

**Replay Modes:**
- **Default (unspecified)**: Keyword is recorded and replayed normally
- **Replay.Always**: Keyword always executes, even during serialization replay
- **Replay.Never**: Keyword never executes during replay
- **Replay.InSerializationMode**: Only executes during serialization replay

```mermaid
graph TB
    subgraph "Keyword Execution"
        Invoke["Keyword Invoked"]
        CheckReplay{"Replay Mode?"}
        InReplay{"Currently<br/>Replaying?"}
        Execute["Execute Keyword"]
        Skip["Skip Execution"]
        Record["Record Event"]
    end
    
    Invoke --> CheckReplay
    CheckReplay -->|Always| Execute
    CheckReplay -->|Never| InReplay
    CheckReplay -->|Default/InSerialization| InReplay
    
    InReplay -->|No| Execute
    InReplay -->|Yes - Never| Skip
    InReplay -->|Yes - Default/Others| Execute
    
    Execute --> Record
```

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:52](), [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:124](), [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:170]()

## Complete Keyword Reference Table

| Keyword | Primary Purpose | Returns | Key Parameters |
|---------|----------------|---------|----------------|
| `ResetEmulation` | Clear emulation state | - | - |
| `StartEmulation` | Start all machines | - | - |
| `ExecuteCommand` | Execute monitor command | Command output | `command`, `machine` |
| `ExecuteCommand` (array) | Execute multi-line command | Command output | `commandFragments[]`, `machine` |
| `ExecutePython` | Execute Python code | Result object | `command`, `machine` |
| `ExecuteScript` | Execute .resc script | Script output | `path` |
| `StopRemoteServer` | Shutdown test server | - | - |
| `HandleHotSpot` | Test action (internal) | - | `action` |
| `Provides` | Save state | - | `state`, `type` |
| `Requires` | Restore state | - | `state` |
| `WaitForPause` | Wait for emulation pause | - | `timeout` |
| `WaitForGdbConnection` | Wait for GDB client | - | `port`, `machine`, `pauseToWait`, `acceptRunningServer` |
| `AllocateTemporaryFile` | Get temp file path | File path | - |
| `DownloadFile` | Download from URI | Local path | `uri` |
| `CreateLogTester` | Initialize log testing | - | `timeout`, `defaultPauseEmulation` |
| `WaitForLogEntry` | Wait for log message | Log entry text | `pattern`, `timeout`, `keep`, `treatAsRegex`, `pauseEmulation`, `level` |
| `ShouldNotBeInLog` | Verify pattern absent | - | `pattern`, `timeout`, `treatAsRegex`, `pauseEmulation`, `level` |
| `RegisterFailingLogString` | Register failure pattern | - | `pattern`, `treatAsRegex` |
| `UnregisterFailingLogString` | Remove failure pattern | - | `pattern`, `treatAsRegex` |
| `ClearLogTesterHistory` | Clear log buffer | - | - |
| `LogToFile` | Enable file logging | - | `filePath`, `flushAfterEveryWrite` |
| `OpenGUI` | Open GUI window | - | - |
| `CloseGUI` | Close GUI window | - | - |
| `EnableLoggingToCache` | Enable log caching | - | - |
| `SaveCachedLog` | Save cached log | - | `filePath` |
| `ClearCachedLog` | Clear cached log | - | - |

**Sources:** [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:40-434]()

## Usage Example: Complete Test Case

The following example demonstrates typical keyword usage in a Robot Framework test:

```python
*** Test Cases ***
Should Log Unhandled Software Read
    # Initialize log testing with 1000 second timeout
    Create Log Tester               1000
    
    # Create a minimal machine
    Execute Command                 using sysbus
    Execute Command                 mach create
    Execute Command                 machine LoadPlatformDescriptionFromString "cpu: CPU.RiscV32 @ sysbus { cpuType: \"rv32imac\"; timeProvider: empty }"
    Execute Command                 machine LoadPlatformDescriptionFromString "mem: Memory.MappedMemory @ sysbus 0x1000 { size: 0x10000000 }"
    Execute Command                 cpu PC 0x1000
    
    # Write instruction that reads from address 0x0
    Execute Command                 sysbus WriteDoubleWord 0x1000 0x00002003
    
    # Start emulation and wait for expected log
    Start Emulation
    Wait For Log Entry              [cpu: 0x1000] ReadDoubleWord from non existing peripheral at 0x0
```

This pattern shows the typical flow: create log tester, set up machine, execute commands, start emulation, and verify behavior through log output.

**Sources:** [tests/unit-tests/log-tests.robot:32-42]()

---

