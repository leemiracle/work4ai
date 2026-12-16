<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 8 Observability & Telemetry · fetched 2026-11-19 -->

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/log-feedback/route.ts](app/api/log-feedback/route.ts)
- [app/api/log-save/route.ts](app/api/log-save/route.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/langfuse.ts](lib/langfuse.ts)

</details>



## Overview

The observability system provides AI-specific tracing using Langfuse and OpenTelemetry. It captures token usage, model interactions, user feedback, and diagram export events. All telemetry is optional and fails gracefully when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are not configured [lib/langfuse.ts:9-11]().

**Key Components:**
- **OpenTelemetry instrumentation** via `instrumentation.ts` [instrumentation.ts:4-45]() with `NodeTracerProvider` [instrumentation.ts:38-43]().
- **Langfuse client wrapper** in `lib/langfuse.ts` [lib/langfuse.ts:8-22]() with helper functions for trace management.
- **AI SDK integration** through `getTelemetryConfig` configuration [lib/langfuse.ts:63-78]().
- **Event logging APIs** at `/api/log-feedback` [app/api/log-feedback/route.ts:12-117]() and `/api/log-save` [app/api/log-save/route.ts:11-76]().

For details on how tracing is implemented, see [Langfuse Integration](#8.1).
For details on user interaction tracking, see [Event Logging & Feedback](#8.2).

**Sources:** [lib/langfuse.ts:1-89](), [instrumentation.ts:1-45](), [app/api/log-feedback/route.ts:1-117](), [app/api/log-save/route.ts:1-76]()

---

## System Architecture

The telemetry system bridges the gap between the Next.js application layer and external observability platforms.

### Component Architecture

```mermaid
graph TB
    subgraph "instrumentation.ts"
        register["register()"]
        NodeTracerProvider["NodeTracerProvider"]
        LangfuseSpanProcessor["LangfuseSpanProcessor"]
        shouldExportSpan["shouldExportSpan()<br/>whitelist filter"]
    end
    
    subgraph "lib/langfuse.ts"
        getLangfuseClient["getLangfuseClient()"]
        isLangfuseEnabled["isLangfuseEnabled()"]
        setTraceInput["setTraceInput()"]
        setTraceOutput["setTraceOutput()"]
        getTelemetryConfig["getTelemetryConfig()"]
        wrapWithObserve["wrapWithObserve()"]
        langfuseClient["langfuseClient<br/>(singleton)"]
    end
    
    subgraph "app/api/chat/route.ts"
        POST["POST(req)"]
        streamText["streamText()"]
    end
    
    subgraph "Event APIs"
        LogFeedbackPOST["POST /api/log-feedback"]
        LogSavePOST["POST /api/log-save"]
    end
    
    subgraph "External Services"
        LangfuseAPI["Langfuse API / Cloud"]
    end
    
    register --> NodeTracerProvider
    NodeTracerProvider --> LangfuseSpanProcessor
    LangfuseSpanProcessor --> shouldExportSpan
    shouldExportSpan --> LangfuseAPI
    
    getLangfuseClient --> langfuseClient
    
    POST --> wrapWithObserve
    POST --> setTraceInput
    POST --> getTelemetryConfig
    getTelemetryConfig --> streamText
    streamText --> NodeTracerProvider
    
    LogFeedbackPOST --> getLangfuseClient
    LogFeedbackPOST --> LangfuseAPI
    
    LogSavePOST --> getLangfuseClient
    LogSavePOST --> LangfuseAPI
```

**Sources:** [lib/langfuse.ts:1-89](), [instrumentation.ts:1-45](), [app/api/log-feedback/route.ts:1-117](), [app/api/log-save/route.ts:1-76]()

---

## Configuration & Enablement

Telemetry is conditionally enabled based on environment variables. If `LANGFUSE_PUBLIC_KEY` or `LANGFUSE_SECRET_KEY` are missing, the system defaults to a no-op state.

**Runtime Check Logic** ([lib/langfuse.ts:25-29]()):
```typescript
export function isLangfuseEnabled(): boolean {
    return !!(
        process.env.LANGFUSE_PUBLIC_KEY && process.env.LANGFUSE_SECRET_KEY
    )
}
```

### Graceful Degradation
- **Instrumentation**: The `register()` function in `instrumentation.ts` [instrumentation.ts:15-21]() logs a warning and exits if keys are missing. It also attempts to apply admin settings to `process.env` before initialization [instrumentation.ts:6-13]().
- **Client Access**: `getLangfuseClient()` [lib/langfuse.ts:8-22]() returns `null`, preventing API calls.
- **Wrappers**: `wrapWithObserve()` [lib/langfuse.ts:81-89]() returns the original handler without modification if disabled.

**Sources:** [lib/langfuse.ts:8-29, 81-89](), [instrumentation.ts:4-21]()

---

## Trace Lifecycle Management

Traces represent a single logical interaction (e.g., a chat request). The lifecycle is managed through explicit start/end signals and automated SDK hooks.

### Trace Flow

```mermaid
sequenceDiagram
    participant API as "/api/chat"
    participant LF as "lib/langfuse.ts"
    participant SDK as "AI SDK (streamText)"
    participant OTEL as "OpenTelemetry / Langfuse"

    API->>LF: wrapWithObserve(handler)
    Note over LF: Creates parent "chat" span
    API->>LF: setTraceInput(input, sessionId)
    LF->>OTEL: updateActiveTrace (metadata)
    API->>LF: getTelemetryConfig()
    LF-->>API: telemetry configuration
    API->>SDK: streamText(..., experimental_telemetry)
    Note over SDK: Generates "ai.*" spans
    SDK-->>OTEL: Export spans + token usage
    API->>LF: setTraceOutput(finalText)
    LF->>OTEL: updateActiveTrace (output)
    LF->>OTEL: activeSpan.end()
```

### Integration Points
- **Input Tracking**: `setTraceInput` [lib/langfuse.ts:32-45]() captures the user's prompt and session context.
- **Output Tracking**: `setTraceOutput` [lib/langfuse.ts:50-60]() captures the generated response and manually closes the wrapper span via `api.trace.getActiveSpan().end()` [lib/langfuse.ts:56-59]().
- **AI SDK Telemetry**: `getTelemetryConfig` [lib/langfuse.ts:63-78]() enables automated recording of inputs, outputs, and metadata for model calls.
- **Span Filtering**: `LangfuseSpanProcessor` uses a whitelist to only export spans named `"chat"` or starting with `"ai."` [instrumentation.ts:28-35]().

For more details on trace collection and span attributes, see [Langfuse Integration](#8.1).

**Sources:** [lib/langfuse.ts:32-89](), [instrumentation.ts:23-36]()

---

## Event Logging & Analytics

The system tracks user interactions beyond simple text generation to measure success and gather feedback.

### Interaction Endpoints

| Endpoint | Purpose | Code Reference |
|----------|---------|----------------|
| `/api/log-feedback` | Captures "good"/"bad" sentiment and attaches it to the latest session trace as a `score-create` event [app/api/log-feedback/route.ts:91-106](). | [app/api/log-feedback/route.ts:12-117]() |
| `/api/log-save` | Logs when a user exports a diagram (PNG, SVG, or Draw.io), marking the interaction as a success with a `diagram-saved` score [app/api/log-save/route.ts:49-64](). | [app/api/log-save/route.ts:11-76]() |

### User Identification
User IDs are derived from request headers via `getUserIdFromRequest` [app/api/log-feedback/route.ts:37]() to allow session correlation without requiring a formal authentication system. Both endpoints utilize `langfuse.api.trace.list` to find the most recent trace for a `sessionId` before attaching scores [app/api/log-feedback/route.ts:41-44](), [app/api/log-save/route.ts:39-42]().

For details on feedback submission and save event logging, see [Event Logging & Feedback](#8.2).

**Sources:** [app/api/log-feedback/route.ts:6-10, 37, 41-47, 91-106](), [app/api/log-save/route.ts:5-9, 39-45, 49-64]()

---

