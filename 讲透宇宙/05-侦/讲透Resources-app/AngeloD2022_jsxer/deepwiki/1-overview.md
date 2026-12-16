<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · page 1 Overview · fetched 2026-11-16 -->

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

