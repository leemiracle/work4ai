<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/devel/tcg-ops.rst](docs/devel/tcg-ops.rst)
- [docs/meson.build](docs/meson.build)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [include/tcg/helper-info.h](include/tcg/helper-info.h)
- [include/tcg/target-reg-bits.h](include/tcg/target-reg-bits.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [job.c](job.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qapi/block-core.json](qapi/block-core.json)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/oss-fuzz/output_reproducer.py](scripts/oss-fuzz/output_reproducer.py)
- [scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py](scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [tcg/aarch64/tcg-target.c.inc](tcg/aarch64/tcg-target.c.inc)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/loongarch64/tcg-target.c.inc](tcg/loongarch64/tcg-target.c.inc)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/s390x/tcg-target.c.inc](tcg/s390x/tcg-target.c.inc)
- [tcg/sparc64/tcg-target.c.inc](tcg/sparc64/tcg-target.c.inc)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tci.c](tcg/tci.c)
- [tcg/tci/tcg-target.c.inc](tcg/tci/tcg-target.c.inc)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fp/meson.build](tests/fp/meson.build)
- [tests/functional/meson.build](tests/functional/meson.build)
- [tests/functional/qemu_test/ports.py](tests/functional/qemu_test/ports.py)
- [tests/functional/qemu_test/uncompress.py](tests/functional/qemu_test/uncompress.py)
- [tests/functional/qemu_test/utils.py](tests/functional/qemu_test/utils.py)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/tcg/meson.build](tests/tcg/meson.build)
- [tests/tcg/mipsel/meson.build](tests/tcg/mipsel/meson.build)
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [ui/meson.build](ui/meson.build)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the QEMU project. It is intended to assist onboarding engineers in understanding key architectural abstractions, implementation details, and code entity mappings relevant across the codebase.

---

## 1. Core Execution Concepts

### TCG (Tiny Code Generator)
The **Tiny Code Generator (TCG)** is QEMU's dynamic binary translator and JIT compiler [tcg/tcg.c:1-40](). It translates guest instructions for various architectures into an intermediate representation (IR), then emits host machine code for CPU execution.

- **Translation Block (TB):** The fundamental unit of code translation and execution in TCG [tcg/tcg.c:38-40](). Each TB usually corresponds roughly to a basic block of guest code ending with a control-flow instruction.
- **Helpers:** Complex guest instructions call out to interpreter helper C functions instead of being fully inlined in TCG IR [tcg/tcg.c:1-50]().

### BQL (Big QEMU Lock)
The global mutex lock protecting access to shared emulator state, particularly device emulation and memory maps [block.c:71-100](). It serializes access in critical areas such as block device graphs and device state changes.

### Hardware Acceleration Interfaces
QEMU leverages host hypervisor facilities to accelerate guest execution natively:
- **KVM (Kernel-based Virtual Machine):** Linux kernel interface for hardware virtualization via `/dev/kvm` [configure:1-50]().
- **HVF / WHPX:** macOS and Windows hypervisor acceleration backends [meson.build:31-60]().

### Execution Flow Diagram: Guest Code Path to Host CPU Execution

```mermaid
graph TD
  subgraph "Guest Code Space"
    GuestInst["Guest CPU Instructions"]
  end

  subgraph "Execution Engine (Code Entities)"
    TCG["TCG (tcg/tcg.c)"]
    TB["TranslationBlock (include/exec/translation-block.h)"]
    KVM["KVM Accelerator (accel/kvm/kvm-all.c)"]
  end

  subgraph "Host CPU Space"
    HostExec["Host CPU Execution"]
  end

  GuestInst -->|Translation| TCG
  TCG --> TB
  TB --> HostExec
  GuestInst -->|Hardware Acceleration| KVM
  KVM --> HostExec
```

Sources: [tcg/tcg.c:1-60](), [block.c:71-100](), [configure:1-50](), [meson.build:31-60]()

---

## 2. Block Subsystem Terminology

### BDS (BlockDriverState)
A central structure representing a node in the block graph, corresponding to a virtual block device or block format driver instance [block.c:72-90](). A BDS can represent raw files, compressed images, network block devices, or snapshots.

### BB (BlockBackend)
An abstraction wrapping storage characteristics and I/O operations for a drive backing a VM's virtual disk [block/block-backend.c:43-96](). It manages references, permissions, I/O queues, and bridges device emulation layers with block graph nodes.

### Block Graph
A directed acyclic graph used to describe chainable layers of block devices [block.c:72-90](). Edges are represented by `BdrvChild` links specifying roles like data, backing, or filter layers [block/io.c:204-215]().

### Related Terms

| Term         | Definition                                                                   | Code Pointer                       |
|--------------|-------------------------------------------------------------------------------|----------------------------------|
| **BdrvChild**| A reference link between two `BlockDriverState` nodes forming block graph edges | [block/io.c:204-215]()           |
| **Draining** | A coordination mechanism to quiesce I/O operations on a block node             | [block/io.c:50-120]()            |
| **QCOW2**    | QEMU Copy-On-Write format: sparse file format with snapshot/compression       | [qapi/block-core.json:98-110]()  |

Sources: [block.c:72-90](), [block/block-backend.c:43-96](), [block/io.c:50-215](), [qapi/block-core.json:98-110]()

---

## 3. Machine and Device Emulation

### QOM (QEMU Object Model)
An object-oriented framework enabling inheritance, properties, interfaces, and dynamic type checking in C [qom/object.c:1-50](). Devices, buses, and CPUs are implemented as QOM objects.

### VirtIO
A widely used paravirtualized device standard offering efficient emulated devices for networking, block storage, and memory ballooning [hw/virtio/virtio.c:1-50]().

### Device Model and QOM Mapping Diagram

```mermaid
graph TD
  subgraph "Natural Language Concept"
    DEV["Virtual Device"]
    BUS["System Bus"]
  end

  subgraph "Code Entities (QOM)"
    OBJ["Object (qom/object.c)"]
    TYPE_DEV["DeviceState (hw/core/qdev.c)"]
    TYPE_BUS["BusState (hw/core/bus.c)"]
  end

  DEV -.-> TYPE_DEV
  BUS -.-> TYPE_BUS
  TYPE_DEV --> OBJ
  TYPE_BUS --> OBJ
```

Sources: [qom/object.c:1-50](), [hw/core/qdev.c:1-50](), [hw/virtio/virtio.c:1-50]()

---

## 4. Migration and State Management

### VMState
A declarative framework used for describing the state of devices and the entire VM for live migration and snapshots [migration/migration.c:20-50]().

### Live Migration Strategies
- **Precopy:** Transfers RAM pages while the guest runs [migration/ram.c:30-80]().
- **Postcopy:** Resumes the guest on the destination before full memory transfer completes [migration/ram.c:30-80]().
- **Multifd:** Utilizes multiple parallel sockets during migration [migration/migration.c:50-60]().

Sources: [migration/migration.c:20-60](), [migration/ram.c:30-80]()

---

## 5. Management and Build System

### QAPI (QEMU API)
A system for defining commands, events, and data types for remote management via the QEMU Monitor Protocol (QMP) [qapi/block-core.json:1-30]().

### Build System Architecture
QEMU combines a legacy `configure` script with the `meson` build system [configure:1-50](), [meson.build:1-50](). Rust language components are integrated via Meson and `bindgen` [meson.build:96-130]().

Sources: [configure:1-50](), [meson.build:1-130](), [qapi/block-core.json:1-30]()

---

# Summary Table of Important Terms and Their Code Locations

| Term               | Description                                                      | Relevant Files & Lines                      |
|--------------------|------------------------------------------------------------------|--------------------------------------------|
| TCG                | Tiny Code Generator, just-in-time code translation layer         | tcg/tcg.c:1-40                             |
| Translation Block  | Basic unit of code translation and caching                      | tcg/tcg.c:38-40                            |
| BQL                | Global lock serializing device and memory state                  | block.c:71-100                             |
| BDS                | Node in the block graph representing drives or formats         | block.c:72-90                              |
| BlockBackend       | Abstraction for a backend device or file backing a block device  | block/block-backend.c:43-96                |
| QOM                | Object-oriented device and system model in C                     | qom/object.c:1-50                          |
| VirtIO             | Paravirtual device standard                                      | hw/virtio/virtio.c:1-50                    |
| VMState            | Declarative device state for migration and snapshots             | migration/migration.c:20-50                |
| QAPI               | QEMU management JSON API and code generation                     | qapi/block-core.json:1-30                  |
| Configure script   | Legacy shell script to detect environment and launch Meson build | configure:1-50                             |
| Meson build system | Primary build orchestrator, supports Rust integration            | meson.build:1-130                          |

Sources: [tcg/tcg.c:1-40](), [block.c:71-90](), [block/block-backend.c:43-96](), [qom/object.c:1-50](), [hw/virtio/virtio.c:1-50](), [migration/migration.c:20-50](), [qapi/block-core.json:1-30](), [configure:1-50](), [meson.build:1-130]()

---

# Bridge Diagrams

## Diagram 1: Natural Language to Code Entity for Execution Engine

```mermaid
graph LR
  GLS["Guest CPU Instruction"]
  TCG["TCG (tcg/tcg.c)"]
  TB["TranslationBlock"]
  KVM["KVM Accelerator (accel/kvm/kvm-all.c)"]
  HOST["Host CPU Execution"]
  
  GLS --> TCG
  TCG --> TB
  TB --> HOST
  GLS --> KVM
  KVM --> HOST
```

Sources: [tcg/tcg.c:1-40]()

## Diagram 2: Natural Language to Code Entity for Device Model and Block Subsystem

```mermaid
graph LR
  DEV["Virtual Device"]
  BUS["System Bus"]

  QOM["Object (qom/object.c)"]
  QDEV_DEV["DeviceState (hw/core/qdev.c)"]
  QDEV_BUS["BusState (hw/core/bus.c)"]
  
  BDS["BlockDriverState (block.c)"]
  BB["BlockBackend (block/block-backend.c)"]

  DEV --> QDEV_DEV
  BUS --> QDEV_BUS
  
  QDEV_DEV --> QOM
  QDEV_BUS --> QOM

  BDS <-- DEV
  BB <-- BDS
```

Sources: [qom/object.c:1-50](), [hw/core/qdev.c:1-50](), [block.c:72-90](), [block/block-backend.c:43-96]()