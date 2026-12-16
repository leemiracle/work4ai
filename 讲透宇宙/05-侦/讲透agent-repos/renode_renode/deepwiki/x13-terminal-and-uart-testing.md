<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Terminal and UART Testing · fetched 2026-11-19 -->

# Terminal and UART Testing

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



## Purpose and Scope

This page documents the Terminal and UART testing capabilities in Renode's Robot Framework integration. It covers creating terminal testers, validating UART output, sending UART input, and configuration options for serial communication testing. These capabilities enable verification of firmware behavior through serial console interaction.

For information about testing other peripherals like LEDs and GPIO, see [Peripheral Testing (LED, GPIO, Sensors)](#4.2.4). For testing internal emulation logs rather than UART output, see [Log Testing and Verification](#4.2.3).

## Overview of Terminal Testing

Terminal testing in Renode enables validation of firmware behavior by monitoring and interacting with UART peripherals. The Terminal Tester component captures serial output from emulated UARTs and provides keywords for asserting expected output patterns and sending input.

```mermaid
graph TB
    subgraph "Test Execution"
        RobotTest["Robot Test Case<br/>*.robot file"]
        RemoteLib["Robot Remote Library"]
    end
    
    subgraph "Renode Emulation"
        RenodeServer["Renode Remote Server<br/>Renode.exe"]
        Machine["Machine Instance"]
        UART["UART Peripheral<br/>e.g., sysbus.uart0"]
        TermTester["Terminal Tester"]
    end
    
    subgraph "Firmware"
        CPU["CPU"]
        FW["Firmware"]
    end
    
    RobotTest -->|"Create Terminal Tester"| RemoteLib
    RobotTest -->|"Wait For Line On Uart"| RemoteLib
    RobotTest -->|"Write Line To Uart"| RemoteLib
    
    RemoteLib -->|"TCP Connection<br/>Port 9999"| RenodeServer
    
    RenodeServer --> Machine
    Machine --> UART
    Machine --> CPU
    CPU --> FW
    
    FW -.->|"Serial Output"| UART
    UART --> TermTester
    
    TermTester -.->|"Captures Output"| RenodeServer
    RenodeServer -.->|"Sends Input"| UART
    
    style TermTester fill:#e1f5ff
    style UART fill:#ffe1e1
    style RobotTest fill:#e1ffe1
```

**Diagram 1: Terminal Testing Architecture**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:1-328](), [tests/renode-keywords.robot:1-234]()

## Creating Terminal Testers

A Terminal Tester must be created for each UART peripheral you want to monitor or interact with during test execution. The `Create Terminal Tester` keyword establishes a connection to a specific UART and begins capturing its output.

### Basic Terminal Tester Creation

```robot
*** Variables ***
${UART}                         sysbus.uart0

*** Keywords ***
Setup Machine
    Execute Command             include @scripts/single-node/opentitan-earlgrey.resc
    Set Default Uart Timeout    1
    Create Terminal Tester      ${UART}
```

**Example 1: Basic Terminal Tester Setup**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:65-76]()

### Terminal Tester with Configuration Options

Terminal Testers support several configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `peripheral` | string | (required) | Path to UART peripheral (e.g., `sysbus.uart0`) |
| `timeout` | number | 8 seconds | Maximum wait time for UART operations |
| `defaultPauseEmulation` | boolean | False | Whether to pause emulation when waiting for UART output |

```robot
Create Terminal Tester    sysbus.uart0  defaultPauseEmulation=True  timeout=25
```

**Example 2: Terminal Tester with Custom Configuration**

The `defaultPauseEmulation` parameter is particularly useful for tests that need precise timing control, as it prevents emulation from advancing while waiting for UART output.

Sources: [tests/peripherals/AndesATCGPIO100.robot:1-24](), [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:12-46]()

### Setting Default UART Timeout

The default timeout for all UART operations can be set globally using `Set Default Uart Timeout`:

```robot
*** Variables ***
${DEFAULT_UART_TIMEOUT}      8

*** Keywords ***
Setup Renode
    Set Default Uart Timeout  ${DEFAULT_UART_TIMEOUT}
```

**Example 3: Setting Global UART Timeout**

Sources: [tests/renode-keywords.robot:20-91]()

## UART Output Validation

The primary use case for Terminal Testing is validating that firmware produces expected serial output. The `Wait For Line On Uart` keyword blocks test execution until a matching line appears on the UART or the timeout expires.

```mermaid
sequenceDiagram
    participant Test as "Robot Test"
    participant Remote as "Remote Library"
    participant Renode as "Renode Server"
    participant Tester as "Terminal Tester"
    participant UART as "UART Peripheral"
    participant CPU as "CPU/Firmware"
    
    Test->>Remote: Wait For Line On Uart "PASS"
    Remote->>Renode: Wait for line matching pattern
    Renode->>Tester: Monitor UART output
    
    loop While pattern not matched
        CPU->>UART: Write serial data
        UART->>Tester: Capture output
        Tester->>Tester: Check against pattern
    end
    
    Tester-->>Renode: Pattern matched!
    Renode-->>Remote: Success
    Remote-->>Test: Keyword passes
    
    Note over Test,CPU: If timeout expires before match,<br/>test fails with timeout error
```

**Diagram 2: UART Output Validation Flow**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:83-91](), [tests/robot_tests_provider.py:1-1635]()

### Common Output Validation Patterns

#### Simple Text Matching

```robot
*** Test Cases ***
Should Print To Uart
    Setup Machine
    Start Emulation
    Wait For Line On Uart       The LEDs show the lower nibble
```

**Example 4: Simple Text Matching**

The `Wait For Line On Uart` keyword performs substring matching by default. The test passes if any line contains the specified text.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:105-110]()

#### Boot Message Validation

```robot
Wait For Line On Uart           *** Booting Zephyr OS build zephyr-v3.5.0
```

**Example 5: Boot Message Validation**

This pattern is commonly used to verify that firmware has successfully booted before proceeding with functional tests.

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:79-84]()

#### Test Result Validation

```robot
*** Test Cases ***
Should Pass UART Smoketest
    Run Test               ${UART_BIN}

*** Keywords ***
Execute Test
    Start Emulation
    Wait For Line On Uart       PASS
```

**Example 6: Test Result Validation**

Many firmware test applications output "PASS" or "FAIL" to indicate test results. The Terminal Tester can validate these outcomes.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:83-91](), [tests/platforms/OpenTitan-EarlGrey.robot:146-147]()

#### Multi-Step Output Validation

```robot
Wait For Line On Uart           SUITE PASS - 100.00% [after_flash_gpio_config_trigger]
Wait For Line On Uart           SUITE PASS - 100.00% [gpio_port]
Wait For Line On Uart           SUITE PASS - 100.00% [gpio_port_cb_mgmt]
Wait For Line On Uart           SUITE PASS - 100.00% [gpio_port_cb_vari]
```

**Example 7: Multi-Step Output Validation**

Tests can validate multiple sequential outputs to ensure firmware progresses through expected states.

Sources: [tests/peripherals/AndesATCGPIO100.robot:12-24]()

## UART Input

Terminal Testers also support sending input to UART peripherals, enabling interactive firmware testing and command-line interface validation.

```mermaid
graph LR
    subgraph "Input Keywords"
        WriteLine["Write Line To Uart<br/>'text\\n'"]
        WriteChar["Write Char On Uart<br/>'X'"]
        SendKey["Send Key To Uart<br/>0x0D"]
    end
    
    subgraph "Renode Processing"
        Remote["Remote Library"]
        TermTester["Terminal Tester"]
    end
    
    subgraph "Emulation"
        UART["UART Peripheral"]
        CPU["CPU"]
        FW["Firmware<br/>UART Driver"]
    end
    
    WriteLine --> Remote
    WriteChar --> Remote
    SendKey --> Remote
    
    Remote --> TermTester
    TermTester --> UART
    UART --> CPU
    CPU --> FW
    
    style WriteLine fill:#e1f5ff
    style WriteChar fill:#e1f5ff
    style SendKey fill:#e1f5ff
```

**Diagram 3: UART Input Path**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:113-142]()

### Input Keywords

#### Write Line To Uart

Sends a string followed by a newline character to the UART:

```robot
*** Test Cases ***
Should Echo On Uart
    Requires                    initialization
    Write Line To Uart          Testing testing 1-2-3
```

**Example 8: Write Line To Uart**

This keyword is useful for command-line interfaces that expect line-terminated input.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:113-117]()

#### Write Char On Uart

Sends a single character to the UART:

```robot
Write Char On Uart          B
# B is 0100 0010. Take the lower 4 bits.

Assert LED State            false  testerId=${led0}
Assert LED State            true  testerId=${led1}
Assert LED State            false  testerId=${led2}
Assert LED State            false  testerId=${led3}
```

**Example 9: Write Char On Uart**

This keyword is useful when testing character-by-character input processing or when specific ASCII codes need to be sent.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:135-142]()

#### Send Key To Uart

Sends a raw key code (as an integer) to the UART:

```robot
Send Key To Uart            0x0
```

**Example 10: Send Key To Uart**

This keyword allows sending control characters and non-printable ASCII codes.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:128-134]()

## Configuration and Timing

### Timeout Behavior

When `Wait For Line On Uart` times out, the test fails with a timeout error. The timeout can be configured at multiple levels:

1. **Global default**: Set via `Set Default Uart Timeout` in test setup
2. **Per Terminal Tester**: Specified when creating the tester
3. **Per test case**: Using Robot Framework's `[Timeout]` setting

```robot
*** Test Cases ***
Should Pass With Long Timeout
    [Timeout]    30s
    Create Terminal Tester      sysbus.uart0  timeout=25
    # Test implementation
```

**Example 11: Multi-Level Timeout Configuration**

Sources: [tests/renode-keywords.robot:20-91](), [tests/peripherals/AndesATCGPIO100.robot:14-16]()

### Emulation Pausing

The `defaultPauseEmulation` parameter affects how emulation proceeds during UART operations:

| Setting | Behavior | Use Case |
|---------|----------|----------|
| `False` (default) | Emulation continues running while waiting | General testing, faster execution |
| `True` | Emulation pauses while waiting | Precise timing, debugging, GDB integration |

```robot
Create Terminal Tester    ${UART}  defaultPauseEmulation=True  timeout=25
```

**Example 12: Pause Emulation Configuration**

Pausing emulation is particularly useful when:
- Running tests under GDB
- Validating precise timing relationships
- Debugging UART communication issues

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:23-25]()

## Common Testing Patterns

### Smoke Test Pattern

```robot
*** Keywords ***
Run Test
    [Arguments]                 ${bin}
    Prepare Test                ${bin}
    Execute Test

Prepare Test
    [Arguments]                 ${bin}
    Execute Command             $bin=${bin}
    Execute Command             $boot=${TEST_ROM}
    Setup Machine

Execute Test
    Start Emulation
    Wait For Line On Uart       PASS
```

**Example 13: Smoke Test Pattern**

This pattern validates basic firmware functionality by checking for a "PASS" message, commonly used in peripheral smoke tests.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:77-91](), [tests/platforms/OpenTitan-EarlGrey.robot:143-177]()

### Interactive Testing Pattern

```robot
*** Test Cases ***
Should Display Output on GPIO
    Requires                    working-uart
    
    ${led0}=                    Create LED Tester  sysbus.gpio.led0
    ${led1}=                    Create LED Tester  sysbus.gpio.led1
    
    Send Key To Uart            0x0
    Assert LED State            false  testerId=${led0}
    Assert LED State            false  testerId=${led1}
    
    Write Char On Uart          B
    Assert LED State            false  testerId=${led0}
    Assert LED State            true   testerId=${led1}
```

**Example 14: Interactive Testing Pattern**

This pattern combines UART input with peripheral state validation to test interactive firmware features.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:120-142]()

### State Machine Testing Pattern

```robot
# Start
Command Gdb                     continue

Command Gdb                     continue
Wait For Line On Uart           *** Booting Zephyr OS build

Check Enviroment                temperature=-9.-99  humidity=0.00
Check Enviroment                temperature=0.00  humidity=20.00
Check Enviroment                temperature=4.99  humidity=40.05
```

**Example 15: State Machine Testing Pattern**

This pattern validates firmware progression through multiple states by checking sequential UART outputs.

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:79-93]()

## Platform-Specific Considerations

### UART Peripheral Addressing

UART peripherals are addressed using their sysbus path. Common patterns include:

```
sysbus.uart0        # First UART
sysbus.uart1        # Second UART
sysbus.usart2       # USART peripherals (STM32)
```

Platform definition files (.repl) define these peripherals:

```
uart0: UART.OpenTitan_UART @ sysbus 0x40000000
    TxWatermarkIRQ -> rv_plic@1
    RxWatermarkIRQ -> rv_plic@2
```

**Example 16: UART Definition in Platform File**

Sources: [platforms/cpus/opentitan-earlgrey.repl:48-59](), [tests/platforms/OpenTitan-EarlGrey.robot:5-6]()

### Multiple UART Testing

Tests can create multiple Terminal Testers for platforms with multiple UARTs:

```robot
Create Terminal Tester      sysbus.uart0
Create Terminal Tester      sysbus.uart1
```

Each Terminal Tester operates independently and can be referenced in keywords using its peripheral path.

Sources: [platforms/cpus/opentitan-earlgrey.repl:48-92]()

### Character Encoding

The Terminal Tester handles UTF-8 encoded strings. Special characters can be specified using escape sequences:

```robot
Wait For Line On Uart           temp is ${temperature} \xc2\xb0C
```

The `\xc2\xb0` escape sequence represents the degree symbol (°) in UTF-8.

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:41-46]()

## Integration with Test Lifecycle

Terminal Testers integrate with Robot Framework's test lifecycle through the standard setup and teardown mechanisms:

```mermaid
sequenceDiagram
    participant RF as "Robot Framework"
    participant Setup as "Test Setup"
    participant Test as "Test Case"
    participant Teardown as "Test Teardown"
    participant Renode as "Renode"
    
    RF->>Setup: Execute Setup keyword
    Setup->>Renode: Create Machine
    Setup->>Renode: Create Terminal Tester
    Setup->>Setup: Set timeouts
    
    RF->>Test: Execute test case
    Test->>Renode: Wait For Line On Uart
    Test->>Renode: Write Line To Uart
    
    RF->>Teardown: Execute Teardown
    Teardown->>Renode: Reset Emulation
    Teardown->>Teardown: Clear logs
    
    Note over RF,Renode: Terminal Tester is automatically<br/>cleaned up during Reset Emulation
```

**Diagram 4: Terminal Tester Lifecycle**

Sources: [tests/renode-keywords.robot:90-199]()

### Setup Phase

During test setup, Terminal Testers are typically created after machine initialization:

```robot
*** Keywords ***
Setup Machine
    Execute Command             include @scripts/single-node/opentitan-earlgrey.resc
    Execute Command             machine LoadPlatformDescriptionFromString ${LEDS}
    Set Default Uart Timeout    1
    Create Terminal Tester      ${UART}
```

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:66-76]()

### Teardown Phase

Terminal Testers are automatically cleaned up when `Reset Emulation` is called in the teardown:

```robot
*** Keywords ***
Test Teardown
    # ... other teardown logic ...
    Reset Emulation
    Clear Cached Log
```

Sources: [tests/renode-keywords.robot:158-199]()

---

