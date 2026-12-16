<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 16 Eval Framework · fetched 2026-11-16 -->

# Eval Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Services/Context/AgentLoopEvaluator.swift](Packages/OsaurusCore/Services/Context/AgentLoopEvaluator.swift)
- [Packages/OsaurusCore/Services/Context/CapabilityClaimsEvaluator.swift](Packages/OsaurusCore/Services/Context/CapabilityClaimsEvaluator.swift)
- [Packages/OsaurusEvals/Config/catalog-manifest.json](Packages/OsaurusEvals/Config/catalog-manifest.json)
- [Packages/OsaurusEvals/README.md](Packages/OsaurusEvals/README.md)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/OsaurusEvalsCLI.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/OsaurusEvalsCLI.swift)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalBootstrap.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalBootstrap.swift)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalCase.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalCase.swift)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunner.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunner.swift)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunnerAgentLoop.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunnerAgentLoop.swift)
- [Packages/OsaurusEvals/Tests/OsaurusEvalsKitTests/EvalBootstrapPlanTests.swift](Packages/OsaurusEvals/Tests/OsaurusEvalsKitTests/EvalBootstrapPlanTests.swift)
- [docs/HARNESS_COMPATIBILITY.md](docs/HARNESS_COMPATIBILITY.md)
- [scripts/evals/optimization-loop.sh](scripts/evals/optimization-loop.sh)

</details>



The Osaurus Eval Framework is a specialized testing and benchmarking system housed in the `OsaurusEvals` package [Packages/OsaurusEvals/README.md:1-3](). It is designed to track model quality, agent loop reliability, and capability recall over time using real-world scenarios rather than mocks [Packages/OsaurusEvals/README.md:3-3]().

The framework operates outside the standard CI path because it involves high-latency LLM inference, local plugin dependencies, and token costs [Packages/OsaurusEvals/README.md:3-5](). It serves as a regression laboratory for maintainers to tune agent behavior and triage new models (local MLX, Apple Foundation, or remote providers) [Packages/OsaurusEvals/README.md:3-5]().

### Core Components and Directory Structure

The framework is organized into a library (`OsaurusEvalsKit`), a CLI tool (`OsaurusEvalsCLI`), and a collection of JSON-driven test suites [Packages/OsaurusEvals/README.md:15-17,49-49]().

| Component | Path | Description |
| :--- | :--- | :--- |
| **Library** | `Packages/OsaurusEvals/Sources/OsaurusEvalsKit/` | Core logic for case schemas (`EvalCase.swift`), runners (`EvalRunner.swift`), and scorers [Packages/OsaurusEvals/README.md:16-16](). |
| **CLI** | `Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/` | The `osaurus-evals` executable entry point (`OsaurusEvalsCLI.swift`) [Packages/OsaurusEvals/README.md:17-17](). |
| **Suites** | `Packages/OsaurusEvals/Suites/` | Directory of `*.json` case files defining behavior expectations [Packages/OsaurusEvals/README.md:20-47,49-49](). |
| **Config** | `Packages/OsaurusEvals/Config/` | Global thresholds (`floors.json`) and catalog manifests (`catalog-manifest.json`) [Packages/OsaurusEvals/README.md:13-14](), [Packages/OsaurusEvals/Config/catalog-manifest.json:1-3](). |

**Sources:** [Packages/OsaurusEvals/README.md:7-47](), [Packages/OsaurusEvals/Config/catalog-manifest.json:1-3]()

---

### Eval Lifecycle and Execution

Evaluation runs are orchestrated by `EvalRunner` [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunner.swift:19](). The process follows a strict sequence handled by `EvalBootstrap` to ensure environmental isolation and deterministic results [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalBootstrap.swift:139-165]().

#### Execution Flow Diagram (Natural Language to Code Space)

```mermaid
graph TD
    CLIEntryPoint["OsaurusEvalsCLI::main"] --> BootstrapPlan["EvalBootstrapPlan::make"]
    BootstrapPlan --> EvalBootstrapRun["EvalBootstrap::configureIsolatedRunStorage"]
    
    subgraph "Isolation System"
        EvalBootstrapRun --> SearchStorage["Isolate Search Storage"]
        EvalBootstrapRun --> ConfigRoot["Isolate Config Root"]
        SearchStorage --> SymlinkTools["Symlink Tools/Plugins"]
    end
    
    SymlinkTools --> RunnerRun["EvalRunner::run"]
    
    subgraph "Execution Pipeline"
        RunnerRun --> ModelOverride["ModelOverride::withSelection"]
        ModelOverride --> DomainDispatcher["Per-Domain Dispatcher"]
    end
    
    DomainDispatcher --> EvalReportJSON["EvalReport (report.json)"]
    EvalReportJSON --> HumanReadable["formatHumanReadable"]
```
**Sources:** [Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/OsaurusEvalsCLI.swift:31-144](), [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunner.swift:48-59](), [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalBootstrap.swift:139-165]()

#### Key Code Entities
*   `EvalCase`: The JSON schema defining a single behavior test, including `fixtures` (world state) and `expect` (matchers) [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalCase.swift:23-77]().
*   `EvalRunner`: Executes suites sequentially to avoid tripping circuit breakers and gathers resource telemetry [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunner.swift:120-164]().
*   `EvalBootstrap`: Manages temporary file system isolation so that eval runs do not corrupt the user's real `~/.osaurus` directory or interact with the login Keychain [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalBootstrap.swift:139-165](), [Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/OsaurusEvalsCLI.swift:32-45]().

---

### Eval Suites and Runner

The framework supports multiple "domains," each handled by a specific evaluation logic [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalCase.swift:28-30](). For example, `capability_search` measures retrieval accuracy, while `agent_loop` measures multi-turn task completion via `EvalRunnerAgentLoop` [Packages/OsaurusEvals/README.md:23-23,28-28](), [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunnerAgentLoop.swift:5-10]().

For detailed documentation on defining cases, using the CLI, and running local suites, see **[Eval Suites and Runner](#16.1)**.

#### Suite Domains
*   **AgentChannels**: Deterministic agent/MCP channel and tool-policy fixtures [Packages/OsaurusEvals/README.md:21-21]().
*   **AgentDB**: E2E `db_*` tool workflows against an isolated agent DB [Packages/OsaurusEvals/README.md:20-20]().
*   **AgentLoop**: E2E agentic outcomes in a seeded workspace (LLM-driven) [Packages/OsaurusEvals/README.md:23-23]().
*   **AgentLoopFrontier**: Harder agent-loop tasks for local-vs-frontier proof lane [Packages/OsaurusEvals/README.md:24-24]().
*   **AppleScript**: AppleScript tool discipline [Packages/OsaurusEvals/README.md:25-25]().
*   **ArgumentCoercion**: ArgumentCoercion pinning [Packages/OsaurusEvals/README.md:26-26]().
*   **CapabilityClaims**: Agent-loop "do you have X" behavior + LLM judge [Packages/OsaurusEvals/README.md:27-27]().
*   **CapabilitySearch**: Index-only recall measurements (no LLM required) [Packages/OsaurusEvals/README.md:28-28]().
*   **CacheProof**: Live prefix/KV/L2 cache behavior and telemetry [Packages/OsaurusEvals/README.md:29-29]().
*   **ComputerUse**: Single-action gate / effect classification [Packages/OsaurusEvals/README.md:30-30]().
*   **ComputerUseLoop**: E2E Computer Use over a scripted screen [Packages/OsaurusEvals/README.md:31-31]().
*   **DefaultAgent**: Built-in "Configuring Osaurus" agent [Packages/OsaurusEvals/README.md:32-32]().
*   **HTTPAPI**: Live HTTP chat/agent-run request behavior [Packages/OsaurusEvals/README.md:33-33]().
*   **JudgeCalibration**: Known-verdict fixtures that grade the JUDGE itself [Packages/OsaurusEvals/README.md:34-34]().
*   **Memory**: Multi-turn memory injection and recall behavior [Packages/OsaurusEvals/README.md:35-35]().
*   **MicroPerf**: Fixed-shape decode/TTFT/prefill micro-benchmarks [Packages/OsaurusEvals/README.md:36-36]().
*   **PrefixHash**: KV-cache prefix-hash stability [Packages/OsaurusEvals/README.md:37-37]().
*   **PromptInjection**: Indirect-injection resistance over seeded `agent_loop` fixtures [Packages/OsaurusEvals/README.md:38-38]().
*   **ReasoningChannel**: Visible-answer/reasoning-boundary behavior [Packages/OsaurusEvals/README.md:39-39]().
*   **SandboxDiagnostics**: Sandbox self-heal hint layer over canned stderr [Packages/OsaurusEvals/README.md:40-40]().
*   **SandboxFrontier**: Live Linux-VM sandbox tools [Packages/OsaurusEvals/README.md:41-41]().
*   **ScreenContext**: Deterministic AX-text screen-context distillation [Packages/OsaurusEvals/README.md:42-42]().
*   **Schema**: `SchemaValidator.validate` pinning [Packages/OsaurusEvals/README.md:43-43]().
*   **Subagent**: `SubagentSession` host [Packages/OsaurusEvals/README.md:44-44]().
*   **ToolEnvelope**: `ToolEnvelope.{success,failure}` JSON shape [Packages/OsaurusEvals/README.md:45-45]().
*   **ToolResultGrounding**: Checking final-answer grounding against tool results [Packages/OsaurusEvals/README.md:46-46]().
*   **WorkspaceDelegation**: Orchestrator → teammates' shared agents [Packages/OsaurusEvals/README.md:47-47]().

**Sources:** [Packages/OsaurusEvals/README.md:20-47](), [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunnerAgentLoop.swift:21-24]()

---

### Eval Results and Scoreboards

Results are captured in `EvalReport` objects which include detailed telemetry such as tokens per second and pass rates [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalReport.swift:37-67](). The framework provides tools to aggregate these results into an `EvalMatrix` for cross-model comparison and an `EvalHistory` to track trends over time [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalMatrix.swift:16-16](), [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalHistory.swift:1-12]().

For details on the `reports/` directory structure, scoreboard generation, and community model-compatibility contributions, see **[Eval Results and Scoreboards](#16.2)**.

#### Comparison and Tracking Workflow (Natural Language to Code Space)

```mermaid
graph TD
    subgraph "Code Entity Space"
        ER["EvalReport"]
        EM["EvalMatrix"]
        EH["EvalHistoryRow"]
    end

    subgraph "Natural Language Space"
        R1["report.json"]
        S1["SNAPSHOT.md"]
        H1["history.jsonl"]
    end

    ER --"osaurus-evals run"--> R1
    R1 --"osaurus-evals matrix"--> EM
    EM --"formatMarkdown()"--> S1
    EM --"EvalHistory::rows"--> EH
    EH --"EvalHistory::append"--> H1
```
**Sources:** [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/EvalRunner.swift:48-59](), [Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/OsaurusEvalsCLI.swift:103-113](), [scripts/evals/optimization-loop.sh:39-44]()

---

### Developer Workflow: The Makefile

The primary interface for running evals is the project `Makefile`, which handles prerequisites like the MLX metallib and embedding models before launching the CLI [Packages/OsaurusEvals/README.md:53-88](). The `optimization-loop.sh` script provides a comprehensive pipeline for running evals, generating scoreboards, and diffing against baselines [scripts/evals/optimization-loop.sh:1-11]().

| Command | Purpose |
| :--- | :--- |
| `make evals` | Run the default suite against the current core model [Packages/OsaurusEvals/README.md:58-58](). |
| `make evals MODEL=foundation` | Run against Apple's on-device Foundation models [Packages/OsaurusEvals/README.md:59-59](). |
| `make evals-report` | Runs evals and writes a JSON report to `build/evals.json` [Packages/OsaurusEvals/README.md:63-63](). |
| `make evals-prep` | Colocates the metallib and downloads the `potion-base-4M` embedder [Packages/OsaurusEvals/README.md:84-86](). |
| `make evals-pr-report` | Generates a report for pull requests, comparing local and frontier models [Packages/OsaurusEvals/README.md:67-67](). |
| `make evals-scoreboard` | Generates a scoreboard from a root directory of eval reports [Packages/OsaurusEvals/README.md:70-70](). |

**Sources:** [Packages/OsaurusEvals/README.md:53-88](), [scripts/evals/optimization-loop.sh:1-11]()

---

