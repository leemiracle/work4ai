<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · extra page Eval Harness & LLM Judge · fetched 2026-11-19 -->

# Eval Harness & LLM Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/test/fixtures/qa-eval-checkout.html](browse/test/fixtures/qa-eval-checkout.html)
- [browse/test/fixtures/qa-eval-spa.html](browse/test/fixtures/qa-eval-spa.html)
- [browse/test/fixtures/qa-eval.html](browse/test/fixtures/qa-eval.html)
- [model-overlays/opus-4-7.md](model-overlays/opus-4-7.md)
- [scripts/eval-compare.ts](scripts/eval-compare.ts)
- [scripts/eval-list.ts](scripts/eval-list.ts)
- [scripts/eval-summary.ts](scripts/eval-summary.ts)
- [scripts/eval-watch.ts](scripts/eval-watch.ts)
- [scripts/preflight-agent-sdk.ts](scripts/preflight-agent-sdk.ts)
- [scripts/resolvers/model-overlay.ts](scripts/resolvers/model-overlay.ts)
- [test/agent-sdk-runner.test.ts](test/agent-sdk-runner.test.ts)
- [test/benchmark-cli.test.ts](test/benchmark-cli.test.ts)
- [test/eval-list-cli.test.ts](test/eval-list-cli.test.ts)
- [test/fixtures/eval-baselines.json](test/fixtures/eval-baselines.json)
- [test/fixtures/overlay-nudges.ts](test/fixtures/overlay-nudges.ts)
- [test/fixtures/qa-eval-checkout-ground-truth.json](test/fixtures/qa-eval-checkout-ground-truth.json)
- [test/fixtures/qa-eval-ground-truth.json](test/fixtures/qa-eval-ground-truth.json)
- [test/fixtures/qa-eval-spa-ground-truth.json](test/fixtures/qa-eval-spa-ground-truth.json)
- [test/fixtures/review-eval-vuln.rb](test/fixtures/review-eval-vuln.rb)
- [test/helpers/agent-sdk-runner.ts](test/helpers/agent-sdk-runner.ts)
- [test/helpers/claude-pty-runner.ts](test/helpers/claude-pty-runner.ts)
- [test/helpers/claude-pty-runner.unit.test.ts](test/helpers/claude-pty-runner.unit.test.ts)
- [test/helpers/e2e-helpers.ts](test/helpers/e2e-helpers.ts)
- [test/helpers/eval-store.test.ts](test/helpers/eval-store.test.ts)
- [test/helpers/eval-store.ts](test/helpers/eval-store.ts)
- [test/helpers/gemini-session-runner.test.ts](test/helpers/gemini-session-runner.test.ts)
- [test/helpers/gemini-session-runner.ts](test/helpers/gemini-session-runner.ts)
- [test/helpers/llm-judge.ts](test/helpers/llm-judge.ts)
- [test/helpers/observability.test.ts](test/helpers/observability.test.ts)
- [test/helpers/providers/gemini.test.ts](test/helpers/providers/gemini.test.ts)
- [test/helpers/providers/gemini.ts](test/helpers/providers/gemini.ts)
- [test/helpers/session-runner.ts](test/helpers/session-runner.ts)
- [test/session-runner-timeout.test.ts](test/session-runner-timeout.test.ts)
- [test/skill-e2e-benchmark-providers.test.ts](test/skill-e2e-benchmark-providers.test.ts)
- [test/skill-e2e-plan-ceo-plan-mode.test.ts](test/skill-e2e-plan-ceo-plan-mode.test.ts)
- [test/skill-e2e-plan-design-plan-mode.test.ts](test/skill-e2e-plan-design-plan-mode.test.ts)
- [test/skill-e2e-plan-devex-plan-mode.test.ts](test/skill-e2e-plan-devex-plan-mode.test.ts)
- [test/skill-e2e-plan-eng-plan-mode.test.ts](test/skill-e2e-plan-eng-plan-mode.test.ts)
- [test/skill-llm-eval.test.ts](test/skill-llm-eval.test.ts)
- [test/touchfiles.test.ts](test/touchfiles.test.ts)

</details>



This page provides a detailed technical overview of gstack's evaluation infrastructure. It covers the core test session orchestration via the session-runner and PTY runners, the storage and comparison of eval results through the eval-store, the innovative use of LLMs as judges for skill documentation quality, ground-truth fixtures for verification, provider adapters supporting multiple LLM hosts, and the CLI tooling for managing and reviewing evaluation runs.

---

## 1. Overview of the Eval Harness

At the heart of gstack's evaluation system lies the **session-runner**, a robust test executor responsible for spawning AI skill tests, capturing their output, and orchestrating tool calls. It supports multiple execution modalities including subprocess-based Claude CLI sessions and real PTY sessions for interactive plan-mode tests.

### 1.1 Session-Runner

- **Subprocess runner**: For typical skill E2E tests, a Claude CLI subprocess is spawned with promiscuous input via stdin and NDJSON event output streamed in real-time for transcript generation and progress tracking.
- **PTY runner**: For plan-mode tests requiring interactive terminal UIs (not capturable by SDK or usual CLI), a real pseudo-terminal (PTY) is spawned using Bun's native PTY spawn options, capturing both the raw ANSI output and providing programmatic control over interaction (sending keys, parsing visible screen text, etc.).

The session-runner is responsible for:

- Managing test lifecycle and timeouts.
- Writing heartbeat files for live status tracking.
- Streaming progress logs in human-readable format.
- Capturing transcripts, tool call details, and error diagnostics.
- Managing atomic writes to NDJSON files for test replay and debugging.
- Supporting hermetic environments for isolated runs.

This infrastructure allows robust, reproducible test runs with detailed observability [test/helpers/session-runner.ts:1-176]().

#### Session Runner Data Flow Mermaid Diagram

```mermaid
flowchart LR
  CLI_Input["Test Prompt/Input"] -->|stdin| SessionRunner["session-runner.ts"]
  SessionRunner -->|spawn| ClaudeCLI["claude -p CLI subprocess"]
  ClaudeCLI -->|NDJSON streaming| SessionRunner
  SessionRunner -->|parse & accumulate| TranscriptStore["Transcript & Tool Calls"]
  SessionRunner -->|write| NDJSONFile["_partial-<test>.ndjson"]
  SessionRunner -->|write| HeartbeatFile["~/.gstack-dev/e2e-live.json"]
  SessionRunner -->|write| ProgressLog["progress.log per runId"]
  SessionRunner -->|finalize| EvalCollector["EvalCollector (eval-store.ts)"]

  style CLI_Input fill:#f9f,stroke:#333,stroke-width:1px
```

### 1.2 PTY Runner for Plan Mode

The PTY runner enables end-to-end testing of plan-mode skills that use terminal-native interaction patterns bypassing the AskUserQuestion tool. It launches a `claude` binary with a terminal attached, parses VT-encoded frames to observe rendering and cursor states, and drives interaction via key sends (e.g., Enter, Up, Down).

This approach allows tests on native confirmation UIs, multi-choice lists, and dialog flows that cannot be exercised through conventional SDK calls.

Key capabilities include:

- ANSI VT escape sequence stripping and viewport extraction for visible text.
- Instrumentation spots to track plan approval readiness, navigation, and file permission epochs.
- Extensions for autoplan artifact approvals and native auto-decisions.

This runner is implemented using Bun's built-in terminal spawn support and custom VT parsing [test/helpers/claude-pty-runner.ts:1-141]().

---

## 2. Eval Store: Persistence and Comparison

gstack handles evaluation data persistence and comparison via the `EvalCollector` class in `eval-store.ts`. It accumulates test results during a test run, writes partial and final JSON snapshot files in the user's project directory (`~/.gstack/projects/$SLUG/evals/`), and manages deltas for regression or improvement detection across runs.

### 2.1 Eval Data Model

- Each test result is recorded with metadata including:
  - Test name, suite, tier (`e2e` or `llm-judge`).
  - Pass/fail status, duration, cost, exit reason.
  - Detailed transcripts, tokens, browse errors, and tool calls when available.
  - Judge scores from LLM assessments.
  - Metrics like false positives, detection rates, and evidence quality.
  - Diff harvest data (e.g., files changed, insertions, deletions).

- The entire run summary captures aggregate statistics: total tests, passed/failed counts, total cost/duration, and timing snapshots.

### 2.2 File Management and Sharding

- Finalized eval JSON files use timestamps to uniquely identify runs.
- Partial files (`_partial-e2e.json`) are written incrementally for observability and resilience.
- Shards with slugs can isolate parallel runs per test category.

### 2.3 Comparison and Delta Analysis

- `eval-compare.ts` uses stored results to compute improvement/regression deltas.
- Output includes tool call counts, durations, status changes per test, and total cost/duration differences.

These features enable historical tracking of test stability and performance, and assist in continuous quality control [test/helpers/eval-store.ts:1-184]().

---

## 3. LLM-as-Judge Scoring

Unique to gstack's eval harness is the concept of the **LLM Judge**, where an LLM such as Anthropic's Claude is used not as a skill performer but as an evaluator of generated skill documentation quality.

### 3.1 Purpose and Scope

- The LLM judge evaluates *SKILL.md* generated command documentation.
- It scores clarity, completeness, and actionability for downstream AI consumption.
- This automatic quality gating reduces manual review for doc coverage and assists continuous refinement.

### 3.2 Judge Implementation

- Uses Anthropic's API directly for evaluation requests (no use of Agent SDK).
- Judges full or sliced skill reference markdown sections, ensuring non-trivial content for context.
- Test harness defines:
  - Input prompts that embed doc sections.
  - Scoring rubric based on output for three core attributes.
  - Thresholds for passing tests.
- Outputs numeric scores and judge reasoning that are stored alongside normal test results.

### 3.3 Test Selection and Execution

- LLM Judge tests are gated by `EVALS=1` and `ANTHROPIC_API_KEY`.
- Diff-based selection is performed using `LLM_JUDGE_TOUCHFILES` to run only affected tests during commits.
- Scores are reported with cost estimates and timeouts.

This methodology provides automated semantic quality assessment elevating documentation standards [test/skill-llm-eval.test.ts:1-153]().

---

## 4. Ground-Truth Fixtures

For accuracy and verification of evaluation results, gstack includes ground-truth fixtures that represent known good outputs against which new test runs can be compared. These fixtures are typically JSON files containing expected eval outputs or transcript snippets.

Fixtures feed into:

- The eval-store comparisons.
- Regression detection for false positives and missed bug cases.
- Baseline scoring in LLM judge tests.

These allow stable incremental improvements and alert on evaluation drift [test/fixtures/qa-eval-ground-truth.json].

---

## 5. Provider Adapters: Multi-Host LLM Support

The eval system supports multiple LLM providers via **provider adapters**, pluggable classes that encapsulate the invocation, stream parsing, and result normalization of distinct LLM CLIs or APIs.

### 5.1 Gemini Provider Adapter

- Wraps the Google Gemini CLI (`gemini` binary).
- Parses NDJSON stream outputs including `init`, `message`, `tool_use`, and `result` events.
- Handles legacy and current output formats gracefully.
- Provides availability checks for CLI presence and authentication.
- Runs Gemini commands with standard headless flags and environment management.
- Extracts token counts and tool usage for cost estimation.

This adapter ensures Gemini integration fits seamlessly with the gstack eval framework [test/helpers/providers/gemini.ts:1-172]().

---

## 6. CLI Utilities for Eval Management

gstack includes several CLI binaries/scripts to support working with evaluation data efficiently:

### 6.1 `eval-list` (scripts/eval-list.ts)

- Lists past eval runs with filtering by branch and tier.
- Supports limiting output count.
- Displays run metadata such as timestamp, pass/fail count, cost, and test turns.
- Reads from the project eval directory or legacy fallback.
- Presents a sorted summary table with total statistics.

Usage: 

```bash
bun run eval:list [--branch <name>] [--tier e2e|llm-judge] [--limit N]
```

### 6.2 `eval-watch` (scripts/eval-watch.ts)

- Live terminal dashboard for E2E tests.
- Reads heartbeat (`e2e-live.json`) and partial results during a running test session.
- Refreshes every second with:
  - Current running test status.
  - Completed test summaries.
  - Elapsed times, costs, and warnings on staleness.
- Supports a `--tail` option to show recent progress.log lines.

This allows real-time monitoring of ongoing evaluation jobs [scripts/eval-watch.ts:1-181]().

### 6.3 Other CLI utilities (not shown here) include:

- `eval-summary` for detailed summaries of runs.
- `eval-compare` for historical delta comparisons.

---

## 7. Integration of Components and Data Flow

The full evaluation flow connects multiple components:

- Test definitions invoke **session-runner** (via subprocess or PTY).
- Session-runner captures output, tool calls, and errors.
- Eval results get forwarded to **EvalCollector** which stores partial and final JSON.
- LLM Judge tests call specialized adapters (e.g., Anthropic) via `llm-judge.ts`.
- Results are persisted in project-scoped or legacy eval directories.
- CLI utilities enable listing, watching, and comparing eval data.
- Provider adapters abstract LLM-specific details for Gemini, Claude, and others.

### Natural Language to Code Entity Mapping Diagram

```mermaid
graph LR
  NL["Natural Language Eval System"] -->|Executes| SessionRunner["SessionRunner (test/helpers/session-runner.ts)"]
  NL -->|Interactive plan-mode tests use| PTYRunner["PTY Runner (test/helpers/claude-pty-runner.ts)"]
  SessionRunner -->|Writes results to| EvalStore["EvalCollector (test/helpers/eval-store.ts)"]
  EvalStore -->|Fed into| EvalCLI["Eval CLI tools: eval-list, eval-watch (scripts/eval-list.ts, scripts/eval-watch.ts)"]
  LLMJudge["LLM Judge (test/skill-llm-eval.test.ts & helpers/llm-judge)"] -->|Uses| EvalStore
  LLMJudge -->|Calls| AnthropicAPI["Anthropic API"]
  ProviderAdapters["Provider Adapters (test/helpers/providers/)"] -->|Wrap| LLMCLIs["LLM CLI wrappers: gemini, claude, etc."]
  SessionRunner -->|Spawns subprocesses via| LLMCLIs
```

### Components to Code Classes & Functions Mapping

```mermaid
flowchart TB
  subgraph "Session Execution"
    sessionRunnerClass["SessionRunner class & helpers\n(test/helpers/session-runner.ts)"]
    ptyRunnerClass["ClaudePtyRunner class\n(test/helpers/claude-pty-runner.ts)"]
  end
  subgraph "Persistence & Comparison"
    evalCollectorClass["EvalCollector class\n(test/helpers/eval-store.ts)"]
    evalCompareCLI["eval-compare CLI\n(scripts/eval-compare.ts)"]
  end
  subgraph "LLM Judges"
    llmJudgeFunc["judge(), callJudge() functions\n(test/helpers/llm-judge.ts)"]
  end
  subgraph "Provider Adapters"
    geminiAdapterClass["GeminiAdapter class\n(test/helpers/providers/gemini.ts)"]
  end
  subgraph "CLI Interfaces"
    evalListCLI["eval-list CLI\n(scripts/eval-list.ts)"]
    evalWatchCLI["eval-watch CLI\n(scripts/eval-watch.ts)"]
  end

  sessionRunnerClass -->|runs via| geminiAdapterClass
  sessionRunnerClass -->|runs via| llmJudgeFunc
  sessionRunnerClass -->|writes to| evalCollectorClass
  evalCollectorClass -->|read by| evalListCLI
  evalCollectorClass -->|read by| evalWatchCLI
  llmJudgeFunc -->|calls API| Anthropic[("Anthropic API")]
```

---

## Summary

The gstack evaluation infrastructure provides a sophisticated, modular environment for running automated end-to-end tests of AI skills, persisting and comparing results, and employing LLMs as semantic judges of documentation quality. Provider adapters enable seamless multi-host testing. CLI tools support operational control and observability for test runs.

This combination ensures continuous feedback for skill development while supporting rigorous audit trails and test stability monitoring.

---

## Sources

- `test/helpers/session-runner.ts:1-176`  
- `test/helpers/claude-pty-runner.ts:1-141`  
- `test/helpers/eval-store.ts:1-184`  
- `test/skill-llm-eval.test.ts:1-153`  
- `test/helpers/providers/gemini.ts:1-172`  
- `scripts/eval-list.ts:1-124`  
- `scripts/eval-watch.ts:1-181`

---

