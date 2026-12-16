<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · extra page Kernel Driver and BYOVD Analysis · fetched 2026-11-16 -->

# Kernel Driver and BYOVD Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/loldrivers.json](data/loldrivers.json)
- [scripts/gen-loldrivers.mjs](scripts/gen-loldrivers.mjs)
- [scripts/gen-ntordinals.mjs](scripts/gen-ntordinals.mjs)
- [src/analysis/disasm.rs](src/analysis/disasm.rs)
- [src/analysis/driver.rs](src/analysis/driver.rs)
- [src/analysis/ktypes.rs](src/analysis/ktypes.rs)
- [src/analysis/loldrivers.rs](src/analysis/loldrivers.rs)
- [src/analysis/nt_ordinals.rs](src/analysis/nt_ordinals.rs)
- [src/analysis/ntapi.rs](src/analysis/ntapi.rs)

</details>



This page details the kernel driver analysis capabilities within `knife`, focusing on identifying potential Bring-Your-Own-Vulnerable-Driver (BYOVD) primitives. The analysis pipeline transforms generic binary analysis outputs into actionable insights for driver auditing. This includes identifying exposed device names, IRP dispatch tables, decoding IOCTLs, leveraging kernel type information and NT API ordinals, and matching against a dataset of known vulnerable drivers.

## Driver Analysis Overview

The `driver` module in `knife` is designed to answer specific questions relevant to kernel driver security audits. It identifies:
*   Whether a binary is a native-subsystem kernel module and its imports.
*   The devices and symbolic links it exposes, and their accessibility.
*   Which IRP major functions it dispatches and their corresponding handlers.
*   The IOCTL codes handled by dispatch routines, including buffering methods (`METHOD_BUFFERED`, `DIRECT`, `NEITHER`).
*   The usage of kernel primitives (e.g., physical memory mapping, arbitrary read/write, driver loaders, callbacks) and their call sites.

The analysis reuses existing `sinks` functionality for symbolic parts, ensuring consistency between general security audits and driver-specific checks. IRP/IOCTL recovery involves a linear scan of entry/handler functions, as these often manifest as store/compare patterns rather than complex control flow.

Sources: [src/analysis/driver.rs:1-15]()

## Device Names and Symbolic Links

The analysis identifies device objects and symbolic links created by the driver. This is crucial for understanding the attack surface exposed to user-mode applications. A `Device` struct captures the name, address, width, number of cross-references (`xrefs`), and whether the device was explicitly created via an API call like `IoCreateDevice` or `IoCreateSymbolicLink`.

Sources: [src/analysis/driver.rs:126-136]()

## IRP Dispatch Tables

Windows drivers handle I/O requests through IRP (I/O Request Packet) dispatch routines. The `knife` analysis identifies these dispatch tables, specifically the `MajorFunction` array within the `_DRIVER_OBJECT` structure. It extracts the major function code, the handler's address, and the instruction that loads the handler pointer into the `MajorFunction` table.

The `irp_name` function [src/analysis/driver.rs:56-57]() maps IRP major function codes to their symbolic names (e.g., `IRP_MJ_CREATE`, `IRP_MJ_DEVICE_CONTROL`). The `dispatch_name` function [src/analysis/driver.rs:60-73]() provides a transport-protocol display name for common dispatch handlers.

The `_DRIVER_OBJECT` structure layout, including the `MajorFunction` array at offset `0x70`, is defined in `src/analysis/ktypes.rs`.

Sources: [src/analysis/driver.rs:139-150](), [src/analysis/driver.rs:56-57](), [src/analysis/driver.rs:60-73](), [src/analysis/ktypes.rs:46-62]()

### IRP Dispatch Table Recovery Flow

The process of recovering IRP dispatch handlers involves:
1.  Identifying writes to the `MajorFunction` array within a `_DRIVER_OBJECT`.
2.  Extracting the major function index and the address of the handler function.
3.  Annotating the instruction that performs the assignment.

```mermaid
graph TD
    A[Start Driver Analysis] --> B{Identify _DRIVER_OBJECT};
    B --> C{Scan for writes to DRIVER_OBJECT.MajorFunction};
    C --> D{Extract MajorFunction Index};
    C --> E{Extract Handler Address};
    C --> F{Record Loader Instruction Address};
    D --> G[Map Index to IRP_MJ_* Name];
    E --> H[Create IrpHandler Object];
    G --> H;
    F --> H;
    H --> I[Add IrpHandler to Report];
    I --> J[End];
```
**Diagram: IRP Dispatch Table Recovery Flow**

Sources: [src/analysis/driver.rs:139-150](), [src/analysis/ktypes.rs:46-62]()

## IOCTL Decoding

IOCTL (I/O Control) codes are used by user-mode applications to communicate with kernel drivers. The analysis decodes these codes, breaking them down into `DeviceType`, `Function`, `Method`, and `Access` components using the `decode_ctl` function [src/analysis/driver.rs:37-45](). The `method_name` function [src/analysis/driver.rs:47-54]() provides a human-readable name for the buffering method.

The `_IO_STACK_LOCATION` structure, particularly its `Parameters.DeviceIoControl` member, is critical for understanding how IOCTL handlers access input and output buffers. The `ioctl_param_hints` function [src/analysis/driver.rs:82-100]() identifies which fields of this structure are accessed within an IOCTL handler, providing valuable context for vulnerability analysis.

Sources: [src/analysis/driver.rs:173-181](), [src/analysis/driver.rs:37-45](), [src/analysis/driver.rs:47-54](), [src/analysis/driver.rs:82-100](), [src/analysis/ktypes.rs:64-75]()

## Kernel Types, NTAPI, and NT Ordinals

`knife` incorporates knowledge of Windows kernel-mode types and APIs to enrich the analysis.

### Kernel Types (`ktypes.rs`)

The `src/analysis/ktypes.rs` module defines layouts for critical Windows kernel structures like `_UNICODE_STRING`, `_LIST_ENTRY`, `_DRIVER_OBJECT`, and `_IO_STACK_LOCATION`. These definitions allow `knife` to interpret raw memory offsets as named fields, improving readability and analysis accuracy. For example, an access to `rbx + 0xE0` might be identified as `DriverObject->MajorFunction[14]`.

Sources: [src/analysis/ktypes.rs:1-11](), [src/analysis/ktypes.rs:31-75]()

### NTAPI Catalog (`ntapi.rs`)

The `src/analysis/ntapi.rs` module contains a catalog of kernel-mode APIs, categorized by the primitive they expose (e.g., "physical-mem", "kernel-rw", "loader", "callback", "device"). Each entry includes the API name, its class, a descriptive note, and a severity score. This catalog is used to identify potential BYOVD primitives and other interesting kernel capabilities.

```mermaid
graph TD
    subgraph "Kernel API Catalog (src/analysis/ntapi.rs)"
        A[MmMapIoSpace] --> B{Class: physical-mem};
        B --> C{Severity: 3};
        A --> D[MmCopyVirtualMemory];
        D --> E{Class: kernel-rw};
        E --> F{Severity: 3};
        A --> G[IoCreateDevice];
        G --> H{Class: device};
        H --> I{Severity: 2};
        A --> J[NtLoadDriver];
        J --> K{Class: loader};
        K --> L{Severity: 3};
    end
    subgraph "Driver Analysis (src/analysis/driver.rs)"
        M[Scan Driver for API Calls] --> N{Match against KERNEL_CATALOG};
        N --> O[Report Primitive Usage];
    end
    B -- "Identifies" --> N;
    E -- "Identifies" --> N;
    H -- "Identifies" --> N;
    K -- "Identifies" --> N;
```
**Diagram: Kernel API Catalog and Driver Analysis Integration**

Sources: [src/analysis/ntapi.rs:1-99]()

### NT Ordinals (`nt_ordinals.rs`)

Some kernel modules, particularly stripped drivers, may import functions by ordinal rather than by name. The `src/analysis/nt_ordinals.rs` module provides a mapping from module name and ordinal to API name. This data is generated by `scripts/gen-ntordinals.mjs` by parsing the export directories of system DLLs like `ntoskrnl.exe` and `ndis.sys` on the development machine. This ensures that even ordinally imported functions are correctly identified and analyzed.

Sources: [src/analysis/nt_ordinals.rs:1-117](), [scripts/gen-ntordinals.mjs:1-147]()

## loldrivers.io Dataset and Generator Script

`knife` includes a bundled snapshot of the Living-Off-the-Land Drivers (loldrivers.io) project, which lists known vulnerable and malicious drivers. This dataset allows `knife` to identify if a scanned driver matches a known bad sample by its SHA-256 hash.

The `data/loldrivers.json` file contains a compact, offline representation of this dataset. Each entry in the JSON includes the SHA-256 hash, original filename, vendor, product, category (e.g., "vulnerable driver", "malicious"), and signer information.

Sources: [data/loldrivers.json:1-170]()

### Dataset Generation (`gen-loldrivers.mjs`)

The `scripts/gen-loldrivers.mjs` script is responsible for generating the `data/loldrivers.json` snapshot. It fetches data from the loldrivers.io public JSON API, processes it, and outputs a filtered, sorted list of vulnerable/malicious driver entries. The script extracts relevant fields such as SHA-256, filename, vendor, product, category, and signer information, ensuring that only unique SHA-256 entries are included.

```mermaid
graph TD
    A[loldrivers.io Public JSON API] --> B{scripts/gen-loldrivers.mjs};
    B -- "Fetches and Parses" --> C[Raw JSON Data];
    C --> D{Filter by SHA256 and Uniqueness};
    D --> E{Extract: sha256, file, vendor, product, category, signer};
    E --> F[Sort by SHA256];
    F --> G[data/loldrivers.json];
    G -- "Bundled into knife" --> H[src/analysis/loldrivers.rs];
    H --> I[Lookup by SHA-256];
```
**Diagram: loldrivers.io Dataset Generation and Integration**

Sources: [scripts/gen-loldrivers.mjs:1-50](), [src/analysis/loldrivers.rs:1-48]()

---

