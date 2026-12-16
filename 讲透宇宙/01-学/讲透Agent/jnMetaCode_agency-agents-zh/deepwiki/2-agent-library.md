<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 2 Agent Library · fetched 2026-11-13 -->

# Agent Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [package.json](package.json)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)

</details>



The **Agent Library** is the core of `agency-agents-zh`, consisting of **193 specialized AI personas** designed to handle professional workflows across 17 distinct departments. Unlike generic prompt templates, these agents are defined by their specific identity, core missions, and strict operational rules, enabling them to deliver high-quality, consistent results within AI coding tools.

The library is a hybrid collection: it includes **147 translated agents** from the upstream project and **46 China-market original agents** specifically tailored for domestic platforms like Xiaohongshu, Douyin, WeChat, Feishu, and DingTalk.

### Departmental Structure

Agents are organized into directories based on their functional expertise. This structure is mirrored in the codebase and used by the conversion pipeline to generate tool-specific integrations.

| Department | Agent Count | Primary Focus |
| :--- | :--- | :--- |
| **Engineering** | 30 | Architecture, DevOps, Security, Embedded, and Mini-programs. |
| **Design** | 8 | UI/UX, Branding, and AI Image Prompting. |
| **Marketing** | 34 | Growth, SEO, and Platform-specific operations (CN & Global). |
| **Paid Media** | 7 | PPC, Ad Auditing, and Creative Strategy. |
| **Sales & Product** | 13 | Deal strategy, PM workflows, and behavioral nudges. |
| **Game Dev** | 20 | Unity, Unreal, Godot, and Narrative design. |
| **Specialized** | 34 | Blockchain, Legal, HR, Finance, and Academic roles. |
| **Testing & Support** | 17 | QA automation, Incident response, and Infrastructure. |

**Sources:** [README.md:14-19](), [AGENT-LIST.md:9-31]()

---

### Mapping Natural Language Personas to Code Entities

The following diagram illustrates how a natural language agent definition (Markdown) is transformed into technical entities across different AI tool integrations.

#### Persona Transformation Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        MD["Markdown Agent (.md)"]
        FM["YAML Frontmatter"]
        Body["Core Mission & Rules"]
    end

    subgraph "Code Entity Space"
        CS["convert.sh / convert.ps1"]
        IS["install.sh / install.ps1"]
        
        subgraph "Tool-Specific Outputs"
            OC["OpenClaw: SOUL.md + AGENTS.md"]
            CUR["Cursor: .mdc Rule"]
            AID["Aider: CONVENTIONS.md (Aggregated)"]
            GEM["Gemini: SKILL.md"]
        end
    end

    MD -->|Source| CS
    CS -->|get_field()| FM
    CS -->|get_body()| Body
    CS -->|Transformation| OC
    CS -->|Transformation| CUR
    CS -->|Transformation| AID
    CS -->|Transformation| GEM
    IS -->|Deployment| ToolDir["~/.claude/agents/ or .cursor/rules/"]
```
**Sources:** [scripts/convert.sh:63-74](), [scripts/install.sh:121-173](), [integrations/cursor/README.md:1-15]()

---

### Core Departments Overview

#### 2.1 Engineering & Technical Agents
The Engineering department contains 30 agents focused on the full software development lifecycle. Key personas include the **Backend Architect**, **Security Engineer** (enforcing OWASP standards), and China-specific roles like the **WeChat Mini Program Developer** and **Feishu/DingTalk Integration Developers**.
For details, see [Engineering & Technical Agents](#2.1).

#### 2.2 Design Agents
These 8 agents bridge the gap between visual aesthetics and technical implementation. The **UX Architect** focuses on design tokens and CSS frameworks, while the **Image Prompt Engineer** specializes in Midjourney/DALL-E prompt optimization.
For details, see [Design Agents](#2.2).

#### 2.3 Marketing & Paid Media Agents
A massive 41-agent collection covering both domestic (Xiaohongshu, Douyin) and international (TikTok, LinkedIn) growth. It includes specialized roles like the **China Market Localization Strategist** and **Paid Media Auditor**.
For details, see [Marketing & Paid Media Agents](#2.3).

#### 2.4 Sales, Product & Project Management Agents
Focuses on the "business" side of development. Agents like the **Sprint Prioritizer** and **Deal Strategist** help manage backlogs and sales pipelines, while the **Behavioral Nudge Engine** applies psychological principles to product design.
For details, see [Sales, Product & Project Management Agents](#2.4).

#### 2.5 Support, Testing & QA Agents
Ensures system reliability. The **Incident Response Commander** manages SLO/SLI tracking, while the **API Tester** and **Accessibility Auditor** provide automated validation loops.
For details, see [Support, Testing & QA Agents](#2.5).

#### 2.6 Specialized, Finance, Legal, HR & Academic Agents
A diverse group of 47 agents for niche domains. This includes the **Solidity Smart Contract Engineer**, **Gaokao Advisor**, and **Supply Chain Strategist** which utilizes Python-based EOQ/ROP models.
For details, see [Specialized, Finance, Legal, HR & Academic Agents](#2.6).

#### 2.7 Game Development & Spatial Computing Agents
26 agents specialized in modern game engines (Unity, Unreal, Godot) and spatial computing (visionOS). These agents handle everything from **Shader Graph** creation to **Narrative Design**.
For details, see [Game Development & Spatial Computing Agents](#2.7).

#### 2.8 Supply Chain Agents
Includes the **Inventory Forecaster** and **Route Optimizer**. These agents are designed to interface with ERP systems and use logic defined in files like `support/support-supply-chain-strategist.md`.
For details, see [Supply Chain Agents](#2.8).

---

### Agent Logic: The Supply Chain Example

To understand how "logic" is embedded in these agents, consider the `InventoryManager` class logic provided to the **Supply Chain Strategist**. It doesn't just give advice; it provides the mathematical framework for calculation.

#### Logic Entity Diagram
```mermaid
classDiagram
    class InventoryManager {
        +InventoryParameters params
        +calculate_eoq() float
        +calculate_safety_stock() float
        +calculate_reorder_point() float
        +analyze_dead_stock(inventory_df)
    }
    class InventoryParameters {
        +annual_demand
        +order_cost
        +unit_price
        +lead_time_days
    }
    InventoryManager --> InventoryParameters : uses
```
**Sources:** [support/support-supply-chain-strategist.md:79-173]()

---

### Validation & Standards

All agents in the library must pass the `scripts/lint-agents.sh` validation tool, which enforces a standardized schema:
1.  **Required Frontmatter**: `name`, `description`, and `color`. [scripts/lint-agents.sh:33]()
2.  **Required Sections**: Identity (身份), Core Mission (核心使命), and Critical Rules (关键规则). [scripts/lint-agents.sh:36-40]()
3.  **Content Depth**: A minimum threshold of 50 words is required for the body to ensure the agent has enough context to act as an "expert." [scripts/lint-agents.sh:87-90]()

**Sources:** [scripts/lint-agents.sh:1-91]()

---

