<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 9 Batch Processing and Evaluation · fetched 2026-11-19 -->

# Batch Processing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/compression_marker.py](agent/compression_marker.py)
- [agent/inline_tool_executors.py](agent/inline_tool_executors.py)
- [agent/tool_dispatch_helpers.py](agent/tool_dispatch_helpers.py)
- [agent/tool_executor.py](agent/tool_executor.py)
- [apps/desktop/src/app/chat/right-rail/preview-vault.test.ts](apps/desktop/src/app/chat/right-rail/preview-vault.test.ts)
- [apps/desktop/src/app/chat/right-rail/preview-vault.ts](apps/desktop/src/app/chat/right-rail/preview-vault.ts)
- [batch_runner.py](batch_runner.py)
- [contributors/emails/311904754+yoyodine-industries@users.noreply.github.com](contributors/emails/311904754+yoyodine-industries@users.noreply.github.com)
- [contributors/emails/lanyusea@gmail.com](contributors/emails/lanyusea@gmail.com)
- [contributors/emails/miniadmin@skshim-mini.local](contributors/emails/miniadmin@skshim-mini.local)
- [gateway/platforms/webhook_filters.py](gateway/platforms/webhook_filters.py)
- [model_tools.py](model_tools.py)
- [tests/agent/lsp/test_reporter.py](tests/agent/lsp/test_reporter.py)
- [tests/agent/test_cjk_token_estimation.py](tests/agent/test_cjk_token_estimation.py)
- [tests/agent/test_compression_anti_thrash_persistence.py](tests/agent/test_compression_anti_thrash_persistence.py)
- [tests/agent/test_compression_marker.py](tests/agent/test_compression_marker.py)
- [tests/agent/test_compression_small_ctx_threshold_floor.py](tests/agent/test_compression_small_ctx_threshold_floor.py)
- [tests/agent/test_compressor_tool_call_budget.py](tests/agent/test_compressor_tool_call_budget.py)
- [tests/agent/test_context_compressor_structural_backoff.py](tests/agent/test_context_compressor_structural_backoff.py)
- [tests/agent/test_context_compressor_summary_continuity.py](tests/agent/test_context_compressor_summary_continuity.py)
- [tests/agent/test_idle_compaction.py](tests/agent/test_idle_compaction.py)
- [tests/agent/test_idle_compaction_lock_and_guards.py](tests/agent/test_idle_compaction_lock_and_guards.py)
- [tests/agent/test_pre_compress_memory_context.py](tests/agent/test_pre_compress_memory_context.py)
- [tests/agent/test_pre_compress_memory_context_handoff.py](tests/agent/test_pre_compress_memory_context_handoff.py)
- [tests/agent/test_skill_inline_shell_output.py](tests/agent/test_skill_inline_shell_output.py)
- [tests/agent/test_tool_call_guardrail_runtime.py](tests/agent/test_tool_call_guardrail_runtime.py)
- [tests/agent/test_tool_dispatch_helpers.py](tests/agent/test_tool_dispatch_helpers.py)
- [tests/agent/test_turn_iteration_prep.py](tests/agent/test_turn_iteration_prep.py)
- [tests/gateway/test_slack_unfurl_nested_blocks_budget.py](tests/gateway/test_slack_unfurl_nested_blocks_budget.py)
- [tests/test_batch_runner_checkpoint.py](tests/test_batch_runner_checkpoint.py)
- [tests/test_batch_runner_discard_resume.py](tests/test_batch_runner_discard_resume.py)
- [tests/test_trajectory_compressor.py](tests/test_trajectory_compressor.py)
- [tests/test_trajectory_compressor_async.py](tests/test_trajectory_compressor_async.py)
- [tests/tools/test_browser_vault_preview.py](tests/tools/test_browser_vault_preview.py)
- [tests/tui_gateway/test_spawn_tree_records.py](tests/tui_gateway/test_spawn_tree_records.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/browser_vault_preview.py](tools/browser_vault_preview.py)
- [toolsets.py](toolsets.py)
- [trajectory_compressor.py](trajectory_compressor.py)
- [website/docs/reference/tools-reference.md](website/docs/reference/tools-reference.md)
- [website/docs/reference/toolsets-reference.md](website/docs/reference/toolsets-reference.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the batch processing system and evaluation harnesses within Hermes Agent. The batch system orchestrates running the agent over many prompt inputs in parallel, sampling tool configurations, managing checkpoints, trajectory compression, data collection, and producing structured output data suitable for training and analysis. In addition, evaluation harnesses under `evals/` validate agent capabilities such as compaction recall, browser automation, codebase navigation, core tool deferral, and resource benchmarking.

As a parent page, this document outlines the high-level architecture. For detailed implementations, consult the child pages:

- [Batch Runner](#9.1) — Document BatchRunner architecture (`batch_runner.py`), parallelization, checkpointing, durability, and fault tolerance
- [Toolset Distributions](#9.2) — Explain toolset distribution sampling, probability-based selection, and tool configuration for batch runs
- [Data Generation and Trajectories](#9.3) — Cover trajectory format, tool statistics extraction, reasoning metrics, data normalization, datagen config examples, trajectory compression, and `mini_swe_runner`
- [Evaluation Harnesses](#9.4) — Document the `evals/` directory harnesses: compaction recall, browser-use, codebase navigability, core tool deferral, readtool, session search schema, and fanout resource benchmark

---

## Overview

The batch processing system enables large-scale generation of conversation trajectories by running the `AIAgent` class over numerous prompt inputs in parallel worker pools. It samples toolset configurations according to defined probabilistic distributions, runs agent conversations that log tool call activities and reasoning progress, aggregates usage statistics, and outputs structured datasets for evaluation or training [batch_runner.py:2-65]().

Key points include:
- Core batch processing is driven by `batch_runner.py`, which handles dataset reading, batch splitting, multiprocessing, checkpointing, and output file management [batch_runner.py:3-65]().
- Toolsets are sampled per prompt based on configured distributions found in `toolset_distributions.py` to diversify tool availability and usage patterns [batch_runner.py:34-39]().
- The mapping of specific tools to high-level toolsets is specified in `model_tools.py` via `TOOL_TO_TOOLSET_MAP`, aligning tool call metadata to statistics extraction [batch_runner.py:42-46](), [model_tools.py:1-7]().
- Core toolsets themselves are defined in `toolsets.py`, with validation and resolution of tool names integrated into the batch pipeline [toolsets.py:11-36]().
- Specialized runners like `mini_swe_runner.py` gather targeted benchmark data with sandboxed backend execution support [mini_swe_runner.py:2-8]().

Sources: [batch_runner.py:3-65](), [model_tools.py:1-7](), [toolsets.py:11-36](), [mini_swe_runner.py:2-8]()

---

## Batch Runner Architecture

### Pipeline and Parallelization

The batch runner operates by reading prompt data from a JSONL dataset, splitting it into batches of prompt indices paired with corresponding prompt details. A Python `multiprocessing.Pool` distributes these batches among worker processes to achieve concurrent execution and increased throughput [batch_runner.py:24-25]().

Within each worker process:
- An isolated `AIAgent` instance is created, configured to omit memory/session storage, local file context, and prompt caching to ensure runs are stateless.
- For each prompt, toolsets are randomly sampled using `sample_toolsets_from_distribution` according to configured probabilities [batch_runner.py:34-39]().
- Tool call statistics (counts, successes, failures, and timing) are extracted from both assistant and tool messages using `_extract_tool_stats()` [batch_runner.py:123-142]().
- Reasoning statistics are derived by detecting trace markers and scratchpad tokens from assistant content with `_extract_reasoning_stats()` [batch_runner.py:151-154]().
- Batch results are checkpointed after processing to support resumability and fault tolerance.

### BatchRunner Execution Flow Diagram

```mermaid
flowchart TD
    DatasetJSONL["dataset.jsonl"] --> LoadDataset["_load_dataset"]
    LoadDataset --> CreateBatches["_create_batches"]
    CreateBatches --> MultiprocessingPool["multiprocessing.Pool"]
    MultiprocessingPool --> ProcessWorker["_process_batch_worker"]
    ProcessWorker --> ProcessPrompt["_process_single_prompt"]
    ProcessPrompt --> SampleDist["sample_toolsets_from_distribution"]
    SampleDist --> AIAgentInst["AIAgent"]
    AIAgentInst --> RunConv["run_conversation"]
    RunConv --> ExtTool["_extract_tool_stats"]
    RunConv --> ExtReason["_extract_reasoning_stats"]
    RunConv --> ConvTrav["_convert_to_trajectory_format"]
    ConvTrav --> FilterCheck{"Has Reasoning?"}
    FilterCheck -->|"no"| DiscardSample["Discard Sample"]
    FilterCheck -->|"yes"| NormTool["_normalize_tool_stats"]
    NormTool --> BatchFile["batch_N.jsonl"]
    ProcessWorker --> SaveCheck["_save_checkpoint"]
    BatchFile --> CombineFiles["combine_batch_files"]
    CombineFiles --> TrajectoriesOut["trajectories.jsonl"]
    CombineFiles --> StatsOut["statistics.json"]
```
Sources: [batch_runner.py:3-65](), [batch_runner.py:123-142](), [batch_runner.py:151-154]()

For details, see [Batch Runner](#9.1).

---

## Toolset Distributions

To diversify agent behavior and tool usage patterns across batch runs, `toolset_distributions.py` implements a probabilistic sampling mechanism for toolsets on a per-prompt basis [batch_runner.py:34-39]().

### Sampling Process

- The entrypoint, `sample_toolsets_from_distribution(name: str)`, queries a configured distribution dictionary.
- Each toolset in the distribution has an associated probability; the function iterates over them and includes each toolset if a uniform random roll is below the probability [batch_runner.py:34-38]().
- If no toolsets get selected by sampling, a fallback ensures that the most probable toolset is included, preventing empty toolset runs.

### Toolset Sampling Logic Diagram

```mermaid
flowchart LR
    DistName["Distribution Name"] --> GetDist["get_distribution"]
    GetDist --> LoopTools["Iterate Toolsets"]
    LoopTools --> RollProb["random.random() < Probability?"]
    RollProb -->|"yes"| IncToolset["Include Toolset"]
    RollProb -->|"no"| SkipToolset["Skip Toolset"]
    IncToolset --> ResList["selected_toolsets"]
    SkipToolset --> ResList
    ResList --> GuardEmpty{"Empty List?"}
    GuardEmpty -->|"yes"| FallbackAdd["Add Highest Prob Toolset"]
    GuardEmpty -->|"no"| OutResult["Return Selected Toolsets"]
    FallbackAdd --> OutResult
```
Sources: [batch_runner.py:34-38]()

For details, see [Toolset Distributions](#9.2).

---

## Data Generation, Trajectories, and Statistics

Conversation trajectories generated during batch runs record structured information regarding each prompt interaction:
- Agent messages, tool call invocations, and their execution results.
- Tool usage statistics, such as counts, successes, and failures grouped by toolset and individual tool keys [batch_runner.py:44-48]().
- Reasoning metrics extracted by detecting assistant latent scratchpad tokens and progress markers [batch_runner.py:44-48]().

The batch runner normalizes the tool statistics schema according to the union of all known tools and toolsets to ensure schema consistency [batch_runner.py:68-87](). Trajectories can also be compressed via `trajectory_compressor.py` [trajectory_compressor.py:2-12](). The `mini_swe_runner.py` provides a simplified environment for generating trajectories on software engineering tasks [mini_swe_runner.py:2-8]().

For detailed configurations, trajectory formats, statistics, reasoning metrics extraction, and data normalization examples, see [Data Generation and Trajectories](#9.3).

Sources: [batch_runner.py:44-87](), [trajectory_compressor.py:2-12](), [mini_swe_runner.py:2-8]()

---

## Evaluation Harnesses

The evaluation system under the `evals/` directory comprises specialized harnesses that test and benchmark agent performance:
- **Compaction Recall:** Assesses the agent’s ability to recall persistent information after context compression events.
- **Browser-Use:** Tests automated web navigation and interaction tools via Playwright/CDP.
- **Codebase Navigability:** Measures the agent’s capacity to find code symbols, traverse file system paths, and work with LSP semantic diagnostics.
- **Core Tool Deferral:** Evaluates whether the agent properly defers non-core tasks to external tools.
- **Readtool & Session Search:** Benchmarks file reading operation speeds and effectiveness of session search powered by SQLite FTS5.
- **Fanout Resource Benchmark:** Evaluates resource consumption during parallel task execution.

For implementation details and usage patterns, see [Evaluation Harnesses](#9.4).

Sources: [evals/](/)

---

## Architecture Bridging Natural Language Concepts to Code Entities

### Batch Processing Component Relationships Diagram

```mermaid
classDiagram
    class BatchRunner {
        "batch_runner.py"
        ALL_POSSIBLE_TOOLS
        _extract_tool_stats()
        _process_single_prompt()
        combine_batch_files()
    }
    class ToolsetDistributions {
        "toolset_distributions.py"
        sample_toolsets_from_distribution()
        get_distribution()
    }
    class ModelTools {
        "model_tools.py"
        TOOL_TO_TOOLSET_MAP
        get_tool_definitions()
    }
    class ToolsetsRegistry {
        "toolsets.py"
        _HERMES_CORE_TOOLS
        TOOLSETS
    }
    class AIAgent {
        "run_agent.py"
        run_conversation()
        _convert_to_trajectory_format()
    }
    class TrajectoryCompressor {
        "trajectory_compressor.py"
        compress()
        _generate_summary()
    }
    class MiniSWERunner {
        "mini_swe_runner.py"
        run_task()
        create_environment()
    }

    BatchRunner ..> ToolsetDistributions : "samples toolsets for run"
    BatchRunner ..> AIAgent : "uses for conversation execution"
    BatchRunner ..> ModelTools : "uses TOOL_TO_TOOLSET_MAP for tool stats"
    ModelTools ..> ToolsetsRegistry : "defines toolsets"
    ToolsetDistributions ..> ToolsetsRegistry : "references toolset keys"
    BatchRunner ..> TrajectoryCompressor : "can compress trajectories"
    MiniSWERunner ..> TrajectoryCompressor : "uses _effective_temperature_for_model"
    MiniSWERunner ..> AIAgent : "simulates agent behavior"
```
Sources: [batch_runner.py:3-65](), [model_tools.py:1-7](), [toolsets.py:11-36](), [trajectory_compressor.py:2-12](), [mini_swe_runner.py:2-8]()

### Domain Terminology to Code Mapping Diagram

```mermaid
flowchart LR
    BatchProc["Batch Processing System"] -->|"Implements"| BatchRunnerCode["batch_runner.py"]
    ToolsetDist["Toolset Distribution Logic"] -->|"Implements"| ToolsetDistCode["toolset_distributions.py"]
    ToolMap["Tool-to-Toolset Mapping"] -->|"Defined In"| ModelToolsCode["model_tools.py"]
    CoreToolsets["Core Toolsets"] -->|"Declared In"| ToolsetsRegistryCode["toolsets.py"]
    AgentConv["Agent Conversation Execution"] -->|"Via"| AIAgentCode["run_agent.py"]
    EvalHarnesses["Evaluation Harnesses"] -->|"Located In"| EvalsDir["evals/"]
    TrajectoryComp["Trajectory Compression"] -->|"Implemented In"| TrajectoryCompressorCode["trajectory_compressor.py"]
    MiniSWERunnerConcept["Mini SWE Runner"] -->|"Implemented In"| MiniSWERunnerCode["mini_swe_runner.py"]
```
Sources: [batch_runner.py:3-65](), [toolset_distributions.py:1-35](), [model_tools.py:1-7](), [trajectory_compressor.py:2-12](), [mini_swe_runner.py:2-8]()

---

## Usage Examples

### Running a batch with specified options

```bash
python batch_runner.py \
  --dataset_file=data/prompts.jsonl \
  --batch_size=10 \
  --run_name=science_run \
  --distribution=image_gen \
  --num_workers=4
```

This command runs batch inference on prompts from `data/prompts.jsonl` in batches of 10, selecting toolsets based on the `image_gen` distribution using 4 parallel worker processes. Results are checkpointed under `science_run`.

### Resuming a batch run safely after interruption

```bash
python batch_runner.py \
  --dataset_file=data/prompts.jsonl \
  --batch_size=10 \
  --run_name=science_run \
  --resume
```

Using the `--resume` flag, the batch runner picks up from the last saved checkpoint, avoiding redundant computation.

Sources: [batch_runner.py:1-50]()

---

# Child Pages

- [Batch Runner](#9.1)
- [Toolset Distributions](#9.2)
- [Data Generation and Trajectories](#9.3)
- [Evaluation Harnesses](#9.4)

---

