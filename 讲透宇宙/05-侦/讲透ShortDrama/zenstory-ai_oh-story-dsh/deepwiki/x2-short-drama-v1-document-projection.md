<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · extra page short-drama/v1 Document Projection · fetched 2026-11-12 -->

# short-drama/v1 Document Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/drama-production-view.tsx
- packages/dsh-plugin/src/client/drama-production.ts
- packages/dsh-plugin/tests/drama-production.test.ts

</details>



This page details the process of parsing the five creator-first Markdown documents into a disposable projection for the short-drama production workbench. This projection includes visual IDs, shot and asset cards, diagnostics for duplicate or unresolved IDs, cross-document navigation, and media library indexing. The projection is designed to be a read-only, in-memory representation of the creative work, enabling the workbench UI to display and interact with the drama's elements without modifying the source Markdown files directly.

## Creator-First Markdown Documents

The short-drama production workflow is centered around five specific Markdown documents, which serve as the single source of truth for the creative work. These documents are identified by their filenames within an episode directory [packages/dsh-plugin/src/client/drama-production.ts:93-93]():
*   `剧本.md` (Screenplay)
*   `视觉设定.md` (Visual Settings)
*   `分镜.md` (Storyboard)
*   `图片提示词.md` (Image Prompts)
*   `视频提示词.md` (Video Prompts)

The function `isCreatorDocumentPath` [packages/dsh-plugin/src/client/drama-production.ts:101-104]() checks if a given file path corresponds to one of these creator documents within an episode directory. The `creatorDocumentPaths` function [packages/dsh-plugin/src/client/drama-production.ts:107-112]() filters a list of files to return only the creator documents for a specific episode, maintaining a canonical order.

Sources:
* packages/dsh-plugin/src/client/drama-production.ts

## Document Parsing and Projection

The core of the document projection is handled by the `parseEpisodeProduction` function [packages/dsh-plugin/src/client/drama-production.ts:114-155](). This function takes a map of document paths to their content and the episode directory, then parses each relevant Markdown file into structured data.

### Data Structures

The parsed data is encapsulated in the `DramaEpisodeProduction` interface [packages/dsh-plugin/src/client/drama-production.ts:75-85](), which includes:
*   `protocolVersion`: A string indicating the version of the drama production protocol (`"short-drama/v1"`).
*   `episodeDirectory`: The base directory for the episode.
*   `shots`: An array of `DramaShot` objects, representing individual shots from `分镜.md`.
*   `assets`: An array of `DramaAsset` objects, representing image prompts from `图片提示词.md`.
*   `visualAssets`: An array of `DramaVisualAsset` objects, representing visual settings from `视觉设定.md`.
*   `motions`: An array of `DramaMotionPrompt` objects, representing video prompts from `视频提示词.md`.
*   `targets`: A `ReadonlyMap<string, DramaDocumentTarget>` that maps unique IDs (for shots, assets, motions, and screenplay scenes) to their location within the source documents, enabling cross-document navigation.
*   `documentPaths`: An array of paths to the parsed creator documents.
*   `diagnostics`: An array of `DramaProductionDiagnostic` objects, reporting any parsing errors or inconsistencies.

#### DramaShot
Represents a single shot defined in `分镜.md` [packages/dsh-plugin/src/client/drama-production.ts:22-38](). Key fields include:
*   `id`: Unique identifier (e.g., "SHOT-EP001-001").
*   `title`: Shot title.
*   `path`, `offset`: Location in the source document.
*   `source`: Reference to screenplay scene IDs (e.g., "EP001-SC001").
*   `sceneIds`: Parsed scene IDs from the `source` field.
*   `durationSeconds`, `purpose`, `shotSpec`, `start`, `end`: Shot details.
*   `references`: IDs of referenced image prompts (e.g., "IMG-JIANGCHEN-SHEET").
*   `keyframePrompt`: Text for keyframe generation.
*   `motion`: Linked `DramaMotionPrompt` if available.

#### DramaAsset
Represents an image prompt defined in `图片提示词.md` [packages/dsh-plugin/src/client/drama-production.ts:40-50](). Key fields include:
*   `id`: Unique identifier (e.g., "IMG-JIANGCHEN-SHEET").
*   `title`: Asset title.
*   `kind`: Type of asset (`character`, `scene`, `prop`, `state`, `unknown`).
*   `path`, `offset`: Location in the source document.
*   `purpose`, `reference`, `prompt`, `description`: Asset details.

#### DramaMotionPrompt
Represents a video prompt defined in `视频提示词.md` [packages/dsh-plugin/src/client/drama-production.ts:52-62](). Key fields include:
*   `id`: Unique identifier (e.g., "MOTION-EP001-001").
*   `title`: Motion title.
*   `path`, `offset`: Location in the source document.
*   `shotId`: ID of the shot this motion prompt is associated with.
*   `durationSeconds`, `startFrame`, `end`, `prompt`: Motion details.

#### DramaVisualAsset
Represents a visual setting defined in `视觉设定.md` [packages/dsh-plugin/src/client/drama-production.ts:64-73](). Key fields include:
*   `id`: Unique identifier (e.g., "VISUAL-CHAR-JIANGCHEN").
*   `title`: Visual asset title.
*   `kind`: Type of asset (`character`, `scene`, `prop`, `state`, `unknown`).
*   `path`, `offset`: Location in the source document.
*   `description`: Description of the visual asset.
*   `stableId`: Boolean indicating if the ID is explicitly declared or generated.
*   `declaredId`: The explicitly declared ID, if any.

#### DramaDocumentTarget
A simple structure to point to a specific location within a document [packages/dsh-plugin/src/client/drama-production.ts:16-20](). Used for cross-document navigation.

#### DramaProductionDiagnostic
Records issues found during parsing [packages/dsh-plugin/src/client/drama-production.ts:6-14](). Includes `severity` (`error` or `warning`), `code` (e.g., `duplicate_id`, `malformed_heading`), `path`, `offset`, `line`, `targetId`, and `message`.

### Parsing Functions

The `parseEpisodeProduction` function orchestrates calls to specific parsers for each document type:
*   `parseStoryboard(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:158-180]() for `分镜.md`.
*   `parseImagePrompts(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:120-120]() (implicitly called, not shown in provided snippet, but inferred from `assets` assignment).
*   `parseVideoPrompts(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:121-121]() (implicitly called, not shown in provided snippet, but inferred from `motions` assignment).
*   `parseVisualAssets(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:122-122]() (implicitly called, not shown in provided snippet, but inferred from `visualAssets` assignment).

These parsing functions typically extract information from Markdown headings and bulleted lists within sections. For example, `parseStoryboard` [packages/dsh-plugin/src/client/drama-production.ts:158-180]() identifies shots by level-two headings (`##`) that match the pattern `SHOT-[A-Z0-9-]+`. It then extracts fields like `来源` (source), `时长` (duration), and `图片提示词项` (image prompt references) from bullet points in the section body.

### Cross-Document References and Navigation

A crucial aspect of the projection is establishing relationships between different documents.
*   **Shot-to-Motion Linking**: `parseEpisodeProduction` [packages/dsh-plugin/src/client/drama-production.ts:123-123]() links `DramaMotionPrompt` objects to their corresponding `DramaShot` objects using the `shotId` field.
*   **Shot-to-Asset References**: `DramaShot` objects contain a `references` array [packages/dsh-plugin/src/client/drama-production.ts:35-35]() that lists IDs of `DramaAsset` objects.
*   **Shot-to-Screenplay Scenes**: The `source` field in `DramaShot` [packages/dsh-plugin/src/client/drama-production.ts:27-27]() refers to scene IDs in `剧本.md`. The `sourceSceneIds` function [packages/dsh-plugin/src/client/drama-production.ts:171-171]() (not shown, but inferred from usage) extracts these IDs, even from complex strings with quotes and list separators [packages/dsh-plugin/tests/drama-production.test.ts:177-180]().
*   **`targets` Map**: The `targets` map [packages/dsh-plugin/src/client/drama-production.ts:125-135]() is populated with `DramaDocumentTarget` entries for all parsed shots, assets, motions, visual assets, and screenplay scenes. This map allows the UI to quickly navigate to the source Markdown for any identified element.

### Diagnostics

The `validateProductionProtocol` function [packages/dsh-plugin/src/client/drama-production.ts:137-144]() (not shown, but inferred from usage) is called to identify and report issues within the parsed production data. These diagnostics are crucial for providing feedback to the creator about malformed entries, duplicate IDs, or unresolved references. Examples of diagnostics include:
*   `duplicate_id`: An ID is used more than once.
*   `malformed_heading`: A heading does not conform to the expected ID pattern.
*   `unknown_reference`: A referenced ID (e.g., an image prompt ID in a shot) does not exist.
*   `unknown_source`: A screenplay scene ID referenced by a shot does not exist.
*   `motion_without_shot`: A video prompt is defined without a corresponding shot.
*   `generated_visual_id`: A visual asset ID was generated because it was missing or invalid.
*   `invalid_visual_id`: A declared visual asset ID does not conform to the expected pattern [packages/dsh-plugin/tests/drama-production.test.ts:162-169]().

These diagnostics are collected in the `diagnostics` array of `DramaEpisodeProduction` [packages/dsh-plugin/src/client/drama-production.ts:84-84]() and are used by the UI to highlight problems [packages/dsh-plugin/src/client/drama-production-view.tsx:106-106]().

### Example Projection

```typescript
// From packages/dsh-plugin/tests/drama-production.test.ts
const production = parseEpisodeProduction({
  [`${episode}/剧本.md`]: "## EP001-SC001 内 · 门外 · 夜\n江辰：我回来了。",
  [`${episode}/分镜.md`]: storyboard, // Content from test fixture
  [`${episode}/图片提示词.md`]: imagePrompts, // Content from test fixture
  [`${episode}/视频提示词.md`]: videoPrompts, // Content from test fixture
  [`${episode}/视觉设定.md`]: "## 人物 · 江辰\n- ID：VISUAL-CHAR-JIANGCHEN\n- 识别锚点：左眉尾旧疤。"
}, episode);

// Example assertions from tests:
expect(production.shots).toHaveLength(1);
expect(production.shots[0]?.motion?.id).toBe("MOTION-EP001-001");
expect(production.targets.get("EP001-SC001")?.path).toBe(`${episode}/剧本.md`);
expect(production.targets.get("IMG-JIANGCHEN-SHEET")?.path).toBe(`${episode}/图片提示词.md`);
expect(production.visualAssets[0]).toMatchObject({ title: "江辰", kind: "character" });
expect(production.protocolVersion).toBe("short-drama/v1");
expect(production.diagnostics).toEqual([]);
```

Sources:
* packages/dsh-plugin/src/client/drama-production.ts
* packages/dsh-plugin/src/client/drama-production-view.tsx
* packages/dsh-plugin/tests/drama-production.test.ts

## Document Projection Data Flow

The following diagram illustrates the data flow from the raw Markdown documents to the `DramaEpisodeProduction` projection.

```mermaid
graph TD
    subgraph "Creator-First Markdown Documents"
        A["剧本.md"]
        B["视觉设定.md"]
        C["分镜.md"]
        D["图片提示词.md"]
        E["视频提示词.md"]
    end

    subgraph "Parsing Functions (packages/dsh-plugin/src/client/drama-production.ts)"
        P1["parseStoryboard()"]
        P2["parseVisualAssets()"]
        P3["parseImagePrompts()"]
        P4["parseVideoPrompts()"]
        P5["sectionTarget()"]
    end

    subgraph "Projection Logic (packages/dsh-plugin/src/client/drama-production.ts)"
        PE["parseEpisodeProduction()"]
        VL["validateProductionProtocol()"]
    end

    subgraph "Projected Data Structures"
        DS1["DramaShot[]"]
        DS2["DramaAsset[]"]
        DS3["DramaVisualAsset[]"]
        DS4["DramaMotionPrompt[]"]
        DS5["DramaDocumentTarget Map"]
        DS6["DramaProductionDiagnostic[]"]
        DEP["DramaEpisodeProduction"]
    end

    A -- Content --> PE
    B -- Content --> PE
    C -- Content --> PE
    D -- Content --> PE
    E -- Content --> PE

    PE -- Calls --> P1
    PE -- Calls --> P2
    PE -- Calls --> P3
    PE -- Calls --> P4
    PE -- Calls --> P5

    P1 -- Extracts --> DS1
    P2 -- Extracts --> DS3
    P3 -- Extracts --> DS2
    P4 -- Extracts --> DS4
    P5 -- Extracts --> DS5

    DS1 -- Links (shotId) --> DS4
    DS1 -- References (references) --> DS2
    DS1 -- References (source) --> A
    DS1, DS2, DS3, DS4, A -- Populates --> DS5

    PE -- Aggregates --> DS1, DS2, DS3, DS4, DS5
    PE -- Calls --> VL
    VL -- Generates --> DS6

    DS1, DS2, DS3, DS4, DS5, DS6 -- Assembles --> DEP
```
Title: Document Projection Data Flow
Sources:
* packages/dsh-plugin/src/client/drama-production.ts
* packages/dsh-plugin/tests/drama-production.test.ts

## Workbench Integration

The `DramaProductionView` component [packages/dsh-plugin/src/client/drama-production-view.tsx:104-104]() receives the `DramaEpisodeProduction` object as a prop named `production` [packages/dsh-plugin/src/client/drama-production-view.tsx:9-9](). This projected data is then used to render various sections of the workbench, such as:
*   **Shots**: Displaying `DramaShot` cards.
*   **Assets**: Displaying `DramaAsset` and `DramaVisualAsset` cards.
*   **Diagnostics**: Highlighting errors and warnings from `DramaProductionDiagnostic` objects.
*   **Navigation**: Enabling jumps to specific sections in the source Markdown files using the `targets` map and `onNavigate` callback [packages/dsh-plugin/src/client/drama-production-view.tsx:24-24]().

The projection is designed to be disposable, meaning it's re-generated whenever the underlying Markdown documents change, ensuring the workbench always reflects the latest creative input without becoming a secondary source of truth.

Sources:
* packages/dsh-plugin/src/client/drama-production-view.tsx

---

