<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 3 Conversion & Installation Pipeline · fetched 2026-11-13 -->

# Conversion & Installation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)

</details>



The **agency-agents-zh** codebase employs a two-stage pipeline to transform high-level agent definitions into tool-specific configurations. While agents are authored as standard Markdown files with YAML frontmatter, they must be processed to meet the varying structural requirements of 14 different AI tools (e.g., Cursor, OpenClaw, Aider).

The pipeline consists of a **Conversion** phase, which generates intermediate artifacts in the `integrations/` directory, and an **Installation** phase, which deploys these artifacts to either global system paths or local project directories.

### Pipeline Architecture

The pipeline is designed to be idempotent and extensible. It bridges the "Natural Language Space" (where personas are defined) to the "Code Entity Space" (where tools consume them as rules, skills, or JSON manifests).

**Pipeline Flow: Natural Language to Code Entity**

```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        MD["Agent Markdown Files<br/>(e.g., engineering/security-engineer.md)"]
    end

    subgraph "Conversion Phase (scripts/convert.*)"
        CV["Converter Logic"]
        INT["integrations/ directory"]
    end

    subgraph "Code Entity Space (Deployment Targets)"
        GLB["Global Tools<br/>(~/.claude/agents/)"]
        PRJ["Project Tools<br/>(.cursor/rules/)"]
        AGG["Aggregated Files<br/>(CONVENTIONS.md)"]
    end

    MD -->|"get_field() / get_body()"| CV
    CV -->|"slugify_from_file()"| INT
    INT -->|"install.sh --tool"| GLB
    INT -->|"install.sh --tool"| PRJ
    INT -->|"Accumulation Pattern"| AGG
```
**Sources:** [scripts/convert.sh:1-27](), [scripts/install.sh:1-27](), [README.md:49-74]()

---

### Phase 1: Conversion (`convert.sh` / `convert.ps1`)

The conversion phase iterates through 17 departmental directories [scripts/convert.sh:49-52]() and parses the source Markdown. It uses helper functions to extract metadata and sanitize content for the target tool's schema.

| Operation | Description | Code Entity |
| :--- | :--- | :--- |
| **Field Extraction** | Extracts YAML frontmatter like `name`, `description`, and `color`. | `get_field()` [scripts/convert.sh:63-69]() |
| **Body Parsing** | Strips frontmatter to isolate the core agent instructions. | `get_body()` [scripts/convert.sh:72-74]() |
| **Slugification** | Converts filenames into tool-safe identifiers. | `slugify_from_file()` [scripts/convert.sh:78-80]() |
| **Color Mapping** | Translates named colors to Hex codes for specific UI tools. | `resolve_opencode_color()` [scripts/convert.sh:83-108]() |

For details on the Linux/macOS implementation, see [Bash Pipeline (convert.sh & install.sh)](#3.1). For Windows, see [PowerShell Pipeline (convert.ps1 & install.ps1)](#3.2).

---

### Phase 2: Installation (`install.sh` / `install.ps1`)

The installation phase detects the user's environment and moves the converted files to the appropriate locations. It supports three primary deployment patterns:

1.  **Direct Global Copy**: Tools like **Claude Code** and **GitHub Copilot** receive raw Markdown files in `~/.claude/agents/` or `~/.github/agents/` [scripts/install.sh:121-157]().
2.  **Project-Scoped Injection**: Tools like **Cursor** and **Trae** require rules to be placed within the active project's `.cursor/rules/` or `.trae/rules/` directories [scripts/install.sh:17-18]().
3.  **Complex Workspace Assembly**: **OpenClaw** requires splitting a single agent file into a tripartite structure: `SOUL.md`, `AGENTS.md`, and `IDENTITY.md` [scripts/convert.sh:229-280]().

**Installation Logic & Tool Detection**

```mermaid
graph LR
    SH["install.sh"]
    
    subgraph "Detection Logic"
        D1["detect_claude_code()"]
        D2["detect_cursor()"]
        D3["detect_openclaw()"]
    end

    subgraph "Target Entities"
        T1["~/.claude/agents/"]
        T2[".cursor/rules/*.mdc"]
        T3["~/.openclaw/agency-agents/"]
    end

    SH --> D1 -->|"cp *.md"| T1
    SH --> D2 -->|"cp integrations/cursor/*"| T2
    SH --> D3 -->|"mkdir & cp"| T3
```
**Sources:** [scripts/install.sh:66-79](), [scripts/install.sh:121-173](), [integrations/cursor/README.md:1-13]()

---

### Localization Pipeline (`sync-tw.sh`)

For the Traditional Chinese market, the pipeline includes a dedicated synchronization script, `scripts/sync-tw.sh`. This script uses `opencc` to perform a character conversion from Simplified to Traditional Chinese while applying specific terminology overrides (e.g., ensuring "智能體" is used consistently for "Agent") [scripts/sync-tw.sh:22-30]().

**Sources:** [scripts/sync-tw.sh:1-36](), [README.zh-TW.md:1-7]()

---

### Detailed Implementation Pages

For deep technical dives into the implementation of these pipelines, refer to the following child pages:

*   **[Bash Pipeline (convert.sh & install.sh)](#3.1)**: Detailed breakdown of the POSIX-compliant scripts, environment detection logic for 14 tools, and the regex-based content splitting used for OpenClaw.
*   **[PowerShell Pipeline (convert.ps1 & install.ps1)](#3.2)**: Detailed breakdown of the Windows-specific implementation, handling UTF-8 BOM requirements, and the aggregation patterns used for Aider and Windsurf.

---

