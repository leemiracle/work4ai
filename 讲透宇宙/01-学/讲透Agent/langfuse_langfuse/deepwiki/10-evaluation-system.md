<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 10 Evaluation System · fetched 2026-11-13 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/src/server/llm/utils.ts](packages/shared/src/server/llm/utils.ts)
- [worker/src/__tests__/evalService.test.ts](worker/src/__tests__/evalService.test.ts)
- [worker/src/__tests__/exportVolumeMetric.test.ts](worker/src/__tests__/exportVolumeMetric.test.ts)
- [worker/src/__tests__/network.ts](worker/src/__tests__/network.ts)
- [worker/src/features/evaluation/__tests__/evalExecutionDeps.test.ts](worker/src/features/evaluation/__tests__/evalExecutionDeps.test.ts)
- [worker/src/features/evaluation/decisionModel/runDecisionModelEvaluation.ts](worker/src/features/evaluation/decisionModel/runDecisionModelEvaluation.ts)
- [worker/src/features/evaluation/evalCompletion.ts](worker/src/features/evaluation/evalCompletion.ts)
- [worker/src/features/evaluation/evalExecutionDeps.ts](worker/src/features/evaluation/evalExecutionDeps.ts)
- [worker/src/features/evaluation/evalExecutionMetrics.test.ts](worker/src/features/evaluation/evalExecutionMetrics.test.ts)
- [worker/src/features/evaluation/evalExecutionMetrics.ts](worker/src/features/evaluation/evalExecutionMetrics.ts)
- [worker/src/features/evaluation/evalFailureErrors.ts](worker/src/features/evaluation/evalFailureErrors.ts)
- [worker/src/features/evaluation/evalScoreEvent.ts](worker/src/features/evaluation/evalScoreEvent.ts)
- [worker/src/features/evaluation/evalService.ts](worker/src/features/evaluation/evalService.ts)
- [worker/src/features/evaluation/evaluationHelpers.test.ts](worker/src/features/evaluation/evaluationHelpers.test.ts)
- [worker/src/features/evaluation/executeLLMAsJudgeEvaluation.test.ts](worker/src/features/evaluation/executeLLMAsJudgeEvaluation.test.ts)
- [worker/src/features/evaluation/observationEval/__tests__/observationEval.e2e.test.ts](worker/src/features/evaluation/observationEval/__tests__/observationEval.e2e.test.ts)
- [worker/src/features/evaluation/observationEval/__tests__/observationEvalProcessor.test.ts](worker/src/features/evaluation/observationEval/__tests__/observationEvalProcessor.test.ts)
- [worker/src/features/evaluation/observationEval/observationEvalProcessor.ts](worker/src/features/evaluation/observationEval/observationEvalProcessor.ts)
- [worker/src/queues/__tests__/experimentQueueProcessor.test.ts](worker/src/queues/__tests__/experimentQueueProcessor.test.ts)
- [worker/src/queues/__tests__/llmAsJudgeExecutionQueueProcessor.test.ts](worker/src/queues/__tests__/llmAsJudgeExecutionQueueProcessor.test.ts)
- [worker/src/queues/evalQueue.ts](worker/src/queues/evalQueue.ts)
- [worker/src/services/exportVolumeMetric.ts](worker/src/services/exportVolumeMetric.ts)

</details>



## Purpose and Scope

Langfuse’s evaluation system connects evaluation configuration to asynchronous job creation and execution. This parent page maps the main workflow and code entry points; detailed configuration, execution, integrations, and human-review workflows are covered in the child pages. [worker/src/features/evaluation/evalService.ts:102-114]()

Sources: [worker/src/features/evaluation/evalService.ts:102-114]()

---

## System Overview

Evaluation jobs can be created from live trace events, dataset run-item upserts, or historical/manual requests. Queue processors route these sources to `createEvalJobs`; evaluation execution jobs are then handled by a processor that calls `evaluate`. [worker/src/features/evaluation/evalService.ts:102-114](), [worker/src/queues/evalQueue.ts:31-121](), [worker/src/queues/evalQueue.ts:124-183]()

**Diagram: Evaluation workflow mapped to code entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "Live trace"
        "Dataset run-item upsert"
        "Historical or manual request"
        "Evaluation execution"
    end

    subgraph "Code Entity Space"
        "evalJobTraceCreatorQueueProcessor"
        "evalJobDatasetCreatorQueueProcessor"
        "evalJobCreatorQueueProcessor"
        "createEvalJobs"
        "QueueName.EvaluationExecution"
        "evalJobExecutorQueueProcessorBuilder"
        "evaluate"
    end

    "Live trace" --> "evalJobTraceCreatorQueueProcessor"
    "Dataset run-item upsert" --> "evalJobDatasetCreatorQueueProcessor"
    "Historical or manual request" --> "evalJobCreatorQueueProcessor"
    "evalJobTraceCreatorQueueProcessor" --> "createEvalJobs"
    "evalJobDatasetCreatorQueueProcessor" --> "createEvalJobs"
    "evalJobCreatorQueueProcessor" --> "createEvalJobs"
    "createEvalJobs" --> "QueueName.EvaluationExecution"
    "QueueName.EvaluationExecution" --> "evalJobExecutorQueueProcessorBuilder"
    "evalJobExecutorQueueProcessorBuilder" --> "evaluate"
```

Sources: [worker/src/queues/evalQueue.ts:31-121](), [worker/src/queues/evalQueue.ts:124-183](), [worker/src/features/evaluation/evalService.ts:102-114]()

---

## Data Models: Legacy v1 and Evaluators v2

The codebase includes the legacy `JobConfiguration` model and the newer `Evaluator` and `EvaluationRule` entities. Evaluation tests create a `JobConfiguration`, then construct a corresponding `Evaluator` version and `EvaluationRule` assignment, demonstrating the relationship between the models. [worker/src/__tests__/evalService.test.ts:73-127]()

For the model details and migration relationship, see [Evaluation Overview](#10.1) and [Job Configuration](#10.2).

Sources: [worker/src/__tests__/evalService.test.ts:73-127]()

---

## Job Configuration and Creation Pipeline

`createEvalJobs` is the common job-creation entry point for live trace events, dataset run-item upserts, and historical batch data. Its documented inputs include an event, job timestamp, and optional enforced time scope; the queue processors apply the `NEW` scope for live trace and dataset events. [worker/src/features/evaluation/evalService.ts:102-114](), [worker/src/queues/evalQueue.ts:31-61]()

**Diagram: Trigger handling and job dispatch**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        "New trace"
        "New dataset run item"
        "Historical evaluation request"
        "Matching evaluation configuration"
        "Queued execution"
    end

    subgraph "Code Entity Space"
        "TraceQueue"
        "DatasetRunItemUpsert"
        "CreateEvalQueue"
        "createEvalJobs"
        "QueueName.EvaluationExecution"
    end

    "New trace" --> "TraceQueue"
    "New dataset run item" --> "DatasetRunItemUpsert"
    "Historical evaluation request" --> "CreateEvalQueue"
    "TraceQueue" --> "createEvalJobs"
    "DatasetRunItemUpsert" --> "createEvalJobs"
    "CreateEvalQueue" --> "createEvalJobs"
    "createEvalJobs" --> "Matching evaluation configuration"
    "Matching evaluation configuration" --> "Queued execution"
    "Queued execution" --> "QueueName.EvaluationExecution"
```

Sources: [worker/src/features/evaluation/evalService.ts:102-114](), [worker/src/queues/evalQueue.ts:31-121]()

For configuration fields and rule behavior, see [Job Configuration](#10.2). For filtering, deduplication, caching, and dispatch details, see [Job Creation Pipeline](#10.3).

Sources: [worker/src/features/evaluation/evalService.ts:102-114](), [worker/src/queues/evalQueue.ts:31-121]()

---

## Job Execution and Scoring

The evaluation execution processor calls `evaluate` with the queued event. The evaluation service imports execution helpers such as `executeLlmEvaluator` and `completeEvalExecution`; the queue processor also classifies evaluator LLM errors and handles failures. [worker/src/queues/evalQueue.ts:124-185](), [worker/src/features/evaluation/evalService.ts:33-41](), [worker/src/features/evaluation/evalService.ts:75-83]()

The `evaluate` function orchestrates the evaluation process, which includes fetching job execution details, resolving the evaluation configuration and template, downloading observation data from S3, extracting variables, and executing the appropriate evaluator (LLM-as-a-Judge, Code-based, or Decision Model). [worker/src/features/evaluation/observationEval/observationEvalProcessor.ts:108-154]() It uses an `EvalExecutionDeps` interface to abstract external dependencies like database updates, S3 uploads, queueing score ingestion, and LLM calls, enabling easier testing and dependency injection. [worker/src/features/evaluation/evalExecutionDeps.ts:142-163]()

**Diagram: Evaluation Execution Dependencies**

```mermaid
graph TD
    A[evaluate] --> B{EvalExecutionDeps}
    B --> C[updateJobExecution]
    B --> D[uploadScore]
    B --> E[enqueueScoreIngestion]
    B --> F[callLLM]
    B --> G[fetchModelConfig]
    B --> H[callDecisionModel]
    B --> I[writeInternalTrace]

    C -- "Prisma.jobExecution.update" --> J[Prisma DB]
    D -- "S3.uploadJson" --> K[S3 Storage]
    E -- "IngestionQueue.add" --> L[Ingestion Queue]
    F -- "generateLlmEvaluatorOutput" --> M[LLM Provider]
    G -- "Prisma.llmApiKey.findUnique" --> J
    H -- "createDecisionModelClient" --> M
    I -- "writeInternalTraceViaOtelIngestion" --> L

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#ccf,stroke:#333,stroke-width:1px
    style I fill:#ccf,stroke:#333,stroke-width:1px
    style J fill:#e0e0e0,stroke:#333,stroke-width:1px
    style K fill:#e0e0e0,stroke:#333,stroke-width:1px
    style L fill:#e0e0e0,stroke:#333,stroke-width:1px
    style M fill:#e0e0e0,stroke:#333,stroke-width:1px
```

Sources: [worker/src/queues/evalQueue.ts:124-185](), [worker/src/features/evaluation/evalService.ts:33-41](), [worker/src/features/evaluation/evalService.ts:75-83](), [worker/src/features/evaluation/observationEval/observationEvalProcessor.ts:108-154](), [worker/src/features/evaluation/evalExecutionDeps.ts:142-163]()

For lifecycle, variable extraction, prompt compilation, scoring, and error handling, see [Job Execution](#10.4). For model-provider integration and execution tracing, see [LLM Integration](#10.5).

Sources: [worker/src/queues/evalQueue.ts:124-185](), [worker/src/features/evaluation/evalService.ts:33-41](), [worker/src/features/evaluation/evalService.ts:75-83]()

---

## Queue Architecture and Error Handling

The queue processors cover trace-triggered creation, dataset-run-item creation, historical/manual creation, and execution. The execution processor can redirect selected projects to a secondary queue; it also classifies failures before propagating them. Dataset-run-item creation has a specific retry path for observation-not-found errors. [worker/src/queues/evalQueue.ts:31-101](), [worker/src/queues/evalQueue.ts:124-185]()

The `evalJobExecutorQueueProcessorBuilder` function creates a BullMQ processor for evaluation execution jobs. It includes logic to redirect jobs for specific projects to a secondary queue if enabled, and handles various error types. LLM-related errors are classified using `classifyEvaluatorLlmError` to determine if they are retryable or should lead to blocking the evaluator. [worker/src/queues/evalQueue.ts:124-198]()

For queue lifecycle, retry policies, and detailed failure behavior, see [Job Creation Pipeline](#10.3) and [Job Execution](#10.4).

Sources: [worker/src/queues/evalQueue.ts:31-101](), [worker/src/queues/evalQueue.ts:124-185](), [worker/src/queues/evalQueue.ts:124-198]()

---

## Annotation Queues and Human Review

Batch-action processing includes operations that add traces, sessions, or observations to annotation queues. This provides a human-review workflow alongside automated evaluation. [worker/src/features/batchAction/handleBatchActionJob.ts:115-133]()

For queue items, statuses, assignments, and review workflows, see [Annotation Queues](#10.6).

Sources: [worker/src/features/batchAction/handleBatchActionJob.ts:115-133]()

---

## Child Pages

- [Evaluation Overview](#10.1) — Workflow, data models, and the relationship between legacy v1 and Evaluators v2.
- [Job Configuration](#10.2) — `JobConfiguration`, filters, sampling, mappings, targets, time scopes, templates, and Evaluators v2 rules.
- [Job Creation Pipeline](#10.3) — `createEvalJobs`, matching, deduplication, caching, and dispatch.
- [Job Execution](#10.4) — Execution lifecycle, data extraction, prompt compilation, scoring, and error handling.
- [LLM Integration](#10.5) — LLM invocation abstractions, provider integration, structured output, and tracing.
- [Annotation Queues](#10.6) — Queue entities, statuses, assignments, and human-in-the-loop workflows.
- [LLM API Key Management](#10.7) — LLM credential storage, provider adapters, encryption, and playground integration.
- [LLM Playground](#10.8) — Playground interface and model-testing workflows.

Sources: [worker/src/features/evaluation/evalService.ts:102-114](), [worker/src/queues/evalQueue.ts:31-183](), [worker/src/features/batchAction/handleBatchActionJob.ts:115-133]()

---

