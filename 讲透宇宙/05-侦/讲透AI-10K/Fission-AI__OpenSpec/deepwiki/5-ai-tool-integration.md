<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 5 AI Tool Integration · fetched 2026-11-19 -->

# AI Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs-lab/reference/supported-tools.md](docs-lab/reference/supported-tools.md)
- [src/core/command-generation/adapters/index.ts](src/core/command-generation/adapters/index.ts)
- [src/core/command-generation/registry.ts](src/core/command-generation/registry.ts)
- [src/core/config.ts](src/core/config.ts)
- [test/core/available-tools.test.ts](test/core/available-tools.test.ts)
- [test/core/command-generation/adapters.test.ts](test/core/command-generation/adapters.test.ts)
- [test/core/command-generation/registry.test.ts](test/core/command-generation/registry.test.ts)
- [test/core/init.test.ts](test/core/init.test.ts)
- [test/core/shared/tool-detection.test.ts](test/core/shared/tool-detection.test.ts)
- [test/core/update.test.ts](test/core/update.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how OpenSpec integrates with over 20 AI coding assistants using a lightweight, file-based approach. OpenSpec relies on auto-discovered Agent Skills and tool-specific command files without requiring plugins, servers, or API keys. 

As a parent page, this document introduces the core concepts and architecture of the integration system. For in-depth instructions, file formats, and extension guides, please refer to the child pages:
- [Supported Tools](#5.1) — List of supported AI tools, their tool IDs, directory paths, aliases, and detection logic.
- [Agent Skills System](#5.2) — The `SKILL.md` structure with YAML frontmatter, shared `.agents/skills` delivery, cross-editor compatibility, and skill generation.
- [Slash Commands and Workflows](#5.3) — Generation of `/opsx:` slash commands from workflow definitions and invocation patterns across tools.
- [Configuration Files](#5.4) — AI tool config file formats, managed content markers, and update preservation.
- [Command Adapter System](#5.5) — The `ToolCommandAdapter` interface, `CommandAdapterRegistry`, and the `getFilePath`/`formatFile` contract.
- [Extending Tool Support](#5.6) — Guidelines for adding new AI tool support including adapter creation, registry registration, and testing.
- [Command Reference Transformations](#5.7) — Tool-specific reference formatting rules like OpenCode hyphenated references and Pi prompt formats.

Sources: [src/core/config.ts:40-85](), [test/core/command-generation/registry.test.ts:72-96]()

---

## Architectural Overview

OpenSpec coordinates tool integration through configuration definitions (`AI_TOOLS`), command adapters (`CommandAdapterRegistry`), and project initialization or update commands (`InitCommand`, `UpdateCommand`).

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    NLTool[""User-Facing AI Assistant (e.g. Claude Code, Cursor)""]
  end

  subgraph "CodeEntitySpace"
    Config[""AI_TOOLS definition in src/core/config.ts""]
    Registry[""CommandAdapterRegistry in src/core/command-generation/registry.ts""]
    Adapter[""ToolCommandAdapter implementation (e.g. claudeAdapter)""]
    Init[""InitCommand / UpdateCommand in src/core/init.ts""]
  end

  NLTool --> Init
  Init --> Config
  Config --> Registry
  Registry --> Adapter
```
*Figure 1: Bridging natural language AI tool references to internal code entities.*

Sources: [src/core/config.ts:40-85](), [src/core/init.ts:63-106](), [src/core/command-generation/registry.ts:47-121]()

---

## Integration Sub-Topics

### Supported Tools
OpenSpec supports a wide variety of assistants by mapping tool identifiers to specific directory conventions (e.g., `.claude`, `.cursor`, `.amazonq`). Detection utilities automatically inspect the project workspace to discover available tools and apply appropriate configurations. For details, see [Supported Tools](#5.1).

Sources: [src/core/config.ts:102-130](), [test/core/available-tools.test.ts:28-76]()

### Agent Skills System
Workflows are delivered via Agent Skills (`SKILL.md` files with YAML frontmatter) shared across editors through a centralized `.agents/skills` directory, with symbolic links or direct files created for editors requiring tool-specific paths. For details, see [Agent Skills System](#5.2).

Sources: [src/core/config.ts:3-16](), [docs-lab/reference/supported-tools.md:9-38]()

### Slash Commands and Workflows
Workflows define high-level actions (`explore`, `propose`, `apply`, etc.) which are compiled into tool-native slash commands or prompts using specific invocation patterns. For details, see [Slash Commands and Workflows](#5.3).

Sources: [src/core/config.ts:3-16](), [test/core/command-generation/adapters.test.ts:47-90]()

### Configuration Files
Tool configurations manage how prompts and settings are read by the target assistant, employing managed content markers to allow safe updates without destroying user customizations. For details, see [Configuration Files](#5.4).

Sources: [src/core/config.ts:18-21]()

### Command Adapter System
To accommodate differing requirements across AI tools, OpenSpec implements a modular command adapter pattern. Each tool provides an adapter implementing the `ToolCommandAdapter` interface, registered centrally in `CommandAdapterRegistry`. For details, see [Command Adapter System](#5.5).

Sources: [src/core/command-generation/registry.ts:47-121](), [test/core/command-generation/registry.test.ts:5-70]()

### Extending Support
Adding support for a new AI coding assistant involves creating a new command adapter, registering it in the central registry, defining its skill directories, and writing verification tests. For details, see [Extending Tool Support](#5.6).

Sources: [src/core/command-generation/registry.ts:92-103](), [test/core/command-generation/adapters.test.ts:47-124]()

### Command Reference Transformations
Different editors interpret command syntax and references differently. OpenSpec handles these variations through dedicated reference transformations, such as hyphenated references for OpenCode or specialized prompt formatting for Pi. For details, see [Command Reference Transformations](#5.7).

Sources: [test/core/command-generation/adapters.test.ts:125-154]()

---

## Command Generation Pipeline

```mermaid
flowchart TD
  subgraph "CodeEntitySpace"
    GetCmd[""getCommandContents() in src/core/shared/skill-generation.ts""]
    Reg[""CommandAdapterRegistry.get(toolId)""]
    Path[""adapter.getFilePath(commandId)""]
    Format[""adapter.formatFile(content)""]
  end

  subgraph "OutputSpace"
    Disk[""Generated Tool Configuration Files on Disk""]
  end

  GetCmd --> Reg
  Reg --> Path
  Path --> Format
  Format --> Disk
```
*Figure 2: The command generation execution pipeline translating workflow definitions into files.*

Sources: [src/core/command-generation/registry.ts:96-121](), [test/core/command-generation/adapters.test.ts:47-90]()

---

