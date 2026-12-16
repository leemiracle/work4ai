<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/cli/src/formatter.rs](crates/cli/src/formatter.rs)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/cli/src/main_tests.rs](crates/cli/src/main_tests.rs)
- [crates/cli/src/vue.rs](crates/cli/src/vue.rs)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/examples/scope_hoist_trace.rs](crates/core/examples/scope_hoist_trace.rs)
- [crates/core/src/driver.rs](crates/core/src/driver.rs)
- [crates/core/src/driver/diagnostics.rs](crates/core/src/driver/diagnostics.rs)
- [crates/core/src/driver/io.rs](crates/core/src/driver/io.rs)
- [crates/core/src/driver/single_file.rs](crates/core/src/driver/single_file.rs)
- [crates/core/src/driver/types.rs](crates/core/src/driver/types.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/rules/webpack_lazy_import.rs](crates/core/src/rules/webpack_lazy_import.rs)
- [crates/core/src/tdz_check.rs](crates/core/src/tdz_check.rs)
- [crates/formatter/Cargo.toml](crates/formatter/Cargo.toml)
- [crates/formatter/src/lib.rs](crates/formatter/src/lib.rs)
- [crates/wakaru/src/decompile.rs](crates/wakaru/src/decompile.rs)
- [crates/wakaru/src/output.rs](crates/wakaru/src/output.rs)
- [crates/wasm/Cargo.toml](crates/wasm/Cargo.toml)
- [crates/wasm/src/lib.rs](crates/wasm/src/lib.rs)
- [docs-site/content/docs/reference/cli.mdx](docs-site/content/docs/reference/cli.mdx)
- [docs/cli.md](docs/cli.md)
- [skills/wakaru/SKILL.md](skills/wakaru/SKILL.md)

</details>



This section outlines the primary Rust crates and packages comprising the Wakaru decompilation toolkit, covering the `wakaru-core` engine, command-line interface, public Rust API, WebAssembly bindings, and formatting infrastructure.

For detailed technical specifications and implementation details, refer to the respective child pages:
- Decompile Driver ([Decompile Driver](#2.1))
- CLI ([CLI](#2.2))
- Public API (`crates/wakaru`) and WASM Bindings ([Public API (crates/wakaru) and WASM Bindings](#2.3))
- Playground ([Playground](#2.4))

## Crate Layout and Architecture

Wakaru is organized as a Cargo workspace containing specialized crates that handle AST transformation, bundle unpacking, command-line interactions, code formatting, and web runtime bindings.

**Wakaru Workspace Crate Dependencies**

```mermaid
graph TB
    subgraph "Interfaces & Bindings"
        CLI["wakaru-cli\n(crates/cli)"]
        WASM["wakaru-wasm\n(crates/wasm)"]
        PUBAPI["wakaru\n(crates/wakaru)"]
    end
    
    subgraph "Core Engine & Support"
        CORE["wakaru-core\n(crates/core)"]
        FORMATTER["wakaru-formatter\n(crates/formatter)"]
    end
    
    CLI --> PUBAPI
    WASM --> PUBAPI
    PUBAPI --> CORE
    PUBAPI --> FORMATTER
    CLI --> FORMATTER
    WASM --> FORMATTER
```

Sources: [crates/core/src/lib.rs:1-36](), [crates/cli/src/main.rs:1-48](), [crates/wasm/src/lib.rs:1-8]()

## 2.1 Decompile Driver

The decompile driver (`wakaru-core::driver`) orchestrates the end-to-end transformation flow, including parsing, AST resolution, rule application, source-map handling, and diagnostics collection. It exposes functions like `decompile` and `decompile_owned`, along with options structures such as `DecompileOptions` and `DecompileOutput` [crates/core/src/driver.rs:1-42](), [crates/core/src/driver/single_file.rs:21-36]().

For details, see [Decompile Driver](#2.1).

Sources: [crates/core/src/driver.rs:1-42](), [crates/core/src/driver/single_file.rs:21-36]()

## 2.2 CLI

The command-line interface (`crates/cli`) provides user-facing execution flows, flag parsing (`--unpack`, `--level`, `--dce`, `--diagnostics`, `--vue-sfc`, `--provenance`, `--json`, and `--profile`), subcommands (`extract`, `bun`, `debug`), file discovery, formatter integration, and structured JSON reporting [crates/cli/src/main.rs:1-188]().

For details, see [CLI](#2.2).

Sources: [crates/cli/src/main.rs:1-188]()

## 2.3 Public API (`crates/wakaru`) and WASM Bindings

The root `wakaru` crate serves as the public programmatic Rust API surface for bundle unpacking, decompilation, and output types. Additionally, `crates/wasm` provides WebAssembly bindings that expose core decompilation and unpacking features to browser environments and web playground workers [crates/wasm/src/lib.rs:47-148]().

For details, see [Public API (crates/wakaru) and WASM Bindings](#2.3).

Sources: [crates/wasm/src/lib.rs:47-148]()

## 2.4 Playground

The web playground delivers a browser-based user interface backed by the compiled WASM modules, offering interactive bundle unpacking, live decompilation previews, shareable links, and inspection tools.

For details, see [Playground](#2.4).

Sources: [crates/wasm/src/lib.rs:47-148]()

---

