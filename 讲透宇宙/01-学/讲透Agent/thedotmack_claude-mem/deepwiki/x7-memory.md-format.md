<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page MEMORY.md Format · fetched 2026-11-13 -->

# MEMORY.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/scripts/context-generator.cjs](plugin/scripts/context-generator.cjs)
- [plugin/ui/viewer-bundle.js](plugin/ui/viewer-bundle.js)
- [src/cli/claude-md-commands.ts](src/cli/claude-md-commands.ts)
- [src/utils/claude-md-utils.ts](src/utils/claude-md-utils.ts)
- [src/utils/project-filter.ts](src/utils/project-filter.ts)
- [tests/utils/claude-md-utils.test.ts](tests/utils/claude-md-utils.test.ts)
- [tests/utils/project-filter.test.ts](tests/utils/project-filter.test.ts)

</details>



The `MEMORY.md` format is the primary persistent memory vehicle for `claude-mem`. It delivers compressed observations and session retrospectives from the SQLite database into active AI sessions by generating a structured Markdown document.

## Purpose and Scope

The `MEMORY.md` format is designed to provide high-density context while respecting token limits through **Progressive Disclosure**. It is generated dynamically during the `SessionStart` lifecycle hook and injected as supplemental context. Beyond session injection, a similar format is used for persistent folder-level context files (`CLAUDE.md`, `CLAUDE.local.md`, or Cursor `.mdc` rules) to provide directory-specific history.

Sources: [plugin/scripts/context-generator.cjs:1-6]()

---

## Document Structure

The `MEMORY.md` document follows a hierarchical structure optimized for LLM comprehension. It supports output modes optimized for token efficiency and human readability.

### System Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        MD["MEMORY.md Document"]
        HDR["Header: Project & Stats"]
        TL["Timeline: Interleaved Obs & Summaries"]
        SUM_SEC["Most Recent Summary Section"]
        FTR["Footer: Token Economics"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        GEN["claude-md-commands.ts:formatObservationsForClaudeMd"]
        UTIL["claude-md-utils.ts:formatTimelineForClaudeMd"]
        INJ["plugin/scripts/context-generator.cjs:Bt"]
        DB["ObservationRow interface"]
        BMP["src/utils/claude-md-utils.ts:toBmpSafe"]
    end

    MD --> GEN
    HDR --> GEN
    TL --> UTIL
    SUM_SEC --> GEN
    GEN --> BMP
    BMP --> INJ
    UTIL --> DB
```
Sources: [src/cli/claude-md-commands.ts:189-230](), [src/utils/claude-md-utils.ts:113-194](), [plugin/scripts/context-generator.cjs:Bt](), [src/cli/claude-md-commands.ts:22-35](), [src/utils/claude-md-utils.ts:98]()

### 1. Header Section
The header identifies the project and provides a high-level summary of the available memory.
*   **Project Name**: The project identifier is displayed in brackets.
*   **Legend**: Explains the type icons (e.g., `○discovery`, `◆feature`). These icons are mapped in `TYPE_ICONS` [src/cli/claude-md-commands.ts:39-48]().
*   **Stats**: High-level economics showing total observations and token counts.

### 2. Timeline Section
Observations and session summaries are interleaved chronologically. The renderer groups items by day [src/utils/claude-md-utils.ts:175-177]().

| Detail Level | Content Included | Purpose |
| :--- | :--- | :--- |
| **Full** | ID, Time, Icon, Title, Narrative/Facts | Deep context for recent items or specific anchors. |
| **Table Row** | ID, Time, Icon, Title, Read Tokens | Minimal footprint for high-volume history [src/utils/claude-md-utils.ts:180-188](). |
| **Summary** | S-ID, Request Title, Time | Links to past session starts [src/utils/claude-md-utils.ts:166-175](). |

**Timeline Rendering Logic:**
The `formatTimelineForClaudeMd` function parses raw timeline text and transforms it into the Markdown table format used in persistent files [src/utils/claude-md-utils.ts:113-169](). It handles time deduplication using ditto marks (`"`) for consecutive events at the same time [src/utils/claude-md-utils.ts:140-145]().
Sources: [src/cli/claude-md-commands.ts:39-48](), [src/utils/claude-md-utils.ts:175-177](), [src/utils/claude-md-utils.ts:180-188](), [src/utils/claude-md-utils.ts:113-169](), [src/utils/claude-md-utils.ts:140-145]()

---

## Folder-Level Persistence

The system generates persistent `CLAUDE.md`, `CLAUDE.local.md`, or `.mdc` files to provide directory-specific history.

### Folder Context Data Flow

```mermaid
flowchart TD
    subgraph "Logic:claude-md-commands.ts"
        FBF["findObservationsByFolder()"]
        FOC["formatObservationsForClaudeMd()"]
        ERF["extractRelevantFile()"]
    end

    subgraph "Logic:claude-md-utils.ts"
        WCM["writeClaudeMdToFolder()"]
        RTC["replaceTaggedContent()"]
        GTF["getTargetFilename()"]
    end

    subgraph "Logic:cursor-utils.ts"
        WCF["writeContextFile()"]
    end

    FBF --> ERF
    ERF --> FOC
    FOC --> RTC
    RTC --> WCM
    GTF --> WCM
    RTC --> WCF
```
Sources: [src/cli/claude-md-commands.ts:136-153](), [src/cli/claude-md-commands.ts:155-187](), [src/utils/claude-md-utils.ts:57-75](), [src/utils/claude-md-utils.ts:77-102](), [src/utils/claude-md-utils.ts:18-21]()

*   **Tagging**: Content is wrapped in `<claude-mem-context>` tags [src/utils/claude-md-utils.ts:58-59](). This allows `replaceTaggedContent` to update the memory section while preserving user-written instructions in the same file [src/utils/claude-md-utils.ts:68-74]().
*   **Path Filtering**: `findObservationsByFolder` uses SQL `LIKE` patterns to find observations where `files_modified` or `files_read` match the target directory [src/cli/claude-md-commands.ts:136-150]().
*   **File Relevance**: `extractRelevantFile` determines which specific file in a directory was the subject of an observation to provide a more granular sub-header in the Markdown [src/cli/claude-md-commands.ts:155-187]().
*   **Target Filename**: The `getTargetFilename` function determines whether to use `CLAUDE.md` or `CLAUDE.local.md` based on settings [src/utils/claude-md-utils.ts:18-21]().

Sources: [src/utils/claude-md-utils.ts:58-59](), [src/utils/claude-md-utils.ts:68-74](), [src/cli/claude-md-commands.ts:136-150](), [src/cli/claude-md-commands.ts:155-187](), [src/utils/claude-md-utils.ts:18-21]()

---

## Formatting Conventions

### BMP-Safe Sanitization (Issue #2787)
Claude Code has a known bug where it truncates auto-loaded context at a UTF-16 code-unit boundary. If this cut splits a surrogate pair (astral characters like most emoji), the session bricks. `claude-mem` implements `toBmpSafe` to ensure all injected context uses only characters <= U+FFFF [src/utils/claude-md-utils.ts:98]().

| Original Astral | BMP Replacement |
| :--- | :--- |
| `🔴` | `●` |
| `🟣` | `◆` |
| `🔄` | `↻` |
| `🔵` | `○` |
| `🛠` | `⚒` |
| `🎯` | `◎` |

Sources: [src/utils/claude-md-utils.ts:98](), [src/cli/claude-md-commands.ts:39-48]()

### Cursor Rule Format (.mdc)
For Cursor integration, context is written to `.cursor/rules/claude-mem-context.mdc` with specific YAML frontmatter.

*   **alwaysApply**: Set to `true` so Cursor always loads the memory.
*   **Description**: Identifies the file as auto-updated memory context.

### Token Heuristics
Since exact token counting is expensive, the system uses a heuristic of `size / 4` to estimate the "Read" weight of an observation for the agent's awareness [src/cli/claude-md-commands.ts:54-60]().

Sources: [src/cli/claude-md-commands.ts:54-60]()

---

## Configuration Mapping

The behavior of the `MEMORY.md` generator is controlled by the `SettingsDefaultsManager` and project-specific filters.

| Setting Key | Code Reference | Purpose |
| :--- | :--- | :--- |
| `CLAUDE_MEM_FOLDER_USE_LOCAL_MD` | [src/utils/claude-md-utils.ts:20]() | Toggles between `CLAUDE.md` and `CLAUDE.local.md`. |
| `CLAUDE_MEM_EXCLUDED_PROJECTS` | [src/utils/project-filter.ts:55]() | Prevents context injection in specific repositories. This uses glob patterns for matching [src/utils/project-filter.ts:35](). |
| `alwaysApply: true` | | Hardcoded in Cursor `.mdc` rules to ensure the context is always active. |

Sources: [src/utils/claude-md-utils.ts:18-21](), [src/utils/project-filter.ts:55](), [src/utils/project-filter.ts:35]()

---

