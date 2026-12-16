<!-- source: DeepWiki mcp.deepwiki.com · repo ATRAPSLLC/dotscope · page 2 PE and Metadata Layer · fetched 2026-11-16 -->

# PE and Metadata Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/assembly/decoder.rs](dotscope/src/assembly/decoder.rs)
- [dotscope/src/assembly/encoder.rs](dotscope/src/assembly/encoder.rs)
- [dotscope/src/file/mod.rs](dotscope/src/file/mod.rs)
- [dotscope/src/file/parser.rs](dotscope/src/file/parser.rs)
- [dotscope/src/metadata/cilassemblyview.rs](dotscope/src/metadata/cilassemblyview.rs)
- [dotscope/src/metadata/cor20header.rs](dotscope/src/metadata/cor20header.rs)
- [dotscope/src/metadata/identity/cryptographic.rs](dotscope/src/metadata/identity/cryptographic.rs)
- [dotscope/src/metadata/method/mod.rs](dotscope/src/metadata/method/mod.rs)
- [dotscope/src/metadata/query.rs](dotscope/src/metadata/query.rs)
- [dotscope/src/metadata/resolver.rs](dotscope/src/metadata/resolver.rs)
- [dotscope/src/metadata/root.rs](dotscope/src/metadata/root.rs)
- [dotscope/src/metadata/typesystem/base.rs](dotscope/src/metadata/typesystem/base.rs)
- [dotscope/src/metadata/typesystem/builder.rs](dotscope/src/metadata/typesystem/builder.rs)
- [dotscope/src/metadata/typesystem/mod.rs](dotscope/src/metadata/typesystem/mod.rs)
- [dotscope/src/metadata/typesystem/resolver.rs](dotscope/src/metadata/typesystem/resolver.rs)
- [dotscope/src/utils/lazylist.rs](dotscope/src/utils/lazylist.rs)

</details>



## Purpose and Scope

The PE and Metadata Layer is responsible for ingesting, parsing, and resolving Portable Executable (PE) binaries containing .NET Common Language Infrastructure (CLI) assemblies in accordance with the ECMA-335 specification. It bridges raw file bytes and structured semantic analysis by managing memory-mapped file access, goblin-based PE parsing [dotscope/src/file/mod.rs:12-13], COR20 header validation [dotscope/src/metadata/cor20header.rs:10-11], metadata stream and heap discovery (`#Strings`, `#US`, `#Blob`, `#GUID`) [dotscope/src/metadata/root.rs:72-74], metadata table loading, type system resolution [dotscope/src/metadata/resolver.rs:7-10], CIL method body disassembly [dotscope/src/metadata/method/mod.rs:3-5], and structural validation.

As a parent page, this section outlines the architecture of the PE and metadata parsing pipeline. For granular implementation details, refer to the child pages:
- [File Parsing: PE, COR20 Header, Metadata Root](#2.1)
- [Streams, Heaps and Signature Parsing](#2.2)
- [Tables, Type System and Resolution](#2.3)
- [Method Bodies and Exception Regions](#2.4)
- [Validation Framework](#2.5)

```mermaid
graph TD
    subgraph "Natural Language Space"
        PE["PE Binary File"]
        CLR["CLR Header"]
        RootMeta["Metadata Root & Heaps"]
        Tables["ECMA-335 Tables"]
        Resolver["Type & Token Resolution"]
        MethodBody["Method Bodies & CIL"]
    end

    subgraph "Code Entity Space"
        FileStruct["dotscope::file::File"]
        CorHeader["dotscope::metadata::cor20header::Cor20Header"]
        RootStruct["dotscope::metadata::root::Root"]
        TablesHeader["dotscope::metadata::streams::TablesHeader"]
        TokenRes["dotscope::metadata::resolver::TokenResolver"]
        MethodStruct["dotscope::metadata::method::Method"]
    end

    PE --> FileStruct
    CLR --> CorHeader
    RootMeta --> RootStruct
    Tables --> TablesHeader
    Resolver --> TokenRes
    MethodBody --> MethodStruct
```
Sources: [dotscope/src/file/mod.rs:12-22](), [dotscope/src/metadata/cor20header.rs:21-25](), [dotscope/src/metadata/root.rs:91-97](), [dotscope/src/metadata/resolver.rs:53-56](), [dotscope/src/metadata/method/mod.rs:20-25]()

---

## 2.1 File Parsing: PE, COR20 Header, Metadata Root

The file parsing infrastructure handles memory-mapped file or in-memory buffer loading using copy-on-write abstractions (`CowFile`) [dotscope/src/file/mod.rs:29-32]. It relies on `goblin` for initial PE/COFF header extraction [dotscope/src/file/mod.rs:12-13] and implements automatic PE header repair for malformed or obfuscated binaries [dotscope/src/file/mod.rs:16-16]. Once the PE structure is mounted, the parser locates the `IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR` data directory to parse the 72-byte COR20 header (`Cor20Header`) [dotscope/src/metadata/cor20header.rs:9-11]. 

The COR20 header points directly to the metadata root (`Root`), identified by the magic signature `0x424A5342` ("BSJB") [dotscope/src/metadata/root.rs:49-50,108-109]. The metadata root exposes version strings [dotscope/src/metadata/root.rs:112-113] and the stream directory header list [dotscope/src/metadata/root.rs:115-116], which maps out physical locations for heaps and tables.

For full details on memory-mapping, goblin integration, RVA translation, and malformed PE repair, see [File Parsing: PE, COR20 Header, Metadata Root](#2.1).

```rust,no_run
use dotscope::File;
use std::path::Path;

let file = File::from_path(Path::new("tests/samples/WindowsBase.dll"))?;
if let Some((clr_rva, clr_size)) = file.clr() {
    println!("CLR header found at RVA 0x{:x}, size: {}", clr_rva, clr_size);
}
# Ok::<(), dotscope::Error>(())
```
Sources: [dotscope/src/file/mod.rs:50-62](), [dotscope/src/metadata/cor20header.rs:36-44](), [dotscope/src/metadata/root.rs:133-158]()

---

## 2.2 Streams, Heaps and Signature Parsing

Metadata streams store variable-length textual, binary, and cryptographic data referenced by metadata tables. The four primary heaps managed by `CilAssemblyViewData` include:
- **`#Strings`**: Null-terminated UTF-8 string heap for type, member, and namespace identifiers [dotscope/src/metadata/cilassemblyview.rs:161-162].
- **`#US`**: User strings heap storing UTF-16 encoded string literals referenced by `ldstr` instructions [dotscope/src/metadata/cilassemblyview.rs:164-165].
- **`#GUID`**: GUID heap containing 16-byte binary identifiers [dotscope/src/metadata/cilassemblyview.rs:167-168].
- **`#Blob`**: Binary blob heap containing signatures, custom attribute data, marshalling descriptors, and security permission sets [dotscope/src/metadata/cilassemblyview.rs:170-171].

For details on signature parsing, blob decoders, encoders, and custom attribute extraction, see [Streams, Heaps and Signature Parsing](#2.2).

Sources: [dotscope/src/metadata/cilassemblyview.rs:161-171]()

---

## 2.3 Tables, Type System and Resolution

The metadata tables stream (`#~` or `#-`) contains fixed-width records organized into standard ECMA-335 tables (e.g., `TypeDef`, `MethodDef`, `Field`, `TypeRef`, `MemberRef`). To avoid memory explosion from empty metadata fields, collections use lazily-allocated append-only lists (`LazyList`) [dotscope/src/utils/lazylist.rs:30-35].

Type resolution bridges signature-level types (`TypeRegistry`, `TypeResolver`) with token-level cross-table lookups (`TokenResolver`) [dotscope/src/metadata/resolver.rs:12-17]. `TokenResolver` normalizes cross-table indirection, translating external type references (`TypeRef`) to local definitions (`TypeDef`), and resolving `MemberRef` tokens to `MethodDef` or `FieldDef` records [dotscope/src/metadata/resolver.rs:7-10].

For details on metadata table loading, the token model, type resolution, inheritance graphs, and dependency analysis, see [Tables, Type System and Resolution](#2.3).

```rust,no_run
use dotscope::CilObject;
use dotscope::metadata::token::Token;

let assembly = CilObject::from_path("tests/samples/WindowsBase.dll")?;
let resolver = assembly.resolver();
let member_ref = Token::new(0x0A000001);
if let Some(method_def) = resolver.resolve_method(member_ref) {
    println!("Resolved MemberRef to MethodDef: 0x{:08X}", method_def.value());
}
# Ok::<(), dotscope::Error>(())
```
Sources: [dotscope/src/metadata/resolver.rs:7-34](), [dotscope/src/utils/lazylist.rs:30-35]()

---

## 2.4 Method Bodies and Exception Regions

Method bodies in .NET binaries are referenced via RVAs in the `MethodDef` table and parsed according to tiny or fat header specifications [dotscope/src/metadata/method/mod.rs:91-94]. The decoding pipeline transforms raw bytecode into basic block structures and instruction iterators while integrating CIL exception handler regions (`try`, `catch`, `finally`, `fault`) [dotscope/src/metadata/method/mod.rs:21-24,94-94].

Instruction decoding and encoding share underlying instruction metadata tables (`INSTRUCTIONS`, `INSTRUCTIONS_FE`) to maintain exact parity between disassembly and assembly operations [dotscope/src/assembly/encoder.rs:3-5,60-63].

For details on method headers, exception clauses, CIL instruction decoding, and branch label fixups, see [Method Bodies and Exception Regions](#2.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawBytes["Method Body Bytecode"]
        HeaderParser["Tiny/Fat Header Parser"]
        DecoderEngine["Basic Block Disassembler"]
        InstructionStream["Instruction Iterator"]
    end

    subgraph "Code Entity Space"
        ParserType["dotscope::file::parser::Parser"]
        MethodBodyStruct["dotscope::metadata::method::MethodBody"]
        DecoderType["dotscope::assembly::decoder::Decoder"]
        IterType["dotscope::metadata::method::InstructionIterator"]
    end

    RawBytes --> ParserType
    HeaderParser --> MethodBodyStruct
    DecoderEngine --> DecoderType
    InstructionStream --> IterType
```
Sources: [dotscope/src/metadata/method/mod.rs:12-25](), [dotscope/src/assembly/decoder.rs:1-14](), [dotscope/src/assembly/encoder.rs:1-11]()

---

## 2.5 Validation Framework

The validation framework evaluates assembly structural integrity against ECMA-335 constraints. It provides configurable validation profiles (`ValidationConfig` presets for analysis vs. strict checking) and executes checks spanning raw vs. owned table validators, token relationship validation, header constraints, and heap consistency [dotscope/src/metadata/cilassemblyview.rs:125-125]. Validation issues are aggregated into structured diagnostic reports (`ValidationResult`) [dotscope/src/metadata/cilassemblyview.rs:120-121].

For details on validators, configuration presets, constraint scanners, and diagnostic collection, see [Validation Framework](#2.5).

Sources: [dotscope/src/metadata/cilassemblyview.rs:120-127]()

---

