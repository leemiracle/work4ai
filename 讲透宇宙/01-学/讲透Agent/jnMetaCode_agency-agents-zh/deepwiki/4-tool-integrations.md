<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 4 Tool Integrations · fetched 2026-11-13 -->

# Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/README.md](integrations/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



This page provides a high-level overview of how the 193 AI agents in `agency-agents-zh` are integrated into various AI coding and productivity tools. The system supports 14 different integrations, ranging from simple Markdown copies to complex multi-file workspace transformations.

The integration pipeline generally follows a two-step process:
1.  **Conversion**: `scripts/convert.sh` transforms raw Markdown agents into tool-specific formats (e.g., `.mdc` for Cursor, `.json` for Kiro) [scripts/convert.sh:1-25]().
2.  **Installation**: `scripts/install.sh` detects the user's environment and deploys the converted files to the appropriate global or project-specific directories [scripts/install.sh:1-27]().

### Integration Ecosystem Overview

The following diagram maps the relationship between the central Agent Library and the various tool-specific deployment targets.

**Agent Deployment Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        A["Markdown Agent Library"]
        A1["engineering/*.md"]
        A2["marketing/*.md"]
        A3["... (18 Depts)"]
    end

    subgraph "Code Entity Space (Pipeline)"
        B["scripts/convert.sh"]
        C["scripts/install.sh"]
        D["integrations/"]
    end

    subgraph "Tool Integrations"
        E["Direct Copy (Claude/Copilot)"]
        F["Rules/MDC (Cursor/Trae)"]
        G["Aggregation (Aider/Windsurf)"]
        H["Skill-Based (Antigravity/Gemini)"]
        I["Workspace (OpenClaw)"]
    end

    A --> B
    B --> D
    D --> C
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```
Sources: [README.md:47-72](), [scripts/convert.sh:11-25](), [scripts/install.sh:11-27]()

---

### Direct Copy Integrations
**Supported Tools: Claude Code, GitHub Copilot**

These tools are the most straightforward. They consume the raw Markdown files from the agent library without requiring structural transformation. The `install.sh` script simply identifies the correct system directory and copies the files.

*   **Claude Code**: Files are moved to `~/.claude/agents/` [scripts/install.sh:121-137]().
*   **GitHub Copilot**: Files are moved to `~/.github/agents/` and `~/.copilot/agents/` [scripts/install.sh:139-157]().

For details, see [Direct Copy Integrations (Claude Code & GitHub Copilot)](#4.1).

---

### Rules-Based Integrations
**Supported Tools: Cursor, Trae, OpenCode**

Rules-based integrations wrap the agent content in tool-specific metadata headers (YAML frontmatter). This allows the IDE to provide "Smart Match" capabilities, where the tool automatically suggests an agent based on the files currently open in the editor.

*   **Cursor**: Uses `.mdc` files with `globs` and `alwaysApply` fields [scripts/convert.sh:185-205]().
*   **Trae**: Uses `.md` files in `.trae/rules/` [scripts/convert.sh:207-227]().
*   **OpenCode**: Maps internal color names to HEX codes for UI consistency [scripts/convert.sh:83-108]().

For details, see [Rules-Based Integrations (Cursor, Trae & OpenCode)](#4.2).

---

### Single-File Aggregation Integrations
**Supported Tools: Aider, Windsurf**

Instead of managing hundreds of individual files, these tools prefer a single, unified "conventions" file. The conversion script iterates through all 193 agents and concatenates them into one large document.

*   **Aider**: Generates `CONVENTIONS.md` [scripts/convert.sh:305-318]().
*   **Windsurf**: Generates `.windsurfrules` [scripts/convert.sh:320-333]().

For details, see [Single-File Aggregation Integrations (Aider & Windsurf)](#4.3).

---

### Skill-Based Integrations
**Supported Tools: Antigravity, Gemini CLI**

These integrations treat agents as "Skills" or "Extensions." They often require a specific directory structure where each agent has its own folder containing a `SKILL.md` file.

*   **Antigravity**: Each agent is prefixed with `agency-` to prevent namespace collisions [scripts/convert.sh:112-135]().
*   **Gemini CLI**: Includes a `gemini-extension.json` manifest to register the entire library as a single extension [scripts/convert.sh:137-157]().

For details, see [Skill-Based Integrations (Antigravity & Gemini CLI)](#4.4).

---

### OpenClaw Workspace Integration
**Supported Tool: OpenClaw**

OpenClaw is the most complex integration. It uses a "Workspace" pattern where a single agent is split into three distinct files based on content heuristics:
*   `SOUL.md`: Personality and communication style.
*   `AGENTS.md`: Technical capabilities and workflows.
*   `IDENTITY.md`: Metadata and brief description.

The `convert_openclaw` function uses a keyword-based splitter to decide which section of the original Markdown goes into which file [scripts/convert.sh:229-303]().

For details, see [OpenClaw Workspace Integration](#4.5).

---

### MCP Memory Integration
**Cross-Tool Enhancement**

The Model Context Protocol (MCP) Memory integration is not a standalone tool but a "power-up" that can be added to any agent. It provides a standardized toolset (`remember`, `recall`, `search`) that allows agents to maintain state across different chat sessions.

For details, see [MCP Memory Integration](#4.6).

---

### Integration Architecture Diagram

This diagram illustrates how the `convert.sh` script logic maps source Markdown entities to tool-specific output entities.

**Conversion Logic Mapping**
```mermaid
classDiagram
    class SourceAgent {
        +String name
        +String description
        +String color
        +String body
    }
    class ConverterScript {
        +get_field(field, file)
        +get_body(file)
        +slugify_from_file(file)
    }
    class CursorOutput {
        +File .mdc
        +YAML alwaysApply
    }
    class OpenClawOutput {
        +File SOUL.md
        +File AGENTS.md
        +File IDENTITY.md
    }
    class AiderOutput {
        +File CONVENTIONS.md
    }

    SourceAgent --> ConverterScript : input
    ConverterScript --> CursorOutput : convert_cursor()
    ConverterScript --> OpenClawOutput : convert_openclaw()
    ConverterScript --> AiderOutput : accumulate_aider()
```
Sources: [scripts/convert.sh:60-80](), [scripts/convert.sh:185-205](), [scripts/convert.sh:229-245](), [scripts/convert.sh:305-318]()

---

