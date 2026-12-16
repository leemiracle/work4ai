<!-- source: DeepWiki mcp.deepwiki.com · repo hedge-dev/XenonRecomp · page 7 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



This guide provides comprehensive technical information for developers who want to extend or modify the XenonRecomp system. It covers the architecture, development workflow, and common extension points of the codebase. For end-user documentation on using the tools, see [XenonRecomp Overview](#1).

## Development Environment Setup

### Prerequisites

To work on XenonRecomp, you'll need:

- CMake 3.20 or later
- Clang 18 or later (strongly recommended, other compilers are not officially supported)
- Git (for cloning the repository with submodules)
- A C++17 compatible development environment

### Building from Source

The project uses CMake as its build system with several submodules. To get started:

```bash
# Clone the repository with submodules
git clone --recursive https://github.com/hedge-dev/XenonRecomp.git
cd XenonRecomp

# Create and enter build directory
mkdir build
cd build

# Configure and build
cmake .. -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
```

For Windows development, you can use the clang-cl toolset and open the project in Visual Studio's CMake integration.

```mermaid
graph TD
    subgraph "Build System Overview"
        CMake["CMake Build System"]
        VS["Visual Studio<br/>CMake Integration"]
        Clang["Clang 18+<br/>C++17 Support"]
        
        CMake --> VS
        Clang --> VS
        Clang --> CMake
    end
    
    subgraph "Build Outputs"
        XR["XenonRecomp<br/>Executable"]
        XA["XenonAnalyse<br/>Executable"]
        XU["XenonUtils<br/>Library"]
        XT["XenonTests<br/>Executable"]
    end
    
    CMake --> XR
    CMake --> XA
    CMake --> XU
    CMake --> XT
```

Sources: [CMakeLists.txt:1-31]()

## Project Architecture

XenonRecomp consists of three main components and a testing system:

```mermaid
graph TD
    subgraph "Components"
        XR["XenonRecomp<br/>Core Recompiler"]
        XA["XenonAnalyse<br/>Jump Table Analysis"]
        XU["XenonUtils<br/>Common Utilities"]
        XT["XenonTests<br/>Test Framework"]
    end
    
    subgraph "Dependencies"
        TOML["TOML++<br/>Configuration Parser"]
        PPC["PowerPC Disassembler"]
        AES["AES Decryption"]
        LZX["LZX Decompression"]
    end
    
    XU --> XR
    XU --> XA
    XU --> XT
    
    TOML --> XR
    PPC --> XR
    AES --> XU
    LZX --> XU
```

Sources: [CMakeLists.txt:1-31](), [README.md:1-261]()

### Directory Structure

- `/XenonRecomp/` - Core recompiler implementation
- `/XenonAnalyse/` - Jump table analysis tool
- `/XenonUtils/` - Common utilities for XEX processing
- `/XenonTests/` - Testing framework
- `/thirdparty/` - External dependencies

## Extending the Recompiler

### Adding Support for New PowerPC Instructions

The recompiler translates PowerPC instructions to equivalent C++ code. To add support for a new instruction:

1. Locate the PowerPC instruction handling code in [XenonRecomp/recompiler.cpp:526-2150]()
2. Add a new case for the instruction in the main switch statement
3. Implement the C++ equivalent using the register mapping helpers

Example structure for adding a new instruction:

```cpp
case PPC_INST_YOUR_NEW_INSTRUCTION:
    // Translate PowerPC instruction to C++ equivalent
    println("\t{}.operation({}.input1, {}.input2);", r(insn.operands[0]), r(insn.operands[1]), r(insn.operands[2]));
    
    // If instruction sets condition register flags, add that logic
    if (strchr(insn.opcode->name, '.'))
        println("\t{}.compare<type>({}.value, 0, {});", cr(0), r(insn.operands[0]), xer());
    break;
```

The recompiler provides several helper methods for common operations:

- `r(index)` - Access general purpose registers
- `f(index)` - Access floating-point registers
- `v(index)` - Access vector registers
- `cr(index)` - Access condition registers
- `ctr()` - Access the count register
- `xer()` - Access the XER register
- `println()` - Output code with formatting

Sources: [XenonRecomp/recompiler.cpp:526-2150]()

### Register Mapping System

The register mapping system translates PowerPC register accesses to C++ variables. Understanding this system is essential for adding new instructions.

```mermaid
flowchart LR
    subgraph "Register Mapping System"
        Insn["PowerPC<br/>Instruction"] --> RegMap["Register<br/>Mapper"]
        RegMap --> LocalVar["Local<br/>Variable"]
        RegMap --> CtxVar["Context<br/>Variable"]
        
        Config["TOML Config<br/>Optimization Settings"] --> RegMap
    end
    
    subgraph "Helper Methods"
        r["r(index)<br/>GPR Access"]
        f["f(index)<br/>FPR Access"]
        v["v(index)<br/>Vector Access"]
        cr["cr(index)<br/>CR Access"]
        ctr["ctr()<br/>CTR Access"]
        xer["xer()<br/>XER Access"]
    end
    
    RegMap --> r
    RegMap --> f
    RegMap --> v
    RegMap --> cr
    RegMap --> ctr
    RegMap --> xer
```

Sources: [XenonRecomp/recompiler.cpp:269-364]()

### Mid-Assembly Hooks

Mid-assembly hooks allow custom code to be injected during recompilation. To implement a new hook:

1. Add a hook definition to your TOML configuration file
2. Implement the hook function in your recompilation project
3. The recompiler will insert a call to your function at the specified address

The recompiler generates hook calls through the `printMidAsmHook()` method, which handles both conditional and unconditional hooks.

```mermaid
flowchart TD
    subgraph "Mid-Assembly Hook System"
        TOMLConfig["TOML Hook<br/>Configuration"] --> HookParser["Hook<br/>Parser"]
        HookParser --> HookMap["Hook<br/>Map"]
        Recompiler["Recompilation<br/>Process"] --> CheckHook{"Hook at<br/>Current Address?"}
        CheckHook -->|Yes| InsertHook["Insert Hook<br/>Function Call"]
        CheckHook -->|No| Continue["Continue<br/>Recompilation"]
        HookMap --> CheckHook
    end
    
    subgraph "Hook Types"
        Simple["Simple Hook<br/>Just Function Call"]
        Conditional["Conditional Hook<br/>Return/Jump Based on Result"]
        Return["Return Hook<br/>Return After Call"]
        Jump["Jump Hook<br/>Jump to Address After Call"]
    end
    
    InsertHook --> Simple
    InsertHook --> Conditional
    InsertHook --> Return
    InsertHook --> Jump
```

Sources: [XenonRecomp/recompiler.cpp:436-518](), [README.md:209-237]()

## Working with Jump Tables

Jump tables are a critical part of the recompilation process, as they allow switch statements to be correctly reconstructed. XenonAnalyse detects jump tables, and XenonRecomp uses this information to generate proper C++ switch statements.

### Jump Table Detection

XenonAnalyse looks for specific instruction patterns that indicate a jump table:

1. The `mtctr r0` instruction, typically followed by `bctr`
2. Instructions that compute the jump address from a table

To add support for new jump table patterns:

1. Analyze the assembly pattern in your target XEX file
2. Extend the jump table detection logic in XenonAnalyse
3. Generate a TOML configuration file with the detected tables

### Jump Table Recompilation

When XenonRecomp encounters a `bctr` instruction with an associated jump table, it generates a switch statement:

```mermaid
flowchart LR
    subgraph "Jump Table Recompilation"
        BCTR["BCTR<br/>Instruction"] --> Check{"Switch Table<br/>Available?"}
        Check -->|Yes| Switch["Generate<br/>Switch Statement"]
        Check -->|No| Indirect["Generate<br/>Indirect Call"]
        
        SwitchTable["TOML<br/>Switch Tables"] --> Check
    end
    
    subgraph "Switch Statement Generation"
        Labels["Extract<br/>Case Labels"]
        Cases["Generate<br/>Case Blocks"]
        Jumps["Insert<br/>Goto Statements"]
        Default["Add<br/>Default Case"]
    end
    
    Switch --> Labels
    Labels --> Cases
    Cases --> Jumps
    Cases --> Default
```

Sources: [XenonRecomp/recompiler.cpp:600-640](), [README.md:33-40]()

## Function Boundary Analysis

Function boundary analysis is essential for correctly separating code into functions. The recompiler uses several methods:

1. Parsing the `.pdata` segment for function information
2. Detecting branch link instructions for function calls
3. Static analysis of function endings
4. Manual function boundary definitions in the TOML configuration

To improve function boundary detection:

1. Analyze the `.pdata` segment structure in your target XEX
2. Identify patterns for function prologues and epilogues
3. Add custom function boundary definitions in the TOML file for problematic cases

```mermaid
flowchart TD
    subgraph "Function Boundary Detection"
        PData["Parse .pdata<br/>Segment"]
        BranchLink["Find Branch<br/>Link Instructions"]
        StaticAnalysis["Static<br/>Analysis"]
        Manual["Manual TOML<br/>Definitions"]
        
        PData --> Functions["Function<br/>List"]
        BranchLink --> Functions
        StaticAnalysis --> Functions
        Manual --> Functions
    end
    
    subgraph "Function Processing"
        Sort["Sort<br/>Functions"]
        Symbol["Create<br/>Symbols"]
        Output["Generate<br/>C++ Output"]
    end
    
    Functions --> Sort
    Sort --> Symbol
    Symbol --> Output
```

Sources: [XenonRecomp/recompiler.cpp:96-255](), [README.md:41-47]()

## Optimization Techniques

The recompiler supports several optimization techniques to improve the quality of the generated C++ code:

1. **Register Localization**: Converting PowerPC registers to local variables
2. **Link Register Skipping**: Avoiding unnecessary link register operations
3. **Condition Register Localization**: Converting condition registers to local variables
4. **Specialized Register Handling**: Special handling for non-volatile registers

To implement a new optimization:

1. Add a configuration option in the TOML parser
2. Modify the register mapping system to apply the optimization
3. Test the optimization with a small, controlled XEX file

```mermaid
flowchart LR
    subgraph "Optimization System"
        TOMLConfig["TOML<br/>Configuration"] --> OptParser["Optimization<br/>Parser"]
        OptParser --> OptFlags["Optimization<br/>Flags"]
        RegMapper["Register<br/>Mapper"] --> LocalVars["Local Variable<br/>Tracking"]
        OptFlags --> RegMapper
    end
    
    subgraph "Optimization Types"
        LRSkip["Link Register<br/>Skipping"]
        RegLocal["Register<br/>Localization"]
        CRLocal["Condition Register<br/>Localization"]
        NonVolatile["Non-Volatile<br/>Register Optimization"]
    end
    
    OptFlags --> LRSkip
    OptFlags --> RegLocal
    OptFlags --> CRLocal
    OptFlags --> NonVolatile
```

Sources: [XenonRecomp/recompiler.cpp:269-364](), [README.md:55-69]()

## Testing and Development Workflow

### Running Tests

XenonRecomp includes a testing framework that can verify the correctness of the recompilation process:

1. Build the Xenia PPC tests
2. Use XenonRecomp to recompile the tests
3. Run the tests through the XenonTests project

### Development Workflow

A typical development workflow:

1. Make changes to the codebase
2. Build the project
3. Test with a small XEX file
4. Run the XenonTests to verify correctness
5. Test with larger, more complex XEX files
6. Update documentation as needed

## Best Practices

### Working with Memory Access

The recompiler handles memory access carefully, ensuring proper endianness conversion for the big-endian Xbox 360. When implementing new instructions that access memory:

1. Use the `PPC_LOAD_*` and `PPC_STORE_*` macros for standard memory access
2. Explicitly handle endianness for special access patterns
3. Consider volatility for memory access to prevent unsafe compiler optimizations

### Vector Instruction Handling

Vector instructions require special attention due to endianness differences:

1. The recompiler reverses the entire 16-byte vector rather than individual elements
2. Instructions must account for this reversed order (e.g., using WZY instead of XYZ in dot products)
3. Use x86 intrinsics with appropriate shuffling for vector operations

### FPU vs. VMX State Management

The recompiler tracks the current floating-point state to handle denormal numbers correctly:

1. FPU expects denormalized numbers to remain unmodified
2. VMX instructions always flush denormals to zero
3. Use the `printSetFlushMode()` helper to manage state transitions

## Contributing Guidelines

1. Follow the established code style
2. Add tests for new functionality
3. Document changes thoroughly
4. Ensure backward compatibility with existing configurations
5. Test with various XEX files to ensure broad compatibility

## Conclusion

This developer guide provides the essential information needed to extend and modify the XenonRecomp system. By understanding the architecture and following the provided guidelines, you can effectively contribute to and build upon this PowerPC to C++ recompilation tool.