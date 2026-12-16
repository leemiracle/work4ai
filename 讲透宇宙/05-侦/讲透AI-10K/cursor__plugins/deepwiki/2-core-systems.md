<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · page 2 Core Systems · fetched 2026-11-19 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)
- [schemas/marketplace.schema.json](schemas/marketplace.schema.json)
- [schemas/plugin.schema.json](schemas/plugin.schema.json)
- [scripts/validate-plugins.mjs](scripts/validate-plugins.mjs)
- [third_party/finance/LICENSE](third_party/finance/LICENSE)

</details>



This document provides a high-level overview of the foundational systems that support plugin development, validation, and quality assurance within the `cursor/plugins` repository. These core systems establish structural contracts, automate validation via CI/CD pipelines, guide development through meta-tooling, supply runtime capabilities via the Cursor TypeScript SDK, and support platform integrations like Origin apps.

For detailed information, see the child pages:
- [Plugin Validation System](#2.1)
- [Create-Plugin Meta-System](#2.2)
- [Cursor SDK](#2.3)
- [Origin Apps Platform Skills](#2.4)

---

## 2.1. Plugin Validation System

All plugins and marketplace indexes are strictly governed by JSON schema definitions that enforce structural correctness, versioning constraints, and metadata compliance. Two primary schema files establish these contracts:

| Schema File | Purpose | Validates |
| :--- | :--- | :--- |
| `schemas/plugin.schema.json` | Defines individual plugin manifests | Each plugin's `.cursor-plugin/plugin.json` [schemas/plugin.schema.json:1-196]() |
| `schemas/marketplace.schema.json` | Defines the central registry | `.cursor-plugin/marketplace.json` [schemas/marketplace.schema.json:1-115]() |

The validation process is fully automated via the `scripts/validate-plugins.mjs` script, which loads these schemas using `ajv` and `ajv-formats` [scripts/validate-plugins.mjs:1-26](), checks marketplace entries [scripts/validate-plugins.mjs:34-49](), verifies plugin source directories and manifests [scripts/validate-plugins.mjs:52-85](), and ensures naming consistency and version parity [scripts/validate-plugins.mjs:87-145](). This validation runs automatically on every pull request via GitHub Actions in `.github/workflows/validate-plugins.yml` [.github/workflows/validate-plugins.yml:1-35]().

```mermaid
graph TD
    subgraph "schemas/ [Code Entity Space]"
        PS["plugin.schema.json"]
        MS["marketplace.schema.json"]
        VAL["validate-plugins.mjs"]
    end
    
    subgraph "Manifests [Natural Language Space]"
        MKTP[".cursor-plugin/marketplace.json"]
        P1["plugin-a/.cursor-plugin/plugin.json"]
        P2["plugin-b/.cursor-plugin/plugin.json"]
    end
    
    VAL -->|"compiles against"| PS
    VAL -->|"compiles against"| MS
    PS -->|"validates structure of"| P1
    PS -->|"validates structure of"| P2
    MS -->|"validates structure of"| MKTP
    MKTP -->|"references via source"| P1
    MKTP -->|"references via source"| P2
```

For a deep dive into schema definitions, AJV integration, and the CI/CD pipeline, see [Plugin Validation System](#2.1).

Sources: [schemas/plugin.schema.json:1-196](), [schemas/marketplace.schema.json:1-115](), [scripts/validate-plugins.mjs:1-154](), [.github/workflows/validate-plugins.yml:1-35]()

---

## 2.2. Create-Plugin Meta-System

The `create-plugin` system provides self-hosting meta-tooling that assists developers throughout the entire plugin development lifecycle, from initial scaffolding (`create-plugin-scaffold`) to final quality review (`review-plugin-submission`). 

### Core Components and Workflow
- **`plugin-architect` Agent**: Recommends the optimal component mix and directory layout for new plugin ideas.
- **`create-plugin-scaffold` Skill**: Generates the complete file tree, manifest templates, and base assets in local directories.
- **`plugin-quality-gates` Rule**: Enforces design best practices (such as relative paths and strict frontmatter requirements) during authoring.
- **`review-plugin-submission` Skill**: Performs automated and heuristic audits of plugin bundles for marketplace readiness.

```mermaid
graph LR
    subgraph "Meta-System Components [Code Entity Space]"
        ARCH["plugin-architect.md"]
        SCAF["create-plugin-scaffold/SKILL.md"]
        GATE["plugin-quality-gates.mdc"]
        REV["review-plugin-submission/SKILL.md"]
    end
    
    subgraph "Developer Lifecycle [Natural Language Space]"
        PLAN["Planning Phase"]
        GEN["Generation Phase"]
        EDIT["Authoring Phase"]
        AUDIT["Pre-submission Audit"]
    end
    
    PLAN --> ARCH
    GEN --> SCAF
    EDIT --> GATE
    AUDIT --> REV
    
    SCAF -->|"scaffolds"| P_DIR["~/.cursor/plugins/local/<plugin-name>/"]
```

For comprehensive documentation on scaffolding, agents, quality gates, and the development lifecycle, see [Create-Plugin Meta-System](#2.2).

Sources: [schemas/plugin.schema.json:1-196]()

---

## 2.3. Cursor SDK

The `@cursor/sdk` TypeScript library supplies the runtime foundation for advanced agentic plugins like `orchestrate`. It abstracts low-level communication details and manages complex multi-turn reasoning loops.

### Key Capabilities
- **Invocation Patterns**: Supports high-level one-shot prompting (`Agent.prompt`), explicit session creation and message sending (`Agent.create` + `Agent.send`), and durable session resumption (`Agent.resume`).
- **Runtime & Auth**: Manages local versus cloud execution environments, API authentication tokens, and stream parsing.
- **Model Context Protocol (MCP)**: Configures and provisions external tool servers defined in plugin manifests [schemas/plugin.schema.json:114-117]().

```mermaid
graph TD
    subgraph "Cursor SDK [Code Entity Space]"
        SDK["@cursor/sdk"]
        MCP_CFG["mcpServers"]
        VAR_CFG["variables"]
    end

    subgraph "Execution Contexts [Natural Language Space]"
        LOCAL["Local Runtime"]
        CLOUD["Cloud Runtime"]
        MCP["MCP Tools (GitHub, Slack, etc.)"]
    end

    SDK --> MCP_CFG
    SDK --> VAR_CFG
    
    MCP_CFG -->|"connects to"| MCP
    VAR_CFG -->|"configures"| LOCAL
    VAR_CFG -->|"configures"| CLOUD
```

For detailed usage patterns, error handling, streaming, and integration examples, see [Cursor SDK](#2.3).

Sources: [schemas/plugin.schema.json:96-117]()

---

## 2.4. Origin Apps Platform Skills

The `origin-apps` plugin supplies platform-level integration capabilities for connecting external services and legacy applications into Cursor Origin.

### Key Capabilities
- **`origin-api` Skill**: Routes requests to live Cursor Origin documentation, handles native vs. mirrored repository inspection, validates webhook signatures, and manages permission scopes.
- **`port-github-app-to-origin` Skill**: Inspects third-party source applications, maps specifications, and generates `ORIGIN-PORTING-BRIEF.md` and `ORIGIN-FEEDBACK.md` artifacts.
- **Dual Manifests**: Supports dual Cursor and Claude plugin manifests for cross-platform compatibility.

For detailed documentation on routing, webhook verification, porting workflows, and manifests, see [Origin Apps Platform Skills](#2.4).

Sources: [schemas/plugin.schema.json:1-196]()

---

