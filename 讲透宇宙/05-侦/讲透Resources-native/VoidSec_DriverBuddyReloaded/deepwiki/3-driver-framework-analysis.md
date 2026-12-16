<!-- source: DeepWiki mcp.deepwiki.com · repo VoidSec/DriverBuddyReloaded · page 3 Driver Framework Analysis · fetched 2026-11-16 -->

# Driver Framework Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/utils.py](DriverBuddyReloaded/utils.py)
- [DriverBuddyReloaded/wdf.py](DriverBuddyReloaded/wdf.py)
- [DriverBuddyReloaded/wdf_structs.py](DriverBuddyReloaded/wdf_structs.py)
- [DriverBuddyReloaded/wdm.py](DriverBuddyReloaded/wdm.py)

</details>



The **Driver Framework Analysis** subsystem is responsible for identifying the specific Windows driver architecture (WDM or WDF) and applying framework-specific reverse engineering enhancements. By recognizing the underlying framework, the plugin can automatically locate dispatch routines, apply relevant structural definitions (like `IRP` or `WDF_DRIVER_CONFIG`), and assist in identifying IOCTL handling logic.

The analysis pipeline branches after the initial driver identification in the orchestration layer [DriverBuddyReloaded/utils.py:192-205]().

## Framework Detection and Branching

The plugin determines the driver type by scanning the imports table for signature functions. Once a framework is identified, the orchestration logic in `utils.py` invokes the corresponding analysis module.

| Framework | Detection Signature (Import) | Analysis Module |
| :--- | :--- | :--- |
| **WDM** | `IoCreateDevice` or `IoCreateDeviceSecure` | `wdm.py` |
| **WDF** | `WdfVersionBind` or `WdfVersionUnbind` | `wdf.py` |
| **Mini-Filter** | `FltRegisterFilter` | (Integrated in `utils.py`) |

The following diagram illustrates the transition from high-level detection to framework-specific entity analysis:

### Framework Analysis Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Detection["Framework Detection"]
        WDM_Flow["WDM Analysis Path"]
        WDF_Flow["WDF Analysis Path"]
    end

    subgraph "Code Entity Space"
        GET_ID["get_driver_id() [utils.py]"]
        WDM_MOD["wdm.py"]
        WDF_MOD["wdf.py"]
        
        CHECK_FAKE["check_for_fake_driver_entry()"]
        LOCATE_DDC["locate_ddc()"]
        POP_WDF["populate_wdf()"]
        ADD_STRUCT["add_struct()"]
    end

    GET_ID -->|Detects WDM| WDM_MOD
    GET_ID -->|Detects WDF| WDF_MOD

    WDM_MOD --> CHECK_FAKE
    CHECK_FAKE --> LOCATE_DDC
    
    WDF_MOD --> POP_WDF
    POP_WDF --> ADD_STRUCT
```
**Sources:** [DriverBuddyReloaded/utils.py:192-205](), [DriverBuddyReloaded/wdm.py:11-17](), [DriverBuddyReloaded/wdf.py:80-84]()

---

## WDM Driver Analysis

Windows Driver Model (WDM) analysis focuses on the `DriverEntry` and the `DRIVER_OBJECT` structure. The primary goal is to locate the `MajorFunction` array, specifically the `DispatchDeviceControl` routine, which handles IOCTLs.

The analysis follows these primary steps:
1.  **Entry Point Recovery**: Identifies the "Real" `DriverEntry` if the binary uses a wrapper or stub [DriverBuddyReloaded/wdm.py:11-40]().
2.  **Dispatch Discovery**: Scans for assignments to the `MajorFunction` array (offsets `+0E0h` for `IRP_MJ_DEVICE_CONTROL`) [DriverBuddyReloaded/wdm.py:53-73]().
3.  **Structural Decoration**: Automatically applies `IRP`, `IO_STACK_LOCATION`, and `DEVICE_OBJECT` types to the dispatch function parameters and local variables [DriverBuddyReloaded/wdm.py:113-150]().

For details, see [WDM Driver Analysis (wdm.py)](#3.1).

**Sources:** [DriverBuddyReloaded/wdm.py:11-40](), [DriverBuddyReloaded/wdm.py:53-73](), [DriverBuddyReloaded/wdm.py:113-150]()

---

## WDF Driver Analysis

Windows Driver Framework (WDF/KMDF) drivers abstract many WDM complexities. Analysis here revolves around the `WDFFUNCTIONS` table, which contains pointers to the WDF API.

Key components of WDF analysis include:
1.  **Signature Matching**: Searching for the `mdfLibrary` string in data segments to locate version information [DriverBuddyReloaded/wdf.py:94-112]().
2.  **Version Mapping**: Using `wdf_structs.py` to map the specific Major/Minor version of the framework to the correct function list [DriverBuddyReloaded/wdf.py:62-76]().
3.  **Dynamic Type Creation**: Creating a `WDFFUNCTIONS` structure in the IDA database and naming the function pointers according to the framework version [DriverBuddyReloaded/wdf.py:35-60]().

The relationship between the analysis logic and the versioned metadata is shown below:

### WDF Structure Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Scanner["Segment Scanner"]
        VerMap["Version Mapper"]
        TypeLib["IDA Type Library"]
    end

    subgraph "Code Entity Space"
        POP_WDF["populate_wdf() [wdf.py]"]
        WDFS_DICT["Wdfs [wdf_structs.py]"]
        ADD_STR["add_struct() [wdf.py]"]
        WDF_OBJ["WdfStruct [wdf_structs.py]"]
    end

    POP_WDF -->|Extracts Major/Minor| VerMap
    VerMap --> WDFS_DICT
    WDFS_DICT --> WDF_OBJ
    WDF_OBJ -->|Function Names| ADD_STR
    ADD_STR -->|idc.add_struc| TypeLib
```
**Sources:** [DriverBuddyReloaded/wdf.py:80-124](), [DriverBuddyReloaded/wdf_structs.py:8-14]()

For details, see [WDF Driver Analysis (wdf.py & wdf_structs.py)](#3.2).

**Sources:** [DriverBuddyReloaded/wdf.py:35-77](), [DriverBuddyReloaded/wdf.py:80-124](), [DriverBuddyReloaded/wdf_structs.py:10-14]()

---

