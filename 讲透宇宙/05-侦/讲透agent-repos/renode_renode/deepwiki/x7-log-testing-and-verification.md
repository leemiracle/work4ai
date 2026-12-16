<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Log Testing and Verification · fetched 2026-11-19 -->

# Log Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpus/egis_et171.repl](platforms/cpus/egis_et171.repl)
- [platforms/cpus/opentitan-earlgrey-cw310.repl](platforms/cpus/opentitan-earlgrey-cw310.repl)
- [platforms/cpus/opentitan-earlgrey.repl](platforms/cpus/opentitan-earlgrey.repl)
- [scripts/single-node/opentitan-earlgrey.resc](scripts/single-node/opentitan-earlgrey.resc)
- [tests/peripherals/AndesATCGPIO100.robot](tests/peripherals/AndesATCGPIO100.robot)
- [tests/peripherals/AndesATCPIT100.robot](tests/peripherals/AndesATCPIT100.robot)
- [tests/peripherals/AndesATCRTC100.robot](tests/peripherals/AndesATCRTC100.robot)
- [tests/peripherals/AndesNCEPLIC100.robot](tests/peripherals/AndesNCEPLIC100.robot)
- [tests/platforms/OpenTitan-EarlGrey.robot](tests/platforms/OpenTitan-EarlGrey.robot)
- [tests/platforms/egis_et171.robot](tests/platforms/egis_et171.robot)
- [tests/tests.yaml](tests/tests.yaml)
- [tests/unit-tests/external-mmu.py](tests/unit-tests/external-mmu.py)
- [tests/unit-tests/external-mmu.robot](tests/unit-tests/external-mmu.robot)
- [tests/unit-tests/gdb/armv8.robot](tests/unit-tests/gdb/armv8.robot)
- [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot](tests/unit-tests/gdb/gdb_reverse_execution_resd.robot)

</details>



## Purpose and Scope

This page documents Renode's **Log Tester** system for validating internal emulation logs within Robot Framework tests. Log testing enables verification of peripheral behavior, error conditions, and internal state changes that are not observable through UART output or GPIO pins.

For testing UART/terminal output from emulated software, see [Terminal and UART Testing](#4.2.2). For testing peripheral state (LEDs, GPIO), see [Peripheral Testing](#4.2.4). This page focuses exclusively on capturing and verifying Renode's internal logging messages.

Sources: [tests/unit-tests/external-mmu.robot:1-311](), [tests/platforms/OpenTitan-EarlGrey.robot:203-211](), [tests/peripherals/AndesATCPIT100.robot:14-66]()

---

## Log Tester Architecture

### System Overview

```mermaid
graph TB
    subgraph "Test Execution"
        TestCase["Robot Test Case"]
        CreateLogTester["Create Log Tester<br/>Keyword"]
        WaitForLog["Wait For Log Entry<br/>Keyword"]
        ShouldNotBeInLog["Should Not Be In Log<br/>Keyword"]
    end
    
    subgraph "Renode Core"
        EmulationEngine["Emulation Engine"]
        Peripherals["Peripherals<br/>(UART, Timer, GPIO, etc)"]
        LoggingSystem["Logging System"]
        LogBuffer["Log Buffer"]
    end
    
    subgraph "Log Tester Component"
        LogListener["Log Listener"]
        MessageQueue["Message Queue"]
        Matcher["Pattern Matcher"]
    end
    
    TestCase --> CreateLogTester
    CreateLogTester --> LogListener
    LogListener --> LoggingSystem
    
    Peripherals --> LoggingSystem
    EmulationEngine --> LoggingSystem
    LoggingSystem --> LogBuffer
    LogBuffer --> LogListener
    
    LogListener --> MessageQueue
    MessageQueue --> Matcher
    
    TestCase --> WaitForLog
    WaitForLog --> Matcher
    TestCase --> ShouldNotBeInLog
    ShouldNotBeInLog --> Matcher
    
    style LogListener fill:#ffeeee
    style Matcher fill:#eeffee
    style LoggingSystem fill:#eeeeff
```

**Log Tester Workflow**: Tests create a log tester instance that subscribes to Renode's logging system. The log tester captures all log messages into a queue. Test keywords (`Wait For Log Entry`, `Should Not Be In Log`) query this queue to verify expected log messages appear or don't appear.

Sources: [tests/unit-tests/external-mmu.robot:101-104](), [tests/platforms/OpenTitan-EarlGrey.robot:205-211]()

---

## Creating a Log Tester

### Basic Usage

The `Create Log Tester` keyword initializes log capturing for the current test:

```robot
*** Test Cases ***
Should Verify Internal Behavior
    Create Platform
    Create Log Tester               0
    Execute Command                 cpu EnableExternalWindowMmu true
    
    Execute Command                 sysbus WriteWord 0x2000 0x1234
    Wait For Log Entry              MMU fault - the address 0x0 is not specified
```

### Timeout Parameter

The numeric parameter specifies the **default timeout in seconds** for log verification keywords:

| Timeout Value | Behavior | Use Case |
|--------------|----------|----------|
| `0` | Wait indefinitely | Fast operations where logs should appear immediately |
| `0.0001` | 0.1 milliseconds | Very short timeout for negative tests (verify log absence) |
| `1` or higher | Specified seconds | Slower operations or delayed log messages |

**Example with Short Timeout for Negative Testing:**

```robot
*** Test Cases ***
Fault Callback Works Only When Enabled
    Create Platform
    Create Log Tester               0.0001
    Execute Command                 logLevel 0 cpu
    
    Expect Value Read From Address  0x1100  0x0
    Should Not Be In Log            External MMU fault at 0x1100
```

Sources: [tests/unit-tests/external-mmu.robot:183-188](), [tests/platforms/OpenTitan-EarlGrey.robot:205]()

---

## Log Verification Keywords

### Wait For Log Entry

The `Wait For Log Entry` keyword blocks test execution until a matching log message appears:

```robot
Wait For Log Entry              <substring or regex pattern>
```

**Matching Behavior:**
- Performs substring match (case-sensitive by default)
- Can use Robot Framework's regex matching with appropriate syntax
- Waits up to the timeout specified in `Create Log Tester`
- Fails the test if timeout expires without finding the message

**Example - Verifying Peripheral Events:**

```robot
*** Test Cases ***
Channel Should Fire Interrupt
    Create Machine
    Execute Command                 logLevel -1
    Create Log Tester               1
    
    # Configure and start timer...
    Execute Command                 emulation RunFor "0.1001"
    
    Wait For Log Entry              pit0: Channel 0 timer 0 fired
    Wait For Log Entry              pit0: Setting IRQ to True
    Wait For Log Entry              plic: Setting GPIO number #22 to value True
    Wait For Log Entry              plic: Setting state to True for source #22
```

Sources: [tests/peripherals/AndesATCPIT100.robot:42-48]()

### Should Not Be In Log

The `Should Not Be In Log` keyword verifies that a specific message does **not** appear in the captured logs:

```robot
Should Not Be In Log            <substring>
```

**Use Cases:**
- Negative testing: verify errors don't occur
- Verify unhandled register accesses don't happen
- Confirm interrupts are properly masked

**Example - Verifying No Unhandled Accesses:**

```robot
*** Test Cases ***
Reading From Trigger Type Array Should Not Be Unhandled
    Execute Command                 plic ReadDoubleWord 0x1080
    Should Not Be In Log            plic: Unhandled read from offset 0x1080
```

**Example - Conditional Interrupt Verification:**

```robot
*** Test Cases ***
Interrupt Should Respect Enable Flag
    IF  ${interrupt_enabled}
        Wait For Log Entry              pit0: Setting IRQ to True
    ELSE
        Should Not Be In Log            pit0: Setting IRQ to True
        Should Not Be In Log            plic: Setting GPIO number #22
    END
```

Sources: [tests/peripherals/AndesNCEPLIC100.robot:10-12](), [tests/peripherals/AndesATCPIT100.robot:60-63]()

---

## Log Format and Peripheral Prefixes

### Standard Log Format

Renode log messages follow this structure:

```
<peripheral_name>: <message>
```

**Examples from Different Peripherals:**

```
pit0: Channel 0 timer 0 fired
pit0: Setting IRQ to True
plic: Setting GPIO number #22 to value True
mmu1: MMU fault occured
sysbus.sysrst_ctrl: Couldn't find the CPU requesting translation block restart.
cpu: External MMU fault at 0x1100
```

### Peripheral Naming

```mermaid
graph LR
    subgraph "REPL Definition"
        REPLName["pit0: Timers.AndesATCPIT100"]
    end
    
    subgraph "Monitor Commands"
        MonitorRef["sysbus.pit0"]
    end
    
    subgraph "Log Messages"
        LogPrefix["'pit0: Channel 0 fired'"]
    end
    
    REPLName -->|"defines name"| MonitorRef
    REPLName -->|"becomes log prefix"| LogPrefix
    
    style REPLName fill:#ffeeee
    style LogPrefix fill:#eeffee
```

**Key Points:**
- Peripheral name from `.repl` file becomes the log prefix
- Full sysbus path appears for some messages: `sysbus.peripheral_name`
- Architecture components use their type: `cpu`, `mmu1`, `plic`

Sources: [tests/peripherals/AndesATCPIT100.robot:44-48](), [platforms/cpus/egis_et171.repl:41-46]()

---

## Controlling Log Verbosity

### Log Levels

Use the `logLevel` command to control which messages are emitted:

```robot
Execute Command                 logLevel <level> [peripheral]
```

| Level | Description | Use Case |
|-------|-------------|----------|
| `-1` | Maximum verbosity (all debug messages) | Detailed peripheral operation tracking |
| `0` | Normal verbosity (info and warnings) | Standard test validation |
| `1` | Warnings only | Reduce noise from working peripherals |
| `2` | Errors only | Suppress expected warnings |
| `3` | Critical errors only | Minimum logging |

**Example - Enable Detailed Logging for Specific Peripheral:**

```robot
*** Test Cases ***
Should Track MMU Operations
    Create Platform
    Create Log Tester               0
    Execute Command                 logLevel -1 mmu1
    Execute Command                 logLevel 0 cpu
    
    # Detailed MMU logs appear, but CPU logs are normal verbosity
```

**Example - Suppress Expected Warnings:**

```robot
*** Test Cases ***
Should Test Error Condition
    Create Machine
    Execute Command                 logLevel 2 sysbus
    
    # Suppress INFO messages, only see errors
    Execute Command                 sysbus WriteWord 0xInvalidAddress 0x1234
    Wait For Log Entry              Failed to write
```

Sources: [tests/peripherals/AndesATCPIT100.robot:18](), [tests/unit-tests/external-mmu.robot:176-181]()

---

## Common Testing Patterns

### Pattern 1: Verify Peripheral Operation

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant Machine as "Machine"
    participant Peripheral as "Peripheral"
    participant LogTester as "Log Tester"
    
    Test->>Machine: Create Machine
    Test->>LogTester: Create Log Tester 1
    Test->>Machine: logLevel -1 peripheral
    Test->>Peripheral: Configure (WriteDoubleWord)
    Test->>Machine: emulation RunFor
    Peripheral->>LogTester: "peripheral: Event occurred"
    Test->>LogTester: Wait For Log Entry "Event occurred"
    LogTester-->>Test: Match found ✓
```

**Implementation:**

```robot
*** Test Cases ***
Timer Should Fire Correctly
    Create Machine
    Create Log Tester               1
    Execute Command                 logLevel -1
    
    # Configure timer to fire in 0.1 seconds
    Execute Command                 pit0 WriteDoubleWord 0x24 100000
    Execute Command                 pit0 WriteDoubleWord 0x20 1
    
    Execute Command                 emulation RunFor "0.1001"
    Wait For Log Entry              pit0: Channel 0 timer 0 fired
```

Sources: [tests/peripherals/AndesATCPIT100.robot:26-43]()

### Pattern 2: Verify Error Conditions

```robot
*** Test Cases ***
Invalid Operation Should Log Error
    Setup Machine
    Create Log Tester               0
    
    # Trigger error condition
    Execute Command                 sysbus.sysrst_ctrl WriteDoubleWord 0x54 0x8
    Execute Command                 sysbus.sysrst_ctrl WriteDoubleWord 0x30 0x40
    
    # Expect specific error messages
    Wait For Log Entry              Couldn't find the CPU requesting translation block restart.
    Wait For Log Entry              Software reset failed.
```

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:203-211]()

### Pattern 3: Verify Interrupt Propagation

```mermaid
graph LR
    subgraph "Verification Steps"
        Timer["Timer Fires"]
        PeriphLog["Wait: 'pit0: Setting IRQ'"]
        PLICLog["Wait: 'plic: Setting GPIO #22'"]
        StateLog["Wait: 'plic: Setting state True'"]
    end
    
    Timer --> PeriphLog
    PeriphLog --> PLICLog
    PLICLog --> StateLog
    
    style Timer fill:#ffeeee
    style StateLog fill:#eeffee
```

**Implementation:**

```robot
*** Test Cases ***
Interrupt Chain Should Work
    Create Machine
    Create Log Tester               1
    Execute Command                 logLevel -1
    
    # Trigger interrupt source
    Execute Command                 pit0 WriteDoubleWord 0x14 0x1
    Execute Command                 emulation RunFor "0.1"
    
    # Verify entire interrupt propagation chain
    Wait For Log Entry              pit0: Setting IRQ to True
    Wait For Log Entry              plic: Setting GPIO number #22 to value True
    Wait For Log Entry              plic: Setting state to True for source #22
```

Sources: [tests/peripherals/AndesATCPIT100.robot:44-48]()

### Pattern 4: Negative Testing with Short Timeout

```robot
*** Test Cases ***
Should Not Generate Unhandled Access Log
    Create Platform
    Create Log Tester               0.0001
    Execute Command                 logLevel 0
    
    # Perform valid access
    Execute Command                 plic ReadDoubleWord 0x1080
    
    # Verify no error logged (short timeout ensures fast failure if present)
    Should Not Be In Log            Unhandled read from offset
```

Sources: [tests/peripherals/AndesNCEPLIC100.robot:10-12](), [tests/unit-tests/external-mmu.robot:183-188]()

---

## Integration with Other Test Keywords

### Combining Log Tests with Execution Control

```robot
*** Test Cases ***
Execution Should Stop On Fault
    Create Platform
    Create Log Tester               1
    
    Write Range With Doublewords    0x0  0x1000  0x13
    Execute Command                 cpu SetRegister a0 0x1C
    
    Start Emulation
    Sleep                           0.1
    
    # Verify log message appeared
    Wait For Log Entry              mmu1: MMU fault occured
    
    # Verify execution state
    ${pc}=  Execute Command         cpu PC
    Should Be Equal As Integers     ${pc}  0x1C
```

Sources: [tests/unit-tests/external-mmu.robot:272-286]()

### Combining with Terminal Testing

```robot
*** Test Cases ***
Boot Should Complete Without Errors
    Create Machine
    Create Terminal Tester          sysbus.uart0
    Create Log Tester               5
    
    Start Emulation
    
    # Verify UART output
    Wait For Line On Uart           Login:
    
    # Verify no error logs appeared
    Should Not Be In Log            ERROR
    Should Not Be In Log            FATAL
```

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:24]()

---

## Multi-Peripheral Log Verification

### Testing Peripheral Interactions

```mermaid
sequenceDiagram
    participant Test
    participant MMU1 as "mmu1"
    participant MMU2 as "mmu2"
    participant LogTester
    
    Test->>LogTester: Create Log Tester 0
    Test->>Test: Configure both MMUs
    Test->>MMU1: Trigger fault in MMU1 window
    MMU1->>LogTester: "mmu1: MMU fault occured"
    Test->>LogTester: Wait For Log Entry "mmu1: MMU fault"
    Test->>LogTester: Should Not Be In Log "mmu2: MMU fault"
    LogTester-->>Test: ✓ Only MMU1 faulted
```

**Implementation:**

```robot
*** Test Cases ***
First MMU Throws On Fault In Its Window
    Create Platform
    Create Log Tester               0
    
    Execute Command                 logLevel 0 mmu1
    Execute Command                 logLevel 0 mmu2
    
    Define Window In Peripheral     mmu1  1  0x1000  0x2000  0x0  ${PRIV_NONE}
    Execute Command                 sysbus WriteWord 0x1000 0x0124
    
    Wait For Log Entry              mmu1: MMU fault occured
    Should Not Be In Log            mmu2: MMU fault occured
```

Sources: [tests/unit-tests/external-mmu.robot:244-256](), [tests/unit-tests/external-mmu.robot:258-270]()

---

## Best Practices

### 1. Set Appropriate Timeouts

```robot
# For immediate logs (peripheral operations)
Create Log Tester               0

# For delayed logs (asynchronous operations)
Create Log Tester               2

# For negative tests (verify absence)
Create Log Tester               0.0001
```

### 2. Enable Detailed Logging Selectively

```robot
# Enable detailed logging only for peripherals under test
Execute Command                 logLevel -1 pit0
Execute Command                 logLevel 1 cpu
Execute Command                 logLevel 1 sysbus
```

### 3. Use Specific Log Message Patterns

```robot
# Good: Specific pattern
Wait For Log Entry              pit0: Channel 0 timer 0 fired

# Avoid: Too generic (may match unrelated logs)
Wait For Log Entry              timer fired
```

### 4. Verify Both Positive and Negative Cases

```robot
IF  ${interrupt_enabled}
    Wait For Log Entry              Setting IRQ to True
ELSE
    Should Not Be In Log            Setting IRQ to True
    Should Not Be In Log            Interrupt fired
END
```

### 5. Clean Test Setup

```robot
*** Test Cases ***
Test Peripheral Behavior
    [Setup]  Create Machine With Log Tester
    
    # Test implementation...
    
    [Teardown]  Reset Emulation

*** Keywords ***
Create Machine With Log Tester
    Execute Command                 mach create
    Execute Command                 machine LoadPlatformDescription @platform.repl
    Create Log Tester               1
    Execute Command                 logLevel -1
```

Sources: [tests/peripherals/AndesATCPIT100.robot:10-67](), [tests/unit-tests/external-mmu.robot:14-22]()

---

## Troubleshooting

### Log Message Not Appearing

**Problem:** `Wait For Log Entry` times out even though the operation should generate a log.

**Solutions:**

1. **Verify log level:**
   ```robot
   Execute Command                 logLevel -1 peripheral_name
   ```

2. **Check exact message format:**
   ```robot
   # Run with log level -1 to see actual format
   Execute Command                 logLevel -1
   # Then copy exact message from output
   ```

3. **Increase timeout:**
   ```robot
   Create Log Tester               5  # Longer timeout
   ```

### False Positives in Should Not Be In Log

**Problem:** Test fails because log message appears unexpectedly.

**Solutions:**

1. **Verify operation is correct:**
   - Check register addresses
   - Verify configuration values
   - Ensure prerequisites are met

2. **Check if message is expected:**
   ```robot
   # Suppress expected warnings
   Execute Command                 logLevel 2 peripheral
   ```

3. **Use longer pattern match:**
   ```robot
   # Instead of:
   Should Not Be In Log            fault
   
   # Use:
   Should Not Be In Log            mmu1: MMU fault occured
   ```

### Multiple Matching Messages

**Problem:** `Wait For Log Entry` matches the wrong occurrence of a message.

**Solution:** Use more specific patterns with peripheral prefix and full message:

```robot
# Instead of:
Wait For Log Entry              IRQ to True

# Use full prefix and context:
Wait For Log Entry              pit0: Setting IRQ to True
```

Sources: [tests/unit-tests/external-mmu.robot:101-104](), [tests/peripherals/AndesATCPIT100.robot:18]()

---

## Summary

The Log Tester system provides comprehensive verification of Renode's internal behavior:

| Feature | Keyword | Primary Use |
|---------|---------|-------------|
| Initialize log capture | `Create Log Tester <timeout>` | Start capturing logs with timeout |
| Verify message appears | `Wait For Log Entry <pattern>` | Assert expected log exists |
| Verify message absent | `Should Not Be In Log <pattern>` | Assert unwanted log missing |
| Control verbosity | `logLevel <level> [peripheral]` | Filter log output |

**Typical Test Structure:**

1. Create machine and configure peripherals
2. Create log tester with appropriate timeout
3. Set log levels for components under test
4. Execute operations that should generate logs
5. Verify expected logs appear with `Wait For Log Entry`
6. Verify unexpected logs don't appear with `Should Not Be In Log`

Sources: [tests/unit-tests/external-mmu.robot:1-311](), [tests/platforms/OpenTitan-EarlGrey.robot:203-211](), [tests/peripherals/AndesATCPIT100.robot:1-76]()

---

