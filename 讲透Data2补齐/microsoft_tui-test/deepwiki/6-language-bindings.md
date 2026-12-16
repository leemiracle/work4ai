<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 6 Language Bindings · fetched 2026-11-22 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [bindings/js/README.md](bindings/js/README.md)
- [bindings/js/native/index.js](bindings/js/native/index.js)
- [bindings/python/README.md](bindings/python/README.md)
- [references/rust.md](references/rust.md)

</details>



The `tui-test` project provides cross-platform client libraries in JavaScript/TypeScript, Python, Go, and Rust. These language bindings wrap the native core engine via a shared typed C ABI (`tui-test-ffi`), exposing consistent API shapes for controlling, inspecting, and testing terminal sessions.

### Native Loading and Architecture Overview

Each language client relies on a native binding adapter that loads the compiled `tui-test-ffi` shared library (`.dylib`, `.so`, or `.dll`) for the current platform [bindings/js/README.md:13-14](), [bindings/python/README.md:13-14](). The client libraries manage memory boundaries, cross-language task handles, and ABI version validation [bindings/python/README.md:17](), [bindings/js/native/index.js:63-66]().

**Entity Mapping: Language Clients to Native Engine**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["UserTestScript"] --> N2["ClientSession"]
    end

    subgraph "CodeEntitySpace"
        N2 --> JS["TuiTestClass @microsoft/tui-test"]
        N2 --> PY["TuiTestClass tui_test"]
        N2 --> GO["ClientStruct bindings/go"]
        N2 --> RS["SessionStruct tui-test-rs"]
        
        JS --> KF["KoffiAdapter bindings/js/native/index.js"]
        PY --> CT["CtypesLoader bindings/python"]
        GO --> PG["PuregoLoader bindings/go"]
        RS --> EN["EngineRustCore crates/tui-test"]
        
        KF --> FFI["TuiTestFFI tui-test-ffi"]
        CT --> FFI
        PG --> FFI
        EN --> FFI
    end

    style N1 stroke-width:2px
    style FFI stroke-width:2px
```
**Sources:**
- `bindings/js/README.md:13-16`()
- `bindings/js/native/index.js:28-66`()
- `bindings/python/README.md:13-17`()

---

### JavaScript / TypeScript Bindings

The `@microsoft/tui-test` package provides an ESM-only TypeScript interface for Node.js, Bun, and Deno environments [bindings/js/README.md:11](). It uses Koffi to interface directly with the typed C ABI [bindings/js/README.md:14]().

- **Primary Class:** `TuiTest` [bindings/js/README.md:65]()
- **Runtime Target:** Node.js 20+ [bindings/js/README.md:11]()
- **Native Loader:** Koffi adapter loading platform binaries [bindings/js/README.md:13-14]()

For detailed documentation on the `TuiTest` class, Locator/Keyboard/Mouse APIs, and configuration options, see [JavaScript / TypeScript Bindings](#6.1).

**Entity Mapping: JavaScript Runtime to FFI**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        JS_API["TuiTest bindings/js"] --> JS_ADAPTER["createAdapter bindings/js/native/adapter.js"]
        JS_ADAPTER --> KOFFI["koffi.load bindings/js/native/index.js"]
        KOFFI --> SHARED["tui_test_ffi shared library"]
    end

    style JS_API stroke-width:2px
    style SHARED stroke-width:2px
```
**Sources:**
- `bindings/js/README.md:11-20`()
- `bindings/js/native/index.js:4-67`()

---

### Python Bindings

The `tui-test` Python package offers an `asyncio`-based client library designed for Python 3.8+ [bindings/python/README.md:11]() and test runners like `pytest`. It communicates with the native engine via generated `ctypes` bindings without requiring a custom Python extension module [bindings/python/README.md:13-14]().

- **Primary Class:** `TuiTest` [bindings/python/README.md:79]()
- **Build System:** Hatchling / `setuptools-rust` [bindings/python/README.md:29]()
- **Native Loader:** `ctypes` ABI verification and library loader [bindings/python/README.md:13-17]()

For detailed documentation on the async client, error handling, and `pytest` helpers, see [Python Bindings](#6.2).

**Sources:**
- `bindings/python/README.md:1-55`()

---

### Go Bindings

The Go bindings located under `bindings/go` provide a native client library wrapping the core engine [bindings/go/README.md:1]() (covered in child page #6.3). It utilizes `purego` to perform dynamic symbol loading without cgo dependencies, extracting embedded libraries and enforcing ABI compatibility checks.

For detailed documentation on the Go client, engine types, and library extraction, see [Go Bindings](#6.3).

**Sources:**
- `bindings/go/README.md:1-20`()

---

### Rust Library API

For Rust projects, `tui-test-rs` (`crates/tui-test`) can be consumed directly as a native dependency [references/rust.md:3-8](). It provides complete programmatic access to the terminal session, terminal backends, operational controls, and structured diagnostics [references/rust.md:24-37]().

- **Primary Type:** `Session` [references/rust.md:28]()
- **Core Abstractions:** `Locator`, `Operation`, `OpenOptions` [references/rust.md:30-33]()

For detailed usage guidelines and API references, see [Rust Library API](#6.4).

**Sources:**
- `references/rust.md:1-47`()

---

### Binding Test Suites

To ensure behavioral parity across all languages, the repository includes shared test suites that validate protocol conformance, integration behavior, and option handling across JavaScript, Python, and Go bindings.

For information on running these test suites and validating multi-language compatibility, see [Binding Test Suites](#6.5).

**Sources:**
- `SKILL.md:112-118`()

---

