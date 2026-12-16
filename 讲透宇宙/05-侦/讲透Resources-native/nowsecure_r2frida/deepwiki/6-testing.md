<!-- source: DeepWiki mcp.deepwiki.com · repo nowsecure/r2frida · page 6 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/cmodule-hello.c](plugins/cmodule-hello.c)
- [plugins/echo-log.js](plugins/echo-log.js)
- [plugins/example.js](plugins/example.js)
- [plugins/gnuboy.js](plugins/gnuboy.js)
- [plugins/hook-urls.js](plugins/hook-urls.js)
- [plugins/libc.js](plugins/libc.js)
- [plugins/qemu.js](plugins/qemu.js)

</details>



This page documents the testing methodologies and approaches used for validating r2frida's functionality. It covers manual testing procedures, automated testing, and plugin testing strategies to ensure the tool works correctly across different platforms and use cases.

## Overview of Testing in r2frida

r2frida represents a complex bridge between radare2 and Frida, requiring comprehensive testing approaches to verify its functionality. Testing in r2frida encompasses several dimensions:

1. **Functionality testing** - Verifying that core features work as expected
2. **Platform testing** - Ensuring compatibility across different operating systems 
3. **Plugin testing** - Validating the plugin system and individual plugins
4. **Integration testing** - Testing r2frida's interaction with radare2 and Frida
5. **End-to-end testing** - Testing complete workflows from a user perspective

Sources: [plugins/gnuboy.js:1-20]()

## Manual Testing Procedures

### Basic Functionality Testing

Before advanced testing, it's essential to verify that r2frida can perform its basic operations:

1. Connect to a process using the frida:// URI scheme
2. Execute commands through the r2 interface
3. Read and write process memory
4. Set breakpoints and tracing
5. Load and execute plugins

Each of these operations should be tested individually to ensure proper functionality.

```mermaid
flowchart TD
    subgraph "Basic Testing Flow"
        A["Install r2frida"] --> B["Launch target process"]
        B --> C["Connect with 'r2 frida://...'"]
        C --> D["Verify basic commands"]
        D --> E["Test memory operations"]
        E --> F["Test debug features"]
        F --> G["Test plugin loading"]
    end
```

Sources: [plugins/gnuboy.js:10-19]()

### Plugin Testing

Plugins provide extended functionality to r2frida and require specific testing procedures. Each plugin should be tested by:

1. Loading the plugin with `:. plugin.js`
2. Verifying the plugin registers correctly
3. Testing each plugin command with various arguments
4. Verifying the plugin can be unloaded with `:.-plugin`

Example testing flow for the gnuboy plugin:

```mermaid
flowchart TD
    A["Install gnuboy: 'r2pm -ci gnuboy'"] --> B["Run gnuboy: 'r2pm -r gnuboy sml.gb'"]
    B --> C["Attach with r2frida: 'r2 frida://attach/gnuboy'"]
    C --> D["Load plugin: ':. gnuboy.js'"]
    D --> E["Test 'gb' commands"]
    E --> F1["Test CPU commands (gb cpu, gb step, etc.)"]
    E --> F2["Test I/O operations (gb io, gb noio)"]
    E --> F3["Test sound commands (gb mute)"]
    E --> F4["Test display commands (gb cls)"]
```

Sources: [plugins/gnuboy.js:13-26](), [plugins/gnuboy.js:70-91](), [plugins/echo-log.js:1-5](), [plugins/example.js:1-3]()

## Automated Testing

### Test Infrastructure

The automated testing infrastructure for r2frida should include:

1. **Unit tests** for individual components
2. **Integration tests** for interactions between components
3. **Cross-platform tests** to ensure functionality on all supported platforms
4. **Regression tests** to prevent issues from reappearing

```mermaid
flowchart TD
    subgraph "Automated Test Infrastructure"
        A["Unit Tests"] --> E["Test Runner"]
        B["Integration Tests"] --> E
        C["Platform Tests"] --> E
        D["Regression Tests"] --> E
        E --> F["Test Reports"]
        E --> G["Coverage Analysis"]
    end
```

### Test Cases

Automated tests should cover the following areas:

1. **Command System**: Verify all r2frida commands function correctly
2. **Memory Operations**: Test reading from and writing to process memory
3. **Plugin System**: Test plugin loading, execution, and unloading
4. **Platform-specific Features**: Test functionality unique to each supported platform
5. **Error Handling**: Verify appropriate error messages for invalid operations

## Testing Plugins

The plugin system is a critical component of r2frida that requires thorough testing. The repository contains several example plugins that demonstrate different testing patterns.

### Plugin Registration Testing

All plugins must correctly register and unregister with r2frida's plugin system:

```mermaid
flowchart TD
    A["Load plugin with ':. plugin.js'"] --> B["Check registration with ':'"]
    B --> C["Test plugin commands"]
    C --> D["Unregister with ':.-plugin'"]
    D --> E["Verify plugin is unloaded"]
```

Sources: [plugins/example.js:1-11](), [plugins/echo-log.js:6-17](), [plugins/gnuboy.js:183-230]()

### Plugin Types and Testing Approaches

Different types of plugins require specialized testing approaches:

| Plugin Type | Example | Testing Focus |
|-------------|---------|--------------|
| Memory Manipulation | gnuboy.js, qemu.js | Verify hooking of read/write operations |
| Command Extension | libc.js | Test command execution with various arguments |
| Tracing/Hooking | hook-urls.js | Verify correct interception and data capture |
| Utility | echo-log.js | Test basic functionality and integration |

Sources: [plugins/gnuboy.js:96-112](), [plugins/qemu.js:36-49](), [plugins/libc.js:13-41](), [plugins/hook-urls.js:1-79]()

## Platform-Specific Testing

r2frida supports multiple platforms including Linux, macOS, Windows, iOS, and Android, each requiring platform-specific testing.

### Cross-Platform Testing Matrix

```mermaid
graph TD
    subgraph "Platform Testing Matrix"
        R2F["r2frida Core"]
        
        R2F --> L["Linux Testing"]
        R2F --> M["macOS Testing"]
        R2F --> W["Windows Testing"]
        R2F --> I["iOS Testing"]
        R2F --> A["Android Testing"]
        
        L --> LN["Native processes"]
        L --> LD["Debugger features"]
        
        M --> MN["Native processes"]
        M --> MO["Objective-C support"]
        
        W --> WN["Native processes"]
        W --> WD["DLL handling"]
        
        I --> IO["Objective-C support"]
        I --> IS["Sandbox interaction"]
        
        A --> AJ["Java/Android support"]
        A --> AS["System services"]
    end
```

### Platform Detection Testing

Test that r2frida correctly identifies the platform and enables appropriate features. The platform detection logic should be verified on each supported operating system.

Sources: [plugins/gnuboy.js:40-46]() (Example of platform detection for symbol resolution)

## Testing Communication Flow

The communication between radare2, the IO plugin, and the Frida agent is critical and should be thoroughly tested.

```mermaid
sequenceDiagram
    participant "r2" as radare2
    participant "Plugin" as io_frida
    participant "Agent" as frida_agent
    participant "Target" as process
    
    r2->>Plugin: "Command request"
    Plugin->>Agent: "Translate command"
    Agent->>Process: "Execute in target"
    Process->>Agent: "Return result"
    Agent->>Plugin: "Format result"
    Plugin->>r2: "Display to user"
    
    Note over r2,Plugin: Test this flow with various commands
    Note over Plugin,Agent: Verify correct translation
    Note over Agent,Process: Ensure proper execution
    Note over Process,r2: Check result formatting
```

Testing should verify that each step in this communication flow works correctly and handles errors appropriately.

Sources: Based on the System Architecture and Component Relationships diagrams

## End-to-End Testing

End-to-end testing verifies complete user workflows, simulating real-world usage of r2frida.

### Sample End-to-End Test Scenarios

1. **Memory Analysis Workflow**:
   - Connect to a target process
   - Search for specific patterns in memory
   - Analyze memory regions
   - Modify memory values
   - Verify changes take effect

2. **Debugging Workflow**:
   - Set breakpoints on target functions
   - Execute until breakpoint is hit
   - Inspect memory and registers
   - Step through code
   - Resume execution

3. **Plugin Workflow**:
   - Load a plugin
   - Execute plugin-specific commands
   - Verify plugin behavior
   - Unload the plugin

```mermaid
graph TD
    subgraph "End-to-End Plugin Test"
        A["Launch target application"]
        B["Connect with r2frida"]
        C["Load plugin with ':. plugin.js'"]
        D["Execute plugin commands"]
        E["Verify expected behavior"]
        F["Unload plugin with ':.-plugin'"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [plugins/gnuboy.js:3-19](), [plugins/echo-log.js:1-5]()

## Integration with CI/CD

Automated tests should be integrated into the CI/CD pipeline to ensure that new code changes don't break existing functionality.

```mermaid
flowchart TD
    A["Code changes pushed"] --> B["CI pipeline triggered"]
    B --> C["Build r2frida"]
    C --> D["Run unit tests"]
    D --> E["Run integration tests"]
    E --> F["Run platform tests"]
    F --> G{All tests pass?}
    G -->|Yes| H["Deploy"]
    G -->|No| I["Report failures"]
```

The CI/CD pipeline should test r2frida on all supported platforms and provide clear feedback on test failures.

## Debugging Test Failures

When tests fail, it's important to have a systematic approach to debugging:

1. **Isolate the issue** by identifying the specific command, platform, or feature that's failing
2. **Check logs** for error messages or unexpected behavior
3. **Use tracing** to follow the execution path through r2frida
4. **Verify environment** to ensure the test environment is correctly set up
5. **Reproduce manually** to confirm the issue and understand its parameters

## Contributing New Tests

When adding new features to r2frida, corresponding tests should be added to verify the functionality. Test contributions should follow these guidelines:

1. Create specific, focused tests for the new feature
2. Include both positive tests (expected behavior) and negative tests (error handling)
3. Ensure tests run on all supported platforms
4. Document any special requirements or setup for the tests

## Test Documentation

All tests should be well-documented to ensure they can be understood and maintained by the development team. Documentation should include:

1. The purpose of the test
2. Prerequisites for running the test
3. Expected outcomes
4. Known limitations or edge cases

By following these testing practices, the r2frida project can maintain high quality and reliability across its diverse feature set and supported platforms.