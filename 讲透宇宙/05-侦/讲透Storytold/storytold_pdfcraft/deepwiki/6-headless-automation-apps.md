<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 6 Headless Automation & Apps · fetched 2026-11-16 -->

# Headless Automation & Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/pdfcraft-cli/src/main.rs](apps/pdfcraft-cli/src/main.rs)
- [apps/pdfcraft-cli/tests/run_root.rs](apps/pdfcraft-cli/tests/run_root.rs)
- [apps/pdfcraft-cli/tests/text.rs](apps/pdfcraft-cli/tests/text.rs)
- [crates/automation/README.md](crates/automation/README.md)

</details>



## Purpose & Scope

This page provides a high-level overview of the non-GUI entrypoints in PdfCraft. These components allow agents, scripts, command-line users, and external clients to interact with the rendering, engine, and organizing layers without requiring an interactive egui window [crates/automation/README.md:1-6](), [apps/pdfcraft-cli/src/main.rs:1-19](). 

The headless architecture centers on `pdfcraft-automation`, which exposes a structured tool table over the core engine [crates/automation/README.md:1-3](). This table powers both the `pdfcraft-cli` runner and the opt-in Model Context Protocol (MCP) server [crates/automation/README.md:3-33](), [apps/pdfcraft-cli/src/main.rs:14-16]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Agent["AI Agent / User Script"]
        CLICommand["CLI Subcommand & Script File"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AutomationStruct["pdfcraft_automation::Automation"]
        ToolRegistry["pdfcraft_automation::tools() -> Vec<ToolDef>"]
        CliMain["apps/pdfcraft-cli/src/main.rs:main()"]
        McpServer["pdfcraft_automation::mcp::McpServer"]
    end

    Agent -->|"JSON-RPC / Stdio"| McpServer
    CLICommand -->|"Invocation"| CliMain
    CliMain -->|"Drives"| AutomationStruct
    McpServer -->|"Wraps"| AutomationStruct
    AutomationStruct -->|"Exposes"| ToolRegistry

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging agent interactions and command-line entrypoints to core automation structs.*
Sources: [crates/automation/README.md:1-16](), [apps/pdfcraft-cli/src/main.rs:44-79]()

---

## 6.1 Automation Tool Surface

The automation tool surface provides a uniform, JSON-serializable tool table over the PdfCraft engine [crates/automation/README.md:1-6](). Tools are defined as `ToolDef` entries containing schemas, descriptions, read-only/destructive hints, and mappings to underlying command registry IDs [crates/automation/README.md:14-22](). 

Path security and sandboxing are enforced centrally: when a root directory is configured via `Automation::with_root` or the CLI `--root` flag, all file system operations are strictly confined within that boundary [crates/automation/README.md:11](), [apps/pdfcraft-cli/src/main.rs:24-25](). Any attempts to escape via relative traversal or absolute paths outside the root are rejected uniformly [crates/automation/README.md:27]().

For detailed information on tool schemas, argument validation, command mappings, and path sandboxing, see [Automation Tool Surface](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ScriptCall["Step Execution / CLI Run"]
        SandboxCheck["Path Confinement Check"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AutomationCall["pdfcraft_automation::Automation::call"]
        PathResolver["pdfcraft_automation::Automation::write_output"]
        RunTest["apps/pdfcraft-cli/tests/run_root.rs"]
    end

    ScriptCall -->|"Calls"| AutomationCall
    AutomationCall -->|"Validates Path"| PathResolver
    PathResolver -->|"Tested by"| RunTest

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Execution flow and path confinement linking script commands to sandbox security code.*
Sources: [crates/automation/README.md:11-13]()

Sources: [crates/automation/README.md:1-40](), [apps/pdfcraft-cli/tests/run_root.rs:1-92]()

---

## 6.2 MCP Server

PdfCraft includes an opt-in Model Context Protocol (MCP) server that exposes document inspection tools, resources, and prompts over standard input and output [crates/automation/README.md:29-34](). It communicates using newline-delimited JSON-RPC 2.0 and remains inactive unless explicitly launched [crates/automation/README.md:15-31]().

Open documents are exposed read-only as MCP resources (such as JSON summaries, extracted text, and rendered page images at configurable DPI), allowing AI assistants to inspect document structures and inspect visual output securely [crates/automation/README.md:33]().

For detailed information on JSON-RPC method handlers, resource URI templates, and client configurations, see [MCP Server](#6.2).

Sources: [crates/automation/README.md:1-34]()

---

## 6.3 CLI and Application Binaries

The `pdfcraft-cli` binary provides direct command-line access to core operations such as document inspection, rendering, text extraction, editing, combination, splitting, and test validation harnesses [apps/pdfcraft-cli/src/main.rs:1-33](). It also acts as the runner for automation JSON scripts and the MCP server [apps/pdfcraft-cli/src/main.rs:14-16]().

In addition to the CLI, the repository builds desktop application binaries (`apps/pdfcraft`) and WebAssembly targets (`pdfcraft-web`), supporting multi-platform deployments from a shared engine stack.

For detailed information on CLI verbs, script execution options, and target packaging, see [CLI and Application Binaries](#6.3).

Sources: [apps/pdfcraft-cli/src/main.rs:1-79](), [apps/pdfcraft-cli/tests/text.rs:1-59]()

---

