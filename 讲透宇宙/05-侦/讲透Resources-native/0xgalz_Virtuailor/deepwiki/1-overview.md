<!-- source: DeepWiki mcp.deepwiki.com · repo 0xgalz/Virtuailor · page 1 Overview · fetched 2026-11-16 -->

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

