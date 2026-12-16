<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 16 Topics (Conversation Clustering) · fetched 2026-11-13 -->

# Topics (Conversation Clustering)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/src/server/evals/classifyEvaluatorLlmError.ts](packages/shared/src/server/evals/classifyEvaluatorLlmError.ts)
- [packages/shared/src/server/llm/ai-sdk/telemetry.test.ts](packages/shared/src/server/llm/ai-sdk/telemetry.test.ts)
- [packages/shared/src/server/llm/nativeErrors.test.ts](packages/shared/src/server/llm/nativeErrors.test.ts)
- [packages/shared/src/server/topics/embeddings.ts](packages/shared/src/server/topics/embeddings.ts)
- [packages/shared/src/server/topics/text.test.ts](packages/shared/src/server/topics/text.test.ts)
- [packages/shared/src/server/topics/text.ts](packages/shared/src/server/topics/text.ts)
- [worker/src/features/topics/README.md](worker/src/features/topics/README.md)
- [worker/src/features/topics/models.test.ts](worker/src/features/topics/models.test.ts)
- [worker/src/features/topics/models.ts](worker/src/features/topics/models.ts)
- [worker/src/features/topics/processTopicsExecution.test.ts](worker/src/features/topics/processTopicsExecution.test.ts)
- [worker/src/features/topics/processTopicsExecution.ts](worker/src/features/topics/processTopicsExecution.ts)
- [worker/src/features/topics/provider-error.ts](worker/src/features/topics/provider-error.ts)
- [worker/src/features/topics/summarizeAssembledTrace.test.ts](worker/src/features/topics/summarizeAssembledTrace.test.ts)
- [worker/src/features/topics/summarizeAssembledTrace.ts](worker/src/features/topics/summarizeAssembledTrace.ts)

</details>



## Purpose and scope

Topics is a proof-of-concept workspace for turning v4 trace data into facet-based summaries and topic results. This parent page outlines how the feature connects its web workspace, access controls, execution API, and storage layer; detailed implementation belongs in the child pages below. [web/src/features/topics/TopicsPage.tsx:114-159]()

**Sources:** [web/src/features/topics/TopicsPage.tsx:114-159]()

## Feature gating and configuration

Topics visibility is gated at both the UI and API layers. The page checks `useCanViewTopics` before rendering the workspace, while the router applies `canViewTopics` and requires `topics:CUD` scope for write procedures. [web/src/features/topics/TopicsPage.tsx:85-90](), [web/src/features/topics/TopicsPage.tsx:100]()

The feature is enabled by setting `LANGFUSE_TOPICS_ENABLED=true` in the environment variables and specifying the `NEXT_PUBLIC_LANGFUSE_CLOUD_REGION`. Additionally, access to Topics for specific projects is controlled by `LANGFUSE_TOPICS_ENABLED_PROJECT_IDS`. An empty allowlist disables Topics access for all projects. [worker/src/features/topics/README.md:16-18]()

Model configuration, facets, rules, and automatic-processing state are surfaced through the workspace setup flow. The UI also distinguishes setup, model-configuration, and paused states. For detailed workspace behavior and gating, see [Topics UI](#16.3). [web/src/features/topics/TopicsPage.tsx:109-125](), [web/src/features/topics/TopicModelSettings.tsx:61-65](), [web/src/features/topics/useAutomaticProcessing.tsx:43-57]()

**Sources:** [web/src/features/topics/TopicsPage.tsx:85-90](), [web/src/features/topics/TopicsPage.tsx:100](), [worker/src/features/topics/README.md:16-18](), [web/src/features/topics/TopicsPage.tsx:109-125](), [web/src/features/topics/TopicModelSettings.tsx:61-65](), [web/src/features/topics/useAutomaticProcessing.tsx:43-57]()

## Sub-topics and architecture overview

The Topics implementation has three connected areas: worker-side processing, shared storage and configuration, and the web workspace. The worker pipeline produces summaries and clustering results; the storage layer makes facet summaries, definitions, and assignments available to the application; and the UI lets users configure and inspect results. For implementation details, see [Topics Pipeline & Worker](#16.1), [Topics Data Model & Storage](#16.2), and [Topics UI](#16.3). [web/src/features/topics/TopicsPage.tsx:131-159]()

**Sources:** [web/src/features/topics/TopicsPage.tsx:131-159]()

### Topics Pipeline & Worker

The worker-side child page covers selecting traces, processing facet summaries and embeddings, clustering, and tracking execution progress. The API exposes topic execution operations and queue-state checks; see [Topics Pipeline & Worker](#16.1) for the processing path and worker details. The main entry points for worker processing include `processTopicsExecution.ts` for manual processing and topic updates, `summarizeAssembledTrace.ts` for shared facet extraction, and `topicsAutomation.ts` for online assignment and first-map discovery. [worker/src/features/topics/README.md:6-9]()

**Sources:** [worker/src/features/topics/README.md:6-9]()

### Topics Data Model & Storage

The storage child page covers how Topics results and configuration are persisted. The shared ClickHouse module provides operations for writing summaries and assignments and for reading topic definitions; see [Topics Data Model & Storage](#16.2) for schema and storage details.

**Sources:**

### Topics UI

`TopicsPage` loads project facets, checks write access, and composes the workspace with setup and current-topic components. The UI child page covers facet configuration, execution history, result views, and trace inspection; see [Topics UI](#16.3). [web/src/features/topics/TopicsPage.tsx:99-125]()

**Sources:** [web/src/features/topics/TopicsPage.tsx:99-125]()

## Natural Language to Code Entity Space

The diagram maps user-facing concepts to identifiers visible in the codebase. It shows the workspace and router as the application entry points, and the shared ClickHouse module as the storage-facing entity. [web/src/features/topics/TopicsPage.tsx:99-125]()

**Diagram: Topics concepts and code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept["Facet setup"]
        Results["Topic results"]
        Access["Project access"]
        Persistence["Stored summaries and assignments"]
        WorkerProcessing["Worker-side processing"]
    end

    subgraph "Code Entity Space"
        Page["TopicsPage.tsx"]
        Router["api.topics (tRPC)"]
        Gate["useCanViewTopics"]
        WriteScope["useHasProjectAccess(topics:CUD)"]
        Storage["ClickHouse"]
        WriteSummaries["topic_facet_summaries table"]
        WriteAssignments["topic_assignments table"]
        ReadDefinitions["topics table"]
        ProcessExecution["processTopicsExecution.ts"]
        SummarizeTrace["summarizeAssembledTrace.ts"]
        TopicsAutomation["topicsAutomation.ts"]
    end

    Concept --> Page
    Results --> Page
    Access --> Page
    Page --> Router
    Router --> Gate
    Router --> WriteScope
    Router --> Storage
    Storage --> WriteSummaries
    Storage --> WriteAssignments
    Storage --> ReadDefinitions
    WorkerProcessing --> ProcessExecution
    WorkerProcessing --> SummarizeTrace
    WorkerProcessing --> TopicsAutomation
    ProcessExecution --> Storage
    SummarizeTrace --> Storage
    TopicsAutomation --> Storage
```

**Sources:** [web/src/features/topics/TopicsPage.tsx:99-125](), [worker/src/features/topics/README.md:6-9]()

## Topics workspace and storage path

This overview connects UI concepts to the code entities that expose and persist them. The router checks feature access and provides topic operations; the shared storage module writes summary and assignment rows and reads definitions. The worker processing internals are covered in [Topics Pipeline & Worker](#16.1). [web/src/features/topics/TopicsPage.tsx:99-125]()

**Diagram: Workspace, access, and persisted result entities**

```mermaid
graph TD
    Workspace["TopicsPage.tsx"]
    Facets["api.topics.facets.useQuery"]
    AccessHook["useCanViewTopics"]
    Router["api.topics (tRPC)"]
    ProjectGate["canViewTopics (server-side)"]
    WriteAccess["topics:CUD (server-side)"]
    Storage["ClickHouse"]
    Summaries["topic_facet_summaries"]
    Assignments["topic_assignments"]
    Definitions["topics"]
    WorkerProcess["worker/src/features/topics/processTopicsExecution.ts"]
    WorkerSummarize["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerModels["worker/src/features/topics/models.ts"]
    SharedText["packages/shared/src/server/topics/text.ts"]
    SharedEmbeddings["packages/shared/src/server/topics/embeddings.ts"]
    ProviderError["worker/src/features/topics/provider-error.ts"]

    Workspace --> AccessHook
    AccessHook --> ProjectGate
    Workspace --> Facets
    Facets --> Router
    Router --> ProjectGate
    Router --> WriteAccess
    Router --> Storage
    Storage --> Summaries
    Storage --> Assignments
    Storage --> Definitions

    WorkerProcess -- "Calls LLM via" --> WorkerModels
    WorkerSummarize -- "Calls LLM via" --> WorkerModels
    WorkerModels -- "Generates text" --> SharedText
    WorkerModels -- "Generates embeddings" --> SharedEmbeddings
    SharedText -- "Handles errors" --> ProviderError
    SharedEmbeddings -- "Handles errors" --> ProviderError
    ProviderError -- "Classifies LLM errors" --> classifyEvaluatorLlmError["packages/shared/src/server/evals/classifyEvaluatorLlmError.ts"]
    WorkerProcess -- "Summarizes traces" --> WorkerSummarize
    WorkerProcess -- "Stages summaries" --> stageTopicSummary["@langfuse/shared/topics/server:stageTopicSummary"]
    WorkerProcess -- "Enqueues embeddings" --> enqueueTopicEmbeddingBatch["@langfuse/shared/topics/server:enqueueTopicEmbeddingBatch"]
    WorkerProcess -- "Reads staged summaries" --> readStagedTopicSummaries["@langfuse/shared/topics/server:readStagedTopicSummaries"]
    WorkerProcess -- "Writes execution state" --> writeTopicExecution["@langfuse/shared/topics/server:writeTopicExecution"]
    WorkerProcess -- "Reads execution state" --> readTopicExecutionSummary["@langfuse/shared/topics/server:readTopicExecutionSummary"]
    WorkerProcess -- "Loads transcripts" --> loadTopicTranscript["@langfuse/shared/topics/server:loadTopicTranscript"]
    WorkerProcess -- "Gets topic models" --> getTopicsModels["@langfuse/shared/topics/server:getTopicsModels"]
    WorkerProcess -- "Gets facet versions" --> getTopicFacetVersion["@langfuse/shared/topics/server:getTopicFacetVersion"]
    WorkerProcess -- "Lists facets" --> listTopicFacets["@langfuse/shared/topics/server:listTopicFacets"]
    WorkerProcess -- "Gets clustering summaries" --> getTopicClusteringSummaries["@langfuse/shared/topics/server:getTopicClusteringSummaries"]
    WorkerProcess -- "Saves topic run" --> saveTopicRun["@langfuse/shared/topics/server:saveTopicRun"]
    WorkerProcess -- "Gets topic run" --> getTopicRun["@langfuse/shared/topics/server:getTopicRun"]
    WorkerProcess -- "Gets published topic run" --> getPublishedTopicRun["@langfuse/shared/topics/server:getPublishedTopicRun"]
    WorkerProcess -- "Reads topic map assignments" --> readTopicMapAssignments["@langfuse/shared/topics/server:readTopicMapAssignments"]
    WorkerProcess -- "Creates topic run" --> createTopicRun["@langfuse/shared/topics/server:createTopicRun"]
    WorkerProcess -- "Reads topic run trace IDs" --> readTopicRunTraceIds["@langfuse/shared/topics/server:readTopicRunTraceIds"]
    WorkerProcess -- "Writes topic assignments" --> writeTopicAssignments["@langfuse/shared/topics/server:writeTopicAssignments"]
    WorkerProcess -- "Reads topic assignments" --> readTopicAssignments["@langfuse/shared/topics/server:readTopicAssignments"]
    WorkerProcess -- "Lists topic summaries" --> listTopicSummaries["@langfuse/shared/topics/server:listTopicSummaries"]
    WorkerProcess -- "Deletes staged summary" --> deleteStagedTopicSummary["@langfuse/shared/topics/server:deleteStagedTopicSummary"]
    WorkerProcess -- "Reads staged summary" --> readStagedTopicSummary["@langfuse/shared/topics/server:readStagedTopicSummary"]
    WorkerProcess -- "Names topic group" --> nameTopicGroup["worker/src/features/topics/models.ts"]
    WorkerProcess -- "Prepares topic naming group" --> prepareTopicNamingGroup["worker/src/features/topics/models.ts"]
    WorkerProcess -- "Classifies topic" --> classifyTopic["worker/src/features/topics/classifier.ts"]
    WorkerProcess -- "Builds topic prototypes" --> buildTopicPrototypes["worker/src/features/topics/classifier.ts"]
    WorkerProcess -- "Builds naming evidence" --> buildNamingEvidence["worker/src/features/topics/classifier.ts"]
    WorkerProcess -- "Retains populated topics" --> retainPopulatedTopics["worker/src/features/topics/classifier.ts"]
    WorkerProcess -- "Hashes topic" --> topicHash["worker/src/features/topics/classifier.ts"]
    WorkerProcess -- "Runs topic clustering" --> runTopicClustering["worker/src/features/topics/numeric.ts"]
    WorkerProcess -- "Matches topic continuity" --> matchTopicContinuity["worker/src/features/topics/continuity.ts"]
    WorkerProcess -- "Creates event loop yielder" --> createEventLoopYielder["worker/src/features/topics/event-loop.ts"]
    WorkerProcess -- "Records metrics" --> TopicMetrics["worker/src/features/topics/metrics.ts"]
    WorkerProcess -- "Splits model usage" --> splitTopicModelUsage["worker/src/features/topics/summaryResult.ts"]
    WorkerProcess -- "Pauses for rejected connection" --> pauseForRejectedConnection["worker/src/features/topics/provider-error.ts"]
    WorkerProcess -- "Checks rejected connection" --> isRejectedConnection["worker/src/features/topics/provider-error.ts"]
    WorkerProcess -- "Handles provider error" --> topicProviderError["worker/src/features/topics/provider-error.ts"]
    WorkerProcess -- "Summarizes trace facets" --> summarizeTraceFacets["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Embeds topic summaries" --> embedTopicSummaries["worker/src/features/topics/models.ts"]
    WorkerProcess -- "Base topic summary" --> baseTopicSummary["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Assembled transcript ID" --> ASSEMBLED_TRANSCRIPT_ID["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Topic input too large" --> TopicInputTooLarge["worker/src/features/topics/models.ts"]
    WorkerProcess -- "Topics provider unavailable" --> TopicsProviderUnavailable["worker/src/features/topics/provider-error.ts"]
    WorkerProcess -- "Topic embedding failure" --> TopicEmbeddingFailure["worker/src/features/topics/processTopicsExecution.ts"]
    WorkerProcess -- "Pending topic embeddings" --> PendingTopicEmbeddings["worker/src/features/topics/processTopicsExecution.ts"]
    WorkerProcess -- "Topic clustering settings" --> topicClusterSettings["worker/src/features/topics/numeric.ts"]
    WorkerProcess -- "Topic numeric version" --> TOPICS_NUMERIC_VERSION["worker/src/features/topics/numeric.ts"]
    WorkerProcess -- "Topic transcript version" --> TOPICS_TRANSCRIPT_VERSION["@langfuse/shared/topics/server:TOPICS_TRANSCRIPT_VERSION"]
    WorkerProcess -- "Topic embedding expired error" --> TOPIC_EMBEDDING_EXPIRED_ERROR["@langfuse/shared/topics/server:TOPIC_EMBEDDING_EXPIRED_ERROR"]
    WorkerProcess -- "Topic time range schema" --> topicTimeRangeSchema["@langfuse/shared/topics:topicTimeRangeSchema"]
    WorkerProcess -- "Same topic geometry" --> sameTopicGeometry["@langfuse/shared/topics:sameTopicGeometry"]
    WorkerProcess -- "Topic source key" --> topicSourceKey["@langfuse/shared/topics:topicSourceKey"]
    WorkerProcess -- "Topic execution input schema" --> topicExecutionInputSchema["@langfuse/shared/topics:topicExecutionInputSchema"]
    WorkerProcess -- "Topic processing config schema" --> topicProcessingConfigSchema["@langfuse/shared/topics:topicProcessingConfigSchema"]
    WorkerProcess -- "Topic embedding config schema" --> topicEmbeddingConfigSchema["@langfuse/shared/topics:topicEmbeddingConfigSchema"]
    WorkerProcess -- "Topic model slot details" --> TOPICS_MODEL_SLOT_DETAILS["@langfuse/shared/topics:TOPICS_MODEL_SLOT_DETAILS"]
    WorkerProcess -- "Topic text response metadata" --> getTopicTextResponseMetadata["@langfuse/shared/topics/server:getTopicTextResponseMetadata"]
    WorkerProcess -- "Topic messages" --> topicMessages["@langfuse/shared/topics/server:topicMessages"]
    WorkerProcess -- "Topic prompt part" --> TopicPromptPart["@langfuse/shared/topics/server:TopicPromptPart"]
    WorkerProcess -- "Topic model" --> TopicsModel["@langfuse/shared/topics/server:TopicsModel"]
    WorkerProcess -- "Topic models" --> TopicsModels["@langfuse/shared/topics/server:TopicsModels"]
    WorkerProcess -- "Topic model usage" --> TopicModelUsage["worker/src/features/topics/summaryResult.ts"]
    WorkerProcess -- "Topic provider error details" --> TopicProviderErrorDetails["worker/src/features/topics/provider-error.ts"]
    WorkerProcess -- "Topic provider error reason" --> TopicsProviderErrorReason["worker/src/features/topics/provider-error.ts"]
    WorkerProcess -- "Topic model slot name" --> TopicsModelSlotName["@langfuse/shared/topics:TopicsModelSlotName"]
    WorkerProcess -- "Topic execution" --> TopicExecution["@langfuse/shared/topics:TopicExecution"]
    WorkerProcess -- "Topic facet version" --> TopicFacetVersion["@langfuse/shared/topics:TopicFacetVersion"]
    WorkerProcess -- "Topic summary" --> TopicSummary["@langfuse/shared/topics:TopicSummary"]
    WorkerProcess -- "Topic run" --> TopicRun["@langfuse/shared/topics:TopicRun"]
    WorkerProcess -- "Topic facet progress" --> TopicFacetProgress["@langfuse/shared/topics:TopicFacetProgress"]
    WorkerProcess -- "Topic definition" --> TopicDefinition["@langfuse/shared/topics:TopicDefinition"]
    WorkerProcess -- "Topic process batch state" --> TopicProcessBatchState["@langfuse/shared/topics:TopicProcessBatchState"]
    WorkerProcess -- "Topic time range" --> TopicTimeRange["@langfuse/shared/topics:TopicTimeRange"]
    WorkerProcess -- "Topic embedding ref" --> TopicEmbeddingRef["@langfuse/shared/topics/server:TopicEmbeddingRef"]
    WorkerProcess -- "Topic embedding batch" --> TopicEmbeddingBatch["@langfuse/shared/topics/server:TopicEmbeddingBatch"]
    WorkerProcess -- "Topic facet ref" --> TopicFacetRef["@langfuse/shared/topics:TopicFacetRef"]
    WorkerProcess -- "Topic assignment" --> TopicAssignment["@langfuse/shared/topics:TopicAssignment"]
    WorkerProcess -- "Topic embedding config" --> TopicEmbeddingConfig["@langfuse/shared/topics:TopicEmbeddingConfig"]
    WorkerProcess -- "Trace facet" --> TraceFacet["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Facet output" --> FacetOutput["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "No usage" --> NO_USAGE["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Built-in facets" --> BUILT_IN_FACETS["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Trace facet result" --> TraceFacetResult["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Assembled trace input" --> AssembledTraceInput["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Topics failed stage" --> TopicsFailedStage["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Assembled trace result" --> AssembledTraceResult["worker/src/features/topics/summarizeAssembledTrace.ts"]
    WorkerProcess -- "Merge topic model usage" --> mergeTopicModelUsage["worker/src/features/topics/summaryResult.ts"]
    WorkerProcess -- "Topic summary output error" --> topicSummaryOutputError["worker/src/features/topics/summaryResult.ts"]
    WorkerProcess -- "Prepare assembled topic transcript" --> prepareAssembledTopicTranscript["worker/src/features/topics/assembledTranscript.ts"]
    WorkerProcess -- "LLM adapter" --> LLMAdapter["@langfuse/shared/src/server/llm/types.ts"]
    WorkerProcess -- "Trace sink params" --> TraceSinkParams["@langfuse/shared/src/server/llm/types.ts"]
    WorkerProcess -- "LLM info" --> getLLMErrorInfo["packages/shared/src/server/llm/errors.ts"]
    WorkerProcess -- "LLM validation error" --> LLMValidationError["packages/shared/src/server/llm/errors.ts"]
    WorkerProcess -- "LLM validation error code" --> LLMValidationErrorCode["packages/shared/src/server/llm/errors.ts"]
    WorkerProcess -- "Evaluator block reason" --> EvaluatorBlockReason["@prisma/client:EvaluatorBlockReason"]
    WorkerProcess -- "Evaluator LLM error classification" --> EvaluatorLlmErrorClassification["packages/shared/src/server/evals/classifyEvaluatorLlmError.ts"]
    WorkerProcess -- "API call error" --> APICallError["ai:APICallError"]
    WorkerProcess -- "No output generated error" --> NoOutputGeneratedError["ai:NoOutputGeneratedError"]
    WorkerProcess -- "Retry error" --> RetryError["ai:RetryError"]
    WorkerProcess -- "Output" --> Output["ai:Output"]
    WorkerProcess -- "Type validation error" --> TypeValidationError["ai:TypeValidationError"]
    WorkerProcess -- "Language model usage" --> LanguageModelUsage["ai:LanguageModelUsage"]
    WorkerProcess -- "Step result" --> StepResult["ai:StepResult"]
    WorkerProcess -- "Tool set" --> ToolSet["ai:ToolSet"]
    WorkerProcess -- "Generate LLM text" --> generateLLMText["packages/shared/src/server/llm/llmText.ts"]
    WorkerProcess -- "Parse outbound URL" --> parseOutboundUrl["packages/shared/src/server/outbound-url/validation.ts"]
    WorkerProcess -- "Write internal trace via Otel ingestion" --> writeInternalTraceViaOtelIngestion["packages/shared/src/server/otel/internalTraceOtelWriter.ts"]
    WorkerProcess -- "Resource span" --> ResourceSpan["packages/shared/src/server/otel/OtelIngestionProcessor.ts"]
    WorkerProcess -- "Otel ingestion processor" --> OtelIngestionProcessor["packages/shared/src/server/otel/OtelIngestionProcessor.ts"]
    WorkerProcess -- "Bedrock config schema" --> BedrockConfigSchema["packages/shared/src/interfaces/customLLMProviderConfigSchemas.ts"]
    WorkerProcess -- "Assert valid Bedrock region" --> assertValidBedrockRegion["packages/shared/src/server/llm/ai-sdk/providers/bedrock.ts"]
    WorkerProcess -- "Can use Bedrock default credentials" --> canUseBedrockDefaultCredentials["packages/shared/src/server/llm/ai-sdk/providers/bedrock.ts"]
    WorkerProcess -- "Resolve Bedrock provider auth" --> resolveBedrockProviderAuth["packages/shared/src/server/llm/ai-sdk/providers/bedrock.ts"]
    WorkerProcess -- "Is OpenRouter endpoint" --> isOpenRouterEndpoint["packages/shared/src/server/llm/ai-sdk/providers/openai.ts"]
    WorkerProcess -- "Is plain object" --> isPlainObject["packages/shared/src/server/llm/ai-sdk/providers/utils.ts"]
    WorkerProcess -- "Encrypt" --> encrypt["packages/shared/src/encryption.ts"]
    WorkerProcess -- "Decrypt" --> decrypt["packages/shared/src/encryption.ts"]
    WorkerProcess -- "Env" --> env["@langfuse/shared/src/env.ts"]
    WorkerProcess -- "Prisma" --> prisma["@langfuse/shared/src/db.ts"]
    WorkerProcess -- "Get encoding" --> get_encoding["tiktoken:get_encoding"]
    WorkerProcess -- "Create hash" --> createHash["node:crypto:createHash"]
    WorkerProcess -- "Calculate model usage costs" --> calculateModelUsageCosts["@langfuse/shared/src/server:calculateModelUsageCosts"]
    WorkerProcess -- "Find model" --> findModel["@langfuse/shared/src/server:findModel"]
    WorkerProcess -- "Logger" --> logger["@langfuse/shared/src/server:logger"]
    WorkerProcess -- "Get Langfuse AI trace sink params" --> getLangfuseAITraceSinkParams["@langfuse/shared/src/server:getLangfuseAITraceSinkParams"]
    WorkerProcess -- "Instrument async" --> instrumentAsync["@langfuse/shared/src/server:instrumentAsync"]
    WorkerProcess -- "Langfuse internal trace environment" --> LangfuseInternalTraceEnvironment["@langfuse/shared/src/server:LangfuseInternalTraceEnvironment"]
    WorkerProcess -- "Record topic model call" --> recordTopicModelCall["worker/src/features/topics/metrics.ts"]
    WorkerProcess -- "Record topic token usage" --> recordTopicTokenUsage["worker/src/features/topics/metrics.ts"]
    WorkerProcess -- "LLM request egress bytes" --> llmRequestEgressBytes["worker/src/services/exportVolumeMetric.ts"]
    WorkerProcess -- "Record export volume" --> recordExportVolume["worker/src/services/exportVolumeMetric.ts"]
    WorkerProcess -- "Record distribution" --> recordDistribution["@langfuse/shared/src/server:recordDistribution"]
    WorkerProcess -- "Record increment" --> recordIncrement["@langfuse/shared/src/server:recordIncrement"]
    WorkerProcess -- "Is internal eval environment" --> isInternalEvalEnvironment["@langfuse/shared/src/server:isInternalEvalEnvironment"]
    WorkerProcess -- "Context with Langfuse props" --> contextWithLangfuseProps["@langfuse/shared/src/server:contextWithLangfuseProps"]
    WorkerProcess -- "Get current span" --> getCurrentSpan["@langfuse/shared/src/server:getCurrentSpan"]
    WorkerProcess -- "Trace exception" --> traceException["@langfuse/shared/src/server:traceException"]
    WorkerProcess -- "Assemble transcript" --> assembleTranscript["@langfuse/shared/src/server:assembleTranscript"]
    WorkerProcess -- "Default topic facets" --> DEFAULT_TOPIC_FACETS["@langfuse/shared/topics:DEFAULT_TOPIC_FACETS"]
    WorkerProcess -- "Zod" --> z["zod:z"]
    WorkerProcess -- "P-limit" --> pLimit["p-limit:p-limit"]
    WorkerProcess -- "Otel context" --> otelContext["@opentelemetry/api:context"]
    WorkerProcess -- "Set immediate" --> yieldToEventLoop["node:timers/promises:setImmediate"]
    WorkerProcess -- "Decimal" --> Decimal["decimal.js:Decimal"]
    WorkerProcess -- "Sha256" --> Sha256["@aws-crypto/sha256-js:Sha256"]
    WorkerProcess -- "SignatureV4" --> SignatureV4["@smithy/signature-v4:SignatureV4"]
```

**Sources:** [web/src/features/topics/TopicsPage.tsx:99-125](), [worker/src/features/topics/processTopicsExecution.ts:1-80](), [worker/src/features/topics/summarizeAssembledTrace.ts:1-76](), [worker/src/features/topics/models.ts:1-89](), [packages/shared/src/server/topics/text.ts:1-123](), [packages/shared/src/server/topics/embeddings.ts](), [worker/src/features/topics/provider-error.ts:1-181](), [packages/shared/src/server/evals/classifyEvaluatorLlmError.ts:1-183]()

---

