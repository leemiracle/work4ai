<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 7 Planning, SEO & Growth · fetched 2026-11-19 -->

# Planning, SEO & Growth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/seo_dashboard.py](backend/api/seo_dashboard.py)
- [backend/models/semantic_health_check.py](backend/models/semantic_health_check.py)
- [backend/models/semantic_monitoring_snapshot.py](backend/models/semantic_monitoring_snapshot.py)
- [backend/services/intelligence/monitoring/semantic_dashboard.py](backend/services/intelligence/monitoring/semantic_dashboard.py)
- [backend/services/onboarding/progress_service.py](backend/services/onboarding/progress_service.py)
- [backend/services/scheduler/core/check_cycle_handler.py](backend/services/scheduler/core/check_cycle_handler.py)
- [backend/services/seo/dashboard_service.py](backend/services/seo/dashboard_service.py)
- [backend/tests/test_sif4_p0_foundation.py](backend/tests/test_sif4_p0_foundation.py)
- [frontend/src/api/seoDashboard.ts](frontend/src/api/seoDashboard.ts)
- [frontend/src/components/MainDashboard/MainDashboard.tsx](frontend/src/components/MainDashboard/MainDashboard.tsx)

</details>



This parent page provides a high-level overview of ALwrity's planning, search engine optimization (SEO), growth engines, and command center dashboards. These modules combine content strategy formulation, real-time semantic monitoring, multi-platform analytics (Google Search Console and Bing), automated backlink outreach, and the main user dashboard.

For deep technical details, refer to the child pages:
- [Content Planning & Strategy Engine](#7.1)
- [SEO Dashboard & SEO Tools](#7.2)
- [Backlink Outreach](#7.3)
- [Main Dashboard & Team Activity](#7.4)

```mermaid
graph TD
    A["Planning & SEO OS"] --> B["Content Strategy Engine"]
    A --> C["SEO Dashboard API"]
    A --> D["Backlink Outreach"]
    A --> E["Main Dashboard Shell"]
    
    B -->|Persists via| F["OnboardingDataIntegrationService"]
    C -->|Orchestrates via| G["SEODashboardService"]
    C -->|Monitors via| H["RealTimeSemanticMonitor"]
    E -->|Renders via| I["MainDashboard.tsx"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `backend/api/seo_dashboard.py:1-38` [backend/api/seo_dashboard.py:1-38](), `backend/services/seo/dashboard_service.py:38-51` [backend/services/seo/dashboard_service.py:38-51](), `frontend/src/components/MainDashboard/MainDashboard.tsx:1-30` [frontend/src/components/MainDashboard/MainDashboard.tsx:1-30]()*

---

## Content Planning & Strategy Engine

The Content Planning and Strategy Engine orchestrates long-term editorial calendars, AI-powered strategy generation, and brand alignment using onboarding data integration. It translates raw user intent and website analysis into actionable, structured content strategies.

For comprehensive details on strategy CRUD endpoints, autofill mechanics, calendar generation, and intelligence panels, see [Content Planning & Strategy Engine](#7.1).

*Sources: `backend/api/seo_dashboard.py:15-24` [backend/api/seo_dashboard.py:15-24]()*

---

## SEO Dashboard & SEO Tools

The SEO Dashboard aggregates analytics from Google Search Console (GSC) [backend/services/gsc_service.py:1-10]() and Bing Webmaster Tools [backend/services/integrations/bing_oauth.py:1-10]() via `SEODashboardService` [backend/services/seo/dashboard_service.py:38-51](). It pairs traditional ranking metrics with the Semantic Intelligence Framework (SIF) through `RealTimeSemanticMonitor` [backend/services/intelligence/monitoring/semantic_dashboard.py:64-114]() to track semantic health, technical audits, and content gaps.

```mermaid
graph TD
    subgraph "Frontend Client"
        A["seoDashboard.ts"] -->|GET /api/seo-dashboard/data| B["seo_dashboard.py"]
    end
    subgraph "Backend Services"
        B -->|Invokes| C["SEODashboardService"]
        C -->|Fetches GSC| D["GSCService"]
        C -->|Fetches Bing| E["BingOAuthService"]
        B -->|Queries SIF| F["RealTimeSemanticMonitor"]
        F -->|Persists Ledger| G["SemanticHealthCheck"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `backend/api/seo_dashboard.py:1-40` [backend/api/seo_dashboard.py:1-40](), `backend/services/seo/dashboard_service.py:38-51` [backend/services/seo/dashboard_service.py:38-51](), `frontend/src/api/seoDashboard.ts:127-215` [frontend/src/api/seoDashboard.ts:127-215]()*

For endpoints, semantic health scoring, GSC/Bing sync routines, and sitemap/pagespeed tooling, see [SEO Dashboard & SEO Tools](#7.2).

*Sources: `backend/api/seo_dashboard.py:112-200` [backend/api/seo_dashboard.py:112-200]()*

---

## Backlink Outreach

The Backlink Outreach module manages end-to-end link building campaigns. It handles prospect discovery, lead management, validation policies, automated SMTP email dispatch, and IMAP reply monitoring.

For architectural specifics on campaign workflows, outreach stores, and inbox synchronization, see [Backlink Outreach](#7.3).

*Sources: `backend/api/seo_dashboard.py:1-20` [backend/api/seo_dashboard.py:1-20]()*

---

## Main Dashboard & Team Activity

The Main Dashboard serves as the central command hub (`MainDashboard.tsx`) [frontend/src/components/MainDashboard/MainDashboard.tsx:43-45](). It binds lifecycle pillars, the Today workflow widget, team huddle feeds, SIF indexing health polling [frontend/src/components/MainDashboard/MainDashboard.tsx:132-165](), and asynchronous onboarding background tasks status [frontend/src/components/MainDashboard/MainDashboard.tsx:168-192]().

For layout definitions, state management via Zustand stores, and approvals interfaces, see [Main Dashboard & Team Activity](#7.4).

*Sources: `frontend/src/components/MainDashboard/MainDashboard.tsx:36-192` [frontend/src/components/MainDashboard/MainDashboard.tsx:36-192]()*

---

