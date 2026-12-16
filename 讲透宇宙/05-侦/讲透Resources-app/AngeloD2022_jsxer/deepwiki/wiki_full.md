# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [include/jsxer.h](include/jsxer.h)
- [src/jsxer/jsxer.cpp](src/jsxer/jsxer.cpp)
- [tests/src/common.h](tests/src/common.h)
- [tests/src/exp.cpp](tests/src/exp.cpp)
- [tests/src/n2s-formatting.cpp](tests/src/n2s-formatting.cpp)

</details>



Jsxer is a high-performance decompiler designed to reverse Adobe's legacy ExtendScript binary format (`*.jsxbin`) back into readable JavaScript source code [README.md:1-15]. ExtendScript is an ECMAScript 3 dialect bundled with Adobe Creative Suite and Technical Communication Suite applications (such as Photoshop, InDesign, and After Effects) used for automation and batch-processing [README.md:14-16]. Jsxer provides both a core C++ static/shared library, a command-line interface, a C API layer, and Python bindings to facilitate source code recovery and security research [README.md:7-12, 25].

---

## High-Level Decompilation Pipeline

The core decompilation flow processes an input JSXBIN string, verifies its header signature, tokenizes and parses the binary structure into an Abstract Syntax Tree (AST), and finally serializes the AST back into formatted ECMAScript code [src/jsxer/jsxer.cpp:39-59]. 

```mermaid
graph TD
    Input["Input JSXBIN String"] --> Decompile["jsxer::decompile()"]
    Decompile --> Verify["Reader::verifySignature()"]
    Verify -->|Valid| Parse["jsxer::nodes::Program"]
    Verify -->|Invalid| Error["Return Error -3"]
    Parse --> AST["AST Generation"]
    AST --> Codegen["AstNode::to_string()"]
    Codegen --> Output["Decompiled JavaScript Output"]

    subCode1["src/jsxer/jsxer.cpp:39"]:::ref
    subCode2["src/jsxer/jsxer.cpp:42"]:::ref
    subCode3["src/jsxer/jsxer.cpp:51"]:::ref
    subCode4["src/jsxer/jsxer.cpp:55"]:::ref
```
*Figure 1: High-level compilation pipeline mapping natural language stages to entry points in `src/jsxer/jsxer.cpp`.*

Sources: `src/jsxer/jsxer.cpp:39-59`, `include/jsxer.h:1-24`

---

## Repository Layout and Architecture

The codebase is organized into core parsing logic, public interfaces (CLI and C/Python bindings), test utilities, and build configurations. 

```mermaid
graph TD
    CoreLib["Core Static Library (jsxer-core)"] --> Header["include/jsxer.h"]
    CoreLib --> Impl["src/jsxer/jsxer.cpp"]
    CoreLib --> Nodes["src/jsxer/nodes/"]
    
    Interfaces["Public Interfaces"] --> CLI["src/cli/"]
    Interfaces --> DLL["src/dll/"]
    Interfaces --> Python["bindings/python/"]

    Tests["Test Suite"] --> CTest["tests/src/"]
    Tests --> TestRunner["tools/test-runner.js"]
```
*Figure 2: Repository component architecture mapping project modules to physical directories.*

Key structural components include:
* **`include/jsxer.h`**: Exposes public function declarations (`jsxer::decompile`, `jsxer::decompile_test`) and versioning enums (`JsxbinVersion`) [include/jsxer.h:1-24].
* **`src/jsxer/jsxer.cpp`**: Implements the main orchestration logic, header prepending, and error handling for decompilation workflows [src/jsxer/jsxer.cpp:1-80].
* **`src/cli/`**: Command-line interface implementation using CLI11.
* **`src/dll/`**: Shared library export definitions (`ESD_PUBLIC_API`).
* **`tests/`**: CTest executables and test fixtures for validating expression and statement decoding.

Sources: `include/jsxer.h:1-24`, `src/jsxer/jsxer.cpp:1-80`, `README.md:1-78`

---

## Child Pages

For more granular technical documentation, consult the following child pages:

- [Getting Started and Usage](#1.1) — Details on building with CMake, running the CLI executable, input file requirements (e.g., `@JSXBIN@` literal constraints), the experimental `--unblind` flag, and output specifications.
- [Contributing and Project Roadmap](#1.2) — Contribution workflows, open TODO items, versioning definitions via the `VERSION` file, and the GNU Affero General Public License terms.

Sources: `README.md:31-63`, `TODO.md:1-14`, `LICENSE:1-5`

---

# Page: Getting Started and Usage

# Getting Started and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [src/cli/main.cpp](src/cli/main.cpp)

</details>



### Purpose and Scope
This section covers building the Jsxer project from source using the CMake build system, understanding the input file format requirements (`@JSXBIN@` literal), invoking the Command Line Interface (CLI), using the experimental `--unblind` flag, and tracing output path resolution logic.

---

## Building with CMake

Jsxer uses CMake (version 3.26 or higher) as its build configuration system and targets C++17 [CMakeLists.txt:1-6](). External dependencies (`fmt`, `plog`, and `CLI11`) are fetched automatically during the configuration phase via CMake's `FetchContent` module [CMakeLists.txt:8-36].

The build configuration defines three primary targets [CMakeLists.txt:104,139,171]:
- `jsxer-core`: Static library containing the core decompiler logic, readers, decoders, and AST node generators [CMakeLists.txt:116].
- `jsxer-dll`: Shared library (`.dll`, `.so`, or `.dylib`) exposing the C API bindings [CMakeLists.txt:151].
- `jsxer-cli`: Standalone executable binary (`jsxer`) built with `CLI11` for command-line decompilation [CMakeLists.txt:183-189].

### Build Commands

To build the release binaries on Unix/macOS systems:

```bash
cmake .
cmake --build . --config release 
```[README.md:43-45]

Binaries are placed into target-specific output directories under `bin/release/` (or `bin/debug/` for debug builds) [CMakeLists.txt:86-97].

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["FetchContent_Declare"]
    B --> C["fmt::fmt (v9.1.0)"]
    B --> D["plog::plog (v1.1.9)"]
    B --> E["CLI11::CLI11 (v2.3.2)"]
    A --> F["Targets"]
    F --> G["jsxer-core (STATIC) [CMakeLists.txt:116-136]"]
    F --> H["jsxer-dll (SHARED) [CMakeLists.txt:151-168]"]
    F --> I["jsxer-cli (EXECUTABLE) [CMakeLists.txt:183-202]"]
```
Sources: [CMakeLists.txt:1-202](), [README.md:31-52]()

---

## Input File Requirements

The input file processed by Jsxer must contain the raw JSXBIN binary data, typically starting with the `@JSXBIN@` literal [README.md:55-57]. 

> [!IMPORTANT]
> Make sure that the input file only contains the JSXBIN literal itself without surrounding wrapper scripts or extra formatting [README.md:55-57].

The CLI validates that the input path exists on disk using `CLI::ExistingFile` during argument parsing [src/cli/main.cpp:39-42].

Sources: [README.md:53-61](), [src/cli/main.cpp:39-42]()

---

## Running the CLI and Options

The command-line interface is initialized and parsed in `main` [src/cli/main.cpp:15-49]. It uses `CLI::App` to configure options, handle version strings, and process user input [src/cli/main.cpp:16-43].

### CLI Options Reference

| Flag / Option | Description | Source |
| :--- | :--- | :--- |
| `-o`, `--output` | Optional output path for the decompiled `.jsx` file. | [src/cli/main.cpp:29-31]() |
| `-b`, `--unblind` | Enables experimental Jsxblind symbol deobfuscation. | [src/cli/main.cpp:32-34]() |
| `-v`, `--version` | Displays the current project version (`CONFIG_VERSION`). | [src/cli/main.cpp:20]() |
| `input` | Path to the source `.jsxbin` file (required, checked via `ExistingFile`). | [src/cli/main.cpp:39-42]() |

### Basic Usage

```bash
jsxer <jsxbin path>
```[README.md:58-60]

To enable experimental symbol unblinding alongside decompilation:
```bash
jsxer --unblind input.jsxbin
```[README.md:62]

---

## Decompilation Data Flow and Output Locations

When executed, `main` reads the raw binary contents into a string buffer [src/cli/main.cpp:63-64], invokes the core decompiler function `jsxer::decompile` [src/cli/main.cpp:69], and writes the resulting JavaScript text to the resolved output destination [src/cli/main.cpp:72].

```mermaid
graph TD
    A["main(int argc, char* argv[]) [src/cli/main.cpp:15]"] --> B["CLI::App parsing [src/cli/main.cpp:46]"]
    B --> C["utils::ReadFileContents(input_path) [src/cli/main.cpp:63]"]
    C --> D["jsxer::decompile(contents_str, decompiled, unblind) [src/cli/main.cpp:69]"]
    D --> E["utils::WriteFileContents(output_path, decompiled) [src/cli/main.cpp:72]"]
```
Sources: [src/cli/main.cpp:15-75]()

### Output Path Resolution

If the user does not supply an explicit output path using `-o`, the CLI automatically determines the output location by replacing the input file's extension with `.jsx` inside the input file's parent directory [src/cli/main.cpp:54-56]. If the parent directory path exists, necessary subdirectories are created automatically [src/cli/main.cpp:58-60].

```cpp
fs::path output_path = !bool(*output_option)
    ? input_path.parent_path() / (input_path.stem().string() + ".jsx")
    : fs::path(output);

if (!bool(*output_option) && fs::exists(output_path.parent_path())) {
    fs::create_directories(output_path.parent_path());
}
```[src/cli/main.cpp:54-60]

Sources: [src/cli/main.cpp:50-75]()

---

# Page: Contributing and Project Roadmap

# Contributing and Project Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [VERSION](VERSION)
- [bindings/python/decompiler.py](bindings/python/decompiler.py)
- [src/dll/library.cpp](src/dll/library.cpp)
- [src/dll/library.h](src/dll/library.h)

</details>



## Purpose and Scope
This page outlines the project contribution guidelines, versioning mechanisms, open-source licensing terms, and the active development roadmap (`TODO.md`) for `jsxer`. Because decompilers are complex software systems operating on undocumented binary bytecode formats, adhering to structured contribution workflows and tracking architectural debt is critical to maintaining stability across the C++ core library (`jsxer-core`), shared library (`jsxer-dll`), and language bindings (`bindings/python/decompiler.py`).

Sources: `[CONTRIBUTING.md:1-7](), [README.md:69-70]()`

---

## Contribution Guidelines
Contributions to `jsxer` are managed through GitHub pull requests and issues. Due to the intricate nature of binary decompilation and AST reconstruction, contributors must ensure that changes are thoroughly tested against diverse Adobe ExtendScript binary fixtures before submitting code.

Key contribution requirements include:
* **Comprehensive Testing:** All modifications to decoding routines or AST transformations must pass existing test suites and include new fixtures for edge cases [CONTRIBUTING.md:1-3]().
* **Mindful Refactoring:** Decompiler passes depend heavily on precise reader offsets and AST node contract expectations (`parse()` and `to_string()`). Care must be taken not to destabilize token consumption or node hierarchy generation.

Sources: `[CONTRIBUTING.md:1-7](), [README.md:69-70]()`

---

## Versioning and Release Management
Project versioning is tracked explicitly via a root-level `VERSION` file parsed by the build and packaging systems. The current release version is `1.7.4`.

```
1.7.4
```

Releases utilize semantic versioning (MAJOR.MINOR.PATCH) to signal breaking changes in the C API (`src/dll/library.h`) or internal AST serialization formats.

Sources: `[VERSION:1]()`

---

## Project Licensing
`jsxer` is free and open-source software licensed under the **GNU Affero General Public License Version 3 (AGPLv3)**. This copyleft license ensures that network-accessible deployments or derivative works make their source code available to the community.

Sources: `[LICENSE:1-6]()`

---

## Project Roadmap and TODO Backlog
The project backlog (`TODO.md`) catalogs ongoing technical debt, planned feature enhancements, and areas requiring deeper research into legacy Adobe ExtendScript specifications.

```
+-------------------------------------------------------------------------+
|                        Project Roadmap & Backlog                        |
+-----------------------------------+-------------------------------------+
| Category                          | Target Code Entity / Task           |
+-----------------------------------+-------------------------------------+
| String & Memory Management        | Utf-16 ES native String class       |
| Parser & AST Accuracy             | Function argument list sequence     |
| Expression Parsing                | Comma expression declarations       |
| Number Formatting                 | Number printer (double dumping)     |
| Testing Infrastructure            | CTest/Google Test fixtures          |
| Error Handling                    | Cross-platform error propagation    |
| AST Operators                     | Operator-based AST parsing          |
| Code Generation                   | Proper syntax/formatting codegen    |
| Documentation                     | Code docs and wiki setup            |
| CI/CD                             | GitHub Actions workflows            |
| E4X Support                       | XML node research and generation    |
+-----------------------------------+-------------------------------------+
```

Sources: `[TODO.md:1-13]()`

---

## Diagram: Contribution & Release Architecture
The following diagram maps natural language workflows and configuration artifacts to their corresponding code repository entities.

```mermaid
graph TD
    A["ContributionGuidelines"] -->|EnforcedBy| B["CONTRIBUTING.md"]
    C["VersionTracking"] -->|DefinesVersion| D["VERSION"]
    E["LicensingTerms"] -->|GovernedBy| F["LICENSE"]
    G["DevelopmentBacklog"] -->|TrackedIn| H["TODO.md"]
    
    B --> I["GitHubPullRequest"]
    D --> J["ReleaseAutomation"]
    F --> K["ComplianceCheck"]
    H --> L["jsxer::decompile"]

    subgraph "Natural Language Space"
        A
        C
        E
        G
    end

    subgraph "Code Entity Space"
        B
        D
        F
        H
        I
        J
        K
        L
    end
```
Sources: `[CONTRIBUTING.md:1-7](), [VERSION:1](), [LICENSE:1-6](), [TODO.md:1-13]()`

---

## Diagram: Interface Binding Architecture
This diagram illustrates how external consumers interface with the core decompiler library through Python ctypes bindings and the C-compatible shared library header.

```mermaid
graph TD
    AA["PythonConsumer"] -->|Invokes| AB["bindings/python/decompiler.py"]
    AB -->|LoadsLibrary| AC["src/dll/library.h"]
    AC -->|ExportsSymbol| AD["decompile"]
    AD -->|CallsCoreAPI| AE["jsxer::decompile"]

    subgraph "Natural Language Space"
        AA
    end

    subgraph "Code Entity Space"
        AB
        AC
        AD
        AE
    end
```
Sources: `[bindings/python/decompiler.py:57-89](), [src/dll/library.h:21-21]()`

---

# Page: Decompilation Pipeline (jsxer-core)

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

# Page: JSXBIN Reader and Tokenization

# JSXBIN Reader and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/reader.cpp](src/jsxer/reader.cpp)
- [src/jsxer/reader.h](src/jsxer/reader.h)

</details>



This page documents the `Reader` class and low-level tokenization mechanisms implemented in `src/jsxer/reader.cpp` and `src/jsxer/reader.h`. The `Reader` class is responsible for parsing raw Adobe ExtendScript JSXBIN binary inputs, managing the stream cursor, tracking node depths, validating versions, and decoding primitive data types (`Byte`, `Number`, `ByteString`, `Variant`, and SIDs).

---

## Purpose and Scope

The `Reader` is the primary interface through which binary JSXBIN streams are consumed by the decompilation pipeline (`jsxer-core`). Its responsibilities include:
- **Signature and Version Detection:** Identifying and validating file headers (`@JSXBIN@ES@1.0@`, `@JSXBIN@ES@2.0@`, `@JSXBIN@ES@2.1@`).
- **Cursor and Stream Management:** Stepping through tokens, peeking, and ignoring whitespace/formatting characters.
- **Node Depth Tracking:** Parsing hierarchical node nesting markers (`A` and numeric depth prefixes) to align the decoder with the AST structure.
- **Primitive Decoding:** Converting custom-encoded variable-length numbers, byte arrays, UTF-16 strings, and variant values into standard C++ types.
- **Symbol Table Management (SIDs):** Caching and looking up identifiers, supporting optional deobfuscation hooks (`--unblind`).

---

## Class Architecture & Data Flow

The `Reader` class processes input strings by stripping whitespace/formatting characters, verifying headers, and providing streaming extraction methods.

```mermaid
classDiagram
    class Reader {
        -vector~Token~ _data
        -size_t _start
        -size_t _end
        -size_t _cursor
        -size_t _depth
        -ParseError _error
        -JsxbinVersion _version
        -bool _unblind
        -deob::DeobfuscationContext deobfuscationContext
        -map~Number, ByteString~ _symbols
        +Reader(const string& jsxbin, bool unblind)
        +JsxbinVersion version() const
        +ParseError error() const
        +bool verifySignature()
        +Token get()
        +Token peek(int offset)
        +void step(int offset)
        +Byte getByte()
        +Number getNumber()
        +ByteString getString()
        +bool getBoolean()
        +OpVariant getVariant()
        +ByteString readSID(bool operator_context)
        +ByteString readLiteral()
        +void addSymbol(Number id, const ByteString& symbol)
        +ByteString getSymbol(Number id)
        +size_t get_node_depth()
        +bool decrement_node_depth()
    }

    class Variant {
        -_type VariantType
        -_value ValueType
        +Variant()
        +void setNull()
        +void setString(const ByteString& value)
        +void setBool(bool value)
        +void setDouble(double value)
        +String toString()
    }

    Reader --> Variant : "returns OpVariant via getVariant()"
```
*Sources: `src/jsxer/reader.h`*, `src/jsxer/reader.cpp`*

---

## Signature & Version Detection

Upon initialization, the input string is stripped of whitespace, carriage returns, newlines, tabs, and backslashes (`[src/jsxer/reader.cpp:11-32]()`). The `verifySignature()` function checks the initial bytes against known Adobe ExtendScript signatures (`[src/jsxer/reader.cpp:99-124]()`).

| Signature Macro | String Value | Mapped `JsxbinVersion` |
| :--- | :--- | :--- |
| `JSXBIN_SIGNATURE_V10` | `@JSXBIN@ES@1.0@` | `JsxbinVersion::v10` (`[src/jsxer/reader.h:18]()`) |
| `JSXBIN_SIGNATURE_V20` | `@JSXBIN@ES@2.0@` | `JsxbinVersion::v20` (`[src/jsxer/reader.h:19]()`) |
| `JSXBIN_SIGNATURE_V21` | `@JSXBIN@ES@2.1@` | `JsxbinVersion::v21` (`[src/jsxer/reader.h:20]()`) |

If the signature does not match any known version, `_error` is set to `ParseError::InvalidVersion` (`[src/jsxer/reader.cpp:117]()`).

Sources: `src/jsxer/reader.h`, `src/jsxer/reader.cpp`

---

## Cursor Management & Node Depth

The reader maintains an internal `_cursor` pointing to the active token (`[src/jsxer/reader.h:105]()`). The `get()` method fetches the next valid token, automatically skipping ignorable whitespace or framing characters (`[src/jsxer/reader.cpp:126-134]()`).

Node depth tracking ensures proper synchronization with hierarchical AST elements:
- `get_node_depth()`: Retrieves the current depth, updating it if `_depth` is zero (`[src/jsxer/reader.cpp:58-64]()`).
- `parse_node_depth()`: Inspects current tokens (`'A'` or `'0'`) to decode nesting levels (`[src/jsxer/reader.cpp:66-85]()`).
- `decrement_node_depth()`: Decrements the active depth counter when exiting nested blocks (`[src/jsxer/reader.cpp:91-97]()`).

Sources: `src/jsxer/reader.cpp`, `src/jsxer/reader.h`

---

## Decoding Primitives: Bytes, Numbers, Strings, and SIDs

The `Reader` provides specialized routines to decode binary-encoded primitives:

- **`getByte()`**: Decodes variable-length encoded byte values from token sequences, handling custom alphabet offsets and error states (`[src/jsxer/reader.cpp:136-180]()`).
- **`getNumber()`**: Parses signed or unsigned floating-point numbers of varying byte lengths (`2`, `4`, or `8` bytes) (`[src/jsxer/reader.cpp:182-208]()`).
- **`getString()`**: Reads a string length via `getNumber()` followed by a sequence of UTF-16 code points (`[src/jsxer/reader.cpp:210-222]()`).
- **`readSID()`**: Resolves Symbol IDs. If prefixed with `'z'`, it decodes a new string/ID pair, registers it via `addSymbol()`, and optionally applies deobfuscation (`symbol_<id>`) if `--unblind` is enabled (`[src/jsxer/reader.cpp:239-263]()`). Otherwise, it retrieves a previously cached symbol using `getSymbol()` (`[src/jsxer/reader.cpp:256-260]()`).

Sources: `src/jsxer/reader.cpp`, `src/jsxer/reader.h`

---

## Variant Type & ParseError

### `ParseError` Enum
Errors encountered during decoding update the reader's internal error state (`[src/jsxer/reader.h:24-31]()`):
- `ParseError::None`
- `ParseError::InvalidVersion`
- `ParseError::ReachedEnd`
- `ParseError::DecodeError`
- `ParseError::NoData`

### `Variant` & `OpVariant`
The `Variant` class handles loosely-typed JavaScript values embedded within the binary stream (`[src/jsxer/reader.h:43-66]()`). It supports `Undefined`, `Null`, `Boolean`, `Number`, and `String` types (`[src/jsxer/reader.h:33-41]()`). `OpVariant` is defined as a shared pointer alias: `using OpVariant = std::shared_ptr<Variant>;` (`[src/jsxer/reader.h:68]()`).

Sources: `src/jsxer/reader.h`

---

# Page: Decoders Layer

# Decoders Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/decoders.cpp](src/jsxer/decoders.cpp)
- [src/jsxer/decoders.h](src/jsxer/decoders.h)

</details>



## Purpose and Scope

The `jsxer::decoders` layer sits directly on top of the binary `jsxer::Reader` stage. Its primary purpose is to transform raw binary tokens, lengths, strings, and numeric primitives into structured intermediate data structures and abstract syntax tree (AST) nodes (`jsxer::nodes::AstOpNode`). This page details the decoding functions, data structures (`Reference`, `LineInfo`, `FunctionSignature`), and identifier validation utilities defined in `src/jsxer/decoders.h` and implemented in `src/jsxer/decoders.cpp`.

Sources: `[src/jsxer/decoders.h:1-78](), [src/jsxer/decoders.cpp:1-257]()`

---

## Core Decoding Functions

The decoding layer exposes a suite of functions that consume a `jsxer::Reader` reference and return strongly-typed values or AST nodes:

* `jsxer::decoders::d_node(Reader& reader)`: Fetches a token marker from the reader and delegates to the node registry (`jsxer::nodes::get`) to construct and parse an AST operation node (`[src/jsxer/decoders.cpp:88-101](), [src/jsxer/decoders.h:57]()`).
* `jsxer::decoders::d_number(Reader& reader)`: Decodes numeric values, checking whether the marker indicates an 8-byte double precision float or a primitive literal (`[src/jsxer/decoders.cpp:103-115](), [src/jsxer/decoders.h:61]()`).
* `jsxer::decoders::d_sid(Reader& reader)`: Reads a string identifier (SID) from the reader and converts it to a standard `string` (`[src/jsxer/decoders.cpp:167-169](), [src/jsxer/decoders.h:62]()`).
* `jsxer::decoders::d_operator(Reader& reader)`: Reads an operator SID (`[src/jsxer/decoders.cpp:171-174](), [src/jsxer/decoders.h:63]()`).
* `jsxer::decoders::d_children(Reader& reader)`: Decodes a length prefix and iterates to produce a `vector` of child AST operation nodes (`[src/jsxer/decoders.cpp:175-187](), [src/jsxer/decoders.h:68]()`).
* `jsxer::decoders::d_line_info(Reader& reader)`: Parses line numbers, child statements, and associated label lists into a `LineInfo` structure (`[src/jsxer/decoders.cpp:190-203](), [src/jsxer/decoders.h:58]()`).
* `jsxer::decoders::d_fn_sig(Reader& reader)`: Parses function signatures, scope variables, arguments, constants, and flags (`[src/jsxer/decoders.cpp:205-241](), [src/jsxer/decoders.h:69]()`).

### Decoder Pipeline Data Flow

```mermaid
graph TD
    Reader[Reader] -->|d_node| AstOpNode[AstOpNode]
    Reader -->|d_number| NumStr[Number String]
    Reader -->|d_sid| SIDStr[SID String]
    Reader -->|d_children| ChildVec[Vector of AstOpNode]
    Reader -->|d_line_info| LineInfoStruct[LineInfo Struct]
    Reader -->|d_fn_sig| FnSigStruct[FunctionSignature Struct]

    subclass Reader,AstOpNode,NumStr,SIDStr,ChildVec,LineInfoStruct,FnSigStruct node;
```

Sources: `[src/jsxer/decoders.h:57-69](), [src/jsxer/decoders.cpp:88-241]()`

---

## Data Structures

The decoders layer defines several data structures to encapsulate metadata about identifiers, source code lines, and function signatures.

### Reference
Represents an identifier or literal reference, containing a `ByteString` identifier and a boolean flag indicating modifier or lookup status (used heavily in JSXBIN v20+ formats) (`[src/jsxer/decoders.h:17-20]()`).

### LineInfo
Associates an execution line number with an AST node child and a vector of statement labels. It provides helper member functions like `lbl_statement()` for formatting labels and `create_body()` to retrieve the string representation of the underlying statement node (`[src/jsxer/decoders.h:22-41]()`).

### FunctionSignature
Holds metadata for functions and script closures, including argument counts, variable mappings, and function flags (`[src/jsxer/decoders.h:48-55]()`):
* `name`: Name of the function or `#script name` for script closures (`[src/jsxer/decoders.cpp:229-232]()`).
* `num_args`: Number of regular function arguments (`[src/jsxer/decoders.cpp:221-221]()`).
* `num_vars`: Number of local variables (`[src/jsxer/decoders.cpp:223-224]()`).
* `num_consts`: Number of local constant variables (`[src/jsxer/decoders.cpp:226-227]()`).
* `variables`: A `map<size_t, string>` mapping identifier sequence keys to their string values (`[src/jsxer/decoders.cpp:209-218]()`).
* `flags`: Encoded flags shifted into position (`[src/jsxer/decoders.cpp:234-239]()`).

### Function Signature and Line Info Mapping

```mermaid
graph TD
    ReaderObj["Reader"] -->|"d_fn_sig()"| FnSig["FunctionSignature"]
    FnSig -->|"variables map"| VarMap["map<size_t, string>"]
    FnSig -->|"counts"| NumCounts["num_args / num_vars / num_consts"]
    
    ReaderObj -->|"d_line_info()"| LineInfoObj["LineInfo"]
    LineInfoObj -->|"child"| AstNodeRef["AstOpNode"]
    LineInfoObj -->|"labels"| LabelVec["vector<string>"]
    LineInfoObj -->|"lbl_statement()"| LabelStr["Formatted Labels"]
```

Sources: `[src/jsxer/decoders.h:17-55](), [src/jsxer/decoders.cpp:190-241]()`

---

## Identifier Validation Utilities

To ensure that recovered identifiers and XML attributes conform to expectations, `jsxer::decoders` exposes helper functions declared in `src/jsxer/decoders.h`:

* `valid_id(const string& value)` / `valid_id(const ByteString& value)`: Validates identifier character ranges (`[src/jsxer/decoders.h:72-73]()`).
* `valid_xml_attribute(const ByteString& value)`: Validates E4X XML attribute names (`[src/jsxer/decoders.h:74]()`).
* `is_integer(const string& value)` / `is_integer(const ByteString& value)`: Checks whether a string or byte sequence represents a valid integer value (`[src/jsxer/decoders.h:75-76]()`).

Sources: `[src/jsxer/decoders.h:71-78]()`

---

# Page: Utilities and String/Number Formatting

# Utilities and String/Number Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/util.cpp](src/jsxer/util.cpp)
- [src/jsxer/util.h](src/jsxer/util.h)

</details>



## Purpose and Scope
The `jsxer::utils` namespace provides core helper functions used throughout the decompiler pipeline for string manipulation, character escaping and unescaping, `ByteString` (UTF-16) conversions, and numeric formatting or raw casting. These utilities ensure consistent handling of text data parsed from binary JSXBIN streams and formatting during AST code generation.

Sources: `[src/jsxer/util.h:1-65]`, `[src/jsxer/util.cpp:1-259]()`

---

## String Manipulation and Search/Replace Operations
The utility module implements basic string comparison, character replacement, removal, substring replacement, and string joining/splitting helpers.

- `string_equal`: Compares two strings up to their minimum length using `strncmp` `[src/jsxer/util.cpp:11-13]()`.
- `string_replace_char`: Replaces all occurrences of a character in a `string` `[src/jsxer/util.cpp:15-17]()`.
- `string_strip_char`: Removes all occurrences of a target character from a string via `std::remove` and `string::erase` `[src/jsxer/util.cpp:19-21]()`.
- `replace_str_inplace`: Performs in-place substring replacement iteratively `[src/jsxer/util.cpp:23-30]()`.
- `string_join`: Concatenates a `vector<string>` with a specified delimiter string `[src/jsxer/util.cpp:82-94]()`.
- `string_split`: Splits a string into a vector of tokens based on a delimiter string `[src/jsxer/util.cpp:229-242]()`.

Sources: `[src/jsxer/util.h:12-21]`, `[src/jsxer/util.cpp:11-30]`, `[src/jsxer/util.cpp:82-94]`, `[src/jsxer/util.cpp:229-242]()`

---

## ByteString and UTF-16 Handling
JSXBIN binaries represent wide strings as sequences of 16-bit code units (`ByteString`). The utility layer handles conversion between standard `std::string` and `ByteString`, along with printable range checks and Unicode/hex formatting.

- `to_string`: Converts a `ByteString` (vector of `uint16_t`) into an `std::string` by casting each code unit to `char` `[src/jsxer/util.cpp:209-217]()`.
- `to_byte_string`: Converts an `std::string` into a `ByteString` by promoting characters to `uint16_t` `[src/jsxer/util.cpp:219-227]()`.
- `is_non_printable_ascii`, `is_non_printable_utf8`, `is_non_printable_utf16`: Classify code points into printable vs. non-printable ranges to determine whether hex or unicode escaping is required `[src/jsxer/util.cpp:59-72]()`.
- `unicode_escape` / `hex_escape`: Format 16-bit or 8-bit integers into `\uXXXX` or `\xXX` literal escape sequences `[src/jsxer/util.cpp:35-57]()`.

### Diagram: ByteString and UTF-16 Conversion Pipeline

```mermaid
graph TD
    InputStr["std::string Input"] -->|to_byte_string| ByteStr["ByteString (vector<uint16_t>)"]
    ByteStr --> Check{"is_non_printable_utf16"}
    Check -->|Yes| Escape["escape_hex_or_unicode"]
    Check -->|No| Plain["char cast"]
    Escape --> ToLit["string_literal_escape"]
    Plain --> ToLit
    ToLit --> Output["Formatted Output string"]
```
Sources: `[src/jsxer/util.h:32-35]`, `[src/jsxer/util.cpp:35-80]`, `[src/jsxer/util.cpp:209-227]()`

---

## Literal Escaping and Unescaping
To emit valid JavaScript/ExtendScript source code from parsed literals, `jsxer::utils` manages string literal transformations.

- `string_literal_escape(uint16_t value, bool capital)`: Maps control characters (`\b`, `\f`, `\n`, `\r`, `\v`, `\t`, `"`, `'`, `\`) to their escaped representations or invokes hex/unicode fallback for non-printable characters `[src/jsxer/util.cpp:96-121]()`.
- `string_literal_escape(const ByteString &value, bool capital)`: Vector overload iterating over elements `[src/jsxer/util.cpp:123-131]()`.
- `string_literal_unescape`: Parses escape sequences in a raw string back into raw characters `[src/jsxer/util.cpp:133-177]()`.
- `to_string_literal`: Wraps a `ByteString` or `std::string` inside double quotes with full character escaping applied `[src/jsxer/util.cpp:189-207]()`.
- `from_string_literal`: Strips surrounding quotes and unescapes string literal contents `[src/jsxer/util.cpp:179-187]()`.

Sources: `[src/jsxer/util.h:22-31]`, `[src/jsxer/util.cpp:96-208]()`

---

## Number-to-String Conversions and Casting
Numbers decoded from binary tokens require classification and raw bit-level casting.

- `is_number_integer` / `is_number_double`: Check numeric characteristics of `double` values `[src/jsxer/util.h:38-40]()`.
- `number_to_string`: Converts numeric variants to string representations `[src/jsxer/util.h:42]()`.
- `number_raw_cast`: Template function that performs reinterpret casting of raw binary values into target types `[src/jsxer/util.h:48-51]()`.
- `number_as_int`: Returns an integer representation of a number, handling floating-point vs raw casting distinctions depending on whether the value is a double `[src/jsxer/util.h:55-62]()`.

### Diagram: Number Conversion and Casting Logic

```mermaid
graph TD
    RawValue["Input Value (F)"] --> CheckDouble{"is_number_double"}
    CheckDouble -->|True| AsDouble["static_cast<T>(value)"]
    CheckDouble -->|False| RawCast["number_raw_cast<T>(value)"]
    AsDouble --> Output["Integer Representation (T)"]
    RawCast --> Output
```
Sources: `[src/jsxer/util.h:38-62]`, `[src/jsxer/util.cpp:1-455]()`

---

# Page: Jsxblind Deobfuscation (--unblind)

# Jsxblind Deobfuscation (--unblind)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/common.h](src/jsxer/common.h)
- [src/jsxer/deobfuscation.cpp](src/jsxer/deobfuscation.cpp)
- [src/jsxer/deobfuscation.h](src/jsxer/deobfuscation.h)
- [src/jsxer/nodes/UnaryExpression.cpp](src/jsxer/nodes/UnaryExpression.cpp)
- [src/jsxer/reader.cpp](src/jsxer/reader.cpp)

</details>



## Purpose and Scope

This page details the implementation of symbol unblinding (`--unblind`) within `jsxer-core`. When binaries are obfuscated using tools like Jsxblind, standard symbol identification fails or exposes mangled identifiers, non-standard ECMAScript names, or malicious payloads disguised as variable names. The deobfuscation engine in `src/jsxer/deobfuscation.cpp` and `src/jsxer/deobfuscation.h`, coupled with hooks in `src/jsxer/reader.cpp`, detects and substitutes these malformed or obfuscated symbols with clean, predictable identifiers (`symbol_<id>`).

Sources: `src/jsxer/reader.cpp:11-32`, `src/jsxer/deobfuscation.h:1-23`

---

## Reader Integration and SID Resolution

The JSXBIN reader processes symbol identifiers (SIDs) via `Reader::readSID(bool operator_context)` [src/jsxer/reader.cpp:239-263](). When a symbol definition (`'z'`) is encountered, the raw `ByteString` and its numeric `id` are extracted [src/jsxer/reader.cpp:243-245]().

If the `--unblind` flag is enabled (`_unblind` is true), the reader passes the extracted symbol and operator context to `jsxer::deob::jsxblind_should_substitute()` [src/jsxer/reader.cpp:250](). If substitution is warranted, the original mangled symbol is replaced with a generated identifier formatted as `symbol_<id>` [src/jsxer/reader.cpp:251-252](). The resulting symbol is then registered in the local symbol table via `addSymbol(id, symbol)` [src/jsxer/reader.cpp:255]().

```mermaid
graph TD
    A["Reader_readSID"] --> B{"get() == 'z'"}
    B -->|Yes| C["getString() and getNumber()"]
    C --> D{"should_unblind()"}
    D -->|True| E["jsxblind_should_substitute()"]
    E -->|True| F["symbol = symbol_ + id"]
    E -->|False| G["Keep Original Symbol"]
    D -->|False| G
    F --> H["addSymbol()"]
    G --> H
    B -->|No| I["getSymbol()"]
```
*Diagram 1: SID reading and conditional unblinding flow.*

Sources: `src/jsxer/reader.cpp:239-263`

---

## Deobfuscation Heuristics and Rules

The core heuristics for determining whether a symbol is obfuscated or non-compliant reside in `src/jsxer/deobfuscation.cpp`. The function `jsxblind_should_substitute()` evaluates several criteria [src/jsxer/deobfuscation.cpp:79-108]():

1. **Empty Symbols**: If a symbol is empty, it checks `DeobfuscationContext::empty_id_reserved` to track and conditionally flag empty identifiers [src/jsxer/deobfuscation.cpp:81-88]().
2. **ECMA-3 Operators**: It evaluates whether the symbol matches an official ECMAScript 3 operator listed in the internal `OPERATORS` vector using `is_ECMA3_operator()` [src/jsxer/deobfuscation.cpp:12-27, 37-52, 90](). If an operator is used outside of an explicit operator context (`!operator_ctx`), it is flagged for substitution [src/jsxer/deobfuscation.cpp:93-97]().
3. **ECMA-3 Compliance**: It verifies whether the identifier violates ECMAScript 3 naming rules (such as starting with numbers, unicode diacritical marks, or punctuation connectors like `FE33`, `FE34`, etc.) via `is_ecma3_compliant_name()` [src/jsxer/deobfuscation.cpp:33-35, 54-77, 100]().
4. **Prohibited Characters & High Codepoints**: It checks for forbidden characters (`PROHIBITED_CHARS`) or codepoints greater than `126`, which typically indicate binary tampering or packer artifacts [src/jsxer/deobfuscation.cpp:29-31, 72-74, 104-105]().

```mermaid
graph TD
    A["jsxblind_should_substitute"] --> B{"Symbol Empty?"}
    B -->|Yes| C["Check Empty ID Context"]
    B -->|No| D{"Is ECMA3 Operator?"}
    D -->|Yes| E{"In Operator Context?"}
    E -->|No| F["Return True (Substitute)"]
    E -->|Yes| G["Return False"]
    D -->|No| H{"Is ECMA3 Compliant?"}
    H -->|No| F
    H -->|Yes| I{"Codepoint > 126?"}
    I -->|Yes| F
    I -->|No| G
```
*Diagram 2: Decision tree for `jsxblind_should_substitute` heuristics.*

Sources: `src/jsxer/deobfuscation.cpp:12-108`

---

## Context Management

The `DeobfuscationContext` struct in `src/jsxer/deobfuscation.h` maintains state across parsing operations within a single deobfuscation session [src/jsxer/deobfuscation.h:11-14](). Currently, it tracks whether an empty identifier has already been reserved or processed (`empty_id_reserved`) to handle edge cases in obfuscated symbol tables [src/jsxer/deobfuscation.h:13]().

Sources: `src/jsxer/deobfuscation.h:11-14`, `src/jsxer/deobfuscation.cpp:83-87`

---

# Page: AST Node System

# AST Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/AstNode.h](src/jsxer/nodes/AstNode.h)
- [src/jsxer/nodes/ForInStatement.cpp](src/jsxer/nodes/ForInStatement.cpp)
- [src/jsxer/nodes/Program.h](src/jsxer/nodes/Program.h)
- [src/jsxer/nodes/node-types.h](src/jsxer/nodes/node-types.h)
- [src/jsxer/nodes/nodes.h](src/jsxer/nodes/nodes.h)

</details>



## Purpose and Scope
The AST Node System located in `src/jsxer/nodes` provides the hierarchical representation of JavaScript code decoded from JSXBIN binary streams. It defines the abstract base contract for all syntax tree nodes, a character-based type registry, factory resolution logic, and the root program container. 

For detailed breakdowns of specific node categories, see the child pages:
- [Declarations and Statement Nodes](#3.1)
- [Expression Nodes](#3.2)

Sources: [src/jsxer/nodes/AstNode.h:1-24](), [src/jsxer/nodes/node-types.h:1-62]()

---

## The `AstNode` Base Contract and Interface
Every node in the abstract syntax tree inherits from the virtual base class `AstNode`. Defined in `src/jsxer/nodes/AstNode.h`, the base class mandates three core pure virtual methods that govern node type inspection, parsing, and code generation:

- `virtual NodeType type() = 0`: Returns the unique `NodeType` identifier for the node [src/jsxer/nodes/AstNode.h:13-13]().
- `virtual void parse() = 0`: Reads node-specific payloads, child nodes, and attributes from the underlying binary `Reader` stream [src/jsxer/nodes/AstNode.h:17-17]().
- `virtual string to_string() = 0`: Serializes the node back into valid JavaScript source code representation [src/jsxer/nodes/AstNode.h:15-15]().

To manage memory safety and hierarchical node trees safely across the decompilation pipeline, nodes are wrapped in standard shared pointers via the `AstOpNode` type alias [src/jsxer/nodes/AstNode.h:23-23].

Title: AST Node Hierarchy and Base Interface
```mermaid
classDiagram
    class AstNode {
        <<abstract>>
        #Reader& reader
        +type() NodeType
        +parse() void
        +to_string() string
    }
    class Program {
        -AstOpNode body
        +type() NodeType
        +parse() void
        +to_string() string
    }
    class ForInStatement {
        -AstOpNode loopVariable
        -AstOpNode objExpression
        +parse() void
        +to_string() string
    }
    AstNode <|-- Program : inherits
    AstNode <|-- ForInStatement : inherits
```
Sources: [src/jsxer/nodes/AstNode.h:1-24](), [src/jsxer/nodes/Program.h:6-21]()

---

## NodeType Registry and Factory Dispatcher
The type system identifies distinct syntax elements through the `NodeType` enum (`src/jsxer/nodes/node-types.h`). Each node type maps directly to a specific binary tag byte (e.g., `NodeType::Program = '\x00'`, `NodeType::ArrayExpression = 'A'`) [src/jsxer/nodes/node-types.h:8-61]().

The `jsxer::nodes::get()` factory function (`src/jsxer/nodes/nodes.h`) inspects a given `NodeType` tag and instantiates the corresponding concrete subclass wrapped inside an `AstOpNode` [src/jsxer/nodes/nodes.h:50-150]().

Title: Factory Dispatch Flow to Concrete Node Classes
```mermaid
graph TD
    ReaderStream["Reader Stream"] --> ParseType["NodeType Tag"]
    ParseType --> NodeFactory["jsxer::nodes::get()"]
    NodeFactory -->|"NodeType::ArrayExpression"| ArrayExpr["ArrayExpression"]
    NodeFactory -->|"NodeType::ForInStatement"| ForInStmt["ForInStatement"]
    NodeFactory -->|"NodeType::FunctionDeclaration"| FnDecl["FunctionDeclaration"]
    NodeFactory -->|"NodeType::BinaryExpression"| BinExpr["BinaryExpression"]
    
    sub:CodeEntities["Code Entity Space"]
    class NodeFactory,ArrayExpr,ForInStmt,FnDecl,BinExpr internal;
```
Sources: [src/jsxer/nodes/node-types.h:8-61](), [src/jsxer/nodes/nodes.h:50-150]()

---

## The `Program` Root Node
The entry point for any decoded JSXBIN script is the `Program` class (`src/jsxer/nodes/Program.h`). It acts as the root container of the AST hierarchy, managing the top-level body statement list.

Title: Program Root Lifecycle and Decoding
```mermaid
sequenceDiagram
    participant Decompiler as jsxer::decompile
    participant ProgramNode as Program
    participant ReaderObj as Reader

    Decompiler->>ProgramNode: parse()
    ProgramNode->>ReaderObj: Read top-level body nodes
    Decompiler->>ProgramNode: to_string()
    ProgramNode-->>Decompiler: Generated JavaScript source string
```
Sources: [src/jsxer/nodes/Program.h:6-21]()

---

## Overview of Node Categories (Child Pages)
The concrete node types are organized into specialized sub-categories detailed in the respective child wiki pages:

1. **Declarations and Statement Nodes ([Declarations and Statement Nodes](#3.1))**: Handles flow control statements (`IfStatement`, `SwitchStatement`, `TryStatement`, `WhileStatement`, `ForStatement`), declarations (`FunctionDeclaration`), blocks (`StatementList`), and utility statements.
2. **Expression Nodes ([Expression Nodes](#3.2))**: Handles data manipulation, arithmetic, logic, and variable access, including binary/unary operators, call expressions, member indexing, and literal values.

Sources: [src/jsxer/nodes/nodes.h:1-151]()

---

# Page: Declarations and Statement Nodes

# Declarations and Statement Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/BreakStatement.h](src/jsxer/nodes/BreakStatement.h)
- [src/jsxer/nodes/DebuggerStatement.h](src/jsxer/nodes/DebuggerStatement.h)
- [src/jsxer/nodes/FunctionDeclaration.cpp](src/jsxer/nodes/FunctionDeclaration.cpp)
- [src/jsxer/nodes/FunctionDeclaration.h](src/jsxer/nodes/FunctionDeclaration.h)
- [src/jsxer/nodes/IfStatement.cpp](src/jsxer/nodes/IfStatement.cpp)
- [src/jsxer/nodes/LocalUpdateExpression.h](src/jsxer/nodes/LocalUpdateExpression.h)
- [src/jsxer/nodes/ReturnStatement.h](src/jsxer/nodes/ReturnStatement.h)
- [src/jsxer/nodes/StatementList.cpp](src/jsxer/nodes/StatementList.cpp)
- [src/jsxer/nodes/StatementList.h](src/jsxer/nodes/StatementList.h)
- [src/jsxer/nodes/SwitchStatement.cpp](src/jsxer/nodes/SwitchStatement.cpp)
- [src/jsxer/nodes/ThrowStatement.h](src/jsxer/nodes/ThrowStatement.h)
- [src/jsxer/nodes/TryStatement.h](src/jsxer/nodes/TryStatement.h)
- [src/jsxer/nodes/WhileStatement.h](src/jsxer/nodes/WhileStatement.h)
- [src/jsxer/nodes/WithStatement.h](src/jsxer/nodes/WithStatement.h)
- [src/jsxer/nodes/XMLConstantExpression.h](src/jsxer/nodes/XMLConstantExpression.h)

</details>



## Purpose and Scope

The `src/jsxer/nodes/` directory contains the abstract syntax tree (AST) node classes that represent declarations, statement lists, conditional execution, exception handling, and control flow statements. These nodes implement the `AstNode` base interface, providing `parse()` methods to decode binary streams via `Reader` and `to_string()` methods to reconstruct valid JavaScript / ExtendScript syntax.

This page covers declarations and statement nodes. For loop-specific constructs (such as `ForStatement`, `SimpleForStatement`, and `ForInStatement`), see [Loop Statements](#3.1.1).

---

## Function Declaration and Script Closures

The `FunctionDeclaration` class parses function signatures, argument lists, and body line info, converting binary function representations back into standard JavaScript function syntax or ExtendScript script closures.

```mermaid
graph TD
    A["FunctionDeclaration"] --> B["decoders::d_line_info"]
    A --> C["decoders::d_fn_sig"]
    A --> D["decoders::d_literal_num"]
    A --> E["Function Signature Variables"]
    E --> F["kArguments (0x20000000)"]
    E --> G["kVars (0x40000000)"]
    E --> H["kConsts (0x60000000)"]

    style A fill:#none,stroke:#333,stroke-width:2px
```

*Sources:* `[src/jsxer/nodes/FunctionDeclaration.cpp:1-67]`, `[src/jsxer/nodes/FunctionDeclaration.h:1-24]()`

The `FunctionDeclaration::parse()` method extracts body line info, the function signature structure, and literal flags [src/jsxer/nodes/FunctionDeclaration.cpp:12-16](). During `to_string()`, arguments are retrieved from the signature using the `kArguments` variable range offset [src/jsxer/nodes/FunctionDeclaration.cpp:26-30](). If the function signature contains the script closure flag (`0x10000`), it prepends an ExtendScript `#script` directive if a name is present [src/jsxer/nodes/FunctionDeclaration.cpp:47-56]().

*Sources:* `[src/jsxer/nodes/FunctionDeclaration.cpp:1-67]`

---

## Statement Lists and Body Formatting

The `StatementList` class represents sequential blocks of statements. It decodes block line information, an explicit statement length, and a collection of child expression nodes or statement nodes [src/jsxer/nodes/StatementList.cpp:5-15]().

```mermaid
graph TD
    SL["StatementList"] --> BI["decoders::d_line_info"]
    SL --> LEN["decoders::d_length"]
    SL --> NODES["decoders::d_node loop"]
    SL --> CH["decoders::d_children"]
    SL --> TS["StatementList::to_string"]
    TS --> LBL["body.lbl_statement"]

    style SL fill:#none,stroke:#333,stroke-width:2px
```

*Sources:* `[src/jsxer/nodes/StatementList.cpp:1-37]`, `[src/jsxer/nodes/StatementList.h:1-25]()`

The `StatementList::to_string()` method iterates over all parsed statements, concatenating their string representations with newlines and applying line-number label formatting via `body.lbl_statement()` [src/jsxer/nodes/StatementList.cpp:17-36]().

*Sources:* `[src/jsxer/nodes/StatementList.cpp:1-37]`

---

## Control Flow and Conditionals

Control flow statements manage branching and exceptional paths. These include conditional branches (`IfStatement`), multi-way selections (`SwitchStatement`), protected blocks (`TryStatement`), and context switches (`WithStatement`).

```mermaid
graph TD
    IF["IfStatement"] --> TEST["test AstOpNode"]
    IF --> OTH["otherwise AstOpNode"]
    
    TRY["TryStatement"] --> TBLK["tryBlock LineInfo"]
    TRY --> LAYERS["TryCatchLayer vector"]
    TRY --> FBLK["finallyBlock AstOpNode"]

    WH["WhileStatement"] --> WCOND["condition AstOpNode"]
    WITH["WithStatement"] --> WOBJ["object AstOpNode"]

    style IF fill:#none,stroke:#333,stroke-width:2px
    style TRY fill:#none,stroke:#333,stroke-width:2px
```

*Sources:* `[src/jsxer/nodes/IfStatement.cpp:1-33]`, `[src/jsxer/nodes/TryStatement.h:1-31]`, `[src/jsxer/nodes/WhileStatement.h:1-24]`, `[src/jsxer/nodes/WithStatement.h:1-24]`

### Conditional and Try-Catch Behavior
- **`IfStatement`**: Decodes `bodyInfo`, a test expression node, and an `otherwise` branch node [src/jsxer/nodes/IfStatement.cpp:4-8](). During code generation, it constructs `if`, `else if`, and `else` chains by traversing nested `IfStatement` nodes in the `otherwise` pointer [src/jsxer/nodes/IfStatement.cpp:10-31]().
- **`TryStatement`**: Manages try-catch-finally layers (`TryCatchLayer`), capturing exception filter expressions, catch block AST nodes, and optional finally blocks [src/jsxer/nodes/TryStatement.h:20-29]().

*Sources:* `[src/jsxer/nodes/IfStatement.cpp:1-33]`, `[src/jsxer/nodes/TryStatement.h:1-31]`

---

## Jump and Termination Statements

Termination and jump nodes control execution flow interruption or debugger breakpoints.

- **`ReturnStatement`**: Parses line information and an optional return expression node [src/jsxer/nodes/ReturnStatement.h:1-23]().
- **`ThrowStatement`**: Parses line information and the expression representing the thrown error object [src/jsxer/nodes/ThrowStatement.h:1-23]().
- **`BreakStatement`**: Represents loop or switch break instructions.
- **`DebuggerStatement`**: Reconstructs the JavaScript `debugger;` statement.

*Sources:* `[src/jsxer/nodes/ReturnStatement.h:1-23]`, `[src/jsxer/nodes/ThrowStatement.h:1-23]`, `[src/jsxer/nodes/BreakStatement.h]`, `[src/jsxer/nodes/DebuggerStatement.h]`

---

## Loop Statements

For detailed information on iterating constructs—including `ForStatement`, `SimpleForStatement`, and `ForInStatement`—see [Loop Statements](#3.1.1).

*Sources:* `[src/jsxer/nodes/FunctionDeclaration.cpp:1-67]`

---

# Page: Loop Statements

# Loop Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/AssignmentExpression.cpp](src/jsxer/nodes/AssignmentExpression.cpp)
- [src/jsxer/nodes/ConstAssignment.h](src/jsxer/nodes/ConstAssignment.h)
- [src/jsxer/nodes/ForInStatement.h](src/jsxer/nodes/ForInStatement.h)
- [src/jsxer/nodes/ForStatement.cpp](src/jsxer/nodes/ForStatement.cpp)
- [src/jsxer/nodes/ForStatement.h](src/jsxer/nodes/ForStatement.h)
- [src/jsxer/nodes/ListExpression.h](src/jsxer/nodes/ListExpression.h)
- [src/jsxer/nodes/LocalAssignmentExpression.cpp](src/jsxer/nodes/LocalAssignmentExpression.cpp)
- [src/jsxer/nodes/SimpleForStatement.cpp](src/jsxer/nodes/SimpleForStatement.cpp)
- [src/jsxer/nodes/SimpleForStatement.h](src/jsxer/nodes/SimpleForStatement.h)

</details>



## Purpose and Scope

This page documents the implementation of loop statements within the `jsxer` AST node system (`src/jsxer/nodes/`). Specifically, it covers the decoding of loop headers, body constraints, and code reconstruction for standard C-style loops (`ForStatement`), optimized numeric iterator loops (`SimpleForStatement`), and property enumeration loops (`ForInStatement`).

---

## Standard For-Loop (`ForStatement`)

The `ForStatement` class handles traditional C-style `for` loops consisting of an initialization clause, a test expression, an update expression, and a statement body.

During parsing (`src/jsxer/nodes/ForStatement.cpp:5-15`), the reader extracts line and block information using `decoders::d_line_info`, followed by three distinct AST nodes representing the loop header components via `decoders::d_node`:
1. `initial`: The initialization expression or variable declaration list.
2. `test`: The loop continuation condition.
3. `update`: The increment/decrement expression executed at the end of each iteration.

If the `initial` component resolves to a `ListExpression`, `ForStatement` flags it explicitly by invoking `set_for_loop(true)` to modify how variable lists format themselves within a loop header context [src/jsxer/nodes/ForStatement.cpp:9-11].

```mermaid
graph TD
  subgraph "Code Entity Space"
    FS["ForStatement::parse()"] --> LI["decoders::d_line_info()"]
    FS --> INI["decoders::d_node() initial"]
    FS --> TST["decoders::d_node() test"]
    FS --> UPD["decoders::d_node() update"]
    INI --> LE["ListExpression::set_for_loop(true)"]
  end

  subgraph "Natural Language Space"
    FS_DESC["Standard C-Style For Loop Parsing"]
  end

  FS_DESC -.-> FS
  
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `src/jsxer/nodes/ForStatement.cpp:1-26`, `src/jsxer/nodes/ForStatement.h:1-25`, `src/jsxer/nodes/ListExpression.h:1-30`

---

## Simple Numeric For-Loop (`SimpleForStatement`)

ExtendScript binaries often encode optimized numeric loops compactly. The `SimpleForStatement` node decodes these specialized constructs [src/jsxer/nodes/SimpleForStatement.cpp:4-12]:

* `bodyInfo`: Decoded via `decoders::d_line_info` [src/jsxer/nodes/SimpleForStatement.cpp:5].
* `loopVar`: Decoded via `decoders::d_node` [src/jsxer/nodes/SimpleForStatement.cpp:6].
* `iteratorInitial`: A numeric string decoded via `decoders::d_number` [src/jsxer/nodes/SimpleForStatement.cpp:7].
* `upperBound`: An AST node representing the limit expression decoded via `decoders::d_node` [src/jsxer/nodes/SimpleForStatement.cpp:8].
* `stepSize`: A numeric string decoded via `decoders::d_number` [src/jsxer/nodes/SimpleForStatement.cpp:9].
* `length`: A block or token length decoded via `decoders::d_length` [src/jsxer/nodes/SimpleForStatement.cpp:10].
* `comparisonOperator`: A string ID decoded via `decoders::d_sid` [src/jsxer/nodes/SimpleForStatement.cpp:11].

The `to_string()` method synthesizes these components into standard JavaScript syntax [src/jsxer/nodes/SimpleForStatement.cpp:14-26]:
```javascript
for (var <loopVar> = <iteratorInitial>; <loopVar> <comparisonOperator> <upperBound>; <loopVar> += <stepSize>) {
  <bodyInfo.create_body()>
}
```

```mermaid
graph TD
  subgraph "Code Entity Space"
    SFS["SimpleForStatement::parse()"] --> BI["decoders::d_line_info()"]
    SFS --> LV["decoders::d_node() loopVar"]
    SFS --> II["decoders::d_number() iteratorInitial"]
    SFS --> UB["decoders::d_node() upperBound"]
    SFS --> SS["decoders::d_number() stepSize"]
    SFS --> LEN["decoders::d_length() length"]
    SFS --> CO["decoders::d_sid() comparisonOperator"]
  end

  subgraph "Natural Language Space"
    SFS_DESC["Optimized Numeric For Loop Decoding"]
  end

  SFS_DESC -.-> SFS

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `src/jsxer/nodes/SimpleForStatement.cpp:1-27`, `src/jsxer/nodes/SimpleForStatement.h:1-28`

---

## Property Enumeration Loop (`ForInStatement`)

The `ForInStatement` class manages `for...in` (and potentially `for each...in`) iteration structures. 

As defined in `src/jsxer/nodes/ForInStatement.h`, the internal state tracks line information via `decoders::LineInfo bodyInfo`, the enumeration target via `AstOpNode loopVariable` and `AstOpNode objExpression`, length metrics, symbol identifiers (`id`), and a boolean flag `forEach` indicating collection-iteration modes [src/jsxer/nodes/ForInStatement.h:20-25].

Sources: `src/jsxer/nodes/ForInStatement.h:1-27`

---

## Loop Node Architecture Mapping

The following diagram bridges the abstract taxonomy of loop constructs to their corresponding concrete C++ classes and decoder functions within the codebase.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_STD["Standard For Loop"]
    NL_SIMP["Optimized Numeric Loop"]
    NL_IN["For-In / For-Each Loop"]
  end

  subgraph "Code Entity Space"
    AN["jsxer::nodes::AstNode"] --> FS["jsxer::nodes::ForStatement"]
    AN --> SFS["jsxer::nodes::SimpleForStatement"]
    AN --> FIS["jsxer::nodes::ForInStatement"]
    
    FS --> DEC["jsxer::decoders"]
    SFS --> DEC
    FIS --> DEC
  end

  NL_STD -.-> FS
  NL_SIMP -.-> SFS
  NL_IN -.-> FIS

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: `src/jsxer/nodes/ForStatement.h:1-25`, `src/jsxer/nodes/SimpleForStatement.h:1-28`, `src/jsxer/nodes/ForInStatement.h:1-27`, `src/jsxer/decoders.h`

---

# Page: Expression Nodes

# Expression Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/ArrayExpression.cpp](src/jsxer/nodes/ArrayExpression.cpp)
- [src/jsxer/nodes/AssignmentExpression.cpp](src/jsxer/nodes/AssignmentExpression.cpp)
- [src/jsxer/nodes/BinaryExpression.cpp](src/jsxer/nodes/BinaryExpression.cpp)
- [src/jsxer/nodes/CallExpression.cpp](src/jsxer/nodes/CallExpression.cpp)
- [src/jsxer/nodes/FunctionExpression.h](src/jsxer/nodes/FunctionExpression.h)
- [src/jsxer/nodes/IndexingExpression.cpp](src/jsxer/nodes/IndexingExpression.cpp)
- [src/jsxer/nodes/ListExpression.cpp](src/jsxer/nodes/ListExpression.cpp)
- [src/jsxer/nodes/LocalAssignmentExpression.cpp](src/jsxer/nodes/LocalAssignmentExpression.cpp)
- [src/jsxer/nodes/LocalAssignmentExpression.h](src/jsxer/nodes/LocalAssignmentExpression.h)
- [src/jsxer/nodes/LocalIdentifier.cpp](src/jsxer/nodes/LocalIdentifier.cpp)
- [src/jsxer/nodes/LogicalExpression.cpp](src/jsxer/nodes/LogicalExpression.cpp)
- [src/jsxer/nodes/MemberExpression.cpp](src/jsxer/nodes/MemberExpression.cpp)
- [src/jsxer/nodes/SimpleForStatement.cpp](src/jsxer/nodes/SimpleForStatement.cpp)
- [src/jsxer/nodes/TernaryExpression.cpp](src/jsxer/nodes/TernaryExpression.cpp)
- [src/jsxer/nodes/ThisExpression.cpp](src/jsxer/nodes/ThisExpression.cpp)
- [src/jsxer/nodes/UnaryExpression.h](src/jsxer/nodes/UnaryExpression.h)
- [src/jsxer/nodes/UnaryRefExpression.cpp](src/jsxer/nodes/UnaryRefExpression.cpp)
- [src/jsxer/nodes/UpdateExpression.h](src/jsxer/nodes/UpdateExpression.h)
- [src/jsxer/nodes/VoidExpression.h](src/jsxer/nodes/VoidExpression.h)
- [src/jsxer/nodes/XMLDescendantsExpression.cpp](src/jsxer/nodes/XMLDescendantsExpression.cpp)
- [src/jsxer/nodes/XMLQualifiedNameExpression.cpp](src/jsxer/nodes/XMLQualifiedNameExpression.cpp)

</details>



## Purpose and Scope

The expression node subsystem handles the parsing and code generation of ECMAScript expressions decoded from JSXBIN bytecode streams. Located within `src/jsxer/nodes/`, expression nodes extend the `AstNode` base class and implement the `parse()` and `to_string()` contract. This layer manages complex operator precedence, shorthand assignments, binary/logical expressions, function calls (including nested `eval` payload extraction), property member lookups, list/sequence expressions, and unary/update operations.

As a parent page, this section provides a high-level architectural overview of standard expression nodes and operator handling. For concrete literal values, identifiers, and E4X XML extensions, consult the respective child pages:
- For constant literals, regexes, arrays, objects, `this`, and identifiers, see [Literals and Identifiers](#3.2.1).
- For ExtendScript E4X XML support nodes, see [E4X / XML Expression Nodes](#3.2.2).

Sources: 
- [src/jsxer/nodes/AssignmentExpression.cpp:1-23]()
- [src/jsxer/nodes/BinaryExpression.cpp:1-50]()
- [src/jsxer/nodes/CallExpression.cpp:1-49]()

---

## Architecture of Expression Nodes

Expression nodes translate binary tokens into valid ECMAScript source text. They interact heavily with the decoder layer (`src/jsxer/decoders.h`) to read node children, variable identifiers, operator tokens, and literal variants.

### Expression Node Entity Mapping

```mermaid
classDiagram
    direction TB
    class AstNode {
        <<abstract>>
        +parse()
        +to_string() string
    }
    class AssignmentExpression {
        +parse()
        +to_string() string
    }
    class LocalAssignmentExpression {
        +parse()
        +to_string() string
    }
    class BinaryExpression {
        +parse()
        +to_string() string
    }
    class LogicalExpression {
        +parse()
        +to_string() string
    }
    class CallExpression {
        +parse()
        +to_string() string
    }
    class MemberExpression {
        +parse()
        +to_string() string
    }
    class ListExpression {
        +parse()
        +to_string() string
    }

    AstNode <|-- AssignmentExpression
    AstNode <|-- LocalAssignmentExpression
    AstNode <|-- BinaryExpression
    AstNode <|-- LogicalExpression
    AstNode <|-- CallExpression
    AstNode <|-- MemberExpression
    AstNode <|-- ListExpression
```

Sources:
- [src/jsxer/nodes/AssignmentExpression.cpp:1-23]()
- [src/jsxer/nodes/LocalAssignmentExpression.h:1-30]()
- [src/jsxer/nodes/BinaryExpression.cpp:1-50]()
- [src/jsxer/nodes/LogicalExpression.cpp:1-20]()
- [src/jsxer/nodes/CallExpression.cpp:1-49]()
- [src/jsxer/nodes/MemberExpression.cpp:1-43]()
- [src/jsxer/nodes/ListExpression.cpp:1-34]()

---

## Core Expression Categories

### 1. Assignment and Shorthand Handling
Assignments are split between general assignments (`AssignmentExpression`) and localized variable assignments (`LocalAssignmentExpression`). Both support shorthand operators (e.g., `+=`, `-=`, `*=`) via boolean flags and variant payload decoding [src/jsxer/nodes/AssignmentExpression.cpp:1-23](), [src/jsxer/nodes/LocalAssignmentExpression.cpp:1-35](). `LocalAssignmentExpression` additionally handles variable declaration (`var`) keywords and declarative keyword suppression for loop initializers [src/jsxer/nodes/LocalAssignmentExpression.cpp:15-34]().

### 2. Binary and Logical Expressions
`BinaryExpression` and `LogicalExpression` manage mathematical, comparison, and boolean operations (`&&`, `||`). `BinaryExpression` implements precise operator precedence and associativity rules to determine when nested sub-expressions require wrapping parentheses [src/jsxer/nodes/BinaryExpression.cpp:6-28](). Logical expressions wrap operands in parentheses to preserve evaluation order [src/jsxer/nodes/LogicalExpression.cpp:4-19]().

### 3. Call Expressions and Nested JSXBIN Evaluation
`CallExpression` handles function invocations, constructor calls (`new`), and argument lists [src/jsxer/nodes/CallExpression.cpp:7-11](). Notably, `CallExpression::to_string()` inspects `eval(...)` invocations: if the payload contains a valid nested JSXBIN signature, it recursively decodes and inlines the resulting decompiled AST script directly into the output stream [src/jsxer/nodes/CallExpression.cpp:19-37]().

### 4. Member and Indexing Expressions
Property access is managed by `MemberExpression` and `IndexingExpression` [src/jsxer/nodes/MemberExpression.cpp:1-43](), [src/jsxer/nodes/IndexingExpression.cpp:1-16](). `MemberExpression` validates whether member identifiers conform to standard ECMAScript identifier rules or XML attributes, automatically formatting dot notation (`obj.prop`) or bracket notation (`obj["prop"]`) accordingly [src/jsxer/nodes/MemberExpression.cpp:21-39]().

### 5. List and Sequence Expressions
`ListExpression` manages comma-separated argument lists and comma operator sequences [src/jsxer/nodes/ListExpression.cpp:5-30](). It handles loop context adjustments to suppress conflicting variable declarations within `for` loop headers [src/jsxer/nodes/ListExpression.cpp:20-23]().

Sources:
- [src/jsxer/nodes/AssignmentExpression.cpp:1-23]()
- [src/jsxer/nodes/LocalAssignmentExpression.cpp:1-35]()
- [src/jsxer/nodes/BinaryExpression.cpp:1-50]()
- [src/jsxer/nodes/LogicalExpression.cpp:1-20]()
- [src/jsxer/nodes/CallExpression.cpp:1-49]()
- [src/jsxer/nodes/MemberExpression.cpp:1-43]()
- [src/jsxer/nodes/ListExpression.cpp:1-34]()
- [src/jsxer/nodes/IndexingExpression.cpp:1-16]()

---

## Child Pages

For granular implementation details on specific node types, refer to the child pages:
- **3.2.1 Literals and Identifiers**: Covers constant values, regular expressions, array/object initializers, identifiers, local identifiers, and `this` expressions.
- **3.2.2 E4X / XML Expression Nodes**: Covers Adobe ExtendScript E4X XML support nodes (`XMLConstantExpression`, `XMLPredicateExpression`, `XMLQualifiedNameExpression`, `XMLDescendantsExpression`, `XMLUnaryRefExpression`).

---

# Page: Literals and Identifiers

# Literals and Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/ArrayExpression.h](src/jsxer/nodes/ArrayExpression.h)
- [src/jsxer/nodes/AssignmentExpression.h](src/jsxer/nodes/AssignmentExpression.h)
- [src/jsxer/nodes/BinaryExpression.h](src/jsxer/nodes/BinaryExpression.h)
- [src/jsxer/nodes/CallExpression.h](src/jsxer/nodes/CallExpression.h)
- [src/jsxer/nodes/ConstantLiteral.h](src/jsxer/nodes/ConstantLiteral.h)
- [src/jsxer/nodes/DoWhileStatement.h](src/jsxer/nodes/DoWhileStatement.h)
- [src/jsxer/nodes/ExpressionStatement.h](src/jsxer/nodes/ExpressionStatement.h)
- [src/jsxer/nodes/Identifier.h](src/jsxer/nodes/Identifier.h)
- [src/jsxer/nodes/LocalIdentifier.h](src/jsxer/nodes/LocalIdentifier.h)
- [src/jsxer/nodes/ObjectExpression.cpp](src/jsxer/nodes/ObjectExpression.cpp)
- [src/jsxer/nodes/RegExpLiteral.cpp](src/jsxer/nodes/RegExpLiteral.cpp)
- [src/jsxer/nodes/ThisExpression.h](src/jsxer/nodes/ThisExpression.h)

</details>



This section covers the leaf expression nodes within `jsxer::nodes` that represent literal values, collections, identifiers, and context references (`this`). These nodes form the atomic building blocks and data structures of the Abstract Syntax Tree (AST) generated during JSXBIN decompilation.

---

## 1. Constant and Regular Expression Literals

Literal values in the JSXBIN AST are captured by `ConstantLiteral` and `RegExpLiteral`. 

`ConstantLiteral` encapsulates primitive constant values parsed from the binary stream. Its interface defines standard AST contract methods (`type()`, `parse()`, and `to_string()`).

```cpp
namespace jsxer::nodes {
    class ConstantLiteral : public AstNode {
    // ...
    private:
        string value;
    };
}
```
[src/jsxer/nodes/ConstantLiteral.h:7-21]()

`RegExpLiteral` handles regular expression literal expressions. During execution of its `parse()` routine, it reads two consecutive string tokens from the binary reader representing the pattern and flags, which are later formatted back into standard JavaScript slash notation (`/<regex>/<flags>`).

```cpp
void RegExpLiteral::parse() {
    regex = utils::to_string(reader.getString());
    flags = utils::to_string(reader.getString());
}

string RegExpLiteral::to_string() {
    return '/' + regex + '/' + flags;
}
```
[src/jsxer/nodes/RegExpLiteral.cpp:6-13]()

### Diagram: Literal Processing Pipeline
```mermaid
graph TD
    "JSXBINStream" -->|"reader.getString()"| "RegExpLiteral"
    "RegExpLiteral" -->|"parse()"| "ExtractRegexAndFlags"
    "ExtractRegexAndFlags" -->|"to_string()"| "FormattedSlashNotation"
    "ConstantLiteral" -->|"parse()"| "ValueAssignment"
    
    classDef default stroke:#000,fill:#fff;
```
Sources: [src/jsxer/nodes/ConstantLiteral.h:1-22](), [src/jsxer/nodes/RegExpLiteral.cpp:1-14]()

---

## 2. Collection Expressions

Collections of items—namely arrays and object literals—are represented by `ArrayExpression` and `ObjectExpression`.

### Array Expressions
`ArrayExpression` contains an `OpListExpression` argument list representing the items contained within the brackets `[]`.
```cpp
namespace jsxer::nodes {
    class ArrayExpression : public AstNode {
    // ...
    private:
        OpListExpression argumentList;
    };
}
```
[src/jsxer/nodes/ArrayExpression.h:8-23]()

### Object Expressions
`ObjectExpression` processes key-value property maps. It decodes an object identifier via `decoders::d_sid`, retrieves the child count length using `decoders::d_length`, and iterates over key-node pairs.

```cpp
void ObjectExpression::parse() {
    objectId = decoders::d_sid(reader);
    size_t child_count = decoders::d_length(reader);

    for (int i = 0; i < child_count; ++i) {
        string id = decoders::d_sid(reader);
        AstOpNode node = decoders::d_node(reader);
        properties[id] = node;
    }
}
```
[src/jsxer/nodes/ObjectExpression.cpp:6-16]()

During code generation (`to_string()`), object keys are validated using `decoders::valid_id`. If an identifier contains invalid characters, it is wrapped as a string literal via `utils::to_string_literal`.

```cpp
string ObjectExpression::to_string() {
    string result = "{";
    if (!properties.empty()) {
        int i = 0;
        for (std::pair<string, AstOpNode> entry: properties) {
            if (!decoders::valid_id(entry.first)) {
                result += utils::to_string_literal(entry.first);
            } else {
                result += entry.first;
            }
            result += ": " + entry.second->to_string();
            if ((i + 1) < properties.size())
                result += ", ";
            i++;
        }
    }
    return result + '}';
}
```
[src/jsxer/nodes/ObjectExpression.cpp:18-40]()

### Diagram: Object Expression Code Entity Mapping
```mermaid
graph TD
    "ObjectExpressionParsing" -->|"decoders::d_sid(reader)"| "ObjectIdAndKey"
    "ObjectExpressionParsing" -->|"decoders::d_length(reader)"| "ChildCount"
    "ObjectExpressionParsing" -->|"decoders::d_node(reader)"| "AstOpNodeValue"
    "ObjectExpressionToString" -->|"decoders::valid_id(entry.first)"| "KeyValidation"
    "KeyValidation" -->|"Invalid"| "utils::to_string_literal(entry.first)"
    "KeyValidation" -->|"Valid"| "DirectKeyAssignment"

    classDef default stroke:#000,fill:#fff;
```
Sources: [src/jsxer/nodes/ArrayExpression.h:1-24](), [src/jsxer/nodes/ObjectExpression.cpp:1-41]()

---

## 3. Identifiers and This Expressions

Variable references, property names, and context pointers are handled by `Identifier`, `LocalIdentifier`, and `ThisExpression`.

### Identifiers
* **`Identifier`**: Represents global or named identifiers. It stores an internal string `id` and an `unknown` flag.
```cpp
namespace jsxer::nodes {
    class Identifier : public AstNode {
    // ...
    private:
        string id;
        bool unknown = false;
    };
}
```
[src/jsxer/nodes/Identifier.h:6-23]()

* **`LocalIdentifier`**: Represents local variables or scope-bound identifiers, referencing variable slots via `decoders::Reference`.
```cpp
namespace jsxer::nodes {
    class LocalIdentifier : public AstNode {
    // ...
    private:
        decoders::Reference reference;
        int _type = 0;
    };
}
```
[src/jsxer/nodes/LocalIdentifier.h:6-23]()

### This Expressions
`ThisExpression` encapsulates the JavaScript `this` keyword reference within member lookups or method bodies, backed by a `decoders::Reference`.
```cpp
namespace jsxer::nodes {
    class ThisExpression : public AstNode {
    // ...
    private:
        decoders::Reference reference;
    };
}
```
[src/jsxer/nodes/ThisExpression.h:6-22]()

### Diagram: Identifier and Context Entity Map
```mermaid
graph TD
    "AstNode" -->|"Inherits"| "Identifier"
    "AstNode" -->|"Inherits"| "LocalIdentifier"
    "AstNode" -->|"Inherits"| "ThisExpression"
    "Identifier" -->|"Stores"| "string_id"
    "LocalIdentifier" -->|"Stores"| "decoders::Reference"
    "ThisExpression" -->|"Stores"| "decoders::Reference"

    classDef default stroke:#000,fill:#fff;
```
Sources: [src/jsxer/nodes/Identifier.h:1-23](), [src/jsxer/nodes/LocalIdentifier.h:1-23](), [src/jsxer/nodes/ThisExpression.h:1-22]()

---

# Page: E4X / XML Expression Nodes

# E4X / XML Expression Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsxer/nodes/XMLConstantExpression.cpp](src/jsxer/nodes/XMLConstantExpression.cpp)
- [src/jsxer/nodes/XMLDescendantsExpression.h](src/jsxer/nodes/XMLDescendantsExpression.h)
- [src/jsxer/nodes/XMLPredicateExpression.cpp](src/jsxer/nodes/XMLPredicateExpression.cpp)
- [src/jsxer/nodes/XMLPredicateExpression.h](src/jsxer/nodes/XMLPredicateExpression.h)
- [src/jsxer/nodes/XMLQualifiedNameExpression.h](src/jsxer/nodes/XMLQualifiedNameExpression.h)
- [src/jsxer/nodes/XMLUnaryRefExpression.cpp](src/jsxer/nodes/XMLUnaryRefExpression.cpp)

</details>



## Purpose and Scope
This page details the implementation of ExtendScript E4X (ECMAScript for XML) expression nodes within the `jsxer` AST node system. ExtendScript provides native language extensions for manipulating XML data structures. The decompiler handles these constructs through specialized expression node classes located under `src/jsxer/nodes/`, which decode specific binary markers and translate them back into valid JavaScript/E4X syntax strings.

---

## 1. XMLConstantExpression
`XMLConstantExpression` handles embedded XML literal constants in ExtendScript binaries, which can include dynamic interpolation placeholders (elements, attributes, and values).

### Implementation and Parsing
During parsing, `XMLConstantExpression::parse()` reads a length descriptor and populates a collection mapping child AST nodes (`AstOpNode`) to their respective placeholder type flags (`length`) [src/jsxer/nodes/XMLConstantExpression.cpp:4-12](). 

The placeholder types are categorized as:
* `TYPE_NORMAL` (`0`): Normal string content of the XML literal [src/jsxer/nodes/XMLConstantExpression.cpp:15-26]().
* Placeholder types (`1`, `2`, `3`): Dynamic expressions embedded within the XML markup (such as element, attribute, or value placeholders) [src/jsxer/nodes/XMLConstantExpression.cpp:16-18]().

### String Reconstruction
In `XMLConstantExpression::to_string()`, children are split into normal text segments and placeholder expressions [src/jsxer/nodes/XMLConstantExpression.cpp:22-31](). Normal text is unescaped using `utils::from_string_literal()`, and placeholders are formatted and wrapped in curly braces (`{}`) to reconstruct the original E4X literal syntax [src/jsxer/nodes/XMLConstantExpression.cpp:36-46](). If the structural ratio of normals to placeholders is invalid, a recovery failure comment is returned [src/jsxer/nodes/XMLConstantExpression.cpp:33-34]().

Title: XML Constant Expression Parsing and Formatting Flow
```mermaid
graph TD
    A["XMLConstantExpression::parse"] --> B["decoders::d_length"]
    B --> C["Loop over length"]
    C --> D["decoders::d_node"]
    C --> E["decoders::d_length (Child Type)"]
    D & E --> F["Store in children map"]
    
    G["XMLConstantExpression::to_string"] --> H["Separate normals and placeholders"]
    H --> I["utils::from_string_literal"]
    H --> J["Format placeholders with curly braces"]
    I & J --> K["Assemble E4X literal string"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/jsxer/nodes/XMLConstantExpression.cpp:4-49]()

---

## 2. XMLPredicateExpression
`XMLPredicateExpression` represents E4X filter expressions (e.g., `catalog.book[@id == "1"]`), allowing queries against XML node sets.

### Structure and Parsing
The node stores a literal reference (`reference`), an evaluated target object (`object`), and a filtering condition (`member`) [src/jsxer/nodes/XMLPredicateExpression.h:20-22](), [src/jsxer/nodes/XMLPredicateExpression.cpp:4-8]().

### Code Generation
When generating code via `XMLPredicateExpression::to_string()`, the decompiler checks if the filter expression (`member`) requires surrounding parentheses (i.e., if it is a binary, logical, or unary expression) [src/jsxer/nodes/XMLPredicateExpression.cpp:10-18](). It formats the output as `object.member` or `object.(member)` accordingly [src/jsxer/nodes/XMLPredicateExpression.cpp:16-17]().

Title: XML Predicate Expression Node Mapping
```mermaid
classDiagram
    class AstNode {
        <<abstract>>
    }
    class XMLPredicateExpression {
        -decoders::Reference reference
        -AstOpNode object
        -AstOpNode member
        +parse() void
        +to_string() string
    }
    AstNode <|-- XMLPredicateExpression : inherits
```
Sources: [src/jsxer/nodes/XMLPredicateExpression.cpp:4-18](), [src/jsxer/nodes/XMLPredicateExpression.h:7-23]()

---

## 3. XMLQualifiedNameExpression and XMLDescendantsExpression
These nodes handle advanced E4X namespace navigation and descendant axis selectors (`..`).

### XMLQualifiedNameExpression
`XMLQualifiedNameExpression` represents qualified names involving namespaces (e.g., `ns::tag`). It maintains a namespace object reference (`namespaceObject`), a base object (`object`), and an XML identifier string (`xmlId`) [src/jsxer/nodes/XMLQualifiedNameExpression.h:20-22](). The node overrides `parse()` and `to_string()` to recover namespace-scoped XML identifiers from the binary stream.

### XMLDescendantsExpression
`XMLDescendantsExpression` implements the E4X descendant operator `..` (e.g., `xml..employee`). It stores a descendants reference (`descendants`) and the target AST node (`object`) [src/jsxer/nodes/XMLDescendantsExpression.h:20-21]().

Title: E4X Expression Class Hierarchy
```mermaid
graph TD
    AstNode["AstNode"] --> XMLQualifiedNameExpression["XMLQualifiedNameExpression"]
    AstNode --> XMLDescendantsExpression["XMLDescendantsExpression"]
    
    sub:XMLQualifiedNameExpression --> Namespace["decoders::Reference namespaceObject"]
    sub:XMLQualifiedNameExpression --> Obj1["AstOpNode object"]
    sub:XMLQualifiedNameExpression --> Str["string xmlId"]

    sub:XMLDescendantsExpression --> Desc["decoders::Reference descendants"]
    sub:XMLDescendantsExpression --> Obj2["AstOpNode object"]

    style AstNode fill:#fff,stroke:#333,stroke-width:2px
    style XMLQualifiedNameExpression fill:#fff,stroke:#333,stroke-width:2px
    style XMLDescendantsExpression fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/jsxer/nodes/XMLDescendantsExpression.h:7-22](), [src/jsxer/nodes/XMLQualifiedNameExpression.h:7-24]()

---

## 4. XMLUnaryRefExpression
`XMLUnaryRefession` handles unary reference patterns tied to E4X operations in certain JSXBIN versions.

### Parsing and Stub Behavior
During `XMLUnaryRefExpression::parse()`, an identifier index is decoded using `decoders::d_sid()` alongside an associated AST node via `decoders::d_node()` [src/jsxer/nodes/XMLUnaryRefExpression.cpp:4-7](). 

Because a standard syntactic representation for this specific binary node format has not been fully mapped, `XMLUnaryRefExpression::to_string()` currently emits a descriptive stub comment containing instructions for reporting samples on GitHub [src/jsxer/nodes/XMLUnaryRefExpression.cpp:9-14]().

Title: XML Unary Reference Processing
```mermaid
graph LR
    Reader["Reader"] -->|decoders::d_sid| ID["id (SID)"]
    Reader -->|decoders::d_node| Node["node (AstOpNode)"]
    ID & Node --> Parse["XMLUnaryRefExpression::parse"]
    Parse --> ToString["XMLUnaryRefExpression::to_string"]
    ToString --> Stub["Emit GitHub issue stub comment"]

    style Reader fill:#fff,stroke:#333,stroke-width:2px
    style Parse fill:#fff,stroke:#333,stroke-width:2px
    style ToString fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/jsxer/nodes/XMLUnaryRefExpression.cpp:4-14]()

---

# Page: Public Interfaces and Embedding

# Public Interfaces and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [bindings/python/decompiler.py](bindings/python/decompiler.py)
- [include/jsxer.h](include/jsxer.h)
- [src/dll/library.cpp](src/dll/library.cpp)
- [src/dll/library.h](src/dll/library.h)
- [tests/src/common.h](tests/src/common.h)
- [tests/src/exp.cpp](tests/src/exp.cpp)
- [tests/src/n2s-formatting.cpp](tests/src/n2s-formatting.cpp)

</details>



## Purpose and Scope

The `jsxer` project provides multiple public interfaces to expose its decompilation engine to end-users, automated workflows, and foreign function interfaces (FFIs). At the core of all consumption models is the C++ function `jsxer::decompile` defined in `include/jsxer.h:20-24`. 

This page offers a high-level overview of the available consumption vectors: the command-line utility, the shared library C API (`src/dll/library.h`), and the Python ctypes bindings (`bindings/python/decompiler.py`). For deep technical specifics, argument parsing mechanics, or buffer allocation patterns, consult the respective child pages.

```mermaid
graph TD
  UserCLI["End User / CLI"] --> CLIModule["jsxer-cli src/cli"]
  CLIModule --> CoreDecompile["jsxer::decompile() include/jsxer.h"]
  
  PythonScript["Python Script bindings/python/decompiler.py"] --> CTypes["ctypes CDLL wrapper"]
  CTypes --> DllApi["decompile() src/dll/library.cpp"]
  DllApi --> CoreDecompile
  
  subgraph CodeEntitySpace["Code Entity Space"]
    CoreDecompile
    DllApi
  end
  
  subgraph InterfaceSpace["Interface Space"]
    CLIModule
    PythonScript
    CTypes
  end
```
Sources: `include/jsxer.h:20-24`, `src/dll/library.cpp:5-34`, `bindings/python/decompiler.py:45-54`

---

## 4.1 Command Line Interface

The command-line interface (CLI) is the primary standalone target for users decompiler JSXBIN files directly from a shell. It manages argument parsing via CLI11, reads input files containing the `@JSXBIN@` signature header, resolves output paths, handles symbol unblinding flags (`--unblind`), and writes the reconstructed JavaScript source code to disk or standard output.

For full implementation details, argument flags, and file I/O utilities, see [Command Line Interface](#4.1).

Sources: `include/jsxer.h:20-24`, `tests/src/exp.cpp:1-14`

---

## 4.2 Shared Library C API and Python Bindings

To allow embedding `jsxer` into other programming languages and runtimes, the codebase compiles a shared library (`jsxer-dll`) exposing a clean C ABI via `src/dll/library.h`. Functions exported through this layer are decorated with platform-specific visibility macros (`ESD_PUBLIC_API`) to ensure correct symbol export on Windows, Linux, and macOS platforms.

```mermaid
sequenceDiagram
    participant PyScript as "bindings/python/decompiler.py"
    participant DLLAPI as "decompile() src/dll/library.cpp"
    participant CoreEngine as "jsxer::decompile() include/jsxer.h"

    PyScript->>DLLAPI: "decompile(input, in_len, NULL, &out_size, unblind)"
    Note over DLLAPI,CoreEngine: "Phase 1: Determine required output buffer size"
    DLLAPI->>CoreEngine: "jsxer::decompile(compiled, decompiled, unblind)"
    CoreEngine-->>DLLAPI: "Return status & decompiled length"
    DLLAPI-->>PyScript: "Populate out_size"
    
    PyScript->>DLLAPI: "decompile(input, in_len, output_buffer, &out_size, unblind)"
    Note over DLLAPI,CoreEngine: "Phase 2: Perform actual string copy into buffer"
    DLLAPI->>CoreEngine: "jsxer::decompile(compiled, decompiled, unblind)"
    CoreEngine-->>DLLAPI: "Return decompiled string"
    DLLAPI-->>PyScript: "Success code (0)"
```
Sources: `src/dll/library.cpp:5-34`, `src/dll/library.h:7-25`, `bindings/python/decompiler.py:57-89`

The Python bindings (`bindings/python/decompiler.py`) utilize Python's built-in `ctypes` module to load the compiled shared library dynamically based on the host operating system. It implements a two-phase buffer protocol where the caller first queries the required output length before allocating a matching string buffer for the final payload.

For complete details on the C signature, export macros, and ctypes integration routines, see [Shared Library C API and Python Bindings](#4.2).

Sources: `src/dll/library.h:7-25`, `bindings/python/decompiler.py:9-90`

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/main.cpp](src/cli/main.cpp)
- [src/cli/utils.h](src/cli/utils.h)

</details>



The `src/cli` directory houses the command-line executable for `jsxer`. It is responsible for parsing command-line arguments using the `CLI11` library [src/cli/main.cpp:5-7](), managing binary and text file I/O [src/cli/utils.h:1-35](), automatically resolving output file paths [src/cli/main.cpp:52-56](), and driving the core decompilation routine provided by `jsxer-core` [src/cli/main.cpp:69]().

## Argument Parsing and CLI Configuration

The entry point of the CLI application is defined in `src/cli/main.cpp` [src/cli/main.cpp:15](). It initializes a `CLI::App` instance with a description banner and registers a version flag `-v,--version` bound to `CONFIG_VERSION` [src/cli/main.cpp:16-20]().

The CLI supports the following options and flags:
- `-o,--output`: An optional string parameter specifying the custom output path for the decompiled file [src/cli/main.cpp:29-31]().
- `-b,--unblind`: An optional boolean flag that enables experimental symbol unblinding for files obfuscated by `JsxBlind` [src/cli/main.cpp:32-34]().
- `input`: A required positional argument representing the input JSXBIN file [src/cli/main.cpp:39-42](). It is validated using `CLI::ExistingFile` to ensure the file exists prior to execution [src/cli/main.cpp:42]().

Parsing exceptions (`CLI::ParseError`) are caught and handled gracefully via `cli.exit(e)` [src/cli/main.cpp:45-49]().

Sources: `[src/cli/main.cpp:1-49]()`

## File I/O Utilities (`utils`)

The file operations are implemented in `src/cli/utils.h` under the `utils` namespace [src/cli/utils.h:8](). 

- `utils::ReadFileContents`: Opens the target file path in binary mode (`std::ios::binary`), disables newline skipping (`std::ios::skipws`), moves the stream cursor to the beginning, and reads the raw byte stream into a `std::vector<unsigned char>` using `std::istream_iterator` [src/cli/utils.h:9-23]().
- `utils::WriteFileContents`: Opens a text output stream to the specified path, writes the full decompiled string content, closes the stream, and returns the total written size [src/cli/utils.h:25-34]().

Sources: `[src/cli/utils.h:1-35]()`

## Output Path Resolution and Execution Pipeline

Once arguments are successfully parsed, `src/cli/main.cpp` performs output path resolution and triggers the core decompilation flow:

1. **Path Resolution**: If the user does not supply the `--output` option, the `output_path` is automatically resolved to match the input file's parent directory, combined with the input file's stem name and a `.jsx` extension [src/cli/main.cpp:52-56]().
2. **Directory Creation**: If the output directory does not exist and no explicit output option was provided, missing parent directories are created via `fs::create_directories()` [src/cli/main.cpp:58-60]().
3. **File Reading**: The binary input file is read into memory using `utils::ReadFileContents()` and converted to a standard `std::string` [src/cli/main.cpp:63-64]().
4. **Decompilation**: The core decompilation API `jsxer::decompile()` is invoked with the input string buffer, output string reference, and the `unblind` flag [src/cli/main.cpp:67-70]().
5. **File Writing**: The resulting decompiled string is written to disk via `utils::WriteFileContents()` [src/cli/main.cpp:72]().

Sources: `[src/cli/main.cpp:50-75]()`

## CLI Architecture and Code Flow

The following diagram illustrates the control flow and relationship between the CLI argument parser, utility functions, and the core decompiler library.

Title: "CLI Execution and Data Flow"
```mermaid
graph TD
    A["main(int argc, char* argv[])"] -->| "Configure CLI11" | B["CLI::App cli"]
    B -->| "Parse arguments" | C{"Parsing Success?"}
    C -->| "Error" | D["cli.exit(e)"]
    C -->| "Success" | E["fs::path(input)"]
    E -->| "Check -o flag" | F{"Output Provided?"}
    F -->| "No" | G["Resolve input_path.parent_path() / stem + .jsx"]
    F -->| "Yes" | H["Use custom output path"]
    G --> I["fs::create_directories()"]
    H --> I
    I --> J["utils::ReadFileContents(input_path)"]
    J --> K["jsxer::decompile(contents_str, decompiled, unblind)"]
    K --> L["utils::WriteFileContents(output_path, decompiled)"]
    L --> M["Return 0"]
```

Sources: `[src/cli/main.cpp:1-75](), [src/cli/utils.h:1-35]()`

---

# Page: Shared Library C API and Python Bindings

# Shared Library C API and Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [bindings/python/decompiler.py](bindings/python/decompiler.py)
- [src/dll/library.cpp](src/dll/library.cpp)
- [src/dll/library.h](src/dll/library.h)

</details>



## Overview and Scope

The shared library layer provides foreign function interface (FFI) capabilities for `jsxer`, enabling non-C++ consumers—such as Python scripts, diagnostic tools, and alternate runtimes—to invoke the decompilation pipeline without recompiling core source files. This layer consists of a C-compatible shared library interface defined in `src/dll/library.h` [src/dll/library.h:1-25]() and implemented in `src/dll/library.cpp` [src/dll/library.cpp:1-34](), along with a high-level Python wrapper utilizing `ctypes` in `bindings/python/decompiler.py` [bindings/python/decompiler.py:1-96]().

```mermaid
graph TD
    sub5["Python Consumer Code"] -->|calls| sub4["bindings/python/decompiler.py:decompile()"]
    sub4 -->|invokes ctypes CDLL| sub3["src/dll/library.cpp:decompile()"]
    sub3 -->|calls core engine| sub2["jsxer::decompile()"]
    sub2 -->|returns AST/code string| sub3
    sub3 -->|writes to buffer & sets out_len| sub4
    
    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub4 fill:none,stroke:#000,stroke-width:1px
    style sub3 fill:none,stroke:#000,stroke-width:1px
    style sub2 fill:none,stroke:#000,stroke-width:1px
```

Sources: `bindings/python/decompiler.py:1-96]`, `src/dll/library.cpp:1-35]`, `src/dll/library.h:1-26]()`

---

## C API Export and `ESD_PUBLIC_API`

To ensure symbols are correctly exported from the shared library across various compilers and operating systems, `src/dll/library.h` defines the `ESD_PUBLIC_API` macro [src/dll/library.h:7-15](). On Microsoft Windows platforms (`_WIN32`), it maps to `__declspec(dllexport)`. On GCC-compatible environments, it utilizes visibility attributes to ensure default symbol visibility [src/dll/library.h:9-15]().

```mermaid
graph TD
    sub1["Platform Detection"] -->|_WIN32| sub2["__declspec(dllexport)"]
    sub1 -->|__GNUC__ >= 4| sub3["__attribute__((visibility('default')))"]
    sub1 -->|Other GCC| sub4["__attribute__((dllexport))"]
    
    sub2 --> sub5["ESD_PUBLIC_API"]
    sub3 --> sub5
    sub4 --> sub5
    sub5 --> sub6["src/dll/library.h:decompile()"]

    style sub1 fill:none,stroke:#000,stroke-width:1px
    style sub2 fill:none,stroke:#000,stroke-width:1px
    style sub3 fill:none,stroke:#000,stroke-width:1px
    style sub4 fill:none,stroke:#000,stroke-width:1px
    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```

The core entry point `decompile` is wrapped in an `extern "C"` block to prevent C++ name mangling, enabling direct loading by non-C++ dynamic link loaders [src/dll/library.h:17-25]():

```cpp
ESD_PUBLIC_API int decompile(const char* input, size_t in_len, char* output, size_t* out_len, bool unblind = false);
``` [src/dll/library.h:21]()

The implementation in `src/dll/library.cpp` receives the raw byte pointer and length, constructs a `std::string`, and delegates execution to `jsxer::decompile()` [src/dll/library.cpp:5-8](). If an error occurs, error codes are returned and output parameters are safely cleared [src/dll/library.cpp:10-18]().

Sources: `src/dll/library.cpp:1-35]`, `src/dll/library.h:1-26]()`

---

## The Two-Phase Buffer Protocol

Because C APIs cannot dynamically allocate memory that is safely managed across language boundaries without risking heap corruption (e.g., mixing MSVC and MinGW runtimes), the `decompile` function employs a **Two-Phase Buffer Protocol**.

| Phase | Action | Input Parameters | Output Parameters |
| :--- | :--- | :--- | :--- |
| **Phase 1 (Sizing)** | Query output string length | `output = nullptr` | `*out_len` set to required buffer length |
| **Phase 2 (Execution)** | Populate allocated buffer | Pre-allocated `char* output` | `*out_len` updated to actual written length |

### Phase 1 Execution Flow
1. Caller invokes `decompile` with `output = 0` (null pointer) and a valid `out_len` pointer [bindings/python/decompiler.py:61-67]().
2. The internal implementation computes the decompiled string length and populates `*out_len` [src/dll/library.cpp:30]().
3. The function returns a status code (`0` on success) [src/dll/library.cpp:33]().

### Phase 2 Execution Flow
1. Caller allocates a buffer of size `*out_len + 1` (allowing space for the null terminator) [bindings/python/decompiler.py:71-72]() using `create_string_buffer`.
2. Caller re-invokes `decompile` with the allocated buffer pointer and size [bindings/python/decompiler.py:75-81]().
3. The shared library copies the decompiled text into the provided buffer using `memcpy` and sets the exact character length [src/dll/library.cpp:20-31]().

```mermaid
sequenceDiagram
    participant P as Python bindings/python/decompiler.py
    participant C as C Library src/dll/library.cpp
    participant X as Core Engine jsxer::decompile()

    Note over P,C: Phase 1: Query Buffer Size
    P->>C: decompile(input, in_len, nullptr, &out_size, unblind)
    C->>X: jsxer::decompile(compiled, decompiled, unblind)
    X-->>C: returns error code & decompiled string
    C-->>P: returns 0, out_size = decompiled.length()

    Note over P: Allocate buffer: create_string_buffer(out_size + 1)

    Note over P,C: Phase 2: Retrieve Payload
    P->>C: decompile(input, in_len, out_str, &out_size, unblind)
    C->>X: jsxer::decompile(compiled, decompiled, unblind)
    X-->>C: returns error code & decompiled string
    C->>C: memcpy(output, decompiled.c_str(), length)
    C-->>P: returns 0, out_size = length
```

Sources: `bindings/python/decompiler.py:57-89]`, `src/dll/library.cpp:1-35]()`

---

## Python `ctypes` Wrapper and Path Resolution

The Python bindings located in `bindings/python/decompiler.py` implement automatic platform detection, dynamic library loading, and type-safe `ctypes` integration.

### Library Path Resolution
The `_get_binding_path()` function scans the workspace tree relative to `__file__` to locate the compiled shared library based on the host operating system [bindings/python/decompiler.py:9-39]():
- **Windows:** `bin/<build_type>/dll/lib-jsxer.dll` [bindings/python/decompiler.py:24-25]()
- **Linux:** `bin/<build_type>/dll/lib-jsxer.so` [bindings/python/decompiler.py:26-27]()
- **macOS:** `bin/<build_type>/dll/lib-jsxer.dylib` [bindings/python/decompiler.py:28-29]()

### Ctypes Function Signature Binding
The raw `CDLL` handle exposes `decompile`, with argument types (`argtypes`) and return type (`restype`) explicitly configured to prevent marshalling errors [bindings/python/decompiler.py:45-54]():

```python
_backend = CDLL(_get_binding_path())
_decompile = _backend.decompile
_decompile.argtypes = [
    c_char_p,
    c_size_t,
    c_char_p,
    POINTER(c_size_t),
    c_bool
]
_decompile.restype = c_int
``` [bindings/python/decompiler.py:45-54]()

The high-level `decompile(compiled: str, unblind=False)` function wraps this setup, executing the two-phase buffer protocol and returning a decoded UTF-8 string or raising an exception on failure [bindings/python/decompiler.py:57-89]().

Sources: `bindings/python/decompiler.py:1-96]()`

---

# Page: Build, Testing and CI

# Build, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yaml](.github/workflows/build-release.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope
This page provides a high-level overview of the build configuration, test execution framework, test asset compilation utilities, and Continuous Integration/Continuous Deployment (CI/CD) pipelines used in the `jsxer` codebase. 

As a parent page, it summarizes the architecture of the build and release infrastructure. For in-depth technical breakdowns, platform-specific steps, and implementation details, refer to the respective child pages:
- [CMake Build System](#5.1)
- [Test Suite and Fixtures](#5.2)
- [JS Test Runner Tool](#5.3)
- [CI/CD Workflows](#5.4)

---

## 5.1. CMake Build System
The project uses CMake (minimum version `3.26`) to manage compilation across multiple platforms (Windows, Linux, and macOS) [CMakeLists.txt:1-85](). External dependencies such as string formatting (`fmt`), logging (`plog`), and command-line parsing (`CLI11`) are automatically fetched and integrated using CMake's `FetchContent` module [CMakeLists.txt:8-36]().

CMake defines three primary build targets:
1. `jsxer-core`: A static library containing the core decompiler logic [CMakeLists.txt:104-136]().
2. `jsxer-dll`: A shared library exposing a C-compatible dynamic link interface [CMakeLists.txt:139-168]().
3. `jsxer-cli`: An executable command-line interface linking against `jsxer-core` and `CLI11` [CMakeLists.txt:171-202]().

Platform detection handles operating system flags and configures output library and binary extensions accordingly (`.exe`, `.dll`, `.so`, `.dylib`, `.a`) [CMakeLists.txt:59-83](). Binaries are placed into structured output directories based on the configuration type (debug or release) [CMakeLists.txt:86-97]().

Title: Build System Target Architecture
```mermaid
graph TD
  CMakeFile["CMakeLists.txt"] --> Fetch["FetchContent (fmt, plog, CLI11)"]
  CMakeFile --> Core["jsxer-core (libjsxer.a)"]
  CMakeFile --> DLL["jsxer-dll (lib-jsxer.so / .dll)"]
  CMakeFile --> CLI["jsxer-cli (jsxer / jsxer.exe)"]
  
  Core --> LibOut["LIB_OUT_DIR (/bin/release/static)"]
  DLL --> DllOut["DLL_OUT_DIR (/bin/release/dll)"]
  CLI --> BinOut["BIN_OUT_DIR (/bin/release)"]
```
Sources: [CMakeLists.txt:1-203]()

For details, see [CMake Build System](#5.1).

---

## 5.2. Test Suite and Fixtures
Test automation is integrated directly into the build configuration via CMake's `enable_testing()` directive [CMakeLists.txt:204](). The test suite compiles dedicated CTest executables under `tests/src/` that target specific syntactic constructs, such as array expressions, object expressions, member access, and loops [CMakeLists.txt:209-229]().

These test executables rely on helper utilities (such as `common.h` using `decompile_test`) to validate AST generation and output string formatting against known fixture inputs located in `tests/data/`.

For details, see [Test Suite and Fixtures](#5.2).

---

## 5.3. JS Test Runner Tool
To generate valid binary test fixtures from human-readable ExtendScript source files, the repository includes a Node.js utility located at `tools/test-runner.js`. This script wraps the third-party `jsxbin` compiler package, allowing developers and automated tools to compile `.jsx` scripts into `.jsxbin` bytecode binaries consumed by the C++ test suite.

For details, see [JS Test Runner Tool](#5.3).

---

## 5.4. CI/CD Workflows
Continuous integration and release automation are handled via GitHub Actions workflows. 

1. **Pull Request Test Matrix (`run-tests.yaml`)**: Triggered on pull requests targeting `master`, this workflow runs a multi-platform matrix (`macos-latest`, `macos-13`, and `windows-latest`) to install CMake, configure the project, build binaries in debug mode, and execute `ctest` [.github/workflows/run-tests.yaml:1-32]().
2. **Release Automation (`build-release.yaml`)**: Triggered when a git tag matching `v*` is pushed, this workflow builds release binaries across Windows, macOS arm64 (`macos-latest`), and macOS x86 (`macos-13`), zips the resulting artifacts, and publishes them to GitHub Releases [.github/workflows/build-release.yaml:1-111]().

Title: CI/CD Pipeline Architecture
```mermaid
graph TD
  subgraph "PRValidation"
    PR["run-tests.yaml"] --> Matrix["Matrix (macos-latest, macos-13, windows-latest)"]
    Matrix --> CMakeConfig["cmake ."]
    CMakeConfig --> BuildDebug["cmake --build . --config debug"]
    BuildDebug --> CTestRun["ctest"]
  end

  subgraph "ReleaseAutomation"
    Tag["build-release.yaml (push tag v*)"] --> Win["build-windows (windows-latest)"]
    Tag --> MacArm["build-macos-arm64 (macos-latest)"]
    Tag --> MacX86["build-macos-x86 (macos-13)"]
    Win --> ZipWin["zip-release (Windows)"]
    MacArm --> ZipMacArm["zip-release (macOS arm64)"]
    MacX86 --> ZipMacX86["zip-release (macOS x86)"]
    ZipWin --> GHRelease["action-gh-release"]
    ZipMacArm --> GHRelease
    ZipMacX86 --> GHRelease
  end
```
Sources: [.github/workflows/run-tests.yaml:1-32](), [.github/workflows/build-release.yaml:1-111]()

For details, see [CI/CD Workflows](#5.4).

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the CMake build system for `jsxer`, defined in `[CMakeLists.txt:1-229]()`. It details the project configuration, `FetchContent` external dependencies (`fmt`, `plog`, `CLI11`), platform and architecture detection logic, output directory layouts, and native target definitions for `jsxer-core`, `jsxer-dll`, and `jsxer-cli`.

Sources: `[CMakeLists.txt:1-229]()`

---

## External Dependencies via `FetchContent`

The build system utilizes CMake's built-in `FetchContent` module to download, configure, and make available three external dependencies at configure time [CMakeLists.txt:8-36]():

*   **`fmt`**: Used for string formatting throughout the core library and CLI [CMakeLists.txt:13-19]().
*   **`plog`**: Used for logging and diagnostic tracing [CMakeLists.txt:21-27]().
*   **`CLI11`**: Used for command-line argument parsing in the CLI executable [CMakeLists.txt:29-35]().

```
+-------------------------------------------------------+
|                 CMakeLists.txt                        |
|  - FetchContent_Declare(fmt) [CMakeLists.txt:14-18]   |
|  - FetchContent_Declare(plog) [CMakeLists.txt:22-26]  |
|  - FetchContent_Declare(cli11) [CMakeLists.txt:30-34] |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                External Libraries                     |
|  - fmt::fmt                                           |
|  - plog::plog                                         |
|  - CLI11::CLI11                                       |
+-------------------------------------------------------+
```
Sources: `[CMakeLists.txt:8-36]()`

---

## Platform and Architecture Detection

The build system evaluates the host system architecture, bitness, and operating system platform to determine appropriate file extensions and configuration variables [CMakeLists.txt:46-84]().

### Architecture and Bitness
*   Checks `CMAKE_SIZEOF_VOID_P` to differentiate between `64-bit` (8 bytes) and `32-bit` systems, assigning `BUILD_ARCH` [CMakeLists.txt:50-54]().
*   Extracts the project version string from the `VERSION` file for target definitions [CMakeLists.txt:39-41]().

### Platform Mapping

| Detected Condition | `BUILD_PLATFORM` | CLI Extension (`BIN_CLI_EXT`) | DLL Extension (`BIN_DLL_EXT`) | Library Extension (`BIN_LIB_EXT`) |
| :--- | :--- | :--- | :--- | :--- |
| `MSVC` / `MSYS` / `MINGW` [CMakeLists.txt:59-65]() | `Windows` | `.exe` [CMakeLists.txt:63]() | `.dll` [CMakeLists.txt:64]() | `.lib` [CMakeLists.txt:65]() |
| `UNIX` (not Apple) [CMakeLists.txt:66-72]() | `Linux` | `` [CMakeLists.txt:70]() | `.so` [CMakeLists.txt:71]() | `.a` [CMakeLists.txt:72]() |
| `APPLE` [CMakeLists.txt:73-79]() | `Darwin` | `` [CMakeLists.txt:77]() | `.dylib` [CMakeLists.txt:78]() | `.a` [CMakeLists.txt:79]() |

Sources: `[CMakeLists.txt:39-84]()`

---

## Output Directory Layout

Output directories are organized based on the selected `CMAKE_BUILD_TYPE` (`debug` or default release) [CMakeLists.txt:46-90]().

```
+-------------------------------------------------------------+
|                     Output Layout                           |
|  - bin/debug/ or bin/release/ [CMakeLists.txt:86-90]        |
|    |- lib/jsxer.a (LIB_OUT_DIR) [CMakeLists.txt:92,133]     |
|    |- dll/lib-jsxer.dll (DLL_OUT_DIR) [CMakeLists.txt:93,165]|
|    |- jsxer (BIN_CLI_EXT) [CMakeLists.txt:63-79,199]        |
+-------------------------------------------------------------+
```

*   **`BIN_OUT_DIR`**: Set to `src/bin/debug` or `src/bin/release` depending on `BUILD_TYPE` [CMakeLists.txt:86-90]().
*   **`LIB_OUT_DIR`**: Subdirectory `${BIN_OUT_DIR}/static` containing static library targets [CMakeLists.txt:92]().
*   **`DLL_OUT_DIR`**: Subdirectory `${BIN_OUT_DIR}/dll` containing dynamic library targets [CMakeLists.txt:93]().

Sources: `[CMakeLists.txt:46-98]()`

---

## CMake Native Targets

The build configuration defines three core targets and a suite of unit test binaries via CTest [CMakeLists.txt:104-229]().

```
+-------------------------------------------------------------------------------------------------+
|                                     Target Dependency Map                                       |
|                                                                                                 |
|   +-----------------------+      links      +-----------------------+                           |
|   |   jsxer-cli           |---------------->|   jsxer-core          |                           |
|   |   (Executable)        |                 |   (Static Library)    |                           |
|   |   [CMakeLists.txt:171]|                 |   [CMakeLists.txt:104]|                           |
|   +-----------------------+                 +-----------------------+                           |
|               |                                         ^                                       |
|       links   |                                         | links                                 |
|               v                                         |                                       |
|   +-----------------------+                             |                                       |
|   |   jsxer-dll           |-----------------------------+                                       |
|   |   (Shared Library)    |                                                                   |
|   |   [CMakeLists.txt:139]|                                                                   |
|   +-----------------------+                                                                   |
+-------------------------------------------------------------------------------------------------+
```

### 1. `jsxer-core` (`libjsxer`)
*   **Type**: Static library (`STATIC`) [CMakeLists.txt:116]().
*   **Sources**: Globbed recursively from `${JSXER_SOURCE_DIR}/jsxer/*.h`, `*.hpp`, `*.c`, `*.cpp` [CMakeLists.txt:106-114]().
*   **Link Libraries**: `fmt::fmt`, `plog::plog` [CMakeLists.txt:120-123]().
*   **Compile Definitions**: `CONFIG_VERSION="${JSXER_VERSION}"` [CMakeLists.txt:125-127]().
*   **Properties**: Output name `libjsxer`, output directory `${LIB_OUT_DIR}` [CMakeLists.txt:129-136]().

### 2. `jsxer-dll` (`lib-jsxer`)
*   **Type**: Shared library (`SHARED`) [CMakeLists.txt:151]().
*   **Sources**: Globbed recursively from `${JSXER_SOURCE_DIR}/dll/*.h`, `*.hpp`, `*.c`, `*.cpp` [CMakeLists.txt:141-149]().
*   **Link Libraries**: `jsxer-core`, `fmt::fmt`, `plog::plog` [CMakeLists.txt:153-155]().
*   **Properties**: Output name `lib-jsxer`, output directory `${DLL_OUT_DIR}` [CMakeLists.txt:161-168]().

### 3. `jsxer-cli` (`jsxer`)
*   **Type**: Executable [CMakeLists.txt:183]().
*   **Sources**: Globbed recursively from `${JSXER_SOURCE_DIR}/cli/*.h`, `*.hpp`, `*.c`, `*.cpp` [CMakeLists.txt:173-181]().
*   **Link Libraries**: `jsxer-core`, `fmt::fmt`, `plog::plog`, `CLI11::CLI11` [CMakeLists.txt:185-189]().
*   **Properties**: Output name `jsxer`, output directory `${BIN_OUT_DIR}` [CMakeLists.txt:195-202]().

### Testing Targets
CTest is enabled (`enable_testing()`) to register individual unit test executables linking against `${JSXER_CORE_TARGET}` [CMakeLists.txt:204-229]():
*   `jsxer-test-array-expr` ("ArrayExpression") [CMakeLists.txt:211-214]()
*   `jsxer-test-obj-expr` ("ObjectExpression") [CMakeLists.txt:216-219]()
*   `jsxer-test-member-expr` ("MemberExpression") [CMakeLists.txt:221-224]()
*   `jsxer-test-for-stmt` ("ForStatement") [CMakeLists.txt:226-229]()

Sources: `[CMakeLists.txt:104-229]()`

---

# Page: Test Suite and Fixtures

# Test Suite and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/jsxer.h](include/jsxer.h)
- [tests/data/jsx/README.txt](tests/data/jsx/README.txt)
- [tests/data/jsx/array-expr.jsx](tests/data/jsx/array-expr.jsx)
- [tests/data/jsxbin/README.txt](tests/data/jsxbin/README.txt)
- [tests/data/jsxbin/array-expr.jsxbin](tests/data/jsxbin/array-expr.jsxbin)
- [tests/src/array-expr.cpp](tests/src/array-expr.cpp)
- [tests/src/common.h](tests/src/common.h)
- [tests/src/exp.cpp](tests/src/exp.cpp)
- [tests/src/for-stmt.cpp](tests/src/for-stmt.cpp)
- [tests/src/member-expr.cpp](tests/src/member-expr.cpp)
- [tests/src/n2s-formatting.cpp](tests/src/n2s-formatting.cpp)
- [tests/src/obj-expr.cpp](tests/src/obj-expr.cpp)

</details>



## Purpose and Scope
This page details the testing infrastructure of the `jsxer` codebase, located primarily under the `tests/` directory. The test suite is designed to validate the accuracy of the decompilation pipeline against known compiled ExtendScript binaries (`@JSXBIN@` literals) and original source snippets. It covers CTest executables (`array-expr`, `obj-expr`, `member-expr`, `for-stmt`, `exp`, `n2s-formatting`), the test helper header `tests/src/common.h`, and file-based fixtures stored under `tests/data/jsx/` and `tests/data/jsxbin/`.

---

## Test Helper Infrastructure (`tests/src/common.h`)

The testing framework provides a centralized helper namespace `jsxer::test` within `tests/src/common.h` [tests/src/common.h:1-22](). This helper wraps `jsxer::decompile_test` [include/jsxer.h:23]() to execute decompilation under testing parameters while formatting outputs for diagnostic inspection.

The `jsxer::test::decompile` function takes a compiled JSXBIN string, a reference to store the decompiled output, and an optional original source string [tests/src/common.h:8](). If the original source string is provided, it prints both the expected source and the generated output to `stdout` for manual or CI-driven log comparison [tests/src/common.h:11-18](). It returns the integer error code produced by `jsxer::decompile_test` [tests/src/common.h:9]().

```mermaid
graph TD
    A["Main Test Binary (e.g., n2s-formatting.cpp)"] -->|"calls"| B["jsxer::test::decompile(compiled, decompiled, source)"]
    B -->|"invokes"| C["jsxer::decompile_test(compiled, decompiled)"]
    B -->|"prints source/output"| D["stdout Logging"]
    C -->|"returns error code"| B
    
    sub: "Sources: [tests/src/common.h:1-22](), [include/jsxer.h:23]()"
```
Sources: [tests/src/common.h:1-22](), [include/jsxer.h:23]()

---

## CTest Executables and Test Cases (`tests/src/`)

The `tests/src/` directory contains several standalone CTest executables designed to test specific linguistic features of ExtendScript binaries. Each executable embeds a specific `@JSXBIN@` string literal representing a compiled construct, runs it through the decompiler API, and evaluates the resulting code.

### Array and Object Expressions (`array-expr.cpp`, `obj-expr.cpp`)
* **`tests/src/array-expr.cpp`**: Decompiles an array literal expression embedded as a JSXBIN string [tests/src/array-expr.cpp:1-14](), verifying proper element sequence reconstruction matching fixtures like `tests/data/jsx/array-expr.jsx` [tests/data/jsx/array-expr.jsx:1-1]().
* **`tests/src/obj-expr.cpp`**: Decompiles object literals and complex property structures, invoking `jsxer::decompile` directly from `include/jsxer.h` [tests/src/obj-expr.cpp:1-16]().

### Member Expressions and Loop Statements (`member-expr.cpp`, `for-stmt.cpp`)
* **`tests/src/member-expr.cpp`**: Validates deep member resolution chains, property accesses, and method invocations [tests/src/member-expr.cpp:1-16]().
* **`tests/src/for-stmt.cpp`**: Targets various loop constructs (`for`, `for...in`), checking loop header decoding, initialization expressions, and body indentation blocks [tests/src/for-stmt.cpp:1-17]().

### Generic Expressions and Formatting (`exp.cpp`, `n2s-formatting.cpp`)
* **`tests/src/exp.cpp`**: Serves as a fundamental smoke test for basic expression decompilation pipelines using version `v21` binaries [include/jsxer.h:17](), [tests/src/exp.cpp:1-14]().
* **`tests/src/n2s-formatting.cpp`**: Uses the `jsxer::test::decompile` helper to test number-to-string (`n2s`) formatting edge cases against an explicit source code template containing integers, floats, scientific notation, and extreme double precision values [tests/src/n2s-formatting.cpp:1-30]().

```mermaid
graph TD
    subgraph "Test Executables"
        AE["array-expr.cpp"]
        OE["obj-expr.cpp"]
        ME["member-expr.cpp"]
        FS["for-stmt.cpp"]
        EX["exp.cpp"]
        NF["n2s-formatting.cpp"]
    end

    NF -->|"uses helper"| CH["jsxer::test::decompile()"]
    AE -->|"calls"| DC["jsxer::decompile()"]
    OE -->|"calls"| DC
    ME -->|"calls"| DC
    FS -->|"calls"| DC
    EX -->|"calls"| DC

    DC -->|"implemented in"| CORE["jsxer-core library"]
    CH -->|"wraps"| DT["jsxer::decompile_test()"]

    sub: "Sources: [tests/src/common.h:1-22](), [tests/src/exp.cpp:1-14](), [tests/src/n2s-formatting.cpp:1-30](), [tests/src/for-stmt.cpp:1-17](), [tests/src/member-expr.cpp:1-16](), [tests/src/array-expr.cpp:1-14](), [tests/src/obj-expr.cpp:1-16]()"
```
Sources: [tests/src/common.h:1-22](), [tests/src/exp.cpp:1-14](), [tests/src/n2s-formatting.cpp:1-30](), [tests/src/for-stmt.cpp:1-17](), [tests/src/member-expr.cpp:1-16](), [tests/src/array-expr.cpp:1-14](), [tests/src/obj-expr.cpp:1-16]()

---

## Data Fixtures (`tests/data/`)

The `tests/data/` directory provides physical file storage for test assets and pre-compiled binaries:
* **`tests/data/jsx/`**: Stores raw ExtendScript `.jsx` source files (e.g., `array-expr.jsx`) which define the original expected script syntax [tests/data/jsx/README.txt:1-1](), [tests/data/jsx/array-expr.jsx:1-1]().
* **`tests/data/jsxbin/`**: Stores compiled `.jsxbin` binaries alongside their corresponding decompiled outputs [tests/data/jsxbin/README.txt:1-1](), [tests/data/jsxbin/array-expr.jsxbin:1-1]().

These fixtures support external validation utilities and automated test runners (such as `tools/test-runner.js`) by maintaining a clean separation between source templates, compiled binaries, and expected output criteria.

```mermaid
graph LR
    JSX["tests/data/jsx/array-expr.jsx"] -->|"compiled via tool"| BIN["tests/data/jsxbin/array-expr.jsxbin"]
    BIN -->|"read by test runner"| EXE["CTest Executables"]
    
    sub: "Sources: [tests/data/jsx/README.txt:1-1](), [tests/data/jsxbin/README.txt:1-1](), [tests/data/jsx/array-expr.jsx:1-1](), [tests/data/jsxbin/array-expr.jsxbin:1-1]()"
```
Sources: [tests/data/jsx/README.txt:1-1](), [tests/data/jsxbin/README.txt:1-1](), [tests/data/jsx/array-expr.jsx:1-1](), [tests/data/jsxbin/array-expr.jsxbin:1-1]()

---

# Page: JS Test Runner Tool

# JS Test Runner Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/test-runner.js/.gitignore](tools/test-runner.js/.gitignore)
- [tools/test-runner.js/LICENSE](tools/test-runner.js/LICENSE)
- [tools/test-runner.js/bin/cli.js](tools/test-runner.js/bin/cli.js)
- [tools/test-runner.js/package.json](tools/test-runner.js/package.json)
- [tools/test-runner.js/yarn.lock](tools/test-runner.js/yarn.lock)

</details>



The `tools/test-runner.js` package is a Node.js command-line interface wrapper around the third-party `jsxbin` package. Its primary purpose in the `jsxer` repository is to compile raw ExtendScript source fixtures (`.jsx`) into binary JSXBIN format (`.jsxbin`), which are subsequently used by the C++ test suite to validate the decompiler's parser and code generator pipelines.

Sources: `tools/test-runner.js/package.json:1-22`, `tools/test-runner.js/bin/cli.js:1-15`

## Package Configuration and Dependencies

The test runner tool is defined as a separate Node.js module named `@jsxer/test-runner.js`. It specifies a binary mapping that exposes a `compile` command pointing to the internal CLI script.

The package configuration defines its engine requirement (`node >=14`), the BSD-3-Clause license, and depends on the `jsxbin` package for script translation.

```json
{
  "name": "@jsxer/test-runner.js",
  "version": "0.1.0",
  "bin": {
    "compile": "bin/cli.js"
  },
  "dependencies": {
    "jsxbin": "^2.2.0"
  }
}
```

Sources: `tools/test-runner.js/package.json:1-22`

## CLI Implementation

The command-line executable located at `tools/test-runner.js/bin/cli.js` acts as an entry point for translating individual source files. It reads command-line arguments using `process.argv` and expects exactly two positional arguments corresponding to the input `.jsx` file path and the target output `.jsxbin` file path.

If fewer than four arguments are supplied (accounting for the `node` binary and script path entries in `argv`), the process logs an error message and terminates with an exit code of `1`. Otherwise, it invokes `convertScripts` from the internal `jsxbin` module.

```mermaid
graph TD
    subgraph "CLI Execution Flow"
        NodeProcess["Node.js Process"] --> ArgCheck{"args.length >= 4"}
        ArgCheck -- Yes --> Extract["Extract input and output paths"]
        Extract --> Convert["convertScripts([input], [output])"]
        ArgCheck -- No --> Error["Log error & exit(1)"]
    end
```
*Figure 1: Control flow of `bin/cli.js` argument validation and execution.*

Sources: `tools/test-runner.js/bin/cli.js:1-15`

## Compilation Pipeline Integration

The compilation utility bridges the gap between human-readable test authoring (writing `.jsx` fixtures) and binary test execution. 

```mermaid
graph TD
    subgraph "Natural Language to Code Mapping"
        JSL[".jsx Source Fixture"] --> CLI["tools/test-runner.js/bin/cli.js"]
        CLI --> Conv["jsxbin/src/convertScripts"]
        Conv --> BinOut[".jsxbin Binary Output"]
    end
```
*Figure 2: Mapping of test asset generation via `tools/test-runner.js`.*

Sources: `tools/test-runner.js/bin/cli.js:1-15`, `tools/test-runner.js/package.json:1-22`

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yaml](.github/workflows/build-release.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)

</details>



The CI/CD workflows for `jsxer` automate the validation of pull requests and the compilation, packaging, and publishing of cross-platform binary releases. These processes are defined using GitHub Actions workflows located in `.github/workflows/`.

---

## 1. Pull Request Test Automation

Continuous integration for pull requests ensures that all code changes compile and pass the test suite across multiple operating systems prior to merging into the `master` branch.

The test workflow is defined in `.github/workflows/run-tests.yaml` and is triggered on every pull request targeting `master` `[.github/workflows/run-tests.yaml:1-3]()`. It utilizes a matrix strategy to execute jobs across three runner environments `[.github/workflows/run-tests.yaml:10-14]`:
* `macos-latest` (ARM64 / Apple Silicon native environment)
* `macos-13` (Intel x86_64 environment, required to target x86 architectures)
* `windows-latest` (Windows x86_64 environment)

### Pipeline Steps

Each matrix job executes a uniform sequence of setup, build, and test steps `[.github/workflows/run-tests.yaml:16-32]`:
1. **Checkout Code**: Uses `actions/checkout@v3` to clone the repository `[.github/workflows/run-tests.yaml:17-18]`.
2. **Install CMake**: Sets up CMake version `3.26` via `jwlawson/actions-setup-cmake@v1.13.1` `[.github/workflows/run-tests.yaml:20-24]`.
3. **Configure CMake**: Invokes `cmake .` to generate build files `[.github/workflows/run-tests.yaml:25-26]`.
4. **Build Project**: Compiles the binaries in debug configuration using `cmake --build . --config debug` `[.github/workflows/run-tests.yaml:28-29]`.
5. **Run Tests**: Executes the test suite via `ctest` `[.github/workflows/run-tests.yaml:31-32]`.

Title: "Pull Request Testing Pipeline Architecture"
```mermaid
graph TD
    PR["Pull Request Event"] -->|Triggers| WF["Run Tests Workflow .github/workflows/run-tests.yaml"]
    WF --> Matrix["Matrix Strategy: run-tests job"]
    Matrix -->|macos-latest| MacArm["macOS Environment"]
    Matrix -->|macos-13| MacX86["macOS-13 x86 Environment"]
    Matrix -->|windows-latest| Win["Windows Environment"]
    MacArm --> Checkout1["actions/checkout@v3"]
    MacX86 --> Checkout2["actions/checkout@v3"]
    Win --> Checkout3["actions/checkout@v3"]
    Checkout1 --> SetupCMake["jwlawson/actions-setup-cmake@v1.13.1"]
    Checkout2 --> SetupCMake
    Checkout3 --> SetupCMake
    SetupCMake --> Config["cmake ."]
    Config --> Build["cmake --build . --config debug"]
    Build --> Test["ctest Execution"]
```

Sources: `[.github/workflows/run-tests.yaml:1-32]()`

---

## 2. Tagged Release Builds and Publishing

When a version tag matching the pattern `v*` is pushed to the repository, the release automation workflow is triggered `[.github/workflows/build-release.yaml:1-6]()`. This workflow builds release binaries for Windows, macOS (arm64), and macOS (x86), packages them into zip archives, and publishes them to GitHub Releases.

### Release Jobs Matrix

The workflow defines three distinct jobs running in parallel `[.github/workflows/build-release.yaml:8-112]`:
* `build-windows`: Runs on `windows-latest` `[.github/workflows/build-release.yaml:9-11]`.
* `build-macos-arm64`: Runs on `macos-latest` `[.github/workflows/build-release.yaml:49-51]`.
* `build-macos-x86`: Runs on `macos-13` `[.github/workflows/build-release.yaml:80-84]`.

### Windows Release Processing

The Windows build job requires specific post-build directory restructuring to flatten Visual Studio generator nested configuration output directories before archiving `[.github/workflows/build-release.yaml:28-35]`:
* Moves `lib-jsxer.dll` out of `bin/release/dll/Release/` to `bin/release/dll/`
* Moves `libjsxer.lib` out of `bin/release/static/Release/` to `bin/release/static/`
* Moves `jsxer.exe` out of `bin/release/Release/` to `bin/release/`

### Artifact Packaging and Publishing

Once built and organized, artifacts are compressed into version-specific `.zip` archives using `thedoctor0/zip-release@0.7.1` and attached to the GitHub Release via `softprops/action-gh-release@v1` `[.github/workflows/build-release.yaml:37-48, 68-78, 101-111]`.

| Job Identifier | Target Runner | Archive Filename Pattern | Publishing Action |
| :--- | :--- | :--- | :--- |
| `build-windows` | `windows-latest` | `jsxer-{version}-Windows.zip` | `softprops/action-gh-release@v1` |
| `build-macos-arm64` | `macos-latest` | `jsxer-{version}-macOS-arm64.zip` | `softprops/action-gh-release@v1` |
| `build-macos-x86` | `macos-13` | `jsxer-{version}-macOS-x86.zip` | `softprops/action-gh-release@v1` |

Title: "Release Build and Publishing Pipeline"
```mermaid
graph TD
    Tag["Tag Push v*"] -->|Triggers| ReleaseWF["Build for Release Workflow .github/workflows/build-release.yaml"]
    ReleaseWF --> WinJob["Job: build-windows windows-latest"]
    ReleaseWF --> MacArmJob["Job: build-macos-arm64 macos-latest"]
    ReleaseWF --> MacX86Job["Job: build-macos-x86 macos-13"]
    
    WinJob --> WinBuild["cmake --build . --config release"]
    WinBuild --> WinClean["Flatten Release Artifact Subfolders .github/workflows/build-release.yaml:28-35"]
    WinClean --> WinZip["thedoctor0/zip-release@0.7.1"]
    
    MacArmJob --> MacArmBuild["cmake --build . --config release"]
    MacArmBuild --> MacArmZip["thedoctor0/zip-release@0.7.1"]
    
    MacX86Job --> MacX86Build["cmake --build . --config release"]
    MacX86Build --> MacX86Zip["thedoctor0/zip-release@0.7.1"]
    
    WinZip --> GH["softprops/action-gh-release@v1"]
    MacArmZip --> GH
    MacX86Zip --> GH
```

Sources: `[.github/workflows/build-release.yaml:1-111]()`

---

# Page: Glossary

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