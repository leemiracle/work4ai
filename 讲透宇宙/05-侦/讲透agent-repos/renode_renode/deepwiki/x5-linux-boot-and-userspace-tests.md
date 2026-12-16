<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Linux Boot and Userspace Tests · fetched 2026-11-19 -->

# Linux Boot and Userspace Tests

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

This page documents test patterns for verifying Linux boot sequences and userspace application functionality in Renode. These tests validate complete system behavior from firmware initialization through kernel boot to userspace execution, ensuring that emulated platforms can successfully run Linux distributions and execute user applications.

For testing RTOS and bare-metal applications, see [RTOS and Bare-Metal Tests](#4.3.2). For multi-core communication testing, see [Inter-Core Communication Tests](#4.3.3). For general Robot Framework integration details, see [Robot Framework Integration](#4.2).

**Sources:** [tests/platforms/zynqmp.robot:1-664](), [tests/platforms/Renesas_RZ_G2L.robot:1-302]()

---

## Multi-Stage Boot Architecture

Linux systems on embedded platforms typically boot through multiple firmware stages before reaching userspace. Understanding this architecture is essential for writing comprehensive boot tests.

### Boot Stage Flow

```mermaid
sequenceDiagram
    participant Test as Robot Test Case
    participant Machine as Machine Instance
    participant ATF as ARM Trusted Firmware
    participant UBoot as U-Boot Bootloader
    participant Kernel as Linux Kernel
    participant Init as Init System
    participant User as Userspace Shell
    
    Test->>Machine: Create Machine<br/>(Load REPL, Load Binaries)
    Test->>Machine: Start Emulation
    
    Machine->>ATF: Execute BL31<br/>@ 0x1000000
    ATF-->>Test: NOTICE: BL31: v2.9
    
    ATF->>UBoot: Jump to U-Boot<br/>@ 0x8000000
    UBoot-->>Test: U-Boot 2023.01
    
    UBoot->>Kernel: Starting kernel ...
    Kernel->>Kernel: Decompress & Initialize
    Kernel-->>Test: Booting Linux on physical CPU
    Kernel-->>Test: SMP: Total of 4 processors activated
    
    Kernel->>Init: Start /sbin/init
    Init-->>Test: buildroot login:
    
    Test->>User: Write "root"
    User-->>Test: Prompt: #
    
    Test->>User: Execute Command "uname"
    User-->>Test: Linux
```

**Boot Stages:**

| Stage | Component | Address Range | Verification Pattern |
|-------|-----------|---------------|---------------------|
| BL31 | ARM Trusted Firmware | 0x1000000 | Wait for version string |
| U-Boot | Bootloader | 0x8000000 | Wait for prompt or "Starting kernel" |
| Kernel | Linux Image | 0x10000000 | Wait for "Booting Linux", SMP messages |
| Rootfs | Initramfs/Ext2 | 0x20000000 | Wait for login prompt |
| Userspace | Shell | N/A | Interact via commands |

**Sources:** [scripts/single-node/zynqmp_linux.resc:23-43](), [scripts/single-node/rzg2l_linux.resc:23-56]()

---

## Machine Creation and Configuration

### ZynqMP Linux Machine Setup

The `Create Linux Machine` keyword demonstrates the standard pattern for initializing a Linux-capable platform:

```mermaid
graph TB
    keyword["Create Linux Machine"]
    
    keyword --> include["Execute Command:<br/>include @scripts/single-node/zynqmp_linux.resc"]
    keyword --> serial["Execute Command:<br/>machine SetSerialExecution True"]
    keyword --> tester["Create Terminal Tester:<br/>sysbus.uart1"]
    
    include --> repl["Load Platform Description:<br/>zynqmp.repl"]
    include --> binaries["Load Binaries:<br/>ATF, U-Boot, Kernel, Rootfs"]
    include --> symbols["Load Debug Symbols:<br/>u-boot.elf, vmlinux"]
    
    repl --> cpu["4x Cortex-A53 CPUs<br/>2x Cortex-R5F CPUs"]
    repl --> peripherals["UART, I2C, GPIO, GEM, RTC"]
    
    binaries --> memory["Memory Layout:<br/>ATF@0x1000000<br/>U-Boot@0x8000000<br/>Kernel@0x10000000<br/>Rootfs@0x20000000"]
```

**Implementation:**

```robot
Create Linux Machine
    Execute Command                 include @scripts/single-node/zynqmp_linux.resc
    Execute Command                 machine SetSerialExecution True
    ${linux_tester}=                Create Terminal Tester          ${LINUX_UART}  defaultPauseEmulation=true
```

The `.resc` script encapsulates the complete machine setup in a `reset` macro:

**Sources:** [tests/platforms/zynqmp.robot:35-38](), [scripts/single-node/zynqmp_linux.resc:23-43](), [platforms/cpus/zynqmp.repl:1-430]()

### Binary Loading Configuration

The reset macro defines the complete memory layout and initialization sequence:

```robot
macro reset
"""
    apu0 PC 0x1000000
    cluster0 ForEach IsHalted true
    apu0 IsHalted false
    cluster1 ForEach IsHalted true

    sysbus LoadELF    $atf_elf cpu=apu0
    sysbus LoadFdt    $dtb    0x100000   $bootargs false
    sysbus LoadBinary $uboot  0x8000000
    sysbus LoadBinary $linux  0x10000000
    sysbus LoadBinary $rootfs 0x20000000

    sysbus LoadSymbolsFrom $uboot_elf
    sysbus LoadSymbolsFrom $linux_elf
"""
```

**Key Parameters:**
- **SetSerialExecution**: Ensures deterministic execution for multi-core systems
- **defaultPauseEmulation**: Pauses emulation while waiting for UART output (reduces test time)
- **bootargs**: Kernel command line passed via device tree

**Sources:** [scripts/single-node/zynqmp_linux.resc:23-43](), [scripts/single-node/rzg2l_linux.resc:23-56]()

---

## Boot Verification Keywords

### Boot U-Boot And Launch Linux

This keyword verifies the U-Boot stage completes successfully and transitions to kernel:

```robot
Boot U-Boot And Launch Linux
    Wait For Line On Uart           U-Boot 2023.01
    Wait For Line On Uart           Starting kernel ...
```

**Purpose:** Confirms U-Boot executes and successfully launches the Linux kernel without manual intervention.

**Sources:** [tests/platforms/zynqmp.robot:73-75]()

### Boot Linux And Login

This keyword performs comprehensive verification of the Linux boot process:

```mermaid
graph LR
    start["Boot Linux And Login"] --> gic["Verify GIC Interface<br/>NOT Enabled"]
    gic --> smp["Wait for SMP:<br/>Total of N processors"]
    smp --> el["Verify Exception Level:<br/>All CPUs at EL2"]
    el --> login["Wait for Login Prompt"]
    login --> auth["Send Username:<br/>root"]
    auth --> prompt["Wait for Shell Prompt:<br/>#"]
```

**Implementation:**

```robot
Boot Linux And Login
    [Arguments]                     ${testerId}=0  ${smp_count}=4
    # Verify GIC system register interface is not enabled
    Wait For Line On Uart           Booting Linux on physical CPU           testerId=${testerId}
    Should Not Be On Uart           GIC system register CPU interface       testerId=${testerId}  timeout=2
    
    # Verify SMP initialization
    Wait For Line On Uart           SMP: Total of ${smp_count} processors activated  testerId=${testerId}  timeout=0
    Wait For Line On Uart           CPU: All CPU(s) started at EL2                   testerId=${testerId}  timeout=0
    
    # Login
    Wait For Prompt On Uart         buildroot login:                                 testerId=${testerId}  timeout=50
    Write Line To Uart              root                                             testerId=${testerId}
    Wait For Prompt On Uart         ${LINUX_PROMPT}                                  testerId=${testerId}
```

**Key Verifications:**
1. **GIC System Register Interface**: Ensures proper interrupt controller configuration [79-86]()
2. **SMP Activation**: Confirms multi-core processor startup [88]()
3. **Exception Level**: Verifies CPUs start at EL2 (hypervisor mode) [89]()
4. **Login Sequence**: Validates userspace is accessible [90-92]()

**Sources:** [tests/platforms/zynqmp.robot:77-92]()

---

## Userspace Command Execution

### Execute Linux Command Keyword

The standard pattern for executing commands with exit code verification:

```robot
Execute Linux Command
    [Arguments]                     ${command}  ${testerId}=0  ${timeout}=5
    Write Line To Uart              ${command}                              testerId=${testerId}
    Wait For Prompt On Uart         ${LINUX_PROMPT}                         testerId=${testerId}  timeout=${timeout}
    Check Exit Code                 testerId=${testerId}

Check Exit Code
    [Arguments]                     ${testerId}=0
    Write Line To Uart              echo $?                                 testerId=${testerId}
    Wait For Line On Uart           0                                       testerId=${testerId}
    Wait For Prompt On Uart         ${LINUX_PROMPT}                         testerId=${testerId}
```

**Usage Pattern:**

```robot
Execute Linux Command           modprobe zynqmp_r5_remoteproc
Execute Linux Command           mkdir /lib/firmware
Execute Linux Command           echo start > /sys/class/remoteproc/remoteproc0/state
```

This pattern automatically verifies successful execution by checking the exit code (`$?`).

**Sources:** [tests/platforms/zynqmp.robot:94-104](), [tests/platforms/Renesas_RZ_G2L.robot:54-57]()

### Non-Blocking Command Execution

For long-running or background processes:

```robot
Execute Linux Command Non Blocking
    [Arguments]                     ${command}  ${testerId}=0
    Write Line To Uart              ${command}                              testerId=${testerId}
```

**Use Cases:**
- Starting daemons or services
- Running tests that produce continuous output
- Background processes that don't exit immediately

**Example:**

```robot
Execute Linux Command Non Blocking      ./echo_test
Wait For Line On Uart                   Echo Test Round 0
```

**Sources:** [tests/platforms/zynqmp.robot:106-108](), [tests/platforms/zynqmp.robot:618-627]()

---

## Complete Boot Test Example

### Basic Linux Boot Verification

```mermaid
graph TB
    start["Test: Should Boot And Login"]
    start --> create["Create Linux Machine"]
    create --> boot["Boot U-Boot And Launch Linux"]
    boot --> login["Boot Linux And Login"]
    login --> verify["Verify CPU Count:<br/>nproc"]
    verify --> provide["Provide 'linux-shell'<br/>for dependent tests"]
    
    create --> uart["Monitor UART:<br/>sysbus.uart1"]
    boot --> uboot_msg["U-Boot 2023.01"]
    boot --> kernel_msg["Starting kernel ..."]
    login --> smp_msg["SMP: Total of 4 processors"]
    login --> prompt["Prompt: #"]
    verify --> output["Output: 4"]
```

**Test Case:**

```robot
Should Boot And Login
    Create Linux Machine

    Boot U-Boot And Launch Linux
    Boot Linux And Login

    # Check if we see the other CPUs
    Write Line To Uart              nproc
    Wait For Line On Uart           4

    Provides                        linux-shell
```

This test establishes a baseline Linux environment and provides it as a dependency for subsequent tests using the `Provides` keyword.

**Sources:** [tests/platforms/zynqmp.robot:115-125]()

---

## Peripheral Interaction Tests

### I2C Device Communication

Tests demonstrate interacting with I2C peripherals from Linux userspace:

```mermaid
graph TB
    test["Test: I2C Communication"]
    test --> create["Create Machine +<br/>Load EchoI2CDevice"]
    create --> boot["Boot and Login"]
    boot --> suppress["Suppress Kernel Messages:<br/>echo 0 > /proc/sys/kernel/printk"]
    suppress --> detect["Detect Devices:<br/>i2cdetect -yar 1"]
    detect --> transfer["Transfer Data:<br/>i2ctransfer w3@0x10 r2"]
    transfer --> verify["Verify Echo Response"]
```

**Implementation:**

```robot
Should Communicate With I2C Echo Peripheral
    Create Linux Machine
    Execute Command                 machine LoadPlatformDescriptionFromString "i2cEcho: Mocks.EchoI2CDevice @ i2c1 ${I2C_ECHO_ADDRESS}"

    Boot U-Boot And Launch Linux
    Boot Linux And Login

    Execute Linux Command           echo 0 > /proc/sys/kernel/printk

    Write Line To Uart              i2ctransfer -ya 1 w3@${I2C_ECHO_ADDRESS} 0x01 0x23 0x45 r2
    Wait For Line On Uart           0x01 0x23
    Wait For Prompt On Uart         ${LINUX_PROMPT}
    Check Exit Code
```

**Key Aspects:**
- Dynamic peripheral loading via `LoadPlatformDescriptionFromString`
- Kernel message suppression for cleaner test output
- Verification of bidirectional I2C communication

**Sources:** [tests/platforms/zynqmp.robot:165-180]()

### GPIO and LED Control

Testing GPIO subsystem interaction:

```robot
Should Display Output on GPIO
    Create Linux Machine

    Execute Command                 machine LoadPlatformDescriptionFromString "gpio: { 7 -> heartbeat@0 }; heartbeat: Miscellaneous.LED @ gpio 7"
    Create LED Tester               sysbus.gpio.heartbeat  defaultTimeout=2

    Boot U-Boot And Launch Linux
    Boot Linux And Login

    Execute Linux Command           echo 0 > /proc/sys/kernel/printk

    Write Line To Uart              echo none > /sys/class/leds/heartbeat/trigger
    Write Line To Uart              echo 1 > /sys/class/leds/heartbeat/brightness
    Assert LED State                true
    Write Line To Uart              echo 0 > /sys/class/leds/heartbeat/brightness
    Assert LED State                false
```

This test verifies:
1. Linux LED subsystem (`/sys/class/leds/`) functionality
2. GPIO driver operation
3. Physical state changes in emulated hardware

**Sources:** [tests/platforms/zynqmp.robot:249-265]()

---

## Advanced Testing Patterns

### 32-bit Userspace on 64-bit Kernel

ZynqMP supports testing mixed-mode execution:

```mermaid
graph TB
    test["Test: 32-bit Userspace<br/>on 64-bit Kernel"]
    test --> setup["Boot with 32-bit Rootfs<br/>nr_cpus=1"]
    setup --> exec["Execute i2ctransfer<br/>(32-bit binary)"]
    exec --> log["Capture TB Log<br/>from APU0"]
    log --> verify_eret["Verify A64 Instructions:<br/>eret (kernel)"]
    verify_eret --> verify_a32["Verify A32 Instructions:<br/>cmp (userspace)"]
    verify_a32 --> verify_t32["Verify T32 Instructions:<br/>rev (userspace)"]
    verify_t32 --> check_kernel["Verify Kernel:<br/>uname -m = aarch64"]
    check_kernel --> check_bins["Verify Binaries:<br/>EM_ARM = 0x28"]
```

**Log Verification:**

```robot
# Clear TB cache and capture execution log
Execute Command                 apu0 LogFile @${log}
Execute Command                 apu0 ClearTranslationCache
Write Line To Uart              i2ctransfer -ya 1 w3@${I2C_ECHO_ADDRESS} 0x01 0x23 0x45 r2
Execute Command                 apu0 LogFile null

# Verify instruction sets in log
${x}=                           Grep File  ${log}  d69f03e0 *eret
Should Not Be Empty             ${x}                            # A64 (kernel)

${x}=                           Grep File  ${log}  e3500000 *cmp*r0, #0
Should Not Be Empty             ${x}                            # A32 (userspace)

${x}=                           Grep File  ${log}  ba12 *rev*r2, r2
Should Not Be Empty             ${x}                            # T32 (userspace)
```

This test demonstrates:
- Mixed-mode execution (AArch64 kernel with AArch32 userspace)
- Translation block logging and analysis
- Binary format verification using ELF headers

**Sources:** [tests/platforms/zynqmp.robot:182-230]()

### Docker Container Execution

Testing Docker daemon and container execution:

```robot
Should Run Web Server In Docker
    Create Linux Docker Machine
    Boot Linux And Login

    # Wait for Docker daemon initialization
    Execute Linux Command                   until docker ps; do sleep 1; done                                   timeout=10
    Execute Linux Command                   docker load < /docker/webserver.tar
    Execute Linux Command                   docker run --name webserver -d -p 80:80 localhost/webserver

    Execute Linux Command Non Blocking      wget -O - http://localhost
    Wait For Line On Uart                   <html><body><h1>Hello, world!</h1></body></html>

    Execute Linux Command Non Blocking      docker logs webserver
    Wait For Line On Uart                   response:200
```

**Machine Configuration Differences:**

The Docker machine includes a VirtIO block device:

```robot
machine LoadPlatformDescriptionFromString 'virtio: Storage.VirtIOBlockDevice @ sysbus 0xfe400000 { IRQ->apuGic@32 }'
```

And loads a Docker image filesystem:

```robot
virtio LoadImage  $docker
```

**Sources:** [tests/platforms/zynqmp.robot:629-643](), [scripts/single-node/zynqmp_docker.resc:1-47]()

---

## Renesas RZ/G2L Platform Example

### Boot Sequence Differences

```mermaid
graph TB
    rzg2l["RZ/G2L Boot Sequence"]
    rzg2l --> cores["Core Configuration:<br/>cpu0: Cortex-A55 (Primary)<br/>cpu1: Cortex-A55 (Halted)<br/>cpu_m33: Cortex-M33 (Halted)"]
    
    cores --> atf["BL31 Load<br/>@ Cluster"]
    atf --> setup["BL2 Parameter Structure<br/>@ 0x20000000"]
    setup --> uboot["U-Boot @ 0x50000000"]
    uboot --> dtb["DTB @ 0x40000000"]
    dtb --> kernel["Kernel @ 0x51000000"]
    kernel --> rootfs["Rootfs @ 0x60000000"]
    
    setup --> type["Type: 0x1"]
    setup --> version["Version: 0x1"]
    setup --> pc["PC: 0x50000000"]
    setup --> spsr["SPSR: 0x3c9"]
```

**RZ/G2L-Specific Setup:**

```robot
macro reset
"""
    cpu_m33 IsHalted true
    cpu0 RNDRSupported true
    cpu1 IsHalted true

    emulation SetGlobalSerialExecution true

    sysbus LoadELF    $atf_elf cpu=cluster
    sysbus LoadBinary $uboot  0x50000000 cpu=cpu0
    sysbus LoadFdt    $dtb    0x40000000 "earlycon console=ttySC0,115200n8 root=/dev/ram0 rw initrd=0x60000000,64M" false context=cpu0
    sysbus LoadBinary $linux  0x51000000 cpu=cpu0
    sysbus LoadBinary $rootfs 0x60000000 cpu=cpu0

    # BL2 parameter structure for ATF
    cpu0 SetRegister 0 0x20000000
    sysbus WriteByte 0x20000058 0x1 cpu0
    sysbus WriteByte 0x20000059 0x1 cpu0
    sysbus WriteWord 0x2000005A 0x0 cpu0
    sysbus WriteDoubleWord 0x2000005C 0x1 cpu0
    sysbus WriteDoubleWord 0x20000060 0x50000000 cpu0
    sysbus WriteDoubleWord 0x20000068 0x3c9 cpu0
    sysbus WriteDoubleWord 0x2000007C 0x10000 cpu0
"""
```

**Key Differences:**
- Uses `SetGlobalSerialExecution` instead of per-machine setting
- Requires manual BL2 parameter structure initialization
- Different UART device (`scif0` vs `uart1`)
- Supports RNDR instruction for random number generation

**Sources:** [scripts/single-node/rzg2l_linux.resc:23-57](), [tests/platforms/Renesas_RZ_G2L.robot:246-270]()

### RZ/G2L Boot Test

```robot
Should Boot Linux
    Execute Command                 include @scripts/single-node/rzg2l_linux.resc
    Create Terminal Tester          sysbus.scif0  defaultPauseEmulation=true

    # Boot with ATF
    Wait For Line On Uart           NOTICE:  BL31: v2.9(release):v2.9

    # Boot with U-Boot
    Wait For Line On Uart           U-Boot 2024.10
    Wait For Prompt On Uart         Hit any key to stop autoboot:  2
    Write Line To Uart              ${EMPTY}
    Write Line To Uart              boot
    Wait For Line On Uart           Starting kernel ...

    # Boot Linux
    Wait For Line On Uart           Booting Linux on physical CPU 0x0000000000 [0x411fd050]
    Wait For Line On Uart           SMP: Total of 2 processors activated.
    Wait For Prompt On Uart         buildroot login:  timeout=140
    Write Line To Uart              root

    # Run command in userspace
    Wait For Prompt On Uart         \#
    Write Line To Uart              uname
    Wait For Line On Uart           Linux
```

**Notable Aspects:**
- Manual U-Boot interruption and boot command
- Longer timeout for login (140s vs 50s) due to slower emulation
- Different CPU identification in boot messages
- 2 processors activated (dual-core A55)

**Sources:** [tests/platforms/Renesas_RZ_G2L.robot:246-270]()

---

## Test Organization Best Practices

### Dependency Management with Provides/Requires

```mermaid
graph LR
    test1["Should Boot And Login<br/>Provides: linux-shell"]
    test2["Test Dirty Addresses Reduction<br/>Requires: linux-shell"]
    test3["Another Test<br/>Requires: linux-shell"]
    
    test1 --> test2
    test1 --> test3
    
    test1 -.->|Checkpoint Saved| state["Machine State"]
    test2 -.->|Checkpoint Restored| state
    test3 -.->|Checkpoint Restored| state
```

Tests can provide checkpoints that dependent tests can reuse:

```robot
Should Boot And Login
    Create Linux Machine
    Boot U-Boot And Launch Linux
    Boot Linux And Login
    Provides                        linux-shell

Test That Uses Booted System
    Requires                        linux-shell
    # Machine state is restored from the 'linux-shell' checkpoint
    Execute Linux Command           whoami
```

This pattern:
- Reduces test execution time by avoiding redundant boots
- Ensures consistent starting state for tests
- Enables modular test organization

**Sources:** [tests/platforms/zynqmp.robot:125](), [tests/platforms/zynqmp.robot:129]()

### Platform-Agnostic Test Patterns

Structure tests to be reusable across platforms:

```robot
*** Variables ***
${LINUX_UART}                                   sysbus.uart1
${LINUX_PROMPT}                                 \#${SPACE}

*** Keywords ***
Create Linux Machine
    Execute Command                 include @scripts/single-node/${PLATFORM}_linux.resc
    Execute Command                 machine SetSerialExecution True
    ${linux_tester}=                Create Terminal Tester          ${LINUX_UART}  defaultPauseEmulation=true

Boot Linux And Login
    [Arguments]                     ${testerId}=0  ${smp_count}=4
    # Generic boot sequence applicable to multiple platforms
    Wait For Line On Uart           Booting Linux on physical CPU           testerId=${testerId}
    Wait For Line On Uart           SMP: Total of ${smp_count} processors activated  testerId=${testerId}
    Wait For Prompt On Uart         buildroot login:                                 testerId=${testerId}
    Write Line To Uart              root                                             testerId=${testerId}
    Wait For Prompt On Uart         ${LINUX_PROMPT}                                  testerId=${testerId}
```

**Benefits:**
- Consistent test vocabulary across platforms
- Easier maintenance when updating test patterns
- Clear separation between platform-specific and generic logic

**Sources:** [tests/platforms/zynqmp.robot:5-11](), [tests/platforms/zynqmp.robot:35-92]()

---

## Summary

Linux boot and userspace tests in Renode validate complete system functionality from firmware through kernel to applications. Key patterns include:

1. **Multi-Stage Verification**: Test each boot stage (ATF → U-Boot → Kernel → Userspace) separately
2. **Command Execution Framework**: Use `Execute Linux Command` with automatic exit code verification
3. **State Checkpointing**: Use `Provides`/`Requires` to avoid redundant initialization
4. **Peripheral Integration**: Test hardware interaction through Linux drivers and sysfs
5. **Advanced Scenarios**: Validate complex configurations (Docker, mixed-mode execution, multi-core)

These patterns ensure comprehensive validation of emulated platforms running Linux systems.

**Sources:** [tests/platforms/zynqmp.robot:1-664](), [tests/platforms/Renesas_RZ_G2L.robot:1-302](), [scripts/single-node/zynqmp_linux.resc:1-44](), [scripts/single-node/rzg2l_linux.resc:1-58]()

---

