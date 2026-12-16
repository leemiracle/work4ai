<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 2 Agent Skills Format · fetched 2026-11-19 -->

# Agent Skills Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This document provides a high-level overview of the Agent Skills format specification. It covers the structure of a skill directory, the `SKILL.md` file format, and the progressive disclosure model that enables efficient context management.

For detailed information about specific aspects of the format:
- For an introduction to the core value proposition, see [What Are Skills](#2.1)
- For the complete technical specification of the `SKILL.md` file, see [SKILL.md Specification](#2.2)
- For details on the progressive disclosure mechanism, see [Progressive Disclosure Model](#2.3)
- For directory structure requirements and subdirectories, see [Skill Directory Structure](#2.4)

## Core Format Structure

At its most basic level, a skill is a directory containing a `SKILL.md` file. This file acts as the entry point, containing both machine-readable metadata and human-readable instructions for the agent [docs/specification.mdx:8-12]().

```
skill-name/
├── SKILL.md          # Required: metadata + instructions
├── scripts/          # Optional: executable code
├── references/       # Optional: additional documentation
└── assets/           # Optional: templates, resources
```

**Sources:** [docs/specification.mdx:6-17](), [README.md:13-20]()

### Skill Entity Mapping

The following diagram maps the logical components of a skill to the specific file entities defined in the specification, bridging the gap between natural language requirements and the filesystem.

```mermaid
graph TB
    subgraph "Code Entity Space (Filesystem)"
        DIR["[skill-name]/"]
        S_MD["SKILL.md"]
        S_SCR["scripts/"]
        S_REF["references/"]
        S_AST["assets/"]
    end

    subgraph "Natural Language Space (Agent Context)"
        DISC["Discovery Metadata (name, description)"]
        INST["Task Instructions (Markdown body)"]
        TOOL["Executable Logic (Python/Bash/JS)"]
        KNOW["Domain Knowledge (References/Assets)"]
    end

    DIR --> S_MD
    S_MD -- "Frontmatter" --> DISC
    S_MD -- "Markdown Body" --> INST
    S_SCR -- "scripts/*.py" --> TOOL
    S_REF -- "REFERENCE.md" --> KNOW
    S_AST -- "templates/" --> KNOW
```

**Sources:** [docs/specification.mdx:8-16](), [docs/specification.mdx:187-213](), [README.md:13-20]()

## The SKILL.md File

The `SKILL.md` file is the heart of every skill. It uses YAML frontmatter for metadata and standard Markdown for the instruction body [docs/specification.mdx:21-22]().

### Metadata (Frontmatter)
The frontmatter must contain at least a `name` and a `description`. The `name` must match the parent directory name and follow strict alphanumeric constraints [docs/specification.mdx:58-66](). The `description` is critical as it is the primary mechanism agents use to decide whether to "activate" a skill for a given task [docs/specification.mdx:91-97](), [docs/skill-creation/optimizing-descriptions.mdx:7-15]().

Optional fields include `license`, `compatibility` (for environment requirements like `Python 3.14+` or specific system packages), `metadata` (arbitrary key-value mapping), and `allowed-tools` (experimental field for pre-approved tool access) [docs/specification.mdx:110-174]().

### Instructions (Body)
The Markdown body follows the frontmatter. It contains the procedural knowledge the agent needs. The specification recommends including step-by-step instructions, examples of inputs/outputs, and common edge cases [docs/specification.mdx:176-186](). Creators are encouraged to move detailed reference material to separate files to keep the main `SKILL.md` under 500 lines [docs/specification.mdx:222-223]().

**Sources:** [docs/specification.mdx:21-56](), [docs/specification.mdx:176-186](), [docs/skill-creation/optimizing-descriptions.mdx:7-15]()

## Progressive Disclosure Model

Agent Skills use a three-phase "Progressive Disclosure" model to manage the agent's context window efficiently. This prevents the agent from being overwhelmed by too many instructions at once [README.md:32-43]().

| Phase | What is Loaded | When | Token Cost |
| :--- | :--- | :--- | :--- |
| **1. Discovery** | `name` and `description` | Session startup | ~50-100 tokens per skill |
| **2. Activation** | Full `SKILL.md` body | Task matches description | < 5000 tokens (recommended) |
| **3. Execution** | Files in `scripts/`, `references/`, etc. | Referenced in instructions | Varies |

**Sources:** [docs/specification.mdx:214-223](), [docs/client-implementation/adding-skills-support.mdx:18-31](), [README.md:32-43]()

### Disclosure Flow Logic

This diagram illustrates how an agent moves from "knowing about" a skill to "executing" it using the progressive disclosure phases.

```mermaid
sequenceDiagram
    participant A as AI Agent
    participant FS as Filesystem (SKILL.md)
    participant R as Resources (scripts/assets)

    Note over A, FS: Phase 1: Discovery (Startup)
    A->>FS: Read YAML Frontmatter (name, description)
    A->>A: Register skill in Catalog

    Note over A, FS: Phase 2: Activation (Task Match)
    A->>A: Task matches description in Catalog
    A->>FS: Read full SKILL.md Markdown Body
    A->>A: Load instructions into context

    Note over A, R: Phase 3: Execution (On-demand)
    A->>A: Follow instructions
    opt If resource needed
        A->>R: Read scripts/extract.py or references/REFERENCE.md
    end
```

**Sources:** [README.md:32-43](), [docs/client-implementation/adding-skills-support.mdx:18-31](), [docs/specification.mdx:214-235]()

## Validation

Skills can be validated using the `skills-ref` reference library [docs/specification.mdx:237-239](). Validation ensures that the `SKILL.md` file follows the YAML schema, the `name` field adheres to constraints, and directory structures are correct.

```bash
# Example validation using the reference library
skills-ref validate ./my-skill
```

**Sources:** [docs/specification.mdx:237-244]()

---

