<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · page 3 SPIR-V Infrastructure · fetched 2026-11-16 -->

# SPIR-V Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Spirv/SpirvModule.cs](Spirv/SpirvModule.cs)

</details>



This page provides a high-level overview of the SPIR-V infrastructure within Ruri.ShaderDecompiler. It covers the core module representation, the analysis passes that extract information from the module, and the transform passes that modify it. These components are fundamental to processing and decompiling SPIR-V binaries into human-readable shader languages.

The SPIR-V infrastructure is designed to be efficient and robust, handling various forms of SPIR-V input and preparing it for subsequent decompilation stages. It focuses on a data-oriented approach for module representation and mutation, enabling complex transformations while maintaining performance.

## Module Model & Opcode Tables

The `SpirvModule` class [Spirv/SpirvModule.cs:46-46]() is the central data structure for representing a SPIR-V binary. It employs a chunked word arena and instruction handles to efficiently store and manipulate SPIR-V instructions. This design allows for in-place modifications and efficient allocation of new instruction words without invalidating existing references. The `SpirvInstruction` struct [Spirv/SpirvModule.cs:109-109]() acts as a handle, pointing to a specific instruction within the module's word chunks.

The module model is complemented by opcode tables, which provide metadata about each SPIR-V operation. These tables, such as `SpvOpCode` [Spirv/SpirvModule.cs:102-102](), are crucial for parsing, validating, and manipulating instructions. They define the structure and semantics of each opcode, including its word count and operand types.

For details, see [Module Model & Opcode Tables](#3.1).

### SpirvModule Architecture

```mermaid
graph TD
    A[SpirvModule] --> B{_chunks: List<uint[]>};
    A --> C{Instructions: List<SpirvInstruction>};
    A --> D[Header: uint[]];
    B --> E[Chunk 0: Original Words];
    B --> F[Chunk N: Overflow Words];
    C --> G[SpirvInstruction Handle];
    G --> H[OpCode];
    G --> I[Chunk Index];
    G --> J[Start Offset];
    G --> K[Length];

    subgraph "SpirvModule.Parse()"
        P[Parse(byte[] bytes)] --> Q{Read Header};
        Q --> R{Populate Instructions List};
        R --> S{ObserveResultId};
    end

    subgraph "SpirvModule.ToBytes()"
        T[ToBytes()] --> U{Calculate Total Size};
        U --> V{Copy Header};
        V --> W{Iterate Instructions};
        W --> X{Reconstruct Word 0};
        X --> Y{Copy Instruction Words};
    end

    subgraph "SpirvModule.AllocateId()"
        Z[AllocateId()] --> AA{Calculate nextId};
        AA --> BB{Update Header[IdBoundWord]};
        AA --> CC{Update _maxResultId};
    end
```
Sources: [Spirv/SpirvModule.cs:46-432]()

## Module Analysis

Before transformations can be applied, the SPIR-V module needs to be analyzed to understand its structure and dependencies. The `Spirv/Analysis` namespace contains various helpers for this purpose. Key components include `ModuleShape` and `ResultIdTable`.

`ModuleShape` provides a comprehensive view of the module's layout, identifying different sections like capabilities, extensions, debug information, annotations, types, constants, and functions. This structural understanding is vital for navigating the module and applying targeted transformations. `ResultIdTable` maps SPIR-V result IDs to their corresponding `SpirvInstruction` instances, enabling efficient lookup and traversal of the instruction graph. These analysis tools are heavily utilized by subsequent transform passes to make informed decisions about module modifications.

For details, see [Module Analysis](#3.2).

## Layout & Interstage Transforms

The SPIR-V infrastructure includes several transform passes designed to normalize and optimize the module's layout. Two prominent examples are `ScalarBlockVectorizer` and `InterstageSlotAssigner`.

`ScalarBlockVectorizer` addresses the common issue of scalar members within SPIR-V blocks (like uniform buffers or push constants) that might need to be normalized to `float4` vectors for compatibility with certain hardware or APIs. This transform ensures consistent data alignment and access patterns. `InterstageSlotAssigner` is responsible for packing interstage variables (e.g., vertex shader outputs and fragment shader inputs) into optimal locations, reducing register pressure and improving performance. These transforms are crucial for preparing the SPIR-V module for efficient execution and correct interpretation by target graphics APIs.

For details, see [Layout & Interstage Transforms](#3.3).

## Constant Buffer Structuring

The `Spirv/ConstantBuffers` subsystem is a significant part of the SPIR-V infrastructure, dedicated to rebuilding flat constant buffers into typed structs. SPIR-V often represents constant buffers as flat arrays of bytes, which can be difficult to decompile into meaningful HLSL or GLSL structs. This subsystem analyzes memory access patterns and type information to reconstruct the original struct definitions.

This process involves several stages, including identifying access chains, determining member types, and ultimately generating a structured representation of the constant buffer. The goal is to produce decompiled code that closely resembles the original authored shader, improving readability and maintainability.

For details, see [Constant Buffer Structuring](#3.4).

## Symbol Injection into SPIR-V

The final stage of the SPIR-V infrastructure involves injecting symbolic information back into the module. This is critical for generating human-readable decompiled code. Components like `BindingScanner`, `DescriptorBindingInfo`, `AnonymousMemberNamer`, and `DebugNameInjector` work together to achieve this.

`BindingScanner` and `DescriptorBindingInfo` identify and categorize descriptor bindings, providing context for resource access. `AnonymousMemberNamer` assigns meaningful names to members of structs that might otherwise be anonymous, while `DebugNameInjector` applies debug names to various SPIR-V entities. These processes ensure that the decompiled output includes relevant names for variables, functions, and types, making the code much easier to understand and debug.

For details, see [Symbol Injection into SPIR-V](#3.5).

---

