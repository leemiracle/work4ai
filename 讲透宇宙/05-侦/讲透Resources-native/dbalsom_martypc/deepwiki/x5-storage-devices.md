<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · extra page Storage Devices · fetched 2026-11-16 -->

# Storage Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/frontend/display_manager_eframe/src/builder.rs](crates/lib/frontend/display_manager_eframe/src/builder.rs)
- [crates/lib/frontend/marty_egui/src/menu/machine.rs](crates/lib/frontend/marty_egui/src/menu/machine.rs)
- [crates/lib/frontend/marty_egui/src/menu/media.rs](crates/lib/frontend/marty_egui/src/menu/media.rs)
- [crates/lib/frontend/marty_egui/src/menu/mod.rs](crates/lib/frontend/marty_egui/src/menu/mod.rs)
- [crates/lib/frontend/marty_egui/src/menu/show.rs](crates/lib/frontend/marty_egui/src/menu/show.rs)
- [crates/lib/frontend/marty_frontend_common/src/resource_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/resource_manager/mod.rs)
- [crates/lib/frontend/marty_frontend_common/src/thread_events.rs](crates/lib/frontend/marty_frontend_common/src/thread_events.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/window.rs](crates/lib/frontend/marty_frontend_common/src/types/window.rs)
- [crates/marty_common/src/types/ui.rs](crates/marty_common/src/types/ui.rs)
- [crates/marty_core/src/device_types/disk.rs](crates/marty_core/src/device_types/disk.rs)
- [crates/marty_core/src/devices/ata/ata_device.rs](crates/marty_core/src/devices/ata/ata_device.rs)
- [crates/marty_core/src/devices/ata/ata_identification.rs](crates/marty_core/src/devices/ata/ata_identification.rs)
- [crates/marty_core/src/devices/floppy_drive.rs](crates/marty_core/src/devices/floppy_drive.rs)
- [crates/marty_core/src/devices/hdc/jr_ide.rs](crates/marty_core/src/devices/hdc/jr_ide.rs)
- [crates/marty_core/src/devices/hdc/xebec.rs](crates/marty_core/src/devices/hdc/xebec.rs)
- [crates/marty_core/src/devices/hdc/xtide.rs](crates/marty_core/src/devices/hdc/xtide.rs)
- [crates/marty_core/src/lib.rs](crates/marty_core/src/lib.rs)

</details>



This page covers the emulated storage devices in MartyPC: the floppy disk subsystem (drive model and FDC controller), and the hard disk subsystem (Xebec HDC, XT-IDE, JR-IDE, and the shared ATA device layer). It also describes the VHD image format used as the backing store for virtual hard disks.

This page focuses on device-level implementation. For how devices are registered on the bus and what traits they implement, see [Device Emulation Overview](#3.3). For how floppy and hard disk images are managed at the frontend level (file loading, quick-access menus), see [Emulator Initialization](#4.1) and [GUI Components and Debugger](#4.5).

---

## Floppy Disk Emulation

### FloppyDiskDrive

Each emulated floppy drive is represented by a `FloppyDiskDrive` struct defined in [crates/marty_core/src/devices/floppy_drive.rs:148-173](). It is not itself an `IoDevice`; it is owned by the FDC controller, which dispatches data operations to it.

**Key fields:**

| Field | Type | Purpose |
|---|---|---|
| `drive_type` | `FloppyDriveType` | Capability class of the drive (360K, 720K, 1.2M, 1.44M) |
| `drive_geom` | `DiskChs` | Physical geometry of the drive mechanism |
| `media_geom` | `DiskChs` | Geometry of the inserted disk image |
| `disk_image` | `Option<Arc<RwLock<DiskImage>>>` | Shared reference to the fluxfox disk image |
| `motor_on` | `bool` | Motor state |
| `disk_present` | `bool` | Whether a disk is loaded |
| `write_protected` | `bool` | Write-protect status |
| `operation_buf` | `Cursor<Vec<u8>>` | Staging buffer for the result of a read/format operation |
| `operation_status` | `OperationStatus` | Flags set during the last operation (CRC errors, deleted mark, sector not found, etc.) |

Sources: [crates/marty_core/src/devices/floppy_drive.rs:148-173]()

---

### fluxfox Integration

MartyPC delegates all floppy image parsing and bitstream-level sector I/O to the external `fluxfox` crate. A loaded `DiskImage` is stored inside `FloppyDiskDrive` as `Arc<RwLock<DiskImage>>`, making it shareable with the GUI's floppy viewer.

**Image loading** uses `DiskImage::load()` and stores the result via `FloppyDiskDrive::load_image_from()` or `attach_image()`. The image geometry is extracted from `image.image_format().geometry` and stored in `media_geom`.

**New blank images** are built with fluxfox's `ImageBuilder`, optionally initialising a FAT12 filesystem:

```
ImageBuilder::new()
    .with_standard_format(format)
    .with_resolution(TrackDataResolution::BitStream)
    .with_filesystem(FileSystemType::Fat12)
    .build()
```

Sources: [crates/marty_core/src/devices/floppy_drive.rs:253-343]()

---

### Drive Operations

The `FloppyDiskDrive` exposes three core operations called by the FDC:

| Method | Description |
|---|---|
| `command_read_data()` | Reads one or more sectors via fluxfox's `read_sector()`. Handles multi-track, deleted marks, skip flag, and CRC errors. Result stored in `operation_buf`. |
| `command_write_data()` | Writes one or more sectors using `write_sector()` with `RwScope::DataOnly`. Increments the sector ID after each write. |
| `command_format_track()` | Formats a track by translating the 4-byte-per-sector format buffer into `DiskChsn` entries and calling fluxfox's `format_track()`. |
| `command_read_track()` | Reads all sectors on a track using `read_all_sectors()`. |

After a read or format, the FDC retrieves bytes sequentially from `operation_buf` via `read_operation_buf()`.

**OperationStatus flags** set during a read:

| Flag | Meaning |
|---|---|
| `sector_not_found` | No matching sector ID on track |
| `address_crc_error` | Bad CRC in address mark |
| `data_crc_error` | Bad CRC in data field |
| `deleted_mark` | Sector has a deleted data mark |
| `wrong_cylinder` | Physical cylinder differs from ID cylinder |
| `no_dam` | No data address mark found |

Sources: [crates/marty_core/src/devices/floppy_drive.rs:368-726]()

---

### Drive Type Capabilities

`FloppyDriveType` determines what image formats the drive can accept:

| Drive Type | Supported Formats |
|---|---|
| `Floppy360K` | `Image360K` only |
| `Floppy720K` | `Image720K` only |
| `Floppy12M` | `Image360K`, `Image12M` |
| `Floppy144M` | `Image720K`, `Image144M` |

Physical geometry per drive type comes from the `DRIVE_CAPABILITIES` map imported from `device_types::fdc`.

Sources: [crates/marty_core/src/devices/floppy_drive.rs:202-220]()

---

### Floppy Subsystem Diagram

**Floppy disk subsystem: struct relationships**

```mermaid
graph TD
    FDC["FDC (uPD765 controller)\ncrates/marty_core/src/devices/fdc/"]
    FDD["FloppyDiskDrive\nfloppy_drive.rs"]
    DiskImage["DiskImage (fluxfox)\nArc<RwLock<DiskImage>>"]
    OpBuf["operation_buf\nCursor<Vec<u8>>"]
    OpStatus["OperationStatus"]
    fluxfox["fluxfox crate\nread_sector / write_sector / format_track"]

    FDC -->|"owns [drive_a, drive_b]"| FDD
    FDD -->|"disk_image"| DiskImage
    FDD -->|"operation_buf"| OpBuf
    FDD -->|"operation_status"| OpStatus
    DiskImage -->|"calls"| fluxfox
```

Sources: [crates/marty_core/src/devices/floppy_drive.rs:148-200](), [crates/marty_core/src/lib.rs:69]()

---

## Hard Disk Emulation

MartyPC supports three hard disk controllers, each targeting a different machine configuration. All three share a common `AtaDevice` abstraction for the actual drive logic, and all use `VirtualHardDisk` (VHD) files as the backing store.

### Controller Overview

| Controller | Struct | File | Machine Target | Interface | IRQ | DMA |
|---|---|---|---|---|---|---|
| IBM/Xebec 20MB HDC | `HardDiskController` | `hdc/xebec.rs` | IBM 5160 (XT) | I/O 0x320–0x323 | IRQ 5 | DMA 3 |
| XT-IDE rev2 | `XtIdeController` | `hdc/xtide.rs` | IBM 5150/5160 | I/O 0x300 (default) | IRQ 5 | — (PIO only) |
| JR-IDE | `JrIdeController` | `hdc/jr_ide.rs` | IBM PCjr | I/O + MMIO at 0xC0000 | IRQ 5 | DMA 3 |

---

### IBM/Xebec Hard Disk Controller (`HardDiskController`)

The Xebec controller implements the IBM Fixed Disk Adapter used in the IBM PC/XT. It is a CHS-only device that uses an 8-bit host interface and DMA channel 3 for data transfers.

**I/O Port Map:**

| Port | Read | Write |
|---|---|---|
| `0x320` (`HDC_DATA_REGISTER`) | Read result/sense bytes | Write command byte / DCB bytes |
| `0x321` (`HDC_STATUS_REGISTER`) | Read controller status | Triggers controller reset |
| `0x322` (`HDC_READ_DIP_REGISTER` / `HDC_CONTROLLER_SELECT`) | Read drive-type DIP switches | Pulse controller select |
| `0x323` (`HDC_WRITE_MASK_REGISTER`) | — | Enable/disable DMA and IRQ |

**Status Register Bits (0x321):**

| Bit | Constant | Meaning |
|---|---|---|
| 0 | `R1_STATUS_REQ` | Request (ready to accept/send data) |
| 1 | `R1_STATUS_IOMODE` | I/O mode (direction) |
| 2 | `R1_STATUS_BUS` | Command/Data bus flag |
| 3 | `R1_STATUS_BUSY` | Controller busy |
| 4 | `R1_STATUS_DREQ` | DMA request |
| 5 | `R1_STATUS_INT` | Interrupt active |

**Device Control Block (DCB):** Commands are followed by 5 DCB bytes encoding drive select, cylinder (10-bit), head, sector, block count/interleave, and step/retry flags. These are decoded by `read_dcb()`.

**Supported Drive Geometries:**

| Description | Cylinders | Heads | Sectors | WPC |
|---|---|---|---|---|
| 10MB, Type 1 | 306 | 4 | 17 | 0 |
| 20MB, Type 16 | 612 | 4 | 17 | 0 |
| 20MB, Type 2 | 615 | 4 | 17 | 300 |
| 20MB, Type 13 | 306 | 8 | 17 | 128 |

The correct drive type is encoded in DIP switch bits readable at port 0x322. When a VHD is loaded via `set_vhd()`, the controller matches its geometry to the supported list and programs `drive_type_dip` accordingly.

**Command Set:**

| Opcode | Command |
|---|---|
| `0b000_00000` | Test Drive Ready |
| `0b000_00001` | Recalibrate |
| `0b000_00011` | Request Sense |
| `0b000_00100` | Format Drive |
| `0b000_00101` | Read Verify |
| `0b000_01000` | Read |
| `0b000_01010` | Write |
| `0b000_01011` | Seek |
| `0b000_01100` | Initialize Drive Characteristics |
| `0b000_01110` | Read Sector Buffer |
| `0b000_01111` | Write Sector Buffer |
| `0b111_00000` | RAM Diagnostic |
| `0b111_00011` | Drive Diagnostic |
| `0b111_00100` | Controller Diagnostic |

Sources: [crates/marty_core/src/devices/hdc/xebec.rs:51-86](), [crates/marty_core/src/devices/hdc/xebec.rs:290-382](), [crates/marty_core/src/devices/hdc/xebec.rs:617-793]()

---

### XT-IDE Controller (`XtIdeController`)

The XT-IDE emulates revision 2 of the XT-IDE open-source hardware adapter, which allows connecting an ATA hard disk to an 8-bit ISA bus via PIO. Rather than the proprietary Xebec command protocol, it exposes a standard ATA register file.

Because the 8-bit ISA data bus cannot transfer ATA's 16-bit data words in a single cycle, the XT-IDE uses two adjacent 8-bit ports for data: `HDC_DATA_REGISTER0` and `HDC_DATA_REGISTER1`.

**Port Remapping:** The XT-IDE does not use a straight 0–7 register offset. It swaps bits 0 and 3 of the ATA register index, implemented by the `mod_swap!` macro:

```
// mod_swap!(val): swaps bit 0 and bit 3
let b0 = (val & 0x01) << 3;
let b3 = (val >> 3) & 0x01;
(val & !0x09) | b3 | b0
```

**Resulting port offsets from `io_base` (default 0x300):**

| ATA Register | Standard Offset | XT-IDE Offset | Port (default) |
|---|---|---|---|
| Data (low byte) | 0x00 | 0x00 | 0x300 |
| Data (high byte) | — | 0x01 | 0x301 |
| Error / Features | 0x01 | 0x08 | 0x308 |
| Sector Count | 0x02 | 0x02 | 0x302 |
| Sector Number | 0x03 | 0x0A | 0x30A |
| Cylinder Low | 0x04 | 0x04 | 0x304 |
| Cylinder High | 0x05 | 0x0C | 0x30C |
| Drive/Head | 0x06 | 0x06 | 0x306 |
| Status/Command | 0x07 | 0x0E | 0x30E |

All register reads and writes are delegated to the selected `AtaDevice` in the `drives` array.

Sources: [crates/marty_core/src/devices/hdc/xtide.rs:57-73](), [crates/marty_core/src/devices/hdc/xtide.rs:161-249](), [crates/marty_core/src/devices/hdc/xtide.rs:281-477]()

---

### JR-IDE Controller (`JrIdeController`)

The JR-IDE is a combined ROM/IDE adapter for the IBM PCjr. Unlike the XT-IDE, it is a memory-mapped device, implementing both `IoDevice` and `MemoryMappedDevice`. It maps into the expansion ROM space at `0xC0000` by default.

**MMIO Layout (offsets from `base_address`):**

| Offset Range | Size | Purpose |
|---|---|---|
| `0x0000`–`0x39FF` | 14.5 KB | Pass-through to CPU memory (ROM image) |
| `0x3A00`–`0x3BFF` (`DATA_WINDOW_OFFSET`) | 512 bytes | Sector data window — maps ATA sector buffer |
| `0x3C00`–`0x3C07` (`CS0_REGISTER_FILE_OFFSET`) | 8 bytes | ATA register file (CS0: primary registers) |
| `0x3C08`–`0x3C0F` (`CS1_REGISTER_FILE_OFFSET`) | 8 bytes | ATA register file (CS1: alt status/control) |
| `0x3C10` (`FILL_ENABLE_REGISTER`) | 1 byte | Fill enable control |
| `0x3C11` (`WINDOW_ENABLE_REGISTER`) | 1 byte | Window enable control |
| `0x3C12`–`0x3FFF` (`SCRATCH_RAM`) | 1006 bytes | Battery-backed scratch RAM |

Reading from the data window automatically advances the buffer pointer; reading byte `DATA_WINDOW_SIZE - 1` (offset 0x3BFF) calls `sector_buffer_mark_read()` to clear the DRQ flag on the device.

Sources: [crates/marty_core/src/devices/hdc/jr_ide.rs:55-68](), [crates/marty_core/src/devices/hdc/jr_ide.rs:475-536]()

---

### ATA Device Layer (`AtaDevice`)

`AtaDevice` is the shared implementation of an ATA hard disk, used by both `XtIdeController` and `JrIdeController`. Each controller owns a fixed-size array `Box<[AtaDevice; DRIVE_CT]>` and delegates all register accesses to the currently selected drive.

**Struct fields of note:**

| Field | Purpose |
|---|---|
| `disk` | `Option<Disk>` — wrapper around the VHD |
| `state` | `AtaState` — current command pipeline state |
| `command_fn` | `Option<CommandDispatchFn>` — function pointer to the active command handler |
| `sector_buffer` | `Cursor<Vec<u8>>` — 512-byte staging buffer for sector data |
| `status_register` | `AtaStatusRegister` (bitfield) — ERR, DRQ, DSC, DWF, READY, BUSY bits |
| `error_register` | `AtaErrorRegister` (bitfield) — AMNF, TK0, ABRT, IDNF, UNC, BBK bits |
| `lba` | `bool` — LBA mode enabled |
| `dma_channel` | `Option<u8>` — DMA channel if DMA transfers are used |

**ATA Command State Machine:**

```mermaid
stateDiagram-v2
    [*] --> Reset
    Reset --> WaitingForCommand : "mask_register_write()"
    WaitingForCommand --> ReceivingCommand : "handle_command_register_write()"
    ReceivingCommand --> ReceivingCommand : "process_command_byte() (more bytes expected)"
    ReceivingCommand --> ExecutingCommand : "Continuation::ContinueAsOperation"
    ReceivingCommand --> HaveCommandStatus : "Continuation::CommandComplete"
    ExecutingCommand --> HaveCommandStatus : "run() completes operation"
    HaveCommandStatus --> WaitingForCommand : "next command received"
```

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:59-101](), [crates/marty_core/src/devices/ata/ata_device.rs:140-191](), [crates/marty_core/src/devices/ata/ata_device.rs:549-685]()

---

### ATA Command Set

Commands are written to the command register (offset 0x07) when the device is in `WaitingForCommand` state. The handler dispatches to a function pointer stored in `command_fn` via `process_command_byte()`.

| Opcode | `AtaCommand` Variant | Handler Method |
|---|---|---|
| `0x20` | `ReadSectorRetry` | `command_read_sectors_retry()` |
| `0x21` | `ReadSector` | `command_read_sectors()` |
| `0x30` | `WriteSector` | `command_write_sectors()` |
| `0x40` | `ReadVerifySector` | `command_read_verify_sectors()` |
| `0x70–0x7F` | *(Seek — not dispatched)* | — |
| `0xC4` | `ReadMultiple` | `command_read_multiple()` |
| `0xC5` | `WriteMultiple` | `command_write_multiple()` |
| `0xC6` | `ReadMultipleMode` | `command_set_multiple_mode()` |
| `0xEC` | `IdentifyDrive` | `command_identify_drive()` |
| `0xEF` | `SetFeatures` | *(no-op)* |

The `Continuation` enum returned by each command handler determines whether the command completes immediately or transitions to `ExecutingCommand` for ongoing multi-sector transfers handled in `run()`.

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:79-101](), [crates/marty_core/src/devices/ata/ata_device.rs:549-644]()

---

### CHS and LBA Addressing

When a command is issued, `set_command_address()` reads the drive/head register's LBA bit (bit 6, `DRIVE_HEAD_LBA_BIT = 0x40`) to decide how to interpret the address registers:

- **CHS mode**: Cylinder is assembled from `cylinder_high_register` (upper 8 bits) and `cylinder_low_register` (lower 8 bits); head comes from the low nibble of the drive/head register; sector from `sector_number_register`. Stored in `command_chs`.
- **LBA mode**: A 28-bit address is assembled across `sector_number_register`, `cylinder_low_register`, `cylinder_high_register`, and the low nibble of the drive/head register. It is then converted to CHS via `DiskChs::from_lba()` for use with the underlying `Disk` abstraction.

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:321-432]()

---

### ATA Drive Identification (`AtaDriveIdentification`)

The `IdentifyDrive` command (0xEC) writes a 512-byte identification block to the sector buffer, allowing the BIOS or driver to discover drive geometry, capabilities, and model string. This is implemented in `AtaDriveIdentification` using the `binrw` crate for binary serialization.

Key identification fields populated from the `DriveGeometry`:

| Field | Value |
|---|---|
| `cylinders` / `current_cylinders` | From VHD geometry |
| `num_heads` / `current_heads` | From VHD geometry |
| `sectors_per_track` / `current_sectors_per_track` | From VHD geometry |
| `user_addressable_sectors` | `c * h * s` |
| `capabilities` | `CAPABILITIES_LBA` (bit 9) and/or `CAPABILITIES_DMA` (bit 8) |
| `serial_no` | Fixed: `"0000000000000MARTYPC"` |
| `model_number` | Fixed: `"MartyPC Hard Drive"` (as `AtaString<40>`) |

Sources: [crates/marty_core/src/devices/ata/ata_identification.rs:43-111]()

---

### Disk and VHD Backing Store

The `Disk` struct ([crates/marty_core/src/device_types/disk.rs:37-41]()) is a thin wrapper held by `AtaDevice`. It records:

- `position: DiskChs` — current read/write head position
- `geometry: DriveGeometry` — total CHS dimensions of the virtual disk
- `vhd: Option<VirtualHardDisk>` — optional VHD image

`Disk::seek()` validates the target CHS against `geometry` before updating `position`. `Disk::next_sector()` advances the position by one sector within the geometry.

`VirtualHardDisk` (defined in `crates/marty_core/src/vhd.rs`) provides `read_sector()` and `write_sector()` using the Microsoft VHD fixed-disk format. When a VHD is loaded via `AtaDevice::set_vhd()` or `XtIdeController::set_vhd()`, the VHD geometry is verified against a list of supported formats before being accepted.

Sources: [crates/marty_core/src/device_types/disk.rs:37-122](), [crates/marty_core/src/devices/ata/ata_device.rs:288-303](), [crates/marty_core/src/devices/hdc/xtide.rs:343-383]()

---

## Device Relationship Diagram

**Hard disk subsystem: controller-to-device relationships**

```mermaid
graph TD
    Machine["Machine\nmachine.rs"]

    subgraph "Xebec path"
        XebecHDC["HardDiskController\nhdc/xebec.rs"]
        HardDisk["HardDisk\n(internal struct)"]
        VHD_X["VirtualHardDisk\nvhd.rs"]
        XebecHDC -->|"drives[0..1]"| HardDisk
        HardDisk -->|"vhd"| VHD_X
    end

    subgraph "XtIDE path"
        XtIDE["XtIdeController\nhdc/xtide.rs"]
        AtaDev_XT["AtaDevice\nata/ata_device.rs"]
        Disk_XT["Disk\ndevice_types/disk.rs"]
        VHD_XT["VirtualHardDisk\nvhd.rs"]
        XtIDE -->|"drives[0..1]"| AtaDev_XT
        AtaDev_XT -->|"disk"| Disk_XT
        Disk_XT -->|"vhd"| VHD_XT
    end

    subgraph "JrIDE path"
        JrIDE["JrIdeController\nhdc/jr_ide.rs"]
        AtaDev_JR["AtaDevice\nata/ata_device.rs"]
        Disk_JR["Disk\ndevice_types/disk.rs"]
        VHD_JR["VirtualHardDisk\nvhd.rs"]
        JrIDE -->|"drives[0..1]"| AtaDev_JR
        AtaDev_JR -->|"disk"| Disk_JR
        Disk_JR -->|"vhd"| VHD_JR
    end

    Machine --> XebecHDC
    Machine --> XtIDE
    Machine --> JrIDE
```

Sources: [crates/marty_core/src/devices/hdc/xebec.rs:290-325](), [crates/marty_core/src/devices/hdc/xtide.rs:281-317](), [crates/marty_core/src/devices/hdc/jr_ide.rs:264-312](), [crates/marty_core/src/device_types/disk.rs:37-122]()

---

## Sector Transfer Flow

**ATA PIO read path (XtIDE / JrIDE)**

```mermaid
sequenceDiagram
    participant BIOS
    participant XtIdeController
    participant AtaDevice
    participant Disk
    participant VirtualHardDisk

    BIOS->>XtIdeController: "write sector count, CHS registers"
    BIOS->>XtIdeController: "write command register (0x20/0x21)"
    XtIdeController->>AtaDevice: "handle_command_register_write(0x20)"
    AtaDevice->>AtaDevice: "set_command_address() → command_chs"
    AtaDevice->>Disk: "seek(command_chs)"
    AtaDevice->>Disk: "read_sector_into_buffer()"
    Disk->>VirtualHardDisk: "read_sector(c, h, s)"
    VirtualHardDisk-->>Disk: "512 bytes"
    Disk-->>AtaDevice: "fills sector_buffer"
    AtaDevice->>AtaDevice: "status_register.set_drq(true)"
    AtaDevice-->>XtIdeController: "Continuation::CommandComplete"
    loop "512 byte reads"
        BIOS->>XtIdeController: "read data register (port 0x300)"
        XtIdeController->>AtaDevice: "data_register_read()"
        AtaDevice-->>BIOS: "byte from sector_buffer"
    end
    AtaDevice->>AtaDevice: "status_register.set_drq(false) at end"
```

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:784-840](), [crates/marty_core/src/devices/ata/ata_device.rs:467-532](), [crates/marty_core/src/devices/hdc/xtide.rs:161-249]()

---

