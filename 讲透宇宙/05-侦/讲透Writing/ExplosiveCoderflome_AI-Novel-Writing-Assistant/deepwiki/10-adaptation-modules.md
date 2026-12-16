<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 10 Adaptation Modules · fetched 2026-11-12 -->

# Adaptation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/comic.ts
- client/src/api/drama.ts
- client/src/api/queryKeys.ts
- client/src/pages/comic/ComicImageGenerationNotice.tsx
- client/src/pages/comic/ComicProjectPage.tsx
- client/src/pages/comic/ComicWorkspacePage.tsx
- client/src/pages/comic/project/CharactersPanel.tsx
- client/src/pages/comic/project/EpisodeListPanel.tsx
- client/src/pages/comic/project/PanelsGridPanel.tsx
- client/src/pages/drama/DramaProjectPage.tsx
- client/src/pages/drama/components/DramaVisualPanel.tsx
- docs/wiki/workflows/comic-character-asset-pipeline.md
- docs/wiki/workflows/comic-panel-production-prompt-governance.md
- docs/wiki/workflows/short-drama-workspace.md
- server/src/modules/comic/http/comicRoutes.ts
- server/src/modules/drama/http/dramaRoutes.ts
- server/src/prisma/schema.prisma
- server/src/prisma/schema.sqlite.prisma
- server/src/prompting/prompts/comic/comic.prompts.ts
- server/src/services/adaptation/contracts/sourceBundle.ts
- server/src/services/adaptation/source/NovelSourceAdapter.ts
- server/src/services/adaptation/source/SourceContentPort.ts
- server/src/services/comic/ComicCharacterImageService.ts
- server/src/services/comic/ComicPanelImageService.ts
- server/src/services/comic/ComicPanelScriptService.ts
- server/src/services/drama/DramaVideoPromptService.ts
- server/src/services/drama/contracts/sourceBundle.ts
- server/src/services/drama/production/DramaBatchOrchestrator.ts
- server/src/services/drama/source/NovelSourceAdapter.ts
- server/src/services/drama/source/SourceContentPort.ts
- server/src/services/drama/video/VideoProviderPort.ts
- server/tests/adaptationDecoupling.test.js
- server/tests/comicDecoupling.test.js
- server/tests/dramaForge.test.js
- server/tests/dramaPipelineContract.test.js
- server/tests/novelAdaptationBoundary.test.js

</details>



The Adaptation Modules extend the core novel engine by providing specialized pipelines to transform written prose into visual media formats. Currently, the system supports two primary adaptation paths: **Comic (漫画)** and **Short Drama (短剧)**.

Both modules operate on a shared "Source-Bundle" abstraction, which decouples the adaptation process from the live novel state, allowing creators to freeze a version of the story before beginning the intensive visual production lifecycle.

## High-Level Adaptation Workflow

The transition from text to visual media follows a structured progression across both pipelines:

1.  **Source Ingestion**: Importing content from the Novel engine or raw text into a `SourceBundle` [server/src/prisma/schema.prisma:1008-1015]().
2.  **Strategic Planning**: Defining the adaptation's target audience, commercial "paywalls," and visual style [docs/wiki/workflows/short-drama-workspace.md:20-21]().
3.  **Structural Adaptation**: Converting chapters into episode outlines and subsequently into detailed scripts (panels for comics, shots for drama) [server/src/modules/drama/http/dramaRoutes.ts:11-18]().
4.  **Asset Production**: Generating consistent character designs and visual anchors [docs/wiki/workflows/comic-character-asset-pipeline.md:9-14]().
5.  **Media Generation**: Invoking external AI providers for images, video, and audio [server/src/services/drama/video/VideoProviderPort.ts:141-146]().

### Natural Language to Code Entity Space: Project Lifecycle

This diagram maps the conceptual adaptation phases to the underlying service architecture and data models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel Content"] --> B["Adaptation Strategy"]
        B --> C["Visual Scripting"]
        C --> D["Media Assets"]
    end

    subgraph "Code Entity Space"
        direction TB
        E["NovelSourceAdapter"] --> F["DramaProject / ComicProject"]
        F --> G["DramaStrategyService / ComicEpisodePlanService"]
        G --> H["DramaStoryboardService / ComicPanelScriptService"]
        H --> I["DramaBatchOrchestrator / ComicBatchOrchestrator"]
        
        I --> J[("Prisma: DramaShot / ComicPanel")]
        I --> K["VideoProviderPort / ImageProvider"]
    end

    A -.-> E
    B -.-> G
    C -.-> H
    D -.-> K
```
**Sources:** [server/src/modules/drama/http/dramaRoutes.ts:7-25](), [server/src/modules/comic/http/comicRoutes.ts:6-14](), [docs/wiki/workflows/short-drama-workspace.md:9-18]()

---

## 10.1 Comic Adaptation Pipeline

The Comic module focuses on transforming narrative beats into a "Webtoon" style vertical scroll format. It emphasizes character consistency across panels and structured panel descriptions for image generation.

*   **Character Asset Pipeline**: Manages `character-sheet` (three-view designs), `character-expression` (emotion matrices), and `character-face` (crops for multi-character panels) [docs/wiki/workflows/comic-character-asset-pipeline.md:9-14]().
*   **Panel Scripting**: Uses `ComicPanelScriptService` to break down episodes into panels with specific `panelType` (establishing, close-up, action) and `densityLevel` [server/src/api/comic.ts:70-87]().
*   **Image Generation**: Orchestrated by `ComicPanelImageService`, which injects `visualAnchor` text and image references to maintain character stability [docs/wiki/workflows/comic-character-asset-pipeline.md:35-40]().

For details, see [Comic Adaptation Pipeline](#10.1).

---

## 10.2 Short Drama Production Pipeline

The Short Drama module is designed for the high-paced "vertical screen" (竖屏) drama industry. It incorporates commercial logic such as paywall placement and rhythm control into the creative process.

*   **Paywall Strategy**: The `paywallPlan` defines the `firstPaywallAt` episode and the `intensityCurve` required to convert free viewers into paying subscribers [server/tests/dramaForge.test.js:35-47]().
*   **Quality & Compliance**: The `DramaQualityGate` and `DramaComplianceService` automatically audit scripts for "cliffhanger strength" and regulatory risks (e.g., medical misinformation, violence) [server/tests/dramaForge.test.js:61-125]().
*   **Audio-Visual Production**: Features a versioned `DramaVideoPrompt` system and a `DramaBatchOrchestrator` to manage large-scale generation of shots, TTS (Text-to-Speech), and SRT subtitle exports [docs/wiki/workflows/short-drama-workspace.md:41-55]().

For details, see [Short Drama Production Pipeline](#10.2).

---

## Shared Infrastructure: Ports and Orchestration

Both adaptation modules share a common architectural pattern for interacting with external AI capabilities and managing asynchronous tasks.

### Media Provider Abstraction
To support various AI models (Sora, Kling, Runway, etc.), the system uses a "Port" pattern. Providers register their capabilities, such as whether they support reference images (`supportsRefImages`) or their cost per unit [server/src/api/drama.ts:228-243]().

```mermaid
classDiagram
    class VideoProviderPort {
        <<interface>>
        +createTask(params)
        +getTaskStatus(taskId)
    }
    class TTSProviderPort {
        <<interface>>
        +synthesize(params)
    }
    class DramaBatchOrchestrator {
        +processKeyframes()
        +processVideos()
        +processTTS()
    }
    
    DramaBatchOrchestrator --> VideoProviderPort : "invokes"
    DramaBatchOrchestrator --> TTSProviderPort : "invokes"
    VideoProviderPort <|-- MockVideoProvider : "implements"
    VideoProviderPort <|-- HttpVideoProvider : "implements"
```
**Sources:** [server/src/services/drama/video/VideoProviderPort.ts:25](), [server/src/services/drama/audio/TTSProviderPort.ts:21](), [server/src/services/drama/production/DramaBatchOrchestrator.ts:23]()

### Key Shared Components

| Component | Responsibility |
| :--- | :--- |
| **NovelSourceAdapter** | Extracts synopsis, beats, and characters from a `Novel` entity into a frozen `SourceBundle`. [server/src/services/drama/source/NovelSourceAdapter.ts]() |
| **Batch Orchestrators** | Manage long-running jobs for generating entire episodes of media, tracking costs and failures. [server/src/api/drama.ts:247-260]() |
| **History & Versioning** | Both `keyframeData` and `videoPrompts` maintain a `history` array to allow creators to revert to previous AI iterations. [docs/wiki/workflows/short-drama-workspace.md:39-42]() |

**Sources:** [server/src/prisma/schema.prisma:1008-1150](), [client/src/api/drama.ts:87-95](), [client/src/api/comic.ts:8-21]()

---

