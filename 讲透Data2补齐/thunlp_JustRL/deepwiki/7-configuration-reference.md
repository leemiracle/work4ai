<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 7 Configuration Reference · fetched 2026-11-22 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)

</details>



This page provides a comprehensive reference for all configuration options, hyperparameters, and environment variables used in the JustRL evaluation system. These settings control model generation behavior, parallel processing, verification strategies, and output formats.

For information about the system architecture that uses these configurations, see [System Architecture](#3). For details on how configurations affect specific metrics, see [Evaluation Metrics and Results](#6).

---

## Configuration Overview

The JustRL evaluation system uses two main configuration points: generation settings in `gen_vllm.py` and grading settings in `grade.py`. All configurations are defined as module-level constants for simplicity, avoiding complex configuration files or command-line argument parsing.

```mermaid
graph TB
    subgraph "Generation Configuration"
        GC1["NAME<br/>(Model identifier)"]
        GC2["TEMPERATURE, TOP_P<br/>(Sampling params)"]
        GC3["MAX_TOKENS<br/>(Output length)"]
        GC4["TASKS<br/>(Benchmark list)"]
        GC5["available_workers<br/>(GPU allocation)"]
        GC6["PROMPT_TEMPLATE<br/>(Instruction format)"]
    end
    
    subgraph "Grading Configuration"
        GrC1["NAME<br/>(Model directory)"]
        GrC2["model_name<br/>(Verifier model)"]
        GrC3["sampling_params<br/>(Verifier inference)"]
        GrC4["CV_PROMPT<br/>(Verification template)"]
        GrC5["EVAL_DIR<br/>(Input directory)"]
        GrC6["OUTPUT_FILE<br/>(Results path)"]
    end
    
    subgraph "Runtime Environment"
        E1["CUDA_VISIBLE_DEVICES<br/>(GPU isolation)"]
        E2["HF_HOME<br/>(Model cache)"]
        E3["VLLM_WORKER_MULTIPROC_METHOD<br/>(Process spawning)"]
    end
    
    GC1 --> GrC1
    GC3 --> FilenameEncoding["Filename:<br/>task_t0.7_p0.9_n32-MNT31744.jsonl"]
    GC4 --> FilenameEncoding
    GrC5 --> GrC6
    
    E1 --> GC5
    
    style GC1 fill:#e8f4f8
    style GrC1 fill:#e8f4f8
    style FilenameEncoding fill:#fff9e6
```

**Sources:** [evals/gen_vllm.py:14-32](), [evals/grade.py:36-49]()

---

## Generation Configuration

### Model and Sampling Parameters

These parameters control the core inference behavior during solution generation.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `NAME` | `str` | `"hbx/JustRL-DeepSeek-1.5B"` | [gen_vllm.py:27]() | Hugging Face model identifier. Also supports `"hbx/JustRL-Nemotron-1.5B"` |
| `TEMPERATURE` | `float` | `0.7` | [gen_vllm.py:29]() | Sampling temperature. Higher values increase randomness |
| `TOP_P` | `float` | `0.9` | [gen_vllm.py:30]() | Nucleus sampling threshold. Cumulative probability cutoff |
| `MAX_TOKENS` | `int` | `31744` | [gen_vllm.py:28]() | Maximum output length in tokens. Set high to avoid truncation |

**Usage Example:**
```python
# Edit these constants in gen_vllm.py before running
NAME = "hbx/JustRL-Nemotron-1.5B"  # Switch model
TEMPERATURE = 0.8                   # Increase diversity
TOP_P = 0.95                        # Broader sampling
```

The `NAME` variable directly determines the output directory structure: `justrl_eval_outputs/{NAME.split('/')[-1]}/`.

**Sources:** [evals/gen_vllm.py:27-30]()

---

### Task Configuration

Each benchmark is configured with a name, data path, and number of generations (`N`).

```mermaid
graph LR
    subgraph "TASKS List Structure"
        T["TASKS = [dict, dict, ...]"]
        T1["Task 0:<br/>name='AIME24'<br/>path='data/AIME24/test.parquet'<br/>N=32"]
        T2["Task 1:<br/>name='AIME25'<br/>path='data/AIME25/test.parquet'<br/>N=32"]
        T3["Task 2:<br/>name='AMC23'<br/>path='data/AMC23/test.parquet'<br/>N=32"]
        T4["Task 3:<br/>name='MATH-500'<br/>path='data/MATH-500/test.parquet'<br/>N=4"]
        T5["Tasks 4-8:<br/>Minerva, Olympiad-Bench,<br/>BRUMO25, CMIMC25, HMMT25"]
    end
    
    T --> T1 & T2 & T3 & T4 & T5
    
    T1 --> CompetitionMath["Competition Math:<br/>N=32 for statistical confidence"]
    T4 --> StandardBench["Standard Benchmarks:<br/>N=4 for efficiency"]
    
    style T fill:#e8f4f8
    style CompetitionMath fill:#d4edda
    style StandardBench fill:#fdebd0
```

**Task List Definition:**

| Task Index | Name | Path | N | Rationale |
|------------|------|------|---|-----------|
| 0 | `AIME24` | `data/AIME24/test.parquet` | 32 | Competition benchmark, requires high confidence |
| 1 | `AIME25` | `data/AIME25/test.parquet` | 32 | Recent competition, high-value evaluation |
| 2 | `AMC23` | `data/AMC23/test.parquet` | 32 | Large problem set (40 problems) |
| 3 | `MATH-500` | `data/MATH-500/test.parquet` | 4 | Standard benchmark, 500 problems |
| 4 | `Minerva` | `data/Minerva/test.parquet` | 4 | STEM problems, large dataset |
| 5 | `Olympiad-Bench` | `data/Olympiad-Bench/test.parquet` | 4 | Advanced problems |
| 6 | `BRUMO25` | `data/BRUMO25/test.parquet` | 32 | Recent competition |
| 7 | `CMIMC25` | `data/CMIMC25/test.parquet` | 32 | Recent competition |
| 8 | `HMMT25` | `data/HMMT25/test.parquet` | 32 | Recent competition |

Competition benchmarks use `N=32` to enable robust Pass@N evaluation and confidence intervals. Standard benchmarks use `N=4` to balance evaluation cost with coverage.

**Sources:** [evals/gen_vllm.py:15-25]()

---

### Prompt Template

The `PROMPT_TEMPLATE` standardizes instruction formatting across all benchmarks.

```python
PROMPT_TEMPLATE = """{problem} Please reason step by step, and put your final answer within \\boxed{{}}."""
```

**Template Application:**
```mermaid
graph LR
    Problem["Problem Text:<br/>'Find the sum of...'"]
    Template["PROMPT_TEMPLATE:<br/>'{problem} Please reason...'"]
    Formatted["Formatted Prompt:<br/>'Find the sum of... Please reason step by step...'"]
    
    Problem --> Template
    Template --> Formatted
    Formatted --> VLLMEngine["vLLM Inference"]
    
    style Template fill:#fff9e6
    style Formatted fill:#e1f5ff
```

The template ensures:
1. Step-by-step reasoning is explicitly requested
2. Models are instructed to use `\boxed{}` LaTeX formatting
3. Answer extraction is standardized across benchmarks

**Sources:** [evals/gen_vllm.py:26](), [evals/gen_vllm.py:129]()

---

### Parallel Processing Configuration

GPU allocation and worker distribution are controlled through the `available_workers` list.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `available_workers` | `List[int]` | `[0,1,2,3,4,5,6,7]` | [gen_vllm.py:112]() | List of GPU device IDs. Length determines parallelism |

**Worker Distribution Logic:**

```mermaid
graph TB
    Seeds["random_seeds = [42, 17, 99, 8, ...]<br/>Total: N seeds"]
    Workers["available_workers = [0, 1, 2]<br/>3 GPUs available"]
    
    subgraph "split_seeds() Round-Robin"
        Split["Seed distribution:<br/>GPU 0: [42, 8, ...]<br/>GPU 1: [17, ...]<br/>GPU 2: [99, ...]"]
    end
    
    Seeds --> Split
    Workers --> Split
    
    subgraph "Worker Processes"
        W0["worker_process()<br/>CUDA_VISIBLE_DEVICES=0<br/>Seeds: [42, 8, ...]"]
        W1["worker_process()<br/>CUDA_VISIBLE_DEVICES=1<br/>Seeds: [17, ...]"]
        W2["worker_process()<br/>CUDA_VISIBLE_DEVICES=2<br/>Seeds: [99, ...]"]
    end
    
    Split --> W0 & W1 & W2
    
    W0 --> Results["Aggregated Results:<br/>All N generations combined"]
    W1 --> Results
    W2 --> Results
    
    style Split fill:#fff9e6
    style W0 fill:#e1f5ff
    style W1 fill:#e1f5ff
    style W2 fill:#e1f5ff
```

**Key Implementation Details:**
- [gen_vllm.py:62-67](): The `split_seeds()` function distributes seeds round-robin to balance load
- [gen_vllm.py:80](): Each worker sets `CUDA_VISIBLE_DEVICES` for GPU isolation
- [gen_vllm.py:83](): Each worker instantiates its own `LLM` instance to avoid memory conflicts

**Customization:**
```python
# Use only GPUs 0, 2, and 4
available_workers = [0, 2, 4]

# Single GPU evaluation
available_workers = [0]
```

**Sources:** [evals/gen_vllm.py:112](), [evals/gen_vllm.py:62-67](), [evals/gen_vllm.py:73-105]()

---

### Output Path Configuration

Output paths are constructed deterministically from configuration parameters.

```mermaid
graph LR
    NAME["NAME =<br/>'hbx/JustRL-DeepSeek-1.5B'"]
    Split["NAME.split('/')[-1]<br/>→ 'JustRL-DeepSeek-1.5B'"]
    BaseDir["OUT_DIR =<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/'"]
    
    TaskName["task['name']<br/>→ 'AIME24'"]
    Params["TEMPERATURE, TOP_P, N, MAX_TOKENS<br/>→ 0.7, 0.9, 32, 31744"]
    Filename["Filename:<br/>'aime24_t0.7_p0.9_n32-MNT31744.jsonl'"]
    
    NAME --> Split
    Split --> BaseDir
    
    TaskName --> Filename
    Params --> Filename
    
    BaseDir --> FullPath["Full Path:<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/<br/>aime24_t0.7_p0.9_n32-MNT31744.jsonl'"]
    Filename --> FullPath
    
    style BaseDir fill:#e8f4f8
    style Filename fill:#fff9e6
    style FullPath fill:#d4edda
```

**Path Construction:**
```python
OUT_DIR = Path(f"justrl_eval_outputs/{NAME.split('/')[-1]}")
out_path = OUT_DIR / f"{task_name.lower()}_t{TEMPERATURE}_p{TOP_P}_n{N}-MNT{MAX_TOKENS}.jsonl"
```

**Filename Components:**
- `{task_name.lower()}`: Benchmark name in lowercase (e.g., `aime24`)
- `_t{TEMPERATURE}`: Temperature value (e.g., `_t0.7`)
- `_p{TOP_P}`: Top-p value (e.g., `_p0.9`)
- `_n{N}`: Number of generations (e.g., `_n32`)
- `-MNT{MAX_TOKENS}`: Max tokens (e.g., `-MNT31744`)
- `.jsonl`: File extension

This encoding ensures complete reproducibility without external metadata.

**Sources:** [evals/gen_vllm.py:31-32](), [evals/gen_vllm.py:122]()

---

## Grading Configuration

### Model and Directory Settings

The grading script requires configuration for input/output paths and the verification model.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `NAME` | `str` | `"JustRL-Nemotron-1.5B"` | [grade.py:36]() | Model name for directory lookup. Must match generation output |
| `EVAL_DIR` | `Path` | `Path(f"justrl_eval_outputs/{NAME}")` | [grade.py:37]() | Directory containing JSONL files to grade |
| `OUTPUT_FILE` | `Path` | `EVAL_DIR / "grading_results.json"` | [grade.py:38]() | Path for aggregated grading results |
| `model_name` | `str` | `"opencompass/CompassVerifier-3B"` | [grade.py:40]() | Hugging Face identifier for model-based verifier |

**Configuration Mapping:**

```mermaid
graph TB
    GenNAME["gen_vllm.py:<br/>NAME = 'hbx/JustRL-DeepSeek-1.5B'"]
    GenOutput["Generation Output:<br/>justrl_eval_outputs/JustRL-DeepSeek-1.5B/*.jsonl"]
    
    GradeNAME["grade.py:<br/>NAME = 'JustRL-DeepSeek-1.5B'"]
    GradeInput["EVAL_DIR:<br/>justrl_eval_outputs/JustRL-DeepSeek-1.5B/"]
    
    GenNAME --> GenOutput
    GenOutput -.->|Must match| GradeInput
    GradeNAME --> GradeInput
    
    GradeInput --> ProcessFiles["Process all *.jsonl files"]
    ProcessFiles --> OutputJSON["OUTPUT_FILE:<br/>grading_results.json"]
    
    style GenOutput fill:#e8f4f8
    style GradeInput fill:#e8f4f8
    style OutputJSON fill:#f8d7da
```

**Important:** The `NAME` variable in `grade.py` must match the final directory name from `gen_vllm.py` (i.e., `NAME.split('/')[-1]`).

**Sources:** [evals/grade.py:36-38]()

---

### Verification Model Configuration

The model-based verifier uses CompassVerifier-3B with specific inference parameters.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `model_name` | `str` | `"opencompass/CompassVerifier-3B"` | [grade.py:40]() | Semantic verification model |
| `tensor_parallel_size` | `int` | `1` | [grade.py:44]() | Number of GPUs for model parallelism |
| `temperature` | `float` | `0.0` | [grade.py:47]() | Deterministic sampling for verification |
| `max_tokens` | `int` | `2048` | [grade.py:48]() | Maximum verifier response length |

**Verifier Initialization:**

```python
model_tokenizer = AutoTokenizer.from_pretrained(model_name)
vllm_model = LLM(
    model=model_name,
    tensor_parallel_size=1
)
sampling_params = SamplingParams(
    temperature=0.0,    # Deterministic
    max_tokens=2048
)
```

**Two-Tier Verification Flow:**

```mermaid
graph TB
    Response["Generated Response"]
    GroundTruth["Ground Truth Answer"]
    
    RuleVerifier["grade_answer_verl()<br/>Rule-Based Verification"]
    
    Response --> RuleVerifier
    GroundTruth --> RuleVerifier
    
    RuleVerifier -->|"Pass"| Correct["Mark as Correct"]
    RuleVerifier -->|"Fail"| ModelVerifier["CompassVerifier-3B<br/>Model-Based Verification"]
    
    ModelVerifier -->|"'A' (CORRECT)"| Correct
    ModelVerifier -->|"'B' (INCORRECT)"| Incorrect["Mark as Incorrect"]
    ModelVerifier -->|"'C' (INVALID)"| Incorrect
    
    style RuleVerifier fill:#d4edda
    style ModelVerifier fill:#fdebd0
    style Correct fill:#e8f4f8
    style Incorrect fill:#f8d7da
```

The two-tier approach minimizes GPU usage: rule-based verification handles most cases (fast, sequential), while model-based verification processes only failures (batched, parallel).

**Sources:** [evals/grade.py:40-49](), [evals/grade.py:166-180](), [evals/grade.py:184-214]()

---

### Verification Prompt Template

The `CV_PROMPT` template structures the model-based verification task.

**Key Template Features:**

| Feature | Purpose | Example |
|---------|---------|---------|
| Role Definition | Establishes evaluator context | "Please as a grading expert, judge..." |
| Standard Answer Authority | Ensures verifier trusts ground truth | "THE STANDARD ANSWER IS ALWAYS CORRECT..." |
| Final Answer Focus | Ignores reasoning errors | "ONLY compare the FINAL ANSWER - COMPLETELY IGNORE..." |
| Format Tolerance | Handles LaTeX variations | "If the prediction is given with \\boxed{{}}, please ignore..." |
| Three-Category Output | Structured response | "A: CORRECT, B: INCORRECT, C: INVALID" |

**Template Placeholders:**
- `{question}`: Original problem text
- `{gold_answer}`: Ground truth answer
- `{llm_response}`: Model-generated solution

**Output Format:**
The verifier must respond with exactly one letter:
- `A`: The candidate answer is correct
- `B`: The candidate answer is incorrect
- `C`: The response is invalid (incomplete, repetitive, or off-topic)

**Sources:** [evals/grade.py:10-34](), [evals/grade.py:171-179]()

---

## Environment Variables

Environment variables control GPU allocation and library behavior.

| Variable | Purpose | Set By | Example Value |
|----------|---------|--------|---------------|
| `CUDA_VISIBLE_DEVICES` | GPU isolation per worker | [gen_vllm.py:80]() | `"0"`, `"1"`, `"2"` |
| `HF_HOME` | Hugging Face cache directory | User (optional) | `"/path/to/cache"` |
| `VLLM_WORKER_MULTIPROC_METHOD` | Process spawning method | User (optional) | `"spawn"` |

**GPU Isolation Mechanism:**

```mermaid
graph TB
    MainProcess["Main Process<br/>available_workers = [0, 1, 2]"]
    
    subgraph "Subprocess 0"
        Env0["os.environ['CUDA_VISIBLE_DEVICES'] = '0'"]
        Worker0["Worker sees only GPU 0"]
        VLLM0["LLM(model=NAME)"]
    end
    
    subgraph "Subprocess 1"
        Env1["os.environ['CUDA_VISIBLE_DEVICES'] = '1'"]
        Worker1["Worker sees only GPU 1"]
        VLLM1["LLM(model=NAME)"]
    end
    
    subgraph "Subprocess 2"
        Env2["os.environ['CUDA_VISIBLE_DEVICES'] = '2'"]
        Worker2["Worker sees only GPU 2"]
        VLLM2["LLM(model=NAME)"]
    end
    
    MainProcess --> Env0
    MainProcess --> Env1
    MainProcess --> Env2
    
    Env0 --> Worker0 --> VLLM0
    Env1 --> Worker1 --> VLLM1
    Env2 --> Worker2 --> VLLM2
    
    style Env0 fill:#e8f4f8
    style Env1 fill:#e8f4f8
    style Env2 fill:#e8f4f8
```

Each worker process sets `CUDA_VISIBLE_DEVICES` before initializing vLLM, ensuring GPU memory isolation and preventing conflicts.

**Sources:** [evals/gen_vllm.py:80]()

---

## File Format Conventions

### JSONL Generation Output Format

Each line in the output JSONL file represents one generation for one problem.

**Required Fields:**

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `example_id` | `int` | Problem index in dataset | `0`, `1`, `2` |
| `prompt` | `str` | Formatted problem with template | `"Find x... Please reason step by step..."` |
| `answer` | `str` | Ground truth answer | `"42"`, `"\\frac{1}{2}"` |
| `seed` | `int` | Random seed for generation | `1234567890` |
| `response` | `str` | Model-generated solution | `"Let's solve this... \\boxed{42}"` |

**File Naming Convention:**
```
{benchmark}_t{temp}_p{top_p}_n{N}-MNT{max_tokens}.jsonl
```

**Parsing Logic:**

```mermaid
graph LR
    Filename["aime24_t0.7_p0.9_n32-MNT31744.jsonl"]
    
    Regex["Regex Pattern:<br/>_t(?P<temperature>[\\d.]+)_p(?P<top_p>[\\d.]+)_n(?P<n>\\d+)-MNT(?P<max_tokens>\\d+)"]
    
    ParsedParams["Extracted Params:<br/>temperature=0.7<br/>top_p=0.9<br/>n=32<br/>max_tokens=31744"]
    
    TaskName["Task Name:<br/>aime24"]
    
    Filename --> Regex
    Regex --> ParsedParams
    Filename --> TaskName
    
    style ParsedParams fill:#fff9e6
    style TaskName fill:#e8f4f8
```

**Sources:** [evals/gen_vllm.py:122](), [evals/grade.py:94-101]()

---

### Grading Results Format

The `grading_results.json` file contains an array of result objects, one per benchmark.

**Result Object Schema:**

| Field | Type | Description | Range/Format |
|-------|------|-------------|--------------|
| `hyperparameters` | `object` | Parsed from filename | See below |
| `mean_score` | `float` | Average correctness across all generations | `[0.0, 1.0]` |
| `best_score` | `float` | Pass@N accuracy (best of N generations) | `[0.0, 1.0]` |
| `distinct_4gram` | `float` | Response diversity (4-gram) | `[0.0, 1.0]` |
| `solve_none` | `int` | Number of problems with 0 correct solutions | `≥ 0` |
| `solve_all` | `int` | Number of problems with N correct solutions | `≥ 0` |
| `avg_output_length` | `float` | Average token length of responses | `≥ 0` |
| `format_error_rollouts` | `int` | Count of responses missing `\boxed{}` | `≥ 0` |

**Hyperparameters Subobject:**

| Field | Type | Description |
|-------|------|-------------|
| `task_name` | `str` | Benchmark name (e.g., `"aime24"`) |
| `temperature` | `str` | Sampling temperature (e.g., `"0.7"`) |
| `top_p` | `str` | Nucleus sampling parameter (e.g., `"0.9"`) |
| `n` | `str` | Number of generations (e.g., `"32"`) |
| `max_tokens` | `str` | Maximum output length (e.g., `"31744"`) |

**Example Result Object:**
```json
{
  "hyperparameters": {
    "task_name": "aime24",
    "temperature": "0.7",
    "top_p": "0.9",
    "n": "32",
    "max_tokens": "31744"
  },
  "mean_score": 0.52604,
  "best_score": 0.8333,
  "distinct_4gram": 0.7456,
  "solve_none": 5,
  "solve_all": 12,
  "avg_output_length": 2847.3,
  "format_error_rollouts": 3
}
```

**Sources:** [evals/grade.py:94-101](), [evals/grade.py:122-131](), [evals/grade.py:218-231]()

---

## Configuration Validation

### Consistency Requirements

```mermaid
graph TB
    subgraph "Generation Phase"
        GenName["gen_vllm.py:NAME<br/>'hbx/JustRL-DeepSeek-1.5B'"]
        GenDir["OUT_DIR<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/'"]
    end
    
    subgraph "Grading Phase"
        GradeName["grade.py:NAME<br/>'JustRL-DeepSeek-1.5B'"]
        GradeDir["EVAL_DIR<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/'"]
    end
    
    GenName --> GenDir
    GradeName --> GradeDir
    
    GenDir -.->|"Must match"| GradeDir
    
    Validation["Validation Check:<br/>EVAL_DIR.exists() and<br/>EVAL_DIR.glob('*.jsonl')"]
    
    GradeDir --> Validation
    
    Validation -->|"Pass"| ProcessFiles["Process Files"]
    Validation -->|"Fail"| Error["FileNotFoundError or<br/>Empty results list"]
    
    style Validation fill:#fff9e6
    style Error fill:#f8d7da
```

**Common Misconfigurations:**

| Issue | Symptom | Fix |
|-------|---------|-----|
| Name mismatch | `grade.py` finds no JSONL files | Ensure `grade.py:NAME` matches `gen_vllm.py:NAME.split('/')[-1]` |
| Directory not created | Generation fails with path error | Verify `OUT_DIR.mkdir(parents=True, exist_ok=True)` succeeded |
| GPU count mismatch | Worker hangs or CUDA OOM | Adjust `available_workers` to match available GPUs |
| Seed count mismatch | Incomplete results | Ensure `len(random_seeds) == N` for each task |

**Sources:** [evals/gen_vllm.py:31-32](), [evals/grade.py:36-37](), [evals/grade.py:242]()

---

## Hyperparameter Tuning Guidelines

### Generation Hyperparameters

**Temperature (`TEMPERATURE`):**
- **Default:** `0.7`
- **Range:** `[0.0, 2.0]`
- **Effect:** Controls randomness. Lower values make output more deterministic, higher values increase diversity.
- **Recommendation:** Use `0.7` for balanced exploration. Increase to `0.8-1.0` for creative problem-solving.

**Top-P (`TOP_P`):**
- **Default:** `0.9`
- **Range:** `[0.0, 1.0]`
- **Effect:** Nucleus sampling threshold. Lower values restrict to high-probability tokens.
- **Recommendation:** `0.9` is standard. Use `0.95` for more diverse outputs, `0.85` for more focused reasoning.

**Max Tokens (`MAX_TOKENS`):**
- **Default:** `31744`
- **Range:** Model-dependent, typically `[1024, 32768]`
- **Effect:** Maximum output length. Prevents truncation of long reasoning chains.
- **Recommendation:** Set to 90% of model's context length to avoid cutoffs. Competition problems often require 2000-5000 tokens.

**Number of Generations (`N`):**
- **Default:** `32` (competitions), `4` (standard benchmarks)
- **Range:** `[1, ∞)`
- **Effect:** Number of solution attempts per problem. Enables Pass@N evaluation.
- **Recommendation:** Use `N=32` for small datasets (<50 problems), `N=4-8` for large datasets (>100 problems).

**Sources:** [evals/gen_vllm.py:28-30](), [README.md:129-145]()

---

### Grading Hyperparameters

**Verifier Temperature (`sampling_params.temperature`):**
- **Default:** `0.0`
- **Range:** `[0.0, 1.0]`
- **Effect:** Sampling temperature for CompassVerifier.
- **Recommendation:** Keep at `0.0` for deterministic, reproducible grading.

**Verifier Max Tokens (`sampling_params.max_tokens`):**
- **Default:** `2048`
- **Range:** `[1, 4096]`
- **Effect:** Maximum verifier response length.
- **Recommendation:** `2048` is sufficient for "A", "B", or "C" responses. Increase if using more verbose prompts.

**Distinct N-gram Size (`get_diverse_score(n)`):**
- **Default:** `4`
- **Range:** `[1, 6]`
- **Effect:** N-gram size for diversity calculation.
- **Recommendation:** `4` balances sensitivity to phrase-level diversity with noise resistance.

**Sources:** [evals/grade.py:46-49](), [evals/grade.py:56-75]()

---

## Configuration Templates

### Template 1: Single-GPU Evaluation

```python
# gen_vllm.py
NAME = "hbx/JustRL-DeepSeek-1.5B"
TEMPERATURE = 0.7
TOP_P = 0.9
MAX_TOKENS = 31744
available_workers = [0]  # Single GPU

# Select one task for quick testing
TASKS = [
    {"name": "MATH-500", "path": "data/MATH-500/test.parquet", "N": 4},
]
```

**Use Case:** Quick testing, debugging, or single-GPU systems.

---

### Template 2: Full Benchmark Suite

```python
# gen_vllm.py
NAME = "hbx/JustRL-Nemotron-1.5B"
TEMPERATURE = 0.7
TOP_P = 0.9
MAX_TOKENS = 31744
available_workers = [0, 1, 2, 3, 4, 5, 6, 7]  # 8 GPUs

TASKS = [
    {"name": "AIME24", "path": "data/AIME24/test.parquet", "N": 32},
    {"name": "AIME25", "path": "data/AIME25/test.parquet", "N": 32},
    # ... all 9 tasks
]
```

**Use Case:** Complete evaluation for publication results.

---

### Template 3: Diversity Study

```python
# gen_vllm.py
NAME = "hbx/JustRL-DeepSeek-1.5B"
TEMPERATURE = 0.9  # Higher temperature for diversity
TOP_P = 0.95       # Broader sampling
MAX_TOKENS = 31744
available_workers = [0, 1, 2, 3]

TASKS = [
    {"name": "AIME24", "path": "data/AIME24/test.parquet", "N": 64},  # More samples
]
```

**Use Case:** Studying solution diversity and Pass@N scaling.

---

## Configuration Migration Guide

When switching between models or experimental setups:

1. **Update Generation Configuration:**
   ```python
   # gen_vllm.py
   NAME = "hbx/NEW-MODEL-NAME"  # Change model
   ```

2. **Run Generation:**
   ```bash
   cd evals
   python gen_vllm.py
   ```

3. **Update Grading Configuration:**
   ```python
   # grade.py
   NAME = "NEW-MODEL-NAME"  # Must match gen_vllm.py output directory
   ```

4. **Run Grading:**
   ```bash
   cd evals
   python grade.py
   ```

5. **Verify Output Structure:**
   ```
   justrl_eval_outputs/
   └── NEW-MODEL-NAME/
       ├── aime24_t0.7_p0.9_n32-MNT31744.jsonl
       ├── ...
       └── grading_results.json
   ```

**Sources:** [evals/gen_vllm.py:27](), [evals/grade.py:36]()

---

