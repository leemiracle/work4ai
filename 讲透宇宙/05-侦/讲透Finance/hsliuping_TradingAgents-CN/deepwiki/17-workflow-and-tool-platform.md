<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 17 Workflow and Tool Platform · fetched 2026-11-12 -->

# Workflow and Tool Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/tools/base.py](core/tools/base.py)
- [core/tools/external_skill_loader.py](core/tools/external_skill_loader.py)
- [core/tools/registry.py](core/tools/registry.py)
- [core/workflow/builder.py](core/workflow/builder.py)
- [tests/skills/test_create_moat_skill.py](tests/skills/test_create_moat_skill.py)

</details>



This page provides an architectural overview of the workflow engine, tool registry, skills runtime, and memory subsystems located under the `core/` directory of TradingAgents-CN. This platform drives multi-agent orchestration, dynamic tool provisioning, skill execution, and state persistence.

For detailed technical specifications, refer to the respective child pages:
- [Workflow Engine and Builder](#17.1) — `core/workflow`
- [Tool Registry and Metadata](#17.2) — `core/tools`
- [Tool Implementations Catalog](#17.3) — Survey of `core/tools/implementations`
- [Skill Runtime and Skills](#17.4) — `core/skill_runtime` & `core/skills`
- [Memory and Knowledge Systems](#17.5) — `core/memory`
- [MCP, Gateway and Embedded Nanobot](#17.6) — `core/mcp`

```mermaid
graph TD
    subgraph "Core Orchestration & Tool Platform"
        WE["Workflow Engine & Builder\ncore/workflow/builder.py"]
        TR["Tool Registry & Metadata\ncore/tools/registry.py"]
        SR["Skill Runtime & Skills\ncore/tools/external_skill_loader.py"]
        MS["Memory & Knowledge\ncore/memory"]
        MCP["MCP & Gateway\ncore/mcp"]
    end

    WE -->|invokes agents & tools| TR
    TR -->|loads external code| SR
    WE -->|persists state & lessons| MS
    MCP -->|exposes tools| TR

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [core/workflow/builder.py:1-33](), [core/tools/registry.py:26-65](), [core/tools/external_skill_loader.py:161-200]()*

---

## 17.1 Workflow Engine and Builder

The workflow subsystem translates high-level analysis definitions into executable LangGraph graphs. It manages nodes, conditional branches, debate rounds, and execution loops. The workflow builder constructs state graphs from `WorkflowDefinition` models while handling dynamic behaviors such as debate reflection triggers and manager validations [core/workflow/builder.py:1-60]().

For details, see [Workflow Engine and Builder](#17.1).

*Sources: [core/workflow/builder.py:1-60]()*

---

## 17.2 Tool Registry and Metadata

The tool registry manages tool discovery, categorization, metadata validation, and function registration via the singleton `ToolRegistry` class [core/tools/registry.py:26-65](). It supports parameter type mapping, online/offline status checks, and automatic tool loading from implementation modules. Tools are decorated and registered using `register_tool` to convert Python functions and classes into schema-compliant tool definitions [core/tools/base.py:75-160]().

For details, see [Tool Registry and Metadata](#17.2).

*Sources: [core/tools/registry.py:26-65](), [core/tools/base.py:75-160]()*

---

## 17.3 Tool Implementations Catalog

The platform includes a rich catalog of built-in and dynamically loaded tool implementations across domains such as market data, fundamentals, technical indicators, risk assessment, news, social sentiment, screening, and assistant operations. These tools adhere to uniform timeout tiers and execution logging standards.

For details, see [Tool Implementations Catalog](#17.3).

*Sources: [core/tools/registry.py:66-80](), [core/tools/base.py:16-52]()*

---

## 17.4 Skill Runtime and Skills

The skill runtime and skills subsystem supports factor catalogs, standard financial APIs, and AI-generated skill packages. Generated skills are securely loaded into the execution registry using isolated process sandboxes and wrapper functions [core/tools/external_skill_loader.py:49-143](). This enables agents to invoke dynamically synthesized analytical tools at runtime.

For details, see [Skill Runtime and Skills](#17.4).

*Sources: [core/tools/external_skill_loader.py:49-143]()*

---

## 17.5 Memory and Knowledge Systems

Memory and knowledge management systems handle vector storage (Chroma, Qdrant, MongoDB, and `mem0`), project memory services, agent growth memory loops, and reflection mechanisms [core/workflow/builder.py:40-60](). They allow agents to extract structured lessons from debates and historical runs, caching insights to improve future decision-making.

For details, see [Memory and Knowledge Systems](#17.5).

*Sources: [core/workflow/builder.py:40-60]()*

---

## 17.6 MCP, Gateway and Embedded Nanobot

The Model Context Protocol (MCP), gateway, and embedded nanobot subsystem provides server and client managers for external tools, sandbox execution environments, instant messaging gateway routers, and embedded agent builders. This layer bridges external integrations with the core analysis workflows.

For details, see [MCP, Gateway and Embedded Nanobot](#17.6).

*Sources: [core/tools/external_skill_loader.py:49-95]()*

---

