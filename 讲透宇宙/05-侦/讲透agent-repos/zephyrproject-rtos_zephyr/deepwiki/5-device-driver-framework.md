<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 5 Device Driver Framework · fetched 2026-11-19 -->

# Device Driver Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arm/core/cortex_m/cpu_idle.c](arch/arm/core/cortex_m/cpu_idle.c)
- [arch/arm/core/cortex_m/vector_table.h](arch/arm/core/cortex_m/vector_table.h)
- [arch/common/include/gen_offset.h](arch/common/include/gen_offset.h)
- [cmake/modules/unittest.cmake](cmake/modules/unittest.cmake)
- [doc/kernel/services/interrupts.rst](doc/kernel/services/interrupts.rst)
- [doc/services/pm/system.rst](doc/services/pm/system.rst)
- [doc/zephyr.doxyfile.in](doc/zephyr.doxyfile.in)
- [drivers/gpio/gpio_handlers.c](drivers/gpio/gpio_handlers.c)
- [drivers/i2c/CMakeLists.txt](drivers/i2c/CMakeLists.txt)
- [drivers/i2c/Kconfig](drivers/i2c/Kconfig)
- [drivers/i2c/Kconfig.ameba](drivers/i2c/Kconfig.ameba)
- [drivers/i2c/Kconfig.bcm2711](drivers/i2c/Kconfig.bcm2711)
- [drivers/i2c/i2c_ameba.c](drivers/i2c/i2c_ameba.c)
- [drivers/i2c/i2c_bcm2711.c](drivers/i2c/i2c_bcm2711.c)
- [drivers/i2c/i2c_common.c](drivers/i2c/i2c_common.c)
- [dts/bindings/i2c/brcm,bcm2711-i2c.yaml](dts/bindings/i2c/brcm,bcm2711-i2c.yaml)
- [include/zephyr/arch/arm/cortex_m/exception.h](include/zephyr/arch/arm/cortex_m/exception.h)
- [include/zephyr/arch/arm/irq.h](include/zephyr/arch/arm/irq.h)
- [include/zephyr/bluetooth/buf.h](include/zephyr/bluetooth/buf.h)
- [include/zephyr/drivers/dma.h](include/zephyr/drivers/dma.h)
- [include/zephyr/drivers/dma/sf32lb.h](include/zephyr/drivers/dma/sf32lb.h)
- [include/zephyr/drivers/gpio.h](include/zephyr/drivers/gpio.h)
- [include/zephyr/drivers/i2c.h](include/zephyr/drivers/i2c.h)
- [include/zephyr/drivers/sensor.h](include/zephyr/drivers/sensor.h)
- [include/zephyr/kernel.h](include/zephyr/kernel.h)
- [include/zephyr/pm/device.h](include/zephyr/pm/device.h)
- [include/zephyr/pm/device_runtime.h](include/zephyr/pm/device_runtime.h)
- [include/zephyr/pm/pm.h](include/zephyr/pm/pm.h)
- [include/zephyr/pm/policy.h](include/zephyr/pm/policy.h)
- [include/zephyr/toolchain.h](include/zephyr/toolchain.h)
- [include/zephyr/toolchain/llvm.h](include/zephyr/toolchain/llvm.h)
- [lib/heap/CMakeLists.txt](lib/heap/CMakeLists.txt)
- [lib/heap/Kconfig](lib/heap/Kconfig)
- [lib/heap/heap.c](lib/heap/heap.c)
- [lib/heap/heap.h](lib/heap/heap.h)
- [lib/heap/heap_constants.c](lib/heap/heap_constants.c)
- [lib/heap/heap_info.c](lib/heap/heap_info.c)
- [lib/heap/heap_validate.c](lib/heap/heap_validate.c)
- [lib/libc/common/source/stdlib/malloc.c](lib/libc/common/source/stdlib/malloc.c)
- [lib/libc/newlib/libc-hooks.c](lib/libc/newlib/libc-hooks.c)
- [samples/basic/sys_heap/sample.yaml](samples/basic/sys_heap/sample.yaml)
- [soc/nxp/kinetis/ke1xz/Kconfig](soc/nxp/kinetis/ke1xz/Kconfig)
- [soc/nxp/mcx/mcxa/Kconfig](soc/nxp/mcx/mcxa/Kconfig)
- [soc/nxp/mcx/mcxc/Kconfig](soc/nxp/mcx/mcxc/Kconfig)
- [soc/nxp/mcx/mcxn/Kconfig](soc/nxp/mcx/mcxn/Kconfig)
- [subsys/pm/Kconfig](subsys/pm/Kconfig)
- [subsys/pm/device_runtime.c](subsys/pm/device_runtime.c)
- [subsys/pm/pm.c](subsys/pm/pm.c)
- [subsys/pm/policy/policy_events.c](subsys/pm/policy/policy_events.c)
- [tests/cmake/constants_library/CMakeLists.txt](tests/cmake/constants_library/CMakeLists.txt)
- [tests/cmake/constants_library/prj.conf](tests/cmake/constants_library/prj.conf)
- [tests/cmake/constants_library/src/constants_a.c](tests/cmake/constants_library/src/constants_a.c)
- [tests/cmake/constants_library/src/constants_b.c](tests/cmake/constants_library/src/constants_b.c)
- [tests/cmake/constants_library/src/constants_c.c](tests/cmake/constants_library/src/constants_c.c)
- [tests/cmake/constants_library/src/constants_d.c](tests/cmake/constants_library/src/constants_d.c)
- [tests/cmake/constants_library/src/main.c](tests/cmake/constants_library/src/main.c)
- [tests/cmake/constants_library/testcase.yaml](tests/cmake/constants_library/testcase.yaml)
- [tests/lib/heap/testcase.yaml](tests/lib/heap/testcase.yaml)
- [tests/lib/heap_align/src/main.c](tests/lib/heap_align/src/main.c)
- [tests/lib/heap_align/testcase.yaml](tests/lib/heap_align/testcase.yaml)
- [tests/lib/heap_min/testcase.yaml](tests/lib/heap_min/testcase.yaml)
- [tests/subsys/pm/power_mgmt/Kconfig](tests/subsys/pm/power_mgmt/Kconfig)
- [tests/subsys/pm/power_mgmt/src/main.c](tests/subsys/pm/power_mgmt/src/main.c)

</details>



## Purpose and Scope

This page documents the core driver infrastructure in Zephyr RTOS, including the device registration system, driver API patterns, and integration with subsystems like clock control, power management, and DMA. The framework provides a standardized mechanism for hardware abstraction across diverse SoCs and peripherals.

For information about specific peripheral driver implementations (UART, I2C, SPI, ADC, etc.), see [Peripheral Drivers](#6). For clock tree management and PLL configuration, see [Clock Control Subsystem](#5.2). For device runtime power management, see [Power Management Integration](#5.3). For DMA channel allocation and scatter-gather transfers, see [DMA and Interrupt Handling](#5.4).

---

## Core Driver Architecture

The Zephyr driver framework is built on a hierarchical device model where each driver instance is represented by a `struct device` containing configuration data (`dev->config`), runtime data (`dev->data`), and an API structure (`dev->api`). Drivers are registered at compile-time using the `DEVICE_DEFINE` macro, which specifies initialization priority, dependencies, and lifecycle callbacks.

### Device Registration and Initialization

Drivers are instantiated through device tree (DTS) nodes with compatible strings (e.g., `st,stm32-i2c`, `bflb,bl602-i2c`). The build system generates device instances with the following lifecycle:

1.  **Configuration Phase**: Device tree bindings validate properties and generate compile-time constants.
2.  **Initialization**: `DEVICE_DEFINE` macro registers the device with specified priority level.
3.  **Runtime**: Driver callbacks handle open/close/control operations.

The initialization priority for drivers like I2C is typically set via Kconfig symbols such as `CONFIG_I2C_INIT_PRIORITY`, which defaults to `KERNEL_INIT_PRIORITY_DEVICE` [drivers/i2c/Kconfig:206-210]().

Sources: [drivers/i2c/Kconfig:206-210](), [include/zephyr/kernel.h:1-45]()

### Device API Pattern

Drivers expose functionality through API structures containing function pointers. For example, the I2C driver implements `struct i2c_driver_api` with callbacks like `configure`, `transfer`, and optionally `recover_bus`. The application calls generic driver functions (e.g., `i2c_transfer()`) which dispatch to the driver-specific implementation via the API structure.

This pattern enables:
*   **Polymorphism**: Multiple driver implementations for the same interface (e.g., STM32 vs. NXP I2C).
*   **Compile-time selection**: Only linked drivers are included in the binary.
*   **Asynchronous Support**: Some APIs like I2C support RTIO-based asynchronous operations [drivers/i2c/Kconfig:102-109]().

Sources: [drivers/i2c/Kconfig:102-109](), [include/zephyr/drivers/i2c.h:1-50]()

---

## Driver Lifecycle and State Management

### Initialization Priority System

Zephyr uses a multi-level initialization system to ensure dependencies are satisfied:

| Priority Level | Purpose | Examples |
| :--- | :--- | :--- |
| `PRE_KERNEL_1` | Core kernel infrastructure | MMU, interrupt controller, clock control |
| `PRE_KERNEL_2` | Essential peripherals | UART for logging, timer for scheduling |
| `POST_KERNEL` | General-purpose drivers | GPIO, I2C, SPI |
| `APPLICATION` | User-level code | Application tasks, services |

Drivers within the same level are ordered by a numeric priority. For instance, I2C drivers use `CONFIG_I2C_INIT_PRIORITY` [drivers/i2c/Kconfig:206-210]().

### Device State Transitions

The framework tracks the readiness of a device. The `device_is_ready()` function checks if a device has completed initialization before use. This is critical for preventing race conditions where a thread (e.g., a `K_COOP_THREAD` or `K_PREEMPT_THREAD` [include/zephyr/kernel.h:91-95]()) attempts to use a peripheral before its driver is fully up.

Sources: [drivers/i2c/Kconfig:206-210](), [include/zephyr/kernel.h:91-95]()

---

## Clock Control Integration

The clock control subsystem manages peripheral clock enables, clock tree configuration, and runtime clock switching. Drivers request clock control through standardized APIs to ensure low-power operation and correct frequency scaling.

For details, see [Clock Control Subsystem](#5.2).

---

## Power Management Integration

Device runtime power management (PM) allows drivers to suspend/resume peripherals based on system policy. The PM subsystem tracks device usage and applies power states to reduce energy consumption.

### Device PM Callbacks

Drivers implement PM callbacks in the `struct pm_device_ops`. The system provides notifiers via `struct pm_notifier` [include/zephyr/pm/pm.h:56-85]() to alert the application or other subsystems when entering or exiting power states like `PM_STATE_ACTIVE` [include/zephyr/pm/pm.h:44-48]().

### Power Domains and Policy

The PM policy can force specific power states using `pm_state_force()` [include/zephyr/pm/pm.h:100-100](). For devices requiring complex state management, `pm_system_resume()` [include/zephyr/pm/pm.h:153-153]() handles the notification of exit from kernel idling.

For details, see [Power Management Integration](#5.3).

Sources: [include/zephyr/pm/pm.h:56-85](), [include/zephyr/pm/pm.h:100-100](), [include/zephyr/pm/pm.h:153-153]()

---

## DMA and Interrupt Handling

### DMA Integration

Drivers using DMA (Direct Memory Access) configure channels through the DMA subsystem. This is common for high-throughput peripherals like I2S audio or high-speed SPI. Some drivers, like I2C, include optional RTIO support which can leverage DMA for background transfers [drivers/i2c/Kconfig:102-109]().

### Interrupt Handling

Drivers register interrupt handlers to respond to hardware events. The kernel provides APIs to manage execution contexts, distinguishing between `K_ISR`, `K_COOP_THREAD`, and `K_PREEMPT_THREAD` [include/zephyr/kernel.h:91-95]().

For details, see [DMA and Interrupt Handling](#5.4).

Sources: [drivers/i2c/Kconfig:102-109](), [include/zephyr/kernel.h:91-95]()

---

## Driver Architecture Diagram

This diagram illustrates how application calls are dispatched through the generic API to specific driver implementations and their associated data structures.

Title: Driver Dispatch and Entity Association
```mermaid
graph TB
    subgraph "Application Space"
        APP["Application Code"]
    end
    
    subgraph "Code Entity Space: Generic API"
        I2C_API_FUNC["i2c_transfer()"]
        SENSE_API_FUNC["sensor_sample_fetch()"]
    end
    
    subgraph "Code Entity Space: Device Instances"
        I2C_DEV["struct device (I2C_0)"]
        SENSE_DEV["struct device (SENSOR_X)"]
    end
    
    subgraph "Driver Implementation Space"
        I2C_IMPL["i2c_stm32.c / i2c_ameba.c"]
        SENSE_IMPL["sensor_driver_api"]
    end

    APP --> I2C_API_FUNC
    APP --> SENSE_API_FUNC
    I2C_API_FUNC --> I2C_DEV
    SENSE_API_FUNC --> SENSE_DEV
    I2C_DEV --> I2C_IMPL
    SENSE_DEV --> SENSE_IMPL
```
Sources: [include/zephyr/drivers/i2c.h:1-50](), [include/zephyr/drivers/sensor.h:55-60]()

---

## Device Tree to Driver Mapping

This diagram bridges the hardware description in Devicetree to the runtime `struct device` entities in the C code.

Title: Devicetree to C-Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space (DTS)"
        DTS_NODE["i2c@40003000 {<br/>compatible = 'st,stm32-i2c';<br/>status = 'okay';<br/>};"]
    end
    
    subgraph "Build System Space"
        GEN_MACRO["DT_DRV_COMPAT"]
    end
    
    subgraph "Code Entity Space (C)"
        DEV_DEF["DEVICE_DT_INST_DEFINE()"]
        STR_DEV["struct device"]
        STR_DATA["struct i2c_stm32_data"]
    end
    
    DTS_NODE --> GEN_MACRO
    GEN_MACRO --> DEV_DEF
    DEV_DEF --> STR_DEV
    STR_DEV --> STR_DATA
```
Sources: [drivers/i2c/i2c_ameba.c:1-50](), [drivers/i2c/i2c_common.c:1-30]()

---

## Memory Management in Drivers

Drivers often require memory for buffers or internal state. While many drivers use static allocation within `dev->data`, some use the system heap (`sys_heap`) for dynamic requirements. The kernel provides a robust heap implementation with various hardening levels [lib/heap/Kconfig:80-143]() to detect corruption.

### Heap Hardening Levels
*   **Basic**: Double-free and overflow detection [lib/heap/Kconfig:97-103]().
*   **Moderate**: Free list consistency checks [lib/heap/Kconfig:105-114]().
*   **Full**: Per-chunk trailer canaries [lib/heap/Kconfig:116-125]().
*   **Extreme**: Complete structure validation on every op [lib/heap/Kconfig:127-142]().

Drivers can monitor heap usage through `sys_heap_runtime_stats_get()` [lib/heap/heap_validate.c:188-193]().

Sources: [lib/heap/Kconfig:80-143](), [lib/heap/heap_validate.c:188-193]()

---

