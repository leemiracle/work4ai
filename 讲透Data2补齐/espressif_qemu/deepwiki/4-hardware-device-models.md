<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 4 Hardware Device Models · fetched 2026-11-24 -->

# Hardware Device Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/core/bus.c](hw/core/bus.c)
- [hw/core/hotplug.c](hw/core/hotplug.c)
- [hw/core/qdev-prop-internal.h](hw/core/qdev-prop-internal.h)
- [hw/core/qdev-properties-system.c](hw/core/qdev-properties-system.c)
- [hw/core/qdev-properties.c](hw/core/qdev-properties.c)
- [hw/core/qdev.c](hw/core/qdev.c)
- [hw/virtio/virtio-stub.c](hw/virtio/virtio-stub.c)
- [include/hw/hotplug.h](include/hw/hotplug.h)
- [include/hw/qdev-core.h](include/hw/qdev-core.h)
- [include/hw/qdev-properties-system.h](include/hw/qdev-properties-system.h)
- [include/hw/qdev-properties.h](include/hw/qdev-properties.h)
- [include/monitor/hmp-target.h](include/monitor/hmp-target.h)
- [include/monitor/qdev.h](include/monitor/qdev.h)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [monitor/hmp-cmds-target.c](monitor/hmp-cmds-target.c)
- [monitor/hmp-target.c](monitor/hmp-target.c)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qapi/qapi-forward-visitor.c](qapi/qapi-forward-visitor.c)
- [qapi/virtio.json](qapi/virtio.json)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [scripts/clean-includes](scripts/clean-includes)
- [scripts/feature_to_c.py](scripts/feature_to_c.py)
- [stubs/gdbstub.c](stubs/gdbstub.c)
- [stubs/target-get-monitor-def.c](stubs/target-get-monitor-def.c)
- [stubs/target-monitor-defs.c](stubs/target-monitor-defs.c)
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



This page provides a high-level overview of the hardware emulation framework in QEMU, specifically focusing on the QEMU Object Model (QOM) and the device infrastructure (`qdev`) used to model Espressif SoCs and their peripherals.

## Infrastructure Overview

QEMU uses a layered approach to hardware modeling. At the base is **QOM**, providing object-oriented capabilities to C. Built upon QOM is **qdev**, which organizes devices into a tree structure connected by buses.

### QOM and Device Model Framework
The **QEMU Object Model (QOM)** is the foundational framework for all device emulation. It manages type registration, inheritance, and properties.
*   **Type Registration**: Devices are defined using `TypeInfo` [qom/object.c:103-138]() and registered via `type_register_static()` [qom/object.c:184-187]().
*   **Lifecycle**: Devices undergo a multi-stage lifecycle: `instance_init` (initializes C structs), property setting, and `realize` (allocates resources like memory regions or IRQs) [include/hw/qdev-core.h:21-49]().
*   **Properties**: Hardware state is exposed via properties defined in `Property` arrays [include/hw/qdev-properties.h:15-30]() and linked to C struct fields using macros like `DEFINE_PROP_UINT32` [include/hw/qdev-properties.h:158-158]().

For details, see [QOM and Device Model Framework](#4.1).

### Code Entity Relationship: QOM to qdev
The following diagram illustrates how the abstract QOM types translate into the concrete device infrastructure used by the Espressif target.

```mermaid
graph TD
    subgraph "QOM Core Space (qom/object.c)"
        [TYPE_OBJECT] --> [ObjectClass]
        [ObjectClass] --> [TypeImpl]
    end

    subgraph "Device Space (hw/core/qdev.c)"
        [TYPE_DEVICE] -- "Inherits" --> [TYPE_OBJECT]
        [DeviceState] -- "Instance of" --> [TYPE_DEVICE]
        [DeviceClass] -- "Class of" --> [TYPE_DEVICE]
    end

    subgraph "Espressif Implementation"
        [ESP32_UART] -- "Is a" --> [DeviceState]
        [DeviceClass] -- "Defines" --> [DeviceRealize_fn]
    end

    [DeviceRealize_fn] -- "Callback" --> [esp32_uart_realize]
```
Sources: [qom/object.c:48-75](), [include/hw/qdev-core.h:76-113](), [hw/core/qdev.c:147-150]()

---

## Major Device Categories

Hardware in QEMU is categorized to allow generic subsystems (like the networking stack or block layer) to interact with emulated controllers.

### Machine Initialization and ACPI/FDT
Machines (boards) serve as the containers for SoCs and peripherals. The `MachineClass` defines how the system is wired together. In Espressif targets, this involves setting up the CPU, mapping the internal SRAM/ROM, and attaching the peripheral bus.
For details, see [Machine Initialization and ACPI/FDT](#4.2).

### VirtIO Devices and Vhost
VirtIO provides high-performance "virtual" hardware. While not standard on physical ESP32 hardware, QEMU uses VirtIO for efficient communication between the guest and host (e.g., `virtio-net`, `virtio-serial`).
For details, see [VirtIO Devices and Vhost](#4.3).

### Storage Devices
This category covers controllers for non-volatile memory. In the Espressif fork, this primarily involves the SPI Flash emulation (`m25p80`) and the SD/MMC controller used for external storage.
For details, see [Storage Devices (IDE, SCSI, NVMe, SD)](#4.4).

### Network Devices and Networking Stack
QEMU separates the emulated NIC (Hardware Model) from the backend (Host Stack). For Espressif, this includes the Wi-Fi/Ethernet peripheral models and the TWAI (CAN bus) controller [hw/core/qdev-properties-system.c:34-34]().
For details, see [Network Devices and Networking Stack](#4.5).

### Display, UI, and Audio
Covers graphical output and user interaction. This includes the virtual RGB framebuffer used to visualize ESP32 display projects.
For details, see [Display, UI, and Audio](#4.6).

---

## Configuration and Instantiation

Devices can be instantiated via the command line (`-device`) or programmatically within a machine's initialization function.

### Command Line to Code Flow
When a user passes `-device esp32-uart,chardev=id`, QEMU performs a lookup in the type table and initializes the object.

```mermaid
sequenceDiagram
    participant CLI as "Command Line (-device)"
    participant QOPT as "QemuOpts (util/qemu-option.c)"
    participant QOM as "QOM (qom/object.c)"
    participant QDEV as "qdev (hw/core/qdev.c)"

    CLI->>QOPT: qemu_opts_parse()
    QOPT->>QOM: object_new("esp32-uart")
    QOM->>QOM: type_table_lookup()
    QOM->>QDEV: device_new()
    QDEV->>QDEV: qdev_realize()
    Note over QDEV: Calls DeviceClass->realize
```
Sources: [util/qemu-option.c:132-133](), [hw/core/qdev.c:147-150](), [include/hw/qdev-core.h:167-167]()

### Property Management
Properties bridge the gap between user configuration and the C internal state.
*   **Static Properties**: Defined in the device source code using `device_class_set_props()` [include/hw/qdev-core.h:134-139]().
*   **Global Properties**: Allow overriding default values for all instances of a device type [hw/core/qdev-properties-system.c:44-44]().

| Macro | Type | Description |
| :--- | :--- | :--- |
| `DEFINE_PROP_BOOL` | `bool` | Maps to a boolean C field [include/hw/qdev-properties.h:103-106]() |
| `DEFINE_PROP_UINT32` | `uint32_t` | Maps to a 32-bit integer [include/hw/qdev-properties.h:158-158]() |
| `DEFINE_PROP_LINK` | `Object*` | Creates a pointer to another QOM object [include/hw/qdev-properties.h:149-151]() |
| `DEFINE_PROP_DRIVE` | `BlockBackend*` | Links a device to a storage backend [hw/core/qdev-properties-system.c:237-242]() |

Sources: [include/hw/qdev-properties.h:67-165](), [hw/core/qdev-properties.c:14-26]()

---

