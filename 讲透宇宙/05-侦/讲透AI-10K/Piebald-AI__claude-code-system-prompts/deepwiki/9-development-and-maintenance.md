<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 9 Development and Maintenance · fetched 2026-11-19 -->

# Development and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [tools/promptMarkdownUtils.mjs](tools/promptMarkdownUtils.mjs)
- [tools/promptMarkdownUtils.test.mjs](tools/promptMarkdownUtils.test.mjs)
- [tools/updatePrompts.js](tools/updatePrompts.js)

</details>



This document covers the meta-system for managing the `claude-code-system-prompts` repository itself. It details the automation pipelines used to extract system prompts from Claude Code releases, the specialized utility scripts for markdown generation, and the structured approach to version tracking.

---

## Overview

The repository is a documentation project that synchronizes with official Claude Code releases. It uses a custom Node.js pipeline to extract embedded prompts from the minified JavaScript source code of the `@anthropic-ai/claude-code` package. This process ensures that the public documentation exactly matches the operational prompts used by the agentic system.

**Sources:** [README.md:30-67](), [tools/updatePrompts.js:79-85]()

---

## Extraction and Processing System

The core of the maintenance workflow is the `updatePrompts.js` script, which automates the retrieval, reconstruction, and categorization of prompts.

### The updatePrompts.js Pipeline

The pipeline follows a multi-stage process to transform raw source strings into documented markdown files:

1.  **Source Retrieval**: Fetches the latest version data from the npm registry using `getNpmReleaseDate` [tools/updatePrompts.js:77-107]().
2.  **Prompt Reconstruction**: Uses `reconstructPrompt` to handle multi-piece strings and variable identifiers [tools/updatePrompts.js:143-165]().
3.  **Token Counting**: Interfaces with the Anthropic API via `countTokens` to provide accurate input token estimates for each prompt [tools/updatePrompts.js:46-72]().
4.  **Categorization**: Automatically sorts prompts into categories (e.g., "Agent Prompts", "Skills", "Data") based on name prefixes [tools/updatePrompts.js:209-234]().
5.  **Markdown Generation**: Produces files with standardized HTML-comment frontmatter using `renderPromptFrontmatter` [tools/promptMarkdownUtils.mjs:103-165]().

### Metadata and Formatting

The system uses a set of utilities in `promptMarkdownUtils.mjs` to ensure consistency and prevent collisions:
*   **Slug Generation**: `nameToFilename` converts prompt names into canonical kebab-case filenames [tools/promptMarkdownUtils.mjs:14-28]().
*   **Collision Detection**: `assertUniquePromptFilenames` prevents overwriting different prompts that resolve to the same slug [tools/promptMarkdownUtils.mjs:85-98]().
*   **Escaping**: `decodeSourceEscapes` restores punctuation and special characters that were escaped in the JavaScript source [tools/promptMarkdownUtils.mjs:58-80]().

For a deep dive into the extraction logic and the `updatePrompts.js` workflow, see [Prompt Extraction System](#9.1).

**Sources:** [tools/updatePrompts.js:1-234](), [tools/promptMarkdownUtils.mjs:1-165]()

---

## Version History and Changelog

The repository maintains a rigorous historical record of prompt evolution. This allows developers to track how Claude Code's behavioral guidelines and tool descriptions change over time.

### Changelog Structure

The `CHANGELOG.md` serves as the primary ledger for system evolution. It tracks:
*   **Net Token Changes**: Cumulative increases or decreases in system complexity [CHANGELOG.md:9-36]().
*   **New Components**: Marked with `**NEW:**` for entirely new files [CHANGELOG.md:11-14]().
*   **Deletions**: Marked with `**REMOVED:**` for deprecated prompts [CHANGELOG.md:15-17]().
*   **Modifications**: Descriptive summaries of internal prompt logic updates [CHANGELOG.md:18-25]().

### Versioning Logic

The repository follows the versioning of the upstream `@anthropic-ai/claude-code` package. Each entry includes a link to the specific commit where the extraction occurred, ensuring a verifiable audit trail between the npm release and the repository state.

For details on specific version milestones and the evolution of the prompt architecture, see [Version History and Changelog](#9.2).

**Sources:** [CHANGELOG.md:1-46](), [tools/updatePrompts.js:7-10]()

---

## Maintenance Architecture

The following diagram bridges the **Natural Language Space** (prompt names) to the **Code Entity Space** (the processing scripts and utility functions).

### Maintenance Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (Metadata)"
        PName["Prompt Name<br/>'Agent Prompt: Explore'"]
        PCat["Category<br/>'Sub-agents'"]
    end

    subgraph "Code Entity Space (Automation)"
        UpdateJS["tools/updatePrompts.js"]
        UtilsMJS["tools/promptMarkdownUtils.mjs"]
        
        N2F["nameToFilename()"]
        RPF["renderPromptFrontmatter()"]
        AUPF["assertUniquePromptFilenames()"]
        DSE["decodeSourceEscapes()"]
    end

    PName --> N2F
    N2F --> AUPF
    AUPF --> UpdateJS
    
    UpdateJS --> DSE
    DSE --> RPF
    RPF --> File["system-prompts/*.md"]
```

**Sources:** [tools/updatePrompts.js:143-165](), [tools/promptMarkdownUtils.mjs:14-103]()

### Repository Lifecycle

```mermaid
graph LR
    subgraph "Input Source"
        NPM["@anthropic-ai/claude-code"]
    end

    subgraph "Processing Logic"
        UP["updatePrompts.js"]
        CT["countTokens()"]
        GND["getNpmReleaseDate()"]
    end

    subgraph "Documentation Artifacts"
        RM["README.md"]
        CL["CHANGELOG.md"]
        SP["system-prompts/"]
    end

    NPM --> GND
    GND --> UP
    UP --> CT
    CT --> CL
    UP --> SP
    SP --> RM
```

**Sources:** [tools/updatePrompts.js:46-107](), [README.md:15-20]()

---

## Child Pages

*   [Prompt Extraction System](#9.1) — Detailed technical breakdown of the `updatePrompts.js` script, regex patterns for extraction, and the handling of minified source code.
*   [Version History and Changelog](#9.2) — Documentation of the versioning approach, the token accounting methodology, and a summary of major prompt architectural shifts across releases.

---

