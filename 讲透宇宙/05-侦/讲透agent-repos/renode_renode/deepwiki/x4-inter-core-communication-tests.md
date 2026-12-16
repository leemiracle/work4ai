<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Inter-Core Communication Tests · fetched 2026-11-19 -->

# Inter-Core Communication Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpus/zynqmp.repl](platforms/cpus/zynqmp.repl)
- [scripts/single-node/rzg2l_linux.resc](scripts/single-node/rzg2l_linux.resc)
- [scripts/single-node/rzg2l_openamp.resc](scripts/single-node/rzg2l_openamp.resc)
- [scripts/single-node/rzg2l_uboot.resc](scripts/single-node/rzg2l_uboot.resc)
- [scripts/single-node/rzg2l_zephyr.resc](scripts/single-node/rzg2l_zephyr.resc)
- [scripts/single-node/zynqmp_docker.resc](scripts/single-node/zynqmp_docker.resc)
- [scripts/single-node/zynqmp_linux.resc](scripts/single-node/zynqmp_linux.resc)
- [scripts/single-node/zynqmp_openamp.resc](scripts/single-node/zynqmp_openamp.resc)
- [scripts/single-node/zynqmp_remoteproc.resc](scripts/single-node/zynqmp_remoteproc.resc)
- [scripts/single-node/zynqmp_zephyr.resc](scripts/single-node/zynqmp_zephyr.resc)
- [tests/platforms/Renesas_RZ_G2L.robot](tests/platforms/Renesas_RZ_G2L.robot)
- [tests/platforms/UP_Squared.robot](tests/platforms/UP_Squared.robot)
- [tests/platforms/zynqmp.robot](tests/platforms/zynqmp.robot)

</details>



## Purpose and Scope

Inter-core communication tests validate communication mechanisms between heterogeneous processors in multi-core SoCs. These tests verify that application processors (e.g., Cortex-A53, Cortex-A55) can reliably communicate with real-time processors (e.g., Cortex-R5F, Cortex-M33) using industry-standard protocols and frameworks.

This page covers testing strategies for:
- **OpenAMP**: Asymmetric multi-processing message passing
- **Remoteproc**: Linux kernel framework for remote processor lifecycle management
- **MHU (Message Handling Unit)**: Hardware-based inter-core messaging

For general platform test writing guidance, see [Writing Platform Tests](#4.3). For RTOS and bare-metal testing approaches, see [RTOS and Bare-Metal Tests](#4.3.2).

## Supported Platforms and Communication Mechanisms

Multi-core SoCs in Renode support various inter-core communication mechanisms:

| Platform | Application Core(s) | Real-Time Core(s) | Communication Mechanisms | UART Mapping |
|----------|---------------------|-------------------|-------------------------|--------------|
| **Xilinx ZynqMP** | 4× Cortex-A53 (APU) | 2× Cortex-R5F (RPU) | OpenAMP, Remoteproc, IPI | `uart1` (Linux), `uart0` (RPU) |
| **Renesas RZ/G2L** | 2× Cortex-A55 | 1× Cortex-M33 | OpenAMP, MHU | `scif0` (Linux), varies for M33 |

**Sources:** [platforms/cpus/zynqmp.repl:1-430](), [tests/platforms/zynqmp.robot:1-13](), [tests/platforms/Renesas_RZ_G2L.robot:1-27]()

## Test Architecture for Multi-Core Systems

### Diagram: Multi-Core Test Infrastructure

```mermaid
graph TB
    subgraph "Robot Test Suite"
        TestCase["Test Case<br/>(e.g., Should Run OpenAMP Echo Sample)"]
        LinuxTester["linux_tester<br/>Terminal Tester"]
        RPUTester["zephyr_tester/openamp_tester<br/>Terminal Tester"]
    end
    
    subgraph "Renode Machine Configuration"
        RescScript[".resc Script<br/>(zynqmp_openamp.resc,<br/>rzg2l_openamp.resc)"]
        SerialExec["machine SetSerialExecution True"]
        REPLPlatform[".repl Platform<br/>(zynqmp.repl,<br/>renesas_rz_g2l.repl)"]
    end
    
    subgraph "Emulated Hardware"
        APU["Application Processor<br/>(apu0: Cortex-A53/A55)"]
        RPU["Real-Time Processor<br/>(rpu0: Cortex-R5F/M33)"]
        SharedMem["Shared Memory Region<br/>(DDR, OCM)"]
        IPI_MHU["IPI/MHU<br/>Inter-Processor Interrupt"]
        LinuxUART["uart1/scif0"]
        RPUUART["uart0/scif2"]
    end
    
    TestCase --> LinuxTester
    TestCase --> RPUTester
    
    LinuxTester --> LinuxUART
    RPUTester --> RPUUART
    
    RescScript --> SerialExec
    RescScript --> REPLPlatform
    
    REPLPlatform --> APU
    REPLPlatform --> RPU
    REPLPlatform --> SharedMem
    REPLPlatform --> IPI_MHU
    REPLPlatform --> LinuxUART
    REPLPlatform --> RPUUART
    
    APU --> SharedMem
    RPU --> SharedMem
    APU --> IPI_MHU
    RPU --> IPI_MHU
    
    APU --> LinuxUART
    RPU --> RPUUART
```

**Key Configuration Requirements:**

1. **Serial Execution Mode**: Required for accurate inter-core timing and communication
   - Set via `machine SetSerialExecution True`
   - Ensures deterministic core synchronization
   - Found in [tests/platforms/zynqmp.robot:42](), [tests/platforms/zynqmp.robot:49]()

2. **Multiple Terminal Testers**: One per UART to monitor each core independently
   - Linux core: `Create Terminal Tester ${LINUX_UART}`
   - Real-time core: `Create Terminal Tester ${ZEPHYR_UART}`
   - Examples in [tests/platforms/zynqmp.robot:43-45](), [tests/platforms/zynqmp.robot:50-52]()

3. **Platform-Specific UART Selection**:
   ```robot
   ${LINUX_UART}      sysbus.uart1    # ZynqMP
   ${OPENAMP_UART}    sysbus.uart0    # ZynqMP RPU
   ```
   Defined in [tests/platforms/zynqmp.robot:5-8]()

**Sources:** [tests/platforms/zynqmp.robot:40-52](), [tests/platforms/Renesas_RZ_G2L.robot:280-285](), [scripts/single-node/zynqmp_openamp.resc:1-43]()

## OpenAMP Communication Tests

OpenAMP (Open Asymmetric Multi-Processing) provides a standardized framework for communication between heterogeneous cores via RPMsg (Remote Processor Messaging) protocol.

### Diagram: OpenAMP Test Flow

```mermaid
sequenceDiagram
    participant Test as "Robot Test Case"
    participant Linux as "Linux (APU/A55)<br/>testerId=${linux_tester}"
    participant Firmware as "OpenAMP Firmware<br/>(RPU/M33)"
    participant SharedMem as "Shared Memory<br/>(VirtIO Buffers)"
    participant RemoteUART as "Remote Core UART<br/>testerId=${openamp_tester}"
    
    Test->>Linux: Boot Linux And Login
    Note over Linux: Wait For Prompt On Uart
    
    Test->>Linux: Execute: modprobe zynqmp_r5_remoteproc
    Note over Linux: Load remoteproc driver
    
    Test->>Linux: Execute: echo firmware.elf > .../firmware
    Note over Linux: Select firmware file
    
    Test->>Linux: Execute: echo start > .../state
    Linux->>Firmware: Load firmware into shared memory
    Linux->>Firmware: Release from halt, start execution
    Note over Firmware: Initialize OpenAMP
    
    Test->>Linux: Execute: ./echo_test
    Note over Linux: Start echo client application
    
    loop For each payload (i=0 to 470)
        Test->>Linux: Wait For Line: sending payload number ${i}
        Linux->>SharedMem: Write payload via VirtIO
        SharedMem->>Firmware: VirtQueue notification
        Firmware->>SharedMem: Echo payload back
        SharedMem->>Linux: VirtQueue response
        Test->>Linux: Wait For Line: received payload number ${i}
        Test->>Linux: Verify: size ${i + 17}
    end
    
    Test->>Linux: Wait For Line: Error count = 0
    Note over Test: Test PASS
```

### ZynqMP OpenAMP Echo Test

The `Should Run OpenAMP Echo Sample` test validates bidirectional communication between Cortex-A53 (Linux) and Cortex-R5F (OpenAMP firmware).

**Test Implementation:**
```robot
Should Run OpenAMP Echo Sample
    ${linux_tester}  ${openamp_tester}=     Create Linux OpenAMP Machine
    Boot Linux And Login                    testerId=${linux_tester}
    
    Execute Linux Command                   modprobe zynqmp_r5_remoteproc
    Execute Linux Command                   echo rpmsg-echo.out > /sys/class/remoteproc/remoteproc0/firmware
    Execute Linux Command                   echo start > /sys/class/remoteproc/remoteproc0/state
    Execute Linux Command Non Blocking      ./echo_test
    
    Wait For Line On Uart                   Echo Test Round 0                testerId=${linux_tester}
    FOR  ${i}  IN RANGE  0  471
        Wait For Line On Uart           sending payload number ${i} of size ${i + 17}
        Wait For Line On Uart           echo test: sent : ${i + 17}
        Wait For Line On Uart           received payload number ${i} of size ${i + 17}
    END
    Wait For Line On Uart                   Echo Test Round 0 Test Results: Error count = 0
```
From [tests/platforms/zynqmp.robot:610-628]()

**Platform Configuration:**
```
using sysbus.cluster0
using sysbus.cluster1

machine LoadPlatformDescription @platforms/cpus/zynqmp.repl
machine SetSerialExecution True
showAnalyzer uart1

$dtb?= @https://...zynqmp--sm-k26-revA-openamp.dtb...
```
From [scripts/single-node/zynqmp_openamp.resc:4-15]()

**Key Validation Points:**
- 471 payloads with incrementing sizes (17 to 487 bytes)
- Bidirectional transfer verification via UART logging
- Final error count must be 0
- Uses `pauseEmulation=false` for performance on larger transfers

**Sources:** [tests/platforms/zynqmp.robot:610-628](), [scripts/single-node/zynqmp_openamp.resc:1-43]()

### Renesas RZ/G2L OpenAMP Echo Test

Similar pattern for Cortex-A55 (Linux) to Cortex-M33 (OpenAMP) communication:

```robot
Should Run OpenAMP Echo Sample
    Execute Command                 include @scripts/single-node/rzg2l_openamp.resc
    
    Create Terminal Tester          sysbus.scif0  defaultPauseEmulation=false
    
    Wait For Prompt On Uart         smarc-rzg2l login:  timeout=900
    Execute Linux Command           root
    Execute Linux Command           echo rzg2l_cm33_rpmsg_linux-rtos_demo.elf > /sys/class/remoteproc/remoteproc0/firmware
    Execute Linux Command           echo start > /sys/class/remoteproc/remoteproc0/state
    Write Line To Uart              rpmsg_sample_client
    
    FOR  ${i}  IN RANGE  0  471
        Wait For Line On Uart           sending payload number ${i} of size ${i + 17}
        Wait For Line On Uart           echo test: sent : ${i + 17}
        Wait For Line On Uart           received payload number ${i} of size ${i + 17}
    END
    Wait For Line On Uart           Test Results: Error count = 0
```
From [tests/platforms/Renesas_RZ_G2L.robot:280-302]()

**Platform-Specific Details:**
- Device tree configured for OpenAMP: `renesas_rzg2l-openamp-dtb`
- Extended rootfs with OpenAMP tools (512M initrd)
- Boot command includes `retain_initrd` flag
- Longer timeout (900s) for initial boot

**Sources:** [tests/platforms/Renesas_RZ_G2L.robot:280-302](), [scripts/single-node/rzg2l_openamp.resc:1-57]()

## Remoteproc Lifecycle Tests

The Linux remoteproc framework manages remote processor lifecycle: firmware loading, starting, stopping, and crash recovery.

### Diagram: Remoteproc State Machine

```mermaid
stateDiagram-v2
    [*] --> Offline: Initial State
    
    Offline --> Offline: echo firmware.elf ><br/>remoteproc0/firmware
    Note right of Offline: Select firmware
    
    Offline --> Running: echo start ><br/>remoteproc0/state
    Note right of Running: Load ELF to memory<br/>Configure MPU/MMU<br/>Release core from halt
    
    Running --> Offline: echo stop ><br/>remoteproc0/state
    Note right of Offline: Halt core<br/>Release resources
    
    Running --> Crashed: Firmware Exception
    Crashed --> Running: echo start ><br/>remoteproc0/state
    
    Running --> Running: Normal Operation<br/>(application running)
```

### ZynqMP Remoteproc Test

The `Should Start And Stop Remoteproc` test validates the complete lifecycle of managing a Cortex-R5F core from Linux.

**Test Implementation:**
```robot
Should Start And Stop Remoteproc
    ${linux_tester}  ${zephyr_tester}=  Create Linux Remoteproc Machine
    Boot Linux And Login                testerId=${linux_tester}
    
    # Load remoteproc kernel module and start demo
    Execute Linux Command               modprobe zynqmp_r5_remoteproc
    Execute Linux Command               mkdir /lib/firmware
    Execute Linux Command               cp /elfs/philosophers.elf /lib/firmware
    Execute Linux Command               echo philosophers.elf > /sys/class/remoteproc/remoteproc0/firmware
    Execute Linux Command               echo start > /sys/class/remoteproc/remoteproc0/state
    
    # Check if demo works correctly
    FOR  ${p}  IN RANGE  0  5
        Wait For Line On Uart   Philosopher ${p} ...STARVING...       testerId=${zephyr_tester}
        Wait For Line On Uart   Philosopher ${p} ...HOLDING ONE FORK  testerId=${zephyr_tester}
        Wait For Line On Uart   Philosopher ${p} ...EATING...         testerId=${zephyr_tester}
        Wait For Line On Uart   Philosopher ${p} ...DROPPED ONE FORK  testerId=${zephyr_tester}
        Wait For Line On Uart   Philosopher ${p} ...THINKING...       testerId=${zephyr_tester}
    END
    
    # Stop demo
    Execute Linux Command               echo stop > /sys/class/remoteproc/remoteproc0/state
    Sleep                               1s
    ${is_halted}=  Execute Command      rpu0 IsHalted
    Should Contain                      ${is_halted}    True
```
From [tests/platforms/zynqmp.robot:584-609]()

**Key Verification Steps:**

1. **Firmware Selection**: Write filename to `remoteproc0/firmware` sysfs entry
2. **Core Start**: Write "start" to `remoteproc0/state` triggers:
   - ELF loading to shared memory
   - MPU/MMU configuration
   - Core release from halted state
3. **Application Execution**: Monitor secondary UART for application output
4. **Core Stop**: Write "stop" to `remoteproc0/state`
5. **Halted Verification**: Direct Renode command `rpu0 IsHalted` confirms core stopped

**Platform Configuration Requirements:**

The remoteproc test requires special device tree and peripheral registration:
```
$dtb?= @...zynq-us_plus--sm-k26-revA-remoteproc.dtb...

macro reset
"""
    ...
    # Register ttc0 to rpu0 because it is used by philosophers sample
    ipi.platformManagementUnit RegisterPeripheral rpu0 ttc0
    ...
"""
```
From [scripts/single-node/zynqmp_remoteproc.resc:16-34]()

The `platformManagementUnit` peripheral (`ZynqMP_PlatformManagementUnit` class) simulates the PMU firmware that manages power domains and core lifecycle in real ZynqMP hardware.

**Sources:** [tests/platforms/zynqmp.robot:584-609](), [scripts/single-node/zynqmp_remoteproc.resc:1-48](), [platforms/cpus/zynqmp.repl:219-222]()

## MHU (Message Handling Unit) Direct Communication Tests

MHU provides hardware-based mailbox communication without requiring a full OpenAMP or remoteproc stack. Tests verify direct register-level message passing.

### Diagram: MHU Communication Architecture

```mermaid
graph TB
    subgraph "Cortex-A55 (Linux Side)"
        A55["cpu0 (Cortex-A55)"]
        A55_MHU_Base["MHU Base: 0x010400000"]
        MSG_INT_SET["MSG_INT_SETn Register<br/>(Trigger Interrupt)<br/>Offset: channel*0x20 + 0x4"]
    end
    
    subgraph "Shared Memory Region"
        SHMEM["__mhu_shmem_start<br/>(Symbol from ELF)"]
        CH0["Channel 0: 8 bytes<br/>(4B TX, 4B RX)"]
        CH1["Channel 1: 8 bytes<br/>(4B TX, 4B RX)"]
        CHn["Channel N: 8 bytes<br/>(4B TX, 4B RX)"]
    end
    
    subgraph "Cortex-M33 (Firmware Side)"
        M33["cpu_m33 (Cortex-M33)"]
        M33_IRQ["MHU IRQ Handler"]
        SeggerRTT["Segger RTT Console<br/>(sysbus.segger_rtt)"]
    end
    
    A55 --> A55_MHU_Base
    A55_MHU_Base --> MSG_INT_SET
    
    A55 --> SHMEM
    M33 --> SHMEM
    
    SHMEM --> CH0
    SHMEM --> CH1
    SHMEM --> CHn
    
    MSG_INT_SET -.->|"Trigger IRQ"| M33_IRQ
    M33_IRQ --> M33
    M33 --> SeggerRTT
```

### Renesas RZ/G2L MHU Test

The `Should Communicate Between Cores Using MHU` test demonstrates direct hardware-level messaging:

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
From [tests/platforms/Renesas_RZ_G2L.robot:214-228]()

**Memory Layout Calculation:**

1. **Shared Memory Base**: Obtained from ELF symbol `__mhu_shmem_start`
2. **Channel Data Offset**: `base + channel * 8 + 4` (4 bytes for RX within 8-byte channel)
3. **IRQ Trigger Register**: `0x010400000 + channel * 0x20 + 0x4` (MSG_INT_SETn register)

**Test Sequence:**

1. Load firmware onto Cortex-M33 that initializes MHU
2. Query shared memory location from firmware ELF symbols
3. Write test data (0xAABBCCDD) to channel 1 receive buffer
4. Write 0x1 to MSG_INT_SET register to trigger MHU interrupt on M33
5. Verify M33 firmware reads data and logs to Segger RTT

**Why Direct Register Access?**

This test validates the MHU hardware model by:
- Testing memory-mapped register functionality
- Verifying interrupt delivery path
- Confirming shared memory visibility between cores
- Avoiding dependencies on complex software stacks

**Sources:** [tests/platforms/Renesas_RZ_G2L.robot:214-228]()

## Code Entity Mapping for Inter-Core Tests

### Diagram: Robot Keywords to Platform Components

```mermaid
graph LR
    subgraph "Robot Keywords"
        CreateLinuxRemoteproc["Create Linux Remoteproc Machine"]
        CreateLinuxOpenAMP["Create Linux OpenAMP Machine"]
        BootLinuxAndLogin["Boot Linux And Login"]
        ExecuteLinuxCommand["Execute Linux Command"]
    end
    
    subgraph "RESC Scripts"
        RemoteprocRESC["zynqmp_remoteproc.resc"]
        OpenAMPRESC["zynqmp_openamp.resc<br/>rzg2l_openamp.resc"]
        LinuxRESC["zynqmp_linux.resc"]
    end
    
    subgraph "Platform Definitions (REPL)"
        ZynqMPREPL["platforms/cpus/zynqmp.repl"]
        RZGREPL["platforms/cpus/renesas_rz_g2l.repl"]
        
        APUCluster["cluster0<br/>(apu0..apu3: Cortex-A53)"]
        RPUCluster["cluster1<br/>(rpu0, rpu1: Cortex-R5F)"]
        IPI["ipi: ZynqMP_IPI"]
        PMU["platformManagementUnit:<br/>ZynqMP_PlatformManagementUnit"]
        
        A55Cluster["cluster<br/>(cpu0, cpu1: Cortex-A55)"]
        M33Core["cpu_m33: Cortex-M33"]
        MHU["mhu: MHU peripheral"]
    end
    
    subgraph "Terminal Testers"
        LinuxUART["${LINUX_UART}<br/>(testerId=linux_tester)"]
        RPUUART["${ZEPHYR_UART}<br/>(testerId=zephyr_tester)"]
        OpenAMPUART["${OPENAMP_UART}<br/>(testerId=openamp_tester)"]
    end
    
    CreateLinuxRemoteproc --> RemoteprocRESC
    CreateLinuxOpenAMP --> OpenAMPRESC
    
    RemoteprocRESC --> ZynqMPREPL
    OpenAMPRESC --> ZynqMPREPL
    OpenAMPRESC --> RZGREPL
    LinuxRESC --> ZynqMPREPL
    
    ZynqMPREPL --> APUCluster
    ZynqMPREPL --> RPUCluster
    ZynqMPREPL --> IPI
    ZynqMPREPL --> PMU
    
    RZGREPL --> A55Cluster
    RZGREPL --> M33Core
    RZGREPL --> MHU
    
    CreateLinuxRemoteproc --> LinuxUART
    CreateLinuxRemoteproc --> RPUUART
    CreateLinuxOpenAMP --> LinuxUART
    CreateLinuxOpenAMP --> OpenAMPUART
    
    BootLinuxAndLogin --> LinuxUART
    ExecuteLinuxCommand --> LinuxUART
```

**Class and File References:**

| Component | Class/File | Purpose |
|-----------|------------|---------|
| **ZynqMP IPI** | `Miscellaneous.ZynqMP_IPI` at `sysbus 0xff300000` | Inter-processor interrupt controller |
| **ZynqMP PMU** | `Miscellaneous.ZynqMP_PlatformManagementUnit` | Simulates PMU firmware for core lifecycle |
| **ZynqMP APU Cores** | `CPU.ARMv8A @ cluster0` (cpuType: "cortex-a53") | Application processing units |
| **ZynqMP RPU Cores** | `CPU.ARMv7R @ cluster1` (cpuType: "cortex-r5f") | Real-time processing units |
| **RZ/G2L A55 Cores** | `CPU.ARMv8A @ cluster` | Application cores |
| **RZ/G2L M33 Core** | `CPU.ARMv8M @ cluster` (cpuType: "cortex-m33") | Real-time co-processor |

**Sources:** [platforms/cpus/zynqmp.repl:1-430](), [tests/platforms/zynqmp.robot:34-52](), [scripts/single-node/zynqmp_remoteproc.resc:1-48]()

## Writing New Inter-Core Communication Tests

### Best Practices

**1. Use Serial Execution Mode**

Required for accurate inter-core synchronization:
```robot
Execute Command    machine SetSerialExecution True
```
Without this, timing-dependent communication may behave non-deterministically.

**2. Create Separate Terminal Testers**

Monitor each core independently:
```robot
${linux_tester}  ${rpu_tester}=    Create Linux OpenAMP Machine
Wait For Line On Uart    Boot message    testerId=${linux_tester}
Wait For Line On Uart    Firmware init   testerId=${rpu_tester}
```

**3. Handle Long Boot Times**

Linux boot and firmware initialization can be slow:
```robot
Wait For Prompt On Uart    buildroot login:    timeout=900    # 15 minutes
```
Consider using `defaultPauseEmulation=false` for long-running transfers.

**4. Verify Core State with Direct Commands**

Don't rely solely on UART output:
```robot
${is_halted}=    Execute Command    rpu0 IsHalted
Should Contain   ${is_halted}       True
```

**5. Use Symbol Resolution for Memory Addresses**

Query addresses from ELF files rather than hardcoding:
```robot
${addr}=    Execute Command    sysbus GetSymbolAddress "__mhu_shmem_start" cpu_m33
${addr}=    Strip String       ${addr}
```

**6. Platform-Specific Device Trees**

Ensure the device tree matches the communication mechanism:
- Standard Linux: `zynq-us_plus--sm-k26-revA.dtb`
- Remoteproc: `zynq-us_plus--sm-k26-revA-remoteproc.dtb`
- OpenAMP: `zynqmp--sm-k26-revA-openamp.dtb`

### Common Test Pattern Template

```robot
Should Test Inter-Core Communication
    # 1. Setup multi-core machine
    ${linux_tester}  ${rpu_tester}=    Create Platform Machine
    
    # 2. Boot Linux on primary core
    Boot Linux And Login    testerId=${linux_tester}
    
    # 3. Load necessary kernel modules
    Execute Linux Command    modprobe driver_name    testerId=${linux_tester}
    
    # 4. Configure and start remote processor
    Execute Linux Command    echo firmware.elf > /sys/class/remoteproc/remoteproc0/firmware
    Execute Linux Command    echo start > /sys/class/remoteproc/remoteproc0/state
    
    # 5. Start communication application
    Execute Linux Command Non Blocking    ./test_app    testerId=${linux_tester}
    
    # 6. Verify bidirectional communication
    FOR  ${i}  IN RANGE  0  N
        Wait For Line On Uart    Send: ${i}        testerId=${linux_tester}
        Wait For Line On Uart    Received: ${i}    testerId=${linux_tester}
    END
    
    # 7. Verify final status
    Wait For Line On Uart    Test PASSED    testerId=${linux_tester}
    
    # 8. Cleanup (stop remote processor)
    Execute Linux Command    echo stop > /sys/class/remoteproc/remoteproc0/state
```

### Debugging Tips

**1. Enable Analyzers**

Show UART output in separate windows:
```
Execute Command    showAnalyzer uart0
Execute Command    showAnalyzer uart1
```

**2. Enable Detailed Logging**

Monitor specific peripherals:
```
Execute Command    logLevel 0 ipi
Execute Command    logLevel 0 platformManagementUnit
```

**3. Inspect Shared Memory**

Read memory regions during test execution:
```robot
${value}=    Execute Command    sysbus ReadDoubleWord 0x10000 cpu=rpu0
Log          Shared memory value: ${value}
```

**4. Check Core Program Counters**

Verify cores are executing:
```robot
${pc}=    Execute Command    rpu0 PC
Log       RPU0 Program Counter: ${pc}
```

**5. Dump Core Registers**

For debugging hangs or exceptions:
```
Execute Command    rpu0 LogFunctionNames true
Execute Command    rpu0 CreateExecutionTracing "trace" PC
```

**Sources:** [tests/platforms/zynqmp.robot:1-660](), [tests/platforms/Renesas_RZ_G2L.robot:1-303]()

## Summary

Inter-core communication tests validate critical functionality in heterogeneous multi-core SoCs:

- **OpenAMP tests** verify RPMsg protocol implementation and payload transfer across 471 incrementing message sizes
- **Remoteproc tests** validate Linux kernel's ability to manage remote processor lifecycle (load, start, stop, monitor)
- **MHU tests** confirm hardware mailbox operation at register level without software framework dependencies

All tests require:
- Serial execution mode (`machine SetSerialExecution True`)
- Multiple terminal testers (one per core/UART)
- Platform-specific device trees and firmware
- Patient timeout values for Linux boot (up to 900 seconds)

These tests ensure Renode accurately models the complex synchronization and memory sharing required for real-world heterogeneous multi-processing applications.

---

