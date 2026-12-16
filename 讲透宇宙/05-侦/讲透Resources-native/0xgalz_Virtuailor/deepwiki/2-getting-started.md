<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI.py](GUI.py)
- [Main.py](Main.py)
- [README.md](README.md)

</details>



This document covers the initial setup and basic usage workflow for Virtuailor, including GUI interaction, address range selection, and executing your first vtable reconstruction analysis. For detailed information about the underlying architecture and analysis phases, see [Architecture Overview](#3). For in-depth technical details about individual components, see [Static Analysis Phase](#4) and [Dynamic Analysis Phase](#5).

## Prerequisites and Setup

Virtuailor requires IDA Pro version 7.0 or newer with Python support. The tool supports multiple architectures:

| Architecture | File | Support Level |
|--------------|------|---------------|
| Intel x86 (32-bit) | `BPCond.py` | Full support |
| Intel x64 (64-bit) | `BPCond64.py` | Full support |
| ARM64/AArch64 | `BPCondAarch64.py` | Full support with firmware features |

**Important Version Notes:**
- IDA 7.4 and newer: Use the `master` branch
- IDA 7.0 to 7.3: Use the `beforeIDA-7.4` branch

Sources: [README.md:20-21]()

## Basic Workflow Overview

Virtuailor follows a two-phase execution model that bridges static analysis with dynamic debugging:

### "Workflow Overview"
```mermaid
flowchart TD
    USER["User"] --> SCRIPT["Execute Main.py"]
    SCRIPT --> GUI["GUI Address Range Selection"]
    GUI --> STATIC["Static Analysis Phase"]
    
    subgraph STATIC["Static Analysis Phase"]
        SCAN["Scan for Virtual Calls"]
        VTADDR["Resolve Vtable Addresses"]
        SETBP["Set Conditional Breakpoints"]
        SCAN --> VTADDR
        VTADDR --> SETBP
    end
    
    STATIC --> READY["Ready for Debugging"]
    READY --> DEBUGGER["Start IDA Debugger"]
    DEBUGGER --> DYNAMIC["Dynamic Analysis Phase"]
    
    subgraph DYNAMIC["Dynamic Analysis Phase"]
        TRIGGER["Breakpoints Trigger"]
        ANALYZE["Analyze Virtual Calls"]
        RECONSTRUCT["Reconstruct Vtables"]
        TRIGGER --> ANALYZE
        ANALYZE --> RECONSTRUCT
    end
    
    DYNAMIC --> ENHANCED["Enhanced IDA Database"]
```

Sources: [Main.py:47-58](), [README.md:5-16]()

## Step-by-Step Usage Instructions

### Step 1: Create Database Snapshot (Recommended)

Before running Virtuailor, create an IDA database snapshot to preserve your original analysis state:

1. In IDA Pro, press `Ctrl+Shift+T`
2. Create a snapshot with a descriptive name
3. This allows you to revert changes if needed

Sources: [README.md:33-34]()

### Step 2: Launch Virtuailor

Execute the main script through IDA's script runner:

1. Navigate to **File → Run script...**
2. Browse to the Virtuailor folder
3. Select and run `Main.py`

The script initializes with default address ranges covering the entire binary:

```python
start_addr_range = ida_ida.inf_get_min_ea()
end_addr_range = ida_ida.inf_get_max_ea()
```

Sources: [Main.py:48-49](), [README.md:35-36]()

### Step 3: Configure Address Range

The GUI dialog (`VirtuailorBasicGUI`) appears automatically, allowing you to specify the analysis scope:

### "GUI Address Range Selection Flow"
```mermaid
sequenceDiagram
    participant Main as "Main.py"
    participant GUI as "VirtuailorBasicGUI"
    participant User as "User"
    
    Main->>GUI: "Initialize with default range"
    GUI->>User: "Display address range dialog"
    User->>GUI: "Modify start/end addresses (optional)"
    User->>GUI: "Click OK or Cancel"
    
    alt User clicks OK
        GUI->>Main: "Return selected range"
        Main->>Main: "add_bp_to_virtual_calls(start, end)"
    else User clicks Cancel
        GUI->>Main: "Set start_line.text to 'banana'"
        Main->>Main: "Exit without analysis"
    end
```

**Address Range Options:**
- **Default (Recommended)**: Leave both fields unchanged to analyze the entire binary
- **Custom Range**: Enter specific start and end addresses in hexadecimal format (without `0x` prefix)

Sources: [GUI.py:11-46](), [Main.py:52-57]()

## GUI Component Details

The `VirtuailorBasicGUI` class provides a simple interface for address range configuration:

| Component | Purpose | Default Value |
|-----------|---------|---------------|
| Start Address Field | Beginning of analysis range | `hex(ida_ida.inf_get_min_ea())[2:]` |
| End Address Field | End of analysis range | `hex(ida_ida.inf_get_max_ea())[2:]` |
| OK Button | Confirm selection and proceed | Triggers analysis |
| Cancel Button | Abort operation | Sets sentinel value `"banana"` |

The GUI validates input by parsing hexadecimal values and passes them to the callback function defined in `Main.py`.

Sources: [GUI.py:52-61](), [Main.py:54-57]()

### Step 4: Static Analysis Execution

After confirming the address range, Virtuailor performs static analysis by scanning the specified range:

### "Static Analysis Process"
```mermaid
flowchart LR
    START["Start Address"] --> SCAN["Scan Instructions"]
    SCAN --> CHECK{"Instruction is 'call' or 'BLR'?"}
    CHECK -->|No| NEXT["next_head()"]
    NEXT --> SCAN
    CHECK -->|Yes| REGISTER{"Uses register operand?"}
    REGISTER -->|Yes| VTABLE["vtableAddress.write_vtable2file()"]
    REGISTER -->|No| NEXT
    VTABLE --> CONDITION{"Generated condition?"}
    CONDITION -->|Yes| ADDBP["AddBP.add(bp_address, cond)"]
    CONDITION -->|No| NEXT
    ADDBP --> NEXT
    NEXT --> END{"cur_addr < end?"}
    END -->|Yes| SCAN
    END -->|No| COMPLETE["Analysis Complete"]
```

The analysis identifies virtual function calls by detecting:
- `call` instructions (Intel architectures)
- `BLR` instructions (ARM64 architecture)
- Register-based operands matching the `REGISTERS` list from `vtableAddress`

Sources: [Main.py:29-38](), [Main.py:33-37]()

### Step 5: Begin Dynamic Analysis

Once static analysis completes and breakpoints are set:

1. **Start IDA Debugger**: Use your preferred debugging method (local debugger, remote GDB server for ARM64, etc.)
2. **Execute Target Program**: Run normal program execution or specific test scenarios
3. **Trigger Breakpoints**: When virtual function calls execute, conditional breakpoints will trigger
4. **Observe Reconstruction**: Watch as vtables and function names are automatically reconstructed

The dynamic phase is handled by architecture-specific breakpoint condition handlers that execute when breakpoints trigger during program execution.

Sources: [README.md:40-42]()

## Understanding Output

During execution, you will see console output indicating progress:

```
Virtuailor - Started
Virtuailor - Finished
```

After dynamic analysis completes, check the IDA database for:
- **Renamed Functions**: Virtual functions with `vfunc_` prefix
- **Vtable Structures**: New structures with `vtable_` prefix  
- **Enhanced Assembly**: Structure offsets added to indirect calls
- **Cross-References**: Xrefs connecting virtual calls to their targets

Sources: [Main.py:55-57](), [README.md:47-77]()

## Next Steps

After completing your first Virtuailor analysis:

1. **Review Results**: Examine the created vtable structures and renamed functions
2. **Clean Up**: Remove breakpoints from the IDA breakpoint list if no longer needed
3. **Advanced Usage**: For detailed understanding of the analysis phases, see [Static Analysis Phase](#4) and [Dynamic Analysis Phase](#5)
4. **Architecture-Specific Features**: For ARM64 firmware analysis features, see [ARM64 Handler](#5.3)

Sources: [README.md:43-44]()

---

