<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 6 Evals & Benchmarks · fetched 2026-11-13 -->

# Evals & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/benchmarks/README.md](apps/benchmarks/README.md)
- [apps/benchmarks/evals/author-000-imessage/CASE.ts](apps/benchmarks/evals/author-000-imessage/CASE.ts)
- [apps/benchmarks/evals/author-000-imessage/EVAL.ts](apps/benchmarks/evals/author-000-imessage/EVAL.ts)
- [apps/benchmarks/evals/author-001-weather-tool/EVAL.ts](apps/benchmarks/evals/author-001-weather-tool/EVAL.ts)
- [apps/benchmarks/evals/author-002-new-project/CASE.ts](apps/benchmarks/evals/author-002-new-project/CASE.ts)
- [apps/benchmarks/evals/author-002-new-project/EVAL.ts](apps/benchmarks/evals/author-002-new-project/EVAL.ts)
- [apps/benchmarks/lib/authoring-case.ts](apps/benchmarks/lib/authoring-case.ts)
- [apps/benchmarks/lib/benchmark-config.test.mjs](apps/benchmarks/lib/benchmark-config.test.mjs)
- [apps/benchmarks/lib/benchmark-config.ts](apps/benchmarks/lib/benchmark-config.ts)
- [apps/benchmarks/lib/experiment.ts](apps/benchmarks/lib/experiment.ts)
- [apps/benchmarks/lib/grader.ts](apps/benchmarks/lib/grader.ts)
- [apps/benchmarks/lib/load-authoring-case.test.mjs](apps/benchmarks/lib/load-authoring-case.test.mjs)
- [apps/benchmarks/package.json](apps/benchmarks/package.json)
- [apps/benchmarks/publish.mjs](apps/benchmarks/publish.mjs)
- [apps/benchmarks/run.mjs](apps/benchmarks/run.mjs)
- [apps/benchmarks/scripts/cost.mjs](apps/benchmarks/scripts/cost.mjs)
- [apps/benchmarks/scripts/export-results.mjs](apps/benchmarks/scripts/export-results.mjs)
- [apps/benchmarks/scripts/export-results.test.mjs](apps/benchmarks/scripts/export-results.test.mjs)
- [apps/docs/lib/evals/benchmark-results.json](apps/docs/lib/evals/benchmark-results.json)
- [apps/docs/lib/evals/results.ts](apps/docs/lib/evals/results.ts)
- [docs/evals/assertions.mdx](docs/evals/assertions.mdx)
- [docs/evals/cases.mdx](docs/evals/cases.mdx)
- [docs/evals/judge.mdx](docs/evals/judge.mdx)
- [docs/evals/overview.mdx](docs/evals/overview.mdx)
- [e2e/fixtures/agent-basic-runtime/evals/runtime/multi-turn-session.eval.ts](e2e/fixtures/agent-basic-runtime/evals/runtime/multi-turn-session.eval.ts)
- [e2e/fixtures/agent-skills/evals/skills/dynamic-skill-map.eval.ts](e2e/fixtures/agent-skills/evals/skills/dynamic-skill-map.eval.ts)
- [e2e/fixtures/agent-skills/evals/skills/dynamic-skill.eval.ts](e2e/fixtures/agent-skills/evals/skills/dynamic-skill.eval.ts)
- [e2e/fixtures/agent-tools/evals/dynamic-tools/multi-turn.eval.ts](e2e/fixtures/agent-tools/evals/dynamic-tools/multi-turn.eval.ts)
- [packages/eve/src/evals/assertions/run.test.ts](packages/eve/src/evals/assertions/run.test.ts)
- [packages/eve/src/evals/assertions/run.ts](packages/eve/src/evals/assertions/run.ts)
- [packages/eve/src/evals/context.ts](packages/eve/src/evals/context.ts)
- [packages/eve/src/evals/index.ts](packages/eve/src/evals/index.ts)
- [packages/eve/src/evals/match.ts](packages/eve/src/evals/match.ts)
- [packages/eve/src/evals/runner/execute-task.test.ts](packages/eve/src/evals/runner/execute-task.test.ts)
- [packages/eve/src/evals/session-content.ts](packages/eve/src/evals/session-content.ts)
- [packages/eve/src/evals/session.ts](packages/eve/src/evals/session.ts)
- [packages/eve/src/evals/types.ts](packages/eve/src/evals/types.ts)

</details>



This page provides a high-level overview of Eve's built-in **Evals Framework** and the **Authoring Benchmark Suite**, focusing on the design and relationship between evaluation definition, execution, and empirical benchmarking. It links to specialized child pages for in-depth details on authoring evals, running them, fixture catalogs, and benchmark authoring.

---

## Evaluation Framework (Evals)

Eve's **Evals Framework** is an internal system to test, validate, and monitor agent behavior by running usage scenarios as scripted tests. It uses the production-style agent runtime surface and durable session APIs to verify prompts, tool interactions, and conversation flows.

### Key Principles

- **Filesystem-First Authoring**: Eval definitions live under an `evals/` directory with `.eval.ts` suffixes, mapping file paths to eval IDs [packages/eve/src/evals/runner/discover.ts:7-22]().
- **Test Context (`t`)**: Each eval is authored as an async function with a `t` context (`EveEvalContext`) for driving sessions, sending messages, collecting assertions, and managing input requests [packages/eve/src/evals/context.ts:42-91]().
- **Deterministic & LLM-Assisted Judgments**: Assertions include hard gate checks (e.g., tool calls made) and soft judgments performed by judge models (separate LLMs analyzing subjective criteria) [packages/eve/src/evals/context.ts:35-40]().
- **Session-Driven Execution**: The eval drives one or more interactable sessions, capturing message streams and session lifecycle events to base the pass/fail criteria and generate rich diagnostic artifacts [packages/eve/src/evals/types.ts:92-141]().

### Evaluation Execution Architecture

```mermaid
%% Title: Evals Execution Architecture Bridging Natural Language and Code Entities
graph TD
    NL_Space["Natural Language Space"]
    Code_Space["Code Entity Space"]

    NL_Space -->|authored in| Eval_Def["defineEval() in *.eval.ts"]
    Eval_Def -->|imports| Eval_Runner["runEvals()"]
    Eval_Runner -->|invoked by| CLI["`eve eval` CLI"]
    Eval_Runner -->|starts| Dev_Server["createDevelopmentServer (local)"]
    Eval_Runner -->|or targets| Remote_Agent["Agent Runtime (URL)"]

    Eval_Runner -->|creates| Eval_Context["EveEvalContext (`t`)"]
    Eval_Context -->|drives| Session_Mgr["EvalSessionManager"]
    Session_Mgr -->|communicates via HTTP/WS| Agent_Process["Agent Runtime Process"]

    Agent_Process -->|emits| Event_Stream["MessageStreamEvent stream"]
    Event_Stream -->|validated by| Assertion_Collector["AssertionCollector"]
    Assertion_Collector -->|summarizes| Eval_Summary["EveEvalRunSummary"]

    style NL_Space fill:none,stroke-width:0
    style Code_Space fill:none,stroke-width:0
```

This structure ensures evals represent high-fidelity, reproducible interaction scenarios that run consistently both locally and on deployed agents in CI/CD.

For more details on authoring evals, assertion APIs, and dataset fan-out, see [Authoring Evals](#6.1). For executing evals via CLI and reports, see [Running & Reporting Evals](#6.2).

---

## Running & Reporting Evals

The eval framework is driven primarily via the CLI command `eve eval`. It handles:

- **Discovery & Filtering**: Evaluates all or targeted eval files, handling dataset expansions [packages/eve/src/evals/cli/eval.ts:48-53]().
- **Local vs. Remote Targeting**: Boots a local Nitro dev runtime or directs traffic to a remote Vercel or other URL [packages/eve/src/evals/cli/eval.ts:132-153]().
- **Concurrency & Timeout Controls**: Supports high concurrency with configurable timeouts per eval [packages/eve/src/evals/runner/execute-task.test.ts:44-152]().
- **Reporting & Strict Mode**: Enables different report formats, threshold-based exit codes (`--strict`), and integration with monitoring systems including a Datadog reporter fixture [packages/eve/src/evals/cli/eval.ts:184-187]().

### Reporting Conceptual Flow

```mermaid
%% Title: Eval CLI Execution & Reporting
flowchart LR
    CLI["`eve eval` CLI command"]
    CLI --> Discovery["Eval Discovery & Filtering"]
    Discovery --> Execution["Parallel Eval Execution"]
    Execution --> Reporting["Aggregate Results & Progress Reporting"]
    Reporting --> Output["Console / JUnit / JSON Outputs"]
    Reporting --> Monitoring["External Reporters (Datadog, etc)"]

    style CLI fill:none,stroke-width:0
```

The system also supports recording detailed session transcripts, tool calls, subagent delegations, and HITL (Human-in-the-Loop) input requests to provide visibility and actionable diagnostics for each run.

See [Running & Reporting Evals](#6.2) for a comprehensive guide to execution modes, CLI flags, and reporting options.

---

## E2E Fixtures Catalog

Eve's Evals framework is tightly integrated with end-to-end test fixtures under `e2e/fixtures/`. These fixtures:

- Cover agent capabilities such as tools, HITL flows, sandbox environments, subagent behavior, schedules, session limits, and extensions.
- Are automatically discovered by the eval runner.
- Enable complex scenario coverage and conformance checking in CI pipelines.

For a complete guide to fixture types, discovery, and provisioning, see [E2E Fixtures Catalog](#6.3).

---

## Authoring Benchmarks

Beyond evals, Eve maintains a dedicated benchmark suite under `apps/benchmarks`. Its purpose is to measure the performance, cost, and qualitative behavior of agents running real authoring cases over numerous models and treatments.

### Highlights

- **Benchmark Models**: A curated list of supported and candidate models, filtered by compatibility and platform harness ("OpenCode", "Claude Code", "Codex") [apps/benchmarks/lib/benchmark-config.ts:7-100]().
- **Representative Authoring Cases**: Real-world agent scenarios (weather tools, OpenAPI connections, conditional approvals, etc.) that capture common usage patterns.
- **Experiment Configs**: Programmatic configurations specifying revision, model, runs, evals, and runtime environment such as sandbox target or local [apps/benchmarks/lib/experiment.ts:10-46]().
- **Cost Accounting**: Estimated token consumption and API cost calculations based on published pricing, supporting normalized comparison between models [apps/benchmarks/scripts/cost.mjs:1-102]().
- **Result Export & Publication**: Automated scripts generate JSON summaries for integration into the docs site and external dashboards [apps/benchmarks/scripts/export-results.mjs:1-152]().

### Benchmark Experiment Flow

```mermaid
%% Title: Benchmark Experiment Setup & Execution
graph TD
    Config["Benchmark Config (model, runs, evals)"]
    Config --> Setup["Native Authoring Setup"]
    Setup --> Run["Run Eval Sessions"]
    Run --> Collect["Collect Metrics (duration, tokens, tool calls)"]
    Collect --> Export["Export Results"]
    Export --> Docs["Docs & Dashboards"]

    subgraph "Authoring Benchmark Models"
      Kimi_K3["moonshotai/kimi-k3 (OpenCode)"]
      Claude_Fable["anthropic/claude-fable-5.1 (Claude Code)"]
      GPT_Sol["openai/gpt-5.6-sol (Codex)"]
      ...MoreModels
    end

    Setup --> Kimi_K3
    Setup --> Claude_Fable
    Setup --> GPT_Sol
```

Benchmarks provide a quantitative baseline for progression and regression detection of key agent capabilities running various LLMs, guiding development investments and QA.

See [Authoring Benchmarks](#6.4) for advanced details on writing benchmark cases, experiments, and publishing results.

---

# Summary

| Topic                    | Purpose                                                     | Child Page                             |
|--------------------------|-------------------------------------------------------------|--------------------------------------|
| **Authoring Evals**      | Define evals with `defineEval`, test contexts, assertions   | [Authoring Evals](#6.1)               |
| **Running & Reporting**  | Execute evals via CLI, run locally or remote, report results| [Running & Reporting Evals](#6.2)     |
| **E2E Fixtures Catalog** | Explore the built-in fixtures driving e2e test coverage     | [E2E Fixtures Catalog](#6.3)          |
| **Authoring Benchmarks** | Manage large-scale benchmark experiments and cost metrics  | [Authoring Benchmarks](#6.4)          |

---

This architecture and tooling ensure that Eve agents are continuously validated in production-like environments, with automated metrics and benchmark results shaping development decisions.

---

# Additional Diagrams

### Map: Eval System—Natural Language to Core Code Entities

```mermaid
graph TB
    NL["Natural Language Testing Scenarios"]
    EvalDef["defineEval()"]
    TestFunc["async test(t) function"]
    Assertions["AssertionCollector"]
    Judge["Judge Model"]

    EvalDef --> TestFunc --> Assertions
    TestFunc --> Judge

    Code["Core Code Entities"]
    Discover["eval runner: discoverEvalFiles()"]
    Runner["runEvals()"]
    Context["EveEvalContext (t)"]
    SessionMgr["EvalSessionManager"]
    AgentRT["Agent Runtime HTTP/WS"]
    Events["MessageStreamEvent Stream"]

    Runner --> Context --> SessionMgr --> AgentRT
    AgentRT --> Events --> Assertions

    NL -->|authored evals| EvalDef
    EvalDef -->|imported by| Runner
```

### Benchmark Models & Harnesses Bridging Natural Language Terms to Code

```mermaid
graph LR
    NL_BM["Benchmark Models (Natural Names)"]
    Code_BM["Benchmark Configs & IDs"]

    NL_BM -->|"Kimi K3"|"kimi-k3"
    NL_BM -->|"Claude Fable 5.1"|"claude-fable-5-1"
    NL_BM -->|"GPT-5.6 Sol"|"gpt-5-6-sol"

    Code_BM["apps/benchmarks/lib/benchmark-config.ts"]
    NL_BM --> Code_BM
```

---

# Sources

- [packages/eve/src/evals/runner/discover.ts:7-22]()
- [packages/eve/src/evals/context.ts:21-103]()
- [packages/eve/src/evals/cli/eval.ts:48-53]()
- [packages/eve/src/evals/cli/eval.ts:132-160]()
- [packages/eve/src/evals/assertions/run.ts:92-117]()
- [packages/eve/src/evals/types.ts:90-141]()
- [packages/eve/src/evals/runner/execute-task.test.ts:44-152]()
- [apps/benchmarks/lib/benchmark-config.ts:1-100]()
- [apps/benchmarks/lib/experiment.ts:10-46]()
- [apps/benchmarks/scripts/cost.mjs:1-102]()
- [apps/benchmarks/scripts/export-results.mjs:1-152]()

---

