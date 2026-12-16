<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 4 Custom Instructions · fetched 2026-11-13 -->

# Custom Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)

</details>



Custom Instructions are markdown files with YAML frontmatter that define coding standards, best practices, and framework-specific guidelines. They automatically apply to GitHub Copilot's suggestion generation when editing files that match specified glob patterns. Instructions represent the passive customization layer—they enhance Copilot behavior without requiring explicit user invocation.

For explicit task templates, see [Prompt Files System](#5). For AI personas with MCP tool access, see [Custom Agents](#2). For bundled capabilities with reference materials, see [Agent Skills](#3).

**Sources:** [website/src/content/docs/learning-hub/defining-custom-instructions.md:20-22](), [docs/README.instructions.md:1-3]()

## Instructions Overview and Application

Instructions files use the `.instructions.md` extension and reside in `.github/instructions/` or `~/.github/instructions/` (user-level). Each instruction file contains YAML frontmatter with an `applyTo` field that specifies glob patterns for file matching, followed by markdown content with coding guidelines.

### Activation Model

| Aspect | Behavior |
|--------|----------|
| **Trigger** | File open event in IDE or context scanning |
| **Matching** | `applyTo` glob patterns against file path |
| **Loading** | Matched instruction content added to Copilot context |
| **Scope** | Active for duration of file editing session |
| **Composition** | Multiple instructions can apply to single file |
| **Invocation** | Automatic based on pattern match |

### Instruction Application Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDE as "VS Code / IDE"
    participant Loader as "Instruction Loader"
    participant Matcher as "Pattern Matcher"
    participant Copilot as "GitHub Copilot"
    
    Dev->>IDE: "Opens src/utils.ts"
    IDE->>Loader: "File open event"
    Loader->>Matcher: "Scan .github/instructions/"
    
    Note over Matcher: "Evaluates applyTo patterns"
    
    Matcher->>Matcher: "typescript.instructions.md<br/>applyTo: **/*.ts ✓"
    Matcher->>Matcher: "testing.instructions.md<br/>applyTo: **/*.test.ts ✗"
    
    Matcher-->>Copilot: "Load matched instructions"
    Copilot->>Copilot: "Merge guidelines into context"
    
    Dev->>IDE: "Types code"
    Copilot-->>Dev: "Suggestions using matched guidelines"
```

**Title:** Instruction Loading and Application Sequence

When a file is opened, the IDE scans installed instruction files, evaluates their `applyTo` patterns against the file path, and loads matched instructions into Copilot's context. For details, see [Instructions Overview and Application](#4.1).

**Sources:** [docs/README.instructions.md:15-17](), [website/src/content/docs/learning-hub/defining-custom-instructions.md:34-37]()

## Instruction File Format and Frontmatter

Instructions files consist of YAML frontmatter delimited by `---` markers, followed by markdown content. The frontmatter controls when and how the instruction applies; the markdown body contains the actual guidelines.

### Frontmatter Schema

```yaml
---
description: 'Brief description of what these instructions cover'
applyTo: '**/*.js, **/*.ts'
---
```

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `description` | **Required** | String | Summary shown in UI; must be wrapped in single quotes |
| `applyTo` | **Required** | String/Array | Comma-separated glob patterns or YAML array for file matching |

### Pattern-Based Instruction Composition

Multiple instruction files can match a single file path. Modern versions support **@-style imports** (v1.0.66+) to embed content from shared markdown files, enabling modular composition of standards. For details, see [Instruction File Format and Frontmatter](#4.2).

**Sources:** [website/src/content/docs/learning-hub/defining-custom-instructions.md:53-61](), [website/src/content/docs/learning-hub/defining-custom-instructions.md:147-150]()

## Language-Specific Instructions

Language-specific instruction files provide coding standards, conventions, and idiomatic patterns for programming languages. They typically cover style, tooling, error handling, and security practices.

### R Language Instructions

The R instructions provide guidance for R, R Markdown, and Quarto documents, ensuring consistent style (tidyverse vs base R) and reproducibility.

### MongoDB DBA Instructions

The MongoDB DBA instructions focus on database administration tasks like cluster management, backup/restore, and performance tuning, recommending modern features like WiredTiger over deprecated ones.

For details and more examples, see [Language-Specific Instructions](#4.3).

**Sources:** [docs/README.instructions.md:28-28](), [docs/README.instructions.md:38-38]()

## Context Management

Instructions contribute to Copilot's overall context alongside editor context, semantic context, and workspace context. They provide a mechanism to inject "durable project memory" and standards that persist across sessions.

### Context Layering

```mermaid
graph TB
    subgraph "Context Sources"
        EC["Editor Context<br/>(Current File)"]
        IC["Instruction Context<br/>(applyTo matches)"]
        SC["Semantic Context<br/>(Definitions/Symbols)"]
        WC["Workspace Context<br/>(.github/copilot-instructions.md)"]
    end
    
    subgraph "Copilot Reasoning"
        LLM["GitHub Copilot LLM"]
    end
    
    EC --> LLM
    IC --> LLM
    SC --> LLM
    WC --> LLM
    
    LLM --> Sug["Code Suggestion / Chat Response"]
```

**Title:** Context Aggregation for Code Entities

Instructions act as a filter and guide for how other context sources (like the current file or workspace symbols) are interpreted and used by the model. For details, see [Context Management](#4.4).

**Sources:** [website/src/content/docs/learning-hub/copilot-configuration-basics.md:56-62](), [website/src/content/docs/learning-hub/defining-custom-instructions.md:20-22]()

## Related Documentation

- For creating task-specific templates, see [Prompt Files System](#5)
- For specialized AI personas with tools, see [Custom Agents](#2)
- For bundled workflows with resources, see [Agent Skills](#3)
- For automated repository automation, see [Agentic Workflows](#6)
- For lifecycle event automation, see [Hooks and Event-Driven Automation](#7)

**Sources:** [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md:1-10]()

---

