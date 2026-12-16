<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 15 Analytics & Observability · fetched 2026-11-19 -->

# Analytics & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/langfuse-bridge.ts](apps/daemon/src/langfuse-bridge.ts)
- [apps/daemon/src/langfuse-trace.ts](apps/daemon/src/langfuse-trace.ts)
- [apps/daemon/src/prompt-telemetry.ts](apps/daemon/src/prompt-telemetry.ts)
- [apps/daemon/src/run-diagnostics.ts](apps/daemon/src/run-diagnostics.ts)
- [apps/daemon/src/trace-object-manifest.ts](apps/daemon/src/trace-object-manifest.ts)
- [apps/daemon/tests/langfuse-bridge-nonblocking.test.ts](apps/daemon/tests/langfuse-bridge-nonblocking.test.ts)
- [apps/daemon/tests/langfuse-bridge.test.ts](apps/daemon/tests/langfuse-bridge.test.ts)
- [apps/daemon/tests/langfuse-trace.test.ts](apps/daemon/tests/langfuse-trace.test.ts)
- [apps/daemon/tests/observability/task-observation-aggregation.test.ts](apps/daemon/tests/observability/task-observation-aggregation.test.ts)
- [apps/daemon/tests/prompt-telemetry.test.ts](apps/daemon/tests/prompt-telemetry.test.ts)
- [apps/daemon/tests/run-diagnostics.test.ts](apps/daemon/tests/run-diagnostics.test.ts)
- [apps/daemon/tests/runtimes/agent-tracking-ids.test.ts](apps/daemon/tests/runtimes/agent-tracking-ids.test.ts)
- [apps/daemon/tests/trace-object-manifest.test.ts](apps/daemon/tests/trace-object-manifest.test.ts)
- [apps/web/src/analytics/agent-detect.ts](apps/web/src/analytics/agent-detect.ts)
- [apps/web/src/analytics/events.ts](apps/web/src/analytics/events.ts)
- [apps/web/src/onboarding/first-loop.ts](apps/web/src/onboarding/first-loop.ts)
- [apps/web/tests/analytics/agent-detect.test.ts](apps/web/tests/analytics/agent-detect.test.ts)
- [apps/web/tests/onboarding-first-loop.test.ts](apps/web/tests/onboarding-first-loop.test.ts)
- [packages/contracts/src/analytics/events.ts](packages/contracts/src/analytics/events.ts)
- [packages/contracts/src/analytics/events/design-system-helpers.ts](packages/contracts/src/analytics/events/design-system-helpers.ts)
- [packages/contracts/src/analytics/events/design-systems.ts](packages/contracts/src/analytics/events/design-systems.ts)
- [packages/contracts/src/analytics/events/event-names.ts](packages/contracts/src/analytics/events/event-names.ts)
- [packages/contracts/src/analytics/events/event-payload.ts](packages/contracts/src/analytics/events/event-payload.ts)
- [packages/contracts/src/analytics/events/mappers.ts](packages/contracts/src/analytics/events/mappers.ts)
- [packages/contracts/src/analytics/events/onboarding.ts](packages/contracts/src/analytics/events/onboarding.ts)
- [packages/contracts/src/analytics/events/page-view.ts](packages/contracts/src/analytics/events/page-view.ts)
- [packages/contracts/src/analytics/events/surface-view.ts](packages/contracts/src/analytics/events/surface-view.ts)
- [packages/contracts/src/analytics/events/ui-click.ts](packages/contracts/src/analytics/events/ui-click.ts)

</details>



This page provides an overview of the analytics and observability stack within Open Design: typed event contracts, client-side interaction tracking, Langfuse tracing for LLM runs, and run failure classification. The architecture bridges client event capture with daemon-side lifecycle tracing and telemetry relay.

For deep technical details, see the child pages:
- [Client-Side Analytics](#15.1)
- [Server-Side Observability (Langfuse & Run Lifecycle)](#15.2)

---

## Overview

The Analytics and Observability subsystem captures, classifies, and reports telemetry regarding user workflows and agent execution. Key architectural goals include:
- Strongly typed event contracts for client actions and UI interactions [packages/contracts/src/analytics/events.ts:1-25]().
- Daemon-side Langfuse trace forwarding and run telemetry processing [apps/daemon/src/langfuse-bridge.ts:1-10](), [apps/daemon/src/langfuse-trace.ts:1-18]().
- Granular tracking of run timing, token usage, and tool executions [apps/daemon/src/langfuse-trace.ts:57-60]().

Sources: [packages/contracts/src/analytics/events.ts:1-25](), [apps/daemon/src/langfuse-bridge.ts:1-10](), [apps/daemon/src/langfuse-trace.ts:1-18](), [apps/daemon/src/langfuse-trace.ts:57-60]().

---

## Client-Side Event Tracking

The front-end React application captures structured user interaction events, including UI clicks, surface views, navigation, and error reports:
- **Typed Contracts**: Event payloads are strongly typed via contracts in `packages/contracts/src/analytics/events/` and forwarded through `apps/web/src/analytics/events.ts` [packages/contracts/src/analytics/events.ts:12-23](), [apps/web/src/analytics/events.ts:1-6](). The core event names are `page_view`, `ui_click`, `surface_view`, and the `*_result` family [packages/contracts/src/analytics/events.ts:1-5]().
- **Client Provisioning**: The PostHog client initializes lazily after config verification.

For implementation details, see [Client-Side Analytics](#15.1).

Sources: [packages/contracts/src/analytics/events.ts:12-23](), [apps/web/src/analytics/events.ts:1-6](), [packages/contracts/src/analytics/events.ts:1-5]().

---

## Server-Side Observability & Run Lifecycle

The daemon manages execution telemetry, diagnostic extraction, and trace delivery:
- **Langfuse Bridge**: The `reportRunCompletedFromDaemon` function gathers run events, messages, and diagnostics to build and forward trace summaries [apps/daemon/src/langfuse-bridge.ts:9](). This bridge module (`langfuse-bridge.ts`) is responsible for pulling data from daemon-internal sources (runs map, SQLite, app-config.json) into the `ReportContext` shape required by `langfuse-trace.ts` [apps/daemon/src/langfuse-bridge.ts:5-10]().
- **Run Analytics**: Usage extraction and timing metrics are computed across run event streams [apps/daemon/src/langfuse-trace.ts:57-60](). Run failure classification is also performed here [apps/daemon/src/langfuse-bridge.ts:86-87]().
- **Trace Object Manifest**: The system builds manifests of trace objects (attachments, artifacts, input text snapshots) for upload to the telemetry relay, ensuring data completeness and privacy [apps/daemon/src/trace-object-manifest.ts:29-33]().

For implementation details, see [Server-Side Observability (Langfuse & Run Lifecycle)](#15.2).

Sources: [apps/daemon/src/langfuse-bridge.ts:9](), [apps/daemon/src/langfuse-bridge.ts:5-10](), [apps/daemon/src/langfuse-trace.ts:57-60](), [apps/daemon/src/langfuse-bridge.ts:86-87](), [apps/daemon/src/trace-object-manifest.ts:29-33]().

---

## Telemetry Data Flow and System Interaction

```mermaid
flowchart TD
  subgraph Browser["Browser (apps/web)"]
    UI["React UI"] -- "trackUiClick()" --> AP["AnalyticsProvider"]
    AP -- "posthog.capture()" --> PH["PostHog JS"]
  end

  subgraph Daemon["Daemon (apps/daemon)"]
    DR["DaemonRunRecord"] -- "reportRunCompletedFromDaemon()" --> LFB["langfuse-bridge.ts"]
    LFB -- "reportRunCompleted()" --> LFT["langfuse-trace.ts"]
    LFB -- "buildTraceObjectManifests()" --> TOM["trace-object-manifest.ts"]
  end

  subgraph Ingestion["Telemetry Relay"]
    TW["telemetry-worker"]
  end

  PH -- "HTTPS" --> TW
  LFT -- "HTTPS" --> TW
  TOM -- "HTTPS (Object Upload)" --> TW
```

Sources: [apps/web/src/analytics/events.ts:1-6](), [apps/daemon/src/langfuse-bridge.ts:9](), [apps/daemon/src/langfuse-trace.ts:1-18](), [apps/daemon/src/trace-object-manifest.ts:1-14]().

---

## Natural Language Space to Code Entity Space

### Client-Side Analytics Mapping

```mermaid
graph LR
  "Page View" --> PV["trackPageView()"]
  "UI Click" --> UC["trackUiClick()"]
  "Surface View" --> SV["trackSurfaceView()"]
  "Onboarding Event" --> OE["trackOnboarding*()"]
  "Result Event" --> RE["track*Result()"]

  PV -- "maps to" --> C_PV["PageViewProps (packages/contracts/src/analytics/events/page-view.ts)"]
  UC -- "maps to" --> C_UC["UiClickProps (packages/contracts/src/analytics/events/ui-click.ts)"]
  SV -- "maps to" --> C_SV["SurfaceViewProps (packages/contracts/src/analytics/events/surface-view.ts)"]
  OE -- "maps to" --> C_OE["Onboarding*Props (packages/contracts/src/analytics/events/onboarding.ts)"]
  RE -- "maps to" --> C_RE["*ResultProps (packages/contracts/src/analytics/events/result-events.ts)"]

  C_PV -- "via" --> WEB_EVENTS["apps/web/src/analytics/events.ts"]
  C_UC -- "via" --> WEB_EVENTS
  C_SV -- "via" --> WEB_EVENTS
  C_OE -- "via" --> WEB_EVENTS
  C_RE -- "via" --> WEB_EVENTS

  WEB_EVENTS -- "calls" --> ANALYTICS_PROVIDER["AnalyticsProvider (apps/web/src/analytics/client.ts)"]
```

Sources: [apps/web/src/analytics/events.ts:1-10](), [packages/contracts/src/analytics/events.ts:12-23](), [packages/contracts/src/analytics/events/page-view.ts](), [packages/contracts/src/analytics/events/ui-click.ts:1-5](), [packages/contracts/src/analytics/events/surface-view.ts:1-5](), [packages/contracts/src/analytics/events/onboarding.ts](), [packages/contracts/src/analytics/events/event-payload.ts:28-35]().

### Server-Side Observability Mapping

```mermaid
graph TD
  "Run Completion" --> LFB_REPORT["reportRunCompletedFromDaemon()"]
  "Run Diagnostics" --> RD_SUMMARIZE["summarizeRunDiagnosticsForAnalytics()"]
  "Run Failure Classification" --> RFC_CLASSIFY["classifyRunFailure()"]
  "Prompt Telemetry" --> PT_BUILD["buildPromptStackTelemetry()"]
  "Trace Object Manifest" --> TOM_BUILD["buildTraceObjectManifests()"]

  LFB_REPORT -- "in" --> FB["apps/daemon/src/langfuse-bridge.ts"]
  RD_SUMMARIZE -- "in" --> RD["apps/daemon/src/run-diagnostics.ts"]
  RFC_CLASSIFY -- "in" --> FB
  PT_BUILD -- "in" --> PT["apps/daemon/src/prompt-telemetry.ts"]
  TOM_BUILD -- "in" --> TOM["apps/daemon/src/trace-object-manifest.ts"]

  FB -- "uses" --> RD
  FB -- "uses" --> RFC_CLASSIFY
  FB -- "uses" --> PT
  FB -- "uses" --> TOM

  FB -- "sends to" --> LFT_REPORT["reportRunCompleted() (apps/daemon/src/langfuse-trace.ts)"]
```

Sources: [apps/daemon/src/langfuse-bridge.ts:9](), [apps/daemon/src/langfuse-bridge.ts:86-87](), [apps/daemon/src/langfuse-bridge.ts:65](), [apps/daemon/src/langfuse-bridge.ts:91](), [apps/daemon/src/run-diagnostics.ts:39-89](), [apps/daemon/src/prompt-telemetry.ts](), [apps/daemon/src/trace-object-manifest.ts:29-33](), [apps/daemon/src/langfuse-trace.ts:14-15]().

---

## Key Observability Metrics

| Metric | Code Source | Description |
| :--- | :--- | :--- |
| **Usage Analytics** | `scanRunEventsForUsageAnalytics()` | Extracts input/output tokens, cache hits, and model attribution [apps/daemon/src/langfuse-bridge.ts:71-75](). |
| **Delivery State** | `LangfuseDeliveryState` | Tracks expected vs actual trace submission status [apps/daemon/src/langfuse-trace.ts:90-94](). |
| **Typed Events** | `AnalyticsEventPayload` | Discriminated union of all analytics event payloads, ensuring type safety across client and daemon [packages/contracts/src/analytics/events/event-payload.ts:23-103](). |
| **Run Failure Classification** | `RunFailureClassification` | Categorizes agent run failures for diagnostic purposes [apps/daemon/src/langfuse-bridge.ts:86-87](). |
| **Prompt Telemetry** | `PromptStackTelemetry` | Captures details about the prompt stack used for a run, including redaction of sensitive content [apps/daemon/src/langfuse-bridge.ts:137](). |
| **Trace Object Manifests** | `TraceObjectUploadManifests` | Details the attachments, artifacts, and input snapshots associated with a run for comprehensive tracing [apps/daemon/src/trace-object-manifest.ts:29-33](). |

Sources: [apps/daemon/src/langfuse-bridge.ts:71-75](), [apps/daemon/src/langfuse-trace.ts:90-94](), [packages/contracts/src/analytics/events/event-payload.ts:23-103](), [apps/daemon/src/langfuse-bridge.ts:86-87](), [apps/daemon/src/langfuse-bridge.ts:137](), [apps/daemon/src/trace-object-manifest.ts:29-33]().

---

## Next Steps

- [Client-Side Analytics](#15.1)
- [Server-Side Observability (Langfuse & Run Lifecycle)](#15.2)

Sources: [packages/contracts/src/analytics/events.ts:1-25](), [apps/daemon/src/langfuse-bridge.ts:1-10]()

---

