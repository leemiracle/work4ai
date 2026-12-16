<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · extra page SMM / SMI Handler Analysis · fetched 2026-11-16 -->

# SMM / SMI Handler Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_smm.py](fwhunt_scan/uefi_smm.py)

</details>



## Purpose and Scope

This page documents the technical implementation of System Management Mode (SMM) and System Management Interrupt (SMI) handler analysis within the `fwhunt-scan` framework, centered around `fwhunt_scan/uefi_smm.py` [fwhunt_scan/uefi_smm.py:1-491](). The subsystem is responsible for statically identifying System Management System Table (SMST) pointers, recovering SMM protocol registrations, parsing software SMI (SW SMI) handlers, and extracting child software SMI handlers along with their associated dispatch contexts.

Sources: `[fwhunt_scan/uefi_smm.py:1-491]()`

---

## 1. SMM Protocol Mapping and `SMI_KINDS`

The analysis engine classifies SMM handlers based on UEFI SMM protocol GUIDs. The module defines a comprehensive registry mapping `SmiKind` enum members to lists of known `UefiGuid` instances [fwhunt_scan/uefi_smm.py:18-193](). These include standard protocols such as:

*   `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` and `EFI_SMM_SW_DISPATCH_PROTOCOL_GUID` (`SmiKind.SW_SMI`) [fwhunt_scan/uefi_smm.py:19-28]()
*   `EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID` (`SmiKind.USB_SMI`) [fwhunt_scan/uefi_smm.py:29-38]()
*   `EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID` (`SmiKind.SX_SMI`) [fwhunt_scan/uefi_smm.py:39-48]()
*   `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` (`SmiKind.IO_TRAP_SMI`) [fwhunt_scan/uefi_smm.py:49-58]()
*   Various power management, periodic timer, and platform-specific PCH SMI dispatch protocols [fwhunt_scan/uefi_smm.py:59-193]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        SK["SMI_KINDS Dictionary"]
        SK --> SW["SmiKind.SW_SMI"]
        SK --> USB["SmiKind.USB_SMI"]
        SK --> IO["SmiKind.IO_TRAP_SMI"]
        SW --> G1["EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"]
        USB --> G2["EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID"]
        IO --> G3["EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID"]
    end
    
    subgraph "Natural Language Space"
        N1["Software SMI Handlers"]
        N2["USB SMI Handlers"]
        N3["I/O Trap Handlers"]
    end

    N1 -.-> SW
    N2 -.-> USB
    N3 -.-> IO

    classDef default stroke:#000,fill:none;
```
*Title: SMM Protocol Mapping Architecture*

Sources: `[fwhunt_scan/uefi_smm.py:18-193]()`

---

## 2. SMST Pointer and Interface Resolution

To analyze SMM modules, the analyzer tracks references to the System Management System Table (SMST). Helper functions like `get_interface_from_bb` inspect basic blocks using `rizin` ESIL (Evaluable Strings Intermediate Language) representations to trace register assignments and stack offsets [fwhunt_scan/uefi_smm.py:196-219]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["UefiAnalyzer"] --> B["uefi_smm.py"]
        B --> C["get_interface_from_bb"]
        C --> D["get_current_insn_index"]
        C --> E["esil string analysis"]
        E --> F["Register r8 / stack offset resolution"]
    end

    classDef default stroke:#000,fill:none;
```
*Title: SMST and Interface Resolution Flow*

Sources: `[fwhunt_scan/uefi_smm.py:196-219]`, `[fwhunt_scan/uefi_analyzer.py:124-124]()`

---

## 3. SMI Handler Recovery

The identification of primary SMI handlers is driven by locating cross-references to SMM protocol GUIDs within the binary [fwhunt_scan/uefi_smm.py:220-350](). When a module invokes `SmmRegister` or equivalent dispatch protocol services, `get_smi_handlers` resolves the target callback functions and handler types [fwhunt_scan/uefi_smm.py:220-350]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        GSH["get_smi_handlers"] --> GX["get_xrefs_to_guids"]
        GX --> SMT["SMI_KINDS Lookup"]
        SMT --> RES["SmiHandler Objects"]
        RES --> HADDR["Handler Function Address"]
        RES --> HKIND["SmiKind Classification"]
    end

    classDef default stroke:#000,fill:none;
```
*Title: Control Flow of SMI Handler Recovery*

Sources: `[fwhunt_scan/uefi_smm.py:220-350]`, `[fwhunt_scan/uefi_utils.py:11-16]()`

---

## 4. Child Software SMI Handler Analysis

Child Software SMI handlers are managed via `get_child_swsmi_handlers` [fwhunt_scan/uefi_smm.py:351-491](). This function examines registration contexts passed to SW SMI dispatch protocols to extract specific configuration structures, such as `SwSmiInputValue`.

```markdown
| Data Structure / Entity | Code Representation | Role in SMM Analysis |
|-------------------------|---------------------|----------------------|
| `SmiHandler` | `fwhunt_scan.uefi_types.SmiHandler` | Represents a registered SMI callback function, its entry address, and its `SmiKind`. |
| `ChildSwSmiHandler` | `fwhunt_scan.uefi_types.ChildSwSmiHandler` | Represents nested SW SMI handlers, capturing input values and dispatch contexts. |
| `SmiKind` | `fwhunt_scan.uefi_types.SmiKind` | Enumeration of supported SMI types (SW, USB, SX, IO Trap, etc.). |
```

Sources: `[fwhunt_scan/uefi_smm.py:351-492]`, `[fwhunt_scan/uefi_types.py:30-37]()`

---

