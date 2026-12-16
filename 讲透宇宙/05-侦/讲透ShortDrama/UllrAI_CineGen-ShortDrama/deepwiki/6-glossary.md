<!-- source: DeepWiki mcp.deepwiki.com · repo UllrAI/CineGen-ShortDrama · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- components/StageAssets.tsx
- components/StageDirector.tsx
- components/StageExport.tsx
- license.md
- services/geminiService.ts
- services/storageService.ts
- types.ts

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and UI labels used within the CineGen AI Director. It serves as a technical reference for engineers to map conceptual terminology to specific code entities and data structures.

## Core Concepts & Workflow Terms

### Script-to-Asset-to-Keyframe
The foundational production philosophy of the system. Unlike "slot-machine" style generation where a single prompt creates a random video, CineGen enforces a linear dependency where high-level script data dictates the creation of visual assets, which in turn constrain the generation of specific keyframes.
*   **Implementation**: This is enforced by the `stage` property in `ProjectState` [[types.ts:75-75]]().
*   **Data Flow**: `ScriptData` -> `Character`/`Scene` Reference Images -> `Keyframe.imageUrl`.

### Keyframe (关键帧)
A static image representing a specific point in time within a shot.
*   **Start Frame**: The mandatory initial state of a shot.
*   **End Frame**: An optional terminal state used for interpolation.
*   **Code Entity**: The `Keyframe` interface [[types.ts:28-34]]().
*   **Generation**: Handled by `handleGenerateKeyframe` in `StageDirector.tsx` [[components/StageDirector.tsx:66-107]]().

### Reference Resolution Engine
The logic used to maintain visual consistency by gathering relevant reference images (Character Base Looks, Wardrobe Variations, and Scene Concepts) before calling the Image Generation API.
*   **Key Function**: `getRefImagesForShot` [[components/StageDirector.tsx:31-64]]().
*   **Logic**: It prioritizes `Scene.referenceImage` and then looks for specific `CharacterVariation` images assigned to the shot before falling back to the `Character.referenceImage` [[components/StageDirector.tsx:35-59]]().

### Wardrobe System (衣橱系统)
A sub-system within the Assets phase that allows for "Variations" of a character (e.g., different clothing or states like "injured") while maintaining the same facial identity.
*   **Code Entity**: `CharacterVariation` [[types.ts:1-6]]().
*   **Implementation**: The `handleGenerateVariation` function passes the character's "Base Look" (`Character.referenceImage`) as a reference to the AI to ensure facial consistency [[components/StageAssets.tsx:107-133]]().

---

## Technical Mapping: Natural Language to Code

The following diagram maps common production terms to their internal code representations and the services that handle them.

**Diagram: Terminology to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Script["Script/Story"]
        NL_Cast["Casting/Characters"]
        NL_Wardrobe["Outfits/Looks"]
        NL_Storyboard["Storyboard/Shots"]
        NL_Video["Motion/Video"]
    end

    subgraph "Code Entity Space (types.ts)"
        CE_ScriptData["ScriptData"]
        CE_Character["Character"]
        CE_Variation["CharacterVariation"]
        CE_Shot["Shot"]
        CE_Keyframe["Keyframe"]
        CE_Interval["VideoInterval"]
    end

    subgraph "Service Layer (geminiService.ts)"
        S_Parse["parseScriptToData"]
        S_Img["generateImage"]
        S_Vid["generateVideo"]
    end

    NL_Script --> CE_ScriptData
    NL_Cast --> CE_Character
    NL_Wardrobe --> CE_Variation
    NL_Storyboard --> CE_Shot
    NL_Storyboard --> CE_Keyframe
    NL_Video --> CE_Interval

    CE_ScriptData -.-> S_Parse
    CE_Character -.-> S_Img
    CE_Variation -.-> S_Img
    CE_Keyframe -.-> S_Img
    CE_Interval -.-> S_Vid
```
**Sources**: [types.ts:1-85](), [services/geminiService.ts:54-155](), [services/geminiService.ts:240-265](), [services/geminiService.ts:280-320]()

---

## Chinese UI Labels & Abbreviations

The application uses a "Sony Industrial Design" inspired UI with specific Chinese labels.

| UI Label (Chinese) | English Equivalent | Code Context / Reference |
| :--- | :--- | :--- |
| **分镜脚本** | Shot List / Storyboard | `project.shots` in `StageScript.tsx` |
| **定妆照** | Character Reference / Base Look | `Character.referenceImage` in `StageAssets.tsx` |
| **场景概念图** | Scene Concept / Environment Ref | `Scene.referenceImage` in `StageAssets.tsx` |
| **衣橱管理** | Wardrobe Management | `Character.variations` modal in `StageAssets.tsx` |
| **导演工作台** | Director Workbench | `StageDirector.tsx` component |
| **插值生成** | Keyframe Interpolation | `generateVideo` with two images in `geminiService.ts` |
| **成片与导出** | Export & Rendering | `StageExport.tsx` component |

---

## Data Flow Architecture

This diagram illustrates how data transitions from raw text input to a finalized video sequence.

**Diagram: Production Data Pipeline**
```mermaid
sequenceDiagram
    participant U as User
    participant SS as StageScript.tsx
    participant GS as geminiService.ts
    participant DB as IndexedDB (storageService)
    participant SD as StageDirector.tsx

    U->>SS: Input rawScript
    SS->>GS: parseScriptToData(rawText)
    GS-->>SS: return ScriptData (JSON)
    SS->>DB: saveProjectToDB(ProjectState)
    
    U->>SD: Request Keyframe
    SD->>GS: generateImage(visualPrompt, refImages)
    GS-->>SD: return imageUrl (base64/blob)
    SD->>DB: updateShot(shotId, { keyframes })
    
    U->>SD: Request Video
    SD->>GS: generateVideo(prompt, startImg, endImg)
    GS-->>SD: return videoUrl
    SD->>DB: updateShot(shotId, { interval })
```
**Sources**: [components/StageScript.tsx:45-80](), [services/geminiService.ts:54-155](), [components/StageDirector.tsx:66-107](), [components/StageDirector.tsx:109-149](), [services/storageService.ts:21-31]()

---

## System Abbreviations

*   **ACL**: AniKuku Community License [[license.md:1-3]]().
*   **I2V**: Image-to-Video. The process of generating motion from a single `Start Frame`.
*   **Interpolation**: The process of generating motion between a `Start Frame` and an `End Frame`.
*   **429 / Quota**: Refers to API rate limiting, handled by `retryOperation` with exponential backoff [[services/geminiService.ts:21-40]]().
*   **TC**: Timecode. Used in the `Sequence Map` on the Export stage [[components/StageExport.tsx:85-85]]().

**Sources**:
- [types.ts:1-85]()
- [services/geminiService.ts:1-320]()
- [components/StageDirector.tsx:1-150]()
- [components/StageAssets.tsx:1-150]()
- [components/StageExport.tsx:1-130]()
- [services/storageService.ts:1-84]()
- [license.md:1-57]()