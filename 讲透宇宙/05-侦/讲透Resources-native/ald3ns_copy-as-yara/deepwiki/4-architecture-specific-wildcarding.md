<!-- source: DeepWiki mcp.deepwiki.com · repo ald3ns/copy-as-yara · page 4 Architecture-Specific Wildcarding · fetched 2026-11-16 -->

# Architecture-Specific Wildcarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wildcarding/__init__.py](wildcarding/__init__.py)
- [wildcarding/base.py](wildcarding/base.py)

</details>



This page provides an overview of the `wildcarding` package, which is responsible for applying architecture-specific wildcards to instruction bytes. It details how the appropriate wildcard handler is selected based on the target architecture and introduces the base class contract for these handlers. Specific wildcarding strategies for different architectures are covered in child pages.

The `YaraGenerator`'s `apply_wildcards` method [yara_generator.py:46-46]() orchestrates the use of these handlers to modify the `hex_str` field of `InstructionInfo` objects [instruction.py:19-19]().

## WildcardHandler Base and Factory

The `wildcarding` package defines a base class, `WildcardHandler` [wildcarding/base.py:5-5](), which establishes the contract for all architecture-specific wildcarding implementations. This base class requires subclasses to implement the `apply_wildcards` method [wildcarding/base.py:12-14](), which takes an `InstructionInfo` object and modifies its `hex_str` field to include wildcards.

To select the correct handler for a given BinaryView (`bv`), a factory function `get_wildcard_handler` [wildcarding/__init__.py:6-6]() is provided. This function inspects the architecture name of the BinaryView and dispatches to the appropriate concrete `WildcardHandler` implementation. If the architecture is not explicitly handled, it defaults to the `X86WildcardHandler` [wildcarding/__init__.py:17-18]().

For details on the `WildcardHandler` base class and the `get_wildcard_handler` factory function, see [WildcardHandler Base and Factory](#4.1).

### Wildcard Handler Dispatch
```mermaid
graph TD
    subgraph "wildcarding/__init__.py"
        get_wildcard_handler(get_wildcard_handler(bv))
    end

    subgraph "wildcarding/base.py"
        WildcardHandlerBase["WildcardHandler (Base Class)"]
    end

    subgraph "wildcarding/x86.py"
        X86Handler[X86WildcardHandler]
    end

    subgraph "wildcarding/arm.py"
        ArmHandler[ArmWildcardHandler]
    end

    subgraph "wildcarding/mips.py"
        MipsHandler[MipsWildcardHandler]
    end

    get_wildcard_handler --> |bv.arch.name.lower() == "x86"| X86Handler
    get_wildcard_handler --> |bv.arch.name.lower() == "arm" or "aarch64"| ArmHandler
    get_wildcard_handler --> |bv.arch.name.lower() == "mips"| MipsHandler
    get_wildcard_handler --> |Else (Default)| X86Handler

    X86Handler --implements--> WildcardHandlerBase
    ArmHandler --implements--> WildcardHandlerBase
    MipsHandler --implements--> WildcardHandlerBase
```
Sources: [wildcarding/__init__.py:6-18](), [wildcarding/base.py:5-14]()

## x86 / x86_64 Wildcarding

The `X86WildcardHandler` is responsible for applying wildcards to x86 and x86_64 instructions. This handler focuses on common patterns where parts of an instruction, such as immediate values or addresses, are likely to change between different compilations or environments. Key strategies include masking call instruction targets and wildcarding struct-packed addresses using `PossibleAddressToken`s.

For a detailed explanation of the x86/x64 wildcarding strategies, see [x86 / x86_64 Wildcarding](#4.2).

Sources: [wildcarding/__init__.py:10-11]()

## ARM and MIPS Wildcarding

The `ArmWildcardHandler` and `MipsWildcardHandler` provide architecture-specific wildcarding for ARM/AArch64 and MIPS instructions, respectively. These handlers primarily focus on wildcarding branch and link instruction offsets, which are frequently relative and can vary depending on the code's position in memory.

For a detailed explanation of the ARM and MIPS wildcarding strategies, see [ARM and MIPS Wildcarding](#4.3).

Sources: [wildcarding/__init__.py:12-15]()

---

