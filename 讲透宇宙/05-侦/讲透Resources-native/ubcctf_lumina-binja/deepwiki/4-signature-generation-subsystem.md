<!-- source: DeepWiki mcp.deepwiki.com · repo ubcctf/lumina-binja · page 4 Signature Generation Subsystem · fetched 2026-11-16 -->

# Signature Generation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sig/util.py](sig/util.py)
- [sig/x86.py](sig/x86.py)

</details>



The `sig/` package is responsible for computing function signatures compatible with IDA Pro's Lumina metadata sharing service. Because Binary Ninja uses different internal representations for instructions, relocations, and control flow compared to IDA Pro, this subsystem bridges the gap by performing architecture-specific linear disassemblies, filtering volatile references via relocation masking, and producing the standardized block-and-mask MD5 hashes expected by Lumina servers.

---

## Sig Base Class and Architecture Mapping

The foundational abstractions for signature generation reside in `sig/util.py`. The `Sig` class acts as an abstract base class that defines the common interface for all target architectures. Subclasses must implement the `calc_func_metadata` method, which accepts a Binary Ninja `Function` object and returns the calculated cryptographic hash alongside raw code bytes and mask bytes [sig/util.py:8-15]().

To avoid circular imports and enable on-demand loading of architecture-specific modules, a custom metaclass `_mapping` governs `ARCH_MAPPING`. This metaclass dynamically resolves and instantiates signature generators (such as `X86`) when requested by name [sig/util.py:17-30]().

For deep technical details on the abstract base contract, helper utilities like `hexdump`, and the lazy-loading metaclass architecture, see [Sig Base Class and Architecture Mapping](#4.1).

```mermaid
graph TD
    A["ARCH_MAPPING"] --> B["_mapping (metaclass)"]
    B --> C["Sig (sig/util.py)"]
    C --> D["X86 (sig/x86.py)"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Class hierarchy and lazy-loading architecture mapping.*

Sources: [sig/util.py:1-31]()

---

## x86 / x86_64 Signature Implementation

The concrete implementation for x86 and x86_64 architectures is implemented by the `X86` class in `sig/x86.py`. Rather than relying strictly on Binary Ninja's high-level LLIL or MLIL, the subsystem leverages the Capstone disassembly engine to linearly parse the function's address range from its starting address to the maximum extent of its address ranges [sig/x86.py:42-57]().

To handle relocations and volatile constants that change between binary compilations, `X86.calcrel` inspects instruction operands and computes a bitmask (`maskblock`) [sig/x86.py:23-40](). References to valid code locations or data variables—validated via `X86.valid_loc`—are masked out with `0xFF`, while stable instructions remain `0x00` [sig/x86.py:14-40](). Finally, the modified byte block and the corresponding mask block are concatenated and hashed using MD5 to yield the final Lumina signature hash [sig/x86.py:76-80]().

For detailed breakdowns of Capstone integration, relocation mask computation, and memory reference validation, see [x86 / x86_64 Signature Implementation](#4.2).

```mermaid
graph TD
    subgraph "Signature Generation Pipeline"
        F["Function (Binary Ninja)"] --> S["X86.calc_func_metadata"]
        S --> C["Cs (Capstone Disassembler)"]
        C --> D["CsInsn Instruction Stream"]
        D --> R["X86.calcrel (Relocation Masking)"]
        R --> V["X86.valid_loc (Reference Check)"]
        V --> M["MD5 Hash Computation"]
    end

    style F fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Flow of function data from Binary Ninja through Capstone and relocation masking to final MD5 signature calculation.*

Sources: [sig/x86.py:12-80]()

---

