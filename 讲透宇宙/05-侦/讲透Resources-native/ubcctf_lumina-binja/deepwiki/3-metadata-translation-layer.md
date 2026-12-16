<!-- source: DeepWiki mcp.deepwiki.com · repo ubcctf/lumina-binja · page 3 Metadata Translation Layer · fetched 2026-11-16 -->

# Metadata Translation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parsing.py](parsing.py)
- [type.py](type.py)

</details>



The Metadata Translation Layer bridges Binary Ninja's internal representation of analysis data—such as functions, variables, comments, and types—with Lumina's serialized binary metadata schemas. Managed primarily via `parsing.py` and `type.py`, this layer handles two core directions: serializing analysis data into push and pull payloads for the Lumina server, and reconstructing Binary Ninja code entities from received Lumina metadata chunks.

For detailed technical breakdowns, see the child pages:
- [Extracting and Crafting Metadata](#3.1)
- [Applying Metadata to Binary Ninja](#3.2)
- [Type Reconstruction (type.py)](#3.3)

Sources: [parsing.py:1-154](), [type.py:1-91]()

---

## 3.1 Extracting and Crafting Metadata

The extraction pipeline inspects Binary Ninja `Function` structures and translates them into Lumina metadata chunk structures. The `extract_md` function evaluates function comments, instruction comments, and signatures using signature generators [parsing.py:18-54](). `craft_push_md` calculates binary-level metadata such as file MD5 checksums and package payloads [parsing.py:57-82](). Conversely, `craft_pull_md` groups functions by architecture to build bulk query payloads for the Lumina server [parsing.py:90-112]().

For deep technical details, chunk type constants, and payload construction mechanics, see [Extracting and Crafting Metadata](#3.1).

Sources: [parsing.py:18-112]()

```mermaid
graph TD
    sub-title["Metadata Extraction and Push Pipeline"]
    BinaryView["BinaryView\n(bv.file.original_filename)"] -->|Read Bytes| FileBuffer["File Buffer"]
    FileBuffer -->|Transform['MD5'].encode| InputMD5["input_md5"]
    Function["Binary Ninja Function\n(func.comment, comments)"] -->|extract_md| MetadataChunks["Metadata Chunks\n(MD_FUNC_CMT, MD_INSN_CMT)"]
    MetadataChunks -->|gen.calc_func_metadata| Signature["Function Signature\n(signature)"]
    InputMD5 --> PushPayload["craft_push_md Container\n(PushMdOpt.PUSH_OVERRIDE_IF_BETTER)"]
    MetadataChunks --> PushPayload
    Signature --> PushPayload
```
Sources: [parsing.py:18-82]()

---

## 3.2 Applying Metadata to Binary Ninja

When metadata is retrieved from a Lumina server, `apply_md` translates the server's container responses back into Binary Ninja primitives [parsing.py:116-154](). It updates function names, assigns function and instruction-level comments, applies complex type signatures, and reconstructs stack frames by translating variable offsets between Lumina's stack layout and Binary Ninja's `rbp`-relative representation [parsing.py:122-151]().

For full code paths, offset translation formulas, and reanalysis triggers, see [Applying Metadata to Binary Ninja](#3.2).

Sources: [parsing.py:116-154]()

```mermaid
graph TD
    sub-title["Metadata Application to Binary Ninja Entities"]
    LuminaResponse["Lumina Container Response\n(info.metadata)"] -->|apply_md| ParseChunks["Chunk Iterator\n(info.metadata.serialized_data.chunks)"]
    ParseChunks -->|MD_INSN_CMT / MD_INSN_REPCMT| SetInsnComment["func.set_comment_at()\n(addr = func.start + c.offset)"]
    ParseChunks -->|MD_TYPE_INFO| SetType["construct_type()\n(func.function_type = t)"]
    ParseChunks -->|MD_FRAME_DESC| SetStack["func.delete_auto_stack_var()\nfunc.create_user_stack_var()"]
    SetStack --> Reanalyze["func.reanalyze()"]
```
Sources: [parsing.py:116-154]()

---

## 3.3 Type Reconstruction (`type.py`)

Type translation relies on `construct_type`, which dispatches Lumina `tinfo` structures to specific builders based on base type mappings [type.py:89-91](). It translates primitive types, pointers, arrays, functions, complex typedefs, and bitfields [type.py:11-60](). It also maps calling conventions and floating-point widths from Lumina specifications to Binary Ninja equivalents [type.py:24-31, 63-68]().

For detailed mappings of `basetype_mapping`, calling convention converters, and pointer modifiers, see [Type Reconstruction (type.py)](#3.3).

Sources: [type.py:1-91]()

```mermaid
graph TD
    sub-title["Lumina TInfo to Binary Ninja Type Dispatch"]
    TInfoContainer["Lumina TInfo Container\n(tinfo.typedef.basetype)"] -->|construct_type| Dispatch["basetype_mapping Dictionary"]
    Dispatch -->|BT_PTR| PtrBuilder["construct_ptr()\n(Type.pointer_of_width)"]
    Dispatch -->|BT_ARRAY| ArrayBuilder["construct_arr()\n(Type.array)"]
    Dispatch -->|BT_FUNC| FuncBuilder["construct_func()\n(Type.function & cc_mapping)"]
    Dispatch -->|BT_COMPLEX| ComplexBuilder["construct_cmplx()\n(lib.named_types / NamedTypeReference)"]
    Dispatch -->|BT_BITFIELD| BitfieldBuilder["construct_bitfield()\n(Byte Array Fallback)"]
    Dispatch -->|BT_INT8 to BT_INT128| IntBuilder["Type.int()\n(sign = not IntFlags.BTMT_USIGNED)"]
```
Sources: [type.py:11-87]()

---

