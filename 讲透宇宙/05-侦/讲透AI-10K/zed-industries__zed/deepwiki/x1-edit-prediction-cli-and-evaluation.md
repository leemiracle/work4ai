<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · extra page Edit Prediction CLI and Evaluation · fetched 2026-11-19 -->

# Edit Prediction CLI and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/edit_prediction/Cargo.toml](crates/edit_prediction/Cargo.toml)
- [crates/edit_prediction/src/example_spec.rs](crates/edit_prediction/src/example_spec.rs)
- [crates/edit_prediction/src/metrics.rs](crates/edit_prediction/src/metrics.rs)
- [crates/edit_prediction/src/udiff.rs](crates/edit_prediction/src/udiff.rs)
- [crates/edit_prediction_cli/Cargo.toml](crates/edit_prediction_cli/Cargo.toml)
- [crates/edit_prediction_cli/src/anthropic_client.rs](crates/edit_prediction_cli/src/anthropic_client.rs)
- [crates/edit_prediction_cli/src/example.rs](crates/edit_prediction_cli/src/example.rs)
- [crates/edit_prediction_cli/src/format_prompt.rs](crates/edit_prediction_cli/src/format_prompt.rs)
- [crates/edit_prediction_cli/src/load_project.rs](crates/edit_prediction_cli/src/load_project.rs)
- [crates/edit_prediction_cli/src/main.rs](crates/edit_prediction_cli/src/main.rs)
- [crates/edit_prediction_cli/src/metrics.rs](crates/edit_prediction_cli/src/metrics.rs)
- [crates/edit_prediction_cli/src/openai_client.rs](crates/edit_prediction_cli/src/openai_client.rs)
- [crates/edit_prediction_cli/src/predict.rs](crates/edit_prediction_cli/src/predict.rs)
- [crates/edit_prediction_cli/src/progress.rs](crates/edit_prediction_cli/src/progress.rs)
- [crates/edit_prediction_cli/src/prompts/qa.md](crates/edit_prediction_cli/src/prompts/qa.md)
- [crates/edit_prediction_cli/src/prompts/repair.md](crates/edit_prediction_cli/src/prompts/repair.md)
- [crates/edit_prediction_cli/src/pull_examples.rs](crates/edit_prediction_cli/src/pull_examples.rs)
- [crates/edit_prediction_cli/src/qa.rs](crates/edit_prediction_cli/src/qa.rs)
- [crates/edit_prediction_cli/src/reorder_patch.rs](crates/edit_prediction_cli/src/reorder_patch.rs)
- [crates/edit_prediction_cli/src/repair.rs](crates/edit_prediction_cli/src/repair.rs)
- [crates/edit_prediction_cli/src/retrieve_context.rs](crates/edit_prediction_cli/src/retrieve_context.rs)
- [crates/edit_prediction_cli/src/score.rs](crates/edit_prediction_cli/src/score.rs)
- [crates/edit_prediction_cli/src/split_commit.rs](crates/edit_prediction_cli/src/split_commit.rs)
- [crates/edit_prediction_cli/src/synthesize.rs](crates/edit_prediction_cli/src/synthesize.rs)
- [crates/edit_prediction_metrics/LICENSE-GPL](crates/edit_prediction_metrics/LICENSE-GPL)
- [crates/edit_prediction_ui/src/edit_prediction_ui.rs](crates/edit_prediction_ui/src/edit_prediction_ui.rs)

</details>



This page documents the architecture and implementation of `edit_prediction_cli` (`ep`), Zed's offline evaluation, dataset generation, model validation, and continuous integration harness for the inline edit prediction system (Zeta). It covers example capture and Snowflake pulling, context retrieval, prompt formatting, multi-provider prediction execution, automated scoring via the `edit_prediction_metrics` crate, and repair/QA workflows.

---

## 1. CLI Architecture and Execution Flow

The `edit_prediction_cli` crate provides the `ep` command-line executable defined in `[crates/edit_prediction_cli/src/main.rs:1-73]()`. It manages dataset processing, concurrency control, repository grouping, and subcommands for reading, formatting, predicting, scoring, and repairing edit prediction evaluation examples.

Global arguments and execution configurations are managed via the `EpArgs` struct `[crates/edit_prediction_cli/src/main.rs:71-115]()`. This struct handles parallelism limits (`max_parallelism`), repository grouping (`group_by_repo`), limits and offsets, filters by name or repository, and handling rules for failed evaluation runs (`FailedHandling` `[crates/edit_prediction_cli/src/main.rs:119-128]`, which supports keeping, skipping, or omitting failed example output).

### Evaluation Pipeline Data Flow

The following diagram bridges user-facing evaluation steps (Natural Language Space) to their corresponding implementation entry points and data structures in the codebase (Code Entity Space).

```mermaid
graph TD
    DatasetIngestion["Dataset Ingestion"] --> ContextRetrieval["Context Retrieval"]
    ContextRetrieval --> PromptFormatting["Prompt Formatting"]
    PromptFormatting --> ModelPrediction["Model Prediction"]
    ModelPrediction --> ScoringAndMetrics["Scoring and Metrics"]
    ScoringAndMetrics --> RepairAndQA["Repair and QA"]

    DatasetIngestion --> pull_examples["pull_examples::fetch_examples_with_query"]
    ContextRetrieval --> retrieve_context["retrieve_context::run_context_retrieval"]
    PromptFormatting --> format_prompt["format_prompt::run_format_prompt"]
    ModelPrediction --> predict["predict::run_prediction"]
    ScoringAndMetrics --> score["score::run_scoring"]
    RepairAndQA --> repair["repair::build_repair_message"]
```

Sources: `[crates/edit_prediction_cli/src/main.rs:71-128]`, `[crates/edit_prediction_cli/src/format_prompt.rs:29-141]`, `[crates/edit_prediction_cli/src/predict.rs:33-117]`, `[crates/edit_prediction_cli/src/score.rs:24-161]`

---

## 2. Example Structure and Snowflake Ingestion

Evaluation examples are represented by the `Example` struct defined in `[crates/edit_prediction_cli/src/example.rs:21-54]()`. An `Example` encapsulates an underlying `ExampleSpec` (repository URL, commit SHA, cursor path, expected patches, edit history), prompt inputs (`Zeta2PromptInput`), rendered prompts (`ExamplePrompt`), model predictions (`ExamplePrediction`), and computed scores (`ExampleScore`).

Inputs to the CLI can be read from local files (`.json`, `.jsonl`, or `.md`) or pulled directly from Snowflake telemetry tables using specialized timestamp specifiers parsed in `[crates/edit_prediction_cli/src/pull_examples.rs:47-90]()`.

### Snowflake Input Specifiers

Supported input tokens include:
- `captured-after:{timestamp}`: Fetches examples captured via the user-facing "Capture Edit Prediction Example" action `[crates/edit_prediction_cli/src/pull_examples.rs:47-49]`.
- `rejected-after:{timestamp}`: Fetches predictions shown to users but explicitly rejected `[crates/edit_prediction_cli/src/pull_examples.rs:57-64]`, used for Direct Preference Optimization (DPO).
- `settled-after:{timestamp}`: Fetches examples from the background edit prediction settled stream `[crates/edit_prediction_cli/src/pull_examples.rs:73-75]`.
- `rated-after:{timestamp}`: Fetches user-rated predictions from the rate completions modal, mapping positive ratings to expected patches and negative ratings to rejected patches `[crates/edit_prediction_cli/src/pull_examples.rs:77-90]`.

The ingestion engine executes SQL queries against Snowflake with asynchronous polling support (`run_sql_with_polling` in `[crates/edit_prediction_cli/src/pull_examples.rs:128-167]()`).

Sources: `[crates/edit_prediction_cli/src/example.rs:21-90]`, `[crates/edit_prediction_cli/src/pull_examples.rs:47-167]`

---

## 3. Context Retrieval and Prompt Formatting

Before predictions can be generated or scored, projects must be loaded into memory and relevant code context assembled. Project loading is coordinated by `run_load_project` in `[crates/edit_prediction_cli/src/load_project.rs:20-127]()`, which opens buffers, applies stored edit histories via `EditPredictionStore`, and locates cursor offsets.

### Context Retrieval Types

Context collection is driven by `run_context_retrieval` in `[crates/edit_prediction_cli/src/retrieve_context.rs:103-185]()`, which supports multiple retrieval strategies configured via `ContextRetrievalType` `[crates/edit_prediction_cli/src/retrieve_context.rs:24-38]()`:
- `Lsp`: Registers buffers with active Language Servers and collects symbol definitions, references, and diagnostics.
- `Editable`: Aggregates cursor excerpts, current file contents, edit history, and BM25 search results.
- `CurrentFile`: Pulls the active buffer context.
- `EditHistory` / `EditHistoryFile`: Reconstructs recent editing actions and diffs.
- `OracleFile` / `OracleSnippet`: Extracts precise ground-truth file excerpts based on expected patches.

### Prompt Formatting Subsystem

Once context is retrieved, prompt formatting converts `Zeta2PromptInput` structures into model-ready strings. This is handled by `run_format_prompt` in `[crates/edit_prediction_cli/src/format_prompt.rs:29-141]()`. 

Depending on the target prediction provider, prompts are formatted as:
1. **Teacher Prompts** (`TeacherPrompt` `[crates/edit_prediction_cli/src/format_prompt.rs:143-175]()`): Assembles prompt templates (`teacher.md`) containing edit history, context excerpts, diagnostics, and strict editable region markers (`<|editable_region_start|>`, `<|editable_region_end|>`, and `<|user_cursor|>`).
2. **Teacher Jumps Prompts** (`TeacherJumpsPrompt`): Formats multi-file edits using related-file excerpts within specific token budgets `[crates/edit_prediction_cli/src/format_prompt.rs:92-103]`.
3. **Zeta2 Prompts** (`zeta_prompt::format_zeta_prompt`): Formats FIM (Fill-in-the-Middle) or structured V4 prompts with prefill tokens and expected outputs `[crates/edit_prediction_cli/src/format_prompt.rs:104-135]`.

### Prompt Formatting Execution Flow

```mermaid
graph TD
    InputExampleProcessing["Input Example Processing"] --> ZetaPromptConstruction["Zeta Prompt Construction"]
    ZetaPromptConstruction --> ProviderInferenceDispatch["Provider Inference Dispatch"]

    InputExampleProcessing --> load_project["load_project::run_load_project"]
    load_project --> run_format_prompt["format_prompt::run_format_prompt"]
    run_format_prompt --> format_zeta_prompt["zeta_prompt::format_zeta_prompt"]
    format_zeta_prompt --> run_prediction["predict::run_prediction"]
    run_prediction --> EditPredictionStore["edit_prediction::EditPredictionStore"]
```

Sources: `[crates/edit_prediction_cli/src/load_project.rs:20-127]`, `[crates/edit_prediction_cli/src/retrieve_context.rs:103-185]`, `[crates/edit_prediction_cli/src/format_prompt.rs:29-175]`

---

## 4. Prediction Execution

Prediction generation is orchestrated by `run_prediction` in `[crates/edit_prediction_cli/src/predict.rs:33-58]()`. It inspects the requested `PredictionProvider` and dispatches execution to the appropriate backend:

- **Teacher Backends**: Executes batch or non-batch API requests against Anthropic or OpenAI clients using formatted prompt structures `[crates/edit_prediction_cli/src/predict.rs:60-100]`.
- **Baseten Backends**: Formats Zeta2 prompts and invokes Baseten-hosted model endpoints `[crates/edit_prediction_cli/src/predict.rs:102-117]`.
- **Zeta1 / Zeta2 Native Backends**: Authenticates via Zed's cloud client `[crates/edit_prediction_cli/src/predict.rs:136-150]`, configures `EditPredictionStore` model states and raw endpoints (`Zeta2RawConfig` `[crates/edit_prediction_cli/src/predict.rs:178-183]()`), and invokes real-time model completions.

Predictions are stored within the `Example` as `ExamplePrediction` objects `[crates/edit_prediction_cli/src/example.rs:76-90]()`, capturing `actual_patch`, `actual_output`, cursor positions, cumulative and average log probabilities, and error states.

Sources: `[crates/edit_prediction_cli/src/predict.rs:33-189]`, `[crates/edit_prediction_cli/src/example.rs:76-90]`

---

## 5. Scoring and the `edit_prediction_metrics` Crate

The scoring phase evaluates actual model predictions against expected ground-truth patches. Scoring is implemented in `run_scoring` within `[crates/edit_prediction_cli/src/score.rs:24-161]()`.

### Scoring Pipeline

1. **Expected Patch Preparation**: Expected patches and cursor offsets are prepared via `edit_prediction_metrics::prepare_expected_patches` `[crates/edit_prediction_cli/src/score.rs:77-81]`, validating that patches apply cleanly to the original code excerpt.
2. **Prediction Parsing**: If a raw text output is present without a parsed patch, `parse_prediction_output` extracts unified diff patches and cursor locations `[crates/edit_prediction_cli/src/score.rs:122-130]`.
3. **Metric Computation**: Inputs are bundled into a `PredictionScoringInput` struct `[crates/edit_prediction_cli/src/score.rs:103-117]` and passed to `edit_prediction_metrics::score_prediction` `[crates/edit_prediction_cli/src/score.rs:139-154]`.

### Metrics Computed

The `edit_prediction_metrics` crate evaluates multiple dimensions of prediction quality:
- **Exact Match**: Binary checks for whether generated patches match expected patches exactly.
- **Exact Lines / Token Changes**: Granular comparisons of token modifications (`count_patch_token_changes`).
- **Reversal Ratio**: Quantifies whether a prediction reverts recent intentional user edits (assessed using `PredictionReversalContext` `[crates/edit_prediction_cli/src/score.rs:109-113]()`).
- **Editable Region Alignment**: Detects whether predictions modify regions outside the authorized editable window (`wrong_editable_region`).
- **Log Probabilities**: Incorporates cumulative and average token log probabilities (`cumulative_logprob`, `avg_logprob`) when supported by the provider `[crates/edit_prediction_cli/src/score.rs:150-151]`.

Sources: `[crates/edit_prediction_cli/src/score.rs:24-161]`

---

## 6. Repair and Quality Assurance (QA) Prompts

When predictions receive poor quality signals—such as human QA feedback indicating edits are reversed, or automated scoring detecting high reversal ratios (`reversal_ratio > 0.9`) or misaligned editable regions (`wrong_editable_region`)—the repair subsystem (`[crates/edit_prediction_cli/src/repair.rs:1-10]()`) can re-prompt models to generate improved predictions.

### Repair Message Construction

Multi-turn repair prompts are built using `build_repair_message` in `[crates/edit_prediction_cli/src/repair.rs:171-184]()`. This function merges quality feedback from QA results or computed metrics into a third-turn message instructing the model to refine its output, output `KEEP_PREVIOUS` if the original prediction was correct, or output `NO_EDITS` if no changes should be made.

Sources: `[crates/edit_prediction_cli/src/repair.rs:1-184]`

---

