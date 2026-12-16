<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 2 Advanced AI Agents · fetched 2026-11-13 -->

# Advanced AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/ai_Self-Evolving_agent.py)
- [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt](advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/requirements.txt)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/README.md](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/README.md)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py)
- [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/requirements.txt](advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/README.md](advanced_ai_agents/single_agent_apps/ai_agent_governance/README.md)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py](advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py)
- [advanced_ai_agents/single_agent_apps/ai_agent_governance/requirements.txt](advanced_ai_agents/single_agent_apps/ai_agent_governance/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md](advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/__init__.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/__init__.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/agent.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/agent.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py](advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py)
- [advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt](advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt)
- [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py](advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py)
- [advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md](advanced_ai_agents/single_agent_apps/windows_use_autonomous_agent/README.md)
- [advanced_llm_apps/thinkpath_chatbot_app/README.md](advanced_llm_apps/thinkpath_chatbot_app/README.md)
- [starter_ai_agents/openai_research_agent/README.md](starter_ai_agents/openai_research_agent/README.md)
- [starter_ai_agents/openai_research_agent/research_agent.py](starter_ai_agents/openai_research_agent/research_agent.py)
- [starter_ai_agents/web_scraping_ai_agent/README.md](starter_ai_agents/web_scraping_ai_agent/README.md)
- [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py](starter_ai_agents/web_scraping_ai_agent/local_ai_scrapper.py)
- [starter_ai_agents/web_scraping_ai_agent/requirements.txt](starter_ai_agents/web_scraping_ai_agent/requirements.txt)

</details>



## Purpose and Scope

This document covers sophisticated single-agent and multi-agent applications that demonstrate production-ready AI agent architectures with complex workflows, stateful execution, and advanced capabilities. These agents go beyond simple query-response patterns to implement multi-phase pipelines, background execution, model orchestration, and autonomous decision-making.

For basic AI agent patterns and tutorials, see [Starter AI Agents](#10). For retrieval-augmented generation systems, see [RAG Systems](#3). For standardized tool integration patterns, see [MCP AI Agents](#4).

## Child Pages

*   [Research Agent with Gemini Interactions API](#2.1) — Multi-phase research agent using Google's Interactions API for planning, execution, and synthesis with automatic infographic generation.
*   [Investment and Finance Agents](#2.2) — Financial analysis agents using OpenAI and xAI models with YFinance integration.
*   [Web Scraping Agent](#2.3) — AI-powered web scraping with local library and cloud SDK implementations using `ScrapeGraphAI`.
*   [Specialized Single Agents](#2.4) — Range of specialized applications including `ai_consultant_agent`, customer support with memory, and fraud investigation.
*   [Multi-Agent Teams and Coordination](#2.5) — Systems where multiple specialized agents coordinate, including SEO audit, home renovation, and agent governance patterns.
*   [Autonomous and Game-Playing Agents](#2.6) — Autonomous agents including 3D PyGame, Chess, and the `ai_Self-Evolving_agent`.
*   [Earnings Call Analyst and News Agents](#2.7) — ADK-based earnings call analyst and the Beifong news/podcast multi-agent system.

**Sources:** [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:1-17](), [starter_ai_agents/web_scraping_ai_agent/README.md:1-10]()

## Key Characteristics

Advanced AI Agents in this repository are distinguished by several architectural patterns:

| Characteristic | Description | Example Implementation |
| :--- | :--- | :--- |
| **Multi-Phase Workflows** | Sequential execution of specialized tasks with state passing | Research Agent: Plan → Research → Synthesize |
| **Stateful Memory** | Context preservation across sessions using vector stores | `CustomerSupportAIAgent` with `Mem0` and `Qdrant` |
| **Model Mixing** | Different LLMs optimized for specific phases | `ai_Self-Evolving_agent`: `gpt-4o-mini` (gen) + Claude (verify) |
| **Policy Governance** | Deterministic sandboxing and action validation | `FilesystemPolicy` and `NetworkPolicy` in governance layer |
| **Self-Evolution** | Automatic workflow generation from natural language goals | `WorkFlowGenerator` in the self-evolving agent |

**Sources:** [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:19-40](), [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:11-17](), [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:88-187]()

## Core Implementation Patterns

### Multi-Model & Multi-Agent Orchestration
Advanced systems often separate generation from verification or use specialized agents for different domains.

```mermaid
graph TD
    subgraph SelfEvolvingSystem["ai_Self-Evolving_agent"]
        Goal["Natural Language Goal"] --> WFG["WorkFlowGenerator"]
        WFG --> AM["AgentManager"]
        AM --> WF["WorkFlow (GPT-4o-mini)"]
        WF --> CV["CodeVerification (Claude via LiteLLM)"]
        CV --> FinalCode["Final index.html"]
    end

    subgraph ConsultantSystem["ai_consultant_agent"]
        UserQuery["Business Query"] --> LlmAgent["LlmAgent (Gemini-2.5-Flash)"]
        LlmAgent --> PXS["perplexity_search"]
        LlmAgent --> MDA["analyze_market_data"]
        LlmAgent --> SRA["generate_strategic_recommendations"]
    end
    
    style SelfEvolvingSystem fill:none
    style ConsultantSystem fill:none
```
**Sources:** [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:45-51](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-13](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:87-194]()

### Governance and Trust Layers
To ensure safety in advanced agents, the repository includes patterns for intercepting agent actions and enforcing policies.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Policy as "Governance Layer (PolicyRule)"
    participant Tool as "Protected Tool (e.g. Filesystem)"
    
    Agent->>Policy: Request Action (e.g. write_file)
    Note over Policy: FilesystemPolicy.evaluate()
    alt Path Allowed
        Policy->>Tool: Execute Action
        Tool-->>Agent: Success
    else Path Denied
        Policy-->>Agent: PolicyResult (Decision.DENY)
    end
```
**Sources:** [advanced_ai_agents/single_agent_apps/ai_agent_governance/ai_agent_governance.py:37-134](), [advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer/multi_agent_trust_layer.py:100-164]()

## Featured System: AI Consultant Agent (Google ADK)

The AI Consultant Agent demonstrates the use of the **Google Agent Development Kit (ADK)** to build a multi-tool business advisor. It utilizes `LlmAgent` from `google.adk.agents` and integrates real-time search via Perplexity.

### System Components
*   **Perplexity Search Tool**: Conducts real-time web research using the "sonar" model [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:82]().
*   **Market Analysis Tool**: `analyze_market_data` processes queries to generate `MarketInsight` objects [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:79-133]().
*   **Strategy Tool**: `generate_strategic_recommendations` creates implementation roadmaps [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:135-192]().

**Sources:** [advanced_ai_agents/single_agent_apps/ai_consultant_agent/ai_consultant_agent.py:10-13](), [advanced_ai_agents/single_agent_apps/ai_consultant_agent/README.md:9-16]()

## Featured System: Web Scraping Agent (ScrapeGraphAI)

This agent uses `ScrapeGraphAI` to turn unstructured web content into structured data using natural language prompts.

| Implementation | Description | Pros/Cons |
| :--- | :--- | :--- |
| `ai_scrapper.py` | Uses `SmartScraperGraph` with OpenAI API | Fast, high quality, but has API costs |
| `local_ai_scrapper.py` | Uses local LLMs (Ollama/Llama) | Free, private, but hardware dependent |

**Sources:** [starter_ai_agents/web_scraping_ai_agent/README.md:12-25](), [starter_ai_agents/web_scraping_ai_agent/ai_scrapper.py:29-37]()

## Technology Stack Overview

| Category | Components Used |
| :--- | :--- |
| **Agent Frameworks** | `google-adk`, `OpenAI Agents SDK`, `EvoAgentX`, `ScrapeGraphAI` |
| **Models** | `gemini-2.5-flash`, `gpt-4o-mini`, `Claude`, `Llama 3.2` |
| **Memory/Storage** | `Mem0`, `Qdrant` (Local), `InMemorySessionService` |
| **Interface** | `Streamlit`, `adk web` |

**Sources:** [advanced_ai_agents/single_agent_apps/ai_consultant_agent/requirements.txt:1-4](), [advanced_ai_agents/single_agent_apps/ai_customer_support_agent/customer_support_agent.py:21-32](), [advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent/README.md:26-30]()

---

