<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 9 Style Distillation & Pattern Extraction · fetched 2026-11-12 -->

# Style Distillation & Pattern Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .trae/documents/pattern-extract-resilience-refactor.md
- app/style.go
- docs/feat/v1.3.0/memory-weighting-design.md
- docs/feat/v1.3.0/toolcall-refactor-design.md
- frontend/src/components/chat/ChatControls.tsx
- frontend/src/components/extract/ExtractWorkspaceView.tsx
- frontend/src/components/model/ModelPicker.tsx
- frontend/src/components/novel/ImportProgressDialog.tsx
- frontend/src/components/pattern/PatternExtractView.test.tsx
- frontend/src/components/pattern/PatternExtractView.tsx
- frontend/src/components/pattern/PatternSessionView.tsx
- frontend/src/components/settings/ProviderIcon.tsx
- frontend/src/components/shared/PopSelect.tsx
- frontend/src/components/shared/TagInput.tsx
- frontend/src/components/style/StyleSampleList.tsx
- frontend/src/components/style/StyleView.test.tsx
- frontend/src/components/style/StyleView.tsx
- frontend/src/components/style/useCreateStyleSample.ts
- frontend/src/components/style/useDeleteStyleSample.ts
- frontend/src/components/style/useInfiniteStyleSamples.ts
- frontend/src/components/style/useStyleSample.ts
- frontend/src/components/style/useStyleSamples.ts
- frontend/src/components/style/useUpdateStyleSample.ts
- frontend/src/hooks/usePatternProgress.ts
- internal/llm/calltool.go
- internal/pattern/extract.go
- internal/pattern/extract_test.go
- internal/pattern/prompts.go
- internal/pattern/types.go
- internal/style/extract.go
- internal/style/service_test.go
- internal/style/store.go
- internal/style/types.go

</details>



The Style and Pattern extraction systems in Goink allow users to transform raw writing samples and existing novel chapters into structured **User Skills**. This process bridges the gap between natural language writing and the agent's internal methodology by using LLM-driven pipelines to analyze, compress, and codify writing styles and narrative structures.

## 1. Style Sample Management

Style samples are the raw materials for style distillation. The system provides a full CRUD interface for managing these samples, allowing users to store fragments of text that exemplify specific writing tones or techniques.

### Implementation Details
*   **Scoping**: Samples can be scoped as `global` (available to all novels) or specific to a `novel_id` [frontend/src/components/style/StyleView.tsx:113-119]().
*   **Storage**: Samples are managed via the `internal/style` package. The `StyleSample` entity includes metadata such as `tags`, `word_count`, and an `is_global` flag [frontend/src/components/style/StyleView.test.tsx:149-165]().
*   **Data Flow**: The frontend uses TanStack Query hooks (`useStyleSamples`, `useStyleSample`) for fetching and mutations (`useCreateStyleSample`, `useDeleteStyleSample`) to manage state [frontend/src/components/style/StyleView.tsx:55-60]().

### Sources
Sources: [frontend/src/components/style/StyleView.tsx](), [frontend/src/components/style/StyleSampleList.tsx](), [frontend/src/components/style/useStyleSamples.ts]().

---

## 2. Style Distillation Pipeline

Style Distillation is the process of using an LLM to analyze one or more writing samples and generate a "Writing Style Skill" in YAML/Markdown format.

### Extraction Flow
1.  **Model Selection**: Users select a provider and model via the `ModelPicker` [frontend/src/components/style/StyleView.tsx:81-86]().
2.  **Execution**: The frontend calls the Wails binding `ExtractStyle` [frontend/src/components/style/StyleView.tsx:50]().
3.  **Analysis**: The backend (typically in `internal/style/extract.go`) sends the sample content to the LLM with instructions to identify linguistic patterns, vocabulary preferences, and sentence structures.
4.  **Preview & Save**: The result is returned as a temporary skill which the user can preview using the `Markdown` component before saving it to the permanent skill store via `SaveContent` [frontend/src/components/style/StyleView.tsx:87-91]().

### Sources
Sources: [frontend/src/components/style/StyleView.tsx](), [frontend/src/components/style/StyleView.test.tsx](), [internal/style/extract.go]().

---

## 3. Pattern Extraction Pipeline

Pattern Extraction performs structural analysis across a range of chapters to identify narrative beats, pacing, and recurring tropes. This is a multi-stage pipeline designed to handle large volumes of text by recursive compression.

### The Pipeline Stages
The `Extractor.Extract` function in `internal/pattern/extract.go` manages the lifecycle of the extraction [internal/pattern/extract.go:39-40]().

| Stage | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Pre-step** | `preAnalyzeBoundaries` | Analyzes chapter titles to find "narrative boundaries" (arcs) [internal/pattern/extract.go:82-87](). |
| **Step 1** | `ensureSummaries` | Generates or retrieves summaries for every selected chapter [internal/pattern/extract.go:101-102](). |
| **Step 2** | `initialChunks` | Groups summaries into initial narrative phase blocks [internal/pattern/extract.go:115-121](). |
| **Step 3** | `compressChunks` | **Recursive Compression**: If tokens exceed `finalChunkBudget` (80k), it compresses chunks iteratively until they fit the LLM context [internal/pattern/extract.go:137-152](). |
| **Final** | `finalSkill` | Converts the final compressed chunks into a structured User Skill [internal/pattern/extract.go:212-220](). |

### Pattern Extraction Data Flow
This diagram shows how the `PatternExtractView` coordinates with the backend `Extractor`.

```mermaid
sequenceDiagram
    participant UI as PatternExtractView
    participant S as PatternSessionView
    participant WB as Wails Binding (App.ExtractPattern)
    participant E as internal/pattern.Extractor
    participant LLM as LLM Provider

    UI->>S: handleExtract(params)
    S->>WB: ExtractPattern(input)
    WB->>E: Extract(ctx, input)
    
    rect rgb(240, 240, 240)
    Note over E, LLM: Recursive Compression Loop
    E->>LLM: Analyze Boundaries
    E->>LLM: Summarize Chapters
    E->>LLM: Compress Chunks (Round N)
    end
    
    E->>WB: Return ExtractPatternResult
    WB->>S: setResult(result)
    S->>UI: Save to User Skill
```
Sources: [internal/pattern/extract.go:39-243](), [frontend/src/components/pattern/PatternExtractView.tsx:131-155](), [frontend/src/components/pattern/PatternSessionView.tsx:57-95]().

---

## 4. Technical Implementation: Budgeting & Resilience

Because pattern extraction can process hundreds of chapters, the system implements strict token budgeting and stall detection.

### Token Budgeting
The system calculates a `BatchBudget` based on the model's context window. It typically uses 70% of the available window for processing to leave room for the system prompt and tool overhead [internal/pattern/extract_test.go:24-37]().
*   **`finalChunkBudget`**: Set to 80,000 tokens to ensure the final distillation has enough high-density information without overflowing [internal/pattern/extract.go:28]().
*   **`minReductionRatio`**: Each compression round must reduce token count by at least 5% [internal/pattern/extract.go:139]().

### Resilience Features
*   **Stall Detection**: If compression fails to reduce tokens for 2 consecutive rounds, the process terminates with an error to prevent infinite loops [internal/pattern/extract.go:140-199]().
*   **Retry Logic**: If the LLM returns an empty result during compression, the system waits 30 seconds and retries once before failing [internal/pattern/extract.go:157-170]().
*   **Progress Streaming**: The backend emits `Progress` events via a callback function, which the frontend tracks using the `usePatternProgress` hook to show real-time status [internal/pattern/extract.go:77-80](), [frontend/src/components/pattern/PatternSessionView.tsx:54]().

### Sources
Sources: [internal/pattern/extract.go](), [internal/pattern/extract_test.go](), [frontend/src/components/pattern/PatternSessionView.tsx]().

---

## 5. User Skill Generation

Both pipelines culminate in the creation of a **User Skill**. 

### Data Mapping: Code to Entity
The following diagram illustrates how the extraction results are transformed into a `Skill` object.

```mermaid
classDiagram
    class ExtractPatternResult {
        +string Name
        +string Description
        +string RawContent
        +string FilePath
    }
    
    class SkillEntity {
        +string name
        +string description
        +string content
        +string scope
    }

    class App_SaveContent {
        +int novel_id
        +string path
        +string content
    }

    ExtractPatternResult --|> App_SaveContent : Map result to Save Params
    App_SaveContent --|> SkillEntity : Persist to ~/.goink/skills/
```

1.  **Parsing**: The raw LLM output is parsed by `skill.ParseBytes` to ensure it adheres to the YAML frontmatter + Markdown body format [internal/pattern/extract.go:224-227]().
2.  **Sanitization**: The filename is generated using `skill.SanitizeFileName` [internal/pattern/extract.go:229]().
3.  **Persistence**: The frontend calls `saveMutation` (which wraps `App.SaveContent`) to write the file to the user's skill directory, typically `~/.goink/skills/[name].md` [frontend/src/components/pattern/PatternSessionView.tsx:113-126](), [internal/pattern/extract.go:240]().

### Sources
Sources: [internal/pattern/extract.go](), [frontend/src/components/pattern/PatternSessionView.tsx](), [frontend/src/components/content/useSaveContent.ts]().

---

