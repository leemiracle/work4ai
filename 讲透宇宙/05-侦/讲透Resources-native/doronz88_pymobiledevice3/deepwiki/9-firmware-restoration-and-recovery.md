<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 9 Firmware Restoration and Recovery · fetched 2026-11-16 -->

# Firmware Restoration and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)

</details>



This page documents the firmware restoration and recovery system in `pymobiledevice3`, which enables updating, restoring, and erasing iOS devices using IPSW files. The system handles the complete restore workflow including TSS (Ticket Signing Service) communication with Apple for signature verification, recovery mode management, and personalized component delivery to the device [pymobiledevice3/restore/restore.py:121-131](), [pymobiledevice3/restore/tss.py:109-116](), [pymobiledevice3/restore/recovery.py:24-34]().

For application management operations, see [File System, Apps and Data Access](#7). For device pairing and connection establishment, see [LockdownClient and Device Connection](#2.1).

Sources: [pymobiledevice3/restore/restore.py:78-167](), [pymobiledevice3/restore/tss.py:109-115](), [pymobiledevice3/restore/recovery.py:24-31](), [pymobiledevice3/irecv.py:78-83](), [pymobiledevice3/restore/img4.py:129-132]()

---

## Purpose and Scope

The restore subsystem provides:
- **IPSW-based updates/restores**: Update devices in place or perform factory reset (erase) via the `Restore` class [pymobiledevice3/restore/restore.py:121-131]().
- **TSS communication**: Request signed SHSH blobs from Apple's TSS server for component personalization using `TSSRequest` [pymobiledevice3/restore/tss.py:109-116]().
- **Recovery mode management**: Enter/exit recovery mode, boot ramdisks, and interact with iBoot via the `Recovery` class [pymobiledevice3/restore/recovery.py:24-34]().
- **DFU mode handling**: Low-level USB communication for devices in DFU (Device Firmware Update) mode using `IRecv` [pymobiledevice3/irecv.py:78-83]().
- **Component personalization**: Stitch IMG4 tickets into firmware components for device-specific signing using `stitch_component` [pymobiledevice3/restore/img4.py:129-131]().
- **Data request dispatch**: Handle `restored` daemon requests for filesystem, baseband, NOR, and other data via message loops [pymobiledevice3/restore/restore.py:48-68]().

This system operates at a lower level than standard lockdown services and requires direct USB access. It supports both normal update workflows (preserving user data) and erase workflows (factory reset).

Sources: [pymobiledevice3/restore/restore.py:48-131](), [pymobiledevice3/restore/tss.py:109-116](), [pymobiledevice3/restore/recovery.py:24-34](), [pymobiledevice3/irecv.py:78-83](), [pymobiledevice3/restore/img4.py:129-131]()

---

## Architecture Overview

The restore system is organized into distinct layers handling workflow orchestration, device communication, TSS interaction, and component preparation.

### Restore System Architecture

```mermaid
graph TB
    subgraph "CLI Layer"
        RestoreCLI["pymobiledevice3.cli.restore"]
    end
    
    subgraph "Orchestration Layer"
        Restore["Restore Class<br/>restore.py:121"]
        Recovery["Recovery Class<br/>recovery.py:24"]
        BaseRestore["BaseRestore Class<br/>base_restore.py:24"]
    end
    
    subgraph "Device Communication"
        Device["Device Wrapper<br/>device.py:9"]
        IRecv["IRecv Interface<br/>irecv.py:78"]
        RestoredClient["RestoredClient<br/>restore.py:36"]
    end
    
    subgraph "Signature & Personalization"
        TSSRequest["TSSRequest<br/>tss.py:109"]
        TSSResponse["TSSResponse<br/>tss.py:87"]
        IMG4Stitch["stitch_component()<br/>img4.py:129"]
    end
    
    subgraph "Data Providers"
        ASRClient["ASRClient<br/>asr.py:22"]
        IPSW["IPSW Parser<br/>ipsw_parser.ipsw"]
    end
    
    RestoreCLI --> Restore
    RestoreCLI --> Recovery
    
    Restore --> BaseRestore
    Recovery --> BaseRestore
    
    Restore --> RestoredClient
    Restore --> ASRClient
    Recovery --> IRecv
    
    BaseRestore --> Device
    BaseRestore --> TSSRequest
    BaseRestore --> IMG4Stitch
    
    Device --> IRecv
    
    TSSRequest --> TSSResponse
    IMG4Stitch --> TSSResponse
    
    BaseRestore --> IPSW
```

Sources: [pymobiledevice3/restore/restore.py:36-131](), [pymobiledevice3/restore/recovery.py:24-34](), [pymobiledevice3/restore/base_restore.py:24-30](), [pymobiledevice3/restore/device.py:9-18](), [pymobiledevice3/cli/restore.py:51-55](), [pymobiledevice3/restore/asr.py:22]()

---

## Bridge to Code Entities

To map logical restoration concepts to concrete implementation code in the codebase, the following diagrams link system subsystems directly to their defining classes and modules.

### Component-to-Code Mapping

```mermaid
graph LR
    subgraph "Logical System"
        L_Restore["Restore Pipeline"]
        L_TSS["TSS Signing"]
        L_Recovery["Recovery & DFU"]
        L_IMG4["IMG4 Stitching"]
    end

    subgraph "Code Entities"
        C_Restore["Restore (restore.py:121)"]
        C_TSS["TSSRequest (tss.py:109)"]
        C_Recovery["Recovery (recovery.py:24)"]
        C_IRecv["IRecv (irecv.py:78)"]
        C_IMG4["stitch_component (img4.py:129)"]
    end

    L_Restore --> C_Restore
    L_TSS --> C_TSS
    L_Recovery --> C_Recovery
    L_Recovery --> C_IRecv
    L_IMG4 --> C_IMG4
```

Sources: [pymobiledevice3/restore/restore.py:121](), [pymobiledevice3/restore/tss.py:109](), [pymobiledevice3/restore/recovery.py:24](), [pymobiledevice3/irecv.py:78](), [pymobiledevice3/restore/img4.py:129]()

### Service State Machine Mapping

```mermaid
graph TD
    subgraph "Device Modes"
        Normal["Normal Mode<br/>(LockdownClient)"]
        RecoveryMode["Recovery Mode<br/>(IRecv)"]
        DFUMode["DFU Mode<br/>(IRecv)"]
        RestoreMode["Restore Mode<br/>(RestoredClient)"]
    end

    Normal -->|restore_update_task| RecoveryMode
    DFUMode -->|boot_ramdisk| RestoreMode
    RecoveryMode -->|boot_ramdisk| RestoreMode
    RestoreMode -->|StatusMsg 0| Normal
```

Sources: [pymobiledevice3/cli/restore.py:190-210](), [pymobiledevice3/restore/recovery.py:39-44](), [pymobiledevice3/restore/restore.py:121-135]()

---

## Sub-Topics and Child Pages

- **[Restore Process Overview](#9.1)** — High-level flow from CLI (`restore update/erase/ramdisk`) to the restored message loop, personalization pipeline, IPSW parsing, activation, and FDR/ASR helpers. For details, see [pymobiledevice3/restore/restore.py:121-151]().
- **[TSS Request and Response Handling](#9.2)** — Detail TSS communication for SHSH retrieval, APTicket/BBTicket signing, `TSSRequest` parameters, `RestoreRequestRules`, and batch prefetch tooling. For details, see [pymobiledevice3/restore/tss.py:109-173]().
- **[Recovery Mode and Device State Transitions](#9.3)** — Explain transitions from normal/DFU to recovery to restore mode, `boot_ramdisk()`, iBSS/iBEC upload, and restore constants. For details, see [pymobiledevice3/restore/recovery.py:24-34]().
- **[IMG4 Component Personalization](#9.4)** — Document IMG4 format (`IM4P`/`IM4M`/`IM4R`), the stitching pipeline, `ftab`, baseband MBN stitching, and firmware updater components. For details, see [pymobiledevice3/restore/img4.py:129-168]().
- **[Restore Message Handler System](#9.5)** — Explain `DataRequestMsg`/`ProgressMsg`/`StatusMsg` dispatch, handler tables, known errors, ASR streaming, and URL asset proxying. For details, see [pymobiledevice3/restore/restore.py:48-87]().
- **[IRecv Interface and DFU Mode](#9.6)** — Detail IRecv USB communication in DFU/recovery, PyUSB transfers, ECID/CPID/BDID identification, and the `irecv_devices` hardware database. For details, see [pymobiledevice3/irecv.py:78-138]().

Sources: [pymobiledevice3/restore/restore.py:48-151](), [pymobiledevice3/restore/tss.py:109-173](), [pymobiledevice3/restore/recovery.py:24-34](), [pymobiledevice3/restore/img4.py:129-168](), [pymobiledevice3/irecv.py:78-138]()

---

## Restore Workflow Summary

The typical restore pipeline involves a sequence of state transitions and data transfers coordinated across multiple classes.

### Restoration Pipeline Logic

```mermaid
sequenceDiagram
    participant CLI as restore.py CLI
    participant R as Restore Class
    participant REC as Recovery Class
    participant TSS as TSSRequest
    participant DEV as Device (iBoot/Restored)

    CLI->>R: update(ipsw, device)
    R->>REC: get_tss_response()
    REC->>TSS: send_receive()
    TSS-->>REC: TSSResponse (SHSH Blobs)
    REC->>DEV: upload_bootloaders(iBSS, iBEC)
    REC->>DEV: boot_ramdisk(RestoreRamDisk)
    DEV->>R: DataRequestMsg("SystemImageData")
    R->>DEV: send_filesystem(ASR)
    DEV->>R: StatusMsg(0)
    R->>CLI: Restore Finished
```

| Phase | Component | Action |
|---|---|---|
| **Preparation** | `BaseRestore` | Parse `BuildManifest.plist` to find the correct `BuildIdentity` based on `HardwareModel` and `Behavior` [pymobiledevice3/restore/base_restore.py:34-52](). |
| **Signing** | `TSSRequest` | Send device nonces and component digests to Apple for signing via TSS requests [pymobiledevice3/restore/tss.py:109-115](). |
| **Booting** | `Recovery` | Upload personalized iBSS/iBEC and boot the Restore Ramdisk via `reconnect_irecv()` [pymobiledevice3/restore/recovery.py:39-44](). |
| **Restore** | `Restore` | Respond to `restored` data requests for OS, Baseband, and Trust data [pymobiledevice3/restore/restore.py:48-68](). |
| **Finalize** | `RestoredClient` | Receive `StatusMsg` indicating completion or failure, mapping to `known_errors` [pymobiledevice3/restore/restore.py:78-87](). |

Sources: [pymobiledevice3/restore/restore.py:48-87](), [pymobiledevice3/restore/recovery.py:39-44](), [pymobiledevice3/restore/base_restore.py:34-52](), [pymobiledevice3/restore/tss.py:109-115]()

---

