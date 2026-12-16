<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 12 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/references/advanced-patterns.md](.agents/skills/adk-agent-builder/references/advanced-patterns.md)

</details>



## Purpose and Scope

This section covers advanced ADK features for production deployments, sophisticated agent workflows, and system extensibility. These capabilities enable distributed agent communication, persistent state management, observability, model failover, native voice and telephony, and performance optimization.

For foundational concepts, see [Core Concepts](#2.3), [Agent System](#3), and [Persistence and State](#8).

Sources: [CHANGELOG.md:8-9]()

---

## Advanced Features Architecture

**Advanced Features Architecture Bridge**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Remote["Remote Agent Transfer"]
        NL_ModelConsult["Consult Another Model"]
        NL_Voice["Voice & Telephony Session"]
        NL_Compaction["Context Window Reduction"]
        NL_ToolConfirm["Tool Confirmation in Workflows"]
        NL_SQLiteMemory["SQLite Memory Service"]
    end

    subgraph "Code_Entity_Space"
        RemoteA2aAgent["src/google/adk/agents/remote_a2a_agent.py<br/>RemoteA2aAgent"]
        ModelConsultTool["src/google/adk/tools/model_consult_tool.py<br/>ModelConsultTool"]
        LivekitRunner["src/google/adk/integrations/livekit/_livekit_runner.py<br/>LiveKitRunner"]
        CompactionConfig["src/google/adk/apps/compaction.py<br/>EventsCompactionConfig"]
        ToolNode["src/google/adk/workflow/nodes.py<br/>ToolNode"]
        SqliteMemoryService["src/google/adk/services/memory/sqlite.py<br/>SqliteMemoryService"]
    end

    NL_Remote --> RemoteA2aAgent
    NL_ModelConsult --> ModelConsultTool
    NL_Voice --> LivekitRunner
    NL_Compaction --> CompactionConfig
    NL_ToolConfirm --> ToolNode
    NL_SQLiteMemory --> SqliteMemoryService
```

Sources: [CHANGELOG.md:10-11](), [CHANGELOG.md:39](), [CHANGELOG.md:34](), [CHANGELOG.md:49](), [CHANGELOG.md:51]()

---

## Agent-to-Agent Protocol (A2A)

The Agent-to-Agent (A2A) protocol enables ADK agents to communicate with remote agents over HTTP using a standardized message format. `RemoteA2aAgent` acts as a client-side proxy that translates invocations into A2A requests [src/google/adk/agents/remote_a2a_agent.py:23-30](), while `A2aAgentExecutor` manages task execution and dispatching updates to event queues. Version shims [src/google/adk/a2a/_compat.py:15-21]() handle cross-SDK compatibility between `a2a-sdk` 0.3.x and 1.x, converters map events and parts [src/google/adk/a2a/converters/event_converter.py:77-86](), [src/google/adk/a2a/converters/part_converter.py:108-115](), and configuration classes manage request interceptors [src/google/adk/agents/remote_a2a_agent.py:30](). Structured logging utilities track A2A requests and responses [src/google/adk/a2a/logs/log_utils.py:15-16]().

For details, see [Agent-to-Agent Protocol (A2A)](#12.1).

Sources: [src/google/adk/agents/remote_a2a_agent.py:23-30](), [src/google/adk/a2a/_compat.py:15-21](), [src/google/adk/a2a/converters/event_converter.py:77-86](), [src/google/adk/a2a/converters/part_converter.py:108-115](), [src/google/adk/agents/remote_a2a_agent.py:30](), [src/google/adk/a2a/logs/log_utils.py:15-16]()

---

## Session Resumability

Resumability enables agents to pause execution during long-running tool calls or human-in-the-loop interactions and resume from saved checkpoints without losing conversational context. The `Runner` resolves invocation IDs from function responses and can continue paused tasks. The `InvocationContext` manages the `ResumabilityConfig`.

For details, see [Session Resumability](#12.2).

Sources: [src/google/adk/agents/invocation_context.py:33-33]()

---

## Session Rewind

Session rewind allows an application to undo past invocations, restoring session state, variables, and artifact versions to an earlier chronological point using `rewind_async`. Rewound invocations are isolated to prevent skewing event compaction histories. 

For details, see [Session Rewind](#12.3).

Sources: []

---

## Event Compaction

Event compaction manages context window limits during extended conversations by summarizing older message history once token or event count thresholds are exceeded. `LlmEventSummarizer` formats historical events and tool calls into prompts for summarization under `EventsCompactionConfig` [src/google/adk/apps/compaction.py:40-41](). The `_summarize_events_with_trace` function handles event summarization within a trace span [src/google/adk/apps/compaction.py:113-120]().

For details, see [Event Compaction](#12.4).

Sources: [src/google/adk/apps/compaction.py:40-41](), [src/google/adk/apps/compaction.py:113-120]()

---

## Database Schema Management

ADK provides versioned database migrations and schema checks for production persistence backends. `DatabaseSessionService` handles SQLAlchemy engine configurations, row-level locking, and secure unpickling rules for serialized state rows.

For details, see [Database Schema Management](#12.5).

Sources: []

---

## Concurrency and Performance

ADK supports high-throughput execution through asynchronous routines, thread pools for blocking functions, batch tool execution, and session-level locking. Deferred imports are utilized extensively to keep cold-start times minimal across optional integrations. The `tool_thread_pool_config` is honored for synchronous tools even outside live mode [CHANGELOG.md:39](). Platform-specific thread utilities are provided by `create_thread` [src/google/adk/platform/thread.py:1-1]().

For details, see [Concurrency and Performance](#12.6).

Sources: [CHANGELOG.md:39](), [src/google/adk/platform/thread.py:1-1]()

---

## Telemetry and Observability

ADK integrates with OpenTelemetry to track traces, spans, and gen_ai semantic conventions across node executions, tool calls, and LLM requests. Exporters support Google Cloud, Agent Engine, and local SQLite backends. Internal metadata is added for ADK events [CHANGELOG.md:38](), and spans can be marked if their response came from a callback [CHANGELOG.md:42](). Skill telemetry span attributes are fully supported [CHANGELOG.md:48](). The `tracer` object manages tracing operations [src/google/adk/telemetry/tracing.py:1-1]().

**Telemetry Mapping Bridge**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Invocation["Agent Invocation"]
        Compaction["Event Compaction"]
        ToolUse["Tool Execution"]
        EfficiencyMetrics["Evaluation Efficiency Metrics"]
    end

    subgraph "Code_Entity_Space"
        run_async["src/google/adk/runners.py<br/>Runner.run_async()"]
        compact_events["src/google/adk/apps/compaction.py<br/>_summarize_events_with_trace()"]
        tracer["src/google/adk/telemetry/tracing.py<br/>tracer"]
        AgentEvaluator["src/google/adk/eval/evaluator.py<br/>AgentEvaluator"]
    end

    Invocation --> run_async
    Compaction --> compact_events
    ToolUse --> tracer
    EfficiencyMetrics --> AgentEvaluator
```

Sources: [CHANGELOG.md:38](), [CHANGELOG.md:42](), [CHANGELOG.md:48](), [src/google/adk/telemetry/tracing.py:1-1](), [src/google/adk/apps/compaction.py:113-120]()

---

## BigQuery Analytics Plugin

The `BigQueryAgentAnalyticsPlugin` logs agent lifecycle events, tool metadata, and token usage metrics directly into BigQuery for analytics, auditing, and usage tracking. BigQuery tools support CMEK requirements [CHANGELOG.md:40]().

For details, see [BigQuery Analytics Plugin](#12.8).

Sources: [CHANGELOG.md:40]()

---

## Security, Guardrails and CORS

ADK secures web and API deployments via CORS controls, allowlists, DNS-rebinding protection, module blocklists for YAML agent loaders, credential redaction, and the Model Armor guardrail plugin. Optional security plugins like `ToolCallIntegrityPlugin` are supported [CHANGELOG.md:44]().

For details, see [Security, Guardrails and CORS](#12.9).

Sources: [CHANGELOG.md:44]()

---

## Code Execution

Model-generated code execution is supported through secure sandboxes including AgentEngine, GKE, Cloud Run sandboxes, containers, and Vertex AI execution environments.

For details, see [Code Execution](#12.10).

Sources: []

---

## Environment Simulation

Environment simulation tools test agents against simulated external environments and mock tool responses using `EnvironmentSimulationEngine`, supporting remote backends like Daytona, E2B, and VMaaS.

For details, see [Environment Simulation](#12.11).

Sources: []

---

## Integrations and Messaging

ADK connects to third-party messaging systems and infrastructure services, including Slack runners, Google Cloud Pub/Sub, Redis/Firestore services, Secret Managers, Agent Registries, and Skill Registries. The MCP SDK 2.x includes opt-in protocol connect paths [CHANGELOG.md:14](), and grounding metadata is propagated from MCP `_meta` [CHANGELOG.md:45]().

For details, see [Integrations and Messaging](#12.12).

Sources: [CHANGELOG.md:14](), [CHANGELOG.md:45]()

---

## Event-Driven Triggers

`trigger_routes.py` provides FastAPI endpoints (`/trigger/pubsub` and `/trigger/eventarc`) to handle event-driven agent triggers with built-in concurrency controls, retries, exponential backoff, and transient error identification.

For details, see [Event-Driven Triggers](#12.13).

Sources: []

---

## LiveKit Voice and Telephony

`google.adk.integrations.livekit` provides a LiveKit-based runner for native real-time voice and telephony agents. It handles audio-video modalities, WebRTC connections via `_rtc`, audio session transcripts, session resumption, and model callbacks for low-latency streaming interactions, defaulting pre-built avatars for VIDEO sessions [CHANGELOG.md:41]().

For details, see [LiveKit Voice and Telephony](#12.14).

Sources: [CHANGELOG.md:41]()

---

