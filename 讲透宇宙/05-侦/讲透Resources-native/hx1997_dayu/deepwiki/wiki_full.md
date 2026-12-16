# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_simp.md](README_zh_simp.md)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This page provides an introduction to dayu, a decompiler for Ark Bytecode files (.abc) used in Open/HarmonyOS applications. It explains the system's purpose, architecture, and key components to help users and developers understand how dayu transforms bytecode into human-readable pseudocode.

For specific information about installation and setup, see [Getting Started](#1.1). For examples of using the decompiler, see [Usage Examples](#1.2).

## Purpose and Scope

dayu is designed to decompile Ark Bytecode into human-readable pseudocode through a series of progressive intermediate representation (IR) transformations. The system focuses specifically on making application bytecode written for the Ark runtime comprehensible to human readers, allowing for analysis and understanding of HarmonyOS applications without access to source code.

The name "dayu" refers to Yu the Great from Chinese mythology, drawing a parallel with Noah's Ark (symbolizing Ark bytecode), as both represent forms of salvation or protection.

Sources: [README.md:3-6]()

## Decompilation Pipeline

**Diagram: Transformation Pipeline from Bytecode to Pseudocode**
```mermaid
flowchart LR
    bytecode["Ark Bytecode (.abc)"] --> pandasm["Panda Assembly (.txt)"]
    pandasm --> rawir["Raw IR"]
    rawir --> llir["Low-Level IR"]
    llir --> mlir["Mid-Level IR"]
    mlir --> hlir["High-Level IR"]
    hlir --> pseudocode["Pseudocode"]
    
    subgraph "Input Files"
        bytecode
        pandasm
    end
    
    subgraph "Progressive IR Transformations"
        rawir
        llir
        mlir
        hlir
    end
    
    subgraph "Output"
        pseudocode
    end
```

1. **Bytecode to Raw IR**: Parses Panda Assembly, extracts bytecode instructions, and creates internal representations (`NAddressCode` objects)
2. **Raw IR to LLIR**: Builds the Control Flow Graph (CFG) and lifts Raw IR to standardized Low-Level IR
3. **LLIR to MLIR**: Applies constrained data flow optimizations to produce Mid-Level IR
4. **MLIR to HLIR**: Applies unconstrained optimizations to enhance readability
5. **HLIR to Pseudocode**: Recovers control flow structures and allocates variables

Sources: [docs/how_it_works.md:4-6](), [docs/how_it_works.md:20-22](), [docs/how_it_works.md:31-35](), [docs/how_it_works.md:72-74](), [docs/how_it_works.md:112-114](), [docs/how_it_works.md:142-144]()

## Core Components and Architecture

**Diagram: Key Components of the dayu Decompiler**
```mermaid
classDiagram
    class Decompiler {
        +decompile()
        +print_code()
        +write_cfg_to_file()
    }
    
    class DecompilerConfig {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +recover_control_flow_structures
    }
    
    class AbcReader {
        +from_file()
    }
    
    class PandasmReader {
        +from_file()
    }
    
    class IRMethod {
        +blocks
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    class NAddressCode {
        +type
        +args
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method()
    }
    
    class DataFlowAnalysisPasses {
        +ReachingDefinitions
        +CopyPropagation
        +LiveVariableAnalysis
        +DeadCodeElimination
    }
    
    class ControlFlowStructuring {
        +run_on_method()
        +structural_analysis()
    }
    
    Decompiler --> DecompilerConfig : uses
    Decompiler --> AbcReader : uses
    Decompiler --> PandasmReader : uses
    Decompiler --> IRMethod : transforms
    IRMethod --> IRBlock : contains
    IRBlock --> NAddressCode : contains
    MethodPass --> IRMethod : operates on
    Decompiler --> MethodPass : applies
    MethodPass <|-- DataFlowAnalysisPasses : includes
    MethodPass <|-- ControlFlowStructuring : includes
```

The core components of dayu include:

- **Decompiler**: Orchestrates the decompilation process, managing the progression through IR stages
- **DecompilerConfig**: Configures decompilation parameters like output level and granularity
- **AbcReader & PandasmReader**: Parse input Ark Bytecode and Assembly files
- **IRMethod & IRBlock**: Represent code structure with control flow information
- **NAddressCode**: Represents individual instructions with different types:
  - ASSIGN, UNCOND_JUMP, COND_JUMP, CALL, RETURN, UNCOND_THROW, COND_THROW, UNKNOWN
- **MethodPass**: Base class for optimization and transformation passes

Sources: [docs/how_it_works.md:38-46](), [README.md:41-70]()

## IR Transformation Stages with Optimization Passes

**Diagram: IR Transformation Stages and Optimization Passes**
```mermaid
flowchart TD
    rawir["Raw IR"] -->|"BuildCFG"| cfg["Control Flow Graph"]
    cfg -->|"RawIR2LLIR"| llir["Low-Level IR"]
    
    subgraph "LLIR to MLIR (Constrained Optimization)"
        llir --> ReachDef["ReachingDefinitions"]
        ReachDef --> LiveVar["LiveVariableAnalysis"]
        LiveVar --> DeadCode["DeadCodeElimination"]
        DeadCode --> Peephole["PeepholeOptimization"]
        Peephole -->|"Iterate until fixed point"| mlir["Mid-Level IR"]
    end
    
    subgraph "MLIR to HLIR (Unconstrained Optimization)"
        mlir --> CopyProp["CopyPropagation"]
        CopyProp --> DefUse["DefUseAnalysis"]
        DefUse --> LiveVar2["LiveVariableAnalysis"]
        LiveVar2 --> DeadCode2["DeadCodeElimination"]
        DeadCode2 --> Peephole2["PeepholeOptimization"]
        Peephole2 --> hlir["High-Level IR"]
    end
    
    subgraph "HLIR to Pseudocode"
        hlir --> VarAlloc["VariableAllocation"]
        VarAlloc --> PropAccess["PropAccessPrettify"]
        PropAccess --> MethodCall["MethodCallPrettify"]
        MethodCall --> ControlFlow["ControlFlowStructuring"]
        ControlFlow --> pseudocode["Pseudocode"]
    end
```

The IR transformation involves several optimization passes:

- **Constrained Optimizations** preserve IR format constraints to ensure continued analysis:
  - **Live Variable Analysis**: Identifies which variables are "live" at program points
  - **Dead Code Elimination**: Removes code with no effect on program output
  - **Peephole Optimization**: Optimizes small instruction sequences

- **Unconstrained Optimizations** focus on readability:
  - **Copy Propagation**: Replaces variables with their defined values
  - **Definition-Use Analysis**: Maps where values are defined and used

- **Final Transformation** steps produce the pseudocode:
  - **Variable Allocation**: Converts registers to named variables
  - **Property Access Prettification**: Makes property accesses more readable
  - **Method Call Prettification**: Makes method calls more readable
  - **Control Flow Structuring**: Recovers high-level control structures

Sources: [docs/how_it_works.md:72-102](), [docs/how_it_works.md:112-132](), [docs/how_it_works.md:142-167]()

## User Interfaces and Entry Points

**Diagram: User Interfaces for dayu**
```mermaid
flowchart LR
    subgraph "Command Line Interface"
        cli["main.py"] --> args{Arguments}
        args -->|"--print-classes"| printClasses["List Classes"]
        args -->|"--print-methods-in-class"| printMethods["List Methods"]
        args -->|"--decompile-module"| decompModule["Decompile Module"]
        args -->|"--decompile-class"| decompClass["Decompile Class"]
        args -->|"--decompile-method"| decompMethod["Decompile Method"]
        args -->|"--view-cfg"| viewCFG["View CFG"]
        args -->|"--output-level"| outputLevel["Set Output Level"]
    end
    
    subgraph "Python API"
        abcReader["AbcReader.from_file()"]
        pandasmReader["PandasmReader.from_file()"]
        config["DecompilerConfig"]
        decompiler["Decompiler"]
        decompile["decompiler.decompile()"]
        printCode["decompiler.print_code()"]
        writeCFG["decompiler.write_cfg_to_file()"]
        
        abcReader --> config
        pandasmReader --> config
        config --> decompiler
        decompiler --> decompile
        decompiler --> printCode
        decompiler --> writeCFG
    end
    
    CLI --> decompiler
    API --> decompiler
    
    subgraph "Decompiler Core"
        decompiler
    end
```

dayu provides two primary interfaces:

1. **Command Line Interface**: Invoked through `main.py` with options to:
   - List classes and methods
   - Decompile at module, class, or method granularity
   - View control flow graphs
   - Set output levels (LLIR, MLIR, HLIR, pseudocode)

2. **Python API**: Used programmatically with:
   - `AbcReader` and `PandasmReader` to load input files
   - `DecompilerConfig` to configure decompilation parameters
   - `Decompiler` class to perform decompilation and output results

Sources: [README.md:14-36](), [README.md:41-70]()

## Control Flow Structuring

**Diagram: Control Flow Structuring Process**
```mermaid
flowchart TD
    CFG["Control Flow Graph"] --> Dominators["Find Dominators"]
    Dominators --> PostOrder["Post-order Traversal"]
    PostOrder --> RegionID{"Identify Region"}
    RegionID -->|"Acyclic"| AcyclicTypes["Block, IfThen, IfThenElse"]
    RegionID -->|"Cyclic"| CyclicTypes["SelfLoop, WhileLoop, NaturalLoop"]
    AcyclicTypes --> Reduce["Reduce Region to Single Node"]
    CyclicTypes --> Reduce
    Reduce --> More{"More Regions?"}
    More -->|"Yes"| RegionID
    More -->|"No"| Final["Final Structured Code"]
```

Control flow structuring is a key feature of dayu that recovers high-level control constructs (if-else statements, loops) from the low-level control flow graph. The process:

1. Identifies dominators in the control flow graph
2. Traverses the graph in post-order
3. Identifies regions that match known control structures
4. Reduces regions to single nodes
5. Repeats until the entire graph is reduced to a single node

The recognized constructs include:
- **Acyclic**: Sequential blocks, if-then, if-else-then
- **Cyclic**: Self loops, while loops, natural loops

Sources: [docs/how_it_works.md:142-165]()

## Limitations and Known Issues

dayu has several limitations in its current implementation:

| Limitation | Description |
|------------|-------------|
| Performance | Slow processing, especially in Panda Assembly parsing and copy propagation |
| Instruction Coverage | Limited coverage of the Ark Bytecode instruction set |
| Control Flow Recovery | Loop and conditional structures are not recovered in some cases |
| Exception Handling | No support for try-catch structures |
| Type Analysis | Lacks type analysis (important for ArkTS/TypeScript) |

Beyond these technical limitations, dayu is described as a "toy project" with limited maintenance guarantees.

Sources: [README.md:8-8](), [README.md:134-140](), [README.md:155-159]()

## Summary

dayu provides a way to analyze and understand Ark Bytecode through decompilation to pseudocode. It employs a sophisticated pipeline of progressive transformations between different levels of IR, with optimization passes at each stage. While it has limitations, it offers valuable insights into HarmonyOS applications by making their bytecode more comprehensible.

Sources: [docs/how_it_works.md:4-6](), [README.md:3-6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_simp.md](README_zh_simp.md)
- [main.py](main.py)

</details>



This guide explains how to install, set up, and begin using dayu, a decompiler for Ark Bytecode (.abc) files used in Open/HarmonyOS applications. For in-depth information about the decompiler's internal workings, see [Decompiler Architecture](#2).

## Prerequisites

Before you can use dayu, ensure you have the following:

1. Python 3.6 or newer
2. HarmonyOS SDK (for the `ark_disasm` tool)
3. Graphviz (optional, for viewing control flow graphs)

The `ark_disasm` tool is essential as dayu requires both the Ark Bytecode (.abc) file and its text-form Panda Assembly (.txt) representation for decompilation.

Sources: [README.md:84-88]()

## Installation

1. Clone the dayu repository:

```bash
git clone https://github.com/hx1997/dayu.git
cd dayu
```

2. No additional installation steps are required as dayu runs directly from its source code.

## Input Files Preparation

Before decompiling, you need to have:

1. An Ark Bytecode (.abc) file from your HarmonyOS application
2. A Panda Assembly text file generated from the .abc file

To generate a Panda Assembly file using `ark_disasm`:

```bash
ark_disasm your_file.abc your_file.abc.txt
```

```mermaid
flowchart LR
    A["HarmonyOS Application"] -->|"Extract"| B["Ark Bytecode (.abc)"]
    B -->|"ark_disasm"| C["Panda Assembly (.txt)"]
    C -->|"Input to dayu"| D["Decompilation Process"]
```

Sources: [README.md:84-88](), [README.md:85-87]()

## Using the Command-Line Interface

Dayu provides a comprehensive command-line interface through `main.py`.

### Exploring an ABC/Panda Assembly File

To list all classes in a Panda Assembly file:

```bash
python main.py -pa your_file.abc.txt -pc
```

To list all methods in a specific class:

```bash
python main.py -pa your_file.abc.txt -pmc com.example.myapplication.entry.ets.pages.YourClass
```

### Decompiling Code

The decompilation can be performed at different granularities:

```mermaid
flowchart TD
    A["Decompilation Granularity"] --> B["Method Level (-dme)"]
    A --> C["Class Level (-dc)"]
    A --> D["Module Level (-dmo)"]
    
    E["Output Level (-O)"] --> F["LLIR (llir)"]
    E --> G["MLIR (mlir)"]
    E --> H["HLIR (hlir)"]
    E --> I["Pseudocode (pcode)"]
```

To decompile a specific method:

```bash
python main.py -abc your_file.abc -pa your_file.abc.txt -dme com.example.myapplication.entry.ets.pages.YourClass.methodName
```

To decompile all methods in a class:

```bash
python main.py -abc your_file.abc -pa your_file.abc.txt -dc com.example.myapplication.entry.ets.pages.YourClass
```

To decompile the entire module:

```bash
python main.py -abc your_file.abc -pa your_file.abc.txt -dmo
```

To control the output level (default is pseudocode):

```bash
python main.py -abc your_file.abc -pa your_file.abc.txt -dme com.example.myapplication.entry.ets.pages.YourClass.methodName -O llir
```

Available output levels:
- `llir`: Low-Level IR
- `mlir`: Medium-Level IR
- `hlir`: High-Level IR
- `pcode`: Pseudocode (default)

To view the control flow graph (requires Graphviz):

```bash
python main.py -abc your_file.abc -pa your_file.abc.txt -dme com.example.myapplication.entry.ets.pages.YourClass.methodName -cfg
```

Sources: [main.py:10-22](), [main.py:54-123](), [README.md:14-36]()

## Using the Python API

For programmatic access, you can integrate dayu into your Python code:

```python
from ark.abcreader import AbcReader
from decompile.config import DecompilerConfig, DecompileGranularity, DecompileOutputLevel
from decompile.decompiler import Decompiler
from pandasm.reader import PandasmReader

# Load input files
abcfile = AbcReader.from_file('your_file.abc')
pafile = PandasmReader.from_file('your_file.abc.txt')

# Configure the decompiler
config = DecompilerConfig({
    'abc': abcfile,
    'pandasm': pafile,
    'output_level': DecompileOutputLevel.PSEUDOCODE,  # Can also use LOW_LEVEL_IR, MEDIUM_LEVEL_IR, HIGH_LEVEL_IR
    'class': 'com.example.myapplication.entry.ets.pages.YourClass',
    'method': 'methodName',
    'granularity': DecompileGranularity.METHOD  # Can also use CLASS or MODULE
})

# Create and run the decompiler
decompiler = Decompiler(config)
method = decompiler.decompile()

# Print the decompiled code
decompiler.print_code(method)

# Optionally generate a CFG visualization
decompiler.write_cfg_to_file(method, f'cfg/cfg_{method.name}', True)
```

Sources: [README.md:38-70]()

## Decompilation Configuration

The `DecompilerConfig` class is central to controlling the decompilation process:

```mermaid
classDiagram
    class "DecompilerConfig" {
        +abc_file: AbcReader
        +pandasm_file: PandasmReader
        +output_level: DecompileOutputLevel
        +granularity: DecompileGranularity
        +class_name: string
        +method_name: string
        +view_cfg: boolean
        +set_config(config_dict)
    }
    
    class "DecompileOutputLevel" {
        <<enumeration>>
        LOW_LEVEL_IR
        MEDIUM_LEVEL_IR
        HIGH_LEVEL_IR
        PSEUDOCODE
    }
    
    class "DecompileGranularity" {
        <<enumeration>>
        METHOD
        CLASS
        MODULE
    }
    
    "DecompilerConfig" --> "DecompileOutputLevel"
    "DecompilerConfig" --> "DecompileGranularity"
```

Sources: [main.py:77-88](), [README.md:52-59]()

## Common Workflows

### Basic Exploration and Decompilation

1. Generate Panda Assembly from an ABC file
2. List classes to identify targets of interest
3. List methods in a class to find specific functionality
4. Decompile a method to understand its implementation

### Progressive Analysis

For complex methods, you may want to examine different IR levels:

1. Start with LLIR to see the low-level representation
2. Examine MLIR to see the effect of constrained optimizations
3. Look at HLIR to see more aggressive optimizations
4. Finally review the pseudocode for a high-level view

### Understanding Decompiled Results

The decompiled pseudocode may contain:
- Variable declarations and assignments
- Control flow structures (if/else, loops, jumps)
- Function calls and imports
- Special "pseudo-functions" like `__assert_defined__` or `__is_hole__`

Note that some control flow structures may not be fully recovered and appear as `jump` statements (similar to `goto`).

Sources: [README.md:134-149]()

## Limitations and Caveats

Be aware of these limitations when using dayu:

- Performance: Decompilation can be slow, especially for complex methods
- Limited instruction coverage: Not all Ark Bytecode instructions are supported
- Incomplete control flow recovery: Some complex patterns may remain as jump statements
- No support for try-catch structures
- Lack of type analysis

Sources: [README.md:154-159]()

## Next Steps

After getting familiar with dayu, you may want to explore:
- [Usage Examples](#1.2) for more complex decompilation scenarios
- [Decompiler Architecture](#2) to understand how dayu works internally
- [IR Transformation Stages](#4) to learn more about the decompilation process

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/modules.12.abc](examples/modules.12.abc)
- [examples/modules.12.abc.txt](examples/modules.12.abc.txt)
- [main.py](main.py)

</details>



This page demonstrates how to use the dayu decompiler through both its command-line interface and Python API. You'll learn how to decompile Ark Bytecode (.abc files) from HarmonyOS/OpenHarmony applications into human-readable pseudocode.

For information about how the decompiler works internally, see [Decompiler Architecture](#2).

## Command-Line Interface

The command-line interface allows you to quickly analyze and decompile Ark Bytecode files without writing any code.

### Available Options

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help message and exit |
| `-pc, --print-classes` | Print names of all classes |
| `-pmc CLASS, --print-methods-in-class CLASS` | Print names of all methods in the specified class |
| `-dmo, --decompile-module` | Decompile the whole file |
| `-dc CLASS, --decompile-class CLASS` | Decompile all methods in the specified class |
| `-dme METHOD, --decompile-method METHOD` | Decompile the specified method (format: "class.method") |
| `-cfg, --view-cfg` | Display the Control Flow Graph of the specified method |
| `-abc ABC` | Specify the input abc file |
| `-pa PA` | Specify the input Panda Assembly file |
| `-O LEVEL, --output-level LEVEL` | Output level (llir, mlir, hlir, pcode) |

Sources: [main.py:10-20](), [README.md:14-36]()

### Command-Line Usage Workflow

```mermaid
flowchart TD
    subgraph "Input Files"
        abc[".abc file"]
        pandasm[".txt file (Panda Assembly)"]
    end
    
    subgraph "CLI Commands"
        print_classes["Print Classes (-pc)"]
        print_methods["Print Methods (-pmc)"]
        decompile_method["Decompile Method (-dme)"]
        decompile_class["Decompile Class (-dc)"]
        decompile_module["Decompile Module (-dmo)"]
        view_cfg["View CFG (-cfg)"]
    end
    
    subgraph "Output Options"
        llir["Low-Level IR (-O llir)"]
        mlir["Mid-Level IR (-O mlir)"]
        hlir["High-Level IR (-O hlir)"]
        pcode["Pseudocode (-O pcode)"]
    end
    
    abc --> main["main.py"]
    pandasm --> main
    main --> print_classes
    main --> print_methods
    main --> decompile_method
    main --> decompile_class
    main --> decompile_module
    main --> view_cfg
    
    decompile_method --> llir
    decompile_method --> mlir
    decompile_method --> hlir
    decompile_method --> pcode
    
    decompile_class --> llir
    decompile_class --> mlir
    decompile_class --> hlir
    decompile_class --> pcode
    
    decompile_module --> llir
    decompile_module --> mlir
    decompile_module --> hlir
    decompile_module --> pcode
```

Sources: [main.py:54-123](), [README.md:10-36]()

### Common Command-Line Examples

Here are common use cases for the CLI:

1. **List all classes in a Panda Assembly file**:
   ```
   python main.py -pa modules.12.abc.txt -pc
   ```

2. **List methods in a specific class**:
   ```
   python main.py -pa modules.12.abc.txt -pmc com.example.myapplication.entry.ets.pages.Index
   ```

3. **Decompile a specific method**:
   ```
   python main.py -abc modules.12.abc -pa modules.12.abc.txt -dme com.example.myapplication.entry.ets.pages.Index.foo
   ```

4. **View the control flow graph of a method**:
   ```
   python main.py -abc modules.12.abc -pa modules.12.abc.txt -dme com.example.myapplication.entry.ets.pages.Index.foo -cfg
   ```

5. **Decompile a method with a specific output level**:
   ```
   python main.py -abc modules.12.abc -pa modules.12.abc.txt -dme com.example.myapplication.entry.ets.pages.Index.foo -O mlir
   ```

Sources: [README.md:90-103](), [main.py:126-140]()

## Python API

The Python API offers more flexibility and integration options for decompilation tasks.

### Decompiler Component Relationships

```mermaid
classDiagram
    class AbcReader {
        +from_file(path)
        +iter_classes()
        +get_class_by_name(name)
    }
    
    class PandasmReader {
        +from_file(path)
        +iter_classes()
        +get_class_by_name(name)
    }
    
    class DecompilerConfig {
        +abc: AbcReader
        +pandasm: PandasmReader
        +output_level: DecompileOutputLevel
        +class: string
        +method: string
        +granularity: DecompileGranularity
        +view_cfg: boolean
        +set_config(config)
    }
    
    class DecompileOutputLevel {
        <<enumeration>>
        LOW_LEVEL_IR
        MEDIUM_LEVEL_IR
        HIGH_LEVEL_IR
        PSEUDOCODE
    }
    
    class DecompileGranularity {
        <<enumeration>>
        METHOD
        CLASS
        MODULE
    }
    
    class Decompiler {
        +config: DecompilerConfig
        +decompile()
        +print_code(method)
        +write_cfg_to_file(method, filename, view)
    }
    
    AbcReader --> DecompilerConfig: used by
    PandasmReader --> DecompilerConfig: used by
    DecompilerConfig --> DecompileOutputLevel: references
    DecompilerConfig --> DecompileGranularity: references
    DecompilerConfig --> Decompiler: configures
```

Sources: [README.md:41-70](), [main.py:77-123]()

### Basic Python API Usage

This example demonstrates how to decompile a specific method using the Python API:

```python
from ark.abcreader import AbcReader
from decompile.config import DecompilerConfig, DecompileGranularity, DecompileOutputLevel
from decompile.decompiler import Decompiler
from pandasm.reader import PandasmReader

# Read input files
abcfile = AbcReader.from_file('<path to abc file>')
pafile = PandasmReader.from_file('<path to Panda Assembly file>')

# Configure the decompiler
config = DecompilerConfig({
    'abc': abcfile,
    'pandasm': pafile,
    'output_level': DecompileOutputLevel.PSEUDOCODE,
    'class': '<name of class containing the method to decompile>',
    'method': '<name of method to decompile>',
    'granularity': DecompileGranularity.METHOD
})

# Create and run the decompiler
decompiler = Decompiler(config)
method = decompiler.decompile()

# Print the decompiled code
decompiler.print_code(method)

# Optionally, view the control flow graph
decompiler.write_cfg_to_file(method, f'cfg/cfg_{method.name}', True)
```

Sources: [README.md:41-70]()

### Python API Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant AbcReader
    participant PandasmReader
    participant Config as DecompilerConfig
    participant Decompiler
    participant Method as IRMethod
    
    Developer->>AbcReader: from_file(abc_path)
    Developer->>PandasmReader: from_file(pandasm_path)
    Developer->>Config: create({abc, pandasm, output_level, ...})
    Developer->>Decompiler: create(config)
    Developer->>Decompiler: decompile()
    Decompiler->>Method: returns decompiled method
    Developer->>Decompiler: print_code(method)
    Decompiler->>Developer: displays pseudocode
    Developer->>Decompiler: write_cfg_to_file(method, filename, true)
    Decompiler->>Developer: generates and displays CFG
```

Sources: [README.md:41-70](), [main.py:54-123]()

## Real-World Examples

### Example 1: Simple Function

This example demonstrates decompiling a simple for-loop function:

**Original TypeScript Code:**
```typescript
function foo() {
    let i = 0
    for (i = 0; i < 5; i++) {
      hilog.info(0x0, 'hello', `world${i}`)
    }
    return i
}
```

**Steps to Decompile:**

1. Generate Panda Assembly using the HarmonyOS SDK:
   ```
   ark_disasm modules.12.abc modules.12.abc.txt
   ```

2. Find the class containing the method:
   ```
   python main.py -pa modules.12.abc.txt -pc
   ```

3. Find the method in the class:
   ```
   python main.py -pa modules.12.abc.txt -pmc com.example.myapplication.entry.ets.pages.Index
   ```

4. Decompile the method:
   ```
   python main.py -abc modules.12.abc -pa modules.12.abc.txt -dme com.example.myapplication.entry.ets.pages.Index.foo
   ```

**Decompiled Output:**
```typescript
let v0, v1, v2 
v0 = 0x0
jump_label_1:
while (v0 < 0x5) { 
import { default } as hilog from '@ohos:hilog';
v1 = __is_hole__(hilog)
if (v1 == true) throw 'Value of "hilog" is undefined'
v2 = hilog.info(hilog, 0x0, "hello", (("world" + v0) + ""))
v2 = __ToNumeric__(v0)
v0 = (v2 + 0x1)
} 
jump_label_0:
v2 = v0
return v2
```

Sources: [README.md:72-122](), [examples/modules.12.abc.txt:873-921]()

### Example 2: More Complex Code

When decompiling more complex methods like a `cropImage` function from a Huawei sample project, the decompiled output will contain more complex control structures. While the result might be more verbose and contain unsupported structures like try-catch blocks, it still provides a reasonably accurate representation of the original code.

Sources: [README.md:124-132]()

## Understanding Decompiled Output

The decompiled output contains several elements that may need interpretation:

### Variable Naming

Variables are typically named as `v0`, `v1`, etc., representing the virtual registers used in the bytecode.

### Control Flow Structures

- **while/if statements**: Successfully recovered control flow structures.
- **jump_label_X**: Labels for jumps (like goto statements) when control flow couldn't be fully structured.

### Special Operations

Dayu generates several pseudo-functions to represent operations that don't have direct TypeScript equivalents:

| Pseudo-function | Purpose |
|-----------------|---------|
| `__is_hole__` | Checks if a variable is undefined or doesn't exist |
| `__ToNumeric__` | Converts a value to a numeric type |
| `__get_lexenv__` | Retrieves lexical environment variables |
| `__assert_defined__` | Checks if a variable is defined |

Sources: [README.md:135-149]()

## Caveats and Limitations

When using dayu, be aware of these limitations:

1. **Performance**: Decompilation can be slow due to inefficient Panda Assembly parsing and copy propagation.

2. **Instruction Support**: Some bytecode instructions may not be fully supported.

3. **Control Flow Recovery**: Complex control flows might not be perfectly reconstructed, resulting in jump statements.

4. **Try-Catch Structures**: Currently not supported.

5. **Type Information**: Limited type analysis (both ArkTS and TypeScript are typed languages).

Some pseudo-functions can be manually implemented if needed. For example:

```typescript
function __assert_defined__(obj) {
    if (typeof obj == "undefined") {
        throw "undefined"
    }
} 
```

Sources: [README.md:154-160](), [README.md:141-149]()

---

# Page: Decompiler Architecture

# Decompiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/how_it_works_zh_simp.md](docs/how_it_works_zh_simp.md)
- [docs/imgs/decompiler_workflow.png](docs/imgs/decompiler_workflow.png)
- [docs/imgs/if-else-then.png](docs/imgs/if-else-then.png)

</details>



This document explains the high-level architecture of the dayu decompiler, focusing on its structural components and the flow of transformations that convert Ark Bytecode into readable pseudocode. For details about the specific IR transformation stages, see [IR Transformation Stages](#4), and for information about control flow recovery specifically, see [Control Flow Structuring](#6).

## Overview

The dayu decompiler employs a progressive transformation approach, where bytecode is iteratively converted through a series of intermediate representations, each bringing the code closer to a high-level pseudocode form. This design facilitates modular development and allows optimizations to be applied at different stages of the decompilation pipeline.

### Decompilation Pipeline

```mermaid
flowchart LR
    bytecode["Ark Bytecode (.abc)"] --> pandasm["Panda Assembly (.txt)"]
    pandasm --> rawir["Raw IR"]
    rawir --> llir["Low-Level IR"]
    llir --> mlir["Mid-Level IR"]
    mlir --> hlir["High-Level IR"]
    hlir --> pseudocode["Pseudocode"]
    
    subgraph "Input Files"
        bytecode
        pandasm
    end
    
    subgraph "Progressive IR Transformations"
        rawir
        llir
        mlir
        hlir
    end
    
    subgraph "Output"
        pseudocode
    end
```

Sources: [docs/how_it_works.md:3-21]()

### Core Components

```mermaid
classDiagram
    class Decompiler {
        +decompile()
        +print_code()
        +write_cfg_to_file()
        -pandasm_to_rawir()
        -rawir_to_llir()
        -llir_to_mlir()
        -mlir_to_hlir()
        -hlir_to_pseudocode()
    }
    
    class DecompilerConfig {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +recover_control_flow_structures
    }
    
    class IRModule {
        +classes
    }
    
    class IRClass {
        +methods
    }
    
    class IRMethod {
        +blocks
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    class NAddressCode {
        +type
        +args
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method()
    }
    
    Decompiler --> DecompilerConfig : uses
    Decompiler --> IRModule : transforms
    IRModule --> IRClass : contains
    IRClass --> IRMethod : contains
    IRMethod --> IRBlock : contains
    IRBlock --> NAddressCode : contains
    MethodPass --> IRMethod : operates on
    Decompiler --> MethodPass : applies
```

Sources: [decompile/decompiler.py:25-237]()

## The Decompiler Core

At the heart of the system is the `Decompiler` class, which coordinates the entire decompilation process. The decompiler takes a configuration object and orchestrates the progressive transformation from bytecode to pseudocode.

```mermaid
flowchart TD
    subgraph "Decompiler Class"
        config["Configuration"]
        decompile["decompile()"]
        decompile_method["decompile_method()"]
        stages["Five-Stage Pipeline"]
    end
    
    config --> decompile
    decompile --> decompile_method
    decompile_method --> stages
    
    subgraph "Five-Stage Pipeline"
        pandasm_to_rawir["pandasm_to_rawir()"]
        rawir_to_llir["rawir_to_llir()"]
        llir_to_mlir["llir_to_mlir()"]
        mlir_to_hlir["mlir_to_hlir()"]
        hlir_to_pseudocode["hlir_to_pseudocode()"]
    end
    
    pandasm_to_rawir --> rawir_to_llir
    rawir_to_llir --> llir_to_mlir
    llir_to_mlir --> mlir_to_hlir
    mlir_to_hlir --> hlir_to_pseudocode
```

Sources: [decompile/decompiler.py:66-133]()

The `Decompiler` class provides the main interface for decompilation tasks. It implements several key methods:

- `decompile()`: The main entry point that starts the decompilation process
- `decompile_module()`, `decompile_class()`, `decompile_method()`: Methods to decompile at different granularity levels
- `print_code()`, `write_cfg_to_file()`: Utility methods for output and debugging

The decompilation pipeline is divided into five stages, each implemented as a method in the `Decompiler` class:

1. `pandasm_to_rawir()`: Converts Panda Assembly to Raw IR
2. `rawir_to_llir()`: Builds CFG and converts Raw IR to Low-Level IR
3. `llir_to_mlir()`: Applies constrained optimizations to produce Mid-Level IR
4. `mlir_to_hlir()`: Applies unconstrained optimizations to produce High-Level IR
5. `hlir_to_pseudocode()`: Performs variable allocation, structure recovery, and prettification

Sources: [decompile/decompiler.py:134-213]()

## Intermediate Representation (IR) System

The IR system is the backbone of the decompiler, providing a consistent representation of code that progressively becomes more high-level through the stages.

### IR Hierarchy and Structure

```mermaid
classDiagram
    class IRModule {
        +classes
    }
    
    class IRClass {
        +name
        +methods
    }
    
    class IRMethod {
        +name
        +blocks
        +count_insns()
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    class NAddressCode {
        +type
        +args
    }
    
    IRModule "1" --> "*" IRClass : contains
    IRClass "1" --> "*" IRMethod : contains
    IRMethod "1" --> "*" IRBlock : contains
    IRBlock "1" --> "*" NAddressCode : contains
```

The IR system follows a hierarchical structure:
- `IRModule`: Represents a module containing multiple classes
- `IRClass`: Represents a class containing multiple methods
- `IRMethod`: Represents a method containing multiple blocks (basic blocks in CFG)
- `IRBlock`: Represents a basic block containing multiple instructions
- `NAddressCode`: Represents an individual instruction in the IR

Sources: [docs/how_it_works.md:31-46](), [decompile/decompiler.py:25-237]()

### NAddressCode Types

NAddressCode (NAC) is similar to Three-Address Code but can have more than three arguments for function calls. There are eight types of NACs:

| Type | Description | Arguments |
|------|-------------|-----------|
| ASSIGN | Assignment statements | At most three arguments |
| UNCOND_JUMP | Unconditional jump statements | Exactly one argument |
| COND_JUMP | Conditional jump statements | Exactly three arguments |
| CALL | Function/method call statements | At least one argument (function name) |
| RETURN | Return statements | Exactly one argument |
| UNCOND_THROW | Unconditional throw statements | Exactly one argument |
| COND_THROW | Conditional throw statements | Exactly three arguments |
| UNKNOWN | Reserved for non-proper IR | Varies |

Sources: [docs/how_it_works.md:38-46]()

### IR Format Constraints

To facilitate analysis, the IR follows specific format constraints:

1. Each NAC generally allows at most three arguments (except for CALL)
2. The order of arguments is meaningful (e.g., first argument in ASSIGN is the destination)
3. Arguments are wrapped in `PandasmInsnArgument` objects and have types (e.g., `reg` for registers)
4. Expression arguments (`ExprArg`) allow nesting but are restricted for simplicity
5. Property accesses are treated as single arguments with reference objects
6. Reference objects are not nested
7. At most one argument with a reference object is allowed per NAC

These constraints are strictly maintained in the LLIR and MLIR stages, ensuring that analyses can make certain assumptions about the IR format.

Sources: [docs/how_it_works.md:50-61]()

## Decompilation Pipeline in Detail

The dayu decompiler operates through five distinct stages, each transforming the code representation to move it closer to high-level pseudocode.

```mermaid
flowchart LR
    subgraph "Stage 1"
        pandasm["Parse\nPanda Assembly"] --> rawir["Create\nRaw IR"]
    end
    
    subgraph "Stage 2"
        buildcfg["Build CFG"] --> lift["Lift Instructions\nto LLIR"]
    end
    
    subgraph "Stage 3"
        reach1["Reaching\nDefinitions"] --> copy1["Copy\nPropagation"] --> defuse1["DefUse\nAnalysis"] --> live1["Live Variable\nAnalysis"] --> dce1["Dead Code\nElimination"] --> peep1["Peephole\nOptimization"]
        dce1 -.-> reach1
    end
    
    subgraph "Stage 4"
        reach2["Reaching\nDefinitions"] --> copy2["Copy\nPropagation"] --> defuse2["DefUse\nAnalysis"] --> live2["Live Variable\nAnalysis"] --> dce2["Dead Code\nElimination"] --> peep2["Peephole\nOptimization"]
    end
    
    subgraph "Stage 5"
        var["Variable\nAllocation"] --> prop["Property Access\nPrettification"] --> method["Method Call\nPrettification"] --> control["Control Flow\nStructuring"]
    end
    
    rawir --> buildcfg
    lift --> reach1
    peep1 --> reach2
    peep2 --> var
```

Sources: [docs/how_it_works.md:20-166](), [decompile/decompiler.py:134-213]()

### Stage 1: Bytecode to Raw IR

This stage parses Panda Assembly, extracts bytecode instructions, and converts them into dayu's internal data structures. Each instruction is represented as an `NAddressCode` object.

```mermaid
flowchart LR
    pandasm["Panda Assembly\nFile (.txt)"] --> reader["PandasmReader"]
    abc["Ark Bytecode\nFile (.abc)"] --> reader
    reader --> transformer["Pandasm2RawIR"]
    transformer --> module["IRModule"]
```

Sources: [docs/how_it_works.md:20-29](), [decompile/decompiler.py:134-136]()

### Stage 2: Raw IR to LLIR

This stage builds the Control Flow Graph (CFG) and lifts Raw IR to Low-Level IR by:

1. Creating the CFG using the `BuildCFG` pass
2. Converting Raw IR instructions to standardized LLIR instructions using `RawIR2LLIR`

Each Ark bytecode instruction is lifted to one or more LLIR instructions that follow the NAC format constraints.

Sources: [docs/how_it_works.md:31-61](), [decompile/decompiler.py:137-141]()

### Stage 3: LLIR to MLIR

This stage performs constrained data flow analysis to simplify the IR while maintaining format constraints:

1. Reaching Definitions Analysis: Determines which definitions reach which program points
2. Copy Propagation (if enabled): Replaces uses of a variable with its defined value
3. DefUse Analysis: Identifies definition-use chains
4. Live Variable Analysis: Determines which variables are live at each program point
5. Dead Code Elimination (if enabled): Removes instructions whose results are never used
6. Peephole Optimization (if enabled): Matches and rewrites specific code patterns for efficiency

These passes are executed iteratively until no further changes occur (fixed point).

Sources: [docs/how_it_works.md:72-102](), [decompile/decompiler.py:142-180]()

### Stage 4: MLIR to HLIR

This stage performs unconstrained data flow analysis, allowing optimizations that may break IR format constraints:

1. Reaching Definitions Analysis
2. Copy Propagation (if enabled)
3. DefUse Analysis
4. Live Variable Analysis
5. Dead Code Elimination (if enabled)
6. Peephole Optimization (if enabled)

Unlike Stage 3, these optimizations are performed once rather than iteratively.

Sources: [docs/how_it_works.md:112-131](), [decompile/decompiler.py:181-197]()

### Stage 5: HLIR to Pseudocode

This final stage transforms the optimized HLIR into human-readable pseudocode by:

1. Variable Allocation: Renames registers to meaningful variable names
2. Property Access Prettification: Improves readability of property accesses
3. Method Call Prettification: Improves readability of method calls
4. Control Flow Structuring: Recovers high-level control flow structures (if-else, loops)

The result is human-readable pseudocode that resembles high-level programming languages.

Sources: [docs/how_it_works.md:141-177](), [decompile/decompiler.py:198-213]()

## Method Passes System

The transformation pipeline is implemented using a system of method passes that operate on IR methods.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(IRMethod)
    }
    
    class BuildCFG {
        +run_on_method()
    }
    
    class RawIR2LLIR {
        +run_on_method()
    }
    
    class ReachingDefinitions {
        +run_on_method()
    }
    
    class CopyPropagation {
        +run_on_method()
    }
    
    class DefUseAnalysis {
        +run_on_method()
    }
    
    class LiveVariableAnalysis {
        +run_on_method()
    }
    
    class DeadCodeElimination {
        +run_on_method()
    }
    
    class PeepholeOptimization {
        +run_on_method()
    }
    
    class VariableAllocation {
        +run_on_method()
    }
    
    class PropAccessPrettify {
        +run_on_method()
    }
    
    class MethodCallPrettify {
        +run_on_method()
    }
    
    class ControlFlowStructuring {
        +run_on_method()
        +structural_analysis()
    }
    
    MethodPass <|-- BuildCFG
    MethodPass <|-- RawIR2LLIR
    MethodPass <|-- ReachingDefinitions
    MethodPass <|-- CopyPropagation
    MethodPass <|-- DefUseAnalysis
    MethodPass <|-- LiveVariableAnalysis
    MethodPass <|-- DeadCodeElimination
    MethodPass <|-- PeepholeOptimization
    MethodPass <|-- VariableAllocation
    MethodPass <|-- PropAccessPrettify
    MethodPass <|-- MethodCallPrettify
    MethodPass <|-- ControlFlowStructuring
```

Each pass implements the `run_on_method` method, which takes an `IRMethod` object and performs a specific transformation or analysis on it. The `Decompiler` class orchestrates the application of these passes in the appropriate order.

Sources: [decompile/decompiler.py:8-22](), [decompile/decompiler.py:134-213]()

## Configuration System

The decompiler is highly configurable through the `DecompilerConfig` class, which allows users to specify:

- Input files (abc_file, pandasm_file)
- Output level (RAW_IR, LOW_LEVEL_IR, MEDIUM_LEVEL_IR, HIGH_LEVEL_IR, PSEUDOCODE)
- Decompilation granularity (MODULE, CLASS, METHOD)
- Target class or method to decompile
- Which optimizations to enable and at which IR levels
- Whether to recover control flow structures
- Which control flow recovery algorithm to use
- Whether to rename variables and prettify method calls

This configuration system makes the decompiler flexible and adaptable to different use cases.

Sources: [decompile/decompiler.py:26-65]()

## Control Flow Structuring

A critical part of the decompilation process is control flow structuring, which recovers high-level control structures like if-else statements and loops from the CFG.

```mermaid
flowchart TD
    CFG["Control Flow Graph"] --> Dominators["Find Dominators"]
    Dominators --> PostOrder["Post-order Traversal"]
    PostOrder --> RegionID{"Identify Region"}
    RegionID -->|"Acyclic"| AcyclicTypes["Block, IfThen, IfThenElse"]
    RegionID -->|"Cyclic"| CyclicTypes["SelfLoop, WhileLoop, NaturalLoop"]
    AcyclicTypes --> Reduce["Reduce Region to Single Node"]
    CyclicTypes --> Reduce
    Reduce --> More{"More Regions?"}
    More -->|"Yes"| RegionID
    More -->|"No"| Final["Final Structured Code"]
    
    subgraph "Example If-Then-Else Region"
        direction TB
        B["Block B\n(conditional)"] --> C["Block C\n(if branch)"]
        B --> D["Block D\n(else branch)"]
        C --> E["Block E\n(join point)"]
        D --> E
    end
```

The control flow structuring algorithm uses structural analysis to:

1. Identify patterns in the CFG that correspond to high-level control structures
2. Replace the identified regions with single nodes containing the structured code
3. Repeat until the entire CFG is reduced to a single node

For more details on control flow structuring, see [Control Flow Structuring](#6).

Sources: [docs/how_it_works.md:141-166]()

## Summary

The dayu decompiler architecture employs a progressive transformation approach through multiple IR levels, each bringing the code closer to high-level pseudocode. The key features of this architecture include:

1. A five-stage decompilation pipeline from bytecode to pseudocode
2. A hierarchical IR system with format constraints for analysis
3. Constrained and unconstrained optimization passes
4. Control flow structuring for recovering high-level control structures
5. A flexible configuration system for customizing the decompilation process

This architecture allows for modular development, targeted optimizations, and effective recovery of high-level code structures from low-level bytecode.

Sources: [docs/how_it_works.md:3-177](), [decompile/decompiler.py:25-237]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/imgs/decompiler_workflow.png](docs/imgs/decompiler_workflow.png)

</details>



This document details the five-stage decompilation pipeline used by Dayu to transform Ark Bytecode into human-readable pseudocode. For details on the overall architecture of the decompiler, see [Decompiler Architecture](#2).

## Overview

The decompilation pipeline consists of five distinct stages, each transforming the code into a progressively higher-level representation:

```mermaid
flowchart LR
    bytecode["Ark Bytecode (.abc)"] --> pandasm["Panda Assembly (.txt)"]
    pandasm --> rawir["Stage 1: Raw IR"]
    rawir --> llir["Stage 2: Low-Level IR"]
    llir --> mlir["Stage 3: Mid-Level IR"]
    mlir --> hlir["Stage 4: High-Level IR"]
    hlir --> pseudocode["Stage 5: Pseudocode"]
    
    subgraph "Input Files"
        bytecode
        pandasm
    end
    
    subgraph "Progressive IR Transformations"
        rawir
        llir
        mlir
        hlir
    end
    
    subgraph "Output"
        pseudocode
    end
```

Sources: [docs/how_it_works.md:4-6](), [decompile/decompiler.py:67-131]()

## Stage 1: Bytecode to Raw IR

The first stage parses Panda Assembly, extracts bytecode instructions, and places them into internal structures like `NAddressCode` without performing any analysis or transformation.

```mermaid
flowchart LR
    abc["abc_file"] --> Pandasm2RawIR["Pandasm2RawIR.transform_module()"]
    pandasm["pandasm_file"] --> Pandasm2RawIR
    Pandasm2RawIR --> ir_module["IRModule"]
```

Raw IR serves as the foundation for all subsequent analysis and transformations. The implementation of this stage is handled by the `pandasm_to_rawir()` method in the `Decompiler` class.

Sources: [docs/how_it_works.md:20-29](), [decompile/decompiler.py:134-135]()

## Stage 2: Raw IR to LLIR

The second stage builds the Control Flow Graph (CFG) and lifts Raw IR to Low-Level IR (LLIR), which represents bytecode operations using a standardized set of instructions.

```mermaid
flowchart LR
    method["IRMethod (Raw IR)"] --> BuildCFG["BuildCFG.run_on_method()"]
    BuildCFG --> CFG["Control Flow Graph"]
    CFG --> RawIR2LLIR["RawIR2LLIR.run_on_method()"]
    RawIR2LLIR --> LLIR["IRMethod (LLIR)"]
```

LLIR consists of `NAddressCode` (NAC) instructions of eight types:

| Type | Description | Arguments |
| --- | --- | --- |
| ASSIGN | Assignment statements | Max 3 |
| UNCOND_JUMP | Unconditional jump statements | 1 |
| COND_JUMP | Conditional jump statements | 3 |
| CALL | Function/method call statements | 1+ |
| RETURN | Return statements | 1 |
| UNCOND_THROW | Unconditional throw statements | 1 |
| COND_THROW | Conditional throw statements | 3 |
| UNKNOWN | Non-proper IR code | Varies |

LLIR follows strict format constraints to facilitate analysis, such as limiting most NACs to three arguments and defining specific meanings for each argument position. The implementation is handled by the `rawir_to_llir()` method.

Sources: [docs/how_it_works.md:31-70](), [decompile/decompiler.py:137-140]()

## Stage 3: LLIR to MLIR

The third stage applies constrained data flow analysis to transform LLIR into Medium-Level IR (MLIR), ensuring that IR format constraints are preserved.

```mermaid
flowchart TD
    method["IRMethod (LLIR)"] --> loop{"Until fixed point or max iterations"}
    loop --> ReachDef["ReachingDefinitions"]
    ReachDef --> CopyProp["CopyPropagation (constrained=True)"]
    CopyProp --> DefUse["DefUseAnalysis"]
    DefUse --> LiveVar["LiveVariableAnalysis"]
    LiveVar --> DeadCode["DeadCodeElimination"]
    DeadCode --> DefUse2["DefUseAnalysis"]
    DefUse2 --> LiveVar2["LiveVariableAnalysis"]
    LiveVar2 --> Peephole["PeepholeOptimization (constrained=True)"]
    Peephole --> ExtraPasses["Extra MLIR passes (if configured)"]
    ExtraPasses --> check{"Has method changed?"}
    check -->|"Yes"| loop
    check -->|"No"| MLIR["IRMethod (MLIR)"]
```

The optimization passes in this stage include:
- Reaching Definitions (RD) - Determines which variable definitions reach each program point
- Copy Propagation (CP) - Replaces variables with their defined values when possible
- Def-Use Analysis - Maps variable definitions to their uses
- Live Variable Analysis (LVA) - Identifies which variables are "live" (will be used later)
- Dead Code Elimination (DCE) - Removes instructions whose results are never used
- Peephole Optimization (PO) - Simplifies common code patterns

These passes are applied iteratively until a fixed point is reached (code no longer changes) or until the maximum number of iterations is reached. The implementation is in the `llir_to_mlir()` method.

Sources: [docs/how_it_works.md:72-110](), [decompile/decompiler.py:142-179]()

## Stage 4: MLIR to HLIR

The fourth stage applies unconstrained data flow analysis to transform MLIR into High-Level IR (HLIR). "Unconstrained" means some IR format constraints may be broken, as the focus shifts to producing more readable code.

```mermaid
flowchart TD
    method["IRMethod (MLIR)"] --> ReachDef["ReachingDefinitions"]
    ReachDef --> CopyProp["CopyPropagation (constrained=False)"]
    CopyProp --> DefUse["DefUseAnalysis"]
    DefUse --> LiveVar["LiveVariableAnalysis"]
    LiveVar --> DeadCode["DeadCodeElimination"]
    DeadCode --> DefUse2["DefUseAnalysis"]
    DefUse2 --> LiveVar2["LiveVariableAnalysis"]
    LiveVar2 --> Peephole["PeepholeOptimization (constrained=False)"]
    Peephole --> HLIR["IRMethod (HLIR)"]
```

This stage applies the same analyses as in Stage 3, but with `constrained=False`, allowing for more aggressive optimizations. The implementation is in the `mlir_to_hlir()` method.

Sources: [docs/how_it_works.md:112-139](), [decompile/decompiler.py:181-197]()

## Stage 5: HLIR to Pseudocode

The final stage transforms HLIR into human-readable pseudocode by recovering control flow structures and applying code prettification techniques.

```mermaid
flowchart TD
    method["IRMethod (HLIR)"] --> VarAlloc["VariableAllocation"]
    VarAlloc --> PropAccess["PropAccessPrettify"]
    PropAccess --> MethodCall["MethodCallPrettify"]
    MethodCall --> recover{"Use old algorithm?"}
    recover -->|"Yes"| OldAlgorithm["ControlFlowStructuringOld"]
    recover -->|"No"| NewAlgorithm["ControlFlowStructuring"]
    OldAlgorithm --> Pseudocode["IRMethod (Pseudocode)"]
    NewAlgorithm --> Pseudocode
```

Key transformations in this stage include:
1. **Variable Allocation** - Renames registers to meaningful variable names
2. **Property Access Prettification** - Improves the readability of property accesses
3. **Method Call Prettification** - Improves the readability of method calls
4. **Control Flow Structuring** - Recovers high-level control flow structures like if-else statements and loops

The control flow structuring algorithm uses structural analysis to identify and recover control flow patterns in the CFG. See [Control Flow Structuring](#6) for more details. The implementation is in the `hlir_to_pseudocode()` method.

Sources: [docs/how_it_works.md:141-177](), [decompile/decompiler.py:198-212]()

## Pipeline Implementation in Code

The decompilation pipeline is implemented in the `Decompiler` class, with methods that correspond to each stage:

```mermaid
classDiagram
    class Decompiler {
        +decompile()
        +decompile_module()
        +decompile_class()
        +decompile_method()
        +pandasm_to_rawir()
        +rawir_to_llir()
        +llir_to_mlir()
        +mlir_to_hlir()
        +hlir_to_pseudocode()
        +print_code()
    }
    
    Decompiler ..> DecompilerConfig : "uses"
    
    class DecompilerConfig {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +recover_control_flow_structures
    }
```

The `decompile()` method serves as the main entry point, which then calls the appropriate method based on the decompilation granularity (module, class, or method). Each stage method applies the transformations for that stage and updates the IR level of the decompiled code.

The pipeline can be configured through the `DecompilerConfig` class, which allows customization of various aspects such as:
- Which optimizations to apply at each stage
- Maximum number of optimization iterations
- Whether to use the old or new control flow recovery algorithm
- Output level (which stage to stop at)
- Decompilation granularity (module, class, or method)

For more information about the configuration system, see [Configuration System](#3.2).

Sources: [decompile/decompiler.py:25-237]()

## IR Transformation Example

To illustrate the transformation through the pipeline, consider this simple TypeScript function:

```typescript
function foo() {
    let i = 0
    for (i = 0; i < 5; i++) {
      hilog.info(0x0, 'hello', `world${i}`)
    }
    return i
}
```

As this function progresses through the pipeline:

1. **Raw IR** - Contains direct representation of bytecode instructions
2. **LLIR** - Organizes instructions into a CFG with standardized NAC format
3. **MLIR** - Applies constrained optimizations to simplify code
4. **HLIR** - Applies unconstrained optimizations for better readability
5. **Pseudocode** - Recovers control flow structures and produces readable code

For more details on the IR system itself, see [Intermediate Representation System](#2.2).

Sources: [docs/how_it_works.md:8-18](), [docs/how_it_works.md:24-177]()

---

# Page: Intermediate Representation System

# Intermediate Representation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/ir/basicblock.py](decompile/ir/basicblock.py)
- [decompile/ir/expr.py](decompile/ir/expr.py)
- [decompile/ir/nac.py](decompile/ir/nac.py)
- [decompile/passes/buildcfg.py](decompile/passes/buildcfg.py)
- [decompile/passes/reverse_postorder.py](decompile/passes/reverse_postorder.py)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This document describes the Intermediate Representation (IR) system used by the dayu decompiler. The IR system forms the backbone of the decompilation process, providing a structured representation of code that can be progressively transformed from bytecode to human-readable pseudocode.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1). For details on the Control Flow Graph that operates on this IR, see [Control Flow Graph](#2.3).

## Overview of the IR System

The dayu decompiler uses a multi-level IR system that progressively transforms bytecode into more abstract and readable representations:

```mermaid
flowchart LR
    subgraph "IR Evolution"
        direction LR
        raw["Raw IR"] --> llir["Low-Level IR (LLIR)"]
        llir --> mlir["Mid-Level IR (MLIR)"]
        mlir --> hlir["High-Level IR (HLIR)"]
        hlir --> pseudo["Pseudocode"]
    end
```

Sources: [docs/how_it_works.md:20-140]()

Each IR level represents the code with increasing abstraction, making it progressively closer to high-level code. The core of this IR system is the N-Address Code (NAC), which provides a unified format for representing various types of operations.

## N-Address Code (NAC)

N-Address Code is the fundamental building block of the IR system. It's similar to Three-Address Code but allows more than three addresses for function calls.

### NAC Types

The IR system supports the following types of N-Address Codes:

```mermaid
classDiagram
    class NAddressCodeType {
        <<enum>>
        ASSIGN
        UNCOND_JUMP
        COND_JUMP
        CALL
        RETURN
        UNCOND_THROW
        COND_THROW
        IMPORT
        UNKNOWN
    }
    
    class NAddressCode {
        op: str
        args: List
        type: NAddressCodeType
        label: str
        comment: str
        parent_block: IRBlock
        __str__()
        format_nac_str_with_label()
        erase_from_parent()
        is_relational_operation()
        invert_relational_operation()
    }
    
    NAddressCode --> NAddressCodeType : uses
```

Sources: [decompile/ir/nac.py:1-131]()

Each NAC type represents a specific kind of operation:

| NAC Type | Description | Example Format |
|----------|-------------|----------------|
| ASSIGN | Assignment statements | `x = y op z` or `x = op y` |
| UNCOND_JUMP | Unconditional jumps | `jump L` |
| COND_JUMP | Conditional jumps | `if (x op y) jump L` |
| CALL | Function/method calls | `x = y(z1, z2, ...)` |
| RETURN | Return statements | `return x` |
| UNCOND_THROW | Unconditional throws | `throw x` |
| COND_THROW | Conditional throws | `if (x op y) throw z` |
| IMPORT | Import statements | `import {x} as y from 'z'` |
| UNKNOWN | Other instructions | Varies |

Sources: [decompile/ir/nac.py:4-29](), [docs/how_it_works.md:38-46]()

### Expression Arguments

For more complex expressions, the IR system uses the `ExprArg` class:

```mermaid
classDiagram
    class PandasmInsnArgument {
        type: str
        value: Any
        ref_obj: Optional[Any]
    }
    
    class ExprArg {
        expr_type: str
        op: str
        __str__()
        __hash__()
        get_used_args()
    }
    
    PandasmInsnArgument <|-- ExprArg
```

Sources: [decompile/ir/expr.py:1-42]()

Expression arguments can represent:
- Arithmetic operations (e.g., `(v1 + 1)`)
- Function calls (e.g., `foo(arg1, arg2)`)

Expressions can be nested, allowing for complex expressions like `(v1 + (v2 + 3))`.

Sources: [docs/how_it_works.md:51-58]()

## IR Format Constraints

To ensure consistent analysis, the IR system follows specific format constraints:

1. Each NAC has at most three arguments (with exceptions for `CALL` type)
2. Argument order is meaningful (e.g., first argument in `ASSIGN` is the destination)
3. Arguments are usually wrapped in `PandasmInsnArgument` objects
4. `ExprArg` expressions can be nested but each arithmetic expression has at most one operator and two operands
5. Property accesses are treated as single arguments with reference objects
6. Reference objects aren't nested
7. Each NAC has at most one argument with a reference object

These constraints are maintained during the LLIR and MLIR stages to ensure proper analysis. The HLIR stage may relax some constraints to produce more readable code.

Sources: [docs/how_it_works.md:50-62]()

## Basic Blocks and Control Flow Graph

The IR is organized into basic blocks, represented by the `IRBlock` class:

```mermaid
classDiagram
    class IRBlock {
        insns: List[NAddressCode]
        parent_method: IRMethod
        predecessors: List[IRBlock]
        successors: List[IRBlock]
        label2insn_map: Dict[str, NAddressCode]
        defs: Set
        uses: Set
        insert_insn()
        remove_insn()
        split_block()
        add_predecessor()
        add_successor()
    }
    
    class NAddressCode {
        parent_block: IRBlock
    }
    
    IRBlock "1" -- "*" NAddressCode : contains
    IRBlock "*" -- "*" IRBlock : connects to
```

Sources: [decompile/ir/basicblock.py:1-152]()

A basic block is a sequence of instructions with:
- No branches in, except at the first instruction
- No branches out, except at the last instruction

Basic blocks are connected to form a Control Flow Graph (CFG), which is built by the `BuildCFG` pass:

```mermaid
flowchart TD
    subgraph "CFG Building Process"
        direction TB
        start["Start"] --> identify["Identify Branch Instructions"]
        identify --> split["Split Block at Branch"]
        split --> target["Connect to Branch Target"]
        target --> cleanup["Clean Up CFG Edges"]
        cleanup --> end["End"]
    end
```

Sources: [decompile/passes/buildcfg.py:1-73]()

The CFG building process:
1. Identifies branch instructions (e.g., jumps, returns)
2. Splits blocks at branch points
3. Connects blocks according to control flow
4. Removes invalid edges (e.g., from return blocks)

## IR Transformation Process

The IR transformation process occurs in several stages:

### Raw IR to LLIR

This stage builds the CFG and lifts Raw IR instructions to LLIR format. Each Ark bytecode instruction is translated into one or more NACs of standardized types.

### LLIR to MLIR

In this stage, constrained data flow analyses are applied to simplify the IR while maintaining format constraints. Key analyses include:
- Live variable analysis
- Dead code elimination
- Peephole optimization

### MLIR to HLIR

This stage applies more aggressive optimizations, including:
- Copy propagation
- Additional dead code elimination
- Unconstrained peephole optimization

Format constraints may be relaxed at this stage to produce more readable code.

### HLIR to Pseudocode

The final stage applies:
- Variable allocation (renaming registers to variables)
- Control flow structuring (recovering high-level constructs like loops and conditionals)
- Additional prettification passes

Sources: [docs/how_it_works.md:30-175]()

## Traversal and Analysis

For IR analysis, various traversal strategies are employed, including reverse post-order traversal:

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        run_on_method(method: IRMethod)
    }
    
    class ReversePostorder {
        vis: Set[IRBlock]
        postorder: List[IRBlock]
        run_on_method(method: IRMethod)
        rpo(block: IRBlock)
    }
    
    MethodPass <|-- ReversePostorder
```

Sources: [decompile/passes/reverse_postorder.py:1-25]()

Reverse post-order traversal is particularly useful for data flow analyses as it ensures all predecessors of a block (except in loops) are processed before the block itself.

## Summary

The IR system in dayu provides a flexible and powerful foundation for the decompilation process. Through progressive transformations from Raw IR to Pseudocode, it enables the recovery of high-level code structure from low-level bytecode. The system's carefully designed constraints and transformations balance the needs of automated analysis with the goal of producing human-readable code.

---

# Page: Control Flow Graph

# Control Flow Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/ir/basicblock.py](decompile/ir/basicblock.py)
- [decompile/passes/buildcfg.py](decompile/passes/buildcfg.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/imgs/cfg_cropImage.png](docs/imgs/cfg_cropImage.png)
- [docs/imgs/src_cropImage.png](docs/imgs/src_cropImage.png)

</details>



This document explains the Control Flow Graph (CFG) system in dayu, including its representation, construction, and role in the decompilation pipeline. A control flow graph is a fundamental data structure in the decompiler that represents the flow of execution within a method, serving as the foundation for subsequent analysis and transformation passes.

For information about how CFGs are used in the control flow structuring process, see [Control Flow Structuring](#6).

## What is a Control Flow Graph?

A Control Flow Graph is a directed graph where:
- Nodes (vertices) are basic blocks - sequences of instructions with no branches except at the end
- Edges represent possible control flow between basic blocks

In dayu, the CFG is constructed after parsing the Raw IR and before transforming it into Low-Level IR (LLIR). It represents the program's control flow structure, enabling more sophisticated analysis and transformations in later passes.

```mermaid
flowchart TB
    subgraph "CFG Construction in Decompilation Pipeline"
        bytecode["Ark Bytecode (.abc)"] --> pandasm["Panda Assembly (.txt)"]
        pandasm --> rawir["Raw IR"]
        rawir --> buildcfg["Build CFG"]
        buildcfg --> llir["Low-Level IR"]
        llir --> mlir["Mid-Level IR"]
        mlir --> hlir["High-Level IR"]
        hlir --> pseudocode["Pseudocode"]
    end
    
    classDef highlight fill:#f9f,stroke:#333,stroke-width:2px
    class buildcfg highlight
```

Sources: [docs/how_it_works.md:31-34]()

## CFG Representation

The Control Flow Graph is represented in dayu through the `IRBlock` class and the connections between these blocks.

### IRBlock Class

Each `IRBlock` represents a basic block and contains:
- A list of instructions (`insns`)
- References to predecessor and successor blocks
- Methods for manipulating the block and maintaining CFG relationships

```mermaid
classDiagram
    class IRBlock {
        +List~NAddressCode~ insns
        +List~IRBlock~ predecessors
        +List~IRBlock~ successors
        +Dict label2insn_map
        +Set defs
        +Set uses
        +insert_insn(insn, at)
        +remove_insn(insn)
        +split_block(insn, connect, extra_predecessors)
        +add_predecessor(predecessor)
        +add_successor(successor)
    }
    
    class IRMethod {
        +List~IRBlock~ blocks
        +insert_block(block)
        +remove_block(block)
        +get_insn_by_label(label)
    }
    
    class NAddressCode {
        +type
        +args
        +label
        +parent_block
    }
    
    IRMethod "1" --> "*" IRBlock: contains
    IRBlock "1" --> "*" NAddressCode: contains
    IRBlock --> IRBlock: references
```

Sources: [decompile/ir/basicblock.py:7-14](), [decompile/ir/basicblock.py:116-152]()

## Building the CFG

The `BuildCFG` class implements the construction of the Control Flow Graph. It analyzes the Raw IR instructions and identifies basic blocks based on branch instructions, then connects these blocks according to the control flow.

### The BuildCFG Process

1. Start with all instructions in a single block
2. Identify branch instructions (jumps, returns, throws)
3. Split blocks at branch instructions and their targets
4. Create appropriate connections between blocks based on control flow

```mermaid
flowchart TB
    subgraph "CFG Construction Process"
        start["Start with all instructions\nin one IRBlock"] --> identify["Identify branch instructions"]
        identify --> split["Split block at branch instruction\nand at branch targets"]
        split --> create["Create connections between blocks\nbased on control flow"]
        create --> cleanup["Clean up inappropriate connections\n(e.g., from return instructions)"]
    end
```

Sources: [decompile/passes/buildcfg.py:6-57]()

### Types of Branch Instructions Handled

The `BuildCFG` pass identifies different types of branch instructions:

1. **Unconditional branches** (`jmp`) - Create a block edge to the target label
2. **Conditional branches** (e.g., `jeqz`, `jnez`) - Create block edges to both the target label and the next instruction
3. **Return instructions** (`return*`) - Mark the end of a block with no successors
4. **Throw instructions** (`throw*`) - Currently handled as a block with no successors

```mermaid
flowchart LR
    subgraph "Branch Handling in CFG Construction"
        uncond["Unconditional Branch\n(jmp)"] --> targetblock["Target Block"]
        cond["Conditional Branch\n(jeqz, jnez, etc.)"] --> targetblock
        cond --> fallthrough["Fall-through Block"]
        ret["Return Instruction"] --> none["No Successors"]
        throw["Throw Instruction"] --> none
    end
```

Sources: [decompile/passes/buildcfg.py:59-73]()

### Implementation Details

The `BuildCFG.run_on_method` function operates on an `IRMethod` object, which contains a list of blocks. The algorithm processes each block, identifying branch instructions and creating new blocks and connections as needed.

When a branch instruction is found:

1. The current block is split at the next instruction (if any)
2. The block containing the branch target is also split at the target instruction
3. Appropriate predecessor and successor relationships are established

For example, when processing a conditional branch instruction:

```
block1:
  instr1
  instr2
  jeqz label1  // Conditional branch
  instr3
  instr4
  
block2:
label1:
  instr5
  instr6
```

The CFG construction will transform this into:

```
block1:
  instr1
  instr2
  jeqz label1  // Edges to both block1a and block2a
  
block1a:      // New block created by split
  instr3
  instr4
  
block2a:      // New block created by split at label1
label1:
  instr5
  instr6
```

With edges: block1 → block1a and block1 → block2a

Sources: [decompile/passes/buildcfg.py:11-55]()

## Using the CFG in Decompilation

Once constructed, the CFG becomes a fundamental data structure for many subsequent analysis and transformation passes:

### Data Flow Analysis

The CFG enables various data flow analyses:
- Reaching definitions
- Live variable analysis
- Dead code elimination

These analyses propagate information along the edges of the CFG to identify data dependencies and opportunities for optimization.

### Control Flow Structuring

One of the most important uses of the CFG is in control flow structuring, which recovers high-level control structures like if-else statements and loops from the lower-level jump instructions.

```mermaid
flowchart TD
    subgraph "Control Flow Structuring Using CFG"
        cfg["Control Flow Graph"] --> dominators["Find Dominators"]
        dominators --> post["Post-order Traversal"]
        post --> identify["Identify Regions"]
        identify --> acyclic["Acyclic Regions\n(Block, IfThen, IfThenElse)"]
        identify --> cyclic["Cyclic Regions\n(SelfLoop, WhileLoop, NaturalLoop)"]
        acyclic --> reduce["Reduce Region to Single Node"]
        cyclic --> reduce
        reduce --> more{"More\nRegions?"}
        more -- "Yes" --> identify
        more -- "No" --> structured["Final Structured Code"]
    end
```

Sources: [docs/how_it_works.md:142-165]()

## Example of a Control Flow Graph

Below is an example of what a Control Flow Graph might look like for a simple function with conditional logic:

```mermaid
flowchart TB
    subgraph "Example Control Flow Graph"
        entry["Entry Block\n(initialization)"]
        cond["Conditional Block\n(if condition)"]
        then["Then Block\n(if body)"]
        else["Else Block\n(else body)"]
        exit["Exit Block\n(return statement)"]
        
        entry --> cond
        cond -- "condition true" --> then
        cond -- "condition false" --> else
        then --> exit
        else --> exit
    end
```

## Visualization and Debugging

The dayu decompiler includes functionality to visualize and debug Control Flow Graphs:

- The `write_cfg_to_file` method in the `Decompiler` class allows exporting the CFG to a file
- This can be used via the `--view-cfg` command-line option

```
python -m dayu --view-cfg --decompile-method=<method_name> <file.abc>
```

This visualization capability is particularly useful when debugging the decompilation process or understanding complex control flow structures.

## Summary

Control Flow Graphs are a fundamental data structure in the dayu decompiler, providing the foundation for understanding and transforming program control flow. They are built after Raw IR is created and enable more sophisticated analysis and transformations in later passes, particularly data flow analysis and control flow structuring which recover high-level control structures.

The CFG construction process identifies different types of branch instructions and creates appropriate blocks and connections to represent the program's control flow. Once built, the CFG serves as a critical reference point for many subsequent decompilation phases.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/config.py](decompile/config.py)
- [decompile/decompiler.py](decompile/decompiler.py)

</details>



This page provides an overview of the key components that make up the dayu decompiler system. These components form the essential architecture that enables the transformation of Ark Bytecode into human-readable pseudocode through a series of intermediate representation (IR) stages.

For details about specific components, please see the dedicated pages: [Decompiler Class](#3.1), [Configuration System](#3.2), and [Instruction Lifting](#3.3). For information about the decompilation pipeline as a whole, see [Decompilation Pipeline](#2.1).

## Core Component Overview

The dayu decompiler is built around several key components that work together to perform the bytecode decompilation process:

1. **Decompiler** - The central orchestration class that manages the entire decompilation process
2. **Configuration System** - Controls decompiler behavior and customization options
3. **IR System** - Represents code at different abstraction levels during transformation
4. **Pass Manager** - Organizes and applies transformation and optimization passes
5. **Bytecode Processing** - Handles reading and initial transformation of input files

### Diagram: Core Components Architecture

```mermaid
classDiagram
    class "Decompiler" {
        -DecompilerConfig config
        -IRModule ir_module
        -DecompileOutputLevel decompiled_ir_level
        +decompile()
        +print_code()
    }
    
    class "DecompilerConfig" {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +target_class
        +target_method
        +optimization_settings
    }
    
    class "IRModule" {
        +classes
    }
    
    class "IRClass" {
        +name
        +methods
    }
    
    class "IRMethod" {
        +blocks
        +name
    }
    
    class "IRBlock" {
        +insns
        +predecessors
        +successors
    }
    
    class "MethodPass" {
        <<interface>>
        +run_on_method(IRMethod)
    }
    
    class "Pandasm2RawIR" {
        +transform_module()
    }
    
    "Decompiler" *-- "DecompilerConfig" : configured by
    "Decompiler" o-- "IRModule" : processes
    "IRModule" *-- "IRClass" : contains
    "IRClass" *-- "IRMethod" : contains
    "IRMethod" *-- "IRBlock" : contains
    "Decompiler" --> "MethodPass" : applies
    "Decompiler" --> "Pandasm2RawIR" : uses
```

Sources: [decompile/decompiler.py:25-237](), [decompile/config.py:5-74]()

## The Decompiler Class

The `Decompiler` class serves as the central controller for the entire decompilation process. It takes a configuration object, performs validity checks, and manages the transformation of code through the different IR levels.

Key responsibilities:
- Validating the decompiler configuration
- Orchestrating the transformation pipeline
- Managing the decompilation granularity (method, class, or module)
- Applying optimization passes at appropriate stages
- Generating output based on the specified level

```mermaid
flowchart TD
    subgraph "Decompiler"
        init["initialize with\nDecompilerConfig"]
        check["check_config()"]
        decomp["decompile()"]
        
        decomp_module["decompile_module()"]
        decomp_class["decompile_class()"]
        decomp_method["decompile_method()"]
        
        print_code["print_code()"]
        write_cfg["write_cfg_to_file()"]
        
        init --> check
        check --> decomp
        
        decomp --> decomp_module
        decomp --> decomp_class
        decomp --> decomp_method
        
        decomp_module --> decomp_class
        decomp_class --> decomp_method
        
        decomp_method --> print_code
        decomp_method --> write_cfg
    end
```

Sources: [decompile/decompiler.py:25-96](), [decompile/decompiler.py:214-236]()

## Configuration System

The `DecompilerConfig` class provides a flexible configuration system that controls all aspects of the decompilation process. It establishes default settings and allows for customization through a dictionary-based interface.

Key configuration options include:

| Configuration Option | Purpose | Default |
|----------------------|---------|---------|
| abc_file | Path to the Ark Bytecode file | None |
| pandasm_file | Path to the Panda Assembly file | None |
| granularity | Level of decompilation (method, class, module) | METHOD |
| output_level | Target IR level for output | PSEUDOCODE |
| rename_variables | Whether to rename variables for readability | True |
| recover_control_flow_structures | Whether to reconstruct high-level control flow | True |
| copy_propagation_enabled_levels | IR levels for copy propagation | {HIGH_LEVEL_IR} |
| dead_code_elimination_enabled_levels | IR levels for dead code elimination | {MEDIUM_LEVEL_IR, HIGH_LEVEL_IR} |
| peephole_optimization_enabled_levels | IR levels for peephole optimization | {MEDIUM_LEVEL_IR, HIGH_LEVEL_IR} |

Sources: [decompile/config.py:5-74]()

## Intermediate Representation (IR) System

The IR system in dayu consists of a hierarchy of classes that represent the code structure at various levels of abstraction. The progression through different IR levels allows for incremental refinement of the code representation.

### Diagram: IR Class Hierarchy

```mermaid
classDiagram
    class "IRModule" {
        +classes: List[IRClass]
    }
    
    class "IRClass" {
        +name: string
        +methods: List[IRMethod]
    }
    
    class "IRMethod" {
        +name: string
        +blocks: List[IRBlock]
        +count_insns()
    }
    
    class "IRBlock" {
        +insns: List[NAddressCode]
        +predecessors: List[IRBlock]
        +successors: List[IRBlock]
    }
    
    class "NAddressCode" {
        +type: InsnType
        +args: List[Value]
    }
    
    "IRModule" o-- "IRClass" : contains
    "IRClass" o-- "IRMethod" : contains
    "IRMethod" o-- "IRBlock" : contains
    "IRBlock" o-- "NAddressCode" : contains
```

Sources: [decompile/decompiler.py:4-6]()

## Transformation Pipeline

The core components work together to implement the transformation pipeline that converts Ark Bytecode into progressively higher-level representations. Each transformation stage is managed by the `Decompiler` class and involves specific method passes.

### Diagram: Transformation Flow

```mermaid
flowchart TD
    bytecode["Ark Bytecode (.abc)"] -->|"Pandasm2RawIR.transform_module()"| raw["Raw IR"]
    raw -->|"BuildCFG()\nRawIR2LLIR()"| llir["Low-Level IR"]
    llir -->|"ReachingDefinitions()\nCopyPropagation()\nLiveVariableAnalysis()\nDeadCodeElimination()\nPeepholeOptimization()"| mlir["Mid-Level IR"]
    mlir -->|"ReachingDefinitions()\nCopyPropagation()\nLiveVariableAnalysis()\nDeadCodeElimination()\nPeepholeOptimization()"| hlir["High-Level IR"]
    hlir -->|"VariableAllocation()\nPropAccessPrettify()\nMethodCallPrettify()\nControlFlowStructuring()"| pseudo["Pseudocode"]
```

Key transformation stages:
1. **Pandasm to Raw IR** - Initial conversion of Panda Assembly to raw IR
2. **Raw IR to LLIR** - Building control flow graph and converting to low-level IR
3. **LLIR to MLIR** - Iterative application of constrained optimization passes
4. **MLIR to HLIR** - Application of unconstrained optimization passes
5. **HLIR to Pseudocode** - Final transformations for readability

Sources: [decompile/decompiler.py:134-213]()

## Method Pass System

The method pass system provides a framework for applying transformations to IR methods. Each pass implements the `MethodPass` interface and can be applied to an `IRMethod` through its `run_on_method()` method.

Key passes include:

| Pass Type | Purpose | IR Level |
|-----------|---------|----------|
| BuildCFG | Constructs control flow graph | Raw IR → LLIR |
| RawIR2LLIR | Converts raw IR to low-level IR | Raw IR → LLIR |
| ReachingDefinitions | Data flow analysis | LLIR → MLIR, MLIR → HLIR |
| CopyPropagation | Propagates copies of variables | LLIR → MLIR, MLIR → HLIR |
| LiveVariableAnalysis | Analyzes variable liveness | LLIR → MLIR, MLIR → HLIR |
| DeadCodeElimination | Removes unused code | LLIR → MLIR, MLIR → HLIR |
| PeepholeOptimization | Local optimizations | LLIR → MLIR, MLIR → HLIR |
| VariableAllocation | Allocates named variables | HLIR → Pseudocode |
| PropAccessPrettify | Improves property access syntax | HLIR → Pseudocode |
| MethodCallPrettify | Improves method call syntax | HLIR → Pseudocode |
| ControlFlowStructuring | Recovers control flow structures | HLIR → Pseudocode |

Sources: [decompile/decompiler.py:7-22](), [decompile/decompiler.py:97-130]()

## Integration of Core Components

The core components are tightly integrated to form a complete decompilation pipeline:

1. **Input Processing**: The `Decompiler` uses `Pandasm2RawIR` to convert input files to the initial IR form
2. **Configuration-Driven Flow**: The `DecompilerConfig` determines which transformations are applied and at what levels
3. **Granularity Control**: Based on configuration, decompilation occurs at method, class, or module level
4. **Progressive Refinement**: The IR system transforms through increasingly higher abstraction levels
5. **Pass Application**: Method passes are applied in specific sequences to optimize and transform the code
6. **Output Generation**: The final IR level is converted to the desired output form

### Diagram: Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Decompiler
    participant Config as DecompilerConfig
    participant IR as IR System
    participant Passes as Method Passes
    
    User->>Decompiler: Create with config
    Decompiler->>Config: validate settings
    User->>Decompiler: decompile()
    Decompiler->>IR: initialize IR module
    Decompiler->>IR: apply transformations
    
    loop For each transformation stage
        Decompiler->>Passes: run appropriate passes
        Passes->>IR: modify IR
        IR->>Decompiler: return updated IR
        Decompiler->>Decompiler: update IR level
    end
    
    Decompiler->>User: return decompiled code
    User->>Decompiler: print_code()
    Decompiler->>User: display output
```

Sources: [decompile/decompiler.py:66-96](), [decompile/decompiler.py:232-236]()

## Customization and Extension

The core components of dayu are designed to be extensible and customizable:

1. **Custom Method Passes**: The `DecompilerConfig` allows for adding extra method passes through the `extra_mlir_passes` option
2. **Optimization Control**: The configuration system allows fine-grained control over which optimization passes are enabled at which IR levels
3. **Output Level Selection**: The output level can be selected to stop the decompilation at any stage of the IR transformation
4. **Control Flow Options**: The control flow structure recovery can be configured or disabled entirely
5. **Visualization Support**: The system provides built-in support for visualizing control flow graphs

Sources: [decompile/config.py:25-49](), [decompile/decompiler.py:214-216]()

---

# Page: Decompiler Class

# Decompiler Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)

</details>



The `Decompiler` class is the orchestration core of the dayu decompiler system, responsible for managing the entire decompilation pipeline from Ark Bytecode to human-readable pseudocode. This class integrates multiple transformation stages and optimization passes to progressively convert low-level bytecode into increasingly higher-level representations.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1). For details on configuring the decompiler, see [Configuration System](#3.2).

## Overview and Responsibilities

The `Decompiler` class serves as the central component that:

1. Validates configuration parameters
2. Orchestrates the multi-stage IR transformation process
3. Applies optimization passes at appropriate stages
4. Manages decompilation granularity (module, class, or method level)
5. Provides output functionality for viewing the results

Sources: [decompile/decompiler.py:25-237]()

## Architecture and Relationships

The following diagram illustrates how the `Decompiler` class fits into the overall system architecture and its relationships with other key components:

```mermaid
classDiagram
    class Decompiler {
        -config: DecompilerConfig
        -ir_module: IRModule
        -decompiled_ir_level: DecompileOutputLevel
        +decompile()
        +decompile_module()
        +decompile_class()
        +decompile_method()
        +print_code()
        +write_cfg_to_file()
    }
    
    class DecompilerConfig {
        +abc_file: string
        +pandasm_file: string
        +granularity: DecompileGranularity
        +output_level: DecompileOutputLevel
        +target_class: string
        +target_method: string
        +recover_control_flow_structures: bool
    }
    
    class IRModule {
        +classes: List[IRClass]
    }
    
    class IRClass {
        +name: string
        +methods: List[IRMethod]
    }
    
    class IRMethod {
        +name: string
        +blocks: List[IRBlock]
        +count_insns()
    }
    
    class IRBlock {
        +insns: List[NAddressCode]
        +predecessors: List[IRBlock]
        +successors: List[IRBlock]
    }
    
    class MethodPass {
        <<Interface>>
        +run_on_method(method: IRMethod)
    }
    
    Decompiler --> DecompilerConfig : uses
    Decompiler --> IRModule : transforms
    IRModule --> IRClass : contains
    IRClass --> IRMethod : contains
    IRMethod --> IRBlock : contains
    Decompiler ..> MethodPass : applies
```

Sources: [decompile/decompiler.py:25-30](), [decompile/decompiler.py:66-132]()

## Initialization and Configuration

The `Decompiler` class is initialized with a `DecompilerConfig` object that specifies various parameters for the decompilation process:

```mermaid
sequenceDiagram
    participant Client
    participant Decompiler
    participant Config as DecompilerConfig
    
    Client->>Config: Create configuration
    Client->>Decompiler: __init__(config)
    Decompiler->>Decompiler: check_config()
    
    Note over Decompiler: Validates all configuration<br>parameters are consistent
    
    alt Invalid Configuration
        Decompiler-->>Client: Raise Exception
    end
```

The `check_config` method performs extensive validation to ensure that:
- Input files are specified
- Decompilation granularity is valid
- Target class and method are specified when required
- Output level is valid
- Optimization settings are appropriate for the selected output levels

Sources: [decompile/decompiler.py:26-64]()

## Decompilation Process

The decompilation process is managed by the `decompile` method, which selects the appropriate granularity-specific method based on the configuration:

```mermaid
flowchart TD
    Start["decompile()"] --> ParseInput["pandasm_to_rawir()"]
    ParseInput --> Granularity{"config.granularity?"}
    
    Granularity -->|"MODULE"| DecompileModule["decompile_module()"]
    Granularity -->|"CLASS"| FindClass["Find target class"]
    Granularity -->|"METHOD"| FindMethod["Find target method"]
    
    FindClass --> DecompileClass["decompile_class()"]
    FindMethod --> DecompileMethod["decompile_method()"]
    
    DecompileModule --> ForEachClass["For each class"]
    ForEachClass --> DecompileClass
    
    DecompileClass --> ForEachMethod["For each method"]
    ForEachMethod --> DecompileMethod
    
    DecompileMethod --> IRTransform["Apply IR transformations based on output_level"]
    IRTransform --> ReturnResult["Return transformed IR"]
```

Sources: [decompile/decompiler.py:66-132]()

## Method Decompilation and IR Transformation Pipeline

The `decompile_method` function is the core of the transformation process, applying a sequence of IR transformations based on the desired output level:

| Stage | Input | Output | Main Function | Description |
|-------|-------|--------|---------------|-------------|
| 1 | Pandasm | Raw IR | `pandasm_to_rawir` | Converts Panda Assembly to Raw IR |
| 2 | Raw IR | Low-Level IR | `rawir_to_llir` | Builds CFG and converts to LLIR format |
| 3 | Low-Level IR | Mid-Level IR | `llir_to_mlir` | Applies constrained optimizations with fixed-point iteration |
| 4 | Mid-Level IR | High-Level IR | `mlir_to_hlir` | Applies unconstrained optimizations |
| 5 | High-Level IR | Pseudocode | `hlir_to_pseudocode` | Applies variable allocation and control flow structuring |

At each transformation stage, the decompiler checks if the requested output level has been reached. If so, it stops the transformation process and returns the method.

Sources: [decompile/decompiler.py:96-132](), [decompile/decompiler.py:134-213]()

## Detailed IR Transformation Stages

The following diagram details the specific optimization passes applied at each transformation stage:

```mermaid
flowchart TD
    Start["decompile_method()"] --> RawIR["Raw IR"]
    
    subgraph "rawir_to_llir()"
        BuildCFG["BuildCFG Pass"]
        RawIR2LLIR["RawIR2LLIR Pass"]
    end
    
    RawIR --> BuildCFG --> RawIR2LLIR --> LLIR["Low-Level IR"]
    
    subgraph "llir_to_mlir() - Fixed Point Iteration"
        ReachDef1["ReachingDefinitions"]
        CopyProp1["CopyPropagation (constrained=true)"]
        DefUse1["DefUseAnalysis"]
        LiveVar1["LiveVariableAnalysis"]
        DeadCode1["DeadCodeElimination"]
        Peephole1["PeepholeOptimization (constrained=true)"]
        ExtraPasses1["Extra User-Specified Passes"]
    end
    
    LLIR --> ReachDef1 
    ReachDef1 --> CopyProp1 
    CopyProp1 --> DefUse1 
    DefUse1 --> LiveVar1 
    LiveVar1 --> DeadCode1 
    DeadCode1 --> DefUse1a["DefUseAnalysis (update)"]
    DefUse1a --> LiveVar1a["LiveVariableAnalysis (update)"]
    LiveVar1a --> Peephole1 
    Peephole1 --> ExtraPasses1
    ExtraPasses1 --> CheckChanged["Check if method changed"]
    CheckChanged -->|"Yes (and under max iterations)"| ReachDef1
    CheckChanged -->|"No (or max iterations reached)"| MLIR["Mid-Level IR"]
    
    subgraph "mlir_to_hlir()"
        ReachDef2["ReachingDefinitions"]
        CopyProp2["CopyPropagation (constrained=false)"]
        DefUse2["DefUseAnalysis"]
        LiveVar2["LiveVariableAnalysis"]
        DeadCode2["DeadCodeElimination"]
        DefUse2a["DefUseAnalysis (update)"]
        LiveVar2a["LiveVariableAnalysis (update)"]
        Peephole2["PeepholeOptimization (constrained=false)"]
    end
    
    MLIR --> ReachDef2 --> CopyProp2 --> DefUse2 --> LiveVar2 --> DeadCode2
    DeadCode2 --> DefUse2a --> LiveVar2a --> Peephole2 --> HLIR["High-Level IR"]
    
    subgraph "hlir_to_pseudocode()"
        VarAlloc["VariableAllocation"]
        PropAccess["PropAccessPrettify"]
        MethodCall["MethodCallPrettify"]
        ControlFlow["ControlFlowStructuring"]
    end
    
    HLIR --> VarAlloc --> PropAccess
    PropAccess --> MethodCall --> ControlFlow --> Pseudocode["Pseudocode"]
```

Sources: [decompile/decompiler.py:96-213]()

### Key IR Stages and Optimization Passes

1. **Raw IR to Low-Level IR**:
   - Builds the Control Flow Graph (CFG)
   - Converts Raw IR instructions to Low-Level IR format

2. **Low-Level IR to Mid-Level IR**:
   - Performs constrained optimizations that maintain IR format requirements
   - Uses fixed-point iteration until no more changes occur or max iterations reached
   - Key passes: 
     - Reaching Definitions Analysis
     - Copy Propagation (constrained mode)
     - Def-Use Analysis
     - Live Variable Analysis
     - Dead Code Elimination
     - Peephole Optimization (constrained mode)

3. **Mid-Level IR to High-Level IR**:
   - Performs unconstrained optimizations focused on readability
   - Same passes as MLIR but without format constraints

4. **High-Level IR to Pseudocode**:
   - Allocates variables
   - Prettifies property access and method calls
   - Structures control flow to recover high-level constructs (if-else, loops)

Sources: [decompile/decompiler.py:134-213]()

## Output and Visualization

The `Decompiler` class provides several methods for viewing the decompiled output:

1. **Printing Methods**:
   - `print_code(method)`: Prints either IR or pseudocode based on the current decompiled level
   - `print_ir(method)`: Prints the current IR representation of the method
   - `print_pseudocode(method)`: Prints the pseudocode representation of the method

2. **CFG Visualization**:
   - `write_cfg_to_file(method, output_path, view)`: Generates a visualization of the method's Control Flow Graph

Sources: [decompile/decompiler.py:214-236]()

## Configuration Options Effect on Behavior

The behavior of the `Decompiler` class is highly customizable through various configuration options:

| Configuration Option | Effect on Decompiler Behavior |
|----------------------|------------------------------|
| `output_level` | Determines how far in the transformation pipeline to proceed |
| `granularity` | Controls whether to decompile a module, class, or method |
| `target_class`, `target_method` | Specifies which class/method to decompile when using class/method granularity |
| `copy_propagation_enabled_levels` | Enables/disables copy propagation at MLIR and/or HLIR stages |
| `dead_code_elimination_enabled_levels` | Enables/disables dead code elimination at MLIR and/or HLIR stages |
| `peephole_optimization_enabled_levels` | Enables/disables peephole optimization at MLIR and/or HLIR stages |
| `max_no_mlir_passes_iterations` | Controls the maximum number of fixed-point iterations in MLIR stage |
| `recover_control_flow_structures` | Enables/disables control flow structuring in the pseudocode stage |
| `use_old_control_flow_recovery_algorithm` | Selects between old and new control flow structuring algorithms |
| `rename_variables` | Enables/disables variable renaming in the pseudocode stage |
| `prettify_method_calls` | Enables/disables method call prettification in the pseudocode stage |

Sources: [decompile/decompiler.py:32-64](), [decompile/decompiler.py:142-212]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decompile/config.py](decompile/config.py)

</details>



The Configuration System in dayu provides a flexible framework for controlling all aspects of the decompilation process. It allows users to specify input files, target methods or classes, output levels, and various optimization settings. This page describes the configuration framework and its usage within the dayu decompiler.

For information about the overall Decompiler class that uses this configuration, see [Decompiler Class](#3.1).

## Overview

The Configuration System is centered around the `DecompilerConfig` class which maintains settings that control all phases of decompilation. This class acts as a central repository for user preferences and operational parameters.

```mermaid
classDiagram
    class DecompilerConfig {
        +abc_file
        +pandasm_file
        +granularity
        +target_class
        +target_method
        +output_level
        +max_no_mlir_passes_iterations
        +copy_propagation_enabled_levels
        +dead_code_elimination_enabled_levels
        +peephole_optimization_enabled_levels
        +rename_variables
        +recover_control_flow_structures
        +use_old_control_flow_recovery_algorithm
        +prettify_method_calls
        +extra_mlir_passes
        +view_cfg
        +set_default_config()
        +set_config(config)
    }
    
    class DecompileOutputLevel {
        <<enumeration>>
        RAW_IR
        LOW_LEVEL_IR
        MEDIUM_LEVEL_IR
        HIGH_LEVEL_IR
        PSEUDOCODE
    }
    
    class DecompileGranularity {
        <<enumeration>>
        METHOD
        CLASS
        MODULE
    }
    
    class Decompiler {
        +config
        +decompile()
        +print_code()
    }
    
    DecompilerConfig -- DecompileOutputLevel : "uses"
    DecompilerConfig -- DecompileGranularity : "uses"
    Decompiler --> DecompilerConfig : "uses"
```

Sources: [decompile/config.py:5-74]()

## Configuration Class

The `DecompilerConfig` class is defined in `decompile/config.py` and provides two main methods:

1. `set_default_config()`: Initializes all configuration parameters with sensible defaults
2. `set_config(config)`: Overrides default values with user-specified settings

When instantiating a `DecompilerConfig` object, users can optionally provide a dictionary of configuration parameters. Any parameters not specified in this dictionary will use their default values.

Sources: [decompile/config.py:5-12]()

## Configuration Flow

The configuration system follows this flow pattern within the dayu decompiler:

```mermaid
flowchart TD
    subgraph "User Input"
        abc["ABC File\n(.abc bytecode)"]
        pandasm["Pandasm File\n(.txt assembly)"]
        userSettings["User Settings\n(output level, granularity, etc.)"]
    end
    
    subgraph "Configuration Creation"
        config["DecompilerConfig"]
        defaultConfig["Default Configuration"]
        userConfig["User Configuration"]
        defaultConfig --> config
        userConfig --> config
    end
    
    subgraph "Decompiler Execution"
        decompiler["Decompiler"]
        passes["IR Transformation Passes"]
        outputCode["Decompiled Output"]
    end
    
    abc --> config
    pandasm --> config
    userSettings --> userConfig
    config --> decompiler
    decompiler --> passes
    passes --> outputCode
    
    class config "configures which\npasses to run"
    class passes "controlled by\nconfiguration"
```

Sources: [decompile/config.py:5-74](), [README.md:42-69]()

## Configuration Parameters

The `DecompilerConfig` class manages the following parameters:

### Input/Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `abc_file` | Object | None | The input Ark Bytecode file parsed by `AbcReader` |
| `pandasm_file` | Object | None | The input Panda Assembly file parsed by `PandasmReader` |
| `output_level` | DecompileOutputLevel | PSEUDOCODE | Determines the IR level at which output is generated |
| `granularity` | DecompileGranularity | METHOD | Determines the scope of decompilation |
| `target_class` | String | '' | The class to decompile (used when granularity is CLASS or METHOD) |
| `target_method` | String | '' | The method to decompile (used when granularity is METHOD) |
| `view_cfg` | Boolean | False | Whether to generate and display the control flow graph |

### Optimization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_no_mlir_passes_iterations` | Integer | -1 | Maximum iterations for MLIR passes (-1 means run until fixed point) |
| `copy_propagation_enabled_levels` | Set | {HIGH_LEVEL_IR} | IR levels at which to run copy propagation |
| `dead_code_elimination_enabled_levels` | Set | {MEDIUM_LEVEL_IR, HIGH_LEVEL_IR} | IR levels at which to run dead code elimination |
| `peephole_optimization_enabled_levels` | Set | {MEDIUM_LEVEL_IR, HIGH_LEVEL_IR} | IR levels at which to run peephole optimizations |
| `extra_mlir_passes` | List | [] | Additional optimization passes to run after built-in passes |

### Code Transformation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rename_variables` | Boolean | True | Whether to rename variables for readability |
| `recover_control_flow_structures` | Boolean | True | Whether to recover high-level control flow structures |
| `use_old_control_flow_recovery_algorithm` | Boolean | False | Whether to use the legacy control flow recovery algorithm |
| `prettify_method_calls` | Boolean | True | Whether to clean up method calls (remove convention arguments) |

Sources: [decompile/config.py:12-73]()

## Output Levels

The `DecompileOutputLevel` enum defines the five stages of intermediate representation in the decompilation pipeline:

```mermaid
flowchart LR
    subgraph "DecompileOutputLevel"
        direction LR
        raw["RAW_IR"] --> ll["LOW_LEVEL_IR"] 
        ll --> ml["MEDIUM_LEVEL_IR"] 
        ml --> hl["HIGH_LEVEL_IR"] 
        hl --> ps["PSEUDOCODE"]
    end
    
    config["DecompilerConfig.output_level"] --"selects"--> DecompileOutputLevel
```

| Level | Description |
|-------|-------------|
| `RAW_IR` | The initial IR created directly from lifting bytecode instructions |
| `LOW_LEVEL_IR` | IR after building the control flow graph and initial transformations |
| `MEDIUM_LEVEL_IR` | IR after constrained optimizations are applied |
| `HIGH_LEVEL_IR` | IR after unconstrained optimizations are applied |
| `PSEUDOCODE` | Final human-readable code output |

The `output_level` parameter determines at which stage the decompilation process stops and outputs code.

Sources: [decompile/config.py:76-81]()

## Granularity Settings

The `DecompileGranularity` enum defines the scope of decompilation:

| Granularity | Description |
|-------------|-------------|
| `METHOD` | Decompile a single method specified by `target_class` and `target_method` |
| `CLASS` | Decompile all methods in the class specified by `target_class` |
| `MODULE` | Decompile the entire module (all classes and methods) |

Sources: [decompile/config.py:84-87]()

## Configuration Impact on Decompilation Pipeline

The following diagram shows how different configuration parameters affect different parts of the decompilation pipeline:

```mermaid
flowchart TD
    cfg["DecompilerConfig"]
    
    subgraph "Input Selection"
        abc["abc_file"]
        pa["pandasm_file"]
    end
    
    subgraph "Scope Selection"
        gran["granularity"]
        tc["target_class"]
        tm["target_method"]
    end
    
    subgraph "IR Transformation Pipeline"
        raw["Raw IR"]
        llir["Low-Level IR"]
        mlir["Mid-Level IR"]
        hlir["High-Level IR"]
        pcode["Pseudocode"]
        
        raw --> llir
        llir --> mlir
        mlir --> hlir
        hlir --> pcode
    end
    
    subgraph "Optimization Controls"
        maxiter["max_no_mlir_passes_iterations"]
        cplvl["copy_propagation_enabled_levels"]
        dclvl["dead_code_elimination_enabled_levels"]
        polv["peephole_optimization_enabled_levels"]
        extra["extra_mlir_passes"]
    end
    
    subgraph "Code Quality Controls"
        rename["rename_variables"]
        recov["recover_control_flow_structures"]
        legacy["use_old_control_flow_recovery_algorithm"]
        pretty["prettify_method_calls"]
    end
    
    cfg --> Input Selection
    cfg --> Scope Selection
    cfg --> IR Transformation Pipeline
    cfg --> Optimization Controls
    cfg --> Code Quality Controls
    
    Input Selection --> raw
    Scope Selection --> raw
    
    Optimization Controls --> mlir
    Optimization Controls --> hlir
    
    Code Quality Controls --> pcode
```

Sources: [decompile/config.py:12-73]()

## Usage Examples

### Basic Configuration

Here's an example of creating a basic configuration for method-level decompilation:

```python
from ark.abcreader import AbcReader
from decompile.config import DecompilerConfig, DecompileGranularity, DecompileOutputLevel
from pandasm.reader import PandasmReader

# Load input files
abc_file = AbcReader.from_file('path/to/file.abc')
pandasm_file = PandasmReader.from_file('path/to/file.abc.txt')

# Create configuration
config = DecompilerConfig({
    'abc': abc_file,
    'pandasm': pandasm_file,
    'output_level': DecompileOutputLevel.PSEUDOCODE,
    'granularity': DecompileGranularity.METHOD,
    'class': 'com.example.MyClass',
    'method': 'myMethod'
})
```

Sources: [README.md:42-69]()

### Advanced Configuration

This example shows how to customize optimization settings:

```python
config = DecompilerConfig({
    'abc': abc_file,
    'pandasm': pandasm_file,
    'output_level': DecompileOutputLevel.HIGH_LEVEL_IR,
    'max_no_mlir_passes_iterations': 3,  # Limit optimization iterations
    'copy_propagation_enabled_levels': {
        DecompileOutputLevel.MEDIUM_LEVEL_IR, 
        DecompileOutputLevel.HIGH_LEVEL_IR
    },
    'recover_control_flow_structures': True,
    'prettify_method_calls': True
})
```

Sources: [decompile/config.py:46-73]()

## Configuration in CLI vs. API

The dayu decompiler can be used both through its command-line interface and programmatically as a Python API. The configuration system bridges these two usage patterns:

```mermaid
flowchart TD
    subgraph "CLI Interface"
        cli["main.py"]
        args["Command Line Arguments"]
        args --"-abc, -pa, -O, etc."--> cli
    end
    
    subgraph "Python API"
        api["Python Code"]
        dict["Configuration Dictionary"]
        api --> dict
    end
    
    subgraph "Configuration System"
        config["DecompilerConfig"]
    end
    
    subgraph "Decompiler Core"
        decompiler["Decompiler Class"]
        method["Decompiled Method"]
        output["Output Code"]
    end
    
    cli --"converts to config"--> config
    dict --"passed to constructor"--> config
    config --> decompiler
    decompiler --"decompile()"--> method
    decompiler --"print_code()"--> output
```

Sources: [README.md:14-36](), [README.md:42-69]()

## Key Implementation Details

- The configuration system uses Python's dictionary-based parameter passing for flexibility.
- Default values are set for all parameters, making minimal configuration possible.
- Enums are used for parameters with discrete sets of options (output levels, granularity).
- Sets and collections are used for parameters that apply to multiple IR levels.
- Configuration is immutable after the `Decompiler` class is instantiated.

Sources: [decompile/config.py:5-74]()

## Best Practices

1. For exploring decompilation results, start with the default settings (PSEUDOCODE output level).
2. For debugging decompilation issues, try earlier output levels like LOW_LEVEL_IR or MEDIUM_LEVEL_IR.
3. When decompiling large codebases, start with METHOD granularity before moving to CLASS or MODULE.
4. Disable control flow structure recovery if you encounter problems with complex control flow.
5. The optimization settings are fine-tuned for average cases; adjust only if you understand the implications.

Sources: [README.md:134-151]()

---

# Page: Instruction Lifting

# Instruction Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/ir/insn_lifter.py](decompile/ir/insn_lifter.py)
- [decompile/isa.json](decompile/isa.json)
- [pandasm/insn.py](pandasm/insn.py)

</details>



## Purpose and Scope

Instruction lifting is the foundational process in the dayu decompiler that transforms Ark bytecode instructions into the decompiler's intermediate representation (IR). It is the critical first step that bridges the gap between machine-oriented bytecode and a representation more amenable to analysis and transformation.

This document describes the instruction lifting mechanism, focusing specifically on how the system translates low-level bytecode operations to the Raw IR level. For information about the subsequent transformations of this IR, see [Intermediate Representation System](#2.2) and [IR Transformation Stages](#4).

Sources: [decompile/ir/insn_lifter.py:6-11]()

## Architecture and Process Flow

Instruction lifting occurs at the beginning of the decompilation pipeline, immediately after the bytecode or Panda assembly has been parsed. Each bytecode instruction is "lifted" into one or more IR instructions that capture the same semantics but in a form more suitable for analysis.

```mermaid
flowchart TD
    bytecode["Ark Bytecode (.abc)"] --> pandasm["Panda Assembly (.txt)"]
    pandasm --> lifting["Instruction Lifting"]
    lifting --> raw_ir["Raw IR"]
    
    subgraph "Instruction Lifting Process"
        direction LR
        step1["Read instruction"] --> step2["Look up lifter method"]
        step2 --> step3["Apply lifter method"]
        step3 --> step4["Generate IR instruction(s)"]
    end
    
    lifting --- step1
```

Sources: [decompile/ir/insn_lifter.py:6-517]()

## The InsnLifter Class

The heart of instruction lifting is the `InsnLifter` class, which contains static methods for each supported bytecode instruction mnemonic. Each lifter method has the responsibility of generating the appropriate IR instruction(s) for a specific bytecode operation.

```mermaid
classDiagram
    class InsnLifter {
        <<static methods>>
        +ldundefined(insn, builder)
        +ldnull(insn, builder)
        +ldtrue(insn, builder)
        +...()
        +jeqz(insn, builder)
        +jnez(insn, builder)
        +return_(insn, builder)
        +...()
    }
    
    class IRBuilder {
        +create_assign()
        +create_assign_rhs_bop()
        +create_assign_rhs_uop()
        +create_call()
        +create_uncond_jump()
        +create_cond_jump()
        +create_return()
        +...()
    }
    
    class NAddressCode {
        +type
        +args
        +label
        +parent_block
    }
    
    class PandasmInsnArgument {
        +type
        +value
        +ref_obj
        +set_ref_obj()
        +get_next_reg()
        +is_verbatim_type()
    }
    
    InsnLifter ..> IRBuilder : uses
    InsnLifter ..> NAddressCode : processes
    NAddressCode *-- PandasmInsnArgument : contains
```

Sources: [decompile/ir/insn_lifter.py:6-517](), [pandasm/insn.py:63-134]()

## Instruction Mapping

The system maps bytecode instruction mnemonics to the corresponding `InsnLifter` methods automatically. This mapping enables the decompiler to select the appropriate lifter for each instruction encountered during decompilation.

### Instruction Categories

The instructions handled by the lifter can be classified into several categories:

| Category | Description | Examples |
|----------|-------------|----------|
| Constants | Loading constant values | `ldundefined`, `ldnull`, `ldtrue`, `ldfalse` |
| Object Operations | Creating and manipulating objects | `createemptyobject`, `createobjectwithbuffer` |
| Arithmetic | Numeric operations | `add2`, `sub2`, `mul2`, `div2` |
| Comparison | Value comparisons | `eq`, `noteq`, `less`, `greater` |
| Control Flow | Program flow control | `jmp`, `jeqz`, `jnez`, `return` |
| Function Calls | Function invocation | `callarg0`, `callthis0`, `callthisrange` |
| Variable Access | Accessing variables | `lda`, `sta`, `ldlexvar`, `stlexvar` |
| Object Property | Property access | `ldobjbyname`, `stobjbyname` |
| Type Operations | Type-related operations | `typeof`, `instanceof`, `tonumber` |
| Special Features | Language-specific features | `asyncfunctionenter`, `resumegenerator` |

Sources: [decompile/ir/insn_lifter.py:12-517](), [decompile/isa.json:1-583]()

## Instruction Lifting Process

Each instruction lifter follows a pattern where it translates a bytecode instruction into one or more IR operations. The process can be illustrated with the following examples:

### Example 1: Simple Assignment

For simple constant loading operations:

```mermaid
flowchart LR
    ldtrue["ldtrue"] --> IRCreate["create_assign(true)"]
    IRCreate --> IRAssign["acc = true"]
```

Sources: [decompile/ir/insn_lifter.py:20-22]()

### Example 2: Binary Operations

For binary operations like addition:

```mermaid
flowchart LR
    add2["add2 v3"] --> IRCreate["create_assign_rhs_bop(v3, acc, '+')"]
    IRCreate --> IRAssign["acc = v3 + acc"]
```

Sources: [decompile/ir/insn_lifter.py:102-104]()

### Example 3: Control Flow

For conditional jumps:

```mermaid
flowchart LR
    jeqz["jeqz acc, label_1"] --> IRCreate["create_cond_jump(acc, zero, '==', label_1)"]
    IRCreate --> IRJump["if acc == 0 goto label_1"]
```

Sources: [decompile/ir/insn_lifter.py:377-379]()

## Argument Handling

Instruction arguments in the bytecode are represented as `PandasmInsnArgument` objects, which encapsulate:

1. Argument type (e.g., register, immediate, string)
2. Argument value
3. Reference object (for field access)

The lifter methods interpret these arguments in the context of the specific instruction to generate the appropriate IR operations.

```mermaid
flowchart LR
    subgraph "Argument Types"
        acc["acc (accumulator)"]
        reg["reg (register)"]
        imm["imm (immediate)"]
        str["str (string)"]
        label["label (code target)"]
        field["field (object property)"]
        func["func (function)"]
    end
    
    subgraph "IR Builder Operations"
        create_assign["create_assign()"]
        create_assign_bop["create_assign_rhs_bop()"]
        create_call["create_call()"]
        create_jump["create_uncond_jump()"]
        create_cond["create_cond_jump()"]
    end
    
    arg["Bytecode Instruction Argument"] --> Normalization["Argument Normalization"]
    Normalization --> ProcessedArg["Processed IR Argument"]
    ProcessedArg --> IRGen["IR Generation"]
```

Sources: [pandasm/insn.py:63-134](), [decompile/ir/insn_lifter.py:12-517]()

## Special Handling Cases

Some instructions require special handling due to their complexity or the need to simulate runtime behavior:

### Lexical Environment Handling

JavaScript-like languages use lexical environments for variable scoping. The instruction lifter simulates these environments:

```mermaid
flowchart LR
    newlexenv["newlexenv 0x3"] --> CreateArray["Create array with undefined values"]
    CreateArray --> AssignLexenv["Assign to lexenv_X"]
    AssignLexenv --> TrackLevel["Track current lexenv level"]
```

Sources: [decompile/ir/insn_lifter.py:85-100]()

### Object Creation

For object creation with properties:

```mermaid
flowchart LR
    createobj["createobjectwithbuffer { ... }"] --> ParseBuffer["Parse property buffer"]
    ParseBuffer --> ExtractKeyValues["Extract keys and values"]
    ExtractKeyValues --> CreateObjDict["Create object dictionary"]
    CreateObjDict --> AssignToAcc["Assign to accumulator"]
```

Sources: [decompile/ir/insn_lifter.py:32-72]()

### Function Calls with This

Method calls need special handling to include the 'this' context:

```mermaid
flowchart LR
    callthis["callthis2 v3, v4, v5"] --> CollectArgs["Collect function arguments"]
    CollectArgs --> AddSpecialArgs["Add FunctionObject, NewTarget"]
    AddSpecialArgs --> CreateCall["Create call operation"]
```

Sources: [decompile/ir/insn_lifter.py:260-266]()

## Instruction Metadata

The instruction lifting process relies on metadata about each instruction stored in `isa.json`, which includes:

- Opcodes
- Number of arguments
- Argument types
- Read/write flags for each argument

This metadata enables the decompiler to correctly interpret the bytecode instructions and generate the appropriate IR.

```mermaid
flowchart LR
    ISADef["isa.json definitions"] --> Lookup["Instruction lookup"]
    Lookup --> ArgNormalize["Argument normalization"]
    ArgNormalize --> SelectLifter["Select appropriate lifter"]
    SelectLifter --> GenerateIR["Generate IR instructions"]
```

Sources: [decompile/isa.json:1-583]()

## Integration with the Decompilation Pipeline

The instruction lifting stage is the first transformation in the decompilation pipeline. Its output, the Raw IR, undergoes further transformations to produce the final pseudocode:

```mermaid
flowchart LR
    Bytecode["Ark Bytecode"] --> PandaAsm["Panda Assembly"]
    PandaAsm --> InsnLift["Instruction Lifting"]
    InsnLift --> RawIR["Raw IR"]
    RawIR --> CFGBuild["CFG Building"]
    CFGBuild --> LLIR["Low-Level IR"]
    LLIR --> MLIR["Mid-Level IR"]
    MLIR --> HLIR["High-Level IR"]
    HLIR --> Pseudocode["Pseudocode"]
    
    style InsnLift fill:#ddd,stroke:#333,stroke-width:2px
```

Sources: [decompile/ir/insn_lifter.py:6-517]()

## Summary

Instruction lifting is the critical first step in the dayu decompilation process. It transforms the low-level Ark bytecode instructions into a structured intermediate representation that serves as the foundation for all subsequent analysis and transformation phases. The `InsnLifter` class implements this transformation through a collection of specialized methods that handle each bytecode instruction type, producing IR that captures the semantics of the original code in a form more amenable to further processing.

---

# Page: IR Transformation Stages

# IR Transformation Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This page provides an overview of the different Intermediate Representation (IR) stages in the dayu decompiler and the transformations that occur between them. For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1). For specific details about the IR system itself, see [Intermediate Representation System](#2.2).

The dayu decompiler works by progressively transforming Ark Bytecode through a series of increasingly higher-level intermediate representations, with each stage bringing the code closer to human-readable pseudocode.

## Overview of IR Transformation Stages

```mermaid
flowchart LR
    bytecode["Ark Bytecode/Panda Assembly"]
    raw["Raw IR"]
    llir["Low-Level IR (LLIR)"]
    mlir["Mid-Level IR (MLIR)"]
    hlir["High-Level IR (HLIR)"]
    pseudo["Pseudocode"]
    
    bytecode --> |"Stage 1: Parse and structure"| raw
    raw --> |"Stage 2: Build CFG, lift instructions"| llir
    llir --> |"Stage 3: Constrained optimization"| mlir
    mlir --> |"Stage 4: Unconstrained optimization"| hlir
    hlir --> |"Stage 5: Variable allocation, control flow structuring"| pseudo
```

Sources: docs/how_it_works.md:4-6, docs/how_it_works.md:20-177

## Stage 1: Bytecode to Raw IR

The first stage of the transformation process parses Panda Assembly, extracts bytecode instructions, and organizes them into dayu's internal data structures. Each bytecode instruction is represented as an `NAddressCode` object, which serves as the foundation for all subsequent analyses and transformations.

In this stage, the system:
1. Parses the bytecode or Panda Assembly input
2. Extracts individual instructions
3. Creates corresponding internal representations
4. Preserves the original sequence and structure

Raw IR closely mirrors the original bytecode, with minimal abstractions or optimizations applied.

Sources: docs/how_it_works.md:20-29

## Stage 2: Raw IR to LLIR

```mermaid
flowchart TD
    subgraph "Raw IR to LLIR"
        rawir["Raw IR instructions"] --> cfg["Build Control Flow Graph (CFG)"]
        cfg --> lift["Lift Raw IR instructions to LLIR"]
        lift --> format["Apply IR format constraints"]
    end
```

The second stage builds the Control Flow Graph (CFG) based on Raw IR and lifts the instructions to Low-Level IR (LLIR). LLIR represents bytecode operations with a standardized set of IR instructions, using the `NAddressCode` (NAC) format. This unified representation facilitates further analysis and transformation.

Key aspects of this stage:

1. **Lifting process**: Each Raw IR instruction is translated to one or more LLIR instructions through a dedicated lifter method for each Ark opcode. The lifter determines:
   - The appropriate NAC type (e.g., ASSIGN, CALL, JUMP)
   - The required arguments for each instruction

2. **NAC types**:
   - ASSIGN: assignment statements (max 3 args)
   - UNCOND_JUMP: unconditional jump statements (1 arg)
   - COND_JUMP: conditional jump statements (3 args)
   - CALL: function/method call statements (at least 1 arg)
   - RETURN: return statements (1 arg)
   - UNCOND_THROW: unconditional throw statements (1 arg)
   - COND_THROW: conditional throw statements (3 args)
   - UNKNOWN: used for "improper" IR

3. **IR format constraints**: LLIR follows strict formatting rules to ensure consistent representation and facilitate analysis:
   - Most NACs allow a maximum of three arguments (except CALL)
   - Argument order is significant and position-dependent
   - Arguments are wrapped in `PandasmInsnArgument` objects with specific types
   - Expression arguments (`ExprArg`) can contain nested expressions
   - Property accesses are treated as single arguments with reference objects
   - Reference objects are not nested

Sources: docs/how_it_works.md:31-70

## Stage 3: LLIR to MLIR

```mermaid
flowchart TD
    subgraph "LLIR to MLIR (Constrained Optimization)"
        llir["LLIR"] --> lva["Live Variable Analysis (LVA)"]
        lva --> dce["Dead Code Elimination (DCE)"]
        dce --> po["Peephole Optimization (PO)"]
        po --> check{"Changes made?"}
        check -->|"Yes"| lva
        check -->|"No"| mlir["MLIR"]
    end
```

The third stage transforms LLIR into Mid-Level IR (MLIR) through constrained data flow analysis and optimization. "Constrained" here means that the optimizations carefully maintain the IR format constraints established in Stage 2, ensuring the output can be used as input to other analyses.

Key optimization passes in this stage:

1. **Live Variable Analysis (LVA)**:
   - Determines which variables are "live" (still needed) after each program point
   - Identifies variables that are no longer used (dead variables)

2. **Dead Code Elimination (DCE)**:
   - Removes instructions whose results are never used
   - Eliminates redundant or overwritten assignments
   - Relies on LVA to identify candidates for removal

3. **Peephole Optimization (PO)**:
   - Identifies and rewrites specific instruction patterns with more concise equivalents
   - Eliminates redundant assignments like `a = b` followed by `b = a`

These optimizations are applied iteratively until no further changes occur, gradually simplifying the IR while preserving its semantic meaning.

Sources: docs/how_it_works.md:72-110

## Stage 4: MLIR to HLIR

```mermaid
flowchart TD
    subgraph "MLIR to HLIR (Unconstrained Optimization)"
        mlir["MLIR"] --> cp["Copy Propagation (CP)"]
        cp --> dce["Dead Code Elimination (DCE)"]
        dce --> po["Peephole Optimization (PO)"]
        po --> hlir["HLIR"]
    end
```

The fourth stage transforms MLIR into High-Level IR (HLIR) through unconstrained data flow analysis. Unlike Stage 3, this stage may break some IR format constraints, as the output is prioritized for readability rather than being used as input for additional IR-level analyses.

The primary optimization in this stage is:

1. **Copy Propagation (CP)**:
   - Replaces variable uses with their defined values
   - For example, transforms:
     ```
     v1 = acc
     acc = v1 + 1
     ```
     into:
     ```
     v1 = acc
     acc = acc + 1
     ```
   - Often creates opportunities for subsequent DCE

2. **Dead Code Elimination (DCE)**:
   - Follows Copy Propagation to remove now-redundant assignments
   - Further simplifies the IR structure

3. **Unconstrained Peephole Optimization**:
   - Similar to Stage 3, but without the constraint preservation requirements
   - Can perform more aggressive pattern-based optimizations

The result of this stage is HLIR, which is significantly closer to high-level code than previous representations, though still lacking structured control flow.

Sources: docs/how_it_works.md:112-139

## Stage 5: HLIR to Pseudocode

```mermaid
flowchart TD
    subgraph "HLIR to Pseudocode"
        hlir["HLIR"] --> varalloc["Variable Allocation"]
        varalloc --> sa["Structural Analysis"]
        sa --> match["Match Control Flow Patterns"]
        match --> reduce["Reduce Regions"]
        reduce --> check{"Single Region?"}
        check -->|"No"| match
        check -->|"Yes"| pretty["Code Prettification"]
        pretty --> pseudo["Pseudocode"]
    end
```

The final transformation stage converts HLIR to human-readable pseudocode. This stage focuses on two major aspects:

1. **Variable Allocation**:
   - Renames register references to meaningful variable names
   - Makes the code more readable for humans

2. **Control Flow Structuring**:
   - Recovers high-level control flow structures (if-else, loops) from the CFG
   - Uses structural analysis to identify patterns in the graph
   - Supports various region types:
     - Acyclic regions: sequential blocks, if-then, if-else-then
     - Cyclic regions: self loops, while loops, natural loops
   - Process:
     1. Match patterns in the CFG to identify regions
     2. Rewrite the matched region with appropriate control flow constructs
     3. Reduce (merge) the region into a single block
     4. Repeat until the entire function is reduced to a single block

3. **Code Prettification**:
   - Improves readability with consistent formatting
   - Simplifies common patterns for better human comprehension

The output of this stage is the final pseudocode, which aims to be as close as possible to what a human programmer might have written.

Sources: docs/how_it_works.md:141-177

## IR Transformation Components and Relationships

```mermaid
classDiagram
    class IRMethod {
        +blocks: List~IRBlock~
        +transform()
    }
    
    class IRBlock {
        +insns: List~NAddressCode~
        +predecessors: List~IRBlock~
        +successors: List~IRBlock~
    }
    
    class NAddressCode {
        +type: Enum
        +args: List~Argument~
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method(IRMethod)
    }
    
    class CopyPropagation {
        +run_on_method(IRMethod)
    }
    
    class DeadCodeElimination {
        +run_on_method(IRMethod)
    }
    
    class LiveVarAnalysis {
        +run_on_method(IRMethod)
    }
    
    class PeepholeOptimization {
        +run_on_method(IRMethod)
    }
    
    class ControlFlowStructuring {
        +run_on_method(IRMethod)
        +structural_analysis()
    }
    
    class VariableAllocation {
        +run_on_method(IRMethod)
    }
    
    IRMethod "1" --> "*" IRBlock: contains
    IRBlock "1" --> "*" NAddressCode: contains
    
    MethodPass <|-- CopyPropagation
    MethodPass <|-- DeadCodeElimination
    MethodPass <|-- LiveVarAnalysis
    MethodPass <|-- PeepholeOptimization
    MethodPass <|-- ControlFlowStructuring
    MethodPass <|-- VariableAllocation
    
    MethodPass --> IRMethod: operates on
```

Sources: docs/how_it_works.md:37-47, docs/how_it_works.md:72-177

## Example Transformation

To illustrate the IR transformation process, consider how a simple TypeScript function evolves through each stage:

```typescript
function foo() {
    let i = 0
    for (i = 0; i < 5; i++) {
      hilog.info(0x0, 'hello', `world${i}`)
    }
    return i
}
```

| IR Stage | Characteristics |
|----------|-----------------|
| Raw IR | Direct representation of bytecode instructions with minimal structuring |
| LLIR | Standardized NAC format with explicit control flow jumps and conditional branches |
| MLIR | Simplified code with redundant instructions removed through constrained optimization |
| HLIR | Further optimized code through copy propagation and unconstrained optimization |
| Pseudocode | Structured control flow with readable variable names and high-level constructs |

The progressive transformation through these stages gradually turns low-level bytecode into human-readable code, with each stage bringing the representation closer to the original source code.

Sources: docs/how_it_works.md:8-177

## Relationship to Other Decompiler Components

The IR transformation stages form the core of the dayu decompilation pipeline, but they interact with several other key components:

```mermaid
flowchart TD
    abcread["AbcReader"] --> rawir["Raw IR"]
    pandasmread["PandasmReader"] --> rawir
    
    rawir --> llir["LLIR"]
    llir --> mlir["MLIR"]
    mlir --> hlir["HLIR"]
    hlir --> pseudo["Pseudocode"]
    
    config["DecompilerConfig"] --> |"controls"| trans["Transformation Process"]
    trans --> rawir
    trans --> llir
    trans --> mlir
    trans --> hlir
    trans --> pseudo
    
    lifters["InsnLifters"] --> |"used in"| rawir
    lifters --> |"used in"| llir
    
    analysis["Data Flow Analysis"] --> |"applied in"| llir
    analysis --> |"applied in"| mlir
    analysis --> |"applied in"| hlir
    
    cfg["Control Flow Graph"] --> |"built in"| llir
    cfg --> |"structured in"| hlir
```

Sources: docs/how_it_works.md:4-177

For more information on specific aspects of the IR transformation process, see:
- [Raw IR to LLIR](#4.1)
- [LLIR to MLIR](#4.2)
- [MLIR to HLIR](#4.3)
- [HLIR to Pseudocode](#4.4)
- [Data Flow Analysis](#5.1)
- [Control Flow Structuring](#6)

---

# Page: Raw IR to LLIR

# Raw IR to LLIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/imgs/llir_example.png](docs/imgs/llir_example.png)

</details>



This page documents the second stage of the dayu decompiler pipeline: transforming Raw IR (Intermediate Representation) to LLIR (Low-Level IR). This transformation is a critical step that builds the Control Flow Graph (CFG) and standardizes bytecode operations into a more analyzable format. For information about subsequent transformations, see [LLIR to MLIR](#4.2).

## Purpose and Overview

The Raw IR to LLIR transformation serves three primary purposes:

1. Build the Control Flow Graph (CFG) based on Raw IR instructions
2. Standardize bytecode operations into a restricted set of instruction types
3. Establish a uniform representation that facilitates analysis and optimization

This lifting process translates lower-level bytecode instructions into higher-level constructs while maintaining precise semantics.

Sources: [docs/how_it_works.md:31-34]()

## Transformation Process

```mermaid
flowchart LR
    subgraph "Raw IR"
        raw["Bytecode Instructions in
        Internal Structures"]
    end
    
    subgraph "Transformation"
        cfg["Build CFG"]
        lift["Instruction Lifting"]
    end
    
    subgraph "LLIR"
        nac["Standardized NAddressCode
        Instructions"]
    end
    
    raw --> cfg
    cfg --> lift
    lift --> nac
```

The transformation consists of two main steps:

1. **CFG Construction**: Analyzing control flow instructions in Raw IR to build the program's control flow graph
2. **Instruction Lifting**: Translating each Raw IR instruction into one or more LLIR instructions

Sources: [docs/how_it_works.md:31-35]()

## Control Flow Graph Construction

The Control Flow Graph (CFG) is built by analyzing jump and branch instructions in the Raw IR. Each basic block in the CFG contains a sequence of instructions without internal jumps or branches.

```mermaid
flowchart TD
    subgraph "CFG Construction"
        start["Identify Entry Point"]
        blocks["Create Basic Blocks"]
        edges["Connect Blocks with Edges"]
        finish["Finalize CFG"]
    end
    
    start --> blocks
    blocks --> edges
    edges --> finish
    
    subgraph "Result"
        direction TB
        BB1["Basic Block 1"] --> BB2["Basic Block 2"]
        BB1 --> BB3["Basic Block 3"]
        BB2 --> BB4["Basic Block 4"]
        BB3 --> BB4
    end
    
    finish --> Result
```

The CFG construction is essential for subsequent analysis and understanding the program's execution paths.

Sources: [docs/how_it_works.md:32]()

## Instruction Lifting Process

Each Raw IR instruction is processed by a specialized lifter method that determines:

1. What type of LLIR instruction it should become
2. What arguments it should have
3. Whether it needs to be expanded into multiple LLIR instructions

```mermaid
flowchart LR
    subgraph "Raw IR Instruction"
        raw["Ark Bytecode Opcode"]
    end
    
    subgraph "Lifter Process"
        match["Match Opcode"]
        determine["Determine NAC Type"]
        args["Extract Arguments"]
        create["Create NAC(s)"]
    end
    
    subgraph "Result"
        one["Single NAC"] 
        multiple["Multiple NACs"]
    end
    
    raw --> match
    match --> determine
    determine --> args
    args --> create
    create --> one
    create --> multiple
```

For example, a simple Raw IR instruction like `lda v2` (load value from register v2 into accumulator) becomes an LLIR `ASSIGN` type instruction with arguments `acc` and `v2`.

Sources: [docs/how_it_works.md:34-48]()

## NAddressCode (NAC) Types

LLIR uses NAddressCode (NAC) instructions, which are similar to Three-Address Code but may have more arguments for function calls. The system defines eight NAC types:

| NAC Type | Description | Argument Count | Example |
|----------|-------------|----------------|---------|
| ASSIGN | Assignment statements | 2-3 | `v0 = v1` or `v0 = v1 + v2` |
| UNCOND_JUMP | Unconditional jumps | 1 | `goto label1` |
| COND_JUMP | Conditional jumps | 3 | `if v0 == v1 goto label1` |
| CALL | Function/method calls | 1+ | `v0 = func(v1, v2)` |
| RETURN | Return statements | 1 | `return v0` |
| UNCOND_THROW | Unconditional throws | 1 | `throw v0` |
| COND_THROW | Conditional throws | 3 | `if v0 == v1 throw v2` |
| UNKNOWN | Reserved for non-proper IR | Varies | Raw IR, pseudocode, sometimes HLIR |

Sources: [docs/how_it_works.md:38-47]()

## IR Format Constraints

To maintain analyzability, LLIR follows specific format constraints:

```mermaid
flowchart TD
    subgraph "LLIR Format Constraints"
        direction LR
        c1["Most NACs limited
        to three arguments"]
        c2["Argument positions
        have specific meanings"]
        c3["Arguments wrapped in
        PandasmInsnArgument"]
        c4["ExprArg allows
        nested expressions"]
        c5["Property accesses treated
        as single arguments"]
        c6["Reference objects
        are not nested"]
        c7["At most one argument with
        reference object per NAC"]
    end
```

These constraints ensure that the LLIR can be properly analyzed by subsequent stages of the decompilation pipeline, particularly the constrained data flow analysis in the LLIR to MLIR transformation.

Sources: [docs/how_it_works.md:50-62]()

## Example Transformation

The transformation of a bytecode instruction to LLIR can be illustrated with the following example:

Raw IR instruction:
```
lda v2  ; Load value from register v2 into accumulator (acc)
```

Lifted to LLIR:
```
acc = v2  ; ASSIGN type NAC with destination 'acc' and source 'v2'
```

More complex instructions may result in multiple LLIR instructions:

Raw IR instruction:
```
add2 v1, v2  ; Add v1 and v2, store result in accumulator
```

Lifted to LLIR:
```
acc = v1 + v2  ; ASSIGN type NAC with an expression argument
```

Sources: [docs/how_it_works.md:48]()

## Special Cases in Lifting

Some bytecode operations require special handling during lifting:

1. **Complex Operations**: May be translated into multiple LLIR instructions or use pseudo-functions
2. **Property Accesses**: Treated as single arguments with reference objects
3. **Method Calls**: Transformed into CALL type NACs with appropriate arguments
4. **Control Flow Instructions**: Translated into jump instructions that define the CFG

The result of this transformation is a standardized representation that serves as the foundation for all subsequent optimization and analysis passes.

Sources: [docs/how_it_works.md:34-35](), [docs/how_it_works.md:57-60]()

## Relationship to Overall Pipeline

```mermaid
flowchart LR
    subgraph "Overall Decompilation Pipeline"
        direction LR
        bytecode["Ark Bytecode"] --> pandasm["Panda Assembly"]
        pandasm --> rawir["Raw IR"]
        rawir --> llir["LLIR"]
        llir --> mlir["MLIR"]
        mlir --> hlir["HLIR"]
        hlir --> pseudocode["Pseudocode"]
        
        classDef current fill:#f9f,stroke:#333,stroke-width:2px
        class rawir>llir current
    end
    
    subgraph "Raw IR to LLIR Focus"
        direction TB
        buildcfg["Build CFG"]
        lift["Lift Instructions"]
    end
    
    rawir -.-> buildcfg
    buildcfg --> lift
    lift -.-> llir
```

This transformation is the foundation for all subsequent optimizations and analysis. It provides a consistent IR format that facilitates the constrained data flow analysis in the next stage. For more information on what happens next, see [LLIR to MLIR](#4.2).

Sources: [docs/how_it_works.md:3-7](), [docs/how_it_works.md:31-34]()

---

# Page: LLIR to MLIR

# LLIR to MLIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/imgs/mlir_example.png](docs/imgs/mlir_example.png)

</details>



This page details the transformation from Low-Level IR (LLIR) to Mid-Level IR (MLIR) in the dayu decompiler. This stage performs constrained data flow analysis on LLIR to produce a more readable intermediate representation while preserving the IR format constraints. For information about the transformation from Raw IR to LLIR, see [Raw IR to LLIR](#4.1). For details on the subsequent transformation to High-Level IR, see [MLIR to HLIR](#4.3).

## Purpose and Overview

The LLIR to MLIR transformation serves as a critical optimization phase in the dayu decompiler pipeline, applying several data flow analyses and code simplification techniques while maintaining a constrained IR format. The constrained nature of this stage ensures that the output can be reliably used as input to other analyses.

This transformation aims to:
1. Simplify the code through data flow analysis
2. Eliminate dead code
3. Perform optimizations that make the code more readable
4. Maintain IR format constraints for stable analysis

Sources: [docs/how_it_works.md:72-80]()

## Implementation in the Decompiler

The LLIR to MLIR transformation is implemented in the `llir_to_mlir` method of the `Decompiler` class. This method orchestrates the various analysis passes and implements the fixed-point iteration mechanism.

```mermaid
flowchart TD
    llir["LLIR Method"] --> ReachDef["ReachingDefinitions"]
    ReachDef --> CopyProp["CopyPropagation\n(if enabled)"]
    CopyProp --> DefUse["DefUseAnalysis"]
    DefUse --> LiveVar["LiveVariableAnalysis"]
    LiveVar --> DeadCode["DeadCodeElimination\n(if enabled)"]
    DeadCode --> update["Update Liveness Info"]
    update --> Peephole["PeepholeOptimization\n(if enabled)"]
    Peephole --> UserPasses["Run User-Specified\nExtra Passes"]
    UserPasses --> checkChanged["Check if Method Changed"]
    checkChanged -->|"Yes (iterate)"| ReachDef
    checkChanged -->|"No (fixed point)"| mlir["MLIR Method"]
```

Sources: [decompile/decompiler.py:142-180]()

## IR Format Constraints

During the LLIR to MLIR transformation, special attention is paid to maintaining the IR format constraints. These constraints ensure that the intermediate representation remains in a standardized form that facilitates further analysis.

Key IR format constraints include:
- Each NAC (N-Address Code) allows at most three arguments (with exceptions for function calls)
- The order of arguments matters and each position has a specific meaning
- Arguments have specific types (e.g., register, expression)
- Expression arguments can be nested but follow strict formatting rules
- Property accesses are treated as a single argument with a reference object
- Reference objects are not nested
- A single NAC can have at most one argument with a reference object

These constraints ensure that any manipulation in this stage does not break the analysis capabilities of subsequent stages.

Sources: [docs/how_it_works.md:50-62]()

## Data Flow Analyses

The LLIR to MLIR transformation applies several data flow analyses in sequence:

### Reaching Definitions Analysis

Reaching Definitions analysis determines which definitions of variables can reach a given point in the program. This analysis forms the foundation for other optimizations such as copy propagation.

```mermaid
flowchart LR
    def1["v1 = 5"] --> use1["x = v1 + 2"]
    def2["v1 = 10"] --> use2["y = v1 * 3"]
    
    subgraph "Reaching Definitions for v1"
        def1
        def2
    end
    
    subgraph "Uses of v1"
        use1
        use2
    end
```

Sources: [decompile/decompiler.py:152]()

### Copy Propagation (Constrained)

When enabled for MLIR, Copy Propagation replaces uses of a variable with its defined value, but only when this replacement does not violate the IR constraints. The `constrained=True` parameter ensures that IR format constraints are preserved.

Sources: [decompile/decompiler.py:153-154]()

### Def-Use Analysis

Def-Use Analysis builds a map of where variables are defined and where those definitions are used, which is essential for other analyses like live variable analysis.

Sources: [decompile/decompiler.py:156]()

### Live Variable Analysis

Live Variable Analysis determines which variables are "live" (will be used in the future) at each program point. This information is critical for optimizations like dead code elimination.

Sources: [decompile/decompiler.py:157]()

### Dead Code Elimination

When enabled for MLIR, Dead Code Elimination removes NACs whose results are never used. This analysis leverages the results of the Live Variable Analysis.

Sources: [decompile/decompiler.py:158-159]()

### Peephole Optimization (Constrained)

When enabled for MLIR, Peephole Optimization identifies and rewrites certain patterns in the code to make it more concise. The `constrained=True` parameter ensures that optimizations maintain the IR format constraints.

Sources: [decompile/decompiler.py:164-165]()

## Fixed-Point Iteration Mechanism

The LLIR to MLIR transformation employs a fixed-point iteration mechanism to ensure that all possible optimizations are applied. The process iterates until either:
1. The method no longer changes (fixed point reached)
2. The maximum number of iterations is reached

The iteration count is controlled by the `max_no_mlir_passes_iterations` configuration parameter, which can be:
- `-1`: Iterate until fixed point
- `0`: Do not perform any iterations
- `positive integer`: Maximum number of iterations to perform

```mermaid
flowchart TD
    start["Start Transform"] --> checkConfig{"Max Iterations = 0?"}
    checkConfig -->|"Yes"| exit["Exit Transform"]
    checkConfig -->|"No"| runPasses["Run Analysis Passes"]
    runPasses --> checkChanged{"Method Changed?"}
    checkChanged -->|"Yes"| checkMaxIter{"Reached Max Iterations?"}
    checkChanged -->|"No (Fixed Point)"| exit
    checkMaxIter -->|"No"| runPasses
    checkMaxIter -->|"Yes"| exit
```

Sources: [decompile/decompiler.py:144-179]()

## User-Specified Extra Passes

The LLIR to MLIR transformation supports additional user-specified passes through the `extra_mlir_passes` configuration parameter. These passes are executed after the standard analyses and can provide custom optimizations.

Sources: [decompile/decompiler.py:167-170]()

## Example Transformation

To illustrate the LLIR to MLIR transformation, consider the following example:

LLIR (before transformation):
```
v1 = acc
v2 = acc
v1 = v3
acc = v2 + 1
```

After Dead Code Elimination:
```
v2 = acc
acc = v2 + 1
```

The first instruction (`v1 = acc`) is eliminated because `v1` is reassigned in the third instruction, making the first assignment dead code.

Sources: [docs/how_it_works.md:82-87]()

## Integration with the Decompilation Pipeline

The LLIR to MLIR transformation is the third stage in the dayu decompilation pipeline, positioned between the Raw IR to LLIR transformation and the MLIR to HLIR transformation.

```mermaid
flowchart LR
    rawir["Raw IR"] --> llir["LLIR"]
    llir --> mlir["MLIR"]
    mlir --> hlir["HLIR"]
    hlir --> pseudocode["Pseudocode"]
    
    style llir stroke:#333,stroke-width:2px
    style mlir stroke:#333,stroke-width:2px
    
    subgraph "Current Stage"
        llir
        mlir
    end
```

The LLIR to MLIR stage focuses on constrained optimizations that preserve the IR format constraints, while the subsequent MLIR to HLIR stage will perform unconstrained optimizations that prioritize readability.

Sources: [docs/how_it_works.md:72-76](), [decompile/decompiler.py:108-114]()

## Code Example: LLIR vs MLIR

The following table illustrates the differences between LLIR and MLIR representations for a simple code snippet:

| LLIR | MLIR |
|------|------|
| `v1 = 0` | `v1 = 0` |
| `acc = v1` | `acc = 0` |
| `v2 = acc` | `v2 = 0` |
| `acc = v2 + 1` | `acc = 0 + 1` |
| `v3 = acc` | `v3 = 1` |

The MLIR representation simplifies the code by propagating constants and removing redundant variable assignments, making the code more readable while still maintaining the required format constraints.

Sources: [docs/how_it_works.md:104-110]()

## Configuration Options

Several configuration options affect the LLIR to MLIR transformation:

| Option | Purpose | Default |
|--------|---------|---------|
| `copy_propagation_enabled_levels` | Controls whether Copy Propagation is applied during MLIR transformation | Enabled |
| `dead_code_elimination_enabled_levels` | Controls whether Dead Code Elimination is applied during MLIR transformation | Enabled |
| `peephole_optimization_enabled_levels` | Controls whether Peephole Optimization is applied during MLIR transformation | Enabled |
| `max_no_mlir_passes_iterations` | Controls the maximum number of iterations for the fixed-point algorithm | -1 (no limit) |
| `extra_mlir_passes` | Additional custom passes to apply during MLIR transformation | [] (none) |

Sources: [decompile/decompiler.py:149-170](), [decompile/decompiler.py:153-165]()

---

# Page: MLIR to HLIR

# MLIR to HLIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/imgs/hlir_example.png](docs/imgs/hlir_example.png)

</details>



This page details the transformation from Mid-Level IR (MLIR) to High-Level IR (HLIR) in the dayu decompiler. This is the fourth stage in the progressive IR transformation process, after LLIR to MLIR and before the final transformation to pseudocode. While the LLIR to MLIR stage uses constrained optimization to preserve IR format, MLIR to HLIR employs unconstrained optimization that prioritizes code readability.

For information about the preceding transformation, see [LLIR to MLIR](#4.2). For the subsequent transformation, see [HLIR to Pseudocode](#4.4).

## Pipeline Position

```mermaid
flowchart LR
    bytecode["Ark Bytecode (.abc)"]
    pandasm["Panda Assembly (.txt)"]
    rawir["Raw IR"]
    llir["Low-Level IR"]
    mlir["Mid-Level IR"]
    hlir["High-Level IR"]
    pseudocode["Pseudocode"]
    
    bytecode --> pandasm
    pandasm --> rawir
    rawir --> llir
    llir --> mlir
    mlir -->|"Unconstrained Optimization"| hlir
    hlir --> pseudocode
```

Sources: [docs/how_it_works.md:112-141]()

## Constrained vs Unconstrained Optimization

The key difference between MLIR to HLIR and the preceding LLIR to MLIR transformation is the "unconstrained" nature of the optimizations:

| LLIR to MLIR (Constrained) | MLIR to HLIR (Unconstrained) |
|----------------------------|------------------------------|
| Preserves all IR format constraints | May break some IR format constraints |
| Output can be fed back as input to the same analysis | Output cannot be used as input to LLIR/MLIR analysis passes |
| Prioritizes format integrity | Prioritizes readability |
| Careful manipulation to maintain constraints | Aggressive optimization for human-readable output |

"Unconstrained" means that some of the IR format constraints established for LLIR and MLIR may be broken in favor of producing more readable code. The output of this stage is not intended to be used as input to the same analysis passes again, but rather to proceed toward final pseudocode generation.

Sources: [docs/how_it_works.md:112-115]()

## IR Format Constraints That May Be Broken

Some of the IR format constraints that might be broken during unconstrained optimization include:

- Each NAC (N-Address Code) allows at most three arguments (with exceptions for `CALL` NACs)
- Arguments have specific positions with defined meanings
- Reference objects are not nested
- A single NAC has at most one argument with a reference object
- Property access formatting rules

Breaking these constraints allows the HLIR to more closely resemble the structure of high-level code, making the final pseudocode generation more straightforward.

Sources: [docs/how_it_works.md:50-62]()

## Transformation Process

The MLIR to HLIR transformation consists of a series of analysis and optimization passes:

```mermaid
flowchart TD
    mlir["Mid-Level IR"]
    rd["ReachingDefinitions"]
    cp["CopyPropagation\n(constrained=false)"]
    du["DefUseAnalysis"]
    lv["LiveVariableAnalysis"]
    dce["DeadCodeElimination"]
    du2["DefUseAnalysis (update)"]
    lv2["LiveVariableAnalysis (update)"]
    po["PeepholeOptimization\n(constrained=false)"]
    hlir["High-Level IR"]
    
    mlir --> rd
    rd --> cp
    cp --> du
    du --> lv
    lv --> dce
    dce --> du2
    du2 --> lv2
    lv2 --> po
    po --> hlir
```

Sources: [decompile/decompiler.py:181-196]()

## Implementation in Code

The MLIR to HLIR transformation is implemented in the `mlir_to_hlir` method of the `Decompiler` class:

```mermaid
classDiagram
    class Decompiler {
        +decompile()
        +mlir_to_hlir(method: IRMethod)
    }
    
    class IRMethod {
        +blocks
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    class NAddressCode {
        +type
        +args
    }
    
    class ReachingDefinitions {
        +run_on_method(method: IRMethod)
    }
    
    class CopyPropagation {
        -in_r
        -constrained: bool
        +run_on_method(method: IRMethod)
    }
    
    class DefUseAnalysis {
        +run_on_method(method: IRMethod)
    }
    
    class LiveVariableAnalysis {
        +run_on_method(method: IRMethod)
    }
    
    class DeadCodeElimination {
        -out_l
        +run_on_method(method: IRMethod)
    }
    
    class PeepholeOptimization {
        -out_l
        -constrained: bool
        +run_on_method(method: IRMethod)
    }
    
    Decompiler --> IRMethod : transforms
    IRMethod --> IRBlock : contains
    IRBlock --> NAddressCode : contains
    Decompiler --> ReachingDefinitions : uses
    Decompiler --> CopyPropagation : uses
    Decompiler --> DefUseAnalysis : uses
    Decompiler --> LiveVariableAnalysis : uses
    Decompiler --> DeadCodeElimination : uses
    Decompiler --> PeepholeOptimization : uses
```

Sources: [decompile/decompiler.py:181-196]()

The critical difference from LLIR to MLIR is that both `CopyPropagation` and `PeepholeOptimization` are run with `constrained=False`, allowing them to produce code that doesn't adhere to all IR format constraints.

## Key Analysis and Optimization Passes

### Reaching Definitions

Reaching Definitions analysis determines which variable definitions can reach each point in the program. The results (stored in `in_r` and `out_r`) are used by subsequent passes, particularly Copy Propagation.

### Copy Propagation

Copy Propagation is a crucial optimization that replaces uses of a variable with its defined value. For example:

```mermaid
flowchart LR
    before["MLIR Code:\nv1 = acc\nacc = v1 + 1"]
    after["HLIR Code:\nv1 = acc\nacc = acc + 1"]
    
    before --"Copy Propagation"---> after
```

In the MLIR to HLIR transformation, Copy Propagation is run in unconstrained mode (`constrained=False`), which means it can generate code that doesn't strictly adhere to the IR format constraints.

Sources: [docs/how_it_works.md:116-127]()

### Dead Code Elimination

Dead Code Elimination (DCE) removes code that has no effect on the program's output. It uses the results of Live Variable Analysis to determine which variables are "dead" (not used after a certain point) and removes assignments to these variables.

```mermaid
flowchart LR
    before["After Copy Propagation:\nv1 = acc\nacc = acc + 1"]
    after["After DCE (if v1 not used elsewhere):\nacc = acc + 1"]
    
    before --"Dead Code Elimination"---> after
```

After Copy Propagation replaces uses of a variable with its defined value, Dead Code Elimination can often remove the original assignment if the variable is no longer used elsewhere.

Sources: [docs/how_it_works.md:128-129]()

### Peephole Optimization

Peephole Optimization identifies and rewrites small, localized patterns of code to more efficient or readable forms. In the MLIR to HLIR transformation, this optimization is unconstrained, meaning it may produce code that doesn't adhere to all IR format constraints.

```mermaid
flowchart LR
    redundant["Redundant Pattern:\na = b\nb = a"]
    optimized["Optimized Pattern:\na = b"]
    
    redundant --"Peephole Optimization"---> optimized
```

Sources: [docs/how_it_works.md:130-132]()

## Complete Example Transformation

The following example demonstrates how MLIR code is progressively transformed into HLIR through the various passes:

MLIR Code:
```
v1 = acc
v2 = v1 + 1
acc = v2
```

After Reaching Definitions and Copy Propagation:
```
v1 = acc
v2 = acc + 1  // v1 replaced with acc
acc = acc + 1  // v2 replaced with acc + 1
```

After Dead Code Elimination (assuming v1 and v2 are not used elsewhere):
```
acc = acc + 1  // v1 and v2 assignments removed
```

After Peephole Optimization (if applicable):
```
acc += 1  // simplified increment operation
```

This example illustrates how the unconstrained optimization passes work together to produce more concise and readable code that may not strictly adhere to the original IR format constraints.

Sources: [docs/how_it_works.md:116-132]()

## Configuration Control

The Decompiler class checks whether optimizations are enabled for the HLIR level before applying them:

```python
if DecompileOutputLevel.HIGH_LEVEL_IR in self.config.copy_propagation_enabled_levels:
    CopyPropagation(in_r, constrained=False).run_on_method(method)
    
if DecompileOutputLevel.HIGH_LEVEL_IR in self.config.dead_code_elimination_enabled_levels:
    DeadCodeElimination(out_l).run_on_method(method)
    
if DecompileOutputLevel.HIGH_LEVEL_IR in self.config.peephole_optimization_enabled_levels:
    PeepholeOptimization(out_l, constrained=False).run_on_method(method)
```

This configuration system allows fine-tuning of which optimizations are applied during the MLIR to HLIR transformation.

Sources: [decompile/decompiler.py:183-196]()

## HLIR Output Visualization

After the MLIR to HLIR transformation is complete, the HLIR can be visualized if the `view_cfg` option is enabled in the decompiler configuration:

```python
if self.config.output_level is DecompileOutputLevel.HIGH_LEVEL_IR:
    if self.config.view_cfg:
        self.write_cfg_to_file(method, f'cfg/cfg_{method.name}', True)
        print(f'CFG saved to cfg/cfg_{method.name}.png', end='\n')
    return method
```

This visualization option makes it easier to understand the results of the transformation and debug any issues.

Sources: [decompile/decompiler.py:117-122]()

---

# Page: HLIR to Pseudocode

# HLIR to Pseudocode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/imgs/pseudocode_example.png](docs/imgs/pseudocode_example.png)

</details>



This document details the final transformation stage in the dayu decompilation pipeline, where High-Level Intermediate Representation (HLIR) is converted into human-readable pseudocode. For information on how HLIR is generated from MLIR, see [MLIR to HLIR](#4.3).

## Purpose and Overview

The HLIR to Pseudocode transformation takes the optimized internal representation of the program and produces readable code by:

1. Allocating variables with meaningful names
2. Prettifying property accesses and method calls
3. Recovering structured control flow (loops, conditionals)
4. Presenting the final code in a well-formatted manner

This is the culmination of the entire decompilation process, where the goal is to produce output that most closely resembles original high-level code.

Sources: [decompile/decompiler.py:198-212](), [docs/how_it_works.md:142-169]()

## Transformation Process

The HLIR to Pseudocode transformation applies a series of passes to incrementally improve code readability and structure.

```mermaid
flowchart LR
    HLIR["High-Level IR"] --> VarAlloc["VariableAllocation"]
    VarAlloc --> PropAccess["PropAccessPrettify"]
    PropAccess --> MethodCall["MethodCallPrettify"]
    MethodCall --> ControlFlow["ControlFlowStructuring"]
    ControlFlow --> Pseudocode["Pseudocode"]
    
    classDef default fill:white,stroke:black,stroke-width:1px
```

*Diagram: HLIR to Pseudocode Transformation Pipeline*

Sources: [decompile/decompiler.py:198-212](), [docs/how_it_works.md:142-169]()

## Component Details

### Variable Allocation

The `VariableAllocation` pass replaces register references (like `v0`, `v1`) with more descriptive variable names. This significantly improves code readability by using semantic naming rather than compiler-generated identifiers.

```mermaid
flowchart TD
    subgraph "VariableAllocation"
        direction LR
        input["Input (HLIR with registers)"]
        analysis["Analyze variable usage patterns"]
        naming["Assign meaningful names based on usage"]
        output["Output (HLIR with named variables)"]

        input --> analysis
        analysis --> naming
        naming --> output
    end

    subgraph "Before" 
        before["v0 = 0
v1 = v0
while (v1 < 5) {
    print(v1)
    v1 = v1 + 1
}"]
    end

    subgraph "After"
        after["i = 0
j = i
while (j < 5) {
    print(j)
    j = j + 1
}"]
    end

    input -.- before
    output -.- after
```

*Diagram: Variable Allocation Process*

The `VariableAllocation` pass can be configured via the `prettify_method_calls` option, which affects how variables associated with method calls are named.

Sources: [decompile/decompiler.py:200-201]()

### Property Access Prettification

The `PropAccessPrettify` pass transforms property access expressions to look more natural in the target language syntax. Internal representations like `v0["property"]` are converted to the more familiar dot notation like `v0.property`.

```mermaid
flowchart TD
    subgraph "PropAccessPrettify"
        direction LR
        input["Input (property accesses using bracket notation)"]
        detect["Detect property access patterns"]
        transform["Transform to dot notation"]
        output["Output (property accesses using dot notation)"]

        input --> detect
        detect --> transform
        transform --> output
    end
    
    subgraph "Before"
        before["result = obj[\"method\"](arg1, arg2)"]
    end

    subgraph "After"
        after["result = obj.method(arg1, arg2)"]
    end

    input -.- before
    output -.- after
```

*Diagram: Property Access Prettification Process*

Sources: [decompile/decompiler.py:203]()

### Method Call Prettification

When enabled, the `MethodCallPrettify` pass improves the appearance of method calls to match common programming conventions. This includes proper formatting of special method calls, constructor invocations, and handling of common API patterns.

```mermaid
flowchart TD
    subgraph "MethodCallPrettify"
        direction LR
        input["Input (raw method calls)"]
        detect["Identify method call patterns"]
        special["Apply special handling for constructors/standard APIs"]
        format["Format method calls with proper syntax"]
        output["Output (prettified method calls)"]

        input --> detect
        detect --> special
        special --> format
        format --> output
    end
    
    subgraph "Before"
        before["var = Array.\"constructor\"()
var[\"push\"](item)"]
    end

    subgraph "After"
        after["var = new Array()
var.push(item)"]
    end

    input -.- before
    output -.- after
```

*Diagram: Method Call Prettification Process*

The `MethodCallPrettify` pass is conditionally applied based on the `prettify_method_calls` configuration setting.

Sources: [decompile/decompiler.py:205-206]()

### Control Flow Structuring

The most complex transformation in this stage is the `ControlFlowStructuring` pass, which analyzes the control flow graph (CFG) to identify and recover high-level control structures like conditionals and loops.

```mermaid
flowchart TD
    subgraph "ControlFlowStructuring"
        direction LR
        input["Input (CFG with basic blocks)"]
        dominators["Calculate dominators"]
        postorder["Post-order traversal"]
        regions["Identify regions (acyclic/cyclic)"]
        reduce["Reduce regions into structured nodes"]
        output["Output (structured control flow)"]

        input --> dominators
        dominators --> postorder
        postorder --> regions
        regions --> reduce
        reduce --> output
        regions -->|More regions exist| regions
    end
    
    subgraph "Recognized Control Structures"
        ifThen["If-Then"]
        ifElse["If-Then-Else"]
        selfLoop["Self Loop"]
        whileLoop["While Loop"]
        naturalLoop["Natural Loop"]
        sequential["Sequential Blocks"]
    end
    
    regions --- Recognized
    Recognized --- ifThen
    Recognized --- ifElse
    Recognized --- selfLoop
    Recognized --- whileLoop
    Recognized --- naturalLoop
    Recognized --- sequential
```

*Diagram: Control Flow Structuring Process*

Dayu provides two different control flow structuring algorithms:
1. The default algorithm (`ControlFlowStructuring`)
2. An older algorithm (`ControlFlowStructuringOld`) that can be selected via configuration

The control flow structuring pass is conditionally applied based on the `recover_control_flow_structures` configuration setting.

Sources: [decompile/decompiler.py:208-212](), [docs/how_it_works.md:142-156]()

## Code Entity to Component Mapping

The following diagram maps the key HLIR to Pseudocode components to their corresponding code entities:

```mermaid
classDiagram
    class DecompilerConfig {
        +bool rename_variables
        +bool prettify_method_calls
        +bool recover_control_flow_structures
        +bool use_old_control_flow_recovery_algorithm
    }
    
    class VariableAllocation {
        +__init__(prettify_method_calls)
        +run_on_method(method)
    }
    
    class PropAccessPrettify {
        +run_on_method(method)
    }
    
    class MethodCallPrettify {
        +run_on_method(method)
    }
    
    class ControlFlowStructuring {
        +run_on_method(method)
        +structural_analysis()
    }
    
    class ControlFlowStructuringOld {
        +run_on_method(method)
    }
    
    class PrintPcode {
        +run_on_method(method)
    }
    
    DecompilerConfig --|> VariableAllocation : configures
    DecompilerConfig --|> MethodCallPrettify : configures
    DecompilerConfig --|> ControlFlowStructuring : configures
    DecompilerConfig --|> ControlFlowStructuringOld : configures
    VariableAllocation --> PropAccessPrettify : applied before
    PropAccessPrettify --> MethodCallPrettify : applied before
    MethodCallPrettify --> ControlFlowStructuring : applied before
    ControlFlowStructuring --|> ControlFlowStructuringOld : alternative to
    PrintPcode --> Pseudocode : outputs
```

*Diagram: Code Entity Relationships in HLIR to Pseudocode Transform*

Sources: [decompile/decompiler.py:198-233]()

## Implementation in the Decompiler

The HLIR to Pseudocode transformation is implemented in the `hlir_to_pseudocode` method of the `Decompiler` class:

```mermaid
sequenceDiagram
    participant Decompiler
    participant VariableAllocation
    participant PropAccessPrettify
    participant MethodCallPrettify
    participant ControlFlowStructuring
    participant PrintPcode
    
    Note over Decompiler: hlir_to_pseudocode(method)
    
    alt config.rename_variables is true
        Decompiler->>VariableAllocation: run_on_method(method)
    end
    
    Decompiler->>PropAccessPrettify: run_on_method(method)
    
    alt config.prettify_method_calls is true
        Decompiler->>MethodCallPrettify: run_on_method(method)
    end
    
    alt config.recover_control_flow_structures is true
        alt config.use_old_control_flow_recovery_algorithm is true
            Decompiler->>ControlFlowStructuringOld: run_on_method(method)
        else
            Decompiler->>ControlFlowStructuring: run_on_method(method)
        end
    end
    
    Note over Decompiler: When printing pseudocode
    Decompiler->>PrintPcode: run_on_method(method)
```

*Diagram: HLIR to Pseudocode Method Execution Flow*

Sources: [decompile/decompiler.py:198-212](), [decompile/decompiler.py:226-230]()

## Configuration Options

The behavior of the HLIR to Pseudocode transformation can be customized through several configuration options:

| Configuration Option | Description | Default | Effect When Enabled |
|----------------------|-------------|---------|---------------------|
| `rename_variables` | Controls whether to rename registers to variables | `True` | Registers are replaced with named variables |
| `prettify_method_calls` | Controls method call prettification | `True` | Method calls are formatted in a more readable way |
| `recover_control_flow_structures` | Controls control flow recovery | `True` | High-level control structures are recreated |
| `use_old_control_flow_recovery_algorithm` | Selects algorithm version | `False` | Uses the older control flow structuring algorithm |

Sources: [decompile/decompiler.py:198-212]()

## Output Generation

After applying all the transformation passes, the final pseudocode can be displayed using the `print_pseudocode` method of the `Decompiler` class, which utilizes the `PrintPcode` pass to format and output the code.

Sources: [decompile/decompiler.py:226-230]()

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This page documents the optimization techniques employed by the dayu decompiler to transform bytecode into readable pseudocode. Optimization passes are critical components that simplify the intermediate representation (IR) and improve the quality of the generated code. For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1).

## Overview

Optimization passes in dayu operate across multiple stages of the decompilation process. They are applied primarily during the transitions from LLIR to MLIR and from MLIR to HLIR, with different constraints in each stage.

```mermaid
flowchart TB
    subgraph "Decompilation Pipeline"
        direction LR
        bytecode["Ark Bytecode"] --> rawir["Raw IR"]
        rawir --> llir["Low-Level IR"]
        llir --> mlir["Mid-Level IR"]
        mlir --> hlir["High-Level IR"]
        hlir --> pseudocode["Pseudocode"]
        
        style llir fill:#f9f9f9,stroke:#333
        style mlir fill:#f9f9f9,stroke:#333
        style hlir fill:#f9f9f9,stroke:#333
    end
    
    subgraph "Optimization Phases"
        direction TB
        constrained["Constrained Optimization"] --> unconstrained["Unconstrained Optimization"]
        unconstrained --> prettification["Code Prettification"]
    end
    
    llir -.-> constrained
    constrained -.-> mlir
    mlir -.-> unconstrained
    unconstrained -.-> hlir
    hlir -.-> prettification
    prettification -.-> pseudocode
```

Title: Optimization Passes in the Decompilation Pipeline

Sources: [docs/how_it_works.md:72-102](), [decompile/decompiler.py:142-196]()

## Constrained vs. Unconstrained Optimization

Dayu employs two distinct optimization approaches:

1. **Constrained Optimization**: Applied during LLIR to MLIR transformation, these optimizations preserve the IR format constraints to ensure the output can be further analyzed by other passes.

2. **Unconstrained Optimization**: Applied during MLIR to HLIR transformation, these optimizations may break IR format constraints to produce more readable code, but the output cannot be fed back to constrained analysis passes.

```mermaid
classDiagram
    class OptimizationPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class ConstrainedPass {
        +constrained: true
        +preserve_ir_format()
    }
    
    class UnconstrainedPass {
        +constrained: false
        +prioritize_readability()
    }
    
    OptimizationPass <|-- ConstrainedPass
    OptimizationPass <|-- UnconstrainedPass
    
    ConstrainedPass <|-- "CopyPropagation(constrained=true)"
    ConstrainedPass <|-- "PeepholeOptimization(constrained=true)"
    
    UnconstrainedPass <|-- "CopyPropagation(constrained=false)"
    UnconstrainedPass <|-- "PeepholeOptimization(constrained=false)"
```

Title: Constrained vs. Unconstrained Optimization Class Hierarchy

Sources: [docs/how_it_works.md:50-62](), [decompile/decompiler.py:154-165](), [decompile/decompiler.py:185-196]()

## Data Flow Analysis Techniques

Data flow analysis forms the foundation for many optimization passes. Dayu implements several key data flow analysis techniques:

### Reaching Definitions

Reaching Definitions analysis determines which variable definitions (assignments) reach a given program point. This information is critical for Copy Propagation and other optimizations.

### Live Variable Analysis

Live Variable Analysis identifies which variables are "live" (will be used in the future) at each program point, allowing Dead Code Elimination to remove assignments to variables that are never used.

### Def-Use Analysis

Def-Use Analysis builds chains of variable definitions and their uses, establishing relationships between where variables are defined and where they're used.

```mermaid
flowchart LR
    subgraph "Data Flow Analysis Pipeline"
        direction TB
        ReachDef["ReachingDefinitions"] --> CopyProp["CopyPropagation"]
        CopyProp --> DefUse["DefUseAnalysis"]
        DefUse --> LiveVar["LiveVariableAnalysis"]
        LiveVar --> DeadCode["DeadCodeElimination"]
        DeadCode --> Peephole["PeepholeOptimization"]
    end
```

Title: Data Flow Analysis Pipeline

Sources: [decompile/decompiler.py:152-165](), [docs/how_it_works.md:179-196]()

## Core Optimization Passes

### Copy Propagation

Copy Propagation replaces uses of a variable with its defined value, simplifying the code. For example:

```
v1 = acc
acc = v1 + 1
```

After Copy Propagation:

```
v1 = acc
acc = acc + 1
```

The first assignment may then be eliminated by Dead Code Elimination if `v1` is not used elsewhere.

### Dead Code Elimination

Dead Code Elimination (DCE) removes instructions whose results are never used, based on Live Variable Analysis. This reduces code size and improves readability.

Example of dead code:
```
v1 = acc
v2 = acc
v1 = v3
```

DCE will remove the first statement since `v1` is reassigned before being used.

### Peephole Optimization

Peephole Optimization identifies and rewrites local patterns in the code that can be simplified. It looks at small "peepholes" of code and applies pattern-matching transformations.

Example pattern:
```
a = b
b = a
```

After Peephole Optimization:
```
a = b
```

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class CopyPropagation {
        +in_r: dict
        +constrained: bool
        +run_on_method(method)
    }
    
    class DeadCodeElimination {
        +out_l: dict
        +run_on_method(method)
    }
    
    class PeepholeOptimization {
        +out_l: dict
        +constrained: bool
        +run_on_method(method)
    }
    
    MethodPass <|-- CopyPropagation
    MethodPass <|-- DeadCodeElimination
    MethodPass <|-- PeepholeOptimization
```

Title: Core Optimization Pass Classes

Sources: [decompile/decompiler.py:12-22](), [docs/how_it_works.md:115-128]()

## Optimization Execution Pipeline

The optimization passes are applied in specific sequences and potentially repeated until a fixed point is reached (no further changes). This ensures the most thorough optimization possible.

```mermaid
flowchart TD
    Start["Start LLIR to MLIR/MLIR to HLIR"] --> ReachDef["Run ReachingDefinitions"]
    ReachDef --> CopyProp{"Is CopyPropagation\nenabled for this level?"}
    CopyProp -->|Yes| RunCopyProp["Run CopyPropagation"]
    CopyProp -->|No| DefUse["Run DefUseAnalysis"]
    RunCopyProp --> DefUse
    DefUse --> LiveVar["Run LiveVariableAnalysis"]
    LiveVar --> DeadCode{"Is DeadCodeElimination\nenabled for this level?"}
    DeadCode -->|Yes| RunDeadCode["Run DeadCodeElimination"]
    DeadCode -->|No| UpdateDU["Update DefUse and LiveVar"]
    RunDeadCode --> UpdateDU
    UpdateDU --> Peephole{"Is PeepholeOptimization\nenabled for this level?"}
    Peephole -->|Yes| RunPeephole["Run PeepholeOptimization"]
    Peephole -->|No| CheckChange{"For LLIR to MLIR:\nDid method change?"}
    RunPeephole --> CheckChange
    CheckChange -->|Yes| Start
    CheckChange -->|No| End["End Optimization"]
```

Title: Optimization Pass Execution Flow

Sources: [decompile/decompiler.py:142-196]()

### LLIR to MLIR (Constrained) Pipeline

The LLIR to MLIR transformation applies constrained optimization passes iteratively until either:
1. A fixed point is reached (no further changes)
2. The maximum number of iterations is reached (configurable)

This phase carefully preserves IR format constraints to ensure the output can be used for subsequent analysis passes.

### MLIR to HLIR (Unconstrained) Pipeline

The MLIR to HLIR transformation applies similar optimization passes but without the constraints of preserving IR format. This allows for more aggressive optimizations focused on improving code readability rather than maintaining analyzable IR.

## Code Prettification Passes

After the core optimizations, several prettification passes are applied to improve the readability of the final pseudocode:

### Variable Allocation

Renames registers (e.g., `v0`, `v1`) to more meaningful variable names (e.g., `var1`, `var2`) to improve code readability.

### Property Access Prettification

Transforms property access operations into a more natural syntax:
```
// Before
v0 = v1["propertyName"]

// After
v0 = v1.propertyName
```

### Method Call Prettification

Transforms method calls into a more natural syntax:
```
// Before
v0 = call v1["methodName"](arg1, arg2)

// After
v0 = v1.methodName(arg1, arg2)
```

```mermaid
flowchart LR
    HLIR["High-Level IR"] --> VarAlloc["VariableAllocation"]
    VarAlloc --> PropAccess["PropAccessPrettify"]
    PropAccess --> MethodCall["MethodCallPrettify"]
    MethodCall --> ControlFlow["ControlFlowStructuring"]
    ControlFlow --> Pseudocode["Pseudocode"]
```

Title: Code Prettification Pipeline

Sources: [decompile/decompiler.py:198-212]()

## Configuration Options

The optimization passes in dayu are highly configurable through the `DecompilerConfig` class. Users can specify:

1. Which levels (MLIR/HLIR) each optimization pass should be enabled for
2. Maximum number of iterations for the LLIR to MLIR optimization loop
3. Additional custom passes to be applied

The following table summarizes the key configuration options for optimization passes:

| Configuration Option | Description | Default |
|----------------------|-------------|---------|
| `copy_propagation_enabled_levels` | IR levels to enable Copy Propagation | `[MLIR, HLIR]` |
| `dead_code_elimination_enabled_levels` | IR levels to enable Dead Code Elimination | `[MLIR, HLIR]` |
| `peephole_optimization_enabled_levels` | IR levels to enable Peephole Optimization | `[MLIR, HLIR]` |
| `max_no_mlir_passes_iterations` | Maximum iterations for LLIR to MLIR optimization | `-1` (unlimited) |
| `extra_mlir_passes` | Additional passes for MLIR transformation | `[]` |
| `prettify_method_calls` | Enable Method Call Prettification | `True` |
| `rename_variables` | Enable Variable Allocation | `True` |

Sources: [decompile/decompiler.py:53-64](), [decompile/decompiler.py:147-179]()

## Example: Optimization in Action

To illustrate how these optimization passes transform code, consider this simple example from the documentation:

Original code after LLIR creation:
```
v1 = acc
v2 = acc
v1 = v3
```

After Copy Propagation, no changes (there are no uses of copies to propagate).

After Dead Code Elimination:
```
v2 = acc
v1 = v3
```
(The first assignment to `v1` is removed since it's overwritten without being used)

After Peephole Optimization, no further changes.

Through these passes, the code is simplified and redundant operations are removed, making the final output more readable.

Sources: [docs/how_it_works.md:79-102]()

## Performance Considerations

The optimization passes, particularly data flow analysis, can be computationally expensive. Some considerations:

1. Copy Propagation is the most expensive, which is why it's configurable and can be enabled/disabled at different IR levels
2. Fixed-point iterations in LLIR to MLIR can be limited with `max_no_mlir_passes_iterations`
3. Data flow analyses are interdependent - results from one analysis (e.g., Live Variable Analysis) feed into another (e.g., Dead Code Elimination)

To improve performance for large methods, consider limiting the number of optimization iterations or disabling certain passes for specific IR levels.

Sources: [decompile/decompiler.py:147-179]()

---

# Page: Data Flow Analysis

# Data Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/dead_code.py](decompile/passes/dead_code.py)
- [decompile/passes/defuse.py](decompile/passes/defuse.py)
- [decompile/passes/reaching_def.py](decompile/passes/reaching_def.py)

</details>



## Purpose and Scope

This document explains the data flow analysis techniques implemented in the dayu decompiler. Data flow analysis is a crucial component of the optimization pipeline, providing information about how data values flow through the program, which enables various optimizations like copy propagation and dead code elimination. For specific optimization passes that utilize these analyses, see [Copy Propagation](#5.2), [Variable Allocation](#5.3), and [Peephole Optimization](#5.4).

## Overview of Data Flow Analysis in dayu

Data flow analysis in dayu examines how values are assigned to variables and how these values propagate through the program. The decompiler implements several classic data flow analyses as method passes that operate on the Intermediate Representation (IR).

```mermaid
flowchart TD
    subgraph "Data Flow Analysis Passes"
        direction LR
        RD["ReachingDefinitions"]
        DU["DefUseAnalysis"]
        LVA["LiveVariableAnalysis"]
    end
    
    subgraph "Optimization Passes"
        CP["CopyPropagation"]
        DCE["DeadCodeElimination"]
        VA["VariableAllocation"]
    end
    
    RD --> CP
    DU --> CP
    DU --> VA
    LVA --> DCE

    classDef analysis fill:#eee,stroke:#333,stroke-width:1px
    classDef optimization fill:#eee,stroke:#333,stroke-width:1px
    class RD,DU,LVA analysis
    class CP,DCE,VA optimization
```

**Diagram: Data Flow Analysis in the Optimization Pipeline**

Sources: [decompile/passes/reaching_def.py](decompile/passes/reaching_def.py), [decompile/passes/defuse.py](decompile/passes/defuse.py), [decompile/passes/dead_code.py](decompile/passes/dead_code.py)

## Reaching Definitions Analysis

Reaching Definitions Analysis determines which definitions (assignments to variables) may reach a particular point in the program. A definition reaches a program point if there exists a path from the definition to that point without any intervening redefinition of the same variable.

```mermaid
classDiagram
    class ReachingDefinitions {
        +run_on_method(method: IRMethod)
        +analyze_gen_kill(block: IRBlock, copies, stop_on_insn=None)
        +collect_copies(method: IRMethod)
        +analyze_assign(insn: NAddressCode, def_block, gen_block)
        +reaching_definitions(method: IRMethod, rpo, gen, kill)
        +is_no_successor_block(block: IRBlock)
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    MethodPass <|-- ReachingDefinitions
```

**Diagram: Reaching Definitions Class Structure**

Sources: [decompile/passes/reaching_def.py:12-141](decompile/passes/reaching_def.py:12-141)

### Algorithm

The Reaching Definitions analysis uses a standard dataflow algorithm with the following steps:

1. For each basic block, compute:
   - **Gen set**: Definitions generated in the block (without subsequent redefinition)
   - **Kill set**: Definitions in other blocks that are killed by redefinitions in this block

2. Compute reaching definitions using fixed-point iteration:
   - Initialize IN and OUT sets for each block
   - Iterate until convergence:
     - IN[B] = Union of OUT sets of all predecessors of B
     - OUT[B] = GEN[B] ∪ (IN[B] - KILL[B])

```mermaid
flowchart TD
    Start["Start"] --> CollectCopies["Collect all assignments/copies"]
    CollectCopies --> ComputeGenKill["Compute GEN/KILL sets for each block"]
    ComputeGenKill --> RPO["Compute reverse post-order traversal"]
    RPO --> InitSets["Initialize IN/OUT sets"]
    InitSets --> FixedPoint{"Fixed point reached?"}
    FixedPoint -->|"No"| UpdateIn["For each block B:\nIN[B] = Union of OUT[pred] for all predecessors"]
    UpdateIn --> UpdateOut["OUT[B] = GEN[B] ∪ (IN[B] - KILL[B])"]
    UpdateOut --> FixedPoint
    FixedPoint -->|"Yes"| End["Return IN/OUT sets"]
```

**Diagram: Reaching Definitions Algorithm Flow**

Sources: [decompile/passes/reaching_def.py:12-141](decompile/passes/reaching_def.py:12-141)

### Implementation Details

The `ReachingDefinitions` class implements this analysis with several key methods:

- **run_on_method**: The main entry point that orchestrates the analysis [decompile/passes/reaching_def.py:13-19](decompile/passes/reaching_def.py:13-19)
- **analyze_gen_kill**: Computes GEN and KILL sets for a basic block [decompile/passes/reaching_def.py:22-47](decompile/passes/reaching_def.py:22-47)
- **reaching_definitions**: Implements the iterative dataflow algorithm [decompile/passes/reaching_def.py:98-138](decompile/passes/reaching_def.py:98-138)

The analysis handles special cases like:
- Reference objects (e.g., `obj['field']`)
- Nested expressions
- Copy propagation constraints

Sources: [decompile/passes/reaching_def.py](decompile/passes/reaching_def.py)

## Definition-Use Analysis

Definition-Use (DefUse) Analysis identifies the definitions and uses of variables within each basic block. This information is crucial for optimizations that need to track variable dependencies.

```mermaid
classDiagram
    class DefUseAnalysis {
        +run_on_method(method: IRMethod)
        +analyze_block(block: IRBlock)
        +analyze_assign(insn: NAddressCode, defs, uses)
        +analyze_uncond_jump_throw(insn: NAddressCode, defs, uses)
        +analyze_cond_jump_throw(insn: NAddressCode, defs, uses)
        +analyze_return(insn: NAddressCode, defs, uses)
        +analyze_call(insn: NAddressCode, defs, uses)
        +analyze_unknown(insn: NAddressCode, defs, uses)
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    MethodPass <|-- DefUseAnalysis
```

**Diagram: Definition-Use Analysis Class Structure**

Sources: [decompile/passes/defuse.py:9-184](decompile/passes/defuse.py:9-184)

### Algorithm

The DefUse analysis identifies:
1. **Definitions**: Variables that are assigned values within a basic block
2. **Uses**: Variables whose values are read within a basic block

For each instruction type (assign, jump, call, etc.), the analysis:
- Identifies which variables are defined (written to)
- Identifies which variables are used (read from)
- Handles special cases like reference objects and nested expressions

```mermaid
flowchart TD
    Start["Start"] --> InitSets["Initialize defs and uses sets"]
    InitSets --> AnalyzeBlock["For each instruction in block"]
    AnalyzeBlock --> CheckType{"Instruction type?"}
    CheckType -->|"ASSIGN"| AnalyzeAssign["Analyze assignment"]
    CheckType -->|"UNCOND_JUMP/THROW"| AnalyzeUncond["Analyze unconditional jump/throw"]
    CheckType -->|"COND_JUMP/THROW"| AnalyzeCond["Analyze conditional jump/throw"]
    CheckType -->|"RETURN"| AnalyzeReturn["Analyze return"]
    CheckType -->|"CALL"| AnalyzeCall["Analyze call"]
    CheckType -->|"UNKNOWN"| AnalyzeUnknown["Analyze unknown"]
    
    AnalyzeAssign --> UpdateSets["Update defs and uses sets"]
    AnalyzeUncond --> UpdateSets
    AnalyzeCond --> UpdateSets
    AnalyzeReturn --> UpdateSets
    AnalyzeCall --> UpdateSets
    AnalyzeUnknown --> UpdateSets
    
    UpdateSets --> MoreInsns{"More instructions?"}
    MoreInsns -->|"Yes"| AnalyzeBlock
    MoreInsns -->|"No"| StoreResults["Store defs and uses in block"]
    StoreResults --> End["End"]
```

**Diagram: Definition-Use Analysis Algorithm Flow**

Sources: [decompile/passes/defuse.py:9-184](decompile/passes/defuse.py:9-184)

### Implementation Details

The `DefUseAnalysis` class provides specialized handling for different instruction types:

- **analyze_assign**: For assignment instructions (`x = y` or `x = y op z`) [decompile/passes/defuse.py:34-76](decompile/passes/defuse.py:34-76)
- **analyze_uncond_jump_throw**: For unconditional jumps and throws [decompile/passes/defuse.py:78-87](decompile/passes/defuse.py:78-87)
- **analyze_cond_jump_throw**: For conditional jumps and throws [decompile/passes/defuse.py:89-117](decompile/passes/defuse.py:89-117)
- **analyze_return**: For return instructions [decompile/passes/defuse.py:120-129](decompile/passes/defuse.py:120-129)
- **analyze_call**: For function calls [decompile/passes/defuse.py:131-166](decompile/passes/defuse.py:131-166)
- **analyze_unknown**: For unknown instructions where the behavior must be conservatively estimated [decompile/passes/defuse.py:168-183](decompile/passes/defuse.py:168-183)

The analysis also handles special cases:
- Nested expressions with `ExprArg` objects
- Reference objects (like property accesses)
- Unknown instructions (with conservative assumptions)

Sources: [decompile/passes/defuse.py](decompile/passes/defuse.py)

## Live Variable Analysis

Live Variable Analysis determines which variables are "live" at each program point, meaning their current values may be read before being overwritten. While the direct implementation isn't shown in the provided files, we can infer its behavior from the `DeadCodeElimination` class that uses its results.

```mermaid
classDiagram
    class DeadCodeElimination {
        -out_l
        +__init__(out_l)
        +run_on_method(method: IRMethod)
        +analyze_block(block: IRBlock, eliminate_dead_code, stop_after_insn)
        +analyze_assign(insn: NAddressCode, live_vars)
        +update_live_vars_for_assign(insn: NAddressCode, live_vars)
        +update_live_vars_for_uncond_jump_throw(insn: NAddressCode, live_vars)
        +update_live_vars_for_cond_jump_throw(insn: NAddressCode, live_vars)
        +update_live_vars_for_return(insn: NAddressCode, live_vars)
        +update_live_vars_for_call(insn: NAddressCode, live_vars)
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    MethodPass <|-- DeadCodeElimination
```

**Diagram: Dead Code Elimination Using Live Variable Analysis**

Sources: [decompile/passes/dead_code.py:9-129](decompile/passes/dead_code.py:9-129)

### Algorithm

Live Variable Analysis is a backward data flow analysis that computes:
1. For each program point, which variables are "live" after that point
2. A variable is live if its current value may be read in the future before being redefined

The algorithm works backward through the code, starting from the end:
- If a variable is used, it becomes live
- If a variable is defined (and not already used in the same instruction), it becomes dead
- Live variables at the beginning of a block are the union of live variables at the beginning of its successors

The `DeadCodeElimination` class uses this information to eliminate assignments to variables that are not live after the assignment.

```mermaid
flowchart TD
    Start["Start"] --> GetLiveVars["Get live variables at block end"]
    GetLiveVars --> TraverseBackward["Traverse instructions backward"]
    TraverseBackward --> ProcessInsn["Process current instruction"]
    ProcessInsn --> UpdateLiveVars["Update live variables set"]
    UpdateLiveVars --> CheckDead{"Is definition dead?"}
    CheckDead -->|"Yes"| EliminateCode["Eliminate instruction"]
    CheckDead -->|"No"| NextInsn{"More instructions?"}
    EliminateCode --> NextInsn
    NextInsn -->|"Yes"| TraverseBackward
    NextInsn -->|"No"| CheckEmpty{"Empty block?"}
    CheckEmpty -->|"Yes"| RemoveBlock["Remove block from CFG"]
    CheckEmpty -->|"No"| End["End"]
    RemoveBlock --> End
```

**Diagram: Dead Code Elimination Using Live Variable Analysis**

Sources: [decompile/passes/dead_code.py:9-129](decompile/passes/dead_code.py:9-129)

### Implementation Details

The `DeadCodeElimination` class uses live variable information to eliminate dead code:

- **analyze_block**: Processes a block by analyzing each instruction in reverse order [decompile/passes/dead_code.py:20-52](decompile/passes/dead_code.py:20-52)
- **analyze_assign**: Identifies and eliminates dead assignments [decompile/passes/dead_code.py:54-64](decompile/passes/dead_code.py:54-64)
- **update_live_vars_for_***: Updates the live variable set for different instruction types [decompile/passes/dead_code.py:66-129](decompile/passes/dead_code.py:66-129)

Key considerations in the implementation:
- Reference objects are handled conservatively, as they might be accessible outside the method
- Special handling for different instruction types (assign, jump, call, etc.)
- Handling of nested expressions with `ExprArg` objects

Sources: [decompile/passes/dead_code.py](decompile/passes/dead_code.py)

## Integration with the Optimization Pipeline

Data flow analyses are fundamental building blocks for the optimization passes in dayu's decompilation pipeline. They're particularly important during the transformation of Lower-Level IR (LLIR) to Middle-Level IR (MLIR) and MLIR to Higher-Level IR (HLIR).

```mermaid
flowchart TD
    LLIR["Low-Level IR"] --> RD["Reaching Definitions"]
    RD --> CP["Copy Propagation"]
    CP --> DU["Def-Use Analysis"]
    DU --> LVA["Live Variable Analysis"]
    LVA --> DCE["Dead Code Elimination"]
    DCE --> PO["Peephole Optimization"]
    PO --> MLIR["Mid-Level IR"]
    
    MLIR --> HigherPasses["Higher-level transformations"]
    HigherPasses --> HLIR["High-Level IR"]
    
    classDef ir fill:#eee,stroke:#333,stroke-width:1px
    classDef analysis fill:#eee,stroke:#333,stroke-width:1px
    classDef optimization fill:#eee,stroke:#333,stroke-width:1px
    class LLIR,MLIR,HLIR ir
    class RD,DU,LVA analysis
    class CP,DCE,PO optimization
```

**Diagram: Data Flow Analysis in the IR Transformation Pipeline**

Sources: [decompile/passes/reaching_def.py](decompile/passes/reaching_def.py), [decompile/passes/defuse.py](decompile/passes/defuse.py), [decompile/passes/dead_code.py](decompile/passes/dead_code.py)

## Challenges and Constraints

The implementation of data flow analyses in dayu addresses several challenges specific to decompilation:

1. **Reference Objects**: Special handling for reference objects (like array/object properties) that could be accessible outside the current method scope
2. **Nested Expressions**: Support for nested expressions through the `ExprArg` class
3. **Unknown Instructions**: Conservative assumptions for unknown bytecode instructions
4. **Fixed-Point Computation**: Iterative algorithms to compute dataflow solutions until a fixed point is reached
5. **Control Flow Recovery**: Integration with control flow analysis to ensure accurate data flow information

The analyses must balance precision with performance, as overly conservative assumptions can lead to suboptimal decompiled code, while overly aggressive assumptions might produce incorrect results.

Sources: [decompile/passes/reaching_def.py](decompile/passes/reaching_def.py), [decompile/passes/defuse.py](decompile/passes/defuse.py), [decompile/passes/dead_code.py](decompile/passes/dead_code.py)

## Summary

Data flow analysis in dayu provides the foundation for many optimization passes that transform the IR into increasingly higher-level and more readable code. The three main analyses—Reaching Definitions, Definition-Use, and Live Variable Analysis—work together to:

1. Track how variable values propagate through the program
2. Identify redundant assignments that can be eliminated
3. Detect dead code that can be removed
4. Provide information for variable allocation and other higher-level transformations

These analyses are essential for producing high-quality decompiled code that accurately represents the original program's behavior while being human-readable.

Sources: [decompile/passes/reaching_def.py](decompile/passes/reaching_def.py), [decompile/passes/defuse.py](decompile/passes/defuse.py), [decompile/passes/dead_code.py](decompile/passes/dead_code.py)

---

# Page: Copy Propagation

# Copy Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/copy_propagation.py](decompile/passes/copy_propagation.py)

</details>



Copy Propagation is an optimization pass in the dayu decompiler that replaces uses of a variable with its defining expression, improving code readability and enabling further optimizations. This pass operates at both the LLIR to MLIR and MLIR to HLIR transformation stages, with different constraints applied in each context.

For information about other data flow analysis techniques used in the decompiler, see [Data Flow Analysis](#5.1).

## Purpose and Context

Copy Propagation serves several key purposes in the decompilation pipeline:

1. Eliminates unnecessary temporary variables by propagating their values to usage sites
2. Simplifies the IR by removing redundant assignment operations
3. Exposes opportunities for other optimizations like Dead Code Elimination
4. Improves readability of the final pseudocode output

```mermaid
flowchart TD
    subgraph "IR Transformation Pipeline"
        direction LR
        
        llir["Low-Level IR"]
        mlir["Mid-Level IR"]
        hlir["High-Level IR"]
        
        llir -->|"LLIR to MLIR\nTransformation"| mlir
        mlir -->|"MLIR to HLIR\nTransformation"| hlir
        
        subgraph "Copy Propagation Contexts"
            direction TB
            
            constrained["Constrained Mode\nCopy Propagation"]
            unconstrained["Unconstrained Mode\nCopy Propagation"]
            
            constrained -.->|"Applied during"| llir_mlir["LLIR→MLIR"]
            unconstrained -.->|"Applied during"| mlir_hlir["MLIR→HLIR"]
        end
        
        llir_mlir -.-> mlir
        mlir_hlir -.-> hlir
    end
```

Sources: [decompile/passes/copy_propagation.py:15-19]()

## Algorithm Overview

The Copy Propagation algorithm works through several distinct phases:

```mermaid
flowchart LR
    collect["Collect\nCopies"] --> analyze["Analyze\nGen/Kill Sets"]
    analyze --> propagate["Compute\nReaching Copies"]
    propagate --> replace["Replace\nVariable Uses"]
    
    subgraph "Data Flow Analysis"
        analyze
        propagate
    end
```

### 1. Identify Copy Instructions

The algorithm first identifies all assignment instructions in the method that represent potential copies:
- Simple copies (`x = y`)
- Expression assignments (`x = y + z`)
- Function call results (`x = func()`)

These instructions are collected into a set for further processing.

Sources: [decompile/passes/copy_propagation.py:73-81]()

### 2. Gen/Kill Analysis

For each basic block, the algorithm analyzes which copy definitions are:
- Generated within the block (Gen set)
- Killed within the block (Kill set)

A copy is "killed" when any of its variables (source or destination) are redefined in the same block.

Sources: [decompile/passes/copy_propagation.py:31-71]()

### 3. Copy Propagation (Data Flow Analysis)

Using reverse post-order traversal of the control flow graph, the algorithm:
1. Initializes data flow sets for each block
2. Iteratively computes which copies reach each block (fixed-point algorithm)
3. Builds IN and OUT sets tracking copy availability at block boundaries

Sources: [decompile/passes/copy_propagation.py:137-168]()

### 4. Variable Replacement

Finally, the algorithm replaces variable uses with their definitions where possible:
1. For each copy instruction and each block it reaches
2. Find uses of the copied variable and replace with the defining expression
3. Apply safety checks to prevent semantically incorrect transformations
4. Remove the original copy instruction if all its uses are successfully replaced

Sources: [decompile/passes/copy_propagation.py:173-218]()

## Example Transformation

```mermaid
graph TB
    subgraph "Before Copy Propagation"
        B1["Block 1"]
        B2["Block 2"]
        
        B1 --> |"a = 5\nb = a\nc = b + 2"| B2
        B2 --> |"d = b * 3"| E1["..."]
    end
    
    subgraph "After Copy Propagation"
        B1a["Block 1"]
        B2a["Block 2"]
        
        B1a --> |"a = 5\nb = a\nc = a + 2"| B2a
        B2a --> |"d = a * 3"| E2["..."]
    end
```

Sources: [decompile/passes/copy_propagation.py:173-218]()

## Copy Propagation Modes

The Copy Propagation pass operates in two distinct modes:

| Mode | Description | Context | Constraints |
|------|-------------|---------|------------|
| Constrained | More restricted propagation | LLIR to MLIR | Only handles simple copies (`x = y`) |
| Unconstrained | More aggressive propagation | MLIR to HLIR | Handles all types of copies |

Sources: [decompile/passes/copy_propagation.py:16-18](), [decompile/passes/copy_propagation.py:180-182]()

## Implementation Details

### Core Components

```mermaid
classDiagram
    class CopyPropagation {
        +in_r
        +constrained
        +run_on_method(method)
        +analyze_gen_kill(block, copies, stop_on_insn)
        +collect_copies(method, stop_on_insn)
        +analyze_assign(insn, def_block, gen_block)
        +copy_propagation(method, rpo, gen, kill, copies)
        +replace_copies(copies, in_c, in_r)
        +replace_var_use(insn, copy)
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method(method)
    }
    
    class NAddressCode {
        +type
        +args
        +op
        +comment
        +erase_from_parent()
    }
    
    class IRMethod {
        +blocks
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    MethodPass <|-- CopyPropagation
    CopyPropagation ..> IRMethod : transforms
    CopyPropagation ..> IRBlock : analyzes
    CopyPropagation ..> NAddressCode : modifies
    IRMethod "1" *-- "many" IRBlock
    IRBlock "1" *-- "many" NAddressCode
```

Sources: [decompile/passes/copy_propagation.py:15-20]()

### Dependencies

Copy Propagation relies on:
- `ReachingDefinitions` for data flow information
- `ReversePostorder` for determining block traversal order

Sources: [decompile/passes/copy_propagation.py:10-11]()

## Safety Constraints

The algorithm applies various safety rules to prevent semantically incorrect transformations:

1. **Self-referential protection**: Prevents infinite recursion in cases like `acc = acc['xxx']`
2. **Lexical environment preservation**: Prevents incorrect elimination of lexical environment instructions
3. **Object creation protection**: Avoids propagating object constructors to prevent multiple object creations
4. **Reference object preservation**: Maintains references that could be accessed externally
5. **Definition protection**: Never replaces the left-hand side of an assignment

Sources: [decompile/passes/copy_propagation.py:245-310]()

## Performance Considerations

The algorithm includes performance-related TODOs:
- The current approach is noted as being "super slow" due to instruction-level copy propagation
- Multiple passes over the same instructions are performed repeatedly

This suggests potential future optimizations to improve the algorithm's efficiency.

Sources: [decompile/passes/copy_propagation.py:173-176]()

## Integration with the Decompilation Pipeline

```mermaid
flowchart TD
    subgraph "IR Transformation Stages"
        llir["Low-Level IR"]
        mlir["Mid-Level IR"]
        hlir["High-Level IR"]
    end
    
    subgraph "LLIR to MLIR Passes"
        ReachDef1["ReachingDefinitions"]
        CopyProp1["CopyPropagation\n(constrained=True)"]
        DefUse1["DefUseAnalysis"]
        LiveVar1["LiveVariableAnalysis"]
        DeadCode1["DeadCodeElimination"]
        Peephole1["PeepholeOptimization"]
    end
    
    subgraph "MLIR to HLIR Passes"
        ReachDef2["ReachingDefinitions"]
        CopyProp2["CopyPropagation\n(constrained=False)"]
        DefUse2["DefUseAnalysis"]
        LiveVar2["LiveVariableAnalysis"]
        DeadCode2["DeadCodeElimination"]
        Peephole2["PeepholeOptimization"]
    end
    
    llir --> ReachDef1
    ReachDef1 --> CopyProp1
    CopyProp1 --> DefUse1
    DefUse1 --> LiveVar1
    LiveVar1 --> DeadCode1
    DeadCode1 --> Peephole1
    Peephole1 --> mlir
    
    mlir --> ReachDef2
    ReachDef2 --> CopyProp2
    CopyProp2 --> DefUse2
    DefUse2 --> LiveVar2
    LiveVar2 --> DeadCode2
    DeadCode2 --> Peephole2
    Peephole2 --> hlir
```

Sources: [decompile/passes/copy_propagation.py:15-18]()

## Relationship to Other Optimization Passes

Copy Propagation works in concert with other optimization passes:

1. **Reaching Definitions**: Provides necessary data flow information for determining which definitions reach which uses
2. **Dead Code Elimination**: Often benefits from Copy Propagation by identifying code that becomes unreachable
3. **Variable Allocation**: Operates after Copy Propagation has simplified variable usage patterns

The effectiveness of Copy Propagation directly impacts the quality of subsequently generated code in the decompilation pipeline.

Sources: [decompile/passes/copy_propagation.py:10](), [decompile/passes/copy_propagation.py:173-218]()

---

# Page: Variable Allocation

# Variable Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/var_alloc.py](decompile/passes/var_alloc.py)

</details>



## Purpose and Scope

Variable Allocation is a critical optimization pass in the dayu decompiler that transforms register-based representations (registers, accumulators, and temporaries) into named variables in the final pseudocode output. This transformation makes the decompiled code significantly more readable by replacing low-level constructs with meaningful variable names.

This page focuses on the variable allocation process that occurs during the HLIR (High-Level IR) to Pseudocode transformation stage. For information about other optimization passes, see [Data Flow Analysis](#5.1) or [Copy Propagation](#5.2).

## Position in the Decompilation Pipeline

Variable allocation is one of the final transformations applied to the code before generating human-readable pseudocode:

```mermaid
flowchart LR
    hlir["High-Level IR"] --> VarAlloc["VariableAllocation"]
    VarAlloc --> PropAccess["PropAccessPrettify"]
    PropAccess --> MethodCall["MethodCallPrettify"]
    MethodCall --> ControlFlow["ControlFlowStructuring"]
    ControlFlow --> pseudocode["Pseudocode"]
    
    classDef phase stroke-width:2px
    class VarAlloc phase
```

Sources: [decompile/passes/var_alloc.py:7-11]()

## Variable Allocation Process

The variable allocation process transforms various types of low-level constructs into named variables:

```mermaid
flowchart TD
    subgraph "Input IR Constructs"
        acc["Accumulator (acc)"]
        reg["Register (reg)"]
        tmp["Temporary (tmp)"]
        expr["Expression (expr)"]
        lexenv["Lexical Environment (lexenv)"]
    end
    
    subgraph "VariableAllocation"
        process["Process Arguments"]
        map["reg2var_map"]
        allocVar["Allocate Variable (v0, v1, ...)"]
        specialHandling["Special Handling for Function Args"]
    end
    
    subgraph "Output IR Constructs"
        var["Named Variables"]
        decl["Variable Declarations"]
    end
    
    acc --> process
    reg --> process
    tmp --> process
    expr --> process
    lexenv --> process
    
    process --> map
    map --> allocVar
    allocVar --> var
    
    reg --> specialHandling
    specialHandling --> var
    
    var --> decl
```

Sources: [decompile/passes/var_alloc.py:23-71]()

## Implementation Details

The Variable Allocation pass is implemented in the `VariableAllocation` class, which extends the `MethodPass` base class.

### Core Components

- **reg2var_map**: Dictionary that maps registers, accumulators, and temporaries to variables
- **cur_var_no**: Counter for generating unique variable names (v0, v1, ...)
- **rename_func_args**: Flag to control whether function arguments should be renamed

Sources: [decompile/passes/var_alloc.py:7-11]()

### Processing Different Argument Types

The variable allocation pass handles different types of arguments as follows:

| Argument Type | Processing |
|--------------|------------|
| `acc` (accumulator) | Mapped to a variable (e.g., `v0`) |
| `reg` (register) | Non-argument registers mapped to variables (e.g., `v1`) |
| `reg` (function arguments) | Special handling: `a0` → `FunctionObject`, `a1` → `NewTarget`, `a2` → `this`, others → `a0`, `a1`, etc. |
| `tmp` (temporary) | Mapped to a variable (e.g., `v2`) |
| `expr` (expression) | Recursively processes all arguments within the expression |
| `lexenv` (lexical environment) | Added to mapping but preserved as-is |

Sources: [decompile/passes/var_alloc.py:32-71]()

```mermaid
sequenceDiagram
    participant VarAlloc as "VariableAllocation"
    participant Method as "IRMethod"
    participant Block as "IRBlock"
    participant Insn as "NAddressCode"
    participant Arg as "Argument"
    
    VarAlloc->>Method: run_on_method(method)
    loop For each block
        Method->>Block: process
        loop For each instruction
            Block->>Insn: process
            loop For each argument
                Insn->>Arg: extract
                Arg->>VarAlloc: process_arg()
                alt arg.type == "acc"
                    VarAlloc->>VarAlloc: Map acc to variable
                else arg.type == "reg"
                    alt reg is function arg (a0, a1, a2, ...)
                        VarAlloc->>VarAlloc: Special handling
                    else regular register
                        VarAlloc->>VarAlloc: Map reg to variable
                    end
                else arg.type == "tmp"
                    VarAlloc->>VarAlloc: Map tmp to variable
                else arg.type == "expr"
                    VarAlloc->>VarAlloc: Recursively process expr args
                else arg.type == "lexenv"
                    VarAlloc->>VarAlloc: Add to mapping
                end
            end
        end
    end
    VarAlloc->>Method: add_declarations(method)
```

Sources: [decompile/passes/var_alloc.py:13-31]()

### Variable Name Generation

Variables are named using a simple scheme:
- Regular variables: `v0`, `v1`, `v2`, etc.
- Function arguments: `FunctionObject`, `NewTarget`, `this`, `a0`, `a1`, etc.

The method `alloc_var()` is responsible for generating new variable names:

```python
def alloc_var(self):
    self.cur_var_no += 1
    return f'v{self.cur_var_no}'
```

Sources: [decompile/passes/var_alloc.py:73-75]()

### Adding Variable Declarations

After all variable mappings are established, a declaration statement is added at the beginning of the method:

```
let v0, v1, v2, ...
```

Function arguments are excluded from these declarations as they are handled separately.

Sources: [decompile/passes/var_alloc.py:77-85]()

## Example Transformation

Here's an illustrative example of how variable allocation transforms IR code:

### Before Variable Allocation:
```
// Low-level IR with registers and temporaries
acc = 10
reg1 = acc + 5
tmp1 = reg1 * 2
a3 = tmp1
```

### After Variable Allocation:
```
// High-level IR with named variables
let v0, v1, v2
v0 = 10
v1 = v0 + 5
v2 = v1 * 2
a0 = v2
```

In this example:
- `acc` became `v0`
- `reg1` became `v1`
- `tmp1` became `v2`
- `a3` (a function argument) became `a0` (shifted index)

Sources: [decompile/passes/var_alloc.py:32-71](), [decompile/passes/var_alloc.py:77-85]()

## Integration with Other Passes

Variable Allocation is part of the HLIR to Pseudocode transformation phase and works in coordination with:

1. Property Access Prettification
2. Method Call Prettification
3. Control Flow Structuring

These passes collectively transform the High-Level IR into readable pseudocode.

Sources: [decompile/passes/var_alloc.py]()

---

# Page: Peephole Optimization

# Peephole Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/peephole_opt.py](decompile/passes/peephole_opt.py)

</details>



## Introduction

Peephole optimization is a local optimization technique in the dayu decompiler that examines small sequences of instructions (the "peephole") and replaces them with more efficient or readable equivalents. This page documents the peephole optimization pass implemented in dayu, which operates during both the LLIR to MLIR and MLIR to HLIR transformation stages. For information about other optimization techniques, see [Data Flow Analysis](#5.1) and [Copy Propagation](#5.2).

Sources: [decompile/passes/peephole_opt.py:8-171]()

## Optimization Flow

Peephole optimization in dayu is applied after other optimization passes like reaching definitions, copy propagation, and dead code elimination. It serves as a cleanup phase to eliminate redundancies and simplify code patterns that other passes might have introduced or failed to optimize.

```mermaid
flowchart LR
    subgraph "Optimization Pipeline"
        direction LR
        ReachDef["ReachingDefinitions"] --> CopyProp["CopyPropagation"]
        CopyProp --> DefUse["DefUseAnalysis"]
        DefUse --> LiveVar["LiveVariableAnalysis"]
        LiveVar --> DeadCode["DeadCodeElimination"]
        DeadCode --> Peephole["PeepholeOptimization"]
    end
```

Sources: [decompile/passes/peephole_opt.py:8-14]()

## Implementation Overview

The peephole optimization pass is implemented as the `PeepholeOptimization` class, which inherits from `MethodPass`. It operates on `IRMethod` objects, examining each basic block and making local transformations where applicable.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    class PeepholeOptimization {
        -out_l
        -constrained: bool
        +run_on_method(method: IRMethod)
        -eliminate_redundant_load_store(block: IRBlock)
        -eliminate_stld_lexvar_pattern(idx, insn, block_insns_copy)
        -check_lexvar_opt_pattern(idx, insn, block_insns_copy)
        -collapse_cond_jump(block: IRBlock)
    }
    
    MethodPass <|-- PeepholeOptimization
```

The optimization pass iteratively applies transformations to each basic block until no more changes can be made, ensuring that all possible optimizations within the scope of the pass are applied.

Sources: [decompile/passes/peephole_opt.py:8-25]()

## Optimization Modes

The peephole optimization pass operates in two modes:

1. **Constrained Mode**: Used during the LLIR to MLIR transformation stage. In this mode, certain optimizations are limited to maintain the structural constraints of the IR format, preventing the creation of complex expressions that might complicate subsequent analysis.

2. **Unconstrained Mode**: Used during the MLIR to HLIR transformation stage. This mode allows more aggressive optimizations that prioritize code readability over format preservation.

The mode is controlled by the `constrained` parameter passed to the constructor.

Sources: [decompile/passes/peephole_opt.py:9-11](), [decompile/passes/peephole_opt.py:36-50]()

## Optimization Techniques

### Redundant Load-Store Elimination

This is the primary optimization performed by the pass, handling several common patterns of inefficient code:

```mermaid
flowchart TD
    subgraph "Peephole Patterns"
        direction LR
        
        subgraph "Case 0: Self-Assignment"
            s0a["a = a"] --> s0b["(eliminated)"]
        end
        
        subgraph "Case 1: Redundant Copy Pair"
            s1a["a = b\nb = a"] --> s1b["a = b"]
        end
        
        subgraph "Case 2: Property Access Collapse"
            s2a["a = b\na = a['xxx']"] --> s2b["a = b['xxx']"]
        end
        
        subgraph "Case 3: Assignment Chain"
            s3a["a = b\nc = a"] --> s3b["c = b"]
        end
        
        subgraph "Case 4: Property Chain"
            s4a["a = b\nc = a['xxx']"] --> s4b["c = b['xxx']"]
        end
        
        subgraph "Case 5: Property Assignment"
            s5a["a = b\na['xxx'] = c"] --> s5b["b['xxx'] = c"]
        end
    end
```

The optimization method applies these transformations iteratively to each basic block, ensuring that even complex patterns that result from multiple optimizations are properly handled.

Sources: [decompile/passes/peephole_opt.py:26-108]()

#### Implementation Details

The redundant load-store elimination algorithm:

1. Creates a copy of the block's instructions to safely iterate and modify
2. Examines each instruction in sequence, starting from the second instruction
3. Checks for matching patterns among defined optimization cases
4. For cases 3-5, performs liveness analysis to ensure the eliminated variable is not used later
5. In constrained mode, avoids creating chained reference objects that would break the three-argument form of ASSIGN instructions

The optimization is particularly careful about handling operators on the right-hand side, ensuring that operations are preserved when collapsing instruction sequences.

Sources: [decompile/passes/peephole_opt.py:26-108]()

### Lexical Variable Pattern Elimination

This specialized optimization targets patterns related to lexical environment variables, which are common in JavaScript-like languages. It identifies and eliminates redundant get/set operations on lexical environment variables:

```mermaid
flowchart LR
    subgraph "Before Optimization"
        direction TB
        b1["lexenv = func:__get_lexenv__(xxx)"]
        b2["lexenv[yyy] = acc"]
        b3["lexenv = func:__get_lexenv__(xxx)"]
        b4["acc = lexenv[yyy]"]
        
        b1 --> b2 --> b3 --> b4
    end
    
    subgraph "After Optimization"
        direction TB
        a1["lexenv = func:__get_lexenv__(xxx)"]
        a2["lexenv[yyy] = acc"]
        
        a1 --> a2
    end
```

This optimization eliminates redundant load operations when a value is stored to a lexical variable and then immediately loaded back, which commonly occurs in compiled JavaScript-like code.

Sources: [decompile/passes/peephole_opt.py:110-146]()

### Conditional Jump Optimization

This optimization simplifies conditional jumps by collapsing sequences that compare a value and then jump based on that comparison:

```mermaid
flowchart LR
    subgraph "Before Optimization"
        direction TB
        b1["acc = acc == true"]
        b2["if acc != 0 jump xxx"]
        
        b1 --> b2
    end
    
    subgraph "After Optimization"
        direction TB
        a1["if acc == true jump xxx"]
    end
```

This optimization makes the code more readable by directly expressing the condition in the jump instruction rather than splitting it across multiple instructions.

Sources: [decompile/passes/peephole_opt.py:148-171]()

## Integration in the Decompilation Pipeline

The peephole optimization pass is applied twice in the decompilation pipeline:

1. In the LLIR to MLIR transformation (constrained mode)
2. In the MLIR to HLIR transformation (unconstrained mode)

```mermaid
flowchart TD
    subgraph "Decompilation Pipeline"
        direction TB
        RawIR["Raw IR"] --> LLIR["Low-Level IR"]
        
        subgraph "LLIR to MLIR"
            direction TB
            llir["LLIR"] --> dataflow1["Data Flow Analysis"] 
            dataflow1 --> dce1["Dead Code Elimination"]
            dce1 --> peep1["PeepholeOptimization\n(constrained=True)"]
            peep1 --> mlir["MLIR"]
        end
        
        subgraph "MLIR to HLIR"
            direction TB
            mlir2["MLIR"] --> dataflow2["Data Flow Analysis"]
            dataflow2 --> dce2["Dead Code Elimination"]
            dce2 --> peep2["PeepholeOptimization\n(constrained=False)"]
            peep2 --> hlir["HLIR"]
        end
        
        LLIR --> llir
        mlir --> mlir2
        hlir --> Pseudocode["Pseudocode"]
    end
```

In each stage, peephole optimization serves as a cleanup phase after more extensive optimizations, helping to simplify the code and improve its readability before the next transformation stage.

Sources: [decompile/passes/peephole_opt.py:8-14]()

## Summary

Peephole optimization in dayu:

1. Operates on small sequences of instructions to improve code quality
2. Eliminates redundant load-store operations
3. Optimizes lexical variable access patterns
4. Simplifies conditional jumps
5. Runs in both constrained (LLIR→MLIR) and unconstrained (MLIR→HLIR) modes
6. Serves as a cleanup pass after more complex optimizations

This optimization pass plays a crucial role in producing more readable and efficient pseudocode output from the decompilation process.

Sources: [decompile/passes/peephole_opt.py:8-171]()

---

# Page: Code Prettification

# Code Prettification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/method_call_prettify.py](decompile/passes/method_call_prettify.py)
- [decompile/passes/prop_access_prettify.py](decompile/passes/prop_access_prettify.py)

</details>



## Purpose and Scope

Code Prettification in the dayu decompiler refers to a set of transformation passes that improve the readability of the generated pseudocode without changing its functionality. These passes focus on transforming internal representations of method calls and property accesses into forms that are more intuitive for human readers. 

While the previous optimization passes ([Peephole Optimization](#5.4)) focus on optimizing the code structure, the prettification passes are specifically concerned with making the final pseudocode more readable and idiomatic.

## Overview of Prettification Passes

Dayu implements two main prettification passes that are applied during the final transformation stage from High-Level IR (HLIR) to pseudocode:

1. **Property Access Prettification**: Transforms property access notation from bracket form to dot notation where appropriate
2. **Method Call Prettification**: Simplifies method call syntax by removing internal implementation arguments

These passes operate on the IR representation just before the final pseudocode generation.

```mermaid
flowchart LR
    subgraph "HLIR to Pseudocode"
        hlir["High-Level IR"] --> VarAlloc["VariableAllocation"]
        VarAlloc --> PropAccess["PropAccessPrettify"]
        PropAccess --> MethodCall["MethodCallPrettify"]
        MethodCall --> ControlFlow["ControlFlowStructuring"]
        ControlFlow --> pseudocode["Pseudocode"]
    end
```

Sources: Based on the system architecture diagram provided and the pass implementation files.

## Property Access Prettification

The `PropAccessPrettify` pass transforms property access with bracket notation to the more readable dot notation where appropriate.

### Transformation Rules

The pass applies the following transformation:
```
object['propertyName'] → object.propertyName
```

However, this transformation is only applied when:
1. The property name is a valid JavaScript identifier
2. The property name is not a JavaScript reserved word

### Implementation Details

The `PropAccessPrettify` class implements this logic by recursively examining all instruction arguments in each block, looking for property access patterns that can be simplified.

```mermaid
flowchart TD
    Start["Start"] --> Iterate["Iterate over blocks"]
    Iterate --> Insns["Iterate over instructions"]
    Insns --> Args["Iterate over arguments"]
    Args --> IsField{"Is a field access?"}
    IsField -- "No" --> NextArg["Next argument"]
    IsField -- "Yes" --> ValidName{"Is valid JS property name?"}
    ValidName -- "No" --> NextArg
    ValidName -- "Yes" --> Transform["Transform to dot notation"]
    Transform --> NextArg
    NextArg -.-> Args
    Args -.-> Insns
    Insns -.-> Iterate
    Iterate --> End["End"]
```

Sources: [decompile/passes/prop_access_prettify.py:9-50]()

The validation of JavaScript property names is performed using a regular expression pattern that ensures the name starts with a letter, underscore, or dollar sign, and is followed by letters, numbers, underscores, or dollar signs. Reserved words are explicitly excluded.

## Method Call Prettification

The `MethodCallPrettify` pass simplifies method calls by removing internal implementation details that aren't relevant to understanding the code.

### Transformation Rules

The pass applies the following transformation:
```
result = func(FunctionObject, NewTarget, this, arg1, arg2) → result = func(this, arg1, arg2)
```

This makes the method calls more readable by removing the `FunctionObject` and `NewTarget` arguments that are internal implementation details of the Ark runtime.

### Implementation Details

The `MethodCallPrettify` class iterates through all instructions in each block, specifically targeting CALL-type instructions and modifying their argument list.

```mermaid
flowchart TD
    Start["Start"] --> Iterate["Iterate over blocks"]
    Iterate --> Insns["Iterate over instructions"]
    Insns --> IsCall{"Is a CALL instruction?"}
    IsCall -- "No" --> NextInsn["Next instruction"]
    IsCall -- "Yes" --> HasArgs{"Has at least 4 arguments?"}
    HasArgs -- "No" --> NextInsn
    HasArgs -- "Yes" --> CheckArgs{"Args[2] is FunctionObject AND\n Args[3] is NewTarget?"}
    CheckArgs -- "No" --> NextInsn
    CheckArgs -- "Yes" --> RemoveArgs["Remove FunctionObject and NewTarget\n from argument list"]
    RemoveArgs --> NextInsn
    NextInsn -.-> Insns
    Insns -.-> Iterate
    Iterate --> End["End"]
```

Sources: [decompile/passes/method_call_prettify.py:7-22]()

## Integration with the Decompiler

Both prettification passes are integrated into the decompilation pipeline as method passes. They are typically applied after variable allocation but before control flow structuring, as shown in the HLIR to Pseudocode transformation diagram.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class PropAccessPrettify {
        +run_on_method(method: IRMethod)
        +run_on_block(block: IRBlock)
        +is_valid_js_property_name(prop_name)
        +prop_access_bracket_to_dot(arg)
    }
    
    class MethodCallPrettify {
        +run_on_method(method: IRMethod)
        +run_on_block(block: IRBlock)
    }
    
    MethodPass <|-- PropAccessPrettify
    MethodPass <|-- MethodCallPrettify
```

Sources: [decompile/passes/prop_access_prettify.py:9-50](), [decompile/passes/method_call_prettify.py:7-22]()

Both classes inherit from the `MethodPass` abstract class, which provides the interface for passes that operate on IR methods. Each implements its own `run_on_method` method that iterates through the blocks of the method and applies specific transformations.

## Example Transformations

### Property Access Prettification

| Before Transformation | After Transformation |
|-----------------------|----------------------|
| `obj['propertyName']` | `obj.propertyName`   |
| `obj['property-name']`| `obj['property-name']` (unchanged, not a valid identifier) |
| `obj['if']`          | `obj['if']` (unchanged, reserved word) |

### Method Call Prettification

| Before Transformation | After Transformation |
|-----------------------|----------------------|
| `result = func(FunctionObject, NewTarget, this, arg1, arg2)` | `result = func(this, arg1, arg2)` |
| `result = func(arg1, arg2)` | `result = func(arg1, arg2)` (unchanged, no FunctionObject/NewTarget) |

These transformations significantly improve the readability of the decompiled code, making it more closely resemble code that a human would write, while preserving the original functionality.

---

# Page: Control Flow Structuring

# Control Flow Structuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/control_flow_structuring.py](decompile/passes/control_flow_structuring.py)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



Control Flow Structuring is a critical component of the dayu decompiler responsible for recovering high-level control flow constructs (such as if-statements, loops, and switch cases) from the Control Flow Graph (CFG). This pass transforms the flat, unstructured representation of code into a hierarchical structure that resembles human-written code, which is essential for producing readable pseudocode output.

This page details the structural analysis algorithm implementation used in dayu, which is based on the approach described in "Advanced Compiler Design and Implementation" by Steven S. Muchnick.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1). For details on how Control Flow Graphs are constructed, see [Control Flow Graph](#2.3).

Sources: [decompile/passes/control_flow_structuring.py:23-30](), [docs/how_it_works.md:142-166]()

## Algorithm Overview

The structural analysis algorithm used for control flow structuring follows an iterative region-based approach:

1. Find dominators in the control flow graph
2. Perform a post-order traversal of the CFG
3. Identify regions (patterns) in the CFG
4. Reduce (or collapse) identified regions into single nodes
5. Repeat steps 2-4 until the entire CFG is reduced to a single node

The key insight behind this approach is that common control flow structures like if-statements and loops create recognizable patterns in the control flow graph. By identifying and reducing these patterns iteratively, we can reconstruct the original high-level control structures.

```mermaid
flowchart TD
    subgraph "Control Flow Structuring Algorithm"
        A["Find Dominators"] --> B["Post-order Traversal"]
        B --> C["Identify Region"]
        C --> D{"Region Type?"}
        D -->|"Acyclic"| E["Reduce to Block, IfThen, or IfThenElse"]
        D -->|"Cyclic"| F["Reduce to SelfLoop, WhileLoop, or NaturalLoop"]
        E --> G{"More to process?"}
        F --> G
        G -->|"Yes"| B
        G -->|"No"| H["Structured Pseudocode"]
    end
```

Sources: [decompile/passes/control_flow_structuring.py:123-157](), [docs/how_it_works.md:142-166]()

## Region Types

The algorithm identifies two major categories of regions:

### Acyclic Regions

Acyclic regions are control flow patterns that don't contain cycles:

1. **Block**: Sequential blocks with one entry and one exit
2. **IfThen**: Conditional branch with one taken path
3. **IfThenElse**: Conditional branch with two possible paths

### Cyclic Regions

Cyclic regions are control flow patterns that contain cycles (loops):

1. **SelfLoop**: A basic block that jumps back to itself
2. **WhileLoop**: A loop with a condition at the beginning
3. **NaturalLoop**: A general loop structure with one entry point

```mermaid
flowchart TD
    subgraph "Acyclic Regions"
        subgraph "Block"
            B1["Block 1"] --> B2["Block 2"] --> B3["Block 3"]
        end
        
        subgraph "IfThen"
            I1["Condition"] -->|"True"| I2["Then Block"]
            I1 -->|"False"| I3["Exit"]
            I2 --> I3
        end
        
        subgraph "IfThenElse"
            E1["Condition"] -->|"True"| E2["Then Block"]
            E1 -->|"False"| E3["Else Block"]
            E2 --> E4["Exit"]
            E3 --> E4
        end
    end
    
    subgraph "Cyclic Regions"
        subgraph "SelfLoop"
            S1["Loop Block"] --> S1
        end
        
        subgraph "WhileLoop"
            W1["Loop Header"] -->|"Condition True"| W2["Loop Body"]
            W2 --> W1
            W1 -->|"Condition False"| W3["Exit"]
        end
        
        subgraph "NaturalLoop"
            N1["Entry"] --> N2["Loop Body"]
            N2 --> N3["Back Edge Source"]
            N3 --> N1
            N1 -->|"Exit Condition"| N4["Exit"]
        end
    end
```

Sources: [decompile/passes/control_flow_structuring.py:11-20](), [decompile/passes/control_flow_structuring.py:165-225]()

## Implementation

The `ControlFlowStructuring` class is implemented as a `MethodPass` and operates on the high-level IR representation. It's designed to be used in the final stages of decompilation once all optimizations have been applied.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class ControlFlowStructuring {
        -struct_of: dict
        -struct_type: dict
        -structures: OrderedSet
        -struct_nodes: dict
        -dominators: dict
        +run_on_method(method: IRMethod)
        -structural_analysis(method: IRMethod)
        -find_dominators(method: IRMethod, reverse_graph: bool)
        -acyclic_region_type(node: IRBlock, nset: OrderedSet)
        -cyclic_region_type(node: IRBlock, nset: OrderedSet)
        -reduce(method: IRMethod, rtype: RegionType, node_set: OrderedSet)
        -create_node_with_rtype(parent_method: IRMethod, node_set: OrderedSet, rtype: RegionType)
        -replace(method: IRMethod, node: IRBlock, node_set: OrderedSet)
    }
    
    class RegionType {
        <<enumeration>>
        Block
        IfThen
        IfThenElse
        Case
        Proper
        SelfLoop
        WhileLoop
        NaturalLoop
        Improper
    }
    
    MethodPass <|-- ControlFlowStructuring
    ControlFlowStructuring --> RegionType
```

Sources: [decompile/passes/control_flow_structuring.py:23-46]()

### Key Methods

The implementation contains several key methods:

1. **run_on_method()**: Entry point for the control flow structuring process
2. **structural_analysis()**: Main algorithm implementation
3. **find_dominators()**: Computes dominance relationships between blocks
4. **acyclic_region_type()**: Identifies acyclic regions (if statements, sequential blocks)
5. **cyclic_region_type()**: Identifies cyclic regions (loops)
6. **reduce()**: Transforms a region into a single block with the appropriate structure
7. **create_node_with_rtype()**: Creates a new node with the appropriate structured code
8. **replace()**: Updates the CFG by replacing the region with the new structured node

Sources: [decompile/passes/control_flow_structuring.py:45-486]()

## Structural Analysis Process

The structural analysis algorithm begins with finding dominators, which is a fundamental property used to identify back edges and loops in the control flow graph. A block X dominates block Y if all paths from the entry point to Y must go through X.

### Finding Dominators

The dominator finding algorithm builds a set of dominators for each block in the control flow graph. This information is essential for identifying cycles and proper regions.

```python
dominators = {
    block1: {block1},                       # A block always dominates itself
    block2: {block1, block2},               # If block1 is the entry point
    block3: {block1, block3},               # Block3 is dominated by block1 and itself
    # ...
}
```

Sources: [decompile/passes/control_flow_structuring.py:78-115]()

### Region Identification and Reduction

After finding dominators, the algorithm traverses the CFG in post-order, which helps ensure inner regions are processed before outer ones. For each node encountered:

1. Try to identify an acyclic region starting from this node
2. If none is found, try to identify a cyclic region
3. If a region is identified, reduce it to a single node and update the CFG

When a region is reduced, a new block is created that contains the structured code representing that region. For example, a WhileLoop region is transformed into a block containing a while statement with the loop condition and body.

```mermaid
flowchart TD
    subgraph "Before Reduction" 
        A1["Header"] -->|"Condition True"| B1["Body"]
        B1 --> A1
        A1 -->|"Condition False"| C1["Exit"]
    end
    
    subgraph "After Reduction"
        A2["while (condition) {
            body statements
        }"] --> C2["Exit"]
    end
```

Sources: [decompile/passes/control_flow_structuring.py:227-468]()

## Region Type Examples

### IfThen Region

An IfThen region consists of a conditional block that branches to a "then" block when a condition is true, and to an exit block when the condition is false.

```mermaid
flowchart TD
    subgraph "IfThen Region Pattern"
        A["Condition Block"] -->|"Condition True"| B["Then Block"]
        A -->|"Condition False"| C["Exit Block"]
        B --> C
    end
```

When this pattern is identified, it's transformed into a single block with an if statement:

```
if (condition) {
    then block statements
}
```

Sources: [decompile/passes/control_flow_structuring.py:345-386]()

### WhileLoop Region

A WhileLoop region consists of a header block that checks a condition, a body block that executes when the condition is true, and an exit block that's reached when the condition is false.

```mermaid
flowchart TD
    subgraph "WhileLoop Region Pattern"
        A["Header Block"] -->|"Condition True"| B["Body Block"]
        B --> A
        A -->|"Condition False"| C["Exit Block"]
    end
```

When this pattern is identified, it's transformed into a single block with a while loop:

```
while (condition) {
    body block statements
}
```

Sources: [decompile/passes/control_flow_structuring.py:240-295]()

### SelfLoop Region

A SelfLoop region is the simplest form of loop where a block jumps back to itself.

```mermaid
flowchart TD
    subgraph "SelfLoop Region Pattern"
        A["Loop Block"] --> A
    end
```

This is transformed into a do-while(true) loop:

```
do {
    loop block statements
} while (true);
```

Sources: [decompile/passes/control_flow_structuring.py:332-344]()

## Limitations and Future Work

Currently, the implementation does not handle improper regions, which are regions that don't fit into any of the predefined patterns. As mentioned in the code:

```
# FIXME: handle Improper regions
```

Improper regions typically require edge splitting techniques, where certain edges are removed and replaced with goto statements to transform the improper region into a proper one.

Additionally, the current implementation doesn't handle more complex control structures like switch-case statements (although there is a RegionType.Case enum value defined).

Future enhancements could include:
1. Support for improper regions
2. Recognition of switch-case patterns
3. Optimization of the generated structured code

Sources: [decompile/passes/control_flow_structuring.py:219]()

## Integration with the Decompilation Pipeline

Control Flow Structuring is one of the final passes in the decompilation pipeline, applied during the HLIR to Pseudocode transformation stage. It operates after variable allocation but before the final code generation.

```mermaid
flowchart LR
    subgraph "HLIR to Pseudocode Stage"
        VarAlloc["Variable Allocation"] --> PropAccess["Property Access Prettify"] 
        PropAccess --> MethodCall["Method Call Prettify"]
        MethodCall --> ControlFlow["Control Flow Structuring"]
        ControlFlow --> Pseudocode["Final Pseudocode"]
    end
```

By this stage, the code has already gone through extensive optimization and transformation, making it easier to identify control flow patterns accurately.

Sources: [docs/how_it_works.md:141-166]()

---

# Page: Region Identification

# Region Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/control_flow_structuring.py](decompile/passes/control_flow_structuring.py)

</details>



## Overview

Region identification is a crucial step in the control flow structuring process of the dayu decompiler. This process analyzes the Control Flow Graph (CFG) of a method and identifies regions that can be converted into high-level control flow structures such as sequences, if statements, and loops. Region identification works in tandem with [Region Reduction](#6.2) to progressively transform the low-level CFG into readable high-level code.

The region identification process in dayu is based on the structural analysis algorithm described in Steven S. Muchnick's book *Advanced Compiler Design and Implementation*. It works by systematically identifying structured regions in the CFG and reducing them to single nodes until the entire graph is reduced to a single node representing the complete method.

Sources: [decompile/passes/control_flow_structuring.py:23-32]()

## Region Types

The decompiler recognizes several types of regions that represent different control flow structures. These are defined in the `RegionType` enum:

```mermaid
classDiagram
    class RegionType {
        Block
        IfThen
        IfThenElse
        Case
        Proper
        SelfLoop
        WhileLoop
        NaturalLoop
        Improper
    }
    note for RegionType "Enum representing different\ncontrol flow structures"
```

| Region Type | Description |
|-------------|-------------|
| Block | A sequence of instructions with no branching |
| IfThen | A conditional branch with only a "then" path |
| IfThenElse | A conditional branch with both "then" and "else" paths |
| Case | A switch/case statement (multi-way branch) |
| Proper | A properly structured region that follows hierarchical nesting |
| SelfLoop | A loop that jumps back to itself (do-while loop) |
| WhileLoop | A conditional loop (with test at the beginning) |
| NaturalLoop | A detected loop structure in the CFG |
| Improper | A region that doesn't conform to standard structured patterns |

Sources: [decompile/passes/control_flow_structuring.py:11-20]()

## Identification Process

The region identification process operates in two main phases: acyclic region identification and cyclic region identification. The process is iterative, reducing the graph progressively until it can't be reduced further.

```mermaid
flowchart TD
    A["Start Region Identification"] --> B["Find Dominators"]
    B --> C["Perform DFS Post-order Traversal"]
    C --> D["Process Blocks in Post-order"]
    D --> E{"Try to Identify\nAcyclic Region"}
    E -->|"Found"| F["Reduce Region"]
    E -->|"Not Found"| G{"Try to Identify\nCyclic Region"}
    G -->|"Found"| F
    G -->|"Not Found"| H["Move to Next Block"]
    H --> E
    F --> I{"More Blocks\nto Process?"}
    I -->|"Yes"| D
    I -->|"No"| J["End Region Identification"]
```

The central method implementing this process is `structural_analysis`:

Sources: [decompile/passes/control_flow_structuring.py:123-155]()

## Acyclic Region Identification

Acyclic regions are control flow patterns that do not contain cycles (loops). The decompiler identifies three types of acyclic regions: Block, IfThen, and IfThenElse.

```mermaid
flowchart TD
    A["acyclic_region_type()"] --> B{"Check for\nBlock Region"}
    B -->|"Found"| C["Return Block"]
    B -->|"Not Found"| D{"Check for\nIfThen Region"}
    D -->|"Found"| E["Return IfThen"]
    D -->|"Not Found"| F{"Check for\nIfThenElse Region"}
    F -->|"Found"| G["Return IfThenElse"]
    F -->|"Not Found"| H["Return None"]
```

### Block Region Identification

A Block region is a simple sequence of instructions with straightforward flow from one block to the next. The algorithm identifies Block regions by looking for connected nodes where:

1. The region contains at least two blocks
2. The flow between blocks is linear (each block has one successor and one predecessor)

### Conditional Region Identification

The algorithm identifies two types of conditional branching structures:

1. **IfThen Region**: A node with two successors where one successor has only one predecessor and eventually flows into the other successor.

```mermaid
flowchart TD
    A["Condition Node"] --> B["Then Block"]
    A --> C["Continue Block"]
    B --> C
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

2. **IfThenElse Region**: A node with two successors, each having only one predecessor, and both successors flowing into the same block.

```mermaid
flowchart TD
    A["Condition Node"] --> B["Then Block"]
    A --> C["Else Block"]
    B --> D["Continue Block"]
    C --> D
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: [decompile/passes/control_flow_structuring.py:165-210]()

## Cyclic Region Identification

Cyclic regions are control flow patterns that contain cycles (loops). The algorithm identifies several types of loop structures:

```mermaid
flowchart TD
    A["cyclic_region_type()"] --> B{"Single Node\nSelf Loop?"}
    B -->|"Yes"| C["Return SelfLoop"]
    B -->|"No"| D{"While Loop\nPattern?"}
    D -->|"Yes"| E["Return WhileLoop"]
    D -->|"No"| F["Return NaturalLoop"]
```

### SelfLoop Region

A SelfLoop is the simplest form of loop, where a single node has an edge that points back to itself. This is typically translated into a "do-while(true)" loop in the decompiled code.

```mermaid
flowchart TD
    A["Block"] --> A
    
    style A fill:white,stroke:black
```

### WhileLoop Region

A WhileLoop is identified when:
1. A header node has two successors (one for the loop body, one for loop exit)
2. The loop body has a back edge to the header node
3. The header node dominates all nodes in the loop

```mermaid
flowchart TD
    A["Header"] -->|"Condition True"| B["Loop Body"]
    A -->|"Condition False"| C["Exit"]
    B --> A
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
```

### NaturalLoop Region

A NaturalLoop is a fallback category for loops that don't match specific structured patterns but are identified through back edges in the CFG. A back edge is an edge where the destination node dominates the source node.

Sources: [decompile/passes/control_flow_structuring.py:212-225]()

## Finding Back Edges and Dominators

A critical part of region identification, especially for cyclic regions, is finding back edges in the CFG. A back edge is an edge from a node to a dominator of that node, indicating a loop.

### Dominators Analysis

The algorithm finds dominators for each block using an iterative approach:

```mermaid
flowchart TD
    A["find_dominators()"] --> B["Initialize Entry Blocks"]
    B --> C["Initialize Non-Entry Blocks"]
    C --> D["Iteratively Update Dominators"]
    D --> E["Return Dominators"]
```

A node X dominates node Y if every path from the entry node to Y must pass through X. The dominators of each block are essential for identifying back edges and loop structures.

Sources: [decompile/passes/control_flow_structuring.py:78-115]()

### Back Edge Detection

A back edge is identified using the `is_back_edge` method, which checks if the destination block dominates the source block:

```mermaid
flowchart TD
    A["is_back_edge(src, dst)"] --> B{"Is dst a dominator\nof src?"}
    B -->|"Yes"| C["Return True"]
    B -->|"No"| D["Return False"]
```

Sources: [decompile/passes/control_flow_structuring.py:76]()

## Post-Order Traversal

The region identification process relies on a post-order traversal of the CFG to process nodes in an order that allows for effective region identification. A post-order traversal visits all of a node's children before visiting the node itself.

```mermaid
flowchart TD
    A["dfs_postorder()"] --> B["Mark Node as Visited"]
    B --> C["Recursively Visit Unvisited Successors"]
    C --> D["Assign Post-order Number to Node"]
```

Processing nodes in post-order helps ensure that a node's successors are processed before the node itself, which facilitates the identification of structured regions.

Sources: [decompile/passes/control_flow_structuring.py:157-164]()

## Relationship to the Decompilation Pipeline

Region identification is part of the [Control Flow Structuring](#6) process, which is one of the final stages in the decompilation pipeline. It transforms the flat control flow graph into a hierarchical structure that resembles high-level code.

```mermaid
flowchart TD
    A["HLIR"] --> B["Find Dominators"]
    B --> C["Post-order Traversal"]
    C --> D["Region Identification"]
    D --> E["Region Reduction"]
    E --> F["Structured Pseudocode"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black,stroke-width:2px
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

The output of region identification feeds directly into the [Region Reduction](#6.2) process, which reconstructs the high-level control flow structures in the decompiled code.

Sources: [decompile/passes/control_flow_structuring.py:45-47]()

## Limitations and Edge Cases

The region identification process in dayu has some limitations:

1. It currently doesn't fully handle Improper regions (regions that don't conform to structured programming patterns)
2. Complex nested control flow structures may be difficult to accurately identify
3. Switch/case statements (Case regions) are defined but not fully implemented in the current version

These limitations are important to be aware of when analyzing the decompiled output, as they may affect the accuracy and readability of the reconstructed code in certain cases.

Sources: [decompile/passes/control_flow_structuring.py:219]()

---

# Page: Region Reduction

# Region Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/control_flow_structuring.py](decompile/passes/control_flow_structuring.py)

</details>



Region Reduction is the core transformation process in dayu's control flow structuring algorithm. After [Region Identification](#6.1) identifies structured control flow patterns in the control flow graph (CFG), Region Reduction replaces these patterns with single nodes containing the equivalent high-level control structures (such as if-statements and loops).

## The Region Reduction Process

Region reduction is implemented in the `reduce` method of the `ControlFlowStructuring` class. When a region is identified in the CFG, this method performs three main operations:

1. Creates a new node with the appropriate high-level structure
2. Replaces the set of nodes in the original region with this new node
3. Updates the data structures tracking the transformation

```mermaid
flowchart TD
    subgraph "Region Reduction Process"
        A["Identify Region (RegionType)"] --> B["Create New Node with Structure"]
        B --> C["Replace Original Nodes with New Node"]
        C --> D["Update Data Structures"]
        D --> E["Continue with Next Region"]
    end
```

Sources: [decompile/passes/control_flow_structuring.py:227-238]()

The reduction process is the mechanism that gradually transforms the CFG into a hierarchical structure representing high-level control flow constructs. Each reduction operation simplifies the graph by replacing multiple nodes with a single node that preserves the semantics but represents them at a higher abstraction level.

## Creating Structured Nodes

The `create_node_with_rtype` method creates a new IR block based on the identified region type. For each region type, the method:

1. Identifies key blocks within the region (e.g., condition block, then/else blocks)
2. Creates a new empty block
3. Copies relevant instructions from the original blocks
4. Adds structured control flow syntax (e.g., `if`, `while`, braces)
5. Handles special cases for jumps and conditions

```mermaid
classDiagram
    class "RegionType" {
        Block
        IfThen
        IfThenElse
        SelfLoop
        WhileLoop
        NaturalLoop
        Case
        Proper
        Improper
    }

    class "create_node_with_rtype" {
        Creates new structured node
        based on region type
    }

    "RegionType" --> "create_node_with_rtype" : determines structure
```

Sources: [decompile/passes/control_flow_structuring.py:11-20](), [decompile/passes/control_flow_structuring.py:240-436]()

### Transforming Region Types

Each region type requires a specific transformation approach:

#### Block Regions

Block regions are the simplest form and are reduced by:
1. Finding the entry block of the region
2. Creating a new block
3. Copying all instructions from all blocks in the region in breadth-first order

```mermaid
flowchart LR
    subgraph "Before Reduction"
        A1["Block A"] --> B1["Block B"]
        B1 --> C1["Block C"]
    end
    
    subgraph "After Reduction"
        ABC["Combined Block\nA + B + C"]
    end
    
    "Before Reduction" --> "After Reduction"
```

Sources: [decompile/passes/control_flow_structuring.py:296-330]()

#### If-Then Regions

If-Then regions consist of a conditional block and a "then" block. They are reduced by:
1. Identifying the conditional block and the "then" block
2. Creating a new block with the condition instructions
3. Inverting the condition (to get the entry condition rather than exit)
4. Adding an "if" statement with the condition
5. Adding the "then" block instructions
6. Adding the closing brace

```mermaid
flowchart TD
    subgraph "Before Reduction"
        A["Condition Block\nif (x < 10) goto L2\nL1:"] --> B["Then Block\n...code...\ngoto L2"]
        A --> C["L2: ..."]
        B --> C
    end
    
    subgraph "After Reduction"
        D["if (x >= 10) {\n    ...code...\n}"]
    end
    
    "Before Reduction" --> "After Reduction"
```

Sources: [decompile/passes/control_flow_structuring.py:345-385]()

#### If-Then-Else Regions

If-Then-Else regions consist of a conditional block and two branch blocks. They are reduced by:
1. Identifying the conditional block, "then" block, and "else" block
2. Creating a new block with the condition instructions
3. Inverting the condition
4. Adding an "if" statement with the condition
5. Adding the "then" block instructions
6. Adding an "else" statement
7. Adding the "else" block instructions
8. Adding the closing brace

```mermaid
flowchart TD
    subgraph "Before Reduction"
        A["Condition Block\nif (x < 10) goto L2\nL1:"] --> B["Then Block\n...code...\ngoto L3"]
        A --> C["Else Block\n...code...\ngoto L3"]
        B --> D["L3: ..."]
        C --> D
    end
    
    subgraph "After Reduction"
        E["if (x >= 10) {\n    ...then code...\n} else {\n    ...else code...\n}"]
    end
    
    "Before Reduction" --> "After Reduction"
```

Sources: [decompile/passes/control_flow_structuring.py:386-434]()

#### Self-Loop Regions

Self-Loop regions are single blocks that loop back to themselves. They are reduced to do-while loops:
1. Creating a new block
2. Adding a "do {" statement
3. Copying all instructions from the original block
4. Adding a "} while (true);" statement

```mermaid
flowchart TD
    subgraph "Before Reduction"
        A["Block A"] --> A
    end
    
    subgraph "After Reduction"
        B["do {\n    ...Block A code...\n} while (true);"]
    end
    
    "Before Reduction" --> "After Reduction"
```

Sources: [decompile/passes/control_flow_structuring.py:331-344]()

#### While-Loop Regions

While-Loop regions consist of a loop header and loop body. They are reduced by:
1. Identifying the loop header block
2. Creating a new block
3. Copying header instructions (except the jump)
4. Inverting the condition
5. Adding a "while" statement with the condition
6. Copying body instructions (excluding jumps back to header)
7. Adding the closing brace

```mermaid
flowchart TD
    subgraph "Before Reduction"
        A["Header\nif (x >= 10) goto L2"] --> B["Body\n...code...\ngoto Header"]
        A --> C["L2: ..."]
    end
    
    subgraph "After Reduction"
        D["while (x < 10) {\n    ...code...\n}"]
    end
    
    "Before Reduction" --> "After Reduction"
```

Sources: [decompile/passes/control_flow_structuring.py:241-295]()

## Replacing Nodes in the CFG

After creating the new structured node, the original nodes in the region must be replaced. This is handled by the `replace` method, which:

1. Updates the CFG by connecting the predecessors of region boundary nodes to the new node
2. Connects the new node to the successors of region boundary nodes
3. Removes all original nodes in the region from the CFG

```mermaid
flowchart TD
    subgraph "Before Replacement"
        A["External Node"] --> B["Region Node 1"]
        B --> C["Region Node 2"]
        C --> D["Region Node 3"]
        D --> E["External Node"]
    end
    
    subgraph "After Replacement"
        F["External Node"] --> G["New Structured Node"]
        G --> H["External Node"]
    end
    
    "Before Replacement" --> "After Replacement"
```

Sources: [decompile/passes/control_flow_structuring.py:439-468]()

The replacement process ensures that the CFG remains valid and connected after removing the region nodes. This includes:

1. Finding all edges crossing the region boundary (entering or exiting the region)
2. Redirecting these edges to/from the new node
3. Removing all internal edges within the region
4. Removing the original region nodes from the CFG

## Updating Post-Order Numbering

The final step in region reduction is updating the post-order numbering of the CFG nodes, which is essential for the structural analysis algorithm. This is handled by the `compact` method, which:

1. Finds the maximum post-order number of any node in the reduced region
2. Assigns this number to the new node
3. Renumbers all remaining nodes to maintain a continuous sequence

```mermaid
flowchart LR
    subgraph "Post-Order Maintenance"
        A["Find max post-order number in region"] --> B["Assign to new node"]
        B --> C["Renumber remaining nodes"]
        C --> D["Update post_ctr and post_max"]
    end
```

Sources: [decompile/passes/control_flow_structuring.py:469-485]()

This post-order maintenance ensures that the structural analysis algorithm can continue correctly after each region reduction. The algorithm processes nodes in post-order (from leaves to root), so maintaining this ordering is crucial.

## Region Reduction in the Overall Structuring Algorithm

Region reduction is called iteratively from the `structural_analysis` method. The overall process uses a bottom-up approach:

1. Perform a post-order traversal of the CFG
2. Try to identify acyclic regions (Block, IfThen, IfThenElse)
3. If found, reduce the region
4. Otherwise, try to identify cyclic regions (SelfLoop, WhileLoop, NaturalLoop)
5. If found, reduce the region
6. Continue until no more regions can be identified or the entire CFG is reduced to a single node

```mermaid
flowchart TD
    A["Start"] --> B["Perform post-order traversal"]
    B --> C["Select node in post-order"]
    C --> D{"Identify acyclic\nregion type"}
    D -->|"Found"| E["Reduce region"]
    D -->|"Not found"| F{"Identify cyclic\nregion type"}
    F -->|"Found"| E
    F -->|"Not found"| G["Move to next node"]
    E --> H{"More nodes?"}
    G --> H
    H -->|"Yes"| C
    H -->|"No"| I["End"]
```

Sources: [decompile/passes/control_flow_structuring.py:123-156]()

This iterative process gradually transforms the CFG into a hierarchical structure representing high-level control flow constructs, ultimately producing readable pseudocode.

---

# Page: Alternative Algorithm

# Alternative Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/control_flow_structuring_old.py](decompile/passes/control_flow_structuring_old.py)

</details>



## Purpose and Scope

This document describes the alternative control flow structuring algorithm implemented in the dayu decompiler. This older algorithm represents a different approach to recovering high-level control structures (such as if-then-else statements) from the control flow graph (CFG) compared to the main approach described in [Region Identification](#6.1) and [Region Reduction](#6.2). While this algorithm is not as comprehensive as the newer region-based approach, it provides a simpler and more direct method for recovering basic control flow structures, particularly if-then and if-then-else patterns.

Sources: [decompile/passes/control_flow_structuring_old.py:12-23]()

## Algorithm Overview

The alternative algorithm employs dominator analysis and post-order traversal to identify patterns in the control flow graph that correspond to high-level control structures. Unlike the newer algorithm which uses a more general region-based approach, this alternative focuses specifically on identifying if-then and if-then-else constructs.

```mermaid
flowchart TD
    A["Find Dominators"] --> B["Find Immediately Dominated Nodes"]
    B --> C["Find Reversed Dominators"]
    C --> D["Identify Follow Nodes"]
    D --> E["Insert Jump Instructions"]
    E --> F["Recover If Statements"]
    F --> G1["Type 1/2: If-Then"] 
    F --> G2["Type 3: If-Then-Else"]

    classDef default font-size:12pt;
```

Sources: [decompile/passes/control_flow_structuring_old.py:25-72]()

The algorithm proceeds as follows:

1. **Dominator Analysis**: Compute dominators for each block in the control flow graph
2. **Identify Immediately Dominated Nodes**: For each conditional node (blocks with two successors), find the set of nodes it immediately dominates
3. **Find Reversed Dominators**: Compute dominators in the reversed control flow graph
4. **Identify Follow Nodes**: Find the unique "follow node" for each conditional node
5. **Insert Jump Instructions**: Ensure all blocks end with a proper control flow instruction
6. **Recover If Statements**: Transform the CFG to represent high-level if-then and if-then-else structures

Sources: [decompile/passes/control_flow_structuring_old.py:25-72]()

## Core Concepts

### Dominator Analysis

A node D dominates node N if every path from the entry node to N must go through D. The algorithm computes dominators through an iterative fixed-point approach. Dominators are essential for identifying control structures because they reveal the structural relationships between blocks.

```mermaid
flowchart LR
    subgraph "Dominator Example"
        Entry["Entry Block"] --> A["Block A"]
        Entry --> B["Block B"]
        A --> C["Block C"]
        B --> C
        
        style Entry font-weight:bold
        style C font-weight:bold
        
        note["Note: Entry dominates all blocks.\nC is only dominated by Entry and itself."]
    end
```

Sources: [decompile/passes/control_flow_structuring_old.py:86-123]()

### Follow Node Identification

For each conditional node, the algorithm identifies a unique "follow node" which represents the merge point after the conditional branch. The follow node is determined as the highest-numbered node (in post-order traversal) that is immediately dominated by the conditional node in the original graph and dominates the conditional node in the reversed graph.

```mermaid
flowchart TD
    A["Conditional Node"] -->|"true"| B["Then Block"]
    A -->|"false"| C["Else Block"]
    B --> D["Follow Node"]
    C --> D
    
    style A font-weight:bold
    style D font-weight:bold
    
    note["Note: D is the follow node for conditional node A"]
```

Sources: [decompile/passes/control_flow_structuring_old.py:36-65]()

## If Statement Recovery

The algorithm identifies three types of if statements:

### Type 1 and Type 2: If-Then Constructs

Type 1 and Type 2 represent if-then constructs where one successor of the conditional node is the follow node.

```mermaid
flowchart TD
    subgraph "Type 1"
        A1["if (!cond)"] -->|"true"| B1["Then Block"]
        A1 -->|"false"| C1["Follow Node"]
        B1 --> C1
    end
    
    subgraph "Type 2"
        A2["if (cond)"] -->|"true"| B2["Then Block"]
        A2 -->|"false"| C2["Follow Node"]
        B2 --> C2
    end
```

The difference between Type 1 and Type 2 is the branch condition:
- Type 1: The condition is negated (the false branch goes directly to the follow node)
- Type 2: The condition is not negated (the true branch goes to the then block)

The algorithm processes these by:
1. Inverting the condition for Type 1 if needed
2. Creating a new if statement node
3. Inlining the content of the then block
4. Adding a closing brace
5. Simplifying the control flow by removing the then block and redirecting to the follow node

Sources: [decompile/passes/control_flow_structuring_old.py:215-243]()

### Type 3: If-Then-Else Constructs

Type 3 represents if-then-else constructs where neither successor of the conditional node is the follow node.

```mermaid
flowchart TD
    A["if (cond)"] -->|"true"| B["Then Block"]
    A -->|"false"| C["Else Block"]
    B --> D["Follow Node"]
    C --> D
```

The algorithm processes these by:
1. Creating a new if statement node
2. Inlining the content of the then block
3. Adding an else clause
4. Inlining the content of the else block
5. Adding a closing brace
6. Simplifying the control flow by removing the then and else blocks and redirecting to the follow node

Sources: [decompile/passes/control_flow_structuring_old.py:244-266]()

## Algorithm Implementation Details

### Post-Order Traversal

The algorithm uses post-order traversal to assign numbers to blocks in the CFG. This numbering is crucial for determining the follow nodes of conditional branches - the follow node is the highest-numbered node in a set of candidate nodes.

```mermaid
flowchart LR
    subgraph "Post-Order Traversal"
        A["Entry (3)"] --> B["B (1)"]
        A --> C["C (2)"]
        B --> D["D (0)"]
        
        note["Numbers in parentheses are\npost-order numbers"]
    end
```

Sources: [decompile/passes/control_flow_structuring_old.py:163-181]()

### Loop Detection

The algorithm includes basic loop detection to prevent incorrect if statement recovery. It detects loops by identifying back edges - edges where the destination node dominates the source node. When a loop is detected, the algorithm skips if recovery for that conditional node.

```mermaid
flowchart TD
    A["Entry"] --> B["Loop Condition"]
    B -->|"exit loop"| D["After Loop"]
    B -->|"continue loop"| C["Loop Body"]
    C --> B
    
    note["Edge from C to B is a back edge\nsince B dominates C"]
```

Sources: [decompile/passes/control_flow_structuring_old.py:196-204](), [decompile/passes/control_flow_structuring_old.py:268-269]()

## Comparison with the Main Algorithm

### Strengths

1. **Simplicity**: The alternative algorithm is more straightforward and easier to understand than the region-based approach.
2. **Direct targeting**: It directly targets specific control structures (if-then and if-then-else) without the overhead of general region identification.

### Limitations

1. **Limited scope**: Does not recover complex control structures like loops (while, do-while, for), switch statements, or break/continue.
2. **Incremental approach**: Processes one conditional node at a time, which may not optimize the overall structure as effectively as a holistic region-based approach.
3. **Only recovers basic if structures**: Cannot handle more complex branching patterns that might involve multiple exit points or nested conditions.

Sources: [decompile/passes/control_flow_structuring_old.py:13-17]()

## Technical Implementation

The `ControlFlowStructuringOld` class in the dayu decompiler implements this alternative algorithm. It is derived from the `MethodPass` class and is designed to be used in the final stages of decompilation to recover high-level control structures.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class ControlFlowStructuringOld {
        -dominators: Dict
        -vis: Set
        -follow_nodes: Dict
        -cur_post_order_number: int
        -recover_structures: bool
        +run_on_method(method: IRMethod)
        -find_dominators(method: IRMethod, reverse_graph: bool)
        -find_imm_dominated_by_cond_node(method: IRMethod)
        -get_post_order_numbering(method: IRMethod)
        -recover_if()
        -recover_if_type1_2(cond_node, follow_node)
        -recover_if_type3(cond_node, follow_node)
        -is_back_edge(block_src, block_dst)
    }
    
    MethodPass <|-- ControlFlowStructuringOld
```

Sources: [decompile/passes/control_flow_structuring_old.py:12-270]()

## Algorithm Execution Flow

The main execution flow of the alternative algorithm can be visualized as follows:

```mermaid
sequenceDiagram
    participant R as "run_on_method"
    participant D as "find_dominators"
    participant I as "find_imm_dominated_by_cond_node"
    participant P as "get_post_order_numbering"
    participant RI as "recover_if"
    participant T12 as "recover_if_type1_2"
    participant T3 as "recover_if_type3"
    
    R->>D: Find dominators in original graph
    D-->>R: Return dominators dict
    R->>I: Find immediately dominated nodes
    I-->>R: Return imm_dominated_by_cond_node dict
    R->>D: Find dominators in reversed graph
    D-->>R: Return reversed_dominators dict
    R->>P: Get post-order numbering
    P-->>R: Return post_order_numbering dict
    R->>RI: Recover if statements
    RI->>RI: Sort conditional nodes by post-order
    RI->>RI: For each conditional node
    RI->>RI: Check if it's a loop
    RI->>T12: If follow node is a successor
    RI->>T3: If follow node is not a successor
    T12-->>RI: Transform if-then structure
    T3-->>RI: Transform if-then-else structure
    RI-->>R: Return after processing all conditionals
```

Sources: [decompile/passes/control_flow_structuring_old.py:25-72](), [decompile/passes/control_flow_structuring_old.py:183-214]()

## Usage in the Decompilation Pipeline

The alternative algorithm can be enabled through the `recover_structures` parameter when initializing the `ControlFlowStructuringOld` class. When this parameter is set to `True`, the algorithm will attempt to recover if statements from the control flow graph.

This pass is designed to be used in the final stages of decompilation, after all other transformations have been applied to the IR. It doesn't maintain the CFG, as it's meant to produce the final pseudocode where IR constraints and CFG structure no longer matter.

Sources: [decompile/passes/control_flow_structuring_old.py:13-17](), [decompile/passes/control_flow_structuring_old.py:18-23](), [decompile/passes/control_flow_structuring_old.py:70-72]()