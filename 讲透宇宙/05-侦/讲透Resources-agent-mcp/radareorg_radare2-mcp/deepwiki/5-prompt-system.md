<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 5 Prompt System · fetched 2026-11-16 -->

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts.c](src/prompts.c)
- [src/prompts.h](src/prompts.h)

</details>



## Purpose and Scope

This document describes the prompt system in `r2mcp`, which enables AI clients to discover and retrieve pre-defined prompts for common reverse engineering tasks. The system loads prompts from `.r2ai.md` files, maintains them in a registry, and serves them via MCP protocol methods.

This is a parent page. For deep dives into specific areas, see the following child pages:
- [Prompt Architecture](#5.1) — Details on the `PromptSpec` structure and `.r2ai.md` file format.
- [Prompt Loading and Registry](#5.2) — How prompts are discovered from the filesystem and registered.
- [Template Rendering](#5.3) — The expansion system for arguments and conditional logic.
- [Available Prompts](#5.4) — Documentation of built-in prompts and their usage.

---

## System Overview

The prompt system provides a registry-based mechanism for managing reusable prompts. Prompts are defined in markdown files with YAML frontmatter, support argument-based template expansion, and are exposed to AI clients through JSON-RPC methods.

### Architecture Diagram

```mermaid
graph TB
    subgraph "File System Space"
        PDIR1["prompts/ (local)"]
        PDIR2["~/.config/r2ai/prompts/"]
        FILE1["*.r2ai.md"]
        FILE2["*.r2ai.md"]
        PDIR1 --> FILE1
        PDIR2 --> FILE2
    end
    
    subgraph "Code Entity Space (prompts.c)"
        INIT["prompts_registry_init()"]
        PARSE["parse_r2ai_md()"]
        SPEC_CONV["spec_from_prompt()"]
        
        INIT --> PARSE
        PARSE --> SPEC_CONV
    end
    
    subgraph "Registry (ServerState)"
        REG["PromptRegistry"]
        LIST["RList* lst"]
        SPECS["PromptSpec* entries"]
        
        REG --> LIST
        LIST --> SPECS
    end
    
    subgraph "MCP Interface"
        GET["prompts_get_json()"]
        LST_JSON["prompts_build_list_json()"]
    end
    
    FILE1 --> PARSE
    FILE2 --> PARSE
    SPEC_CONV --> SPECS
    GET --> SPECS
    LST_JSON --> LIST
```

**Sources:** [src/prompts.c:251-280](), [src/prompts.h:12-20]()

---

## Prompt Architecture

Prompts are internally represented by the `PromptSpec` structure [src/prompts.h:12-20](). This structure holds the prompt's identity, its expected arguments (`PromptArg`), and a function pointer to its `render` implementation.

On disk, prompts use the `.r2ai.md` format, which includes:
- **Frontmatter**: Metadata such as `description`, `args` (name, description, required status), and an optional `user_template`.
- **Content**: The core system prompt text.

For more details, see [Prompt Architecture](#5.1).

**Sources:** [src/prompts.c:120-138](), [src/prompts.h:6-20]()

---

## Prompt Loading and Registry

The `PromptRegistry` [src/prompts.c:247-249]() is the central store for all discovered prompts, managed within the `ServerState` [src/r2mcp.h:66]().

- **Discovery**: At startup, `prompts_registry_init` [src/prompts.c:251]() scans directories (typically `./prompts` and user config paths) for `.r2ai.md` files.
- **Parsing**: The `parse_r2ai_md` [src/prompts.c:209]() function slurps files and extracts frontmatter fields and the system content.
- **Storage**: Parsed prompts are converted into `PromptSpec` objects and appended to the registry's internal `RList`.

For more details, see [Prompt Loading and Registry](#5.2).

**Sources:** [src/prompts.c:209-245](), [src/prompts.c:251-285]()

---

## Template Rendering

The system supports dynamic prompt generation through a template expansion engine. When a client requests a prompt via `prompts/get`, the `render_loaded` [src/prompts.c:96]() function is invoked.

### Rendering Logic
1. **Variable Substitution**: Placeholders like `{arg_name}` are replaced with values from the client's `arguments` JSON object [src/prompts.c:74-82]().
2. **Conditional Logic**: Supports `{if arg}...{else}...{/if}` blocks to include or exclude text based on the presence of arguments [src/prompts.c:39-72]().
3. **Message Construction**: The system generates a JSON object containing a `messages` array, typically including a `system` role message and an optional `user` role message [src/prompts.c:102-113]().

For more details, see [Template Rendering](#5.3).

**Sources:** [src/prompts.c:35-94](), [src/prompts.c:96-118]()

---

## Available Prompts

`r2mcp` ships with built-in prompts designed for common reverse engineering tasks, such as function analysis, exploit primitive searching, and code explanation. These are exposed to the AI via the `prompts/list` MCP method, implemented by `prompts_build_list_json` [src/prompts.c:368]().

For a full reference of built-in prompts, see [Available Prompts](#5.4).

**Sources:** [src/prompts.c:368-430]()

---

## Data Structures Summary

| Structure | File | Description |
|-----------|------|-------------|
| `PromptSpec` | [src/prompts.h:12]() | Public definition of a prompt for the MCP registry. |
| `PromptArg` | [src/prompts.h:6]() | Definition of a single argument expected by a prompt. |
| `ParsedPrompt` | [src/prompts.c:12]() | Internal structure used during the parsing of `.r2ai.md` files. |
| `PromptRegistry` | [src/prompts.c:247]() | Container for the list of loaded `PromptSpec` objects. |

**Sources:** [src/prompts.h:6-20](), [src/prompts.c:12-18](), [src/prompts.c:247-249]()

---

