<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Retry and Timeout Handling · fetched 2026-11-19 -->

# Retry and Timeout Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [renode](renode)
- [tests/nunit_tests_provider.py](tests/nunit_tests_provider.py)
- [tests/renode-keywords.robot](tests/renode-keywords.robot)
- [tests/retry_and_timeout_listener.py](tests/retry_and_timeout_listener.py)
- [tests/robot_tests_provider.py](tests/robot_tests_provider.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tests_engine.py](tests/tests_engine.py)
- [tools/building/fetch_libraries.sh](tools/building/fetch_libraries.sh)
- [tools/common.sh](tools/common.sh)
- [tools/packaging/macos/macos_run.command](tools/packaging/macos/macos_run.command)

</details>



This page documents the retry and timeout mechanisms in Renode's test execution system. It covers how test failures are automatically retried, how timeouts are detected and handled, and how the system recovers from Renode crashes during testing.

For information about the overall test orchestration system, see [Test Execution System](#3.2). For test configuration and registry details, see [Test Configuration and Registry](#3.2.1).

## Overview

The Renode test framework implements a multi-layered retry and timeout system to handle transient failures and ensure robust test execution:

- **Test Case Retry**: Individual test cases can be retried multiple times using the `--retry` / `-N` option
- **Suite Retry**: Entire test suites are automatically retried when Renode crashes or connection issues occur
- **Timeout Detection**: Tests that exceed their timeout limit trigger automatic recovery procedures
- **Process Cleanup**: Graceful and forceful termination with configurable timeout periods

The retry system differentiates between retriable failures (crashes, connection issues) and non-retriable failures (incorrect test results).

Sources: [tests/robot_tests_provider.py:1-900](), [tests/tests_engine.py:1-550](), [tests/retry_and_timeout_listener.py:1-79]()

## Retry Architecture

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        run_test_group["run_test_group()<br/>tests_engine.py"]
        iteration_loop["Iteration Loop<br/>(--repeat/-n)"]
        retry_loop["Suite Retry Loop<br/>(--retry/-N)"]
    end
    
    subgraph "Suite Execution Layer"
        RobotTestSuite_run["RobotTestSuite.run()"]
        should_retry_suite["should_retry_suite()"]
        _run_inner["_run_inner()"]
    end
    
    subgraph "Robot Framework Layer"
        robot_run["robot.run()"]
        retry_and_timeout_listener["retry_and_timeout_listener"]
        RetryFailed["RetryFailed<br/>(external library)"]
    end
    
    subgraph "Detection Logic"
        retry_suite_regex["retry_suite_regex<br/>Pattern Matching"]
        _has_renode_crashed["_has_renode_crashed()"]
        timeout_handler["timeout_handler()"]
    end
    
    run_test_group --> iteration_loop
    iteration_loop --> retry_loop
    retry_loop --> RobotTestSuite_run
    
    RobotTestSuite_run --> _run_inner
    _run_inner --> robot_run
    
    robot_run --> retry_and_timeout_listener
    retry_and_timeout_listener --> RetryFailed
    retry_and_timeout_listener --> timeout_handler
    
    RobotTestSuite_run --> should_retry_suite
    should_retry_suite --> _has_renode_crashed
    _has_renode_crashed --> retry_suite_regex
    
    should_retry_suite -->|"True: retry suite"| retry_loop
    should_retry_suite -->|"False: next suite"| run_test_group
```

**Diagram: Retry Architecture and Control Flow**

The system implements retry logic at three levels: test case retries (via `RetryFailed`), suite retries (via `should_retry_suite`), and iteration loops (via `run_test_group`).

Sources: [tests/tests_engine.py:317-377](), [tests/robot_tests_provider.py:594-661](), [tests/retry_and_timeout_listener.py:13-79]()

## Test Case Retry Logic

Individual test cases are retried using the `RetryFailed` library, wrapped by the `retry_and_timeout_listener` to handle special cases.

### Configuration

| Argument | Description | Default |
|----------|-------------|---------|
| `--retry` / `-N` | Maximum number of attempts per test case | 1 |
| `--repeat` / `-n` | Number of iterations to run all tests | 1 |

The `-N` value includes the initial attempt, so `-N 5` means up to 5 total attempts (1 initial + 4 retries).

Sources: [tests/tests_engine.py:73-77]()

### Retry Flow

```mermaid
flowchart TD
    start["Test Case Start"]
    execute["Execute Test"]
    check_result{"Test<br/>Passed?"}
    check_timeout{"Timed<br/>Out?"}
    check_expected{"timeout_expected<br/>tag present?"}
    check_retry_limit{"Attempts <<br/>--retry?"}
    mark_timeout["Mark after_timeout = True<br/>Call timeout_handler()"]
    disable_retry["Set RetryFailed.max_retries<br/>to current retry count"]
    retry["Increment retry_count<br/>Schedule Retry"]
    pass["Mark PASS"]
    fail["Mark FAIL"]
    
    start --> execute
    execute --> check_result
    check_result -->|"Yes"| pass
    check_result -->|"No"| check_timeout
    check_timeout -->|"Yes"| check_expected
    check_timeout -->|"No"| check_retry_limit
    
    check_expected -->|"Yes"| pass
    check_expected -->|"No"| mark_timeout
    mark_timeout --> disable_retry
    disable_retry --> fail
    
    check_retry_limit -->|"Yes"| retry
    check_retry_limit -->|"No"| fail
    retry --> execute
```

**Diagram: Test Case Retry Decision Flow**

Tests with unexpected timeouts are not retried at the test case level, but may still be retried at the suite level if a crash pattern is detected.

Sources: [tests/retry_and_timeout_listener.py:40-78]()

### Timeout-Expected Tests

Tests tagged with `timeout_expected` have special handling:

```python
# From retry_and_timeout_listener.py:42-50
timed_out = result.failed and result.timeout and result.timeout.timed_out()
timeout_expected = self.tests_provider.timeout_expected_tag in test.tags
if timeout_expected:
    # It passed if timeout occurred within the test timeout +3s.
    tolerance_seconds = 3
    over_timeout = result.elapsed_time.seconds - Time(test.timeout).seconds
    if timed_out and over_timeout < tolerance_seconds:
        result.status = result.PASS
```

These tests pass if they timeout within `test.timeout + 3s`, allowing verification of timeout behavior.

Sources: [tests/retry_and_timeout_listener.py:42-50](), [tests/robot_tests_provider.py:296]()

## Suite Retry Logic

Suite-level retries occur when Renode crashes or connection issues are detected. Unlike test case retries, suite retries re-execute all tests in the suite.

### Retry Detection Patterns

The system identifies retriable failures by searching for specific patterns in test results:

```python
# From robot_tests_provider.py:288-295
retry_suite_regex = re.compile(r"|".join((
    r"\[Errno \d+\] Connection refused",
    r"Connection to remote server broken: \[WinError \d+\]",
    r"Connecting remote server at [^ ]+ failed",
    "Getting keyword names from library 'Remote' failed",
    after_timeout_message_suffix,
)))
```

These patterns indicate infrastructure failures rather than test logic failures.

Sources: [tests/robot_tests_provider.py:288-295]()

### Suite Retry Decision Process

```mermaid
flowchart TD
    suite_complete["Suite Execution Complete"]
    parse_logs["Parse output XML files"]
    check_setup{"Setup keyword<br/>failed?"}
    check_tests["Iterate through test cases"]
    check_crash{"Crash pattern<br/>found?"}
    retry_suite["Retry Suite<br/>(increment suite_retry_index)"]
    no_retry["Continue to Next Suite"]
    
    suite_complete --> parse_logs
    parse_logs --> check_setup
    check_setup -->|"Yes"| retry_suite
    check_setup -->|"No"| check_tests
    check_tests --> check_crash
    check_crash -->|"Yes"| retry_suite
    check_crash -->|"No"| no_retry
    
    retry_suite -->|"retry_counter < retry_count"| suite_complete
```

**Diagram: Suite Retry Decision Logic**

The `should_retry_suite()` method examines XML output files to determine if a suite should be retried.

Sources: [tests/robot_tests_provider.py:749-779]()

### Implementation Details

The suite retry mechanism is implemented in two key methods:

**Detection Logic** [tests/robot_tests_provider.py:749-779]():
```python
def should_retry_suite(self, options, iteration_index, suite_retry_index):
    tree = None
    assert self.suite_log_files is not None
    output_dir = self.get_output_dir(options, iteration_index, suite_retry_index)
    for log_file in self.suite_log_files:
        try:
            tree = ET.parse(os.path.join(output_dir, log_file))
        except FileNotFoundError as e:
            raise e

        root = tree.getroot()
        for suite in root.iter('suite'):
            if not suite.get('source', False):
                continue
            
            # Always retry if our Setup failed
            for kw in suite.iter('kw'):
                if kw.get('name') == 'Setup' and kw.get('library') == 'renode-keywords':
                    if kw.find('status').get('status') != 'PASS':
                        print('Renode Setup failure detected!')
                        return True
            
            # Look for crash patterns
            for test in suite.iter('test'):
                if self._has_renode_crashed(test):
                    return True
    
    return False
```

**Crash Detection** [tests/robot_tests_provider.py:583-591]():
```python
@classmethod
def _has_renode_crashed(cls, test: ET.Element) -> bool:
    status: ET.Element = test.find('status')
    if status.text is not None and cls.retry_suite_regex.search(status.text):
        return True
    else:
        return any(cls.retry_suite_regex.search(msg.text) for msg in test.iter("msg"))
```

Sources: [tests/robot_tests_provider.py:583-591](), [tests/robot_tests_provider.py:749-779]()

### Retry Loop Execution

The retry loop is managed in `tests_engine.py`:

```python
# From tests_engine.py:338-363
for suite in group:
    retry_suites_counter = 0
    should_retry_suite = True
    suite_failed = False

    try:
        while should_retry_suite and retry_suites_counter < options.retry_count:
            retry_suites_counter += 1

            if retry_suites_counter > 1:
                print("Retrying suite, attempt {} of {}...".format(
                    retry_suites_counter, options.retry_count))

            ok, suite_log_files = suite.run(options,
                                            iteration_index=iteration_counter,
                                            suite_retry_index=retry_suites_counter - 1)
            log_files.update((type(suite), log_file) for log_file in suite_log_files)
            if ok:
                suite_failed = False
                should_retry_suite = False
            else:
                suite_failed = True
                should_retry_suite = suite.should_retry_suite(
                    options, iteration_counter, retry_suites_counter - 1)
                if options.retry_count > 1 and not should_retry_suite:
                    print("No Robot<->Renode connection issues detected - giving up.")
```

Sources: [tests/tests_engine.py:338-363]()

## Timeout Handling

The test framework implements configurable timeouts at multiple levels.

### Timeout Types

| Timeout Type | CLI Argument | Default | Description |
|--------------|--------------|---------|-------------|
| Test Case Timeout | `--test-timeout` | None | Maximum execution time per test case |
| Cleanup Timeout | `--cleanup-timeout` | 3s | Time to wait for graceful Renode shutdown |
| Kill Timeout | `--kill-timeout` | 15s | Time to wait after SIGKILL before giving up |

Sources: [tests/robot_tests_provider.py:120-133](), [tests/robot_tests_provider.py:156-164]()

### Test Case Timeout Configuration

The `--test-timeout` argument configures a global timeout applied to all test cases:

```python
# From robot_tests_provider.py:156-164
parser.add_argument("--test-timeout",
                    dest="timeout",
                    action="store",
                    default=None,
                    type=Timeout,
                    help=" ".join([
                        "Default test case timeout after which Renode keywords will be interrupted.",
                        "It's parsed by Robot Framework's DateTime library so all its time formats are supported.",
                    ]))
```

The `Timeout` class [tests/robot_tests_provider.py:31-37]() parses the value using Robot Framework's `DateTime` library, supporting formats like `"30s"`, `"2min"`, `"1h"`.

Sources: [tests/robot_tests_provider.py:31-37](), [tests/robot_tests_provider.py:156-164]()

### Timeout Detection and Recovery

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant Listener as "retry_and_timeout_listener"
    participant Handler as "timeout_handler"
    participant Renode as "Renode Process"
    participant Suite as "RobotTestSuite"
    
    Test->>Test: Execute (exceeds timeout)
    Test->>Listener: end_test(result.timeout.timed_out() == True)
    
    alt timeout_expected tag present
        Listener->>Listener: Check elapsed_time vs timeout+3s
        Listener->>Test: Mark PASS or update message
    else unexpected timeout
        Listener->>Listener: Set after_timeout = True
        Listener->>Handler: Call timeout_handler(test, result)
        Handler->>Renode: Check if process running
        
        alt Renode still alive
            Handler->>Suite: Add to tests_with_unexpected_timeouts
            Handler->>Renode: Close and restart process
        end
        
        Listener->>Listener: Disable RetryFailed retries
        Listener->>Test: Mark FAIL
    end
    
    loop Remaining tests in suite
        Test->>Listener: end_test()
        alt after_timeout == True and not timed_out
            Listener->>Test: Append after_timeout_message_suffix
        end
    end
```

**Diagram: Timeout Detection and Recovery Sequence**

When a test times out unexpectedly, the system marks subsequent test failures with a special suffix and prevents test-level retries.

Sources: [tests/retry_and_timeout_listener.py:40-78]()

### Timeout Handler Implementation

The timeout handler is created dynamically in `_run_inner()` and performs Renode restart:

```python
# From robot_tests_provider.py (conceptual, based on timeout handling logic)
# The timeout handler:
# 1. Adds the test to tests_with_unexpected_timeouts list
# 2. Closes the current Renode instance
# 3. Starts a new Renode instance for subsequent tests
# 4. Prevents test case retries by adjusting RetryFailed.max_retries
```

After a timeout, subsequent tests are still executed, but their failures are marked with `after_timeout_message_suffix` [tests/robot_tests_provider.py:278-281]() to indicate they may be caused by the timeout.

Sources: [tests/robot_tests_provider.py:278-281](), [tests/retry_and_timeout_listener.py:54-60]()

## Process Cleanup and Termination

The test framework must reliably terminate Renode processes after test execution, handling both graceful and forceful shutdown.

### Cleanup Procedure

```mermaid
stateDiagram-v2
    [*] --> CheckRunning: _close_remote_server()
    CheckRunning --> AlreadyExited: proc.poll() != None
    CheckRunning --> SendSIGINT: proc.poll() == None
    
    SendSIGINT --> WaitCleanup: os.kill(pid, SIGINT)
    WaitCleanup --> CleanupSuccess: process.wait(cleanup_timeout)
    WaitCleanup --> CleanupTimeout: TimeoutExpired
    
    CleanupTimeout --> SendSIGKILL: process.kill()
    SendSIGKILL --> WaitKill: process.wait(kill_timeout)
    WaitKill --> KillSuccess: Process terminated
    WaitKill --> KillFailed: TimeoutExpired
    
    AlreadyExited --> [*]: Log exit code
    CleanupSuccess --> [*]: Log "closed"
    KillSuccess --> [*]: Log "killed"
    KillFailed --> [*]: Raise RuntimeError
```

**Diagram: Renode Process Cleanup State Machine**

The cleanup process attempts graceful shutdown first, then escalates to SIGKILL if necessary.

Sources: [tests/robot_tests_provider.py:538-580]()

### Implementation

The `_close_remote_server()` method [tests/robot_tests_provider.py:538-580]() implements the termination logic:

```python
def _close_remote_server(self, proc, options):
    if not proc:
        return

    renode = f"Renode pid {proc.pid}"
    renode_killed = False

    # poll returns exit code if process exited
    if (exit_code := proc.poll()) is None:
        print(f"Closing {renode}")
        try:
            process = psutil.Process(proc.pid)
            os.kill(proc.pid, signal.SIGINT)
            process.wait(timeout=options.cleanup_timeout)
        except psutil.TimeoutExpired:
            print(f"{renode} didn't close in {options.cleanup_timeout}s, killing it")
            process.kill()

            try:
                process.wait(timeout=options.kill_timeout)
                renode_killed = True
            except psutil.TimeoutExpired:
                raise RuntimeError(f"{renode} didn't react to kill in {options.kill_timeout}s")

    if exit_code:
        print(f"{renode} exited before close request, exit code: {exit_code}")
    elif renode_killed:
        print(f"{renode} killed")
    else:
        print(f"{renode} closed")
```

Sources: [tests/robot_tests_provider.py:538-580]()

### Cleanup Timing

**When Cleanup Occurs:**

| Scenario | Timing | Method |
|----------|--------|--------|
| Parallel execution (`--jobs > 1`) | After each suite | [tests/robot_tests_provider.py:650-651]() |
| Sequential with `--keep-renode-output` | After each suite | [tests/robot_tests_provider.py:650-651]() |
| Sequential without `--keep-renode-output` | After all suites | [tests/robot_tests_provider.py:686-688]() |
| Unexpected death detection | Before next suite | [tests/robot_tests_provider.py:654-659]() |

In sequential mode without `--keep-renode-output`, a single Renode instance is shared across all suites to improve performance. If it dies unexpectedly, it's automatically respawned.

Sources: [tests/robot_tests_provider.py:331-338](), [tests/robot_tests_provider.py:609-660]()

## Configuration Options

### Command-Line Arguments

**Retry Configuration:**

```bash
# Run tests with up to 5 attempts per test case (1 + 4 retries)
./run_tests.py --retry 5 tests/platforms/STM32.robot

# Run tests 3 times (iterations), with up to 2 attempts per test
./run_tests.py --repeat 3 --retry 2 tests/platforms/STM32.robot
```

**Timeout Configuration:**

```bash
# Set global test timeout to 2 minutes
./run_tests.py --test-timeout 2min tests/platforms/STM32.robot

# Configure process cleanup timeouts
./run_tests.py --cleanup-timeout 5 --kill-timeout 20 tests/platforms/STM32.robot
```

Sources: [tests/tests_engine.py:65-77](), [tests/robot_tests_provider.py:120-133](), [tests/robot_tests_provider.py:156-164]()

### Environment Variables

The test system does not use environment variables for retry/timeout configuration. All settings are passed via command-line arguments.

### Output Directory Structure

Retry attempts create separate output directories:

```
results_directory/
├── iteration1/          # First iteration (if --repeat > 1)
│   ├── retry0/          # Initial attempt
│   │   ├── results-*.robot.xml
│   │   └── robot_output.xml
│   ├── retry1/          # First retry (if --retry > 1)
│   │   ├── results-*.robot.xml
│   │   └── robot_output.xml
├── iteration2/          # Second iteration (if --repeat > 1)
│   └── ...
```

The directory structure is managed by `get_output_dir()` [tests/robot_tests_provider.py:309-314]():

```python
def get_output_dir(self, options, iteration_index, suite_retry_index):
    return os.path.join(
        options.results_directory,
        f"iteration{iteration_index}" if options.iteration_count > 1 else "",
        f"retry{suite_retry_index}" if options.retry_count > 1 else "",
    )
```

Sources: [tests/robot_tests_provider.py:309-314]()

## Retry and Timeout Interaction

### Combined Behavior

The retry and timeout systems interact in several ways:

1. **Timeout disables test-case retry**: When a test times out unexpectedly, `retry_and_timeout_listener` sets `RetryFailed.max_retries` to the current retry count, preventing further test-case retries [tests/retry_and_timeout_listener.py:64-65]()

2. **Timeout enables suite retry**: If a timeout causes Renode to crash or become unresponsive, the failure pattern may match `retry_suite_regex`, triggering a suite retry [tests/robot_tests_provider.py:288-295]()

3. **After-timeout marking**: Tests that fail after another test timed out are marked with `after_timeout_message_suffix`, helping identify cascading failures [tests/retry_and_timeout_listener.py:54-55]()

### Retry Reporting

The system tracks and reports retry attempts using special patterns:

```python
# From robot_tests_provider.py:288
retry_test_regex = re.compile(r"\[RETRY\] (PASS|FAIL) on (\d+)\. retry\.")
```

This regex is used to detect when `RetryFailed` has added retry information to test messages, preserving this information in the final output.

Test rerun traces are collected and displayed at the end of execution [tests/tests_engine.py:396-446](), showing:
- Number of attempts per test
- Status of each attempt
- Which iteration and suite retry each attempt occurred in
- Whether crashes were detected

Sources: [tests/robot_tests_provider.py:288](), [tests/tests_engine.py:396-446](), [tests/retry_and_timeout_listener.py:70-78]()

## NUnit Test Handling

NUnit tests have a simpler execution model with no retry or suite-level timeout handling:

- **No suite retry mechanism**: `should_retry_suite()` always returns `False` [tests/nunit_tests_provider.py:196-199]()
- **No crash detection**: `tests_failed_due_to_renode_crash()` always returns `False` [tests/nunit_tests_provider.py:201-204]()
- **Test-case retry only**: Only test-case level retries via `--retry` option are supported
- **Process cleanup**: Handles dangling `dotnet test` and `nunit-agent.exe` processes [tests/nunit_tests_provider.py:100-107]()

The NUnit provider's simpler model reflects the fact that NUnit tests execute in-process and don't use the Robot Framework remote server architecture.

Sources: [tests/nunit_tests_provider.py:26-237]()

---

