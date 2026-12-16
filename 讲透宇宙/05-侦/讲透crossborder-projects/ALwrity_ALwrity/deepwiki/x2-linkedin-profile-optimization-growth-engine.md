<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · extra page LinkedIn Profile Optimization & Growth Engine · fetched 2026-11-19 -->

# LinkedIn Profile Optimization & Growth Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/linkedin_social_routes.py](backend/api/linkedin_social_routes.py)
- [backend/models/linkedin_social_models.py](backend/models/linkedin_social_models.py)
- [backend/prompts/linkedin/profile_optimization_prompt.py](backend/prompts/linkedin/profile_optimization_prompt.py)
- [backend/services/integrations/linkedin/profile_optimization_rubric.py](backend/services/integrations/linkedin/profile_optimization_rubric.py)
- [backend/services/integrations/linkedin/profile_optimization_service.py](backend/services/integrations/linkedin/profile_optimization_service.py)
- [backend/services/integrations/linkedin/profile_optimization_types.py](backend/services/integrations/linkedin/profile_optimization_types.py)
- [backend/services/integrations/linkedin/profile_optimization_validator.py](backend/services/integrations/linkedin/profile_optimization_validator.py)
- [backend/services/integrations/linkedin/profile_repository.py](backend/services/integrations/linkedin/profile_repository.py)
- [backend/services/integrations/linkedin/profile_validation_service.py](backend/services/integrations/linkedin/profile_validation_service.py)
- [backend/services/integrations/linkedin/profile_validation_types.py](backend/services/integrations/linkedin/profile_validation_types.py)
- [backend/services/integrations/linkedin/topic_recommendation_service.py](backend/services/integrations/linkedin/topic_recommendation_service.py)
- [backend/services/integrations/linkedin_oauth.py](backend/services/integrations/linkedin_oauth.py)
- [backend/tests/api/test_linkedin_profile_route.py](backend/tests/api/test_linkedin_profile_route.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_llm.py](backend/tests/services/integrations/linkedin/test_profile_optimization_llm.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_rubric.py](backend/tests/services/integrations/linkedin/test_profile_optimization_rubric.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_service.py](backend/tests/services/integrations/linkedin/test_profile_optimization_service.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_validator.py](backend/tests/services/integrations/linkedin/test_profile_optimization_validator.py)
- [frontend/src/api/linkedinSocial.ts](frontend/src/api/linkedinSocial.ts)
- [frontend/src/components/LinkedInWriter/components/ProfileCompletion/LinkedInProfileSetupPanel.tsx](frontend/src/components/LinkedInWriter/components/ProfileCompletion/LinkedInProfileSetupPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInAdvisorActionsBar.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInAdvisorActionsBar.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInProfileDebugStrip.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInProfileDebugStrip.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationCard.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationCard.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationIntro.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationIntro.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationPanel.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationSummaryBar.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationSummaryBar.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/profileOptimizationLabels.ts](frontend/src/components/LinkedInWriter/components/ProfileOptimization/profileOptimizationLabels.ts)
- [frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsPanel.tsx](frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsSummaryBar.tsx](frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsSummaryBar.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/DashboardActionModal.tsx](frontend/src/components/LinkedInWriter/components/dashboard/DashboardActionModal.tsx)
- [frontend/src/hooks/useLinkedInProfileCompletion.ts](frontend/src/hooks/useLinkedInProfileCompletion.ts)
- [frontend/src/hooks/useLinkedInProfileOptimization.ts](frontend/src/hooks/useLinkedInProfileOptimization.ts)
- [frontend/src/hooks/useLinkedInSocialConnection.ts](frontend/src/hooks/useLinkedInSocialConnection.ts)

</details>



## Purpose & Scope
This document specifies the technical architecture, data flow, and implementation details of the LinkedIn Profile Optimization & Growth Engine within the ALwrity platform. The engine operates as a 7-phase analytical pipeline that ingests raw LinkedIn profile data via external providers (such as Unipile or Zernio), builds a normalized semantic profile context, executes a deterministic scoring rubric, derives AI profile intelligence via Gemini LLM integration, and manages an interactive profile optimization backlog with batched completion tracking.

Sources: `backend/api/linkedin_social_routes.py:134-142` [backend/api/linkedin_social_routes.py](), `backend/models/linkedin_social_models.py:90-213` [backend/models/linkedin_social_models.py]()

---

## 1. The 7-Phase Profile Intelligence Pipeline
The profile optimization engine processes user accounts through seven sequential analytical phases, tracked in both backend services and frontend UI hooks.

```mermaid
graph TD
    sub5["Natural Language Space: User Profile Pipeline"]
    sub6["Code Entity Space: Backend Services & Routes"]

    Phase1["Phase 1: Acquire Profile Data"] --> Route1["backend/api/linkedin_social_routes.py:get_linkedin_profile"]
    Route1 --> Service1["services/integrations/linkedin/profile_service.py:get_or_fetch_profile"]

    Phase2["Phase 2: Build Profile Context"] --> Service2["services/integrations/linkedin/profile_context_service.py:get_or_build_profile_context"]
    
    Phase3["Phase 3: Validate Profile"] --> Service3["services/integrations/linkedin/profile_validation_service.py:get_or_validate_profile_context"]

    Phase4["Phase 4: Profile Completion"] --> Service4["services/integrations/linkedin/profile_completion_service.py:complete_profile"]

    Phase5["Phase 5: AI Profile Intelligence"] --> Service5["services/integrations/linkedin/profile_intelligence_service.py:get_or_generate_profile_intelligence"]

    Phase6["Phase 6: Topic Recommendations"] --> Service6["services/integrations/linkedin/topic_recommendation_service.py:get_or_generate_topic_recommendations"]

    Phase7["Phase 7: Profile Optimization"] --> Service7["services/integrations/linkedin/profile_optimization_service.py:get_or_generate_profile_optimization"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px,color:#000;
```
*Figure 1: Bridge from Natural Language Pipeline Phases to Backend Code Entities.*

Sources: `backend/api/linkedin_social_routes.py:134-142` [backend/api/linkedin_social_routes.py](), `frontend/src/hooks/useLinkedInProfileCompletion.ts:101-181` [frontend/src/hooks/useLinkedInProfileCompletion.ts]()

---

## 2. Validation Rubric & Scoring
The validation layer evaluates profile completeness and computes best-practice optimization scores (0–100) using a deterministic rule engine before invoking LLM generation.

| Rule ID / Section | Target Field / Criterion | Severity | Impact on Score |
|-------------------|--------------------------|----------|-----------------|
| `headline` | Professional title & keyword density | High | Deducts 15 pts |
| `summary` | About section narrative length > 150 chars | High | Deducts 20 pts |
| `profile_photo` | Presence of avatar image URL | High | Deducts 15 pts |
| `custom_url` | Clean public identifier slug | Medium | Deducts 10 pts |
| `experience` | At least 1 detailed work history entry | High | Deducts 20 pts |
| `skills` | Minimum 5 endorsed skills | Medium | Deducts 10 pts |

The score basis transitions dynamically (`rubric` → `rubric_with_progress` → `completeness_fallback`) as the user completes optimization tasks in the frontend UI.

Sources: `backend/models/linkedin_social_models.py:105-121` [backend/models/linkedin_social_models.py](), `backend/services/integrations/linkedin/profile_optimization_rubric.py:59-62` [backend/services/integrations/linkedin/profile_optimization_rubric.py]()

---

## 3. Topic Recommendations & Growth Impact
Phase 6 analyzes the synthesized profile intelligence and produces actionable topic recommendations. Each recommendation specifies its target audience, growth impact (`High`, `Medium`, `Low`), and recommended format (`LinkedIn Post` or `LinkedIn Article`).

```json
{
  "id": "rec-1",
  "title": "Scaling FastAPI Microservices under High Load",
  "why_this_fits": "Aligns with your senior backend engineering expertise and target audience of platform engineers.",
  "recommended_format": "LinkedIn Post",
  "target_audience": ["Software Engineers", "Backend Leads"],
  "growth_impact": "High"
}
```

Frontend state management for these recommendations is handled via `useLinkedInProfileCompletion` and rendered using `TopicRecommendationsPanel`.

Sources: `frontend/src/api/linkedinSocial.ts:161-181` [frontend/src/api/linkedinSocial.ts](), `frontend/src/hooks/useLinkedInProfileCompletion.ts:115-124` [frontend/src/hooks/useLinkedInProfileCompletion.ts]()

---

## 4. Profile Optimization Backlog & Batching
Phase 7 generates an optimization backlog containing 10–15 recommendations stored in the per-user SQLite database (`backend/services/integrations/linkedin_oauth.py`). The active batch presents 5 items at a time (`PROFILE_OPTIMIZATION_ACTIVE_BATCH_SIZE`).

```mermaid
graph TD
    sub5["Natural Language Space: Optimization Backlog Flow"]
    sub6["Code Entity Space: State & Storage Modules"]

    UserClick["User Clicks Improve My Profile"] --> Hook["useLinkedInProfileOptimization.ts:loadOptimization"]
    Hook --> API["linkedinSocial.ts:runLinkedInProfileOptimization"]
    API --> Route["linkedin_social_routes.py:get_or_generate_profile_optimization"]
    Route --> Storage["profile_repository.py:save_profile_optimization"]
    Storage --> DB[("sqlite3: linkedin_oauth_tokens / analysis_context")]
    
    ItemComplete["User Completes Recommendation"] --> CompleteHook["useLinkedInProfileOptimization.ts:markOptimizationItemComplete"]
    CompleteHook --> CompleteRoute["linkedin_social_routes.py:complete_profile_optimization_recommendation"]
    CompleteRoute --> Service["profile_optimization_service.py:advance_profile_optimization_batch"]
    Service --> NextBatch["Load Next Batch / Dispatch Strength Update"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px,color:#000;
```
*Figure 2: Bridge from Backlog Actions to Storage and State Management Entities.*

Sources: `backend/services/integrations/linkedin/profile_optimization_types.py:13-17` [backend/services/integrations/linkedin/profile_optimization_types.py](), `frontend/src/hooks/useLinkedInProfileOptimization.ts:64-150` [frontend/src/hooks/useLinkedInProfileOptimization.ts](), `backend/services/integrations/linkedin_oauth.py:148-164` [backend/services/integrations/linkedin_oauth.py]()

---

## 5. LLM Validators, Prompts & Error Handling
The optimization service uses Gemini models (`gemini-2.5-flash`) governed by strict Pydantic models and JSON schemas to prevent malformed LLM responses.

* **Schema Definition**: `profile_optimization_json_schema()` and `profile_optimization_gemini_json_schema()` define strict property validations for recommendations.
* **Validator**: `validate_profile_optimization_batch_payload()` enforces array bounds and required properties (`profile_section`, `issue`, `why_it_matters`, `current_state_summary`, `recommended_action`, `impact`, `effort`).
* **Error Handling**: Structured failures are caught and formatted using `_make_analysis_error` in `backend/api/linkedin_social_routes.py`, returning standardized `ProfileAnalysisErrorResponse` objects with phase numbers, error codes, and user-facing messages.

Sources: `backend/services/integrations/linkedin/profile_optimization_types.py:84-104` [backend/services/integrations/linkedin/profile_optimization_types.py](), `backend/api/linkedin_social_routes.py:147-173` [backend/api/linkedin_social_routes.py](), `backend/services/integrations/linkedin/profile_optimization_validator.py:24-26` [backend/services/integrations/linkedin/profile_optimization_validator.py]()

---

