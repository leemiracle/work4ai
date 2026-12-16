<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alwrity_utils/dependency_manager.py](backend/alwrity_utils/dependency_manager.py)
- [backend/alwrity_utils/production_optimizer.py](backend/alwrity_utils/production_optimizer.py)
- [backend/alwrity_utils/router_manager.py](backend/alwrity_utils/router_manager.py)
- [backend/api/podcast/handlers/research.py](backend/api/podcast/handlers/research.py)
- [backend/api/podcast/handlers/script.py](backend/api/podcast/handlers/script.py)
- [backend/api/podcast/models.py](backend/api/podcast/models.py)
- [backend/api/today_workflow.py](backend/api/today_workflow.py)
- [backend/app.py](backend/app.py)
- [backend/main.py](backend/main.py)
- [backend/models/backlink_outreach_models.py](backend/models/backlink_outreach_models.py)
- [backend/models/daily_workflow_models.py](backend/models/daily_workflow_models.py)
- [backend/routers/backlink_outreach.py](backend/routers/backlink_outreach.py)
- [backend/routers/wordpress.py](backend/routers/wordpress.py)
- [backend/services/backlink_outreach_models.py](backend/services/backlink_outreach_models.py)
- [backend/services/backlink_outreach_reply_monitor.py](backend/services/backlink_outreach_reply_monitor.py)
- [backend/services/backlink_outreach_scraper.py](backend/services/backlink_outreach_scraper.py)
- [backend/services/backlink_outreach_sender.py](backend/services/backlink_outreach_sender.py)
- [backend/services/backlink_outreach_service.py](backend/services/backlink_outreach_service.py)
- [backend/services/backlink_outreach_storage.py](backend/services/backlink_outreach_storage.py)
- [backend/services/integrations/wordpress_service.py](backend/services/integrations/wordpress_service.py)
- [backend/services/intelligence/agents/agent_orchestrator.py](backend/services/intelligence/agents/agent_orchestrator.py)
- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/services/task_memory_service.py](backend/services/task_memory_service.py)
- [backend/services/today_workflow_service.py](backend/services/today_workflow_service.py)
- [backend/start_alwrity_backend.py](backend/start_alwrity_backend.py)
- [backend/test/test_task_memory_service.py](backend/test/test_task_memory_service.py)
- [backend/tests/test_sif3_quick_wins_round2.py](backend/tests/test_sif3_quick_wins_round2.py)
- [backend/tests/test_sif6_today_workflow.py](backend/tests/test_sif6_today_workflow.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/tests/test_today_workflow_pillar_coverage.py](backend/tests/test_today_workflow_pillar_coverage.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [docs/sif3-legacy-framework-audit.md](docs/sif3-legacy-framework-audit.md)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/api/backlinkOutreachApi.ts](frontend/src/api/backlinkOutreachApi.ts)
- [frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx](frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx)
- [frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx](frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel.tsx](frontend/src/components/PodcastMaker/AnalysisPanel.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard.tsx](frontend/src/components/PodcastMaker/PodcastDashboard.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts](frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts)
- [frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts](frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts)
- [frontend/src/components/PodcastMaker/types.ts](frontend/src/components/PodcastMaker/types.ts)
- [frontend/src/components/SEODashboard/BacklinkOutreachModuleList.tsx](frontend/src/components/SEODashboard/BacklinkOutreachModuleList.tsx)
- [frontend/src/components/shared/FeatureRoute.tsx](frontend/src/components/shared/FeatureRoute.tsx)
- [frontend/src/components/shared/ProtectedRoute.tsx](frontend/src/components/shared/ProtectedRoute.tsx)
- [frontend/src/hooks/usePodcastProjectState.ts](frontend/src/hooks/usePodcastProjectState.ts)
- [frontend/src/services/TaskWorkflowOrchestrator.ts](frontend/src/services/TaskWorkflowOrchestrator.ts)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)
- [frontend/src/services/podcastApi.ts](frontend/src/services/podcastApi.ts)
- [frontend/src/stores/backlinkOutreachStore.ts](frontend/src/stores/backlinkOutreachStore.ts)
- [frontend/src/stores/workflowStore.ts](frontend/src/stores/workflowStore.ts)
- [frontend/src/types/workflow.ts](frontend/src/types/workflow.ts)
- [frontend/src/utils/demoMode.ts](frontend/src/utils/demoMode.ts)

</details>



## Overview and Scope

This wiki page defines ALwrity-specific architecture concepts, semantic intelligence constructs, workflow metadata models, and integration terms. Each term provides its conceptual definition alongside precise backend and frontend code pointers to help developers navigate the monorepo.

---

## 1. Core Architecture & Runtime Terms

### Feature-Only Mode (Lean Mode vs. Full Mode)
A memory-optimization runtime toggle controlled by the `ALWRITY_ENABLED_FEATURES` environment variable [backend/app.py:38-56](). When configured with a comma-separated list of specific feature names (e.g., `podcast`), ALwrity runs in a lean feature-only mode, bypassing heavy local LLM model bootstrapping [backend/start_alwrity_backend.py:77-90]() and unneeded routers [backend/alwrity_utils/router_manager.py:15-74](), setting logging levels to `WARNING` to suppress debug chatter [backend/app.py:30-34]().

### RouterManager
A modular FastAPI route inclusion utility defined in `backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:1-4](). It manages core and optional feature registries (`CORE_ROUTER_REGISTRY` and `OPTIONAL_ROUTER_REGISTRY`), dynamically mounting routers based on active feature flags and tenant service configurations [backend/alwrity_utils/router_manager.py:15-74]().

### Idempotency Key
A unique key mechanism ensuring that repeating requests (such as daily workflow generation or background publishing tasks) do not duplicate database entities or trigger redundant external API charges.

```mermaid
graph TD
    A["User Request"] --> B["RouterManager"]
    B --> C["app.py"]
    C --> D["get_enabled_features"]
    D --> E["_is_full_mode"]
    
    subclass["Code Entities"]
    style A stroke:#333
```
*Figure 1: Runtime Configuration Mapping from Environment to Code Entities.*

Sources: `backend/app.py:38-56`, `backend/start_alwrity_backend.py:77-90`, `backend/alwrity_utils/router_manager.py:15-74`

---

## 2. Intelligence & Framework Terms

### SIF (Semantic Intelligence Framework)
The underlying semantic search, clustering, and caching layer built on top of `txtai` [backend/services/intelligence/txtai_service.py:1-6](). It is encapsulated by the `TxtaiIntelligenceService` singleton class [backend/services/intelligence/txtai_service.py:29-85](), providing per-user embedding indices (`workspace/workspace_{user_id}/indices/txtai`), vector similarity search, and automated background indexing [backend/api/today_workflow.py:53-82]().

### Provenance
The lineage metadata tracking how content or daily workflow plans were generated [backend/api/today_workflow.py:138-149](). Provenance attributes record generation modes, committee agent counts, task source breakdowns, and fallback flag states to ensure auditability [backend/api/today_workflow.py:138-149]().

### Rubric
A structured evaluation standard or validation scoring framework applied by LLM validators and background audit agents to measure profile optimization [frontend/src/App.tsx:47](), content compliance, and SEO quality.

```mermaid
graph TD
    A["Semantic Layer SIF"] --> B["TxtaiIntelligenceService"]
    B --> C["workspace_user_id_indices_txtai"]
    B --> D["_run_blocking"]
    
    subclass["Code Entities"]
    style A stroke:#333
```
*Figure 2: Semantic Intelligence Space mapped to TxtaiIntelligenceService Code Entities.*

Sources: `backend/services/intelligence/txtai_service.py:29-85`, `backend/api/today_workflow.py:53-82`, `backend/api/today_workflow.py:138-149`

---

## 3. Workflow & Lifecycle Terms

### Lifecycle Pillars
The six foundational pillars organizing daily digital marketing operations: `plan`, `generate`, `publish`, `analyze`, `engage`, and `remarket` [backend/services/today_workflow_service.py:19-41](). Pillar configurations can be overridden via the `ALWRITY_PILLAR_IDS` environment variable and map content calendar items to specific studio actions [backend/services/today_workflow_service.py:23-41]().

### Podcast Bible
A comprehensive contextual metadata structure and JSON store in the Podcast Studio that governs podcast episodes, character profiles, vocal styles, prompt instructions, and step-by-step cost estimates [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:51]().

### Knobs
User-adjustable generation parameters (such as tone, creativity levels, and preferred model weights) exposed across studio dashboards (e.g., `PodcastDashboard` [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:46]()) to fine-tune AI outputs.

Sources: `backend/services/today_workflow_service.py:19-41`, `frontend/src/components/PodcastMaker/PodcastDashboard.tsx:46-51`

---

## 4. Integration & External Platform Terms

### Unipile
An external integration provider and client wrapper used for cross-platform social media interaction, publishing, and real-time post analytics (particularly for LinkedIn network automation and webhook handlers) [backend/alwrity_utils/router_manager.py:30-36]().

Sources: `backend/alwrity_utils/router_manager.py:30-36`