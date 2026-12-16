<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · extra page Podcast Workflow: Create, Analyze, Research & Script · fetched 2026-11-19 -->

# Podcast Workflow: Create, Analyze, Research & Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/images.py](backend/api/images.py)
- [backend/api/podcast/handlers/analysis.py](backend/api/podcast/handlers/analysis.py)
- [backend/api/podcast/handlers/projects.py](backend/api/podcast/handlers/projects.py)
- [backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md](backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md)
- [backend/services/blog_writer/seo/blog_content_seo_analyzer.py](backend/services/blog_writer/seo/blog_content_seo_analyzer.py)
- [backend/services/intelligence/agent_context_vfs.py](backend/services/intelligence/agent_context_vfs.py)
- [backend/services/intelligence/agent_flat_context.py](backend/services/intelligence/agent_flat_context.py)
- [backend/services/persona/enhanced_linguistic_analyzer.py](backend/services/persona/enhanced_linguistic_analyzer.py)
- [backend/services/podcast_service.py](backend/services/podcast_service.py)
- [backend/services/research/trends/google_trends_service.py](backend/services/research/trends/google_trends_service.py)
- [backend/services/subscription/limit_validation.py](backend/services/subscription/limit_validation.py)
- [backend/services/subscription/schema_utils.py](backend/services/subscription/schema_utils.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/test_agent_context_vfs.py](backend/tests/test_agent_context_vfs.py)
- [backend/tests/test_enterprise_gsc_services.py](backend/tests/test_enterprise_gsc_services.py)
- [backend/tests/test_seo_dashboard_routes_smoke.py](backend/tests/test_seo_dashboard_routes_smoke.py)
- [backend/tests/test_sif2_issue_fixes.py](backend/tests/test_sif2_issue_fixes.py)
- [frontend/src/components/PodcastMaker/AnalysisPanel/AnalysisTabNav.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/AnalysisTabNav.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/AudienceTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/AudienceTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/CTATab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/CTATab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/GuestTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/GuestTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/HookTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/HookTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/OutlineTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/OutlineTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/ResearchTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/ResearchTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TakeawaysTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TakeawaysTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TitlesTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TitlesTab.tsx)
- [frontend/src/components/PodcastMaker/CreateModal.tsx](frontend/src/components/PodcastMaker/CreateModal.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx](frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/CreateActions.tsx](frontend/src/components/PodcastMaker/CreateStep/CreateActions.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/CreateHeader.tsx](frontend/src/components/PodcastMaker/CreateStep/CreateHeader.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/PodcastConfiguration.tsx](frontend/src/components/PodcastMaker/CreateStep/PodcastConfiguration.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx](frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/TrendingTopicsModal.tsx](frontend/src/components/PodcastMaker/CreateStep/TrendingTopicsModal.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx)
- [frontend/src/components/PodcastMaker/ui/GlassyCard.tsx](frontend/src/components/PodcastMaker/ui/GlassyCard.tsx)

</details>



## Purpose and Scope
This document details the technical implementation of the ALwrity Podcast creation workflow (Section 6.2.1). It covers project initiation via `CreateModal`, configuration parameters, website and category research intake, AI idea enhancement, pre-cost estimation, query selection, analysis tabs, and script generation. 

Sources: `frontend/src/components/PodcastMaker/CreateModal.tsx:1-84`, `backend/api/podcast/handlers/analysis.py:1-45`

---

## 1. Project Initiation & `CreateModal` Architecture
The podcast creation flow starts in the React frontend with `CreateModal.tsx`, which orchestrates user input across multiple configuration steps: topic/URL input (`TopicUrlInput.tsx`), presenter avatar selection (`AvatarSelector.tsx`), and workflow execution actions (`CreateActions.tsx`).

When a user submits a project, a POST request is dispatched to backend project handlers (`backend/api/podcast/handlers/projects.py`) to initialize the database record with metadata such as duration, speaker count, and budget caps.

```mermaid
graph TD
    subgraph "Frontend UI Layer"
        A["CreateModal"] --> B["TopicUrlInput"]
        A --> C["AvatarSelector"]
        A --> D["CreateActions"]
    end
    subgraph "Backend API Layer"
        D -->|"POST /api/podcast/projects"| E["create_project()"]
        E --> F["PodcastService"]
    end
    subgraph "Data Layer"
        F --> G["SQLite PodcastProject Table"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Project Initiation Flow from Frontend UI to Backend Persistence.*

Sources: `frontend/src/components/PodcastMaker/CreateModal.tsx:1-151`, `frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx:1-67`, `frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx:1-60`, `backend/api/podcast/handlers/projects.py:25-75`

---

## 2. Cost Pre-Estimation & AI Idea Enhancement
Before running expensive research and generation pipelines, ALwrity calculates a cost projection via the `pre_estimate_cost` endpoint (`backend/api/podcast/handlers/analysis.py`). This endpoint evaluates duration, speaker count, query count, and modality constraints against pricing models.

```mermaid
graph TD
    subgraph "Natural Language & UI"
        H["UserConfigInput"] -->|"duration, speakers, mode"| I["pre_estimate_cost()"]
    end
    subgraph "Code Entity Space"
        I -->|"backend/api/podcast/handlers/analysis.py"| J["estimate_podcast_cost()"]
        J -->|"Query DB Pricing"| K["APIProviderPricing Table"]
        I -->|"enhance_podcast_idea()"| L["PodcastBibleService"]
        L -->|"serialize_bible()"| M["llm_text_gen"]
    end

    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style J fill:#f9f9f9,stroke:#333,stroke-width:2px
    style M fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 2: Cost Estimation and Topic Enhancement Pipeline.*

### Key Backend Functions
* `pre_estimate_cost`: Defined in `backend/api/podcast/handlers/analysis.py:48-114`, takes `PodcastPreEstimateRequest` and computes expected token and media generation expenses.
* `enhance_podcast_idea`: Defined in `backend/api/podcast/handlers/analysis.py:116-169`, leverages the user's `PodcastBible` configuration for hyper-personalization during topic expansion.

Sources: `backend/api/podcast/handlers/analysis.py:48-169`

---

## 3. Research & Query Selection
Once an idea is enhanced, the system generates research queries and content angles. Users interact with `QuerySelection.tsx` to refine search terms, select target snippets, and incorporate scraped web insights or category research.

| Component / Function | File Path | Role |
| :--- | :--- | :--- |
| `QuerySelection` | `frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx` | Allows users to pick or edit research queries for automated Exa/SIF fetching. |
| `TopicUrlInput` | `frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx` | Handles manual text entry, speech-to-text transcription, and URL metadata scraping. |
| `AvatarSelector` | `frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx` | Manages asset browser selection, brand avatars, and selfie capture. |

Sources: `frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx:1-20`, `frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx:1-67`, `frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx:1-60`

---

## 4. Analysis Tabs & Script Generation Structure
Generated research and outline components are displayed through specialized UI tabs. The analysis output structure feeds directly into the script generation and Podcast Bible context stores.

```typescript
// Conceptual schema representing analysis payload segments
interface PodcastAnalysisResponse {
  audience: { demographics: string[]; pain_points: string[] };
  keywords: string[];
  titles: string[];
  outline: Array<{ segment_title: string; duration_minutes: number; talking_points: string[] }>;
  research_queries: string[];
}
```

Sources: `frontend/src/components/PodcastMaker/AnalysisPanel/AnalysisTabNav.tsx:1-20`, `backend/api/podcast/handlers/analysis.py:26-37`

---

