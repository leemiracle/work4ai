<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 5 Front-ends and Bindings · fetched 2026-11-16 -->

# Front-ends and Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/README.md](crates/README.md)
- [crates/minusone-cli/Cargo.toml](crates/minusone-cli/Cargo.toml)
- [crates/minusone-cli/src/cli.rs](crates/minusone-cli/src/cli.rs)
- [crates/minusone-cli/src/main.rs](crates/minusone-cli/src/main.rs)

</details>



This page provides an overview of the consumer crates and bindings that expose the `minusone` core deobfuscation engine to external environments, including the command-line interface, browser/WASM environments, and Python workflows [crates/README.md:1-6](). 

The ecosystem provides three primary front-end packages located under the `crates/` directory:
- `minusone-cli`: A robust command-line utility for parsing files or base64 inputs, selecting languages, managing rules, and generating step traces [crates/README.md:1-4]().
- `minusonejs`: WebAssembly (WASM) bindings exposing core functions for browser integration and npm packaging [crates/README.md:1-5]().
- `pyminusone`: PyO3-based Python bindings allowing Python scripts to invoke deobfuscation pipelines [crates/README.md:1-6]().

```mermaid
graph TD
    sub-graph-frontends["Front-ends and Bindings Layer"]
        CLI["minusone-cli\ncrates/minusone-cli/src/main.rs"]
        WASM["minusonejs\ncrates/README.md"]
        PY["pyminusone\ncrates/README.md"]
    end

    Core["minusone Core Engine\ncore/"]

    CLI --> Core
    WASM --> Core
    PY --> Core

    style CLI fill:none,stroke:#000,stroke-width:1px
    style WASM fill:none,stroke:#000,stroke-width:1px
    style PY fill:none,stroke:#000,stroke-width:1px
    style Core fill:none,stroke:#000,stroke-width:1px
```
*Sources: [crates/README.md:1-6](), [crates/minusone-cli/src/main.rs:1-24]*

---

## 5.1. minusone-cli

The `minusone-cli` crate provides the primary command-line interface for the deobfuscator [crates/README.md:1-4](). Built using `clap`, it handles argument parsing, language detection (`Language::Powershell`, `Language::Javascript`), file reading, and flexible base64 input decoding with UTF-8 or UTF-16LE transformations [crates/minusone-cli/src/cli.rs:6-10](), [crates/minusone-cli/src/main.rs:27-151]().

For details on CLI arguments, language selection, base64/UTF-16 handling, custom rule application, and stepping output configurations, see [minusone-cli](#5.1).

*Sources: [crates/minusone-cli/src/cli.rs:1-122](), [crates/minusone-cli/src/main.rs:27-151]*

---

## 5.2. Step Tracing and HTML Trace Viewer

When execution stepping is requested via the CLI (`--step`), `minusone` records transformation metrics and intermediate states [crates/minusone-cli/src/cli.rs:106-120](). The `trace_view.rs` module and embedded HTML templates process these step structures into interactive visual representations [crates/minusone-cli/src/main.rs:6]().

For details on step tracing mechanisms, `steps_template.html`, and JSON/HTML export formats, see [Step Tracing and HTML Trace Viewer](#5.2).

*Sources: [crates/minusone-cli/src/main.rs:6](), [crates/minusone-cli/src/cli.rs:106-120]*

---

## 5.3. WASM / npm Bindings (minusonejs)

The `minusonejs` crate builds WebAssembly and JavaScript bindings that allow the deobfuscation engine to execute inside browsers or Node.js runtimes [crates/README.md:1-5](). It defines a WIT interface and packaging harness for npm distribution.

For details on the `minusonejs` library layout, WIT interfaces, and browser test harnesses, see [WASM / npm Bindings (minusonejs)](#5.3).

*Sources: [crates/README.md:1-5]*

---

## 5.4. Python Bindings (pyminusone)

The `pyminusone` crate implements Python bindings using PyO3, enabling direct calls from Python applications [crates/README.md:1-6](). It is built via `maturin` and `just`, utilizing a strict `uv` lockfile and automated CI workflows.

For details on PyO3 integration, build pipelines, usage examples, and CI configurations, see [Python Bindings (pyminusone)](#5.4).

*Sources: [crates/README.md:1-6]*

---

