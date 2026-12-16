<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 6 Specialized Domain Guides · fetched 2026-11-13 -->

# Specialized Domain Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document provides an overview of the **specialized domain expertise** embedded within the `claude-code-workflows` system. Specialized domains represent areas requiring deep technical knowledge beyond general software development, including reverse engineering, LLM application development, Temporal workflow testing, .NET backend patterns, monorepo management, and advanced testing strategies.

This page covers the architecture, organization, and access patterns for specialized domain expertise. For multi-agent workflow orchestration using specialized agents, see [Multi-Agent Workflows](#5). For plugin installation and basic usage, see [Getting Started](#3).

**Sources:** [README.md:1-20](), [README.md:117-122]()

---

## What are Specialized Domains?

Specialized domains differ from general development in three key dimensions:

| Dimension | General Development | Specialized Domains |
|-----------|---------------------|---------------------|
| **Knowledge Depth** | Broad framework knowledge (React, Django, FastAPI) | Deep system internals (memory barriers, cache coherency, protocol reverse engineering) |
| **Learning Curve** | Weeks to months | Months to years |
| **Documentation** | Framework docs, Stack Overflow | Academic papers, RFCs, C4 architecture diagrams, hardware datasheets |
| **Error Impact** | Bugs, performance issues | Security vulnerabilities, hardware damage, data corruption, undefined behavior |
| **Tooling** | IDEs, debuggers, linters | Disassemblers, Temporal SDKs, specialized frameworks (LangGraph, Turborepo) |

**Specialized domains in this system:**

1.  **Reverse Engineering & Security Analysis** - Binary analysis, malware research, firmware security, protocol reverse engineering.
2.  **LLM Application Development** - RAG systems, prompt engineering, vector databases, AI evaluation frameworks.
3.  **Temporal Workflow Testing** - Distributed workflow orchestration, replay testing, event sourcing, deterministic validation.
4.  **.NET Backend Architecture** - Clean Architecture, Repository/Service patterns, EF Core vs Dapper, Result types.
5.  **Monorepo Management** - Turborepo/Nx optimization, caching strategies, affected detection, build graph analysis.
6.  **Advanced Testing Patterns** - E2E testing (Playwright), SQL optimization, debugging strategies, error handling patterns.
7.  **AI Image Generation** - MeiGen AI Design, MCP server setup, and multi-direction generation.
8.  **Brand Landing Page Generation** - Brand discovery, design system translation, visual feedback, and delivery bundle generation.

**Sources:** [README.md:1-20](), [.claude-plugin/marketplace.json:183-194](), [.claude-plugin/marketplace.json:200-211](), [.claude-plugin/marketplace.json:212-223](), [.claude-plugin/marketplace.json:224-235](), [.claude-plugin/marketplace.json:236-247](), [.claude-plugin/marketplace.json:248-259](), [.claude-plugin/marketplace.json:260-271]()

---

## Architecture of Specialized Domain Expertise

Specialized knowledge is organized into three layers following a progressive disclosure architecture to ensure token efficiency.

### Knowledge Layer to Code Entity Mapping
The following diagram bridges the conceptual "Natural Language Space" of specialized domains to the "Code Entity Space" of the repository.

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        UI["'Analyze this binary for vulnerabilities'"]
        UI2["'Generate a brand landing page'"]
    end

    subgraph "Code Entity Space (claude-code-workflows/)"
        subgraph "Layer 1: Agent Definitions (Always Loaded)"
            RE_A["plugins/security-scanning/agents/security-auditor.md"]
            BLP_A["plugins/brand-landingpage/agents/brand-designer.md"]
        end
        
        subgraph "Layer 2: Skills (Activated on Match)"
            SAST_S["plugins/security-scanning/skills/sast-configuration/skill.md"]
            BLP_S["plugins/brand-landingpage/skills/brand-discovery/skill.md"]
        end
        
        subgraph "Layer 3: Resources (Loaded on Demand)"
            RE_R["plugins/security-scanning/skills/sast-configuration/resources/sast_rules.md"]
            BLP_R["plugins/brand-landingpage/skills/brand-discovery/resources/interview_questions.md"]
        end
    end

    UI -->|"Matches Trigger"| RE_A
    RE_A -->|"Activates"| SAST_S
    SAST_S -->|"Fetches"| RE_R

    UI2 -->|"Matches Trigger"| BLP_A
    BLP_A -->|"Activates"| BLP_S
    BLP_S -->|"Fetches"| BLP_R
```

**Token Efficiency:**
-   **Layer 1 (Metadata):** Always loaded for discovery. [README.md:38-39]()
-   **Layer 2 (Instructions):** Core guidance loaded when activated by keywords. [README.md:38-39]()
-   **Layer 3 (Resources):** Examples and templates loaded only on explicit demand. [README.md:38-39]()

**Sources:** [README.md:38-39](), [plugins/security-scanning/agents/security-auditor.md:1-40](), [plugins/security-scanning/skills/sast-configuration/skill.md:1-30](), [plugins/security-scanning/skills/sast-configuration/resources/sast_rules.md:1-10](), [plugins/brand-landingpage/agents/brand-designer.md:1-40](), [plugins/brand-landingpage/skills/brand-discovery/skill.md:1-30](), [plugins/brand-landingpage/skills/brand-discovery/resources/interview_questions.md:1-10]()

---

## Domain Classification

The repository organizes its 80 focused plugins into specialized categories to facilitate discovery.

### Specialized Domain Orchestration Diagram
This diagram shows how specialized agents and commands from different files coordinate during a domain-specific task, specifically for the `brand-landingpage` plugin.

```mermaid
graph LR
    subgraph "Domain: Brand Landing Page Generation"
        BLP_CMD["plugins/brand-landingpage/commands/generate-landing-page.md"]
        BLP_AGENT["plugins/brand-landingpage/agents/brand-designer.md"]
        BLP_SKILL_DISC["plugins/brand-landingpage/skills/brand-discovery/skill.md"]
        BLP_SKILL_DESIGN["plugins/brand-landingpage/skills/design-system-translation/skill.md"]
        BLP_SKILL_FEEDBACK["plugins/brand-landingpage/skills/visual-feedback-loop/skill.md"]
        BLP_SKILL_DELIVERY["plugins/brand-landingpage/skills/delivery-bundle-generation/skill.md"]
    end

    subgraph "Domain: AI Image Generation"
        MEIGEN_AGENT["plugins/meigen-ai-design/agents/meigen-designer.md"]
        MEIGEN_SKILL_PROMPT["plugins/meigen-ai-design/skills/prompt-crafting/skill.md"]
    end

    BLP_CMD -->|"Initiates Workflow"| BLP_AGENT
    BLP_AGENT -->|"Executes"| BLP_SKILL_DISC
    BLP_SKILL_DISC -->|"Informs"| BLP_SKILL_DESIGN
    BLP_SKILL_DESIGN -->|"Requests Image Assets"| MEIGEN_AGENT
    MEIGEN_AGENT -->|"Uses"| MEIGEN_SKILL_PROMPT
    MEIGEN_AGENT -->|"Returns Assets"| BLP_SKILL_DESIGN
    BLP_SKILL_DESIGN -->|"Generates"| BLP_SKILL_FEEDBACK
    BLP_SKILL_FEEDBACK -->|"Refines"| BLP_SKILL_DESIGN
    BLP_SKILL_DESIGN -->|"Finalizes"| BLP_SKILL_DELIVERY
```

**Sources:** [.claude-plugin/marketplace.json:260-271](), [.claude-plugin/marketplace.json:248-259](), [plugins/brand-landingpage/commands/generate-landing-page.md:1-50](), [plugins/brand-landingpage/agents/brand-designer.md:1-40](), [plugins/brand-landingpage/skills/brand-discovery/skill.md:1-30](), [plugins/brand-landingpage/skills/design-system-translation/skill.md:1-30](), [plugins/brand-landingpage/skills/visual-feedback-loop/skill.md:1-30](), [plugins/brand-landingpage/skills/delivery-bundle-generation/skill.md:1-30](), [plugins/meigen-ai-design/agents/meigen-designer.md:1-40](), [plugins/meigen-ai-design/skills/prompt-crafting/skill.md:1-30]()

---

## Major Specialized Domain Categories

### .NET Backend Architecture & Patterns (6.1)
This guide provides comprehensive information on .NET backend development, focusing on architectural best practices and common patterns. It covers topics such as Clean Architecture, the Repository/Service patterns, and the strategic choice between EF Core and Dapper for data access. It also delves into implementing robust Result types for error handling and effective dependency injection strategies.
-   **For details, see [.NET Backend Architecture & Patterns](#6.1)**

### Temporal Workflow Testing Strategies (6.2)
This guide offers a complete overview of testing strategies for Temporal workflows, which are crucial for building reliable distributed systems. It details techniques for unit testing with time-skipping, integration testing with mocked activities, and replay testing to ensure workflow determinism and correctness.
-   **For details, see [Temporal Workflow Testing Strategies](#6.2)**

### Reverse Engineering & Security Analysis (6.3)
This technical guide explores methodologies for reverse engineering and security analysis. It covers firmware analysis, malware analysis, binary reverse engineering techniques, understanding and countering anti-reversing measures, and broader security research methodologies.
-   **For details, see [Reverse Engineering & Security Analysis](#6.3)**

### LLM Application Development & Prompt Engineering (6.4)
This guide focuses on building production-ready Large Language Model (LLM) applications. It includes detailed sections on Retrieval-Augmented Generation (RAG) systems, prompt optimization techniques, chain-of-thought patterns, state management with LangGraph, and metrics for evaluating AI performance.
-   **For details, see [LLM Application Development & Prompt Engineering](#6.4)**

### Monorepo Management & Build Optimization (6.5)
This technical guide addresses the complexities of managing monorepos. It covers architectural considerations with tools like Turborepo and Nx, strategies for caching, affected detection to optimize build times, and overall CI/CD optimization within a monorepo context.
-   **For details, see [Monorepo Management & Build Optimization](#6.5)**

### Advanced Testing Patterns (6.6)
This comprehensive guide covers advanced testing patterns to ensure software quality. It includes End-to-End (E2E) testing with frameworks like Playwright and Cypress, SQL optimization techniques, effective debugging strategies, robust error handling patterns, and advanced testing methodologies specific to Python.
-   **For details, see [Advanced Testing Patterns](#6.6)**

### MeiGen AI Image Generation (6.7)
This technical guide details the MeiGen AI Design plugin, focusing on AI-powered image generation. It covers the setup of the MCP server, configuration of various providers (MeiGen Cloud, ComfyUI, OpenAI-compatible APIs), gallery research, prompt crafting, and the implementation of parallel multi-direction image generation workflows.
-   **For details, see [MeiGen AI Image Generation](#6.7)**

### Brand Landing Page Generation (6.8)
This technical guide explains the `brand-landingpage` plugin, which automates the creation of brand landing pages. It details the brand discovery interview workflow, the translation of brand adjectives into Stitch design system parameters, implementing visual feedback loops, managing iteration patterns, and generating the final delivery bundle.
-   **For details, see [Brand Landing Page Generation](#6.8)**

---

## Summary: Specialized Domain Architecture

The specialized domain system provides:

1.  **Deep Expertise:** 185 specialized agents organized across 25 categories. [README.md:1-20]()
2.  **Token Efficiency:** Three-tier progressive disclosure (Metadata -> Instructions -> Resources). [README.md:38-39]()
3.  **Flexible Model Assignment:** Strategic use of Claude Opus for architecture/security and Sonnet for implementation. [README.md:1-20]()
4.  **Integration:** Specialized agents work seamlessly with 16 multi-agent orchestrators like `full-stack-orchestration`. [README.md:1-20]()

**Sources:** [README.md:1-20](), [README.md:38-39]()

---

