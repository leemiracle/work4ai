<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 3 Core Domain: Projects, Scripts & Storyboards · fetched 2026-11-12 -->

# Core Domain: Projects, Scripts & Storyboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/projects/page.tsx/projects/page.tsx)
- ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx
- ai-fusion-video-web/components/dashboard/image-input.tsx
- ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java
- ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/asset/AssetServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/project/ProjectServiceTests.java

</details>



This section covers the primary domain entities within the AI Fusion Video system. These entities form a hierarchical structure that guides the user from high-level project configuration to granular scene and shot management, ultimately resulting in generated media assets.

The core lifecycle follows a linear progression: **Project** (Setup) → **Script** (Writing/Parsing) → **Storyboard** (Visualizing/Generating) → **Asset** (Consistency/Management).

### Domain Hierarchy Overview

The following diagram illustrates the relationship between the primary domain objects and their corresponding database entities, bridging the natural language creative concepts with backend code and data structures.

**Domain Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P_NL["Video Project"]
        S_NL["Story Script"]
        SB_NL["Visual Storyboard"]
        A_NL["Characters & Scenes"]
    end

    subgraph "Code Entity Space"
        P_CE["ProjectEntity"]
        S_CE["ScriptAndScriptEpisode"]
        SB_CE["StoryboardAndStoryboardItem"]
        A_CE["AssetAndAssetItem"]
    end

    P_NL --> P_CE
    S_NL --> S_CE
    SB_NL --> SB_CE
    A_NL --> A_CE

    P_CE -- "1:N" --> S_CE
    S_CE -- "1:N" --> SB_CE
    P_CE -- "1:N" --> A_CE
```
**Sources:**
- [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:130-310]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:127-148]()

---

### 3.1 Project Management

The `Project` is the top-level container for all creative work. It defines the global visual style, aspect ratio, and ownership scope (Personal or Team).

- **Core Service**: `ProjectService` handles project creation, workspace initialization, and access verification [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-126]().
- **Ownership & Multi-Tenancy**: Projects use an `ownerType` (1 for Personal, 2 for Team) and `ownerId` to govern permissions and scope [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:50-51]().
- **Visual Style**: Projects store `artStyle` presets and custom reference prompts to maintain generation consistency across shots [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:107-115]().

For details, see [Project Management](#3.1).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-148]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:107-115]()

---

### 3.2 Script Management

Scripts represent the textual foundation of the project, parsed and structured into episodes and scenes.

- **Structure**: A `Script` is linked to `ScriptEpisode` and `ScriptSceneItem` entities [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:13-15]().
- **AI Parsing**: The system utilizes AI parsing agents (`script_full_parse`) via pipeline tools to convert raw text into structured scene breakdowns [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:176-191]().
- **Frontend Workspace**: The script editor and parse dialog components provide interactive text ingestion and structural inspection [ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx:20-53]().

For details, see [Script Management](#3.2).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:13-15]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:176-191]()
- [ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx:20-53]()

---

### 3.3 Storyboard Management

Storyboards bridge textual scripts and media generation by organizing shots into visual frames.

- **Hierarchy**: Composed of `Storyboard`, `StoryboardEpisode`, `StoryboardScene`, and `StoryboardItem` entities [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:16-19]().
- **Frame References**: Supports first-frame and tail-frame references (`StoryboardFrameType`), prompt compilation, and batch generation [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:15-69]().
- **Composition**: Handles table/card views, ref panels, and episode video composition workflows.

For details, see [Storyboard Management](#3.3).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:16-19]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:15-69]()

---

### 3.4 Asset Management

Assets manage reusable elements such as characters, props, and scenes to preserve consistency across the project.

- **Entities**: Managed through `Asset` and `AssetItem` models via `AssetService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:29-87]().
- **Variations**: Supports multiple sub-item types (`initial`, `three_view`, `variant`) and image uploads/input components [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:84-88]().
- **Workbench**: Provides detailed asset sheets, generation workbenches, and team access filtering [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:64-126]().

For details, see [Asset Management](#3.4).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:29-87]()
- [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:84-88]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:64-126]()

---

### Core Data Relationships

The following diagram maps the backend service operations to the underlying database tables to illustrate the persistence and structural flow.

**API to Database Mapping**
```mermaid
graph LR
    subgraph "Services"
        PS["ProjectService"]
        AS["AssetService"]
    end

    subgraph "MySQL Tables"
        T_P["afv_project"]
        T_S["afv_script"]
        T_SE["afv_script_episode"]
        T_A["afv_asset"]
        T_AI["afv_asset_item"]
    end

    PS -- "manages" --> T_P
    PS -- "manages" --> T_S
    PS -- "manages" --> T_SE
    AS -- "manages" --> T_A
    AS -- "manages" --> T_AI

    T_P -- "FK: project_id" --> T_S
    T_S -- "FK: script_id" --> T_SE
    T_P -- "FK: project_id" --> T_A
    T_A -- "FK: asset_id" --> T_AI
```
**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:53-64]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:35-38]()
- [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:130-310]()

---

