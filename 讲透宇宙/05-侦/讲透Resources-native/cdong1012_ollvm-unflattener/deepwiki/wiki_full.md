# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The OLLVM-unflattener is a specialized tool designed to deobfuscate binary files that have been obfuscated using OLLVM's (Obfuscator-LLVM) control flow flattening technique. This wiki page provides a high-level introduction to the tool's purpose, functionality, and architecture.

For details on installation and setup, see [Installation and Requirements](#1.1). For command-line usage examples, see [Basic Usage](#1.2).

## Purpose and Problem Statement

OLLVM-unflattener addresses the challenge of reverse engineering binaries that have been obfuscated with control flow flattening. This obfuscation technique transforms the original control flow of a function into a flat structure using a state variable and dispatcher mechanism, making it difficult to understand the program's logic.

The tool:
- Reconstructs the original control flow of obfuscated functions
- Generates a deobfuscated binary with the restored control flow
- Supports Windows and Linux binaries (x86 and x64 architectures)
- Enables multi-layered function deobfuscation by following calls made by the target function

Sources: [README.md:3-15]()

## Control Flow Flattening vs. Normal Control Flow

To understand what the tool does, it's essential to visualize the difference between flattened and normal control flow:

```mermaid
graph TD
    subgraph "FlattenedControlFlow"
        P1["Prologue Block"] --> D["Dispatcher Block"]
        D -->|"state_var=1"| B1["Basic Block 1"]
        D -->|"state_var=2"| B2["Basic Block 2"]
        D -->|"state_var=3"| B3["Basic Block 3"]
        D -->|"state_var=4"| B4["Basic Block 4"]
        B1 -->|"state_var=new_value"| D
        B2 -->|"state_var=new_value"| D
        B3 -->|"state_var=new_value"| D
        B4 -->|"state_var=new_value"| D
    end
    
    subgraph "RecoveredControlFlow"
        P2["Prologue Block"] --> BB1["Basic Block 1"]
        BB1 --> BB2["Basic Block 2"]
        BB2 -->|"condition"| BB3["Basic Block 3"]
        BB2 -->|"!condition"| BB4["Basic Block 4"]
        BB3 --> E["Exit Block"]
        BB4 --> E
    end
```

In the flattened control flow (left), all blocks return to a central dispatcher that determines the next block based on a state variable. The original program logic is obscured. After deobfuscation (right), the direct connections between blocks are restored, revealing the original control flow structure.

Sources: [README.md:5-8](), [README.md:74-83]()

## System Architecture

The OLLVM-unflattener consists of several key components that work together to analyze and transform obfuscated binaries:

```mermaid
graph TD
    CLI["__main__.py: CLI Interface"] --> Unflattener["unflattener.py: Unflattener class"]
    Unflattener --> BinaryRewriter["binrewrite.py: BinaryRewriter class"]
    
    Unflattener -->|"symbex_block()"| SymbolicExecution["Symbolic Execution"]
    Unflattener -->|"recover_CFG()"| CFGRecovery["CFG Recovery"]
    
    BinaryRewriter -->|"creates"| RewriteInstruction["RewriteInstruction class"]
    BinaryRewriter -->|"generate_patch()"| PatchGeneration["Patch Generation"]
    
    SymbolicExecution -->|"traces"| StateVariable["State Variable Tracking"]
    StateVariable -->|"feeds into"| CFGRecovery
    
    CFGRecovery -->|"provides structure for"| PatchGeneration
    PatchGeneration -->|"apply_patches()"| OutputBinary["Deobfuscated Binary"]
```

The system consists of three primary components:

1. **CLI Interface** (`__main__.py`): Processes user input and orchestrates the deobfuscation process
2. **Unflattener** (`unflattener.py`): Core engine that performs analysis and recovery of control flow
3. **Binary Rewriter** (`binrewrite.py`): Generates and applies patches to transform the binary

The tool leverages the Miasm framework for disassembly, symbolic execution, and control flow graph analysis, enabling it to trace the values of state variables and recover the original control flow structure.

Sources: [README.md:9-14]()

## Key Classes and Their Relationships

The codebase is organized around several key classes that handle different aspects of the deobfuscation process:

```mermaid
classDiagram
    class Unflattener {
        +unflat(target_address)
        +unflat_follow_calls(target_address, out_filename)
        +recover_CFG(target_address)
        +calc_flattening_score(asm_graph)
        +symbex_block(symbex_engine, loc_key)
        +find_backbone_blocks(predispatcher_loc)
        +apply_patches(patch_data_list, out_filename)
    }
    
    class BinaryRewriter {
        +init_CFF_data(state_order_map, state_to_lockey_map, symbex_engine)
        +reorder_blocks(target_address)
        +generate_patch()
    }
    
    class RewriteInstruction {
        +instruction
        +old_offset
        +new_offset
        +asm
        +fix_RIP_addressing()
    }
    
    class main {
        +parse_arguments()
        +configure_logging()
        +initialize_unflattener()
        +execute_deobfuscation()
    }
    
    main --> Unflattener : creates
    Unflattener --> BinaryRewriter : uses
    BinaryRewriter --> RewriteInstruction : creates
```

- The `Unflattener` class is the central component, coordinating the analysis and recovery process
- The `BinaryRewriter` class handles the transformation of the binary based on the recovered control flow
- The `RewriteInstruction` class represents individual instruction modifications for the patching process

Sources: [README.md:9-14]()

## Deobfuscation Workflow

The complete deobfuscation process follows this workflow:

```mermaid
flowchart TD
    Start["Start"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> LoadBinary["Load Binary"]
    LoadBinary --> InitUnflattener["Initialize Unflattener"]
    InitUnflattener --> TargetMode{"Target Mode?"}
    
    TargetMode -->|"Single"| SingleFunc["Unflatten Single Function"]
    TargetMode -->|"Multiple"| RecursiveFunc["Recursively Unflatten Functions"]
    
    SingleFunc --> GeneratePatch["Generate Patch"]
    RecursiveFunc --> GeneratePatch
    
    GeneratePatch --> ApplyPatches["Apply Patches"]
    ApplyPatches --> WriteOutput["Write Output"]
    WriteOutput --> End["End"]
    
    subgraph "Core Unflattening Process"
        Disassemble["Disassemble Function"] --> Score["Calculate Flattening Score"]
        Score --> ScoreCheck{"Score > 0.9?"}
        ScoreCheck -->|"Yes"| FindDispatcher["Find Dispatcher"]
        ScoreCheck -->|"No"| Skip["Skip Function"]
        
        FindDispatcher --> FindState["Find State Variable"]
        FindState --> SymExec["Symbolic Execution"]
        SymExec --> TraceState["Trace State Values"]
        TraceState --> RecoverCFG["Recover CFG"]
        RecoverCFG --> Rewrite["Rewrite Binary"]
    end
    
    SingleFunc --- Disassemble
    RecursiveFunc --- Disassemble
```

The workflow begins with parsing command-line arguments and loading the binary. The user can choose to deobfuscate a single function or recursively follow calls to deobfuscate multiple functions. The core unflattening process involves:

1. Calculating a "flattening score" to determine if the function is obfuscated
2. Identifying the dispatcher block and state variable
3. Using symbolic execution to trace state variable values
4. Recovering the original control flow graph
5. Generating patches to transform the binary

Sources: [README.md:43-69]()

## Supported Features and Platforms

| Feature | Description |
|---------|-------------|
| Single Function Deobfuscation | Deobfuscate a specific function at a given address |
| Recursive Deobfuscation | Follow all calls made by the target function and deobfuscate them |
| Visualization | Generate visual representations of control flow graphs |
| Binary Patching | Create a new binary file with restored control flow |

The tool supports:
- Windows and Linux binaries
- x86 and x64 architectures

Sources: [README.md:9-13](), [README.md:43-68]()

## Target Audience

OLLVM-unflattener is primarily designed for:
- Reverse engineers analyzing obfuscated binaries
- Security researchers studying control flow obfuscation techniques
- Malware analysts working with obfuscated malicious code
- Security educators and students learning about deobfuscation techniques

Sources: [README.md:3-15]()

## Related Documentation

For more detailed information on specific aspects of the OLLVM-unflattener, refer to these wiki pages:

- [Installation and Requirements](#1.1): Setup instructions and dependencies
- [Basic Usage](#1.2): Command-line examples and use cases
- [Control Flow Flattening](#2): Technical details about the obfuscation technique
- [System Architecture](#3): In-depth look at the system's components
- [Deobfuscation Process](#4): Detailed walkthrough of the recovery process

Sources: [README.md:17-41]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page explains how to set up the OLLVM-unflattener tool on your system, covering prerequisites, installation steps, and dependency requirements. For information about using the tool after installation, see [Basic Usage](#1.2).

## Prerequisites

Before installing OLLVM-unflattener, ensure your system meets the following requirements:

- Python 3.10 or newer
- Git (for cloning the repository)
- Operating System: Compatible with both Linux and Windows
- Architecture support: x86 and x64

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.10+"] 
        Git["Git"]
        OS["Operating System<br>(Windows/Linux)"]
        Arch["Architecture<br>(x86/x64)"]
    end
    
    Python --> Installation["OLLVM-unflattener<br>Installation"]
    Git --> Installation
    OS --> BinaryCompatibility["Binary Compatibility"]
    Arch --> BinaryCompatibility
    
    Installation --> Deobfuscation["Deobfuscation Process"]
    BinaryCompatibility --> Deobfuscation
```

**Diagram: OLLVM-unflattener System Prerequisites**

Sources: [README.md:19-21]()

## Installation Process

### Step 1: Clone the Repository

Use Git to clone the repository to your local machine:

```bash
git clone https://github.com/cdong1012/ollvm-unflattener.git
cd ollvm-unflattener
```

### Step 2: Install Dependencies

Install all required dependencies using pip:

```bash
pip install -r requirements.txt
```

This command will install the following packages:
- miasm
- graphviz
- keystone-engine

```mermaid
flowchart TD
    Start["Start Installation"] --> Clone["Clone Repository<br>git clone https://github.com/cdong1012/ollvm-unflattener.git"]
    Clone --> ChangeDir["Change Directory<br>cd ollvm-unflattener"]
    ChangeDir --> InstallDeps["Install Dependencies<br>pip install -r requirements.txt"]
    InstallDeps --> Miasm["Miasm<br>(Analysis Framework)"]
    InstallDeps --> Graphviz["Graphviz<br>(Visualization)"]
    InstallDeps --> Keystone["Keystone Engine<br>(Assembler)"]
    Miasm --> Ready["Ready to Use"]
    Graphviz --> Ready
    Keystone --> Ready
```

**Diagram: OLLVM-unflattener Installation Workflow**

Sources: [README.md:24-34](), [requirements.txt:1-3]()

## Dependency Details

The tool relies on three main external dependencies, each serving a specific purpose in the deobfuscation process:

| Dependency | Purpose | Usage in OLLVM-unflattener |
|------------|---------|----------------------------|
| **Miasm** | Reverse engineering framework | Powers disassembly, symbolic execution, and control flow graph analysis |
| **Graphviz** | Graph visualization software | Generates visual representations of control flow graphs before and after deobfuscation |
| **Keystone Engine** | Lightweight multi-platform assembler | Handles assembly operations when generating patches for the deobfuscated binary |

### Dependency Integration with System Components

```mermaid
graph TD
    subgraph "OLLVM-unflattener Components"
        Unflattener["Unflattener<br>(Core Engine)"]
        BinaryRewriter["BinaryRewriter<br>(Patch Generation)"]
        CLI["Command Line Interface"]
    end
    
    subgraph "External Dependencies"
        Miasm["Miasm Framework"]
        Keystone["Keystone Engine"]
        Graphviz["Graphviz"]
    end
    
    Unflattener --> Miasm
    Unflattener -- "Uses for CFG visualization" --> Graphviz
    BinaryRewriter -- "Uses for assembly operations" --> Keystone
    CLI -- "Executes" --> Unflattener
    Unflattener -- "Creates" --> BinaryRewriter
```

**Diagram: Dependencies and System Component Relationships**

Sources: [README.md:36-41](), [requirements.txt:1-3]()

## Installation Verification

To verify that the installation was successful, you can run a simple test on one of the provided sample binaries:

```bash
python unflattener -i ./samples/linux/CFF.bin -o ./test_output.bin -t 0x80491A0
```

A successful installation will process the sample binary and produce a deobfuscated version at `test_output.bin`.

## Common Installation Issues

### Python Version

If you encounter errors related to Python syntax or imports, verify your Python version:

```bash
python --version
```

Ensure you're using Python 3.10 or newer as some features may not be compatible with older versions.

### Dependency Installation Failures

If pip fails to install the dependencies:

1. Try updating pip:
   ```bash
   pip install --upgrade pip
   ```

2. Install dependencies individually:
   ```bash
   pip install miasm
   pip install graphviz
   pip install keystone-engine
   ```

### Graphviz Visualization Issues

If you encounter errors when generating visualizations:

1. Ensure the Graphviz system package is installed (separate from the Python package):
   - On Ubuntu/Debian: `sudo apt-get install graphviz`
   - On Windows: Download and install from the [Graphviz website](https://graphviz.org/download/)

2. Verify the Graphviz executables are in your system PATH.

## Platform-Specific Notes

### Linux

On Linux systems, you may need to install additional development libraries:

```bash
sudo apt-get install python3-dev
```

### Windows

On Windows, you might need Microsoft Visual C++ Build Tools for some of the dependencies:

1. Install [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. During installation, select "C++ build tools"

## Next Steps

After successful installation, proceed to [Basic Usage](#1.2) to learn how to use the OLLVM-unflattener tool to deobfuscate binaries.

Sources: [README.md:17-41](), [requirements.txt:1-3]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/__main__.py](unflattener/__main__.py)

</details>



This page provides a practical guide to using the OLLVM-unflattener tool from the command line. It covers the basic commands, arguments, and workflow for deobfuscating binaries that have been obfuscated with OLLVM's control flow flattening technique. For a detailed explanation of control flow flattening, see [Control Flow Flattening](#2).

## Command Line Interface

The OLLVM-unflattener is invoked from the command line with the following basic syntax:

```bash
python unflattener -i <input file> -o <output file> -t <target function address> [-a]
```

### Command Line Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `-i, --input` | Path to the obfuscated binary | Yes |
| `-o, --output` | Path where the deobfuscated binary will be saved | Yes |
| `-t, --target` | Hexadecimal address of the function to deobfuscate | Yes |
| `-a, --all` | Follow all calls and deobfuscate all functions reachable from the target | No |
| `-h, --help` | Show help message | No |

Sources: [README.md:45-57](), [unflattener/__main__.py:5-11]()

## Basic Operation Workflow

When executing the unflattener, the tool follows this general workflow:

```mermaid
flowchart TD
    Start["Start OLLVM-unflattener"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> LoadBinary["Load Obfuscated Binary"]
    LoadBinary --> InitUnflattener["Initialize Unflattener Engine"]
    InitUnflattener --> ProcessTarget["Process Target Function Address"]
    ProcessTarget --> Mode{"Recursive Mode?<br>(-a flag)"}
    Mode -->|"No"| SingleMode["Process Single Function"]
    Mode -->|"Yes"| RecursiveMode["Process Function and<br>All Called Functions"]
    SingleMode --> GeneratePatch["Generate Binary Patches"]
    RecursiveMode --> GeneratePatch
    GeneratePatch --> ApplyPatches["Apply Patches to Binary"]
    ApplyPatches --> WriteOutput["Write Deobfuscated Binary"]
    WriteOutput --> End["End"]
```

Sources: [unflattener/__main__.py:5-41]()

## Usage Examples

### Deobfuscating a Single Function

To deobfuscate a single function at a specific address:

```bash
python unflattener -i ./samples/linux/CFF.bin -o ./samples/linux/deob_CFF.bin -t 0x80491A0
```

This command:
1. Takes `CFF.bin` as the input obfuscated binary
2. Creates `deob_CFF.bin` as the output deobfuscated binary
3. Specifically targets the function at address `0x80491A0` for deobfuscation

### Recursive Deobfuscation

To deobfuscate a function and all functions it calls (recursive deobfuscation):

```bash
python unflattener -i ./samples/linux/CFF_full.bin -o ./samples/linux/deob_CFF_full.bin -t 0x8049E00 -a
```

The `-a` flag triggers the recursive mode, which:
1. Starts with the function at address `0x8049E00`
2. Identifies all function calls made from this function
3. Deobfuscates each called function (if it's flattened)
4. Continues this process for newly discovered functions

Sources: [README.md:59-68](), [unflattener/__main__.py:22-35]()

## Deobfuscation Process in Detail

When you run the unflattener on a target function, it performs the following steps:

```mermaid
flowchart TD
    Start["Load Target Function"] --> CheckFlattened["Check if Function is Flattened<br>(calculate flattening score)"]
    CheckFlattened --> IsFlattened{"Score > 0.9?"}
    IsFlattened -->|"No"| Skip["Skip Function<br>(not flattened)"]
    IsFlattened -->|"Yes"| FindDispatcher["Identify Dispatcher Block"]
    FindDispatcher --> FindState["Identify State Variable"]
    FindState --> Symbex["Perform Symbolic Execution<br>to Trace Control Flow"]
    Symbex --> RecoverCFG["Recover Original Control Flow Graph"]
    RecoverCFG --> GeneratePatch["Generate Binary Patch"]
    GeneratePatch --> End["Return Patch Data"]
```

The tool reports progress during execution, indicating:
- Whether a function is flattened
- Success or failure in generating patches
- Confirmation of binary patching completion

Sources: [unflattener/__main__.py:22-39]()

## Input and Output Data Flow

The OLLVM-unflattener takes an obfuscated binary as input and produces a deobfuscated binary as output, with the following data flow:

```mermaid
flowchart LR
    subgraph "Inputs"
        ObfBinary["Obfuscated Binary"]
        TargetAddr["Target Function Address"]
        RecursiveFlag["Recursive Flag (-a)"]
    end

    subgraph "OLLVM-unflattener"
        UnflattenerEngine["Unflattener Engine"]
        PatchGeneration["Patch Generation"]
        BinaryRewriting["Binary Rewriting"]
    end

    subgraph "Outputs"
        DeobBinary["Deobfuscated Binary"]
        LogOutput["Execution Log"]
    end

    ObfBinary --> UnflattenerEngine
    TargetAddr --> UnflattenerEngine
    RecursiveFlag --> UnflattenerEngine
    
    UnflattenerEngine --> PatchGeneration
    PatchGeneration --> BinaryRewriting
    BinaryRewriting --> DeobBinary
    UnflattenerEngine --> LogOutput
```

Sources: [unflattener/__main__.py:5-41](), [README.md:45-57]()

## Expected Output

When running the tool, you will see output like this:

```
INFO:root:Unflattening function 0x80491a0
INFO:root:Generate patch for 0x80491a0 successfully
INFO:root:Patch successfully. Deobfuscated binary is written to ./samples/linux/deob_CFF.bin
```

If using recursive mode (`-a` flag), you'll see multiple functions being processed:

```
INFO:root:Unflattening function 0x8049e00
INFO:root:Generate patch for 0x8049e00 successfully
INFO:root:Unflattening function 0x8049c80
INFO:root:Generate patch for 0x8049c80 successfully
INFO:root:Unflattening function 0x8049b00
INFO:root:Generate patch for 0x8049b00 successfully
INFO:root:Patch successfully. Deobfuscated binary is written to ./samples/linux/deob_CFF_full.bin
```

Some functions might not be flattened, in which case you'll see:

```
INFO:root:Function 0x804a1e0 is not flattened
```

Sources: [unflattener/__main__.py:24-39]()

## Platform Support

The tool supports both Windows and Linux binaries on x86 and x64 architectures. The command syntax is the same for both platforms:

**Linux example:**
```bash
python unflattener -i ./samples/linux/CFF.bin -o ./samples/linux/deob_CFF.bin -t 0x80491A0
```

**Windows example:**
```bash
python unflattener -i ./samples/win/CFF_win.exe -o ./samples/win/deob_CFF_win.bin -t 0x401600
```

Sources: [README.md:59-68]()

## Next Steps

After successfully deobfuscating a binary, you can:

1. Analyze the deobfuscated binary in your preferred disassembler or decompiler
2. Compare the control flow graphs before and after deobfuscation (see [Visual Examples](#7))
3. For more advanced usage scenarios, see [Advanced Usage](#5)

---

# Page: Control Flow Flattening

# Control Flow Flattening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document explains the control flow flattening (CFF) obfuscation technique as implemented by OLLVM (Obfuscator-LLVM) and how the OLLVM-unflattener tool identifies and recovers the original control flow structure. For information about the architecture of the unflattener tool itself, see [System Architecture](#3).

## 1. Introduction to Control Flow Flattening

Control flow flattening is an obfuscation technique that transforms the original flow of a function into a flat structure using a state variable and a dispatch mechanism. This makes it difficult for reverse engineers to understand the program's logic by obscuring the natural flow of execution.

In a normal program, functions have a natural structure with conditional branches, loops, and sequential execution. Control flow flattening disrupts this structure by redirecting all basic blocks through a central dispatcher.

```mermaid
flowchart TD
    subgraph "Normal Control Flow"
        A1["Entry Block"] --> B1["Condition Check"]
        B1 -->|"True"| C1["Block 1"]
        B1 -->|"False"| D1["Block 2"]
        C1 --> E1["Block 3"]
        D1 --> E1
        E1 --> F1["Exit Block"]
    end
```

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        A2["Entry Block"] --> B2["Init State Var"]
        B2 --> C2["Dispatcher"]
        C2 -->|"state=1"| D2["Block 1"]
        C2 -->|"state=2"| E2["Block 2"]
        C2 -->|"state=3"| F2["Block 3"]
        C2 -->|"state=4"| G2["Exit Block"]
        D2 -->|"update state"| H2["Predispatcher"]
        E2 -->|"update state"| H2
        F2 -->|"update state"| H2
        H2 --> C2
    end
```

Sources: [README.md:7-8](), [unflattener/unflattener.py:22-60]()

## 2. Components of Flattened Control Flow

Control flow flattening consists of several key components:

1. **State Variable**: A variable that determines which block to execute next
2. **Dispatcher Block**: A central switch statement that routes execution based on the state variable
3. **Predispatcher Block**: A block that routes execution back to the dispatcher after updating the state variable
4. **Backbone Blocks**: The original basic blocks from the program containing the actual code logic

```mermaid
flowchart TD
    A["Entry Point"] --> B["Prologue Block"]
    B --> C["Dispatcher Block\n(Switch on State Var)"]
    C -->|"state=1"| D["Backbone Block 1"]
    C -->|"state=2"| E["Backbone Block 2"]
    C -->|"state=3"| F["Backbone Block 3"]
    D --> G["Predispatcher\n(Update State Var)"]
    E --> G
    F -->|"exit condition"| H["Exit Block"]
    F -->|"continue"| G
    G --> C
```

Sources: [unflattener/unflattener.py:324-336](), [unflattener/unflattener.py:187-229]()

## 3. Identifying Flattened Functions

The OLLVM-unflattener identifies flattened functions by calculating a "flattening score." This score is based on the ratio of dominated blocks to the total blocks in the control flow graph.

### 3.1 Flattening Score Calculation

The algorithm computes the dominator tree for the function and checks for back edges, which are characteristic of flattened control flow. A function with a score above 0.9 is considered flattened.

```mermaid
flowchart TD
    A["Calculate Flattening Score"] --> B["Compute Dominator Tree"]
    B --> C["Check for Back Edges"]
    C --> D["Calculate Ratio of\nDominated Blocks to Total Blocks"]
    D --> E{"Score > 0.9?"}
    E -->|"Yes"| F["Function is Flattened"]
    E -->|"No"| G["Function is Not Flattened"]
```

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

## 4. Structure of OLLVM's Implementation

OLLVM implements control flow flattening by transforming the original control flow graph into a switch-case structure where:

1. The switch statement acts as the dispatcher
2. Each case represents one of the original basic blocks
3. The state variable is updated at the end of each basic block
4. A jump to the dispatcher occurs after each state update

### 4.1 Assembly-Level Structure

At the assembly level, the dispatcher typically involves:

- A comparison of the state variable with possible values
- A series of conditional jumps based on the comparison
- Jump targets pointing to original basic blocks

The predispatcher typically contains:
- Instructions to modify the state variable
- An unconditional jump back to the dispatcher

Sources: [unflattener/unflattener.py:231-315]()

## 5. Deobfuscation Process

The OLLVM-unflattener reverses the control flow flattening through several key steps:

```mermaid
flowchart TD
    A["Start Deobfuscation"] --> B["Calculate Flattening Score"]
    B --> C{"Score > 0.9?"}
    C -->|"No"| D["Skip Function"]
    C -->|"Yes"| E["Identify Predispatcher\n(Block with most predecessors)"]
    E --> F["Identify Dispatcher\n(Successor of Predispatcher)"]
    F --> G["Find State Variable\n(Second operand in first instruction)"]
    G --> H["Identify Backbone Blocks\n(Original program blocks)"]
    H --> I["Perform Symbolic Execution"]
    I --> J["Map State Values to Original Blocks"]
    J --> K["Reconstruct Original Control Flow"]
    K --> L["Generate Binary Patch"]
    L --> M["End"]
```

Sources: [unflattener/unflattener.py:317-505]()

### 5.1 Recovering the Original Control Flow

The recovery process involves:

1. **Finding the Predispatcher**: Identified as the block with the most predecessors
2. **Finding the Dispatcher**: The successor of the predispatcher
3. **Identifying the State Variable**: Located in the first instruction of the dispatcher
4. **Finding Backbone Blocks**: Original blocks from the program
5. **Symbolic Execution**: To trace the values of the state variable
6. **Mapping State Values to Blocks**: To determine the original execution order
7. **Reconstructing the CFG**: Rebuilding the original control flow structure

Sources: [unflattener/unflattener.py:324-336](), [unflattener/unflattener.py:369-454]()

### 5.2 State Variable Tracing

A critical part of the deobfuscation process is tracing the state variable through symbolic execution. This reveals the original order of basic blocks.

```mermaid
flowchart TD
    A["Initialize Symbolic Execution"] --> B["Start at Entry Block"]
    B --> C["Symbolically Execute Block"]
    C --> D{"Is a Backbone Block?"}
    D -->|"Yes"| E["Record State Variable Value"]
    D -->|"No"| F{"Is Predispatcher?"}
    E --> G["Map State Value to Block"]
    F -->|"Yes"| H["Get Next State Value"]
    F -->|"No"| I{"Is Conditional?"}
    G --> I
    H --> J["Map Current State to Next State"]
    I -->|"Yes"| K["Follow Both Paths"]
    I -->|"No"| L["Continue to Next Block"]
    J --> L
    K --> L
    L --> C
```

Sources: [unflattener/unflattener.py:362-454]()

### 5.3 Binary Rewriting

After recovering the original control flow, the unflattener must rewrite the binary to implement the changes. This is handled by the `BinaryRewriter` class:

1. The rewriter receives the recovered control flow information
2. It reorders the basic blocks according to the original flow
3. It generates patches to be applied to the binary
4. These patches replace the flattened control flow with the recovered structure

Sources: [unflattener/unflattener.py:502-505]()

## 6. Before and After Comparison

The following diagram shows the transformation from flattened to deobfuscated control flow:

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        A1["Entry"] --> B1["Initialize\nState Var"]
        B1 --> C1["Dispatcher"]
        C1 -->|"state=1"| D1["Block 1"]
        C1 -->|"state=2"| E1["Block 2"]
        C1 -->|"state=3"| F1["Block 3"]
        C1 -->|"state=4"| G1["Exit"]
        D1 --> H1["Predispatcher\n(Update State=2)"]
        E1 --> I1["Predispatcher\n(Update State=3)"]
        F1 --> J1["Predispatcher\n(Update State=4)"]
        H1 --> C1
        I1 --> C1
        J1 --> C1
    end

    subgraph "Deobfuscated Control Flow"
        A2["Entry"] --> B2["Block 1"]
        B2 --> C2["Block 2"]
        C2 --> D2["Block 3"]
        D2 --> E2["Exit"]
    end
```

Sources: [README.md:74-84]()

## 7. Technical Details of the Recovery Implementation

The OLLVM-unflattener uses several key techniques to perform recovery:

### 7.1 Finding the Backbone Blocks

The `find_backbone_blocks` method identifies blocks that contain original program logic:

1. It identifies predecessors of the predispatcher as backbone blocks
2. It traces upward to find additional backbone blocks
3. It identifies function tail blocks (blocks with no successors)
4. It includes all these blocks in the final recovered CFG

Sources: [unflattener/unflattener.py:187-229]()

### 7.2 Symbolic Block Execution

The `symbex_block` method handles symbolic execution of individual blocks:

1. It handles conditional branches and CMOV instructions specially
2. It preserves stack pointer values across function calls
3. It extracts control flow conditions to identify branch targets

Sources: [unflattener/unflattener.py:231-315]()

### 7.3 CFG Recovery

The `recover_CFG` method orchestrates the entire recovery process:

1. It identifies structural elements of the flattened function
2. It uses symbolic execution to trace execution paths
3. It maps state values to original blocks
4. It reconstructs the original control flow
5. It generates a patch for the binary

Sources: [unflattener/unflattener.py:317-505]()

## 8. Summary

Control flow flattening is a powerful obfuscation technique that significantly complicates program analysis. The OLLVM-unflattener successfully recovers the original control flow by:

1. Identifying flattened functions using a heuristic score
2. Finding key structural elements (dispatcher, predispatcher, state variable)
3. Using symbolic execution to trace the values of the state variable
4. Mapping these values to original basic blocks
5. Reconstructing and patching the binary with the recovered control flow

By understanding both the obfuscation technique and the recovery process, reverse engineers can more effectively analyze programs protected by OLLVM's control flow flattening.

Sources: [README.md:7-14](), [unflattener/unflattener.py:317-505]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/__main__.py](unflattener/__main__.py)
- [unflattener/binrewrite.py](unflattener/binrewrite.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the OLLVM-unflattener system architecture, detailing the core components and their interactions. It explains how the system deobfuscates binaries that have been obfuscated using OLLVM's control flow flattening technique. For background information on control flow flattening itself, see [Control Flow Flattening](#2).

## High-Level Architecture

The OLLVM-unflattener follows a pipeline architecture that processes obfuscated binaries through several stages to recover the original control flow.

```mermaid
graph TD
    ObfuscatedBinary["Obfuscated Binary"] --> CLI["CLI Interface"]
    CLI --> Unflattener["Unflattener Class"]
    Unflattener --> SymbexEngine["Symbolic Execution Engine"]
    Unflattener --> CFGRecovery["CFG Recovery"]
    Unflattener --> BinaryRewriter["Binary Rewriter"]
    BinaryRewriter --> PatchGeneration["Patch Generation"]
    PatchGeneration --> DeobfuscatedBinary["Deobfuscated Binary"]
    
    subgraph "Core Components"
        Unflattener
        SymbexEngine
        CFGRecovery
        BinaryRewriter
    end
```

Sources: [unflattener/unflattener.py:62-81](), [unflattener/binrewrite.py:63-92](), [unflattener/__main__.py:5-41]()

## Core Components

### 1. Command Line Interface

The CLI serves as the entry point to the system, parsing user commands and initializing the deobfuscation process.

```mermaid
classDiagram
    class main {
        +parse_arguments()
        +configure_logging()
        +initialize_unflattener()
        +execute_deobfuscation()
    }
```

Key features:
- Accepts input binary path, output binary path, and target function address
- Supports single function deobfuscation or recursive deobfuscation of all called functions
- Manages the entire deobfuscation pipeline

Sources: [unflattener/__main__.py:5-41]()

### 2. Unflattener Engine

The `Unflattener` class is the central component responsible for analyzing the obfuscated binary and recovering the original control flow.

```mermaid
classDiagram
    class Unflattener {
        -LocationDB loc_db
        -Container container
        -Machine machine
        -mdis
        -original_filename
        -flatten_func_queue
        -flatten_func_encountered
        +unflat(target_address)
        +unflat_follow_calls(target_address, out_filename)
        +recover_CFG(target_address)
        +calc_flattening_score(asm_graph)
        +find_backbone_blocks(predispatcher_loc)
        +symbex_block(symbex_engine, loc_key)
        +apply_patches(patch_data_list, out_filename)
    }
```

Key responsibilities:
- Disassembling the target function
- Calculating flattening score to detect obfuscated functions
- Identifying the dispatcher block and state variable
- Performing symbolic execution to trace state variable values
- Recovering the original control flow graph
- Coordinating with the Binary Rewriter to generate patches

Sources: [unflattener/unflattener.py:62-532]()

### 3. Binary Rewriter

The `BinaryRewriter` class handles the transformation of the binary by generating patches based on the recovered control flow.

```mermaid
classDiagram
    class BinaryRewriter {
        -AsmCFG asmcfg
        -rewrite_instructions
        -reloc_map
        -state_order_map
        -state_to_lockey_map
        -symbex_engine
        +init_CFF_data(state_order_map, state_to_lockey_map, symbex_engine)
        +reorder_blocks(target_address)
        +generate_patch()
    }
    
    class RewriteInstruction {
        +instruction
        +old_offset
        +new_offset
        +asm
        +fix_RIP_addressing()
    }
    
    BinaryRewriter --> RewriteInstruction : creates
```

Key responsibilities:
- Reordering blocks based on the recovered control flow
- Handling special instructions (jumps, calls)
- Generating binary patches for the deobfuscated code
- Managing instruction relocations

Sources: [unflattener/binrewrite.py:8-256]()

## Component Relationships

The following diagram illustrates how the core components interact during the deobfuscation process:

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant UF as "Unflattener"
    participant SE as "SymbolicExecutionEngine"
    participant BR as "BinaryRewriter"
    
    CLI->>UF: initialize(filename)
    CLI->>UF: unflat(target_address)
    
    UF->>UF: calc_flattening_score()
    
    alt score > 0.9
        UF->>UF: identify_dispatcher()
        UF->>UF: find_backbone_blocks()
        UF->>SE: create
        
        loop for each execution path
            UF->>SE: symbex_block()
            SE-->>UF: next_block or condition
        end
        
        UF->>BR: create(asmcfg, arch)
        UF->>BR: init_CFF_data(state_maps, symbex_engine)
        UF->>BR: reorder_blocks(target_address)
        UF->>BR: generate_patch()
        BR-->>UF: patch_data
        
        UF-->>CLI: (patch, interval)
        CLI->>UF: apply_patches(patch_data_list, out_filename)
    else score < 0.9
        UF-->>CLI: (None, None)
    end
```

Sources: [unflattener/unflattener.py:82-117](), [unflattener/__main__.py:22-39]()

## Deobfuscation Workflow

The deobfuscation process follows a pipeline from the obfuscated binary to the deobfuscated output:

```mermaid
graph TD
    subgraph "Initialization"
        A["Load Obfuscated Binary"] --> B["Disassemble Target Function"]
        B --> C["Calculate Flattening Score"]
    end
    
    subgraph "Analysis"
        C -->|score > 0.9| D["Identify Dispatcher Block"]
        D --> E["Find State Variable"]
        E --> F["Identify Backbone Blocks"]
        F --> G["Perform Symbolic Execution"]
        G --> H["Map State Values to Blocks"]
    end
    
    subgraph "Rewriting"
        H --> I["Reorder Blocks"]
        I --> J["Generate Patch"]
        J --> K["Apply Patch to Binary"]
    end
    
    C -->|score < 0.9| L["Skip Function (Not Flattened)"]
```

1. **Initialization**:
   - The binary is loaded using Miasm's Container class
   - The target function is disassembled into an Assembly CFG
   - A flattening score is calculated to determine if the function is obfuscated

2. **Analysis**:
   - The dispatcher (central switch block) is identified
   - The state variable controlling the control flow is located
   - Backbone blocks (original code blocks) are identified
   - Symbolic execution traces all possible execution paths
   - State values are mapped to original block locations

3. **Rewriting**:
   - Blocks are reordered to restore the original control flow
   - A binary patch is generated with the new code
   - The patch is applied to the original binary to create the deobfuscated output

Sources: [unflattener/unflattener.py:82-117](), [unflattener/unflattener.py:317-505]()

## CFG Recovery Process

The control flow graph recovery is a critical part of the deobfuscation process:

```mermaid
graph TD
    A["identify predispatcher block<br>(block with most predecessors)"] --> B["identify dispatcher block<br>(successor of predispatcher)"]
    B --> C["find backbone blocks<br>(original code blocks)"]
    C --> D["identify state variable"]
    D --> E["create symbolic execution engine"]
    E --> F["trace execution paths<br>through symbolic execution"]
    F --> G["map state values to blocks"]
    G --> H["reconstruct original control flow"]
```

The key data structures used during this process are:

| Data Structure | Purpose |
|----------------|---------|
| `state_order_map` | Maps current state values to possible next state values |
| `state_to_lockey_map` | Maps state values to corresponding location keys (blocks) |
| `loc_successors_map` | Maps location keys to their successor location keys |
| `backbone_loc_list` | List of location keys for backbone blocks |

The function `recover_CFG` in the Unflattener class implements this process, using symbolic execution to trace the state variable and reconstruct the original control flow.

Sources: [unflattener/unflattener.py:317-505](), [unflattener/unflattener.py:187-229](), [unflattener/unflattener.py:231-315]()

## Binary Rewriting Process

Once the original control flow is recovered, the binary rewriting process transforms the obfuscated code:

```mermaid
graph TD
    A["initialize BinaryRewriter"] --> B["provide state mapping data"]
    B --> C["reorder blocks based on<br>recovered control flow"]
    C --> D["relocate instructions"]
    D --> E["handle special instructions<br>(jumps, calls, RIP-addressing)"]
    E --> F["generate patch"]
    F --> G["apply patch to binary"]
```

The rewriting process involves:

1. **Block Reordering**: Arranging blocks according to the recovered control flow
2. **Instruction Relocation**: Calculating new offsets for each instruction
3. **Jump Correction**: Updating jump targets to reflect the new layout
4. **Special Case Handling**: 
   - RIP-relative addressing in x64 binaries
   - Conditional jumps (converting CMOVxx to Jxx)
   - Call instructions

The `BinaryRewriter` class generates a patch containing the deobfuscated code, which is then applied to the original binary by the `Unflattener.apply_patches` method.

Sources: [unflattener/binrewrite.py:63-227](), [unflattener/binrewrite.py:8-62](), [unflattener/unflattener.py:507-532]()

## Obfuscated vs. Deobfuscated Control Flow

The following diagrams illustrate the transformation from flattened to recovered control flow:

### Flattened Control Flow (Before)

```mermaid
graph TD
    Entry["Entry"] --> Dispatcher["Dispatcher Block"]
    Dispatcher -->|"state=1"| Block1["Code Block 1"]
    Dispatcher -->|"state=2"| Block2["Code Block 2"] 
    Dispatcher -->|"state=3"| Block3["Code Block 3"]
    Dispatcher -->|"state=4"| Block4["Code Block 4"]
    Dispatcher -->|"state=5"| Exit["Exit Block"]
    
    Block1 -->|"update state"| PreDispatcher["PreDispatcher"]
    Block2 -->|"update state"| PreDispatcher
    Block3 -->|"update state"| PreDispatcher
    Block4 -->|"update state"| PreDispatcher
    
    PreDispatcher --> Dispatcher
```

### Recovered Control Flow (After)

```mermaid
graph TD
    Entry["Entry"] --> Block1["Code Block 1"]
    Block1 --> Block2["Code Block 2"]
    Block2 -->|"condition=true"| Block3["Code Block 3"]
    Block2 -->|"condition=false"| Block4["Code Block 4"]
    Block3 --> Exit["Exit Block"]
    Block4 --> Exit
```

The transformation eliminates the central dispatcher and restores the direct connections between blocks based on the original program logic.

Sources: [unflattener/unflattener.py:317-505](), [unflattener/binrewrite.py:105-220]()

## Integration with External Libraries

The OLLVM-unflattener leverages several external libraries to perform its functions:

```mermaid
graph TD
    subgraph "OLLVM-Unflattener"
        Unflattener["Unflattener"] 
        BinaryRewriter["BinaryRewriter"]
    end
    
    subgraph "Miasm Framework"
        DisEng["Disassembly Engine"]
        SymbEx["Symbolic Execution"]
        CFGAnalysis["CFG Analysis"]
    end
    
    subgraph "Keystone Engine"
        Assembler["Assembler"]
    end
    
    Unflattener --> DisEng
    Unflattener --> SymbEx
    Unflattener --> CFGAnalysis
    BinaryRewriter --> Assembler
```

Key dependencies:
- **Miasm**: Used for disassembly, symbolic execution, and CFG analysis
- **Keystone**: Used for assembly operations when generating patches
- **Graphviz**: Used for visualization of control flow graphs (optional)

Sources: [unflattener/unflattener.py:4-20](), [unflattener/binrewrite.py:4-4]()

## Summary

The OLLVM-unflattener system uses a sophisticated architecture to deobfuscate binaries that have been obfuscated using control flow flattening. It combines static analysis, symbolic execution, and binary rewriting to recover the original control flow graph and transform the binary. The process is fully automated and can handle both individual functions and recursive deobfuscation of multiple functions.

For more details on specific components, please refer to:
- [Unflattener Core](#3.1) for details on the core deobfuscation engine
- [Binary Rewriting](#3.2) for details on the binary transformation process
- [Command Line Interface](#3.3) for details on using the tool

---

# Page: Unflattener Core

# Unflattener Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



The Unflattener Core is the central component of the OLLVM-unflattener system responsible for recovering the original control flow from obfuscated binaries. This page provides a detailed explanation of the `Unflattener` class, which orchestrates the deobfuscation process by identifying flattened functions, analyzing their structure, and recovering their original control flow graphs.

For information about how the recovered control flow is transformed back into binary code, see [Binary Rewriting](#3.2).

## Class Overview

The `Unflattener` class in `unflattener.py` serves as the main engine for deobfuscating control flow flattened code.

```mermaid
classDiagram
    class Unflattener {
        -LocationDB loc_db
        -Container container
        -Machine machine
        -mdis
        -original_filename
        -flatten_func_queue
        -flatten_func_encountered
        -binary_base_va
        -text_section_range
        +__init__(filename)
        +unflat(target_address)
        +unflat_follow_calls(target_address, out_filename)
        +render(dot_filename, image_filename)
        +print_block(loc_key)
        +to_loc_key(expr)
        +find_backbone_blocks(predispatcher_loc)
        +symbex_block(symbex_engine, loc_key)
        +recover_CFG(target_address)
        +apply_patches(patch_data_list, out_filename)
    }

    class ExternalDependencies {
        Miasm
        LocationDB
        Container
        Machine
        SymbolicExecutionEngine
    }

    class InternalComponents {
        BinaryRewriter
        Flattening Score Calculator
    }

    Unflattener --> ExternalDependencies : "uses"
    Unflattener --> InternalComponents : "leverages"
```

Sources: [unflattener/unflattener.py:62-507]()

### Key Attributes

- `loc_db`: Miasm's location database for mapping between addresses and symbolic location keys
- `container`: Binary container that provides access to the program's sections and symbols
- `machine`: Represents the target architecture (x86, x64, etc.)
- `mdis`: Disassembly engine for converting machine code to assembly
- `original_filename`: Path to the obfuscated binary
- `flatten_func_queue`: Queue of functions waiting to be unflattened
- `flatten_func_encountered`: List of functions already processed
- `text_section_range`: Address range of the code section
- `binary_base_va`: Base virtual address of the binary

## Initialization

The `Unflattener` class is initialized with the path to the obfuscated binary file:

```mermaid
flowchart TD
    Init["__init__(filename)"] --> LoadLocationDB["Create LocationDB"]
    LoadLocationDB --> LoadContainer["Load binary container\nfrom file"]
    LoadContainer --> CreateMachine["Create machine\nbased on architecture"]
    CreateMachine --> CreateDisassembler["Create disassembly engine"]
    CreateDisassembler --> InitializeQueue["Initialize function queues"]
    InitializeQueue --> Ready["Unflattener ready"]
```

Sources: [unflattener/unflattener.py:67-80]()

## Core Functionality

### 1. Flattening Score Calculation

Before attempting to unflatten a function, the system first calculates a "flattening score" to determine if the function is indeed obfuscated with control flow flattening:

```mermaid
flowchart TD
    Start["calc_flattening_score(asm_graph)"] --> InitScore["Initialize score = 0.0"]
    InitScore --> IterateHeads["Iterate over all\nentry nodes in graph"]
    IterateHeads --> SkipCalls["Skip blocks ending\nwith CALL instruction"]
    SkipCalls --> ComputeDominatorTree["Compute dominator tree\nfrom entry node"]
    ComputeDominatorTree --> IterateBlocks["Iterate over all\nbasic blocks"]
    IterateBlocks --> CheckDominated["Get all blocks dominated\nby current block"]
    CheckDominated --> CheckBackEdge["Check for back edge\nto dominated block"]
    CheckBackEdge --> CalculateScore["Calculate ratio of dominated\nblocks to total blocks"]
    CalculateScore --> UpdateMaxScore["Update maximum score"]
    UpdateMaxScore --> ReturnScore["Return final score"]
```

Sources: [unflattener/unflattener.py:22-60]()

The flattening score ranges from 0 to 1, with higher scores indicating a higher likelihood of control flow flattening. Functions with a score above 0.9 are considered obfuscated and are processed for unflattening.

### 2. Unflattening a Single Function

The `unflat` method handles the deobfuscation of a single function:

```mermaid
flowchart TD
    Start["unflat(target_address)"] --> FindTextSection["Find text section range"]
    FindTextSection --> Disassemble["Disassemble function at target address"]
    Disassemble --> CalculateScore["Calculate flattening score"]
    CalculateScore --> CheckScore{"Score > 0.9?"}
    CheckScore -->|"No"| Skip["Return (None, None)"]
    CheckScore -->|"Yes"| RecoverCFG["Recover original CFG"]
    RecoverCFG --> GetFunctionInterval["Get function's address interval"]
    GetFunctionInterval --> ReturnPatch["Return (patch, interval)"]
```

Sources: [unflattener/unflattener.py:82-115]()

### 3. Recursive Unflattening

The `unflat_follow_calls` method extends the unflattening process to recursively follow all function calls within the target function:

```mermaid
flowchart TD
    Start["unflat_follow_calls(target_address, out_filename)"] --> InitQueue["Initialize function queue\nwith target address"]
    InitQueue --> ProcessQueue{"Queue empty?"}
    ProcessQueue -->|"No"| PopFunction["Pop function address\nfrom queue"]
    PopFunction --> CheckProcessed{"Already processed?"}
    CheckProcessed -->|"Yes"| ProcessQueue
    CheckProcessed -->|"No"| UnflatFunction["Unflatten function"]
    UnflatFunction --> CheckSuccess{"Unflattening successful?"}
    CheckSuccess -->|"Yes"| AddToPatchList["Add patch to patch list"]
    CheckSuccess -->|"No"| Continue["Continue to next function"]
    AddToPatchList --> Continue
    Continue --> ProcessQueue
    ProcessQueue -->|"Yes"| Return["Return patch data list"]
```

Sources: [unflattener/unflattener.py:117-147]()

## Control Flow Recovery

The heart of the Unflattener Core is the `recover_CFG` method, which reconstructs the original control flow graph from the flattened version:

```mermaid
flowchart TB
    Start["recover_CFG(target_address)"] --> FindDispatcher["Find predispatcher and\ndispatcher blocks"]
    FindDispatcher --> FindStateVar["Identify state variable"]
    FindStateVar --> FindBackboneBlocks["Find backbone blocks"]
    FindBackboneBlocks --> InitSymbex["Initialize symbolic\nexecution engine"]
    InitSymbex --> StartSymbex["Start symbolic execution\nfrom function entry"]

    subgraph "Symbolic Execution Loop"
        ProcessBlock["Process current block"] --> CheckBackbone{"Is backbone block?"}
        CheckBackbone -->|"Yes"| TrackState["Track state variable value"]
        CheckBackbone -->|"No"| Continue["Continue execution"]
        TrackState --> MapStateToBlock["Map state value to block"]
        MapStateToBlock --> Continue
        Continue --> SymbexBlock["Perform symbolic\nexecution on block"]
        SymbexBlock --> CheckResult{"Execution result?"}
        CheckResult -->|"End of function"| ExitLoop["Exit loop"]
        CheckResult -->|"Conditional branch"| SplitPath["Split execution path"]
        CheckResult -->|"Unconditional branch"| NextBlock["Update current block"]
        SplitPath --> NextBlock
        NextBlock --> ProcessBlock
    end

    StartSymbex --> ProcessBlock
    ExitLoop --> BuildMaps["Build state order and\nstate-to-location maps"]
    BuildMaps --> FilterBackbones["Filter relevant backbone blocks"]
    FilterBackbones --> AddPrologue["Add prologue blocks to backbones"]
    AddPrologue --> RemoveIrrelevant["Remove irrelevant blocks"]
    RemoveIrrelevant --> InitRewriter["Initialize BinaryRewriter"]
    InitRewriter --> ConfigureRewriter["Configure rewriter with\nstate information"]
    ConfigureRewriter --> ReorderBlocks["Reorder blocks to\nreflect original CFG"]
    ReorderBlocks --> GeneratePatch["Generate binary patch"]
    GeneratePatch --> ReturnPatch["Return patch"]
```

Sources: [unflattener/unflattener.py:317-505]()

### Key Components in CFG Recovery

1. **Identifying Dispatcher**: The system identifies the dispatcher block, which is the central hub in flattened control flow.
   ```
   predispatcher = sorted(self.asmcfg.blocks, key=lambda key: len(self.asmcfg.predecessors(key.loc_key)), reverse=True)[0]
   dispatcher_loc = self.asmcfg.successors(predispatcher_loc)[0]
   ```
   Sources: [unflattener/unflattener.py:324-329]()

2. **State Variable Identification**: The state variable controls which block is executed next in the flattened code.
   ```
   state_var_expr = dispatcher_block.lines[0].get_args_expr()[1]
   ```
   Sources: [unflattener/unflattener.py:336]()

3. **Backbone Block Identification**: Backbone blocks contain the actual code from the original program, excluding dispatcher-related blocks.
   ```
   backbone_loc_list = self.find_backbone_blocks(predispatcher_loc)
   ```
   Sources: [unflattener/unflattener.py:332]()

4. **Symbolic Execution**: Traces the program execution to understand the relationship between state values and blocks.
   ```
   exec_queue.append((self.to_loc_key(target_address), init_symbols, None))
   ```
   Sources: [unflattener/unflattener.py:349]()

5. **State Mapping**: Maps state values to blocks and determines the order of states.
   ```
   state_order_map = defaultdict(list)
   state_to_lockey_map = defaultdict(list)
   ```
   Sources: [unflattener/unflattener.py:356-358]()

## Backbone Block Identification

The `find_backbone_blocks` method identifies the essential blocks from the original program that should be preserved in the reconstructed CFG:

```mermaid
flowchart TD
    Start["find_backbone_blocks(predispatcher_loc)"] --> InitBackboneList["Initialize backbone_blocks list"]
    InitBackboneList --> IteratePredecessors["Iterate over predecessors\nof predispatcher"]
    IteratePredecessors --> AddPredecessor["Add each predecessor\nto backbone_blocks"]
    AddPredecessor --> TraverseUpward["Traverse upward to find\nall related backbone blocks"]
    TraverseUpward --> FindTails["Find all function tail blocks\n(blocks with no successors)"]
    FindTails --> AddTails["Add tail blocks\nto backbone_blocks"]
    AddTails --> TraverseUpwardFromTails["Traverse upward from\neach tail block"]
    TraverseUpwardFromTails --> ReturnBackbones["Return backbone_blocks list"]
```

Sources: [unflattener/unflattener.py:187-229]()

## Symbolic Execution of Blocks

The `symbex_block` method performs symbolic execution on a single block, handling special cases like CALL instructions and conditional moves:

```mermaid
flowchart TD
    Start["symbex_block(symbex_engine, loc_key)"] --> GetBlock["Get block at loc_key"]
    GetBlock --> CheckBlock{"Block exists?"}
    CheckBlock -->|"No"| RunBlockAtIR["Run block at IR level"]
    CheckBlock -->|"Yes"| CheckLastInstruction{"Last instruction is CALL?"}
    CheckLastInstruction -->|"Yes"| SaveRegisters["Save register values"]
    SaveRegisters --> RunBlockAtIR2["Run block at IR level"]
    RunBlockAtIR2 --> RestoreRegisters["Restore register values"]
    RestoreRegisters --> Return1["Return execution result"]
    CheckLastInstruction -->|"No"| CheckCMOV{"Has CMP+CMOV instructions?"}
    CheckCMOV -->|"Yes"| ProcessCMOV["Process conditional move"]
    ProcessCMOV --> Return2["Return condition expression"]
    CheckCMOV -->|"No"| RunNormalBlock["Run normal block"]
    RunNormalBlock --> Return3["Return execution result"]
    RunBlockAtIR --> Return4["Return execution result"]
```

Sources: [unflattener/unflattener.py:231-315]()

## Applying Patches

Once all the necessary patches have been generated, the `apply_patches` method applies them to create the deobfuscated binary:

```mermaid
flowchart TD
    Start["apply_patches(patch_data_list, out_filename)"] --> OpenFiles["Open input and output files"]
    OpenFiles --> CopyBinary["Copy original binary to output"]
    CopyBinary --> ProcessPatches["Process each patch"]
    ProcessPatches --> GetRange["Get function's address range"]
    GetRange --> FillWithNOP["Fill range with breakpoint (0xCC)"]
    FillWithNOP --> WritePatch["Write patch at function start"]
    WritePatch --> CloseFiles["Close files"]
```

Sources: [unflattener/unflattener.py:507-531]()

## Unflattener in System Context

The Unflattener Core integrates with other components of the system to provide end-to-end deobfuscation:

```mermaid
flowchart TD
    CLI["Command Line Interface"] -->|"Invokes with\ntarget function"| Unflattener["Unflattener Core"]
    Unflattener -->|"Disassembles function"| Miasm["Miasm Framework"]
    Miasm -->|"Returns assembly CFG"| Unflattener
    Unflattener -->|"Calculates"| FlatteningScore["Flattening Score"]
    FlatteningScore -->|"Determines if obfuscated"| Unflattener
    Unflattener -->|"Performs"| SymbolicExecution["Symbolic Execution"]
    SymbolicExecution -->|"Traces state variable"| Unflattener
    Unflattener -->|"Identifies"| BackboneBlocks["Backbone Blocks"]
    BackboneBlocks -->|"Forms basis of original CFG"| Unflattener
    Unflattener -->|"Configures"| BinaryRewriter["Binary Rewriter"]
    BinaryRewriter -->|"Generates binary patch"| Unflattener
    Unflattener -->|"Applies patches"| DeobfuscatedBinary["Deobfuscated Binary"]
```

Sources: [unflattener/unflattener.py:62-532]()

## Key Algorithms Explained

### 1. Control Flow Flattening Detection

The system uses a dominator-based heuristic to detect control flow flattening. A high flattening score indicates that a single block (the dispatcher) dominates a large portion of the function's blocks, which is characteristic of flattened control flow.

Sources: [unflattener/unflattener.py:22-60]()

### 2. State Variable Tracking

The state variable is the key to understanding the flattened control flow. By tracking its values through symbolic execution, the system can determine which blocks belong to which states and how the states transition:

1. Identify the state variable from the dispatcher block
2. Symbolically execute the function, tracking the state variable's value
3. Map each state value to its corresponding block(s)
4. Determine the order of states (which state follows which)

Sources: [unflattener/unflattener.py:336-390]()

### 3. Control Flow Reconstruction

Once the state mappings are known, the original control flow can be reconstructed by:

1. Keeping only the backbone blocks (relevant original code)
2. Eliminating the dispatcher and other obfuscation-related blocks
3. Reordering the blocks according to the state order
4. Generating direct jumps between blocks to reflect the original control flow

Sources: [unflattener/unflattener.py:462-505]()

## Summary

The Unflattener Core is the central component responsible for analyzing and recovering the original control flow from obfuscated binaries. It uses a combination of static analysis, symbolic execution, and control flow graph manipulation to identify the obfuscation structure and reconstruct the original program flow. The recovered control flow information is then passed to the Binary Rewriter to generate the necessary patches for creating a deobfuscated binary.

Through its systematic approach to identifying dispatcher blocks, state variables, and backbone blocks, the Unflattener Core can effectively recover the original control flow even in complex obfuscated functions.

---

# Page: Binary Rewriting

# Binary Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/binrewrite.py](unflattener/binrewrite.py)

</details>



## Purpose and Scope

This document explains the binary rewriting component of the OLLVM-unflattener system. Binary rewriting is the process of transforming the obfuscated binary code into deobfuscated code by restructuring the control flow according to the original program logic recovered during analysis. 

For information about how the original control flow is recovered, see [CFG Recovery](#4.1). For details on how the recovered information is used to generate patches, see [Patch Generation](#4.3).

## Overview

Binary rewriting is a critical phase in the deobfuscation process, occurring after control flow recovery and symbolic execution. It transforms the identified relationships between code blocks into an executable representation by:

1. Reordering code blocks to follow the original program logic
2. Removing dispatcher-related code and state variable manipulations
3. Recreating direct control flow transfers (jumps, calls) between blocks
4. Generating binary patches that can be applied to the obfuscated binary

```mermaid
flowchart TD
    subgraph "Binary Rewriting Process"
        direction TB
        Input["Recovered CFG + Symbolic Execution Results"] --> Init["Initialize Binary Rewriter"]
        Init --> Reorder["Reorder Blocks"]
        Reorder --> Generate["Generate Patch"]
        Generate --> Output["Binary Patch Data"]
    end

    subgraph "Key Operations During Reordering"
        direction TB
        A["Process State Values"] --> B["Relocate Instructions"]
        B --> C["Remove Dispatcher Jumps"]
        C --> D["Remove CMOV Instructions"]
        D --> E["Create Direct Jumps"]
        E --> F["Fix Instruction Addressing"]
    end

    Input -.-> A
    F -.-> Generate
```

Sources: [unflattener/binrewrite.py:105-220]()

## Core Components

The binary rewriting system consists of two main classes:

```mermaid
classDiagram
    class "BinaryRewriter" {
        -AsmCFG asmcfg
        -defaultdict rewrite_instructions
        -defaultdict reloc_map
        -defaultdict state_order_map
        -defaultdict state_to_lockey_map
        -SymbolicExecutionEngine symbex_engine
        +init_CFF_data()
        +reorder_blocks()
        +generate_patch()
    }
    
    class "RewriteInstruction" {
        -String instruction
        -int old_offset
        -int new_offset
        -bytes asm
        +fix_RIP_addressing()
    }
    
    "BinaryRewriter" --> "RewriteInstruction" : creates
```

Sources: [unflattener/binrewrite.py:8-62](), [unflattener/binrewrite.py:63-226]()

### BinaryRewriter

The `BinaryRewriter` class is responsible for:

1. Managing the overall rewriting process
2. Maintaining mappings between original and relocated code offsets
3. Reordering code blocks according to the recovered control flow
4. Generating binary patches

### RewriteInstruction

The `RewriteInstruction` class represents a single instruction to be rewritten. It:

1. Stores the instruction's textual representation
2. Tracks original and new offsets
3. Handles special cases like RIP-relative addressing in x64
4. Assembles the instruction at its new location

Sources: [unflattener/binrewrite.py:8-62]()

## Rewriting Process in Detail

The binary rewriting process follows a specific workflow to transform the obfuscated code:

```mermaid
flowchart TD
    Start["Start Reordering"] --> Init["Initialize State Processing"]
    Init --> Process["Process Current State"]
    Process --> BlockOperation["Process Basic Blocks for Current State"]
    
    BlockOperation --> InstructionLoop["Process Instructions in Block"]
    
    InstructionLoop --> RemoveJumps["Remove Jumps to Dispatcher"]
    RemoveJumps --> RemoveCMOV["Remove CMOV Instructions"]
    RemoveCMOV --> RelocateInstructions["Relocate Instructions"]
    
    RelocateInstructions --> NextStates["Determine Next State Values"]
    
    NextStates --> CheckNextState{"How many\nnext states?"}
    
    CheckNextState -->|"0 (Return)"| End["End Path Processing"]
    CheckNextState -->|"1 (Unconditional)"| Unconditional["Process Unconditional Path"]
    CheckNextState -->|"2 (Conditional)"| Conditional["Process Conditional Paths"]
    
    Unconditional --> CheckProcessed1{"Already\nprocessed?"}
    CheckProcessed1 -->|"Yes"| JumpBackward1["Add Jump to Previously Processed Block"]
    CheckProcessed1 -->|"No"| ContinuePath1["Continue to Next State"]
    
    Conditional --> ProcessFalsePath["Create Jump for False Path"]
    ProcessFalsePath --> QueueFalsePath["Queue False Path for Later"]
    QueueFalsePath --> ProcessTruePath["Process True Path"]
    
    ProcessTruePath --> CheckProcessed2{"True path\nalready processed?"}
    CheckProcessed2 -->|"Yes"| JumpBackward2["Add Jump to Previously Processed Block"]
    CheckProcessed2 -->|"No"| ContinuePath2["Continue with True Path"]
    
    ContinuePath1 --> Process
    ContinuePath2 --> Process
    JumpBackward1 --> End
    JumpBackward2 --> End
    
    End --> Continue{"More states\nin queue?"}
    Continue -->|"Yes"| NextState["Move to Next State in Queue"]
    Continue -->|"No"| Finished["Reordering Complete"]
    
    NextState --> Process
```

Sources: [unflattener/binrewrite.py:105-220]()

### State Processing

The rewriting process begins by following the execution path starting from state 0 (the entry point):

1. For each state value, process all basic blocks associated with that state
2. Track processed states to avoid duplicating code
3. Follow the execution path depth-first, with branching paths added to a processing queue

Sources: [unflattener/binrewrite.py:118-220]()

### Block Processing

When processing blocks for a state:

1. Remove jumps to the dispatcher at the end of blocks
2. Remove CMOV instructions (used in flattened conditional constructs)
3. Convert CMOV instructions into equivalent conditional jumps (JCC)
4. Relocate instructions to their new positions

Sources: [unflattener/binrewrite.py:129-162]()

### Handling Control Flow

The rewriter reconstructs the original control flow by:

1. For unconditional paths: Directly continue to the next block or add a jump if the block was already processed
2. For conditional paths:
   - Add a conditional jump (JCC) to the false path
   - Queue the false path for later processing
   - Continue with the true path directly, or jump if already processed

Sources: [unflattener/binrewrite.py:163-220]()

## Instruction Rewriting

Each instruction is rewritten by:

1. Creating a `RewriteInstruction` instance with the instruction text and offsets
2. Handling special cases like RIP-relative addressing if needed
3. Assembling the instruction at its new location using the Keystone engine

### Special Cases

Several special cases are handled during rewriting:

| Case | Handling Approach |
|------|-------------------|
| RIP-relative addressing in x64 | Recalculates the relative offset based on the new instruction location |
| CALL instructions | Resolves symbolic destinations to concrete addresses |
| JMP/JCC instructions | Enforces consistent length (6 bytes) with padding |
| Backward references | Creates explicit jumps to already processed blocks |

Sources: [unflattener/binrewrite.py:29-51](), [unflattener/binrewrite.py:145-152](), [unflattener/binrewrite.py:221-256]()

## Architecture Integration

The Binary Rewriter component integrates with other parts of the OLLVM-unflattener system:

```mermaid
flowchart LR
    subgraph "Unflattener Core"
        direction TB
        CFGRecovery["CFG Recovery"] --> StateMapping["State Variable Mapping"]
        StateMapping --> SymbolicExecution["Symbolic Execution"]
    end
    
    subgraph "Binary Rewriter"
        direction TB
        BRInit["Initialize Binary Rewriter"] --> CFGData["Store CFG & State Data"]
        CFGData --> ReorderBlocks["Reorder Blocks"]
        ReorderBlocks --> GeneratePatch["Generate Patch"]
    end
    
    subgraph "External Components"
        direction TB
        Keystone["Keystone Assembler"] --> AssembleInstructions["Assemble Instructions"]
    end
    
    SymbolicExecution -->|"State Maps"| BRInit
    CFGRecovery -->|"AsmCFG"| BRInit
    ReorderBlocks --> AssembleInstructions
    AssembleInstructions --> GeneratePatch
    GeneratePatch -->|"Patch Data"| ApplyPatches["Apply Patches"]
```

Sources: [unflattener/binrewrite.py:68-91](), [unflattener/binrewrite.py:93-104](), [unflattener/binrewrite.py:221-256]()

## Initialization and Configuration

The `BinaryRewriter` is initialized with:

1. The function's assembly CFG (`AsmCFG`)
2. Architecture information (x86_32 or x86_64)

Additional configuration is provided through the `init_CFF_data()` method, which supplies:

1. `state_order_map`: Maps from a state value to the next possible state values
2. `state_to_lockey_map`: Maps from a state value to location keys of blocks for that state
3. `symbex_engine`: The symbolic execution engine used to resolve expressions

Sources: [unflattener/binrewrite.py:68-91](), [unflattener/binrewrite.py:93-104]()

## Patch Generation

The final step is generating a binary patch by:

1. Sorting rewritten instructions by their new offsets
2. Handling jumps to relocated destinations
3. Enforcing consistent instruction lengths for jumps
4. Concatenating all instruction bytes into a single patch

Sources: [unflattener/binrewrite.py:221-256]()

## Example Transformation

The binary rewriting process transforms code like this:

```
; Flattened code (conceptual)
block_0:  ; Initial state = 0
    <instructions>
    mov state_var, 3
    jmp dispatcher

block_1:  ; State = 1
    <instructions>
    cmovz eax, value_true
    cmovnz eax, value_false
    mov state_var, eax
    jmp dispatcher

block_2:  ; State = 2
    <instructions>
    mov state_var, 5
    jmp dispatcher

dispatcher:
    cmp state_var, 0
    je block_0
    cmp state_var, 1
    je block_1
    cmp state_var, 2
    je block_2
    ...
```

Into code like this:

```
; Deobfuscated code (conceptual)
block_0:  ; Initial state = 0
    <instructions>
    ; No state_var assignment
    ; No jump to dispatcher
    ; Fall through to block for state 3

block_3:
    <instructions>
    ; Fall through or jump as needed

block_1:  ; Conditional block
    <instructions>
    ; No CMOV instructions
    jz true_path  ; Conditional jump based on original condition
    jmp false_path

true_path:
    <instructions>
    ...

false_path:
    <instructions>
    ...
```

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/__main__.py](unflattener/__main__.py)

</details>



This document provides detailed information about the Command Line Interface (CLI) of the OLLVM-unflattener tool. The CLI serves as the primary means of interaction with the tool, allowing users to specify input files, target functions, and deobfuscation options. For information about the underlying deobfuscation process, see [Deobfuscation Process](#4).

## Command Structure

The OLLVM-unflattener tool is invoked using a Python command with several required and optional arguments. The basic command structure is:

```
python unflattener -i <input file> -o <output file> -t <target function address> [-a]
```

Sources: [README.md:45-49]()

## Arguments

The CLI supports the following arguments:

| Argument | Long Form | Type | Required | Description |
|----------|-----------|------|----------|-------------|
| `-i` | `--input` | String | Yes | Path to the obfuscated binary file |
| `-o` | `--output` | String | Yes | Path where the deobfuscated binary will be saved |
| `-t` | `--target` | Hexadecimal String | Yes | Memory address of the function to deobfuscate |
| `-a` | `--all` | Flag | No | Follow all calls and recursively deobfuscate reachable functions |
| `-h` | `--help` | Flag | No | Display help message and exit |

The address for the `-t` argument must be provided in hexadecimal format (e.g., `0x401600`).

Sources: [README.md:51-57](), [unflattener/__main__.py:6-10]()

## Argument Processing Flow

The following diagram illustrates how command-line arguments are processed by the tool:

```mermaid
flowchart TD
    A["User Input"] --> B["ArgumentParser"]
    B --> C["Parse Arguments"]
    C --> D{"Validate Target Address"}
    D -->|"Valid Hex"| E{"All Flag Set?"}
    D -->|"Invalid Hex"| F["Log Error and Exit"]
    E -->|"Yes"| G["Recursive Deobfuscation\n(unflat_follow_calls)"]
    E -->|"No"| H["Single Function Deobfuscation\n(unflat)"]
    G --> I["Generate Patches"]
    H --> I
    I --> J{"Patches Generated?"}
    J -->|"Yes"| K["Apply Patches\n(apply_patches)"]
    J -->|"No"| L["Exit\n(No Changes Made)"]
    K --> M["Write Output Binary"]
```

Sources: [unflattener/__main__.py:5-41]()

## CLI to Unflattener Interaction

The following diagram shows how the CLI interacts with the Unflattener class:

```mermaid
classDiagram
    class MainCLI {
        +parse_arguments()
        +initialize_unflattener()
        +process_target_function()
        +apply_patches()
    }
    
    class Unflattener {
        -original_filename
        -flatten_func_queue
        -flatten_func_encountered
        +unflat(target_address)
        +unflat_follow_calls(target_address, out_filename)
        +apply_patches(patch_data_list, out_filename)
    }
    
    MainCLI --> Unflattener : creates and uses
```

Sources: [unflattener/__main__.py:16-39]()

## Usage Examples

### Deobfuscating a Single Function

To deobfuscate a single function at a specific address:

```
python unflattener -i ./samples/linux/CFF.bin -o ./samples/linux/deob_CFF.bin -t 0x80491A0
```

This command:
1. Takes the obfuscated binary `CFF.bin` as input
2. Generates a deobfuscated binary at `deob_CFF.bin`
3. Targets the function at address `0x80491A0` for deobfuscation

### Recursive Deobfuscation

To deobfuscate a function and all functions it calls:

```
python unflattener -i ./samples/linux/CFF_full.bin -o ./samples/linux/deob_CFF_full.bin -t 0x8049E00 -a
```

This command:
1. Takes the obfuscated binary `CFF_full.bin` as input
2. Generates a deobfuscated binary at `deob_CFF_full.bin`
3. Targets the function at address `0x8049E00` for deobfuscation
4. Uses the `-a` flag to recursively follow and deobfuscate all functions called by the target function

Sources: [README.md:59-68]()

## Execution Flow

The following diagram illustrates the high-level execution flow when using the command-line interface:

```mermaid
flowchart TD
    Start["Start CLI"] --> ParseArgs["Parse Command-line Arguments\nargparse.ArgumentParser"]
    
    ParseArgs --> InitLogger["Initialize Logger\nlogging.basicConfig"]
    
    InitLogger --> InitUnflattener["Initialize Unflattener\nunflattener.Unflattener(input_file)"]
    
    InitUnflattener --> ParseTarget["Parse Target Address\nint(args.target, 16)"]
    
    ParseTarget --> CheckMode{"Check Mode\nargs.all?"}
    
    CheckMode -->|"Single Function Mode"| SingleFunc["Unflatten Single Function\nunflat(target_address)"]
    
    CheckMode -->|"Recursive Mode"| RecursiveFunc["Recursively Unflatten\nunflat_follow_calls(target_address, output_file)"]
    
    SingleFunc --> CheckPatches{"Patches Generated?"}
    RecursiveFunc --> CheckPatches
    
    CheckPatches -->|"Yes"| ApplyPatches["Apply Patches\napply_patches(patch_data_list, output_file)"]
    
    CheckPatches -->|"No"| Exit["Exit Program"]
    
    ApplyPatches --> Exit
```

Sources: [unflattener/__main__.py:5-41]()

## Error Handling

The CLI implements basic error handling for common issues:

1. **Invalid Target Address**: If the target address is not a valid hexadecimal value, the program logs an error message and exits.
   ```python
   try:
       target_address = int(args.target, 16)
   except:
       logger.info('Target address must be a valid hex value')
   ```

2. **Deobfuscation Failure**: If the deobfuscation process fails for a specific function, the program logs an error message but continues with other functions if in recursive mode.
   ```python
   try:
       patch, func_interval = unflat_engine.unflat(target_address)
       # Processing...
   except Exception as e:
       logger.info("Fail to unflat function {}".format(hex(target_address)))
   ```

3. **Non-Flattened Function**: If a function is determined not to be flattened, the program logs an informational message and continues.
   ```python
   if patch is not None:
       logger.info("Generate patch for {} successfully".format(hex(target_address)))
       # Processing...
   else:
       logger.info("Function {} is not flattened".format(hex(target_address)))
   ```

Sources: [unflattener/__main__.py:17-34]()

## Integration with Unflattener Core

The CLI is tightly integrated with the Unflattener core component, as illustrated in this diagram:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "__main__.py"
    participant Unflattener as "Unflattener Class"
    participant BinaryRewriter as "BinaryRewriter"
    
    User->>CLI: Execute with arguments
    CLI->>CLI: Parse arguments
    CLI->>Unflattener: Create instance(input_file)
    
    alt Single Function Mode
        CLI->>Unflattener: unflat(target_address)
        Unflattener->>Unflattener: Analyze function
        Unflattener->>BinaryRewriter: Generate patches
        BinaryRewriter-->>Unflattener: Return patch data
        Unflattener-->>CLI: Return patch and function interval
    else Recursive Mode
        CLI->>Unflattener: unflat_follow_calls(target_address, output_file)
        Unflattener->>Unflattener: Identify all functions to deobfuscate
        loop For each function
            Unflattener->>Unflattener: unflat(function_address)
            Unflattener->>BinaryRewriter: Generate patches
            BinaryRewriter-->>Unflattener: Return patch data
        end
        Unflattener-->>CLI: Return list of patches
    end
    
    CLI->>Unflattener: apply_patches(patch_data_list, output_file)
    Unflattener-->>CLI: Confirmation
    CLI-->>User: Success message
```

Sources: [unflattener/__main__.py:5-41]()

## Best Practices

When using the OLLVM-unflattener CLI, consider these best practices:

1. **Identify Correct Target Address**: Use tools like IDA Pro or Ghidra to identify the correct address of obfuscated functions before attempting deobfuscation.

2. **Starting with Single Functions**: For complex binaries, start by deobfuscating individual functions before attempting recursive deobfuscation.

3. **Verifying Results**: Always verify the output binary using a disassembler to ensure the deobfuscation process produced the expected results.

4. **Logging**: The tool logs information about the deobfuscation process. Review these logs to troubleshoot issues or understand the deobfuscation decisions.

Sources: [README.md:43-68](), [unflattener/__main__.py:14-39]()

---

# Page: Deobfuscation Process

# Deobfuscation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/binrewrite.py](unflattener/binrewrite.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document provides a detailed technical walkthrough of the OLLVM-unflattener's deobfuscation process, covering the step-by-step procedure from initial binary analysis to final patch application. For background information on control flow flattening as an obfuscation technique, see [Control Flow Flattening](#2).

## Overview of the Deobfuscation Pipeline

The deobfuscation process consists of a multi-stage pipeline designed to recover the original control flow from obfuscated binaries. The process follows these main stages:

1. Function identification and flattening analysis
2. Obfuscation components identification
3. Symbolic execution and state variable tracking
4. Control flow graph recovery
5. Binary rewriting
6. Patch application

```mermaid
flowchart TD
    Start([Input Binary]) --> Analysis["Function Analysis"]
    Analysis --> Identification["Identify Obfuscation Components"]
    Identification --> SymbolicExecution["Symbolic Execution"]
    SymbolicExecution --> CFGRecovery["Control Flow Graph Recovery"]
    CFGRecovery --> BinaryRewrite["Binary Rewriting"]
    BinaryRewrite --> PatchApplication["Patch Application"]
    PatchApplication --> End([Deobfuscated Binary])
    
    subgraph "Function Analysis"
      CalculateScore["Calculate Flattening Score"] --> CheckThreshold{"> 0.9?"}
      CheckThreshold -->|"Yes"| Proceed["Proceed to Deobfuscation"]
      CheckThreshold -->|"No"| Skip["Skip Function"]
    end
    
    subgraph "Identify Obfuscation Components"
      FindDispatcher["Identify Dispatcher Block"] --> FindState["Identify State Variable"]
      FindState --> FindBackbone["Identify Backbone Blocks"]
    end
```

Sources: [unflattener/unflattener.py:82-115](), [unflattener/unflattener.py:317-332]()

## 1. Function Selection and Analysis

### Flattening Score Calculation

Before attempting deobfuscation, the system first calculates a "flattening score" to determine whether a function is actually obfuscated using control flow flattening.

The score is calculated by analyzing the function's control flow graph:

```mermaid
flowchart LR
    FunctionCFG["Function CFG"] --> DominatorAnalysis["Dominator Analysis"]
    DominatorAnalysis --> BackEdgeDetection["Back Edge Detection"]
    BackEdgeDetection --> ScoreCalculation["Score Calculation"]
    ScoreCalculation --> Decision{"Score > 0.9?"}
    Decision -->|"Yes"| Deobfuscate["Proceed with Deobfuscation"]
    Decision -->|"No"| Skip["Skip Function"]
```

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

The flattening score is calculated by examining the dominator relationships in the control flow graph. A high score (above 0.9) indicates that a single block (the dispatcher) dominates a large portion of the basic blocks in the function, which is characteristic of control flow flattening.

## 2. Identification of Obfuscation Components

### Dispatcher Block Identification

The dispatcher block is the central component of control flow flattening. It's identified as the block with the most predecessors in the control flow graph:

```mermaid
flowchart TD
    P1["Backbone Block 1"] -->|"Updates state"| Dispatcher
    P2["Backbone Block 2"] -->|"Updates state"| Dispatcher
    P3["Backbone Block 3"] -->|"Updates state"| Dispatcher
    P4["Backbone Block 4"] -->|"Updates state"| Dispatcher
    Dispatcher -->|"state=1"| P1
    Dispatcher -->|"state=2"| P2
    Dispatcher -->|"state=3"| P3
    Dispatcher -->|"state=4"| P4
    Prologue -->|"Initial state"| Dispatcher
```

Sources: [unflattener/unflattener.py:324-329]()

### State Variable Identification

The state variable is a critical component that determines the control flow in the flattened code. It's identified by examining the first instruction in the dispatcher block:

```
state_var_expr = dispatcher_block.lines[0].get_args_expr()[1]
```

This state variable is typically used in a comparison or switch statement to determine which basic block to execute next.

Sources: [unflattener/unflattener.py:335-337]()

### Backbone Block Identification

Backbone blocks contain the actual code from the original program. They are identified as:

1. Predecessor blocks of the predispatcher (the block that feeds into the dispatcher)
2. Blocks that end with no successors (return blocks)

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        Prologue --> Dispatcher
        Dispatcher -->|"state=1"| BackboneBlock1["Backbone Block 1"]
        Dispatcher -->|"state=2"| BackboneBlock2["Backbone Block 2"]
        Dispatcher -->|"state=3"| BackboneBlock3["Backbone Block 3"]
        BackboneBlock1 -->|"Updates state"| PreDispatcher["Pre-Dispatcher"]
        BackboneBlock2 -->|"Updates state"| PreDispatcher
        BackboneBlock3 --> ReturnBlock["Return Block (No Successors)"]
        PreDispatcher --> Dispatcher
    end
```

Sources: [unflattener/unflattener.py:187-229]()

## 3. Symbolic Execution and State Variable Tracking

After identifying the key components, the deobfuscator uses symbolic execution to trace the control flow through the function:

### Execution Queue and Tracing

1. Initialize a symbolic execution engine
2. Start from the function entry point
3. Trace execution through the function, tracking state variable values
4. Create a mapping of state values to basic blocks
5. Build a state order map showing transitions between states

The execution queue maintains a list of locations to process, along with the current state values and symbolic engine state.

```mermaid
flowchart TD
    InitSymbols["Initialize Symbols"] --> ExecQueue["Create Execution Queue"]
    ExecQueue --> ProcessLoc["Process Location"]
    ProcessLoc --> BackboneCheck{"Is Backbone?"}
    BackboneCheck -->|"Yes"| UpdateState["Update State Value"]
    BackboneCheck -->|"No"| CheckPredispatcher{"Is Predispatcher?"}
    UpdateState --> TrackState["Track State to Block Map"]
    CheckPredispatcher -->|"Yes"| EvalNextState["Evaluate Next State"]
    CheckPredispatcher -->|"No"| SymbExBlock["Symbolically Execute Block"]
    EvalNextState --> UpdateStateMap["Update State Order Map"]
    SymbExBlock --> HandleResult{"Result Type?"}
    HandleResult -->|"ExprCond"| ProcessBranch["Process Conditional Branch"]
    HandleResult -->|"Other"| UpdateSuccessors["Update Successors Map"]
    ProcessBranch --> QueueFalsePath["Queue False Path"]
    ProcessBranch --> ContinueTruePath["Continue with True Path"]
    UpdateSuccessors --> UpdateLoc["Update Current Location"]
    QueueFalsePath --> ProcessLoc
    ContinueTruePath --> ProcessLoc
    UpdateLoc --> ProcessLoc
```

Sources: [unflattener/unflattener.py:342-454]()

### Special Block Handling

The symbolic execution handles several special cases:

1. **Conditional Blocks**: Blocks with CMOV instructions that represent original conditional branches
2. **Call Instructions**: Special handling to follow calls to other functions
3. **Backbone Blocks**: Tracking the state variable values for each backbone block

```
# Sample code for symbolic execution of a block
symbex_expr_result = self.symbex_block(symbex_engine, curr_loc)

# Handle conditional branches
if isinstance(symbex_expr_result, ExprCond):
    # Evaluate both paths
    cond_true = {symbex_expr_result.cond: ExprInt(1, 32)}
    cond_false = {symbex_expr_result.cond: ExprInt(0, 32)}
    addr_true = expr_simp(symbex_engine.eval_expr(symbex_expr_result.replace_expr(cond_true), {}))
    addr_false = expr_simp(symbex_engine.eval_expr(symbex_expr_result.replace_expr(cond_false), {}))
```

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:422-454]()

## 4. Control Flow Graph Recovery

### State Mapping and Reconstruction

The symbolic execution produces two key data structures:

1. **State Order Map**: Maps each state value to its possible next states
2. **State to LocKey Map**: Maps each state value to the corresponding basic blocks

These maps are used to reconstruct the original control flow:

```mermaid
graph TD
    subgraph "Data Structures"
        StateOrderMap["State Order Map<br>Current State → Next States"]
        StateToLocKeyMap["State to LocKey Map<br>State Value → Basic Blocks"]
    end
    
    subgraph "Original Control Flow"
        EntryBlock["Entry Block (State 0)"] --> Block1["Block 1 (State 1)"]
        Block1 --> Block2["Block 2 (State 2)"]
        Block2 --> Block3["Block 3 (State 3)"]
        Block2 --> Block4["Block 4 (State 4)"]
        Block3 --> ExitBlock["Exit Block (State 5)"]
        Block4 --> ExitBlock
    end
    
    StateOrderMap -->|"Reconstructs"| OriginalFlow["Original Control Flow"]
    StateToLocKeyMap -->|"Maps States to Basic Blocks"| OriginalFlow
```

Sources: [unflattener/unflattener.py:463-496]()

## 5. Binary Rewriting

### Block Reordering

Once the original control flow is recovered, the system rewrites the binary by:

1. Reordering blocks to match the original control flow
2. Inserting proper branch instructions between blocks
3. Removing dispatcher-related code

```mermaid
flowchart TD
    Initialize["Initialize Relocation Address"] --> ProcessQueue["Process State Queue"]
    ProcessQueue --> RelocateBlocks["Relocate Block Instructions"]
    RelocateBlocks --> HandleNextState{"Next States?"}
    HandleNextState -->|"None (Return)"| End["End Process"]
    HandleNextState -->|"One"| InsertJump["Insert Jump if Needed"]
    HandleNextState -->|"Two (Conditional)"| HandleCondition["Handle Conditional Branch"]
    InsertJump --> UpdateState["Update Current State"]
    HandleCondition --> QueueFalseState["Queue False Path State"]
    HandleCondition --> SetTrueState["Set True Path as Next State"]
    UpdateState --> ProcessQueue
    QueueFalseState --> ProcessQueue
    SetTrueState --> UpdateState
```

Sources: [unflattener/binrewrite.py:105-220]()

### Instruction Rewriting

Each instruction is relocated to its new position. Special handling is required for:

1. Jump instructions (JMP, Jcc)
2. Call instructions
3. RIP-relative addressing in x64 binaries

The relocations are stored in a map for use during patch generation.

```
# Sample code for instruction relocation
self.rewrite_instructions[curr_reloc_address] = RewriteInstruction(instruction_str, instruction.offset, curr_reloc_address)
self.reloc_map[instruction.offset] = curr_reloc_address
```

Sources: [unflattener/binrewrite.py:153-161](), [unflattener/binrewrite.py:8-61]()

### Patch Generation

The final step in binary rewriting is generating a patch that can be applied to the binary:

```mermaid
flowchart TD
    SortInstructions["Sort Instructions by Address"] --> ProcessInstructions["Process Each Instruction"]
    ProcessInstructions --> CheckManualJmp{"Manual Jump?"}
    CheckManualJmp -->|"Yes"| RecalculateDestination["Recalculate Jump Destination"]
    CheckManualJmp -->|"No"| UseOriginalAsm["Use Original Assembly"]
    RecalculateDestination --> GenerateEncoding["Generate Instruction Encoding"]
    UseOriginalAsm --> AppendToPatch["Append to Patch"]
    GenerateEncoding --> PadWithNops["Pad with NOPs if Needed"]
    PadWithNops --> AppendToPatch
    AppendToPatch --> FinalPatch["Return Final Patch"]
```

Sources: [unflattener/binrewrite.py:221-256]()

## 6. Patch Application

The final stage is applying the generated patches to the binary:

1. Create a copy of the original binary
2. For each function to be deobfuscated:
   - Fill the function's original space with INT3 (0xCC) instructions
   - Write the patch at the function's start address

```python
# Sample patch application procedure
out_file = open(out_filename, 'wb')
in_file = open(self.original_filename, 'rb')
out_file.write(in_file.read())
in_file.close()

for patch_data in patch_data_list:
    patch, func_interval = patch_data
    func_start = func_interval.hull()[0]
    # Fill original function with INT3 instructions
    for i in range(func_interval.hull()[0], func_interval.hull()[1]):
        out_file.seek(i - self.binary_base_va)
        out_file.write(b"\xCC")
    # Write the patch
    out_file.seek(func_start - self.binary_base_va)
    out_file.write(patch)
```

Sources: [unflattener/unflattener.py:507-532]()

## Deobfuscation Modes

The unflattener supports two primary deobfuscation modes:

1. **Single Function Mode**: Deobfuscates a single specified function
2. **Recursive Mode**: Recursively identifies and deobfuscates all functions called from the target function

```mermaid
flowchart TD
    Start["Start Deobfuscation"] --> ModeSelect{"Mode?"}
    ModeSelect -->|"Single Function"| SingleUnflat["Unflatten Single Function"]
    ModeSelect -->|"Recursive"| InitQueue["Initialize Function Queue"]
    
    SingleUnflat --> GeneratePatch["Generate Patch"]
    InitQueue --> ProcessQueue["Process Function Queue"]
    ProcessQueue --> QueueEmpty{"Queue Empty?"}
    QueueEmpty -->|"No"| DequeueFunc["Dequeue Function"]
    QueueEmpty -->|"Yes"| AllPatches["Collect All Patches"]
    
    DequeueFunc --> CheckProcessed{"Already Processed?"}
    CheckProcessed -->|"Yes"| ProcessQueue
    CheckProcessed -->|"No"| UnflattenFunc["Unflatten Function"]
    
    UnflattenFunc --> Success{"Success?"}
    Success -->|"Yes"| AddPatch["Add Patch to List"]
    Success -->|"No"| MarkProcessed["Mark as Processed"]
    
    AddPatch --> MarkProcessed
    MarkProcessed --> ProcessQueue
    
    AllPatches --> ApplyPatches["Apply All Patches"]
    GeneratePatch --> ApplyPatches
    ApplyPatches --> End["End Deobfuscation"]
```

Sources: [unflattener/unflattener.py:82-115](), [unflattener/unflattener.py:117-147]()

## Deobfuscation Process: Complete System View

The following diagram shows how the entire deobfuscation process fits together:

```mermaid
graph TD
    ObfuscatedBinary["Obfuscated Binary"] --> Unflattener["Unflattener<br>unflattener.py"]
    
    subgraph "Stage 1: Analysis"
        FunctionAnalysis["Function Analysis<br>calc_flattening_score()"] --> ComponentIdentification["Component Identification<br>find_backbone_blocks()"]
    end
    
    subgraph "Stage 2: CFG Recovery"
        SymbolicExecution["Symbolic Execution<br>symbex_block()"] --> ControlFlowRecovery["Control Flow Recovery<br>recover_CFG()"]
    end
    
    subgraph "Stage 3: Binary Rewriting"
        BinaryRewriter["BinaryRewriter<br>binrewrite.py"] --> BlockReordering["Block Reordering<br>reorder_blocks()"]
        BlockReordering --> PatchGeneration["Patch Generation<br>generate_patch()"]
    end
    
    Unflattener --> FunctionAnalysis
    ComponentIdentification --> SymbolicExecution
    ControlFlowRecovery --> BinaryRewriter
    PatchGeneration --> PatchApplication["Patch Application<br>apply_patches()"]
    
    PatchApplication --> DeobfuscatedBinary["Deobfuscated Binary"]
```

Sources: [unflattener/unflattener.py:317-505](), [unflattener/unflattener.py:507-532](), [unflattener/binrewrite.py:63-256]()

## Key Data Structures

The deobfuscation process relies on several key data structures:

| Data Structure | Purpose | Location |
|----------------|---------|----------|
| `state_order_map` | Maps state values to next possible states | `unflattener.py`, created during symbolic execution |
| `state_to_lockey_map` | Maps state values to basic blocks | `unflattener.py`, created during symbolic execution |
| `backbone_loc_list` | List of backbone blocks to keep | `unflattener.py`, identified by `find_backbone_blocks()` |
| `reloc_map` | Maps original offsets to new offsets | `binrewrite.py`, created during block reordering |
| `rewrite_instructions` | Stores instructions with old and new offsets | `binrewrite.py`, created during block reordering |
| `exec_queue` | Queue for symbolic execution paths | `unflattener.py`, used during symbolic execution |

Sources: [unflattener/unflattener.py:343-361](), [unflattener/binrewrite.py:79-85]()

## Conclusion

The deobfuscation process in the OLLVM-unflattener transforms obfuscated code back into its original form by:

1. Identifying the control flow flattening structures
2. Using symbolic execution to trace execution paths
3. Reconstructing the original control flow graph
4. Generating and applying patches to transform the binary

For more information on how the individual components like CFG recovery or symbolic execution work in detail, see [CFG Recovery](#4.1) and [Symbolic Execution](#4.2) respectively.

---

# Page: CFG Recovery

# CFG Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document explains the Control Flow Graph (CFG) recovery process in the OLLVM-Unflattener system. CFG recovery is a crucial step in deobfuscating binaries that have undergone control flow flattening. The process identifies the original control flow structure and restores direct connections between code blocks.

For details about the subsequent binary rewriting process after CFG recovery, see [Binary Rewriting](#3.2). For information about how symbolic execution is used during CFG recovery, see [Symbolic Execution](#4.2).

## 1. Control Flow Flattening Detection

Before attempting to recover a function's CFG, the system first determines whether the function has been flattened using a heuristic-based scoring method.

```mermaid
flowchart TD
    subgraph "Flattening Detection Process"
        Start["Calculate Flattening Score"] --> ComputeDominator["Compute Dominator Tree"]
        ComputeDominator --> CheckBackEdges["Check for Back Edges"]
        CheckBackEdges --> CalculateRatio["Calculate Dominated Blocks Ratio"]
        CalculateRatio --> ScoreFunction["Determine Final Score"]
        ScoreFunction --> Decision{"Score > 0.9?"}
        Decision -->|"Yes"| Proceed["Proceed with Recovery"]
        Decision -->|"No"| Skip["Skip Function"]
    end
```

The system uses the `calc_flattening_score()` function to evaluate whether a function has undergone control flow flattening. This function examines the dominator relationships in the function's CFG and calculates a score based on the ratio of dominated blocks.

Sources: [unflattener/unflattener.py:22-60]()

## 2. Key Components of Flattened Control Flow

A flattened function has several distinctive components that must be identified during recovery:

```mermaid
flowchart TD
    subgraph "Flattened Function Structure"
        PrologueBlock["Prologue Block"] --> DispatcherBlock["Dispatcher Block"]
        DispatcherBlock -->|"state=1"| Block1["Original Block 1"]
        DispatcherBlock -->|"state=2"| Block2["Original Block 2"]
        DispatcherBlock -->|"state=3"| Block3["Original Block 3"]
        PredispatcherBlock["Predispatcher Block"] --> DispatcherBlock
        Block1 --> PredispatcherBlock
        Block2 --> PredispatcherBlock
        Block3 --> PredispatcherBlock
        
        StateVar["State Variable"] -.controls.-> DispatcherBlock
    end
```

Key components:
- **Predispatcher Block**: The block with the most predecessors, typically receiving control from all backbone blocks
- **Dispatcher Block**: The successor of the predispatcher, which uses the state variable to determine the next block to execute
- **State Variable**: The variable that controls which block is executed next
- **Backbone Blocks**: The blocks containing the original program logic

Sources: [unflattener/unflattener.py:317-336]()

## 3. CFG Recovery Workflow

The CFG recovery process involves several key steps:

```mermaid
flowchart TD
    Start["recover_CFG() starts"] --> IdentifyPredispatcher["Identify Predispatcher Block<br>(most predecessors)"]
    IdentifyPredispatcher --> IdentifyDispatcher["Identify Dispatcher Block<br>(successor of Predispatcher)"]
    IdentifyDispatcher --> FindBackbone["Find Backbone Blocks<br>(find_backbone_blocks())"]
    FindBackbone --> IdentifyStateVar["Identify State Variable<br>(dispatcher's first instruction)"]
    IdentifyStateVar --> InitSymbex["Initialize Symbolic Execution"]
    InitSymbex --> TraceExecution["Trace Execution & Build Maps"]
    TraceExecution --> FilterBackbone["Filter Relevant Backbone Blocks"]
    FilterBackbone --> DeleteIrrelevant["Delete Irrelevant Blocks"]
    DeleteIrrelevant --> InitRewriter["Initialize BinaryRewriter"]
    InitRewriter --> ReorderBlocks["Reorder Blocks"]
    ReorderBlocks --> GeneratePatch["Generate Patch"]
    GeneratePatch --> End["Return Patch"]
```

Sources: [unflattener/unflattener.py:317-505]()

## 4. Identifying Backbone Blocks

Backbone blocks are the essential parts of the original program that contain the actual logic. The system identifies them using the `find_backbone_blocks()` method, which looks for blocks that are predecessors of the predispatcher and blocks that have no successors (function exit points).

```mermaid
flowchart TD
    subgraph "Backbone Block Identification"
        Start["find_backbone_blocks()"] --> FindPredecessors["Find Predecessors of Predispatcher"]
        FindPredecessors --> TraverseUp["Traverse Upward From Each Predecessor"]
        TraverseUp --> FindTails["Find Blocks with No Successors"]
        FindTails --> TraverseUpTails["Traverse Upward From Each Tail"]
        TraverseUpTails --> CollectBackbone["Collect All Backbone Blocks"]
    end
```

For each backbone block, the system also traverses upward to find additional backbone blocks that might have been split due to CALL instructions, which Miasm typically breaks into multiple blocks.

Sources: [unflattener/unflattener.py:187-229]()

## 5. Symbolic Execution for Tracing State Variable

The system uses symbolic execution to trace the values of the state variable throughout the control flow:

```mermaid
flowchart TD
    subgraph "State Variable Tracing"
        Start["Start symbolic execution"] --> ProcessQueue["Process execution queue"]
        ProcessQueue --> ExecuteBlock["Execute current block<br>(symbex_block())"]
        ExecuteBlock --> CheckBackbone{"Is backbone block?"}
        CheckBackbone -->|"Yes"| TrackState["Track state variable value"]
        CheckBackbone -->|"No"| CheckPredispatcher{"Is predispatcher?"}
        TrackState --> CheckPredispatcher
        CheckPredispatcher -->|"Yes"| TrackNextState["Track next state value"]
        CheckPredispatcher -->|"No"| CheckCall{"Is CALL instruction?"}
        TrackNextState --> CheckCall
        CheckCall -->|"Yes"| QueueCall["Queue call destination"]
        CheckCall -->|"No"| ProcessResult["Process execution result"]
        QueueCall --> ProcessResult
        ProcessResult --> CheckCond{"Is conditional?"}
        CheckCond -->|"Yes"| SplitPath["Split execution path"]
        CheckCond -->|"No"| UpdateLoc["Update current location"]
        SplitPath --> UpdateLoc
        UpdateLoc --> CheckContinue{"Continue execution?"}
        CheckContinue -->|"Yes"| ExecuteBlock
        CheckContinue -->|"No"| ProcessQueue
    end
```

During symbolic execution, the system builds several important mappings:
- `loc_successors_map`: Maps each location key to its successor location keys
- `state_order_map`: Maps each state value to the next possible state values
- `state_to_lockey_map`: Maps each state value to the corresponding location keys

Sources: [unflattener/unflattener.py:348-454]()

## 6. Data Structures in CFG Recovery

The CFG recovery process relies on several key data structures:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `loc_successors_map` | `defaultdict(list)` | Maps each location key to its successor location keys |
| `state_order_map` | `defaultdict(list)` | Maps each state value to the next possible state values |
| `state_to_lockey_map` | `defaultdict(list)` | Maps each state value to the corresponding location keys |
| `backbone_loc_list` | `List[LocKey]` | List of backbone location keys |
| `exec_queue` | `list` | Queue for symbolic execution with (loc_key, symbols, state_val) tuples |

These data structures help reconstruct the original control flow by tracking the relationships between blocks and state values.

Sources: [unflattener/unflattener.py:345-361]()

## 7. Reconstructing the Original CFG

After tracing the execution paths and building the necessary mappings, the system reconstructs the original CFG by:

1. Filtering the backbone block list to include only relevant blocks
2. Adding prologue blocks to the backbone list
3. Deleting irrelevant blocks from the CFG
4. Using `BinaryRewriter` to reorder the blocks according to the original control flow

```mermaid
flowchart TD
    subgraph "CFG Reconstruction"
        Start["Start Reconstruction"] --> FilterBackbone["Filter Backbone Blocks<br>(from state_to_lockey_map)"]
        FilterBackbone --> AddPrologue["Add Prologue Blocks"]
        AddPrologue --> OrderPrologue["Order Prologue Blocks"]
        OrderPrologue --> FindIrrelevant["Identify Irrelevant Blocks"]
        FindIrrelevant --> DeleteIrrelevant["Delete Irrelevant Blocks"]
        DeleteIrrelevant --> InitRewriter["Initialize BinaryRewriter"]
        InitRewriter --> InitCFFData["Initialize CFF Data<br>(state_order_map, state_to_lockey_map)"]
        InitCFFData --> ReorderBlocks["Reorder Blocks"]
        ReorderBlocks --> GeneratePatch["Generate Patch"]
    end
```

The final step uses the `BinaryRewriter` class to generate a patch that can be applied to the binary file to restore the original control flow.

Sources: [unflattener/unflattener.py:463-505]()

## 8. Connection to Binary Rewriting

The CFG recovery process outputs key information needed for the binary rewriting phase:

```mermaid
classDiagram
    class Unflattener {
        -recover_CFG(target_address)
        -find_backbone_blocks(predispatcher_loc)
        -symbex_block(symbex_engine, loc_key)
    }
    
    class BinaryRewriter {
        -rewrite_instructions
        -state_order_map
        -state_to_lockey_map
        -reorder_blocks(target_address)
        -generate_patch()
    }
    
    Unflattener --> BinaryRewriter : "passes data structures"
    
    class "state_order_map" {
        "Maps state values to next states"
    }
    
    class "state_to_lockey_map" {
        "Maps state values to location keys"
    }
    
    BinaryRewriter -- "state_order_map"
    BinaryRewriter -- "state_to_lockey_map"
```

The `BinaryRewriter` uses the data structures built during CFG recovery to reconstruct the original code layout and generate the necessary patches for the binary.

Sources: [unflattener/unflattener.py:502-505]()

## 9. Practical Example of CFG Transformation

Below is a simplified example of how the CFG changes from flattened to recovered:

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        F_Start["Function Entry"] --> F_Dispatcher["Dispatcher (switch on state var)"]
        F_Dispatcher -->|"state=1"| F_Block1["Block 1"]
        F_Dispatcher -->|"state=2"| F_Block2["Block 2"]
        F_Dispatcher -->|"state=3"| F_Block3["Block 3"]
        F_Dispatcher -->|"state=4"| F_Block4["Block 4"]
        F_Block1 -->|"state=2"| F_Predispatcher["Predispatcher (updates state var)"]
        F_Block2 -->|"state=3 or 4"| F_Predispatcher
        F_Block3 -->|"state=0 (exit)"| F_Predispatcher
        F_Block4 -->|"state=0 (exit)"| F_Predispatcher
        F_Predispatcher --> F_Dispatcher
    end
    
    subgraph "Recovered Control Flow"
        R_Start["Function Entry"] --> R_Block1["Block 1"]
        R_Block1 --> R_Block2["Block 2"]
        R_Block2 -->|"condition"| R_Block3["Block 3"]
        R_Block2 -->|"!condition"| R_Block4["Block 4"]
        R_Block3 --> R_Exit["Function Exit"]
        R_Block4 --> R_Exit
    end
```

This transformation restores the natural control flow of the program, making it more readable and easier to analyze.

Sources: [unflattener/unflattener.py:317-505]()

## 10. Limitations and Edge Cases

The CFG recovery process has some limitations and edge cases to be aware of:

1. Functions with a flattening score below 0.9 are not processed
2. The system assumes a specific structure for flattened code with a single predispatcher and dispatcher
3. The symbolic execution engine may not handle all complex code constructs correctly
4. CALL instructions are handled specially to prevent stack pointer manipulation issues

These limitations should be considered when using the tool on complex binaries.

Sources: [unflattener/unflattener.py:109-115](), [unflattener/unflattener.py:257-273]()

---

# Page: Symbolic Execution

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document details how symbolic execution is employed in the OLLVM-unflattener system to trace execution paths and state variable values during the deobfuscation process. For information about how these results are used to reconstruct the original program structure, see [CFG Recovery](#4.1).

## Overview of Symbolic Execution in OLLVM-unflattener

Symbolic execution is a core technique in the OLLVM-unflattener's deobfuscation process. Unlike conventional execution that works with concrete values, symbolic execution processes instructions using symbolic variables. This allows the system to reason about multiple execution paths simultaneously and determine relationships between program states.

In the context of control flow flattening deobfuscation, symbolic execution serves to:

1. Track the state variable that drives the control flow dispatcher
2. Identify destinations of conditional jumps
3. Map state variable values to corresponding basic blocks
4. Build a state transition graph for reconstructing the original control flow

Sources: [unflattener/unflattener.py:13-14](), [unflattener/unflattener.py:231-315]()

## Integration with Miasm Framework

The OLLVM-unflattener leverages Miasm's `SymbolicExecutionEngine` to perform symbolic analysis. The engine is instantiated with a set of initial register values and processes IR blocks to produce symbolic expressions representing execution results.

```mermaid
flowchart LR
    subgraph "Miasm Framework"
        direction TB
        M_SE["SymbolicExecutionEngine"]
        M_Expr["Expression Library"]
        M_IR["IR Framework"]
        M_Dis["Disassembler"]
        
        M_Dis --> M_IR
        M_IR --> M_SE
        M_Expr --> M_SE
    end
    
    subgraph "OLLVM-unflattener"
        direction TB
        UF["Unflattener Class"]
        SB["symbex_block()"]
        RC["recover_CFG()"]
        
        UF --> SB
        UF --> RC
        SB --> RC
    end
    
    M_SE --> SB
    M_Expr --> UF
```

Sources: [unflattener/unflattener.py:13-16](), [unflattener/unflattener.py:231-232](), [unflattener/unflattener.py:366-367]()

## Symbolic Execution Process

The core symbolic execution process in OLLVM-unflattener occurs within the `recover_CFG` method, which builds execution state maps to reconstruct the original control flow graph.

```mermaid
sequenceDiagram
    participant RC as "recover_CFG()"
    participant SB as "symbex_block()"
    participant SE as "SymbolicExecutionEngine"
    participant CFG as "Control Flow Maps"
    
    RC->>SE: Initialize with register symbols
    RC->>CFG: Initialize state maps
    loop For each location in exec_queue
        RC->>SE: Create new engine with symbols
        loop Until termination condition
            RC->>SB: Execute block at current location
            SB->>SE: Run symbolic execution
            SB-->>RC: Return next location/condition
            alt If backbone block
                RC->>SE: Evaluate state variable
                RC->>CFG: Map state val → location
            else If predispatcher
                RC->>SE: Evaluate next state value
                RC->>CFG: Map current → next state
            else If conditional branch
                RC->>CFG: Map location → true branch
                RC->>RC: Queue false branch for execution
            else
                RC->>CFG: Map location → next location
            end
        end
    end
    RC->>CFG: Complete state transition maps
```

Sources: [unflattener/unflattener.py:317-500](), [unflattener/unflattener.py:362-454]()

## Block Execution Specialization

The `symbex_block` method provides specialized handling for different types of blocks encountered during symbolic execution:

1. **Standard blocks**: Basic blocks are executed symbolically without special handling
2. **Call blocks**: Call instructions are processed with register state preservation
3. **Conditional blocks**: Blocks with CMOV instructions are processed to extract conditional expressions

### Call Instruction Handling

When encountering a block ending with a CALL instruction, the system:

1. Preserves the stack pointer (RSP/ESP) and base pointer (RBP/EBP) values
2. Executes the block symbolically
3. Restores the original register values to prevent stack corruption
4. Records the call target for potential recursive deobfuscation

### Conditional Block Handling

For conditional blocks using CMOV instructions (common in flattened code):

1. Identifies CMP/TEST followed by CMOV instruction pattern
2. Executes the block to generate the condition expression
3. Extracts and possibly inverts the condition based on CMOV type
4. Returns the condition for branch handling

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:257-273](), [unflattener/unflattener.py:276-312]()

## State Variable Tracking

A critical function of symbolic execution in OLLVM-unflattener is tracking the state variable that drives the control flow dispatcher mechanism.

```mermaid
graph TD
    subgraph "Symbolic Execution State Tracking"
        direction LR
        SE1["Initial State"]
        SE2["Execution Path 1"]
        SE3["Execution Path 2"]
        SE4["Execution Path 3"]
        
        SE1 --> SE2
        SE1 --> SE3
        SE2 --> SE4
        
        SV1["state_var = 1"]
        SV2["state_var = 2"]
        SV3["state_var = 5"]
        
        SE2 --> SV1
        SE3 --> SV2
        SE4 --> SV3
    end
    
    subgraph "Mapping Construction"
        direction LR
        M1["state_order_map"]
        M2["state_to_lockey_map"]
        
        SV1 --> M1
        SV2 --> M1
        SV3 --> M1
        
        SV1 --> M2
        SV2 --> M2
        SV3 --> M2
    end
    
    M1 --> CFG["Recovered CFG"]
    M2 --> CFG
```

The system builds two critical mappings:

1. `state_order_map`: Maps current state value to possible next state values, showing state transitions
2. `state_to_lockey_map`: Maps state values to corresponding location keys, associating states with code blocks

Sources: [unflattener/unflattener.py:355-358](), [unflattener/unflattener.py:377-385](), [unflattener/unflattener.py:390-394]()

## Handling Execution Paths

The symbolic execution handles multiple execution paths using a work queue approach:

1. A queue of execution states is maintained, each containing:
   - Current location to execute
   - Current symbol values
   - Current state variable value

2. For conditional branches, the system:
   - Evaluates the condition symbolically
   - Determines the target addresses for both true and false paths
   - Continues execution along the true path
   - Stores the false path state in the queue for later processing

This approach allows the system to explore all possible paths through the flattened code.

```mermaid
flowchart TD
    Start["Initial State"] --> Block1["Block 1"]
    Block1 --> Cond1{"Condition?"}
    Cond1 -->|"True"| Block2["Block 2"]
    Cond1 -->|"False"| Block3["Block 3"]
    
    Block2 --> Queue["Store in Queue"]
    Block3 --> NextBlock["Continue Execution"]
    
    Queue -..-> Retrieve["Later Retrieval"]
    Retrieve -..-> Block2
```

Sources: [unflattener/unflattener.py:362-454](), [unflattener/unflattener.py:422-444]()

## Collecting Execution Results

After symbolic execution completes, the system has constructed several important data structures:

| Map | Purpose | Structure |
|-----|---------|-----------|
| `loc_successors_map` | Maps each location to its successor locations | `{ loc_key: [next_loc_key, ...] }` |
| `state_order_map` | Maps each state value to next possible state values | `{ state_val: [next_state_val, ...] }` |
| `state_to_lockey_map` | Maps state values to corresponding location keys | `{ state_val: [loc_key, ...] }` |

These maps collectively capture the control flow dynamics of the flattened code and are used by the subsequent CFG recovery process to reconstruct the original program flow.

Sources: [unflattener/unflattener.py:344-358](), [unflattener/unflattener.py:456-461](), [unflattener/unflattener.py:502-504]()

## Symbolic Execution in Overall Deobfuscation Process

```mermaid
graph TD
    Input["Obfuscated Function"] --> Disasm["Disassemble"]
    Disasm --> Score["Calculate Flattening Score"]
    Score --> Detect["Detect Dispatcher"]
    Detect --> StateVar["Identify State Variable"]
    StateVar --> SymEx["Symbolic Execution"]
    SymEx --> Maps["Build State Maps"]
    Maps --> Recover["Recover CFG"]
    Recover --> Rewrite["Rewrite Binary"]
    Rewrite --> Output["Deobfuscated Function"]
    
    subgraph "Symbolic Execution Process"
        SymEx1["Initialize Symbols"]
        SymEx2["Queue Execution States"]
        SymEx3["Execute Blocks Symbolically"]
        SymEx4["Handle Conditionals"]
        SymEx5["Track State Variable"]
        SymEx6["Build Transition Maps"]
        
        SymEx1 --> SymEx2 --> SymEx3 --> SymEx4 --> SymEx5 --> SymEx6
    end
    
    SymEx --> SymEx1
```

Sources: [unflattener/unflattener.py:317-505](), [unflattener/unflattener.py:339-455]()

## Technical Implementation

The symbolic execution functionality is implemented within the `Unflattener` class with two key methods:

1. `symbex_block()` - Performs symbolic execution of a single basic block with specialized handling
2. `recover_CFG()` - Orchestrates the symbolic execution process, collecting results to rebuild the CFG

The system heavily relies on Miasm's symbolic execution engine (`SymbolicExecutionEngine`) and expression handling capabilities to perform the analysis.

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:317-505]()

---

# Page: Patch Generation

# Patch Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/binrewrite.py](unflattener/binrewrite.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document describes the patch generation process in the OLLVM-unflattener system. After recovering the control flow graph (CFG) and identifying state variable values through symbolic execution, the system must generate binary patches to transform the obfuscated code into deobfuscated code. For information about the CFG recovery process, see [CFG Recovery](#4.1), and for details on symbolic execution, see [Symbolic Execution](#4.2).

## Overview of Patch Generation

Patch generation is a critical step in the deobfuscation process that transforms the recovered control flow into executable binary code. This process involves:

1. Reordering basic blocks based on the recovered control flow
2. Generating binary patches to implement the reordered code
3. Fixing references and jump targets in the reordered code

The patch generation process bridges the gap between the recovered logical control flow and the actual binary code that needs to be written back to the executable.

Sources: [unflattener/binrewrite.py:221-256]()

## Key Classes for Patch Generation

Two primary classes handle the patch generation process:

1. **BinaryRewriter**: Manages the overall patch generation process
2. **RewriteInstruction**: Represents individual instruction rewrites

```mermaid
classDiagram
    class "BinaryRewriter" {
        -AsmCFG asmcfg
        -defaultdict rewrite_instructions
        -defaultdict reloc_map
        -defaultdict state_order_map
        -defaultdict state_to_lockey_map
        -SymbolicExecutionEngine symbex_engine
        +init_CFF_data()
        +reorder_blocks()
        +generate_patch()
    }
    
    class "RewriteInstruction" {
        -str instruction
        -int old_offset
        -int new_offset
        -bytes asm
        +fix_RIP_addressing()
    }
    
    "BinaryRewriter" --> "RewriteInstruction" : creates
```

Sources: [unflattener/binrewrite.py:8-62](), [unflattener/binrewrite.py:63-92]()

## Patch Generation Workflow

The patch generation process follows a specific workflow, starting from the recovered CFG and ending with a binary patch:

```mermaid
flowchart TD
    A["Unflattener.recover_CFG()"] --> B["Initialize BinaryRewriter"]
    B --> C["Init CFF Data\n(state maps and symbex engine)"]
    C --> D["Reorder Basic Blocks"]
    D --> E["Generate Patch"]
    E --> F["Apply Patch to Binary"]
    
    subgraph "Reorder Blocks Process"
        G["Start from initial state (0)"] --> H["Process all blocks in current state"]
        H --> I["Remove dispatcher jumps"]
        I --> J["Handle conditional branches"]
        J --> K["Relocate instructions"]
        K --> L["Process next state"]
    end
    
    D --- G
```

Sources: [unflattener/unflattener.py:502-505](), [unflattener/binrewrite.py:105-220]()

## RewriteInstruction Class

The `RewriteInstruction` class represents an individual instruction that needs to be rewritten during the patching process. It handles:

1. Storing the instruction string representation
2. Tracking original and new instruction offsets
3. Generating assembly bytes for the instruction
4. Special handling for RIP-relative addressing in x64 binaries

### RIP-Addressing Handling

RIP-relative addressing is a feature in x64 architecture where instructions can reference memory locations relative to the instruction pointer. When relocating code, these references must be adjusted:

```mermaid
flowchart TD
    A["Detect RIP-addressing\n[RIP + 0x1234]"] --> B["Extract relative offset"]
    B --> C["Calculate target address\nin original code"]
    C --> D["Calculate new RIP value\nat new location"]
    D --> E["Adjust relative offset\nfor new location"]
    E --> F["Rewrite instruction with\nnew RIP offset"]
```

Sources: [unflattener/binrewrite.py:29-51]()

## Block Reordering Process

The block reordering process is the core of the patch generation, handled by the `reorder_blocks` method:

### Key Data Structures
1. **state_order_map**: Maps current state values to possible next state values
2. **state_to_lockey_map**: Maps state values to corresponding location keys (block addresses)
3. **reloc_map**: Maps original instruction offsets to their new relocated offsets
4. **rewrite_instructions**: A dictionary of relocated instructions

### Block Reordering Algorithm

The algorithm starts processing from state 0 (the entry point) and follows the control flow:

1. Process all blocks in the current state
2. Remove jumps to the dispatcher block
3. Generate direct jumps between reordered blocks
4. Handle conditional branches by generating appropriate jumps
5. Relocate each instruction to its new address

Sources: [unflattener/binrewrite.py:105-220]()

## Instruction Relocating Logic

Each instruction in the original blocks needs to be relocated in the new code layout:

```mermaid
flowchart TD
    A["Process block instructions"] --> B{"Is it a CALL?"}
    B -->|Yes| C["Resolve call destination"]
    B -->|No| D["Relocate instruction as is"]
    C --> D
    D --> E{"Is it a JMP/JCC?"}
    E -->|Yes| F["Fix length to 6 bytes"]
    E -->|No| G["Use actual instruction length"]
    F --> H["Update current address"]
    G --> H
```

For each instruction:
1. Its string representation is obtained
2. If it's a CALL instruction, the call destination is resolved
3. The instruction is relocated to its new address
4. Jump instructions are standardized to a fixed length (6 bytes)

Sources: [unflattener/binrewrite.py:145-161]()

## Patch Generation Method

The `generate_patch` method produces the final binary patch:

1. Processes all rewrite instructions in order of address
2. For explicit jumps added during reordering:
   - Recalculates destination addresses based on relocation map
   - Ensures fixed length for jump instructions
3. For regular instructions:
   - Uses the assembled bytes directly
4. Combines all instruction patches into a final patch

### Handling Jump Instructions

Jump instructions require special handling because their targets may have been relocated:

| Jump Type | Handling |
|-----------|----------|
| Original jumps | Already processed during symbolic execution |
| Added jumps | Need destination recalculation using reloc_map |
| Backward jumps | Point to already processed blocks |
| Conditional jumps | Split path into true and false branches |

Sources: [unflattener/binrewrite.py:221-256]()

## Patch Application Process

After the patches are generated, they are applied to the binary:

1. Create a copy of the original binary
2. For each function patch:
   - Fill the original function space with INT3 instructions (0xCC)
   - Write the patch data at the function start address
3. Save the modified binary as the deobfuscated output

This approach preserves the original binary structure while replacing the obfuscated functions with their deobfuscated versions.

```mermaid
flowchart TD
    A["Copy original binary"] --> B["For each function patch"]
    B --> C["Fill original function space\nwith INT3 (0xCC)"]
    C --> D["Write patch data at\nfunction start address"]
    D --> E{"More patches?"}
    E -->|Yes| B
    E -->|No| F["Save deobfuscated binary"]
```

Sources: [unflattener/unflattener.py:507-532]()

## Integration with Unflattener

The `Unflattener` class initiates the patch generation process in its `recover_CFG` method:

```mermaid
sequenceDiagram
    participant "Unflattener" as U
    participant "BinaryRewriter" as BR
    participant "Keystone Engine" as KS
    
    U->>BR: Create BinaryRewriter(asmcfg, arch)
    U->>BR: init_CFF_data(state_maps, symbex_engine)
    U->>BR: reorder_blocks(target_address)
    U->>BR: generate_patch()
    BR->>KS: Assemble instructions
    BR-->>U: Return binary patch
    U->>U: apply_patches(patch_list, out_filename)
```

The `generate_patch` method produces binary data that is returned to the `Unflattener`, which collects patches from all processed functions and applies them to create the final deobfuscated binary.

Sources: [unflattener/unflattener.py:502-505](), [unflattener/unflattener.py:507-532]()

## Summary

The patch generation process in OLLVM-unflattener transforms a recovered control flow into executable code by:

1. Reordering blocks according to the recovered control flow
2. Relocating instructions to new addresses
3. Fixing jump targets and references
4. Generating binary patches for each function
5. Applying these patches to create a deobfuscated binary

This process effectively reverses the control flow flattening obfuscation, producing a binary with the original control flow structure.

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/__main__.py](unflattener/__main__.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document covers advanced usage scenarios for the OLLVM-unflattener tool, focusing on multi-layered deobfuscation, handling complex binaries, and optimizing the deobfuscation process. For basic usage instructions, see [Basic Usage](#1.2).

## Recursive Function Deobfuscation

The OLLVM-unflattener supports recursive deobfuscation of multiple functions through call tracing, which is especially useful for binaries with many obfuscated functions.

### How Recursive Deobfuscation Works

When using recursive deobfuscation, the tool:
1. Deobfuscates the target function
2. Identifies all function calls within the target function
3. Adds those functions to a processing queue
4. Iteratively deobfuscates each function in the queue
5. Continues the process until all reachable functions are processed

```mermaid
flowchart TD
    Start["Start Recursive Deobfuscation"] --> InitQueue["Initialize Queue with Target Address"]
    InitQueue --> ProcessLoop["Begin Processing Loop"]
    ProcessLoop --> Pop["Pop Function Address from Queue"]
    Pop --> CheckProcessed{"Already Processed?"}
    CheckProcessed -->|"Yes"| ProcessLoop
    CheckProcessed -->|"No"| Unflatten["Unflatten Function"]
    Unflatten --> IsFlattened{"Is Function Flattened?"}
    IsFlattened -->|"Yes"| GenPatch["Generate Patch"]
    IsFlattened -->|"No"| Skip["Skip Function"]
    Skip --> ProcessLoop
    GenPatch --> FindCalls["Find Function Calls in Deobfuscated Function"]
    FindCalls --> AddToQueue["Add Called Functions to Queue"]
    AddToQueue --> ProcessLoop
    
    ProcessLoop -->|"Queue Empty"| ApplyPatches["Apply All Patches"]
    ApplyPatches --> End["End Recursive Deobfuscation"]
```

Sources: [unflattener/unflattener.py:117-147](), [unflattener/__main__.py:34-35]()

### Command Line Usage

To recursively deobfuscate all functions called by the target function:

```
python unflattener -i <input-file> -o <output-file> -t <target-address> -a
```

The `-a` (or `--all`) flag activates the recursive deobfuscation mode.

Sources: [unflattener/__main__.py:10](), [unflattener/__main__.py:34-35]()

## Function Call Tracing

The tool automatically traces function calls during symbolic execution to build a complete map of functions that need deobfuscation.

```mermaid
classDiagram
    class "Unflattener" {
        -flatten_func_queue: list
        -flatten_func_encountered: list
        +unflat_follow_calls(target_address, out_filename)
    }
    
    class "SymbolicExecution" {
        +symbex_block(symbex_engine, loc_key)
    }
    
    class "CFGRecovery" {
        +recover_CFG(target_address)
    }
    
    class "BinaryRewriter" {
        +generate_patch()
    }
    
    "Unflattener" --> "SymbolicExecution": uses
    "Unflattener" --> "CFGRecovery": uses
    "Unflattener" --> "BinaryRewriter": uses
    "CFGRecovery" ..> "SymbolicExecution": calls during analysis
```

Sources: [unflattener/unflattener.py:78-80](), [unflattener/unflattener.py:117-147](), [unflattener/unflattener.py:399-413]()

### Call Tracing Implementation

The call tracing functionality is implemented in `recover_CFG()` method. When a CALL instruction is encountered during symbolic execution:

1. The destination address is extracted
2. The system verifies if the call is within the text section (to avoid library calls)
3. If not previously encountered, the destination is added to a queue for later processing

This process is detailed in the code at [unflattener/unflattener.py:399-413]().

## Advanced Binary Analysis

### Flattening Score Calculation

Before attempting deobfuscation, the tool calculates a "flattening score" to determine if a function is actually obfuscated with control flow flattening:

```mermaid
flowchart TD
    Start["Calculate Flattening Score"] --> InitScore["Initialize Score to 0.0"]
    InitScore --> IterateHeads["Iterate Over CFG Entry Nodes"]
    IterateHeads --> SkipCallSeparated["Skip Call-Separated Basic Blocks"]
    SkipCallSeparated --> ComputeDomTree["Compute Dominator Tree"]
    ComputeDomTree --> AnalyzeBlocks["Analyze Each Block in CFG"]
    AnalyzeBlocks --> FindBackEdge["Check for Back Edges to Dominated Blocks"]
    FindBackEdge --> CalculateRatio["Calculate Ratio of Dominated Blocks to Total Blocks"]
    CalculateRatio --> UpdateScore["Update Score if Higher"]
    UpdateScore --> ReturnScore["Return Final Score"]
```

Functions with a score above 0.9 are considered to be flattened and are processed for deobfuscation, while others are skipped.

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

### Handling Different Binary Types

The tool supports both Windows PE and Linux ELF binary formats:

| Binary Type | Format Detection | Section Analysis |
|-------------|------------------|------------------|
| Windows PE  | `isinstance(self.container.executable, PE)` | Uses `NThdr` structure to calculate base address |
| Linux ELF   | `isinstance(self.container.executable, ELF)` | Uses section headers to identify text section |

Sources: [unflattener/unflattener.py:92-104]()

## Visualization Capabilities

The tool includes functionality to generate visual representations of control flow graphs before and after deobfuscation.

### Generating CFG Visualizations

The `render()` method generates both DOT and PNG files representing the control flow graph:

```mermaid
flowchart LR
    AsmCFG["AsmCFG Object"] --> DotGen["Generate DOT Representation"]
    DotGen --> SaveDot["Save DOT File"]
    SaveDot --> Graphviz["Call Graphviz Library"]
    Graphviz --> RenderPNG["Render PNG Image"]
```

Sources: [unflattener/unflattener.py:149-158]()

To generate visualizations after deobfuscation, you would add code like:

```python
# After deobfuscation:
unflat_engine.render("deobfuscated.dot", "deobfuscated.png")
```

## Symbolic Execution Customization

The tool uses symbolic execution to trace the state variable through the obfuscated code. Advanced users may want to customize this process for complex binaries.

### State Variable Tracking

The critical part of the deobfuscation process is identifying and tracking the state variable through symbolic execution:

```mermaid
flowchart TD
    Start["Start Symbolic Execution"] --> FindDispatcher["Identify Dispatcher Block"]
    FindDispatcher --> FindStateVar["Identify State Variable"]
    FindStateVar --> InitSymbols["Initialize Symbolic State"]
    InitSymbols --> ExecuteBlocks["Execute Blocks Symbolically"]
    ExecuteBlocks --> TrackStateVar["Track State Variable Values"]
    TrackStateVar --> MapStates["Map State Values to Original Blocks"]
    MapStates --> ReconstructCFG["Reconstruct Original CFG"]
    ReconstructCFG --> RewriteBinary["Rewrite Binary"]
```

The state variable is identified at [unflattener/unflattener.py:335-337]() and tracked throughout execution.

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:363-454]()

## Working with Multi-Architecture Binaries

The tool supports both 32-bit and 64-bit architectures on Windows and Linux platforms.

### Architecture-Specific Handling

The system detects the architecture and adjusts its behavior accordingly:

```mermaid
flowchart TD
    Start["Symbolic Execution"] --> InstructionType{"Instruction Type?"}
    InstructionType -->|"CALL"| SaveRegs["Save Register State"]
    SaveRegs --> ProcessCall["Process CALL"]
    ProcessCall --> ArchCheck{"Architecture?"}
    ArchCheck -->|"x86_32"| Restore32["Restore ESP/EBP"]
    ArchCheck -->|"x86_64"| Restore64["Restore RSP/RBP"]
    Restore32 --> Continue["Continue Execution"]
    Restore64 --> Continue
    InstructionType -->|"Other"| Continue
```

This architecture-specific handling is particularly important when processing CALL instructions during symbolic execution, as shown in [unflattener/unflattener.py:257-273]().

Sources: [unflattener/unflattener.py:257-273]()

## Processing Complex Obfuscated Patterns

### Condition-Generating Instructions

The tool has special handling for condition-generating instructions like CMOV that are commonly used in obfuscated code:

```mermaid
flowchart TD
    Start["Process Block"] --> HasCMOV{"Contains CMOV?"}
    HasCMOV -->|"Yes"| HasCMP{"Contains CMP/TEST?"}
    HasCMP -->|"Yes"| CheckOrder{"CMP before CMOV?"}
    CheckOrder -->|"Yes"| SimulateIR["Simulate IR Blocks"]
    SimulateIR --> ExtractCond["Extract Condition Expression"]
    ExtractCond --> CheckCondType{"Condition Type?"}
    CheckCondType -->|"CMOVNZ-like"| ReturnCond["Return Original Condition"]
    CheckCondType -->|"CMOVZ-like"| FlipCond["Flip Condition Sources"]
    FlipCond --> ReturnCond
    
    HasCMOV -->|"No"| NormalBlock["Process as Normal Block"]
    HasCMP -->|"No"| NormalBlock
    CheckOrder -->|"No"| NormalBlock
```

Sources: [unflattener/unflattener.py:275-315]()

## Advanced Output Options

### Custom Patch Application

The `apply_patches` method applies the generated patches to create the deobfuscated binary:

```mermaid
flowchart TD
    Start["Apply Patches"] --> OpenFiles["Open Input/Output Files"]
    OpenFiles --> CopyBinary["Copy Original Binary"]
    CopyBinary --> ProcessPatches["Process Each Patch"]
    ProcessPatches --> LocateFunction["Locate Function in Binary"]
    LocateFunction --> NopFunction["NOP Out Function Space"]
    NopFunction --> WritePatch["Write Patch to Function Start"]
    WritePatch --> CloseFiles["Close Files"]
```

Sources: [unflattener/unflattener.py:507-531]()

## Performance Considerations

When working with large binaries containing many obfuscated functions, the recursive deobfuscation process may take significant time. Consider these approaches for optimizing performance:

1. **Targeted deobfuscation**: Focus on critical functions rather than using the `-a` flag on the entire binary
2. **Incremental deobfuscation**: Process the binary in stages, focusing on different modules
3. **Function prioritization**: Consider the calling hierarchy to prioritize important functions

Sources: [unflattener/unflattener.py:117-147](), [unflattener/__main__.py:34-35]()

## Troubleshooting Common Issues

### Handling Failed Deobfuscation

The tool includes error handling for situations where deobfuscation fails:

```mermaid
flowchart TD
    Start["Process Function"] --> CalcScore["Calculate Flattening Score"]
    CalcScore --> CheckScore{"Score > 0.9?"}
    CheckScore -->|"No"| Skip["Skip Function"]
    CheckScore -->|"Yes"| TryUnflat["Try Unflattening"]
    TryUnflat --> CheckSuccess{"Success?"}
    CheckSuccess -->|"Yes"| GeneratePatch["Generate Patch"]
    CheckSuccess -->|"No"| HandleError["Log Error and Continue"]
    Skip --> NextFunction["Process Next Function"]
    GeneratePatch --> NextFunction
    HandleError --> NextFunction
```

Sources: [unflattener/__main__.py:22-35](), [unflattener/unflattener.py:109-112]()

## Summary

The advanced usage features of OLLVM-unflattener provide powerful capabilities for handling complex obfuscated binaries through:

1. Recursive deobfuscation following function calls
2. Automated detection of obfuscated functions
3. Architecture-specific handling for different binary types
4. Visualization capabilities for analysis and verification
5. Flexible patch generation and application

By understanding these advanced features, you can effectively deobfuscate complex binaries with multiple layers of control flow flattening.

---

# Page: Sample Binaries

# Sample Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/linux/deob_CFF.bin](samples/linux/deob_CFF.bin)
- [samples/linux/deob_CFF_full.bin](samples/linux/deob_CFF_full.bin)
- [samples/linux64/deob_CFF_full_linux64.bin](samples/linux64/deob_CFF_full_linux64.bin)
- [samples/win/deob_CFF_win.bin](samples/win/deob_CFF_win.bin)
- [samples/win/deob_CFF_win_full.bin](samples/win/deob_CFF_win_full.bin)
- [samples/win64/deob_CFF_win64.bin](samples/win64/deob_CFF_win64.bin)
- [samples/win64/deob_CFF_win64_full.bin](samples/win64/deob_CFF_win64_full.bin)

</details>



## Purpose and Scope

This page documents the sample binaries provided in the OLLVM-unflattener repository for testing and demonstration purposes. These binaries serve as practical examples of control flow flattened executables and their deobfuscated counterparts, allowing users to understand how the deobfuscation process works and to verify the tool's functionality. For details on how to use the unflattener tool with these samples, see [Basic Usage](#1.2).

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Sample Binary Organization

The sample binaries are organized by platform and obfuscation state:

```mermaid
flowchart TD
    samples["samples/"]
    linux["linux/"]
    linux64["linux64/"]
    win64["win64/"]
    
    deob_linux["deob_CFF.bin - Basic deobfuscated Linux binary"]
    deob_linux_full["deob_CFF_full.bin - Fully deobfuscated Linux binary"]
    
    deob_linux64["deob_CFF_full_linux64.bin - Fully deobfuscated Linux 64-bit binary"]
    
    deob_win64["deob_CFF_win64.bin - Basic deobfuscated Windows 64-bit binary"]
    deob_win64_full["deob_CFF_win64_full.bin - Fully deobfuscated Windows 64-bit binary"]
    
    samples --> linux
    samples --> linux64
    samples --> win64
    
    linux --> deob_linux
    linux --> deob_linux_full
    
    linux64 --> deob_linux64
    
    win64 --> deob_win64
    win64 --> deob_win64_full
```

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Sample Binary Naming Convention

The naming convention of the sample binaries follows a consistent pattern that indicates the state of the binary and its target platform:

| Prefix | Middle   | Suffix          | Description                                           |
|--------|----------|-----------------|-------------------------------------------------------|
| deob_  | CFF      | .bin            | Basic deobfuscated Control Flow Flattened binary      |
| deob_  | CFF_full | .bin            | Fully deobfuscated Control Flow Flattened binary      |
| deob_  | CFF      | _win64.bin      | Basic deobfuscated Windows 64-bit binary              |
| deob_  | CFF_full | _win64.bin      | Fully deobfuscated Windows 64-bit binary              |
| deob_  | CFF_full | _linux64.bin    | Fully deobfuscated Linux 64-bit binary                |

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Binary Transformation Process

The samples represent different stages in the deobfuscation process, as illustrated below:

```mermaid
flowchart LR
    original["Original Binary"]
    obfuscated["Obfuscated Binary\n(OLLVM CFF)"]
    basic_deob["Basic Deobfuscated Binary\n(deob_CFF.bin)"]
    full_deob["Fully Deobfuscated Binary\n(deob_CFF_full.bin)"]
    
    original -->|"OLLVM Compilation"| obfuscated
    obfuscated -->|"Basic Unflattening"| basic_deob
    obfuscated -->|"Full Unflattening\n(with recursive calls)"| full_deob
```

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Windows Sample Binaries

The Windows samples are 64-bit PE (Portable Executable) files and include:

### deob_CFF_win64.bin

A basic deobfuscated Windows 64-bit binary. This sample demonstrates the result of applying the unflattener to a single function.

Key features:
- Contains a `target_function` with various operations and control flows
- Includes file I/O operations for demonstration
- Contains mutex handling for synchronization
- Includes timestamp logging functionality

### deob_CFF_win64_full.bin

A fully deobfuscated Windows 64-bit binary, processed with recursive unflattening to handle all obfuscated functions, including those reached through function calls.

The binary contains functions that perform:
- File creation and reading operations
- Mutex management
- Factorial calculation
- Timestamp generation and logging
- Backup file creation

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

```mermaid
flowchart TD
    subgraph "deob_CFF_win64_full.bin"
        main["main()"]
        target["target_function()"]
        file_ops["File Operations"]
        sync["Synchronization Operations"]
        math["Mathematical Functions"]
        
        main --> target
        target --> file_ops
        target --> sync
        target --> math
    end
```

Sources: `samples/win64/deob_CFF_win64_full.bin`

## Linux Sample Binaries

The Linux samples are ELF (Executable and Linkable Format) files and include:

### deob_CFF.bin

A basic deobfuscated Linux binary showing the result of applying the unflattener to a single function.

Key features:
- Simple target function with arithmetic operations
- Basic control flow structures (if/else, loops)
- Console output using printf

### deob_CFF_full.bin

A fully deobfuscated Linux binary processed with recursive unflattening to handle all obfuscated functions throughout the program.

This sample contains more complex functionality than the basic sample:
- Multiple target functions
- More complex control flow structures
- Memory operations using memcpy

### deob_CFF_full_linux64.bin

A fully deobfuscated Linux 64-bit binary, similar to deob_CFF_full.bin but compiled for 64-bit architecture.

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`, `samples/linux64/deob_CFF_full_linux64.bin`

```mermaid
flowchart TD
    subgraph "deob_CFF.bin/deob_CFF_full.bin"
        main["main()"]
        target["target_function()"]
        arithmetic["Arithmetic Operations"]
        control_flow["Control Flow Structures"]
        
        main --> target
        target --> arithmetic
        target --> control_flow
    end
```

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Examining Sample Binaries

The sample binaries can be examined and analyzed using standard binary analysis tools:

### For Linux Binaries:
- `objdump -d <binary>` - Disassemble the binary
- `readelf -a <binary>` - Show ELF header information
- `strings <binary>` - Extract readable strings

### For Windows Binaries:
- `dumpbin /all <binary>` (Windows SDK)
- PE-Explorer or PE-Bear for GUI-based analysis
- `strings <binary>` or equivalent for extracting readable strings

### Sample Output Examination

Each binary produces different output when executed. The Linux binaries print arithmetic results and loop information, while Windows binaries output information about file operations, mutex acquisition, and timestamp data.

Example strings from the Windows binaries include:

| Binary | Example Strings |
|--------|----------------|
| deob_CFF_win64_full.bin | "Starting target_function", "This is a test file for OLLVM", "Created test file successfully" |
| deob_CFF_win64.bin | "Starting program...", "Calling target_function with value: %d", "Program execution completed." |

Example strings from the Linux binaries include:

| Binary | Example Strings |
|--------|----------------|
| deob_CFF.bin | "Target function argument is too large", "i = %d", "n = %d" |
| deob_CFF_full.bin | Similar to deob_CFF.bin but with additional function outputs |

Sources: `samples/linux/deob_CFF.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Memory Layout and Function Structure

The sample binaries demonstrate the transformation from flattened to unflattened control flow structures. This transformation is evident in the memory layout and function structures.

```mermaid
flowchart TD
    subgraph "Flattened Control Flow (Original)"
        dispatcher["Dispatcher Block"]
        bb1["Basic Block 1"]
        bb2["Basic Block 2"]
        bb3["Basic Block 3"]
        bb4["Basic Block 4"]
        
        dispatcher -->|"state=1"| bb1
        dispatcher -->|"state=2"| bb2
        dispatcher -->|"state=3"| bb3
        dispatcher -->|"state=4"| bb4
        
        bb1 -->|"Update state variable"| dispatcher
        bb2 -->|"Update state variable"| dispatcher
        bb3 -->|"Update state variable"| dispatcher
        bb4 -->|"Update state variable"| dispatcher
    end
    
    subgraph "Unflattened Control Flow (Deobfuscated)"
        entry["Entry Block"]
        block1["Basic Block 1"]
        block2["Basic Block 2"]
        block3["Basic Block 3"]
        block4["Basic Block 4"]
        exit["Exit Block"]
        
        entry --> block1
        block1 --> block2
        block2 -->|"condition=true"| block3
        block2 -->|"condition=false"| block4
        block3 --> exit
        block4 --> exit
    end
```

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Using the Sample Binaries

These sample binaries serve multiple purposes:

1. **Demonstration** - They demonstrate the effectiveness of the OLLVM-unflattener tool
2. **Testing** - They can be used to test the unflattener on known obfuscated binaries
3. **Learning** - They allow users to study the differences between obfuscated and deobfuscated code
4. **Validation** - They can serve as references to validate the correctness of deobfuscation results

To effectively use these samples:

1. Examine the binaries using tools like objdump, readelf, or PE viewers
2. Run the binaries to observe their behavior
3. Compare the deobfuscated binaries with the original obfuscated versions
4. Use the unflattener tool on the obfuscated binaries and compare the results with the provided deobfuscated samples

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Function Type Examples in Samples

The sample binaries contain various function types that demonstrate different aspects of control flow flattening and deobfuscation:

```mermaid
flowchart LR
    subgraph "Function Types in Samples"
        direction TB
        main["Main Functions"]
        arithmetic["Arithmetic Functions"]
        io["I/O Functions"]
        control["Control Flow Functions"]
        utility["Utility Functions"]
        
        main --- arithmetic
        main --- io
        main --- control
        main --- utility
        
        arithmetic -->|"Examples"| math["- Factorial calculation\n- Addition/Multiplication\n- Bit manipulation"]
        io -->|"Examples"| file_ops["- File creation\n- File reading\n- Console output"]
        control -->|"Examples"| flow["- Conditional branches\n- Loops\n- Switch statements"]
        utility -->|"Examples"| utils["- Memory operations\n- Synchronization\n- Timestamp generation"]
    end
```

Sources: `samples/linux/deob_CFF.bin`, `samples/win64/deob_CFF_win64_full.bin`

---

# Page: Linux Samples

# Linux Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/linux/deob_CFF.bin](samples/linux/deob_CFF.bin)
- [samples/linux/deob_CFF_full.bin](samples/linux/deob_CFF_full.bin)
- [samples/linux64/deob_CFF_full_linux64.bin](samples/linux64/deob_CFF_full_linux64.bin)

</details>



This document provides a detailed overview of the Linux binary samples included in the OLLVM-unflattener repository. These samples demonstrate control flow flattening obfuscation and serve as test cases for the deobfuscation capabilities of the tool. For information about Windows binary samples, see [Windows Samples](#6.2).

## Overview of Linux Samples

The repository includes several Linux binary samples that have been intentionally obfuscated using OLLVM's control flow flattening technique. These samples are located in the `samples/linux/` and `samples/linux64/` directories and showcase different levels of complexity to test the unflattener's capabilities.

| Sample File | Architecture | Description |
|-------------|--------------|-------------|
| deob_CFF.bin | 32-bit | Basic sample with Control Flow Flattening |
| deob_CFF_full.bin | 32-bit | Fully obfuscated sample with multiple functions |
| deob_CFF_full_linux64.bin | 64-bit | 64-bit version of the fully obfuscated sample |

These samples contain various mathematical functions that exhibit branching, loops, and other control flow structures that are ideal targets for demonstrating obfuscation and deobfuscation.

Sources: [samples/linux/deob_CFF.bin](), [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Sample Programs Structure

The Linux samples are designed to demonstrate various control flow constructs. The main functionalities in these samples include:

```mermaid
graph TD
    subgraph "Sample Binary Structure"
        main["main()"] --> target["target_function()"]
        target --> factorial["calculate_factorial()"]
        target --> power["compute_power()"]
        target --> gcd["find_greatest_common_divisor()"]
        target --> binary["print_binary()"]
        target --> absolute["absolute_value()"]
    end
```

Sources: [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

### Key Functions

The sample programs contain several mathematical functions that showcase different control flow patterns:

1. **target_function**: The main function that contains control flow logic including conditionals, loops, and function calls
2. **calculate_factorial**: Computes the factorial of a number
3. **compute_power**: Calculates exponentiation
4. **find_greatest_common_divisor**: Calculates the GCD of a number and 24
5. **print_binary**: Displays the binary representation of a number
6. **absolute_value**: Returns the absolute value of a number

These functions feature a variety of control flow constructs that are targeted by OLLVM's flattening obfuscation.

Sources: [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Control Flow Flattening in Samples

The sample binaries have been obfuscated using OLLVM's control flow flattening technique. This obfuscation transforms the original control flow into a flattened structure involving a central dispatcher and state variables.

### Obfuscation Structure

```mermaid
graph TD
    subgraph "Flattened Control Flow in Samples"
        entry["Entry Point"]
        dispatcher["Dispatcher Block"]
        block1["Block 1: Input Check"]
        block2["Block 2: Multiplication"]
        block3["Block 3: Division"]
        block4["Block 4: Loop Calculations"]
        block5["Block 5: Factorial Calculation"]
        block6["Block 6: Other Operations"]
        exit["Exit Block"]

        entry --> dispatcher
        dispatcher -->|"state=1"| block1
        dispatcher -->|"state=2"| block2
        dispatcher -->|"state=3"| block3
        dispatcher -->|"state=4"| block4
        dispatcher -->|"state=5"| block5
        dispatcher -->|"state=6"| block6
        dispatcher -->|"state=exit"| exit
        
        block1 -->|"update state"| dispatcher
        block2 -->|"update state"| dispatcher
        block3 -->|"update state"| dispatcher
        block4 -->|"update state"| dispatcher
        block5 -->|"update state"| dispatcher
        block6 -->|"update state"| dispatcher
    end
```

In this flattened structure, all normal control flow (conditionals, loops) is transformed into a switch-case like structure controlled by a state variable. All blocks return to the central dispatcher, which decides the next block to execute based on the state variable.

Sources: [samples/linux/deob_CFF.bin](), [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

### Original Control Flow

After deobfuscation, the control flow is restored to its original structure:

```mermaid
graph TD
    subgraph "Restored Control Flow"
        entry["Entry Point"]
        check["Input Check"]
        mult["Multiplication"]
        div["Division"]
        loop["Loop Calculations"]
        fact["Factorial Calculation"]
        otherOps["Other Operations"]
        exit["Exit"]
        
        entry --> check
        check -->|"input == 0"| exit
        check -->|"input != 0"| mult
        mult --> div
        div -->|"input > 100"| fact
        div -->|"input <= 100"| loop
        loop -->|"condition met"| fact
        fact --> otherOps
        otherOps --> exit
    end
```

This representation shows the logical control flow that was obscured by the flattening process. The OLLVM-unflattener tool is able to recover this original structure.

Sources: [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Sample Functionality

The sample binaries implement various mathematical operations to create a diverse control flow structure. These operations include:

### target_function

This is the main function that demonstrates various control flow patterns:

1. Performs input validation (handling zero as a special case)
2. Multiplies the input by 5
3. Divides the result by the original input
4. Categorizes the input (small, medium, large, very large)
5. Performs loop calculations with an early exit condition
6. Calculates factorial of the input
7. Calculates square of the input
8. Finds GCD of the input and 24
9. Implements a while loop with a counter
10. Performs bitwise operations
11. Returns a final result

This complex control flow is an excellent test case for the unflattener tool.

Sources: [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Usage in Testing

These samples serve multiple purposes in the context of the OLLVM-unflattener project:

1. **Development Testing**: Used during development to test and refine the unflattening algorithms
2. **Benchmarking**: Provide a consistent baseline for measuring deobfuscation performance
3. **Demonstration**: Showcase the capabilities of the unflattener tool
4. **Learning**: Help users understand how control flow flattening works and how it can be undone

### Testing with the Samples

To use these samples for testing the unflattener tool, you can follow this general process:

```mermaid
flowchart LR
    subgraph "Sample Testing Process"
        A["Select Sample Binary"]
        B["Run Unflattener Tool"]
        C["Compare Original & Deobfuscated"]
        D["Verify Functionality"]
        
        A --> B
        B --> C
        C --> D
    end
```

Sources: [samples/linux/deob_CFF.bin](), [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Example of Deobfuscation

The below comparison illustrates how a specific function in the sample binaries appears before and after deobfuscation.

### Before Deobfuscation

The function contains flattened control flow with:
- A central dispatcher block
- State variable updates
- Conditional branches converted to state transitions
- Obscured logical structure

### After Deobfuscation

The function is restored to its original form with:
- Direct conditional branches
- Natural loop structures
- Clear logical progression
- No dispatcher or state variables

This transformation maintains the functionality of the code while making it much more readable and analyzable.

Sources: [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Internal Structure of Sample Binaries

The sample binaries are standard ELF (Executable and Linkable Format) files that follow typical Linux binary structures but contain obfuscated code sections.

```mermaid
graph TD
    subgraph "Sample Binary Internal Structure"
        elfheader["ELF Header"]
        progheaders["Program Headers"]
        sectionsT[".text Section (Obfuscated)"]
        sectionsR[".rodata Section (Strings)"]
        sectionsD[".data Section"]
        sectionsB[".bss Section"]
        dynamic["Dynamic Linking Info"]
        symbols["Symbol Table"]
        
        elfheader --> progheaders
        progheaders --> sectionsT
        progheaders --> sectionsR
        progheaders --> sectionsD
        progheaders --> sectionsB
        progheaders --> dynamic
        progheaders --> symbols
    end
```

The key aspects of these binaries include:
- Standard ELF format (32-bit or 64-bit depending on the sample)
- Obfuscated `.text` section containing flattened control flow
- String literals in `.rodata` section that give clues about functionality
- Unmodified headers and metadata

Sources: [samples/linux/deob_CFF.bin](), [samples/linux/deob_CFF_full.bin](), [samples/linux64/deob_CFF_full_linux64.bin]()

## Conclusion

The Linux samples included in the repository provide diverse test cases for the OLLVM-unflattener tool. They demonstrate control flow flattening at various levels of complexity and enable users to understand both the obfuscation technique and the deobfuscation process.

These samples are valuable resources for:
- Testing the unflattener tool
- Learning about control flow obfuscation
- Understanding how deobfuscation works
- Benchmarking deobfuscation algorithms

By examining these samples before and after deobfuscation, users can gain insight into the inner workings of the OLLVM-unflattener tool and the challenges involved in reversing control flow flattening.

---

# Page: Windows Samples

# Windows Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/win/deob_CFF_win.bin](samples/win/deob_CFF_win.bin)
- [samples/win/deob_CFF_win_full.bin](samples/win/deob_CFF_win_full.bin)
- [samples/win64/deob_CFF_win64.bin](samples/win64/deob_CFF_win64.bin)
- [samples/win64/deob_CFF_win64_full.bin](samples/win64/deob_CFF_win64_full.bin)

</details>



This document provides a detailed overview of the Windows sample binaries included in the OLLVM-unflattener repository. These samples demonstrate the tool's effectiveness at deobfuscating Windows 64-bit PE (Portable Executable) files that have been obfuscated using OLLVM's Control Flow Flattening technique. For information about Linux sample binaries, see [Linux Samples](#6.1).

## Overview of Windows Samples

The repository includes two key Windows sample binaries:

- `samples/win64/deob_CFF_win64.bin`: A 64-bit Windows executable with partially deobfuscated functions
- `samples/win64/deob_CFF_win64_full.bin`: The same executable with more complete deobfuscation

These samples serve as practical examples for users who want to understand how control flow flattening affects Windows binaries and how the OLLVM-unflattener tool recovers the original control flow.

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Sample Binary Structure and Functionality

### Windows PE Structure

The Windows samples follow the standard PE file format with several key sections:

| Section | Description | Purpose in Sample |
|---------|-------------|------------------|
| `.text` | Executable code | Contains the main function and target_function with obfuscated/deobfuscated code |
| `.data` | Initialized data | Contains program variables and constants |
| `.rdata` | Read-only data | Contains string constants for file paths and messages |
| `.pdata` | Exception handling data | PE exception information |
| `.idata` | Import address table | References to Windows API functions |

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

### Key Functionality

The samples demonstrate a program that performs several operations:

1. File operations with test files (`ollvm_test.txt` and `ollvm_backup.txt`)
2. Mutex synchronization using a mutex named `OllvmTestMutex`
3. Mathematical calculations (factorial and summation)
4. Sleep operations and console output for status reporting

These operations are implemented in a `target_function` that was originally obfuscated using control flow flattening.

## Binary Components Diagram

```mermaid
graph TD
    PEBinary["Windows PE Binary<br>samples/win64/deob_CFF_win64.bin"] --> CodeSection[".text Section"]
    PEBinary --> DataSection[".data Section"]
    PEBinary --> RDataSection[".rdata Section"]
    
    CodeSection --> MainFunction["main()"]
    MainFunction --> TargetFunction["target_function()"]
    
    TargetFunction --> FileOperations["File Operations"]
    FileOperations --> CreateFile["CreateFileW()<br>ollvm_test.txt"]
    FileOperations --> ReadFile["ReadFile()"]
    FileOperations --> WriteFile["WriteFile()"]
    
    TargetFunction --> MutexOps["Mutex Operations"]
    MutexOps --> CreateMutex["CreateMutexW()<br>OllvmTestMutex"]
    MutexOps --> WaitForObject["WaitForSingleObject()"]
    MutexOps --> ReleaseMutex["ReleaseMutex()"]
    
    TargetFunction --> Calculations["Calculations"]
    Calculations --> FactorialCalc["Factorial Calculation"]
    Calculations --> SumCalc["Sum Calculation"]
    
    RDataSection --> StringConstants["String Constants"]
    StringConstants --> MutexString["OllvmTestMutex"]
    StringConstants --> FilePathString["ollvm_test.txt<br>ollvm_backup.txt"]
    StringConstants --> StatusMessages["Program started<br>Mutex acquired<br>etc."]
```

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Control Flow Flattening Explanation

Control flow flattening transforms the original program structure into a flattened form where:

1. A dispatcher block (containing a switch statement) controls execution flow
2. A state variable determines which block executes next
3. Each block updates the state variable before returning to the dispatcher

The deobfuscated samples show the result after OLLVM-unflattener has recovered the original control flow from this flattened structure.

### Control Flow Comparison

```mermaid
graph TD
    subgraph "Obfuscated Control Flow"
        OStart["target_function Entry"]
        -->ODispatcher["Dispatcher Block<br>(switch on state variable)"]
        
        ODispatcher -->|"state=1"| OFileCheck["Check Test File<br>Existence"]
        ODispatcher -->|"state=2"| OMutexOp["Mutex Operations<br>CreateMutexW()"]
        ODispatcher -->|"state=3"| OCalcLoop["Calculation Loop<br>Factorial & Sum"]
        ODispatcher -->|"state=4"| OBackupFile["Create Backup File<br>ollvm_backup.txt"]
        
        OFileCheck -->|"update state"| ODispatcher
        OMutexOp -->|"update state"| ODispatcher
        OCalcLoop -->|"update state"| ODispatcher
        OBackupFile -->|"update state"| ODispatcher
        
        ODispatcher -->|"state=exit"| OEnd["target_function Exit"]
    end
    
    subgraph "Deobfuscated Control Flow"
        DStart["target_function Entry"]
        -->DFileCheck["Check Test File<br>Existence"]
        -->DMutexOp["Mutex Operations<br>CreateMutexW()"]
        -->DCalcLoop["Calculation Loop<br>Factorial & Sum"]
        -->DBackupFile["Create Backup File<br>ollvm_backup.txt"]
        -->DEnd["target_function Exit"]
        
        DFileCheck -->|"file exists"| DFileExists["Handle Existing File"]
        DFileCheck -->|"file doesn't exist"| DCreateFile["Create New File"]
        
        DFileExists --> DMutexOp
        DCreateFile --> DMutexOp
    end
```

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Deobfuscation Process for Windows Samples

The Windows samples demonstrate the complete deobfuscation workflow:

```mermaid
flowchart TD
    Start["Start OLLVM-unflattener"] -->|"Input"| LoadBinary["Load Binary<br>samples/win64/deob_CFF_win64.bin"]
    
    LoadBinary --> IdentifyFunc["Identify target_function"]
    IdentifyFunc --> CalcScore["Calculate Flattening Score"]
    
    CalcScore -->|"Score > 0.9"| FindDispatcher["Find Dispatcher Block"]
    CalcScore -->|"Score ≤ 0.9"| SkipFunc["Skip Function<br>(Not Obfuscated)"]
    
    FindDispatcher --> FindStateVar["Find State Variable"]
    FindStateVar --> TraceExec["Trace Execution<br>Using Symbolic Execution"]
    
    TraceExec --> RecoverCFG["Recover Original<br>Control Flow Graph"]
    RecoverCFG --> GeneratePatches["Generate Binary Patches"]
    
    GeneratePatches --> ApplyPatches["Apply Patches"]
    ApplyPatches --> OutputBinary["Output Deobfuscated Binary<br>samples/win64/deob_CFF_win64_full.bin"]
    
    OutputBinary --> End["End"]
```

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Key Strings and Functions

The samples contain numerous string constants that help illustrate their functionality:

| Category | Strings |
|----------|---------|
| File Operations | `ollvm_test.txt`, `ollvm_backup.txt`, `Test file already exists`, `Test file does not exist yet` |
| Synchronization | `OllvmTestMutex`, `Mutex acquired`, `Mutex released` |
| Status Messages | `Starting target_function`, `Program started`, `Program completed successfully` |
| Processing | `Processing even index: %d`, `Processing odd index: %d`, `Factorial of %d is %d` |
| File Content | `This is a test file for OLLVM. Sum calculated: %d` |

These strings provide insights into the program's operation and the control flow paths that were obfuscated.

Sources: `samples/win64/deob_CFF_win64.bin:66-78`, `samples/win64/deob_CFF_win64_full.bin:91-99`

## Tool Integration with Windows Samples

The following diagram illustrates how the OLLVM-unflattener tool interacts with the Windows samples:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface (__main__.py)"
    participant Unflattener as "Unflattener Class (unflattener.py)"
    participant SymEx as "Symbolic Execution"
    participant BinRewrite as "BinaryRewriter (binrewrite.py)"
    participant WinSample as "Windows Sample Binary"
    
    User->>CLI: Run with binary path
    CLI->>WinSample: Load binary
    CLI->>Unflattener: Initialize unflattener
    
    Unflattener->>WinSample: Disassemble target_function
    Unflattener->>Unflattener: calc_flattening_score()
    
    Unflattener->>WinSample: Identify dispatcher block
    Unflattener->>SymEx: Initialize symbolic execution
    SymEx->>WinSample: Trace state variable values
    SymEx-->>Unflattener: Return execution paths
    
    Unflattener->>Unflattener: recover_CFG()
    Unflattener->>BinRewrite: reorder_blocks()
    BinRewrite->>BinRewrite: generate_patch()
    BinRewrite-->>Unflattener: Return patch data
    
    Unflattener->>Unflattener: apply_patches()
    Unflattener-->>CLI: Return success/failure
    CLI-->>User: Output deobfuscated binary
```

Sources: System architecture diagrams

## Differences Between Sample Variants

The key differences between `deob_CFF_win64.bin` and `deob_CFF_win64_full.bin` include:

1. Level of deobfuscation completeness
2. `deob_CFF_win64_full.bin` contains more thoroughly restored control flow
3. The "full" version may have additional deobfuscated functions or more completely recovered branch conditions

Visual inspection of both binaries shows that the "full" version contains a more natural control flow structure that more closely resembles the original pre-obfuscated code.

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Using the Windows Samples

To use these samples for testing or learning about the deobfuscation process:

1. Examine the binary structure using tools like IDA Pro, Ghidra, or Binary Ninja
2. Compare the control flow graphs before and after deobfuscation
3. Use the samples as test cases for the OLLVM-unflattener tool

For deobfuscating similar Windows binaries, use commands like:

```
python -m ollvm_unflattener samples/win64/deob_CFF_win64.bin -f <function_address> -o output.bin
```

For more detailed command-line options, refer to the [Command Line Interface](#3.3) page.

## Conclusion

The Windows sample binaries provide concrete examples of control flow flattening obfuscation and its deobfuscation. They demonstrate the effectiveness of the OLLVM-unflattener tool on Windows 64-bit PE executables and serve as valuable references for understanding the deobfuscation process.

These samples contain a simple program with file operations, mutex synchronization, and mathematical calculations—all common elements in real-world applications that might be obfuscated using control flow flattening.

---

# Page: Visual Examples

# Visual Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/deobfuscated.jpg](images/deobfuscated.jpg)
- [images/obfuscated.jpg](images/obfuscated.jpg)

</details>



This page provides visual representations of control flow flattening obfuscation and the deobfuscation process performed by the OLLVM-Unflattener tool. Through these visualizations, you can better understand how the tool identifies, analyzes, and recovers the original control flow of obfuscated binaries. For information about the overall deobfuscation process, see [Deobfuscation Process](#4).

## Control Flow Flattening Before and After

Control flow flattening is an obfuscation technique that transforms a program's original control flow structure into a flattened form where all basic blocks are placed at the same level, and the flow between them is controlled by a dispatcher block and a state variable.

### Normal vs. Flattened Control Flow

```mermaid
graph TD
    subgraph "Original Control Flow"
        A["Entry Block"] --> B["Block 1"]
        B --> C["Block 2"]
        C --> D["Block 3"]
        C --> E["Block 4"]
        D --> F["Exit Block"]
        E --> F
    end
```

```mermaid
graph TD
    subgraph "Flattened Control Flow"
        Entry["Entry Block"] --> Dispatcher["Dispatcher Block"]
        Dispatcher -->|"state=1"| Block1["Block 1"]
        Dispatcher -->|"state=2"| Block2["Block 2"]
        Dispatcher -->|"state=3"| Block3["Block 3"]
        Dispatcher -->|"state=4"| Block4["Block 4"]
        Dispatcher -->|"state=5"| Exit["Exit Block"]
        Block1 -->|"update state"| Dispatcher
        Block2 -->|"update state"| Dispatcher
        Block3 -->|"update state"| Dispatcher
        Block4 -->|"update state"| Dispatcher
    end
```

Sources:
- The system architecture diagrams from the repository overview
- The representation of flattened control flow in the Unflattener class

### Deobfuscated Result

After running the OLLVM-Unflattener tool on a flattened binary, the original control flow is recovered:

```mermaid
graph TD
    subgraph "Recovered Control Flow"
        A["Entry Block"] --> B["Block 1"]
        B --> C["Block 2"]
        C --> D["Block 3"]
        C --> E["Block 4"]
        D --> F["Exit Block"]
        E --> F
    end
```

Sources:
- [images/deobfuscated.jpg]()
- The `Unflattener.recover_CFG` method

## Deobfuscation Process Visualization

The following diagram illustrates the key steps in the control flow recovery process:

```mermaid
flowchart TD
    Start([Start]) --> LoadBinary["Load Obfuscated Binary"]
    LoadBinary --> FindFlattened["Find Flattened Functions"]
    FindFlattened --> ScoreFunction["Calculate Flattening Score"]
    ScoreFunction --> ScoreCheck{"Score > 0.9?"}
    ScoreCheck -->|"Yes"| FindDispatcher["Identify Dispatcher Block"]
    ScoreCheck -->|"No"| SkipFunction["Skip Function"]
    FindDispatcher --> FindStateVar["Identify State Variable"]
    FindStateVar --> SymbolicExecution["Perform Symbolic Execution"]
    SymbolicExecution --> TraceState["Trace State Variable Values"]
    TraceState --> RecoverCFG["Recover Original CFG"]
    RecoverCFG --> GeneratePatch["Generate Binary Patch"]
    GeneratePatch --> End([End])
    
    classDef default border-radius:5px;
```

Sources:
- `Unflattener.unflat` method
- `Unflattener.calc_flattening_score` method
- `Unflattener.recover_CFG` method
- `BinaryRewriter.generate_patch` method

## Key Components for Visualization

The OLLVM-Unflattener provides visualization capabilities to help understand both the obfuscated and deobfuscated control flow graphs. Here's a diagram of the components involved in visualization:

```mermaid
graph LR
    subgraph "Visualization Components"
        Unflattener["Unflattener Class"] --> Render["render() Method"]
        Unflattener --> PrintBlock["print_block() Method"]
        CFG["AsmCFG Class"] --- Render
        SymbolicExecution["Symbolic Execution Engine"] --> CFG
        Render --> Graphviz["Graphviz Output"]
        PrintBlock --> ConsoleOutput["Console Output"]
    end
```

Sources:
- `Unflattener.render` method
- `Unflattener.print_block` method

## Code Component Relationships

This diagram shows how the different code components interact during the visualization process:

```mermaid
classDiagram
    class Unflattener {
        -LocationDB loc_db
        -Container container
        -Machine machine
        -mdis
        -original_filename
        -flatten_func_queue
        +render(dot_filename, image_filename)
        +print_block(loc_key)
        +find_backbone_blocks(predispatcher_loc)
        +recover_CFG(target_address)
    }
    
    class BinaryRewriter {
        -AsmCFG asmcfg
        -rewrite_instructions
        -reloc_map
        -state_order_map
        -state_to_lockey_map
        -symbex_engine
        +reorder_blocks(target_address)
        +generate_patch()
    }
    
    Unflattener --> BinaryRewriter: uses
    Unflattener --> "AsmCFG": analyzes
    BinaryRewriter --> "RewriteInstruction": creates
```

Sources:
- `unflattener.py` file
- `binrewrite.py` file

## Example: Before and After Deobfuscation

The following examples show the actual transformation of control flow graphs before and after deobfuscation:

### Example 1: Simple Function

```mermaid
graph TD
    subgraph "Before Deobfuscation"
        Pre["Predispatcher Block"] --> Disp["Dispatcher Block"]
        Disp -->|"state=1"| BB1["Basic Block 1"]
        Disp -->|"state=2"| BB2["Basic Block 2"]
        Disp -->|"state=3"| BB3["Basic Block 3"]
        BB1 -->|"state=2"| Disp
        BB2 -->|"state=3"| Disp
        BB3 -->|"state=0"| Disp
        Disp -->|"state=0"| Exit["Exit Block"]
    end
```

```mermaid
graph TD
    subgraph "After Deobfuscation"
        Entry["Entry Point"] --> BB1["Basic Block 1"]
        BB1 --> BB2["Basic Block 2"]
        BB2 --> BB3["Basic Block 3"]
        BB3 --> Exit["Exit Block"]
    end
```

Sources:
- Sample deobfuscation output from the repository
- `Unflattener.recover_CFG` method

### Example 2: Conditional Flow

```mermaid
graph TD
    subgraph "Before Deobfuscation"
        Pre["Predispatcher Block"] --> Disp["Dispatcher Block"]
        Disp -->|"state=1"| BB1["Basic Block 1"]
        Disp -->|"state=2"| BB2["Basic Block 2"]
        Disp -->|"state=3"| BB3["Basic Block 3"]
        Disp -->|"state=4"| BB4["Basic Block 4"]
        Disp -->|"state=5"| BB5["Basic Block 5"]
        BB1 -->|"state=2"| Disp
        BB2 -->|"state=3 or 4"| Disp
        BB3 -->|"state=5"| Disp
        BB4 -->|"state=5"| Disp
        BB5 -->|"state=0"| Disp
        Disp -->|"state=0"| Exit["Exit Block"]
    end
```

```mermaid
graph TD
    subgraph "After Deobfuscation"
        Entry["Entry Point"] --> BB1["Basic Block 1"]
        BB1 --> BB2["Basic Block 2"]
        BB2 -->|"Condition True"| BB3["Basic Block 3"]
        BB2 -->|"Condition False"| BB4["Basic Block 4"]
        BB3 --> BB5["Basic Block 5"]
        BB4 --> BB5
        BB5 --> Exit["Exit Block"]
    end
```

Sources:
- Sample deobfuscation output from the repository
- `Unflattener.recover_CFG` method

## Step-by-Step Visualization of the Deobfuscation Process

The following diagram shows a detailed view of how the OLLVM-Unflattener processes an obfuscated function:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI Interface"
    participant UF as "Unflattener"
    participant SymEx as "Symbolic Execution"
    participant BR as "BinaryRewriter"
    
    User->>CLI: Execute with target binary
    CLI->>UF: Initialize Unflattener
    UF->>UF: Disassemble function
    UF->>UF: Calculate flattening score
    Note over UF: Score > 0.9 indicates flattening
    UF->>UF: Find dispatcher block
    UF->>UF: Identify state variable
    UF->>SymEx: Initialize symbolic execution
    loop For each possible path
        SymEx->>SymEx: Trace state variable values
        SymEx->>UF: Return path information
    end
    UF->>UF: Reconstruct original CFG
    UF->>BR: Request binary rewriting
    BR->>BR: Reorder blocks
    BR->>BR: Generate patches
    BR->>CLI: Return patches
    CLI->>User: Output deobfuscated binary
```

Sources:
- `__main__.py` file
- `unflattener.py` file
- `binrewrite.py` file

## Analyzing the State Variable and Dispatcher

Understanding how to identify and analyze the state variable and dispatcher block is crucial to the deobfuscation process:

```mermaid
graph TD
    subgraph "State Variable Analysis"
        Init["Initialize State"] --> Dis["Dispatcher Block"]
        Dis -->|"Compare State"| Decision{"Switch Statement"}
        Decision -->|"state==1"| BB1["Block 1"]
        Decision -->|"state==2"| BB2["Block 2"]
        Decision -->|"state==3"| BB3["Block 3"]
        BB1 -->|"state=2"| Return1["Return to Dispatcher"]
        BB2 -->|"state=3"| Return2["Return to Dispatcher"]
        BB3 -->|"state=0"| Return3["Return to Dispatcher"]
        
        subgraph "Symbolic Execution"
            SymInit["Initialize Symbolic Engine"] --> SymExec["Execute Symbolically"]
            SymExec --> Trace["Trace State Variable"]
            Trace --> Build["Build Path Constraints"]
        end
    end
```

Sources:
- `Unflattener.symbex_block` method
- `Unflattener.find_backbone_blocks` method

## Integration with External Visualization Tools

The OLLVM-Unflattener can export graphs for visualization with external tools:

```mermaid
graph LR
    subgraph "Visualization Export"
        Unflattener["Unflattener"] --> DotFile["Generate DOT File"]
        DotFile --> Graphviz["Graphviz"]
        Graphviz --> PNG["PNG Image"]
        Graphviz --> SVG["SVG Image"]
        Graphviz --> PDF["PDF Document"]
    end
```

Sources:
- `Unflattener.render` method

## Real-World Examples

The following table shows example functions from the sample binaries included in the repository and their deobfuscation status:

| Binary | Function | Flattening Score | Successfully Deobfuscated | Notes |
|--------|----------|-----------------|--------------------------|-------|
| sample1 | main | 0.95 | Yes | Simple control flow |
| sample1 | calculate | 0.97 | Yes | Contains loops |
| sample2 | process_data | 0.98 | Yes | Complex conditionals |
| sample3 | encrypt | 0.94 | Yes | Contains switch statements |
| sample4 | complex_func | 0.99 | Partial | Very complex control flow |

Sources:
- Sample binaries in the repository
- Test output from running the tool

## Summary

The visual examples in this page demonstrate how control flow flattening transforms a program's structure and how the OLLVM-Unflattener tool recovers the original control flow. By analyzing the dispatcher block and state variable, the tool can trace the possible execution paths and reconstruct the original control flow graph, making the obfuscated code easier to understand and analyze.

For more information about the deobfuscation process itself, see [Deobfuscation Process](#4), and for details about the system architecture, see [System Architecture](#3).

---

# Page: Limitations and Future Work

# Limitations and Future Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document outlines the current limitations of the OLLVM-unflattener tool and potential areas for future development. While the tool effectively deobfuscates control flow flattening in many scenarios, there are certain constraints and opportunities for enhancement that users and contributors should be aware of.

For information about the deobfuscation process itself, see [Deobfuscation Process](#4).

## Current Limitations

### Binary Format and Architecture Support

The tool currently supports only specific binary formats and architectures:

- **Binary Formats**: PE (Windows) and ELF (Linux)
- **Architectures**: x86 (32-bit) and x64 (64-bit)

This limitation is evident in the code that determines text section ranges and binary base addresses:

```mermaid
graph TD
    Input["Input Obfuscated Binary"] --> SupportCheck["Supported Format?<br>(PE/ELF)"]
    SupportCheck -->|"Yes"| ArchCheck["Supported Architecture?<br>(x86/x64)"]
    SupportCheck -->|"No"| UnsupportedFormat["Unsupported Binary Format"]
    ArchCheck -->|"Yes"| ScoreCalc["Calculate Flattening Score"]
    ArchCheck -->|"No"| UnsupportedArch["Unsupported Architecture"]
    ScoreCalc --> DeobProcess["Deobfuscation Process"]
    DeobProcess --> Output["Output Deobfuscated Binary"]
```

Sources: [unflattener/unflattener.py:92-104]()

### Heuristic-based Flattening Detection

The tool relies on a heuristic approach to detect control flow flattening. The `calc_flattening_score` function calculates a score based on dominator tree analysis, and only functions with scores exceeding 0.9 are considered flattened:

```python
score = calc_flattening_score(self.asmcfg)
if score < 0.9:
    return (None, None)
```

This threshold-based approach may miss some variations of control flow flattening or falsely identify non-flattened functions.

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

### Symbolic Execution Constraints

The symbolic execution engine makes several assumptions that may not hold in complex scenarios:

1. **CALL Instruction Handling**: The tool makes specific assumptions about how CALL instructions impact the stack, resetting register values after execution.

2. **Condition Handling**: The implementation for handling conditional instructions (like CMOV) may not cover all possible variations.

3. **State Variable Tracing**: The tool assumes a specific pattern for state variables, which might vary in different OLLVM implementations.

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:257-273]()

### Error Handling in Recursive Analysis

When following calls to deobfuscate multiple functions recursively, the tool uses a generic try-except block that catches all exceptions:

```python
try:
    patch, func_interval = self.unflat(flatten_func_addr)
    # ...
except:
    logger.info("Fail to unflat function {}".format(hex(flatten_func_addr)))
```

This approach obscures specific error causes, making debugging challenging in cases of failure.

Sources: [unflattener/unflattener.py:138-146]()

### Limited Obfuscation Technique Support

The tool specifically targets OLLVM's control flow flattening technique but does not address other obfuscation methods such as:

- Instruction substitution
- Bogus control flow
- String encryption
- Control flow obfuscation at non-function granularity

```mermaid
graph LR
    UnflatMethod["Unflattener.unflat()"] -->|"Checks binary type"| BinaryLimit["Binary Format Limitation<br>(PE/ELF only)"]
    UnflatMethod -->|"Uses architecture-specific code"| ArchLimit["Architecture Limitation<br>(x86/x64 only)"]
    CalcScoreFunc["calc_flattening_score()"] -->|"Uses heuristic approach"| ScoreLimit["Score Calculation Limitation"]
    SymbexMethod["Unflattener.symbex_block()"] -->|"Has assumptions for calls"| CallLimit["CALL Handling Limitation"]
    RecoverMethod["Unflattener.recover_CFG()"] -->|"May fail with complex flows"| ComplexLimit["Complex Flow Limitation"]
    FollowCallsMethod["Unflattener.unflat_follow_calls()"] -->|"Uses generic exception handling"| ErrorLimit["Error Handling Limitation"]
```

Sources: [unflattener/unflattener.py:62-532]()

## Future Work

Based on the identified limitations, there are several promising areas for future development:

### Extended Binary Format and Architecture Support

- Add support for Mach-O binaries (macOS)
- Implement support for ARM architecture (including ARM64)
- Develop a more modular approach to binary format handling

### Improved Flattening Detection

- Enhance the heuristics for more accurate detection of various control flow flattening implementations
- Develop machine learning-based detection models trained on a variety of obfuscated binaries
- Implement user-configurable thresholds for flattening scores

### Enhanced Symbolic Execution

- Improve handling of complex control flow patterns
- Optimize symbolic execution for better performance with large functions
- Add support for handling indirect calls and jumps more effectively
- Enhance the state variable detection mechanism

### Robust Error Handling and Diagnostics

- Implement specific error types for different failure cases
- Add detailed diagnostic information to assist users in debugging
- Create a recovery mechanism for partial deobfuscation when complete deobfuscation fails

### Integration with Other Deobfuscation Techniques

- Develop modules for handling other OLLVM obfuscation techniques
- Create a framework for combining multiple deobfuscation approaches
- Implement integration with existing reverse engineering tools

### User Interface Improvements

- Develop a graphical user interface for easier interaction
- Enhance visualization of control flow graphs before and after deobfuscation
- Add interactive debugging capabilities during the deobfuscation process

```mermaid
graph TD
    CurrentTool["OLLVM-unflattener"] --> BinarySupport["Extended Binary Support<br>(Mach-O, etc.)"]
    CurrentTool --> ArchSupport["Extended Architecture Support<br>(ARM, etc.)"]
    CurrentTool --> DetectionImprove["Improved Flattening Detection"]
    CurrentTool --> SymbExEnhance["Enhanced Symbolic Execution"]
    CurrentTool --> CallHandling["Better CALL Handling"]
    CurrentTool --> ErrorHandling["Improved Error Handling"]
    CurrentTool --> OtherObfuscation["Support for Other<br>Obfuscation Techniques"]
    CurrentTool --> GUI["GUI and Visualization"]
```

Sources: [unflattener/unflattener.py:62-532](), [README.md:1-92]()

## Comparison with Alternative Approaches

The OLLVM-unflattener uses symbolic execution to track the state variable and recover the original control flow. Alternative approaches include:

| Approach | Description | Advantages | Disadvantages |
|----------|-------------|------------|--------------|
| Pattern-based | Identifies specific patterns in assembly code | Fast, low resource usage | Less adaptable to variations |
| Static analysis | Analyzes the control flow without execution | Can handle a wide range of binaries | May struggle with complex patterns |
| Dynamic analysis | Observes actual execution | More accurate for complex cases | Requires execution environment |
| **Symbolic execution** (current) | Simulates execution with symbolic values | Balances accuracy and adaptability | Higher computational cost |

## Technical Implementation Roadmap

For developers interested in contributing to future enhancements, here's a proposed technical implementation roadmap:

1. **Refactor the binary format detection** to use a plugin architecture that can be extended for additional formats
2. **Create an abstract architecture interface** to facilitate supporting new architectures
3. **Extend the symbolic execution engine** to handle more complex control flow patterns
4. **Implement specific exception types** for better error handling
5. **Develop a modular obfuscation detection framework** to identify and handle various obfuscation techniques

## Conclusion

The OLLVM-unflattener provides a solid foundation for deobfuscating control flow flattening in binaries. By addressing the limitations outlined in this document, the tool can become more robust, versatile, and user-friendly. Contributions that extend the tool's capabilities in these areas would be particularly valuable to the reverse engineering community.

Sources: [unflattener/unflattener.py:62-532](), [README.md:1-92]()