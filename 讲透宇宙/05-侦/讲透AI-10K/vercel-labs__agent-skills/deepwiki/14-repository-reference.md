<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 14 Repository Reference · fetched 2026-11-19 -->

# Repository Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



This page provides technical reference information for the `vercel-labs/agent-skills` repository. It documents the directory structure, configuration files, build artifacts, and development commands used to create, validate, and package AI agent skills.

For information about the conceptual architecture of skills, see [Agent Skills Framework](#3). For details about creating new skills, see [Creating a New Skill](#3.5). For skill-specific implementation details, see [react-best-practices Skill](#4), [vercel-deploy-claimable Skill](#5), or [vercel-optimize Skill](#10).

---

## Directory Structure

The repository is organized as a monorepo containing multiple skills, each packaged as a self-contained unit with instructions, scripts, and reference materials.

### Top-Level Organization

```
agent-skills/
├── skills/                    # Skill packages
│   ├── react-best-practices/
│   ├── react-native-skills/
│   ├── react-view-transitions/
│   ├── vercel-optimize/
│   ├── vercel-deploy-claimable/
│   ├── deploy-to-vercel/
│   ├── vercel-cli-with-tokens/
│   ├── web-design-guidelines/
│   └── writing-guidelines/
├── packages/                  # Build tooling and shared logic
├── README.md                  # Repository overview
├── package.json               # Workspace configuration
└── .gitignore                 # Git exclusions
```

Sources: [README.md:9-192](), [AGENTS.md:14-22]()

### Skill Directory Organization

Each skill follows a standardized structure to ensure consistent agent integration. Skills can be purely instructional (markdown-based) or active (containing executable scripts).

**Diagram: Skill Directory Organization**

```mermaid
graph TB
    subgraph "skill-directory-root/"
        SKILL["SKILL.md<br/>(Primary Interface)"]
        Scripts["scripts/<br/>(Executable logic)"]
        Refs["references/<br/>(Supporting docs)"]
        Lib["lib/<br/>(Shared code)"]
        
        subgraph "Instructional-Build-Pattern"
            Rules["rules/<br/>(Source markdown)"]
            Sections["_sections.md<br/>(Metadata)"]
            AGENTS["AGENTS.md<br/>(Generated output)"]
        end
        
        subgraph "Active-Skill-Pattern"
            DeploySh["scripts/deploy.sh"]
            SignalsMjs["scripts/collect-signals.mjs"]
        end
    end
    
    SKILL --> |"Triggers"| Scripts
    SKILL --> |"Links to"| Refs
    Rules --> |"Compiled into"| AGENTS
    Sections --> |"Categorizes"| Rules
```

Sources: [AGENTS.md:11-22](), [CLAUDE.md:11-22]()

### Skill Pattern Variations

The repository utilizes three primary structural patterns:

1.  **Instructional Skills**: Large rule-sets like `react-best-practices` or `react-native-skills` that use a build system to compile many small markdown files into a single `AGENTS.md` [AGENTS.md:9-22]().
2.  **Active Skills**: Skills like `vercel-deploy-claimable` or `vercel-optimize` that center around executable bash or Node.js scripts [README.md:178-184]().
3.  **Dynamic Skills**: Skills like `web-design-guidelines` and `writing-guidelines` that fetch rules from external GitHub sources at runtime [skills/writing-guidelines/SKILL.md:14-29]().

For details, see [Directory Structure](#14.1).

---

## Configuration Files

Configuration files control skill metadata, build behavior, and runtime parameters.

### Skill Metadata and Config

The framework relies on standardized metadata for discovery and execution:

*   **SKILL.md Frontmatter**: Contains the skill `name` and `description`. The description is critical for agent trigger matching [AGENTS.md:32-36]().
*   **metadata.json**: Defines versioning and organizational ownership for compiled skills [skills/react-best-practices/README.md:12-13]().
*   **_sections.md**: Used by the build system to define category headers and sorting order for instructional skills.

### Runtime Configuration

*   **.claude/settings.local.json**: Stores local configuration for deployment skills [README.md:52-80]().
*   **Environment Variables**: Skills like `vercel-cli-with-tokens` look for `VERCEL_TOKEN`, `VERCEL_PROJECT_ID`, and `VERCEL_ORG_ID` to bypass interactive prompts.

For details, see [Configuration Files](#14.2).

---

## Development Commands

The repository provides a suite of `pnpm` scripts located in the `build` package to manage the lifecycle of instructional skills.

### Command Reference

| Command | Purpose | Output |
| :--- | :--- | :--- |
| `pnpm build` | Compiles source rules into `AGENTS.md` | `AGENTS.md` |
| `pnpm validate` | Checks rules for required frontmatter and examples | Validation report |
| `pnpm extract-tests` | Generates JSON test cases from code examples | `test-cases.json` |
| `pnpm migrate` | Updates skill structures to latest framework version | Updated files |
| `pnpm dev` | Runs build and validation in watch mode | Live updates |

Sources: [skills/react-best-practices/README.md:103-108]()

**Diagram: Build Pipeline Logic**

```mermaid
graph LR
    subgraph "InputSpace"
        R["rules/*.md"]
        S["_sections.md"]
        M["metadata.json"]
    end
    
    subgraph "CodeEntitySpace"
        BC["build-all.mjs"]
        VC["validate-rules.mjs"]
        EC["extract-tests.mjs"]
    end
    
    subgraph "OutputSpace"
        A["AGENTS.md"]
        T["test-cases.json"]
    end
    
    R & S & M --> BC
    BC --> A
    A --> VC
    R --> EC
    EC --> T
```

Sources: [skills/react-best-practices/README.md:18-36](), [AGENTS.md:71-80]()

For details, see [Development Commands](#14.3).

---

