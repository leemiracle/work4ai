<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/deep-research.ts](src/deep-research.ts)

</details>



This document provides an overview of the Deep Research system's core architectural components and how they interact to enable iterative, AI-powered research. This covers the fundamental design patterns, component relationships, and data flows that form the system's foundation.

For detailed implementation of the research functionality, see [Deep Research Engine](#2.1). For orchestration and execution details, see [Orchestration and Execution](#2.2). For user interaction patterns, see [User Interface and Interaction](#2.3).

## System Overview

The Deep Research system follows a layered architecture with clear separation between user interfaces, core research logic, AI integration, and external services. The architecture is designed around the central `deepResearch` function which orchestrates iterative research cycles.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RunTS["run.ts<br/>CLI Interface"]
        ApiTS["api.ts<br/>HTTP API"]
    end
    
    subgraph "Core Research Layer"
        DeepResearchTS["deep-research.ts"]
        DeepResearchFn["deepResearch()"]
        GenerateSerpFn["generateSerpQueries()"]
        ProcessResultsFn["processSerpResult()"]
        WriteFinalReportFn["writeFinalReport()"]
        WriteFinalAnswerFn["writeFinalAnswer()"]
    end
    
    subgraph "AI Integration Layer"
        ProvidersTS["ai/providers.ts"]
        GetModelFn["getModel()"]
        TrimPromptFn["trimPrompt()"]
        TextSplitterTS["ai/text-splitter.ts"]
        PromptTS["prompt.ts"]
        SystemPromptFn["systemPrompt()"]
        FeedbackTS["feedback.ts"]
    end
    
    subgraph "External Services"
        FirecrawlApp["FirecrawlApp"]
        AIModels["AI Models<br/>(OpenAI, Fireworks)"]
    end
    
    RunTS --> DeepResearchFn
    ApiTS --> DeepResearchFn
    
    DeepResearchFn --> GenerateSerpFn
    DeepResearchFn --> ProcessResultsFn
    DeepResearchFn --> WriteFinalReportFn
    DeepResearchFn --> WriteFinalAnswerFn
    
    GenerateSerpFn --> GetModelFn
    ProcessResultsFn --> GetModelFn
    WriteFinalReportFn --> GetModelFn
    WriteFinalAnswerFn --> GetModelFn
    
    GenerateSerpFn --> SystemPromptFn
    ProcessResultsFn --> SystemPromptFn
    WriteFinalReportFn --> SystemPromptFn
    WriteFinalAnswerFn --> SystemPromptFn
    
    ProcessResultsFn --> TrimPromptFn
    WriteFinalReportFn --> TrimPromptFn
    WriteFinalAnswerFn --> TrimPromptFn
    
    DeepResearchFn --> FirecrawlApp
    GetModelFn --> AIModels
    
    SystemPromptFn --> PromptTS
```

**Sources:** [src/deep-research.ts:1-295](), [src/run.ts](), [src/api.ts](), [src/ai/providers.ts](), [src/prompt.ts](), [src/feedback.ts]()

## Research Flow Architecture

The system implements a recursive research pattern where each iteration can spawn deeper investigations based on findings.

### Research Execution Flow

```mermaid
flowchart TD
    UserInput["User Input<br/>(query, breadth, depth)"]
    DeepResearchFn["deepResearch()"]
    GenerateQueries["generateSerpQueries()"]
    ConcurrentExecution["Concurrent Execution<br/>(pLimit)"]
    FirecrawlSearch["firecrawl.search()"]
    ProcessResults["processSerpResult()"]
    DepthCheck{"depth > 0?"}
    RecursiveCall["Recursive deepResearch()"]
    CompileResults["Compile Results"]
    FinalOutput["writeFinalReport()<br/>writeFinalAnswer()"]
    
    UserInput --> DeepResearchFn
    DeepResearchFn --> GenerateQueries
    GenerateQueries --> ConcurrentExecution
    ConcurrentExecution --> FirecrawlSearch
    FirecrawlSearch --> ProcessResults
    ProcessResults --> DepthCheck
    DepthCheck -->|"Yes"| RecursiveCall
    DepthCheck -->|"No"| CompileResults
    RecursiveCall --> CompileResults
    CompileResults --> FinalOutput
    
    RecursiveCall -.-> DeepResearchFn
```

**Sources:** [src/deep-research.ts:176-294](), [README.md:10-66]()

## Component Responsibilities

### Core Research Engine

| Component | File Location | Primary Responsibility |
|-----------|--------------|----------------------|
| `deepResearch` | [src/deep-research.ts:176-294]() | Main orchestration logic, manages research iterations and recursion |
| `generateSerpQueries` | [src/deep-research.ts:40-79]() | AI-powered query generation based on research goals and prior learnings |
| `processSerpResult` | [src/deep-research.ts:81-118]() | Extracts learnings and follow-up questions from search results |
| `writeFinalReport` | [src/deep-research.ts:120-147]() | Generates comprehensive markdown reports with sources |
| `writeFinalAnswer` | [src/deep-research.ts:149-174]() | Produces concise answers in requested format |

### Progress Tracking and State Management

The system maintains research state through the `ResearchProgress` type and `ResearchResult` type:

```mermaid
classDiagram
    class ResearchProgress {
        +currentDepth: number
        +totalDepth: number
        +currentBreadth: number
        +totalBreadth: number
        +currentQuery?: string
        +totalQueries: number
        +completedQueries: number
    }
    
    class ResearchResult {
        +learnings: string[]
        +visitedUrls: string[]
    }
    
    class DeepResearchFunction {
        +query: string
        +breadth: number
        +depth: number
        +learnings?: string[]
        +visitedUrls?: string[]
        +onProgress?: function
    }
    
    DeepResearchFunction --> ResearchProgress : "reports progress via"
    DeepResearchFunction --> ResearchResult : "returns"
```

**Sources:** [src/deep-research.ts:14-28]()

## Concurrency and Resource Management

### Concurrent Processing Architecture

The system implements controlled concurrency for efficient resource utilization while respecting API rate limits:

```mermaid
graph LR
    subgraph "Concurrency Control"
        ConcurrencyLimit["ConcurrencyLimit<br/>(env: FIRECRAWL_CONCURRENCY)"]
        PLimit["pLimit()"]
    end
    
    subgraph "Parallel Execution"
        SerpQueries["serpQueries[]"]
        ParallelTasks["Promise.all()"]
        FirecrawlCalls["firecrawl.search()"]
    end
    
    subgraph "Error Handling"
        TimeoutHandling["Timeout Detection"]
        ErrorRecovery["Graceful Degradation"]
        EmptyResults["Empty Results Return"]
    end
    
    ConcurrencyLimit --> PLimit
    SerpQueries --> ParallelTasks
    PLimit --> ParallelTasks
    ParallelTasks --> FirecrawlCalls
    FirecrawlCalls --> TimeoutHandling
    TimeoutHandling --> ErrorRecovery
    ErrorRecovery --> EmptyResults
```

**Sources:** [src/deep-research.ts:30](), [src/deep-research.ts:216-288]()

## Integration Points

### External Service Integration

The architecture maintains clean separation between core logic and external services through well-defined interfaces:

| Integration Point | Configuration | Implementation |
|------------------|---------------|----------------|
| **Firecrawl API** | `FIRECRAWL_KEY`, `FIRECRAWL_BASE_URL` | [src/deep-research.ts:34-37]() |
| **AI Models** | Provider-specific keys via `getModel()` | [src/ai/providers.ts]() |
| **Text Processing** | Token limits via `trimPrompt()` | [src/ai/providers.ts]() |
| **Progress Callbacks** | Optional `onProgress` parameter | [src/deep-research.ts:189]() |

### Data Transformation Pipeline

```mermaid
flowchart LR
    RawQuery["Raw User Query"]
    StructuredQueries["Structured SERP Queries<br/>(Zod Schema)"]
    SearchResults["Firecrawl SearchResponse"]
    ProcessedContent["Markdown Content<br/>(trimmed)"]
    ExtractedLearnings["Structured Learnings<br/>(Zod Schema)"]
    FinalReport["Markdown Report"]
    
    RawQuery --> StructuredQueries
    StructuredQueries --> SearchResults
    SearchResults --> ProcessedContent
    ProcessedContent --> ExtractedLearnings
    ExtractedLearnings --> FinalReport
```

**Sources:** [src/deep-research.ts:61-74](), [src/deep-research.ts:106-114](), [src/deep-research.ts:139-141]()

## Architectural Design Patterns

### Recursive Research Pattern

The system employs a recursive depth-first approach where each research branch can spawn deeper investigations:

- **Base case**: `depth <= 0` terminates recursion
- **Recursive case**: New queries generated from learnings with reduced depth
- **State accumulation**: Learnings and URLs collected across all branches
- **Breadth reduction**: `Math.ceil(breadth / 2)` prevents exponential growth

### Structured Data Generation

All AI interactions use structured output via Zod schemas to ensure consistent data formats:

- Query generation returns `{ queries: Array<{ query, researchGoal }> }`
- Result processing returns `{ learnings: string[], followUpQuestions: string[] }`
- Report generation returns `{ reportMarkdown: string }`
- Answer generation returns `{ exactAnswer: string }`

**Sources:** [src/deep-research.ts:61-74](), [src/deep-research.ts:106-114](), [src/deep-research.ts:139-141](), [src/deep-research.ts:166-171]()

---

