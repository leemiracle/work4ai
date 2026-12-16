<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · extra page LinkedIn Publishing & Post Analytics · fetched 2026-11-19 -->

# LinkedIn Publishing & Post Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/linkedin_posts_routes.py](backend/api/linkedin_posts_routes.py)
- [backend/models/linkedin_posts_models.py](backend/models/linkedin_posts_models.py)
- [backend/services/integrations/linkedin/posts_service.py](backend/services/integrations/linkedin/posts_service.py)
- [backend/services/integrations/linkedin/unipile_provider.py](backend/services/integrations/linkedin/unipile_provider.py)
- [backend/tests/api/test_linkedin_publish_route.py](backend/tests/api/test_linkedin_publish_route.py)
- [backend/tests/test_linkedin_unipile_publish.py](backend/tests/test_linkedin_unipile_publish.py)
- [docs/linkedin/LinkedIn_Style.md](docs/linkedin/LinkedIn_Style.md)
- [docs/linkedin_post_analytics_phase1_roadmap.md](docs/linkedin_post_analytics_phase1_roadmap.md)
- [frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx](frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/EmptyState.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/EmptyState.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/EngagementSummary.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/EngagementSummary.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/ErrorState.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/ErrorState.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/LoadingState.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/LoadingState.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/PostCard.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/PostCard.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/index.ts](frontend/src/components/LinkedInWriter/components/PostAnalytics/index.ts)
- [frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx](frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx)
- [frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts](frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts)

</details>



### Purpose and Scope
This page documents the technical implementation of LinkedIn publishing, Unipile provider integration, post analytics backend services, and frontend management components within ALwrity's LinkedIn Studio (`6.3.3`). It covers the end-to-end architecture from UI tabs and hooks down to backend normalization models and Unipile API interactions.

---

### 1. Unipile Integration & Provider Architecture

ALwrity integrates with LinkedIn via the Unipile API. The `UnipileProvider` class handles account connections, while `PostsService` manages fetching, parsing, and normalizing user posts and engagement metrics.

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["Natural Language & Domain Concepts"]
    A["LinkedIn Account Connection"]
    B["Post & Metric Retrieval"]
    C["Data Normalization"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    D["UnipileProvider"]:::class
    E["PostsService"]:::class
    F["_normalize_post & _normalize_engagement"]:::func
    G["PostEngagementMetrics & LinkedInPost"]:::model
  end

  A --> D
  B --> E
  C --> F
  F --> G

  classDef class fill:#f9f9f9,stroke:#333,stroke-width:2px;
  classDef func fill:#f9f9f9,stroke:#333,stroke-width:2px;
  classDef model fill:#f9f9f9,stroke:#333,stroke-width:2px;
```

`UnipileProvider` is initialized with API keys and DSN configuration [backend/services/integrations/linkedin/unipile_provider.py:136-153](). It provides methods to resolve user display names and avatars while filtering out internal platform IDs [backend/services/integrations/linkedin/unipile_provider.py:60-120]().

Sources:
- `backend/services/integrations/linkedin/unipile_provider.py:60-153`
- `backend/services/integrations/linkedin/posts_service.py:151-184`

---

### 2. Publishing Workflow & Routes

Publishing operations are controlled from the React frontend via `PublishLinkedInPanel`, which verifies social connection status before executing publish requests.

```mermaid
flowchart LR
  subgraph Frontend ["Frontend UI Space"]
    A["PublishLinkedInPanel.tsx"]
    B["useLinkedInSocialConnection"]
  end

  subgraph Backend ["Backend API Space"]
    C["publishLinkedInPost"]
    D["run_publish_preflight"]
    E["UnipileProvider"]
  end

  A -->|checks connection| B
  A -->|invokes API| C
  C -->|executes| D
  D -->|pushes via| E
```

The `PublishLinkedInPanel` component checks whether an account is connected (`connected`), validates that the target is a personal profile rather than an organization (`!isOrgTarget`), and ensures the draft text is non-empty before enabling the publication button [frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx:21-38](). Upon clicking, it invokes `publishLinkedInPost` and surfaces success or error states [frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx:43-62]().

Sources:
- `frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx:21-134`

---

### 3. Post Analytics Backend & Data Models

The `PostsService` handles interactions with Unipile's posts endpoints, mapping raw JSON responses into strongly-typed Pydantic schemas defined in `models/linkedin_posts_models.py`.

```python
# Conceptual flow of normalization in PostsService
raw_response = await self._client.get_user_posts(...)
posts = [_normalize_post(item) for item in raw_response.get("items", [])]
```

Key models include:
- `PostEngagementMetrics`: Tracks reactions, comments, reposts, impressions, clicks, followers gained, and calculated `engagement_rate` [backend/models/linkedin_posts_models.py:15-33]().
- `LinkedInPost`: Represents a single post with author metadata, share URL, timestamp, and reaction states [backend/models/linkedin_posts_models.py:53-88]().
- `PostListResponse`: Supports cursor-based pagination with `has_more` and `total_count` flags [backend/models/linkedin_posts_models.py:90-108]().

The service normalizes engagement counters with robust fallbacks between top-level properties and nested analytics objects [backend/services/integrations/linkedin/posts_service.py:78-107]().

Sources:
- `backend/services/integrations/linkedin/posts_service.py:27-141`
- `backend/models/linkedin_posts_models.py:15-108`

---

### 4. Frontend Analytics Panel, Hooks & Tab Bar

The frontend LinkedIn Studio interface is organized through a tab bar component (`LinkedInWriterTabBar`) that controls view switching between the dashboard, growth engine, recommendations, and analytics [frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx:10-54]().

```mermaid
flowchart TD
  subgraph UI ["User Interface Space"]
    A["LinkedInWriterTabBar.tsx"]
    B["PostAnalyticsPanel.tsx"]
    C["PostCard.tsx"]
    D["EngagementSummary.tsx"]
  end

  subgraph StateManagement ["State & API Hooks"]
    E["usePostAnalytics.ts"]
    F["postAnalyticsApi client"]
  end

  A -->|switches tab to analytics| B
  B -->|calls hook| E
  E -->|fetches data via| F
  B -->|renders metrics| D
  B -->|renders list| C
```

The `usePostAnalytics` hook manages component state (`idle`, `loading`, `loaded`, `error`), session storage caching with a 30-minute TTL, and pagination via `loadMorePosts` [frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts:8-158]().

`PostAnalyticsPanel` renders summary cards (`EngagementSummary`), post counts, and individual post items (`PostCard`) which support text truncation toggling and "Generate Similar Post" actions [frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx:16-170]().

Sources:
- `frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx:1-54`
- `frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts:1-158`
- `frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx:1-170`
- `frontend/src/components/LinkedInWriter/components/PostAnalytics/PostCard.tsx:1-215`
- `frontend/src/components/LinkedInWriter/components/PostAnalytics/EngagementSummary.tsx:1-204`

---

