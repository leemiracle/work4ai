<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · extra page LinkedIn Content Generation & Editor · fetched 2026-11-19 -->

# LinkedIn Content Generation & Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/models/linkedin_models.py](backend/models/linkedin_models.py)
- [backend/routers/linkedin.py](backend/routers/linkedin.py)
- [backend/services/integrations/linkedin/unipile_client.py](backend/services/integrations/linkedin/unipile_client.py)
- [backend/services/linkedin/content_generator.py](backend/services/linkedin/content_generator.py)
- [backend/services/linkedin/content_generator_prompts/article_prompts.py](backend/services/linkedin/content_generator_prompts/article_prompts.py)
- [backend/services/linkedin/content_generator_prompts/carousel_generator.py](backend/services/linkedin/content_generator_prompts/carousel_generator.py)
- [backend/services/linkedin/content_generator_prompts/carousel_prompts.py](backend/services/linkedin/content_generator_prompts/carousel_prompts.py)
- [backend/services/linkedin/content_generator_prompts/post_prompts.py](backend/services/linkedin/content_generator_prompts/post_prompts.py)
- [backend/services/linkedin/content_generator_prompts/video_script_generator.py](backend/services/linkedin/content_generator_prompts/video_script_generator.py)
- [backend/services/linkedin/content_generator_prompts/video_script_prompts.py](backend/services/linkedin/content_generator_prompts/video_script_prompts.py)
- [backend/services/linkedin_service.py](backend/services/linkedin_service.py)
- [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx](frontend/src/components/LinkedInWriter/LinkedInWriter.tsx)
- [frontend/src/components/LinkedInWriter/components/ContentEditor.tsx](frontend/src/components/LinkedInWriter/components/ContentEditor.tsx)
- [frontend/src/components/LinkedInWriter/components/GroundingDataDisplay.tsx](frontend/src/components/LinkedInWriter/components/GroundingDataDisplay.tsx)
- [frontend/src/components/LinkedInWriter/components/Header.tsx](frontend/src/components/LinkedInWriter/components/Header.tsx)
- [frontend/src/components/LinkedInWriter/components/LinkedInConnectedProfileCard.tsx](frontend/src/components/LinkedInWriter/components/LinkedInConnectedProfileCard.tsx)
- [frontend/src/components/LinkedInWriter/components/LoadingIndicator.tsx](frontend/src/components/LinkedInWriter/components/LoadingIndicator.tsx)
- [frontend/src/components/LinkedInWriter/components/ProgressTracker.tsx](frontend/src/components/LinkedInWriter/components/ProgressTracker.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/OptimiseProfileControl.tsx](frontend/src/components/LinkedInWriter/components/dashboard/OptimiseProfileControl.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/ProfileAnalysisReadyModal.tsx](frontend/src/components/LinkedInWriter/components/dashboard/ProfileAnalysisReadyModal.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/WorkflowActionModals.tsx](frontend/src/components/LinkedInWriter/components/dashboard/WorkflowActionModals.tsx)
- [frontend/src/components/LinkedInWriter/components/index.ts](frontend/src/components/LinkedInWriter/components/index.ts)
- [frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts](frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts)
- [frontend/src/components/LinkedInWriter/utils/contentFormatters.ts](frontend/src/components/LinkedInWriter/utils/contentFormatters.ts)
- [frontend/src/components/LinkedInWriter/utils/enhancedPersistence.ts](frontend/src/components/LinkedInWriter/utils/enhancedPersistence.ts)
- [frontend/src/components/TextEditor/CitationHoverHandler.tsx](frontend/src/components/TextEditor/CitationHoverHandler.tsx)
- [frontend/src/components/TextEditor/ContentDisplayArea.tsx](frontend/src/components/TextEditor/ContentDisplayArea.tsx)
- [frontend/src/components/TextEditor/TextSelectionHandler.tsx](frontend/src/components/TextEditor/TextSelectionHandler.tsx)
- [frontend/src/services/linkedInWriterApi.ts](frontend/src/services/linkedInWriterApi.ts)

</details>



## Purpose and Scope

Section 6.3.1 covers the technical implementation of the **LinkedIn Content Generation & Editor** surface within ALwrity. This module provides professional content generation across four formats—posts, articles, carousels, and video scripts—integrated with real-time web research grounding, inline writing assistance, Copilot actions, and session persistence.

Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:1-60](), [`backend/services/linkedin/content_generator.py:1-35]()

---

## 1. Frontend Component Hierarchy & State Management

The LinkedIn Studio frontend is anchored by `LinkedInWriter` which wraps the view inside a `PlatformPersonaProvider` configured for the `linkedin` platform [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:54-60](). The core business logic is encapsulated within the `useLinkedInWriter` custom hook, managing state variables for drafts, generation status, progress steps, and direct API actions.

```mermaid
title "Frontend Component & Hook Architecture"
graph TD
    subcode["Code Entity Space"]
    LW["LinkedInWriter.tsx"] --> LWC["LinkedInWriterContent.tsx"]
    LWC --> ULW["useLinkedInWriter.ts"]
    LWC --> CE["ContentEditor.tsx"]
    CE --> CDA["ContentDisplayArea.tsx"]
    CE --> WAC["WritingAssistantCard.tsx"]
    ULW --> LIAPI["linkedInWriterApi.ts"]
    
    style LW fill:#fff,stroke:#000,stroke-width:1px
    style LWC fill:#fff,stroke:#000,stroke-width:1px
    style ULW fill:#fff,stroke:#000,stroke-width:1px
    style CE fill:#fff,stroke:#000,stroke-width:1px
    style CDA fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:50-120](), [`frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts:18-35]()

### Key State & Hook Entities

| Entity Name | File Path | Role & Responsibilities |
| :--- | :--- | :--- |
| `LinkedInWriter` | `frontend/src/components/LinkedInWriter/LinkedInWriter.tsx` | Entry component initializing persona context and rendering view layout. |
| `useLinkedInWriter` | `frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts` | Manages draft text, progress steps, generation triggers, and history state. |
| `ContentEditor` | `frontend/src/components/LinkedInWriter/components/ContentEditor.tsx` | Manages editing modes, text selection replacement, and tool integration. |
| `ContentDisplayArea` | `frontend/src/components/TextEditor/ContentDisplayArea.tsx` | Renders formatted markdown, highlights citations, and anchors writing assistant cards. |

Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:50-60](), [`frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts:18-35](), [`frontend/src/components/LinkedInWriter/components/ContentEditor.tsx:38-57]()

---

## 2. Backend Generation Pipeline & API Architecture

When a generation request is initiated, the FastAPI router validates the user context and rate limits before delegating execution to `LinkedInService` [backend/routers/linkedin.py:141-187](). The generation flow combines research retrieval via `ResearchHandler` with LLM text synthesis via `ContentGenerator` [backend/services/linkedin_service.py:71-126]().

```mermaid
title "Backend Generation & Research Pipeline"
graph TD
    subcode["Code Entity Space"]
    API["router (/api/linkedin/generate-post)"] --> LS["LinkedInService.generate_linkedin_post"]
    LS --> RH["ResearchHandler.conduct_research"]
    LS --> CG["ContentGenerator.generate_grounded_post_content"]
    CG --> LLM["llm_text_gen"]
    LS --> CP["ContentGenerator.generate_post"]
    
    style API fill:#fff,stroke:#000,stroke-width:1px
    style LS fill:#fff,stroke:#000,stroke-width:1px
    style RH fill:#fff,stroke:#000,stroke-width:1px
    style CG fill:#fff,stroke:#000,stroke-width:1px
    style LLM fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [`backend/routers/linkedin.py:141-187](), [`backend/services/linkedin_service.py:71-126]()

### Core Backend Services

| Class / Function | File Path | Description |
| :--- | :--- | :--- |
| `generate_post` | `backend/routers/linkedin.py` | FastAPI route handling post generation with Clerk auth and rate limits. |
| `LinkedInService` | `backend/services/linkedin_service.py` | Central facade coordinating research, grounding, and quality analysis. |
| `ContentGenerator` | `backend/services/linkedin/content_generator.py` | Manages platform persona caching, prompt construction, and citation extraction. |
| `llm_text_gen` | `backend/services/llm_providers/main_text_generation.py` | Provider-agnostic text generation utility supporting multi-LLM backends. |

Sources: [`backend/routers/linkedin.py:160-187](), [`backend/services/linkedin_service.py:36-48](), [`backend/services/linkedin/content_generator.py:33-48]()

---

## 3. Prompt Generators & Content Formats

The system supports four dedicated content structures through specialized prompt builders and generators located in `backend/services/linkedin/content_generator_prompts/`:

1. **Posts (`PostPromptBuilder`)**: Generates short-form updates with hook optimization, hashtag categorization, and call-to-action integration.
2. **Articles (`ArticlePromptBuilder`)**: Generates long-form thought-leadership pieces with section outlines and SEO metadata.
3. **Carousels (`CarouselGenerator`)**: Produces slide-by-slide breakdowns with visual element instructions and design notes.
4. **Video Scripts (`VideoScriptGenerator`)**: Outputs structured scripts containing visual hooks, primary dialogue segments, captions, and thumbnail suggestions.

Sources: [`backend/services/linkedin/content_generator.py:19-27](), [`frontend/src/services/linkedInWriterApi.ts:55-107]()

---

## 4. Grounding Display & Citation Integration

Grounded content generation injects real-time research findings (Exa/Tavily/Google) into the LLM context. The resulting text includes `[Source N]` markers. The frontend parses these markers to render interactive citation hover cards (`CitationHoverHandler`) and grounding metadata panels (`GroundingDataDisplay`).

```mermaid
title "Grounding & Citation Data Flow"
graph TD
    subcode["Code Entity Space"]
    RS["ResearchSources (Exa/Tavily)"] --> CG["ContentGenerator._build_research_context"]
    CG --> LLM["llm_text_gen"]
    LLM --> RES["LinkedInPostResponse (with citations)"]
    RES --> FDC["formatDraftContent()"]
    FDC --> CDA["ContentDisplayArea.tsx"]
    CDA --> CHH["CitationHoverHandler.tsx"]
    
    style RS fill:#fff,stroke:#000,stroke-width:1px
    style CG fill:#fff,stroke:#000,stroke-width:1px
    style LLM fill:#fff,stroke:#000,stroke-width:1px
    style RES fill:#fff,stroke:#000,stroke-width:1px
    style CDA fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [`backend/services/linkedin/content_generator.py:111-138](), [`frontend/src/components/TextEditor/ContentDisplayArea.tsx:78-82]()

---

## 5. Persistence & Asset Management

The editor maintains robust state persistence via `CopilotPersistenceManager` and local storage utilities, saving chat histories, user preferences, and draft contents across sessions. Additionally, users can persist generated drafts directly into the platform's central Asset Library using `saveLinkedInToAssetLibrary`.

Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:27-30](), [`frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts:1-16]()

---

