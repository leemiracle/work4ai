<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 3 Write Path: Bytecode Modification · fetched 2026-11-16 -->

# Write Path: Bytecode Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp/src/write/encode.rs](crates/hbc-decomp/src/write/encode.rs)
- [crates/hbc-decomp/src/write/mod.rs](crates/hbc-decomp/src/write/mod.rs)

</details>



The write-path subsystem provides the capability to modify existing Hermes Bytecode (HBC) files or create new ones from scratch. Unlike the decompilation pipeline, which focuses on lifting bytecode to JavaScript, the write path operates at the bytecode level using **HASM** (Hermes Assembly) and direct binary patching.

This subsystem is designed for security research, instrumentation, and hot-patching of React Native bundles. It supports modifications ranging from simple string replacements to complex function body injections and stub insertion for tracing.

### System Architecture

The write path is organized into several layers, starting from textual assembly parsing down to binary serialization and SHA-1 footer recalculation.

#### Data Flow: Assembly to Binary
The following diagram illustrates how a textual representation of Hermes bytecode is transformed into a valid, executable HBC file.

**Bytecode Assembly Pipeline**
```mermaid
graph TD
    subgraph "Textual Space"
        HASM["HASM Source (.hasm)"]
    end

    subgraph "hbc-decomp::write"
        Parser["parse_hasm_with_context"]
        InsnVec["Vec&lt;Instruction&gt;"]
        Encoder["encode_function_body"]
        Patch["patch_function_body"]
    end

    subgraph "Binary Space"
        RawBytes["Raw Bytecode Image"]
        FinalHBC["Patched HBC File"]
    end

    HASM --> Parser
    Parser --> InsnVec
    InsnVec --> Encoder
    Encoder --> Patch
    Patch --> RawBytes
    RawBytes --> FinalHBC
```
**Sources:** [crates/hbc-decomp/src/write/mod.rs:1-27](), [crates/hbc-decomp/src/write/encode.rs:33-42]()

### Core Components

#### 1. HASM: Hermes Assembly Format
HASM is the textual dialect used by `hermes-decomp` to represent bytecode in a human-readable and editable format. The write path provides a round-trip mechanism: `emit_hasm_function` converts a binary function into HASM, and `parse_hasm_with_context` converts it back into an instruction stream.

For details, see [HASM: Hermes Assembly Format](#3.1).

#### 2. Instruction Encoding
The `encode` module is responsible for converting high-level `Instruction` objects back into the specific bit-patterns required by the Hermes VM. This process is version-aware, using the `BytecodeFormat` to determine operand widths and opcode values.

*   **`encode_instruction`**: Encodes a single opcode and its operands [crates/hbc-decomp/src/write/encode.rs:8-30]().
*   **`write_operand`**: Handles the low-level serialization of different operand types like `Reg8`, `UInt32`, and `Addr32` [crates/hbc-decomp/src/write/encode.rs:44-122]().

#### 3. Patching and Injection
The patching engine allows for surgical modifications of an existing HBC file. This includes:
*   **String Patching**: Replacing strings by ID or by value, with support for length-changing updates that trigger global offset relocation.
*   **Function Patching**: Replacing a function's bytecode with a new set of instructions.
*   **Stub Injection**: Automatically inserting common patterns like `NopPad` (for alignment) or `LogEntry` (for instrumentation).

For details, see [Patching, Injection, and File Creation](#3.2).

#### 4. Serialization and Integrity
Hermes files are not just raw bytecode; they include complex headers, offset tables, and a trailing SHA-1 hash for integrity verification. The `serialize` and `footer` modules ensure that any modification results in a valid file structure.

*   **`finalize_raw_image`**: Assembles the various sections (header, strings, instructions) into a contiguous buffer [crates/hbc-decomp/src/write/mod.rs:26-26]().
*   **`rehash_footer`**: Recalculates the SHA-1 checksum at the end of the file, which is mandatory for the Hermes VM to load the bundle [crates/hbc-decomp/src/write/footer.rs:16-16]().

### Code Entity Mapping

The following diagram maps the high-level write operations to the specific Rust functions and modules that implement them.

**Write Path Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command (hbc-decomp-cli)"
        C1["run_asm"]
        C2["run_patch_string"]
        C3["run_inject_stub"]
    end

    subgraph "Library API (hbc-decomp)"
        L1["patch_function_body"]
        L2["patch_string_by_id"]
        L3["inject_stub"]
        L4["encode_function_body"]
        L5["rehash_footer"]
    end

    C1 --> L1
    C2 --> L2
    C3 --> L3
    L1 --> L4
    L1 --> L5
    L2 --> L5
    L3 --> L5
```
**Sources:** [crates/hbc-decomp-cli/src/commands/write_cmd.rs:107-220](), [crates/hbc-decomp/src/write/mod.rs:14-27]()

### Version Support and Constraints
The write path distinguishes between "Legacy" (pre-v97) and "Modern" (v97+) HBC formats. 
*   **Legacy**: Full support for creation, patching, and assembly.
*   **Modern**: Supports string patching, function body resizing, and stub injection. Creating a modern file from scratch is currently not supported [crates/hbc-decomp-cli/src/commands/write_cmd.rs:18-34]().

**Sources:**
- [crates/hbc-decomp/src/write/mod.rs:1-27]()
- [crates/hbc-decomp/src/write/encode.rs:1-122]()
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs:1-220]()
- [CONTRIBUTING.md:31-35]()

---

