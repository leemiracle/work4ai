<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 13 Observability and Debugging · fetched 2026-11-19 -->

# Observability and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/configuration/observability.mdx](packages/docs/v4/configuration/observability.mdx)

</details>



This document provides a high-level overview of the tools and systems available for monitoring and debugging Stagehand v4 applications. Observability in Stagehand encompasses structured multi-level logging, metrics and token usage tracking, and integration with Browserbase cloud services to offer real-time session visibility, session replay, and remote diagnostics [packages/docs/v4/configuration/observability.mdx:1-150](). These capabilities empower developers to track automation workflows, analyze LLM costs, and troubleshoot execution issues effectively across local and cloud environments.

---

## Logging System

Stagehand implements a comprehensive multi-level logging system enabling detailed visibility into session events, errors, and inference operations. The logging framework supports configurable verbosity levels, file-based session logs, custom logger overrides, and specialized inference debug logging to inspect raw LLM payloads [packages/docs/v3/configuration/logging.mdx:1-265]().

For deep technical details on usage, configuration, and custom loggers, see the child page [Logging System](#13.1).

### Architecture Diagram: Logging Components and Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        DEV_CFG["Developer Configuration"]
    end

    subgraph "Code_Entity_Space"
        DEV_CFG -->|"defines"| V3Options["V3Options Interface"]
        V3Options -->|"verbose/logger"| SHLogger["StagehandLogger"]
        SHLogger -->|"manages"| PinoLogger["Pino Logger Instance"]
        SHLogger -->|"outputs to"| Console["Console Output"]
        SHLogger -->|"optionally writes"| LogFile["llm_events.log / Session Log Files"]
    end

    subgraph "System_Identifiers"
        V3Options -.->|"interface definition"| CIT_OPTS["packages/docs/v3/references/stagehand.mdx"]
        PinoLogger -.->|"library instance"| CIT_LOG["packages/docs/v3/configuration/logging.mdx"]
    end
```
Sources: [packages/docs/v3/references/stagehand.mdx:39-69](), [packages/docs/v3/configuration/logging.mdx:63-265]()

---

## Metrics and Token Usage

Stagehand tracks token consumption, inference latency, and operation history to provide exact insights into the cost and performance of AI-driven browser automation. Through properties like `stagehand.metrics`, users can inspect token totals (`totalPromptTokens`, `totalCompletionTokens`) and inference times across automation steps [packages/docs/v4/configuration/observability.mdx:7-150]().

For comprehensive details on metrics, token accounting, and the metrics accumulator, see the child page [Metrics and Token Usage](#13.2).

### Metrics Tracking Diagram

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        USER_REQ["User Request act/extract/observe"]
    end

    subgraph "Code_Entity_Space"
        USER_REQ -->|"calls method"| ACT["Stagehand.act()"]
        ACT -->|"updates accumulator"| METRICS["stagehand.metrics"]
        METRICS --> TOKEN_PROMPT["totalPromptTokens"]
        METRICS --> TOKEN_COMP["totalCompletionTokens"]
        METRICS --> INF_TIME["totalInferenceTimeMs"]
    end

    subgraph "System_Identifiers"
        METRICS -.->|"property of"| STAGEHAND["Stagehand Class"]
        ACT -.->|"method of"| STAGEHAND
    end
```
Sources: [packages/docs/v4/configuration/observability.mdx:7-150](), [packages/docs/v3/configuration/observability.mdx:142-222]()

---

## Browserbase Integration and Debugging

Using Stagehand in the Browserbase cloud environment unlocks extensive observability features designed for managing automation at scale. These features include live session visibility, session replays, session management APIs, multi-region routing, and reconnection capabilities [packages/docs/v4/configuration/observability.mdx:9-150]().

For detailed explanations, API references, and multi-language connection examples (TypeScript, Python, and Go), see the child page [Browserbase Integration and Debugging](#13.3).

### Browserbase Session Observability Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SESSION_MON["Browserbase Session Monitoring"]
    end

    subgraph "Code_Entity_Space"
        SDK_CLIENT["Browserbase SDK Client"]
        SESSION_OBJ["Session Object id, status, region, metrics"]
        STAGEHAND_BB["Stagehand Browserbase Integration"]
        DASHBOARD["Browserbase Dashboard and API"]
    end

    SESSION_MON --> SDK_CLIENT
    SDK_CLIENT --> SESSION_OBJ
    SESSION_OBJ --> STAGEHAND_BB
    SESSION_OBJ --> DASHBOARD
    STAGEHAND_BB -.->|"integrates with"| DASHBOARD
```
Sources: [packages/docs/v4/configuration/observability.mdx:9-130]()

---

# Summary

Stagehand’s observability and debugging tooling span three core pillars:
- A structured logging system for session tracking and inference diagnostics [packages/docs/v3/configuration/logging.mdx:1-265]().
- Token and performance metrics collection via `stagehand.metrics` [packages/docs/v4/configuration/observability.mdx:7-150]().
- Cloud observability features powered by Browserbase for remote live views, session replays, and session lifecycle APIs [packages/docs/v4/configuration/observability.mdx:9-150]().

For detailed information on each topic, refer to the corresponding child pages:
- [Logging System](#13.1) — Multi-level logs, session files, custom loggers, and inference debug logs.
- [Metrics and Token Usage](#13.2) — Token/inference tracking, extension metrics accumulator, and operation history.
- [Browserbase Integration and Debugging](#13.3) — Cloud session monitoring, session recordings, multi-region routing, Keep Alive, and reconnection.

Sources:
[packages/docs/v4/configuration/observability.mdx:1-150](),
[packages/docs/v3/references/stagehand.mdx:38-69](),
[packages/docs/v3/configuration/logging.mdx:1-265](),
[packages/docs/v3/configuration/observability.mdx:1-222]()

---

