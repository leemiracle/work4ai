<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 5 Kernel Driver (KSystemInformer) · fetched 2026-11-16 -->

# Kernel Driver (KSystemInformer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/KSystemInformer.vcxproj](KSystemInformer/KSystemInformer.vcxproj)
- [KSystemInformer/KSystemInformer.vcxproj.filters](KSystemInformer/KSystemInformer.vcxproj.filters)
- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/ksidll.vcxproj](KSystemInformer/ksidll.vcxproj)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
- [kphlib/include/kphlibbase.h](kphlib/include/kphlibbase.h)
- [kphlib/kphlib_km.filters](kphlib/kphlib_km.filters)
- [kphlib/kphlib_km.vcxproj](kphlib/kphlib_km.vcxproj)
- [kphlib/kphlib_km.vcxproj.filters](kphlib/kphlib_km.vcxproj.filters)
- [kphlib/kphlib_um.vcxproj.filters](kphlib/kphlib_um.vcxproj.filters)

</details>



The Kernel Driver (`KSystemInformer.sys`) is a foundational component providing privileged kernel-mode capabilities for the System Informer application. It enables monitoring of system activities and implements protection and verification features which require kernel privileges. This driver works closely with the user-mode companion DLL (`ksi.dll`) and the phlib library to deliver comprehensive system information to the main application [KSystemInformer/main.c:130-180]().

---

## Architecture Overview

KSystemInformer follows a modular, layered architecture designed to maximize flexibility and maintainability. The driver adapts dynamically to various Windows versions using a sophisticated dynamic data system, and integrates with user-mode using filter ports for message-based communication. The kernel driver hosts specialized informer subsystems responsible for tracking process, thread, file, registry, and silo activities while providing cryptographic verification and protection mechanisms [KSystemInformer/main.c:140-235]().

```mermaid
graph TB
    subgraph "KSystemInformer Driver Space"
        main_c["DriverEntry & Lifecycle (KSystemInformer/main.c)"]
        comms_c["Filter Port & Client Management (KSystemInformer/comms.c)"]
        dyndata_c["Dynamic Data & Version Adaptation (KSystemInformer/dyndata.c)"]
        cid_tracking_c["CID Table & Context Tracking (KSystemInformer/cid_tracking.c)"]
        protection_c["Object Protection & Handle Stripping (KSystemInformer/protection.c)"]
        hash_c_verify_c["File Hashing & Verification (KSystemInformer/hash.c & verify.c)"]

        subgraph "Informer Subsystems"
            proc_inf["Process Informer (KSystemInformer/informer_process.c)"]
            thread_inf["Thread Informer (KSystemInformer/informer_thread.c)"]
            file_inf["File Informer (KSystemInformer/informer_file.c)"]
            reg_inf["Registry Informer (KSystemInformer/informer_registry.c)"]
            image_inf["Image Informer (KSystemInformer/informer_image.c)"]
            silo_inf["Silo Informer (KSystemInformer/informer_silo.c)"]
        end
    end

    subgraph "User Mode"
        ksi_dll["Companion DLL (ksi.dll)"]
        phlib["Core Library (phlib)"]
    end

    ksi_dll <--"ALPC Filter Port Messaging"--> comms_c
    main_c --> dyndata_c
    main_c --> comms_c
    comms_c --> proc_inf
    proc_inf --> cid_tracking_c
    cid_tracking_c --> protection_c
    file_inf --> hash_c_verify_c
    protection_c --> image_inf
    silo_inf --> proc_inf
```

Sources:
- [KSystemInformer/main.c:130-180]()
- [KSystemInformer/include/kph.h:12-90]()
- [KSystemInformer/cid_tracking.c:57-170]()
- [KSystemInformer/protection.c:161-237]()
- [KSystemInformer/hash.c:10-125]()
- [KSystemInformer/verify.c:34-93]()

---

## Subsystems and Child Pages

The kernel driver's internal design is split into distinct subsystems, each responsible for specific aspects of system monitoring, protection, or communication. Documentation for detailed internals of each subsystem is provided in respective child pages.

### 5.1 Dynamic Data Configuration

KSystemInformer employs a version-agnostic dynamic data system to support multiple Windows builds transparently. This system loads a signed configuration (`ksidyn.bin`) containing offsets to critical kernel structures like `EPROCESS` and `HANDLE_TABLE_ENTRY`. This approach avoids the need to recompile or maintain separate driver binaries for each Windows version [kphlib/kphlib_km.vcxproj:46-49]().

- The `KPH_DYN_CONFIG` structure and function `KphActivateDynData` drive this subsystem [kphlib/include/kphdyn.h]().
- This mechanism allows safe and reliable access to kernel internals that differ across OS versions [kphlib/kphlib_km.vcxproj:46-49]().

For detailed description, see [Dynamic Data Configuration](#5.1).

Sources:
- [kphlib/kphlib_km.vcxproj:46-49]()
- [KSystemInformer/dynimp.c:48-76]()

### 5.2 Driver Architecture and Communication

Communication between the kernel driver and user-mode components is built on top of Windows Filter Manager (`FltMgr`) filter ports and asynchronous message queues [KSystemInformer/main.c:150-168]().

- The driver initializes its core communication via `KsiInitialize` [KSystemInformer/main.c:158-167]().
- Clients are managed through connection routines and message dispatching handlers [KSystemInformer/main.c:130-180]().
- The message protocol (`kphlib`) defines request and event messages exchanged across user-kernel boundaries [kphlib/kphlib_km.vcxproj:60-75]().
- The companion DLL (`ksi.dll`) in user mode actively communicates with the driver using these ports [KSystemInformer/ksidll.vcxproj:39-50]().

For details, see [Driver Architecture and Communication](#5.2).

Sources:
- [KSystemInformer/main.c:130-180]()
- [KSystemInformer/ksidll.vcxproj:39-50]()
- [kphlib/kphlib_km.vcxproj:60-75]()

### 5.3 Context Tracking and Protection

To maintain precise awareness of processes and threads, the driver keeps an internal Client ID (CID) tracking table mapping process and thread IDs to context objects [KSystemInformer/cid_tracking.c:57-170]().

- `KphpLookupContext` and related helper functions store references to `PKPH_PROCESS_CONTEXT` and `PKPH_THREAD_CONTEXT` [KSystemInformer/cid_tracking.c:57-170]().
- Process contexts carry metadata such as protection states and sequence numbers [KSystemInformer/util.c:166-196]().
- The driver applies access validation (`KphpShouldAllowObjectAccess`) and object protections based on these contexts [KSystemInformer/protection.c:161-237]().
- Informers are implemented for process, thread, file, registry, image loading, and silos to track system events [KSystemInformer/main.c:80-104]().

For full details, see [Context Tracking and Protection](#5.3).

Sources:
- [KSystemInformer/cid_tracking.c:57-170]()
- [KSystemInformer/util.c:166-196]()
- [KSystemInformer/protection.c:161-237]()
- [KSystemInformer/main.c:80-104]()

### 5.4 Hashing and Verification

The kernel driver incorporates high-performance hashing capabilities using `BCrypt` to compute digest hashes of files and modules [KSystemInformer/hash.c:10-125]().

- Extended Attributes (EA) caching is used to optimize repeated hashing operations [KSystemInformer/hash.c:19-64]().
- Windows Authenticode signature verification is integrated to verify binary integrity [KSystemInformer/verify.c:17-40]().
- Cryptographic key material and algorithms are defined internally with strict verification routines [KSystemInformer/verify.c:41-93]().

For elaboration, see [Hashing and Verification](#5.4).

Sources:
- [KSystemInformer/hash.c:19-64]()
- [KSystemInformer/verify.c:17-93]()

---

## Kernel Runtime Utilities

The driver includes utility functions and structures optimized for kernel-mode execution:

| Utility | IRQL Constraint | Description |
|---------|-----------------|-------------|
| `KphAllocateNPaged` | ≤ DISPATCH_LEVEL | Non-paged pool allocator for kernel objects [KSystemInformer/protection.c:63-70](). |
| `KphAllocatePaged` | ≤ APC_LEVEL | Paged pool allocator usable at lower IRQL. |
| `KphBinarySearch` | ≤ HIGH_LEVEL | Sorted array binary search via `bsearch_s` [KSystemInformer/util.c:33-50](). |
| `KphQuickSort` | ≤ HIGH_LEVEL | In-place quicksort implementation via `qsort_s` [KSystemInformer/util.c:61-73](). |
| `KphSearchMemory` | ≤ HIGH_LEVEL | Pattern searching within memory buffers [KSystemInformer/util.c:86-156](). |

These utilities enforce IRQL correctness with appropriate assertions and macros from `kph.h` [KSystemInformer/include/kph.h:36-72]().

Sources:
- [KSystemInformer/include/kph.h:36-72]()
- [KSystemInformer/util.c:33-156]()
- [KSystemInformer/protection.c:63-70]()

---

## Mapping Natural Language Concepts to Driver Code Entities

This table bridges high-level system concepts to exact code symbols within the driver:

| Concept | Code Entity | Source File and Lines |
|---------|-------------|----------------------|
| Process Context Tracking | `PKPH_PROCESS_CONTEXT`, `KphGetProcessContext` | [KSystemInformer/cid_tracking.c:115-122]() |
| Thread Context Tracking | `PKPH_THREAD_CONTEXT`, `KphGetThreadContext` | [KSystemInformer/cid_tracking.c:162-169]() |
| Dynamic Import Routine | `KphDynamicImport`, `KphGetSystemRoutineAddress` | [KSystemInformer/dynimp.c:48-98]() |
| Object Access Control | `KphpShouldAllowObjectAccess` | [KSystemInformer/protection.c:161-166]() |
| Signature Verification | `KphpPublicKeys`, `KphKeyTypeProd` | [KSystemInformer/verify.c:34-46]() |
| File Hashing & EA Cache | `KphpHashEaCacheInfo` | [KSystemInformer/hash.c:108-117]() |

Sources:
- [KSystemInformer/cid_tracking.c:115-169]()
- [KSystemInformer/dynimp.c:48-98]()
- [KSystemInformer/protection.c:161-166]()
- [KSystemInformer/verify.c:34-46]()
- [KSystemInformer/hash.c:108-117]()

---

# Summary

The `KSystemInformer` kernel driver is a robust component built for system monitoring, security, and communication. Its modular subsystems provide dynamic kernel adaptation, context tracking, interprocess communication, object protection, and cryptographic verification.

For detailed discussion of each major subsystem, please explore the linked child pages:

- [Dynamic Data Configuration](#5.1)
- [Driver Architecture and Communication](#5.2)
- [Context Tracking and Protection](#5.3)
- [Hashing and Verification](#5.4)

---

*End of Section 5: Kernel Driver (KSystemInformer)*

---

