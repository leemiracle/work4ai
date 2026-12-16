<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 2 Core Evaluation System · fetched 2026-11-13 -->

# Core Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [site/docs/configuration/expected-outputs/deterministic.md](site/docs/configuration/expected-outputs/deterministic.md)
- [site/docs/configuration/expected-outputs/index.md](site/docs/configuration/expected-outputs/index.md)
- [site/docs/configuration/reference.md](site/docs/configuration/reference.md)
- [site/docs/usage/command-line.md](site/docs/usage/command-line.md)
- [src/app/src/pages/eval-creator/components/AssertsForm.tsx](src/app/src/pages/eval-creator/components/AssertsForm.tsx)
- [src/assertions/index.ts](src/assertions/index.ts)
- [src/commands/eval.ts](src/commands/eval.ts)
- [src/evaluator.ts](src/evaluator.ts)
- [src/evaluatorHelpers.ts](src/evaluatorHelpers.ts)
- [src/index.ts](src/index.ts)
- [src/main.ts](src/main.ts)
- [src/redteam/providers/bestOfN.ts](src/redteam/providers/bestOfN.ts)
- [src/types/index.ts](src/types/index.ts)
- [src/util/index.ts](src/util/index.ts)
- [src/util/transform.ts](src/util/transform.ts)
- [test/evaluator/basic.test.ts](test/evaluator/basic.test.ts)
- [test/evaluator/gradingConcurrency.test.ts](test/evaluator/gradingConcurrency.test.ts)
- [test/evaluator/repeatCache.test.ts](test/evaluator/repeatCache.test.ts)
- [test/evaluator/routing.test.ts](test/evaluator/routing.test.ts)
- [test/evaluator/runEval.test.ts](test/evaluator/runEval.test.ts)
- [test/evaluator/scenarios.test.ts](test/evaluator/scenarios.test.ts)
- [test/evaluatorHelpers-skiprender.test.ts](test/evaluatorHelpers-skiprender.test.ts)
- [test/evaluatorHelpers.test.ts](test/evaluatorHelpers.test.ts)
- [test/index.test.ts](test/index.test.ts)
- [test/redteam/providers/bestOfN.test.ts](test/redteam/providers/bestOfN.test.ts)
- [test/redteam/strategies/gcg.test.ts](test/redteam/strategies/gcg.test.ts)
- [test/redteam/strategies/likert.test.ts](test/redteam/strategies/likert.test.ts)
- [test/smoke/filters-and-flags.test.ts](test/smoke/filters-and-flags.test.ts)
- [test/types/index.test.ts](test/types/index.test.ts)
- [test/util/transform.test.ts](test/util/transform.test.ts)

</details>



This page provides an overview of the evaluation pipeline that powers promptfoo's LLM testing capabilities, tracing how a configuration file becomes a set of scored results. It covers the major components and their roles as they relate to each other.

For deeper coverage of individual subsystems, see:
- [Evaluation Engine](#2.1) — `Evaluator` class internals, concurrency, and progress tracking
- [Test Suite and Configuration](#2.2) — config file loading, merging, and the `TestSuite` type
- [Assertions and Grading](#2.3) — all assertion types and grading logic
- [Data Models and Persistence](#2.4) — the `Eval`/`EvalResult` database models
- [Utilities and Output Generation](#2.5) — prompt rendering, transforms, and output formats

---

## What the Core Evaluation System Does

The core evaluation system takes a `TestSuite` (a fully-resolved in-memory representation of a `promptfooconfig.yaml`) and executes a matrix of test cases: every configured **prompt** × every configured **provider** × every **test case** (and its variable combinations). For each cell in that matrix, it calls the provider API, applies output transforms, runs all assertions, and accumulates scored `EvaluateResult` objects. The system also handles concurrency control, rate limiting, progress reporting, caching, extension hooks, and result persistence.

---

## Top-Level Entry Points

There are two entry points depending on whether the caller is using the CLI or the Node.js library API.

| Entry point | File | Role |
|---|---|---|
| `evaluate()` (public) | [src/index.ts:63-63]() | Library API — entry point for programmatic usage |
| `evaluate()` (internal) | [src/evaluator.ts:901-1185]() | The core execution logic; creates the `Evaluator` instance and runs the eval loop |
| `doEval()` | [src/node/doEval.ts:441-653]() | CLI-side handler — resolves configs, handles CLI flags, and calls the internal `evaluate()` |

The public `evaluate()` in `src/index.ts` is the primary programmatic API [src/index.ts:63-63](). It delegates to the core `evaluate` function in the Node-specific entry point [src/index.ts:4-4]().

Sources: [src/index.ts:4-63](), [src/evaluator.ts:901-1185](), [src/node/doEval.ts:40-40]()

---

## Evaluation Pipeline

**Diagram: End-to-End Evaluation Pipeline**

```mermaid
flowchart TD
    A["promptfooconfig.yaml"] --> B["loadDefaultConfig()"]
    B --> C["UnifiedConfig"]
    C --> D["doEval() / resolveConfigs()"]
    D --> E["EvalRunError check"]
    E --> F["evaluate() in evaluator.ts"]

    F --> G["runExtensionHook('beforeAll')"]
    G --> H["Matrix Expansion:\nProviders x Prompts x Tests"]
    H --> I["async.queue(concurrency)"]

    I --> K["runEval() — single cell"]

    K --> K1["renderPrompt()"]
    K1 --> K2["ApiProvider.callApi()"]
    K2 --> K3["transform() — output mapping"]
    K3 --> K4["runAssertions()"]
    K4 --> K5["EvaluateResult"]

    K5 --> L["EvaluationStore.addResult()"]
    L --> M["selectMaxScore() comparison"]
    M --> N["runExtensionHook('afterAll')"]
    N --> O["writeOutput() — JSON, CSV, HTML"]
    N --> P["SQLite Persistence via Drizzle"]
```

Sources: [src/evaluator.ts:901-1185](), [src/main.ts:67-69](), [src/evaluatorHelpers.ts:21-21](), [src/matchers/comparison.ts:23-23](), [src/node/doEval.ts:7-7]()

---

## Key Code Entities

**Diagram: Core Code Entities and Their Relationships**

```mermaid
classDiagram
    class Evaluator {
        +stats: EvaluateStats
        +evaluate()
        -runEval()
    }

    class ProgressBarManager {
        -progressBar: SingleBar
        -isWebUI: boolean
        +increment()
        +stop()
    }

    class EvaluationStore {
        +addResult()
    }

    class EvaluateResult {
        +prompt: Prompt
        +vars: Vars
        +response: ProviderResponse
        +success: boolean
        +score: number
        +gradingResult: GradingResult
    }

    class GradingResult {
        +pass: boolean
        +score: number
        +reason: string
        +tokensUsed: TokenUsage
    }

    Evaluator --> EvaluationStore : "persists results via"
    Evaluator --> ProgressBarManager : "updates UI via"
    Evaluator --> EvaluateResult : "generates"
    EvaluateResult --> GradingResult : "contains"
```

Sources: [src/evaluator.ts:175-200](), [src/evaluator.ts:122-122](), [src/types/index.ts:325-346](), [src/types/index.ts:453-468]()

---

## Central Data Types

### `TestSuite`
`TestSuite` is the normalized in-memory form of a configuration file [src/types/index.ts:75-75](). It contains instantiated `providers`, processed `prompts`, and normalized `tests` (as `AtomicTestCase` objects).

### `UnifiedConfig`
The Zod-validated structure representing the `promptfooconfig.yaml` [src/types/index.ts:15-15]().

### `EvaluateResult`
The output of a single `runEval()` call [src/evaluator.ts:67-67](). It includes the final `prompt`, the `response` from the provider, and the `gradingResult`.

### `GradingResult`
The outcome of running assertions against a provider response [src/evaluator.ts:69-69](). It tracks whether the test passed, the numerical score, and token usage from model-graded assertions.

### `ResultFailureReason`
An enum identifying why a test failed [src/evaluator.ts:73-73]():
- `ASSERT`: Assertion failure.
- `ERROR`: Provider or system error.

Sources: [src/types/index.ts:1-209](), [src/evaluator.ts:60-80]()

---

## The `runEval()` Function

`runEval()` is the internal method in `Evaluator` that handles the execution of a single prompt/provider/test combination.

1. **Prompt Rendering**: Uses `renderPrompt()` to resolve variables and templates [src/evaluatorHelpers.ts:21-21]().
2. **Provider Call**: Invokes the `ApiProvider` via the `RateLimitRegistry` to manage throttling [src/evaluator.ts:37-39]().
3. **Output Transformation**: Applies `transform` logic to the raw provider response [src/util/transform.ts:112-112]().
4. **Assertion Execution**: Calls `runAssertions()` to process deterministic and model-graded checks [src/assertions/index.ts:13-13]().

Sources: [src/evaluator.ts:9-26](), [src/evaluatorHelpers.ts:21-21]()

---

## Concurrency and Rate Limiting

The `Evaluator` manages concurrency via `async.queue` [src/evaluator.ts:4-4](). It uses a `RateLimitRegistry` to prevent overwhelming providers.

- **Adaptive Concurrency**: The system can adjust the number of simultaneous requests based on provider feedback using an AIMD algorithm [src/evaluator.ts:39-41]().
- **ProgressBarManager**: Manages CLI progress bars [src/evaluator.ts:175-175]() or reports progress to the web UI.

Sources: [src/evaluator.ts:37-43](), [src/evaluator.ts:175-179]()

---

## Extension Hooks

The evaluation lifecycle includes several hooks for custom logic defined in `evaluatorHelpers.ts` [src/evaluatorHelpers.ts:31-37]():
- `beforeAll`: Runs once before the evaluation starts.
- `beforeEach`: Runs before each individual test case.
- `afterEach`: Runs after each individual test case.
- `afterAll`: Runs once after all tests have completed.

Sources: [src/evaluatorHelpers.ts:21-37](), [src/index.ts:31-37]()

---

## Result Persistence and Output

Evaluation results are stored in a SQLite database using the `EvaluationStore` interface [src/evaluator.ts:118-120]().
- **Database**: Managed via Drizzle ORM migrations triggered at startup [src/main.ts:64-64]().
- **Output Formats**: The CLI supports multiple output formats including JSON, CSV, YAML, and HTML via `writeOutput()` [src/util/index.ts:28-28]().
- **Binary Data**: Media assets (images, audio) generated by models are handled by the `extractor` [src/evaluator.ts:16-16]().

Sources: [src/main.ts:64-64](), [src/util/index.ts:24-29](), [src/evaluator.ts:16-24]()

---

