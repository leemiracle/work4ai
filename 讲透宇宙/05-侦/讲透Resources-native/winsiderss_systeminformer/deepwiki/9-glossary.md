<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KSystemInformer/cid_tracking.c](KSystemInformer/cid_tracking.c)
- [KSystemInformer/dynimp.c](KSystemInformer/dynimp.c)
- [KSystemInformer/hash.c](KSystemInformer/hash.c)
- [KSystemInformer/include/kph.h](KSystemInformer/include/kph.h)
- [KSystemInformer/include/ntfill.h](KSystemInformer/include/ntfill.h)
- [KSystemInformer/main.c](KSystemInformer/main.c)
- [KSystemInformer/protection.c](KSystemInformer/protection.c)
- [KSystemInformer/util.c](KSystemInformer/util.c)
- [KSystemInformer/verify.c](KSystemInformer/verify.c)
- [SystemInformer/SystemInformer.def](SystemInformer/SystemInformer.def)
- [SystemInformer/actions.c](SystemInformer/actions.c)
- [SystemInformer/runas.c](SystemInformer/runas.c)
- [phlib/basesup.c](phlib/basesup.c)
- [phlib/include/phbasesup.h](phlib/include/phbasesup.h)
- [phlib/include/phnative.h](phlib/include/phnative.h)
- [phlib/include/phnativeinl.h](phlib/include/phnativeinl.h)
- [phlib/include/phsup.h](phlib/include/phsup.h)
- [phlib/include/phutil.h](phlib/include/phutil.h)
- [phlib/native.c](phlib/native.c)
- [phlib/util.c](phlib/util.c)
- [phnt/include/ntbcd.h](phnt/include/ntbcd.h)
- [phnt/include/ntdbg.h](phnt/include/ntdbg.h)
- [phnt/include/ntexapi.h](phnt/include/ntexapi.h)
- [phnt/include/ntioapi.h](phnt/include/ntioapi.h)
- [phnt/include/ntkeapi.h](phnt/include/ntkeapi.h)
- [phnt/include/ntldr.h](phnt/include/ntldr.h)
- [phnt/include/ntlpcapi.h](phnt/include/ntlpcapi.h)
- [phnt/include/ntmisc.h](phnt/include/ntmisc.h)
- [phnt/include/ntmmapi.h](phnt/include/ntmmapi.h)
- [phnt/include/ntobapi.h](phnt/include/ntobapi.h)
- [phnt/include/ntpebteb.h](phnt/include/ntpebteb.h)
- [phnt/include/ntpoapi.h](phnt/include/ntpoapi.h)
- [phnt/include/ntpsapi.h](phnt/include/ntpsapi.h)
- [phnt/include/ntregapi.h](phnt/include/ntregapi.h)
- [phnt/include/ntrtl.h](phnt/include/ntrtl.h)
- [phnt/include/ntsam.h](phnt/include/ntsam.h)
- [phnt/include/ntseapi.h](phnt/include/ntseapi.h)
- [phnt/include/nttmapi.h](phnt/include/nttmapi.h)
- [phnt/include/ntuser.h](phnt/include/ntuser.h)
- [phnt/include/ntwmi.h](phnt/include/ntwmi.h)
- [phnt/include/ntwow64.h](phnt/include/ntwow64.h)
- [phnt/include/ntxcapi.h](phnt/include/ntxcapi.h)
- [phnt/include/ntzwapi.h](phnt/include/ntzwapi.h)
- [phnt/include/phnt_ntdef.h](phnt/include/phnt_ntdef.h)
- [plugins/AgentTools/AgentTools.vcxproj](plugins/AgentTools/AgentTools.vcxproj)
- [plugins/AgentTools/AgentTools.vcxproj.filters](plugins/AgentTools/AgentTools.vcxproj.filters)
- [plugins/AgentTools/CMakeLists.txt](plugins/AgentTools/CMakeLists.txt)
- [plugins/AgentTools/agenttools.h](plugins/AgentTools/agenttools.h)
- [plugins/AgentTools/main.c](plugins/AgentTools/main.c)
- [plugins/AgentTools/schema.c](plugins/AgentTools/schema.c)
- [plugins/AgentTools/toolmem.c](plugins/AgentTools/toolmem.c)
- [plugins/AgentTools/toolmod.c](plugins/AgentTools/toolmod.c)
- [plugins/AgentTools/toolnet.c](plugins/AgentTools/toolnet.c)
- [plugins/AgentTools/toolpe.c](plugins/AgentTools/toolpe.c)
- [plugins/AgentTools/toolproc.c](plugins/AgentTools/toolproc.c)
- [plugins/AgentTools/tools.c](plugins/AgentTools/tools.c)
- [plugins/AgentTools/toolstart.c](plugins/AgentTools/toolstart.c)
- [plugins/AgentTools/toolsvc.c](plugins/AgentTools/toolsvc.c)
- [plugins/AgentTools/toolsys.c](plugins/AgentTools/toolsys.c)
- [plugins/AgentTools/toolthrd.c](plugins/AgentTools/toolthrd.c)
- [plugins/AgentTools/toolwnd.c](plugins/AgentTools/toolwnd.c)

</details>



This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts required for an onboarding engineer to navigate System Informer. Each entry includes precise code pointers to relevant files, classes, or functions.

## Core Concepts

### PHLIB
PHLIB (Process Hacker Library) is the core utility library for System Informer. It provides memory management, threading primitives, native API wrappers, GUI support, and image analysis. It forms the foundational layer utilized by both the main application and plugins.

- Memory allocation (`PhAllocate`, `PhFree`)
- Threading constructs (`PhCreateThread`, `PhQueueUserWorkItem`)
- Native Windows API abstractions for process, thread, and handle management
- GUI utilities (window positioning, DPI scaling)
- Core data structures (strings, lists, hashtables)

**References:** [phlib/basesup.c:1-193](), [phlib/native.c:1-228](), [phlib/util.c:1-228]()  
Sources: [phlib/basesup.c:1-193](), [phlib/native.c:1-228](), [phlib/util.c:1-228]()

### NT Native API
The NT Native API refers to the low-level system call interfaces (`Nt*` and `Zw*` routines) used to interact directly with the Windows kernel. These routines bypass Win32 subsystem wrappers to query system information, manage security objects, control process and thread execution, and handle environment variables.

- Lower-level alternative to standard Win32 APIs.
- Encapsulated and declared via the `phnt` header collection.
- Includes routines such as `NtQuerySecurityObject` [phlib/native.c:154-160](), `NtDelayExecution` [phnt/include/ntexapi.h:47-50](), and `NtQuerySystemEnvironmentValue` [phnt/include/ntexapi.h:70-75]().

**References:** [phnt/include/ntexapi.h:47-116](), [phnt/include/ntpsapi.h:172-196](), [phlib/native.c:137-208]()  
Sources: [phnt/include/ntexapi.h:47-116](), [phnt/include/ntpsapi.h:172-196](), [phlib/native.c:137-208]()

### KSystemInformer (KPH)
KSystemInformer is the companion kernel-mode driver (`KSystemInformer.sys`) that provides elevated system access required for advanced operations like process protection, handle stripping, kernel event tracking, and direct memory analysis.

- Implements filter port communication protocols [KSystemInformer/include/kph.h:1-155]()
- Manages process and thread context tracking
- Enforces object handle protections

**References:** [KSystemInformer/include/kph.h:1-155]()  
Sources: [KSystemInformer/include/kph.h:1-155]()

### Dynamic Data (DynData)
Dynamic Data refers to the version-agnostic kernel offset and structure system used by `KSystemInformer` to remain compatible across different builds of `ntoskrnl.exe`. 

- Defined via version offset XML databases.
- Generated into C source files during the build process.
- Activated at runtime via `KphActivateDynData`.

```mermaid
graph TD
    A["kphdyn.xml"] --> B["DynData.cs"]
    B --> C["kphdyn.c"]
    C --> D["KSystemInformer"]
    D --> E["KphActivateDynData()"]
    E --> F["ntoskrnl.exe"]
```
Sources: [KSystemInformer/include/kph.h:1-155]()

---

## Data Structures and Types

### PH_RECTANGLE
A geometry structure used across the GUI subsystem for window positioning and sizing, decoupling layouts from Win32 `RECT` edge definitions:

| Field | Type | Description |
|---|---|---|
| `Left` | `LONG` | X-coordinate of the upper-left corner [phlib/include/phutil.h:63-64]() |
| `Top` | `LONG` | Y-coordinate of the upper-left corner [phlib/include/phutil.h:65-66]() |
| `Width` | `LONG` | Width of the rectangle [phlib/include/phutil.h:71-72]() |
| `Height` | `LONG` | Height of the rectangle [phlib/include/phutil.h:73-74]() |

```mermaid
classDiagram
    class PH_INTEGER_PAIR {
        +LONG X
        +LONG Y
    }
    class PH_RECTANGLE {
        +LONG Left
        +LONG Top
        +LONG Width
        +LONG Height
    }
    class RECT {
        +LONG left
        +LONG top
        +LONG right
        +LONG bottom
    }
    PH_RECTANGLE --> PH_INTEGER_PAIR : "Position & Size"
    PH_RECTANGLE <--> RECT : "PhRectToRectangle / PhRectangleToRect"
```
**References:** [phlib/include/phutil.h:28-76](), [phlib/include/phutil.h:84-114]()  
Sources: [phlib/include/phutil.h:28-76](), [phlib/include/phutil.h:84-114]()

### SECURITY_DESCRIPTOR
A Windows security structure containing ownership, group assignment, Discretionary Access Control Lists (DACL), and System Access Control Lists (SACL). Accessed and manipulated via `PhGetObjectSecurity` and `PhSetObjectSecurity` [phlib/native.c:137-208]().

**References:** [phlib/native.c:137-208]()  
Sources: [phlib/native.c:137-208]()

### PH_TOKEN_ATTRIBUTES
Encapsulates security token state for processes and threads, tracking elevation state and user SID:

| Field | Description |
|---|---|
| `TokenHandle` | Handle to the access token [phlib/include/phnative.h:90]() |
| `Elevated` | Bitfield indicating whether the token is elevated [phlib/include/phnative.h:93]() |
| `ElevationType` | Token elevation classification [phlib/include/phnative.h:94]() |
| `TokenSid` | Pointer to the associated security identifier [phlib/include/phnative.h:98]() |

**References:** [phlib/include/phnative.h:88-99]()  
Sources: [phlib/include/phnative.h:88-99]()

---

## Functions and Macros

### PhGetObjectSecurity / PhSetObjectSecurity
Wrappers around `NtQuerySecurityObject` and `NtSetSecurityObject`. Automatically handles dynamic buffer sizing and re-allocation when querying security descriptors from kernel objects [phlib/native.c:137-208]().

**References:** [phlib/native.c:137-208]()  
Sources: [phlib/native.c:137-208]()

### PhMergeSystemAcls
Merges two system ACLs (`SACL`) by overlaying specific security information layers (such as integrity levels or trust labels) while retaining lower-priority audit entries [phlib/native.c:227-228]().

**References:** [phlib/native.c:227-228]()  
Sources: [phlib/native.c:227-228]()

### PhOpenProcessWithQueryAccess
Attempts to open a process handle using a fallback sequence starting with full query rights down to `PROCESS_QUERY_LIMITED_INFORMATION` [phlib/include/phnative.h:147-179]().

**References:** [phlib/include/phnative.h:147-179]()  
Sources: [phlib/include/phnative.h:147-179]()

### RTL Pointer Arithmetic Macros
Type-safe macro implementations for pointer offset calculations and alignment tests provided in `ntrtl.h`:
- `RTL_PTR_ADD` [phnt/include/ntrtl.h:89-91]()
- `RTL_PTR_SUBTRACT` [phnt/include/ntrtl.h:102-104]()
- `RTL_IS_POWER_OF_TWO` [phnt/include/ntrtl.h:131]()

**References:** [phnt/include/ntrtl.h:68-132]()  
Sources: [phnt/include/ntrtl.h:68-132]()

---

## Abbreviations and Jargon

| Abbreviation | Meaning |
|---|---|
| `ACE` | Access Control Entry |
| `DACL` | Discretionary Access Control List |
| `SACL` | System Access Control List |
| `PID` | Process Identifier [phlib/include/phnative.h:19-27]() |
| `TID` | Thread Identifier |
| `TEB` | Thread Environment Block [phnt/include/ntexapi.h:10]() |
| `PEB` | Process Environment Block |
| `ETW` | Event Tracing for Windows |
| `WFP` | Windows Filtering Platform |
| `IRQL` | Interrupt Request Level [KSystemInformer/include/kph.h:38-63]() |

Sources: [phlib/include/phnative.h:19-27](), [phnt/include/ntexapi.h:10](), [KSystemInformer/include/kph.h:38-63]()

---

## Bridging Natural Language to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Concept Space"]
        A["Process Query Utility"]
        B["Security Descriptor Query"]
        C["Thread Creation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        D["PhOpenProcessWithQueryAccess() [phlib/include/phnative.h]"]
        E["PhGetObjectSecurity() [phlib/native.c]"]
        F["PhCreateUserThread() [phlib/include/phbasesup.h]"]
    end

    A --> D
    B --> E
    C --> F
```
Sources: [phlib/include/phnative.h:147-179](), [phlib/native.c:137-187](), [phlib/include/phbasesup.h:50-62]()

```mermaid
graph LR
    subgraph AgentTools["AgentTools Plugin Domain"]
        X1["AtActionGetProcess [plugins/AgentTools/schema.c]"] --> X2["AtActionGetProcessTokens [plugins/AgentTools/schema.c]"]
        X2 --> X3["PhOpenProcess() [phlib/include/phnative.h]"]
    end
```
Sources: [plugins/AgentTools/schema.c:26-28](), [plugins/AgentTools/schema.c:66-68](), [phlib/include/phnative.h:122-126]()