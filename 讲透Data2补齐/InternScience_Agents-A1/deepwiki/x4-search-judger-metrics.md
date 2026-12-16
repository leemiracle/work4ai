<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page Search Judger & Metrics · fetched 2026-11-22 -->

# Search Judger & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/judger/README.md](evaluation/Search/judger/README.md)
- [evaluation/Search/judger/aggregation.py](evaluation/Search/judger/aggregation.py)
- [evaluation/Search/judger/constants.py](evaluation/Search/judger/constants.py)
- [evaluation/Search/judger/data_loading.py](evaluation/Search/judger/data_loading.py)
- [evaluation/Search/judger/evaluate.py](evaluation/Search/judger/evaluate.py)
- [evaluation/Search/judger/judge.py](evaluation/Search/judger/judge.py)
- [evaluation/Search/judger/metric_utils.py](evaluation/Search/judger/metric_utils.py)
- [evaluation/Search/judger/prompt.py](evaluation/Search/judger/prompt.py)
- [evaluation/Search/judger/run_stats.py](evaluation/Search/judger/run_stats.py)
- [evaluation/Search/judger/schemas.py](evaluation/Search/judger/schemas.py)

</details>



The Search Judger system is a multi-round evaluation framework designed to assess the performance of agents on long-horizon search benchmarks like GAIA, SEAL, and BrowseComp. It utilizes LLM-based judging to determine answer equivalence, calculates standard agentic metrics (Pass@k), and aggregates detailed execution statistics such as tool usage and token consumption.

## System Architecture

The evaluation process is orchestrated by `evaluate.py`, which coordinates data loading, parallel LLM judging, and metric calculation. The system is designed to handle multiple "rollouts" (iterations) of the same dataset to provide statistically robust performance measures.

### Evaluation Data Flow

The diagram below illustrates the flow from raw inference results to final aggregated metrics.

**Search Evaluation Orchestration**
```mermaid
graph TD
    subgraph "Input Space"
        A1["iter1.jsonl"]
        A2["iter2.jsonl"]
        AN["iterN.jsonl"]
    end

    subgraph "Code Entity Space (evaluate.py)"
        B["process_single_round()"]
        C["resolve_judge()"]
        D["concurrent.futures.ThreadPoolExecutor"]
        E["call_llm_judge()"]
        F["aggregate_results()"]
        G["calculate_pass_at_k()"]
    end

    subgraph "External Judger"
        H["LLM Judge (GPT-4o/Gemini/o3-mini)"]
    end

    A1 & A2 & AN --> B
    B --> D
    C --> E
    D --> E
    E <--> H
    E --> F
    F --> G
    G --> I["Final Metrics (Pass@N, Best Pass@1)"]
```
Sources: [evaluation/Search/judger/evaluate.py:23-148](), [evaluation/Search/judger/data_loading.py:6-20](), [evaluation/Search/judger/aggregation.py:4-25]()

## LLM-Based Judger

Because search benchmarks often involve open-ended or complex formatting, the system uses high-capability LLMs as judges. The `judge.py` module maps specific datasets to optimized prompts and judge models.

### Dataset-Specific Configurations

| Dataset | Default Judge Model | Prompt Variable |
| :--- | :--- | :--- |
| `gaia` | `gpt-4o` | `JUDGE_PROMPT_GAIA` |
| `seal-0` | `gpt-4.1` | `JUDGE_PROMPT_SEAL` |
| `browsecomp` | `gpt-4o-2024-08-06` | `JUDGE_PROMPT_BROWSECOMP_OFFICIAL` |
| `xbench-deepsearch` | `google/gemini-2.0-flash-001` | `JUDGE_PROMPT_XBENCH` |
| `hle` | `openai/o3-mini` | `JUDGE_PROMPT_HLE` |

Sources: [evaluation/Search/judger/judge.py:66-92](), [evaluation/Search/judger/README.md:32-38]()

### Judgement Logic
The `call_llm_judge` function formats a prompt containing the question, the gold answer, and the model's prediction [evaluation/Search/judger/judge.py:95-120](). It handles different response formats:
*   **Standard Text**: Uses `_complete_text` via `litellm` [evaluation/Search/judger/judge.py:137-145]().
*   **Structured JSON**: Uses OpenAI's `.parse()` method with Pydantic models like `ExtractedAnswer` for HLE [evaluation/Search/judger/judge.py:154-173]() or `extracted_answer_format_for_confidence` for BrowseComp [evaluation/Search/judger/judge.py:176-188]().
*   **Regex Extraction**: Specifically for XBench to find conclusions in Chinese [evaluation/Search/judger/judge.py:148-151]().

## Metrics and Aggregation

The system calculates three primary accuracy metrics to evaluate agent reliability across multiple attempts.

### Core Metrics
*   **Pass@N**: The percentage of questions where *at least one* of the N rollouts was judged correct [evaluation/Search/judger/aggregation.py:33-45]().
*   **Best Pass@1**: The highest accuracy achieved by any single rollout iteration [evaluation/Search/judger/aggregation.py:48-58]().
*   **Avg. Pass@N**: The mean accuracy across all N rollouts [evaluation/Search/judger/aggregation.py:61-72]().

### Run Statistics
The `run_stats.py` module parses the `messages` list in each result to extract behavioral data:
*   **Tool Usage**: Counts calls to `google_search`, `read_page`/`visit`, and other tools [evaluation/Search/judger/run_stats.py:90-130]().
*   **Token Consumption**: Calculates tokens for reasoning (thinking) and final answers using `tiktoken` or local tokenizers [evaluation/Search/judger/run_stats.py:18-23]().
*   **Termination Analysis**: Categorizes why a trajectory ended (e.g., `answered`, `max_turns_reached`, `max_tokens_reached`) [evaluation/Search/judger/data_loading.py:23-40]().

**Metric Calculation Logic**
```mermaid
classDiagram
    class Aggregator {
        +aggregate_results(rounds)
        +calculate_pass_at_k(query_results, k)
        +calculate_best_pass_at_1(query_results)
        +calculate_avg_pass_at_n(query_results)
    }
    class RunStats {
        +aggregate_statistics(round_files)
        +single_round_statistics(input_file)
        +calculate_enhanced_statistics(results, items)
    }
    class MetricUtils {
        +exact_match()
        +number_near()
        +date_near()
    }
    Aggregator ..> RunStats : "provides context for"
    RunStats ..> MetricUtils : "uses for sub-metrics"
```
Sources: [evaluation/Search/judger/aggregation.py:1-73](), [evaluation/Search/judger/run_stats.py:25-47](), [evaluation/Search/judger/metric_utils.py:57-150]()

## Implementation Details

### Data Preprocessing
Before judging, `process_single_round` strips the `APPENDED_TEXT` (instructions for `<think>` and `<answer>` tags) from the questions to ensure the judge LLM only sees the original query [evaluation/Search/judger/data_loading.py:15-20]().

### Parallel Execution
To handle large datasets and multiple rollouts efficiently, `evaluate.py` uses a `ThreadPoolExecutor` with `max_workers=10` to call the LLM judges concurrently [evaluation/Search/judger/evaluate.py:57-71]().

### Scored Output
For every input `iterN.jsonl`, the judger produces an `iterN_scored.jsonl` file. Each entry is updated with:
*   `is_correct`: Boolean result of the judgement.
*   `judgement`: The raw string explanation from the judge LLM.
Sources: [evaluation/Search/judger/evaluate.py:83-93]()

### Usage Example
```bash
python evaluate.py \
    --input-folder ./results/agents-a1-35b/ \
    --dataset gaia \
    --rollout-count 3
```
Sources: [evaluation/Search/judger/README.md:15-23]()

---

