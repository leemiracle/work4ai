<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · page 3 Text Rendering Engine · fetched 2026-11-16 -->

# Text Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/microtext.py](plugins/lucid/microtext.py)
- [plugins/lucid/text.py](plugins/lucid/text.py)

</details>



The Text Rendering Engine provides the foundation for Lucid's interactive microcode visualization [plugins/lucid/text.py:7-16](). It bridges low-level Hex-Rays microcode structures (`mba_t`, `mblock_t`, `minsn_t`, `mop_t`) into an interactive, hierarchical text model that supports bidirectional mapping between rendered text and underlying compiler objects [plugins/lucid/microtext.py:13-25]().

This parent page outlines the two main layers of the rendering system: the generic, reusable text abstraction primitives [plugins/lucid/text.py:18-24]() and the microcode-specific wrapper classes [plugins/lucid/microtext.py:13-20](). For detailed technical specifications, token index calculations, and cursor translation mechanisms, consult the child pages linked below.

---

## Text Hierarchy and Abstraction

```mermaid
graph TD
    TextBlock["TextBlock"] --> TextLine["TextLine"]
    TextLine --> TextToken["TextToken"]
    TextToken --> TextCell["TextCell"]
```
*Figure 1: Text Abstraction Class Hierarchy spanning from composite blocks down to individual cells.*

Sources: [plugins/lucid/text.py:18-204]()

---

## 3.1. Generic Text Model (`text.py`)

The generic text model establishes a strict hierarchical tree structure based on nesting [plugins/lucid/text.py:10-16](). At the lowest level, `TextCell` represents an atomic printable unit akin to a word in a paragraph, holding raw or colored text and an optional associated address [plugins/lucid/text.py:18-33](). Building upon cells, `TextToken` enables nesting of child tokens and cells while computing text span indices (`_token_ranges`) to track character offsets [plugins/lucid/text.py:64-83](). 

Lines of text are represented by `TextLine`, which automatically aggregates the text representations of its child tokens [plugins/lucid/text.py:198-204](). Entire views or multi-line structures are encapsulated by `TextBlock`. Together, these classes provide coordinate lookup functions like `get_token_at_index()` and address resolution utilities like `get_address_at_index()` [plugins/lucid/text.py:135-196]().

For detailed information on token ranges, position lookups, and address maps, see [Generic Text Model (text.py)](#3.1).

Sources: [plugins/lucid/text.py:18-204]()

---

## Microcode Text Mapping

```mermaid
graph TD
    mba_t["mba_t"] --> MicrocodeText["MicrocodeText"]
    mblock_t["mblock_t"] --> MicroBlockText["MicroBlockText"]
    minsn_t["minsn_t"] --> MicroInstructionToken["MicroInstructionToken"]
    mop_t["mop_t"] --> MicroOperandToken["MicroOperandToken"]
```
*Figure 2: Mapping between Hex-Rays SDK microcode structures and Lucid text tokens.*

Sources: [plugins/lucid/microtext.py:13-25](), [plugins/lucid/microtext.py:92-102](), [plugins/lucid/microtext.py:156-168]()

---

## 3.2. Microcode Text (`microtext.py`)

The microcode text layer wraps native Hex-Rays microcode SDK structures into specialized subclasses of the generic text model [plugins/lucid/microtext.py:13-20](). `MicroOperandToken` wraps `mop_t` operands, recursively parsing sub-operations, call arguments, address expressions, and constant values [plugins/lucid/microtext.py:92-150](). `MicroInstructionToken` wraps `minsn_t` instructions, rendering them via `insn._print()` and building child operand trees [plugins/lucid/microtext.py:156-194]().

Additionally, this layer introduces auxiliary annotation tokens such as `BlockHeaderLine`, `LinePrefixToken`, `BlockNumberToken`, and `AddressToken` to inject interactive metadata, block boundary headers, and use/def annotations directly into the rendered display [plugins/lucid/microtext.py:46-87]().

For detailed breakdowns of block rendering, annotation tokens, and maturity-level cursor translation, see [Microcode Text (microtext.py)](#3.2).

Sources: [plugins/lucid/microtext.py:13-200]()

---

