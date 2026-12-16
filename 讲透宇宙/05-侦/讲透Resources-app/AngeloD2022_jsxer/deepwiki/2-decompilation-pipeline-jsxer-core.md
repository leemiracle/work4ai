<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · page 2 Decompilation Pipeline (jsxer-core) · fetched 2026-11-16 -->

# Decompilation Pipeline (jsxer-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/jsxer.h](include/jsxer.h)
- [src/jsxer/jsxer.cpp](src/jsxer/jsxer.cpp)
- [tests/src/common.h](tests/src/common.h)
- [tests/src/exp.cpp](tests/src/exp.cpp)
- [tests/src/n2s-formatting.cpp](tests/src/n2s-formatting.cpp)

</details>



The `jsxer-core` library serves as the core static library responsible for parsing Adobe ExtendScript `JSXBIN` binaries, decoding their token streams, building an Abstract Syntax Tree (AST), and rendering valid JavaScript source code. This page outlines the high-level architecture and processing stages of the decompilation pipeline.

### Pipeline Architecture

The decompilation pipeline takes a raw JSXBIN string, verifies its binary signature, tokenizes and decodes binary structures via the `Reader` and decoders layer, constructs a `Program` AST, and finally serializes the AST back into readable JavaScript code with optional header metadata.

```mermaid
graph TD
    Input["InputString"] --> ReaderInit["std::make_unique<Reader>"]
    ReaderInit --> VerSig["Reader::verifySignature()"]
    VerSig --> AstParse["jsxer::nodes::Program::parse()"]
    AstParse --> CodeGen["AstNode::to_string()"]
    CodeGen --> Prepend["prepend_header()"]
    Prepend --> Output["DecompiledOutput"]
```
Sources: `src/jsxer/jsxer.cpp:39-59`

---

### Core Entry API

The primary public entry points for `jsxer-core` are defined in `include/jsxer.h` and implemented in `src/jsxer/jsxer.cpp`. The main function `jsxer::decompile` orchestrates the entire workflow:

1. Instantiates a `Reader` object with the input string and unblind flag [src/jsxer/jsxer.cpp:40]().
2. Validates the binary container signature (`@JSXBIN@`) [src/jsxer/jsxer.cpp:42]().
3. Parses the binary stream into a `jsxer::nodes::Program` AST root [src/jsxer/jsxer.cpp:51-52]().
4. Generates source code via `ast->to_string()` [src/jsxer/jsxer.cpp:55]().
5. Prepends metadata headers using `prepend_header()` detailing the JSXBIN version and experimental unblinding status [src/jsxer/jsxer.cpp:7-37, 56]().

A secondary testing entry point, `jsxer::decompile_test`, performs the same operations but omits the generated header for testing fixture compatibility [src/jsxer/jsxer.cpp:62-80]().

```mermaid
graph LR
    Api["jsxer::decompile"] --> Reader["Reader"]
    Api --> Program["jsxer::nodes::Program"]
    Api --> Prepend["prepend_header"]
    Program --> AstNode["AstNode::to_string"]
    Prepend --> Version["JsxbinVersion"]
```
Sources: `include/jsxer.h:1-24`, `src/jsxer/jsxer.cpp:1-80`

---

### Pipeline Sub-Components and Child Pages

The internal machinery of `jsxer-core` is modularized into several subsystems, detailed in the child pages linked below:

- **[JSXBIN Reader and Tokenization](#2.1)** — Covers the `Reader` class, signature and version detection (`v10`, `v20`, `v21`), cursor management, node depth tracking, low-level byte, number, string, and SID decoding, along with `Variant` types and `ParseError` handling.
- **[Decoders Layer](#2.2)** — Outlines `jsxer::decoders` decoding functions (`d_node`, `d_number`, `d_sid`, `d_children`, `d_line_info`, `d_fn_sig`), supporting structures like `Reference`, `LineInfo`, and `FunctionSignature`, and identifier validation rules.
- **[Utilities and String/Number Formatting](#2.3)** — Details `jsxer::utils` string manipulation, literal escaping/unescaping, `ByteString`/UTF-16 encoding handling, and precise number-to-string conversions.
- **[Jsxblind Deobfuscation (--unblind)](#2.4)** — Explains the symbol unblinding mechanism via `decorruption.cpp`/`h` hooks utilized by the `Reader` to replace obfuscated identifiers with human-readable names.

Sources: `src/jsxer/jsxer.cpp:1-80`, `include/jsxer.h:1-24`

---

