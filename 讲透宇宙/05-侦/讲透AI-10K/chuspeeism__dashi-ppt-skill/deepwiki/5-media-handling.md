<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 5 Media Handling · fetched 2026-11-19 -->

# Media Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js](skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js)
- [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js](skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js)

</details>



The **Media Handling** system manages the lifecycle of visual assets—images and videos—from user provision or AI generation through to their final placement in a rendered deck. The system ensures that assets are optimized for the web, validated against theme constraints, and correctly referenced within the `goal.json` specification.

### High-Level Media Workflow

The process typically follows a three-stage pipeline:
1.  **Staging**: Local files are processed and moved into the deck's asset directory [skills/dashi-ppt/SKILL.md:105-105]().
2.  **Contract Resolution**: The agent queries `mediaSlots` to identify where a specific theme allows media placement [skills/dashi-ppt/SKILL.md:103-103]().
3.  **Runtime Rendering**: The deck's browser runtime uses specialized `<image-slot>` components to display media with support for cropping, reframing, and persistence [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:3-12]().

### System Component Mapping

The following diagram bridges the natural language intent (e.g., "Add this image") to the specific code entities that handle the request.

**Media Data Flow: Intent to Entity**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Use my logo.png'"]
        AIIntent["'Generate a tech background'"]
    end

    subgraph "CLI & Logic (Code Entity Space)"
        StageCLI["media:stage (stage-media.mjs)"]
        LayoutQuery["layout:query --needs-media"]
        InspectLayout["inspect:layout"]
    end

    subgraph "Filesystem & State"
        GoalJSON["goal.json (media paths)"]
        AssetDir["ppt/assets/"]
        Manifest[".stage-media-manifest.json"]
    end

    UserIntent -->|"node media:stage"| StageCLI
    AIIntent -->|"subagent workflow"| LayoutQuery
    StageCLI -->|"writes"| AssetDir
    StageCLI -->|"returns relative path"| GoalJSON
    LayoutQuery -->|"identifies slots"| InspectLayout
    InspectLayout -->|"validates presetProp"| GoalJSON
    AssetDir -->|"tracked by"| Manifest
```
**Sources:** [skills/dashi-ppt/SKILL.md:103-107](), [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:54-61]()

---

### 5.1 Media Staging (`media:stage`)

When a user provides local assets, the `media:stage` CLI tool is used to prepare them for the deck. This tool performs critical optimization and normalization tasks:
*   **Downscaling**: Raster images are resized (often using `sips` on macOS) to ensure performance without quality loss [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:147-150]().
*   **Video Processing**: Extracts posters/thumbnails using `ffmpeg` and ensures compatibility with browser-native video players [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:58-60]().
*   **Path Resolution**: It moves files into the `ppt/` subdirectory of the deck and returns a relative path that the agent can safely write into `goal.json` [skills/dashi-ppt/SKILL.md:103-105]().

For details, see [Media Staging (media:stage)](#5.1).

---

### 5.2 Media Slots & Image-Slot Components

The integration of media into slides is governed by the **Media Slots** contract. Themes define specific areas where media is permitted, identified by the `canPresetMedia` flag in the layout metadata [skills/dashi-ppt/SKILL.md:103-103]().

#### The `<image-slot>` Component
At the UI level, themes use a custom Web Component, `<image-slot>`, to handle the display and user interaction of media [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:51-52]().

**Key Features:**
*   **Persistence**: User-driven changes (like dragging a new image into a slot) are saved to a `.image-slots.state.json` sidecar file [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:54-54]().
*   **Reframe Mode**: Supports `object-fit: cover` with interactive repositioning and scaling [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:28-33]().
*   **Format Support**: Handles PNG, JPEG, WebP, AVIF, and common video formats like MP4 and WebM [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:60-60]().

**Component Entity Relationship**
```mermaid
graph LR
    subgraph "Theme Component"
        Page["themeXX_pageNN.jsx"]
        Slot["image-slot.js"]
    end

    subgraph "State Management"
        StateFile[".image-slots.state.json"]
        LocalStorage["localStorage (Fallback)"]
    end

    Page -->|"instantiates"| Slot
    Slot -->|"reads/writes"| StateFile
    Slot -->|"backups to"| LocalStorage
    Slot -->|"renders"| HTMLMedia["img / video / canvas"]
```
**Sources:** [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:54-55](), [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:125-136]()

For details, see [Media Slots & Image-Slot Components](#5.2).

---

### 5.3 Image-Gen Parallel Workflow

When the agent needs to generate original visual content, it uses a parallel subagent workflow to maintain performance. 
*   **Concurrency**: If more than two images are required, multiple subagents are spawned to generate them simultaneously rather than sequentially [skills/dashi-ppt/SKILL.md:107-107]().
*   **Independence**: Each subagent is responsible for a single image to avoid "composite" or "collage" outputs [skills/dashi-ppt/SKILL.md:107-107]().
*   **Staging Integration**: Generated images are immediately passed to the staging workflow to be placed in the deck's local `ppt/assets` folder [skills/dashi-ppt/SKILL.md:105-105]().

**Sources:** [skills/dashi-ppt/SKILL.md:105-107]()

---

