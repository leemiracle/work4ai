<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · extra page Text Blocks and Character Maps · fetched 2026-11-16 -->

# Text Blocks and Character Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)
- [test/expected/charmap.asm](test/expected/charmap.asm)
- [test/src/charmap.asm](test/src/charmap.asm)

</details>



## Overview and Scope

The text block and character map subsystem of `mgbdis` is responsible for translating raw ROM byte sequences into human-readable RGBDS assembly strings using custom character encodings. This page covers `CharacterMap` parsing, `SETCHARMAP` directive emission, multi-byte sequence matching algorithms, and the configuration of text blocks via `charmap=` or `cm=` magic label arguments.

Sources: `[mgbdis.py:213-250](), [test/src/charmap.asm:1-12]()`

---

## CharacterMap Parsing and Data Structures

Game Boy ROMs frequently use custom tile indices instead of ASCII for text rendering. `mgbdis` supports parsing character maps (often defined via `.sym` files or bundled directives) to map byte sequences back to their corresponding string tokens.

Character maps define bidirectional relationships between string literals and byte arrays. As seen in test definitions, directives like `CHARMAP` map character strings to one or more byte values [test/src/charmap.asm:1-12]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Charmap Definition File"]
        B["ROM Text Region"]
    end
    subgraph "CodeEntitySpace"
        C["Bank.process_text_in_range"]
        D["CharacterMap Engine"]
        E["SETCHARMAP Directive"]
    end
    A --> D
    B --> C
    C --> D
    D --> E
```

Sources: `[mgbdis.py:213-250](), [test/src/charmap.asm:1-12]()`

---

## The `charmap=` and `cm=` Block Arguments

When defining ranges within symbol files, text blocks can be configured to use specific character map definitions using block arguments. The `charmap=` (or its shorthand `cm=`) argument tells the disassembler which character map context to activate before processing the corresponding byte range.

*   **Argument syntax**: `.text:length,charmap=map_name` or `.text:length,cm=map_name`
*   **Behavior**: Emits a `SETCHARMAP` assembler directive prior to outputting the decoded text lines.

Sources: `[mgbdis.py:213-250]()`

---

## Multi-Byte Sequence Matching and Emission

Text disassembly does not merely process single bytes; it inspects streams of bytes to check for multi-byte character mappings (such as multi-byte control codes or wide glyphs). 

### Matching Algorithm Flow

```mermaid
graph TD
    NodeStart["Byte Stream Position"] --> NodeCheck["Lookup Multi-Byte Sequences"]
    NodeCheck --> NodeMatch{"Match Found?"}
    NodeMatch -- "Yes" --> NodeEmitString["Emit String Token / Literal"]
    NodeMatch -- "No" --> NodeFallback["Fallback to Single Byte db / Hex"]
    NodeEmitString --> NodeAdvance["Advance Stream Pointer"]
    NodeFallback --> NodeAdvance
```

Sources: `[mgbdis.py:213-250]()`

---

## SETCHARMAP Emission

When switching between different character maps across different blocks, `mgbdis` automatically generates `SETCHARMAP` statements in the output assembly stream, mirroring definitions established in files like `charmap.asm` [test/src/charmap.asm:1-12]().

```assembly
NEWCHARMAP cmap
CHARMAP "<up>", 1
CHARMAP "<down>", 2
```

Sources: `[test/src/charmap.asm:1-5](), [test/expected/charmap.asm:1-5]()`

---

