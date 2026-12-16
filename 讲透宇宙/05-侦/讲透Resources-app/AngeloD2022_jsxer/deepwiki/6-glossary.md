<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [src/jsxer/decoders.cpp](src/jsxer/decoders.cpp)
- [src/jsxer/nodes/AstNode.h](src/jsxer/nodes/AstNode.h)
- [src/jsxer/nodes/ForInStatement.cpp](src/jsxer/nodes/ForInStatement.cpp)
- [src/jsxer/reader.cpp](src/jsxer/reader.cpp)
- [src/jsxer/util.cpp](src/jsxer/util.cpp)

</details>



## Purpose and Scope

This page provides precise technical definitions, data types, architectural entities, and format specifications used throughout the `jsxer` codebase. Each entry details the role of the concept, its underlying data structures, and file pointers to its implementation or usage within `jsxer-core`, `jsxer-dll`, or `jsxer-cli`.

---

## Format & Deobfuscation Concepts

### JSXBIN
Adobe's proprietary binary format for compiled ExtendScript (`.jsxbin`) files. It encapsulates compressed/encoded token streams starting with a magic signature (`@JSXBIN@...`) [README.md:54-56](). `jsxer` reads and decodes this byte stream into an abstract syntax tree (AST).

### ExtendScript
Adobe's dialect of the ECMAScript 3 standard, bundled with Creative Suite and Technical Communication Suite applications (e.g., Photoshop, After Effects) for task automation [README.md:14-16]().

### Jsxblind & `--unblind`
`Jsxblind` is a known third-party obfuscator for ExtendScript binaries that mangles variable and function names. The `--unblind` command-line flag activates experimental deobfuscation within `jsxer`, substituting obfuscated symbol IDs with readable names (`symbol_<id>`) [README.md:62](), [src/jsxer/reader.cpp:250-253]().

### SID (Symbol ID)
A numerical identifier associated with variable names, function names, and property identifiers in the JSXBIN token stream. Symbol IDs are resolved or registered using `Reader::readSID()` [src/jsxer/reader.cpp:239-263]().

### ByteString
A UTF-16 wide-character string representation implemented as `std::vector<uint16_t>` to accurately handle Unicode text and binary payloads inside JSXBIN streams [README.md:3](), [src/jsxer/reader.cpp:210-222]().

### OpVariant
A variant data container utilized by the reader to represent nullable or typed operands/constants parsed from the token stream via `Reader::getVariant()` [src/jsxer/reader.cpp:282-290]().

Sources:
- `README.md:14-62`
- `src/jsxer/reader.cpp:46-48`, `210-290`
- `TODO.md:3`

---

## AST and Decoding Structures

### AstOpNode
A shared pointer wrapper around an abstract syntax tree node (`std::shared_ptr<AstNode>`), representing any construct (expression, statement, declaration) in the parsed program [src/jsxer/nodes/AstNode.h:9-24]().

### NodeType
An enumeration registry that maps token markers from the JSXBIN stream to concrete AST node subclasses during parsing [src/jsxer/decoders.cpp:88-92](), [src/jsxer/nodes/node-types.h]().

### LineInfo
A decoding structure containing a source line number (`line_number`), an associated child AST node (`child`), and a collection of statement labels (`labels`), parsed via `decoders::d_line_info()` [src/jsxer/decoders.cpp:190-203]().

### FunctionSignature
A data structure representing function or closure scopes, storing function name, flags, variable mappings, and counts for arguments, local variables, and constants, decoded via `decoders::d_fn_sig()` [src/jsxer/decoders.cpp:205-241]().

### kArguments / kVars / kConsts
Logical bitmask ranges or offset categories used within function signatures and scope resolution to distinguish between function parameters (`args`), local variables (`vars`), and constant bindings (`consts`) [src/jsxer/decoders.cpp:214-216]().

Sources:
- `src/jsxer/decoders.cpp:88-241`
- `src/jsxer/nodes/AstNode.h:9-24`

---

## Error Handling and Versioning

### ParseError
An enumeration tracking error states encountered by the `Reader` during parsing, including `ParseError::None`, `ParseError::NoData`, `ParseError::InvalidVersion`, and `ParseError::DecodeError` [src/jsxer/reader.cpp:29, 101, 106, 177]().

### JsxbinVersion
An enumeration representing the detected version of the JSXBIN binary signature (`JsxbinVersion::v10`, `JsxbinVersion::v20`, `JsxbinVersion::v21`, or `JsxbinVersion::Invalid`) [src/jsxer/reader.cpp:30, 111-115]().

Sources:
- `src/jsxer/reader.cpp:29-40`, `101-124`, `176-180`

---

## Build Targets and API Symbols

### `jsxer-core`
The primary static library target containing all decompilation logic, readers, decoders, utilities, and AST node implementations.

### `jsxer-dll`
The shared library target exposing a stable C API wrapper around `jsxer::decompile` for dynamic linking and embedding [src/dll/library.cpp]().

### `jsxer-cli`
The command-line interface executable target built with `CLI11` argument parsing [src/cli/]().

### `ESD_PUBLIC_API`
The preprocessor export macro used in the shared library interface to mark public entry points (`decompile`) for external callers and Python `ctypes` bindings [src/dll/library.h]().

Sources:
- `src/jsxer/reader.cpp:1-48`
- `src/jsxer/decoders.cpp:88-101`

---

## Architecture to Code Entity Mapping

The following diagram bridges conceptual entities to their corresponding codebase symbols and source files:

```mermaid
graph TD
    subgraph "Core Formats"
        A["JSXBIN Input"] --> B["Reader (src/jsxer/reader.cpp)"]
        B -->|verifySignature| C["JsxbinVersion (v10/v20/v21)"]
        B -->|readSID| D["SID & ByteString"]
    end

    subgraph "Decoding & AST"
        B -->|d_node| E["decoders::d_node (src/jsxer/decoders.cpp)"]
        E --> F["NodeType Registry (src/jsxer/nodes/node-types.h)"]
        E --> G["AstOpNode (src/jsxer/nodes/AstNode.h)"]
        E -->|d_fn_sig| H["FunctionSignature"]
        E -->|d_line_info| I["LineInfo"]
    end

    subgraph "Public Embedding & Targets"
        J["jsxer-cli (src/cli)"] --> K["jsxer::decompile"]
        L["jsxer-dll (src/dll)"] -->|ESD_PUBLIC_API| K
        K --> B
    end
```

Sources:
- `src/jsxer/reader.cpp:30-124`, `210-263`
- `src/jsxer/decoders.cpp:88-241`
- `src/jsxer/nodes/AstNode.h:9-24`