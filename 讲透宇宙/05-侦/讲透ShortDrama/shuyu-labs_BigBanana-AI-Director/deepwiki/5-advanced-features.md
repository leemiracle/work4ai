<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 5 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StageAssets/CharacterCard.tsx
- components/StageAssets/SceneCard.tsx
- components/StageAssets/index.tsx
- components/StageDirector/KeyframeEditor.tsx
- components/StageDirector/ShotWorkbench.tsx
- components/StageDirector/index.tsx
- services/assetLibraryService.ts

</details>



This document covers advanced functionality in BigBanana AI Director for power users who want to maximize control over the generation workflow. These features go beyond the basic four-phase pipeline to provide industrial-grade tools for asset reusability, AI-assisted optimization, and fine-grained control over visual consistency.

For basic workflow guidance, see [The Four-Phase Workflow](#2.1). For architectural details on how these features are implemented, see [Technical Architecture](#4).

---

## Overview of Advanced Capabilities

The advanced feature set includes seven major categories of functionality:

| Feature Category | Primary Use Case | Key Components |
|-----------------|------------------|----------------|
| **Model Configuration** | Custom AI providers and model parameters | `ModelSelector`, `modelRegistry` |
| **Asset Library** | Cross-project asset reusability | `assetLibraryService`, IndexedDB `assetLibrary` store |
| **Character Variations** | Multiple appearances per character | `WardrobeModal`, `CharacterVariation` type |
| **Shot Continuity** | Seamless frame-to-frame transitions | Frame copying functions in `StageDirector` |
| **Shot Splitting** | AI-powered shot subdivision | `splitShotIntoSubShots` function |
| **AI Prompt Enhancement** | Automated prompt optimization | `optimizeKeyframePrompt`, `generateActionSuggestion` |
| **Batch Operations** | Bulk generation with progress tracking | Batch generation loops with `batchProgress` state |

---

## Model Configuration System

### Architecture

The model configuration system allows users to select different AI models for chat, image, and video generation, configure aspect ratios, and manage API keys at multiple levels of granularity.

**Model Configuration Data Flow**

```mermaid
graph TB
    User["User Interface<br/>(ModelSelector, AspectRatioSelector)"]
    Registry["modelRegistry<br/>(localStorage)"]
    ActiveModels["activeModels<br/>(chat/image/video)"]
    APIKey["API Key Resolution<br/>(3-tier hierarchy)"]
    Generation["Generation Functions<br/>(generateImage, generateVideo)"]
    
    User -->|"setActiveModel(type, id)"| Registry
    User -->|"select aspect ratio"| ActiveModels
    Registry -->|"stores"| ActiveModels
    
    Generation -->|"getActiveImageModel()"| Registry
    Generation -->|"checkApiKey()"| APIKey
    
    APIKey -->|"1. Model-specific key"| Registry
    APIKey -->|"2. Provider-specific key"| Registry
    APIKey -->|"3. Global key"| Registry
    
    ActiveModels -->|"determines"| Generation
```

**Sources:** [components/StageAssets/index.tsx:46-57](), [services/modelRegistry.ts]()

### Aspect Ratio Selection

Users can configure the aspect ratio for generated images and videos. The `AspectRatioSelector` component provides three options:

| Aspect Ratio | Use Case | Model Support |
|--------------|----------|---------------|
| `16:9` | Landscape (default) | All models |
| `9:16` | Portrait/vertical | All models |
| `1:1` | Square | Model-dependent (check `supportedAspectRatios`) |

The aspect ratio is stored in component state and passed to generation functions:

```typescript
const [aspectRatio, setAspectRatio] = useState<AspectRatio>(() => getDefaultAspectRatio());
await generateImage(prompt, referenceImages, aspectRatio);
```

**Sources:** [components/StageAssets/index.tsx:46](), [components/StageAssets/index.tsx:194]()

### Image Model Selection

In `StageAssets`, users can select which image generation model to use via the `ModelSelector` component. The selected model ID is stored in state and used for all asset generation:

```typescript
const [selectedImageModelId, setSelectedImageModelId] = useState<string>(
  defaultImageModel?.id || 'gemini-3-pro-image-preview'
);
```

The model selection UI is displayed in the header toolbar alongside aspect ratio controls.

**Sources:** [components/StageAssets/index.tsx:49-52](), [components/StageAssets/index.tsx:886-896]()

### Video Model Selection

Video generation supports multiple models with different characteristics:

- **Veo models** (e.g., `veo_3_1_i2v_s_fast_fl_landscape`): Synchronous generation, fast response
- **Sora models** (e.g., `sora-2`): Asynchronous generation, supports longer durations

The video model is selected per-shot in the `VideoGenerator` component and stored in `shot.videoModel`.

**Sources:** [components/StageDirector/index.tsx:214-218](), [components/StageDirector/ShotWorkbench.tsx]()

---

## Asset Library System

### Purpose and Architecture

The Asset Library provides cross-project reusability for characters and scenes. Once an asset is perfected in one project, it can be saved to the library and imported into future projects, avoiding redundant generation and ensuring visual consistency across productions.

**Asset Library System Architecture**

```mermaid
graph TB
    subgraph "StageAssets Component"
        CharCard["CharacterCard"]
        SceneCard["SceneCard"]
        LibraryBtn["'加入资产库' Button"]
    end
    
    subgraph "assetLibraryService"
        CreateChar["createLibraryItemFromCharacter()"]
        CreateScene["createLibraryItemFromScene()"]
        CloneChar["cloneCharacterForProject()"]
        ApplyItem["applyLibraryItemToProject()"]
    end
    
    subgraph "storageService"
        SaveAsset["saveAssetToLibrary(item)"]
        GetAll["getAllAssetLibraryItems()"]
        DeleteAsset["deleteAssetFromLibrary(id)"]
    end
    
    subgraph "IndexedDB"
        AssetStore[("assetLibrary store<br/>(AssetLibraryItem[])")]
    end
    
    subgraph "Project State"
        ScriptData["scriptData.characters[]<br/>scriptData.scenes[]"]
    end
    
    CharCard -->|"onAddToLibrary"| LibraryBtn
    SceneCard -->|"onAddToLibrary"| LibraryBtn
    LibraryBtn --> CreateChar
    LibraryBtn --> CreateScene
    CreateChar --> SaveAsset
    CreateScene --> SaveAsset
    SaveAsset --> AssetStore
    
    GetAll --> AssetStore
    GetAll -->|"display in modal"| StageAssets
    
    AssetStore -->|"import"| ApplyItem
    ApplyItem -->|"clone with new IDs"| CloneChar
    CloneChar --> ScriptData
    
    DeleteAsset --> AssetStore
```

**Sources:** [components/StageAssets/index.tsx:315-361](), [services/assetLibraryService.ts:1-78]()

### Data Model

Each asset library item is stored as:

```typescript
interface AssetLibraryItem {
  id: string;              // e.g., "asset-abc123"
  type: 'character' | 'scene';
  name: string;            // Display name
  createdAt: number;       // Timestamp
  updatedAt: number;       // Timestamp
  data: Character | Scene; // Full asset data including images
}
```

**Sources:** [types/index.ts]()

### Saving Assets to Library

When a user clicks "加入资产库" on a character or scene card, the following flow executes:

1. **Create Library Item:** `createLibraryItemFromCharacter()` or `createLibraryItemFromScene()` wraps the asset with metadata
2. **Persist to IndexedDB:** `saveAssetToLibrary()` stores the item in the `assetLibrary` object store
3. **User Feedback:** Success alert confirms the save

Character variations (wardrobe) are included in saved character assets.

**Sources:** [components/StageAssets/index.tsx:315-337](), [services/assetLibraryService.ts:14-39]()

### Importing Assets from Library

The asset library modal provides search and filter functionality:

```mermaid
graph LR
    OpenModal["User clicks '资产库'"]
    RefreshLib["refreshLibrary()<br/>getAllAssetLibraryItems()"]
    FilterUI["Filter: all/character/scene<br/>Search: name query"]
    ImportBtn["Click '导入到当前项目'"]
    ApplyFn["applyLibraryItemToProject()"]
    CloneFn["cloneCharacterForProject()<br/>cloneSceneForProject()"]
    UpdateState["updateProject({ scriptData })"]
    
    OpenModal --> RefreshLib
    RefreshLib --> FilterUI
    FilterUI --> ImportBtn
    ImportBtn --> ApplyFn
    ApplyFn --> CloneFn
    CloneFn -->|"assigns new IDs"| UpdateState
```

**Key Implementation Detail:** When importing, assets are **cloned** with new IDs to prevent conflicts. Original library items remain unchanged.

**Sources:** [components/StageAssets/index.tsx:363-371](), [services/assetLibraryService.ts:41-77]()

### Character Replacement Workflow

A specialized workflow allows replacing an existing character with a library character while preserving shot associations:

1. User clicks "从资产库替换" on a `CharacterCard`
2. Library modal opens with `replaceTargetCharId` set
3. User selects a replacement character
4. `handleReplaceCharacterFromLibrary()` executes:
   - Clones the library character
   - Replaces the target character in `scriptData.characters`
   - **Clears all `characterVariations` mappings** for the replaced character in shots
5. Shots retain the character ID but lose variation mappings (must be reconfigured)

**Sources:** [components/StageAssets/index.tsx:373-405]()

---

## Character Variations & Wardrobe System

### Concept

The wardrobe system allows a single character to have multiple visual appearances (variations) while maintaining identity consistency. Common use cases:

- **Costume changes** (casual outfit, tactical gear, formal wear)
- **State changes** (injured, dirty, clean)
- **Time-based changes** (younger, older)

Each variation has its own `referenceImage` and `visualPrompt`, but shares the character's core identity (name, personality, base appearance).

**Wardrobe System Data Flow**

```mermaid
graph TB
    BaseChar["Character<br/>(base referenceImage)"]
    Variations["variations: CharacterVariation[]<br/>(id, name, visualPrompt, referenceImage)"]
    WardrobeModal["WardrobeModal<br/>(manage variations)"]
    ShotMapping["Shot.characterVariations<br/>{ [charId]: varId }"]
    RefImages["getRefImagesForShot()<br/>returns correct variation image"]
    
    BaseChar -->|"has many"| Variations
    BaseChar --> WardrobeModal
    Variations --> WardrobeModal
    
    WardrobeModal -->|"add/delete/generate"| Variations
    
    Variations -->|"user selects in ShotWorkbench"| ShotMapping
    ShotMapping -->|"used by"| RefImages
    RefImages -->|"constrains keyframe generation"| generateImage
```

**Sources:** [components/StageAssets/WardrobeModal.tsx](), [types/index.ts]()

### Data Structure

```typescript
interface Character {
  id: string;
  name: string;
  // ... base properties
  referenceImage?: string;
  variations?: CharacterVariation[];
}

interface CharacterVariation {
  id: string;               // e.g., "var-abc123"
  name: string;             // e.g., "Tactical Outfit"
  visualPrompt: string;     // Describes the outfit/state
  referenceImage?: string;  // Generated image of this variation
  status?: 'pending' | 'generating' | 'completed' | 'failed';
}

interface Shot {
  // ...
  characters: string[];     // Character IDs in this shot
  characterVariations?: {   // Maps charId -> varId
    [characterId: string]: string;
  };
}
```

**Sources:** [types/index.ts]()

### Adding and Generating Variations

Users access the wardrobe system by clicking "服装变体" on a `CharacterCard`, which opens the `WardrobeModal`. The modal provides:

1. **Add Variation:** `handleAddVariation()` creates a new `CharacterVariation` with default values
2. **Generate Variation Image:** `handleGenerateVariation()` uses a specialized prompt:
   ```typescript
   const enhancedPrompt = `${regionalPrefix}Character "${char.name}" wearing NEW OUTFIT: ${variation.visualPrompt}. This is a costume/outfit change - the character's face and identity must remain identical to the reference, but they should be wearing the described new outfit.`;
   ```
3. **Upload Variation Image:** `handleUploadVariationImage()` allows manual image upload

**Key Technical Detail:** Variation generation passes `isVariationMode: true` to `generateImage()`, which may use model-specific features for better identity preservation.

**Sources:** [components/StageAssets/index.tsx:572-653]()

### Using Variations in Shots

In the `ShotWorkbench`, users can select which variation of a character to use for a specific shot:

1. **Character Context Panel:** Displays all characters in the shot
2. **Variation Dropdown:** If a character has variations, a select dropdown appears
3. **Selection Handler:** `onVariationChange(charId, varId)` updates `shot.characterVariations`
4. **Reference Image Resolution:** When generating keyframes, `getRefImagesForShot()` looks up the variation-specific image

**Sources:** [components/StageDirector/ShotWorkbench.tsx:72-73](), [components/StageDirector/utils.ts]()

---

## Shot Continuity & Frame Copying

### Purpose

Shot continuity ensures seamless visual transitions between consecutive shots by copying the end frame of one shot to become the start frame of the next shot, or vice versa.

**Frame Copying Operations**

```mermaid
graph LR
    subgraph "Shot N-1"
        EndKfPrev["endKeyframe<br/>(imageUrl, visualPrompt)"]
    end
    
    subgraph "Shot N (Active)"
        StartKf["startKeyframe"]
        EndKf["endKeyframe"]
    end
    
    subgraph "Shot N+1"
        StartKfNext["startKeyframe<br/>(imageUrl, visualPrompt)"]
    end
    
    EndKfPrev -->|"handleCopyPreviousEndFrame()"| StartKf
    StartKfNext -->|"handleCopyNextStartFrame()"| EndKf
```

**Sources:** [components/StageDirector/index.tsx:283-331]()

### Copy Previous End Frame

**Function:** `handleCopyPreviousEndFrame()`

**Prerequisites:**
- Current shot is not the first shot (`activeShotIndex > 0`)
- Previous shot has a generated end frame (`previousEndKf.imageUrl`)

**Operation:**
1. Retrieves `previousShot.keyframes.find(k => k.type === 'end')`
2. Creates a new start keyframe with:
   - Same `imageUrl` as previous end frame
   - Same `visualPrompt` as previous end frame
   - Status: `'completed'`
3. Updates current shot's start keyframe

**UI Location:** "复制上一镜头尾帧" button in `KeyframeEditor` (only visible if start frame is not generated and previous shot exists)

**Sources:** [components/StageDirector/index.tsx:283-305](), [components/StageDirector/KeyframeEditor.tsx:139-147]()

### Copy Next Start Frame

**Function:** `handleCopyNextStartFrame()`

**Prerequisites:**
- Current shot is not the last shot (`activeShotIndex < totalShots - 1`)
- Next shot has a generated start frame (`nextStartKf.imageUrl`)

**Operation:**
1. Retrieves `nextShot.keyframes.find(k => k.type === 'start')`
2. Creates a new end keyframe with:
   - Same `imageUrl` as next start frame
   - Same `visualPrompt` as next start frame
   - Status: `'completed'`
3. Updates current shot's end keyframe

**UI Location:** "复制下一镜头首帧" button in `KeyframeEditor` (only visible if end frame is not generated and next shot has start frame)

**Sources:** [components/StageDirector/index.tsx:309-331](), [components/StageDirector/KeyframeEditor.tsx:149-158]()

### Implementation Pattern

Both functions use the same pattern:

```typescript
const existingKf = activeShot.keyframes?.find(k => k.type === targetType);
const newKfId = existingKf?.id || generateId(`kf-${activeShot.id}-${targetType}`);

updateShot(activeShot.id, (s) => {
  return updateKeyframeInShot(
    s, 
    targetType, 
    createKeyframe(newKfId, targetType, sourceKf.visualPrompt, sourceKf.imageUrl, 'completed')
  );
});
```

**Sources:** [components/StageDirector/index.tsx:283-331]()

---

## Shot Splitting & Sub-shots

### Concept

Shot splitting is an AI-powered feature that breaks a complex shot into multiple simpler sub-shots with hierarchical IDs. This is useful when a single shot description contains multiple distinct visual moments that are difficult to interpolate as a single video segment.

**Shot Splitting Architecture**

```mermaid
graph TB
    OriginalShot["Original Shot<br/>id: 'shot-5'<br/>actionSummary: complex action"]
    SplitBtn["User clicks 'AI拆分镜头'<br/>(Scissors icon)"]
    AICall["splitShotIntoSubShots()<br/>(geminiService)"]
    AIResponse["Returns: SubShotData[]<br/>(actionSummary, cameraMovement)"]
    GenIDs["generateSubShotIds('shot-5', n)<br/>→ ['shot-5-1', 'shot-5-2', ...]"]
    CreateSubs["createSubShot()<br/>for each SubShotData"]
    Replace["replaceShotWithSubShots()<br/>removes original, inserts subs"]
    UpdatedShots["Updated shots array<br/>shot-4, shot-5-1, shot-5-2, shot-5-3, shot-6"]
    
    OriginalShot --> SplitBtn
    SplitBtn --> AICall
    AICall -->|"uses scene + characters"| AIResponse
    AIResponse --> GenIDs
    GenIDs --> CreateSubs
    CreateSubs --> Replace
    Replace --> UpdatedShots
```

**Sources:** [components/StageDirector/index.tsx:598-658](), [components/StageDirector/utils.ts]()

### ID Hierarchy

Sub-shots use hierarchical IDs to maintain relationship to parent shot:

| Original Shot | Sub-shots |
|---------------|-----------|
| `shot-1` | `shot-1-1`, `shot-1-2`, `shot-1-3` |
| `shot-42` | `shot-42-1`, `shot-42-2` |

The ID format enables:
- Visual grouping in UI (displayed as "01-1", "01-2")
- Sorting by ID maintains sequence
- Clear parent-child relationship

**Sources:** [components/StageDirector/utils.ts:generateSubShotIds]()

### Split Operation Flow

**Function:** `handleSplitShot(shot: Shot)`

1. **Validation:**
   - Requires `shot.sceneId` to be valid
   - Extracts scene info and character names from `scriptData`

2. **AI Call:**
   ```typescript
   const subShotsData = await splitShotIntoSubShots(
     shot,
     { location, time, atmosphere },
     characterNames,
     visualStyle,
     shotGenerationModel
   );
   ```

3. **Sub-shot Creation:**
   - `generateSubShotIds()` creates hierarchical IDs
   - `createSubShot()` creates each sub-shot with:
     - Parent's scene ID and characters
     - New action summary from AI
     - New camera movement from AI
     - Empty keyframes (to be generated later)

4. **Array Replacement:**
   ```typescript
   replaceShotWithSubShots(prevProject.shots, shot.id, subShots)
   ```
   - Finds the original shot index
   - Removes 1 element
   - Inserts N sub-shots at that position

5. **UI Cleanup:**
   - Closes the workbench (`setActiveShotId(null)`)
   - Shows success alert with count

**Sources:** [components/StageDirector/index.tsx:598-658]()

### Sub-shot Data Structure

Each sub-shot inherits from parent:

```typescript
interface SubShotData {
  actionSummary: string;    // AI-generated specific action
  cameraMovement: string;   // AI-generated camera movement
}

function createSubShot(parentShot: Shot, data: SubShotData, subId: string): Shot {
  return {
    id: subId,              // e.g., "shot-5-2"
    sceneId: parentShot.sceneId,
    characters: [...parentShot.characters],
    characterVariations: parentShot.characterVariations 
      ? { ...parentShot.characterVariations } 
      : undefined,
    actionSummary: data.actionSummary,
    cameraMovement: data.cameraMovement,
    dialogue: undefined,    // Sub-shots don't inherit dialogue
    keyframes: [],          // Empty, to be generated
    interval: undefined     // No video yet
  };
}
```

**Sources:** [components/StageDirector/utils.ts:createSubShot]()

---

## AI Prompt Enhancement

### Overview

AI prompt enhancement provides multiple tools for optimizing prompts at different stages of the generation pipeline. These functions use LLM reasoning to expand simple descriptions into detailed, cinematically-structured prompts.

**Prompt Enhancement Functions Map**

```mermaid
graph TB
    subgraph "Action Enhancement"
        GenAction["generateActionSuggestion()<br/>(startPrompt, endPrompt, cameraMovement)"]
        ActionUse["Used in: EditModal<br/>for actionSummary"]
    end
    
    subgraph "Single Keyframe Enhancement"
        OptSingle["optimizeKeyframePrompt()<br/>(type, action, camera, scene, chars, style)"]
        SingleUse["Used in: KeyframeEditor<br/>'AI优化提示词' button"]
    end
    
    subgraph "Dual Keyframe Enhancement"
        OptBoth["optimizeBothKeyframes()<br/>(action, camera, scene, chars, style)"]
        BothUse["Used in: KeyframeEditor<br/>'AI优化两帧' button"]
    end
    
    subgraph "Inline Enhancement"
        BuildWithAI["buildKeyframePromptWithAI()<br/>(basePrompt, style, camera, type, enhance)"]
        InlineUse["Used in: handleGenerateKeyframe()<br/>when useAIEnhancement=true"]
    end
    
    GenAction --> ActionUse
    OptSingle --> SingleUse
    OptBoth --> BothUse
    BuildWithAI --> InlineUse
```

**Sources:** [services/geminiService.ts](), [components/StageDirector/index.tsx:422-592]()

### Action Suggestion Generation

**Function:** `generateActionSuggestion(startPrompt, endPrompt, cameraMovement)`

**Purpose:** Generates narrative action descriptions that connect start and end keyframes with appropriate pacing and detail.

**Input Context:**
- Start keyframe prompt (visual description of opening moment)
- End keyframe prompt (visual description of closing moment)
- Camera movement specification

**Output:** A concise action summary suitable for `shot.actionSummary`

**UI Trigger:** "AI生成动作建议" (Sparkles icon) in the Narrative Section of `ShotWorkbench`

**Implementation:**
```typescript
const handleGenerateAIAction = async () => {
  const startPrompt = startKf?.visualPrompt || activeShot.actionSummary;
  const endPrompt = endKf?.visualPrompt || activeShot.actionSummary;
  const cameraMovement = activeShot.cameraMovement || '平移';
  
  const suggestion = await generateActionSuggestion(
    startPrompt,
    endPrompt,
    cameraMovement
  );
  
  setEditModal({ ...editModal, value: suggestion });
};
```

**Sources:** [components/StageDirector/index.tsx:422-459](), [components/StageDirector/ShotWorkbench.tsx:172-182]()

### Single Keyframe Optimization

**Function:** `optimizeKeyframePrompt(type, actionSummary, cameraMovement, scene, characterNames, visualStyle)`

**Purpose:** Enhances a single keyframe prompt (either start or end) by incorporating full scene context and character information.

**Input Context:**
- Keyframe type ('start' or 'end')
- Action summary from shot
- Camera movement
- Scene details (location, time, atmosphere)
- Character names present in shot
- Visual style (live-action, anime, etc.)

**Output:** An optimized visual prompt with cinematographic detail

**UI Trigger:** Sparkles icon next to individual keyframe labels in `KeyframeEditor`

**Sources:** [components/StageDirector/index.tsx:464-522]()

### Dual Keyframe Optimization (Recommended)

**Function:** `optimizeBothKeyframes(actionSummary, cameraMovement, scene, characterNames, visualStyle)`

**Purpose:** Simultaneously optimizes start and end keyframe prompts to ensure visual coherence and narrative flow between them.

**Advantages over single optimization:**
- Maintains consistency between start and end
- Ensures logical visual progression
- Single API call instead of two
- Better understanding of the complete action

**Input Context:** Same as single optimization, but returns both prompts

**Output:**
```typescript
{
  startPrompt: string,
  endPrompt: string
}
```

**UI Trigger:** "AI优化两帧" button in `KeyframeEditor` toolbar

**Implementation:**
```typescript
const result = await optimizeBothKeyframes(
  actionSummary,
  cameraMovement,
  { location: scene.location, time: scene.time, atmosphere: scene.atmosphere },
  characterNames,
  visualStyle
);

// Update both keyframes atomically
updateShot(activeShot.id, (s) => {
  let updated = updateKeyframeInShot(s, 'start', 
    createKeyframe(startKfId, 'start', result.startPrompt, startKf?.imageUrl, startKf?.status));
  updated = updateKeyframeInShot(updated, 'end',
    createKeyframe(endKfId, 'end', result.endPrompt, endKf?.imageUrl, endKf?.status));
  return updated;
});
```

**Sources:** [components/StageDirector/index.tsx:527-592]()

### Inline AI Enhancement Toggle

**Feature:** `useAIEnhancement` state toggle

**Purpose:** Automatically enhances prompts during keyframe generation without requiring manual optimization.

**Modes:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| **OFF** (default) | Uses `buildKeyframePrompt()` - basic template-based enhancement | Fast iteration, simple shots |
| **ON** | Uses `buildKeyframePromptWithAI()` - LLM-enhanced prompts | Complex shots, professional quality |

**UI Location:** Toggle switch in `StageDirector` toolbar and `KeyframeEditor` panel

**Implementation in `handleGenerateKeyframe()`:**
```typescript
let prompt: string;
if (useAIEnhancement) {
  try {
    prompt = await buildKeyframePromptWithAI(basePrompt, visualStyle, shot.cameraMovement, type, true);
  } catch (error) {
    console.error('AI增强失败,使用基础提示词:', error);
    prompt = buildKeyframePrompt(basePrompt, visualStyle, shot.cameraMovement, type);
  }
} else {
  prompt = buildKeyframePrompt(basePrompt, visualStyle, shot.cameraMovement, type);
}
```

**Sources:** [components/StageDirector/index.tsx:40](), [components/StageDirector/index.tsx:122-133](), [components/StageDirector/KeyframeEditor.tsx:170-189]()

---

## Batch Operations

### Overview

Batch operations enable bulk generation of assets or keyframes with progress tracking and automatic retry logic. This is essential for industrial workflows where dozens or hundreds of items need to be generated.

**Batch Operation Architecture**

```mermaid
graph TB
    UserAction["User clicks batch button<br/>('一键生成所有角色', '批量生成首帧')"]
    CheckExisting["Check if items exist"]
    ConfirmDialog["Show confirmation dialog<br/>(if regenerating)"]
    SetProgress["setBatchProgress({ current, total, message })"]
    LoopStart["for (i = 0; i < items.length; i++)"]
    Delay["await delay(1000ms)<br/>(rate limiting)"]
    Generate["Call generation function<br/>(handleGenerateAsset, handleGenerateKeyframe)"]
    UpdateProgress["setBatchProgress({ current: i+1, total })"]
    LoopEnd["End loop"]
    ClearProgress["setBatchProgress(null)"]
    
    UserAction --> CheckExisting
    CheckExisting -->|"items exist"| ConfirmDialog
    CheckExisting -->|"missing items"| SetProgress
    ConfirmDialog -->|"confirmed"| SetProgress
    SetProgress --> LoopStart
    LoopStart --> Delay
    Delay --> Generate
    Generate --> UpdateProgress
    UpdateProgress -->|"more items"| LoopStart
    UpdateProgress -->|"complete"| LoopEnd
    LoopEnd --> ClearProgress
```

**Sources:** [components/StageAssets/index.tsx:238-273](), [components/StageDirector/index.tsx:336-387]()

### Batch Asset Generation

**Location:** `StageAssets` component

**Buttons:**
- "一键生成所有角色" (Generate all characters)
- "一键生成所有场景" (Generate all scenes)

**Function:** `handleBatchGenerate(type: 'character' | 'scene')`

**Logic:**
1. **Filter items:** Get items without `referenceImage`
2. **Check if regeneration:** If all items have images, this is a regeneration operation
3. **Show confirmation:** If regenerating, show warning dialog
4. **Execute batch:** Call `executeBatchGenerate(items, type)`

**Progress Tracking:**
```typescript
setBatchProgress({ current: 0, total: itemsToGen.length });

for (let i = 0; i < itemsToGen.length; i++) {
  if (i > 0) await delay(DEFAULTS.batchGenerateDelay); // 1000ms
  
  await handleGenerateAsset(type, itemsToGen[i].id);
  setBatchProgress({ current: i + 1, total: itemsToGen.length });
}

setBatchProgress(null);
```

**UI Feedback:**
- Full-screen overlay with blur effect
- Progress bar with percentage
- Current/total count display
- "正在批量生成资源..." message

**Sources:** [components/StageAssets/index.tsx:238-273](), [components/StageAssets/index.tsx:705-719]()

### Batch Keyframe Generation

**Location:** `StageDirector` component

**Button:** "批量生成首帧" / "重新生成所有首帧"

**Function:** `handleBatchGenerateImages()`

**Logic:**
1. **Check completion:** `allStartFramesGenerated` determines if this is a regeneration
2. **Filter shots:** Get shots without start keyframes (unless regenerating)
3. **Show confirmation:** If regenerating all, show warning
4. **Execute batch:** Call `executeBatchGenerate(shots, isRegenerate)`

**Key Difference from Asset Batch:**
- Only generates **start frames** (not end frames)
- Each generation may include AI enhancement if `useAIEnhancement` is enabled
- Error handling: if `onApiKeyError` returns true, batch stops immediately

**Sources:** [components/StageDirector/index.tsx:336-387]()

### Progress State Management

**State Type:**
```typescript
const [batchProgress, setBatchProgress] = useState<{
  current: number,
  total: number,
  message?: string  // Optional custom message (StageDirector only)
} | null>(null);
```

**Overlay Rendering:**
```tsx
{batchProgress && (
  <div className="absolute inset-0 z-50 bg-black/80 flex flex-col items-center justify-center backdrop-blur-md">
    <Loader2 className="w-12 h-12 text-indigo-500 animate-spin mb-6" />
    <h3 className="text-xl font-bold text-white mb-2">{batchProgress.message || "正在批量生成..."}</h3>
    <div className="w-64 h-1.5 bg-zinc-800 rounded-full overflow-hidden">
      <div 
        className="h-full bg-indigo-500 transition-all duration-300" 
        style={{ width: `${(batchProgress.current / batchProgress.total) * 100}%` }}
      />
    </div>
    <p className="text-zinc-400 font-mono text-xs mt-2">
      进度: {batchProgress.current} / {batchProgress.total}
    </p>
  </div>
)}
```

**Sources:** [components/StageAssets/index.tsx:705-719](), [components/StageDirector/index.tsx:674-688]()

### Rate Limiting

To avoid overwhelming AI APIs, batch operations include mandatory delays between requests:

```typescript
const DEFAULTS = {
  batchGenerateDelay: 1000  // 1 second between generations
};

for (let i = 0; i < items.length; i++) {
  if (i > 0) await delay(DEFAULTS.batchGenerateDelay);
  await generateItem(items[i]);
}
```

**Sources:** [components/StageAssets/constants.ts](), [components/StageDirector/constants.ts]()

### Error Handling in Batch Operations

**Asset Generation:**
- Individual failures are logged but don't stop the batch
- Failed items remain in `'failed'` status
- User can manually retry failed items after batch completes

**Keyframe Generation:**
- If `onApiKeyError(e)` returns `true`, batch stops immediately
- This handles critical errors like missing API keys
- Other errors are logged, item marked as failed, batch continues

**Sources:** [components/StageAssets/index.tsx:215-232](), [components/StageDirector/index.tsx:375-383]()

---

## State Recovery on Mount

### Purpose

All generation components implement a mount-time check to detect and recover from "stuck" generation states. This prevents permanent UI lockup when users close the browser mid-generation or experience crashes.

**State Recovery Architecture**

```mermaid
graph TB
    Mount["Component mounts<br/>(useEffect with project.id dependency)"]
    ScanState["Scan for stuck entities:<br/>status='generating' AND no result"]
    DetectChar["Characters: !referenceImage"]
    DetectVar["Variations: !referenceImage"]
    DetectScene["Scenes: !referenceImage"]
    DetectKeyframe["Keyframes: !imageUrl"]
    DetectVideo["VideoInterval: !videoUrl"]
    
    ResetStatus["Reset status: 'generating' → 'failed'"]
    UpdateProject["updateProject({ scriptData/shots })"]
    
    Mount --> ScanState
    ScanState --> DetectChar
    ScanState --> DetectVar
    ScanState --> DetectScene
    ScanState --> DetectKeyframe
    ScanState --> DetectVideo
    
    DetectChar -->|"if stuck"| ResetStatus
    DetectVar -->|"if stuck"| ResetStatus
    DetectScene -->|"if stuck"| ResetStatus
    DetectKeyframe -->|"if stuck"| ResetStatus
    DetectVideo -->|"if stuck"| ResetStatus
    
    ResetStatus --> UpdateProject
```

**Sources:** [components/StageAssets/index.tsx:63-100](), [components/StageDirector/index.tsx:64-88]()

### StageAssets Recovery

**Checked Entities:**
- Characters: `char.status === 'generating' && !char.referenceImage`
- Character variations: `variation.status === 'generating' && !variation.referenceImage`
- Scenes: `scene.status === 'generating' && !scene.referenceImage`

**Implementation:**
```typescript
useEffect(() => {
  if (!project.scriptData) return;

  const hasStuckCharacters = project.scriptData.characters.some(char => {
    const isCharStuck = char.status === 'generating' && !char.referenceImage;
    const hasStuckVariations = char.variations?.some(v => 
      v.status === 'generating' && !v.referenceImage
    );
    return isCharStuck || hasStuckVariations;
  });

  const hasStuckScenes = project.scriptData.scenes.some(scene => 
    scene.status === 'generating' && !scene.referenceImage
  );

  if (hasStuckCharacters || hasStuckScenes) {
    console.log('🔧 检测到卡住的生成状态，正在重置...');
    // Reset logic...
  }
}, [project.id]);
```

**Sources:** [components/StageAssets/index.tsx:63-100]()

### StageDirector Recovery

**Checked Entities:**
- Keyframes: `kf.status === 'generating' && !kf.imageUrl`
- Video intervals: `interval.status === 'generating' && !interval.videoUrl`

**Implementation:**
```typescript
useEffect(() => {
  const hasStuckGenerating = project.shots.some(shot => {
    const stuckKeyframes = shot.keyframes?.some(kf => 
      kf.status === 'generating' && !kf.imageUrl
    );
    const stuckVideo = shot.interval?.status === 'generating' && !shot.interval?.videoUrl;
    return stuckKeyframes || stuckVideo;
  });

  if (hasStuckGenerating) {
    console.log('🔧 检测到卡住的生成状态，正在重置...');
    updateProject((prevProject: ProjectState) => ({
      ...prevProject,
      shots: prevProject.shots.map(shot => ({
        ...shot,
        keyframes: shot.keyframes?.map(kf => 
          kf.status === 'generating' && !kf.imageUrl
            ? { ...kf, status: 'failed' as const }
            : kf
        ),
        interval: shot.interval && shot.interval.status === 'generating' && !shot.interval.videoUrl
          ? { ...shot.interval, status: 'failed' as const }
          : shot.interval
      }))
    }));
  }
}, [project.id]);
```

**Sources:** [components/StageDirector/index.tsx:64-88]()

### Why Project ID Dependency?

The `useEffect` dependency array uses `[project.id]` instead of `[project]` to ensure:
- Check runs once when project loads
- Check runs when user switches to a different project
- Check does NOT run on every state update (would cause infinite loops)
- Minimal performance impact

**Sources:** [components/StageAssets/index.tsx:100](), [components/StageDirector/index.tsx:88]()

---

