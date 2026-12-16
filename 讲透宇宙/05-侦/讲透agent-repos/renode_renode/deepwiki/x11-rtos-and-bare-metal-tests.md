<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page RTOS and Bare-Metal Tests · fetched 2026-11-19 -->

# RTOS and Bare-Metal Tests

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



This document describes patterns and practices for testing Real-Time Operating Systems (RTOS) and bare-metal firmware in Renode. It covers testing embedded applications running on Zephyr, FreeRTOS, U-Boot, and custom bare-metal code. For testing Linux boot and userspace applications, see [Linux Boot and Userspace Tests](#4.3.1). For testing inter-core communication protocols like OpenAMP, see [Inter-Core Communication Tests](#4.3.3).

## Overview

RTOS and bare-metal tests validate firmware behavior by loading ELF binaries directly onto emulated processors and observing execution through UART output, peripheral state changes, and register values. Unlike Linux tests that boot full operating systems, these tests execute single-purpose applications or drivers that directly interact with hardware peripherals.

The test structure follows these principles:
- Load ELF files directly using `sysbus LoadELF` commands
- Create minimal platform configurations with only required peripherals
- Validate output through Terminal Tester for UART and LED Tester for GPIO
- Execute specific test sequences with deterministic timing

Sources: [tests/platforms/zynqmp.robot:1-489](), [tests/platforms/Renesas_RZ_G2L.robot:1-303](), [tests/platforms/OpenTitan-EarlGrey.robot:1-328]()

## Test Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        TestCase["Robot Test Case<br/>Should Run Zephyr Shell"]
        PrepMachine["Prepare Machine<br/>Execute Command 'include @script.resc'<br/>Execute Command 'sysbus LoadELF $bin'"]
        CreateTester["Create Terminal Tester<br/>sysbus.uart0"]
        StartExec["Start Emulation"]
    end
    
    subgraph "Renode Platform"
        CPU["CPU Instance<br/>cpu0: CPU.RiscV32<br/>cpu_m33: CPU.ARMv7M"]
        UART["UART Peripheral<br/>uart0: UART.NS16550<br/>scif2: UART.SCIF"]
        Memory["Memory Regions<br/>sram, flash, rom"]
        Peripherals["Peripherals<br/>gpio, timers, i2c"]
    end
    
    subgraph "Firmware Binary"
        ELF["ELF Binary<br/>zephyr-shell_module.elf<br/>fsp-blinky_freertos.elf"]
        Code["Application Code<br/>main(), threads, ISRs"]
        Symbols["Symbol Table<br/>function names, addresses"]
    end
    
    subgraph "Validation"
        UARTOutput["Wait For Line On Uart<br/>'uart:~$'<br/>'Hello World'"]
        LEDState["Assert LED State<br/>true/false"]
        RegisterCheck["Execute Command<br/>'cpu GetRegister'"]
        TimeChecks["Elapsed Time Equals<br/>timestamp validation"]
    end
    
    TestCase --> PrepMachine
    PrepMachine --> CreateTester
    CreateTester --> StartExec
    
    PrepMachine --> ELF
    ELF --> CPU
    ELF --> Code
    ELF --> Symbols
    
    CPU --> UART
    CPU --> Memory
    CPU --> Peripherals
    
    StartExec --> Code
    Code --> UARTOutput
    Code --> LEDState
    Code --> RegisterCheck
    Code --> TimeChecks
    
    UARTOutput --> TestCase
    LEDState --> TestCase
    RegisterCheck --> TestCase
    TimeChecks --> TestCase
    
    style TestCase fill:#ff9999
    style Code fill:#99ccff
    style UARTOutput fill:#99ff99
```

Sources: [tests/platforms/zynqmp.robot:66-91](), [tests/platforms/Renesas_RZ_G2L.robot:29-58](), [tests/platforms/OpenTitan-EarlGrey.robot:66-91]()

## Zephyr RTOS Testing

Zephyr tests validate applications built with the Zephyr RTOS framework. The test pattern loads a Zephyr ELF binary and validates expected console output or test suite results.

### Basic Zephyr Test Pattern

Tests typically follow this structure in `tests/platforms/zynqmp.robot`:

| Test Phase | Robot Keyword | Purpose |
|------------|---------------|---------|
| Setup | `Create Zephyr Machine` | Load platform REPL, set binary path |
| Validation | `Wait For Line On Uart` | Check for expected Zephyr output |
| Suite Check | `Should Pass Zephyr Test Suite` | Wait for "SUITE PASS - 100.00%" |

Example from [tests/platforms/zynqmp.robot:267-275]():
```robot
Should Boot Zephyr
    Create Zephyr Machine           ${ZEPHYR_HELLO_WORLD}
    Wait For Line On Uart           *** Booting Zephyr OS build${SPACE*2}***
```

The `Create Zephyr Machine` keyword [tests/platforms/zynqmp.robot:66-71]() establishes the minimal platform configuration:

```robot
Create Zephyr Machine
    [Arguments]                     ${elf}  ${uart}=${ZEPHYR_UART}
    Execute Command                 set bin ${elf}
    Execute Command                 include @scripts/single-node/zynqmp_zephyr.resc
    Execute Command                 machine SetSerialExecution True
    ${zephyr_tester}=               Create Terminal Tester          ${uart}  defaultPauseEmulation=true
```

Sources: [tests/platforms/zynqmp.robot:66-71](), [tests/platforms/zynqmp.robot:267-275](), [scripts/single-node/zynqmp_zephyr.resc:1-22]()

### Zephyr Test Suite Validation

Zephyr's test framework outputs structured test results. The validation pattern in [tests/platforms/zynqmp.robot:110-112]():

```robot
Should Pass Zephyr Test Suite
    [Arguments]                     ${testerId}=0
    Wait For Line On Uart           SUITE PASS - 100.00%                    testerId=${testerId}  timeout=40
```

This pattern is used across multiple Zephyr test types:
- **FPU sharing tests**: [tests/platforms/zynqmp.robot:470-473]()
- **MPU tests**: [tests/platforms/zynqmp.robot:475-489]()
- **Userspace tests**: [tests/platforms/zynqmp.robot:456-469]()

Sources: [tests/platforms/zynqmp.robot:110-112](), [tests/platforms/zynqmp.robot:470-473]()

### Interactive Shell Testing

Zephyr shell tests validate command-line interfaces. Example from [tests/platforms/zynqmp.robot:416-447]():

```robot
Should Interact Via Shell
    Create Zephyr Machine           ${ZEPHYR_SHELL}
    Wait For Prompt On Uart         ${ZEPHYR_PROMPT}
    Write Line To Uart              version
    Wait For Line On Uart           Zephyr version \\d+.\\d+.\\d+                                   treatAsRegex=true
```

Key pattern: Use `Wait For Prompt On Uart` for interactive sessions, then alternate `Write Line To Uart` and `Wait For Line On Uart` to validate command responses.

Sources: [tests/platforms/zynqmp.robot:416-447](), [tests/platforms/Renesas_RZ_G2L.robot:272-279]()

## FreeRTOS Testing

FreeRTOS tests validate task scheduling and real-time behavior. Unlike Zephyr tests that use console output, FreeRTOS tests often validate timing through LED blinking patterns.

### LED Blinking Validation

The [tests/platforms/Renesas_RZ_G2L.robot:136-140]() demonstrates FreeRTOS testing:

```robot
Should Run FreeRTOS Blinky Sample
    Prepare Machine                 ${FREERTOS_BLINKY_ELF}
    Prepare LED Tester
    Assert LED Is Blinking          testDuration=5  onDuration=1  offDuration=1  pauseEmulation=true
```

The `Assert LED Is Blinking` keyword validates periodic LED state changes, confirming that FreeRTOS task scheduling is working correctly with the configured tick rate.

Platform setup includes LED peripheral attachment [tests/platforms/Renesas_RZ_G2L.robot:50-52]():

```robot
Prepare LED Tester
    Execute Command                 machine LoadPlatformDescriptionFromString ${LED_REPL}
    Create Led Tester               sysbus.gpio.led
```

Sources: [tests/platforms/Renesas_RZ_G2L.robot:136-140](), [tests/platforms/Renesas_RZ_G2L.robot:50-52](), [tests/platforms/Renesas_RZ_G2L.robot:15-21]()

## Bare-Metal Firmware Testing

Bare-metal tests validate hardware functionality without an RTOS layer. These tests often directly manipulate registers and validate peripheral behavior at the lowest level.

### Direct Register Manipulation

Example from [tests/platforms/Renesas_RZ_G2L.robot:165-198]():

```robot
Should Copy Memory With DMA
    ${source}=                      Set Variable  0x60000100
    ${destination}=                 Set Variable  0x60000200
    ${expected_value}=              Set Variable  0xAABBCCDD
    ${channel_base}=                Set Variable  0x41800000
    ${channel_status}=              Evaluate  ${channel_base} + 0x24
    ${prog}=                        Catenate  SEPARATOR=\n
    ...                             str r1, [r0, #0xC]  # N1SA register offset
    ...                             str r2, [r0, #0x10]  # N1DA register offset
    # ... more assembly instructions
    
    Execute Command                 sysbus WriteDoubleWord ${source} ${expected_value} cpu_m33
    Execute Command                 cpu_m33 SetRegister 0 ${channel_base}
    Execute Command                 cpu_m33 AssembleBlock 0x60000000 "${prog}"
    Execute Command                 cpu_m33 PC 0x60000000
    Execute Command                 cpu_m33 Step 6
    ${flags}=                       Execute Command  sysbus ReadDoubleWord ${channel_status} cpu_m33
    Should Be Equal As Integers     ${flags}  0xE0
```

This pattern:
1. Uses `AssembleBlock` to inject test code directly
2. Sets CPU registers to pass parameters
3. Steps through instructions with `cpu Step`
4. Reads peripheral registers to validate results

Sources: [tests/platforms/Renesas_RZ_G2L.robot:165-198](), [tests/platforms/egis_et171.robot:17-30]()

### Assembly Code Testing

Peripheral-level tests use inline assembly for precise control. Example from [tests/peripherals/AndesATCPIT100.robot:27-40]():

```robot
${PROG}=  Catenate              SEPARATOR=\n
...                             li a0, ${PIT_ADDRESS}
...                             li t0, 1  # 32-bit timer mode
...                             sw t0, ${ctrl_offset}(a0)
...                             li t0, ${delay}
...                             sw t0, ${reload_offset}(a0)
...                             li t0, ${interrupt_bit}
...                             sw t0, ${INTERRUPT_ENABLE_OFFSET}(a0)
...                             li t0, ${channel_bit}
...                             sw t0, ${CH_ENABLE_OFFSET}(a0)
...                             loop:
...                             j loop

Execute Command                 cpu0 AssembleBlock ${PROGRAM_COUNTER} """${PROG}"""
```

The `AssembleBlock` command assembles RISC-V assembly at runtime, enabling tests to directly program peripheral registers without needing pre-compiled binaries.

Sources: [tests/peripherals/AndesATCPIT100.robot:27-40](), [tests/peripherals/AndesATCPIT100.robot:51-56]()

## Peripheral-Specific Testing

### Timer Peripheral Testing

Timer tests validate interrupt generation and timing accuracy. Pattern from [tests/platforms/Renesas_RZ_G2L.robot:60-94]():

```robot
Should Run GTM Sample
    Prepare Machine                 ${GTM_ELF}
    Prepare Segger RTT
    Prepare LED Tester
    
    Wait For Prompt On Uart         One-shot mode:
    Write Line To Uart              10  waitForEcho=false
    Wait For Prompt On Uart         Periodic mode:
    Write Line To Uart              5  waitForEcho=false
    
    ${one_shot_start}=              Write Line To Uart  waitForEcho=false
    ${one_shot_end}=                Wait For Line On Uart  One-shot mode GTM timer elapsed
    Elapsed Time Equals             ${one_shot_start.Timestamp}  ${one_shot_end.Timestamp}  10
```

The `Elapsed Time Equals` keyword [tests/platforms/Renesas_RZ_G2L.robot:44-48]() validates timing with tolerance:

```robot
Elapsed Time Equals
    [Arguments]                     ${start}  ${end}  ${value}  ${margin}=0.8
    ${diff}=                        Evaluate  ${end} - ${start}
    Should Be True                  ${diff} >= ${value} - ${margin}
    Should Be True                  ${diff} <= ${value} + ${margin}
```

Sources: [tests/platforms/Renesas_RZ_G2L.robot:60-94](), [tests/platforms/Renesas_RZ_G2L.robot:44-48]()

### GPIO and Interrupt Testing

GPIO tests validate input/output state changes and interrupt handling. Example from [tests/platforms/Renesas_RZ_G2L.robot:230-244]():

```robot
Should Detect External Interrupt
    Prepare Machine                 ${INTC_IRQ_ELF}
    Execute Command                 machine LoadPlatformDescriptionFromString ${BUTTON_REPL}
    Prepare LED Tester
    Prepare Segger RTT
    
    Wait For Line On Uart           On pressing the user push button, an external IRQ is triggered
    
    Execute Command                 sysbus.gpio.button PressAndRelease
    Wait For Line On Uart           LED State: High{ON}
    Assert Led State                True  timeout=0.01
```

The `BUTTON_REPL` string [tests/platforms/Renesas_RZ_G2L.robot:22-26]() defines the GPIO connection:

```python
${BUTTON_REPL}                      SEPARATOR=\n
...                                 """
...                                 button: Miscellaneous.Button @ gpio 1
...                                 ${SPACE*4}-> gpio@7
...                                 """
```

This attaches a `Button` peripheral to GPIO pin 1, which connects to GPIO interrupt line 7.

Sources: [tests/platforms/Renesas_RZ_G2L.robot:230-244](), [tests/platforms/Renesas_RZ_G2L.robot:22-26]()

### I2C Sensor Testing

I2C tests validate communication with sensor peripherals. Example from [tests/platforms/Renesas_RZ_G2L.robot:142-162]():

```robot
Should Communicate Over IIC
    Prepare Machine                 ${IIC_MASTER_ELF}
    Execute Command                 machine LoadPlatformDescriptionFromString "adxl345: Sensors.ADXL345 @ riic3 0x1D"
    Prepare Segger RTT
    
    Execute Command                 riic3.adxl345 FeedSample 1000 1000 1000
    Wait For Line On Uart           X-axis = 250.00, Y-axis = 250.00, Z-axis = 250.00
    
    Execute Command                 riic3.adxl345 FeedSample 2000 3000 4000
    Wait For Line On Uart           X-axis = 500.00, Y-axis = 750.00, Z-axis = 1000.00
```

The test uses `FeedSample` to inject sensor readings, then validates that the firmware correctly reads and formats the data.

Sources: [tests/platforms/Renesas_RZ_G2L.robot:142-162]()

## OpenTitan Security Peripheral Testing

OpenTitan tests validate cryptographic accelerators and security features. These tests load specialized test ROM and application binaries.

### Test Setup Pattern

OpenTitan tests use a complex initialization sequence [tests/platforms/OpenTitan-EarlGrey.robot:66-90]():

```robot
Setup Machine
    Execute Command             include @scripts/single-node/opentitan-earlgrey.resc
    Execute Command             machine LoadPlatformDescriptionFromString ${LEDS}
    Execute Command             machine LoadPlatformDescriptionFromString ${SPI_FLASH}
    Execute Command             sysbus.otp_ctrl LoadVmem ${OTP_VMEM}
    Execute Command             rom_ctrl LoadVmem ${TEST_ROM_SCR_VMEM}
    Execute Command             cpu0 PC 0x00008084
    
    Set Default Uart Timeout    1
    Create Terminal Tester      ${UART}

Prepare Test
    [Arguments]                 ${bin}
    Execute Command             $bin=${bin}
    Execute Command             $boot=${TEST_ROM}
    Setup Machine

Execute Test
    Start Emulation
    Wait For Line On UART       PASS
```

Key elements:
- `LoadVmem` loads memory images for OTP (One-Time Programmable) and ROM controller
- Test ROM boots first, then loads the application binary
- All tests validate by waiting for "PASS" output

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:66-90](), [tests/platforms/OpenTitan-EarlGrey.robot:77-90]()

### Cryptographic Accelerator Testing

Tests validate AES, HMAC, KMAC, and OTBN (OpenTitan Big Number accelerator). Example from [tests/platforms/OpenTitan-EarlGrey.robot:143-159]():

```robot
Should Pass AES Smoketest
    Run Test               ${AES_BIN}

Should Pass HMAC Smoketest
    Run Test               ${HMAC_BIN}

Should Pass KMAC Smoketest
    Run Test               ${KMAC_BIN}
```

Each `Run Test` invocation loads a specialized binary that exercises one cryptographic peripheral and validates its output.

### OTBN Register Validation

The OTBN test validates the Big Number accelerator's final register state [tests/platforms/OpenTitan-EarlGrey.robot:243-293]():

```robot
Should Pass OTBN Simple Smoketest Test
    Execute Command                 sysbus.otbn LoadELF ${OTBN_SIMPLE_SMOKETEST_BIN}
    Execute Command                 allowPrivates true
    Execute Command                 sysbus.otbn HandleCommand 0xd8
    
    Wait For Log Entry              Execution finished
    
    Core Register Should Be Equal   2   0xd0beb513
    Core Register Should Be Equal   3   0xa0be911a
    # ... more register checks
    
    Wide Register Should Be Equal   0   0x37adadaef9dbff5e738800755466a52c67a8c2216978ad1b257694340f09b7c8
```

The `Core Register Should Be Equal` and `Wide Register Should Be Equal` keywords [tests/platforms/OpenTitan-EarlGrey.robot:92-102]() validate OTBN's 32 general-purpose 32-bit registers and 32 wide 256-bit registers.

Sources: [tests/platforms/OpenTitan-EarlGrey.robot:243-327](), [tests/platforms/OpenTitan-EarlGrey.robot:92-102]()

## Multi-Core and Heterogeneous Testing

### Multi-Core Bare-Metal Tests

Tests can validate code running on multiple cores simultaneously. ZynqMP example with Cortex-A53 APU and Cortex-R5F RPU clusters from [platforms/cpus/zynqmp.repl:1-99]():

```
cluster0: CPU.Cluster @ sysbus
cluster1: CPU.Cluster @ sysbus

apu0: CPU.ARMv8A @ cluster0
    cpuType: "cortex-a53"
    cpuId: 0

rpu0: CPU.ARMv7R @ cluster1
    cpuType: "cortex-r5f"
    cpuId: 0x100
```

Test setup [tests/platforms/zynqmp.robot:66-71]() loads binaries per-core:

```robot
Create Zephyr Machine
    [Arguments]                     ${elf}  ${uart}=${ZEPHYR_UART}
    Execute Command                 set bin ${elf}
    Execute Command                 include @scripts/single-node/zynqmp_zephyr.resc
```

The corresponding RESC script [scripts/single-node/zynqmp_zephyr.resc:12-19]() shows core-specific loading:

```
macro reset
"""
    cluster0 ForEach IsHalted true
    cluster1 ForEach IsHalted true
    rpu0 IsHalted false
    
    sysbus LoadELF $bin cpu=rpu0
"""
```

Sources: [platforms/cpus/zynqmp.repl:1-99](), [scripts/single-node/zynqmp_zephyr.resc:12-19]()

### MHU Inter-Core Communication

Message Handling Unit (MHU) tests validate inter-processor communication. Example from [tests/platforms/Renesas_RZ_G2L.robot:214-228]():

```robot
Should Communicate Between Cores Using MHU
    Prepare Machine                 ${MHU_ELF}
    Prepare Segger RTT
    
    ${mhu_channel}=                 Set Variable  1
    ${expected_data}=               Set Variable  0xAABBCCDD
    ${shared_mem_base}=             Execute Command  sysbus GetSymbolAddress "__mhu_shmem_start" cpu_m33
    ${shared_mem_base}=             Strip String  ${shared_mem_base}
    ${receive_data}=                Evaluate  ${shared_mem_base} + ${mhu_channel} * 0x8 + 0x4
    ${irq_trigger_register}=        Evaluate  0x010400000 + ${mhu_channel} * 0x20 + 0x4
    
    Wait For Line On Uart           MHU initialized correctly
    Execute Command                 sysbus WriteDoubleWord ${receive_data} ${expected_data} cpu_m33
    Execute Command                 sysbus WriteDoubleWord ${irq_trigger_register} 0x1 cpu0
    Wait For Line On Uart           MHU message received! (Channel: ${mhu_channel}, Data: ${expected_data})
```

This test:
1. Loads firmware on Cortex-M33 that waits for MHU interrupts
2. Uses `GetSymbolAddress` to locate shared memory region
3. Writes data to shared memory from test framework
4. Triggers MHU interrupt from Cortex-A55 to Cortex-M33
5. Validates M33 correctly reads the data

Sources: [tests/platforms/Renesas_RZ_G2L.robot:214-228]()

## U-Boot Bootloader Testing

U-Boot tests validate bootloader functionality without proceeding to full Linux boot.

### Basic U-Boot Validation

Example from [tests/platforms/Renesas_RZ_G2L.robot:200-212]():

```robot
Should Run U-Boot
    Execute Command                 set bin @${UBOOT_ELF}
    Execute Command                 include @scripts/single-node/rzg2l_uboot.resc
    Create Terminal Tester          sysbus.scif0  5  defaultPauseEmulation=true
    
    Wait For Prompt On Uart         Hit any key to stop autoboot
    Send Key To Uart                0x10
    
    Wait For Prompt On Uart         >
    Write Line To Uart              version
    
    Wait For Line On Uart           U-Boot
    Wait For Prompt On Uart         >
```

The test interrupts U-Boot's autoboot sequence with `Send Key To Uart`, then validates the command-line interface.

Sources: [tests/platforms/Renesas_RZ_G2L.robot:200-212](), [scripts/single-node/rzg2l_uboot.resc:1-24]()

## Test Execution Flow Diagram

```mermaid
sequenceDiagram
    participant Test as Robot Test Case
    participant Renode as Renode Framework
    participant CPU as CPU Core
    participant UART as UART Peripheral
    participant GPIO as GPIO Peripheral
    participant Timer as Timer Peripheral
    
    Test->>Renode: Execute Command "include @platform.resc"
    Renode->>CPU: Create CPU instance
    Renode->>UART: Create UART instance
    Renode->>GPIO: Create GPIO instance
    Renode->>Timer: Create Timer instance
    
    Test->>Renode: Execute Command "sysbus LoadELF @firmware.elf"
    Renode->>CPU: Load code to memory
    Renode->>CPU: Set PC from ELF entry point
    
    Test->>Renode: Create Terminal Tester sysbus.uart
    Renode->>UART: Attach terminal tester
    
    Test->>Renode: Start Emulation
    Renode->>CPU: Begin execution
    
    loop Application Execution
        CPU->>Timer: Configure timer registers
        Timer->>CPU: Generate interrupt
        CPU->>UART: Write debug output
        UART->>Renode: Buffer output characters
        CPU->>GPIO: Toggle LED pin
        GPIO->>Renode: Update pin state
    end
    
    Test->>Renode: Wait For Line On Uart "TEST PASS"
    Renode->>UART: Check buffered output
    UART-->>Renode: Return matched line
    Renode-->>Test: Line found
    
    Test->>Renode: Assert LED State true
    Renode->>GPIO: Read LED pin state
    GPIO-->>Renode: Return pin state
    Renode-->>Test: State matches
    
    Test->>Renode: Execute Command "cpu GetRegister r0"
    Renode->>CPU: Read register value
    CPU-->>Renode: Return 0x1234
    Renode-->>Test: Register value
```

Sources: [tests/platforms/zynqmp.robot:66-91](), [tests/platforms/Renesas_RZ_G2L.robot:29-58]()

## Testing Best Practices

### Deterministic Timing

Use `machine SetSerialExecution True` for reproducible timing behavior [tests/platforms/zynqmp.robot:37]():

```robot
Execute Command                 machine SetSerialExecution True
```

This ensures all CPU cycles execute in a deterministic order, preventing race conditions in multi-core tests.

### Default Pause Emulation

Terminal Testers should use `defaultPauseEmulation=true` to prevent output loss [tests/platforms/zynqmp.robot:38]():

```robot
${linux_tester}=                Create Terminal Tester          ${LINUX_UART}  defaultPauseEmulation=true
```

This pauses emulation when the terminal buffer fills, ensuring all output is captured.

### Timeout Configuration

Set appropriate timeouts for long-running tests [tests/platforms/Renesas_RZ_G2L.robot:248]():

```robot
Create Terminal Tester          sysbus.scif0  defaultPauseEmulation=true
Wait For Prompt On Uart         buildroot login:  timeout=140
```

Sources: [tests/platforms/zynqmp.robot:37-38](), [tests/platforms/Renesas_RZ_G2L.robot:248-264]()

### Symbol-Based Memory Access

Use `GetSymbolAddress` to locate dynamic memory regions [tests/platforms/Renesas_RZ_G2L.robot:220]():

```robot
${shared_mem_base}=             Execute Command  sysbus GetSymbolAddress "__mhu_shmem_start" cpu_m33
```

This retrieves addresses from ELF symbol tables, avoiding hardcoded memory addresses that change between firmware builds.

Sources: [tests/platforms/Renesas_RZ_G2L.robot:220]()

## Test Organization Table

| Test Type | Platform Examples | Key Validation Methods |
|-----------|------------------|------------------------|
| Zephyr Shell | ZynqMP R5, RZ/G2L M33 | `Wait For Prompt On Uart`, interactive commands |
| Zephyr Test Suite | ZynqMP R5, STM32F4 | `Wait For Line On Uart "SUITE PASS - 100.00%"` |
| FreeRTOS Tasks | RZ/G2L M33 | `Assert LED Is Blinking`, periodic timing |
| Bare-Metal DMA | RZ/G2L M33 | `AssembleBlock`, register validation |
| Cryptographic | OpenTitan Ibex | `Wait For Line On UART "PASS"` |
| Timer Peripheral | Egis ET171, Andes PIT100 | Log tester, interrupt validation |
| GPIO Peripheral | Andes GPIO100, RZ/G2L GPIO | `PressAndRelease`, `Assert Led State` |
| I2C Sensor | RZ/G2L IIC, ZynqMP I2C | `FeedSample`, UART output validation |
| Multi-Core MHU | RZ/G2L A55+M33 | `GetSymbolAddress`, cross-core interrupts |
| U-Boot | RZ/G2L, ZynqMP | `Send Key To Uart`, command validation |

Sources: [tests/platforms/zynqmp.robot:1-489](), [tests/platforms/Renesas_RZ_G2L.robot:1-303](), [tests/platforms/OpenTitan-EarlGrey.robot:1-328](), [tests/peripherals/AndesATCPIT100.robot:1-76](), [tests/peripherals/AndesATCGPIO100.robot:1-24]()

---

