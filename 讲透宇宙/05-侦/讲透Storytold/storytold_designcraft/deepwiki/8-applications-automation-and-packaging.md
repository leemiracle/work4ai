<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 8 Applications, Automation and Packaging · fetched 2026-11-16 -->

# Applications, Automation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/designcraft-web/src/web.rs](apps/designcraft-web/src/web.rs)
- [apps/designcraft/Cargo.toml](apps/designcraft/Cargo.toml)
- [apps/designcraft/src/main.rs](apps/designcraft/src/main.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)

</details>



## Purpose and Scope
This page provides a high-level overview of the binary applications, automation interfaces, packaging scripts, and development workflows that support the DesignCraft desktop and web publishing system. DesignCraft provides an InDesign-parity publishing engine implemented in Rust, exposed via native desktop shells (`apps/designcraft`), a WebAssembly browser shell (`apps/designcraft-web`), and a command-line interface (`designcraft-cli`), supported by automation protocols like JSON-lines control servers and Model Context Protocol (MCP) servers.

For comprehensive technical details, see the child pages:
- [Desktop and Web Shells](#8.1)
- [CLI, Control Protocol and MCP](#8.2)
- [Packaging, CI and Assets](#8.3)
- [Testing and Contribution Workflow](#8.4)

Sources: `Cargo.toml` [Cargo.toml:1-5](), `apps/designcraft/src/main.rs` [apps/designcraft/src/main.rs:1-30]()

---

## 8.1 Desktop and Web Shells
The native desktop shell (`apps/designcraft`) manages the main execution loop via `eframe` and `winit`, implementing GPU backend fallback selection, error logging, and exit preservation. The `App` struct coordinates window states, frame counts, and platform-specific window events [apps/designcraft/src/main.rs:31-50](). On exit, `preserve_documents_on_exit` ensures dirty documents are saved or queued for recovery [apps/designcraft/src/main.rs:118-136]().

The web shell (`apps/designcraft-web`) compiles the core engine to WebAssembly, initializing a browser canvas (`designcraft_canvas`), monitoring WebGPU/WebGL device loss callbacks, and providing fallback graphics error dialogs.

```mermaid
graph TD
    subgraph NaturalLanguage["Application Shell Layer"]
        DesktopApp["Desktop App Main Loop"]
        WebShell["WASM Web Browser Shell"]
    end
    subgraph CodeEntitySpace["Code Entities"]
        App["App struct\napps/designcraft/src/main.rs:31"]
        DesignApp["DesignApp\ncrated/ui-egui"]
        GraphicsState["GraphicsState\napps/designcraft-web/src/web.rs:48"]
        WebShellRunner["WebShell\napps/designcraft-web/src/web.rs:79"]
    end
    DesktopApp --> App
    App --> DesignApp
    WebShell --> WebShellRunner
    WebShellRunner --> GraphicsState
```
*Figure 1: Desktop and Web Shell component mapping to code entities.*

For details, see [Desktop and Web Shells](#8.1).

Sources: `apps/designcraft/src/main.rs` [apps/designcraft/src/main.rs:31-136](), `apps/designcraft-web/src/web.rs` [apps/designcraft-web/src/web.rs:34-82]()

---

## 8.2 CLI, Control Protocol and MCP
Automation and headless interaction are driven by `designcraft-cli`, which hosts batch operations, document conversions, and performance harnesses. The desktop and CLI binaries expose a localhost JSON-lines control server protocol for external inspection and script execution (e.g., `ui.inspect`) [apps/designcraft/src/main.rs:3-8](). Furthermore, the `designcraft-mcp` crate implements a Model Context Protocol server, enabling AI agent automation and programmatic document manipulation.

```mermaid
graph TD
    subgraph NaturalLanguage["Automation Interfaces"]
        CLI["CLI Command Runner"]
        ControlServer["JSON-Lines Control Server"]
        MCPServer["MCP Tool Server for Agents"]
    end
    subgraph CodeEntitySpace["Engine Boundaries"]
        Session["Session\ndesigncraft_engine::Session"]
        CommandExec["Session::execute\ndesigncraft_engine"]
        MCPRegistry["designcraft-mcp\ncrates/mcp"]
    end
    CLI --> Session
    ControlServer --> CommandExec
    MCPServer --> MCPRegistry
    MCPRegistry --> Session
```
*Figure 2: Automation interfaces bridging to the core engine session.*

For details, see [CLI, Control Protocol and MCP](#8.2).

Sources: `apps/designcraft/src/main.rs` [apps/designcraft/src/main.rs:1-8](), `Cargo.toml` [Cargo.toml:1-40]()

---

## 8.3 Packaging, CI and Assets
Distribution across macOS, Windows, Linux, FreeBSD, and WebAssembly is managed via scripts in the `packaging/` directory and automated through GitHub Actions workflows. Binaries are bundled with required static assets including fonts, hyphenation dictionaries, icon sets, and ICC color profiles. Licensing, software bills of materials (SBOM), and third-party attribution are assembled during this phase.

For details, see [Packaging, CI and Assets](#8.3).

Sources: `Cargo.toml` [Cargo.toml:1-12]()

---

## 8.4 Testing and Contribution Workflow
DesignCraft enforces strict code quality and consistency across its workspace crates. Testing infrastructure includes unit tests, integration tests, golden/snapshot image comparisons (`egui_kittest`), and `xtask` parity checks. Contributor guidelines are documented in workspace policy files (`AGENTS.md`, `CLAUDE.md`), and compiler warnings/clippy lints are heavily enforced in `Cargo.toml`.

For details, see [Testing and Contribution Workflow](#8.4).

Sources: `Cargo.toml` [Cargo.toml:95-103]()

---

