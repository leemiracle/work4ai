<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · extra page Binary Struct Definitions (ktool_macho & lib0cyn.structs) · fetched 2026-11-16 -->

# Binary Struct Definitions (ktool_macho & lib0cyn.structs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool_macho/base.py](src/ktool_macho/base.py)
- [src/ktool_macho/binding.py](src/ktool_macho/binding.py)
- [src/ktool_macho/structs.py](src/ktool_macho/structs.py)
- [src/lib0cyn/structs.py](src/lib0cyn/structs.py)

</details>



This page details the structural metaprogramming layer in `lib0cyn/structs.py` and its application to Mach-O binaries in `ktool_macho/structs.py`. The framework bridges raw binary byte streams and Python objects, supporting dynamic size calculations, bitfields, unions, 32/64-bit padding variations, and mutation tracking.

---

## 1. The Metaprogramming Layer (`lib0cyn.structs`)

The core abstraction for parsing binary structures is the `Struct` class defined in `src/lib0cyn/structs.py`. Instead of relying on Python's built-in `struct` module dynamically for every attribute access, `lib0cyn` maps structured field dictionaries (`FIELDS`) to byte slices, enabling automatic packing and unpacking with read-write property semantics [src/lib0cyn/structs.py:154-164]().

### Primitive Types and Masking
Sizes and types are optimized for hot code paths using bit manipulation masks [src/lib0cyn/structs.py:24-29]`:
- `type_mask` (`0xffff0000`) and `size_mask` (`0xffff`)
- Unsigned primitives: `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` [src/lib0cyn/structs.py:35-38]()
- Signed primitives: `int8_t`, `int16_t`, `int32_t`, `int64_t` (combined with `type_sint`) [src/lib0cyn/structs.py:31-43]()
- Character arrays (`char_t`) and byte arrays (`bytes_t`) support custom lengths up to 64 bytes natively via list comprehensions [src/lib0cyn/structs.py:45-51]().

### Advanced Layout Helpers
- **`pad_for_64_bit_only`**: Handles architecture-dependent padding differences between 32-bit and 64-bit structs without duplicating definitions. It resolves to a size of zero if the pointer size is not 8 [src/lib0cyn/structs.py:59-67]().
- **`Bitfield`**: Decodes bit-packed fields using a dictionary of field names to bit sizes. Bitfields are decoded via `Bitfield.decode_bitfield()` [src/lib0cyn/structs.py:70-96]().
- **`StructUnion`**: Allows multiple `Struct` types or nested unions to share the same memory space, assuming uniform sizing [src/lib0cyn/structs.py:98-132]().

### Diagram: Metaprogramming Architecture

```mermaid
graph TD
    Bytes["RawByteStream"] -->|Unpack| StructClass["lib0cyn.structs.Struct"]
    subclass["SubclassMachOStructs"] -->|Inherits FIELDS| StructClass
    StructClass -->|Evaluates| MaskOp["BitMaskAndSizeCalc"]
    MaskOp --> Prim["uint32_t / uint64_t / char_t"]
    MaskOp --> BF["lib0cyn.structs.Bitfield"]
    MaskOp --> SU["lib0cyn.structs.StructUnion"]
    MaskOp --> Pad["lib0cyn.structs.pad_for_64_bit_only"]
```

Sources: [src/lib0cyn/structs.py:15-132]()

---

## 2. Mach-O Struct & Enum Definitions (`ktool_macho.structs`)

`ktool_macho/structs.py` defines Mach-O specific headers, load commands, and sections by subclassing `Struct`. 

### File and Image Headers
- **`fat_header` & `fat_arch`**: Parse FAT binary headers and architecture slices [src/ktool_macho/structs.py:33-75]().
- **`mach_header` & `mach_header_64`**: Represent the primary Mach-O header for 32-bit and 64-bit binaries, tracking magic numbers, CPU types, file types, and load command counts (`loadcnt`, `loadsize`) [src/ktool_macho/structs.py:77-121]().

### Load Commands and Sections
- **`segment_command` & `segment_command_64`**: Define segment load commands (`LC_SEGMENT` / `LC_SEGMENT_64`), including virtual memory mapping attributes (`vmaddr`, `vmsize`, `fileoff`, `filesize`) and protection flags [src/ktool_macho/structs.py:136-196]().
- **`section` & `section_64`**: Define segment sections containing raw data references, alignment, and relocation offsets [src/ktool_macho/structs.py:198-250]().
- **`unk_command`**: Fallback structure for unhandled load commands [src/ktool_macho/structs.py:123-135]().

### Field Composers
Custom formatting hooks such as `cmd_composer` and `os_tuple_composer` map raw numeric constants to descriptive strings using ANSI styling and enumeration lookups [src/ktool_macho/structs.py:19-31]().

Sources: [src/ktool_macho/structs.py:15-250]()

---

## 3. Binding, Rebase, and Fixup Opcodes (`ktool_macho.binding`)

Low-level rebase and bind opcodes used by dyld info load commands are defined as integer enumerations in `src/ktool_macho/binding.py` [src/ktool_macho/binding.py:1-49]().

- **`REBASE_OPCODE`**: Encapsulates rebase opcodes such as `DONE`, `SET_TYPE_IMM`, `SET_SEGMENT_AND_OFFSET_ULEB`, and `DO_REBASE_IMM_TIMES` [src/ktool_macho/binding.py:19-29]().
- **`BINDING_OPCODE`**: Encapsulates binding opcodes like `SET_DYLIB_ORDINAL_IMM`, `SET_ADDEND_SLEB`, `DO_BIND`, and `THREADED` [src/ktool_macho/binding.py:31-46]().
- **Threaded Bind Subopcodes**: Constants like `BIND_SUBOPCODE_THREADED_APPLY` handle modern chained fixups [src/ktool_macho/binding.py:48-49]().

Sources: [src/ktool_macho/binding.py:1-49]()

---

## 4. Struct Lifecycle and Data Flow

When parsing a Mach-O file, byte arrays are passed into concrete `Struct` subclasses. The underlying attributes remain synchronized with the raw byte buffer (`.raw`), enabling both inspection and in-place patching [src/lib0cyn/structs.py:154-164]().

### Diagram: Byte-to-Object Data Flow

```mermaid
graph LR
    RawBytes["SliceBytes"] -->|Loaded via create_with_bytes| MachHeader["ktool_macho.structs.mach_header_64"]
    subclass["ktool_macho.structs.segment_command_64"] -->|Parses| Fields["FIELDS Dictionary"]
    Fields --> Attrs["Python Attributes (vmaddr, filesize)"]
    Attrs -->|Mutation| RawBuffer["Updated .raw Property"]
```

Sources: [src/lib0cyn/structs.py:122-164](), [src/ktool_macho/structs.py:99-121]()

---

