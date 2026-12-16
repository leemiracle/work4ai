# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to Virtuailor, covering its purpose, core functionality, and system architecture. It explains what Virtuailor does for C++ virtual table reconstruction and why it's valuable for reverse engineering workflows.

For detailed usage instructions and installation steps, see [Getting Started](#2). For in-depth technical details about the static analysis components, see [Static Analysis Phase](#4). For dynamic analysis implementation details, see [Dynamic Analysis Phase](#5).

## What is Virtuailor

Virtuailor is an IDAPython tool designed to reconstruct C++ virtual function tables (vtables) during reverse engineering. It addresses one of the most challenging aspects of C++ binary analysis: understanding object-oriented program structure when virtual function calls appear as indirect calls in the disassembly.

The tool operates by bridging the gap between static analysis limitations and runtime behavior, using IDA Pro's debugging capabilities to capture actual vtable addresses and virtual function invocations during program execution.

**Core System Components:**

```mermaid
graph TB
    MainPy["Main.py<br/>Orchestrator"] --> VtableAddressPy["vtableAddress.py<br/>Analysis Engine"]
    MainPy --> GuiPy["GUI.py<br/>Range Selection"]
    MainPy --> AddBPPy["AddBP.py<br/>Breakpoint Manager"]
    
    VtableAddressPy --> AddBPPy
    AddBPPy --> IdaDebugger["IDA Debugger"]
    
    IdaDebugger --> BPCond32["BPCond.py<br/>x86-32 Handler"]
    IdaDebugger --> BPCond64["BPCond64.py<br/>x86-64 Handler"] 
    IdaDebugger --> BPCondArm["BPCondAarch64.py<br/>ARM64 Handler"]
    
    BPCond32 --> IdaDatabase["IDA Database<br/>Structures & Names"]
    BPCond64 --> IdaDatabase
    BPCondArm --> IdaDatabase
```

Sources: [README.md:1-17](), system architecture diagrams provided in context

## Two-Phase Analysis Approach

Virtuailor implements a hybrid static-dynamic analysis methodology consisting of two distinct phases that work together to reconstruct C++ object-oriented program structure.

### Static Analysis Phase

The static phase identifies potential virtual function call sites and prepares the debugging environment:

- **Indirect Call Detection**: Scans instructions to identify `call` (Intel) and `BLR` (ARM64) instructions that use register-based addressing
- **Vtable Address Resolution**: Analyzes the context around indirect calls to determine vtable addresses
- **Conditional Breakpoint Placement**: Generates architecture-specific breakpoint conditions and installs them in IDA Pro

### Dynamic Analysis Phase  

The dynamic phase executes during program debugging to capture actual vtable information:

- **Runtime Address Capture**: Extracts actual vtable and function addresses when breakpoints trigger
- **Structure Creation**: Builds IDA Pro structures representing vtable layouts
- **Function Renaming**: Applies systematic naming conventions (`vtable_`, `vfunc_`) to discovered elements
- **Cross-Reference Addition**: Links indirect call sites to their target virtual functions

**Analysis Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "Main.py"
    participant VtableAddressPy as "vtableAddress.py"
    participant AddBPPy as "AddBP.py"
    participant BPCondPy as "BPCond*.py"
    participant IdaPro as "IDA Pro"
    
    Note over User,IdaPro: Static Phase
    User->>MainPy: "Execute add_bp_to_virtual_calls()"
    MainPy->>VtableAddressPy: "write_vtable2file()"
    VtableAddressPy->>AddBPPy: "add() with condition"
    AddBPPy->>IdaPro: "Set conditional breakpoint"
    
    Note over User,IdaPro: Dynamic Phase
    User->>IdaPro: "Start debugging"
    IdaPro->>BPCondPy: "Breakpoint condition triggered"
    BPCondPy->>IdaPro: "Create vtable structure"
    BPCondPy->>IdaPro: "Rename functions & vtables"
    BPCondPy->>IdaPro: "Add cross-references"
```

Sources: [README.md:7-16](), [README.md:25-31]()

## Key Capabilities

Virtuailor provides several key capabilities for C++ reverse engineering:

| Capability | Implementation | Files Involved |
|------------|----------------|----------------|
| **Vtable Structure Creation** | Builds IDA structures from runtime vtable data | `BPCond*.py` |
| **Function Renaming** | Applies `vfunc_` prefix with segment offsets | `BPCond*.py` |
| **Vtable Renaming** | Applies `vtable_` prefix to data section addresses | `BPCond*.py` |
| **Assembly Enhancement** | Adds structure offsets to indirect calls | `BPCond*.py` |
| **Cross-Reference Addition** | Links call sites to virtual function targets | `BPCond*.py` |
| **ARM64 Firmware Support** | Handles undefined vtables in firmware contexts | `BPCondAarch64.py` |

The naming convention uses segment offsets rather than full addresses to accommodate Position Independent Executable (PIE) binaries with Address Space Layout Randomization (ASLR).

Sources: [README.md:49-78]()

## Supported Architectures

Virtuailor supports three major architectures through dedicated handler modules:

**Architecture Support Matrix:**

```mermaid
graph LR
    VtableAddressPy["vtableAddress.py<br/>Architecture Detection"] --> Intel32["Intel x86-32<br/>BPCond.py"]
    VtableAddressPy --> Intel64["Intel x86-64<br/>BPCond64.py"]
    VtableAddressPy --> ARM64["AArch64<br/>BPCondAarch64.py"]
    
    Intel32 --> Features32["• call instruction detection<br/>• EAX/ECX register handling<br/>• 32-bit address space"]
    Intel64 --> Features64["• call instruction detection<br/>• RAX/RCX register handling<br/>• 64-bit address space"]
    ARM64 --> FeaturesARM["• BLR instruction detection<br/>• X0-X30 register handling<br/>• Firmware vtable fixes"]
```

Each architecture handler implements:
- **Instruction Pattern Recognition**: Architecture-specific virtual call patterns
- **Register Context Analysis**: Platform-appropriate register usage for vtable addressing  
- **Breakpoint Condition Generation**: Architecture-specific debugging conditions
- **Address Resolution**: Platform-appropriate pointer dereferencing

The ARM64 implementation includes additional firmware-specific features for handling undefined vtables commonly found in embedded systems.

Sources: [README.md:4](), [README.md:16](), [README.md:41]()

## Integration with IDA Pro

Virtuailor integrates deeply with IDA Pro through multiple API layers:

- **IDC Module**: Basic IDA commands for address ranges and execution control ([Main.py:28-29]())
- **IDAAPI Module**: Advanced programmatic control of IDA Pro features
- **IDAUTILS Module**: Utility functions for binary analysis operations
- **IDA Debugger**: Conditional breakpoint management and runtime control

The tool requires IDA Pro version 7.0 or higher, with different branches supporting different version ranges. The master branch targets IDA Pro 7.5, while the `beforeIDA-7.4` branch supports older versions.

Sources: [README.md:20-21]()

---

# Page: Getting Started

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.py](Main.py)
- [README.md](README.md)

</details>



This document provides a high-level view of Virtuailor's system architecture, explaining how its components work together to reconstruct C++ virtual function tables through static analysis and dynamic instrumentation. This page focuses on the overall system design and component relationships.

For detailed implementation of the static analysis workflow, see [Static Analysis Phase](#4). For dynamic analysis specifics, see [Dynamic Analysis Phase](#5). For getting started with basic usage, see [Getting Started](#2).

## Two-Phase Architecture

Virtuailor implements a dual-phase approach to vtable reconstruction:

1. **Static Analysis Phase**: Scans binary code to identify potential virtual function calls and instruments them with conditional breakpoints
2. **Dynamic Analysis Phase**: Executes the instrumented program to capture actual vtable information and reconstruct C++ object structures

### Static Analysis Phase Components

```mermaid
graph TD
    Main["Main.py<br/>Orchestrator"] --> GUI["GUI.py<br/>Address Range Selection"]
    Main --> vtableAddress["vtableAddress.py<br/>Virtual Call Analysis"]
    vtableAddress --> AddBP["AddBP.py<br/>Breakpoint Management"]
    
    Main --> |"Scans instructions"| VirtualCalls["Virtual Call Detection<br/>call/BLR instructions"]
    VirtualCalls --> |"Register-based calls"| vtableAddress
    vtableAddress --> |"Generates conditions"| BreakpointConditions["Architecture-specific<br/>Breakpoint Conditions"]
    BreakpointConditions --> AddBP
```

**Static Analysis Workflow**
- `Main.py` orchestrates the entire process and scans for virtual function calls
- `GUI.py` provides user interface for selecting analysis address ranges  
- `vtableAddress.py` analyzes potential virtual calls and generates breakpoint conditions
- `AddBP.py` manages the creation of conditional breakpoints in IDA Pro

Sources: [Main.py:29-38](), [README.md:7-9]()

### Dynamic Analysis Phase Components

```mermaid
graph TD
    Debugger["IDA Debugger<br/>Program Execution"] --> |"Breakpoint hits"| ArchHandlers["Architecture-specific<br/>Condition Handlers"]
    
    ArchHandlers --> BPCond["BPCond.py<br/>Intel 32-bit Handler"]
    ArchHandlers --> BPCond64["BPCond64.py<br/>Intel 64-bit Handler"] 
    ArchHandlers --> BPCondArm["BPCondAarch64.py<br/>ARM64 Handler"]
    
    BPCond --> DatabaseEnhancement["IDA Database<br/>Enhancement"]
    BPCond64 --> DatabaseEnhancement
    BPCondArm --> DatabaseEnhancement
    
    DatabaseEnhancement --> VtableStructures["Vtable Structure<br/>Creation"]
    DatabaseEnhancement --> FunctionRename["Function/Vtable<br/>Renaming"]
    DatabaseEnhancement --> CrossReferences["Cross-reference<br/>Addition"]
```

**Dynamic Analysis Workflow**
- Architecture-specific handlers (`BPCond.py`, `BPCond64.py`, `BPCondAarch64.py`) process breakpoint hits
- Handlers extract runtime information about vtables and virtual function calls
- IDA Pro database is enhanced with reconstructed structures, renamed functions, and cross-references

Sources: [README.md:11-16]()

## Core Component Relationships

The following diagram shows how the main components interact across both phases:

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main.py"
    participant GUI as "GUI.py"
    participant vtAddr as "vtableAddress.py"
    participant AddBP as "AddBP.py"
    participant IDADebugger as "IDA Debugger"
    participant BPCondHandler as "BPCond*.py"
    participant IDADatabase as "IDA Database"
    
    Note over User, IDADatabase: Static Analysis Phase
    User->>Main: "Execute script"
    Main->>GUI: "Show address range dialog"
    User->>GUI: "Select analysis range"
    GUI-->>Main: "Return start/end addresses"
    
    loop "Scan address range"
        Main->>Main: "Detect virtual calls (call/BLR)"
        Main->>vtAddr: "write_vtable2file(cur_addr)"
        vtAddr-->>Main: "Return condition & bp_address"
        Main->>AddBP: "add(bp_address, condition)"
        AddBP->>IDADebugger: "Set conditional breakpoint"
    end
    
    Note over User, IDADatabase: Dynamic Analysis Phase
    User->>IDADebugger: "Start program execution"
    
    loop "During execution"
        IDADebugger->>BPCondHandler: "Trigger breakpoint condition"
        BPCondHandler->>BPCondHandler: "Extract vtable/function info"
        BPCondHandler->>IDADatabase: "Create vtable structures"
        BPCondHandler->>IDADatabase: "Rename functions & vtables"
        BPCondHandler->>IDADatabase: "Add cross-references"
    end
```

Sources: [Main.py:29-38](), [README.md:18-41]()

## Architecture-Specific Implementation

Virtuailor supports multiple CPU architectures through specialized breakpoint condition handlers:

| Architecture | Handler File | Key Features |
|--------------|--------------|--------------|
| Intel 32-bit | `BPCond.py` | 32-bit register handling, x86 calling conventions |
| Intel 64-bit | `BPCond64.py` | 64-bit register handling, x64 calling conventions |
| ARM64 | `BPCondAarch64.py` | ARM64 register handling, firmware-specific vtable fixes |

### Architecture Detection and Condition Generation

```mermaid
flowchart TD
    vtableAddress["vtableAddress.py<br/>Core Analysis Engine"] --> ArchDetect["Architecture Detection<br/>CPU type identification"]
    
    ArchDetect --> |"Intel 32-bit"| Template32["Generate 32-bit<br/>Breakpoint Template"]
    ArchDetect --> |"Intel 64-bit"| Template64["Generate 64-bit<br/>Breakpoint Template"] 
    ArchDetect --> |"ARM64"| TemplateArm["Generate ARM64<br/>Breakpoint Template"]
    
    Template32 --> BPCond["BPCond.py<br/>Runtime Handler"]
    Template64 --> BPCond64["BPCond64.py<br/>Runtime Handler"]
    TemplateArm --> BPCondArm["BPCondAarch64.py<br/>Runtime Handler + Fixes"]
    
    BPCond --> IDAStructures["IDA Structures<br/>& Cross-references"]
    BPCond64 --> IDAStructures
    BPCondArm --> IDAStructures
```

The `vtableAddress.py` module serves as the central analysis engine that:
- Detects the target architecture
- Analyzes virtual call patterns specific to each architecture
- Generates appropriate breakpoint conditions for runtime handlers

Sources: [Main.py:11](), [README.md:4]()

## Data Flow and Transformation Pipeline

The following diagram illustrates how data flows through Virtuailor's transformation pipeline:

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        Binary["Target Binary<br/>C++ Virtual Calls"]
        AddressRange["User-Selected<br/>Address Range"]
    end
    
    subgraph StaticAnalysis["Static Analysis"]
        InstructionScan["Instruction Scanning<br/>call/BLR detection"]
        VirtualCallHeuristic["Virtual Call Heuristic<br/>Register-based detection"]
        VtableResolution["Vtable Address<br/>Resolution Logic"]
    end
    
    subgraph BreakpointSystem["Breakpoint System"]
        ConditionGeneration["Architecture-specific<br/>Condition Generation"]
        BreakpointPlacement["Conditional Breakpoint<br/>Placement in IDA"]
    end
    
    subgraph RuntimeAnalysis["Runtime Analysis"]
        RegisterExtraction["Register/Memory<br/>Value Extraction"]
        AddressResolution["Address Resolution<br/>vtable + function mapping"]
        NameGeneration["Name Generation<br/>vtable_X, vfunc_Y pattern"]
    end
    
    subgraph DatabaseEnhancement["Database Enhancement"]
        StructureCreation["Vtable Structure<br/>Creation"]
        FunctionRenaming["Function & Vtable<br/>Renaming"]
        CrossReferenceAddition["Cross-reference<br/>Addition"]
        CommentGeneration["Member Comments<br/>Call origin tracking"]
    end
    
    Binary --> InstructionScan
    AddressRange --> InstructionScan
    InstructionScan --> VirtualCallHeuristic
    VirtualCallHeuristic --> VtableResolution
    VtableResolution --> ConditionGeneration
    ConditionGeneration --> BreakpointPlacement
    
    BreakpointPlacement -.->|"Runtime Trigger"| RegisterExtraction
    RegisterExtraction --> AddressResolution
    AddressResolution --> NameGeneration
    NameGeneration --> StructureCreation
    NameGeneration --> FunctionRenaming
    StructureCreation --> CrossReferenceAddition
    FunctionRenaming --> CommentGeneration
```

**Key Data Transformations:**
1. **Binary Instructions** → **Virtual Call Candidates** via heuristic matching
2. **Virtual Call Addresses** → **Breakpoint Conditions** via architecture-specific templates  
3. **Runtime Register Values** → **Vtable/Function Addresses** via memory analysis
4. **Memory Addresses** → **Named Structures** via systematic naming conventions
5. **Function Calls** → **Cross-references** via call origin tracking

Sources: [Main.py:33-37](), [README.md:47-77]()

## Integration with IDA Pro

Virtuailor integrates deeply with IDA Pro through multiple API interfaces:

### IDA Pro API Usage
- **idc**: Basic IDA operations (instruction analysis, address navigation)
- **idaapi**: Advanced IDA operations (breakpoint management, database modification)
- **idautils**: Utility functions for iteration and cross-reference handling

### Database Modifications
- Creates vtable structures with member function pointers
- Renames functions using `vtable_` and `vfunc_` naming conventions
- Adds cross-references from call sites to virtual functions
- Enhances assembly with structure offset information

Sources: [Main.py:2-4](), [README.md:49-77]()

---

# Page: Static Analysis Phase

# Static Analysis Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AddBP.py](AddBP.py)
- [Main.py](Main.py)
- [vtableAddress.py](vtableAddress.py)

</details>



## Purpose and Scope

The static analysis phase is the first stage of Virtuailor's vtable reconstruction process. This phase analyzes the target binary statically to identify potential virtual function calls, resolve their vtable addresses, and prepare conditional breakpoints for dynamic execution. The static analysis operates entirely within IDA Pro's database without requiring program execution.

For information about the dynamic execution that follows this phase, see [Dynamic Analysis Phase](#5). For the overall system architecture context, see [Architecture Overview](#3).

## Static Analysis Workflow

The static analysis phase follows a systematic workflow orchestrated by `Main.py` and executed across user-defined address ranges.

### Workflow Overview

```mermaid
flowchart TD
    START["User Executes Main.py"] --> GUI["GUI.VirtuailorBasicGUI"]
    GUI --> RANGE["User Selects Address Range"]
    RANGE --> SCAN["add_bp_to_virtual_calls()"]
    
    SCAN --> DETECT{"Virtual Call Detected?"}
    DETECT -->|"call/BLR with register"| ANALYZE["vtableAddress.write_vtable2file()"]
    DETECT -->|"No"| NEXT["Move to next instruction"]
    
    ANALYZE --> RESOLVE["get_con2_var_or_num()"]
    RESOLVE --> SUCCESS{"Resolution Success?"}
    SUCCESS -->|"Yes"| CONDITION["get_bp_condition()"]
    SUCCESS -->|"No"| NEXT
    
    CONDITION --> BP["AddBP.add()"]
    BP --> NEXT
    NEXT --> MORE{"More instructions?"}
    MORE -->|"Yes"| SCAN
    MORE -->|"No"| END["Analysis Complete"]
```

Sources: [Main.py:29-38](), [Main.py:47-58](), [vtableAddress.py:121-162]()

### Main Orchestration Process

The orchestration begins in `Main.py` with address range selection and systematic instruction scanning:

```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "Main.py"
    participant G as "GUI.VirtuailorBasicGUI"
    participant V as "vtableAddress"
    participant A as "AddBP"
    
    U->>M: "Execute Main.py"
    M->>G: "VirtuailorBasicGUI(set_values, ranges)"
    G->>U: "Display address range dialog"
    U->>G: "Select start/end addresses"
    G->>M: "Return selected range"
    
    loop "For each instruction in range"
        M->>M: "Check instruction mnemonic"
        alt "Virtual call detected"
            M->>V: "write_vtable2file(cur_addr)"
            V->>V: "Analyze vtable address"
            V->>M: "Return condition, bp_address"
            M->>A: "add(bp_address, condition)"
        end
    end
```

Sources: [Main.py:47-58](), [GUI.py](), [Main.py:29-38]()

## Virtual Call Detection

The system identifies virtual function calls by examining instruction mnemonics and operands for register-based indirect calls.

### Detection Criteria

Virtual calls are detected using these criteria in `add_bp_to_virtual_calls()`:

| Architecture | Instruction | Operand Pattern |
|--------------|-------------|-----------------|
| Intel | `call` | Register from `REGISTERS` list |
| ARM64 | `BLR` | Register from `REGISTERS` list |

The `REGISTERS` constant defines supported registers across architectures:

```mermaid
graph TB
    REGS["REGISTERS constant"] --> INTEL32["Intel 32-bit<br/>eax, ebx, ecx, edx"]
    REGS --> INTEL64["Intel 64-bit<br/>rax, rbx, rcx, rdx, rdi, rsi, r8-r15"]
    REGS --> ARM64["ARM64<br/>X0-X31"]
    
    DETECT["Virtual Call Detection"] --> CHECK{"Instruction mnemonic?"}
    CHECK -->|"call"| INTEL_CHECK["Check Intel registers"]
    CHECK -->|"BLR"| ARM_CHECK["Check ARM registers"]
    
    INTEL_CHECK --> MATCH1{"Register match?"}
    ARM_CHECK --> MATCH2{"Register match?"}
    MATCH1 -->|"Yes"| PROCESS["Process as virtual call"]
    MATCH2 -->|"Yes"| PROCESS
```

Sources: [vtableAddress.py:11-13](), [Main.py:33-37]()

## Vtable Address Resolution

The core analysis engine `vtableAddress.py` resolves vtable addresses by tracing register assignments backward from virtual call sites.

### Architecture Detection

The system first determines the target architecture and address size:

```mermaid
flowchart TD
    START["get_processor_architecture()"] --> INFO["idaapi.get_inf_structure()"]
    INFO --> PROC{"procName?"}
    PROC -->|"ARM"| ARM_ARCH["arch = 'ARM'"]
    PROC -->|"Other"| INTEL_ARCH["arch = 'Intel'"]
    
    ARM_ARCH --> BITS{"is_64bit()?"}
    INTEL_ARCH --> BITS
    BITS -->|"Yes"| ARCH64["Return (arch, True)"]
    BITS -->|"No"| ARCH32["Return (arch, False)"]
    ARCH32 --> CHECK_ARM{"ARM 32-bit?"}
    CHECK_ARM -->|"Yes"| ERROR["Return ('Error', False)"]
    CHECK_ARM -->|"No"| ARCH32
```

Sources: [vtableAddress.py:16-26]()

### Register Tracing Algorithm

The `get_con2_var_or_num()` function implements backward tracing to find vtable register assignments:

```mermaid
flowchart TD
    ENTRY["get_con2_var_or_num(register, cur_addr)"] --> INIT["start_addr = function start<br/>cur_addr = prev_head(cur_addr)"]
    INIT --> ARCH["get_arch_dct()"]
    ARCH --> LOOP{"cur_addr >= start_addr?"}
    
    LOOP -->|"Yes"| CHECK_INSN{"Instruction type?"}
    LOOP -->|"No"| FAIL["Return 'out of the function', -1"]
    
    CHECK_INSN -->|"mov/LDR + target register"| PARSE["Parse operand"]
    CHECK_INSN -->|"call (not guard/nullsub)"| WARNING["Print warning<br/>Set cur_addr = start_addr"]
    CHECK_INSN -->|"Other"| CONTINUE["cur_addr = prev_head()"]
    
    PARSE --> SEPARATOR{"Contains separator?"}
    SEPARATOR -->|"Yes"| EXTRACT_OFFSET["Extract register + offset"]
    SEPARATOR -->|"No"| EXTRACT_REG["Extract register only<br/>offset = '0'"]
    
    EXTRACT_OFFSET --> SUCCESS["Return register, offset, addr"]
    EXTRACT_REG --> SUCCESS
    CONTINUE --> LOOP
    WARNING --> LOOP
```

Sources: [vtableAddress.py:56-99]()

### Architecture-Specific Configuration

The `get_arch_dct()` function provides architecture-specific parsing parameters:

| Architecture | Opcode | Separator | Value Offset |
|--------------|--------|-----------|--------------|
| Intel | `mov` | `+` | 1 |
| ARM | `LDR` | `,` | 2 |

Sources: [vtableAddress.py:38-53]()

## Breakpoint Condition Generation

Once vtable addresses are resolved, the system generates architecture-specific breakpoint conditions for dynamic analysis.

### Template System

The `get_bp_condition()` function loads and customizes architecture-specific template files:

```mermaid
graph TB
    INPUT["get_bp_condition(start_addr, register, offset)"] --> ARCH_DETECT["get_processor_architecture()"]
    ARCH_DETECT --> FILE_SELECT{"Architecture?"}
    
    FILE_SELECT -->|"Intel 32-bit"| BP32["BPCond.py"]
    FILE_SELECT -->|"Intel 64-bit"| BP64["BPCond64.py"]
    FILE_SELECT -->|"ARM64"| BPARM["BPCondAarch64.py"]
    
    BP32 --> LOAD["Load template file"]
    BP64 --> LOAD
    BPARM --> LOAD
    
    LOAD --> REPLACE["Template substitution"]
    REPLACE --> SUB1["Replace <<<start_addr>>>"]
    SUB1 --> SUB2["Replace <<<register_vtable>>>"]
    SUB2 --> SUB3["Replace <<<offset>>>"]
    SUB3 --> OUTPUT["Return customized condition"]
```

Sources: [vtableAddress.py:102-118]()

### Template Substitution

The template system performs three key substitutions:

| Placeholder | Replacement | Purpose |
|-------------|-------------|---------|
| `<<<start_addr>>>` | Virtual call address | Identifies call site |
| `<<<register_vtable>>>` | Register name | Specifies vtable register |
| `<<<offset>>>` | Numeric offset | Function index in vtable |

Sources: [vtableAddress.py:114-116]()

## Integration with Breakpoint Management

The static analysis phase concludes by creating conditional breakpoints through the `AddBP` module.

### Breakpoint Creation Flow

```mermaid
sequenceDiagram
    participant M as "Main.py"
    participant V as "vtableAddress"
    participant A as "AddBP"
    participant I as "IDA Pro APIs"
    
    M->>V: "write_vtable2file(addr)"
    V->>V: "Analyze vtable address"
    V->>V: "Generate condition template"
    V->>M: "Return (condition, bp_address)"
    
    alt "Valid condition"
        M->>A: "add(bp_address, condition)"
        A->>A: "Create Condition(7, condition)"
        A->>A: "Create AddBreakPoint(ea, cond)"
        A->>I: "add_bpt(address, BPT_SOFT)"
        A->>I: "update_bpt(condition)"
    end
```

Sources: [Main.py:35-37](), [AddBP.py:91-103](), [AddBP.py:18-27]()

### Condition Object Structure

The `AddBP` module uses a `Condition` class with type-based condition management:

| Type | Purpose | Usage |
|------|---------|--------|
| 0 | get_return_address | Default condition |
| 7 | debug | Custom user conditions |
| Other | Empty condition | Fallback |

Sources: [AddBP.py:33-69]()

## Error Handling and Edge Cases

The static analysis phase includes several error handling mechanisms:

### Architecture Validation
- Unsupported architectures return error messages
- ARM 32-bit is explicitly unsupported
- Invalid processor information is handled gracefully

### Vtable Resolution Failures
- Out-of-function searches return failure codes
- Function calls interrupt vtable tracing with warnings
- Offset parsing handles hexadecimal and decimal formats

### Breakpoint Setting Conditions
- Structure conflicts prevent duplicate breakpoint creation
- Invalid register names are filtered out
- Empty conditions are handled appropriately

Sources: [vtableAddress.py:51-53](), [vtableAddress.py:87-97](), [vtableAddress.py:154-161]()

---

# Page: Main Orchestrator

# Main Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.py](Main.py)

</details>



## Purpose and Scope

The Main Orchestrator is implemented in `Main.py` and serves as the central coordinator for Virtuailor's static analysis phase. It orchestrates the workflow from user input through virtual call detection to conditional breakpoint placement. This component bridges the user interface with the core analysis engines and manages the overall execution flow.

For detailed information about the vtable address analysis engine that this orchestrator invokes, see [Vtable Address Analysis](#4.2). For breakpoint management details, see [Breakpoint Management](#4.3). For user interface components, see [User Interface](#6).

## System Role and Workflow

The Main Orchestrator implements a coordinated workflow that transforms user-selected address ranges into strategically placed conditional breakpoints for runtime analysis.

### High-Level Orchestration Flow

```mermaid
flowchart TD
    START[("Main.py Execution")] --> INIT["Initialize Address Range<br/>ida_ida.inf_get_min_ea()<br/>ida_ida.inf_get_max_ea()"]
    INIT --> GUI_LAUNCH["Launch GUI<br/>VirtuailorBasicGUI"]
    GUI_LAUNCH --> USER_SELECT["User Selects Range<br/>gui.start_line.text()<br/>gui.stop_line.text()"]
    USER_SELECT --> CHECK_CANCEL{"Check if Cancelled<br/>text != 'banana'"}
    CHECK_CANCEL -->|"Cancelled"| END[("Exit")]
    CHECK_CANCEL -->|"Proceed"| SCAN["add_bp_to_virtual_calls()<br/>Scan Instructions"]
    SCAN --> DETECT["Detect Virtual Calls<br/>call/BLR + registers"]
    DETECT --> ANALYZE["vtableAddress.write_vtable2file()<br/>Analyze Vtable Address"]
    ANALYZE --> SET_BP["AddBP.add()<br/>Set Conditional Breakpoint"]
    SET_BP --> NEXT_INST["idc.next_head()<br/>Next Instruction"]
    NEXT_INST --> SCAN
    SCAN --> COMPLETE[("Analysis Complete")]
```

Sources: [Main.py:47-58]()

### Core Components Integration

```mermaid
graph TB
    subgraph "Main.py Orchestrator"
        MAIN_ENTRY["__main__ Entry Point<br/>Lines 47-58"]
        GUI_INIT["GUI Initialization<br/>VirtuailorBasicGUI"]
        SCAN_LOOP["add_bp_to_virtual_calls<br/>Lines 29-38"]
        HELPER_FUNCS["Helper Functions<br/>get_all_functions<br/>get_xref_code_to_func"]
    end
    
    subgraph "External Dependencies"
        IDA_APIS["IDA Pro APIs<br/>idc, idautils, idaapi"]
        VTABLE_MOD["vtableAddress Module<br/>write_vtable2file()"]
        ADDBP_MOD["AddBP Module<br/>add()"]
        GUI_MOD["GUI Module<br/>VirtuailorBasicGUI"]
    end
    
    MAIN_ENTRY --> GUI_INIT
    GUI_INIT --> GUI_MOD
    MAIN_ENTRY --> SCAN_LOOP
    SCAN_LOOP --> VTABLE_MOD
    SCAN_LOOP --> ADDBP_MOD
    SCAN_LOOP --> IDA_APIS
    HELPER_FUNCS --> IDA_APIS
```

Sources: [Main.py:1-11](), [Main.py:29-58]()

## Virtual Call Detection Logic

The orchestrator implements sophisticated virtual call detection logic that identifies potential C++ virtual function calls during static analysis.

### Instruction Scanning Process

The `add_bp_to_virtual_calls` function implements the core scanning logic:

| Step | Operation | Implementation |
|------|-----------|----------------|
| 1 | Iterate Instructions | `while cur_addr < end:` with `idc.next_head(cur_addr)` |
| 2 | Check Mnemonic | `idc.print_insn_mnem(cur_addr) == 'call'` or `== 'BLR'` |
| 3 | Validate Operand | Check if operand contains registers from `REGISTERS` list |
| 4 | Analyze Vtable | Call `vtableAddress.write_vtable2file(cur_addr)` |
| 5 | Set Breakpoint | Call `AddBP.add(bp_address, cond)` if condition exists |

Sources: [Main.py:29-38]()

### Virtual Call Detection Algorithm

```mermaid
flowchart TD
    CUR_ADDR["Current Address<br/>cur_addr"] --> CHECK_ADDR{"cur_addr < end<br/>& != BADADDR"}
    CHECK_ADDR -->|"Continue"| GET_MNEM["Get Instruction Mnemonic<br/>idc.print_insn_mnem(cur_addr)"]
    CHECK_ADDR -->|"End"| FINISH[("Scan Complete")]
    
    GET_MNEM --> CHECK_CALL{"Mnemonic == 'call'<br/>or == 'BLR'"}
    CHECK_CALL -->|"No"| NEXT_ADDR["idc.next_head(cur_addr)"]
    CHECK_CALL -->|"Yes"| CHECK_OPERAND["Check Operand Against<br/>REGISTERS List"]
    
    CHECK_OPERAND --> REGISTER_MATCH{"Register Found<br/>in Operand"}
    REGISTER_MATCH -->|"No"| NEXT_ADDR
    REGISTER_MATCH -->|"Yes"| ANALYZE_VTABLE["vtableAddress.write_vtable2file<br/>(cur_addr)"]
    
    ANALYZE_VTABLE --> CHECK_CONDITION{"Condition != ''"}
    CHECK_CONDITION -->|"Empty"| NEXT_ADDR
    CHECK_CONDITION -->|"Valid"| ADD_BREAKPOINT["AddBP.add<br/>(bp_address, cond)"]
    
    ADD_BREAKPOINT --> NEXT_ADDR
    NEXT_ADDR --> CUR_ADDR
```

Sources: [Main.py:29-38](), [Main.py:11]()

## Helper Functions

The orchestrator provides several utility functions that support the main workflow and enable debugging capabilities.

### Function Enumeration

The `get_all_functions` function provides comprehensive function discovery:

```python
def get_all_functions():
    for func in idautils.Functions():
        print(hex(func), idc.get_func_name(func))
```

This function iterates through all recognized functions in the IDA database and outputs their addresses and names, useful for debugging and analysis verification.

Sources: [Main.py:13-15]()

### Cross-Reference Analysis

The `get_xref_code_to_func` function analyzes function relationships:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Cross-reference enumeration | Find all references to a function | `idautils.XrefsTo(func_addr, 1)` |
| Source address extraction | Get calling instruction address | `xref.frm` |
| Function boundary detection | Find containing function | `idc.get_func_attr(frm, idc.FUNCATTR_START)` |
| Name resolution | Get function name | `idc.get_func_name(start)` |
| Result compilation | Build reference mapping | `addr[func_name] = [xref.iscode, start]` |

Sources: [Main.py:18-26]()

## Execution Context and Error Handling

### Script Timeout Management

The orchestrator manages IDA Pro script execution timeouts to handle potentially long-running analysis:

```python
oldTo = idaapi.set_script_timeout(0)  # Unlimited timeout
```

This prevents IDA Pro from terminating the script during extensive binary analysis, ensuring complete processing of large address ranges.

Sources: [Main.py:50]()

### Address Range Validation

The system provides robust address range handling:

| Validation | Implementation | Purpose |
|------------|----------------|---------|
| Boundary checking | `cur_addr < end` | Prevent overrun |
| Invalid address detection | `cur_addr == idc.BADADDR` | Handle analysis errors |
| Address progression | `idc.next_head(cur_addr)` | Sequential instruction traversal |
| GUI cancellation | `gui.start_line.text != "banana"` | User abort handling |

Sources: [Main.py:31-32](), [Main.py:54-56]()

## Configuration and Initialization

### Default Address Range Setup

The orchestrator initializes with comprehensive binary coverage:

```mermaid
graph LR
    IDA_MIN["ida_ida.inf_get_min_ea()<br/>Minimum Address"] --> GUI_START["GUI Start Field<br/>hex()[2:] format"]
    IDA_MAX["ida_ida.inf_get_max_ea()<br/>Maximum Address"] --> GUI_END["GUI End Field<br/>hex()[2:] format"]
    GUI_START --> USER_MODIFY["User Range Selection"]
    GUI_END --> USER_MODIFY
    USER_MODIFY --> ANALYSIS_RANGE["Final Analysis Range"]
```

The system strips the `0x` prefix and `L` suffix from hexadecimal values to provide clean user interface input.

Sources: [Main.py:48-52]()

### Module Dependencies

The orchestrator establishes critical module relationships through IDA Pro's require system:

| Module | Purpose | Integration Point |
|--------|---------|------------------|
| `AddBP` | Breakpoint management | `AddBP.add(bp_address, cond)` |
| `vtableAddress` | Vtable analysis engine | `vtableAddress.write_vtable2file(cur_addr)` |
| `GUI` | User interface | `GUI.VirtuailorBasicGUI(set_values, defaults)` |
| `REGISTERS` | Architecture register definitions | Virtual call operand validation |

Sources: [Main.py:7-11]()

---

# Page: Vtable Address Analysis

# Vtable Address Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vtableAddress.py](vtableAddress.py)

</details>



This document covers the vtable address analysis engine implemented in `vtableAddress.py`, which is the core component responsible for resolving virtual function table addresses during the static analysis phase. This module analyzes virtual function calls to determine where vtable addresses are loaded from and generates architecture-specific breakpoint conditions for runtime analysis.

For information about how these breakpoint conditions are executed during runtime, see [Dynamic Analysis Phase](#5). For details about the main orchestrator that coordinates this analysis, see [Main Orchestrator](#4.1).

## Purpose and Scope

The vtable address analysis engine serves as the bridge between static virtual call detection and dynamic vtable reconstruction. Its primary responsibilities include:

- **Virtual Call Analysis**: Examining virtual function calls to identify the registers and memory locations involved
- **Backward Instruction Tracing**: Scanning backward through assembly instructions to find vtable address assignments  
- **Architecture Abstraction**: Providing unified analysis across Intel x86/x64 and ARM64 architectures
- **Breakpoint Condition Generation**: Creating architecture-specific conditional breakpoint code for runtime execution

## Architecture Detection and Support

### Multi-Architecture Framework

The system supports three processor architectures through a unified interface:

```mermaid
graph TB
    subgraph "Architecture Detection"
        getproc["get_processor_architecture()"]
        archinfo["IDA Architecture Info"]
    end
    
    subgraph "Supported Architectures"
        intel32["Intel x86 (32-bit)"]
        intel64["Intel x64 (64-bit)"]  
        arm64["ARM AArch64 (64-bit)"]
    end
    
    subgraph "Architecture-Specific Logic"
        getarchdct["get_arch_dct()"]
        opcodes["Instruction Opcodes<br/>mov vs LDR"]
        separators["Address Separators<br/>+ vs ,"]
    end
    
    getproc --> archinfo
    getproc --> intel32
    getproc --> intel64
    getproc --> arm64
    
    intel32 --> getarchdct
    intel64 --> getarchdct
    arm64 --> getarchdct
    
    getarchdct --> opcodes
    getarchdct --> separators
```

The architecture detection system uses IDA Pro's processor information to determine the target platform and configure analysis parameters accordingly.

**Sources**: [vtableAddress.py:16-27](), [vtableAddress.py:38-54]()

### Architecture Configuration

Each supported architecture has specific instruction patterns and addressing modes:

| Architecture | Instruction | Address Separator | Value Offset |
|--------------|-------------|-------------------|--------------|
| Intel x86/x64 | `mov` | `+` | 1 |
| ARM AArch64 | `LDR` | `,` | 2 |

**Sources**: [vtableAddress.py:38-54]()

## Vtable Address Resolution Process

### Backward Instruction Analysis

The core analysis workflow traces backward from a virtual function call to find the corresponding vtable address assignment:

```mermaid
flowchart TD
    start["Virtual Call Address"]
    getreg["Extract Register from Call"]
    backtrace["Backward Instruction Scan"]
    
    subgraph "Instruction Analysis Loop"
        checkmov["Check for mov/LDR<br/>to target register"]
        parseop["Parse Operand<br/>Extract register + offset"]
        checkcall["Check for Function Call<br/>(potential vtable assignment)"]
    end
    
    subgraph "Termination Conditions"
        success["Found vtable assignment<br/>Return register + offset"]
        funcboundary["Reached function start<br/>Assignment in other function"]
        outofscope["Out of function scope<br/>Analysis failed"]
    end
    
    start --> getreg
    getreg --> backtrace
    backtrace --> checkmov
    
    checkmov -->|"Found match"| parseop
    parseop --> success
    
    checkmov -->|"No match"| checkcall
    checkcall -->|"Function call found"| funcboundary
    checkcall -->|"Continue scan"| checkmov
    
    backtrace -->|"Reached function start"| outofscope
```

The `get_con2_var_or_num()` function implements this backward scanning algorithm, examining each instruction until it finds the vtable address assignment or reaches a termination condition.

**Sources**: [vtableAddress.py:56-100]()

### Register and Offset Extraction

The system parses assembly operands to extract vtable location information:

```mermaid
graph LR
    subgraph "Assembly Instruction Parsing"
        rawop["Raw Operand<br/>e.g., [rax+18h]"]
        findsep["Find Separator<br/>(+ or ,)"]
        extractreg["Extract Base Register<br/>e.g., rax"]
        extractoff["Extract Offset<br/>e.g., 18h → 24"]
    end
    
    subgraph "Special Cases"
        nooffset["No Offset<br/>offset = 0"]
        scaledaddr["Scaled Addressing<br/>offset = *"]
        hexconv["Hex Conversion<br/>18h → 24, 0x18 → 24"]
    end
    
    rawop --> findsep
    findsep --> extractreg
    findsep --> extractoff
    
    findsep -->|"No separator"| nooffset
    extractoff -->|"Contains *"| scaledaddr
    extractoff -->|"Hex format"| hexconv
```

**Sources**: [vtableAddress.py:69-86](), [vtableAddress.py:140-156]()

## Breakpoint Condition Generation

### Architecture-Specific Templates

The system generates breakpoint conditions by loading architecture-specific template files and performing string substitutions:

```mermaid
graph TB
    subgraph "Template Selection"
        archdet["Architecture Detection"]
        intel32temp["BPCond.py<br/>(Intel 32-bit)"]
        intel64temp["BPCond64.py<br/>(Intel 64-bit)"]
        armtemp["BPCondAarch64.py<br/>(ARM64)"]
    end
    
    subgraph "Template Processing"
        loadtemplate["Load Template File"]
        substitute["String Substitution"]
        startaddr["<<<start_addr>>>"]
        regvtable["<<<register_vtable>>>"]
        offsetval["<<<offset>>>"]
    end
    
    subgraph "Generated Condition"
        bpcond["Executable Breakpoint<br/>Condition Code"]
    end
    
    archdet -->|"Intel 32-bit"| intel32temp
    archdet -->|"Intel 64-bit"| intel64temp  
    archdet -->|"ARM64"| armtemp
    
    intel32temp --> loadtemplate
    intel64temp --> loadtemplate
    armtemp --> loadtemplate
    
    loadtemplate --> substitute
    substitute --> startaddr
    substitute --> regvtable
    substitute --> offsetval
    
    startaddr --> bpcond
    regvtable --> bpcond
    offsetval --> bpcond
```

The `get_bp_condition()` function performs this template processing, replacing placeholder values with actual runtime parameters.

**Sources**: [vtableAddress.py:102-119]()

### Template Parameters

Each generated breakpoint condition includes three key parameters:

- **`start_addr`**: The address where the virtual call occurs
- **`register_vtable`**: The register containing the vtable base address  
- **`offset`**: The offset within the vtable for the specific virtual function

**Sources**: [vtableAddress.py:114-117]()

## Integration with Breakpoint Management

### Main Entry Point

The `write_vtable2file()` function serves as the primary interface between the main orchestrator and the vtable analysis engine:

```mermaid
sequenceDiagram
    participant Main as "Main.py"
    participant VtAddr as "vtableAddress.py"
    participant GetCon as "get_con2_var_or_num()"
    participant GenCond as "get_bp_condition()"
    
    Main->>VtAddr: write_vtable2file(call_addr)
    VtAddr->>VtAddr: Extract register from operand
    VtAddr->>GetCon: Analyze register assignment
    GetCon->>VtAddr: Return register, offset, bp_addr
    
    alt Valid vtable assignment found
        VtAddr->>GenCond: Generate breakpoint condition
        GenCond->>VtAddr: Return condition code
        VtAddr->>Main: Return condition, bp_addr
    else Assignment not found or invalid
        VtAddr->>Main: Return empty condition, bp_addr
    end
```

**Sources**: [vtableAddress.py:121-163]()

### Return Values

The analysis engine returns two critical pieces of information:

1. **Breakpoint Condition**: Architecture-specific code that will execute when the breakpoint is hit during runtime analysis
2. **Breakpoint Address**: The specific instruction address where the breakpoint should be placed (typically the vtable assignment instruction)

**Sources**: [vtableAddress.py:133-162]()

## Error Handling and Edge Cases

### Architecture Validation

The system includes comprehensive error handling for unsupported architectures and configurations:

- **Unsupported Architecture**: Returns error message for architectures other than Intel x86/x64 and ARM64
- **32-bit ARM**: Currently unsupported, returns error condition
- **Invalid Instruction Patterns**: Handles cases where vtable assignments cannot be located

**Sources**: [vtableAddress.py:40-41](), [vtableAddress.py:51-53](), [vtableAddress.py:66-68]()

### Function Boundary Detection

The backward instruction scanner includes logic to detect when vtable assignments occur in different functions:

- **Function Call Detection**: Identifies intermediate function calls that may contain vtable assignments
- **CFG Support**: Handles Control Flow Guard (CFG) function calls by filtering out guard check functions
- **Boundary Warnings**: Provides diagnostic messages when assignments are likely in other functions

**Sources**: [vtableAddress.py:87-96]()

---

# Page: Breakpoint Management

# Breakpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AddBP.py](AddBP.py)

</details>



The breakpoint management system provides a high-level abstraction layer for creating and managing conditional breakpoints in IDA Pro's debugger. This component serves as the bridge between Virtuailor's static analysis phase and the dynamic execution phase, enabling the placement of conditional breakpoints that trigger architecture-specific vtable reconstruction handlers.

For information about the static analysis components that generate breakpoint conditions, see [Vtable Address Analysis](#4.2). For details on the dynamic handlers that execute when breakpoints trigger, see [Dynamic Analysis Phase](#5).

## System Integration Overview

The `AddBP.py` module acts as the central breakpoint orchestrator, receiving breakpoint addresses and conditions from the static analysis phase and configuring them in IDA Pro's debugger for runtime execution.

**Breakpoint Management in System Context**
```mermaid
graph TB
    subgraph "Static Analysis"
        Main["Main.py"]
        VtAddr["vtableAddress.py"]
    end
    
    subgraph "Breakpoint Management"
        AddBPModule["AddBP.py"]
        AddBreakPoint["AddBreakPoint class"]
        Condition["Condition class"]
    end
    
    subgraph "IDA Pro Environment"
        DebugAPI["idaapi.add_bpt()"]
        BptAPI["idaapi.update_bpt()"]
        IDADebugger["IDA Debugger"]
    end
    
    subgraph "Dynamic Handlers"
        BPCond32["BPCond.py"]
        BPCond64["BPCond64.py"]
        BPCondARM["BPCondAarch64.py"]
    end
    
    Main --> VtAddr
    VtAddr --> AddBPModule
    AddBPModule --> AddBreakPoint
    AddBPModule --> Condition
    AddBreakPoint --> DebugAPI
    AddBreakPoint --> BptAPI
    BptAPI --> IDADebugger
    
    IDADebugger -.->|"Breakpoint Hit"| BPCond32
    IDADebugger -.->|"Breakpoint Hit"| BPCond64
    IDADebugger -.->|"Breakpoint Hit"| BPCondARM
```

Sources: [AddBP.py:1-105]()

## Core Components

### AddBreakPoint Class

The `AddBreakPoint` class encapsulates the lifecycle management of individual breakpoints, providing methods for creation, configuration, and deletion.

| Method | Purpose | IDA API Used |
|--------|---------|-------------|
| `__init__()` | Initialize breakpoint with address and condition | - |
| `set()` | Create and configure breakpoint in IDA Pro | `idaapi.add_bpt()`, `idaapi.update_bpt()` |
| `delete()` | Remove breakpoint from debugger | `idaapi.del_bpt()` |

The class constructor accepts three parameters defined at [AddBP.py:8-16]():
- `addr`: Target address for breakpoint placement
- `condition`: Conditional logic for breakpoint execution  
- `elang`: Execution language (defaults to "Python")

**AddBreakPoint State Management**
```mermaid
stateDiagram-v2
    [*] --> Created : "AddBreakPoint(addr, condition)"
    Created --> Configured : "set() called"
    Configured --> Active : "idaapi.add_bpt() success"
    Active --> Triggered : "Condition evaluates True"
    Active --> Deleted : "delete() called"
    Triggered --> Active : "Continue execution"
    Deleted --> [*]
    
    note right of Active : "idaapi.enable_bpt(True)\nbpt.condition set\nidaapi.update_bpt()"
```

Sources: [AddBP.py:7-31]()

### Condition Class

The `Condition` class manages breakpoint conditional logic, supporting multiple condition types through an enumeration system.

**Condition Type Mapping**
```mermaid
graph LR
    subgraph "Condition Types"
        Type0["Type 0: get_return_address"]
        Type1["Type 1: Basic condition"]
        Type2["Type 2: Register access"]
        Type7["Type 7: Debug/Custom"]
        TypeDefault["Type 3+: Empty condition"]
    end
    
    subgraph "Generated Code Templates"
        RetAddr["auto addr = get_screen_ea();\n'gal' == 'IDA';"]
        RegAccess["get_reg_value('eax');"]
        BasicCond["'gal' == 'IDA';"]
        CustomCode["User-provided condition text"]
        EmptyCode["''"]
    end
    
    Type0 --> RetAddr
    Type1 --> BasicCond  
    Type2 --> RegAccess
    Type7 --> CustomCode
    TypeDefault --> EmptyCode
```

The condition types are defined in the `__enum_type` dictionary at [AddBP.py:40]() and processed by `__set_start_text()` at [AddBP.py:46-62]().

Sources: [AddBP.py:33-69]()

## Breakpoint Lifecycle

The complete breakpoint lifecycle involves coordination between multiple IDA Pro APIs and Virtuailor components.

**Breakpoint Creation and Execution Flow**
```mermaid
sequenceDiagram
    participant VtAddr as "vtableAddress.py"
    participant AddBP as "AddBP.add()"
    participant ABP as "AddBreakPoint"
    participant Cond as "Condition"
    participant IDA as "IDA APIs"
    participant Debug as "IDA Debugger"
    participant Handler as "BPCond*.py"
    
    VtAddr->>AddBP: "add(ea, cond_user)"
    AddBP->>Cond: "Condition(7, cond_user)"
    AddBP->>ABP: "AddBreakPoint(ea, cond)"
    ABP->>IDA: "idaapi.add_bpt(address, 0, BPT_SOFT)"
    ABP->>IDA: "idaapi.enable_bpt(address, True)"
    ABP->>IDA: "idaapi.get_bpt(address, bpt)"
    ABP->>IDA: "bpt.condition = condition.get_text()"
    ABP->>IDA: "idaapi.update_bpt(bpt)"
    
    Note over Debug: "Program execution begins"
    Debug->>Handler: "Breakpoint condition triggered"
    Handler->>Handler: "Execute vtable analysis"
    Handler->>IDA: "Update database with results"
```

Sources: [AddBP.py:91-103](), [AddBP.py:18-27]()

## IDA Pro API Integration

The breakpoint management system interfaces with several core IDA Pro APIs to provide seamless debugger integration.

### Primary API Functions

| Function | Purpose | Usage in AddBP.py |
|----------|---------|-------------------|
| `idaapi.add_bpt()` | Create software breakpoint | [AddBP.py:20]() |
| `idaapi.enable_bpt()` | Enable/disable breakpoint | [AddBP.py:21]() |
| `idaapi.get_bpt()` | Retrieve breakpoint object | [AddBP.py:24]() |
| `idaapi.update_bpt()` | Apply breakpoint changes | [AddBP.py:27]() |
| `idaapi.del_bpt()` | Remove breakpoint | [AddBP.py:30]() |

### Breakpoint Configuration

The system configures breakpoints with specific attributes:
- **Type**: `idc.BPT_SOFT` for software breakpoints
- **Language**: Python execution environment (`bpt.elang = "Python"`)
- **Condition**: Dynamic Python code for conditional execution
- **State**: Enabled by default upon creation

**API Call Sequence for Breakpoint Setup**
```mermaid
graph TD
    AddBpt["idaapi.add_bpt(address, 0, BPT_SOFT)"]
    EnableBpt["idaapi.enable_bpt(address, True)"]
    GetBpt["idaapi.get_bpt(address, bpt)"]
    SetCondition["bpt.condition = condition.get_text()"]
    SetLang["bpt.elang = 'Python'"]
    UpdateBpt["idaapi.update_bpt(bpt)"]
    
    AddBpt --> EnableBpt
    EnableBpt --> GetBpt
    GetBpt --> SetCondition
    SetCondition --> SetLang
    SetLang --> UpdateBpt
```

Sources: [AddBP.py:20-27]()

## Utility Functions

The module provides several utility functions for breakpoint operations outside the class-based interface:

### Function Reference

- **`add(ea, cond_user='')`**: High-level breakpoint creation interface at [AddBP.py:91-103]()
- **`delete_bp(adr)`**: Direct breakpoint deletion at [AddBP.py:75-76]()
- **`get_bpt(adr)`**: Breakpoint object retrieval at [AddBP.py:79-86]()
- **`define_function_trace(adr)`**: Function tracing configuration at [AddBP.py:71-72]()

### Usage Patterns

The typical usage pattern involves calling the `add()` function with an address and optional condition:

```python
# Basic breakpoint with default condition
hook = add(0x401000)

# Breakpoint with custom condition
hook = add(0x401000, "custom_python_condition_here")
```

The function automatically creates appropriate `Condition` and `AddBreakPoint` objects based on the parameters provided.

**Function Call Relationships**
```mermaid
graph TB
    AddFunc["add(ea, cond_user)"]
    CondCheck{"cond_user == ''?"}
    DefaultCond["Condition(0)"]
    CustomCond["Condition(7, cond_user)"]
    CreateBP["AddBreakPoint(ea, cond)"]
    SetBP["hook.set()"]
    ReturnHook["return hook"]
    
    AddFunc --> CondCheck
    CondCheck -->|"True"| DefaultCond
    CondCheck -->|"False"| CustomCond
    DefaultCond --> CreateBP
    CustomCond --> CreateBP
    CreateBP --> SetBP
    SetBP --> ReturnHook
```

Sources: [AddBP.py:91-103]()

---

# Page: Dynamic Analysis Phase

# Dynamic Analysis Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BPCond.py](BPCond.py)
- [BPCond64.py](BPCond64.py)
- [BPCondAarch64.py](BPCondAarch64.py)

</details>



The Dynamic Analysis Phase executes during runtime when conditional breakpoints are triggered, analyzing the actual execution context to reconstruct C++ virtual function tables (vtables) and enhance the IDA Pro database with proper function names, structures, and cross-references.

This phase follows the [Static Analysis Phase](#4), which identifies virtual call locations and sets up the conditional breakpoints. For specific implementation details of individual architecture handlers, see [Intel x86 Handler](#5.1), [Intel x64 Handler](#5.2), and [ARM64 Handler](#5.3).

## Overview

The dynamic analysis operates through architecture-specific breakpoint condition handlers that execute as Python code when virtual function calls are encountered during program execution. These handlers extract runtime register and memory values to resolve vtable addresses and virtual function targets that cannot be determined statically.

## Runtime Execution Flow

```mermaid
sequenceDiagram
    participant Debugger as "IDA Debugger"
    participant BPCond as "BPCond Handler"
    participant RegState as "Register State"
    participant Memory as "Memory"
    participant Database as "IDA Database"
    
    Note over Debugger, Database: Breakpoint Hit Event
    Debugger->>BPCond: "Execute condition code"
    BPCond->>RegState: "get_reg_value(register)"
    RegState-->>BPCond: "Register contents"
    BPCond->>Memory: "read_dbg_*word(address)"
    Memory-->>BPCond: "Vtable/function addresses"
    
    Note over BPCond: Analyze Call Context
    BPCond->>BPCond: "get_vtable_and_vfunc_addr()"
    BPCond->>BPCond: "get_fixed_name_for_object()"
    
    Note over BPCond, Database: Database Enhancement
    BPCond->>Database: "set_name() for functions"
    BPCond->>Database: "set_name() for vtables"
    BPCond->>Database: "add_struc() for vtable layout"
    BPCond->>Database: "add_cref() for cross-references"
```

Sources: [BPCond.py:93-141](), [BPCond64.py:92-141](), [BPCondAarch64.py:111-162]()

## Template System Architecture

The breakpoint condition handlers use a template-based approach where placeholder values are replaced by the static analysis phase:

| Template Variable | Purpose | Example Value |
|---|---|---|
| `<<<start_addr>>>` | Virtual call offset from segment base | `"12345"` |
| `<<<register_vtable>>>` | Register containing vtable pointer | `"rax"`, `"x0"` |
| `<<<offset>>>` | Function offset within vtable | `8`, `"*"` for dynamic |

```mermaid
flowchart LR
    subgraph "Template Processing"
        Template[Template File<br/>BPCond*.py]
        Placeholders["<<<start_addr>>><br/><<<register_vtable>>><br/><<<offset>>>"]
        VtableAddress[vtableAddress.py<br/>Static Analysis]
    end
    
    subgraph "Runtime Execution" 
        Condition[Populated Condition<br/>Code String]
        Debugger[IDA Debugger<br/>Execution Context]
        Handler[Runtime Handler<br/>Functions]
    end
    
    Template --> Placeholders
    VtableAddress --> Placeholders
    Placeholders --> Condition
    Condition --> Debugger
    Debugger --> Handler
```

Sources: [BPCond.py:115-118](), [BPCond64.py:115-118](), [BPCondAarch64.py:136-139]()

## Core Analysis Functions

### Address Resolution

The `get_vtable_and_vfunc_addr()` function extracts vtable and virtual function addresses from runtime register values:

```mermaid
flowchart TD
    subgraph "Address Resolution Logic"
        IsRef{"is_brac == -1<br/>(Reference Call)"}
        DirectReg["p_vtable_addr =<br/>get_reg_value(register)"]
        IndirectReg["p_vtable_addr =<br/>read_dbg_*word(register)"]
        CalcFunc["pv_func_addr =<br/>p_vtable_addr + offset"]
        ReadFunc["v_func_addr =<br/>read_dbg_*word(pv_func_addr)"]
        Return["return p_vtable_addr,<br/>v_func_addr"]
    end
    
    IsRef -->|Yes| DirectReg
    IsRef -->|No| IndirectReg
    DirectReg --> CalcFunc
    IndirectReg --> CalcFunc
    CalcFunc --> ReadFunc
    ReadFunc --> Return
```

Sources: [BPCond.py:25-41](), [BPCond64.py:25-41](), [BPCondAarch64.py:39-55]()

### Name Generation

The `get_fixed_name_for_object()` function generates meaningful names based on segment offsets:

| Input Condition | Generated Name Pattern | Example |
|---|---|---|
| Function name starts with `"sub_"` | `prefix + segment_offset` | `"vfunc_12345"` |
| Function name is empty | `prefix + segment_offset` | `"vtable_67890"` |
| Function has custom name | Keep existing name | `"MyVirtualFunction"` |

Sources: [BPCond.py:9-23](), [BPCond64.py:9-23](), [BPCondAarch64.py:23-37]()

## Database Enhancement Process

### Structure Creation

The dynamic analysis creates IDA structures to represent vtable layouts:

```mermaid
flowchart TD
    subgraph "Vtable Structure Creation"
        CreateStruct["create_vtable_struct()<br/>vtable_name + '_struct'"]
        AddStruc["add_struc(-1, struct_name, 0)"]
        CheckExists{"struct_id ==<br/>BADADDR?"}
        PopulateStruct["add_all_functions_to_struct()"]
        ApplyStruct["op_stroff() to instruction"]
        GetExisting["get_struc_id(struct_name)"]
    end
    
    CreateStruct --> AddStruc
    AddStruc --> CheckExists
    CheckExists -->|New Structure| PopulateStruct
    CheckExists -->|Exists| GetExisting
    PopulateStruct --> ApplyStruct
    GetExisting --> ApplyStruct
```

Sources: [BPCond.py:78-91](), [BPCond64.py:78-90](), [BPCondAarch64.py:97-109]()

### Function Enumeration

The `add_all_functions_to_struct()` function walks the vtable to enumerate all virtual functions:

| Step | Action | Implementation |
|---|---|---|
| 1 | Read vtable entry | `read_dbg_*word(p_vtable_addr + offset)` |
| 2 | Generate function name | `get_fixed_name_for_object(addr, "vfunc_")` |
| 3 | Set function name | `set_name(addr, name, SN_FORCE)` |
| 4 | Add struct member | `add_struc_member(struct_id, name, offset, FF_*WORD, -1, size)` |
| 5 | Add call comment | `set_member_cmt()` for origin tracking |

Sources: [BPCond.py:57-76](), [BPCond64.py:57-75](), [BPCondAarch64.py:71-94]()

## Architecture-Specific Differences

### Register and Memory Handling

| Architecture | Instruction Pointer | Memory Read Function | Pointer Size |
|---|---|---|---|
| Intel 32-bit | `eip` | `get_wide_dword()` | 4 bytes |
| Intel 64-bit | `rip` | `read_dbg_qword()` | 8 bytes |
| ARM64 | `pc` | `read_dbg_qword()` | 8 bytes |

### ARM64 Special Features

The ARM64 handler includes firmware-specific functionality through the `fix_arm_vtable()` function:

```mermaid
flowchart LR
    subgraph "ARM64 Vtable Fixing"
        CheckCode{"is_code(vfunc_addr)"}
        MakeCode["MakeCode(ea)"]
        MakeFunction["MakeFunction(ea)"]
        Success["Function Created"]
    end
    
    CheckCode -->|No| MakeCode
    MakeCode --> MakeFunction
    MakeFunction --> Success
    CheckCode -->|Yes| Success
```

Sources: [BPCondAarch64.py:8-20](), [BPCondAarch64.py:76-79]()

## Cross-Reference Generation

The handlers establish cross-references between virtual call sites and target functions:

| Reference Type | Function | Parameters |
|---|---|---|
| Code Reference | `add_cref()` | `(call_addr, target_addr, XREF_USER)` |
| Structure Reference | `op_stroff()` | `(instruction, operand, struct_id, 0)` |
| Member Comment | `set_member_cmt()` | `(struct_id, offset, comment, 1)` |

The comment system tracks call origins with the pattern: `"Was called from offset: <address>"`.

Sources: [BPCond.py:43-55](), [BPCond.py:110-111](), [BPCond64.py:110-111](), [BPCondAarch64.py:128-132]()

## Error Handling and Logging

Each handler implements error handling for common failure scenarios:

- Function name resolution failures
- Structure creation conflicts  
- Memory access violations
- Cross-reference generation errors

Error messages include context information like breakpoint addresses and hex-formatted values for debugging purposes.

Sources: [BPCond.py:139-141](), [BPCond64.py:139-141](), [BPCondAarch64.py:159-162]()

---

# Page: Intel x86 Handler

# Intel x86 Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BPCond.py](BPCond.py)

</details>



## Purpose and Scope

The Intel x86 Handler (`BPCond.py`) is the dynamic analysis component responsible for processing virtual function calls on 32-bit Intel x86 architectures. This handler executes as conditional breakpoint code when virtual calls are encountered during program execution, reconstructing vtable structures and enhancing the IDA Pro database with meaningful names and cross-references.

For Intel x64 architecture support, see [Intel x64 Handler](#5.2). For ARM64 architecture support, see [ARM64 Handler](#5.3).

## Handler Overview

The Intel x86 Handler operates as a template-based breakpoint condition that gets instantiated for each detected virtual call during the static analysis phase. When a breakpoint triggers during dynamic execution, this handler:

1. Resolves vtable and virtual function addresses from CPU registers
2. Generates meaningful names for vtables and virtual functions
3. Creates structured representations of vtables in IDA Pro
4. Establishes cross-references between call sites and virtual functions

```mermaid
graph TB
    subgraph "BPCond.py Template System"
        TEMPLATE["BPCond.py Template<br/>with placeholders"]
        PARAMS["Template Parameters<br/>start_addr, register_vtable, offset"]
        INSTANCE["Instantiated Breakpoint<br/>Condition Code"]
    end
    
    subgraph "Runtime Execution"
        TRIGGER["Breakpoint Triggered<br/>Virtual Call Hit"]
        EXTRACT["Register/Memory<br/>Value Extraction"]
        RESOLVE["Address Resolution<br/>vtable + vfunc"]
        ENHANCE["Database Enhancement<br/>Names + Structures"]
    end
    
    TEMPLATE --> PARAMS
    PARAMS --> INSTANCE
    INSTANCE -.->|"Breakpoint Hit"| TRIGGER
    TRIGGER --> EXTRACT
    EXTRACT --> RESOLVE
    RESOLVE --> ENHANCE
```

**Sources:** [BPCond.py:1-7]()

## Template Parameter System

The handler uses a template-based approach with three key parameters that get replaced during static analysis:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `start_addr` | Offset of virtual call from segment beginning | `0x1234` |
| `register_vtable` | CPU register containing vtable pointer | `"eax"`, `"ecx"` |
| `offset` | Function offset within vtable | `8`, `12`, `"*"` |

The template placeholders use the format `<<<parameter_name>>>` and are replaced by `vtableAddress.py` during the static analysis phase.

```mermaid
graph LR
    subgraph "Static Analysis"
        VTADDR["vtableAddress.py"]
        TEMPLATE["BPCond.py Template"]
    end
    
    subgraph "Template Replacement"
        STARTADDR["<<<start_addr>>>"]
        REGTABLE["<<<register_vtable>>>"]
        OFFSET["<<<offset>>>"]
    end
    
    subgraph "Runtime Instance"
        INSTANCE["Executable Breakpoint<br/>Condition Code"]
    end
    
    VTADDR --> STARTADDR
    VTADDR --> REGTABLE  
    VTADDR --> OFFSET
    STARTADDR --> INSTANCE
    REGTABLE --> INSTANCE
    OFFSET --> INSTANCE
    TEMPLATE --> INSTANCE
```

**Sources:** [BPCond.py:115-118](), [BPCond.py:2-6]()

## Core Function Components

### Address Resolution Functions

The handler includes two primary functions for extracting runtime address information:

#### `get_vtable_and_vfunc_addr`

Resolves vtable and virtual function addresses from CPU registers, handling both direct and indirect addressing modes.

```mermaid
graph TB
    FUNC["get_vtable_and_vfunc_addr()"]
    ISBRAC{"is_brac == -1<br/>(indirect addressing)?"}
    DIRECT["Direct: p_vtable_addr = get_wide_dword(register_value)"]
    INDIRECT["Indirect: p_vtable_addr = register_value"]
    CALC["Calculate: pv_func_addr = p_vtable_addr + offset<br/>v_func_addr = get_wide_dword(pv_func_addr)"]
    RETURN["Return: p_vtable_addr, v_func_addr"]
    
    FUNC --> ISBRAC
    ISBRAC -->|"Yes"| INDIRECT
    ISBRAC -->|"No"| DIRECT
    INDIRECT --> CALC
    DIRECT --> CALC
    CALC --> RETURN
```

**Sources:** [BPCond.py:25-41]()

#### `get_fixed_name_for_object`

Generates consistent naming for objects based on their segment-relative offsets, preserving existing meaningful names while replacing IDA's default `sub_` prefixes.

**Sources:** [BPCond.py:9-23]()

### Structure Creation Functions

#### `create_vtable_struct`

Creates IDA Pro structures representing vtables, enabling structured analysis of virtual function tables.

```mermaid
graph TB
    CREATE["create_vtable_struct()"]
    GENNAME["Generate struct_name = vtable_name + '_struct'"]
    ADDSTRUCT["add_struc(-1, struct_name, 0)"]
    SUCCESS{"struct_id != BADADDR?"}
    POPULATE["add_all_functions_to_struct()"]
    OPSTROFF["idc.op_stroff() - Apply structure to operand"]
    EXISTING["Handle existing structure"]
    ERROR["Print error message"]
    
    CREATE --> GENNAME
    GENNAME --> ADDSTRUCT
    ADDSTRUCT --> SUCCESS
    SUCCESS -->|"Yes"| POPULATE
    SUCCESS -->|"No"| EXISTING
    POPULATE --> OPSTROFF
    EXISTING --> OPSTROFF
    EXISTING --> ERROR
```

**Sources:** [BPCond.py:79-91]()

#### `add_all_functions_to_struct`

Iterates through vtable entries, adding each virtual function as a structure member with appropriate naming and comments.

**Sources:** [BPCond.py:57-77]()

## Main Execution Flow

The handler's main execution occurs in the `do_logic` function, which coordinates the entire vtable reconstruction process:

```mermaid
sequenceDiagram
    participant BP as "Breakpoint Trigger"
    participant LOGIC as "do_logic()"
    participant ADDR as "Address Resolution"
    participant NAMING as "Name Generation" 
    participant STRUCT as "Structure Creation"
    participant IDA as "IDA Database"
    
    BP->>LOGIC: "virtual_call_addr, register_vtable, offset"
    
    Note over LOGIC: "Check addressing mode (byRef vs byVal)"
    LOGIC->>LOGIC: "Analyze operand brackets []"
    
    LOGIC->>ADDR: "get_vtable_and_vfunc_addr()"
    ADDR->>LOGIC: "p_vtable_addr, v_func_addr"
    
    LOGIC->>NAMING: "get_fixed_name_for_object(v_func_addr, 'vfunc_')"
    NAMING->>LOGIC: "v_func_name"
    
    LOGIC->>NAMING: "get_fixed_name_for_object(p_vtable_addr, 'vtable_')"
    NAMING->>LOGIC: "vtable_name"
    
    LOGIC->>IDA: "set_name() for virtual function"
    LOGIC->>IDA: "set_name() for vtable"
    LOGIC->>IDA: "add_cref() for cross-reference"
    
    LOGIC->>STRUCT: "create_vtable_struct()"
    STRUCT->>IDA: "Create structure with members"
```

**Sources:** [BPCond.py:93-113]()

## Dynamic Offset Resolution

The handler includes special logic for resolving dynamic offsets when the offset parameter is specified as `"*"`:

```mermaid
graph TB
    OFFSET{"offset == '*'?"}
    PARSE["Parse operand string<br/>idc.print_operand(virtual_call_addr, 1)"]
    FINDPLUS["Find '+' in operand"]
    HASSEP{"Has '*' separator?"}
    REGMULT["Extract register * multiplier"]
    DIRECT["Extract direct offset"]
    CALCULATE["Calculate final offset"]
    
    OFFSET -->|"Yes"| PARSE
    OFFSET -->|"No"| CALCULATE
    PARSE --> FINDPLUS
    FINDPLUS --> HASSEP
    HASSEP -->|"Yes"| REGMULT
    HASSEP -->|"No"| DIRECT
    REGMULT --> CALCULATE
    DIRECT --> CALCULATE
```

**Sources:** [BPCond.py:119-137]()

## Error Handling and Debugging

The handler includes error handling mechanisms to manage runtime failures:

- **Exception Wrapper**: The entire `do_logic` execution is wrapped in a try-catch block
- **Address Validation**: Functions check for empty names and invalid addresses
- **Debug Output**: Error messages include breakpoint addresses for debugging

**Sources:** [BPCond.py:138-141](), [BPCond.py:63-67]()

## Integration with IDA Pro APIs

The handler extensively uses IDA Pro APIs for database manipulation:

| API Function | Purpose | Usage Context |
|--------------|---------|---------------|
| `idc.get_func_name()` | Retrieve function names | Name validation and generation |
| `idaapi.set_name()` | Set object names | Vtable and function renaming |
| `idc.add_cref()` | Add cross-references | Link call sites to functions |
| `idc.add_struc_member()` | Add structure members | Vtable structure creation |
| `idc.get_reg_value()` | Read CPU registers | Runtime value extraction |

**Sources:** [BPCond.py:17](), [BPCond.py:70](), [BPCond.py:111](), [BPCond.py:72](), [BPCond.py:33]()

---

# Page: Intel x64 Handler

# Intel x64 Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BPCond64.py](BPCond64.py)

</details>



## Purpose and Scope

The Intel x64 Handler (`BPCond64.py`) is the runtime breakpoint condition handler for 64-bit Intel architecture binaries. This module executes when conditional breakpoints are triggered during dynamic analysis, extracting virtual function call information and enhancing the IDA Pro database with reconstructed vtable structures and renamed functions.

For the 32-bit Intel handler, see [Intel x86 Handler](#5.1). For ARM64 support, see [ARM64 Handler](#5.3). For the static analysis components that generate the breakpoint conditions, see [Vtable Address Analysis](#4.2).

## Template Architecture and Parameter Substitution

The `BPCond64.py` file serves as a template that gets dynamically instantiated by the `vtableAddress.py` module. The template uses placeholder syntax for runtime parameter substitution:

| Template Parameter | Purpose | Type |
|-------------------|---------|------|
| `<<<start_addr>>>` | Virtual call offset from segment start | Integer |
| `<<<register_vtable>>>` | Register containing vtable pointer | String (register name) |
| `<<<offset>>>` | Function offset within vtable | Integer or "*" |

The template instantiation occurs at [BPCond64.py:115-118](), where these placeholders are replaced with actual runtime values determined during static analysis.

### Template Instantiation Flow

```mermaid
sequenceDiagram
    participant vtableAddress.py as "vtableAddress.py"
    participant Template as "BPCond64.py Template"
    participant IDA as "IDA Debugger"
    participant Handler as "Instantiated Handler"
    
    vtableAddress.py->>Template: "Read template file"
    vtableAddress.py->>vtableAddress.py: "Analyze virtual call"
    vtableAddress.py->>vtableAddress.py: "Extract start_addr, register, offset"
    vtableAddress.py->>Handler: "Replace <<<placeholders>>> with values"
    vtableAddress.py->>IDA: "Set conditional breakpoint with handler"
    
    Note over IDA, Handler: During Program Execution
    IDA->>Handler: "Breakpoint triggered"
    Handler->>Handler: "Execute do_logic()"
    Handler->>IDA: "Update database structures"
```

**Sources:** [BPCond64.py:1-7](), [BPCond64.py:115-118]()

## Core Function Architecture

The handler implements a layered function architecture for processing virtual function calls:

### Function Hierarchy and Responsibilities

```mermaid
graph TB
    subgraph "Template Entry Point"
        ENTRY["Template Execution<br/>Lines 115-141"]
    end
    
    subgraph "Main Logic Layer"
        DOLOGIC["do_logic()<br/>Lines 92-113"]
    end
    
    subgraph "Address Resolution Layer"
        GETADDRS["get_vtable_and_vfunc_addr()<br/>Lines 25-41"]
        GETNAME["get_fixed_name_for_object()<br/>Lines 9-23"]
    end
    
    subgraph "Database Enhancement Layer"
        CREATESTRUCT["create_vtable_struct()<br/>Lines 78-90"]
        ADDALL["add_all_functions_to_struct()<br/>Lines 57-76"]
        ADDCOMMENT["add_comment_to_struct_members()<br/>Lines 43-55"]
    end
    
    subgraph "IDA Pro APIs"
        IDCAPIS["idc.get_reg_value()<br/>idc.read_dbg_qword()<br/>idc.add_cref()"]
        IDAAPIS["idaapi.set_name()<br/>ida_struct.get_struc_id()"]
    end
    
    ENTRY --> DOLOGIC
    DOLOGIC --> GETADDRS
    DOLOGIC --> GETNAME
    DOLOGIC --> CREATESTRUCT
    
    CREATESTRUCT --> ADDALL
    ADDALL --> ADDCOMMENT
    
    GETADDRS --> IDCAPIS
    GETNAME --> IDCAPIS
    CREATESTRUCT --> IDAAPIS
    ADDALL --> IDAAPIS
    ADDCOMMENT --> IDAAPIS
```

**Sources:** [BPCond64.py:92-141](), [BPCond64.py:25-90]()

## Runtime Virtual Call Processing

### Address Resolution Logic

The `get_vtable_and_vfunc_addr()` function handles two addressing modes for virtual function calls:

1. **Direct Register Access (`is_brac != -1`)**: When the vtable pointer is directly in a register
2. **Indirect Memory Access (`is_brac == -1`)**: When the register contains a pointer to the vtable pointer

The addressing mode detection occurs at [BPCond64.py:94-101]() by analyzing both the assignment instruction and the call instruction operands using `idc.print_operand()`.

### Virtual Function Address Calculation

```mermaid
flowchart TD
    subgraph "Register Analysis"
        CHECKBRAC["Check Bracket Usage<br/>is_brac_assign & is_brac_call"]
        SETMODE["Set Addressing Mode<br/>is_brac = 0 or -1"]
    end
    
    subgraph "Address Extraction"
        DIRECT["Direct Mode<br/>vtable = read_dbg_qword(register)"]
        INDIRECT["Indirect Mode<br/>vtable = get_reg_value(register)"]
        CALCFUNC["Calculate Function Address<br/>func_addr = vtable + offset"]
        READFUNC["Read Function Pointer<br/>read_dbg_qword(func_addr)"]
    end
    
    subgraph "Return Values"
        PVTABLE["p_vtable_addr"]
        VFUNC["v_func_addr"]
    end
    
    CHECKBRAC --> SETMODE
    SETMODE -->|"is_brac == -1"| INDIRECT
    SETMODE -->|"is_brac != -1"| DIRECT
    
    INDIRECT --> CALCFUNC
    DIRECT --> CALCFUNC
    CALCFUNC --> READFUNC
    READFUNC --> PVTABLE
    READFUNC --> VFUNC
```

**Sources:** [BPCond64.py:25-41](), [BPCond64.py:94-101]()

## Database Enhancement Operations

### Function and Structure Naming

The handler implements a systematic naming convention for discovered virtual functions and vtables:

| Object Type | Naming Pattern | Function |
|-------------|----------------|----------|
| Virtual Functions | `vfunc_<offset>` | `get_fixed_name_for_object()` with "vfunc_" prefix |
| Vtables | `vtable_<offset>` | `get_fixed_name_for_object()` with "vtable_" prefix |
| Vtable Structures | `<vtable_name>_struct` | Generated in `create_vtable_struct()` |

The offset calculation uses `int(address) - idc.get_segm_start(int(address))` to compute the relative offset from the segment start [BPCond64.py:18]().

### Structure Creation and Population

The vtable structure creation process follows this workflow:

```mermaid
graph LR
    subgraph "Structure Management"
        CREATE["create_vtable_struct()"]
        ADDSTRUCT["add_struc()"]
        GETSTRUCT["ida_struct.get_struc_id()"]
    end
    
    subgraph "Member Population"
        ADDALL["add_all_functions_to_struct()"]
        READMEM["read_dbg_qword()"]
        ADDMEMBER["add_struc_member()"]
        NAMEFUNC["idaapi.set_name()"]
    end
    
    subgraph "Documentation"
        ADDCMT["add_comment_to_struct_members()"]
        SETCMT["set_member_cmt()"]
        OPSTROFF["op_stroff()"]
    end
    
    CREATE --> ADDSTRUCT
    ADDSTRUCT -->|"Success"| ADDALL
    ADDSTRUCT -->|"Exists"| GETSTRUCT
    GETSTRUCT --> OPSTROFF
    
    ADDALL --> READMEM
    READMEM -->|"While != 0"| NAMEFUNC
    NAMEFUNC --> ADDMEMBER
    ADDMEMBER --> ADDCMT
    ADDCMT --> SETCMT
```

**Sources:** [BPCond64.py:57-90](), [BPCond64.py:43-55]()

### Cross-Reference Generation

The handler creates cross-references between virtual call sites and their target functions using `idc.add_cref()` at [BPCond64.py:111](). This enables IDA Pro's cross-reference analysis to properly track virtual function usage across the binary.

The cross-reference links the current instruction pointer (`idc.get_reg_value("rip")`) to the resolved virtual function address (`v_func_addr`) with the `idc.XREF_USER` flag.

## Error Handling and Offset Processing

### Dynamic Offset Resolution

When the offset parameter is specified as "*", the handler performs runtime offset extraction from the instruction operand at [BPCond64.py:119-137]():

1. **Operand Parsing**: Extract the second operand using `idc.print_operand()`
2. **Offset Detection**: Search for '+' character indicating offset presence
3. **Register Multiplication**: Handle cases with register scaling (e.g., `[reg + reg*4]`)
4. **Hexadecimal Conversion**: Convert hex offsets ending with 'h'

### Exception Management

The main execution is wrapped in a try-catch block [BPCond64.py:138-141]() that prints the breakpoint address on failure, ensuring that individual breakpoint failures don't halt the overall analysis process.

**Sources:** [BPCond64.py:119-141](), [BPCond64.py:138-141]()

---

# Page: ARM64 Handler

# ARM64 Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BPCondAarch64.py](BPCondAarch64.py)

</details>



The ARM64 Handler is a breakpoint condition handler specifically designed for ARM64 (AArch64) architecture targets within Virtuailor's dynamic analysis phase. This handler executes when conditional breakpoints are triggered during program execution, extracting runtime information to reconstruct C++ virtual function tables and enhance the IDA Pro database with ARM64-specific analysis capabilities.

For information about the Intel x86 and x64 handlers, see [Intel x86 Handler](#5.1) and [Intel x64 Handler](#5.2). For details on how breakpoint conditions are generated and managed, see [Vtable Address Analysis](#4.2) and [Breakpoint Management](#4.3).

## Architecture and Execution Flow

The ARM64 Handler operates as a template-based breakpoint condition that gets dynamically instantiated for each detected virtual call. The handler receives runtime context when breakpoints trigger and performs comprehensive vtable reconstruction.

### Template Instantiation Process

```mermaid
sequenceDiagram
    participant vtAddr as "vtableAddress.py"
    participant Template as "BPCondAarch64.py Template"
    participant Debugger as "IDA Debugger"
    participant Handler as "Instantiated Handler"
    participant Database as "IDA Database"
    
    vtAddr->>Template: "Replace <<<start_addr>>>"
    vtAddr->>Template: "Replace <<<register_vtable>>>"
    vtAddr->>Template: "Replace <<<offset>>>"
    Template->>Debugger: "Create conditional breakpoint"
    
    Note over Debugger: Program execution hits breakpoint
    Debugger->>Handler: "Execute condition with runtime context"
    Handler->>Handler: "Extract register values"
    Handler->>Handler: "Resolve vtable and function addresses"
    Handler->>Database: "Create structures and rename functions"
```

Sources: [BPCondAarch64.py:136-163]()

### Runtime Context Extraction

The handler extracts runtime information using ARM64-specific register access and memory reading operations:

```mermaid
flowchart TD
    PC["PC Register<br/>Current instruction"]
    RegVal["get_reg_value()<br/>Extract vtable register"]
    MemRead["read_dbg_qword()<br/>64-bit memory reads"]
    AddrCalc["Address Calculation<br/>vtable + offset"]
    
    PC --> RegVal
    RegVal --> MemRead
    MemRead --> AddrCalc
    AddrCalc --> VtableAddr["vtable address"]
    AddrCalc --> VfuncAddr["virtual function address"]
    
    VtableAddr --> Naming["get_fixed_name_for_object()<br/>Generate vtable_X names"]
    VfuncAddr --> Naming
    Naming --> Database["IDA Database Updates"]
```

Sources: [BPCondAarch64.py:39-56](), [BPCondAarch64.py:111-135]()

## Core Handler Functions

### Address Resolution and Naming

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `get_vtable_and_vfunc_addr()` | Extract vtable and virtual function addresses | Register dereferencing, offset calculation |
| `get_fixed_name_for_object()` | Generate consistent object names | Segment-relative addressing, prefix application |
| `do_logic()` | Main coordination function | Address resolution, naming, structure creation |

The naming scheme generates predictable identifiers based on segment-relative offsets:

```mermaid
flowchart LR
    Address["Function Address"] --> SegmentCalc["address - segment_start"]
    SegmentCalc --> NameCheck{"Original name<br/>starts with 'sub_'?"}
    NameCheck -->|Yes| NewName["prefix + offset"]
    NameCheck -->|No| KeepName["Keep original name"]
    NewName --> Result["Final name"]
    KeepName --> Result
```

Sources: [BPCondAarch64.py:23-37]()

### ARM64-Specific Vtable Fixes

The handler includes ARM64-specific vtable handling through the `fix_arm_vtable()` function:

```mermaid
flowchart TD
    VfuncAddr["Virtual Function Address"]
    CodeCheck{"is_code(vfunc_addr)"}
    
    VfuncAddr --> CodeCheck
    CodeCheck -->|No| MakeCode["idc.MakeCode(ea)"]
    CodeCheck -->|Yes| Complete["Address ready"]
    MakeCode --> MakeFunc["idc.MakeFunction(ea)"]
    MakeFunc --> Complete
```

This ensures that virtual function addresses are properly recognized as code and converted to functions in the IDA database, addressing ARM64-specific disassembly challenges.

Sources: [BPCondAarch64.py:13-20]()

## Vtable Structure Creation

### Structure Generation Process

The handler creates comprehensive vtable structures that represent the complete virtual function table layout:

```mermaid
flowchart TD
    CreateStruct["create_vtable_struct()"] --> StructName["vtable_name + '_struct'"]
    StructName --> AddStruc["add_struc()"]
    AddStruc --> Success{"Structure created?"}
    
    Success -->|Yes| AddFuncs["add_all_functions_to_struct()"]
    Success -->|No| FindExisting["get_struc_id()"]
    
    AddFuncs --> ReadVtable["Read vtable entries"]
    ReadVtable --> Loop{"More entries?"}
    Loop -->|Yes| FixFunc["fix_arm_vtable()"]
    FixFunc --> RenameFunc["Rename function"]
    RenameFunc --> AddMember["add_struc_member()"]
    AddMember --> NextEntry["Next entry"]
    NextEntry --> Loop
    Loop -->|No| ApplyStruct["op_stroff()"]
    
    FindExisting --> ApplyStruct
    ApplyStruct --> Complete["Structure applied"]
```

Sources: [BPCondAarch64.py:71-95](), [BPCondAarch64.py:97-110]()

### Structure Member Management

The handler adds detailed comments to structure members tracking their usage:

| Component | Function | Details |
|-----------|----------|---------|
| Member Comments | `add_comment_to_struct_members()` | Tracks call origins with "Was called from offset:" |
| Function Naming | `get_fixed_name_for_object()` | Generates `vfunc_` prefixed names |
| Cross-references | `add_cref()` | Links virtual calls to target functions |

Sources: [BPCondAarch64.py:57-69]()

## ARM64 Instruction Parsing

### Operand Analysis

The handler includes sophisticated ARM64 operand parsing for dynamic offset resolution:

```mermaid
flowchart TD
    OffsetCheck{"offset == '*'?"}
    OffsetCheck -->|No| UseOffset["Use provided offset"]
    OffsetCheck -->|Yes| ParseOperand["Parse operand string"]
    
    ParseOperand --> FindPlus{"Contains '+'?"}
    FindPlus -->|No| DirectOffset["Direct register dereference"]
    FindPlus -->|Yes| FindMult{"Contains '*'?"}
    
    FindMult -->|Yes| RegMult["Register multiplication"]
    FindMult -->|No| SimpleAdd["Simple addition"]
    
    RegMult --> CalcOffset["reg_value * multiplier"]
    SimpleAdd --> ExtractOffset["Extract numeric offset"]
    CalcOffset --> FinalOffset["Final offset value"]
    ExtractOffset --> FinalOffset
    DirectOffset --> FinalOffset
    UseOffset --> FinalOffset
```

This handles ARM64 addressing modes including:
- `[register]` - Direct dereferencing
- `[register + offset]` - Register plus immediate offset  
- `[register + reg*multiplier]` - Register plus scaled register

Sources: [BPCondAarch64.py:140-158]()

## Error Handling and Debugging

The handler includes comprehensive error handling for ARM64-specific issues:

```mermaid
flowchart TD
    MainLogic["do_logic()"] --> TryBlock["try: Main operations"]
    TryBlock --> Success["Successful execution"]
    TryBlock --> Exception["Exception caught"]
    
    Exception --> ErrorLog["Print error with PC address"]
    
    FixVtable["fix_arm_vtable()"] --> TryFix["try: Fix vtable entry"]
    TryFix --> FixSuccess["Function created"]
    TryFix --> FixFail["Silent failure (pass)"]
    
    XrefAdd["add_cref()"] --> TryXref["try: Add cross-reference"]
    TryXref --> XrefSuccess["Reference added"]
    TryXref --> XrefLog["Log xref failure"]
```

Error conditions handled:
- Function creation failures at invalid addresses
- Cross-reference addition failures
- Structure creation conflicts
- Invalid register or memory access

Sources: [BPCondAarch64.py:76-79](), [BPCondAarch64.py:129-132](), [BPCondAarch64.py:159-162]()

## Template Parameter System

The handler uses a template-based approach where `vtableAddress.py` replaces specific markers:

| Template Parameter | Replacement Value | Purpose |
|-------------------|------------------|---------|
| `<<<start_addr>>>` | Virtual call offset from segment start | Identifies the calling instruction |
| `<<<register_vtable>>>` | ARM64 register name (e.g., "X0", "X1") | Register containing vtable pointer |
| `<<<offset>>>` | Function offset in vtable or "*" | Static offset or dynamic parsing flag |

Sources: [BPCondAarch64.py:136-139]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI.py](GUI.py)

</details>



This document covers Virtuailor's graphical user interface components, specifically the address range selection dialog implemented in `GUI.py`. This interface provides the primary user interaction point for configuring analysis parameters before the static analysis phase begins.

For information about the main orchestration logic that calls the GUI, see [Main Orchestrator](#4.1). For details about the static analysis that follows GUI input, see [Static Analysis Phase](#4).

## Overview

Virtuailor's user interface consists of a single modal dialog implemented using PyQt5. The interface serves a focused purpose: collecting the memory address range that users want to analyze for virtual function calls. This range selection is critical because it defines the scope of the static analysis phase.

The `VirtuailorBasicGUI` class provides a simple form-based interface that integrates directly with IDA Pro's plugin architecture.

**Sources:** [GUI.py:1-63]()

## Dialog Architecture

The GUI system is built around a single dialog class with callback-based communication:

```mermaid
classDiagram
    class VirtuailorBasicGUI {
        +QtWidgets.QDialog
        -values_cb: function
        -start_line: QtWidgets.QLineEdit
        -stop_line: QtWidgets.QLineEdit
        -base_line: field
        +populate_form(defaults)
        +on_button_clicked()
        +on_button_clicked_cancel()
    }
    
    class QtWidgets.QDialog {
        <<PyQt5>>
    }
    
    class MainOrchestrator {
        +calls GUI
    }
    
    VirtuailorBasicGUI --|> QtWidgets.QDialog
    MainOrchestrator --> VirtuailorBasicGUI : "creates with callback"
    VirtuailorBasicGUI --> MainOrchestrator : "returns via callback"
```

**Sources:** [GUI.py:5-10](), [GUI.py:47-51]()

## Dialog Components

The interface consists of several key components organized in a vertical layout:

| Component | Type | Purpose |
|-----------|------|---------|
| Title Label | `QtWidgets.QLabel` | Displays application name and instructions |
| Help Text | `QtWidgets.QLabel` | Explains how to target entire binary |
| Start Address Field | `QtWidgets.QLineEdit` | Hexadecimal start address input |
| End Address Field | `QtWidgets.QLineEdit` | Hexadecimal end address input |
| OK Button | `QtWidgets.QPushButton` | Confirms selection and triggers callback |
| Cancel Button | `QtWidgets.QPushButton` | Cancels operation and closes dialog |

The dialog layout is constructed in the `populate_form` method which builds the interface programmatically:

```mermaid
flowchart TD
    VBoxLayout["QtWidgets.QVBoxLayout"]
    TitleLabel["Title Label: 'Virtuailor-'"]
    HelpLabel["Help Label: 'target all binary'"]
    StartLabel["Start Address Label"]
    StartInput["start_line: QtWidgets.QLineEdit"]
    EndLabel["End Address Label"] 
    EndInput["stop_line: QtWidgets.QLineEdit"]
    OKButton["OK Button"]
    CancelButton["Cancel Button"]
    
    VBoxLayout --> TitleLabel
    VBoxLayout --> HelpLabel
    VBoxLayout --> StartLabel
    VBoxLayout --> StartInput
    VBoxLayout --> EndLabel
    VBoxLayout --> EndInput
    VBoxLayout --> OKButton
    VBoxLayout --> CancelButton
    
    StartInput --> |"setText(defaults['start'])"| StartLabel
    EndInput --> |"setText(defaults['end'])"| EndLabel
    OKButton --> |"clicked.connect"| OKHandler["on_button_clicked()"]
    CancelButton --> |"clicked.connect"| CancelHandler["on_button_clicked_cancel()"]
```

**Sources:** [GUI.py:11-46]()

## User Interaction Flow

The dialog follows a standard modal interaction pattern with callback-based result handling:

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "Main.py"
    participant GUI as "VirtuailorBasicGUI"
    participant IDA as "IDA Pro"
    
    MainPy->>GUI: __init__(callback, defaults)
    GUI->>GUI: populate_form(defaults)
    GUI->>User: Show dialog
    
    alt User clicks OK
        User->>GUI: Enter addresses & click OK
        GUI->>GUI: on_button_clicked()
        Note over GUI: Parse hex addresses
        GUI->>GUI: int(start_line.text(), 16)
        GUI->>GUI: int(stop_line.text(), 16)
        GUI->>MainPy: values_cb(start, end)
        GUI->>GUI: close()
    else User clicks Cancel
        User->>GUI: Click Cancel
        GUI->>GUI: on_button_clicked_cancel()
        Note over GUI: Set invalid marker
        GUI->>GUI: start_line.text = "banana"
        GUI->>GUI: close()
    end
    
    MainPy->>MainPy: Continue with analysis
```

**Sources:** [GUI.py:47-62]()

## Input Validation and Processing

The dialog handles hexadecimal address input with basic parsing:

- **Input Format**: Hexadecimal addresses without `0x` prefix
- **Parsing**: Uses `int(text, 16)` for conversion from hex strings to integers
- **Default Values**: Pre-populated from `defaults` dictionary passed during initialization
- **Error Handling**: Basic parsing errors would raise exceptions during `int()` conversion

The cancel operation sets a distinctive marker (`"banana"`) in the start field, likely used by the calling code to detect cancellation.

**Sources:** [GUI.py:52-61]()

## Integration with Main System

The GUI integrates with the main system through a callback pattern:

```mermaid
graph LR
    subgraph "Static Analysis Initiation"
        MainPy["Main.py"]
        GUI["VirtuailorBasicGUI"]
        Callback["values_cb callback"]
    end
    
    subgraph "Analysis Pipeline"
        VtableAddr["vtableAddress.py"]
        AddBP["AddBP.py"]
    end
    
    MainPy --> |"create with callback"| GUI
    GUI --> |"user input"| Callback
    Callback --> |"(start, end)"| MainPy
    MainPy --> |"proceed with range"| VtableAddr
    VtableAddr --> AddBP
```

The dialog serves as the entry point for user configuration before the automated analysis begins. Once address ranges are collected, the main orchestrator proceeds with virtual call detection within the specified bounds.

**Sources:** [GUI.py:47-57]()

## Technical Implementation Details

The `VirtuailorBasicGUI` class implementation includes:

- **Inheritance**: Extends `QtWidgets.QDialog` with specific window flags (`QtCore.Qt.WindowSystemMenuHint | QtCore.Qt.WindowTitleHint`)
- **State Management**: Stores callback reference and UI elements as instance variables
- **Modal Behavior**: Dialog blocks execution until user interaction completes
- **Memory Management**: Dialog closes and releases resources after callback execution

The interface uses standard PyQt5 patterns with signal-slot connections for button handling and programmatic layout construction.

**Sources:** [GUI.py:5-10](), [GUI.py:47-51]()

---

# Page: Development Information

# Development Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides essential information for developers who want to contribute to, modify, or extend the Virtuailor codebase. It covers licensing terms, development environment setup, project organization, and contribution guidelines.

For information about the system architecture and component relationships, see [Architecture Overview](#3). For usage instructions and getting started with the tool, see [Getting Started](#2).

## Licensing

Virtuailor is released under the GNU General Public License Version 3 (GPL v3). This copyleft license ensures that the software remains free and open source, requiring any derivative works to be distributed under the same license terms.

### Key License Requirements

| Requirement | Description |
|------------|-------------|
| **Source Code Distribution** | Must provide source code when distributing the software |
| **License Preservation** | Must include GPL v3 license with any distribution |
| **Modification Notice** | Must clearly mark any changes made to the original code |
| **No Warranty** | Software is provided "as is" without warranty |
| **Patent Protection** | Includes protection against patent litigation |

### License Implications for Development

- All contributions to Virtuailor must be compatible with GPL v3
- Any plugins or extensions that link with Virtuailor code must also be GPL v3
- Commercial distribution is allowed but source code must be made available
- Private modifications do not require distribution, but public distribution does

**Sources:** [LICENSE:1-674]()

## Development Environment Setup

Virtuailor is designed as an IDAPython plugin, requiring specific development environment configurations to function properly.

### Required Dependencies

```mermaid
graph TB
    subgraph "Development Environment"
        IDA["IDA Pro 7.x+<br/>Primary Platform"]
        PYTHON["Python 2.7/3.x<br/>IDAPython Compatible"]
        OS["Windows/Linux/macOS<br/>IDA Supported OS"]
    end
    
    subgraph "IDA Pro APIs"
        IDC["idc Module<br/>Legacy API"]
        IDAAPI["idaapi Module<br/>Modern API"]
        IDAUTILS["idautils Module<br/>Utility Functions"]
    end
    
    subgraph "Core Virtuailor Files"
        MAIN["Main.py<br/>Entry Point"]
        VTADDR["vtableAddress.py<br/>Core Analysis"]
        GUI["GUI.py<br/>User Interface"]
        BPCOND["BPCond*.py<br/>Arch Handlers"]
    end
    
    IDA --> IDC
    IDA --> IDAAPI
    IDA --> IDAUTILS
    PYTHON --> MAIN
    
    MAIN --> VTADDR
    MAIN --> GUI
    MAIN --> BPCOND
    
    VTADDR --> IDAAPI
    GUI --> IDAAPI
    BPCOND --> IDAAPI
```

**Sources:** Based on system architecture diagrams and component analysis

### IDE Configuration

The project includes IDE-specific files that should be excluded from version control:

| File Pattern | Purpose |
|-------------|---------|
| `.idea/.name` | PyCharm/IntelliJ project name |
| `.idea/misc.xml` | Project interpreter settings |
| `.idea/modules.xml` | Module configuration |
| `.idea/vcs.xml` | Version control settings |
| `.idea/Virtuailor.iml` | Module definition file |
| `.idea/workspace.xml` | Workspace state (user-specific) |
| `*.pyc` | Compiled Python bytecode |

**Sources:** [.gitignore:2-9]()

## Project Organization

### File Structure and Responsibilities

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN[Main.py<br/>"Main orchestrator"]
        GUI[GUI.py<br/>"Address range selection"]
    end
    
    subgraph "Core Analysis"
        VTADDR[vtableAddress.py<br/>"Vtable detection engine"]
        ADDBP[AddBP.py<br/>"Breakpoint management"]
    end
    
    subgraph "Architecture Handlers"
        BPCOND32[BPCond.py<br/>"Intel x86 handler"]
        BPCOND64[BPCond64.py<br/>"Intel x64 handler"]
        BPCONDARM[BPCondAarch64.py<br/>"ARM64 handler"]
    end
    
    subgraph "Development Files"
        LICENSE[LICENSE<br/>"GPL v3 license"]
        GITIGNORE[.gitignore<br/>"VCS exclusions"]
        GITATTR[.gitattributes<br/>"Git settings"]
    end
    
    MAIN --> VTADDR
    MAIN --> GUI
    VTADDR --> ADDBP
    
    ADDBP -.-> BPCOND32
    ADDBP -.-> BPCOND64  
    ADDBP -.-> BPCONDARM
    
    style MAIN fill:#e1f5fe
    style VTADDR fill:#fff3e0
    style BPCOND64 fill:#e8f5e8
```

### Development Workflow Integration

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Repository"
    participant IDA as "IDA Pro"
    participant FILES as "Project Files"
    
    DEV->>GIT: "git clone virtuailor"
    GIT->>FILES: "Download source files"
    
    Note over DEV,FILES: Development Setup
    DEV->>IDA: "Load IDAPython"
    DEV->>IDA: "exec(open('Main.py').read())"
    
    Note over DEV,FILES: Code Modification
    DEV->>FILES: "Edit .py files"
    DEV->>GIT: "git add/commit changes"
    
    Note over DEV,FILES: Testing
    IDA->>FILES: "Execute modified code"
    FILES->>IDA: "Update IDA database"
    
    Note over DEV,FILES: Version Control
    DEV->>GIT: "git push changes"
```

**Sources:** [.gitignore:1-10](), [.gitattributes:1-3]()

## Version Control Configuration

### Git Settings

The project is configured with specific git attributes for cross-platform compatibility:

- **Line Ending Normalization**: All text files use LF line endings automatically
- **Binary Detection**: Git automatically detects binary vs text files
- **IDE Exclusions**: Development environment files are excluded from tracking

### Excluded Development Artifacts

| Category | Files | Purpose |
|----------|-------|---------|
| **IDE Files** | `.idea/*` | PyCharm/IntelliJ IDEA configuration |
| **Python Cache** | `*.pyc` | Compiled Python bytecode |
| **Build Artifacts** | Build outputs | Generated files from build process |

**Sources:** [.gitignore:2-9](), [.gitattributes:1-2]()

## Contributing Guidelines

### Code Organization Principles

1. **Separation of Concerns**: Each module handles a specific aspect of vtable reconstruction
2. **Architecture Abstraction**: Platform-specific code isolated in separate handlers
3. **IDA Integration**: Consistent use of IDA Pro APIs across all modules
4. **Conditional Logic**: Runtime architecture detection for appropriate handler selection

### Module Dependency Rules

```mermaid
graph TD
    subgraph "Allowed Dependencies"
        MAIN[Main.py] --> VTADDR[vtableAddress.py]
        MAIN --> GUI[GUI.py] 
        MAIN --> ADDBP[AddBP.py]
        VTADDR --> ADDBP
        ADDBP --> HANDLERS[BPCond*.py]
    end
    
    subgraph "IDA Pro Integration Layer"
        IDC_MOD[idc]
        IDAAPI_MOD[idaapi]
        IDAUTILS_MOD[idautils]
    end
    
    MAIN --> IDC_MOD
    VTADDR --> IDAAPI_MOD
    GUI --> IDAUTILS_MOD
    HANDLERS --> IDAAPI_MOD
    
    style MAIN fill:#e1f5fe
    style HANDLERS fill:#e8f5e8
```

### Development Standards

| Aspect | Requirement |
|--------|------------|
| **License Compatibility** | All contributions must be GPL v3 compatible |
| **IDA Pro Versions** | Support IDA Pro 7.x and later |
| **Python Compatibility** | Code must work with IDAPython's Python version |
| **Architecture Support** | New architectures require separate BPCond handler |
| **Error Handling** | Robust error handling for IDA API failures |

**Sources:** System architecture analysis and licensing requirements

## Extension Development

### Adding New Architecture Support

To add support for a new CPU architecture:

1. **Create Architecture Handler**: Implement `BPCond<Architecture>.py` following existing patterns
2. **Update Architecture Detection**: Modify `vtableAddress.py` to detect the new architecture
3. **Template Integration**: Add architecture-specific breakpoint condition templates
4. **Register Resolution**: Implement architecture-specific register and memory access patterns

### Plugin Integration Points

| Integration Point | Module | Purpose |
|------------------|--------|---------|
| **Entry Point** | `Main.py` | Plugin initialization and workflow orchestration |
| **UI Extension** | `GUI.py` | Address range selection and user interaction |
| **Analysis Engine** | `vtableAddress.py` | Core vtable detection and analysis logic |
| **Breakpoint System** | `AddBP.py` | IDA debugger integration and breakpoint management |

**Sources:** Based on component relationship analysis and system architecture