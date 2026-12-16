<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [SKILL.md](SKILL.md)
- [assets/ppt-process.webp](assets/ppt-process.webp)
- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Help.cs](src/officecli/CommandBuilder.Help.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/Installer.cs](src/officecli/Core/Installer.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Core/SkillInstaller.cs](src/officecli/Core/SkillInstaller.cs)
- [src/officecli/Core/UpdateChecker.cs](src/officecli/Core/UpdateChecker.cs)
- [src/officecli/McpInstaller.cs](src/officecli/McpInstaller.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/Program.cs](src/officecli/Program.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)
- [src/officecli/officecli.csproj](src/officecli/officecli.csproj)

</details>



OfficeCLI is an open-source, single-binary command-line toolset engineered to enable seamless interaction with Microsoft Office documents (`.docx`, `.xlsx`, `.pptx`) without requiring installation of Microsoft Office or any external dependencies [src/officecli/officecli.csproj:13-16](), [README.md:1-13](). It empowers AI agents and developers to create, read, analyze, and modify Office files in a consistent, unified environment across Windows, macOS, and Linux [README.md:3-9](), [README.md:144-163]().

The tool is designed with an "AI-first" philosophy, providing high-fidelity HTML rendering so agents can visually inspect document layouts, alongside a structured command-line interface that replaces complex programming libraries with simple CLI verbs [README.md:3-9](), [README.md:144-163]().

Sources: [src/officecli/officecli.csproj:13-16](), [README.md:1-13]()

---

## Three-Layer Architecture

OfficeCLI’s architecture is structured around three distinct abstraction layers corresponding to different levels of Office document manipulation, allowing users and AI agents to select the precise level of control needed [SKILL.md:26-32]():

| Layer | Name | Description | Typical Commands |
| :--- | :--- | :--- | :--- |
| **L1** | **Read & Inspect** | High-level semantic views of content: text, outlines, stats, and formatting issues. | `view`, `get`, `query`, `validate` |
| **L2** | **DOM Operations** | Structured path-based manipulation of document elements (e.g., paragraphs, slides, cells). | `add`, `set`, `move`, `remove`, `batch` |
| **L3** | **Raw XML** | Direct XPath and part-based access to underlying OpenXML parts for granular control. | `raw`, `raw-set` |

OfficeCLI encourages using higher layers (L1 and L2) for most tasks, reserving L3 for specialized scenarios where no semantic API exists [SKILL.md:28-29]().

### Architecture Mapping: Natural Language to Code Entities

The following diagram bridges user-facing command inputs to the internal code entities managing document lifecycle and command execution.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["officecli_add_report.docx"]
        NL2["FileExtension_.pptx_.docx_.xlsx"]
        NL3["ElementPath_/body/p[1]"]
    end

    subgraph "CodeEntitySpace"
        CE1["Program.cs"]
        CE2["ResidentServer.cs"]
        CE3["IDocumentHandler.cs"]
        CE4["DocumentNode.cs"]
        CE5["CommandBuilder.cs"]
    end

    NL1 --> CE1
    CE1 --> CE5
    NL2 --> CE3
    CE5 -- "TryConnect" --> CE2
    CE2 -- "owns" --> CE3
    NL3 -- "resolves_to" --> CE4
    CE3 -- "manipulates" --> CE4
```
Sources: [src/officecli/Program.cs:45-101](), [src/officecli/ResidentServer.cs:14-22](), [src/officecli/CommandBuilder.cs:15-67]()

---

## Supported Formats

OfficeCLI includes first-class support for the three dominant OpenXML document types, each managed by a specialized handler implementing `IDocumentHandler` [README.md:173-177]():

*   **Word (`.docx`)**: Manages paragraphs, runs, tables, headers/footers, content controls (SDT), watermarks, table of contents (TOC), and Right-to-Left (RTL) cascading text layouts [README.md:176-177]().
*   **Excel (`.xlsx`)**: Supports cell manipulation, sheet management, conditional formatting, data validation, and a built-in evaluator for 350+ formulas [README.md:178-179]().
*   **PowerPoint (`.pptx`)**: Handles slides, shapes, animations, transitions, and an embedded rendering engine for generating interactive HTML/SVG previews [README.md:180-182]().

Sources: [README.md:173-177]()

---

## AI Integration and MCP Server

OfficeCLI is engineered as an AI-native interface, enabling Large Language Models (LLMs) to control Office documents programmatically through standardized protocols [README.md:3-5]().

1.  **Model Context Protocol (MCP) Server**: OfficeCLI runs as an MCP server via `officecli mcp`, providing a standardized JSON-RPC interface for agents in environments like Claude Desktop, Cursor, and VS Code [src/officecli/McpServer.cs:19-22](), [src/officecli/Program.cs:134-136]().
2.  **Skill System**: Bundled `SKILL.md` files provide AI agents with domain-specific instructions for workflows such as financial modeling, academic writing, and advanced Morph animations [SKILL.md:30-31](), [src/officecli/officecli.csproj:44-47]().
3.  **Resident Mode**: To maintain high throughput during multi-step AI editing sessions, OfficeCLI utilizes a `ResidentServer` background process to keep documents cached in memory, eliminating repetitive disk I/O overhead [src/officecli/ResidentServer.cs:14-28](), [SKILL.md:52-59]().

### AI Agent Workflow and Code Integration

This sequence diagram illustrates how tool calls flow from an AI agent through the MCP and Resident servers to the document handler implementation.

```mermaid
sequenceDiagram
    participant Agent as "AI_Agent"
    participant MCP as "McpServer.cs"
    participant Resident as "ResidentServer.cs"
    participant Handler as "IDocumentHandler"

    Agent->>MCP: "Call Tool (add chart)"
    MCP->>Resident: "Request Command via Named Pipe"
    Resident->>Handler: "Execute DOM Operation (ApplyBatchItems)"
    Handler-->>Resident: "Result (JSON/Success)"
    Resident-->>MCP: "Response Envelope (WrapEnvelope)"
    MCP-->>Agent: "Tool Result (data/warnings)"
```
Sources: [src/officecli/McpServer.cs:114-124](), [src/officecli/ResidentServer.cs:54-74](), [src/officecli/CommandBuilder.Batch.cs:50-99](), [src/officecli/Core/OutputFormatter.cs:165-181]()

---

## Documentation Roadmap

*   **[Getting Started](#1.1)** — Installation instructions, platform build targets, and first-run usage covering `install.sh`, `install.ps1`, the Python SDK, and the npm package [README.md:82-83]().
*   **[CLI Command Reference](#1.2)** — Complete reference for CLI verbs (`create`, `view`, `get`, `query`, `set`, `add`, `remove`, `move`, `swap`, `batch`, `open`, `close`, `save`, `watch`), including `CommandBuilder.cs` and the three-layer help system [SKILL.md:40-46](), [src/officecli/CommandBuilder.Batch.cs:18-31]().
*   **[MCP Server and AI Integration](#1.3)** — Detailed documentation on operating the Model Context Protocol server (`McpServer.cs`), client installation routines (`McpInstaller.cs`, `SkillInstaller.cs`), and the specialized skills library [src/officecli/McpServer.cs:19-22](), [src/officecli/McpInstaller.cs:1-10](), [src/officecli/officecli.csproj:44-47]().

Sources:
[src/officecli/officecli.csproj:1-58](), [SKILL.md:1-129](), [README.md:1-200](), [src/officecli/Program.cs:1-170](), [src/officecli/CommandBuilder.cs:1-115](), [src/officecli/ResidentServer.cs:1-135](), [src/officecli/McpServer.cs:1-136](), [src/officecli/CommandBuilder.Batch.cs:1-130](), [src/officecli/Core/OutputFormatter.cs:136-192]()

---

