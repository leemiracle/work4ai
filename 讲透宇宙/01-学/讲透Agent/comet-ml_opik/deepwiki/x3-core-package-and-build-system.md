<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Core Package and Build System · fetched 2026-11-13 -->

# Core Package and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/typescript/examples/custom-headers.ts](sdks/typescript/examples/custom-headers.ts)
- [sdks/typescript/src/opik/client/BatchQueue.ts](sdks/typescript/src/opik/client/BatchQueue.ts)
- [sdks/typescript/src/opik/client/Client.ts](sdks/typescript/src/opik/client/Client.ts)
- [sdks/typescript/src/opik/client/DatasetBatchQueue.ts](sdks/typescript/src/opik/client/DatasetBatchQueue.ts)
- [sdks/typescript/src/opik/client/SpanBatchQueue.ts](sdks/typescript/src/opik/client/SpanBatchQueue.ts)
- [sdks/typescript/src/opik/client/SpanFeedbackScoresBatchQueue.ts](sdks/typescript/src/opik/client/SpanFeedbackScoresBatchQueue.ts)
- [sdks/typescript/src/opik/client/TraceBatchQueue.ts](sdks/typescript/src/opik/client/TraceBatchQueue.ts)
- [sdks/typescript/src/opik/client/TraceFeedbackScoresBatchQueue.ts](sdks/typescript/src/opik/client/TraceFeedbackScoresBatchQueue.ts)
- [sdks/typescript/src/opik/config/Config.ts](sdks/typescript/src/opik/config/Config.ts)
- [sdks/typescript/src/opik/decorators/track.ts](sdks/typescript/src/opik/decorators/track.ts)
- [sdks/typescript/src/opik/index.ts](sdks/typescript/src/opik/index.ts)
- [sdks/typescript/src/opik/tracer/Span.ts](sdks/typescript/src/opik/tracer/Span.ts)
- [sdks/typescript/src/opik/tracer/Trace.ts](sdks/typescript/src/opik/tracer/Trace.ts)
- [sdks/typescript/src/opik/tracer/UpdateService.ts](sdks/typescript/src/opik/tracer/UpdateService.ts)
- [sdks/typescript/src/opik/tracer/types.ts](sdks/typescript/src/opik/tracer/types.ts)
- [sdks/typescript/src/opik/types/request.ts](sdks/typescript/src/opik/types/request.ts)
- [sdks/typescript/tests/batch.test.ts](sdks/typescript/tests/batch.test.ts)
- [sdks/typescript/tests/config.test.ts](sdks/typescript/tests/config.test.ts)
- [sdks/typescript/tests/integration/api/trace-span-prompts.test.ts](sdks/typescript/tests/integration/api/trace-span-prompts.test.ts)
- [sdks/typescript/tests/integration/connection.test.ts](sdks/typescript/tests/integration/connection.test.ts)
- [sdks/typescript/tests/integration/feedbackScores.test.ts](sdks/typescript/tests/integration/feedbackScores.test.ts)
- [sdks/typescript/tests/track.test.ts](sdks/typescript/tests/track.test.ts)
- [sdks/typescript/tests/unit/client/client-feedbackScores.test.ts](sdks/typescript/tests/unit/client/client-feedbackScores.test.ts)
- [sdks/typescript/tests/unit/tracer/UpdateService.test.ts](sdks/typescript/tests/unit/tracer/UpdateService.test.ts)
- [sdks/typescript/tsconfig.json](sdks/typescript/tsconfig.json)
- [sdks/typescript/tsup.config.ts](sdks/typescript/tsup.config.ts)
- [sdks/typescript/vitest.config.ts](sdks/typescript/vitest.config.ts)

</details>



This page covers the structure, build tooling, module exports, configuration system, and core runtime components (`OpikClient`, `Trace`, `Span`, and batch queues) of the `opik` npm package — the primary TypeScript/JavaScript SDK for the Opik platform. Integration sub-packages (`opik-langchain`, `opik-openai`, `opik-gemini`, `opik-vercel`, `opik-otel`) are documented in [5.1.2](). Version synchronization across packages is managed via `version.txt` as described in [5.1.3]().

---

## Package Identity and Build System

The core package resides in `sdks/typescript/` and is published to npm under the name `opik` [sdks/typescript/package.json:1-118](). It targets Node.js `>=18` and uses `tsup` (powered by esbuild) to compile dual-format ESM and CJS bundles alongside TypeScript declaration files [sdks/typescript/tsup.config.ts:1-31]().

### Build Pipeline

```mermaid
flowchart LR
  src["src/opik/index.ts"] --> tsup["tsup.config.ts"]
  tsup --> esm["dist/index.js"]
  tsup --> cjs["dist/index.cjs"]
  tsup --> dts["dist/index.d.ts"]
  cliSrc["src/opik/cli/bin.ts"] --> cliTsup["tsup.config.ts"]
  cliTsup --> cliOut["dist/cli.js"]
```
Sources: [sdks/typescript/tsup.config.ts:1-31](), [sdks/typescript/package.json:34-47]()

### tsup Configuration

[sdks/typescript/tsup.config.ts:1-31]() defines two concurrent build targets:
1. **Core SDK Bundle**: Compiles `src/opik/index.ts` into ESM (`dist/index.js`) and CJS (`dist/index.cjs`) formats with declaration generation (`dts: true`), minification, and tree-shaking enabled [sdks/typescript/tsup.config.ts:4-18](). It uses `noExternal: ["url-join"]` to inline `url-join`, preventing CJS/ESM compatibility conflicts for `require()` consumers [sdks/typescript/tsup.config.ts:6]().
2. **CLI Executable**: Bundles `src/opik/cli/bin.ts` into `dist/cli.js` with a Node shebang banner (`#!/usr/bin/env node`) and injects the build version via `__OPIK_SDK_VERSION__` [sdks/typescript/tsup.config.ts:19-30]().

Sources: [sdks/typescript/tsup.config.ts:1-31](), [sdks/typescript/package.json:34-47]()

---

## Module Exports and TypeScript Configuration

The package exposes dual-format entry points via the `package.json` `exports` map, routing `import` to ESM and `require` to CJS.

### Public API Surface (Code Entity Mapping)

```mermaid
graph TD
  IndexFile["src/opik/index.ts"] --> OpikClientClass["OpikClient (as Opik)<br/>sdks/typescript/src/opik/client/Client.ts"]
  IndexFile --> TrackDecorator["track, getTrackContext<br/>sdks/typescript/src/opik/decorators/track.ts"]
  IndexFile --> DatasetClass["Dataset, DatasetVersion<br/>sdks/typescript/src/opik/dataset/"]
  IndexFile --> PromptClass["Prompt, ChatPrompt, PromptType<br/>sdks/typescript/src/opik/prompt/"]
  IndexFile --> TracerTypes["Span, Trace, ErrorInfo<br/>sdks/typescript/src/opik/tracer/"]
  IndexFile --> QueueClasses["TracesAnnotationQueue, ThreadsAnnotationQueue<br/>sdks/typescript/src/opik/annotation-queue/"]
  IndexFile --> QueryLang["OpikQueryLanguage, FilterExpression<br/>sdks/typescript/src/opik/query/"]
  IndexFile --> ZodExport["z (zod re-export)"]
```
Sources: [sdks/typescript/src/opik/index.ts:1-56](), [sdks/typescript/package.json:34-45]()

Zod is explicitly re-exported (`export { z } from "zod"`) to ensure consumers use the identical runtime instance and version as the SDK, avoiding type/schema validation mismatches [sdks/typescript/src/opik/index.ts:55-56]().

### TypeScript Compiler Settings

[sdks/typescript/tsconfig.json:1-36]() configures TypeScript with `target: "ES2019"`, `module: "ESNext"`, `moduleResolution: "Bundler"`, and strict type-checking [sdks/typescript/tsconfig.json:2-13](). 

Path aliases streamline internal imports:
- `opik` resolves to `./src/opik/index.ts` [sdks/typescript/tsconfig.json:21]()
- `@/*` resolves to `./src/opik/*` [sdks/typescript/tsconfig.json:22]()
- `@tests/*` resolves to `./tests/*` [sdks/typescript/tsconfig.json:23]()

Integration sub-packages and configuration wizard files are excluded from the root `tsconfig.json` so they compile via their own package configurations [sdks/typescript/tsconfig.json:27-35]().

Sources: [sdks/typescript/tsconfig.json:1-36](), [sdks/typescript/src/opik/integrations/opik-langchain/package.json:48-52]()

---

## Configuration System

Configuration is managed by `loadConfig()` in `src/opik/config/Config.ts`, merging explicit constructor arguments, environment variables, `~/.opik.config` INI files, and hardcoded defaults [sdks/typescript/src/opik/config/Config.ts:1-168]().

### Configuration Precedence Flow

```mermaid
flowchart TD
  Default["DEFAULT_CONFIG<br/>(Config.ts)"] --> Merged["validateConfig()"]
  ConfigFile["loadFromConfigFile()<br/>(~/.opik.config)"] --> Merged
  EnvVars["loadFromEnv()<br/>(OPIK_API_KEY, OPIK_URL_OVERRIDE, ...)"] --> Merged
  ExplicitArgs["Constructor Arguments<br/>(new OpikClient(explicitConfig))"] --> Merged
  Merged --> FinalConfig["OpikConfig Object"]
```
Sources: [sdks/typescript/src/opik/config/Config.ts:42-168]()

### Key Configuration Options

| Configuration Key | Environment Variable | Default Value | Description |
|---|---|---|---|
| `apiKey` | `OPIK_API_KEY` | `""` | Authentication token for Opik Cloud |
| `apiUrl` | `OPIK_URL_OVERRIDE` | `"https://www.comet.com/opik/api"` | Backend REST API base URL |
| `projectName` | `OPIK_PROJECT_NAME` | `"Default Project"` | Default project name for traces and spans |
| `workspaceName` | `OPIK_WORKSPACE` | `"default"` | Multi-tenancy workspace isolation scope |
| `trackDisable` | `OPIK_TRACK_DISABLE` | `false` | When `true`, disables all telemetry collection and cloud requests |
| `maxPayloadSizeMb` | `OPIK_MAX_PAYLOAD_SIZE_MB` | `20` | Per-object payload size cap (MB) for truncation |
| `isAttachmentExtractionActive` | `OPIK_IS_ATTACHMENT_EXTRACTION_ACTIVE` | `true` | Extracts inline base64 blobs into backend attachments |

Validation logic (`validateConfig`) skips credential checks when `trackDisable` is enabled, permitting instrumented applications to run locally without an API key [sdks/typescript/src/opik/config/Config.ts:170-192]().

Sources: [sdks/typescript/src/opik/config/Config.ts:9-192](), [sdks/typescript/tests/config.test.ts:31-87]()

---

## Core Subsystems: Client, Trace, and Span

The runtime centers around three primary classes: `OpikClient`, `Trace`, and `Span`, coordinated with asynchronous batch queues.

### Architecture of Tracing Primitives

```mermaid
graph TD
  Client["OpikClient<br/>sdks/typescript/src/opik/client/Client.ts"] -->|spawns| TraceObj["Trace<br/>sdks/typescript/src/opik/tracer/Trace.ts"]
  TraceObj -->|spawns children| SpanObj["Span<br/>sdks/typescript/src/opik/tracer/Span.ts"]
  SpanObj -->|spawns nested| SpanObj
  
  TraceObj -->|queues to| TraceBatch["TraceBatchQueue<br/>sdks/typescript/src/opik/client/TraceBatchQueue.ts"]
  SpanObj -->|queues to| SpanBatch["SpanBatchQueue<br/>sdks/typescript/src/opik/client/SpanBatchQueue.ts"]
  
  TraceObj -->|scores via| TraceScore["TraceFeedbackScoresBatchQueue"]
  SpanObj -->|scores via| SpanScore["SpanFeedbackScoresBatchQueue"]
```
Sources: [sdks/typescript/src/opik/client/Client.ts:108-183](), [sdks/typescript/src/opik/tracer/Trace.ts:18-102](), [sdks/typescript/src/opik/tracer/Span.ts:13-112]()

### OpikClient

`OpikClient` manages the API client instance (`OpikApiClientTemp`), global configuration, and specialized batch queues (`spanBatchQueue`, `traceBatchQueue`, feedback scores, and assertion queues) [sdks/typescript/src/opik/client/Client.ts:108-183](). It provides methods to initialize traces, datasets, prompts, and evaluation suites.

### Trace and Span

- **`Trace` (`sdks/typescript/src/opik/tracer/Trace.ts`)**: Represents the root unit of execution. Created via `opik.trace()`, it records inputs, outputs, metadata, and environment scopes, and supports spawning child spans and recording feedback scores [sdks/typescript/src/opik/tracer/Trace.ts:18-102]().
- **`Span` (`sdks/typescript/src/opik/tracer/Span.ts`)**: Represents an execution sub-step (such as an LLM call, tool execution, or function block). Spans can be nested recursively via `trace.span()` or `span.span()` and updated or finalized using `.end()` [sdks/typescript/src/opik/tracer/Span.ts:13-112]().

The `@track` decorator (`sdks/typescript/src/opik/decorators/track.ts`) integrates with `AsyncLocalStorage` (`trackStorage`) to automatically manage trace and span context propagation across synchronous and asynchronous execution boundaries [sdks/typescript/src/opik/decorators/track.ts:13-245]().

Sources: [sdks/typescript/src/opik/client/Client.ts:108-183](), [sdks/typescript/src/opik/tracer/Trace.ts:1-102](), [sdks/typescript/src/opik/tracer/Span.ts:1-112](), [sdks/typescript/src/opik/decorators/track.ts:1-245]()

---

## Batch Queues and Payload Management

To minimize network overhead, telemetry events are buffered and flushed asynchronously via batch queues (`BatchQueue` base class). 

### TraceBatchQueue Implementation

`TraceBatchQueue` handles batch creation, updates, and deletion of traces [sdks/typescript/src/opik/client/TraceBatchQueue.ts:12-92](). Before sending payloads to the REST API (`OpikApiClientTemp`), items pass through two protective filters:
1. **Attachment Extraction**: When `isAttachmentExtractionActive` is enabled, large base64 inline blobs are extracted and uploaded separately as attachments [sdks/typescript/src/opik/client/TraceBatchQueue.ts:32-45]().
2. **Payload Truncation**: `truncatePayloadIfNeeded` inspects the payload against `maxPayloadSizeMb` (default 20MB) and truncates oversized inputs/outputs to prevent request rejections [sdks/typescript/src/opik/client/TraceBatchQueue.ts:51-68]().

```mermaid
sequenceDiagram
  participant Trace as Trace / Span
  participant Queue as TraceBatchQueue / SpanBatchQueue
  participant Attach as extractAndUploadAttachments
  participant Trunc as truncatePayloadIfNeeded
  participant API as OpikApiClientTemp

  Trace->>Queue: create(entity) / update(id, updates)
  Queue->>Attach: Check & upload inline base64 blobs
  Attach-->>Queue: Processed payload
  Queue->>Trunc: Check size against maxPayloadSizeMb
  Trunc-->>Queue: Sanitized payload
  Queue->>API: Batch flush (createTraces / updateTrace)
```
Sources: [sdks/typescript/src/opik/client/TraceBatchQueue.ts:12-92]()

---

## Development Scripts and Testing

[sdks/typescript/package.json:46-55]() defines standard scripts for development:
- `build`: Executes `tsup` production builds [sdks/typescript/package.json:46]()
- `watch`: Runs `tsup --watch` for incremental development [sdks/typescript/package.json:47]()
- `test`: Runs unit tests via Vitest [sdks/typescript/package.json:52]()
- `test:integration`: Runs integration tests against a live backend [sdks/typescript/package.json:53]()
- `typecheck`: Runs `tsc --noEmit` for static type verification [sdks/typescript/package.json:49]()

Unit and batching tests (`tests/batch.test.ts`, `tests/track.test.ts`, `tests/config.test.ts`) use Vitest with mocked API functions and fake timers to verify batching cadence, error handling, and configuration precedence [sdks/typescript/tests/batch.test.ts:46-209](), [sdks/typescript/tests/track.test.ts:13-219](), [sdks/typescript/tests/config.test.ts:9-193]().

Sources: [sdks/typescript/package.json:46-55](), [sdks/typescript/tests/batch.test.ts:1-260](), [sdks/typescript/tests/track.test.ts:1-581](), [sdks/typescript/tests/config.test.ts:1-443]()

---

