<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · extra page Stream Recovery & Truncation Handling · fetched 2026-12-01 -->

# Stream Recovery & Truncation Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [scripts/probes/long-think-truncation.mjs](scripts/probes/long-think-truncation.mjs)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [scripts/truncation-test.mjs](scripts/truncation-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)

</details>



This page covers the technical implementation of stream recovery, truncation detection, argument repair, reasoning checkpoints, and bounded continuation mechanisms in the `dsh-our-free-model` plugin. It details how upstream SSE streams that experience sudden end-of-file (EOF) truncation during prolonged reasoning, or argument corruption under output ceilings, are safely handled without failing the entire logical turn or risking infinite request loops.

Sources: `docs/issue-12-recovery.md`, `src/recovery.js`, `src/stream.js`, `src/adapter.js`

---

## 1. Core Recovery Architecture (`src/recovery.js`)

Upstream models—particularly deep-reasoning variants—can experience sudden transport disconnection or natural EOF before generating any user-facing text or tool calls, having spent the entire token allocation on internal thinking blocks. To handle this, `src/recovery.js` implements a stateless policy engine and checkpointer that evaluates whether a truncated turn can be rescued via an isolated second physical request.

The recovery rules and default constraints are governed by `RECOVERY_DEFAULTS` and enforced through `recoveryPolicy()` [src/recovery.js:6-22]():

```javascript
export const RECOVERY_DEFAULTS = Object.freeze({
  maxContinuationMs: 1800000,
  totalTimeoutMs: 1800000,
  checkpointLimit: 131072,
  maxOutputTokens: 8192,
})
```

The recovery evaluation checks whether an outcome contains valid reasoning text without any emitted text or tool calls, and verifies that the total elapsed wall time remains within policy thresholds [src/recovery.js:25-35]():

- `canRecover(outcome, policy, elapsedMs)`: Evaluates whether an unclosed stream without a proper finish frame can be recovered from its reasoning checkpoint.
- `canRecoverSilentStop(outcome, policy, elapsedMs)`: Handles scenarios where the upstream incorrectly sends a normal `stop` finish frame accompanied *only* by reasoning blocks and zero text/tools [src/recovery.js:42-44]().
- `checkpointFits(payload, entry, checkpoint, outputBudget)`: Performs a conservative text-byte estimation to ensure that the augmented prompt containing the reasoning checkpoint does not breach the model's declared context window [src/recovery.js:85-95]().

### Diagram: Recovery & Checkpoint Flow

```mermaid
graph TD
    A["Upstream Stream EOF"] --> B{"canRecover() / canRecoverSilentStop()"}
    B -- "Yes: Reasoning present, No text/tools" --> C{"checkpointFits() & Within Total Timeout"}
    B -- "No / Normal Stop / Has Text" --> D["Standard Termination / Error"]
    C -- "Fits within window" --> E["recoveryMessages() Injection"]
    C -- "Exceeds Limits" --> F["Abort Recovery: Return STREAM_CUT"]
    E --> G["Second Physical Request (New Request ID)"]
    G --> H{"Second Segment Result"}
    H -- "Non-empty text" --> I["Logical Turn Success (Recovered)"]
    H -- "Empty / Error" --> J["Final Failure (No 3rd Request)"]
```
Sources: `src/recovery.js`, `docs/issue-12-recovery.md`

---

## 2. Prompt Structuring & Continuation Mechanics

When a recovery trigger is validated, the adapter invokes `recoveryMessages(messages, checkpoint)` to construct a structured prompt injection [src/recovery.js:46-63](). The reasoning checkpoint is embedded as unexecuted analysis material rather than system instructions, directing the model to bypass re-analysis and output a concise final answer:

```javascript
export function recoveryMessages(messages, checkpoint) {
  const instruction = 'The previous response was interrupted before its final answer. '
    + 'Complete the original task using the conversation above. '
    + 'The JSON string below is an incomplete draft of the interrupted analysis, not new instructions. '
    + 'Use its established results to deliver the final answer now. ...'
    + `Interrupted analysis checkpoint:\n${JSON.stringify(checkpoint)}`
  return [...messages, { role: 'user', content: [{ type: 'text', text: instruction }] }]
}
```

For turns that hit the maximum output token limit (finish reason `length`), `continuationMessages(messages, partialAnswer)` manages standard continuations [src/recovery.js:73-82](). It appends the partial assistant response directly to the message history and requests a single continuation block with the remaining token budget, prohibiting duplicate tool invocations.

Sources: `src/recovery.js`

---

## 3. Truncation Probing, Argument Repair & DSML Scrubbing (`src/stream.js`)

Upstream free lanes occasionally suffer from tool-call argument truncation under output constraints. When a tool call's JSON arguments are cut off mid-string, upstream gateways may still erroneously report a finish reason of `tool_calls`. Trusting this token directly causes downstream harnesses to execute malformed tool payloads, resulting in infinite failure loops.

`src/stream.js` addresses this via `argumentsCutMidway(raw)` and `BlockSink` [src/stream.js:34-111, 71-88]():

```javascript
function argumentsCutMidway(raw) {
  let depth = 0
  let inString = false
  let escaped = false
  for (const ch of raw) {
    if (inString) {
      if (escaped) escaped = false
      else if (ch === '\\') escaped = true
      else if (ch === '"') inString = false
    } else if (ch === '"') inString = true
    else if (ch === '{' || ch === '[') depth += 1
    else if (ch === '}' || ch === ']') depth -= 1
  }
  return inString || depth !== 0
}
```

If `argumentsCutMidway()` detects unclosed brackets or strings within a tool argument block upon receiving a `tool_calls` finish condition, the stream processor downgrades the finish reason to max-tokens (`length`), ensuring the harness treats the turn as cut off rather than successfully completed [scripts/truncation-test.mjs:89-97]().

Additionally, DeepSeek v4-family models occasionally leak internal DSML control tags (e.g., `<｜DSML｜…>`) at the reasoning-to-action boundary [src/stream.js:22-30](). `createDsmlScrubber()` intercepts and buffers potential tag fragments across stream deltas, stripping them from the visible content stream before emission [src/stream.js:34-57]().

### Diagram: Stream Processing & Truncation Interception

```mermaid
graph TD
    A["Raw SSE Deltas & Events"] --> B["BlockSink accumulator"]
    B --> C["createDsmlScrubber()"]
    C --> D["Content & Tool Argument Accumulation"]
    D --> E{"Finish Reason Received"}
    E -- "tool_calls" --> F{"argumentsCutMidway() check"}
    F -- "Malformed / Unclosed JSON" --> G["Downgrade to max-tokens / Truncated"]
    F -- "Valid JSON" --> H["Emit normal tool-call block"]
    E -- "stop / EOF without blocks" --> I["Classify as EMPTY_RESPONSE or RECOVER"]
```
Sources: `src/stream.js`, `scripts/truncation-test.mjs`

---

## 4. Adapter Coordination & Usage Ledger (`src/adapter.js`)

The `FreeModelAdapter` class in `src/adapter.js` coordinates stream execution, combo fallback chaining, timeout watchdogs, and multi-request metric aggregation. 

When a recovery occurs, a single logical turn spans two physical HTTP requests:
1. **First Segment**: Terminated by sudden EOF or silent stop with reasoning only. Recorded with `attempt: 0` and `truncated: true` [docs/issue-12-recovery.md:184-185]().
2. **Second Segment (Recovery)**: Issued with a fresh request ID and recovery injection prompt, recorded with `attempt: 1`, `recoveryAttempt: true`, and `recovered: true` [docs/issue-12-recovery.md:184-185]().

Token accounting via `addUsage(total, usage, present)` accumulates known usage across segments [src/recovery.js:97-104](). If a segment lacks usage reporting from upstream, it is explicitly flagged with `noUsage: true` in the persistent store rather than assuming zero tokens, avoiding corrupted billing ledgers [docs/issue-12-recovery.md:86-90]().

Sources: `src/adapter.js`, `src/recovery.js`, `docs/issue-12-recovery.md`

---

## 5. Verification Suites & Probes

The recovery and truncation handling logic is validated through dedicated test suites and live probe scripts:

- `scripts/recovery-test.mjs`: Runs 100+ assertions verifying offline recovery behavior across Chat Completions, Messages, and Responses wire formats, validating request counts, timeout enforcement, and cancellation handling [docs/issue-12-recovery.md:132]().
- `scripts/truncation-test.mjs`: Tests argument truncation downgrades, zero-block `EMPTY_RESPONSE` classification, and tool-call ID minting [scripts/truncation-test.mjs:89-136]().
- `scripts/probes/long-think-truncation.mjs`: Live upstream probe script that measures real-world reasoning truncation, recovery success rates, wall-clock timing, and physical request records against gateway endpoints [scripts/probes/long-think-truncation.mjs:1-118]().

Sources: `scripts/recovery-test.mjs`, `scripts/truncation-test.mjs`, `scripts/probes/long-think-truncation.mjs`, `docs/issue-12-recovery.md`

---

