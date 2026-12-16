<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 4 Instruction Semantics · fetched 2026-11-16 -->

# Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADD_AN_INSTRUCTION.md](docs/ADD_AN_INSTRUCTION.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/INTRINSICS.md](docs/INTRINSICS.md)
- [docs/LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md)
- [docs/OPERATORS.md](docs/OPERATORS.md)
- [docs/README.md](docs/README.md)
- [docs/XED/xed.txt](docs/XED/xed.txt)
- [docs/images/instruction_life_block.png](docs/images/instruction_life_block.png)
- [include/remill/Arch/Arch.h](include/remill/Arch/Arch.h)
- [include/remill/BC/Util.h](include/remill/BC/Util.h)
- [lib/Arch/AArch64/Arch.cpp](lib/Arch/AArch64/Arch.cpp)
- [lib/Arch/Arch.cpp](lib/Arch/Arch.cpp)
- [lib/Arch/SPARC32/Arch.cpp](lib/Arch/SPARC32/Arch.cpp)
- [lib/Arch/SPARC64/Arch.cpp](lib/Arch/SPARC64/Arch.cpp)
- [lib/Arch/X86/Arch.cpp](lib/Arch/X86/Arch.cpp)
- [lib/BC/InstructionLifter.cpp](lib/BC/InstructionLifter.cpp)
- [lib/BC/InstructionLifter.h](lib/BC/InstructionLifter.h)
- [lib/BC/TraceLifter.cpp](lib/BC/TraceLifter.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)

</details>



This document explains how Remill implements the semantics (functional behavior) of machine code instructions. Instruction semantics in Remill are defined as C++ template functions that precisely model how instructions manipulate machine state. This page covers the general approach to semantics implementation across architectures, including the structure of semantic functions, operand handling, and integration with the instruction lifting process. For architecture-specific semantic details, see [X86 Semantics](#4.1) or [AArch64 Semantics](#4.2).

## The Role of Semantics in Remill

Instruction semantics form a crucial layer in Remill's instruction lifting system. While the [Instruction Lifting System](#3) handles the conversion process from machine code to LLVM IR, the semantics themselves define what each instruction actually does.

```mermaid
flowchart TD
    subgraph "Instruction Semantics Flow"
        A["Machine Code Instruction"]
        B["Decoder (Architecture-Specific)"]
        C["Instruction Object"]
        D["InstructionLifter"]
        E["Semantic Function<br>(ISEL_*)"]
        F["LLVM IR"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:11-121](docs/LIFE_OF_AN_INSTRUCTION.md:11-121)

## Semantic Functions: The Core of Instruction Behavior

Semantic functions are C++ template functions that implement the behavior of instructions. They follow a specific pattern and naming convention:

```mermaid
classDiagram
    class "Semantic Function" {
        +DEF_SEM(OP_NAME, operands...)
        +Read operands
        +Perform computation
        +Write results
        +return memory
    }
    
    class "Instruction Selection" {
        +DEF_ISEL(ISEL_NAME) = OP_NAME<type parameters>
    }
    
    "Semantic Function" <-- "Instruction Selection" : instantiates
```

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:84-148](docs/LIFE_OF_AN_INSTRUCTION.md:84-148), [docs/ADD_AN_INSTRUCTION.md:4-32](docs/ADD_AN_INSTRUCTION.md:4-32)

### Structure of a Semantic Function

A semantic function is defined using the `DEF_SEM` macro and follows this general structure:

1. Template parameters for operand types
2. Function name matching the instruction mnemonic
3. Input/output operands as parameters
4. Body implementing the instruction's behavior

For example, a simplified semantic function for the logical AND operation looks like:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(AND, D dst, S1 src1, S2 src2) {
  auto lhs = Read(src1);
  auto rhs = Read(src2);
  auto res = UAnd(lhs, rhs);
  WriteZExt(dst, res);
  // SetFlagsLogical(state, lhs, rhs, res);
  return memory;
}
```

The semantic functions always follow a pattern of:
1. Reading source operands
2. Performing computations
3. Writing to destination operands
4. Setting any side effects (like flags)
5. Returning the memory state

Sources: [docs/ADD_AN_INSTRUCTION.md:47-57](docs/ADD_AN_INSTRUCTION.md:47-57), [docs/ADD_AN_INSTRUCTION.md:74-81](docs/ADD_AN_INSTRUCTION.md:74-81)

## Instruction Selection: Connecting Semantics to Encodings

Instruction selection (`ISEL`) maps machine code instruction encodings to semantic functions. This is done using the `DEF_ISEL` macro:

```cpp
DEF_ISEL(AND_GPRv_MEMv_32) = AND<R32W, R32, M32>;
```

This connects the 32-bit encoding of the AND instruction that operates on a general-purpose register and memory to the semantic function `AND` with appropriate type parameters.

For scalable instructions (those that operate on different data widths), multiple `ISEL` definitions are needed:

```cpp
DEF_ISEL(AND_GPRv_MEMv_8) = AND<R8W, R8, M8>;
DEF_ISEL(AND_GPRv_MEMv_16) = AND<R16W, R16, M16>;
DEF_ISEL(AND_GPRv_MEMv_32) = AND<R32W, R32, M32>;
IF_64BIT(DEF_ISEL(AND_GPRv_MEMv_64) = AND<R64W, R64, M64>;)
```

Remill also provides convenience macros for common patterns:

```cpp
DEF_ISEL_RnW_Rn_Mn(AND_GPRv_MEMv, AND);
```

Sources: [docs/ADD_AN_INSTRUCTION.md:82-107](docs/ADD_AN_INSTRUCTION.md:82-107)

## Semantic Implementation Flow

When an instruction is lifted to LLVM IR, its semantic function provides the implementation. The flow of data through this process is as follows:

```mermaid
flowchart LR
    subgraph "Semantic Function Execution Flow"
        A["Instruction Operands"]
        B["Read Operations"]
        C["Computation Logic"]
        D["Write Operations"]
        E["Side Effects (Flags, etc.)"]
        F["Return Memory State"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

The resulting LLVM IR captures both the direct effects of the instruction (modifying registers or memory) and any side effects (such as setting flags).

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:87-117](docs/LIFE_OF_AN_INSTRUCTION.md:87-117)

## Remill Operators

Semantic functions use specialized Remill operators to access and manipulate data. These operators provide a consistent interface across different data types and architectures.

Key operators include:

- `Read(src)`: Read a value from a source operand
- `Write(dst, val)`: Write a value to a destination operand  
- `WriteZExt(dst, val)`: Write a value, zero-extending it if needed
- Arithmetic operators: `UAdd`, `SAdd`, `FAdd`, etc. (unsigned, signed, floating-point variants)
- Logical operators: `UAnd`, `UOr`, `UXor`, etc.
- Vector operators: `UReadV32`, `UWriteV64`, etc.

These operators abstract away the details of data representation and manipulation, allowing semantics to focus on the logical behavior of instructions.

Sources: [docs/OPERATORS.md:1-38](docs/OPERATORS.md:1-38), [docs/ADD_AN_INSTRUCTION.md:74-80](docs/ADD_AN_INSTRUCTION.md:74-80)

## Architecture-Specific Semantics

Each supported architecture has its own set of semantic functions, organized by instruction category. The implementation approach is similar across architectures, but the specific instructions and behaviors vary.

```mermaid
flowchart TD
    subgraph "Instruction Semantics Organization"
        A["Instruction Semantics"]
        B["X86 Semantics"]
        C["AArch64 Semantics"]
        D["Other Architectures"]
        
        E["X87 FPU Semantics"]
        F["MMX/SSE Semantics"]
        G["General Purpose Semantics"]
        
        H["NEON Semantics"]
        I["SVE Semantics"]
        J["General Purpose Semantics"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E
        B --> F
        B --> G
        
        C --> H
        C --> I
        C --> J
    end
```

For example, X86 implementations include semantics for general-purpose instructions, x87 FPU operations, MMX/SSE SIMD instructions, and more. The AArch64 implementation includes semantics for general-purpose and NEON/SVE SIMD instructions.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:71-86](docs/LIFE_OF_AN_INSTRUCTION.md:71-86)

## Vector and SIMD Operations

Vector and SIMD instruction semantics follow the same pattern as scalar operations but use specialized vector operators:

```cpp
template <typename D, typename S1, typename S2>
DEF_SEM(PAND, D dst, S1 src1, S2 src2) {
  UWriteV32(dst, UAndV32(UReadV32(src1), UReadV32(src2)));
  return memory;
}
```

The vector operators include:
- `UReadV32`, `FReadV64`: Read a vector of unsigned 32-bit integers or 64-bit floats
- `UWriteV32`, `FWriteV64`: Write a vector of unsigned 32-bit integers or 64-bit floats
- `UAndV32`, etc.: Perform operations on vectors

Sources: [docs/ADD_AN_INSTRUCTION.md:114-117](docs/ADD_AN_INSTRUCTION.md:114-117), [docs/OPERATORS.md:60-67](docs/OPERATORS.md:60-67)

## Testing Instruction Semantics

Remill tests semantics by comparing the behavior of lifted code with native execution. Tests are defined using assembly macros:

```mermaid
flowchart TD
    subgraph "Instruction Testing Flow"
        A["Test Case Definition<br>(TEST_BEGIN, TEST_INPUTS)"]
        B["Native Execution<br>(gNativeState)"]
        C["Lifted Execution<br>(gLiftedState)"]
        D["State Comparison"]
        E["Test Pass/Fail"]
        
        A --> B
        A --> C
        B --> D
        C --> D
        D --> E
    end
```

For each test case, the instruction is executed:
1. Natively, updating `gNativeState`
2. Using the lifted LLVM IR (from semantic functions), updating `gLiftedState`
3. The states are compared to ensure semantic equivalence

Sources: [docs/ADD_AN_INSTRUCTION.md:135-163](docs/ADD_AN_INSTRUCTION.md:135-163), [docs/ADD_AN_INSTRUCTION.md:223-258](docs/ADD_AN_INSTRUCTION.md:223-258)

## From Semantics to LLVM IR

When Remill processes an instruction, it:
1. Decodes the machine code to identify the instruction
2. Looks up the corresponding semantic function
3. Instantiates the semantic function with appropriate types
4. Generates LLVM IR that implements the semantics

The resulting LLVM IR represents the instruction's behavior in terms of operations on the `State` structure, which models the machine's register state, and the `Memory` structure, which models memory access.

```mermaid
flowchart TD
    subgraph "Semantic Function to LLVM IR"
        A["Decoded Instruction"]
        B["Instruction.function<br>(e.g., MOV_GPRv_MEMv_32)"]
        C["Semantic Function<br>(e.g., MOV&lt;R32W, M32&gt;)"]
        D["LLVM IR Generation"]
        E["Final LLVM IR"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

The generated IR includes all the operations defined in the semantic function, translated to equivalent LLVM instructions and intrinsics.

Sources: [docs/LIFE_OF_AN_INSTRUCTION.md:153-183](docs/LIFE_OF_AN_INSTRUCTION.md:153-183), [docs/DESIGN.md:11-15](docs/DESIGN.md:11-15)

## Memory and Control Flow

Remill semantic functions do not directly implement memory accesses or certain types of control flow. Instead, they use intrinsics that defer these operations to the consumers of the lifted bitcode.

Memory accesses are performed using intrinsics like `__remill_read_memory_8` and `__remill_write_memory_32`, which are wrapped by the semantic operators (`Read`, `Write`, etc.).

Control flow is handled by special intrinsics like `__remill_jump`, `__remill_function_call`, and `__remill_async_hyper_call`.

This approach allows downstream tools to implement these operations as needed for their specific use cases.

Sources: [docs/DESIGN.md:5-9](docs/DESIGN.md:5-9), [docs/INTRINSICS.md:1-9](docs/INTRINSICS.md:1-9)

## Conclusion

Instruction semantics in Remill provide the foundation for lifting machine code to LLVM IR. They precisely define the behavior of instructions across supported architectures, enabling accurate binary translation.

By implementing semantics as C++ template functions and connecting them to instruction encodings, Remill achieves a flexible, extensible system that can support various architectures and instruction sets. The semantic functions, combined with the lifting infrastructure, enable the transformation of machine code into equivalent LLVM bitcode, preserving the original semantics while providing the benefits of LLVM's analysis and optimization capabilities.

---

