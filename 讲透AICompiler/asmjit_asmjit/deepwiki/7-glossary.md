<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 7 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [asmjit-testing/tests/asmjit_test_assembler_a64.cpp](asmjit-testing/tests/asmjit_test_assembler_a64.cpp)
- [asmjit/arm/a64assembler.cpp](asmjit/arm/a64assembler.cpp)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/ujit/unicompiler.h](asmjit/ujit/unicompiler.h)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the AsmJit library. It serves as a technical reference for onboarding engineers to understand the internal language and architectural components of the framework.

### Core Architectural Terms

| Term | Definition | Key Classes / Files |
| :--- | :--- | :--- |
| **CodeHolder** | The central container for generated code. It manages sections, labels, symbols, and relocations. | `CodeHolder` [asmjit/core/codeholder.h:138-138]() |
| **Emitter** | An abstract interface for emitting instructions. It has three main implementations: Assembler, Builder, and Compiler. | `BaseEmitter` [asmjit/core/emitter.h:151-151]() |
| **Assembler** | A low-level emitter that generates machine code directly into a buffer. | `BaseAssembler` [asmjit/core/assembler.h:133-133]() |
| **Builder** | An intermediate emitter that creates a linked-list of `BaseNode` objects, allowing for post-processing. | `BaseBuilder` [asmjit/core/builder.h:135-135]() |
| **Compiler** | The highest-level emitter. It uses the Node system and includes a sophisticated Register Allocator (RA). | `BaseCompiler` [asmjit/core/compiler.h:142-142]() |
| **Operand** | A representation of an instruction argument, such as a register, memory location, or immediate value. | `Operand` [asmjit/core/operand.h:182-182]() |
| **VirtMem** | A namespace providing OS-independent abstractions for virtual memory management (alloc, free, protect). | `VirtMem` [asmjit/core/virtmem.h:216-216]() |

**Sources:** [asmjit/core.h:53-72](), [asmjit/core/codeholder.h:138-138](), [asmjit/core/emitter.h:151-151](), [asmjit/core/virtmem.h:216-216]()

---

### Emitter and Node System

The "Node System" is the intermediate representation (IR) used by the `Builder` and `Compiler`. Instead of immediate serialization to machine code, instructions and directives are stored as nodes.

*   **InstNode**: Represents a machine instruction.
*   **FuncNode**: Represents a function definition, including its signature and stack frame. [asmjit/core.h:70-72]()
*   **LabelNode**: Represents a location in the code that can be jumped to.
*   **Pass**: A processing step that iterates over the node list (e.g., for optimization or register allocation).

#### Code Entity Space: Emitter Hierarchy
```mermaid
graph TD
    subgraph "Emitter Hierarchy"
    BaseEmitter["BaseEmitter (core/emitter.h)"]
    BaseAssembler["BaseAssembler (core/assembler.h)"]
    BaseBuilder["BaseBuilder (core/builder.h)"]
    BaseCompiler["BaseCompiler (core/compiler.h)"]
    end

    BaseEmitter --> BaseAssembler
    BaseEmitter --> BaseBuilder
    BaseBuilder --> BaseCompiler

    subgraph "Data Storage"
    CodeBuffer["CodeBuffer (core/codebuffer.h)"]
    NodeList["Node List (BaseNode)"]
    end

    BaseAssembler -- "Direct Write" --> CodeBuffer
    BaseBuilder -- "Creates" --> NodeList
    BaseCompiler -- "Extends" --> NodeList
    
    NodeList -- "Serialized by" --> BaseAssembler
```
**Sources:** [asmjit/core.h:53-72](), [asmjit/core/emitter.h:151-151](), [asmjit/core/builder.h:135-135](), [asmjit/core/compiler.h:142-142]()

---

### X86-Specific Jargon

*   **VEX/EVEX**: Encoding schemes for Intel AVX and AVX-512 instructions. AsmJit handles the complexities of mapping VEX instructions to EVEX equivalents when AVX-512 is available. [tools/tablegen-x86.js:89-106]()
*   **MIB**: Memory Index Base. A specific operand type used in instructions like `bndldx` and `bndstx`. [tools/tablegen-x86.js:205-207]()
*   **GPExt / AVXExt**: Enumerations used in the `UniCompiler` to track available CPU feature extensions. [asmjit/ujit/unicompiler.h:39-87]()

#### Natural Language to Code Entity: X86 Instruction Table Generation
```mermaid
graph LR
    subgraph "Natural Language Space"
    JSON_DB["Instruction JSON Database"]
    TableGen_Script["Table Generation Logic"]
    CPP_Tables["C++ Static Tables"]
    end

    subgraph "Code Entity Space"
    ISA_JSON["db/isa_x86.json"]
    JS_Logic["tools/tablegen-x86.js"]
    InstDB["asmjit/x86/x86instdb.cpp"]
    end

    JSON_DB -.-> ISA_JSON
    TableGen_Script -.-> JS_Logic
    CPP_Tables -.-> InstDB

    ISA_JSON -- "Read by" --> JS_Logic
    JS_Logic -- "Generates" --> InstDB
```
**Sources:** [tools/tablegen-x86.js:33-40](), [db/isa_x86.json:1-36](), [asmjit/ujit/unicompiler.h:39-87]()

---

### AArch64-Specific Jargon

*   **LogicalImm**: An encoded immediate value used in AArch64 logical instructions (AND, ORR). [db/isa_aarch64.json:33-38]()
*   **ShiftImm**: An immediate used for bitwise shifts (LSL, LSR, ASR) within an instruction. [db/isa_aarch64.json:31-36]()
*   **SizeOp**: A helper structure in the AArch64 assembler used to encode the `Q`, `Size`, and `Scalar` fields in SIMD opcodes. [asmjit/arm/a64assembler.cpp:76-135]()

**Sources:** [db/isa_aarch64.json:31-38](), [asmjit/arm/a64assembler.cpp:76-135]()

---

### Build and Configuration Terms

*   **ASMJIT_EMBED**: A CMake option to include AsmJit directly as source code in another project without creating a separate library file. [CMakeLists.txt:11-15]()
*   **ASMJIT_STATIC**: Builds AsmJit as a static library. [CMakeLists.txt:65-65]()
*   **ABI Namespace**: An inline namespace (e.g., `asmjit::v0`) used to prevent linking incompatible versions of the library. [CONTRIBUTING.md:84-85]()
*   **Sanitizers**: Tools like ASan (Address), MSan (Memory), and UBSan (Undefined Behavior) used in CI to detect memory and logic errors. [asmjit/core/api-config.h](), [.github/workflows/build.yml:39-41]()

### Testing Infrastructure

| Tool | Purpose | File |
| :--- | :--- | :--- |
| **asmjit_test_runner** | The primary unit testing executable. | [.github/workflows/build-config.json:15-15]() |
| **asmjit_test_instinfo** | Validates instruction database queries and properties. | [.github/workflows/build-config.json:22-22]() |
| **asmjit_bench_codegen** | Measures the performance of code generation. | [.github/workflows/build-config.json:24-24]() |

**Sources:** [CMakeLists.txt:64-75](), [CONTRIBUTING.md:84-85](), [.github/workflows/build.yml:39-41](), [.github/workflows/build-config.json:15-24]()