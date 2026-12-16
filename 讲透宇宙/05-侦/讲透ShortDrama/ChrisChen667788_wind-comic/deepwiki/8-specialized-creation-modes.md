<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 8 Specialized Creation Modes · fetched 2026-11-12 -->

# Specialized Creation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/comic/compose/route.ts
- app/api/mv/compose/route.ts
- app/api/short-video/plan/route.ts
- app/dashboard/comic/page.tsx
- app/dashboard/mv/page.tsx
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/dashboard/u2v/page.tsx
- app/globals.css
- components/create/language-picker.tsx
- e2e/smoke.spec.ts
- lib/mv-compose-plan.ts
- lib/short-video.ts
- lib/system-language.ts
- playwright.config.ts
- tests/v12-254-mv-real-clips.test.ts
- tests/v12-255-u2v-mv-handoff.test.ts

</details>



Wind Comic provides specialized creation workflows that extend beyond the standard 8-agent drama pipeline. These modes cater to specific formats like music videos, motion comics, and short-form social media content, utilizing unique orchestration logic and dedicated UI dashboards.

## Overview of Specialized Workflows

While the main pipeline focuses on narrative drama, these specialized modes leverage the platform's core services (FFmpeg composition, AI video engines, and asset management) through distinct entry points.

| Mode | Entry Point | Core Logic | Primary Output |
|:---|:---|:---|:---|
| **Music Video (MV)** | `/dashboard/mv` | BPM-based beat synchronization | Rhythmic video synced to audio |
| **Motion Comic** | `/dashboard/comic` | Panel segmentation + U2V handoff | Animated comic panels (Dynamic Comic) |
| **U2V (Image-to-Video)** | `/dashboard/u2v` | Direct I2V/FLF provider routing | Single video clip from image(s) |
| **Short Video Studio** | `/dashboard/short-video` | Three-Act CineSpark framework | 15s high-impact social video |

### Specialized Mode Architecture
The following diagram illustrates how specialized modes interface with the shared `video-composer` and AI service layers.

```mermaid
graph TD
    subgraph "UI Dashboards"
        MV["MvPlanPage (app/dashboard/mv/page.tsx)"]
        Comic["ComicPanelsPage (app/dashboard/comic/page.tsx)"]
        U2V["U2VPage (app/dashboard/u2v/page.tsx)"]
        Short["ShortVideoStudioPage (app/dashboard/short-video/page.tsx)"]
    end

    subgraph "Business Logic"
        MVP["planMvShots (lib/mv-plan.ts)"]
        CROP["Panel Detection (app/api/comic/panels/route.ts)"]
        CINE["compileShotToVideoPrompt (lib/short-video.ts)"]
    end

    subgraph "Shared Services"
        VC["video-composer.ts"]
        U2V_SVC["Minimax/Kling/Vidu Providers"]
        ASSET["persistAsset (lib/asset-storage.ts)"]
    end

    MV --> MVP
    MVP --> VC
    Comic --> CROP
    CROP --> U2V
    U2V --> U2V_SVC
    Short --> CINE
    CINE --> U2V_SVC
    VC --> ASSET
```
Sources: [app/dashboard/mv/page.tsx:4-11](), [app/dashboard/comic/page.tsx:4-11](), [app/dashboard/short-video/page.tsx:3-14](), [app/api/mv/compose/route.ts:2-12]()

---

## Music Video (MV) & Beat-Sync Composer
The MV mode transforms a collection of images or video clips into a beat-synced production. It uses a BPM-based planning algorithm to calculate exact shot durations.

- **Beat-Sync Planning**: Uses `planMvShots` to generate a timeline where shot transitions align with musical beats, including "chorus encryption" (higher frequency cuts during intense sections) [lib/mv-plan.ts]().
- **Composition Modes**: Supports `still` mode (Ken Burns animation on images) and `video` mode (hard-cutting existing video clips to match the beat) [app/api/mv/compose/route.ts:74-77]().
- **Handoff Mechanism**: Supports receiving clips from the U2V workflow via the `?clip=<url>` query parameter [app/dashboard/mv/page.tsx:65-74]().

For details, see [Music Video (MV) & Beat-Sync Composer (#8.1)].

Sources: [app/dashboard/mv/page.tsx:39-61](), [app/api/mv/compose/route.ts:1-12](), [lib/mv-compose-plan.ts:1-7]()

---

## Motion Comic & Image-to-Video (U2V)
This workflow automates the conversion of static comic pages into "Dynamic Comics" by segmenting panels and animating them individually.

- **Panel Segmentation**: Uses a projection method to detect bounding boxes for individual comic panels [app/dashboard/comic/page.tsx:4-11]().
- **Sharp-based Cropping**: The `/api/comic/crop` endpoint uses the `sharp` library to extract detected panels as individual assets [app/dashboard/comic/page.tsx:153-158]().
- **U2V Dashboard**: A standalone tool for single-image animation, supporting standard I2V and First-Last-Frame (FLF) interpolation for controlled movement [app/dashboard/u2v/page.tsx:26-34]().
- **Dynamic Comic Assembly**: Once panels are animated, `/api/comic/compose` performs a sequential concatenation of clips [app/api/comic/compose/route.ts:2-9]().

For details, see [Motion Comic & Image-to-Video (U2V) (#8.2)].

Sources: [app/dashboard/comic/page.tsx:19-23](), [app/dashboard/u2v/page.tsx:43-58](), [app/api/comic/compose/route.ts:1-10]()

---

## Short Video Studio & Story Intake
The **CineSpark** studio is designed for rapid 15-second high-impact video creation, following professional social media structures.

- **Three-Act Framework**: Automatically structures prompts into `HOOK`, `BODY`, and `CLIMAX` phases [app/dashboard/short-video/page.tsx:29-31]().
- **Rhythm Templates**: Provides presets (e.g., "suspense", "fast-paced") that dictate camera movement and shot density [app/dashboard/short-video/page.tsx:46-47]().
- **Structure-to-Prompt**: The `compileShotToVideoPrompt` function maps technical parameters (shot size, camera speed) into natural language prompts for AI video engines [lib/short-video.ts]().

For details, see [Short Video Studio & Story Intake (#8.3)].

Sources: [app/dashboard/short-video/page.tsx:3-14](), [app/dashboard/short-video/page.tsx:65-89](), [lib/short-video.ts]()

---

## Code Entity Mapping: Specialized Routes
The following diagram maps the specialized UI components to their respective backend API handlers and logic libraries.

```mermaid
classDiagram
    class MvPlanPage {
        +plan()
        +compose()
        +videoClips: string[]
    }
    class ComicPanelsPage {
        +detect()
        +crop()
        +composeDrama()
    }
    class ShortVideoStudioPage {
        +generate()
        +patchShot()
    }

    MvPlanPage --> mv_plan_route : POST /api/mv/plan
    MvPlanPage --> mv_compose_route : POST /api/mv/compose
    ComicPanelsPage --> comic_panels_route : POST /api/comic/panels
    ComicPanelsPage --> comic_compose_route : POST /api/comic/compose
    ShortVideoStudioPage --> short_video_route : POST /api/short-video/plan

    mv_compose_route ..> mv_compose_plan_lib : uses assignMvVideoClips
    short_video_route ..> short_video_lib : uses compileShotToVideoPrompt
```
Sources: [app/api/mv/compose/route.ts:13-18](), [app/api/comic/compose/route.ts:11-14](), [lib/mv-compose-plan.ts:32-39](), [app/dashboard/short-video/page.tsx:20-26]()

---

