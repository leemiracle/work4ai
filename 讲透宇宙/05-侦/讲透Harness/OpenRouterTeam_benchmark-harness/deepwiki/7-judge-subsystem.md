<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 7 Judge Subsystem · fetched 2026-11-13 -->

# Judge Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmarks/draco/criteria.ts](src/benchmarks/draco/criteria.ts)
- [src/benchmarks/draco/parse-verdict.ts](src/benchmarks/draco/parse-verdict.ts)
- [src/benchmarks/draco/scorer-draco.ts](src/benchmarks/draco/scorer-draco.ts)

</details>



The **Judge Subsystem** provides a standardized infrastructure for "LLM-as-a-judge" evaluations. It allows benchmarks to programmatically invoke a secondary model (the judge) to evaluate the outputs of a primary model (the solver). This subsystem handles structured output parsing, retry logic, and integration with the benchmark execution loop.

## Overview and Implementation

The core of the subsystem is the `judgeCall` function, which wraps a model call with specific evaluation logic. It is primarily used by complex benchmarks like **Draco** to verify model artifacts against multi-stage criteria.

### Key Data Structures

The subsystem relies on several key types to define how a judge should behave and how its output should be processed.

| Entity | Description | Location |
| :--- | :--- | :--- |
| `JudgeConfig` | Configuration for the judge model, including temperature, reasoning effort, and timeouts. | [src/judge/types.ts:1-10]() |
| `JudgeCallSpec` | Defines the expected output format (often a JSON schema) and functions to parse the result or handle failures. | [src/judge/types.ts:12-25]() |
| `ParsedVerdict` | A tuple containing a `VerdictValue` (Met/Unmet) and a string justification. | [src/benchmarks/draco/parse-verdict.ts:6-9]() |

### Data Flow: Verdict Evaluation

The following diagram illustrates how a model's completion is passed to the Judge Subsystem to produce a final score.

**Judge Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Execution Space"
        A["TaskState (Model Output)"] --> B["judgeCall()"]
    end

    subgraph "Judge Subsystem (src/judge/)"
        B --> C["JudgeConfig"]
        B --> D["JudgeCallSpec"]
        C --> E["OpenRouterModel.generate()"]
        E --> F["Raw Text Response"]
        F --> G["parseVerdict()"]
    end

    subgraph "Verdict Space"
        G --> H["ParsedVerdict"]
        H --> I["VerdictValue (Met/Unmet)"]
        H --> J["Justification String"]
    end

    I --> K["Scorer (e.g., dracoScorer)"]
    K --> L["ScoreValue (Correct/Incorrect)"]
```
Sources: [src/judge/types.ts:1-25](), [src/benchmarks/draco/parse-verdict.ts:6-30](), [src/benchmarks/draco/scorer-draco.ts:13-72]()

---

## Judge Configuration and Execution

The `judgeCall` function is the primary entry point for evaluation. It takes a `JudgeConfig` and a `JudgeCallSpec` to perform the request.

### JudgeConfig Parameters
- **judgeModel**: The model ID used for judging (e.g., `gpt-4o`).
- **temperature**: Controls the randomness of the judge's evaluation.
- **reasoningEffort**: For models supporting reasoning tokens, defines the depth of thought.
- **timeoutMs**: The maximum time allowed for the judge to respond.
- **retry**: Retry strategy for failed judge calls.

### JudgeCallSpec and JSON Schema
The `JudgeCallSpec` often includes a JSON schema to ensure the judge returns structured data. For example, Draco uses this to ensure the judge provides both a binary verdict and a justification.

The `parseSingleVerdict` function in `src/benchmarks/draco/parse-verdict.ts` demonstrates how raw judge content is safely parsed:
1. It attempts to parse the content as JSON using `Either.try(() => JSON.parse(content))` [src/benchmarks/draco/parse-verdict.ts:12-12]().
2. It validates the object structure, ensuring the `verdict` key matches `VerdictValue.Met` or `VerdictValue.Unmet` [src/benchmarks/draco/parse-verdict.ts:20-23]().
3. It extracts the `justification` as a string [src/benchmarks/draco/parse-verdict.ts:24-28]().

Sources: [src/benchmarks/draco/parse-verdict.ts:11-30](), [src/judge/types.ts:1-25]()

---

## Use Case: Draco Benchmark

The Draco benchmark is the primary consumer of the Judge Subsystem. It uses a panel of judges to evaluate model outputs against a set of hierarchical criteria.

### Criteria Extraction
Draco extracts evaluation criteria from the sample metadata using `extractCriteria` [src/benchmarks/draco/criteria.ts:5-5](). It walks through sections and subsections to find `requirement` strings and their associated `weight` [src/benchmarks/draco/criteria.ts:22-57]().

### Scoring Logic (`dracoScorer`)
The `dracoScorer` function implements the `Scorer` interface for Draco. It performs the following steps:
1. **Metadata Retrieval**: Reads `criteria` and existing `verdicts` from the `TaskState` [src/benchmarks/draco/scorer-draco.ts:18-25]().
2. **Aggregation**: Calls `aggregateTaskScores` to calculate a `meanNormalized` score based on judge verdicts and criteria weights [src/benchmarks/draco/scorer-draco.ts:27-43]().
3. **Verdict Mapping**: If the `meanNormalized` score is $\ge 50$, the sample is marked as `ScoreValue.Correct` [src/benchmarks/draco/scorer-draco.ts:51-54]().
4. **Cost Tracking**: It calculates the `totalCost` by summing `generationCost` and `judgingCost` [src/benchmarks/draco/scorer-draco.ts:44-49]().

**Draco Scoring Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities (src/benchmarks/draco/)"
        CR["Criterion (interface)"]
        PV["ParsedVerdict (type)"]
        AS["aggregateTaskScores (fn)"]
        DS["dracoScorer (fn)"]
    end

    subgraph "Natural Language / Concepts"
        R["Requirement"] -- "maps to" --> CR
        J["Judge Justification"] -- "maps to" --> PV
        W["Weighted Average"] -- "calculated by" --> AS
        V["Final Verdict"] -- "output by" --> DS
    end

    CR --> AS
    PV --> AS
    AS --> DS
```
Sources: [src/benchmarks/draco/criteria.ts:5-58](), [src/benchmarks/draco/scorer-draco.ts:13-72](), [src/benchmarks/draco/parse-verdict.ts:6-9]()

### Handling Judge Failures
If a judge call fails or produces unparseable output, the `JudgeCallSpec` provides a `parseFailureFallback`. In Draco, this ensures that the benchmark can continue even if individual judge runs fail, marking those specific runs as failed in the `fullScore` explanation [src/benchmarks/draco/scorer-draco.ts:61-61]().

---

