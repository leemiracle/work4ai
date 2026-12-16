<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 8 Project, Bindings and Contributing · fetched 2026-11-12 -->

# Project, Bindings and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/new-issue-template.md
- BINDINGS.md
- CHANGELOG
- CONTRIBUTING.md
- CONVENTIONS.md
- FAQ.md
- HISTORY.md
- README.md
- ROADMAP.md
- examples/core/core_custom_frame_control.c
- examples/core/core_custom_frame_control.png
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
- tools/rlparser/rlparser.rc

</details>



This section provides an overview of the broader raylib project ecosystem. It covers the landscape of community-driven language bindings, contribution conventions and code guidelines, and the continuous integration and deployment pipelines that ensure cross-platform stability. 

As a parent page, this section introduces each sub-topic at a high level. For exhaustive technical details, refer to the child pages linked below.

---

## 8.1 Language Bindings

While raylib is implemented natively in C99 `[README.md:39]`, its simple API structure and clean header declarations have inspired a vast ecosystem of community-maintained wrappers and bindings spanning over 70 programming languages `[README.md:53]`. Bindings are cataloged in `BINDINGS.md`, which defines expectations for binding authors—such as maintaining parity with the latest raylib release and exposing the underlying C-style API alongside any high-level language idioms `[BINDINGS.md:5-20]`.

To assist binding authors in automatically generating and keeping wrappers up to date, raylib's API parser (`tools/rlparser.c`) reads public headers like `src/raylib.h` and emits structured data formats (JSON and XML). These outputs allow foreign function interfaces (FFIs) to programmatically generate structs, functions, and enums without manual synchronization.

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["src/raylib.h"]
    A --> B["tools/rlparser.c"]
    B --> C["Parsed JSON/XML Output"]
    C --> D["Community Bindings (BINDINGS.md)"]
    
    style sub5 fill:none,stroke:none
```
*Figure 8.1: API parsing pipeline connecting raylib headers to language bindings.*

For details, see [Language Bindings](#8.1).

Sources: `BINDINGS.md`, `README.md`

---

## 8.2 Contributing Guide

raylib relies heavily on community contributions, ranging from bug fixes and C implementations to documentation and platform ports `[CONTRIBUTING.md:5-12]`. Contribution guidelines are defined in `CONTRIBUTING.md` and code formatting rules are detailed in `CONVENTIONS.md`. The project adheres to PascalCase/camelCase naming conventions for functions and types rather than traditional C Hungarian notation, emphasizing readability for students and prototyping `[CONTRIBUTING.md:34-39]`, `[CONVENTIONS.md:5-26]`.

Project direction, feature wishlists, and milestone tracking are maintained in `ROADMAP.md` (e.g., plans for upcoming releases and software rendering targets) `[ROADMAP.md:1-31]`. Historical changes and bug fixes are logged in `CHANGELOG` `[CHANGELOG:1-49]`. Contributors are encouraged to open small, focused pull requests and verify changes across available platforms before submission `[CONTRIBUTING.md:59-64]`.

For details, see [Contributing Guide](#8.2).

Sources: `CONTRIBUTING.md`, `CONVENTIONS.md`, `ROADMAP.md`, `CHANGELOG`

---

## 8.3 Continuous Integration

To maintain cross-platform integrity across desktop, mobile, and web targets, raylib utilizes an extensive suite of automated GitHub Actions pipelines located in `.github/workflows/` `[README.md:26-34]`. These workflows automatically build the core library and example collections on Windows (`build_windows.yml`), Linux (`build_linux.yml`), macOS (`build_macos.yml`), WebAssembly (`build_webassembly.yml`), and CMake configurations (`build_cmake.yml`) `[README.md:26-31]`.

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> E[".github/workflows/build_windows.yml"]
    sub6 --> F[".github/workflows/build_linux.yml"]
    sub6 --> G[".github/workflows/build_webassembly.yml"]
    sub6 --> H["tools/rexm/rexm.c"]
    
    E --> I["Artifact Validation"]
    F --> I
    G --> I
    H --> J["Automated Example Testing & Web Deployment"]
    
    style sub6 fill:none,stroke:none
```
*Figure 8.2: CI workflows and the rexm examples manager automation pipeline.*

Additionally, developer tools like the examples manager (`tools/rexm/rexm.c`) automate collection validation (`rlExampleValidationStatus`), example building, and web deployment staging for `raylib.com` `[tools/rexm/rexm.c:110-127]`, `[tools/rexm/README.md:47-64]`.

For details, see [Continuous Integration](#8.3).

Sources: `README.md`, `tools/rexm/rexm.c`, `tools/rexm/README.md`

---

