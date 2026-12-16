<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 8 API and Function Reference · fetched 2026-11-22 -->

# API and Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)
- [evals/utils.py](evals/utils.py)

</details>



This document provides a comprehensive technical reference for all public and internal functions, classes, and utilities in the JustRL evaluation codebase. It covers the generation phase ([evals/gen_vllm.py]()), grading phase ([evals/grade.py]()), and verification utilities ([evals/utils.py]()). 

For higher-level architectural explanations, see [System Architecture](#3). For configuration details, see [Configuration Reference](#7). For output format specifications, see [Output Files and Directory Structure](#9).

---

## Generation Phase API

The generation phase is implemented in [evals/gen_vllm.py]() and handles parallel model inference using vLLM across multiple GPUs.

### Global Constants

| Constant | Type | Default | Description |
|----------|------|---------|-------------|
| `DATA_DIR` | `str` | `"data"` | Root directory for benchmark datasets |
| `TASKS` | `List[dict]` | See [evals/gen_vllm.py:15-25]() | List of task configurations with `name`, `path`, and `N` (generations per problem) |
| `PROMPT_TEMPLATE` | `str` | See [evals/gen_vllm.py:26]() | Template string with `{problem}` placeholder, appends CoT instruction |
| `NAME` | `str` | `"hbx/JustRL-DeepSeek-1.5B"` | Hugging Face model identifier |
| `MAX_TOKENS` | `int` | `31744` | Maximum tokens per generation |
| `TEMPERATURE` | `float` | `0.7` | Sampling temperature |
| `TOP_P` | `float` | `0.9` | Nucleus sampling threshold |
| `OUT_DIR` | `Path` | `justrl_eval_outputs/{model_name}` | Output directory for JSONL files |

**Sources:** [evals/gen_vllm.py:14-32]()

### Core Functions

#### `load_samples(filepath: str) -> List[dict]`

Loads problems from a Parquet file and returns a standardized list of samples.

**Parameters:**
- `filepath` (str): Path to the `.parquet` file containing benchmark data

**Returns:**
- `List[dict]`: Each dict contains:
  - `example_id` (int): Problem index in the dataset
  - `prompt` (str): Problem statement text
  - `answer` (str): Ground truth answer

**Behavior:**
- Handles two schema variants: competition datasets (BRUMO25, CMIMC25, HMMT25) read from `problem` and `answer` columns, while standard datasets read from nested `prompt[0]["content"]` and `reward_model["ground_truth"]` fields
- Strips whitespace from prompts and answers
- Prints total sample count

**Sources:** [evals/gen_vllm.py:37-59]()

---

#### `split_seeds(seeds: List[int], num_workers: int) -> List[List[int]]`

Distributes random seeds across worker processes using round-robin allocation.

**Parameters:**
- `seeds` (List[int]): List of random seed values
- `num_workers` (int): Number of GPU workers

**Returns:**
- `List[List[int]]`: List of seed sublists, one per worker. Worker `i` receives seeds at indices `i`, `i+num_workers`, `i+2*num_workers`, etc.

**Example:**
```python
split_seeds([0,1,2,3,4,5], 3)  # Returns [[0,3], [1,4], [2,5]]
```

**Sources:** [evals/gen_vllm.py:62-67]()

---

#### `worker_process(args_tuple: Tuple) -> List[dict]`

Worker function executed in a separate process for each GPU. Loads the model, generates solutions for all seeds assigned to this worker, and returns results.

**Parameters:**
- `args_tuple` (Tuple[List[dict], List[int], int]): Contains:
  - `samples`: List of problem dicts from `load_samples()`
  - `seed_list`: Random seeds assigned to this worker
  - `gpu_id`: GPU device ID (sets `CUDA_VISIBLE_DEVICES`)

**Returns:**
- `List[dict]`: Generated results, each containing:
  - `example_id` (int): Problem index
  - `prompt` (str): Formatted problem with CoT instruction
  - `answer` (str): Ground truth
  - `seed` (int): Random seed used
  - `response` (str): Model-generated solution text

**Behavior:**
1. Sets `CUDA_VISIBLE_DEVICES` to isolate GPU access
2. Instantiates `vllm.LLM` with `enforce_eager=True`
3. For each seed, creates `SamplingParams` and generates solutions for all problems using `llm.chat()`
4. Extracts text from `outputs[0].text` and packages results

**Sources:** [evals/gen_vllm.py:73-105]()

---

#### `main()`

Orchestrates the entire generation pipeline: loads tasks, distributes work across GPUs, collects results, and saves to JSONL files.

**Behavior:**
1. Iterates over `TASKS` list
2. For each task:
   - Loads samples using `load_samples()`
   - Applies `PROMPT_TEMPLATE` to each problem
   - Generates `N` unique random seeds and splits them via `split_seeds()`
   - Spawns `ProcessPoolExecutor` with `num_workers` processes
   - Each process runs `worker_process()` on its assigned GPU
   - Aggregates results from all workers
   - Writes results to `OUT_DIR/{taskname}_t{temp}_p{top_p}_n{N}-MNT{max_tokens}.jsonl`

**Sources:** [evals/gen_vllm.py:111-155]()

---

### Generation Phase Data Flow

```mermaid
graph TD
    TASKS["TASKS constant<br/>(9 benchmarks)"]
    MAIN["main()"]
    LOAD["load_samples(filepath)"]
    TEMPLATE["PROMPT_TEMPLATE.format()"]
    SPLIT["split_seeds(seeds, num_workers)"]
    
    subgraph ProcessPoolExecutor
        W0["worker_process()<br/>GPU 0"]
        W1["worker_process()<br/>GPU 1"]
        W2["worker_process()<br/>GPU N"]
    end
    
    VLLM0["vllm.LLM(NAME)"]
    VLLM1["vllm.LLM(NAME)"]
    VLLM2["vllm.LLM(NAME)"]
    
    CHAT0["llm.chat(messages, sampling)"]
    CHAT1["llm.chat(messages, sampling)"]
    CHAT2["llm.chat(messages, sampling)"]
    
    JSONL["OUT_DIR/*.jsonl<br/>example_id, seed, response"]
    
    TASKS --> MAIN
    MAIN --> LOAD
    LOAD --> TEMPLATE
    TEMPLATE --> SPLIT
    
    SPLIT --> W0
    SPLIT --> W1
    SPLIT --> W2
    
    W0 --> VLLM0
    W1 --> VLLM1
    W2 --> VLLM2
    
    VLLM0 --> CHAT0
    VLLM1 --> CHAT1
    VLLM2 --> CHAT2
    
    CHAT0 --> JSONL
    CHAT1 --> JSONL
    CHAT2 --> JSONL
```

**Sources:** [evals/gen_vllm.py:111-155]()

---

## Grading Phase API

The grading phase is implemented in [evals/grade.py]() and evaluates generated solutions using a hybrid verification system.

### Global Constants

| Constant | Type | Default | Description |
|----------|------|---------|-------------|
| `CV_PROMPT` | `str` | See [evals/grade.py:10-34]() | Prompt template for CompassVerifier-3B model |
| `NAME` | `str` | `"JustRL-Nemotron-1.5B"` | Model name (used to locate output directory) |
| `EVAL_DIR` | `Path` | `justrl_eval_outputs/{NAME}` | Directory containing JSONL files to grade |
| `OUTPUT_FILE` | `Path` | `{EVAL_DIR}/grading_results.json` | Path for aggregated results |
| `model_name` | `str` | `"opencompass/CompassVerifier-3B"` | Verifier model identifier |
| `vllm_model` | `LLM` | Initialized at [evals/grade.py:42-45]() | vLLM instance for batch verification |
| `sampling_params` | `SamplingParams` | `temperature=0.0, max_tokens=2048` | Deterministic sampling for verifier |

**Sources:** [evals/grade.py:10-49]()

### Core Functions

#### `get_diverse_score(sequences: List[str], n: int = 4) -> float`

Computes the Distinct-n metric measuring response diversity.

**Parameters:**
- `sequences` (List[str]): List of generated responses
- `n` (int, default=4): N-gram size

**Returns:**
- `float`: Ratio of unique n-grams to total n-grams (range: [0, 1])

**Algorithm:**
1. Tokenizes each sequence by whitespace
2. Extracts all n-grams as tuples
3. Counts unique n-grams in a set
4. Returns `len(unique_ngrams) / total_ngrams`

**Sources:** [evals/grade.py:56-75]()

---

#### `process_jsonl_file(file_name: str) -> List[dict]`

Parses a JSONL file and groups responses by problem ID.

**Parameters:**
- `file_name` (str): Path to JSONL file from generation phase

**Returns:**
- `List[dict]`: Each dict contains:
  - `gt` (str): Ground truth answer
  - `responses` (List[str]): All generated responses for this problem

**Behavior:**
- Dynamically expands result list to accommodate any `example_id`
- Groups all responses with the same `example_id` together
- Extracts `answer` as ground truth and `response` as generated text

**Sources:** [evals/grade.py:77-92]()

---

#### `parse_hyperparameters_from_filename(filename: str) -> dict`

Extracts hyperparameters encoded in JSONL filename.

**Parameters:**
- `filename` (str): Filename in format `{task}_t{temp}_p{top_p}_n{n}-MNT{max_tokens}.jsonl`

**Returns:**
- `dict`: Keys include `temperature`, `top_p`, `n`, `max_tokens` (all as strings)
- Empty dict if filename doesn't match pattern

**Regex Pattern:** `_t(?P<temperature>[\d.]+)_p(?P<top_p>[\d.]+)_n(?P<n>\d+)-MNT(?P<max_tokens>\d+)`

**Sources:** [evals/grade.py:94-101]()

---

#### `grade_file(file_path: Path) -> dict`

Grades all solutions in a single JSONL file using hybrid verification.

**Parameters:**
- `file_path` (Path): Path to JSONL file

**Returns:**
- `dict`: Evaluation results containing:
  - `hyperparameters` (dict): Parsed from filename
  - `mean_score` (float): Average correctness across all generations
  - `distinct_4gram` (float): Average diversity score
  - `best_score` (float): Pass@N accuracy (best of N generations)
  - `solve_none` (int): Count of problems with 0 correct generations
  - `solve_all` (int): Count of problems with all generations correct
  - `avg_output_length` (float): Mean response length in tokens
  - `format_error_rollouts` (int): Count of responses missing `\boxed{}`

**Algorithm:**
1. Parse filename to extract hyperparameters
2. Load data using `process_jsonl_file()`
3. For each problem:
   - Apply rule-based verifier (`grade_answer_verl()`) to all responses
   - Collect failures for model-based verification
   - Compute diversity with `get_diverse_score()`
4. Batch process failures with CompassVerifier-3B:
   - Format prompts using `CV_PROMPT` template
   - Generate judgments in parallel
   - Parse "CORRECT"/"INCORRECT"/"INVALID" outputs
5. Combine rule-based and model-based scores
6. Compute aggregate metrics per problem and overall

**Two-Tiered Verification Logic:**
- Rule-based: Fast, handles ~70-80% of cases deterministically
- Model-based: Slower but semantic, handles edge cases where rules fail

**Sources:** [evals/grade.py:103-238]()

---

#### `main()`

Entry point that processes all JSONL files in `EVAL_DIR` and saves aggregated results.

**Behavior:**
1. Glob for `*.jsonl` files in `EVAL_DIR`
2. Call `grade_file()` on each
3. Aggregate results into a list
4. Write to `OUTPUT_FILE` as JSON

**Sources:** [evals/grade.py:240-254]()

---

### Grading Phase Function Call Graph

```mermaid
graph TD
    MAIN_GRADE["main()"]
    GLOB["EVAL_DIR.glob('*.jsonl')"]
    GRADE_FILE["grade_file(file_path)"]
    PARSE_HP["parse_hyperparameters_from_filename()"]
    PROCESS_JSONL["process_jsonl_file()"]
    GRADE_VERL["grade_answer_verl()<br/>(from utils)"]
    DIVERSE["get_diverse_score()"]
    CV_FORMAT["CV_PROMPT.format()"]
    VLLM_GEN["vllm_model.generate()"]
    JSON_OUT["json.dump(OUTPUT_FILE)"]
    
    MAIN_GRADE --> GLOB
    GLOB --> GRADE_FILE
    GRADE_FILE --> PARSE_HP
    GRADE_FILE --> PROCESS_JSONL
    
    GRADE_FILE --> GRADE_VERL
    GRADE_FILE --> DIVERSE
    
    GRADE_VERL -->|Failures| CV_FORMAT
    CV_FORMAT --> VLLM_GEN
    
    GRADE_FILE --> JSON_OUT
    MAIN_GRADE --> JSON_OUT
```

**Sources:** [evals/grade.py:103-254]()

---

## Verification Utilities API

The verification utilities in [evals/utils.py]() provide robust answer checking using symbolic mathematics and string normalization.

### Answer Extraction Functions

#### `last_boxed_only_string(string: str) -> Optional[str]`

Finds the last occurrence of `\boxed{}` or `\fbox{}` in a string and extracts the complete command with balanced braces.

**Parameters:**
- `string` (str): Model response text

**Returns:**
- `Optional[str]`: The full `\boxed{...}` command including outer braces, or `None` if not found or braces are unbalanced

**Algorithm:**
1. Search for rightmost `\boxed` (or `\fbox` if not found)
2. Track brace depth starting from opening brace
3. Find matching closing brace
4. Return substring from `\boxed` to closing brace

**Sources:** [evals/utils.py:387-412]()

---

#### `remove_boxed(s: str) -> Optional[str]`

Strips `\boxed{}` wrapper from a string, returning the inner content.

**Parameters:**
- `s` (str): String in format `\boxed{content}`

**Returns:**
- `Optional[str]`: Inner content, or `None` if format is invalid

**Sources:** [evals/utils.py:414-421]()

---

#### `extract_boxed_answer(solution: str) -> Optional[str]`

Convenience function combining `last_boxed_only_string()` and `remove_boxed()`.

**Parameters:**
- `solution` (str): Complete model response

**Returns:**
- `Optional[str]`: Extracted answer without `\boxed{}` wrapper

**Sources:** [evals/utils.py:424-428]()

---

#### `extract_answer(passage: str) -> Optional[str]`

Top-level extraction function that checks for `\boxed` presence.

**Parameters:**
- `passage` (str): Text to search

**Returns:**
- `Optional[str]`: Extracted answer or `None`

**Sources:** [evals/utils.py:480-483]()

---

### Normalization Functions

#### `_normalize(expr: str) -> Optional[str]`

Comprehensive normalization pipeline for answer strings.

**Parameters:**
- `expr` (str): Raw answer string (may contain LaTeX, units, formatting)

**Returns:**
- `Optional[str]`: Normalized string with:
  - `\text{}` wrappers removed
  - Currency and percentage symbols stripped
  - Units removed (cm, meter, degree, second, etc.)
  - LaTeX converted to plain text via `latex2text`
  - Implicit mixed numbers resolved (e.g., "7 3/4" → "7+3/4")
  - Whitespace eliminated
  - Lowercase conversion
  - Integers simplified (e.g., "5.0" → "5")

**Sources:** [evals/utils.py:258-328]()

---

#### `_strip_string(string: str) -> str`

Dan Hendrycks' MATH dataset normalization logic (legacy function).

**Transformations:**
- Fixes LaTeX fractions: `\frac12` → `\frac{1}{2}`
- Fixes square roots: `\sqrt3` → `\sqrt{3}`
- Removes `\left`, `\right`, `\circ`, `\%`, `\$`
- Converts `a/b` to `\frac{a}{b}` for simple integer ratios
- Handles spacing around decimals

**Sources:** [evals/utils.py:27-164]()

---

#### `mathd_normalize_answer(answer: Optional[str]) -> Optional[str]`

Wrapper around `_strip_string()` that also removes `\text{}`.

**Sources:** [evals/utils.py:14-25]()

---

### Symbolic Comparison Functions

#### `_parse_latex(expr: str) -> str`

Converts LaTeX to sympy-parseable format.

**Transformations:**
- `\tfrac`, `\dfrac` → `\frac`
- Uses `latex2text.LatexNodes2Text()` for conversion
- Replaces unicode: `√` → `sqrt`, `π` → `pi`, `∞` → `inf`, `·` → `*`

**Sources:** [evals/utils.py:185-200]()

---

#### `_sympy_parse(expr: str) -> sympy.Expr`

Parses a mathematical expression using sympy with implicit multiplication.

**Parameters:**
- `expr` (str): Expression with `^` for exponentiation

**Returns:**
- `sympy.Expr`: Parsed symbolic expression

**Transformations:**
- `^` → `**` (Python exponentiation)
- Applies `implicit_multiplication_application` transformation

**Sources:** [evals/utils.py:173-182]()

---

#### `are_equal_under_sympy(ground_truth_normalized: str, given_normalized: str) -> bool`

Determines mathematical equivalence using symbolic computation.

**Parameters:**
- `ground_truth_normalized` (str): Expected answer (already normalized)
- `given_normalized` (str): Candidate answer (already normalized)

**Returns:**
- `bool`: True if `(ground_truth) - (given)` simplifies to 0

**Safety Checks via `should_allow_eval()`:**
- Rejects expressions with >2 unknown variables
- Rejects patterns like `^{`, `^(`, `^[0-9]+^` that may cause hangs
- Returns False on any parsing or simplification error

**Sources:** [evals/utils.py:354-365]()

---

#### `should_allow_eval(expr: str) -> bool`

Safety guard that rejects expressions likely to cause sympy to hang or fail.

**Checks:**
- `count_unknown_letters_in_expr() <= 2`
- No substrings in `BAD_SUBSTRINGS = ["^{", "^("]`
- No matches for `BAD_REGEXES = ["\^[0-9]+\^", "\^[0-9][0-9]+"]`

**Sources:** [evals/utils.py:338-351]()

---

### Main Grading Functions

#### `grade_answer_sympy(given_answer: str, ground_truth: str) -> bool`

Comprehensive answer grading using normalization and symbolic comparison.

**Parameters:**
- `given_answer` (str): Model's extracted answer
- `ground_truth` (str): Expected answer

**Returns:**
- `bool`: True if answers are equivalent

**Algorithm:**
1. Normalize both answers via `_normalize()`
2. Check exact string match (fast path)
3. Split tuples/intervals using `split_tuple()`
4. For each element pair:
   - Fractions: Require exact match (no simplification)
   - Integers: Require strict match
   - Other: Use `are_equal_under_sympy()`
5. Return False if any element fails

**Sources:** [evals/utils.py:430-467]()

---

#### `grade_answer_mathd(given_answer: str, ground_truth: str) -> bool`

Legacy grading function using MATH dataset normalization.

**Parameters:**
- `given_answer` (str): Model's extracted answer
- `ground_truth` (str): Expected answer

**Returns:**
- `bool`: True if normalized answers match exactly

**Note:** More lenient than `grade_answer_sympy()`, used as fallback.

**Sources:** [evals/utils.py:469-476]()

---

#### `grade_answer_verl(solution_str: str, ground_truth: str) -> bool`

**Primary grading interface used by `grade.py`**. Combines extraction and verification.

**Parameters:**
- `solution_str` (str): Full model response text
- `ground_truth` (str): Expected answer (may contain `\boxed{}`)

**Returns:**
- `bool`: True if extracted answer matches ground truth under either `mathd` or `sympy` grading

**Algorithm:**
1. Extract ground truth from `\boxed{}` if present
2. Extract candidate answer using `extract_answer()`
3. Return False if extraction fails (no `\boxed{}` in response)
4. Return `grade_answer_mathd() OR grade_answer_sympy()` (dual verification)

**Sources:** [evals/utils.py:485-494]()

---

### Verification Pipeline Data Flow

```mermaid
graph TD
    INPUT["solution_str<br/>(full model response)"]
    EXTRACT["extract_answer()"]
    LAST_BOXED["last_boxed_only_string()"]
    REMOVE_BOXED["remove_boxed()"]
    
    GRADE_VERL["grade_answer_verl()"]
    GRADE_MATHD["grade_answer_mathd()"]
    GRADE_SYMPY["grade_answer_sympy()"]
    
    NORMALIZE_MATHD["mathd_normalize_answer()"]
    NORMALIZE_SYMPY["_normalize()"]
    
    STRIP["_strip_string()"]
    PARSE_LATEX["_parse_latex()"]
    SPLIT_TUPLE["split_tuple()"]
    
    SYMPY_EQUAL["are_equal_under_sympy()"]
    SHOULD_EVAL["should_allow_eval()"]
    SYMPY_PARSE["_sympy_parse()"]
    SYMPY_SIMPLIFY["sympy.simplify()"]
    
    RESULT["True/False"]
    
    INPUT --> GRADE_VERL
    GRADE_VERL --> EXTRACT
    EXTRACT --> LAST_BOXED
    LAST_BOXED --> REMOVE_BOXED
    
    REMOVE_BOXED --> GRADE_MATHD
    REMOVE_BOXED --> GRADE_SYMPY
    
    GRADE_MATHD --> NORMALIZE_MATHD
    NORMALIZE_MATHD --> STRIP
    
    GRADE_SYMPY --> NORMALIZE_SYMPY
    NORMALIZE_SYMPY --> PARSE_LATEX
    NORMALIZE_SYMPY --> SPLIT_TUPLE
    
    SPLIT_TUPLE --> SYMPY_EQUAL
    SYMPY_EQUAL --> SHOULD_EVAL
    SHOULD_EVAL --> SYMPY_PARSE
    SYMPY_PARSE --> SYMPY_SIMPLIFY
    
    GRADE_MATHD --> RESULT
    GRADE_SYMPY --> RESULT
```

**Sources:** [evals/utils.py:387-494]()

---

## Function Summary Tables

### Generation Phase Quick Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `load_samples()` | `filepath: str` | `List[dict]` | Load and parse Parquet benchmark |
| `split_seeds()` | `seeds: List[int], num_workers: int` | `List[List[int]]` | Distribute seeds round-robin |
| `worker_process()` | `(samples, seed_list, gpu_id)` | `List[dict]` | Generate solutions on one GPU |
| `main()` | None | None | Orchestrate full pipeline |

---

### Grading Phase Quick Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `get_diverse_score()` | `sequences: List[str], n: int` | `float` | Compute Distinct-n metric |
| `process_jsonl_file()` | `file_name: str` | `List[dict]` | Parse and group JSONL by problem |
| `parse_hyperparameters_from_filename()` | `filename: str` | `dict` | Extract config from filename |
| `grade_file()` | `file_path: Path` | `dict` | Grade all solutions in file |
| `main()` | None | None | Process all files in `EVAL_DIR` |

---

### Verification Utilities Quick Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `extract_answer()` | `passage: str` | `Optional[str]` | Extract `\boxed{}` content |
| `last_boxed_only_string()` | `string: str` | `Optional[str]` | Find last `\boxed{}` with braces |
| `remove_boxed()` | `s: str` | `Optional[str]` | Strip `\boxed{}` wrapper |
| `_normalize()` | `expr: str` | `Optional[str]` | Normalize answer string |
| `mathd_normalize_answer()` | `answer: str` | `Optional[str]` | MATH dataset normalization |
| `_parse_latex()` | `expr: str` | `str` | Convert LaTeX to sympy format |
| `are_equal_under_sympy()` | `gt: str, given: str` | `bool` | Symbolic equivalence check |
| `grade_answer_sympy()` | `given: str, gt: str` | `bool` | Grade with symbolic math |
| `grade_answer_mathd()` | `given: str, gt: str` | `bool` | Grade with string matching |
| `grade_answer_verl()` | `solution: str, gt: str` | `bool` | **Main grading interface** |

---

## Data Structures

### Generation Phase Output Format

Each line in `OUT_DIR/{task}_t{temp}_p{top_p}_n{n}-MNT{max_tokens}.jsonl`:

```json
{
  "example_id": 0,
  "prompt": "Let $x$ be a real number... Please reason step by step, and put your final answer within \\boxed{}.",
  "answer": "42",
  "seed": 1847263910,
  "response": "Let's solve this step by step...\n\nTherefore, the answer is \\boxed{42}."
}
```

**Sources:** [evals/gen_vllm.py:96-104]()

---

### Grading Phase Output Format

Structure of `EVAL_DIR/grading_results.json`:

```json
[
  {
    "hyperparameters": {
      "task_name": "aime24",
      "temperature": "0.7",
      "top_p": "0.9",
      "n": "32",
      "max_tokens": "31744"
    },
    "mean_score": 0.625,
    "distinct_4gram": 0.8234,
    "best_score": 0.8667,
    "solve_none": 2,
    "solve_all": 18,
    "avg_output_length": 487.3,
    "format_error_rollouts": 5
  }
]
```

**Sources:** [evals/grade.py:122-131](), [evals/grade.py:225-231]()

---

## Integration Example

Typical workflow combining all APIs:

```python
# 1. Generation (evals/gen_vllm.py)
samples = load_samples("data/AIME24/test.parquet")
seed_chunks = split_seeds(range(32), num_workers=8)
# ProcessPoolExecutor spawns worker_process() on each GPU
# Output: justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl

# 2. Grading (evals/grade.py)
results = process_jsonl_file("justrl_eval_outputs/.../aime24_t0.7_p0.9_n32-MNT31744.jsonl")
# results[0] = {"gt": "42", "responses": ["\\boxed{42}", "\\boxed{43}", ...]}

for problem in results:
    for response in problem["responses"]:
        # 3. Verification (evals/utils.py)
        is_correct = grade_answer_verl(response, problem["gt"])
        # is_correct = True if extracted answer matches ground truth

# 4. Compute metrics
mean_score = sum(scores) / len(scores)
best_score = max(scores_per_problem) / len(problems)
# Output: grading_results.json
```

**Sources:** [evals/gen_vllm.py:111-155](), [evals/grade.py:103-238](), [evals/utils.py:485-494]()

---

## Error Handling

### Common Failure Modes

| Component | Failure | Handling |
|-----------|---------|----------|
| `load_samples()` | Missing Parquet file | Raises `FileNotFoundError` (no try/except) |
| `worker_process()` | vLLM OOM error | Process crashes, `ProcessPoolExecutor` propagates exception |
| `extract_answer()` | No `\boxed{}` in response | Returns `None`, `grade_answer_verl()` returns `False` |
| `_sympy_parse()` | Invalid expression | Returns `False` in `are_equal_under_sympy()` try/except block |
| `are_equal_under_sympy()` | sympy.simplify() hangs | Prevented by `should_allow_eval()` safety checks |
| `grade_file()` | Unrecognized filename format | Returns `None`, skipped in `main()` |

**Sources:** [evals/gen_vllm.py:37-59](), [evals/gen_vllm.py:73-105](), [evals/utils.py:354-365](), [evals/grade.py:103-110]()

---

## Performance Considerations

### Parallelization Strategy

- **Generation:** One vLLM instance per GPU, isolated via `CUDA_VISIBLE_DEVICES`
- **Grading:** Sequential rule-based verification (fast), batched model-based verification (GPU-accelerated)
- **Typical Throughput:** ~1000 problems × 32 generations in ~10-15 minutes on 8×H100 GPUs

### Memory Management

- **vLLM:** `enforce_eager=True` reduces memory overhead, disables CUDA graphs
- **Batch Size:** Model-based verification batches all failures together (typically 20-30% of total) 
- **Token Limits:** `MAX_TOKENS=31744` prevents runaway generations

**Sources:** [evals/gen_vllm.py:83](), [evals/grade.py:183-191]()

---

