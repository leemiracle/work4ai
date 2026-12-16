<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 7 Integrations · fetched 2026-11-16 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)

</details>



This page provides a high-level overview of how Kuna integrates with other systems, specifically focusing on its WebAssembly (WASM) front-end for web browsers and its plugin for Ghidra. These integrations allow Kuna to be used in diverse environments, from a standalone command-line tool to an interactive web application or a powerful Ghidra extension.

For detailed information on each integration, please refer to their respective child pages:
- [WebAssembly and Web UI](#7.1) — Covers the `kuna-wasm` crate, WASI shim, virtual filesystem, web UI components, testing, and deployment.
- [Ghidra Integration](#7.2) — Explains the `KunaDecompiler` extension, the remote provider protocol, and end-to-end testing with `ghidra_sim`.

## WebAssembly and Web UI

Kuna offers a fully client-side web decompiler that runs directly in a web browser using WebAssembly (WASM). This integration is powered by the `kuna-wasm` crate [decompiler/crates/kuna-wasm/src/lib.rs:1-30](), which compiles the core decompiler engine to `wasm32-wasip1` target. The web application leverages a pure-JavaScript WASI shim to provide a POSIX-like virtual filesystem, allowing the WASM module to read binary files and SLEIGH specifications without modification to the core engine [docs/web-integration.md:29-36]().

The web UI, located in `integrations/web/`, provides a rich interactive experience, including a landing page, a development visualization (`/dev-viz/`), and the main decompiler application (`/decompile/`) [integrations/web/README.md:9-11](). The decompiler application allows users to open ELF, PE, or Mach-O binaries, view decompiled code (C or Rust), assembly, bytes, and stack frames. It also supports renaming, retyping, notes, byte patching, and even collaborative editing sessions without a backend server [integrations/web/README.md:11-12, 40-45]().

The build process for the web front-end involves compiling the `kuna-wasm` crate, assembling static assets, and bundling SLEIGH specifications. The site is deployed to GitHub Pages, ensuring that the latest version is always accessible [integrations/web/README.md:63-65]().

For details, see [WebAssembly and Web UI](#7.1).

### WebAssembly Architecture Overview

The following diagram illustrates the high-level architecture of the WebAssembly integration.

```mermaid
graph TD
    User["User's Browser"] --> WebUI["Web UI (integrations/web/decompile/index.html)"]
    WebUI --> KunaWorkerClient["kuna-worker-client.js"]
    KunaWorkerClient --> WebWorker["Web Worker (kuna-worker.js)"]
    WebWorker --> WASI_Shim["@bjorn3/browser_wasi_shim"]
    WASI_Shim --> KunaWasm["kuna_wasm.wasm (decompiler/crates/kuna-wasm)"]
    KunaWasm --> VirtualFS["Virtual Filesystem (in-memory)"]
    VirtualFS --> BinaryFile["User-uploaded Binary"]
    VirtualFS --> SleighSpecs["SLEIGH Specs (specs/)"]

    subgraph BuildProcess
        direction LR
        RustToolchain["Rust Toolchain"] --> CompileWasm["cargo build --target wasm32-wasip1 -p kuna-wasm"]
        CompileWasm --> KunaWasm
        SleighCompiler["slacomp"] --> SleighSpecs
        WebAssets["integrations/web/assets/"] --> StaticSite["Static Site (integrations/web/dist/)"]
        KunaWasm --> StaticSite
        SleighSpecs --> StaticSite
    end

    StaticSite --> GitHubPages["GitHub Pages (kuna.noelo.org)"]
    GitHubPages --> User

    style KunaWasm fill:#f9f,stroke:#333,stroke-width:2px
    style SleighSpecs fill:#f9f,stroke:#333,stroke-width:2px
    style BinaryFile fill:#f9f,stroke:#333,stroke-width:2px
    style WASI_Shim fill:#f9f,stroke:#333,stroke-width:2px
    style KunaWorkerClient fill:#f9f,stroke:#333,stroke-width:2px
    style WebWorker fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [docs/web-integration.md:8-12, 29-36](), [integrations/web/README.md:11-12, 40-45](), [decompiler/crates/kuna-wasm/src/lib.rs:1-30](), [integrations/web/build.sh:38-39](), [integrations/web/kuna-web.js:10-12, 26-33](), [integrations/web/decompile/index.html:1-51]()

## Ghidra Integration

Kuna also provides an integration with Ghidra, allowing it to be used as an alternative decompiler within the Ghidra environment. This integration is handled by the `kuna-ghidra` crate [docs/agents.md:20](). The `KunaDecompiler` extension facilitates communication between Ghidra and the Kuna engine.

The integration relies on a remote provider protocol, enabling Ghidra to send decompilation requests to Kuna and receive results. To ensure the fidelity and correctness of this integration, end-to-end oracle tests, known as `ghidra_sim` tests, are used. These tests drive the full decompile-process wire protocol in-process against real vendored ELFs, comparing Kuna's output with expected results and monitoring quality metrics [integrations/web/test/parity.mjs:1-18](), [.github/workflows/tests.yml:136-149]().

For details, see [Ghidra Integration](#7.2).

### Ghidra Integration Overview

The following diagram illustrates the interaction between Ghidra and the Kuna decompiler.

```mermaid
graph TD
    GhidraGUI["Ghidra GUI"] --> GhidraDecompilerInterface["Ghidra Decompiler Interface"]
    GhidraDecompilerInterface --> KunaDecompilerExtension["KunaDecompiler Extension (kuna-ghidra)"]
    KunaDecompilerExtension --> RemoteProviderProtocol["Remote Provider Protocol"]
    RemoteProviderProtocol --> KunaEngine["Kuna Decompiler Engine (kuna-decomp)"]
    KunaEngine --> SleighSpecs["SLEIGH Specs (specs/)"]
    KunaEngine --> BinaryAnalysis["Binary Analysis (kuna-analysis)"]

    subgraph Testing
        direction LR
        GhidraSimTests["ghidra_sim E2E Oracle Tests"] --> RemoteProviderProtocol
        GhidraSimTests --> KunaEngine
    end

    style KunaEngine fill:#f9f,stroke:#333,stroke-width:2px
    style SleighSpecs fill:#f9f,stroke:#333,stroke-width:2px
    style BinaryAnalysis fill:#f9f,stroke:#333,stroke-width:2px
    style KunaDecompilerExtension fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [docs/agents.md:20](), [integrations/web/test/parity.mjs:1-18](), [.github/workflows/tests.yml:136-149]()

---

