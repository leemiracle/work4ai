<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 6 Content Creation Studios · fetched 2026-11-19 -->

# Content Creation Studios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/blog_writer/router.py](backend/api/blog_writer/router.py)
- [backend/api/blog_writer/seo_analysis.py](backend/api/blog_writer/seo_analysis.py)
- [backend/api/blog_writer/task_manager.py](backend/api/blog_writer/task_manager.py)
- [backend/api/podcast/handlers/research.py](backend/api/podcast/handlers/research.py)
- [backend/api/podcast/handlers/script.py](backend/api/podcast/handlers/script.py)
- [backend/api/podcast/models.py](backend/api/podcast/models.py)
- [backend/models/blog_models.py](backend/models/blog_models.py)
- [backend/services/blog_writer/core/blog_writer_service.py](backend/services/blog_writer/core/blog_writer_service.py)
- [backend/services/blog_writer/research/research_service.py](backend/services/blog_writer/research/research_service.py)
- [backend/services/blog_writer/seo/blog_seo_metadata_generator.py](backend/services/blog_writer/seo/blog_seo_metadata_generator.py)
- [backend/services/llm_providers/gemini_grounded_provider.py](backend/services/llm_providers/gemini_grounded_provider.py)
- [frontend/src/components/BlogWriter/BlogWriter.tsx](frontend/src/components/BlogWriter/BlogWriter.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/CoreMetadataTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/CoreMetadataTab.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/PreviewCard.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/PreviewCard.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/SocialMediaTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/SocialMediaTab.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/StructuredDataTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/StructuredDataTab.tsx)
- [frontend/src/components/BlogWriter/SEOAnalysisModal.tsx](frontend/src/components/BlogWriter/SEOAnalysisModal.tsx)
- [frontend/src/components/BlogWriter/SEOMetadataModal.tsx](frontend/src/components/BlogWriter/SEOMetadataModal.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel.tsx](frontend/src/components/PodcastMaker/AnalysisPanel.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard.tsx](frontend/src/components/PodcastMaker/PodcastDashboard.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts](frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts)
- [frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts](frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts)
- [frontend/src/components/PodcastMaker/types.ts](frontend/src/components/PodcastMaker/types.ts)
- [frontend/src/hooks/usePodcastProjectState.ts](frontend/src/hooks/usePodcastProjectState.ts)
- [frontend/src/services/blogWriterApi.ts](frontend/src/services/blogWriterApi.ts)
- [frontend/src/services/podcastApi.ts](frontend/src/services/podcastApi.ts)

</details>



## Purpose and Scope
ALwrity provides a set of dedicated, user-facing content generation surfaces (studios) tailored for specific marketing and publishing channels. These studios orchestrate complex, multi-phase AI pipelines—ranging from automated research and outline generation to SEO analysis, multi-speaker script formatting, and media rendering. 

This parent page outlines the high-level architecture and data flows of the content studios. For deep technical specifications, implementation details, and step-by-step workflows, refer to the respective child pages.

---

## 6.1 Blog Writer
The Blog Writer studio manages the end-to-end long-form publishing pipeline: initial research, dynamic outline generation, section-by-section content drafting, SEO validation, and multi-platform publishing. Core UI orchestrations are handled by the main controller component [frontend/src/components/BlogWriter/BlogWriter.tsx:44-193] alongside specialized management hooks [frontend/src/components/BlogWriter/BlogWriter.tsx:65-111].

Key architectural components include:
* **Pipeline Phases**: Research gathering, outline refinement, content generation, and SEO review.
* **Interactive Modals**: Real-time diff previews [frontend/src/components/BlogWriter/BlogWriter.tsx:24], SEO metadata configuration [frontend/src/components/BlogWriter/BlogWriter.tsx:23], and deep SEO analysis modals [frontend/src/components/BlogWriter/BlogWriter.tsx:22].
* **Backend Services**: Asynchronous task runners and text generation engines orchestrating structured markdown output.

```mermaid
graph TD
    UI["BlogWriter" "frontend/src/components/BlogWriter/BlogWriter.tsx:44-193"] --> State["useBlogWriterState" "frontend/src/components/BlogWriter/BlogWriter.tsx:65-111"]
    State --> SEO["useSEOManager" "frontend/src/components/BlogWriter/BlogWriter.tsx:122-174"]
    SEO --> Modals["SEOAnalysisModal & SEOMetadataModal" "frontend/src/components/BlogWriter/BlogWriter.tsx:22-23"]
    State --> API["blogWriterApi" "frontend/src/services/blogWriterApi.ts"]
    API --> BackEnd["BlogWriterService" "backend/services/blog_writer/core/blog_writer_service.py"]
```
*Sources: [frontend/src/components/BlogWriter/BlogWriter.tsx:44-193](), [frontend/src/services/blogWriterApi.ts](), [backend/services/blog_writer/core/blog_writer_service.py]()*

For details, see [Blog Writer](#6.1).

---

## 6.2 Podcast Maker
The Podcast Maker studio provides an interface for producing audio and video podcasts. It guides users through project initialization, audience analysis, Exa-powered research [backend/api/podcast/handlers/research.py:132-176], script generation with multi-speaker scene lines [backend/api/podcast/handlers/script.py:55-170], and media rendering queues.

Project state is managed across persistence hooks [frontend/src/hooks/usePodcastProjectState.ts:15-66] and workflow state machines [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-76].

```mermaid
graph TD
    Dash["PodcastDashboard" "frontend/src/components/PodcastMaker/PodcastDashboard.tsx:25-61"] --> State["usePodcastProjectState" "frontend/src/hooks/usePodcastProjectState.ts:15-66"]
    Dash --> Workflow["usePodcastWorkflow" "frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-76"]
    Workflow --> Api["podcastApi" "frontend/src/services/podcastApi.ts:1-1244"]
    Api --> ResEndpoint["podcast_research_exa" "backend/api/podcast/handlers/research.py:132-176"]
    Api --> ScriptEndpoint["generate_podcast_script" "backend/api/podcast/handlers/script.py:55-170"]
```
*Sources: [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:25-61](), [frontend/src/hooks/usePodcastProjectState.ts:15-66](), [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-76](), [frontend/src/services/podcastApi.ts:1-1243](), [backend/api/podcast/handlers/research.py:132-176](), [backend/api/podcast/handlers/script.py:55-170]*

For details, see [Podcast Maker](#6.2) (including [Podcast Workflow: Create, Analyze, Research & Script](#6.2.1) and [Podcast Rendering: Avatars, B-Roll, Audio & Video](#6.2.2)).

---

## 6.3 LinkedIn Studio
LinkedIn Studio focuses on professional networking content, featuring a specialized content editor, prompt generators for posts, articles, carousels, and video scripts, as well as a 7-phase profile optimization growth engine and Unipile-backed publishing pipelines.

For details, see [LinkedIn Studio](#6.3) (including [LinkedIn Content Generation & Editor](#6.3.1), [LinkedIn Profile Optimization & Growth Engine](#6.3.2), and [LinkedIn Publishing & Post Analytics](#6.3.3)).

---

## 6.4 Story Writer, YouTube Studio, Facebook Writer & Campaign/Product Marketing
ALwrity also supports auxiliary content surfaces optimized for alternative media formats and distribution networks:
* **Story Writer**: Handles creative narrative generation and media attachment services.
* **YouTube Studio**: Manages video metadata, channel handlers, and OAuth publishing integrations.
* **Facebook Writer**: Provides specialized social copy generation services.
* **Campaign & Product Marketing**: Offers campaign creators and hooks for product positioning assets.

For details, see [Story Writer, YouTube Studio, Facebook Writer & Campaign/Product Marketing](#6.4).

---

