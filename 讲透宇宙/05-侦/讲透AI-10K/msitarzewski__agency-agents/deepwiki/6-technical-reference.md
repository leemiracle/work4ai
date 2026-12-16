<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 6 Technical Reference · fetched 2026-11-19 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)

</details>



This page provides technical documentation for developers working with The Agency's conversion and validation infrastructure. It covers the internal architecture of the transformation pipeline, validation system, and format specifications at a code level.

For step-by-step installation instructions, see [Getting Started](#2). For detailed format specifications and tool-specific configuration, see [Conversion Pipeline](#6.1), [Format Specifications](#6.2), and [Tool-Specific Configuration](#6.3). For contributing new agents, see [Development & Contributing](#5).

## System Architecture

The Agency implements a **single-source, multi-target** architecture where agent definitions in Markdown + YAML frontmatter are transformed into 11+ different formats through a conversion pipeline. The system enforces quality gates via linting before allowing changes into the repository.

```mermaid
graph TB
    subgraph "Source Layer"
        AGENT_DIRS["AGENT_DIRS array<br/>15 category directories"]
        MD_FILES["*.md files<br/>YAML frontmatter + body"]
    end
    
    subgraph "Validation Layer"
        LINT["lint-agents.sh"]
        GH_ACTION[".github/workflows/lint-agents.yml"]
        REQUIRED_FM["REQUIRED_FRONTMATTER<br/>name, description, color"]
        RECOMMENDED["RECOMMENDED_SECTIONS<br/>Identity, Core Mission, Critical Rules"]
    end
    
    subgraph "Transformation Layer"
        CONVERT["convert.sh"]
        GET_FIELD["get_field()"]
        GET_BODY["get_body()"]
        SLUGIFY["slugify()"]
    end
    
    subgraph "Format Converters"
        CONV_AG["convert_antigravity()"]
        CONV_GEM["convert_gemini_cli()"]
        CONV_OC["convert_opencode()"]
        CONV_CURS["convert_cursor()"]
        CONV_OCLAW["convert_openclaw()"]
        CONV_QWEN["convert_qwen()"]
        CONV_KIMI["convert_kimi()"]
        ACC_AIDER["accumulate_aider()"]
        ACC_WIND["accumulate_windsurf()"]
    end
    
    subgraph "Output Layer"
        OUT_DIR["integrations/ directory"]
        TOOL_DIRS["antigravity/, gemini-cli/, opencode/<br/>cursor/, openclaw/, qwen/, kimi/<br/>aider/, windsurf/"]
    end
    
    AGENT_DIRS --> MD_FILES
    MD_FILES --> LINT
    LINT --> REQUIRED_FM
    LINT --> RECOMMENDED
    GH_ACTION --> LINT
    
    MD_FILES --> CONVERT
    CONVERT --> GET_FIELD
    CONVERT --> GET_BODY
    CONVERT --> SLUGIFY
    
    CONVERT --> CONV_AG
    CONVERT --> CONV_GEM
    CONVERT --> CONV_OC
    CONVERT --> CONV_CURS
    CONVERT --> CONV_OCLAW
    CONVERT --> CONV_QWEN
    CONVERT --> CONV_KIMI
    CONVERT --> ACC_AIDER
    CONVERT --> ACC_WIND
    
    CONV_AG --> OUT_DIR
    CONV_GEM --> OUT_DIR
    CONV_OC --> OUT_DIR
    CONV_CURS --> OUT_DIR
    CONV_OCLAW --> OUT_DIR
    CONV_QWEN --> OUT_DIR
    CONV_KIMI --> OUT_DIR
    ACC_AIDER --> OUT_DIR
    ACC_WIND --> OUT_DIR
    
    OUT_DIR --> TOOL_DIRS
```

**Sources:** [scripts/convert.sh:1-532](), [scripts/install.sh:104-110](), [scripts/lint-agents.sh:1-116]()

## Core Data Structures

### Agent Directory Registry

The `AGENT_DIRS` array defines the canonical list of agent category directories. This array is used consistently across all scripts to discover agent files.

```bash
AGENT_DIRS=(
  academic design engineering finance game-development marketing paid-media product project-management
  sales spatial-computing specialized strategy support testing
)
```

**Sources:** [scripts/convert.sh:64-67](), [scripts/install.sh:107-110]()

### Frontmatter Schema

Agent files use YAML frontmatter with the following structure:

| Field | Required | Type | Purpose |
|-------|----------|------|---------|
| `name` | Yes | String | Agent display name |
| `description` | Yes | String | Brief agent summary |
| `color` | Yes | String/Hex | Visual identifier (color name or `#RRGGBB`) |
| `emoji` | No | String | Visual icon (used by OpenClaw) |
| `vibe` | No | String | Personality summary (used by OpenClaw) |
| `tools` | No | String | Tool list (used by Qwen) |

The validation layer enforces required fields via `REQUIRED_FRONTMATTER` and recommends sections via `RECOMMENDED_SECTIONS`.

**Sources:** [scripts/convert.sh:85-105](), [scripts/lint-agents.sh:27-28]()

## Frontmatter Extraction Pipeline

The conversion system uses AWK-based parsers to extract metadata and content from agent files.

```mermaid
graph LR
    MD_FILE["agent.md"]
    
    subgraph "Extraction Functions"
        GET_FIELD_FUNC["get_field(field, file)<br/>AWK pattern: /^field: /"]
        GET_BODY_FUNC["get_body(file)<br/>AWK: fm>=2"]
        SLUGIFY_FUNC["slugify(name)<br/>tr + sed pipeline"]
    end
    
    subgraph "Extracted Data"
        NAME["name variable"]
        DESC["description variable"]
        COLOR["color variable"]
        EMOJI["emoji variable"]
        VIBE["vibe variable"]
        TOOLS["tools variable"]
        BODY["body variable"]
        SLUG["slug variable"]
    end
    
    MD_FILE --> GET_FIELD_FUNC
    GET_FIELD_FUNC --> NAME
    GET_FIELD_FUNC --> DESC
    GET_FIELD_FUNC --> COLOR
    GET_FIELD_FUNC --> EMOJI
    GET_FIELD_FUNC --> VIBE
    GET_FIELD_FUNC --> TOOLS
    
    MD_FILE --> GET_BODY_FUNC
    GET_BODY_FUNC --> BODY
    
    NAME --> SLUGIFY_FUNC
    SLUGIFY_FUNC --> SLUG
```

**Sources:** [scripts/convert.sh:87-105]()

### `get_field()` Function

Extracts a single YAML frontmatter field using AWK pattern matching:

```bash
get_field() {
  local field="$1" file="$2"
  awk -v f="$field" '
    /^---$/ { fm++; next }
    fm == 1 && $0 ~ "^" f ": " { sub("^" f ": ", ""); print; exit }
  ' "$file"
}
```

**Logic:** Tracks frontmatter blocks with counter `fm`. When `fm == 1` (inside first block) and line matches `^field: `, removes prefix and prints value.

**Sources:** [scripts/convert.sh:87-93]()

### `get_body()` Function

Strips frontmatter and returns only the body content:

```bash
get_body() {
  awk 'BEGIN{fm=0} /^---$/{fm++; next} fm>=2{print}' "$1"
}
```

**Logic:** Increments `fm` counter on each `---` delimiter. Prints lines only when `fm >= 2` (after second delimiter).

**Sources:** [scripts/convert.sh:97-99]()

### `slugify()` Function

Converts human-readable names to lowercase kebab-case identifiers:

```bash
slugify() {
  echo "$1" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-//;s/-$//'
}
```

**Example:** `"Frontend Developer"` → `"frontend-developer"`

**Sources:** [scripts/convert.sh:103-105]()

## Conversion Strategy Mapping

Different target tools require different transformation strategies. The system implements five distinct approaches:

```mermaid
graph TB
    SOURCE["Agent .md file<br/>name, description, body"]
    
    subgraph "Strategy 1: Identity Copy"
        S1_DESC["No transformation<br/>Preserve frontmatter + body"]
        S1_TARGETS["Claude Code<br/>GitHub Copilot"]
    end
    
    subgraph "Strategy 2: Prefix + Metadata Transform"
        S2_ANTI["convert_antigravity()<br/>Add risk, source, date_added<br/>Prefix slug with 'agency-'"]
        S2_GEM["convert_gemini_cli()<br/>Minimal frontmatter<br/>name + description only"]
        S2_QWEN["convert_qwen()<br/>Add tools field if present"]
        S2_KIMI["convert_kimi()<br/>YAML schema + separate body"]
        S2_TARGETS["Antigravity<br/>Gemini CLI<br/>Qwen Code<br/>Kimi Code"]
    end
    
    subgraph "Strategy 3: Format Transform"
        S3_OC["convert_opencode()<br/>resolve_opencode_color()<br/>Add mode: subagent"]
        S3_CURS["convert_cursor()<br/>Add globs, alwaysApply<br/>Rename to .mdc"]
        S3_TARGETS["OpenCode<br/>Cursor"]
    end
    
    subgraph "Strategy 4: Semantic Split"
        S4_OCLAW["convert_openclaw()<br/>Parse ## headers<br/>Route to SOUL vs AGENTS"]
        S4_TARGETS["OpenClaw<br/>SOUL.md + AGENTS.md<br/>+ IDENTITY.md"]
    end
    
    subgraph "Strategy 5: Consolidation"
        S5_AIDER["accumulate_aider()<br/>Append all agents<br/>to AIDER_TMP"]
        S5_WIND["accumulate_windsurf()<br/>Append all agents<br/>to WINDSURF_TMP"]
        S5_TARGETS["Aider: CONVENTIONS.md<br/>Windsurf: .windsurfrules"]
    end
    
    SOURCE --> S1_DESC
    SOURCE --> S2_ANTI
    SOURCE --> S2_GEM
    SOURCE --> S2_QWEN
    SOURCE --> S2_KIMI
    SOURCE --> S3_OC
    SOURCE --> S3_CURS
    SOURCE --> S4_OCLAW
    SOURCE --> S5_AIDER
    SOURCE --> S5_WIND
```

**Sources:** [scripts/convert.sh:109-419](), [integrations/README.md:8-18]()

## Format-Specific Transformations

### Antigravity: `convert_antigravity()`

Generates `SKILL.md` files in subdirectories with community skill metadata:

**Output Path:** `integrations/antigravity/agency-{slug}/SKILL.md`

**Frontmatter Additions:**
- `risk: low` (constant)
- `source: community` (constant)
- `date_added: YYYY-MM-DD` (from `TODAY` variable)
- Slug prefixed with `agency-` to avoid naming conflicts

**Sources:** [scripts/convert.sh:109-133]()

### Gemini CLI: `convert_gemini_cli()`

Creates minimal skill files plus a manifest:

**Output Path:** `integrations/gemini-cli/skills/{slug}/SKILL.md`

**Frontmatter:** Only `name` and `description` (no color, no additional metadata)

**Manifest:** `gemini-extension.json` with `name: "agency-agents"` and `version: "1.0.0"`

**Sources:** [scripts/convert.sh:135-156](), [scripts/convert.sh:502-511]()

### OpenCode: `convert_opencode()`

Transforms color values and adds subagent mode:

**Output Path:** `integrations/opencode/agents/{slug}.md`

**Color Resolution:** `resolve_opencode_color()` maps named colors (e.g., `cyan` → `#00FFFF`, `neon-green` → `#10B981`) to hex. Validates hex format and uppercases. Defaults to `#6B7280` (gray).

**Frontmatter Additions:**
- `mode: subagent` (constant)
- `color: '#RRGGBB'` (resolved and validated)

**Sources:** [scripts/convert.sh:159-221]()

### Cursor: `convert_cursor()`

Generates `.mdc` rule files with Cursor-specific metadata:

**Output Path:** `integrations/cursor/rules/{slug}.mdc`

**Frontmatter:**
- `description: {description}` (from source)
- `globs: ""` (empty, user can configure)
- `alwaysApply: false` (default)

**Sources:** [scripts/convert.sh:223-244]()

### OpenClaw: `convert_openclaw()`

Implements **semantic content routing** by parsing section headers and splitting content into three files: `SOUL.md` (Persona/Tone), `AGENTS.md` (Mission/Workflow), and `IDENTITY.md` (Metadata).

**Output Path:** `integrations/openclaw/{slug}/`

**Sources:** [scripts/convert.sh:246-335]()

### Qwen Code: `convert_qwen()`

Generates SubAgent files with optional tools field:

**Output Path:** `integrations/qwen/agents/{slug}.md`

**Conditional Frontmatter:** Includes `tools: {tools}` field only if present in source frontmatter.

**Sources:** [scripts/convert.sh:337-370]()

### Kimi Code: `convert_kimi()`

Converts agents to a YAML specification and separate system prompt file:

**Output Path:** `integrations/kimi/{slug}/agent.yaml` and `integrations/kimi/{slug}/system_prompt.md`

**Sources:** [scripts/convert.sh:372-419]()

## Validation Pipeline

The linting system enforces a **fail-fast quality gate** that blocks invalid agents before they enter the repository.

```mermaid
graph TB
    AGENT_FILE["Agent .md file"]
    
    subgraph "lint_file() Function"
        CHECK_FM["Check first line == '---'"]
        EXTRACT_FM["Extract frontmatter<br/>awk: between first and second ---"]
        
        CHECK_REQ["Check REQUIRED_FRONTMATTER<br/>name, description, color<br/>grep -qE '^field:'"]
        
        EXTRACT_BODY["Extract body<br/>awk: n>=2 (after second ---)"]
        
        CHECK_REC["Check RECOMMENDED_SECTIONS<br/>Identity, Core Mission, Critical Rules<br/>grep -qi (case-insensitive)"]
        
        CHECK_LENGTH["Check body word count<br/>wc -w >= 50"]
    end
    
    subgraph "Exit Codes"
        ERROR["ERROR: missing frontmatter<br/>or required fields<br/>errors++"]
        
        WARN["WARN: missing sections<br/>or short body<br/>warnings++"]
        
        SUCCESS["PASSED<br/>exit 0"]
        
        FAILED["FAILED<br/>exit 1"]
    end
    
    AGENT_FILE --> CHECK_FM
    CHECK_FM -->|Missing| ERROR
    CHECK_FM -->|Present| EXTRACT_FM
    
    EXTRACT_FM --> CHECK_REQ
    CHECK_REQ -->|Missing| ERROR
    CHECK_REQ -->|Present| EXTRACT_BODY
    
    EXTRACT_BODY --> CHECK_REC
    CHECK_REC -->|Missing| WARN
    CHECK_REC -->|Present| CHECK_LENGTH
    
    CHECK_LENGTH -->|< 50 words| WARN
    CHECK_LENGTH -->|>= 50 words| SUCCESS
    
    ERROR --> FAILED
    WARN --> SUCCESS
```

**Sources:** [scripts/lint-agents.sh:33-79]()

## Tool Detection and Installation Scopes

The `install.sh` script implements automatic tool detection and installs to appropriate scopes:

| Tool | Install Scope | Target Directory |
|------|---------------|------------------|
| Claude Code | User | `~/.claude/agents/` |
| GitHub Copilot | User | `~/.github/agents/` + `~/.copilot/agents/` |
| Antigravity | User | `~/.gemini/antigravity/skills/` |
| Gemini CLI | User | `~/.gemini/extensions/agency-agents/` |
| OpenClaw | User | `~/.openclaw/agency-agents/` |
| Qwen Code | User | `~/.qwen/agents/` |
| Kimi Code | User | `~/.config/kimi/agents/` |
| OpenCode | Project | `.opencode/agents/` |
| Cursor | Project | `.cursor/rules/` |
| Aider | Project | `./CONVENTIONS.md` |
| Windsurf | Project | `./.windsurfrules` |

**Sources:** [scripts/install.sh:12-23](), [scripts/install.sh:141-151](), [integrations/README.md:8-18]()

---

