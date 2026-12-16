<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Event Trace Golden Testing · fetched 2026-11-13 -->

# Event Trace Golden Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dojo/e2e/lib/event-trace-events.test.ts](apps/dojo/e2e/lib/event-trace-events.test.ts)
- [apps/dojo/e2e/lib/event-trace-events.ts](apps/dojo/e2e/lib/event-trace-events.ts)
- [apps/dojo/e2e/lib/event-trace-golden.test.ts](apps/dojo/e2e/lib/event-trace-golden.test.ts)
- [apps/dojo/e2e/lib/event-trace-golden.ts](apps/dojo/e2e/lib/event-trace-golden.ts)
- [apps/dojo/e2e/lib/event-trace-recorder.test.ts](apps/dojo/e2e/lib/event-trace-recorder.test.ts)
- [apps/dojo/e2e/lib/event-trace-recorder.ts](apps/dojo/e2e/lib/event-trace-recorder.ts)
- [apps/dojo/e2e/lib/event-trace-update.test.ts](apps/dojo/e2e/lib/event-trace-update.test.ts)
- [apps/dojo/e2e/lib/event-trace-update.ts](apps/dojo/e2e/lib/event-trace-update.ts)
- [apps/dojo/e2e/package-lock.json](apps/dojo/e2e/package-lock.json)
- [apps/dojo/e2e/scripts/update-event-traces.ts](apps/dojo/e2e/scripts/update-event-traces.ts)
- [apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts](apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphPythonTests/subgraphsPage.event-trace.ts](apps/dojo/e2e/tests/langgraphPythonTests/subgraphsPage.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiAdvanced.event-trace.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiAdvanced.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiDynamicSchema.event-trace.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiDynamicSchema.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiFixedSchema.event-trace.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiFixedSchema.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/agenticChatPage.event-trace.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/agenticChatPage.event-trace.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/subgraphsPage.event-trace.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/subgraphsPage.event-trace.ts)
- [integrations/langgraph/python/tests/test_public_run_errors.py](integrations/langgraph/python/tests/test_public_run_errors.py)
- [integrations/langgraph/typescript/src/stream-ordering-races.test.ts](integrations/langgraph/typescript/src/stream-ordering-races.test.ts)

</details>



This page documents the comprehensive event-trace recorder and golden testing framework used in the Dojo end-to-end (E2E) tests located under `apps/dojo/e2e/lib`. This framework enables capturing, normalizing, comparing, and updating event trace goldens for AG-UI protocol integrations. It forms a vital part of the automated regression testing strategy ensuring reproducible behavior across integrations like LangGraph and AWS Strands.

---

## Purpose and Scope

Event trace golden testing is designed to:

- Record streams of AG-UI protocol events emitted during end-to-end scenarios.
- Normalize event identities to remove runtime-generated, non-deterministic fields.
- Compare actual event traces against committed "golden" reference traces.
- Support precise, per-integration trace specs for multiple language SDKs and backends.
- Automate updating of golden files through a coordinated update workspace and scripts.

The framework supports asserting that an integration's observable event journey matches expected output, facilitating stability and correctness across protocol upgrades and middleware changes.

Sources: [apps/dojo/e2e/lib/event-trace-events.ts:3-215](), [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]()

---

## Core Concepts

### Event Trace

An **event trace** is a sequence of structured AG-UI event objects (e.g., `RUN_STARTED`, `STATE_SNAPSHOT`, `TOOL_CALL_START`) emitted by an agent or integration during a test scenario.

### Golden Trace

A **golden trace** is a checked-in baseline event sequence captured from a known good integration run. Tests compare actual traces against the golden to detect regressions.

### Normalization

Event traces are normalized by systematically replacing all volatile identity fields (UUIDs, runIds, messageIds, etc.) with stable placeholder IDs (`id-1`, `id-2`, …) preserving relational integrity.

Sources: [apps/dojo/e2e/lib/event-trace-events.ts:3-215]()

---

## Key Components and Data Flow

### 1. Parsing and Normalizing Event Traces

The foundational step involves parsing individual event sequences from raw Server-Sent Events (SSE) responses and normalizing them to a deterministic form.

- **`parseEventTraceSse(body: string): TraceEvent[]`**  
  Parses an SSE response body, extracting JSON event frames, ignoring `RAW` events, and producing a typed array of `TraceEvent` objects [apps/dojo/e2e/lib/event-trace-events.ts:113-149]().

- **Normalization Process**  
  Normalization traverses event objects to replace all generated identity fields (e.g., `runId`, `toolCallId`) and canonical IDs with consistent stable IDs while preserving relationship correctness [apps/dojo/e2e/lib/event-trace-events.ts:151-202](). Forwarded headers with volatile data are replaced with tokens.

These utilities are implemented in the module `apps/dojo/e2e/lib/event-trace-events.ts` [apps/dojo/e2e/lib/event-trace-events.ts:3-215](). The normalization algorithm ensures that changes irrelevant to customer-visible event semantics do not cause test failures.

Sources: [apps/dojo/e2e/lib/event-trace-events.ts:3-215]()

### 2. Capturing Event Traces in Tests

The **`EventTraceRecorder`** class orchestrates collecting multiple SSE event streams involved in a test [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]().

- It observes streaming event responses (`observeStream`), asynchronously reading and parsing them [apps/dojo/e2e/lib/event-trace-recorder.ts:50-75]().
- It records streams in order and detects any overlapping streams producing comparable events (which are disallowed) [apps/dojo/e2e/lib/event-trace-recorder.ts:50-60, 122-131]().
- After all streams settle (`settle()`), it normalizes and aggregates their events into a single journey [apps/dojo/e2e/lib/event-trace-recorder.ts:77-120, 136-141]().

The recorder enforces that tests perform exactly one journey assertion (`expectJourney`) to verify correctness and that no extra events are emitted afterward [apps/dojo/e2e/lib/event-trace-recorder.ts:174-213](). It exposes:

- **`expectJourney(expected: TraceEvent[], compare: JourneyComparator)`**  
  Compares captured actual events against expected goldens with a custom comparator [apps/dojo/e2e/lib/event-trace-recorder.ts:174-192]().
- **`getArtifacts()`**  
  Returns raw and normalized event data for diagnostics [apps/dojo/e2e/lib/event-trace-recorder.ts:143-172]().
- **`finalize()`**  
  Ensures proper test finalization with checks on assertion usage [apps/dojo/e2e/lib/event-trace-recorder.ts:194-213]().

This class is implemented in `apps/dojo/e2e/lib/event-trace-recorder.ts` [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]().

Sources: [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]()

### 3. Assertion and Diffing

When a journey is asserted, the system compares normalized actual versus expected traces with strict deep equality while ignoring transient transport-related data.

- On mismatch, an assertion error is thrown with detailed diffing information such as the first differing event path.
- The diffing algorithm recursively identifies structural differences, aligns event counts by type, and helps developers pinpoint regressions efficiently.

This logic is implemented in `apps/dojo/e2e/lib/event-trace-update.ts` and related test helpers.

Sources: [apps/dojo/e2e/lib/event-trace-update.ts:1-225]()

### 4. Golden Management and Updates

Golden traces are stored as TypeScript modules under E2E test directories (`*.event-trace.ts`) [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-10](). Each named journey is exported for consumption by tests using `defineEventTrace` [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1]().

- A CLI script `update-event-traces.ts` under `apps/dojo/e2e/scripts` automates:
  - Running selected lanes or specs against backend environments.
  - Capturing fresh event trace candidates.
  - Comparing candidates against existing golden files.
  - Writing updated golden modules in a staging workspace.  
- It enforces strict naming and placement conventions to avoid accidental overwrites and ensures reason annotations for auditability [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:3-5]().

This update workflow enables teams to "lock in" intentional behavior changes with clearly documented reasons, maintaining an evolving but stable contract.

Sources: [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-10](), [apps/dojo/e2e/scripts/update-event-traces.ts:1-211]()

---

## Event Trace Golden Testing Architecture Diagram

```mermaid
flowchart TD
  NaturalLanguage["UserScenarioNaturalLanguage"] -->|"executes"| TestSuite["PlaywrightTestRunner"]
  TestSuite -->|"observes SSE responses"| ObservedStream["ObservedStream\n(apps/dojo/e2e/lib/event-trace-recorder.ts)"]
  ObservedStream -->|"parseEventTraceSse"| Parser["parseEventTraceSse\n(apps/dojo/e2e/lib/event-trace-events.ts)"]
  Parser -->|"normalizeEventTrace"| ActualTrace["ActualNormalizedJourney\n(TraceEvent[])"]
  ActualTrace -->|"compareAgainst"| GoldenModule["GoldenEventTraceModule\n(apps/dojo/e2e/tests/*.event-trace.ts)"]
  GoldenModule -->|"defineEventTrace"| ExpectedTrace["ExpectedTraceEvents"]
  ActualTrace & ExpectedTrace -->|"expectJourney"| Comparator["EventTraceRecorder.expectJourney\n(apps/dojo/e2e/lib/event-trace-recorder.ts)"]
  Comparator -->|"assertEqual"| DiffEngine["AssertionAndDiffing\n(apps/dojo/e2e/lib/event-trace-update.ts)"]
  DiffEngine -->|"passOrError"| TestSuite
```
**Figure 1**: Bridging Natural Language test scenarios to code entities (`EventTraceRecorder`, `parseEventTraceSse`, `normalizeEventTrace`).

Sources: [apps/dojo/e2e/lib/event-trace-events.ts:113-149](), [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214](), [apps/dojo/e2e/lib/event-trace-update.ts:1-225]()

---

## Event Trace Definitions and Usage

Individual event traces defining test scenarios and expectations are declared as TypeScript modules exporting journeys keyed by descriptive names. For example, the LangGraph and LangGraph FastAPI integration tests each provide detailed trace journeys capturing realistic agent conversation scenarios with timestamped snapshots and tool call events [apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts:1-150]().

Example event trace keys might include:

- `sendsAndReceivesMessage`
- `retainsMemory`
- `delegatesWork`
- `uploadAnImageAndReceiveADescription`

These traces are defined using the utility `defineEventTrace` imported from the golden module and encode a precise sequence of trace events that can be imported and used for assertions by Playwright-powered integration tests [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1]() [apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts:1]().

Sources: [apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts:1-150](), [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-10]()

---

## Workflow of an Event Trace Golden Test

```mermaid
sequenceDiagram
  participant Test as PlaywrightTest
  participant Recorder as EventTraceRecorder
  participant Backend as AG-UIBackendIntegration
  participant Golden as GoldenEventTraceModule
  participant Diff as TraceComparator

  Test->>Backend: "Initiate scenario request (SSE)"
  Backend->>Test: "Stream AG-UI SSE events"
  Test->>Recorder: observeStream(SSE response body)
  Recorder->>Recorder: parseEventTraceSse and normalize
  Test->>Recorder: await expectJourney(expected from Golden)
  Recorder->>Diff: compare(actualNormalized, expectedNormalized)
  Diff-->>Recorder: pass/fail result
  Recorder-->>Test: assertJourney result
  Test-->>Test: Pass or report differences
```
**Figure 2**: Sequence flow showing interaction between Playwright tests, `EventTraceRecorder`, and parser modules.

Sources: [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214](), [apps/dojo/e2e/lib/event-trace-events.ts:3-215](), [apps/dojo/e2e/lib/event-trace-update.ts:1-225]()

---

## Implementation Details

### EventTraceRecorder Class

- Maintains ordered `streams: CapturedStream[]` [apps/dojo/e2e/lib/event-trace-recorder.ts:36]().
- Tracks active pending measurement promises [apps/dojo/e2e/lib/event-trace-recorder.ts:37]().
- Detects overlapping streams which are unsupported [apps/dojo/e2e/lib/event-trace-recorder.ts:38-41, 122-131]().
- Normalizes combined event sequences on read via `readJourney()` [apps/dojo/e2e/lib/event-trace-recorder.ts:122-141]().
- Enforces exactly one assertion per test, disallows late events post-assertion [apps/dojo/e2e/lib/event-trace-recorder.ts:178-181, 199-206]().
- Provides raw capture data for diagnostic artifact inspection [apps/dojo/e2e/lib/event-trace-recorder.ts:143-172]().
- Settles streams asynchronously with timeout and debounce delays [apps/dojo/e2e/lib/event-trace-recorder.ts:77-120]().

Instrumentation in tests calls:

```ts
recorder.observeStream({ url, body: sseBodyPromise });
await recorder.expectJourney(expectedEvents, assertEventsMatch);
await recorder.finalize({ testAlreadyFailed: false });
```

Sources: [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]()

### Normalization Algorithm Highlights

- Removes transport-specific `rawEvent` payloads unrelated to application state [apps/dojo/e2e/lib/event-trace-events.test.ts:49-74]().
- Identifies all generated ID fields by name (`toolCallId`, `runId`, etc.) and replaces them with stable IDs like `id-1` [apps/dojo/e2e/lib/event-trace-events.ts:20-41, 151-162]() [apps/dojo/e2e/lib/event-trace-events.test.ts:152-195]().
- Preserves references between IDs in nested structures (e.g., subagentRunId linked to parentToolCallId) [apps/dojo/e2e/lib/event-trace-events.test.ts:197-241]().
- Replaces volatile HTTP forwarded headers with stable tokens [apps/dojo/e2e/lib/event-trace-events.ts:58-63, 192-202]().
- Normalizes application context JSON in message contents.
- Collapses repeated identical `STATE_SNAPSHOT` events until a state change occurs [apps/dojo/e2e/lib/event-trace-events.test.ts:96-124]().

This produces a canonical form that is stable across test runs and deployments.

Sources: [apps/dojo/e2e/lib/event-trace-events.ts:3-215](), [apps/dojo/e2e/lib/event-trace-events.test.ts:1-252]()

### Assertion and Diffing

- Deep strict equality comparison ignoring raw transport fields.
- On mismatch, throws detailed assertion errors with formatted diff highlighting the path of the first difference and event type count differences.
- Rejects multiple candidates targeting same golden path [apps/dojo/e2e/lib/event-trace-recorder.ts:178-181]().
- Supports exporting update candidates in JSON to staging directories.

Sources: [apps/dojo/e2e/lib/event-trace-update.ts:1-225]()

### Event Trace Update Workflow

- CLI tool `update-event-traces.ts` parses command-line options for targeted updates.
- Runs selected event trace lanes (e.g., langgraph or strands) through backend servers.
- Captures resulting candidate events and writes JSON in staging dir.
- Validates candidate structure and uniqueness.
- Enables structured, auditable golden updates with reason messages [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:3-5]().

Sources: [apps/dojo/e2e/scripts/update-event-traces.ts:1-211](), [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-5]()

---

## Per-Integration Trace Specifications

The framework supports multiple integration "lanes" corresponding to different protocol adapter environments and language bindings.

Examples of event-trace spec files:

- `langgraphPythonTests/agenticChatPage.event-trace.ts`
- `langgraphFastAPITests/agenticChatMultimodalPage.event-trace.ts`
- `langgraphTypescriptTests/agenticChatMultimodalPage.event-trace.ts`

Each export defines one or more named journeys, representing canonical conversation or tool invocation scenarios.

These event trace specs serve as authoritative golden references for that integration's E2E tests.

Developers can easily update traces using the update script when legitimate changes occur:

```bash
pnpm -C apps/dojo/e2e ts-node scripts/update-event-traces.ts --integration langgraph --spec agenticChatPage --reason "Update due to agent interrupt handling fix"
```

Sources: [apps/dojo/e2e/scripts/update-event-traces.ts:1-211](), [apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts:1-10]()

---

## Summary Table of Key Files

| File Path | Responsibilities |
|-----------|------------------|
| `apps/dojo/e2e/lib/event-trace-events.ts` | Parsing and normalization of raw SSE AG-UI events [apps/dojo/e2e/lib/event-trace-events.ts:3-215]() |
| `apps/dojo/e2e/lib/event-trace-recorder.ts` | Capturing, settling, and aggregating SSE streams [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]() |
| `apps/dojo/e2e/lib/event-trace-update.ts` | Event trace assertion, diffing, and error reporting [apps/dojo/e2e/lib/event-trace-update.ts:1-225]() |
| `apps/dojo/e2e/scripts/update-event-traces.ts` | CLI tool for running lanes, capturing updates [apps/dojo/e2e/scripts/update-event-traces.ts:1-211]() |
| `apps/dojo/e2e/tests/*/*.event-trace.ts` | Per-integration golden event trace specifications [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-10]() |

Sources: [apps/dojo/e2e/lib/event-trace-events.ts:3-215](), [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214](), [apps/dojo/e2e/lib/event-trace-update.ts:1-225](), [apps/dojo/e2e/scripts/update-event-traces.ts:1-211](), [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-10]()

---

# References

- Event trace events parsing and normalization: [apps/dojo/e2e/lib/event-trace-events.ts:3-215]()
- Event trace recorder implementation: [apps/dojo/e2e/lib/event-trace-recorder.ts:33-214]()
- Trace assertion and diffing logic: [apps/dojo/e2e/lib/event-trace-update.ts:1-225]()
- Event trace update CLI workflow: [apps/dojo/e2e/scripts/update-event-traces.ts:1-211]()
- Example event trace golden spec: [apps/dojo/e2e/tests/langgraphPythonTests/agenticChatPage.event-trace.ts:1-150]()
- A2UI recovery trace example: [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiRecovery.event-trace.ts:1-10]()

---

