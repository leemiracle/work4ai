<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [tests/clis/firecrawl-crawl-inspection.test.cjs](tests/clis/firecrawl-crawl-inspection.test.cjs)
- [tools/clis/README.md](tools/clis/README.md)
- [tools/clis/firecrawl.js](tools/clis/firecrawl.js)
- [tools/integrations/firecrawl.md](tools/integrations/firecrawl.md)
- [tools/integrations/rowbound.md](tools/integrations/rowbound.md)
- [tools/integrations/scrapecreators.md](tools/integrations/scrapecreators.md)

</details>



This page explains the fundamental concepts underlying the `marketingskills` repository: what skills are, how they're structured as markdown files, how they integrate with product context, and how they reference each other to form complex workflows. 

For installation and basic usage of skills, see [Getting Started](#2). For the complete catalog of available skills and their detailed documentation, see [Skills Reference](#4). For information about CLI tools, see [CLI Tools & Integrations Reference](#5).

---

## What is a Skill

Skills in this repository are **markdown-based knowledge modules** designed for consumption by AI coding assistants (Claude Code, Cursor, Windsurf, etc.). They provide specialized expertise for specific marketing tasks without executing code themselves. When an AI agent processes a skill file, it gains access to frameworks, best practices, benchmarks, and workflows for that marketing domain.

For details, see [What is a Skill](#3.1).

**Sources:** [AGENTS.md:7-12]()

### Distinction: Skills vs. CLI Tools

```mermaid
graph LR
    subgraph "Skills Layer [skills/]"
        SKILL["SKILL.md<br/>(e.g., skills/churn-prevention/SKILL.md)"]
        REFS["Reference Documents<br/>(references/*.md)"]
        SKILL --> REFS
    end
    
    subgraph "Tools Layer [tools/clis/]"
        CLI["CLI Tool<br/>(e.g., tools/clis/meta-ads.js)"]
        API["External API<br/>(e.g., Meta Graph API)"]
        CLI --> API
    end
    
    USER["User Request"] --> AGENT["AI Agent"]
    AGENT --> SKILL
    SKILL -.->|"References for<br/>implementation guidance"| CLI
    SKILL -->|"Provides knowledge"| AGENT
    AGENT -->|"Generates recommendations"| USER
    
    USER2["User"] -.->|"Manual execution"| CLI
    CLI -->|"Executes actions"| API
```

**Diagram: Skills provide knowledge, CLI tools execute actions**

Skills contain frameworks and strategies (knowledge layer) while CLI tools provide executable integrations with external services (execution layer). Skills may reference CLI tools to inform implementation recommendations, but never invoke them directly. For more on the tools architecture, see [CLI Tools & Integrations Reference](#5).

**Sources:** [AGENTS.md:20-32](), [tools/clis/README.md:1-12]()

---

## Skill File Format

Each skill is contained in a directory under `skills/` with a standardized structure. Every skill requires a valid `SKILL.md` featuring YAML frontmatter (`name`, `description`, version metadata) and a body kept under 500 lines. Optional subfolders include `references/`, `assets/`, `scripts/`, and `evals/`. Validation is enforced via `validate-skills.sh` and version checks.

For details, see [Skill File Format](#3.2).

**Sources:** [AGENTS.md:73-114]()

### SKILL.md Format

```mermaid
graph TB
    SKILL["SKILL.md"]
    
    subgraph "Frontmatter (YAML)"
        NAME["name: skill-name"]
        DESC["description: Trigger phrases and scope"]
        METADATA["metadata: {version}"]
    end
    
    subgraph "Content Sections"
        OVERVIEW["# Skill Title<br/>Expert persona and goals"]
        BEFORE["## Before Starting<br/>Context check & gathering"]
        PROCESS["## Methodology/Frameworks<br/>Step-by-step instructions"]
        REFS["## Related Skills<br/>Cross-references"]
    end
    
    SKILL --> NAME
    SKILL --> DESC
    SKILL --> METADATA
    SKILL --> OVERVIEW
    SKILL --> BEFORE
    SKILL --> PROCESS
    SKILL --> REFS
```

**Diagram: Standard SKILL.md file structure**

**Sources:** [AGENTS.md:77-114]()

---

## Product Marketing Context

The `.agents/product-marketing.md` file serves as the foundational context for the repository. It documents product positioning, ICP (Ideal Customer Profile), brand voice, and a learnings ledger. Every drafting skill is instructed to read this file first to maintain deep brand alignment before generating content.

For details, see [Product Marketing Context](#3.3).

**Sources:** [AGENTS.md:7-10]()

---

## Skill Relationships

Skills reference and compose with each other through the 'Related Skills' pattern. The entire system forms a dependency graph rooted at the product-marketing context, allowing AI agents to hand off work cleanly between strategic planning, copywriting, SEO, CRO, and analytics modules.

For details, see [Skill Relationships](#3.4).

### Skill Relationships Map

```mermaid
graph TD
    PMC["product-marketing<br/>(The Foundation)"]
    
    subgraph "Category: SEO & Content"
        SAUDIT["seo-audit"]
        AISEO["ai-seo"]
        SARCH["site-architecture"]
    end

    subgraph "Category: CRO"
        PCRO["cro"]
        SCRO["signup"]
        OFFERS["offers"]
    end
    
    subgraph "Category: Strategy & Loops"
        PLAN["marketing-plan"]
        LOOPS["marketing-loops"]
        COUNCIL["marketing-council"]
    end

    PMC --> SAUDIT
    PMC --> PCRO
    PMC --> PLAN
    
    SAUDIT <--> AISEO
    PCRO <--> OFFERS
    PLAN --> LOOPS
    COUNCIL -.-> PLAN
```

**Diagram: High-level skill interdependencies**

**Sources:** [AGENTS.md:144-154]()

---

## Skill Evals System

The system includes automated evaluations defined in per-skill `evals.json` files. These structures contain prompts, expected outputs, and explicit assertions that lock agent behavior, prevent regressions, and verify trigger accuracy.

For details, see [Skill Evals System](#3.5).

**Sources:** [AGENTS.md:33-47]()

---

**Page Sources:**
- [AGENTS.md:1-192]()
- [tools/clis/README.md:1-50]()

---

