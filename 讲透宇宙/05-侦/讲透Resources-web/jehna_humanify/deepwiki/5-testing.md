<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 5 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli_smoke.rs](tests/cli_smoke.rs)
- [tests/common/mod.rs](tests/common/mod.rs)

</details>



This page provides an overview of the testing infrastructure and methodologies used in the Humanify project. It explains the multi-layered approach to validating JavaScript de-minification, ranging from unit-level AST transformations to LLM-judged end-to-end scenarios. For specific information about the automated judging system, see [E2E Tests](#5.1). For details on CLI validation and internal logic mocking, see [Unit and Smoke Tests](#5.2).

## Testing Architecture

The Humanify project employs a multi-layered testing approach to ensure that the deobfuscation system works correctly across different LLM providers and with various JavaScript inputs.

### Code to Natural Language Mapping
The following diagram illustrates how internal code entities bridge the gap between raw source code and the natural language assessments provided by LLMs during testing.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Verdict["Verdict: EXCELLENT | GOOD | GIBBERISH | MINIFIED"]
        SystemPrompt["JUDGE_SYSTEM Instructions"]
    end

    subgraph "Code Entity Space"
        DSL["tests/common/mod.rs: DSL Helpers"]
        Judge["judge_with function"]
        LlmRenamer["LlmRenamer Struct"]
        Strategy["JsonStrategy Trait"]
        Binary["humanify CLI Binary"]
    end

    Binary -- "generates" --> JS[JavaScript Output]
    JS -- "input to" --> Judge
    SystemPrompt -- "configures" --> Judge
    Judge -- "uses" --> Strategy
    Strategy -- "returns" --> Verdict
    DSL -- "orchestrates" --> Binary
    DSL -- "calls" --> Judge
```
Sources: [tests/common/mod.rs:23-58](), [tests/common/mod.rs:162-180](), [tests/common/mod.rs:4-11]()

## Test Types

### Unit Tests
Unit tests validate individual components of the Humanify system, such as the `Renamer` logic and the `CollisionResolver`. A specialized `ScriptedStrategy` allows for deterministic testing of the `LlmRenamer` by mocking LLM responses without making network calls. For details, see [Unit and Smoke Tests](#5.2).

### CLI Smoke Tests
These tests use `assert_cmd` to invoke the `humanify` binary as a child process. They verify that CLI flags like `--verbose` and `--progress` correctly report status to `stderr` and that the binary handles unreachable providers gracefully by returning identity output.
Sources: [tests/cli_smoke.rs:11-23](), [tests/cli_smoke.rs:34-51]()

### End-to-End (E2E) Tests
E2E tests validate the complete flow by running the CLI on minified fixtures and using a "Judge" LLM to verify that the output is human-readable. The project uses a `Given-When-Then` DSL to structure these tests.

```mermaid
sequenceDiagram
    participant DSL as "E2E DSL"
    participant CLI as "humanify binary"
    participant Provider as "LLM Provider (e.g. OpenAI)"
    participant Judge as "LLM Judge (e.g. Qwen via Ollama)"
    
    DSL->>Judge: judge_says_minified(fixture)
    Judge-->>DSL: Verdict: MINIFIED
    DSL->>CLI: when(humanify().openai()...)
    CLI->>Provider: Request Renames
    Provider-->>CLI: JSON Names
    CLI-->>DSL: Unminified JS
    DSL->>Judge: judge_with(unminified_js)
    Judge-->>DSL: Verdict: EXCELLENT
    DSL->>DSL: then_judge_says_one_of(["EXCELLENT", "GOOD"])
```
Sources: [tests/common/mod.rs:4-11](), [tests/common/mod.rs:162-211]()

## Readability Assessment (The Judge)

A key aspect of the testing approach is the automated assessment of code readability. The system uses a `JudgeConfig` to define a separate LLM instance that evaluates the quality of the transformations.

| Verdict | Description |
|--------|-------------|
| **EXCELLENT** | Every identifier reads like normal, descriptive code. |
| **GOOD** | Most identifiers are descriptive; a few are vague but plausible. |
| **GIBBERISH** | Identifiers are sensible English but logically wrong (hallucinations). |
| **MINIFIED** | Identifiers are single letters or random-looking. |

Sources: [tests/common/mod.rs:25-29](), [tests/common/mod.rs:64-76]()

### Judge Implementation
The judge is implemented via the `judge_with` function, which wraps a `JsonStrategy` to enforce a specific JSON schema on the judge's response. It includes a retry mechanism with exponential backoff (starting at 5 seconds) to handle transient `429 Too Many Requests` errors from free-tier providers during CI.
Sources: [tests/common/mod.rs:162-180](), [tests/common/mod.rs:186-206]()

## Continuous Integration

Humanify uses GitHub Actions to run per-provider E2E workflows. Because some tests depend on local inference, the CI environment includes an `Ollama` setup to run the `qwen3.5:4b` model as a judge.

```mermaid
flowchart LR
    subgraph "CI Pipeline"
        CargoTest["cargo test"]
        Ollama["Ollama Service"]
        
        CargoTest -- "Spawns" --> CLI["humanify binary"]
        CLI -- "Network" --> CloudLLM["Cloud Provider (Anthropic/OpenAI)"]
        CargoTest -- "Validates" --> Ollama
    end
```
Sources: [tests/common/mod.rs:99-109](), [tests/common/mod.rs:78-81]()

## Test Fixtures

The testing infrastructure uses fixture files located in the `fixtures/` directory. These are typically minified JavaScript files that the `LlmRenamer` must transform into descriptive code. The DSL uses these via the `given("fixtures/...")` helper.
Sources: [tests/common/mod.rs:5]()

---

