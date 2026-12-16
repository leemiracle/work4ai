<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 3 Skill Architecture · fetched 2026-11-19 -->

# Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of Claude Skills architecture, including the file structure, discovery mechanism, execution model, and composition patterns. It explains how Claude efficiently manages hundreds of skills while maintaining low token overhead and enabling automatic skill coordination.

For hands-on skill creation instructions, see [Creating Skills](#4). For specific file format specifications, see [SKILL.md Specification](#9.1).

## Core Architecture Overview

Claude Skills implement a **progressive disclosure architecture** [README.md:21-21]() that separates skill discovery from skill execution. This enables Claude to maintain awareness of hundreds of skills while consuming minimal context tokens.

### System to Code Mapping: Discovery and Execution
The following diagram bridges the high-level system phases with the specific file entities and data structures used in the codebase.

```mermaid
graph TB
    subgraph "Code Entity Space (File System)" [Code Entity Space]
        SkillFolder["skill-directory/"]
        SKILLmd["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
        
        SkillFolder --> SKILLmd
        SkillFolder --> ScriptsDir
        SkillFolder --> ResourcesDir
        
        SKILLmd --> Frontmatter["YAML Frontmatter<br/>name: string<br/>description: string"]
        SKILLmd --> Instructions["Markdown Content<br/># Usage<br/># Examples"]
        
        ScriptsDir --> PythonScript["*.py"]
        ScriptsDir --> JSScript["*.js"]
    end
    
    subgraph "Natural Language Space (Claude's Context)" [Natural Language Space]
        MetadataLoading["Metadata loading<br/>(~100 tokens)"]
        FullInstructions["Full instructions<br/>(<5k tokens)"]
        BundledResources["Bundled resources<br/>(On-demand)"]
    end
    
    Frontmatter -.->| "Scanned by" | MetadataLoading
    Instructions -.->| "Loaded by" | FullInstructions
    ScriptsDir -.->| "Executed by" | BundledResources
    ResourcesDir -.->| "Read by" | BundledResources

    subgraph "Platform Interfaces" [Platform Interfaces]
        Web["Settings > Capabilities"]
        CLI["/plugin add"]
        API["/v1/skills"]
    end

    MetadataLoading --> Web
    MetadataLoading --> CLI
    MetadataLoading --> API
```

**Diagram: Mapping System Concepts to Code Entities**

The architecture separates skill metadata (frontmatter) from skill content (instructions and scripts). During discovery, Claude scans only the frontmatter of all available skills, consuming approximately 30-50 tokens per skill [README.md:23-23](). When a skill becomes relevant to a task, Claude loads the full content and executes any necessary scripts.

**Sources:** [README.md:15-27](), [README.md:31-57](), [README.md:149-177]()

## Skill File Structure

Each skill resides in a dedicated directory with a standardized structure. This structure is recognized by the Claude Code CLI via the `/plugin add` command [README.md:44-46]() and the web interface's custom skill uploader [README.md:31-35]().

```
skill-name/
├── SKILL.md          # Required: frontmatter + instructions
├── scripts/          # Optional: executable scripts (Python, JS, etc.)
└── resources/        # Optional: supporting files (templates, assets)
```

### The SKILL.md Contract
The `SKILL.md` file serves as the primary interface between the skill developer and Claude's reasoning engine.

| Component | Code Location | Role |
|-----------|---------------|------|
| **Frontmatter** | `SKILL.md` (top YAML) | Defines `name` and `description` for the discovery index [README.md:23-23](). |
| **Instructions** | `SKILL.md` (Markdown) | Provides the "Expertise" Claude adopts when the skill is active [README.md:17-17](). |
| **Scripts** | `scripts/` directory | Contains the "Tools" Claude uses to perform programmatic actions [README.md:25-25](). |

For details, see [Skill Structure](#3.1).

**Sources:** [README.md:15-18](), [README.md:21-27](), [README.md:44-46]()

## Discovery and Execution Flow

The discovery mechanism operates in two distinct phases to optimize for token efficiency.

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Index["Skill Index<br/>(Frontmatter Cache)"]
    participant Files["SKILL.md<br/>(Full Content)"]
    participant Env["Execution Env<br/>(scripts/)"]

    Note over Claude,Index: Phase 1: Discovery (Lazy)
    Claude->>Files: Scan YAML frontmatter
    Files-->>Claude: name + description
    Claude->>Index: Update index (~30-50 tokens/skill)
    
    Note over User,Env: Phase 2: Execution (On-demand)
    User->>Claude: "Create a branded PDF report"
    Claude->>Index: Query relevance
    Index-->>Claude: Match: 'pdf', 'brand-guidelines'
    
    Claude->>Files: Load full instructions
    Files-->>Claude: Markdown content
    
    Claude->>Env: Execute python/js scripts
    Env-->>Claude: Script output
    Claude-->>User: Final Result
```

**Diagram: Discovery to Execution Sequence**

1.  **Metadata Loading**: Claude identifies relevant matches by scanning available Skills [README.md:23-23]().
2.  **Full Instructions**: Load only when Claude determines the Skill applies to the current context [README.md:24-24]().
3.  **Bundled Resources**: Executable code in `scripts/` loads only as needed [README.md:25-25]().

For details, see [Discovery and Execution Flow](#3.2).

**Sources:** [README.md:21-27](), [README.md:149-177]()

## Token Efficiency and Composability

The architecture is designed for **Portability** and **Composability**. Because skills are self-contained folders, they can be shared across the Claude.ai Web Interface, Claude Code CLI, and the Claude API [README.md:29-50]().

### Multi-Skill Composition
Claude can activate multiple skills simultaneously if a task requires them. For example, a request to "generate a branded Excel report" might trigger:
*   `xlsx` skill for spreadsheet manipulation [README.md:68-68]().
*   `brand-guidelines` skill for visual styling [README.md:85-85]().

### Efficiency Metrics
| Level | Data Loaded | Token Footprint |
|-------|-------------|-----------------|
| **Idle** | None | 0 tokens |
| **Discovery** | `name` + `description` | ~30-50 tokens per skill [README.md:23-23]() |
| **Active** | Full `SKILL.md` | <5,000 tokens [README.md:24-24]() |

For details, see [Token Efficiency and Composability](#3.3).

**Sources:** [README.md:21-27](), [README.md:61-91]()

## Child Pages

- [Skill Structure](#3.1) — Detailed documentation of the folder structure: `SKILL.md` (frontmatter + instructions), `scripts/` directory, and `resources/` directory.
- [Discovery and Execution Flow](#3.2) — Explain how Claude discovers skills through frontmatter scanning, determines relevance, loads full content, and executes scripts.
- [Token Efficiency and Composability](#3.3) — Document the lazy-loading mechanism, multi-skill composition patterns, and portability across Claude interfaces.

---

