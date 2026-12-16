<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 4 Semantic Intelligence Framework (SIF) & Agents · fetched 2026-11-19 -->

# Semantic Intelligence Framework (SIF) & Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [docs/SIF/SEO_DASHBOARD_INSIGHTS.md](docs/SIF/SEO_DASHBOARD_INSIGHTS.md)
- [docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md](docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_ENHANCEMENTS_BACKLOG.md](docs/flat_file_context/FLAT_FILE_CONTEXT_ENHANCEMENTS_BACKLOG.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_FRAMEWORK_DESIGN.md](docs/flat_file_context/FLAT_FILE_CONTEXT_FRAMEWORK_DESIGN.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_PROGRESS_AND_QUICK_WINS.md](docs/flat_file_context/FLAT_FILE_CONTEXT_PROGRESS_AND_QUICK_WINS.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_SECURITY_AND_ISOLATION.md](docs/flat_file_context/FLAT_FILE_CONTEXT_SECURITY_AND_ISOLATION.md)
- [docs/flat_file_context/STEP2_FLAT_FILE_CONTEXT_DESIGN.md](docs/flat_file_context/STEP2_FLAT_FILE_CONTEXT_DESIGN.md)
- [docs/flat_file_context/STEP3_FLAT_FILE_CONTEXT_DESIGN.md](docs/flat_file_context/STEP3_FLAT_FILE_CONTEXT_DESIGN.md)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)

</details>



The Semantic Intelligence Framework (SIF) is the core semantic layer of ALwrity. It provides vector embeddings, semantic search, clustering, and autonomous multi-agent workflows backed by `txtai`. This page serves as a high-level overview of the semantic indexing layer, the agent committee architecture, daily workflow automation, and background task scheduling.

For deep technical details, implementation specifics, and API references, refer to the respective child pages:
- [Semantic Indexing & txtai Service](#4.1)
- [Agent Framework & Specialized Agents](#4.2)
- [Daily Workflow & Task Memory](#4.3)
- [Scheduler & Background Jobs](#4.4)

---

## 4.1. Semantic Indexing & txtai Service

The semantic indexing layer revolves around `TxtaiIntelligenceService`, a per-tenant singleton service that manages FAISS-backed vector indices and embeddings [backend/services/intelligence/txtai_service.py:29-79](). To prevent memory leaks in multi-tenant environments, the framework includes a stale-instance cleanup mechanism governed by `cleanup_stale_instances()` [backend/services/intelligence/sif_singleton_cleanup.py:62-104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Documents & Queries"] --> B["Vector Embedding Generation"]
    end
    subgraph "Code Entity Space"
        B --> C["TxtaiIntelligenceService (backend/services/intelligence/txtai_service.py:29)"]
        C --> D["FAISS Index (workspace/workspace_{user_id}/indices/txtai)"]
        C --> E["Singleton Manager (backend/services/intelligence/sif_singleton.py)"]
        E --> F["Cleanup Routine (backend/services/intelligence/sif_singleton_cleanup.py:62)"]
    end
```

For complete details on embedding models, index persistence, harvester logic, and remediation pipelines, see [Semantic Indexing & txtai Service](#4.1).

Sources:
- `backend/services/intelligence/txtai_service.py:29-82`
- `backend/services/intelligence/sif_singleton_cleanup.py:62-104`

---

## 4.2. Agent Framework & Specialized Agents

ALwrity employs a "Committee" model rather than a monolithic LLM. Specialized agents act as domain department heads (Strategy Architect, Content Strategist, SEO Specialist, Social Manager, Competitor Analyst) inheriting from `BaseALwrityAgent` [docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md:16-33](). These agents coordinate via an orchestrator service and share access to the SIF vector memory.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Marketing Strategy Goals"] --> B["Agent Committee Discussion"]
    end
    subgraph "Code Entity Space"
        B --> C["ContentPlanningOrchestrator (frontend/src/services/contentPlanningOrchestrator.ts:25)"]
        C --> D["BaseALwrityAgent (backend/services/intelligence/agents/core_agent_framework.py)"]
        D --> E["Specialized Agents (backend/services/intelligence/sif_agents.py:16)"]
        E --> F["Shared LLM Wrapper (backend/services/intelligence/sif_agents.py:26)"]
    end
```

For detailed specifications on agent task proposals, virtual file system (VFS) context, and the full team catalog, see [Agent Framework & Specialized Agents](#4.2).

Sources:
- `docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md:16-33`
- `backend/services/intelligence/sif_agents.py:16-47`
- `frontend/src/services/contentPlanningOrchestrator.ts:25-82`

---

## 4.3. Daily Workflow & Task Memory

The daily workflow engine synthesizes insights from the agent committee into actionable tasks mapped across six lifecycle pillars. It utilizes provenance tracking and semantic suppression to avoid repetitive or redundant task suggestions. The state is synchronized with the frontend workflow store.

| Workflow Pillar | Component / Service | Description |
| :--- | :--- | :--- |
| **Research** | `Exa / GSC / SIF Harvester` | Gathers competitor data and keyword trends into SIF |
| **Strategy** | `Strategy Architect Agent` | Defines core pillars and content gap opportunities |
| **Creation** | `Blog / LinkedIn / Podcast Studio` | Generates drafts using shared LLM gateways |
| **Optimization** | `SEO Specialist Agent` | Scans for low-hanging fruit and technical flaws |
| **Publishing** | `Publishers & OAuth Targets` | Dispatches content to external platforms |
| **Analytics** | `SEO Dashboard / Team Huddle` | Real-time monitoring and event streaming via SSE |

For full details on provenance logging, semantic suppression, and lifecycle pillars, see [Daily Workflow & Task Memory](#4.3).

Sources:
- `docs/SIF/SEO_DASHBOARD_INSIGHTS.md:31-62`
- `frontend/src/services/contentPlanningOrchestrator.ts:1-25`

---

## 4.4. Scheduler & Background Jobs

Background automation is managed by `TaskScheduler`, which executes recurring asynchronous workflows such as competitor analysis sweeps, SIF index recalculations, OAuth token monitoring, and website audits. The scheduler status and history are exposed via dedicated dashboard endpoints and UI panels.

For technical details on worker executors, background execution policies, and the scheduler dashboard interface, see [Scheduler & Background Jobs](#4.4).

Sources:
- `docs/SIF/SEO_DASHBOARD_INSIGHTS.md:76-83`

---

