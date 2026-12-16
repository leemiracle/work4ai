<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 12 Reference Materials · fetched 2026-11-19 -->

# Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.md](INDEX.md)
- [LuongNGUYEN-Coding-with-AI.pdf](LuongNGUYEN-Coding-with-AI.pdf)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

Reference Materials provide quick-access documentation, comprehensive concept guides, and lookup tables for Claude Code features. These documents serve as complementary resources to the main tutorial documentation, optimized for rapid information retrieval rather than learning progression.

For getting started with Claude Code, see [Overview](#1). For detailed feature tutorials, see the individual feature sections ([User-Invoked Features](#3), [Auto-Invoked Capabilities](#5), etc.). For a structured learning approach, see [Learning Roadmap](#1.2).

This section catalogs the reference documentation available in the repository and explains their organizational structure, usage patterns, and relationships to the codebase.

Sources: [claude_concepts_guide.md:1-21](), [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730]()

## Reference Material Types

The repository provides three primary reference document types, each serving distinct use cases:

| Document Type | File | Purpose | Target User | Update Frequency |
|--------------|------|---------|-------------|------------------|
| **Concepts Guide** | `claude_concepts_guide.md` | Comprehensive explanations with diagrams and examples | Intermediate users needing detailed understanding | Per feature addition |
| **Quick Reference** | `QUICK_REFERENCE.md` | Command cheat sheets and installation snippets | All users needing rapid lookup | Per feature addition |
| **Complete Index** | `INDEX.md` | File inventory and feature matrix | Users exploring available examples | Per file addition |
| **Presentation Materials** | `LuongNGUYEN-Coding-with-AI.pdf` | Visual presentation format | External communication and training | Major version releases |

Sources: [claude_concepts_guide.md:1-10](), [QUICK_REFERENCE.md:1-10](), [INDEX.md:1-20]()

## Documentation Architecture

### Reference Material Organization

```mermaid
graph TD
    User["User Query"]
    
    subgraph "Entry Points"
        QR["QUICK_REFERENCE.md<br/>Command lookup"]
        IDX["INDEX.md<br/>File navigation"]
        CG["claude_concepts_guide.md<br/>Concept deep-dive"]
    end
    
    subgraph "Feature Documentation"
        SC["01-slash-commands/"]
        SA["02-subagents/"]
        MEM["03-memory/"]
        MCP["04-mcp/"]
        SK["05-skills/"]
        PL["06-plugins/"]
        HK["07-hooks/"]
        CP["08-checkpoints/"]
        ADV["09-advanced-features/"]
    end
    
    User -->|"How do I...?"| QR
    User -->|"What files exist?"| IDX
    User -->|"How does X work?"| CG
    
    QR -->|"Install paths"| SC
    QR -->|"Install paths"| SA
    QR -->|"Install paths"| MEM
    
    IDX -->|"File locations"| SC
    IDX -->|"File locations"| SA
    IDX -->|"File locations"| SK
    IDX -->|"File locations"| PL
    
    CG -->|"Architecture"| SC
    CG -->|"Architecture"| SA
    CG -->|"Architecture"| MCP
    CG -->|"Architecture"| HK
```

Sources: [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730](), [claude_concepts_guide.md:1-2329]()

### Reference to Feature Mapping

```mermaid
graph LR
    subgraph "Reference Documents"
        QR_INSTALL["QUICK_REFERENCE.md:8-103<br/>Installation Commands"]
        QR_USAGE["QUICK_REFERENCE.md:108-123<br/>Usage Table"]
        IDX_FILES["INDEX.md:18-238<br/>File Listings"]
        CG_ARCH["claude_concepts_guide.md:30-209<br/>Architecture Diagrams"]
    end
    
    subgraph "Code Entities"
        CLAUDE_CMDS[".claude/commands/*.md<br/>Slash Command Files"]
        CLAUDE_AGENTS[".claude/agents/*.md<br/>Subagent Definitions"]
        CLAUDE_MD["CLAUDE.md<br/>Memory Files"]
        MCP_JSON[".claude/mcp.json<br/>MCP Configuration"]
        SKILLS_DIR[".claude/skills/*/SKILL.md<br/>Skill Definitions"]
    end
    
    QR_INSTALL -->|"cp commands"| CLAUDE_CMDS
    QR_INSTALL -->|"cp agents"| CLAUDE_AGENTS
    QR_USAGE -->|"/command-name"| CLAUDE_CMDS
    
    IDX_FILES -->|"file paths"| CLAUDE_CMDS
    IDX_FILES -->|"file paths"| CLAUDE_AGENTS
    IDX_FILES -->|"file paths"| SKILLS_DIR
    
    CG_ARCH -->|"frontmatter: name"| CLAUDE_CMDS
    CG_ARCH -->|"frontmatter: tools"| CLAUDE_AGENTS
    CG_ARCH -->|"metadata"| SKILLS_DIR
```

Sources: [QUICK_REFERENCE.md:8-103](), [INDEX.md:18-238](), [claude_concepts_guide.md:42-196]()

## Concepts Guide Structure

The `claude_concepts_guide.md` file provides comprehensive explanations of each Claude Code feature with consistent section structure:

### Section Organization Pattern

Each feature section follows this template:

| Component | Content | Line Range Example |
|-----------|---------|-------------------|
| **Overview** | Feature purpose and high-level description | Lines 24-29 (Slash Commands) |
| **Architecture** | Mermaid diagram showing execution flow | Lines 31-39 (Slash Commands) |
| **File Structure** | Directory organization diagram | Lines 41-51 (Slash Commands) |
| **Capabilities Table** | Feature matrix with yes/no support | Lines 61-69 (Slash Commands) |
| **Practical Examples** | 2-3 complete working examples | Lines 71-196 (Slash Commands) |
| **Best Practices** | Do/Don't comparison table | Lines 199-207 (Slash Commands) |

Sources: [claude_concepts_guide.md:24-207]()

### Concepts Guide Navigation Map

```mermaid
graph TD
    TOC["Table of Contents<br/>claude_concepts_guide.md:9-21"]
    
    SC_SEC["Slash Commands<br/>Lines 24-209"]
    SA_SEC["Subagents<br/>Lines 211-533"]
    MEM_SEC["Memory<br/>Lines 535-914"]
    MCP_SEC["MCP Protocol<br/>Lines 916-1280"]
    SKILL_SEC["Agent Skills<br/>Lines 1282-1713"]
    PLUG_SEC["Plugins<br/>Lines 1715-1948"]
    HOOK_SEC["Hooks<br/>Lines 1950-2178"]
    CP_SEC["Checkpoints<br/>Lines 2180-2269"]
    ADV_SEC["Advanced Features<br/>Lines 2271-2329"]
    
    TOC --> SC_SEC
    TOC --> SA_SEC
    TOC --> MEM_SEC
    TOC --> MCP_SEC
    TOC --> SKILL_SEC
    TOC --> PLUG_SEC
    TOC --> HOOK_SEC
    TOC --> CP_SEC
    TOC --> ADV_SEC
    
    SC_SEC -->|"Example"| SC_EX["optimize.md<br/>pr.md<br/>generate-api-docs.md"]
    SA_SEC -->|"Example"| SA_EX["code-reviewer.md<br/>test-engineer.md"]
    MEM_SEC -->|"Example"| MEM_EX["project-CLAUDE.md<br/>personal-CLAUDE.md"]
```

Sources: [claude_concepts_guide.md:9-21](), [claude_concepts_guide.md:24-2329]()

## Quick Reference Structure

The `QUICK_REFERENCE.md` file provides command-oriented documentation optimized for copy-paste operations:

### Command Categories

| Section | Lines | Content Type | Usage Pattern |
|---------|-------|--------------|---------------|
| **Installation Quick Commands** | 8-103 | Bash snippets with `cp` commands | Copy entire command block |
| **Feature Cheat Sheet** | 108-123 | Installation paths and usage syntax | Lookup table |
| **Common Use Cases** | 126-233 | Multi-method solutions for tasks | Choose approach, copy commands |
| **File Locations Reference** | 236-260 | Directory tree with descriptions | Navigate to correct location |
| **Finding Examples** | 263-286 | Category-based file listing | Locate relevant example |
| **Learning Path** | 289-341 | Day-by-day installation sequence | Progressive setup |
| **Tips & Tricks** | 344-371 | Troubleshooting commands | Debug setup issues |
| **Feature Matrix** | 374-384 | Need-to-solution mapping | Choose correct feature type |

Sources: [QUICK_REFERENCE.md:1-437]()

### Quick Reference Command Mapping

```mermaid
graph LR
    subgraph "Quick Reference Commands"
        CMD_SC["cp 01-slash-commands/*.md<br/>.claude/commands/"]
        CMD_SA["cp 02-subagents/*.md<br/>.claude/agents/"]
        CMD_MEM["cp 03-memory/project-CLAUDE.md<br/>./CLAUDE.md"]
        CMD_MCP["cp 04-mcp/github-mcp.json<br/>~/.claude/mcp.json"]
        CMD_SKILL["cp -r 05-skills/code-review<br/>~/.claude/skills/"]
    end
    
    subgraph "File System Targets"
        FS_CMDS[".claude/commands/<br/>command-name.md"]
        FS_AGENTS[".claude/agents/<br/>agent-name.md"]
        FS_MEM["./CLAUDE.md"]
        FS_MCP["~/.claude/mcp.json"]
        FS_SKILLS["~/.claude/skills/<br/>skill-name/SKILL.md"]
    end
    
    CMD_SC -->|"Creates"| FS_CMDS
    CMD_SA -->|"Creates"| FS_AGENTS
    CMD_MEM -->|"Creates"| FS_MEM
    CMD_MCP -->|"Creates"| FS_MCP
    CMD_SKILL -->|"Creates"| FS_SKILLS
```

Sources: [QUICK_REFERENCE.md:8-60]()

## Index Structure

The `INDEX.md` file provides a complete file inventory with metadata:

### Index Organization

| Section | Lines | Content | Data Provided |
|---------|-------|---------|---------------|
| **Summary Statistics** | 7-15 | Repository metrics | Total counts, category breakdown |
| **Category Listings** | 18-238 | Per-directory file tables | File name, description, use case |
| **Complete File Tree** | 375-503 | ASCII directory structure | Full path hierarchy |
| **Quick Start by Use Case** | 507-601 | Task-oriented installation | Command sequences by goal |
| **Feature Coverage Matrix** | 607-618 | Component count table | Quantitative feature breakdown |
| **Learning Path** | 622-650 | Week-by-week progression | Skill level milestones |
| **Search by Keyword** | 653-698 | Keyword-to-file mapping | Topic-based file lookup |

Sources: [INDEX.md:1-730]()

### Index to Code Entity Mapping

```mermaid
graph TD
    subgraph "INDEX.md Sections"
        IDX_SC["Slash Commands<br/>INDEX.md:18-32"]
        IDX_SA["Subagents<br/>INDEX.md:35-50"]
        IDX_SKILL["Skills<br/>INDEX.md:88-141"]
        IDX_PLUG["Plugins<br/>INDEX.md:144-237"]
    end
    
    subgraph "Example File Paths"
        FILE_OPT["01-slash-commands/<br/>optimize.md"]
        FILE_CR["02-subagents/<br/>code-reviewer.md"]
        FILE_CRS["05-skills/code-review/<br/>SKILL.md"]
        FILE_PR["06-plugins/pr-review/<br/>plugin.yaml"]
    end
    
    subgraph "Installation Targets"
        INST_CMD[".claude/commands/<br/>optimize.md"]
        INST_AGT[".claude/agents/<br/>code-reviewer.md"]
        INST_SK[".claude/skills/<br/>code-review/"]
        INST_PLUG["via /plugin install pr-review"]
    end
    
    IDX_SC -->|"Lists"| FILE_OPT
    IDX_SA -->|"Lists"| FILE_CR
    IDX_SKILL -->|"Lists"| FILE_CRS
    IDX_PLUG -->|"Lists"| FILE_PR
    
    FILE_OPT -->|"Copy to"| INST_CMD
    FILE_CR -->|"Copy to"| INST_AGT
    FILE_CRS -->|"Copy to"| INST_SK
    FILE_PR -->|"Install via"| INST_PLUG
```

Sources: [INDEX.md:18-237](), [INDEX.md:507-601]()

## Cross-Reference System

### Reference Document Relationships

```mermaid
graph TB
    subgraph "User Workflows"
        W1["New User:<br/>Getting Started"]
        W2["Intermediate:<br/>Feature Lookup"]
        W3["Advanced:<br/>System Understanding"]
    end
    
    subgraph "Reference Entry Points"
        QR["QUICK_REFERENCE.md"]
        IDX["INDEX.md"]
        CG["claude_concepts_guide.md"]
    end
    
    subgraph "Feature Directories"
        D1["01-slash-commands/"]
        D2["02-subagents/"]
        D5["05-skills/"]
        D6["06-plugins/"]
    end
    
    W1 -->|"Install commands"| QR
    W2 -->|"Find files"| IDX
    W3 -->|"Understand architecture"| CG
    
    QR -->|"Quick install:<br/>Lines 8-60"| D1
    QR -->|"Quick install:<br/>Lines 8-60"| D2
    
    IDX -->|"File listing:<br/>Lines 18-32"| D1
    IDX -->|"File listing:<br/>Lines 88-141"| D5
    IDX -->|"File listing:<br/>Lines 144-237"| D6
    
    CG -->|"Architecture:<br/>Lines 24-209"| D1
    CG -->|"Architecture:<br/>Lines 211-533"| D2
    CG -->|"Architecture:<br/>Lines 1282-1713"| D5
```

Sources: [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730](), [claude_concepts_guide.md:1-2329]()

## File Location Patterns

Reference materials use consistent file naming and location patterns:

| File Pattern | Location | Purpose | Git Tracked |
|--------------|----------|---------|-------------|
| `claude_concepts_guide.md` | Repository root | Comprehensive concept reference | ✅ Yes |
| `QUICK_REFERENCE.md` | Repository root | Command cheat sheet | ✅ Yes |
| `INDEX.md` | Repository root | Complete file inventory | ✅ Yes |
| `*.pdf` | Repository root | Presentation materials | ✅ Yes |
| `*.svg` | Repository root | Visual assets (logo) | ✅ Yes |
| `*/README.md` | Each feature directory | Feature-specific guides | ✅ Yes |

Sources: [claude_concepts_guide.md:1](), [QUICK_REFERENCE.md:1](), [INDEX.md:1](), [claude-howto-logo.svg:1-73]()

## Usage Patterns

### Lookup Workflow by User Need

```mermaid
graph TD
    NEED["User Need"]
    
    NEED -->|"I need to install X"| QR_INSTALL["QUICK_REFERENCE.md<br/>Lines 8-103<br/>Copy bash command"]
    NEED -->|"What files exist for X?"| IDX_LIST["INDEX.md<br/>Lines 18-238<br/>Find file path"]
    NEED -->|"How does X work internally?"| CG_ARCH["claude_concepts_guide.md<br/>Feature section<br/>Read architecture"]
    NEED -->|"What's the syntax for X?"| QR_SHEET["QUICK_REFERENCE.md<br/>Lines 108-123<br/>Lookup table"]
    NEED -->|"Where do I put X?"| QR_LOC["QUICK_REFERENCE.md<br/>Lines 236-260<br/>File tree"]
    NEED -->|"What's an example of X?"| CG_EX["claude_concepts_guide.md<br/>Practical Examples section"]
    
    QR_INSTALL --> ACTION_INSTALL["Run cp command"]
    IDX_LIST --> ACTION_NAV["Navigate to directory"]
    CG_ARCH --> ACTION_UNDER["Build mental model"]
    QR_SHEET --> ACTION_USE["Use feature syntax"]
    QR_LOC --> ACTION_PLACE["Create file in location"]
    CG_EX --> ACTION_COPY["Copy example code"]
```

Sources: [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730](), [claude_concepts_guide.md:1-2329]()

## Reference Material Completeness

The reference documents provide comprehensive coverage across all feature categories:

| Feature Category | Concepts Guide | Quick Reference | Index | Feature Directory |
|-----------------|----------------|-----------------|-------|-------------------|
| **Slash Commands** | Lines 24-209 | Lines 8-32 | Lines 18-32 | `01-slash-commands/` |
| **Subagents** | Lines 211-533 | Lines 33-60 | Lines 35-50 | `02-subagents/` |
| **Memory** | Lines 535-914 | Lines 26-32 | Lines 53-67 | `03-memory/` |
| **MCP Protocol** | Lines 916-1280 | Lines 35-42 | Lines 70-84 | `04-mcp/` |
| **Agent Skills** | Lines 1282-1713 | Lines 44-51 | Lines 88-141 | `05-skills/` |
| **Plugins** | Lines 1715-1948 | Lines 53-60 | Lines 144-237 | `06-plugins/` |
| **Hooks** | Lines 1950-2178 | Lines 62-69 | Lines 240-262 | `07-hooks/` |
| **Checkpoints** | Lines 2180-2269 | Lines 71-79 | Lines 265-293 | `08-checkpoints/` |
| **Advanced Features** | Lines 2271-2329 | Lines 81-103 | Lines 296-351 | `09-advanced-features/` |

Sources: [claude_concepts_guide.md:1-2329](), [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730]()

## Logo and Visual Assets

The repository includes vector graphics for branding:

| Asset | File | Format | Usage |
|-------|------|--------|-------|
| **Repository Logo** | `claude-howto-logo.svg` | SVG vector | Documentation headers, presentations |

The logo file defines several visual elements:

- Background gradient: `linearGradient#bgGradient` (lines 4-8)
- Icon gradient: `linearGradient#iconGradient` (lines 10-14)
- Text gradient: `linearGradient#textGradient` (lines 16-19)
- Glow filter: `filter#glow` (lines 21-27)

Main components:
- Book icon with code brackets `</>` (lines 33-50)
- Title text "Claude How To" (lines 54-57)
- Subtitle "Complete Guide to Claude Code Features" (lines 59-62)

Sources: [claude-howto-logo.svg:1-73]()

## Reference Update Protocol

Reference materials follow a synchronized update pattern:

| Trigger Event | Updated Documents | Update Type |
|--------------|-------------------|-------------|
| New feature added | `claude_concepts_guide.md`, `QUICK_REFERENCE.md`, `INDEX.md` | Add new section |
| New example file added | `INDEX.md` | Add file listing |
| Command syntax change | `QUICK_REFERENCE.md` | Update command |
| Architecture change | `claude_concepts_guide.md` | Update diagram |
| Major release | `LuongNGUYEN-Coding-with-AI.pdf` | Regenerate slides |

All three primary reference documents (`claude_concepts_guide.md`, `QUICK_REFERENCE.md`, `INDEX.md`) maintain consistency through cross-referencing the same example files and feature directories.

Sources: [claude_concepts_guide.md:1-2329](), [QUICK_REFERENCE.md:1-437](), [INDEX.md:1-730]()

---

