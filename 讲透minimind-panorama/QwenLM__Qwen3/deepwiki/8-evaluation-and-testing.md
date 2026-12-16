<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3 · page 8 Evaluation and Testing · fetched 2026-11-26 -->

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [eval/README.md](eval/README.md)
- [eval/configs/ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml](eval/configs/ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml)
- [eval/data/arc_agi_1.jsonl](eval/data/arc_agi_1.jsonl)

</details>



This document covers the evaluation framework for benchmarking Qwen3 model performance on standardized tasks. The system provides automated inference, scoring, and result analysis capabilities for cognitive reasoning benchmarks like ARC-AGI.

For model deployment serving options, see [4.1](#4.1). For training and fine-tuning evaluation, see [6.3](#6.3).

## Evaluation Framework Architecture

The evaluation system consists of three main components: inference generation, result evaluation, and performance analysis. The framework supports both single-threaded and multi-threaded processing with configurable serving backends.

```mermaid
graph TD
    CONFIG["eval/configs/*.yaml<br/>Configuration Files"] --> INFER["infer_multithread.py<br/>Inference Engine"]
    DATA["eval/data/*.jsonl<br/>Benchmark Data"] --> INFER
    
    INFER --> VLLM_API["utils_vllm.py<br/>vLLM API Client"]
    INFER --> OUTPUT["eval/output/*.jsonl<br/>Model Responses"]
    
    OUTPUT --> EVAL_ENGINE["eval/eval.py<br/>Evaluation Engine"]
    CONFIG --> EVAL_ENGINE
    
    EVAL_ENGINE --> ARC_SCORER["arc_agi_1.py<br/>ARC-AGI Scorer"]
    EVAL_ENGINE --> DETAILS["*_details.jsonl<br/>Detailed Results"]
    EVAL_ENGINE --> RESULTS["eval_res/*_result.txt<br/>Final Scores"]
    
    VLLM_SERVER["vLLM/SGLang Server<br/>Model Serving"] --> VLLM_API
```

**Evaluation Framework Flow**

Sources: [eval/README.md:16-98](), [eval/eval/eval.py:20-87](), [eval/generate_api_answers/infer_multithread.py:67-185]()

## Supported Benchmarks

The framework currently supports ARC-AGI 1 evaluation with extensible architecture for additional benchmarks. Each benchmark implements specific parsing and scoring logic.

| Benchmark | Dataset | Model | Reproduced Score | Config |
|-----------|---------|-------|------------------|--------|
| ARC-AGI 1 | Pass@1 | Qwen3-235B-A22B-Instruct-2507 | 40.75 | `ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml` |

The `ALL_TASKS` registry in [eval/eval/eval.py:7-10]() maps task names to their corresponding scoring functions:

```python
ALL_TASKS = {}
from arc_agi_1 import compute_scores_arc_agi_1
ALL_TASKS['arc_agi_1'] = compute_scores_arc_agi_1
```

Sources: [eval/README.md:5-13](), [eval/eval/eval.py:7-10]()

## Inference Pipeline

The inference pipeline uses multi-threaded processing to generate model responses efficiently. The system supports resume functionality for interrupted runs and configurable concurrency levels.

```mermaid
graph LR
    YAML_CONFIG["*.yaml Config"] --> INFER_SCRIPT["infer_multithread.py"]
    JSONL_DATA["*.jsonl Input Data"] --> INFER_SCRIPT
    
    INFER_SCRIPT --> THREAD_POOL["ThreadPoolExecutor<br/>max_workers=128"]
    THREAD_POOL --> PROCESS_ITEM["process_item()<br/>Individual Tasks"]
    
    PROCESS_ITEM --> GET_CONTENT["utils_vllm.get_content()<br/>API Calls"]
    GET_CONTENT --> OPENAI_CLIENT["OpenAI Compatible<br/>vLLM/SGLang Server"]
    
    PROCESS_ITEM --> FILE_LOCK["Threading.Lock<br/>Output Synchronization"]
    FILE_LOCK --> OUTPUT_JSONL["Output *.jsonl<br/>Incremental Results"]
```

**Multi-threaded Inference Architecture**

The `process_item` function in [eval/generate_api_answers/infer_multithread.py:31-64]() handles individual inference requests with proper synchronization:

```python
def process_item(item, output_file, base_url, model_name, temperature, top_p, max_tokens, top_k, presence_penalty):
    result = copy.deepcopy(item)
    response = get_content(item["prompt"], base_url, model_name, temperature, top_p, max_tokens, top_k, presence_penalty)
    
    if "gen" not in result:
        result["gen"] = []
    result["gen"].append(response)
    
    with file_lock:
        with open(output_file, "a", encoding="utf-8") as g:
            g.write(json.dumps(result, ensure_ascii=False) + "\n")
```

Sources: [eval/generate_api_answers/infer_multithread.py:31-64](), [eval/generate_api_answers/infer_multithread.py:153-182]()

## Model Serving Integration

The evaluation framework integrates with multiple serving backends through a unified API interface. The `utils_vllm.py` module provides OpenAI-compatible client functionality.

```mermaid
graph TD
    EVAL_CONFIG["Evaluation Config<br/>base_url: http://127.0.0.1:8030/v1<br/>model_name: Qwen/Qwen3-235B-A22B-Instruct-2507"] --> GET_CONTENT["get_content()<br/>utils_vllm.py:20-89"]
    
    GET_CONTENT --> OPENAI_CLIENT["OpenAI Client<br/>IS_OPENAI_V1 Compatible"]
    OPENAI_CLIENT --> VLLM_SERVER["vLLM Server<br/>--port 8030<br/>--tensor-parallel-size 8"]
    OPENAI_CLIENT --> SGLANG_SERVER["SGLang Router<br/>--port 30000<br/>--dp-size 4"]
    
    GET_CONTENT --> ERROR_HANDLING["Exception Handling<br/>APIError, RateLimitError<br/>ClientError"]
    ERROR_HANDLING --> RETRY_LOGIC["Backoff Strategy<br/>time.sleep(random.randint(25, 35))"]
```

**Serving Backend Integration**

The `get_content` function handles API communication with comprehensive error handling:

```python
def get_content(query, base_url, model_name, temperature, top_p, max_tokens, top_k, presence_penalty):
    # OpenAI v1 compatibility check and client setup
    if IS_OPENAI_V1:
        client = openai.OpenAI(api_key=API_KEY, base_url=base_url, timeout=httpx.Timeout(API_REQUEST_TIMEOUT))
    
    # Exception handling for various API errors
    try:
        completion = call_func(**call_args)
        result = completion.choices[0].message.content
    except (APIConnectionError, RateLimitError) as e:
        time.sleep(random.randint(25, 35))
        raise ClientError(err_msg) from e
```

Sources: [eval/generate_api_answers/utils_vllm.py:20-89](), [eval/README.md:32-66]()

## Evaluation and Scoring

The scoring system implements task-specific evaluation logic with detailed result tracking. The ARC-AGI evaluator uses exact match scoring with JSON parsing for structured outputs.

```mermaid
graph TD
    MODEL_OUTPUT["Model Generation<br/>Raw Text Response"] --> PARSE_OUTPUT["parse_model_output()<br/>arc_agi_1.py:6-27"]
    
    PARSE_OUTPUT --> JSON_PARSE["json.loads()<br/>Direct JSON"]
    PARSE_OUTPUT --> REGEX_EXTRACT["re.findall()<br/>```json``` blocks"]
    PARSE_OUTPUT --> ARRAY_MATCH["Array Pattern<br/>[[...]] structures"]
    
    JSON_PARSE --> SOLUTION_SCORE["solution_score()<br/>arc_agi_1.py:30-33"]
    REGEX_EXTRACT --> SOLUTION_SCORE
    ARRAY_MATCH --> SOLUTION_SCORE
    
    SOLUTION_SCORE --> EXACT_MATCH["1.0 if predicted == ground_truth<br/>else 0.0"]
    EXACT_MATCH --> TASK_SCORES["taskid2score<br/>defaultdict(list)"]
    TASK_SCORES --> FINAL_ACCURACY["np.mean() per task<br/>Average across 400 tasks"]
```

**ARC-AGI Scoring Pipeline**

The `parse_model_output` function in [eval/eval/arc_agi_1.py:6-27]() handles various output formats:

```python
def parse_model_output(output):
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        json_match = re.findall(r"```(?:json|python)\s*(.*?)\s*```", output, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match[-1])
            except json.JSONDecodeError:
                return None
```

The `compute_scores_arc_agi_1` function processes all evaluation results:

```python
def compute_scores_arc_agi_1(jobs, cache_path):
    taskid2score = defaultdict(list)
    for job in jobs:
        parsed_pred = parse_model_output(job["gen"][0])
        solu_score = solution_score(parsed_pred, job.get("answer")) if parsed_pred else 0.0
        job.update({"acc": solu_score})
        taskid2score[job["task_id"]].append(solu_score)
    
    return sum(np.mean(x) for x in taskid2score.values()) / len(taskid2score)
```

Sources: [eval/eval/arc_agi_1.py:6-53](), [eval/eval/arc_agi_1.py:30-33](), [eval/eval/arc_agi_1.py:36-53]()

## Configuration System

The evaluation framework uses YAML-based configuration for reproducible experiments. Configuration files specify model parameters, serving endpoints, and evaluation settings.

**Configuration Structure:**

```yaml
# Data paths
input_file: "data/arc_agi_1.jsonl"
output_file: "output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl"

# Sampling parameters
n_samples: 1
max_workers: 128

# vLLM server settings  
base_url: 'http://127.0.0.1:8030/v1'
model_name: 'Qwen/Qwen3-235B-A22B-Instruct-2507'

# Generation parameters
top_p: 0.8
temperature: 0.7
top_k: 20
max_tokens: 32768
presence_penalty: 1.5

# Evaluation paths
eval_input_path: output/ARCAGI-Qwen3-235B-A22B-Instruct-2507.jsonl
details_path: output/ARCAGI-Qwen3-235B-A22B-Instruct-2507_details.jsonl
task_name: arc_agi_1
```

The configuration loading in [eval/generate_api_answers/infer_multithread.py:76-89]() and [eval/eval/eval.py:29-42]() includes comprehensive error handling for missing parameters and invalid YAML syntax.

Sources: [eval/configs/ARCAGI-Qwen3-235B-A22B-Instruct-2507.yaml:1-27](), [eval/generate_api_answers/infer_multithread.py:76-113]()

## Performance Optimization

The framework implements several optimization strategies for large-scale evaluation:

### Multi-threaded Processing
- Configurable `max_workers` parameter (default: 128 threads)
- Thread-safe file I/O with `file_lock` synchronization
- Resume capability through `count_completed_samples` function

### Serving Backend Optimization  
- SGLang router recommended for faster evaluation with data parallelism
- Configurable `dp_size` for distributed processing
- Automatic retry logic with exponential backoff

### Memory Management
- Streaming JSONL processing to avoid loading entire datasets
- Incremental result writing for fault tolerance
- `copy.deepcopy` for thread-safe data handling

The `count_completed_samples` function in [eval/generate_api_answers/infer_multithread.py:16-28]() enables resuming interrupted evaluations:

```python
def count_completed_samples(output_file):
    prompt_counts = collections.defaultdict(int)
    if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
        with open(output_file, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    item = json.loads(line)
                    gen_count = len(item.get("gen", []))
                    prompt_counts[item["prompt"]] += gen_count
                except json.JSONDecodeError:
                    continue
    return prompt_counts
```

Sources: [eval/generate_api_answers/infer_multithread.py:16-28](), [eval/generate_api_answers/infer_multithread.py:132-149](), [eval/README.md:52-66]()

---

