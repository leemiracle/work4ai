<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- backend-node/src/db/migrate.js
- backend-node/src/routes/audio.js
- backend-node/src/routes/drama.js
- backend-node/src/routes/index.js
- backend-node/src/routes/storyboards.js
- backend-node/src/routes/videos.js
- backend-node/src/services/aiConfigService.js
- backend-node/src/services/characterLibraryService.js
- backend-node/src/services/dramaExportService.js
- backend-node/src/services/dramaImportService.js
- backend-node/src/services/episodeStoryboardService.js
- backend-node/src/services/imageClient.js
- backend-node/src/services/imageService.js
- backend-node/src/services/promptI18n.js
- backend-node/src/services/propService.js
- backend-node/src/services/sceneService.js
- backend-node/src/services/ttsService.js
- backend-node/src/services/videoClient.js
- backend-node/src/services/videoMergeService.js
- frontweb/src/api/drama.js
- frontweb/src/components/AIConfigContent.vue
- frontweb/src/views/FilmCreate.vue

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the LocalMiniDrama system.

## 1. Core Domain Concepts

The following terms represent the primary entities and workflows in the AI short-drama production pipeline.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Drama (剧集/项目)** | The top-level project entity containing metadata (title, style, aspect ratio) and multiple episodes. | [backend-node/src/db/migrate.js:101-115]() |
| **Episode (分集)** | A single chapter within a Drama, containing the raw script and a collection of storyboards. | [backend-node/src/db/migrate.js:118-131]() |
| **Storyboard (分镜)** | A single shot or "frame" within an episode. It includes visual descriptions, dialogue, camera settings, and associated media. | [backend-node/src/db/migrate.js:134-173]() |
| **Asset (资产)** | Generic term for **Characters**, **Scenes**, and **Props** extracted from scripts to maintain visual consistency. | [backend-node/src/routes/index.js:19-19]() |
| **Identity Anchor (身份锚点)** | The mechanism of using a fixed character/scene image as a reference for AI generation to ensure visual continuity. | [backend-node/src/services/characterLibraryService.js:45-99]() |

**Sources:** [backend-node/src/db/migrate.js:101-173](), [backend-node/src/routes/index.js:19-19](), [backend-node/src/services/characterLibraryService.js:45-99]()

---

## 2. Technical Jargon & Abbreviations

### AI Configuration & Protocols
*   **API Protocol**: A normalization layer that maps different vendor APIs (DashScope, Volcengine, Kling) to a unified internal request format.
    *   *Pointer*: `resolveVideoProtocol` in [backend-node/src/services/videoClient.js:34-45]()
*   **Vendor Lock (厂商锁定)**: A mode where AI configurations are restricted to administrator-defined settings, typically used in multi-user deployments.
    *   *Pointer*: `vendorLock` check in [frontweb/src/components/AIConfigContent.vue:46-60]()
*   **Scene Key (业务场景键)**: A string identifier (e.g., `storyboard_extraction`, `character_extraction`) used to route prompts to specific AI model mappings.
    *   *Pointer*: [backend-node/src/services/episodeStoryboardService.js:40-40]()

### Generation Modes
*   **Omni Mode (全能模式)**: A video generation protocol (e.g., `kling_omni`, `volcengine_omni`) that supports multiple reference images and a single "universal segment text" instead of split prompts.
    *   *Pointer*: [backend-node/src/services/videoClient.js:178-181]() and [CHANGELOG.md:28-30]()
*   **Quad-Grid (四宫格)**: A technique where one image generation request produces four sub-images (panels) to offer variations for a single storyboard.
    *   *Pointer*: `splitQuadGridToImages` in [backend-node/src/services/imageService.js:72-152]()
*   **Continuity Frame Mode (连贯帧模式)**: A workflow where the last frame of video $N$ is extracted and used as the `first_frame_url` for video $N+1$ to ensure motion smoothness.
    *   *Pointer*: [CHANGELOG.md:67-67]()

**Sources:** [backend-node/src/services/videoClient.js:34-181](), [frontweb/src/components/AIConfigContent.vue:46-60](), [backend-node/src/services/imageService.js:72-152](), [CHANGELOG.md:28-67]()

---

## 3. Data Flow Diagrams

### From Natural Language to Code Entities
This diagram illustrates how a user's story premise is transformed into structured database entities through various services.

**Story Transformation Pipeline**
```mermaid
graph TD
    UserPremise["User Premise (Text)"] -- "storyGenerationService" --> Script["Raw Script Text"]
    Script -- "novelImportService" --> Episodes["episodes Table"]
    Episodes -- "episodeStoryboardService" --> Storyboards["storyboards Table"]
    
    subgraph "Asset Extraction"
        Storyboards -- "characterGenerationService" --> Characters["characters Table"]
        Storyboards -- "sceneService" --> Scenes["scenes Table"]
    end

    Characters -- "characterLibraryService" --> GlobalLib["character_libraries Table"]
```
**Sources:** [backend-node/src/routes/index.js:103-132](), [backend-node/src/services/episodeStoryboardService.js:1-10](), [backend-node/src/services/characterLibraryService.js:101-153]()

### Media Generation Lifecycle
This diagram maps the logical generation steps to the specific code functions and API protocols that handle them.

**Media Request Routing**
```mermaid
graph LR
    subgraph "Frontend: FilmCreate.vue"
        UI_Trigger["One-Click Generate"]
    end

    subgraph "Backend Service Layer"
        UI_Trigger --> IS["imageService.js"]
        UI_Trigger --> VS["videoGenerationService"]
    end

    subgraph "Client Abstraction"
        IS -- "createAndGenerateImage" --> IC["imageClient.js"]
        VS -- "callVideoApi" --> VC["videoClient.js"]
    end

    subgraph "External AI Protocols"
        IC -- "inferProtocol" --> DS["DashScope (Aliyun)"]
        IC -- "inferProtocol" --> VO["Volcengine (ByteDance)"]
        VC -- "resolveVideoProtocol" --> KO["Kling Omni"]
    end
```
**Sources:** [frontweb/src/views/FilmCreate.vue:99-110](), [backend-node/src/services/imageClient.js:91-101](), [backend-node/src/services/videoClient.js:17-28](), [backend-node/src/services/imageService.js:88-98]()

---

## 4. Glossary Table of Code Entities

| Code Symbol | Description | File Path |
|:---|:---|:---|
| `aiClient.generateText` | The primary wrapper for all LLM text requests, handling retries and formatting. | [backend-node/src/services/episodeStoryboardService.js:39-45]() |
| `ensureAllColumns` | Idempotent database migration function that ensures schema consistency on startup. | [backend-node/src/db/migrate.js:99-173]() |
| `PromptEditor` | Frontend component for managing system prompt overrides and i18n settings. | [frontweb/src/components/AIConfigContent.vue:109-113]() |
| `safeParseAIJSON` | Utility to clean and repair JSON strings returned by AI models (handles markdown blocks). | [backend-node/src/services/episodeStoryboardService.js:7-7]() |
| `angle_h / angle_v / angle_s` | Triplets representing Camera Angle (Horizontal, Vertical, Size/Shot-type). | [backend-node/src/db/migrate.js:164-166]() |
| `polished_prompt` | An AI-optimized English prompt derived from raw descriptions for better image quality. | [backend-node/src/db/migrate.js:169-169]() |

**Sources:** [backend-node/src/db/migrate.js:99-173](), [backend-node/src/services/episodeStoryboardService.js:7-45](), [frontweb/src/components/AIConfigContent.vue:109-113]()