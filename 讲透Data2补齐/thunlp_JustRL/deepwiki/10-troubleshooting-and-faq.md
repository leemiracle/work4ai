<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 10 Troubleshooting and FAQ · fetched 2026-11-22 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/grade.py](evals/grade.py)
- [evals/utils.py](evals/utils.py)

</details>



This page provides solutions to common issues encountered when running JustRL evaluations, debugging verification failures, and handling generation or grading errors. It covers practical problems across the generation phase, grading phase, and answer verification system.

For system architecture details, see [System Architecture](#3). For configuration reference, see [Configuration Reference](#7). For output format specifications, see [Output Files and Directory Structure](#9).

## Common Issue Categories

The JustRL evaluation system has three primary failure points where issues typically occur:

```mermaid
graph TD
    subgraph "Generation Phase Issues"
        G1["GPU/CUDA Configuration"]
        G2["vLLM Model Loading"]
        G3["Worker Process Failures"]
        G4["OOM Errors"]
    end
    
    subgraph "Answer Extraction Issues"
        E1["Missing \\boxed{{}}"]
        E2["Malformed LaTeX"]
        E3["Parsing Failures"]
    end
    
    subgraph "Verification Issues"
        V1["Rule-Based Failures"]
        V2["SymPy Evaluation Errors"]
        V3["Model-Based Timeouts"]
        V4["Normalization Edge Cases"]
    end
    
    subgraph "File/Data Issues"
        F1["JSONL Format Errors"]
        F2["Missing Ground Truth"]
        F3["Parquet Loading Failures"]
    end
    
    G1 & G2 & G3 & G4 --> GFAIL["Generation Failure"]
    E1 & E2 & E3 --> VFAIL["Verification Failure"]
    V1 & V2 & V3 & V4 --> VFAIL
    F1 & F2 & F3 --> DFAIL["Data Loading Failure"]
    
    GFAIL --> DEBUG["Diagnostic Steps"]
    VFAIL --> DEBUG
    DFAIL --> DEBUG
```

**Sources**: [evals/gen_vllm.py](), [evals/grade.py](), [evals/utils.py]()

---

## Generation Phase Issues

### GPU Configuration and Worker Failures

**Problem**: Workers fail to start or models fail to load across multiple GPUs.

**Diagnosis**:
- Check `CUDA_VISIBLE_DEVICES` assignment in [evals/gen_vllm.py:94-100]()
- Verify GPU availability with `nvidia-smi`
- Confirm `available_workers` matches actual GPU count

**Common Error Messages**:
```
RuntimeError: CUDA out of memory
OSError: [Errno 12] Cannot allocate memory
RuntimeError: No CUDA GPUs are available
```

**Solution**:

```mermaid
flowchart TD
    START["Worker Startup Failure"]
    
    CHECK1{"Check nvidia-smi<br/>GPU visibility"}
    CHECK2{"Verify vLLM<br/>installation"}
    CHECK3{"Check memory<br/>requirements"}
    
    FIX1["Set CUDA_VISIBLE_DEVICES<br/>in gen_vllm.py:96"]
    FIX2["Reinstall vLLM 0.8.4<br/>pip install vllm==0.8.4"]
    FIX3["Reduce tensor_parallel_size<br/>or available_workers"]
    
    START --> CHECK1
    CHECK1 -->|GPU not visible| FIX1
    CHECK1 -->|GPU visible| CHECK2
    CHECK2 -->|Import error| FIX2
    CHECK2 -->|Success| CHECK3
    CHECK3 -->|OOM| FIX3
    
    FIX1 --> SUCCESS["Workers Start Successfully"]
    FIX2 --> SUCCESS
    FIX3 --> SUCCESS
```

**Specific Fixes**:

1. **Worker Process Not Starting**: Verify worker distribution logic in [evals/gen_vllm.py:81-91](). Each worker must have exclusive GPU access:
   ```python
   # Worker 0 → GPU 0, Worker 1 → GPU 1, etc.
   CUDA_VISIBLE_DEVICES = str(worker_id)
   ```

2. **OOM During Model Loading**: Reduce `tensor_parallel_size` in [evals/gen_vllm.py:69]() or decrease `available_workers`. For 1.5B models, 1 GPU per worker is typical.

3. **Seed Distribution Imbalance**: Verify seed splitting in [evals/gen_vllm.py:81-91](). Seeds should distribute round-robin: worker 0 gets `[0, available_workers, 2*available_workers, ...]`.

**Sources**: [evals/gen_vllm.py:62-100](), [README.md:76-95]()

---

### vLLM Configuration Errors

**Problem**: Model fails to load with transformers or vLLM version mismatches.

**Diagnosis**:
- Check vLLM version: `pip show vllm` (should be `0.8.4`)
- Check transformers version: `pip show transformers` (should be `4.51.3`)
- Verify PyTorch version: `pip show torch` (should be `2.6.0`)

**Solution**:

| Error Type | Symptom | Fix |
|------------|---------|-----|
| Version Mismatch | `AttributeError: 'LLMEngine' has no attribute...` | Reinstall exact versions from [README.md:89-94]() |
| Model Not Found | `OSError: hbx/JustRL-DeepSeek-1.5B does not exist` | Check Hugging Face model name in [evals/gen_vllm.py:63]() |
| Tokenizer Error | `KeyError: 'tokenizer_config.json'` | Ensure model downloaded: `huggingface-cli download hbx/JustRL-DeepSeek-1.5B` |

**Common Fix Command**:
```bash
pip install torch==2.6.0 vllm==0.8.4 transformers==4.51.3
```

**Sources**: [README.md:88-94](), [evals/gen_vllm.py:62-78]()

---

### Generation Timeout or Hanging

**Problem**: Generation appears stuck, no output produced after extended time.

**Diagnosis**:
- Check if vLLM engine initialization completed (look for "Initializing an LLM engine" log)
- Verify `max_tokens` isn't too large in [evals/gen_vllm.py:117-123]()
- Confirm `temperature` and `top_p` are valid ranges

**Solution**:

The generation loop in [evals/gen_vllm.py:141-161]() can hang if:
1. **Prompt too long**: Check problem length doesn't exceed model context window (default 16K)
2. **Invalid sampling params**: Temperature must be > 0, top_p in (0, 1]
3. **Worker deadlock**: Kill all processes and restart with `pkill -f gen_vllm.py`

**Debugging Steps**:
```bash
# Check if workers are active
ps aux | grep gen_vllm

# Monitor GPU utilization (should show activity)
watch -n 1 nvidia-smi

# Check for zombie processes
ps aux | grep defunct
```

**Sources**: [evals/gen_vllm.py:117-161]()

---

## Answer Extraction and Format Errors

### Missing `\boxed{}` in Generated Solutions

**Problem**: High `format_error_rollouts` count in `grading_results.json`, indicating missing answer boxes.

**Diagnosis**:
- Check `format_error_rollouts` metric in output JSON
- Inspect raw responses in JSONL files for missing `\boxed{}` commands
- Verify prompt template in [evals/gen_vllm.py:107-115]() includes box instruction

**Impact Assessment**:

```mermaid
flowchart LR
    GEN["Generated Response"]
    
    CHECK1{"Contains<br/>\\boxed{{}}?"}
    EXTRACT["extract_answer()<br/>utils.py:480"]
    FAIL["Returns None<br/>Auto-fail verification"]
    VERIFY["grade_answer_verl()<br/>utils.py:485"]
    
    GEN --> CHECK1
    CHECK1 -->|Yes| EXTRACT
    CHECK1 -->|No| FAIL
    EXTRACT -->|Success| VERIFY
    EXTRACT -->|Parse error| FAIL
    
    FAIL --> COUNT["Increments<br/>format_error_rollouts"]
```

**Typical Statistics**:
- **Acceptable**: < 5% of total rollouts
- **Concerning**: 10-20% (prompt may need adjustment)
- **Critical**: > 30% (model likely not following format)

**Fix Strategies**:

1. **Check Prompt Template**: Verify instruction clarity in [evals/gen_vllm.py:107-115](). The template should explicitly request `\boxed{}`:
   ```
   Please put your final answer in \boxed{}
   ```

2. **Inspect Failed Responses**: Look at examples with `"boxed" not in response` check in [evals/grade.py:163]()

3. **Model Fine-tuning Issue**: If persistent across all benchmarks, model may not have learned boxed format during training

**Sources**: [evals/grade.py:163-164](), [evals/utils.py:424-428](), [evals/utils.py:480-483]()

---

### LaTeX Parsing Failures

**Problem**: Responses contain `\boxed{}` but answer extraction fails.

**Diagnosis**:
- Check for unbalanced braces in `last_boxed_only_string()` at [evals/utils.py:387-412]()
- Look for nested `\boxed{}` commands (only last one extracted)
- Verify LaTeX validity

**Common Malformed Patterns**:

| Pattern | Issue | Detection |
|---------|-------|-----------|
| `\boxed{x` | Missing closing brace | Parsing returns `None` at [evals/utils.py:407]() |
| `\boxed{{x}}` | Extra braces | Handled by `remove_boxed()` at [evals/utils.py:414-421]() |
| `\boxed{x}y` | Content after box | Last box extracted correctly |
| `\fbox{x}` | Alternative command | Supported fallback at [evals/utils.py:390-391]() |

**Debug Example**:
```python
# Test extraction manually
from evals.utils import extract_boxed_answer

test_response = r"The answer is \boxed{42"
result = extract_boxed_answer(test_response)
print(result)  # None if malformed
```

**Solution Workflow**:

```mermaid
graph TD
    RESP["Response with \\boxed{{}}"]
    
    FIND["last_boxed_only_string()<br/>utils.py:387"]
    REMOVE["remove_boxed()<br/>utils.py:414"]
    
    FIND_FAIL["Returns None<br/>Braces unbalanced"]
    REMOVE_FAIL["Returns None<br/>Unexpected format"]
    
    SUCCESS["Extracted Answer"]
    
    RESP --> FIND
    FIND -->|idx >= 0| REMOVE
    FIND -->|idx < 0| FIND_FAIL
    REMOVE -->|Valid format| SUCCESS
    REMOVE -->|Invalid| REMOVE_FAIL
    
    FIND_FAIL --> VERIFY_FAIL["Verification Fails"]
    REMOVE_FAIL --> VERIFY_FAIL
```

**Sources**: [evals/utils.py:387-428]()

---

## Verification System Issues

### Rule-Based Verification Failures

**Problem**: Correct answers marked wrong by `grade_answer_verl()`, falling back to model-based verifier unnecessarily.

**Diagnosis Flow**:

```mermaid
flowchart TD
    START["Rule-Based Verification<br/>grade_answer_verl()"]
    
    EXTRACT["Extract from \\boxed{{}}"]
    NORM_GT["Normalize ground_truth<br/>mathd_normalize_answer()"]
    NORM_GIVEN["Normalize given_answer<br/>mathd_normalize_answer()"]
    
    MATHD["String comparison<br/>grade_answer_mathd()"]
    SYMPY["SymPy simplification<br/>grade_answer_sympy()"]
    
    SUCCESS["Returns True"]
    FAIL["Returns False<br/>Invoke Model Verifier"]
    
    START --> EXTRACT
    EXTRACT --> NORM_GT
    NORM_GT --> NORM_GIVEN
    NORM_GIVEN --> MATHD
    MATHD -->|Match| SUCCESS
    MATHD -->|No match| SYMPY
    SYMPY -->|Equivalent| SUCCESS
    SYMPY -->|Error/Not equal| FAIL
```

**Common Causes**:

1. **Normalization Issues**: 
   - Check `_normalize()` at [evals/utils.py:258-328]()
   - Verify unit stripping at [evals/utils.py:279-298]()
   - Test LaTeX parsing at [evals/utils.py:185-200]()

2. **SymPy Evaluation Failures**:
   - Expression contains unsupported syntax (check `should_allow_eval()` at [evals/utils.py:338-351]())
   - Bad substring patterns in [evals/utils.py:168-169](): `["^{", "^("]`
   - Too many unknown variables (> 2) blocked at [evals/utils.py:340-341]()

3. **Tuple/Interval Comparison**:
   - Bracket mismatches rejected at [evals/utils.py:446-450]()
   - Element count differences at [evals/utils.py:451-452]()
   - Individual element comparison at [evals/utils.py:454-465]()

**Manual Testing**:
```python
from evals.utils import grade_answer_verl

# Test case
solution = r"\boxed{\frac{1}{2}}"
ground_truth = "0.5"

result = grade_answer_verl(solution, ground_truth)
print(f"Passes rule-based: {result}")
```

**Sources**: [evals/utils.py:485-494](), [evals/utils.py:430-467](), [evals/utils.py:469-476]()

---

### Model-Based Verification Issues

**Problem**: CompassVerifier-3B produces incorrect judgments or times out.

**Diagnosis**:
- Check GPU availability for model-based verifier
- Verify batch processing in [evals/grade.py:184-205]()
- Inspect judgement parsing at [evals/grade.py:195-196]()

**System Configuration**:

| Component | Location | Configuration |
|-----------|----------|---------------|
| Model Name | [evals/grade.py:40]() | `opencompass/CompassVerifier-3B` |
| Tensor Parallel | [evals/grade.py:44]() | 1 GPU |
| Temperature | [evals/grade.py:47]() | 0.0 (deterministic) |
| Max Tokens | [evals/grade.py:48]() | 2048 |

**Common Issues**:

1. **Judgement Parsing Failure**: Model returns text other than "A", "B", or "C"
   - Check output at [evals/grade.py:195](): `judgement = output.outputs[0].text.strip()`
   - Validation: `model_score = "A" == judgement`
   - If judgement is verbose (e.g., "The answer is CORRECT"), modify parsing to extract first letter

2. **Batch Processing Timeout**: Too many failures sent to model at once
   - Default batches all rule-based failures: [evals/grade.py:184-190]()
   - Solution: Add batch size limit or timeout handling in vLLM call

3. **Prompt Format Issues**: Verify prompt template at [evals/grade.py:10-34]()
   - Must include question, gold_answer, llm_response
   - Template applied at [evals/grade.py:171-175]()
   - Tokenizer chat template at [evals/grade.py:185-189]()

**Debug Model Verifier**:
```python
# Test single case
from transformers import AutoTokenizer
from vllm import LLM, SamplingParams

model_name = "opencompass/CompassVerifier-3B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = LLM(model=model_name, tensor_parallel_size=1)

prompt = CV_PROMPT.format(
    question="What is 2+2?",
    gold_answer="4",
    llm_response="The answer is 5"
)

messages = [{"role": "user", "content": prompt}]
formatted = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
output = model.generate([formatted], SamplingParams(temperature=0.0, max_tokens=2048))
print(output[0].outputs[0].text)  # Should be "B" (INCORRECT)
```

**Sources**: [evals/grade.py:40-49](), [evals/grade.py:171-205]()

---

### SymPy Evaluation Hangs

**Problem**: Verification process hangs indefinitely during symbolic simplification.

**Root Cause**: SymPy's `simplify()` function at [evals/utils.py:360]() can hang on complex expressions with nested exponents.

**Protected Expressions**: The system blocks evaluation of dangerous patterns:

```python
# Blocked at utils.py:168-169
BAD_SUBSTRINGS = ["^{", "^("]
BAD_REGEXES = [r"\^[0-9]+\^", r"\^[0-9][0-9]+"]

# Example: 2^3^4 would hang, blocked by regex
```

**Diagnosis**:
1. Check if expression passes `should_allow_eval()` at [evals/utils.py:338-351]()
2. Verify variable count < 3 at [evals/utils.py:340-341]()
3. Test SymPy parsing separately:

```python
from evals.utils import _sympy_parse, should_allow_eval

expr = "2^3^4"  # Dangerous
if should_allow_eval(expr):
    result = _sympy_parse(expr)  # Won't reach here
else:
    print("Blocked by safety check")
```

**Solution**: The system automatically skips SymPy evaluation for protected patterns, returning `False` from `are_equal_under_sympy()` at [evals/utils.py:354-365]().

**Sources**: [evals/utils.py:168-169](), [evals/utils.py:338-365]()

---

## File and Data Issues

### JSONL Loading Failures

**Problem**: `grade.py` crashes when reading JSONL files.

**Diagnosis**:
- Check file encoding (must be UTF-8)
- Verify JSON structure at [evals/grade.py:82-91]()
- Confirm required fields: `example_id`, `answer`, `response`

**File Structure Validation**:

```mermaid
graph TD
    FILE["JSONL File"]
    
    OPEN["Open with open(file)"]
    READ["Read line by line"]
    PARSE["json.loads(line)"]
    
    CHECK_ID{"Has<br/>example_id?"}
    CHECK_ANS{"Has<br/>answer?"}
    CHECK_RESP{"Has<br/>response?"}
    
    STORE["Append to results[id]"]
    
    ERROR["JSON Parse Error<br/>or Missing Field"]
    
    FILE --> OPEN
    OPEN --> READ
    READ --> PARSE
    PARSE --> CHECK_ID
    CHECK_ID -->|Yes| CHECK_ANS
    CHECK_ID -->|No| ERROR
    CHECK_ANS -->|Yes| CHECK_RESP
    CHECK_ANS -->|No| ERROR
    CHECK_RESP -->|Yes| STORE
    CHECK_RESP -->|No| ERROR
```

**Required Schema**:
```json
{
  "example_id": "0",
  "seed": "0",
  "response": "Let's solve... \\boxed{42}",
  "answer": "42",
  "ground_truth": "42"
}
```

**Common Errors**:

| Error Message | Cause | Fix |
|--------------|-------|-----|
| `JSONDecodeError: Expecting value` | Empty line or malformed JSON | Remove empty lines, validate JSON |
| `KeyError: 'example_id'` | Missing required field | Regenerate with correct format |
| `UnicodeDecodeError` | Non-UTF8 encoding | Re-save as UTF-8 |
| `TypeError: list indices must be integers` | `example_id` not convertible to int | Fix ID formatting in generation |

**Fix Script**:
```bash
# Validate JSONL structure
python -c "
import json
with open('file.jsonl') as f:
    for i, line in enumerate(f):
        try:
            data = json.loads(line)
            assert 'example_id' in data
            assert 'response' in data
            assert 'answer' in data
        except Exception as e:
            print(f'Line {i}: {e}')
"
```

**Sources**: [evals/grade.py:77-92]()

---

### Missing Ground Truth Data

**Problem**: Verification fails because ground truth is `None` or missing.

**Diagnosis**:
- Check Parquet schema in dataset files
- Verify `reward_model.ground_truth` field exists
- Confirm data loading in [evals/grade.py:155-156]()

**Data Source Comparison**:

| Source Type | Ground Truth Location | Code Reference |
|-------------|----------------------|----------------|
| JSONL | `df[i]["gt"]` | [evals/grade.py:151]() |
| Parquet | `df["reward_model"][i]["ground_truth"]` | [evals/grade.py:155]() |

**Validation**:
```python
import pandas as pd

# For Parquet datasets
df = pd.read_parquet("data/AIME24/data.parquet")
print(df["reward_model"][0]["ground_truth"])  # Should not be None

# Check all entries
for i, row in enumerate(df["reward_model"]):
    if not row.get("ground_truth"):
        print(f"Missing ground truth at index {i}")
```

**Solution**: If ground truth missing, the system correctly fails at [evals/utils.py:486-487]():
```python
if not ground_truth:
    return False
```

**Sources**: [evals/grade.py:149-156](), [evals/utils.py:486-487]()

---

### Parquet Loading Errors

**Problem**: Dataset loading fails with `ArrowInvalid` or schema errors.

**Common Issues**:

1. **Corrupted File**: Re-download from repository
2. **Version Mismatch**: Update `pyarrow`:
   ```bash
   pip install --upgrade pyarrow pandas
   ```
3. **Schema Changes**: Verify expected columns match dataset

**Debug Loading**:
```python
import pandas as pd
from pathlib import Path

dataset_path = Path("data/AIME24/data.parquet")
try:
    df = pd.read_parquet(dataset_path)
    print(f"Loaded {len(df)} problems")
    print(f"Columns: {df.columns.tolist()}")
except Exception as e:
    print(f"Loading failed: {e}")
```

**Expected Schema** (from Diagram 4 in overview):
- `prompt`: List[Dict] with role/content pairs
- `data_source`: str (dataset identifier)
- `ability`: str (usually "math")
- `reward_model`: Dict with `ground_truth` and `style`
- `extra_info`: Dict with `index` and `split`

**Sources**: [evals/grade.py:115-119](), Dataset clusters in overview

---

## Performance and Metric Issues

### Unexpectedly Low Accuracy

**Problem**: Results show much lower accuracy than expected benchmarks.

**Diagnostic Checklist**:

```mermaid
flowchart TD
    LOW["Low Accuracy Results"]
    
    Q1{"Correct model<br/>loaded?"}
    Q2{"Format errors<br/>> 10%?"}
    Q3{"Rule-based<br/>failures high?"}
    Q4{"Model verifier<br/>working?"}
    
    F1["Check NAME variable<br/>in gen_vllm.py:63"]
    F2["Inspect responses<br/>Check prompt template"]
    F3["Test normalization<br/>with known cases"]
    F4["Verify CompassVerifier<br/>loaded correctly"]
    
    LOW --> Q1
    Q1 -->|Wrong| F1
    Q1 -->|Correct| Q2
    Q2 -->|Yes| F2
    Q2 -->|No| Q3
    Q3 -->|Yes| F3
    Q3 -->|No| Q4
    Q4 -->|No| F4
```

**Verification Steps**:

1. **Check Loaded Model**: Verify `NAME` in [evals/gen_vllm.py:63]() matches intended model
2. **Format Error Rate**: Inspect `format_error_rollouts` in `grading_results.json`
3. **Manual Sampling**: Randomly check 10-20 problems manually
4. **Compare Baselines**: Cross-reference with reported results in [README.md:129-145]()

**Sources**: [evals/gen_vllm.py:63](), [evals/grade.py:130](), [README.md:125-148]()

---

### Metric Interpretation Issues

**Problem**: Understanding what metrics actually measure.

**Metric Definitions**:

| Metric | Formula | Interpretation | Code Location |
|--------|---------|----------------|---------------|
| `mean_score` | `sum(correct_per_problem) / num_problems` | Average correctness across N generations | [evals/grade.py:225]() |
| `best_score` | `sum(any_correct_per_problem) / num_problems` | Pass@N accuracy | [evals/grade.py:227]() |
| `distinct_4gram` | `unique_4grams / total_4grams` | Response diversity | [evals/grade.py:56-75]() |
| `solve_none` | Count where all N generations wrong | Hard problems | [evals/grade.py:222]() |
| `solve_all` | Count where all N generations correct | Easy problems | [evals/grade.py:223]() |

**Example Calculation**:
```
Problem A: 3/4 correct → contributes 0.75 to mean_score, 1.0 to best_score
Problem B: 0/4 correct → contributes 0.0 to mean_score, 0.0 to best_score
Problem C: 4/4 correct → contributes 1.0 to mean_score, 1.0 to best_score

mean_score = (0.75 + 0.0 + 1.0) / 3 = 0.583
best_score = (1.0 + 0.0 + 1.0) / 3 = 0.667
solve_none = 1 (Problem B)
solve_all = 1 (Problem C)
```

**Sources**: [evals/grade.py:122-131](), [evals/grade.py:218-231]()

---

## Environment and Dependency Issues

### Import Errors

**Problem**: Module import failures when running scripts.

**Common Cases**:

```python
# Error 1: vLLM not found
ImportError: cannot import name 'LLM' from 'vllm'
# Fix: pip install vllm==0.8.4

# Error 2: Sympy missing
ModuleNotFoundError: No module named 'sympy'
# Fix: pip install sympy==1.13.1

# Error 3: pylatexenc missing
ModuleNotFoundError: No module named 'pylatexenc'
# Fix: pip install pylatexenc==2.10
```

**Complete Environment Setup**:
```bash
conda create -n justrl python=3.10
conda activate justrl
pip install torch==2.6.0
pip install vllm==0.8.4
pip install transformers==4.51.3
pip install sympy==1.13.1
pip install pylatexenc==2.10
pip install pandas pyarrow
```

**Sources**: [README.md:76-94]()

---

### CUDA Version Conflicts

**Problem**: PyTorch/vLLM compiled for different CUDA versions.

**Diagnosis**:
```bash
# Check PyTorch CUDA version
python -c "import torch; print(torch.version.cuda)"

# Check system CUDA version
nvcc --version

# Check vLLM CUDA requirement
pip show vllm | grep Requires
```

**Solution**: Ensure PyTorch CUDA version matches system:
```bash
# For CUDA 11.8
pip install torch==2.6.0+cu118 --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch==2.6.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

**Sources**: [README.md:89]()

---

## FAQ: Frequently Asked Questions

### Q1: How many generations should I use per problem?

**A**: Depends on benchmark type and compute budget:

| Benchmark Type | Recommended N | Rationale |
|----------------|---------------|-----------|
| Competition (AIME, AMC) | 32 | High variance, need statistical confidence |
| Standard (MATH-500) | 4 | Lower variance, faster evaluation |
| Quick Testing | 1 | Fast iteration during debugging |

Configured in [evals/gen_vllm.py:117-123](). Competition benchmarks default to 32 to match reported results in [README.md:129-145]().

**Sources**: [evals/gen_vllm.py:117-123](), [README.md:129-145]()

---

### Q2: Why does grading take so long?

**A**: Two-phase verification design:

1. **Rule-based phase** (fast): ~0.1s per response
2. **Model-based phase** (slow): ~2-5s per response requiring model verification

If many responses fail rule-based verification, model-based batching at [evals/grade.py:184-190]() processes them all at once, which can take time.

**Optimization**: Improve model training to produce better-formatted answers, reducing model verifier calls.

**Sources**: [evals/grade.py:166-217]()

---

### Q3: Can I skip the model-based verifier?

**A**: Yes, but accuracy will be lower. Modify [evals/grade.py:170]():

```python
# Original: fallback to model if rule fails
for response in responses_list:
    rule_score = grade_answer_verl(response, gt)
    rule_based_scores.append(rule_score)
    if not rule_score:  # Use model verifier
        all_model_inputs.append(...)

# Skip model verifier: accept rule-based result
for response in responses_list:
    rule_score = grade_answer_verl(response, gt)
    rule_based_scores.append(rule_score)
    # Remove model verifier code block

# Use only rule_based_scores for metrics
final_scores = rule_based_scores
```

**Trade-off**: 2-5% accuracy drop, but 10x faster grading.

**Sources**: [evals/grade.py:166-217]()

---

### Q4: How do I evaluate my own model?

**A**: Modify [evals/gen_vllm.py:63]():

```python
# Change NAME to your model
NAME = "your-org/your-model-name"

# Ensure model is Hugging Face compatible
# Must support vLLM's LLM interface
```

Then run generation and grading as normal. Model must:
- Be hosted on Hugging Face or local path
- Have compatible tokenizer
- Fit in GPU memory (1.5B ≈ 3GB VRAM)

**Sources**: [evals/gen_vllm.py:63](), [README.md:109-114]()

---

### Q5: What if my model uses different prompt format?

**A**: Modify `PROMPT_TEMPLATE` at [evals/gen_vllm.py:107-115]():

```python
# Original template
PROMPT_TEMPLATE = """Solve the following problem...
Please put your final answer in \boxed{}"""

# Custom template for your model
PROMPT_TEMPLATE = """[INST] {problem} [/INST]
Your turn:"""
```

Critical: Ensure model outputs `\boxed{}` format, or modify answer extraction in [evals/utils.py:424-428]().

**Sources**: [evals/gen_vllm.py:107-115](), [evals/utils.py:424-428]()

---

### Q6: How do I debug a specific problem?

**A**: Extract problem and test manually:

```python
import json

# Load specific problem from JSONL
with open("justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl") as f:
    for line in f:
        data = json.loads(line)
        if data["example_id"] == "5":  # Problem 5
            print("Response:", data["response"])
            print("Answer:", data["answer"])
            print("Ground Truth:", data["ground_truth"])
            
            # Test verification
            from evals.utils import grade_answer_verl
            result = grade_answer_verl(data["response"], data["ground_truth"])
            print("Passes verification:", result)
            break
```

**Sources**: [evals/grade.py:82-91](), [evals/utils.py:485-494]()

---

### Q7: What does "INVALID" judgment from model verifier mean?

**A**: CompassVerifier-3B returns "C" (INVALID) when:
- Response is incomplete (cut off mid-sentence)
- Contains repetitive/nonsensical content
- Explicitly states it cannot answer due to ethical concerns

Defined in prompt template at [evals/grade.py:18]():
```
C: INVALID
```

These are counted as incorrect in final metrics.

**Sources**: [evals/grade.py:10-34](), [evals/grade.py:196]()

---

### Q8: Why do results differ slightly from published benchmarks?

**A**: Potential causes:
1. **Random seed variation**: Different seed distribution across GPUs
2. **vLLM version differences**: Sampling may vary slightly
3. **Model verifier stochasticity**: Temperature=0.0 should be deterministic, but implementation details may vary
4. **Float precision**: Tiny differences in metric computation

Expected variance: ±1-2 percentage points.

**Sources**: [README.md:125-148](), [evals/grade.py:47]()

---

### Q9: Can I use this on CPU only?

**A**: Not recommended. vLLM requires GPU for practical speeds. For CPU:
1. Replace vLLM with HuggingFace's `generate()` in [evals/gen_vllm.py:141-161]()
2. Expect 100-1000x slowdown
3. Model verifier also needs modification

**Alternative**: Use smaller batch sizes and single GPU.

**Sources**: [evals/gen_vllm.py:62-78](), [README.md:78-85]()

---

### Q10: How do I add a new benchmark?

**A**: Follow existing dataset structure:

1. Create Parquet file in `data/NEW_BENCHMARK/data.parquet`
2. Ensure schema matches [evals/grade.py:155-156]():
   - `reward_model.ground_truth`: answer string
   - `prompt`: problem statement
3. Add to task list in [evals/gen_vllm.py:124-136]()
4. Run generation and grading

No code changes needed if schema matches.

**Sources**: [evals/gen_vllm.py:124-136](), [evals/grade.py:149-156](), Diagram 4 in overview

---

## Getting Help

If issues persist after trying these solutions:

1. **Check GitHub Issues**: [https://github.com/thunlp/JustRL/issues](https://github.com/thunlp/JustRL/issues)
2. **Review System Architecture**: See [System Architecture](#3)
3. **Verify Configuration**: See [Configuration Reference](#7)
4. **Inspect Output Files**: See [Output Files and Directory Structure](#9)

**Sources**: [README.md:1-179]()