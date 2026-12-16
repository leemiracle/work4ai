<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/requirements.txt)
- [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py](advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py)
- [docs/banner/unwind_black.png](docs/banner/unwind_black.png)
- [docs/gallery/ai-fraud-investigation.png](docs/gallery/ai-fraud-investigation.png)
- [docs/gallery/ai-home-renovation.png](docs/gallery/ai-home-renovation.png)
- [docs/gallery/always-on-hn-briefing.png](docs/gallery/always-on-hn-briefing.png)
- [docs/gallery/insurance-claim-live-team.png](docs/gallery/insurance-claim-live-team.png)
- [docs/gallery/project-graveyard.png](docs/gallery/project-graveyard.png)
- [docs/gallery/self-improving-agent-skills.png](docs/gallery/self-improving-agent-skills.png)

</details>



The `awesome-llm-apps` repository is a curated collection of over 100 open-source AI applications, including agents, agent skills, and Retrieval-Augmented Generation (RAG) systems [README.md:9-11](). It serves as a comprehensive reference for building production-ready LLM applications using frameworks like Claude, Gemini, GPT, DeepSeek, and Llama [README.md:13-15]().

This page provides a high-level introduction to the repository's purpose, structure, and core application types. For setup instructions, see [Getting Started](#1.2). For a deep dive into directory organization, see [Repository Structure](#1.1).

## Purpose and Scope

The repository aims to bridge the gap between "Natural Language Space" (user goals) and "Code Entity Space" (executable agents and tools). It provides end-to-end tested implementations under the Apache-2.0 license [README.md:11](). The scope ranges from single-file "Starter" agents to complex "Always-On" background systems and "Generative UI" components.

## Core Application Categories

The repository is organized into several distinct categories based on architectural complexity and use case:

| Category | Description | Key Technologies |
| :--- | :--- | :--- |
| **Agent Skills** | Deterministic, modular tools for coding agents [README.md:82-84](). | Python, SKILL.md specs |
| **Starter AI Agents** | Single-file agents for quick prototyping [README.md:93-95](). | Streamlit, OpenAI, Gemini |
| **Advanced AI Agents** | Systems with memory, tools, and multi-step reasoning [README.md:110-112](). | Google ADK, OpenAI Agents SDK |
| **RAG Systems** | Implementations of Agentic, Corrective, and Local RAG. | Qdrant, PgVector, LangGraph |
| **MCP AI Agents** | Agents using Model Context Protocol for tool standardization. | MCP, E2B, Mastra |
| **Always-On Agents** | Background-running scheduled agents [README.md:53-55](). | Google ADK, Cloud Scheduler |
| **Generative UI** | Agents that render interactive UI components. | CopilotKit, Shadcn, Next.js |

**Sources:** [README.md:80-120]()

## Architectural Highlights

The repository demonstrates sophisticated patterns for stateful interaction and multi-model orchestration. A prime example is the **Research Planner & Executor**, which utilizes the Gemini Interactions API to manage complex workflows.

### Case Study: Gemini Interactions API Workflow
This system demonstrates bridging high-level research goals to specific code executions across multiple models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Research Goal"]
    end

    subgraph "Code Entity Space (research_planner_executor_agent.py)"
        Phase1["Phase 1: Planning<br/>client.interactions.create(model='gemini-3-flash-preview')"]
        TaskParser["parse_tasks() function"]
        Phase2["Phase 2: Execution<br/>client.interactions.create(agent='deep-research-pro-preview-12-2025')"]
        Waiter["wait_for_completion() loop"]
        Phase3["Phase 3: Synthesis<br/>client.interactions.create(model='gemini-3-pro-preview')"]
        Visualizer["client.models.generate_content(model='gemini-3-pro-image-preview')"]
    end

    Goal --> Phase1
    Phase1 --> TaskParser
    TaskParser --> Phase2
    Phase2 --> Waiter
    Waiter --> Phase3
    Phase3 --> Visualizer
```
**Sources:** [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:1-103](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/README.md:15-42]()

## Technology Stack

The applications leverage a modern AI stack focused on interoperability and performance:

*   **Orchestration Frameworks:** Google Agent Development Kit (ADK), OpenAI Agents SDK, Agno, and LangGraph.
*   **Vector Databases:** Qdrant, ChromaDB, and PgVector for high-performance retrieval.
*   **UI Layers:** Streamlit for rapid prototyping and CopilotKit for integrated Generative UI.
*   **Protocols:** Model Context Protocol (MCP) for standardized tool-use.

### System Integration Map
The following diagram maps high-level system components to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Application Logic"
        Agent["LlmAgent / SequentialAgent"]
        Memory["Mem0 / session_state"]
        Tools["FunctionNode / MCP Tools"]
    end

    subgraph "Infrastructure"
        DB["Qdrant / PgVector"]
        Models["Gemini / GPT / DeepSeek"]
    end

    Agent --> Memory
    Agent --> Tools
    Agent --> DB
    Agent --> Models

    style Agent stroke-width:2px
    style DB stroke-dasharray: 5 5
```
**Sources:** [README.md:1-20](), [advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api/research_planner_executor_agent.py:39-40]()

## Child Pages

For detailed information on specific areas of the repository, please refer to the following child pages:

*   **[Repository Structure](#1.1):** Detailed breakdown of directory organization into AI Agents, RAG, MCP, Voice, and Generative UI categories.
*   **[Getting Started](#1.2):** Step-by-step instructions for environment setup, dependency installation, and running your first agent.

**Sources:** [README.md:80-120]()

---

