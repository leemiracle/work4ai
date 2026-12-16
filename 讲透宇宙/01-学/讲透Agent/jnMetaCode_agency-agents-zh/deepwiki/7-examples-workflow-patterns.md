<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 7 Examples & Workflow Patterns · fetched 2026-11-13 -->

# Examples & Workflow Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/README.md](examples/README.md)
- [examples/nexus-spatial-discovery.md](examples/nexus-spatial-discovery.md)
- [examples/workflow-book-chapter.md](examples/workflow-book-chapter.md)
- [examples/workflow-landing-page.md](examples/workflow-landing-page.md)
- [examples/workflow-startup-mvp.md](examples/workflow-startup-mvp.md)
- [examples/workflow-with-memory.md](examples/workflow-with-memory.md)
- [examples/workflow-xiaohongshu-launch.md](examples/workflow-xiaohongshu-launch.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)

</details>



The `examples/` directory serves as the nexus for practical application within the `agency-agents-zh` ecosystem. While the core library defines 193 specialized personas, these examples demonstrate how to orchestrate them into cohesive, multi-agent units to solve complex, real-world problems. They provide templates for parallel execution, structured handoffs, and lifecycle management across different market contexts.

## 1. High-Level Orchestration Patterns

The examples utilize three primary patterns for agent interaction, often governed by the **NEXUS** strategy [strategy/nexus-strategy.md:73-93]().

| Pattern | Description | Example File |
|:---|:---|:---|
| **Parallel Discovery** | Multiple agents (8+) activated simultaneously to validate different facets of a single opportunity. | `nexus-spatial-discovery.md` |
| **Sequential Sprint** | A linear or branching chain of agents moving from strategy to implementation and QA. | `workflow-landing-page.md` |
| **Memory-Powered** | Using MCP (Model Context Protocol) to maintain state across sessions without manual copy-pasting. | `workflow-with-memory.md` |

### Code-to-Concept Mapping: Discovery Phase
This diagram bridges the natural language "Discovery" phase with the specific code entities (agents) defined in the library.

```mermaid
graph TD
    subgraph "Natural Language Space (Phase 0: Discovery)"
        A["Market Validation"]
        B["Technical Feasibility"]
        C["User Research"]
    end

    subgraph "Code Entity Space (Agent Definitions)"
        A --> Agent1["Product Trend Researcher (product/trend-researcher.md)"]
        B --> Agent2["Backend Architect (engineering/backend-architect.md)"]
        B --> Agent3["Tool Evaluator (testing/tool-evaluator.md)"]
        C --> Agent4["UX Researcher (design/ux-researcher.md)"]
    end

    Agent1 --> Output1["TAM/SAM/SOM Report"]
    Agent2 --> Output2["System Architecture Design"]
    Agent4 --> Output3["User Personas & Journey Maps"]
```
Sources: [strategy/nexus-strategy.md:129-143](), [examples/nexus-spatial-discovery.md:28-39]()

---

## 2. Nexus Spatial: Parallel Product Discovery

The `nexus-spatial-discovery.md` example illustrates an 8-agent parallel workflow. It simulates a 2026 scenario where the agency identifies an opportunity at the intersection of AI orchestration and spatial computing [examples/nexus-spatial-discovery.md:30-38]().

### Data Flow & Agent Roles
In this pattern, the **Agent Orchestrator** (or a lead human) provides the "Concept" as a shared context, and agents execute their specialized domains independently.

1.  **Product Trend Researcher**: Conducts competitive landscape analysis against tools like LangChain and CrewAI [examples/nexus-spatial-discovery.md:69-80]().
2.  **Backend Architect**: Designs an 8-service system architecture including API Gateways and Vector Databases [examples/nexus-spatial-discovery.md:141-155]().
3.  **Project Shepherd**: Generates a 35-week execution plan with 65 specific sprint tickets [examples/README.md:25-37]().
4.  **XR Interface Architect**: Defines the spatial UI specifications for VisionOS and WebXR [examples/nexus-spatial-discovery.md:21-26]().

Sources: [examples/nexus-spatial-discovery.md:1-50](), [examples/README.md:13-41]()

---

## 3. Chinese Social Media Launch (Xiaohongshu)

The `workflow-xiaohongshu-launch.md` is a localized workflow designed for the Chinese market. It focuses on the "Seed/Planting" (种草) strategy on the Xiaohongshu platform [examples/workflow-xiaohongshu-launch.md:1-7]().

### Workflow Implementation
The process is divided into four stages, emphasizing the feedback loop between creative agents and data agents.

```mermaid
sequenceDiagram
    participant XHS as 小红书运营 (XHS Operator)
    participant BG as 品牌守护者 (Brand Guardian)
    participant CC as 内容创作者 (Content Creator)
    participant DA as 数据分析师 (Data Analyst)

    Note over XHS, BG: Phase 1: Strategy
    XHS->>BG: Provide Brand Positioning
    BG-->>XHS: Content Audit Checklist

    Note over CC: Phase 2: Production
    XHS->>CC: Content Directions & Briefs
    BG->>CC: Brand Guidelines
    CC->>XHS: Draft Notes (Copy + Image Specs)

    Note over DA: Phase 3: Optimization
    XHS->>DA: Raw Performance Data
    DA-->>XHS: ROI Analysis & Optimization Plan
```

### Key Functions & Prompts
*   **Content Generation**: The `Content Creator` uses specific Xiaohongshu "Viral Title Formulas" (e.g., Number + Pain Point + Solution) [examples/workflow-xiaohongshu-launch.md:63-67]().
*   **Quality Gate**: The `Brand Guardian` provides a "Negative Keyword List" (绝对不能出现的) to ensure compliance with Chinese advertising laws and brand tone [examples/workflow-xiaohongshu-launch.md:44-52]().

Sources: [examples/workflow-xiaohongshu-launch.md:21-128]()

---

## 4. MCP Memory-Powered Handoffs

The `workflow-with-memory.md` example demonstrates the most advanced implementation: using the **Model Context Protocol (MCP)** to handle persistent state [examples/workflow-with-memory.md:1-4]().

### Technical Implementation
Instead of manual copy-pasting, agents use a set of standardized tools to interact with a memory server:
*   `remember`: Saves a deliverable with specific tags (e.g., `retroboard`, `sprint-plan`) [examples/workflow-with-memory.md:75-77]().
*   `recall`: Retrieves context from previous agents based on project tags [examples/workflow-with-memory.md:104-106]().
*   `rollback`: Reverts the project state if a **Reality Checker** (Quality Gate) rejects a deliverable [examples/workflow-with-memory.md:201-209]().

### Data Flow with Memory Integration
This diagram shows how the `Backend Architect` (engineering/backend-architect.md) consumes data from the `Sprint Prioritizer` (product/sprint-prioritizer.md) via the MCP layer.

```mermaid
graph LR
    subgraph "Agent Layer"
        SP["Sprint Prioritizer"]
        BA["Backend Architect"]
        RC["Reality Checker"]
    end

    subgraph "MCP Memory Server"
        Mem[("Persistent Context Store")]
    end

    SP -- "remember(sprint-plan, retroboard)" --> Mem
    Mem -- "recall(sprint-plan)" --> BA
    BA -- "remember(api-spec, retroboard)" --> Mem
    Mem -- "recall(all_context)" --> RC
    RC -- "rollback(api-spec)" --> Mem
```
Sources: [examples/workflow-with-memory.md:41-60](), [examples/workflow-with-memory.md:142-156]()

---

## 5. Adapting Examples for Projects

To adapt these workflows for custom technical projects, users should follow the **Activation Prompts** defined in the strategy layer:

1.  **Select Mode**: Choose between `NEXUS-Full` (12-24 weeks), `NEXUS-Sprint` (2-6 weeks), or `NEXUS-Micro` (1-5 days) [strategy/QUICKSTART.md:13-17]().
2.  **Initialize Orchestrator**: Activate the `Agent Orchestrator` (智能体编排者) using the standard template [strategy/QUICKSTART.md:23-42]().
3.  **Enforce Quality Gates**: Every transition must be gated by a "Gatekeeper" agent, such as the `Reality Checker` (现实检验者), who operates on the principle of "Evidence Over Words" [strategy/nexus-strategy.md:53-54](), [strategy/QUICKSTART.md:149-151]().

Sources: [strategy/nexus-strategy.md:119-125](), [strategy/QUICKSTART.md:1-152]()

---

