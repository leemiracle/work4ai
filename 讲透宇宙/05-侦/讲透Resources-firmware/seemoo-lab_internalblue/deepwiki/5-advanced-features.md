<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/socket_hooks.py](internalblue/socket_hooks.py)
- [tests/all_traces_test.py](tests/all_traces_test.py)
- [tests/traces/__init__.py](tests/traces/__init__.py)
- [tests/traces/testwrapper.py](tests/traces/testwrapper.py)

</details>



This document covers the advanced functionality of InternalBlue beyond basic Bluetooth communication and firmware management. The features described here are primarily used for development, debugging, security research, and automated testing. For basic framework usage, see [Core Framework](#3). For security research examples that utilize these features, see [Security Research Examples](#6).

The advanced features include a comprehensive socket hook system for traffic interception and replay, an automated testing framework based on recorded traces, and various debugging utilities for development and research workflows.

## Socket Hook Architecture

InternalBlue provides a sophisticated socket hooking system that allows interception, modification, and replay of Bluetooth HCI traffic. This system is built around a hierarchy of hook classes that can monitor or replace socket operations.

### Hook Class Hierarchy

```mermaid
graph TB
    subgraph "Base Hook Classes"
        SocketRecvHook["SocketRecvHook<br/>Base receive hook"]
        SocketInjectHook["SocketInjectHook<br/>Base injection hook"] 
        SocketDuplexHook["SocketDuplexHook<br/>Bidirectional hook"]
    end
    
    subgraph "Concrete Implementations"
        TraceToFileHook["TraceToFileHook<br/>Logs traffic to file"]
        PrintTrace["PrintTrace<br/>Console output"]
        ReplaySocket["ReplaySocket<br/>Replay from trace"]
    end
    
    subgraph "Core Integration"
        hook_function["hook() function<br/>Wraps core methods"]
        InternalBlue_core["InternalBlue core<br/>_setupSockets()"]
    end
    
    SocketRecvHook --> SocketDuplexHook
    SocketInjectHook --> SocketDuplexHook
    SocketDuplexHook --> TraceToFileHook
    SocketDuplexHook --> PrintTrace  
    SocketDuplexHook --> ReplaySocket
    
    hook_function --> InternalBlue_core
    hook_function --> SocketDuplexHook
```

The hook system operates by replacing the normal socket objects (`s_snoop` and `s_inject`) in InternalBlue cores with hook objects that implement the same interface but add interception capabilities.

**Sources:** [internalblue/socket_hooks.py:13-117]()

### Hook Operation Modes

The socket hooks operate in two primary modes controlled by the `replace` flag:

| Mode | Behavior | Use Case |
|------|----------|----------|
| **Monitor** (`replace=False`) | Calls original socket methods and hooks the results | Traffic logging, debugging |
| **Replace** (`replace=True`) | Completely replaces socket behavior | Traffic replay, simulation |

In monitor mode, hooks call methods like `recv_hook()` and `send_hook()` after the actual socket operations. In replace mode, they call `recv_replace()` and `send_replace()` instead of the original socket methods.

**Sources:** [internalblue/socket_hooks.py:25-31](), [internalblue/socket_hooks.py:60-75]()

### Traffic Logging and Replay

The `TraceToFileHook` class provides comprehensive traffic logging capabilities:

```mermaid
graph LR
    subgraph "Traffic Flow"
        RX_Traffic["Received HCI packets"]
        TX_Traffic["Transmitted HCI packets"]
        Exceptions["Socket exceptions"]
    end
    
    subgraph "TraceToFileHook Processing"
        recv_hook["recv_hook()<br/>Logs RX packets"]
        send_hook["send_hook()<br/>Logs TX packets"] 
        exception_hook["send_exception()<br/>Logs errors"]
    end
    
    subgraph "Output"
        LogFile["Trace file<br/>/tmp/bt_hci.log"]
        Console["Console output"]
    end
    
    RX_Traffic --> recv_hook
    TX_Traffic --> send_hook
    Exceptions --> exception_hook
    
    recv_hook --> LogFile
    send_hook --> LogFile
    exception_hook --> LogFile
    
    recv_hook --> Console
    send_hook --> Console
    exception_hook --> Console
```

The trace format uses simple text encoding with prefixes:
- `RX <hex_data>` for received packets
- `TX <hex_data>` for transmitted packets  
- `EX '<exception>'` for socket exceptions

**Sources:** [internalblue/socket_hooks.py:127-169]()

### Integration with InternalBlue Core

The `hook()` function provides seamless integration by wrapping key methods in InternalBlue core classes:

```mermaid
graph TB
    subgraph "Original Core Methods"
        setupSockets["_setupSockets()<br/>Creates HCI sockets"]
        teardownSockets["_teardownSockets()<br/>Closes sockets"]
        device_list["device_list()<br/>Lists available devices"]
    end
    
    subgraph "Wrapped Methods"
        wrapped_setup["wrapped_socket_setup()<br/>Adds hook integration"]
        wrapped_teardown["wrapped_teardown_sockets()<br/>Handles hook cleanup"]
        wrapped_device_list["wrapped_device_list()<br/>Returns replay device"]
    end
    
    subgraph "Hook Objects"
        socket_hook["Socket hook instance<br/>Replaces s_snoop/s_inject"]
    end
    
    setupSockets --> wrapped_setup
    teardownSockets --> wrapped_teardown
    device_list --> wrapped_device_list
    
    wrapped_setup --> socket_hook
    wrapped_teardown --> socket_hook
```

The integration handles both normal operation and replay mode, where `self.replay` determines whether to use actual sockets or replay from traces.

**Sources:** [internalblue/socket_hooks.py:269-309]()

## Testing Framework

InternalBlue includes an automated testing framework that uses recorded HCI traces to validate functionality across different platforms and scenarios.

### Trace-Based Test Generation

The testing system automatically generates test cases from trace files stored in the `tests/traces/` directory structure:

```mermaid
graph TB
    subgraph "Trace Directory Structure"
        tracedir["tests/traces/"]
        hcicore_dir["hcicore/<br/>Linux HCI traces"]
        macoscore_dir["macoscore/<br/>macOS traces"] 
        adbcore_dir["adbcore/<br/>Android ADB traces"]
    end
    
    subgraph "Test Generation"
        generate_test_suite["generate_test_suite_from_traces()<br/>Scans trace directories"]
        generate_test_from_file["generate_test_from_file()<br/>Creates test function"]
        get_trace_path_cmd_tuple["get_trace_path_cmd_tuple()<br/>Extracts commands"]
    end
    
    subgraph "Test Execution"
        trace_test["trace_test()<br/>Runs CLI commands"]
        InternalBlueCLI["InternalBlueCLI<br/>Command execution"]
        ReplaySocket["ReplaySocket<br/>Replays HCI traffic"]
    end
    
    tracedir --> generate_test_suite
    hcicore_dir --> generate_test_from_file
    macoscore_dir --> generate_test_from_file
    adbcore_dir --> generate_test_from_file
    
    generate_test_from_file --> get_trace_path_cmd_tuple
    generate_test_suite --> trace_test
    trace_test --> InternalBlueCLI
    trace_test --> ReplaySocket
```

Each trace file can include a command line starting with `#` that specifies which CLI commands to execute during the test.

**Sources:** [tests/traces/__init__.py:10-38](), [tests/traces/testwrapper.py:38-47]()

### Test Execution Workflow

The test framework maps platform cores to replay devices and executes CLI commands against recorded traces:

| Core Type | Replay Device | Purpose |
|-----------|---------------|---------|
| `hcicore` | `hci_replay` | Linux BlueZ HCI testing |
| `macoscore` | `macos_replay` | macOS IOBluetooth testing |
| `adbcore` | `adb_replay` | Android ADB testing |

The `trace_test()` function orchestrates test execution by:

1. Parsing command line arguments and setting replay mode
2. Creating an `InternalBlueCLI` instance with the appropriate replay device
3. Executing the command sequence from the trace file
4. Automatically appending `quit` if not present

**Sources:** [tests/traces/testwrapper.py:32-57]()

### Replay Validation

The `ReplaySocket` class provides strict validation during trace replay:

```mermaid
graph LR
    subgraph "Replay Process"
        log_file["Trace log file<br/>Recorded traffic"]
        send_replace["send_replace()<br/>Validates TX packets"]
        recv_replace["recv_replace()<br/>Returns RX packets"]
    end
    
    subgraph "Validation"
        assert_tx["Assert TX matches<br/>expected data"]
        assert_complete["Assert replay<br/>complete"]
        exception_replay["Replay socket<br/>exceptions"]
    end
    
    log_file --> send_replace
    log_file --> recv_replace
    
    send_replace --> assert_tx
    recv_replace --> assert_complete
    send_replace --> exception_replay
```

The replay system ensures that:
- Transmitted packets exactly match the recorded sequence
- Received packets are returned in the correct order
- Socket exceptions are replayed at the appropriate times
- The entire trace is consumed during test execution

**Sources:** [internalblue/socket_hooks.py:191-264]()

## Debugging and Development Tools

The advanced features provide several debugging capabilities for development and research workflows.

### Traffic Monitoring

The `PrintTrace` hook provides real-time console output of HCI traffic for debugging:

```mermaid
graph LR
    subgraph "Traffic Events"
        send_event["Send operations"]
        recv_event["Receive operations"]
        exception_event["Socket exceptions"]
    end
    
    subgraph "PrintTrace Hook"
        send_hook["send_hook()<br/>Prints hex data"]
        recv_hook["recv_hook()<br/>Prints hex data"]
        exception_hook["send_exception()<br/>Prints error"]
    end
    
    subgraph "Console Output"
        sent_output["Sent: <hex>"]
        recv_output["Recv: <hex>"]
        exception_output["Exception: <error>"]
    end
    
    send_event --> send_hook --> sent_output
    recv_event --> recv_hook --> recv_output
    exception_event --> exception_hook --> exception_output
```

This provides immediate feedback during interactive sessions or script development.

**Sources:** [internalblue/socket_hooks.py:174-189]()

### Development Integration

The hook system integrates with InternalBlue's development workflow by:

- **Transparent Integration**: Hooks can be applied to any InternalBlue core without modifying the core implementation
- **Replay Testing**: Developers can record traces from real devices and replay them for testing
- **Exception Handling**: The hook system properly propagates exceptions and marks test failures via `core.test_failed`
- **Resource Management**: Hooks properly clean up resources including file handles and socket connections

The `hook()` function serves as the primary integration point, allowing developers to apply different hook types to core instances for various development and testing scenarios.

**Sources:** [internalblue/socket_hooks.py:269-309]()

---

