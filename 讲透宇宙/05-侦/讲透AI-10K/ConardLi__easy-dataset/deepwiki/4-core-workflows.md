<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 4 Core Workflows · fetched 2026-11-19 -->

# Core Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/projects/[projectId]/datasets/page.js](app/projects/[projectId]/datasets/page.js)
- [app/projects/[projectId]/text-split/page.js](app/projects/[projectId]/text-split/page.js)
- [lib/services/tasks/answer-generation.js](lib/services/tasks/answer-generation.js)
- [lib/services/tasks/data-cleaning.js](lib/services/tasks/data-cleaning.js)
- [lib/services/tasks/image-question-generation.js](lib/services/tasks/image-question-generation.js)
- [lib/services/tasks/index.js](lib/services/tasks/index.js)
- [lib/services/tasks/multi-turn-generation.js](lib/services/tasks/multi-turn-generation.js)
- [lib/services/tasks/question-generation.js](lib/services/tasks/question-generation.js)
- [lib/services/tasks/recovery.js](lib/services/tasks/recovery.js)
- [locales/en/translation.json](locales/en/translation.json)
- [locales/zh-CN/translation.json](locales/zh-CN/translation.json)

</details>



This document describes the primary user workflows and data processing pipelines in Easy Dataset, from initial file upload through final dataset export. These workflows represent the end-to-end process of creating fine-tuning datasets for Large Language Models.

For detailed information about the database schema that supports these workflows, see [Database Schema](#3.2). For UI components that implement these workflows, see [User Interface Guide](#5). For API endpoints, see [API Reference](#7).

---

## Overview of Core Workflows

Easy Dataset implements a multi-stage pipeline for dataset creation. Most stages are handled by the `processTask` dispatcher [lib/services/tasks/index.js:28-89](), which routes background tasks to specific processors.

```mermaid
graph LR
    A["Stage 1:<br/>File Upload"] --> B["Stage 2:<br/>Text Processing"]
    B --> C["Stage 3:<br/>Question Generation"]
    C --> D["Stage 4:<br/>Answer Generation"]
    D --> E["Stage 5:<br/>Dataset Management"]
    E --> F["Stage 6:<br/>Export"]
    
    B -.optional.-> G["Domain Tree<br/>Generation"]
    C -.optional.-> H["GA Pair<br/>Expansion"]
    D -.optional.-> I["Multi-turn<br/>Conversations"]
    E -.optional.-> J["AI Optimization"]
```

Each stage can be executed independently or as part of an automated pipeline via background tasks managed in `lib/services/tasks/`. The system supports both interactive (UI-driven) and batch (background task) processing modes.

**Sources:** [lib/services/tasks/index.js:28-89](), [app/projects/[projectId]/text-split/page.js:42-215](), [app/projects/[projectId]/datasets/page.js:25-250]()

---

## File Upload & Processing Workflow

### Upload Process

The file upload workflow begins at the `text-split` page and processes documents through several stages. Once uploaded, files are processed by `processFileProcessingTask` [lib/services/tasks/index.js:51-53]().

```mermaid
flowchart TB
    User["User Action"] --> Upload["FileUploader.js<br/>handleFileSelect()"]
    Upload --> Validate["File Validation<br/>checkMaxSize()"]
    Validate --> PDFCheck{"PDF File?"}
    
    PDFCheck -->|Yes| PDFDialog["PdfSettings<br/>Select Strategy"]
    PDFCheck -->|No| DirectUpload["handleUploadSuccess()"]
    
    PDFDialog --> Strategy{"Strategy"}
    Strategy -->|default| DirectUpload
    Strategy -->|minerU| MinerU["MinerU API/Local"]
    Strategy -->|vision| VisionModel["Custom Vision Model"]
    
    DirectUpload --> API["POST /api/projects/[projectId]/files"]
    
    API --> SaveFile["writeFile()"]
    SaveFile --> DomainTree{"Domain Tree Action"}
    
    DomainTree -->|rebuild| AutoBuild["handleFileProcessing()<br/>action='rebuild'"]
    DomainTree -->|revise| Revise["handleFileProcessing()<br/>action='revise'"]
    
    AutoBuild --> Split["Text Splitting"]
    Revise --> Split
    
    Split --> Chunks["Chunks Created"]
```

**Key Components:**

- **`FileUploader`** [app/projects/[projectId]/text-split/page.js:25](): Main upload component integration.
- **`PdfSettings`** [app/projects/[projectId]/text-split/page.js:28](): Strategy selection for PDF processing including MinerU and Vision options.
- **`handleFileProcessing`** [app/projects/[projectId]/text-split/page.js:137](): Orchestrates the transition from upload to chunking and domain tree updates.

**Sources:** [app/projects/[projectId]/text-split/page.js:25-208](), [lib/services/tasks/index.js:51-53](), [locales/en/translation.json:87-92]()

### Text Splitting Strategies

After upload, files are split into chunks using strategies defined in project settings [locales/en/translation.json:52-64]().

| Strategy | Type | Use Case |
|----------|------|----------|
| `splitTypeMarkdown` | Structural | Markdown documents with clear headings [locales/en/translation.json:53]() |
| `splitTypeRecursive` | Delimiter | Complex documents with custom separators [locales/en/translation.json:55]() |
| `splitTypeText` | Fixed Char | Plain text files [locales/en/translation.json:57]() |
| `splitTypeToken` | Fixed Token | Token-aware splitting for LLM context limits [locales/en/translation.json:59]() |
| `splitTypeCode` | Intelligent | Programming language syntax-aware splitting [locales/en/translation.json:61]() |

**Processing Flow:**

The UI triggers splitting via `handleFileProcessing` [app/projects/[projectId]/text-split/page.js:137](), which eventually calls the `processFileProcessingTask` background service [lib/services/tasks/index.js:51]().

**Sources:** [locales/en/translation.json:48-75](), [app/projects/[projectId]/text-split/page.js:137-142](), [lib/services/tasks/index.js:51-53]()

---

## Question Generation Workflow

### Question Generation Methods

Questions are generated asynchronously via `processQuestionGenerationTask` [lib/services/tasks/question-generation.js:24-150]().

```mermaid
graph TB
    Start["Question Generation Entry Points"] --> Method1["Batch Generation from Chunks"]
    Start --> Method2["Auto-generate Background Task"]
    Start --> Method3["Image-based Generation"]
    
    Method1 --> Hook["useQuestionGeneration"]
    Hook --> Task["Create Task: 'question-generation'"]
    
    Method2 --> Service["processQuestionGenerationTask"]
    Service --> Parallel["processInParallel()"]
    
    Parallel --> GA{"GA Expansion?"}
    GA -->|Yes| GAPair["generateQuestionsForChunkWithGA()"]
    GA -->|No| Std["Standard Generation"]
    
    Method3 --> ImageService["processImageQuestionGenerationTask"]
    ImageService --> ImageGen["imageService.generateQuestionsForImage()"]
```

**Key Services:**

- **`processQuestionGenerationTask`** [lib/services/tasks/question-generation.js:24](): The core background processor for text chunks.
- **`processImageQuestionGenerationTask`** [lib/services/tasks/image-question-generation.js:18](): Specialized processor for generating questions from images.
- **`generateQuestionsForChunkWithGA`** [lib/services/tasks/question-generation.js:93](): Expands questions using Genre-Audience pairs if enabled.

**Sources:** [lib/services/tasks/question-generation.js:24-150](), [lib/services/tasks/image-question-generation.js:18-167](), [app/projects/[projectId]/text-split/page.js:134]()

---

## Answer Generation & Dataset Creation Workflow

### Answer Generation Workflow

Once questions exist, the system generates answers using the `processAnswerGenerationTask` [lib/services/tasks/answer-generation.js:20-155]().

```mermaid
sequenceDiagram
    participant UI as datasets/page.js
    participant Task as processAnswerGenerationTask
    participant Service as datasetService
    participant LLM as LLM Client
    participant DB as Questions Table

    UI->>Task: Trigger Batch Generation
    Task->>DB: findMany(answered: false)
    loop Parallel Processing
        Task->>Service: generateDatasetForQuestion()
        Service->>LLM: Generate Answer + COT
        LLM-->>Service: Result
        Service->>DB: update(answered: true)
    end
    Task-->>UI: Task Completed
```

**Key Components:**

- **`processAnswerGenerationTask`** [lib/services/tasks/answer-generation.js:20](): Queries `Questions` where `answered: false` [lib/services/tasks/answer-generation.js:40]() and processes them in parallel based on `concurrencyLimit` [lib/services/tasks/answer-generation.js:58]().
- **`datasetService.generateDatasetForQuestion`** [lib/services/tasks/answer-generation.js:86](): The service responsible for the actual LLM call and saving the result to the `Datasets` table.

**Sources:** [lib/services/tasks/answer-generation.js:20-155](), [lib/services/tasks/index.js:54-56]()

### Multi-turn Conversation Generation

Multi-turn datasets are created via `processMultiTurnGenerationTask` [lib/services/tasks/multi-turn-generation.js:21-186]().

- **Configuration:** Uses settings like `multiTurnRounds`, `roleA`, and `roleB` [lib/services/tasks/multi-turn-generation.js:90-98]().
- **Process:** Filters questions that do not yet have a conversation [lib/services/tasks/multi-turn-generation.js:65](), then uses `generateMultiTurnConversation` to simulate a dialogue [lib/services/tasks/multi-turn-generation.js:117]().

**Sources:** [lib/services/tasks/multi-turn-generation.js:21-186](), [locales/en/translation.json:112-122]()

---

## Dataset Management & Optimization Workflow

### Management & Filtering

The `DatasetsPage` [app/projects/[projectId]/datasets/page.js:25]() provides the interface for managing generated data.

- **Filtering:** Uses `useDatasetFilters` [app/projects/[projectId]/datasets/page.js:45]() to filter by `status`, `hasCot`, `scoreRange`, and `customTag`.
- **Search:** Supports searching across `question`, `answer`, `cot`, and `note` fields [app/projects/[projectId]/datasets/page.js:126-153]().

**Sources:** [app/projects/[projectId]/datasets/page.js:25-176](), [locales/en/translation.json:626-660]()

---

## Export & Publishing Workflow

### Export Process

Datasets are exported through the `useDatasetExport` hook [app/projects/[projectId]/datasets/page.js:16]().

- **Formats:** Supports Alpaca, ShareGPT, and Custom formats [locales/en/translation.json:519-586]().
- **Llama Factory:** Integration allows generating configuration for the Llama Factory training framework [locales/en/translation.json:551-557]().
- **HuggingFace:** Supports direct publishing to the HuggingFace Hub [locales/en/translation.json:558-570]().

**Sources:** [app/projects/[projectId]/datasets/page.js:7-16](), [locales/en/translation.json:519-587]()

---

## Task Recovery System

Easy Dataset includes a recovery mechanism to handle tasks interrupted by system restarts.

- **`recoverPendingTasks`** [lib/services/tasks/recovery.js:18-85](): Executed on module load, it searches for tasks with `status: 0` (processing) [lib/services/tasks/recovery.js:32]() and restarts the appropriate background processor for question or answer generation [lib/services/tasks/recovery.js:49-60]().

**Sources:** [lib/services/tasks/recovery.js:18-85]()

---

## Child Pages

For more technical details on each stage, refer to the following:
- [File Upload & Text Processing](#4.1)
- [Question Generation](#4.2)
- [Dataset Creation & Management](#4.3)
- [Export & Publishing](#4.4)
- [Image & Multimodal Datasets](#4.5)

---

