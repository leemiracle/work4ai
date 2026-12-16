<!-- source: DeepWiki mcp.deepwiki.com · repo ejfkdev/ddc · extra page Cross-Reference Search (findrefs) · fetched 2026-11-16 -->

# Cross-Reference Search (findrefs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/findrefs.rs](crates/ddc-cli/src/findrefs.rs)

</details>



## Purpose and Scope

The cross-reference search subsystem, implemented in `crates/ddc-cli/src/findrefs.rs`, provides high-performance reference scanning over raw DEX images without requiring full DEX file parsing, instruction lifting, or method decompilation [crates/ddc-cli/src/findrefs.rs:1-10]. By operating directly on byte-level MUTF-8 strings and validating table ranges lazily, `findrefs` enables grep-like queries across multiple DEX files in large Android packages [crates/ddc-cli/src/findrefs.rs:3-9].

Sources: `crates/ddc-cli/src/findrefs.rs:1-10`

---

## Query Types and Data Structures

User queries are modeled by the `FindQuery` enum, which categorizes searches into strings, type references, methods, and fields [crates/ddc-cli/src/findrefs.rs:19-36]. When a match is discovered, a `Hit` struct records the source DEX, owner class, owner method, instruction type, and the list of matched target strings or member descriptors [crates/ddc-cli/src/findrefs.rs:50-62].

| Enum Variant / Struct | Fields | Role |
| :--- | :--- | :--- |
| `FindQuery::String` | `String` | Substring match against string literals [crates/ddc-cli/src/findrefs.rs:21-22] |
| `FindQuery::Type` | `String` | Substring match against normalized type names [crates/ddc-cli/src/findrefs.rs:23-25] |
| `FindQuery::Method` | `class: Option<String>`, `name: String`, `fuzzy_class: bool` | Method reference matching [crates/ddc-cli/src/findrefs.rs:26-30] |
| `FindQuery::Field` | `class: Option<String>`, `name: String`, `fuzzy_class: bool` | Field reference matching [crates/ddc-cli/src/findrefs.rs:31-35] |
| `Hit` | `dex`, `class`, `method`, `insn`, `targets` | Represents a single reference match in a method [crates/ddc-cli/src/findrefs.rs:50-62] |

Sources: `crates/ddc-cli/src/findrefs.rs:19-62`

---

## Zero-Copy DEX Image Scanning (`RawDex`)

To avoid the overhead of full materialization, `RawDex` parses only the DEX file header and validates table offsets and bounds [crates/ddc-cli/src/findrefs.rs:99-151]. 

```rust
pub(crate) struct RawDex<'a> {
    pub(crate) d: &'a [u8],
    pub(crate) str_n: usize,
    pub(crate) str_off: usize,
    pub(crate) type_n: usize,
    pub(crate) type_off: usize,
    pub(crate) proto_off: usize,
    pub(crate) field_n: usize,
    pub(crate) field_off: usize,
    pub(crate) method_n: usize,
    pub(crate) method_off: usize,
    pub(crate) cls_n: usize,
    pub(crate) cls_off: usize,
}
```

Methods on `RawDex` perform zero-copy lookups into the underlying byte slice:
- `RawDex::parse`: Validates the `dex\n` magic header and ensures string, type, field, method, and class definition offsets do not exceed buffer bounds [crates/ddc-cli/src/findrefs.rs:117-151].
- `RawDex::string_bytes`: Locates raw MUTF-8 bytes for a string index, skipping variable-length ULEB128 headers [crates/ddc-cli/src/findrefs.rs:158-176].
- `RawDex::type_bytes` and `RawDex::class_name`: Resolve type descriptors (e.g., `Lcom/foo/Bar;`) to internal class names [crates/ddc-cli/src/findrefs.rs:183-203].

Sources: `crates/ddc-cli/src/findrefs.rs:99-203`

---

## Opcode Classification and Prefiltering

To quickly dismiss methods that cannot possibly reference a target, `findrefs` classifies every Dalvik opcode using bitmasks [crates/ddc-cli/src/findrefs.rs:64-85]. The four reference-carrying opcode families are represented as single-bit flags:

```rust
const K_STRING: u8 = 1;
const K_TYPE: u8 = 2;
const K_FIELD: u8 = 4;
const K_METHOD: u8 = 8;
```

A static lookup array `OPCODE_KINDS` maps each of the 256 possible opcode bytes to a combined bitmask via `opcode_kinds` [crates/ddc-cli/src/findrefs.rs:70-97]. This enables single-array-load filtering during instruction scanning [crates/ddc-cli/src/findrefs.rs:87-97].

Sources: `crates/ddc-cli/src/findrefs.rs:64-97`

---

## Pipelined Scanning Architecture

The following diagram illustrates the data flow and execution pipeline of the cross-reference search from raw binary input to rendered `Hit` results.

```mermaid
graph TD
    RawInput["Raw DEX Byte Slice (d: &[u8])"] --> ParseRaw["RawDex::parse(d)"]
    ParseRaw --> ValidateBounds["Table Range & Magic Validation"]
    ValidateBounds --> QueryTarget["FindQuery Resolution"]
    QueryTarget --> Prefilter["Raw-Code Prefilter (memmem / memchr)"]
    Prefilter --> ScanInsn["scan_instructions()"]
    ScanInsn --> CheckOpcode["OPCODE_KINDS[op] Bitmask Lookup"]
    CheckOpcode --> MatchFound{"Match Found?"}
    MatchFound -- Yes --> DecodeMethod["Lazy Method & Class Name Decoding"]
    MatchFound -- No --> Skip["Skip Method"]
    DecodeMethod --> EmitHit["Hit Struct Emitted"]

    subicon1["findrefs.rs:RawDex"]
    subicon2["findrefs.rs:FindQuery"]
    subicon3["findrefs.rs:Hit"]
```

Sources: `crates/ddc-cli/src/findrefs.rs:1-210`, `crates/ddc-dex/src/insn.rs:1-1`

---

## Natural Language Space to Code Entity Space

This diagram maps high-level reference search concepts to their corresponding Rust structs, functions, and modules within the codebase.

```mermaid
graph LR
    UserQuery["User Search Query"] --> FindQueryEnum["FindQuery (crates/ddc-cli/src/findrefs.rs)"]
    ZeroCopyView["Zero-Copy DEX Header View"] --> RawDexStruct["RawDex (crates/ddc-cli/src/findrefs.rs)"]
    OpcodeClassification["Opcode Reference Family"] --> OpcodeTable["OPCODE_KINDS (crates/ddc-cli/src/findrefs.rs)"]
    InstructionScanning["Dalvik Instruction Stream"] --> ScanFn["scan_instructions (crates/ddc-dex/src/insn.rs)"]
    SearchResult["Reference Hit Record"] --> HitStruct["Hit (crates/ddc-cli/src/findrefs.rs)"]

    FindQueryEnum --> RawDexStruct
    RawDexStruct --> ScanFn
    OpcodeTable --> ScanFn
    ScanFn --> HitStruct
```

Sources: `crates/ddc-cli/src/findrefs.rs:1-210`, `crates/ddc-dex/src/insn.rs:1-1`

---

