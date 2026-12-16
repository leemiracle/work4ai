<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · extra page Running Evaluations · fetched 2026-11-13 -->

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py](agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py)
- [agent/scripts/auto_search-debug-oai.sh](agent/scripts/auto_search-debug-oai.sh)
- [agent/scripts/auto_search-oai.sh](agent/scripts/auto_search-oai.sh)
- [agent/scripts/evaluate.py](agent/scripts/evaluate.py)

</details>



This page provides a practical guide to running evaluations on generated model outputs using the DR-Tulu evaluation framework. It covers how to use the `evaluate.py` script to compute metrics on JSONL result files, understand the input/output formats, and run batch evaluations across multiple benchmarks.

For information about specific evaluation metrics and benchmark-specific evaluation procedures, see [Evaluation Metrics and Benchmarks](#2.5.2). For guidance on generating the JSONL files that serve as input to evaluation, see [Workflows and Agents](#2.2).

---

## Evaluation Flow Overview

The evaluation system follows a two-phase architecture: **generation** (producing model responses) and **evaluation** (computing metrics on those responses). This separation allows for offline evaluation, result caching, and iterative metric development without re-running expensive model inference.

**Evaluation Pipeline Architecture**

```mermaid
graph TB
    subgraph Generation["Generation Phase"]
        Workflow["auto_search_sft.py<br/>generate-dataset"]
        VLLM["VLLM Servers"]
        MCP["MCP Server"]
        Workflow --> VLLM
        Workflow --> MCP
    end
    
    subgraph Output["JSONL Output"]
        JSONL["eval_output/*.jsonl<br/>example_id, final_response,<br/>full_traces, original_data"]
    end
    
    subgraph Evaluation["Evaluation Phase"]
        EvalScript["evaluate.py"]
        TaskDetect["Task Type Detection"]
        EvalClass["Task-Specific Evaluator<br/>SimpleQAEval, HealthBenchEval,<br/>GeneticDiseasesEval, etc."]
        GraderLLM["Grader LLM<br/>gpt-4o-mini, gpt-4.1-2025-04-14"]
    end
    
    subgraph Results["Evaluation Results"]
        ResultsJSON["*_eval_results.json<br/>score, metrics, per_example_results"]
    end
    
    Workflow --> JSONL
    JSONL --> EvalScript
    EvalScript --> TaskDetect
    TaskDetect --> EvalClass
    EvalClass --> GraderLLM
    GraderLLM --> EvalClass
    EvalClass --> ResultsJSON
```

**Sources:** [agent/scripts/evaluate.py:1-340](), [agent/scripts/auto_search-debug-oai.sh:1-29]()

---

## Using evaluate.py

The primary entry point for evaluation is the `evaluate.py` script, which auto-detects the task type and applies the appropriate evaluation metrics.

### Basic Usage

```bash
python scripts/evaluate.py <task> <path/to/results.jsonl> [options]
```

### Command-Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `task` | Yes | Task type identifier (e.g., `simpleqa`, `healthbench`, `genetic_diseases_qa`) |
| `file_path` | Yes | Path to the JSONL file containing generated responses |
| `--save_path` | No | Custom path for evaluation results (default: same directory as input with `_eval_results.json` suffix) |
| `--task_type` | No | Explicitly specify task type (usually auto-detected) |
| `--grader-model` | No | LLM model for grading (default: `gpt-4.1-2025-04-14`) |
| `--run_mode` | No | Generation mode used (required for `genetic_diseases_qa`) |
| `--debug` | No | Run on subset of examples for testing |

### Examples

**Short-form QA evaluation:**
```bash
python scripts/evaluate.py simpleqa \
    eval_output/baselines-20250828/sft_search_generate/simpleqa-ablation.jsonl
```

**Long-form QA with custom grader:**
```bash
python scripts/evaluate.py healthbench \
    eval_output/baselines-20250828/sft_search_generate/healthbench-ablation.jsonl \
    --grader-model gpt-4o-mini
```

**Citation-aware evaluation:**
```bash
python scripts/evaluate.py genetic_diseases_qa \
    eval_output/genetic_diseases_qa.jsonl \
    --run_mode auto_reason_search
```

**Sources:** [agent/scripts/evaluate.py:6-13](), [agent/scripts/evaluate.py:268-336]()

---

## JSONL Input Format

The evaluation script expects JSONL (JSON Lines) files where each line represents one evaluation example. The format is standardized via the `EvalOutput` structure produced by workflow generation.

### Required Fields

```python
{
    "example_id": str,           # Unique identifier for the example
    "final_response": str,        # Model's generated answer
    "original_data": dict,        # Original dataset row with ground truth
    "problem": str,               # The original question/prompt
    "full_traces": dict          # Optional: complete execution traces
}
```

### Example JSONL Entry

```json
{
    "example_id": "simpleqa_001",
    "final_response": "The capital of France is Paris.",
    "original_data": {
        "question": "What is the capital of France?",
        "answer": "Paris"
    },
    "problem": "What is the capital of France?",
    "full_traces": {
        "generated_text": "<search>capital of France</search>...",
        "tool_calls": [...]
    }
}
```

### Format Conversion

The `evaluate.py` script internally converts JSONL entries to the evaluator-expected format using `convert_to_evaluate_format`:

```mermaid
graph LR
    Input["JSONL Entry<br/>example_id, final_response,<br/>original_data, problem"]
    Convert["convert_to_evaluate_format()"]
    Output["Evaluator Format<br/>id, row, response_text,<br/>actual_queried_prompt_messages"]
    
    Input --> Convert
    Convert --> Output
```

**Sources:** [agent/scripts/evaluate.py:52-68](), [agent/scripts/evaluate.py:86-92]()

---

## Supported Task Types and Evaluators

The evaluation system supports multiple task types, each with a specialized evaluator class. The task type determines which evaluator is instantiated and which metrics are computed.

### Task Type Mapping

| Task Type | Evaluator Class | Metrics | Grader Model |
|-----------|----------------|---------|--------------|
| `simpleqa` | `SimpleQAEval` | Accuracy (LLM judge) | gpt-4o-mini |
| `browsecomp` | `BrowseCompEval` | Coverage, accuracy | gpt-4o-mini |
| `healthbench` | `HealthBenchEval` | Clinical accuracy | gpt-4o-mini |
| `genetic_diseases_qa` | `GeneticDiseasesEval` | Rubric-based, citation quality | gpt-4.1-2025-04-14 |
| `researchqa` | `compute_coverage` | Coverage metric | gpt-4.1-mini-2025-04-14 |
| `2wiki`, `webwalker`, `dsqa` | `ShortFormQAEval` | F1, Exact Match | gpt-4o-mini |

### Task Detection and Routing

**Evaluation Task Router**

```mermaid
graph TB
    Entry["evaluate.py main()"]
    TaskArg["task argument"]
    
    Entry --> TaskArg
    
    TaskArg -->|"simpleqa"| SimpleQA["SimpleQAEval"]
    TaskArg -->|"browsecomp"| Browse["BrowseCompEval"]
    TaskArg -->|"healthbench"| Health["HealthBenchEval"]
    TaskArg -->|"genetic_diseases_qa"| Genetic["GeneticDiseasesEval"]
    TaskArg -->|"researchqa"| Research["evaluate_researchqa()"]
    TaskArg -->|"2wiki, webwalker, dsqa"| ShortForm["ShortFormQAEval"]
    
    SimpleQA --> Grader["ChatCompletionSampler<br/>grader_model"]
    Browse --> Grader
    Health --> Grader
    Genetic --> Grader
    Research --> Grader
    ShortForm --> Grader
    
    Grader --> Results["aggregate_results()"]
```

**Sources:** [agent/scripts/evaluate.py:194-265](), [agent/scripts/evaluate.py:311-335]()

---

## Evaluation Output Format

After evaluation completes, results are saved to a JSON file containing aggregated metrics and per-example scores.

### Output File Structure

```json
{
    "task": "simpleqa",
    "run_mode": "evaluation",
    "score": 0.85,
    "metrics": {
        "accuracy": 0.85,
        "f1": 0.87,
        "coverage": 0.82
    },
    "metadata": {
        "grader_model": "gpt-4o-mini",
        "num_grading_failures": 0
    },
    "num_examples": 100,
    "per_example_results": [
        {
            "id": "example_001",
            "score": 1.0,
            "metrics": {...},
            "pred_answer": "..."
        }
    ]
}
```

### Output File Location

By default, evaluation results are saved in the same directory as the input JSONL file with the suffix `_eval_results.json`:

```
eval_output/baselines-20250828/sft_search_generate/
├── simpleqa-ablation.jsonl              # Input
└── simpleqa-ablation_eval_results.json  # Output (auto-generated)
```

Use `--save_path` to override this behavior:

```bash
python scripts/evaluate.py simpleqa input.jsonl \
    --save_path custom_results/my_eval.json
```

**Sources:** [agent/scripts/evaluate.py:170-191](), [agent/scripts/evaluate.py:244-263]()

---

## Batch Evaluation Scripts

For evaluating multiple benchmarks systematically, the repository includes shell scripts that orchestrate generation and evaluation in sequence.

### auto_search.sh Structure

The `auto_search.sh` family of scripts follow this pattern:

```bash
# 1. Configure environment
DATEUID=20250902
MAX_CONCURRENT=10
SAVE_FOLDER=eval_output/baselines-$DATEUID-gpt4.1
MODEL=auto_search_sft

# 2. Define benchmark list
TASKS="deep_research_bench healthbench sqav2 genetic_diseases_qa"

# 3. Loop over benchmarks
for task in $TASKS; do
    # Generate responses
    python workflows/$MODEL.py generate-dataset $task \
        --num-examples ablation \
        --max-concurrent $MAX_CONCURRENT \
        --config workflows/$MODEL-oai.yaml \
        --output $SAVE_FOLDER/$MODEL/$task-ablation.jsonl
    
    # Evaluate responses
    python scripts/evaluate.py $task \
        $SAVE_FOLDER/$MODEL/$task-ablation.jsonl
done
```

### Batch Evaluation Pipeline

**Multi-Benchmark Evaluation Flow**

```mermaid
sequenceDiagram
    participant Script as auto_search.sh
    participant Gen as auto_search_sft.py<br/>generate-dataset
    participant JSONL as *.jsonl output
    participant Eval as evaluate.py
    participant Results as *_eval_results.json
    
    loop For each task in TASKS
        Script->>Gen: Run generation for task
        Gen->>JSONL: Write results
        Script->>Eval: Run evaluation on JSONL
        Eval->>Results: Write metrics
        Script->>Script: Continue to next task
    end
```

### Key Configuration Options

| Option | Purpose | Example Value |
|--------|---------|---------------|
| `DATEUID` | Version/timestamp for organizing runs | `20250902` |
| `MAX_CONCURRENT` | Parallel inference requests | `10` |
| `SAVE_FOLDER` | Output directory | `eval_output/baselines-$DATEUID` |
| `MODEL` | Workflow name | `auto_search_sft` |
| `TASKS` | Space-separated benchmark list | `"simpleqa healthbench"` |
| `--config` | YAML configuration file | `workflows/auto_search_sft-oai.yaml` |
| `--config-overrides` | Runtime parameter overrides | `"use_browse_agent=true,search_agent_max_tool_calls=10"` |

**Sources:** [agent/scripts/auto_search-debug-oai.sh:1-29](), [agent/scripts/auto_search-oai.sh:1-30]()

---

## Task-Specific Evaluation: ResearchQA

The `researchqa` task requires special handling because it uses a coverage-based metric and downloads external test data.

### ResearchQA Evaluation Flow

```mermaid
graph TB
    Entry["evaluate_researchqa()"]
    Load["load_jsonl()<br/>Load generated responses"]
    Map["Build response_map<br/>orig_id -> answer"]
    Download["download_researchqa_dataset()<br/>Fetch test.json"]
    Coverage["compute_coverage()<br/>Compare against ground truth"]
    Save["Save results with<br/>coverage metric"]
    
    Entry --> Load
    Load --> Map
    Map --> Download
    Download --> Coverage
    Coverage --> Save
```

### Usage

```bash
python scripts/evaluate.py researchqa \
    eval_output/researchqa-results.jsonl
```

The evaluator:
1. Extracts the `orig_id` field from `original_data` to map responses
2. Downloads the official ResearchQA test set to `evaluation/research_qa_eval/data/test.json`
3. Computes coverage by checking how many ground truth facts are mentioned in the response
4. Uses `gpt-4.1-mini-2025-04-14` as the coverage grader (hardcoded)

**Sources:** [agent/scripts/evaluate.py:71-121](), [agent/scripts/evaluate.py:311-316]()

---

## Task-Specific Evaluation: Genetic Diseases QA

The `genetic_diseases_qa` task evaluates responses using rubric-based grading and citation verification. It requires the `--run_mode` argument to correctly parse citations.

### Run Mode Parameter

The `run_mode` parameter tells the evaluator how to extract and validate citations from the response:

| Run Mode | Citation Format | Source |
|----------|----------------|--------|
| `auto_search_sft` | `<cite id="...">...</cite>` with `<snippet id="...">` traces | DR-Tulu workflows |
| `auto_reason_search` | Same as `auto_search_sft` | DR-Tulu workflows |
| `oai_search` | OpenAI-style citation format | OpenAI models |
| `gemini_search` | Gemini-style citation format | Gemini models |
| `asta` | ASTA citation format | ASTA baseline |

### Citation Extraction and Validation

**Citation Processing Pipeline**

```mermaid
graph TB
    GenData["Generated Response<br/>with citations"]
    GetMap["get_citation_map()<br/>Extract citation->source mapping"]
    FullTrace["full_traces.generated_text<br/>Contains tool outputs"]
    
    subgraph Parsing["Citation Parsing"]
        SearchSnippet["Parse <snippet> tags<br/>from tool outputs"]
        WebPage["Parse <webpage> tags<br/>from tool outputs"]
        ResponseCite["Parse <cite> tags<br/>from response"]
    end
    
    Grader["CITATION_GRADER_TEMPLATE<br/>Grade each claim"]
    Metrics["Citation Metrics<br/>claims_supported, total_claims"]
    
    GenData --> GetMap
    GetMap --> FullTrace
    FullTrace --> SearchSnippet
    FullTrace --> WebPage
    GenData --> ResponseCite
    
    SearchSnippet --> Grader
    WebPage --> Grader
    ResponseCite --> Grader
    
    Grader --> Metrics
```

### Usage Example

```bash
python scripts/evaluate.py genetic_diseases_qa \
    eval_output/genetic_qa_results.jsonl \
    --run_mode auto_reason_search \
    --grader-model gpt-4.1-2025-04-14
```

The evaluator:
1. Loads rubric criteria from the dataset (correctness, consistency, synthesis, evidence quality)
2. Extracts citations using `get_citation_map()` based on `run_mode`
3. Grades each rubric item using the grader LLM
4. Validates cited claims against source snippets
5. Computes overall score and per-rubric scores

**Sources:** [agent/scripts/evaluate.py:123-168](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:123-156](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:293-331]()

---

## Advanced: Adding Traces to Evaluation

For debugging and analysis, you can include full execution traces in the evaluation output by enabling the `add_traces` parameter in `convert_to_evaluate_format()`.

### Trace Information Structure

When traces are included, each evaluation example contains:

```python
{
    "id": "example_001",
    "row": {...},
    "response_text": "...",
    "full_traces": {
        "generated_text": "Complete model output with tool calls",
        "tool_calls": [...],
        "cited_snippets": {...}
    }
}
```

This is particularly useful for citation-aware evaluation where you need to trace which sources were actually retrieved and cited.

**Sources:** [agent/scripts/evaluate.py:52-68](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:133-134]()

---

## Common Workflow: End-to-End Evaluation

A typical evaluation workflow combines generation and evaluation in sequence:

```bash
# Step 1: Generate responses for a benchmark
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 100 \
    --max-concurrent 10 \
    --config workflows/auto_search_sft.yaml \
    --output eval_output/simpleqa_run1.jsonl

# Step 2: Evaluate the generated responses
python scripts/evaluate.py simpleqa eval_output/simpleqa_run1.jsonl

# Step 3: View results
cat eval_output/simpleqa_run1_eval_results.json
```

This produces two files:
- `simpleqa_run1.jsonl`: Raw model responses (can be re-evaluated)
- `simpleqa_run1_eval_results.json`: Evaluation metrics and scores

**Sources:** [agent/scripts/auto_search-debug-oai.sh:16-28]()

---

