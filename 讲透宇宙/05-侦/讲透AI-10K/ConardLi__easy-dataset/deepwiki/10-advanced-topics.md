<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/projects/[projectId]/playground/chat/route.js](app/api/projects/[projectId]/playground/chat/route.js)
- [app/api/projects/[projectId]/playground/chat/stream/route.js](app/api/projects/[projectId]/playground/chat/stream/route.js)
- [constant/model.js](constant/model.js)
- [lib/llm/core/index.js](lib/llm/core/index.js)
- [lib/services/tasks/answer-generation.js](lib/services/tasks/answer-generation.js)
- [lib/services/tasks/data-cleaning.js](lib/services/tasks/data-cleaning.js)
- [lib/services/tasks/image-question-generation.js](lib/services/tasks/image-question-generation.js)
- [lib/services/tasks/index.js](lib/services/tasks/index.js)
- [lib/services/tasks/multi-turn-generation.js](lib/services/tasks/multi-turn-generation.js)
- [lib/services/tasks/question-generation.js](lib/services/tasks/question-generation.js)
- [lib/services/tasks/recovery.js](lib/services/tasks/recovery.js)

</details>



This document covers advanced features and specialized system components within Easy Dataset that extend beyond basic document processing and dataset creation. These topics include custom LLM provider integration, sophisticated data augmentation through Genre-Audience pairs, background task recovery mechanisms, and advanced PDF processing strategies.

## Custom LLM Providers

Easy Dataset supports extensible LLM provider integration through a unified `LLMClient` class that abstracts multiple LLM providers. The system uses a factory pattern to dynamically instantiate provider-specific clients based on configuration.

### Provider Architecture

```mermaid
flowchart TB
    subgraph "Client Layer"
        LLMClient["LLMClient<br/>(lib/llm/core/index.js)"]
    end
    
    subgraph "Provider Factory"
        Factory["_createClient(provider, config)"]
    end
    
    subgraph "Provider Implementations"
        Ollama["OllamaClient<br/>(providers/ollama.js)"]
        OpenAI["OpenAIClient<br/>(providers/openai.js)"]
        ZhiPu["ZhiPuClient<br/>(providers/zhipu.js)"]
        OpenRouter["OpenRouterClient<br/>(providers/openrouter.js)"]
        Alibailian["AlibailianClient<br/>(providers/alibailian.js)"]
        MiniMax["MiniMaxClient<br/>(providers/minimax.js)"]
    end
    
    LLMClient --> Factory
    Factory --> Ollama
    Factory --> OpenAI
    Factory --> ZhiPu
    Factory --> OpenRouter
    Factory --> Alibailian
    Factory --> MiniMax
```

The `LLMClient` constructor accepts a configuration object and uses `_createClient()` to instantiate the appropriate provider implementation [lib/llm/core/index.js:74-93](). The system supports major providers like OpenAI, Ollama, DeepSeek, and SiliconFlow through a centralized `MODEL_PROVIDERS` constant [constant/model.js:1-83]().

**Sources:** [lib/llm/core/index.js:63-137](), [constant/model.js:1-83]()

### Core Methods and Usage Logging

The `LLMClient` provides standard interfaces for both synchronous and streaming chat. It also includes an internal `_callClientMethod` wrapper that handles latency tracking and token usage logging via `logLlmUsage` [lib/llm/core/index.js:149-181]().

```mermaid
classDiagram
    class LLMClient {
        +projectId: string
        +config: object
        +chat(prompt, options)
        +chatStream(prompt, options)
        +chatStreamAPI(prompt, options)
        +setProjectId(projectId)
        -_createClient(provider, config)
        -_callClientMethod(method, args)
        -_handleEndpoint(provider, endpoint)
    }
```

For details, see [Custom LLM Providers](#10.1).

## Genre-Audience (GA) Pairs System

The Genre-Audience (GA) pairs system implements data augmentation by generating contextually appropriate question-answer variations adapted to different writing styles and target audiences.

### GA Generation Strategy
The system generates GA pairs to ensure question diversity. During question generation tasks, the `questionService.generateQuestionsForChunkWithGA` method is invoked with `enableGaExpansion: true` to trigger this logic [lib/services/tasks/question-generation.js:93-97]().

For details, see [Genre-Audience (GA) Pairs System](#10.2).

## PDF Processing Strategies

The system supports multiple PDF parsing strategies to handle different document complexities, ranging from standard text extraction to vision-model-based layout analysis using tools like MinerU. These are managed via the `processFileProcessingTask` [lib/services/tasks/index.js:51-53]().

For details, see [PDF Processing Strategies](#10.3).

## Domain Tree Generation

Easy Dataset can automatically generate a domain taxonomy or Table of Contents (TOC) for uploaded files. This AI-powered generation helps organize large documents into a hierarchical structure for better chunking and question targeting.

For details, see [Domain Tree Generation](#10.4).

## Background Task System

The application utilizes an asynchronous task queue to handle long-running operations like batch question generation and dataset optimization without blocking the UI.

### Task Dispatching
Tasks are routed through `processTask` which delegates to specific processors based on `taskType` [lib/services/tasks/index.js:47-84]().

```mermaid
flowchart LR
    TaskDB["Prisma.task"] --> Processor["processTask(taskId)"]
    Processor --> QGen["processQuestionGenerationTask"]
    Processor --> AGen["processAnswerGenerationTask"]
    Processor --> MTGen["processMultiTurnGenerationTask"]
    Processor --> ImgGen["processImageQuestionGenerationTask"]
    Processor --> Clean["processDataCleaningTask"]
```

### Recovery Mechanism
The system includes a recovery service in `lib/services/tasks/recovery.js` that checks for unfinished tasks (status `0`) upon application startup and resumes them in the background [lib/services/tasks/recovery.js:18-85]().

**Sources:** [lib/services/tasks/index.js:28-89](), [lib/services/tasks/recovery.js:45-76]()

For details, see [Background Task System](#10.5).

## Evaluation System

The evaluation subsystem provides tools to assess dataset quality and model performance. It supports various evaluation types, including true/false, single-choice, and short-answer formats, processed via `processDatasetEvaluationTask` and `processModelEvaluationTask` [lib/services/tasks/index.js:60-62](), [lib/services/tasks/index.js:78-80]().

For details, see [Evaluation System](#10.6).

## Resource Monitoring Dashboard

The system tracks LLM usage in real-time, logging token consumption, costs, and latencies for every request made through the `LLMClient` via the `usageLogger` [lib/llm/core/index.js:170-180]().

For details, see [Resource Monitoring Dashboard](#10.7).

## Model Testing Playground

The Playground allows users to compare models side-by-side. It supports both standard POST requests for static responses [app/api/projects/[projectId]/playground/chat/route.js:31-99]() and streaming responses via `chatStreamAPI` for real-time interaction [app/api/projects/[projectId]/playground/chat/stream/route.js:33-89]().

For details, see [Model Testing Playground](#10.8).

## Dataset Square

Dataset Square is a centralized hub for browsing and searching public dataset repositories. It facilitates the discovery of high-quality data for fine-tuning.

For details, see [Dataset Square](#10.9).

---

