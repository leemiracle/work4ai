<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Peripheral Testing (LED, GPIO, Sensors) · fetched 2026-11-19 -->

# Peripheral Testing (LED, GPIO, Sensors)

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

This document explains how to test peripheral devices including LEDs, GPIO ports, and sensors in Renode using Robot Framework. It covers the LED Tester utility, GPIO state manipulation and verification, and sensor data injection techniques. For terminal and UART output testing, see [Terminal and UART Testing](#4.2.2). For general Robot Framework keyword reference, see [Core Test Keywords Reference](#4.2.1).

## LED Tester System

The LED Tester provides a mechanism to observe and assert the state of LED peripherals during test execution. LEDs in Renode are typically modeled as `Miscellaneous.LED` peripherals connected to GPIO pins.

### LED Tester Architecture

```mermaid
graph TB
    TestCode["Robot Test Code<br/>OpenTitan-EarlGrey.robot:123-141"]
    CreateKeyword["Create LED Tester Keyword<br/>renode-keywords.robot"]
    LEDTester["LEDTester Class<br/>C# Test Infrastructure"]
    LEDPeripheral["Miscellaneous.LED<br/>opentitan-earlgrey.repl:50-53"]
    GPIOPort["GPIOPort.OpenTitan_GPIO<br/>opentitan-earlgrey.repl:120-122"]
    CPUOutput["CPU GPIO Output<br/>Software Sets Pin"]
    
    TestCode -->|"Create LED Tester sysbus.gpio.led0"| CreateKeyword
    CreateKeyword --> LEDTester
    LEDTester -->|"Observes State"| LEDPeripheral
    CPUOutput --> GPIOPort
    GPIOPort -->|"Pin 0 Connected"| LEDPeripheral
    TestCode -->|"Assert LED State"| LEDTester
    
    style LEDTester fill:#f9f9f9
    style LEDPeripheral fill:#f9f9f9
```

**LED Testing Data Flow**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:120-141](), [platforms/cpus/opentitan-earlgrey.repl:42-54]()

### Defining LEDs in Platform Descriptions

LEDs must be defined in REPL files and connected to GPIO pins. The typical pattern uses inline REPL strings to define LED peripherals:

```robot
${LEDS}=    SEPARATOR=
...  """                                     ${\n}
...  gpio:                                   ${\n}
...  ${SPACE*4}0 -> led0@0                   ${\n}
...  ${SPACE*4}1 -> led1@0                   ${\n}
...                                          ${\n}
...  led0: Miscellaneous.LED @ gpio 0        ${\n}
...  led1: Miscellaneous.LED @ gpio 1        ${\n}
...  """
```

This REPL fragment:
- Connects GPIO pin 0 to `led0`
- Connects GPIO pin 1 to `led1`
- Creates LED peripherals attached to the GPIO controller

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:42-54]()

### Creating and Using LED Testers

**Basic LED Tester Creation**

```robot
${led0}=    Create LED Tester  sysbus.gpio.led0  defaultTimeout=0.2
${led1}=    Create LED Tester  sysbus.gpio.led1  defaultTimeout=0.2
```

The `Create LED Tester` keyword:
- Takes a peripheral path (e.g., `sysbus.gpio.led0`)
- Optionally accepts a `defaultTimeout` parameter
- Returns a tester identifier used in assertions

**Asserting LED State**

```robot
Assert LED State    false  testerId=${led0}
Assert LED State    true   testerId=${led1}
```

The `Assert LED State` keyword verifies the current LED state (on/off). The test waits up to the configured timeout for the LED to reach the expected state.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:123-141]()

### Complete LED Testing Example

```mermaid
sequenceDiagram
    participant Test as "Robot Test"
    participant Renode as "Renode Monitor"
    participant GPIO as "OpenTitan_GPIO"
    participant LED as "Miscellaneous.LED"
    participant Tester as "LEDTester"
    
    Test->>Renode: Execute Command machine LoadPlatformDescriptionFromString
    Renode->>GPIO: Create GPIO Port
    Renode->>LED: Create LED @ gpio 0
    GPIO->>LED: Connect Pin 0
    
    Test->>Tester: Create LED Tester sysbus.gpio.led0
    Tester->>LED: Attach Observer
    
    Test->>Renode: Write Char On Uart 'B'
    Note over Renode: CPU Processes Character
    Renode->>GPIO: SetPinState(1, true)
    GPIO->>LED: Update State
    
    Test->>Tester: Assert LED State true
    Tester->>LED: Check State
    LED-->>Tester: State = true
    Tester-->>Test: Assertion Passes
```

**LED Test Pattern from OpenTitan**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:120-141]()

The test demonstrates:
1. Creating multiple LED testers for different GPIO pins
2. Sending UART input that causes CPU to update GPIO outputs
3. Verifying LED states reflect the lower nibble of ASCII character (0x42 = 'B' = 0b0010)

```robot
Should Display Output on GPIO
    ${led0}=    Create LED Tester  sysbus.gpio.led0  defaultTimeout=0.2
    ${led1}=    Create LED Tester  sysbus.gpio.led1  defaultTimeout=0.2
    ${led2}=    Create LED Tester  sysbus.gpio.led2  defaultTimeout=0.2
    ${led3}=    Create LED Tester  sysbus.gpio.led3  defaultTimeout=0.2
    
    Write Char On Uart              B
    # B is 0100 0010. Take the lower 4 bits (0010).
    
    Assert LED State                false  testerId=${led0}
    Assert LED State                true   testerId=${led1}
    Assert LED State                false  testerId=${led2}
    Assert LED State                false  testerId=${led3}
```

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:120-141]()

## GPIO Testing

GPIO peripherals can be tested through both high-level API tests (running Zephyr or other OS test suites) and low-level register manipulation.

### GPIO Peripheral Architecture

```mermaid
graph LR
    subgraph "Platform Definition"
        GPIORepl["gpio0: GPIOPort.AndesATCGPIO100<br/>egis_et171.repl:45-46"]
        PLICConnection["IRQ -> plic@21"]
    end
    
    subgraph "Test Execution"
        ZephyrTest["Zephyr GPIO Basic API<br/>AndesATCGPIO100.robot:13-24"]
        DirectManip["Direct Register Writes<br/>Monitor Commands"]
    end
    
    subgraph "GPIO Peripheral"
        Registers["Control/Data Registers"]
        Interrupts["Interrupt Logic"]
        Pins["Physical Pin State"]
    end
    
    GPIORepl --> Registers
    PLICConnection --> Interrupts
    ZephyrTest --> Registers
    DirectManip --> Registers
    Registers <--> Pins
    Interrupts --> PLICConnection
```

**GPIO Testing Approaches**

Sources: [tests/peripherals/AndesATCGPIO100.robot:1-24](), [platforms/cpus/egis_et171.repl:45-46]()

### High-Level GPIO API Testing

The preferred approach for comprehensive GPIO testing is to run OS-level test suites that exercise the GPIO drivers:

```robot
${GPIO_TEST_PLATFORM}    SEPARATOR=\n
...                      """
...                      using "platforms/cpus/egis_et171.repl"
...                      gpio0:
...                      ${SPACE*4}4 -> gpio0@5
...                      """

Should Pass Zephyr GPIO Basic API test
    Execute Command                 mach create
    Execute Command                 machine LoadPlatformDescriptionFromString ${GPIO_TEST_PLATFORM}
    Create Terminal Tester          sysbus.uart0
    
    Execute Command                 sysbus LoadELF ${ZEPHYR_GPIO_BASIC_API}
    
    Wait For Line On Uart           SUITE PASS - 100.00% [gpio_port]
    Wait For Line On Uart           SUITE PASS - 100.00% [gpio_port_cb_mgmt]
```

This pattern:
- Loads a platform with GPIO peripheral
- Configures GPIO pin loopback (pin 4 -> pin 5)
- Runs Zephyr's comprehensive GPIO test suite
- Validates test output via UART

Sources: [tests/peripherals/AndesATCGPIO100.robot:4-24]()

### Direct GPIO Register Manipulation

For lower-level testing, GPIO registers can be accessed directly through Monitor commands:

| Operation | Command Pattern | Example |
|-----------|----------------|---------|
| Read GPIO State | `Execute Command gpio0 ReadDoubleWord <offset>` | Read pin states |
| Write GPIO Control | `Execute Command gpio0 WriteDoubleWord <offset> <value>` | Configure direction |
| Check Interrupt | `Execute Command gpio0 IRQ IsSet` | Verify interrupt state |

### GPIO Interrupt Testing Example

```robot
gpio0:
    4 -> gpio0@5                # Connect pin 4 output to pin 5 input

Test GPIO Interrupt
    Execute Command             gpio0 WriteDoubleWord 0x00 0x10  # Enable pin 4 as output
    Execute Command             gpio0 WriteDoubleWord 0x04 0x20  # Enable pin 5 as input with interrupt
    Execute Command             gpio0 WriteDoubleWord 0x08 0x10  # Set pin 4 high
    
    # Verify interrupt fired
    ${irq_state}=               Execute Command  plic ReadDoubleWord 0x1000
    Should Contain              ${irq_state}     # Check GPIO interrupt bit
```

Sources: [tests/peripherals/AndesATCGPIO100.robot:4-9](), [platforms/cpus/egis_et171.repl:45-46]()

## Sensor Testing

Sensor peripherals can be tested by feeding them sample data and verifying that the software correctly reads and processes the values.

### Sensor Data Injection Architecture

```mermaid
graph TB
    subgraph "Test Setup"
        CSVFile["CSV Sample Data<br/>HS3001-samples.csv"]
        CSV2RESD["csv2resd Tool<br/>csv2resd.py"]
        RESDFile["RESD Binary Format<br/>Timestamped Samples"]
    end
    
    subgraph "Robot Test"
        TestCode["gdb_reverse_execution_resd.robot:47-58"]
        FeedCommand["FeedTemperatureSamplesFromRESD<br/>FeedHumiditySamplesFromRESD"]
    end
    
    subgraph "Emulation"
        SensorPeripheral["Sensors.HS3001<br/>I2C Temperature/Humidity"]
        SensorRegisters["Temperature/Humidity Registers"]
        I2CBus["I2C Bus Controller"]
        CPU["CPU I2C Driver Code"]
    end
    
    subgraph "Verification"
        UARTOutput["UART Output<br/>'temp is X °C humidity is Y %RH'"]
        UARTTester["Terminal Tester<br/>Wait For Line On Uart"]
    end
    
    CSVFile --> CSV2RESD
    CSV2RESD --> RESDFile
    RESDFile --> FeedCommand
    FeedCommand --> SensorPeripheral
    SensorPeripheral --> SensorRegisters
    CPU --> I2CBus
    I2CBus --> SensorRegisters
    SensorPeripheral --> UARTOutput
    UARTOutput --> UARTTester
    TestCode --> FeedCommand
    TestCode --> UARTTester
```

**Sensor Testing Data Flow**

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:9-58]()

### Creating RESD Files from CSV

The `csv2resd` tool converts CSV sample data into RESD (Renode Sensor Data) binary format:

```robot
Create RESD File
    [Arguments]                     ${path}
    ${resd_path}=                   Allocate Temporary File
    ${args}=                        Catenate  SEPARATOR=,
    ...                             "--input", r"${path}"
    ...                             "--map", "temperature:temp::0"
    ...                             "--map", "humidity:humidity::0"
    ...                             "--start-time", "0"
    ...                             "--frequency", "1"
    ...                             r"${resd_path}"
    Evaluate                        subprocess.run([sys.executable, "${CSV2RESD}", ${args}])
    RETURN                          ${resd_path}
```

The mapping syntax connects CSV columns to sensor properties:
- `"temperature:temp::0"` - Maps CSV column "temperature" to sensor property "temp"
- `"humidity:humidity::0"` - Maps CSV column "humidity" to sensor property "humidity"
- Frequency of 1 Hz means samples are played back at 1-second intervals

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:47-58]()

### Sensor Test Pattern

```robot
Should Read Samples From RESD
    ${RESD}=                        Create RESD File  ${SAMPLES_CSV}
    Create Machine
    
    # Set default values (used after RESD stream ends)
    Set Enviroment                  temperature=25.56  humidity=30.39
    
    # Feed RESD data to sensor
    Execute Command                 ${SENSOR} FeedTemperatureSamplesFromRESD @${RESD}
    Execute Command                 ${SENSOR} FeedHumiditySamplesFromRESD @${RESD}
    
    Start Emulation
    
    # Verify sensor readings appear in output
    Check Enviroment                temperature=-9.99  humidity=0.00
    Check Enviroment                temperature=0.00  humidity=20.00
    Check Enviroment                temperature=4.99  humidity=40.05
```

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:63-92]()

### Sensor Methods Reference

| Method | Description | Example |
|--------|-------------|---------|
| `FeedTemperatureSamplesFromRESD` | Load temperature samples from RESD file | `${SENSOR} FeedTemperatureSamplesFromRESD @${RESD}` |
| `FeedHumiditySamplesFromRESD` | Load humidity samples from RESD file | `${SENSOR} FeedHumiditySamplesFromRESD @${RESD}` |
| `Temperature` | Set static temperature value | `${SENSOR} Temperature 25.5` |
| `Humidity` | Set static humidity value | `${SENSOR} Humidity 45.0` |

Static values set via `Temperature` and `Humidity` act as defaults after RESD streams end.

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:36-45]()

## Peripheral Test Integration Patterns

### Complete Test Structure

```mermaid
graph TB
    subgraph "Test Definition"
        Variables["Variables Section<br/>Binary URLs, Addresses"]
        Keywords["Keywords Section<br/>Setup Machine, Helper Functions"]
        TestCases["Test Cases Section<br/>Individual Tests"]
    end
    
    subgraph "Machine Setup"
        LoadPlatform["Execute Command include @platform.repl"]
        LoadPeripherals["LoadPlatformDescriptionFromString"]
        LoadBinary["sysbus LoadELF"]
        ConfigPeripheral["Peripheral Configuration<br/>LoadVmem, Set Properties"]
    end
    
    subgraph "Test Execution"
        CreateTesters["Create LED Tester<br/>Create Terminal Tester"]
        StartEmulation["Start Emulation"]
        Verification["Assert LED State<br/>Wait For Line On Uart"]
    end
    
    Variables --> Keywords
    Keywords --> TestCases
    TestCases --> LoadPlatform
    LoadPlatform --> LoadPeripherals
    LoadPeripherals --> LoadBinary
    LoadBinary --> ConfigPeripheral
    ConfigPeripheral --> CreateTesters
    CreateTesters --> StartEmulation
    StartEmulation --> Verification
```

**Typical Peripheral Test Structure**

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:1-141]()

### Reusable Test Keywords

Common pattern for test setup with peripherals:

```robot
*** Keywords ***
Setup Machine
    Execute Command             include @scripts/single-node/platform.resc
    Execute Command             machine LoadPlatformDescriptionFromString ${LEDS}
    Execute Command             machine LoadPlatformDescriptionFromString ${SENSORS}
    Execute Command             peripheral LoadData @data.vmem
    
    Create Terminal Tester      ${UART}

Prepare Test
    [Arguments]                 ${bin}
    Execute Command             $bin=${bin}
    Setup Machine

Execute Test
    Start Emulation
    Wait For Line On UART       PASS

Run Test
    [Arguments]                 ${bin}
    Prepare Test                ${bin}
    Execute Test
```

This pattern:
1. Separates machine setup from test execution
2. Parameterizes binary loading
3. Provides reusable test execution flow

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:65-90]()

### Multi-Peripheral Testing

Testing multiple peripherals in coordination:

```robot
Should Test GPIO and Timer Together
    Create Machine
    
    # Configure GPIO
    ${led}=                     Create LED Tester  sysbus.gpio.led0
    
    # Configure Timer to fire after 100ms
    Execute Command             timer WriteDoubleWord 0x00 100000  # Reload value
    Execute Command             timer WriteDoubleWord 0x04 0x1     # Enable
    
    Start Emulation
    
    # Wait for timer interrupt to trigger GPIO output
    Sleep                       0.15s
    Assert LED State            true  testerId=${led}
```

Sources: [tests/peripherals/AndesATCPIT100.robot:16-64]()

### Peripheral State Verification Table

| Peripheral Type | Verification Method | Example |
|----------------|-------------------|---------|
| LED | `Assert LED State` | LED Tester checks on/off |
| GPIO | `ReadDoubleWord` register | Direct register inspection |
| Timer | Log entries or IRQ state | Wait for timer fired log |
| Sensor | UART output parsing | Terminal Tester on sensor readings |
| Interrupt Controller | IRQ line state | `plic IRQ IsSet` |

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:120-141](), [tests/peripherals/AndesATCPIT100.robot:44-61]()

## Common Testing Scenarios

### Scenario 1: LED Pattern Testing

Verify that software displays correct patterns on multiple LEDs:

```robot
Test LED Binary Counter
    FOR  ${i}  IN RANGE  16
        Write Char On Uart          ${i}
        ${bit0}=                    Evaluate  ${i} & 1
        ${bit1}=                    Evaluate  (${i} >> 1) & 1
        ${bit2}=                    Evaluate  (${i} >> 2) & 1
        ${bit3}=                    Evaluate  (${i} >> 3) & 1
        Assert LED State            ${bit0}  testerId=${led0}
        Assert LED State            ${bit1}  testerId=${led1}
        Assert LED State            ${bit2}  testerId=${led2}
        Assert LED State            ${bit3}  testerId=${led3}
    END
```

### Scenario 2: GPIO Loopback Testing

Test GPIO functionality by connecting output to input:

```robot
gpio0:
    0 -> gpio0@1    # Pin 0 output connected to pin 1 input

Test GPIO Loopback
    Execute Command             gpio0 WriteDoubleWord 0x00 0x01  # Set pin 0 output
    Execute Command             gpio0 WriteDoubleWord 0x04 0x00  # Clear pin 0
    ${input}=                   Execute Command  gpio0 ReadDoubleWord 0x08
    Should Be Equal As Numbers  ${input}  0x00
    
    Execute Command             gpio0 WriteDoubleWord 0x04 0x01  # Set pin 0
    ${input}=                   Execute Command  gpio0 ReadDoubleWord 0x08
    Should Be Equal As Numbers  ${input}  0x02  # Pin 1 reads high
```

### Scenario 3: Sensor Data Validation

Verify software correctly processes sensor readings:

```robot
Test Temperature Thresholds
    Execute Command             ${SENSOR} Temperature -10.0
    Wait For Line On Uart       Warning: Temperature below freezing
    
    Execute Command             ${SENSOR} Temperature 25.0
    Wait For Line On Uart       Temperature normal
    
    Execute Command             ${SENSOR} Temperature 50.0
    Wait For Line On Uart       Warning: Temperature too high
```

Sources: [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot:85-101]()

---

