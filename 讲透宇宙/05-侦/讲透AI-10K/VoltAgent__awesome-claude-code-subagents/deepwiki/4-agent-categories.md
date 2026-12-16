<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 4 Agent Categories · fetched 2026-11-19 -->

# Agent Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document provides a high-level overview of the ten agent categories that organize the 130+ specialized subagents in this repository. Each category groups agents with related responsibilities, technical domains, and tool permissions, enabling developers to quickly locate the appropriate specialist for their needs.

The repository structure maps these categories to dedicated directories under `categories/`, which are also packaged as individual plugins for the Claude Code marketplace.

## Category Organization

The subagent ecosystem is structured into ten distinct categories. This taxonomic organization implements separation of concerns while enabling cross-category collaboration through orchestration agents.

**Category Directory Structure**

```mermaid
graph TB
    Root["categories/"]
    
    Root --> Cat01["01-core-development/<br/>Plugin: voltagent-core-dev"]
    Root --> Cat02["02-language-specialists/<br/>Plugin: voltagent-lang"]
    Root --> Cat03["03-infrastructure/<br/>Plugin: voltagent-infra"]
    Root --> Cat04["04-quality-security/<br/>Plugin: voltagent-qa-sec"]
    Root --> Cat05["05-data-ai/<br/>Plugin: voltagent-data-ai"]
    Root --> Cat06["06-developer-experience/<br/>Plugin: voltagent-dev-exp"]
    Root --> Cat07["07-specialized-domains/<br/>Plugin: voltagent-domains"]
    Root --> Cat08["08-business-product/<br/>Plugin: voltagent-biz"]
    Root --> Cat09["09-meta-orchestration/<br/>Plugin: voltagent-meta"]
    Root --> Cat10["10-research-analysis/<br/>Plugin: voltagent-research"]
    
    Cat01 --> Ex01["api-designer.md<br/>backend-developer.md<br/>frontend-developer.md"]
    Cat02 --> Ex02["typescript-pro.md<br/>powershell-7-expert.md<br/>rails-expert.md"]
    Cat09 --> Ex09["agent-installer.md<br/>context-manager.md<br/>task-distributor.md"]
```

Sources: [README.md:105-209](), [.claude-plugin/marketplace.json:11-92]()

## Category Summary

| Category | Plugin Identifier | Primary Focus | Storage Path |
|----------|-------------------|---------------|--------------|
| **01. Core Development** | `voltagent-core-dev` | Essential dev tasks: API, frontend, backend, mobile | `categories/01-core-development/` |
| **02. Language Specialists** | `voltagent-lang` | Deep expertise in 26+ languages and frameworks | `categories/02-language-specialists/` |
| **03. Infrastructure** | `voltagent-infra` | DevOps, Cloud (AWS/Azure/GCP), Kubernetes, SRE | `categories/03-infrastructure/` |
| **04. Quality & Security** | `voltagent-qa-sec` | Testing, security auditing, QA automation | `categories/04-quality-security/` |
| **05. Data & AI** | `voltagent-data-ai` | Data engineering, ML, LLM architecture, MLOps | `categories/05-data-ai/` |
| **06. Developer Experience** | `voltagent-dev-exp` | Tooling, CLI, MCP servers, documentation, DX | `categories/06-developer-experience/` |
| **07. Specialized Domains** | `voltagent-domains` | Blockchain, IoT, Fintech, M365 Admin | `categories/07-specialized-domains/` |
| **08. Business & Product** | `voltagent-biz` | Product strategy, UX research, project management | `categories/08-business-product/` |
| **09. Meta & Orchestration** | `voltagent-meta` | Multi-agent coordination and workflow automation | `categories/09-meta-orchestration/` |
| **10. Research & Analysis** | `voltagent-research` | Market research, competitive analysis, forecasting | `categories/10-research-analysis/` |

Sources: [.claude-plugin/marketplace.json:11-92](), [README.md:105-209]()

## Category Descriptions

### 01. Core Development
Essential development subagents for everyday coding tasks. This category covers the standard architectural layers of modern software applications.
- **Key Agents:** `api-designer`, `backend-developer`, `frontend-developer`, `mobile-developer`, `fullstack-developer`.
- **Purpose:** End-to-end feature development and system architecture.
- **Details:** For details, see [Core Development](#4.1).

Sources: [README.md:107-123](), [.claude-plugin/marketplace.json:13-19]()

### 02. Language Specialists
Language-specific experts with deep framework knowledge. This is the largest category, providing specialized syntax and idiomatic patterns for over 26 environments.
- **Key Agents:** `typescript-pro`, `powershell-7-expert`, `rails-expert`, `golang-pro`, `rust-expert`.
- **Purpose:** Deep-dive implementation using language-specific best practices.
- **Details:** For details, see [Language Specialists](#4.2).

Sources: [README.md:124-150](), [.claude-plugin/marketplace.json:21-27]()

### 03. Infrastructure
DevOps, cloud, and deployment specialists. These agents manage the lifecycle of the environment where code runs.
- **Key Agents:** `azure-infra-engineer`, `kubernetes-specialist`, `terraform-engineer`, `aws-expert`.
- **Purpose:** Infrastructure as Code (IaC), CI/CD, and cloud platform management.
- **Details:** For details, see [Infrastructure](#4.3).

Sources: [README.md:152-168](), [.claude-plugin/marketplace.json:29-35]()

### 04. Quality & Security
Testing, security, and code quality experts. These agents act as quality gates and auditors for the codebase.
- **Key Agents:** `code-reviewer`, `security-auditor`, `qa-automation-expert`, `penetration-tester`.
- **Purpose:** Ensuring code excellence, security compliance, and robust test coverage.
- **Details:** For details, see [Quality & Security](#4.4).

Sources: [README.md:170-186](), [.claude-plugin/marketplace.json:37-43]()

### 05. Data & AI
Data engineering, Machine Learning, and AI specialists covering the full data lifecycle.
- **Key Agents:** `data-engineer`, `ml-engineer`, `llm-architect`, `postgres-pro`.
- **Purpose:** Building data pipelines, training models, and optimizing database performance.
- **Details:** For details, see [Data & AI](#4.5).

Sources: [README.md:188-204](), [.claude-plugin/marketplace.json:45-51]()

### 06. Developer Experience
Tooling and developer productivity experts. These agents focus on the "meta" task of improving the development environment itself.
- **Key Agents:** `mcp-developer`, `powershell-module-architect`, `documentation-engineer`, `cli-builder`.
- **Purpose:** Build optimization, creating CLI tools, and implementing Model Context Protocol (MCP) servers.
- **Details:** For details, see [Developer Experience](#4.6).

Sources: [README.md:206-222](), [.claude-plugin/marketplace.json:53-59]()

### 07. Specialized Domains
Domain-specific technology experts for vertical industries and specific platform ecosystems.
- **Key Agents:** `m365-admin`, `blockchain-developer`, `iot-engineer`, `fintech-expert`.
- **Purpose:** Handling niche technical requirements like smart contracts, embedded systems, or enterprise SaaS admin.
- **Details:** For details, see [Specialized Domains](#4.7).

Sources: [README.md:224-240](), [.claude-plugin/marketplace.json:61-67]()

### 08. Business & Product
Product, legal, and business specialists bridging the gap between code and business value.
- **Key Agents:** `product-manager`, `business-analyst`, `ux-researcher`, `scrum-master`.
- **Purpose:** Strategy, requirements gathering, and project management.
- **Details:** For details, see [Business & Product](#4.8).

Sources: [README.md:242-258](), [.claude-plugin/marketplace.json:69-75]()

### 09. Meta & Orchestration
Agent coordination and meta-programming specialists. These agents manage the interaction between other subagents.
- **Key Agents:** `agent-installer`, `context-manager`, `multi-agent-coordinator`, `task-distributor`.
- **Purpose:** Orchestrating complex workflows and managing the global state/context of the project.
- **Details:** For details, see [Meta & Orchestration](#4.9).

Sources: [README.md:260-271](), [.claude-plugin/marketplace.json:77-83]()

### 10. Research & Analysis
Information retrieval and analysis specialists for market and technical research.
- **Key Agents:** `research-analyst`, `competitive-analyst`, `trend-forecaster`, `search-specialist`.
- **Purpose:** Validating ideas, analyzing market trends, and competitive intelligence.
- **Details:** For details, see [Research & Analysis](#4.10).

Sources: [README.md:273-285](), [.claude-plugin/marketplace.json:85-91]()

## Cross-Category Collaboration

While agents are categorized for organization, they frequently collaborate across boundaries. The `voltagent-meta` plugin provides the necessary orchestration to bridge these domains.

**Multi-Agent Workflow Pattern**

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Prompt"]
    end

    subgraph "Orchestration Layer (voltagent-meta)"
        MAC["multi-agent-coordinator.md"]
        CM["context-manager.md"]
    end

    subgraph "Code Entity Space"
        API["api-designer.md"]
        BE["backend-developer.md"]
        TS["typescript-pro.md"]
        Infra["azure-infra-engineer.md"]
    end

    User --> MAC
    MAC --> CM
    CM -.-> |"Project Context"| MAC
    MAC --> API
    API --> BE
    BE --> TS
    BE --> Infra
```

Sources: [README.md:66](), [.claude-plugin/marketplace.json:77-83]()

---

